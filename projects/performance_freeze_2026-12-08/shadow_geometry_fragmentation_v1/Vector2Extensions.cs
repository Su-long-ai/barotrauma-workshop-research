namespace ShadowCulling;
internal static class Vector2Extensions
{
    public static float CrossProduct(in this Vector2 a, in Vector2 b)
        => a.X * b.Y - a.Y * b.X;
}
