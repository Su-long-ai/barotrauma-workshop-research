using System;
using System.IO;
using System.Net;
using System.Threading;
using Xunit.Abstractions;

namespace TestProject;

internal sealed class FileOutput : ITestOutputHelper
{
    private readonly string trace;
    public FileOutput(string trace) => this.trace = trace;
    public void WriteLine(string message)
    {
        string row = $"{DateTime.UtcNow:O} {message}";
        File.AppendAllText(trace, row + Environment.NewLine);
        Console.WriteLine(row);
    }
    public void WriteLine(string format, params object[] args) => WriteLine(string.Format(format, args));
}

internal static class Program
{
    public static int Main()
    {
        int port = int.Parse(Environment.GetEnvironmentVariable("QYZ_EXTERNAL_PORT") ?? "27015");
        string password = Environment.GetEnvironmentVariable("QYZ_EXTERNAL_PASSWORD") ?? "";
        string ready = Environment.GetEnvironmentVariable("QYZ_READY_FILE") ?? Path.Combine(Path.GetTempPath(), "qyz-headless-ready.txt");
        string stop = Environment.GetEnvironmentVariable("QYZ_STOP_FILE") ?? Path.Combine(Path.GetTempPath(), "qyz-headless-stop.txt");
        string trace = Environment.GetEnvironmentVariable("QYZ_TRACE_FILE") ?? Path.Combine(Path.GetTempPath(), "qyz-headless-trace.txt");
        int maxSeconds = int.Parse(Environment.GetEnvironmentVariable("QYZ_MAX_SECONDS") ?? "1800");

        Directory.CreateDirectory(Path.GetDirectoryName(ready)!);
        Directory.CreateDirectory(Path.GetDirectoryName(trace)!);
        File.Delete(ready); File.Delete(trace);
        var output = new FileOutput(trace);
        output.WriteLine($"[QYZ HEADLESS EXEC] START pid={Environment.ProcessId} endpoint=127.0.0.1:{port}");

        DateTime deadline = DateTime.UtcNow.AddSeconds(maxSeconds);
        HeadlessNetworkClient? client = null;
        int attempts = 0, connections = 0;

        while (DateTime.UtcNow < deadline && !File.Exists(stop))
        {
            try
            {
                if (client is null || !client.IsConnected)
                {
                    attempts++;
                    output.WriteLine($"[QYZ HEADLESS EXEC] ATTEMPT {attempts}");
                    client = new HeadlessNetworkClient(IPAddress.Loopback, port, password, output);
                    DateTime connectUntil = DateTime.UtcNow.AddSeconds(8);
                    while (DateTime.UtcNow < connectUntil && !client.IsConnected && !File.Exists(stop))
                    {
                        client.Update();
                        Thread.Sleep(17);
                    }
                    if (client.IsConnected)
                    {
                        connections++;
                        string line = $"{DateTime.UtcNow:O} connection={connections} attempt={attempts} port={port}";
                        File.AppendAllText(ready, line + Environment.NewLine);
                        output.WriteLine($"[QYZ HEADLESS EXEC] CONNECTED {line}");
                    }
                    else
                    {
                        output.WriteLine($"[QYZ HEADLESS EXEC] ATTEMPT_TIMEOUT {attempts}");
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
            catch (Exception ex)
            {
                output.WriteLine($"[QYZ HEADLESS EXEC] EXCEPTION {ex}");
                client = null;
                Thread.Sleep(350);
            }
        }

        output.WriteLine($"[QYZ HEADLESS EXEC] STOP stop={File.Exists(stop)} attempts={attempts} connections={connections}");
        return connections > 0 && File.Exists(stop) ? 0 : 2;
    }
}
