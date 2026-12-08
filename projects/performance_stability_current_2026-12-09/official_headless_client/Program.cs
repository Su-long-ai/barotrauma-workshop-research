extern alias Client;
using System;
using System.Net;
using System.Threading;
using Client::Barotrauma;
using Client::Barotrauma.Networking;
using Option = Barotrauma.Option;
using TaskPool = Barotrauma.TaskPool;

namespace QyzOfficialHeadlessClient;

public static class Program
{
    public static int Main(string[] args)
    {
        if (args.Length < 2)
        {
            Console.Error.WriteLine("usage: qyz-headless HOST PORT [SECONDS]");
            return 2;
        }

        var host = IPAddress.Parse(args[0]);
        int port = int.Parse(args[1]);
        double seconds = args.Length > 2 ? double.Parse(args[2]) : 180.0;

        bool connected = false;
        bool disconnected = false;
        string disconnectReason = "";
        int messages = 0;
        string lastHeader = "";

        var callbacks = new ClientPeer.Callbacks(
            msg =>
            {
                try
                {
                    var header = (ServerPacketHeader)msg.ReadByte();
                    lastHeader = header.ToString();
                    messages++;
                    if (header == ServerPacketHeader.PING_REQUEST)
                    {
                        var response = new WriteOnlyMessage();
                        response.WriteByte((byte)ClientPacketHeader.PING_RESPONSE);
                        byte len = msg.ReadByte();
                        response.WriteByte(len);
                        for (int i = 0; i < len; i++) response.WriteByte(msg.ReadByte());
                        peer!.Send(response, DeliveryMethod.Unreliable);
                    }
                }
                catch (Exception e)
                {
                    Console.WriteLine("[qyz-headless] message error " + e);
                }
            },
            packet =>
            {
                disconnected = true;
                disconnectReason = packet.DisconnectReason + " " + packet.AdditionalInformation;
                connected = false;
                Console.WriteLine("[qyz-headless] disconnected " + disconnectReason);
            },
            () =>
            {
                connected = true;
                Console.WriteLine("[qyz-headless] initialization complete");
            });

        peer = new LidgrenClientPeer(new LidgrenEndpoint(host, port), callbacks, Option.None);
        peer.AutomaticallyAttemptedPassword = "";
        peer.Start();
        TaskPool.Update();

        var started = DateTime.UtcNow;
        var nextReport = started;
        while ((DateTime.UtcNow - started).TotalSeconds < seconds && !disconnected)
        {
            peer.Update((float)Timing.Step);
            TaskPool.Update();
            Timing.TotalTime += Timing.Step;
            if (DateTime.UtcNow >= nextReport)
            {
                Console.WriteLine(
                    $"[qyz-headless] t={(DateTime.UtcNow-started).TotalSeconds:F0} connected={connected} " +
                    $"messages={messages} last={lastHeader} disconnected={disconnected}");
                nextReport = DateTime.UtcNow.AddSeconds(5);
            }
            Thread.Sleep(17);
        }

        Console.WriteLine(
            $"[qyz-headless] RESULT connected={connected} disconnected={disconnected} " +
            $"messages={messages} last={lastHeader} reason={disconnectReason}");
        return connected && !disconnected ? 0 : 3;
    }

    private static ClientPeer? peer;
}
