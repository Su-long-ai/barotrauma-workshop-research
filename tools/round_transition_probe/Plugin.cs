using System.Collections;
using System.Reflection;
using Barotrauma.Plugins;

namespace RoundTransitionProbe;

public sealed class Plugin : IBarotraumaPlugin
{
    private CancellationTokenSource? cancellation;
    private Task? worker;
    private static readonly object fileLock = new();

    public void Initialize()
    {
        cancellation = new CancellationTokenSource();
        Mark("PLUGIN_INIT");
        worker = Task.Run(() => RunAsync(cancellation.Token));
    }

    public void OnLoadCompleted() => Mark("LOAD_COMPLETED");

    public void PreInitPatching() => Mark("PRE_INIT_PATCHING");

    public void Dispose()
    {
        try { cancellation?.Cancel(); } catch { }
        Mark("PLUGIN_DISPOSE");
    }

    private static async Task RunAsync(CancellationToken token)
    {
        try
        {
            await Task.Delay(TimeSpan.FromSeconds(12), token);
            Mark("BEFORE_FIRST_START");
            EnqueueCommand("startgame");

            if (!await WaitForRoundState(expectedRunning: true, TimeSpan.FromSeconds(90), token))
            {
                Mark("FIRST_START_TIMEOUT");
                return;
            }
            Mark("FIRST_ROUND_RUNNING");

            await Task.Delay(TimeSpan.FromSeconds(8), token);
            Mark("BEFORE_FIRST_END");
            EnqueueCommand("end");

            if (!await WaitForRoundState(expectedRunning: false, TimeSpan.FromSeconds(60), token))
            {
                Mark("FIRST_END_TIMEOUT");
                return;
            }
            Mark("FIRST_ROUND_ENDED");

            await Task.Delay(TimeSpan.FromSeconds(5), token);
            Mark("BEFORE_SECOND_START");
            EnqueueCommand("startgame");

            if (!await WaitForRoundState(expectedRunning: true, TimeSpan.FromSeconds(90), token))
            {
                Mark("SECOND_START_TIMEOUT");
                return;
            }
            Mark("SECOND_ROUND_RUNNING");

            await Task.Delay(TimeSpan.FromSeconds(8), token);
            Mark("BEFORE_SECOND_END");
            EnqueueCommand("end");

            if (!await WaitForRoundState(expectedRunning: false, TimeSpan.FromSeconds(60), token))
            {
                Mark("SECOND_END_TIMEOUT");
                return;
            }
            Mark("SECOND_ROUND_ENDED");
            Mark("PROBE_COMPLETE");
        }
        catch (OperationCanceledException)
        {
            Mark("PROBE_CANCELLED");
        }
        catch (Exception ex)
        {
            Mark("PROBE_EXCEPTION:" + ex.GetType().FullName + ":" + ex.Message);
        }
    }

    private static async Task<bool> WaitForRoundState(bool expectedRunning, TimeSpan timeout, CancellationToken token)
    {
        DateTime deadline = DateTime.UtcNow + timeout;
        while (DateTime.UtcNow < deadline)
        {
            token.ThrowIfCancellationRequested();
            bool? state = TryGetRoundRunning();
            if (state == expectedRunning) { return true; }
            await Task.Delay(500, token);
        }
        return false;
    }

    private static bool? TryGetRoundRunning()
    {
        Assembly game = typeof(IBarotraumaPlugin).Assembly;
        Type? gameMain = game.GetType("Barotrauma.GameMain");
        if (gameMain is null) { return null; }

        object? session =
            gameMain.GetField("GameSession", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static)?.GetValue(null)
            ?? gameMain.GetProperty("GameSession", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static)?.GetValue(null);
        if (session is null) { return false; }

        PropertyInfo? isRunning = session.GetType().GetProperty("IsRunning", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
        object? value = isRunning?.GetValue(session);
        return value is bool b ? b : null;
    }

    private static void EnqueueCommand(string command)
    {
        Assembly game = typeof(IBarotraumaPlugin).Assembly;
        Type debugConsole = game.GetType("Barotrauma.DebugConsole")
            ?? throw new InvalidOperationException("Barotrauma.DebugConsole type not found");
        FieldInfo field = debugConsole.GetField("QueuedCommands", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static)
            ?? throw new InvalidOperationException("DebugConsole.QueuedCommands field not found");
        object queue = field.GetValue(null)
            ?? throw new InvalidOperationException("DebugConsole.QueuedCommands is null");

        lock (queue)
        {
            if (queue is IList list)
            {
                list.Add(command);
            }
            else
            {
                MethodInfo add = queue.GetType().GetMethod("Add", new[] { typeof(string) })
                    ?? throw new InvalidOperationException("QueuedCommands.Add(string) not found");
                add.Invoke(queue, new object[] { command });
            }
        }
        Mark("QUEUED:" + command);
    }

    private static void Mark(string marker)
    {
        string line = $"{DateTime.UtcNow:O} ROUND_PROBE {marker}";
        Console.WriteLine(line);
        try
        {
            lock (fileLock)
            {
                File.AppendAllText(Path.Combine(AppContext.BaseDirectory, "round_probe_markers.log"), line + Environment.NewLine);
            }
        }
        catch
        {
            // stdout remains the primary evidence channel.
        }
    }
}
