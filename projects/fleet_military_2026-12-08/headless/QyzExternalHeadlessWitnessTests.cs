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
        string traceFile = Environment.GetEnvironmentVariable("QYZ_TRACE_FILE")
            ?? Path.Combine(Path.GetTempPath(), "qyz-headless-trace.txt");
        int maxSeconds = int.Parse(Environment.GetEnvironmentVariable("QYZ_MAX_SECONDS") ?? "1200");

        Directory.CreateDirectory(Path.GetDirectoryName(readyFile)!);
        Directory.CreateDirectory(Path.GetDirectoryName(traceFile)!);
        if (File.Exists(readyFile)) { File.Delete(readyFile); }
        if (File.Exists(traceFile)) { File.Delete(traceFile); }
        void Trace(string line)
        {
            string row = $"{DateTime.UtcNow:O} {line}";
            File.AppendAllText(traceFile, row + Environment.NewLine);
            output.WriteLine("[QYZ HEADLESS TRACE] " + row);
        }
        Trace($"START port={port} ready={readyFile} stop={stopFile} pid={Environment.ProcessId}");

        DateTime finalDeadline = DateTime.UtcNow.AddSeconds(maxSeconds);
        HeadlessNetworkClient? client = null;
        bool everConnected = false;
        int connectionCount = 0;

        while (DateTime.UtcNow < finalDeadline && !File.Exists(stopFile))
        {
            if (client is null || !client.IsConnected)
            {
                try
                {
                    Trace($"ATTEMPT next={connectionCount + 1} endpoint=127.0.0.1:{port}");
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
                        Trace($"CONNECTED count={connectionCount}");
                    }
                    else
                    {
                        Trace("ATTEMPT_TIMEOUT");
                        client = null;
                        Thread.Sleep(350);
                    }
                }
                catch (Exception ex)
                {
                    Trace("ATTEMPT_EXCEPTION " + ex);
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

        Trace($"STOP observed={File.Exists(stopFile)} everConnected={everConnected} connections={connectionCount}");
        Assert.True(everConnected, "Official HeadlessNetworkClient never connected to external dedicated server.");
        Assert.True(File.Exists(stopFile), $"Stop file was not observed within {maxSeconds}s.");
        output.WriteLine($"[QYZ HEADLESS] complete connections={connectionCount}");
    }
}
