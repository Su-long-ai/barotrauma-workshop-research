#!/usr/bin/env python3
"""Patch the pinned upstream fake client into the canonical G6 campaign witness.

This is intentionally anchor-based and fail-closed: upstream drift must stop CI
instead of silently producing a weaker client.
"""
from pathlib import Path
import argparse
import re
ap=argparse.ArgumentParser()
ap.add_argument("program", type=Path)
args=ap.parse_args()
p=args.program
s=p.read_text(encoding="utf-8")
# The upstream load client always reports campaign-save id 0, which makes
# a campaign server resend the same save every few seconds. Mirror the real
# client's campaign SyncIds acknowledgement using the values supplied in
# QUERY_STARTGAME so the protocol client behaves like a campaign client.
field_anchor="    ushort lobbyId, chatId, clientListId, eventId, inputId;"
if s.count(field_anchor) != 1:
    raise SystemExit(f"fakeclient field anchor count={s.count(field_anchor)}")
s=s.replace(field_anchor,field_anchor+"\n    ushort campaignSaveId; byte campaignId; readonly List<ushort> campaignUpdateIds = new List<ushort>();\n    readonly Dictionary<byte, int> fileSizes = new Dictionary<byte, int>();\n    readonly Dictionary<byte, int> fileExpected = new Dictionary<byte, int>();\n    DateTime nextCharacterInfoSend = DateTime.MinValue;\n    string g6ControlFile => Path.Combine(Environment.GetEnvironmentVariable(\"BARO_DIR\") ?? Directory.GetCurrentDirectory(), \"qyz_g6_manage_round.flag\");")

send_anchor="    void SendLobby()"
if s.count(send_anchor) != 1:
    raise SystemExit(f"fakeclient SendLobby anchor count={s.count(send_anchor)}")
helper=[
    "    void SendCampaignSelection(ushort currentLoc, ushort selectedLoc, byte missionIndex)",
    "    {",
    "        IWriteMessage req = new WriteOnlyMessage();",
    "        req.WriteByte((byte)ClientPacketHeader.SERVER_COMMAND);",
    "        req.WriteUInt16((UInt16)ClientPermissions.ManageCampaign);",
    "        req.WriteUInt16(currentLoc);",
    "        req.WriteUInt16(selectedLoc);",
    "        req.WriteUInt16(UInt16.MaxValue); // no debug teleport",
    "        if (missionIndex == Byte.MaxValue) { req.WriteByte(0); } else { req.WriteByte(1); req.WriteByte(missionIndex); } // selected missions",
    "        req.WriteBoolean(false); // hull repairs",
    "        req.WriteBoolean(false); // item repairs",
    "        req.WriteBoolean(false); // lost shuttles",
    "        req.WriteByte(0); // buy crate stores",
    "        req.WriteByte(0); // sub-sell crate stores",
    "        req.WriteByte(0); // purchased item stores",
    "        req.WriteByte(0); // sold item stores",
    "        req.WriteUInt16(0); // purchased upgrades",
    "        req.WriteUInt16(0); // purchased item swaps",
    "        Send(req, DeliveryMethod.Reliable);",
    "        Console.WriteLine($\"[fake-g6] select_map current={currentLoc} selected={selectedLoc} mission={(missionIndex == Byte.MaxValue ? -1 : missionIndex)} name={name}\");",
    "    }",
    "",
    "    void SendManageRoundStart()",
    "    {"
    "        IWriteMessage req = new WriteOnlyMessage();",
    "        req.WriteByte((byte)ClientPacketHeader.SERVER_COMMAND);",
    "        req.WriteUInt16((UInt16)ClientPermissions.ManageRound);",
    "        req.WriteBoolean(false); // round start / campaign level transition request",
    "        req.WriteBoolean(false); // continueCampaign",
    "        Send(req, DeliveryMethod.Reliable);",
    "        Console.WriteLine($\"[fake-g6] manage_round_start name={name}\");",
    "    }",
    "",
    "    void PollG6Control()",
    "    {",
    "        if (!File.Exists(g6ControlFile)) return;",
    "        string command = \"\";",
    "        try { command = File.ReadAllText(g6ControlFile).Trim(); } catch { }",
    "        try { File.Delete(g6ControlFile); } catch { }",
    "        if (command.StartsWith(\"select:\", StringComparison.OrdinalIgnoreCase))",
    "        {",
    "            string[] parts = command.Split(\":\");",
    "            if ((parts.Length == 3 || parts.Length == 4) && UInt16.TryParse(parts[1], out ushort currentLoc) && UInt16.TryParse(parts[2], out ushort selectedLoc))",
    "            {",
    "                byte missionIndex = Byte.MaxValue;",
    "                if (parts.Length == 4 && (!Int32.TryParse(parts[3], out int parsedMission) || parsedMission < 0 || parsedMission > 254))",
    "                {",
    "                    Console.WriteLine($\"[fake-g6] invalid_mission_index command={command}\");",
    "                    return;",
    "                }",
    "                if (parts.Length == 4) missionIndex = (byte)Int32.Parse(parts[3]);",
    "                SendCampaignSelection(currentLoc, selectedLoc, missionIndex);",
    "                return;",
    "            }",
    "            Console.WriteLine($\"[fake-g6] invalid_control command={command}\");",
    "            return;",
    "        }",
    "        SendManageRoundStart();",
    "    }",
    "",
    "    void SendCharacterInfo()", 
    "    {",
    "        // Match the real client's SendSpectateStatus path: this is enough for",
    "        // StartGame to include the client; the server creates default CharacterInfo",
    "        // and assigns a legal job when no full CharacterInfo was supplied.",
    "        IWriteMessage info = new WriteOnlyMessage();",
    "        info.WriteByte((byte)ClientPacketHeader.UPDATE_CHARACTERINFO);",
    "        info.WriteBoolean(false); // SpectateOnly",
    "        info.WriteBoolean(false); // CampaignCharacterDiscarded",
    "        info.WriteBoolean(false); // no full CharacterInfo",
    "        info.WritePadBits();",
    "        Send(info, DeliveryMethod.Reliable);",
    "    }",
    "",
    "    void SendFileAck(byte id, int expecting, int lastSeen, bool reliable)",
    "    {",
    "        IWriteMessage ack = new WriteOnlyMessage();",
    "        ack.WriteByte((byte)ClientPacketHeader.FILE_REQUEST);",
    "        ack.WriteByte((byte)FileTransferMessageType.Data);",
    "        ack.WriteByte(id);",
    "        ack.WriteInt32(expecting);",
    "        ack.WriteInt32(lastSeen);",
    "        Send(ack, reliable ? DeliveryMethod.Reliable : DeliveryMethod.Unreliable);",
    "    }",
    "",
    "    void ReadFileTransfer(IReadMessage msg)",
    "    {",
    "        FileTransferMessageType type = (FileTransferMessageType)msg.ReadByte();",
    "        if (type == FileTransferMessageType.Initiate)",
    "        {",
    "            byte id = msg.ReadByte();",
    "            msg.ReadByte(); // FileTransferType",
    "            int size = msg.ReadInt32();",
    "            msg.ReadString(); // file name",
    "            if (!fileSizes.ContainsKey(id)) fileSizes[id] = size;",
    "            if (!fileExpected.ContainsKey(id)) fileExpected[id] = 0;",
    "            SendFileAck(id, fileExpected[id], fileExpected[id], true);",
    "            return;",
    "        }",
    "        if (type == FileTransferMessageType.Data)",
    "        {",
    "            byte id = msg.ReadByte();",
    "            int offset = msg.ReadInt32();",
    "            int len = msg.ReadUInt16();",
    "            msg.ReadBytes(len);",
    "            int expecting = fileExpected.TryGetValue(id, out int cur) ? cur : 0;",
    "            if (offset == expecting) expecting += len;",
    "            fileExpected[id] = expecting;",
    "            int size = fileSizes.TryGetValue(id, out int knownSize) ? knownSize : expecting;",
    "            SendFileAck(id, expecting, offset, expecting >= size);",
    "            return;",
    "        }",
    "        if (type == FileTransferMessageType.Cancel)",
    "        {",
    "            byte id = msg.ReadByte();",
    "            fileSizes.Remove(id);",
    "            fileExpected.Remove(id);",
    "        }",
    "    }",
    "",
    "    void WriteCampaignAck(IWriteMessage outmsg)",
    "    {",
    "        if (campaignSaveId == 0) { outmsg.WriteUInt16(0); return; }",
    "        outmsg.WriteUInt16(campaignSaveId);",
    "        outmsg.WriteByte(campaignId);",
    "        foreach (ushort id in campaignUpdateIds) outmsg.WriteUInt16(id);",
    "        outmsg.WriteBoolean(false); // CampaignCharacterDiscarded",
    "    }",
    "",
]
s=s.replace(send_anchor,"\n".join(helper)+send_anchor)
lobby_body_anchor="    void SendLobby()\n    {"
if s.count(lobby_body_anchor) != 1:
    raise SystemExit(f"fakeclient SendLobby body anchor count={s.count(lobby_body_anchor)}")
s=s.replace(lobby_body_anchor,lobby_body_anchor+"\n        if (DateTime.UtcNow >= nextCharacterInfoSend) { SendCharacterInfo(); nextCharacterInfoSend = DateTime.UtcNow.AddSeconds(1); }")
campaign_ack_pattern=r"(?m)^(?P<indent>\s*)outmsg\.WriteUInt16\(0\);\s*// no campaign save\s*$"
s,n=re.subn(campaign_ack_pattern,r"\g<indent>WriteCampaignAck(outmsg);",s)
if n != 2:
    raise SystemExit(f"fakeclient campaign ack anchor count={n}")

anchor="            case ServerPacketHeader.STARTGAME:"
if s.count(anchor) != 1:
    raise SystemExit(f"fakeclient STARTGAME anchor count={s.count(anchor)}")
block=[
    "            case ServerPacketHeader.FILE_TRANSFER:",
    "                ReadFileTransfer(msg);",
    "                break;",
    "            case ServerPacketHeader.QUERY_STARTGAME:",
    "                // Consume the same campaign identity fields as the real client.",
    "                msg.ReadString(); // sub name",
    "                msg.ReadString(); // sub hash",
    "                bool hasEnemySub = msg.ReadBoolean();",
    "                if (hasEnemySub) { msg.ReadString(); msg.ReadString(); }",
    "                msg.ReadBoolean(); // using shuttle",
    "                msg.ReadString();  // shuttle name",
    "                msg.ReadString();  // shuttle hash",
    "                campaignId = msg.ReadByte();",
    "                campaignSaveId = msg.ReadUInt16();",
    "                campaignUpdateIds.Clear();",
    "                foreach (MultiPlayerCampaign.NetFlags flag in Enum.GetValues(typeof(MultiPlayerCampaign.NetFlags)))",
    "                    campaignUpdateIds.Add(msg.ReadUInt16());",
    "                // G6 control: ready, non-AFK, non-spectating; server assigns normal character.",
    "                IWriteMessage ready = new WriteOnlyMessage();",
    "                ready.WriteByte((byte)ClientPacketHeader.RESPONSE_STARTGAME);",
    "                ready.WriteBoolean(true);  // ReadyToStart",
    "                ready.WriteBoolean(false); // AFK",
    "                ready.WriteBoolean(false); // Spectating",
    "                ready.WriteBoolean(false); // CampaignCharacterDiscarded",
    "                ready.WriteBoolean(false); // CharacterInfo already supplied in lobby",
    "                ready.WritePadBits();",
    "                Send(ready, DeliveryMethod.Reliable);",
    "                break;",
]
s=s.replace(anchor,"\n".join(block)+"\n"+anchor)
tick_anchor="        if (finalized) SendIngame(); else SendLobby();"
if s.count(tick_anchor) != 1:
    raise SystemExit(f"fakeclient tick anchor count={s.count(tick_anchor)}")
s=s.replace(tick_anchor,"        PollG6Control();\n"+tick_anchor)
p.write_text(s,encoding="utf-8")
