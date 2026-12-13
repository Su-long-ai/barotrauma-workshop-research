using System;
using System.Linq;
using System.Reflection;

namespace QuickBuyAllMod
{
    internal static class LuaCsHookReflectionPolicy
    {
        public static MethodInfo FindIdentifiedAddMethod(Type hookType)
        {
            if (hookType == null) { return null; }

            const BindingFlags flags =
                BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

            return hookType.GetMethods(flags)
                .FirstOrDefault(method =>
                {
                    if (!string.Equals(method.Name, "Add", StringComparison.Ordinal))
                    {
                        return false;
                    }

                    ParameterInfo[] p = method.GetParameters();
                    if (p.Length != 3 && p.Length != 4) { return false; }

                    if (p[0].ParameterType != typeof(string) ||
                        p[1].ParameterType != typeof(string) ||
                        !typeof(Delegate).IsAssignableFrom(p[2].ParameterType))
                    {
                        return false;
                    }

                    // Current LuaCs exposes Add(name, identifier, func, owner = null).
                    // Older/test surfaces may expose the same identified form without owner.
                    if (p.Length == 4 &&
                        p[3].ParameterType.IsValueType &&
                        Nullable.GetUnderlyingType(p[3].ParameterType) == null &&
                        !p[3].HasDefaultValue)
                    {
                        return false;
                    }

                    return true;
                });
        }

        public static object[] BuildIdentifiedAddArguments(
            MethodInfo add,
            string eventName,
            string hookId,
            Delegate callback)
        {
            if (add == null) { throw new ArgumentNullException(nameof(add)); }
            if (callback == null) { throw new ArgumentNullException(nameof(callback)); }

            ParameterInfo[] p = add.GetParameters();
            if (p.Length == 3)
            {
                return new object[] { eventName, hookId, callback };
            }
            if (p.Length == 4)
            {
                return new object[] { eventName, hookId, callback, null };
            }

            throw new ArgumentException(
                "LuaCs identified Hook.Add must have three or four parameters.",
                nameof(add));
        }
    }
}
