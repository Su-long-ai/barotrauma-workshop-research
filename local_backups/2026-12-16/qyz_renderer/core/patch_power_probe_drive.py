from pathlib import Path

p=Path(r"D:\cpod\qyz_renderer\power_probe_mod\CSharp\Server\PowerProbePlugin.cs")
s=p.read_text(encoding="utf-8")

needle='''            DebugConsole.Commands.Add(new DebugConsole.Command(
                "qyzreactorstate",
                "Set a main-sub reactor power state: qyzreactorstate <0|1> [reactor1|singularityreactor].",
                args => SetReactorState(args)));
'''
insert=needle+'''            DebugConsole.Commands.Add(new DebugConsole.Command(
                "qyzdrive",
                "Drive through the real primary navigation terminal: qyzdrive <x -100..100> <y -100..100>.",
                args => SetDrive(args)));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                "qyzdrivestatus",
                "Print real submarine velocity plus helm/engine/ballast runtime state.",
                _ => PrintDriveStatus()));
'''
if '"qyzdrive"' not in s:
    if needle not in s:
        raise SystemExit("initialize insert point not found")
    s=s.replace(needle,insert,1)

needle2='''        private static void SetReactorState(string[] args)
        {
'''
methods=r'''        private static Item? PrimaryHelmItem()
        {
            var helms = MainItems
                .Where(i => i.GetComponent<Steering>() != null)
                .OrderBy(i => i.Position.X)
                .ToList();

            Item? tagged = helms.FirstOrDefault(i =>
                (i.Tags ?? string.Empty)
                    .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
                    .Any(t => string.Equals(t, "primarynavterminal", StringComparison.OrdinalIgnoreCase)));
            return tagged ?? helms.FirstOrDefault();
        }

        private static void SetDrive(string[] args)
        {
            float x = 100f;
            float y = 0f;
            if (args.Length >= 1 &&
                float.TryParse(args[0], NumberStyles.Float, CultureInfo.InvariantCulture, out float parsedX))
            {
                x = Math.Clamp(parsedX, -100f, 100f);
            }
            if (args.Length >= 2 &&
                float.TryParse(args[1], NumberStyles.Float, CultureInfo.InvariantCulture, out float parsedY))
            {
                y = Math.Clamp(parsedY, -100f, 100f);
            }

            Item? helmItem = PrimaryHelmItem();
            Steering? steering = helmItem?.GetComponent<Steering>();
            Connection? velocityIn = helmItem?.Connections?.FirstOrDefault(c => c.Name == "velocity_in");
            if (helmItem is null || steering is null || velocityIn is null)
            {
                LuaCsLogger.Log($"{Prefix} DRIVE_FAIL helm={(helmItem is null ? "missing" : helmItem.ID.ToString())} velocity_in={(velocityIn is null ? "missing" : "ok")}");
                return;
            }

            // Steering.ReceiveSignal flips the Y component, so send -y to make
            // command coordinates match Steering.TargetVelocity coordinates.
            steering.ReceiveSignal(
                new Signal(
                    x.ToString(CultureInfo.InvariantCulture) + "," +
                    (-y).ToString(CultureInfo.InvariantCulture)),
                velocityIn);

            var sub = Submarine.MainSub;
            LuaCsLogger.Log(
                $"{Prefix} DRIVE_SET helmRuntimeId={helmItem.ID} pos={Pos(helmItem)} " +
                $"input={x:F1},{y:F1} target={steering.TargetVelocity.X:F2},{steering.TargetVelocity.Y:F2} " +
                $"subVelocity={(sub?.Velocity.X ?? 0f):F4},{(sub?.Velocity.Y ?? 0f):F4}");
        }

        private static void PrintDriveStatus()
        {
            var sub = Submarine.MainSub;
            if (sub is null)
            {
                LuaCsLogger.Log($"{Prefix} DRIVE_STATUS_FAIL no_main_sub");
                return;
            }

            Item? helmItem = PrimaryHelmItem();
            Steering? steering = helmItem?.GetComponent<Steering>();

            var engines = MainItems
                .Where(i => i.GetComponent<Engine>() != null)
                .OrderBy(i => i.Position.X)
                .ToList();
            var ballast = MainItems
                .Where(i => i.GetComponent<Pump>() != null &&
                    (i.Tags ?? string.Empty)
                        .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
                        .Any(t => string.Equals(t, "ballast", StringComparison.OrdinalIgnoreCase)))
                .OrderBy(i => i.Position.X)
                .ToList();

            LuaCsLogger.Log(
                $"{Prefix} DRIVE_STATUS subPos={sub.WorldPosition.X:F2},{sub.WorldPosition.Y:F2} " +
                $"velocity={sub.Velocity.X:F4},{sub.Velocity.Y:F4} " +
                $"helm={(helmItem?.ID.ToString() ?? "missing")} " +
                $"target={(steering is null ? "missing" : steering.TargetVelocity.X.ToString("F2", CultureInfo.InvariantCulture) + "," + steering.TargetVelocity.Y.ToString("F2", CultureInfo.InvariantCulture))} " +
                $"engines={engines.Count} ballast={ballast.Count}");

            foreach (Item item in engines)
            {
                Engine e = item.GetComponent<Engine>()!;
                LuaCsLogger.Log(
                    $"{Prefix} DRIVE_ENGINE runtimeId={item.ID} ident={Ident(item)} pos={Pos(item)} " +
                    $"force={e.Force:F2} voltage={e.Voltage:F3} relative={e.RelativeVoltage:F3}");
            }

            foreach (Item item in ballast)
            {
                Pump p = item.GetComponent<Pump>()!;
                LuaCsLogger.Log(
                    $"{Prefix} DRIVE_BALLAST runtimeId={item.ID} pos={Pos(item)} " +
                    $"target={p.TargetLevel:F3} active={p.IsActive} flow={p.FlowPercentage:F2} " +
                    $"voltage={p.Voltage:F3} relative={p.RelativeVoltage:F3}");
            }

            LuaCsLogger.Log($"{Prefix} DRIVE_STATUS_END");
        }

'''
if "private static Item? PrimaryHelmItem()" not in s:
    if needle2 not in s:
        raise SystemExit("method insert point not found")
    s=s.replace(needle2,methods+needle2,1)

old='''                c.Matches("qyzweapondebug") || c.Matches("qyzreactorstate"));
'''
new='''                c.Matches("qyzweapondebug") || c.Matches("qyzreactorstate") ||
                c.Matches("qyzdrive") || c.Matches("qyzdrivestatus"));
'''
if old in s:
    s=s.replace(old,new,1)
elif 'c.Matches("qyzdrive")' not in s:
    raise SystemExit("RemoveCommands insert point not found")

p.write_text(s,encoding="utf-8")
print("patched",p)
