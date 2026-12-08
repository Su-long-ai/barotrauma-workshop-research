using System.Diagnostics;
using System.Text.Json;
using ShadowCulling;

static class Program
{
    private sealed record Row(
        int ShadowCount,
        int FinalFragments,
        int MaxFragments,
        long ClipCalls,
        long ClipOutputs,
        double ElapsedMs,
        float MinOriginalEdge,
        float NearRadius,
        float FarRadius);

    static Shadow MakeExtended(float radius, double a0, double a1, out float originalEdgeLength)
    {
        var raw1 = new Vector2((float)(radius * Math.Cos(a0)), (float)(radius * Math.Sin(a0)));
        var raw2 = new Vector2((float)(radius * Math.Cos(a1)), (float)(radius * Math.Sin(a1)));
        var delta = raw2 - raw1;
        originalEdgeLength = delta.Length();
        var unit = Vector2.Normalize(delta);
        // Mirrors CollectVisibleShadows: extend the source hull edge by one
        // world unit at each endpoint before constructing the Shadow.
        return new Shadow(null!, Vector2.Zero, raw1 - unit, raw2 + unit);
    }

    static int Apply(List<Segment> segments, in Shadow shadow, ref long calls, ref long outputs)
    {
        var next = new List<Segment>(segments.Count + 2);
        Span<Segment> clips = stackalloc Segment[3];
        foreach (var segment in segments)
        {
            calls++;
            int count = segment.ClipFrom(shadow, clips);
            outputs += count;
            for (int i = 0; i < count; i++) { next.Add(clips[i]); }
        }
        segments.Clear();
        segments.AddRange(next);
        return segments.Count;
    }

    static void Main()
    {
        const double span = Math.PI * 2.0 / 3.0;
        const float nearRadius = 2608f;
        const float farRadius = 13038f;
        const double rawWidth = 2.0 / nearRadius;
        int[] counts = { 64, 128, 256, 512, 768, 1024 };
        var far = MakeExtended(farRadius, -span / 2, span / 2, out _);
        var rows = new List<Row>();

        foreach (int n in counts)
        {
            var segments = new List<Segment> { far.Occluder };
            var sw = Stopwatch.StartNew();
            double step = span / n;
            long calls = 0, outputs = 0;
            int maxFragments = segments.Count;
            float minOriginalEdge = float.MaxValue;

            for (int i = 0; i < n; i++)
            {
                double center = -span / 2 + (i + 0.5) * step;
                var shadow = MakeExtended(
                    nearRadius,
                    center - rawWidth / 2,
                    center + rawWidth / 2,
                    out float originalEdge);
                minOriginalEdge = Math.Min(minOriginalEdge, originalEdge);
                int current = Apply(segments, shadow, ref calls, ref outputs);
                if (current > maxFragments) { maxFragments = current; }
            }

            sw.Stop();
            var row = new Row(
                n, segments.Count, maxFragments, calls, outputs,
                sw.Elapsed.TotalMilliseconds, minOriginalEdge, nearRadius, farRadius);
            rows.Add(row);
            Console.WriteLine(
                $"n={n},fragments={row.FinalFragments},clip_calls={row.ClipCalls},clip_outputs={row.ClipOutputs},min_original_edge={row.MinOriginalEdge:F3},elapsed_ms={row.ElapsedMs:F3}");
        }

        Directory.CreateDirectory("results");
        var report = new
        {
            SchemaVersion = 1,
            Test = "single-farthest-shadow-fragmentation",
            SourceMethod = "ShadowCulling.Segment.ClipFrom (exact extracted 3.2.3 source)",
            Runtime = Environment.Version.ToString(),
            RuntimeDescription = System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription,
            ShadowCountIncludes = "near occluders only; plus one farthest occluder",
            Scenario = new
            {
                AngularSpanDegrees = 120.0,
                NearRadius = nearRadius,
                FarRadius = farRadius,
                NearOriginalEdgeLength = 2.0,
                EndpointExtensionPerSide = 1.0,
                NearShadowCoveragePerCellAtN1024 = 0.75,
                NearIntervalsDisjoint = true
            },
            Rows = rows
        };
        File.WriteAllText("results/latest.json", JsonSerializer.Serialize(report, new JsonSerializerOptions { WriteIndented = true }));
    }
}
