using System;
using UnityEngine;

namespace DesertRun
{
    // One point-sampled foreground layer for glass, liquid, instrument panels and debris.
    internal sealed class BenchCanvas
    {
        const int W = 320, H = 180;
        readonly Color32[] pixels = new Color32[W * H];
        Texture2D texture;
        public void Clear() => Array.Clear(pixels, 0, pixels.Length);

        public Texture2D Upload()
        {
            if (texture == null)
            {
                texture = new Texture2D(W, H, TextureFormat.RGBA32, false)
                {
                    name = "Lab instruments", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp
                };
            }
            texture.SetPixels32(pixels);
            texture.Apply(false);
            return texture;
        }

        public void Release()
        {
            if (texture != null) UnityEngine.Object.Destroy(texture);
            texture = null;
        }

        public static int Tint(int a, int b, float t)
        {
            int f = Mathf.Clamp(Mathf.RoundToInt(t * 256), 0, 256);
            int red = ((a >> 16) * (256 - f) + (b >> 16) * f) >> 8;
            int green = (((a >> 8) & 255) * (256 - f) + ((b >> 8) & 255) * f) >> 8;
            int blue = ((a & 255) * (256 - f) + (b & 255) * f) >> 8;
            return red << 16 | green << 8 | blue;
        }

        static Color32 C(int rgb, byte a) => new Color32((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, a);

        void Write(int i, Color32 c)
        {
            Color32 under = pixels[i];
            if (c.a == 255 || under.a == 0) { pixels[i] = c; return; }
            int remaining = under.a * (255 - c.a) / 255, alpha = remaining + c.a;
            pixels[i] = new Color32((byte)((c.r * c.a + under.r * remaining) / alpha),
                (byte)((c.g * c.a + under.g * remaining) / alpha), (byte)((c.b * c.a + under.b * remaining) / alpha), (byte)alpha);
        }

        public void P(int x, int y, int c, byte a = 255)
        {
            if ((uint)x < W && (uint)y < H) Write(x + (H - 1 - y) * W, C(c, a));
        }

        public void Box(int x, int y, int width, int height, int color, byte alpha = 255)
        {
            int x0 = Math.Max(0, x), x1 = Math.Min(x + width, W), y1 = Math.Min(y + height, H);
            Color32 c = C(color, alpha);
            for (int j = Math.Max(0, y); j < y1; j++)
            {
                int offset = (H - j - 1) * W;
                for (int i = x0; i < x1; i++) Write(offset + i, c);
            }
        }

        public void Disc(int x, int y, int rx, int ry, int c, byte a = 255)
        {
            if (ry <= 0) { Box(x - rx, y, rx * 2 + 1, 1, c, a); return; }
            for (int j = -ry; j <= ry; j++)
            {
                int half = Mathf.RoundToInt(rx * Mathf.Sqrt(1 - (float)(j * j) / (ry * ry)));
                Box(x - half, y + j, half * 2 + 1, 1, c, a);
            }
        }

        public void Line(int x, int y, int endX, int endY, int c, int thickness = 1, byte a = 255)
        {
            int dx = endX - x, dy = endY - y;
            int size = Math.Max(1, Math.Max(Math.Abs(dx), Math.Abs(dy)));
            for (int i = 0; i <= size; i++)
            {
                int u = x + i * dx / size, v = y + i * dy / size;
                if (thickness == 1) P(u, v, c, a);
                else Box(u - thickness / 2, v - thickness / 2, thickness, thickness, c, a);
            }
        }

        public void Glow(int x, int y, int rx, int ry, int c, int power = 90)
        {
            for (int i = 7; i > 0; i--) Disc(x, y, rx * i / 7, ry * i / 7, c, (byte)(power * (8 - i) / 28));
        }
    }
}
