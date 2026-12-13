using System;
using System.Reflection;
using QuickBuyAllMod;

internal static class LuaCsHookReflectionAcceptance
{
    private delegate object FakeLuaCsFunc(params object[] args);

    private sealed class IdentifiedThree
    {
        public void Add(string name, string identifier, FakeLuaCsFunc func) { }
    }

    private sealed class IdentifiedFour
    {
        public void Add(string name, string identifier, FakeLuaCsFunc func, object owner = null) { }
    }

    private sealed class WrongThree
    {
        public void Add(string name, FakeLuaCsFunc func, object owner = null) { }
    }

    private static object Callback(object[] args) => null;

    private static int Main()
    {
        int passed = 0;
        int failed = 0;

        void Check(string name, bool ok)
        {
            Console.WriteLine((ok ? "PASS " : "FAIL ") + name);
            if (ok) passed++; else failed++;
        }

        MethodInfo add3 = LuaCsHookReflectionPolicy.FindIdentifiedAddMethod(typeof(IdentifiedThree));
        Check("identified three-argument Hook.Add selected",
            add3 != null && add3.GetParameters().Length == 3);

        MethodInfo add4 = LuaCsHookReflectionPolicy.FindIdentifiedAddMethod(typeof(IdentifiedFour));
        Check("current four-argument Hook.Add selected",
            add4 != null && add4.GetParameters().Length == 4);

        Check("non-identified three-argument overload rejected",
            LuaCsHookReflectionPolicy.FindIdentifiedAddMethod(typeof(WrongThree)) == null);

        FakeLuaCsFunc callback = Callback;
        object[] args3 = LuaCsHookReflectionPolicy.BuildIdentifiedAddArguments(
            add3, "roundEnd", "qyz.test", callback);
        Check("three-argument invocation shape",
            args3.Length == 3 &&
            Equals(args3[0], "roundEnd") &&
            Equals(args3[1], "qyz.test") &&
            ReferenceEquals(args3[2], callback));

        object[] args4 = LuaCsHookReflectionPolicy.BuildIdentifiedAddArguments(
            add4, "roundEnd", "qyz.test", callback);
        Check("four-argument invocation supplies null owner",
            args4.Length == 4 &&
            Equals(args4[0], "roundEnd") &&
            Equals(args4[1], "qyz.test") &&
            ReferenceEquals(args4[2], callback) &&
            args4[3] == null);

        Console.WriteLine($"RESULT {passed}/{passed + failed}");
        return failed == 0 ? 0 : 1;
    }
}
