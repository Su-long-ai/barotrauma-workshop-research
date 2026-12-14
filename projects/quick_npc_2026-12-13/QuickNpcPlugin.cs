using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.IO;
using System.Threading;
using Barotrauma;
using Barotrauma.Networking;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

[assembly: AssemblyTitle("QYZ Quick NPC Runtime")]
[assembly: AssemblyProduct("QYZ Quick NPC Runtime")]
[assembly: AssemblyCompany("QYZ")]
[assembly: AssemblyVersion("0.2.9.0")]
[assembly: AssemblyFileVersion("0.2.9.0")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QYZQuickNpcMod
{
    public sealed class QuickNpcPlugin : IBarotraumaPlugin
    {
        private const Keys PickerKey = Keys.F6;
        private const Keys ReturnKey = Keys.F7;
        private const Keys FallbackKey = Keys.N;
        private const int VkF6 = 0x75;
        private const int VkF7 = 0x76;
        private const int VkN = 0x4E;
        private const int VkControl = 0x11;
        private const int VkShift = 0x10;
        private const int MaxPickerEntries = 12;

        private static readonly Vector2[] CandidateOffsets =
        {
            new Vector2(-80f, 0f),
            new Vector2( 80f, 0f),
            new Vector2(-60f, 0f),
            new Vector2( 60f, 0f),
            new Vector2(-105f, 0f),
            new Vector2( 105f, 0f),
            new Vector2(-80f, 18f),
            new Vector2( 80f, 18f),
            new Vector2(-80f,-18f),
            new Vector2( 80f,-18f)
        };

        private static readonly FieldInfo CustomInteractField =
            typeof(Character).GetField("onCustomInteract", BindingFlags.Instance | BindingFlags.NonPublic);

        private IDebugConsole console;
        private ISimpleHookService hooks;
        private GUIFrame picker;
        private readonly List<GUIButton> pickerButtons = new List<GUIButton>();
        private int postUpdateTicks;
        private bool postUpdateAliveReported;
        private Thread hotkeyThread;
        private volatile bool stopHotkeyThread;
        private int pendingPickerHotkey;
        private int pendingReturnHotkey;
        private int triggerFilePollTicks;
        private readonly string triggerFilePath =
            Path.Combine(Path.GetTempPath(), "qyz_quicknpc_open.request");

        [DllImport("user32.dll")]
        private static extern short GetAsyncKeyState(int vKey);

        [DllImport("user32.dll")]
        private static extern IntPtr GetForegroundWindow();

        [DllImport("user32.dll")]
        private static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint processId);

        [DllImport("kernel32.dll")]
        private static extern uint GetCurrentProcessId();

        private Character returnPlayer;
        private Vector2 returnWorldPosition;
        private bool hasReturnPosition;

        public void Init()
        {
            console = PluginServiceProvider.GetService<IDebugConsole>();
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();
            hooks.RegisterHook<PluginOnPostUpdateDelegate>(OnPostUpdate);
            StartHotkeyThread();

            console.RegisterCommand(
                "qnpc|quicknpc",
                "QYZ Quick NPC: qnpc opens the NPC picker; qnpc list lists targets; qnpc <index/name> visits one.",
                CommandFlags.DoNotRelayToServer,
                HandleCommand);

            console.RegisterCommand(
                "qnpcback",
                "Return to the position saved before the last successful Quick NPC visit.",
                CommandFlags.DoNotRelayToServer,
                _ => ReturnToSavedPosition());

            console.NewMessage(
                "QYZ Quick NPC Runtime 0.2.9 loaded. F6 = NPC picker, F7 = return, Ctrl+Shift+N = fallback picker.",
                Color.LightGreen);
        }

        public void OnContentLoaded() { }

        public void Dispose()
        {
            StopHotkeyThread();

            // Hot-reload hygiene: GUI buttons live in Barotrauma's default assembly
            // and their OnClicked delegates can otherwise keep this collectible
            // Runtime AssemblyLoadContext alive after PluginLoader.UnloadPlugin.
            DetachPickerCallbacksAndClose();

            try { hooks?.DeregisterHook<PluginOnPostUpdateDelegate>(OnPostUpdate); } catch { }
            if (console != null)
            {
                try { console.DeregisterCommand("qnpc|quicknpc"); } catch { }
                try { console.DeregisterCommand("qnpcback"); } catch { }
            }

            returnPlayer = null;
            hasReturnPosition = false;
            hooks = null;
            console = null;
        }

        private void DetachPickerCallbacksAndClose()
        {
            foreach (GUIButton button in pickerButtons)
            {
                if (button == null) { continue; }
                try { button.OnClicked = null; } catch { }
            }
            pickerButtons.Clear();

            GUIFrame oldPicker = picker;
            picker = null;
            if (oldPicker != null)
            {
                try { oldPicker.RemoveFromGUIUpdateList(true); } catch { }
                try { oldPicker.RectTransform.Parent = null; } catch { }
            }
        }

        private void StartHotkeyThread()
        {
            stopHotkeyThread = false;
            hotkeyThread = new Thread(HotkeyWorker)
            {
                IsBackground = true,
                Name = "QYZQuickNpcHotkeys"
            };
            hotkeyThread.Start();
        }

        private void StopHotkeyThread()
        {
            stopHotkeyThread = true;
            Thread thread = hotkeyThread;
            hotkeyThread = null;
            if (thread != null && thread.IsAlive)
            {
                try { thread.Join(500); } catch { }
            }
        }

        private static bool IsVirtualKeyDown(int virtualKey)
        {
            return (GetAsyncKeyState(virtualKey) & 0x8000) != 0;
        }

        private static bool IsThisProcessForeground()
        {
            IntPtr foreground = GetForegroundWindow();
            if (foreground == IntPtr.Zero) { return false; }
            GetWindowThreadProcessId(foreground, out uint foregroundProcessId);
            return foregroundProcessId == GetCurrentProcessId();
        }

        private void HotkeyWorker()
        {
            bool f6WasDown = false;
            bool f7WasDown = false;
            bool nWasDown = false;

            while (!stopHotkeyThread)
            {
                bool foreground = IsThisProcessForeground();

                bool f6Down = foreground && IsVirtualKeyDown(VkF6);
                bool f7Down = foreground && IsVirtualKeyDown(VkF7);
                bool nDown = foreground && IsVirtualKeyDown(VkN);
                bool ctrlDown = foreground && IsVirtualKeyDown(VkControl);
                bool shiftDown = foreground && IsVirtualKeyDown(VkShift);

                if (f6Down && !f6WasDown)
                {
                    Interlocked.Exchange(ref pendingPickerHotkey, 1);
                }
                if (f7Down && !f7WasDown)
                {
                    Interlocked.Exchange(ref pendingReturnHotkey, 1);
                }
                if (nDown && !nWasDown && ctrlDown && shiftDown)
                {
                    Interlocked.Exchange(ref pendingPickerHotkey, 1);
                }

                f6WasDown = f6Down;
                f7WasDown = f7Down;
                nWasDown = nDown;

                Thread.Sleep(8);
            }
        }

        private void OnPostUpdate(float deltaTime)
        {
            // Barotrauma rebuilds the GUI update list every frame. A plain GUIFrame
            // must therefore be re-added while it is meant to stay visible.
            if (picker != null)
            {
                picker.AddToGUIUpdateList(ignoreChildren: false, order: 100);
            }

            postUpdateTicks++;
            if (!postUpdateAliveReported && postUpdateTicks >= 120)
            {
                postUpdateAliveReported = true;
                console?.NewMessage(
                    "QYZ Quick NPC 0.2.9 hotkey worker active. F6 / F7 / Ctrl+Shift+N.",
                    Color.LightGreen);
            }

            triggerFilePollTicks++;
            if (triggerFilePollTicks >= 15)
            {
                triggerFilePollTicks = 0;
                try
                {
                    if (File.Exists(triggerFilePath))
                    {
                        File.Delete(triggerFilePath);
                        Interlocked.Exchange(ref pendingPickerHotkey, 1);
                        console?.NewMessage(
                            "QYZ Quick NPC: external picker trigger observed.",
                            Color.LightGreen);
                    }
                }
                catch (Exception ex)
                {
                    console?.AddWarning($"QYZ Quick NPC: trigger-file check failed ({ex.Message}).");
                }
            }

            if (Interlocked.Exchange(ref pendingPickerHotkey, 0) != 0)
            {
                console?.NewMessage("QYZ Quick NPC: picker hotkey observed.", Color.LightGreen);
                OpenPicker();
            }
            else if (Interlocked.Exchange(ref pendingReturnHotkey, 0) != 0)
            {
                console?.NewMessage("QYZ Quick NPC: return hotkey observed.", Color.LightGreen);
                ReturnToSavedPosition();
            }
        }

        private void HandleCommand(string[] args)
        {
            if (args == null || args.Length == 0)
            {
                OpenPicker();
                return;
            }

            Character player = GetLocalPlayer();
            if (!TryValidatePlayer(player, out string playerError))
            {
                Warn(playerError);
                return;
            }

            List<Character> targets = GetEligibleTargets(player);
            string query = string.Join(" ", args).Trim();

            if (string.Equals(query, "list", StringComparison.OrdinalIgnoreCase))
            {
                PrintTargets(targets);
                return;
            }

            if (int.TryParse(query, out int oneBasedIndex))
            {
                int index = oneBasedIndex - 1;
                if (index < 0 || index >= targets.Count)
                {
                    Warn($"QYZ Quick NPC: index {oneBasedIndex} is out of range (1-{targets.Count}).");
                    return;
                }
                VisitTarget(player, targets[index]);
                return;
            }

            Character match = targets.FirstOrDefault(c =>
                GetDisplayName(c).IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0);

            if (match == null)
            {
                Warn($"QYZ Quick NPC: no eligible NPC matched '{query}'.");
                return;
            }

            VisitTarget(player, match);
        }

        private void OpenPicker()
        {
            Character player = GetLocalPlayer();
            if (!TryValidatePlayer(player, out string playerError))
            {
                Warn(playerError);
                return;
            }

            if (picker != null)
            {
                DetachPickerCallbacksAndClose();
                return;
            }

            List<Character> targets = GetEligibleTargets(player);
            if (targets.Count == 0)
            {
                Warn("QYZ Quick NPC: no eligible interactive friendly NPCs found.");
                return;
            }

            pickerButtons.Clear();

            picker = new GUIFrame(
                new RectTransform(new Vector2(0.90f, 0.90f), GUI.Canvas, Anchor.Center),
                style: "GUIFrameListBox");

            GUILayoutGroup layout = new GUILayoutGroup(
                new RectTransform(new Vector2(0.97f, 0.96f), picker.RectTransform, Anchor.Center),
                isHorizontal: false,
                childAnchor: Anchor.TopCenter)
            {
                Stretch = true,
                RelativeSpacing = 0.008f
            };

            GUITextBlock title = new GUITextBlock(
                new RectTransform(new Vector2(1.0f, 0.06f), layout.RectTransform),
                (RichString)"快速访问 NPC",
                textAlignment: Alignment.CenterLeft,
                font: GUIStyle.LargeFont)
            {
                CanBeFocused = false
            };

            GUITextBlock info = new GUITextBlock(
                new RectTransform(new Vector2(1.0f, 0.06f), layout.RectTransform),
                (RichString)$"共找到 {targets.Count} 个可交互 NPC。点击后移动到 NPC 身边并使用原版交互；F7 返回原位置。",
                textAlignment: Alignment.CenterLeft,
                wrap: true)
            {
                CanBeFocused = false
            };

            GUIListBox list = new GUIListBox(
                new RectTransform(new Vector2(1.0f, 0.80f), layout.RectTransform),
                style: "GUIListBox")
            {
                ScrollBarVisible = true,
                AutoHideScrollBar = targets.Count <= 10,
                HideChildrenOutsideFrame = true,
                AllowMouseWheelScroll = true,
                ScrollBarEnabled = true
            };

            int rowHeight = GUI.IntScale(46);
            for (int i = 0; i < targets.Count; i++)
            {
                Character target = targets[i];
                string label = $"{i + 1}. {GetDisplayName(target)}    【{GetInteractionLabel(target)}】";

                GUIButton row = new GUIButton(
                    new RectTransform(new Vector2(1.0f, 0.0f), list.Content.RectTransform),
                    new RawLString(label),
                    Alignment.CenterLeft,
                    "ListBoxElement");
                pickerButtons.Add(row);

                row.RectTransform.Resize(
                    new Point(Math.Max(1, list.Content.Rect.Width), rowHeight),
                    resizeChildren: false);
                row.RectTransform.MinSize = new Point(0, rowHeight);
                row.RectTransform.MaxSize = new Point(int.MaxValue, rowHeight);
                row.RectTransform.IsFixedSize = true;

                Character capturedTarget = target;
                row.OnClicked = (_, __) =>
                {
                    if (!IsEligibleTarget(player, capturedTarget))
                    {
                        Warn("QYZ Quick NPC: target is no longer available; refreshing list.");
                        DetachPickerCallbacksAndClose();
                        OpenPicker();
                        return true;
                    }

                    DetachPickerCallbacksAndClose();
                    VisitTarget(player, capturedTarget);
                    return true;
                };
            }

            GUIButton close = new GUIButton(
                new RectTransform(new Vector2(1.0f, 0.055f), layout.RectTransform),
                new RawLString("关闭"),
                Alignment.Center,
                "GUIButton");
            pickerButtons.Add(close);
            close.OnClicked = (_, __) =>
            {
                DetachPickerCallbacksAndClose();
                return true;
            };

            list.RecalculateChildren();
            list.UpdateScrollBarSize();
            layout.Recalculate();

            // Plain GUIFrame trees are not automatically inserted into Barotrauma's
            // GUI update/draw list (GUIMessageBox did this for the old 0.2.0 picker).
            // Without this call the picker exists and handles state, but is invisible.
            picker.AddToGUIUpdateList(ignoreChildren: false, order: 100);
        }

        private List<Character> GetEligibleTargets(Character player)
        {
            return Character.CharacterList
                .Where(c => IsEligibleTarget(player, c))
                .OrderByDescending(GetPriority)
                .ThenBy(c => Vector2.DistanceSquared(player.WorldPosition, c.WorldPosition))
                .ThenBy(GetDisplayName, StringComparer.CurrentCultureIgnoreCase)
                .ToList();
        }

        private static bool IsEligibleTarget(Character player, Character target)
        {
            if (player == null || target == null || target == player) { return false; }
            if (target.Removed || !target.Enabled || target.IsDead || target.IsIncapacitated) { return false; }
            if (!target.IsHuman && !target.IsHumanoid) { return false; }

            // Never treat the player's own crew as a station quick-access target.
            if ((player.TeamID == CharacterTeamType.Team1 || player.TeamID == CharacterTeamType.Team2) &&
                target.TeamID == player.TeamID)
            {
                return false;
            }

            bool friendlyNpc = target.TeamID == CharacterTeamType.FriendlyNPC;
            bool campaignNpc = target.CampaignInteractionType != CampaignMode.InteractionType.None;
            bool conversationalNpc = target.ActiveConversation != null;

            // Reject ordinary characters before the reflection lookup. On heavily modded
            // rounds CharacterList can be large, and doing FieldInfo.GetValue for every
            // humanoid made opening the picker unnecessarily expensive.
            if (!friendlyNpc && !campaignNpc && !conversationalNpc) { return false; }

            return target.AllowCustomInteract &&
                CustomInteractField?.GetValue(target) is Action<Character, Character>;
        }

        private static int GetPriority(Character c)
        {
            int score = 0;
            if (c.CampaignInteractionType != CampaignMode.InteractionType.None) { score += 100; }

            switch (c.CampaignInteractionType)
            {
                case CampaignMode.InteractionType.Store: score += 90; break;
                case CampaignMode.InteractionType.MedicalClinic: score += 85; break;
                case CampaignMode.InteractionType.Upgrade: score += 80; break;
                case CampaignMode.InteractionType.Cargo: score += 75; break;
                case CampaignMode.InteractionType.PurchaseSub: score += 70; break;
                case CampaignMode.InteractionType.Map: score += 65; break;
                case CampaignMode.InteractionType.Crew: score += 60; break;
                case CampaignMode.InteractionType.Talk: score += 55; break;
                case CampaignMode.InteractionType.Examine: score += 50; break;
            }

            if (c.ActiveConversation != null) { score += 20; }
            if (c.ShouldShowCustomInteractText) { score += 10; }
            return score;
        }

        private bool VisitTarget(Character player, Character target)
        {
            if (!TryValidatePlayer(player, out string playerError))
            {
                Warn(playerError);
                return false;
            }
            if (!IsEligibleTarget(player, target))
            {
                Warn("QYZ Quick NPC: target is no longer a valid interactive NPC.");
                return false;
            }

            Hull targetHull = target.CurrentHull ?? Hull.FindHull(target.WorldPosition);
            if (targetHull == null)
            {
                Warn($"QYZ Quick NPC: {GetDisplayName(target)} is not in a valid hull; refusing unsafe teleport.");
                return false;
            }

            Vector2 origin = player.WorldPosition;
            Character originalFocused = player.FocusedCharacter;
            string lastFailure = "no candidate point passed native interaction checks";

            foreach (Vector2 offset in CandidateOffsets)
            {
                Vector2 candidate = target.WorldPosition + offset;
                Hull candidateHull = Hull.FindHull(candidate, targetHull, useWorldCoordinates: true, inclusive: true);
                if (candidateHull != targetHull) { continue; }

                try
                {
                    player.TeleportTo(candidate);
                    if (player.AnimController?.Collider != null)
                    {
                        player.AnimController.Collider.LinearVelocity = Vector2.Zero;
                    }

                    if (player.CurrentHull != targetHull)
                    {
                        lastFailure = "teleport landed outside target hull";
                        Restore(player, origin, originalFocused);
                        continue;
                    }

                    // Critical gate: do not bypass the game's own distance/visibility checks.
                    if (!player.CanInteractWith(target))
                    {
                        lastFailure = "native CanInteractWith rejected distance/visibility";
                        Restore(player, origin, originalFocused);
                        continue;
                    }

                    Action<Character, Character> nativeInteraction =
                        CustomInteractField?.GetValue(target) as Action<Character, Character>;

                    if (nativeInteraction == null || !target.AllowCustomInteract)
                    {
                        lastFailure = "NPC has no active native custom interaction";
                        Restore(player, origin, originalFocused);
                        continue;
                    }

                    returnPlayer = player;
                    returnWorldPosition = origin;
                    hasReturnPosition = true;

                    player.FocusedCharacter = target;

                    // Invoke the exact callback the vanilla DoInteractionUpdate path invokes
                    // for Use on an interactable character. We only do this AFTER the native
                    // distance/visibility gate succeeds at the new physical position.
                    nativeInteraction(target, player);

                    console?.NewMessage(
                        $"QYZ Quick NPC: opened {GetDisplayName(target)} [{GetInteractionLabel(target)}]. F7 returns.",
                        Color.LightGreen);
                    return true;
                }
                catch (Exception ex)
                {
                    lastFailure = ex.GetBaseException().Message;
                    Restore(player, origin, originalFocused);
                }
            }

            Restore(player, origin, originalFocused);
            Warn($"QYZ Quick NPC: could not safely access {GetDisplayName(target)} ({lastFailure}).");
            return false;
        }

        private void ReturnToSavedPosition()
        {
            Character player = GetLocalPlayer();
            if (!hasReturnPosition || returnPlayer == null)
            {
                Warn("QYZ Quick NPC: no saved return position.");
                return;
            }
            if (player == null || player != returnPlayer || player.Removed || player.IsDead)
            {
                hasReturnPosition = false;
                returnPlayer = null;
                Warn("QYZ Quick NPC: saved return position is stale.");
                return;
            }
            if (GameMain.NetworkMember is GameClient)
            {
                Warn("QYZ Quick NPC: return teleport is disabled for remote multiplayer clients.");
                return;
            }

            player.TeleportTo(returnWorldPosition);
            if (player.AnimController?.Collider != null)
            {
                player.AnimController.Collider.LinearVelocity = Vector2.Zero;
            }
            hasReturnPosition = false;
            returnPlayer = null;
            console?.NewMessage("QYZ Quick NPC: returned to saved position.", Color.LightGreen);
        }

        private static void Restore(Character player, Vector2 origin, Character originalFocused)
        {
            try
            {
                player.TeleportTo(origin);
                if (player.AnimController?.Collider != null)
                {
                    player.AnimController.Collider.LinearVelocity = Vector2.Zero;
                }
                player.FocusedCharacter = originalFocused;
            }
            catch { }
        }

        private bool TryValidatePlayer(Character player, out string error)
        {
            if (GameMain.NetworkMember is GameClient)
            {
                error = "QYZ Quick NPC supports singleplayer/host only; remote client teleport is intentionally disabled.";
                return false;
            }
            if (player == null)
            {
                error = "QYZ Quick NPC: no local controlled character.";
                return false;
            }
            if (player.Removed || player.IsDead || player.IsIncapacitated)
            {
                error = "QYZ Quick NPC: local character cannot use quick access right now.";
                return false;
            }
            error = "";
            return true;
        }

        private static Character GetLocalPlayer() => Character.Controlled;

        private void PrintTargets(List<Character> targets)
        {
            if (targets.Count == 0)
            {
                Warn("QYZ Quick NPC: no eligible interactive NPCs found.");
                return;
            }

            console?.NewMessage($"QYZ Quick NPC targets: {targets.Count}", Color.LightGray);
            for (int i = 0; i < targets.Count; i++)
            {
                Character c = targets[i];
                console?.NewMessage(
                    $"{i + 1}. {GetDisplayName(c)} [{GetInteractionLabel(c)}]",
                    Color.LightGray);
            }
        }

        private static string GetDisplayName(Character c)
        {
            string name = c?.Info?.DisplayName;
            if (!string.IsNullOrWhiteSpace(name)) { return name; }
            return c?.SpeciesName.Value ?? "NPC";
        }

        private static string GetInteractionLabel(Character c)
        {
            if (c == null) { return "交互"; }

            switch (c.CampaignInteractionType)
            {
                case CampaignMode.InteractionType.Store: return "商店";
                case CampaignMode.InteractionType.MedicalClinic: return "医疗";
                case CampaignMode.InteractionType.Upgrade: return "潜艇升级";
                case CampaignMode.InteractionType.Cargo: return "货运";
                case CampaignMode.InteractionType.PurchaseSub: return "购买潜艇";
                case CampaignMode.InteractionType.Map: return "航线地图";
                case CampaignMode.InteractionType.Crew: return "招募船员";
                case CampaignMode.InteractionType.Talk: return "对话";
                case CampaignMode.InteractionType.Examine: return "查看";
            }

            string custom = c.CustomInteractHUDText?.ToString();
            return string.IsNullOrWhiteSpace(custom) ? "交互" : custom;
        }

        private void Warn(string message)
        {
            console?.AddWarning(message);
        }
    }
}
