using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.Networking;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

[assembly: AssemblyTitle("QYZ Quick NPC Runtime")]
[assembly: AssemblyProduct("QYZ Quick NPC Runtime")]
[assembly: AssemblyCompany("QYZ")]
[assembly: AssemblyVersion("0.2.1.0")]
[assembly: AssemblyFileVersion("0.2.1.0")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QYZQuickNpcMod
{
    public sealed class QuickNpcPlugin : IBarotraumaPlugin
    {
        private const Keys PickerKey = Keys.F6;
        private const Keys ReturnKey = Keys.F7;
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
        private GUIMessageBox picker;
        private readonly List<GUIButton> pickerButtons = new List<GUIButton>();
        private float keyCooldown;

        private Character returnPlayer;
        private Vector2 returnWorldPosition;
        private bool hasReturnPosition;

        public void Init()
        {
            console = PluginServiceProvider.GetService<IDebugConsole>();
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();
            hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);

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
                "QYZ Quick NPC Runtime 0.2.1 loaded. F6 = NPC picker, F7 = return.",
                Color.LightGreen);
        }

        public void OnContentLoaded() { }

        public void Dispose()
        {
            // Hot-reload hygiene: GUI buttons live in Barotrauma's default assembly
            // and their OnClicked delegates can otherwise keep this collectible
            // Runtime AssemblyLoadContext alive after PluginLoader.UnloadPlugin.
            DetachPickerCallbacksAndClose();

            try { hooks?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }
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

            GUIMessageBox oldPicker = picker;
            picker = null;
            try { oldPicker?.Close(); } catch { }
        }

        private void OnPreUpdate(float deltaTime)
        {
            keyCooldown = Math.Max(0f, keyCooldown - Math.Max(0f, deltaTime));
            if (keyCooldown > 0f) { return; }

            if (PlayerInput.KeyHit(PickerKey))
            {
                keyCooldown = 0.20f;
                OpenPicker();
            }
            else if (PlayerInput.KeyHit(ReturnKey))
            {
                keyCooldown = 0.20f;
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

            if (picker != null && !picker.Closed)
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

            picker = new GUIMessageBox(
                (RichString)"快速访问 NPC",
                (RichString)"",
                new LocalizedString[] { new RawLString("关闭") },
                relativeSize: new Vector2(0.46f, 0.72f),
                minSize: new Point(520, 430),
                textAlignment: Alignment.TopLeft,
                type: GUIMessageBox.Type.InGame,
                hideCloseButton: false);

            GUIMessageBox currentPicker = picker;
            pickerButtons.Clear();
            pickerButtons.Add(currentPicker.Buttons[0]);
            currentPicker.Buttons[0].OnClicked = (_, __) =>
            {
                try { currentPicker.Close(); } catch { }
                if (picker == currentPicker) { picker = null; }
                return true;
            };

            SetupNpcList(currentPicker, player, targets);
        }

        private void SetupNpcList(GUIMessageBox box, Character player, List<Character> targets)
        {
            if (box?.Content == null) { return; }

            box.Content.Recalculate();

            int contentTop = box.Content.Rect.Y;
            int headerBottom = box.Header?.Rect.Bottom ?? contentTop;
            int listTop = headerBottom - contentTop;
            int listBottom = box.Content.Rect.Height;

            if (box.Buttons.Count > 0)
            {
                RectTransform buttonContainer = box.Buttons[0].RectTransform.Parent;
                if (buttonContainer != null)
                {
                    listBottom = buttonContainer.Rect.Y - contentTop;
                }
            }

            int padding = GUI.IntScale(8);
            listTop += padding;
            listBottom -= padding;
            int availableHeight = Math.Max(GUI.IntScale(160), listBottom - listTop);
            int listWidth = box.Content.Rect.Width;

            GUIListBox list = new GUIListBox(
                new RectTransform(new Vector2(1.0f, 0.0f), box.Content.RectTransform, Anchor.TopCenter),
                style: null)
            {
                IgnoreLayoutGroups = true,
                ScrollBarVisible = true,
                AutoHideScrollBar = targets.Count <= 8,
                HideChildrenOutsideFrame = true,
                AllowMouseWheelScroll = true,
                ScrollBarEnabled = true
            };

            list.RectTransform.AbsoluteOffset = new Point(0, listTop);
            list.RectTransform.Resize(new Point(listWidth, availableHeight), resizeChildren: false);
            list.RectTransform.MinSize = new Point(0, availableHeight);
            list.RectTransform.MaxSize = new Point(int.MaxValue, availableHeight);
            list.RectTransform.IsFixedSize = true;
            list.UpdateDimensions();

            int infoHeight = GUI.IntScale(54);
            GUITextBlock info = new GUITextBlock(
                new RectTransform(new Vector2(1.0f, 0.0f), list.Content.RectTransform),
                (RichString)$"共找到 {targets.Count} 个可交互 NPC。点击一项后会移动到 NPC 身边并走原版交互。F7 返回原位置。",
                textAlignment: Alignment.CenterLeft,
                wrap: true)
            {
                CanBeFocused = false
            };
            info.RectTransform.Resize(new Point(Math.Max(1, list.Content.Rect.Width - padding), infoHeight), resizeChildren: false);
            info.RectTransform.MinSize = new Point(0, infoHeight);
            info.RectTransform.MaxSize = new Point(int.MaxValue, infoHeight);
            info.RectTransform.IsFixedSize = true;

            int rowHeight = GUI.IntScale(42);
            for (int i = 0; i < targets.Count; i++)
            {
                Character target = targets[i];
                string label = $"{i + 1}. {GetDisplayName(target)}    [{GetInteractionLabel(target)}]";

                GUIButton row = new GUIButton(
                    new RectTransform(new Vector2(1.0f, 0.0f), list.Content.RectTransform),
                    new RawLString(label),
                    Alignment.CenterLeft,
                    "ListBoxElement");
                pickerButtons.Add(row);

                row.RectTransform.Resize(
                    new Point(Math.Max(1, list.Content.Rect.Width - padding), rowHeight),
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
                        if (picker == box) { DetachPickerCallbacksAndClose(); }
                        else { try { box.Close(); } catch { } }
                        OpenPicker();
                        return true;
                    }

                    if (picker == box) { DetachPickerCallbacksAndClose(); }
                    else { try { box.Close(); } catch { } }
                    VisitTarget(player, capturedTarget);
                    return true;
                };
            }

            list.RecalculateChildren();
            list.UpdateScrollBarSize();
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
            bool hasNativeCustomInteraction =
                target.AllowCustomInteract &&
                CustomInteractField?.GetValue(target) is Action<Character, Character>;

            if (!hasNativeCustomInteraction) { return false; }
            return friendlyNpc || campaignNpc || conversationalNpc;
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
                error = "QYZ Quick NPC 0.1 supports singleplayer/host only; remote client teleport is intentionally disabled.";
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
            if (c == null) { return "Interact"; }
            if (c.CampaignInteractionType != CampaignMode.InteractionType.None)
            {
                return c.CampaignInteractionType.ToString();
            }

            string custom = c.CustomInteractHUDText?.ToString();
            return string.IsNullOrWhiteSpace(custom) ? "Interact" : custom;
        }

        private void Warn(string message)
        {
            console?.AddWarning(message);
        }
    }
}
