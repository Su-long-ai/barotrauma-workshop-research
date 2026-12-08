extern alias Client;
using System;
using System.IO;
using System.Net;
using System.Threading;
using Xunit;
using Xunit.Abstractions;

namespace TestProject;

public sealed class QyzExternalHeadlessWitnessTests
{
    private readonly ITestOutputHelper output;

    public QyzExternalHeadlessWitnessTests(ITestOutputHelper output)
    {
        this.output = output;
    }

    [Fact]
    public void ConnectAndHoldExternalDedicatedServer()
    {
        int port = int.Parse(Environment.GetEnvironmentVariable("QYZ_EXTERNAL_PORT") ?? "27015");
        string password = Environment.GetEnvironmentVariable("QYZ_EXTERNAL_PASSWORD") ?? "";
        string readyFile = Environment.GetEnvironmentVariable("QYZ_READY_FILE")
            ?? Path.Combine(Path.GetTempPath(), "qyz-headless-ready.txt");
        string stopFile = Environment.GetEnvironmentVariable("QYZ_STOP_FILE")
            ?? Path.Combine(Path.GetTempPath(), "qyz-headless-stop.txt");
        int maxSeconds = int.Parse(Environment.GetEnvironmentVariable("QYZ_MAX_SECONDS") ?? "1200");

        Directory.CreateDirectory(Path.GetDirectoryName(readyFile)!);
        if (File.Exists(readyFile)) { File.Delete(readyFile); }

        DateTime finalDeadline = DateTime.UtcNow.AddSeconds(maxSeconds);
        HeadlessNetworkClient? client = null;
        bool everConnected = false;
        int connectionCount = 0;

        while (DateTime.UtcNow < finalDeadline && !File.Exists(stopFile))
        {
            if (client is null || !client.IsConnected)
            {
                client = new HeadlessNetworkClient(IPAddress.Loopback, port, password, output);
                DateTime connectDeadline = DateTime.UtcNow.AddSeconds(8);
                while (DateTime.UtcNow < connectDeadline && !client.IsConnected && !File.Exists(stopFile))
                {
                    client.Update();
                    Thread.Sleep(17);
                }

                if (client.IsConnected)
                {
                    everConnected = true;
                    connectionCount++;
                    string line = $"{DateTime.UtcNow:O} connection={connectionCount} port={port}";
                    File.AppendAllText(readyFile, line + Environment.NewLine);
                    output.WriteLine("[QYZ HEADLESS] " + line);
                }
                else
                {
                    client = null;
                    Thread.Sleep(350);
                }
            }
            else
            {
                client.Update();
                Thread.Sleep(17);
            }
        }

        Assert.True(everConnected, "Official HeadlessNetworkClient never connected to external dedicated server.");
        Assert.True(File.Exists(stopFile), $"Stop file was not observed within {maxSeconds}s.");
        output.WriteLine($"[QYZ HEADLESS] complete connections={connectionCount}");
    }
}
