using UnityEngine;
using static DesertRun.BenchCanvas;

namespace DesertRun
{
    public sealed partial class Lab
    {
        const int InkDark = 0x121D20, Coal = 0x263336, Steel = 0x577572, Brass = 0xB37748,
            Sand = 0xD4B17B, Enamel = 0x97AEA1, Light = 0xF9E8AD, Glint = 0xE2FAEF,
            Turquoise = 0x6CEAC0, AmberLight = 0xFFBB55, Red = 0xDA583C, Teal = 0x236966;

        int Crystal => Quality >= 95 ? 0x68C4FF : Quality >= 85 ? 0xC2F3ED :
            Quality >= 70 ? 0xF8F3DE : Quality >= 50 ? 0xFBE393 : Quality >= 25 ? 0xF9B952 : 0xBF7644;
        int Trim => level > 1 ? 0xDAA764 : level > 0 ? 0x66998B : Steel;
        static int Sin(float phase, int range) => Mathf.RoundToInt(Mathf.Sin(phase) * range);
        static int Cos(float phase, int range) => Mathf.RoundToInt(Mathf.Cos(phase) * range);
        static int Round(float f) => Mathf.RoundToInt(f);

        public void Release() => art.Release();

        void DrawGear()
        {
            art.Clear();
            switch (Station)
            {
                case 0: Mixer(); break;
                case 1: Regulator(); break;
                case 2: Analyzer(); break;
                case 3: Fridge(); break;
                case 4: Hammer(); break;
                case 5: Balance(); break;
            }
            float shake = Station == 4 ? Mathf.Max(0, impact - .07f) * strike * 44 : 0;
            Ink.Pic(art.Upload(), Round(shake * Mathf.Sin(clock * 108)), Round(shake * Mathf.Cos(clock * 146)), 1280, 720);
            if (Station == 2 && step == 2)
            {
                string crystal = Crystal.ToString("X6");
                Ink.Text(Quality.ToString(), 736, 288, 48, crystal, Center, true);
                Ink.Text(Grade, 736, 342, 19, crystal, Center);
            }
            if (Station == 5)
            {
                Ink.Text("A     " + left + " / 3", 440, 492, 20, Mint, Center, true);
                Ink.Text("D     " + right + " / 3", 844, 492, 20, Mint, Center, true);
                if (step == 6)
                {
                    Ink.Box(470, 110, 340, 48, Dark);
                    Ink.Text(Grade + "    " + Quality + " / 100", 640, 134, 20, Crystal.ToString("X6"), Center, true);
                }
            }
        }

        void Ground(int width)
        {
            art.Disc(163, 133, width + 15, 8, 0x120E17, 100);
            art.Disc(160, 133, width + 6, 5, 0x141418, 125);
            art.Box(162 - width, 130, 2 * width, 5, InkDark, 220);
        }

        // Painted sheet metal with rolled edges, catches and a worn lower lip.
        void Case(int x, int y, int w, int h, int color)
        {
            art.Box(x, y + 2, w, h - 4, InkDark);
            art.Box(x + 2, y, w - 4, h, InkDark);
            art.Box(x + 1, y + 2, w - 3, h - 4, Tint(color, Coal, .52f));
            art.Box(x + 2, y + 1, w - 5, h - 6, color);
            art.Box(x + 2, y + 1, w - 6, 2, Tint(color, Light, .67f));
            art.Box(x + 2, y + 3, 1, h - 8, Tint(color, Glint, .35f));
            art.Box(x + w - 5, y + 3, 2, h - 7, Tint(color, Coal, .32f));
            art.Line(x + 4, y + h - 5, x + w - 7, y + h - 5, Tint(color, Coal, .45f));
            for (int i = 0; i < w / 4; i++)
            {
                int u = x + 3 + (17 * i + h * 5) % (w - 8);
                int v = y + h - 6 - i % 3;
                art.Box(u, v, 1 + i % 2, 1, i % 2 == 0 ? Coal : Sand, 130);
            }
        }

        void Screw(int x, int y)
        {
            art.Disc(x, y, 2, 2, Coal);
            art.Disc(x, y, 1, 1, Enamel);
            art.Line(x - 1, y + 1, x + 1, y - 1, InkDark);
            art.P(x - 1, y - 1, Light);
        }

        void Vent(int x, int y, int count, int height = 6)
        {
            for (int i = 0; i < count; i++)
            {
                art.Box(x + i * 4, y + 1, 2, height, Enamel);
                art.Box(x + i * 4, y, 2, height, Coal);
            }
        }

        void Led(int x, int y, int color)
        {
            art.Disc(x, y, 3, 3, InkDark);
            art.Disc(x, y, 2, 2, color);
            art.P(x - 1, y - 1, Light);
            art.Glow(x, y, 8, 7, color, 90);
        }

        void Knob(int x, int y, float amount)
        {
            art.Disc(x, y + 1, 7, 7, InkDark);
            art.Disc(x, y, 6, 6, Enamel);
            art.Disc(x, y, 5, 5, Coal);
            art.Disc(x - 1, y, 3, 3, Steel);
            float phase = -3.8f + amount * 4.5f;
            art.Line(x, y, x + Cos(phase, 5), y + Sin(phase, 5), Light, 2);
        }

        void Plate(int x, int y)
        {
            art.Box(x + 6, y + 20, 12, 4, InkDark);
            art.Box(x + 82, y + 20, 12, 4, InkDark);
            Case(x, y, 100, 22, Trim);
            Vent(x + 31, y + 6, 9, 8);
            Knob(x + 15, y + 10, Station == 1 ? dial : progress);
            Led(x + 80, y + 10, Station == 1 && !OnTarget ? Red : Turquoise);
            Led(x + 90, y + 10, level > 0 ? AmberLight : Steel);
            art.Box(x + 7, y - 3, 86, 4, InkDark);
            art.Box(x + 10, y - 3, 80, 2, Enamel);
        }

        void Mixer()
        {
            Ground(50);
            Plate(110, 109);
            int liquid = Tint(0xB06A44, Teal, progress);
            int wave = Tint(0xF8BC64, Turquoise, progress);
            int ripple = Round(Mathf.Min(1, speed / 6) * 4);
            art.Disc(160, 105, 35, 3, Coal);
            art.Disc(160, 51, 37, 7, 0x123C41, 195);
            art.Disc(160, 52, 35, 6, Enamel, 130);
            art.Box(124, 52, 73, 52, 0x2F5553, 128);
            for (int x = -34; x <= 34; x++)
            {
                float d = x / 34f;
                int y = 69 + Sin(angle + d * 4, ripple) + Round((1 - d * d) * ripple);
                int bottom = 105 - Round(d * d * 3);
                art.Box(160 + x, y, 1, bottom - y + 1, Tint(liquid, InkDark, d * d * .48f));
                art.Box(160 + x, y - 1, 1, 3 + Round((1 - d * d) * 5), wave, 205);
                art.P(160 + x, y + 1, Light, 155);
            }
            for (int i = 0; i < 6; i++)
            {
                float a = angle + i * 1.77f;
                int radius = 30 - i * 3;
                for (int j = 0; j < 11; j++)
                {
                    int xx = Cos(a + j * .15f, radius);
                    int yy = Sin(a + j * .15f, 4);
                    art.Box(160 + xx, 77 + i * 4 + yy, 3, 1, i % 2 == 0 ? wave : Glint, (byte)(100 + j * 8));
                }
            }
            for (int i = 0; i < 24; i++)
            {
                int y = 101 - Round(Mathf.Repeat(clock * (6 + i % 5) + i * 11 + angle, 26));
                int x = 132 + i * 17 % 55 + Cos(angle + i, 3);
                art.Disc(x, y, i % 3, i % 3, wave, 175);
                art.P(x, y - 1, Glint);
            }
            int tx = 160 + Cos(angle, 21), ty = 79 + Sin(angle, 7);
            int handle = 169 + Cos(angle, 27);
            art.Line(handle, 30, tx, ty, InkDark, 5);
            art.Line(handle - 1, 30, tx - 1, ty, Glint, 2);
            art.Line(handle + 1, 31, tx + 1, ty, Steel);
            art.Line(handle, 30, handle + (tx - handle) / 3, 46, InkDark, 8);
            art.Line(handle - 1, 30, handle - 1 + (tx - handle) / 3, 45, Brass, 6);
            art.Line(handle - 2, 30, handle - 2 + (tx - handle) / 3, 45, Light);
            art.Box(123, 51, 2, 53, Enamel);
            art.Box(195, 51, 2, 53, Enamel);
            art.Box(127, 56, 4, 44, Glint, 105);
            art.Box(128, 57, 1, 29, Glint);
            art.Box(132, 58, 1, 40, Glint, 145);
            art.Box(192, 56, 1, 43, Glint, 160);
            for (int i = 0; i < 9; i++) art.Box(191 - i % 2 * 4, 62 + i * 4, 3 + i % 2 * 4, 1, Glint);
            for (int i = 0; i <= 76; i++)
                art.Box(122 + i, 51 + Round(Mathf.Sin(i / 76f * Mathf.PI) * 7), 1, 2, Glint);
            art.Line(122, 52, 117, 47, Glint, 2);
            art.Line(117, 47, 132, 46, Glint);
            art.Line(125, 103, 134, 105, Glint);
            art.Line(133, 106, 188, 106, Enamel);
            art.Glow(160, 97, 45, 19, wave, 46);
        }

        void Regulator()
        {
            Ground(76);
            Plate(95, 109);
            int hot = Tint(0xBF572F, 0xFFCE55, dial);
            art.Box(105, 102, 80, 6, Coal);
            for (int i = 0; i < 10; i++) art.Box(107 + i * 8, 104, 5, 3, hot);
            art.Glow(145, 105, 50, 16, hot, 140);
            for (int i = 0; i < 21; i++)
            {
                float z = Mathf.Repeat(clock * .71f + i * .235f, 1);
                art.Disc(145 + Sin(i + z * 8, 4 + Round(z * 6)), 47 - Round(z * 22), 2 + i % 4, 3, Glint, (byte)((1 - z) * 55));
            }
            art.Disc(145, 78, 26, 25, InkDark);
            art.Disc(145, 78, 24, 24, 0x53756D);
            art.Box(136, 43, 19, 24, InkDark);
            art.Box(138, 44, 15, 23, 0x53756D);
            art.Box(140, 45, 2, 15, Glint);
            art.Box(133, 41, 25, 4, Enamel);
            art.Box(134, 41, 23, 1, Light);
            for (int j = -21; j <= 21; j++)
            {
                int r = Round(Mathf.Sqrt(22 * 22 - j * j));
                int y = 76 + Sin(clock * 5 + j * .22f, 2);
                art.Box(145 + j, y, 1, 79 + r - y, Tint(hot, 0x77372C, Mathf.Abs(j) * .029f));
                art.Box(145 + j, y, 1, 2, Light);
            }
            for (int i = 0; i < 14; i++)
            {
                int x = 131 + i * 17 % 28;
                int y = 94 - Round(Mathf.Repeat(i * 5 + clock * (10 + dial * 22), 16));
                art.Disc(x, y, i % 3, i % 3, Light, 165);
                art.P(x, y - 1, Glint);
            }
            art.Disc(128, 70, 3, 6, Glint, 170);
            art.Line(132, 62, 134, 60, Glint, 2);
            art.Line(163, 90, 167, 80, Glint);
            art.Glow(145, 83, 40, 30, hot, 40 + Round(dial * 70));
            // Clamp stand, braided cable and sprung dial.
            art.Box(106, 36, 5, 67, Coal);
            art.Box(107, 35, 2, 67, Enamel);
            art.Box(103, 50, 36, 5, InkDark);
            art.Box(103, 50, 36, 2, Trim);
            Screw(108, 52);
            art.Line(191, 120, 213, 127, InkDark, 6);
            art.Line(192, 119, 213, 126, Steel, 2);
            Case(201, 34, 36, 99, Trim);
            art.Box(205, 40, 27, 73, InkDark);
            art.Box(207, 42, 23, 69, 0x1C3732);
            int center = 109 - Round(Zone * 65), half = Round(Width * 65);
            art.Box(208, center - half, 21, half * 2 + 1, Teal);
            art.Box(208, center - half, 21, 1, Turquoise);
            art.Box(208, center + half, 21, 1, Turquoise);
            for (int i = 0; i < 17; i++) art.Box(208, 44 + i * 4, i % 4 == 0 ? 6 : 3, 1, Enamel);
            int needle = 109 - Round(dial * 65);
            for (int i = 0; i < 5; i++) art.Box(220 + i, needle - i, 5, 1 + i * 2, OnTarget ? Turquoise : AmberLight);
            art.Box(211, needle, 15, 1, Light);
            Led(218, 121, OnTarget ? Turquoise : Red);
        }
    }
}
