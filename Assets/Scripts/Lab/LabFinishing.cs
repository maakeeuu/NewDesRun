using UnityEngine;
using static DesertRun.BenchCanvas;

namespace DesertRun
{
    public sealed partial class Lab
    {
        void CrystalChip(int x, int y, int size, int color)
        {
            for (int i = -size; i < size; i++)
            {
                int w = Mathf.Min(size - Mathf.Abs(i) + 1, size);
                art.Box(x - w, y + i, w, 1, i < 0 ? Tint(color, Glint, .6f) : color);
                art.Box(x, y + i, w + 1, 1, Tint(color, 0x28545F, i < 0 ? .25f : .45f));
                art.P(x - w, y + i, Glint);
            }
            art.Box(x - 1, y - size, 1, size, Glint);
        }

        void Analyzer()
        {
            Ground(68);
            Case(92, 40, 136, 94, 0xC6B783);
            Case(96, 46, 126, 66, Trim);
            art.Box(101, 51, 40, 53, InkDark);
            art.Box(104, 54, 34, 47, Coal);
            art.Box(109, 55, 24, 46, Teal);
            for (int i = 0; i < 7; i++) art.Box(105, 57 + i * 6, 3, 1, Steel);
            int y = 81 + Round((1 - Mathf.Clamp01(progress * 7)) * 27);
            art.Box(108, y - 17, 26, 22, InkDark);
            art.Box(110, y - 15, 22, 18, Teal);
            art.Box(110, y - 15, 22, 2, Enamel);
            art.Box(111, y - 13, 2, 14, Glint, 130);
            CrystalChip(121, y - 6, 6, step == 2 ? Crystal : Turquoise);
            art.Box(106, y + 4, 30, 5, Steel);
            art.Box(106, y + 3, 30, 2, Light);
            if (step == 1)
            {
                int scan = 56 + Round(Mathf.PingPong(progress * 6, 1) * 41);
                art.Glow(121, scan, 32, 12, Turquoise, 165);
                art.Box(104, scan, 34, 1, Glint);
                art.Box(103, scan + 1, 36, 1, Turquoise);
            }
            Case(146, 50, 74, 56, Coal);
            art.Box(151, 54, 65, 45, 0x0B2C27);
            art.Box(153, 55, 61, 43, 0x0E3830);
            for (int i = 0; i < 14; i++) art.Box(152, 56 + i * 3, 63, 1, 0x092922, 140);
            if (step < 2)
            {
                for (int i = 0; i < 60; i++)
                {
                    int height = step == 0 ? 1 : Round(Mathf.Abs(Mathf.Sin(i * .15f + clock * 6) * Mathf.Cos(i * .35f - clock * 3)) * 14) + 1;
                    art.Box(154 + i, 76 - height, 1, height * 2, Turquoise, 185);
                    art.P(154 + i, 76 - height, Glint);
                }
                art.Box(155, 94, Round(progress * 57), 2, Turquoise);
            }
            else art.Glow(184, 75, 38, 27, Crystal, 30);
            Vent(104, 117, 11);
            Led(162, 120, step == 2 ? Turquoise : AmberLight);
            Knob(181, 120, progress);
            Knob(207, 120, .25f + level * .13f);
            Screw(97, 126);
            Screw(221, 126);
        }

        void Fridge()
        {
            Ground(53);
            Case(108, 33, 104, 101, 0x8AB1A4);
            art.Box(115, 40, 89, 68, InkDark);
            art.Box(118, 43, 83, 62, 0x225660);
            art.Box(124, 48, 71, 51, 0x478798);
            art.Box(130, 45, 60, 2, Glint);
            art.Glow(160, 50, 48, 32, 0x8FEFEB, 180);
            for (int i = 0; i < 16; i++)
            {
                art.Box(121 + i * 5, 43, 2 + i % 3, 4 + (i * 13) % 12, 0xB4E6F1, 200);
                art.Box(120 + i * 5, 43, 3, 2, Glint);
            }
            for (int i = 0; i < 10; i++) art.Line(125 + i * 8, 92, 119 + i * 9, 97, Glint);
            art.Box(119, 97, 81, 3, 0x81B1B4);
            art.Box(119, 97, 81, 1, Glint);
            if (step >= 2)
            {
                int y = 88 + (step == 2 ? Round(Mathf.Max(0, delay) * 90) : 0);
                art.Box(128, y, 65, 8, Steel);
                art.Box(126, y - 1, 69, 3, Glint);
                for (int i = 0; i < 15; i++)
                    CrystalChip(132 + i * 4, y - 3 - (i * 7) % 4, 4, Crystal);
            }
            for (int i = 0; i < 16; i++)
            {
                float x = Mathf.Repeat(i * 5.3f + clock * 8, 71);
                art.Disc(123 + Round(x), 94 + Sin(i + clock, 4), 4 + i % 8, 1 + i % 4, Glint, 44);
            }
            float opening = step == 1 ? 1 - Mathf.Clamp01(delay / .38f)
                : step == 2 ? 1 : step == 3 ? Mathf.Clamp01(delay / .38f) : 0;
            float turn = Mathf.Cos(Mathf.PI * opening);
            int width = Round(89 * Mathf.Abs(turn));
            int begin = turn < 0 ? 115 - width : 115;
            if (width > 8)
            {
                Case(begin, 38, width, 72, Trim);
                if (width > 26)
                {
                    int x = begin + 5;
                    art.Box(x, 43, width - 18, 60, InkDark);
                    art.Box(x + 2, 45, width - 22, 56, 0x234B55);
                    art.Box(x + 4, 46, width - 26, 53, 0x33656A);
                    if (turn >= 0 && step == 3)
                    {
                        for (int i = 0; i < width - 26; i++)
                            art.Box(x + 4 + i, 82 - i % 5, 1, 8 + i % 5, Crystal, 180);
                        art.Box(x + 3, 88, width - 24, 4, Enamel);
                        art.Glow(x + width / 2 - 9, 78, (width - 16) / 2, 21, 0x85CDF0, 130);
                    }
                    for (int i = 0; i < 15; i++)
                    {
                        int u = x + 3 + i * 19 % (width - 25);
                        int v = 50 + Round(Mathf.Repeat(i * 5.1f + clock * (i % 3 + 1), 44));
                        art.Box(u, v, 1, 3, Glint, 115);
                    }
                    for (int i = 0; i < width - 22; i++)
                    {
                        int n = (i * 29 % 9) + Round(progress * 8);
                        art.Box(x + 2 + i, 45, 1, n, Glint, 100);
                        art.Box(x + 2 + i, 100 - n / 2, 1, n / 2, Glint, 165);
                    }
                    art.Line(x + 6, 63, x + 19, 50, Glint, 3, 90);
                    art.Line(x + 6, 69, x + 19, 56, Glint, 1, 130);
                    art.Box(begin + width - 10, 58, 6, 31, Coal);
                    art.Box(begin + width - 10, 58, 3, 29, Light);
                }
            }
            art.Box(112, 42, 4, 12, Coal);
            art.Box(112, 95, 4, 12, Coal);
            Vent(124, 116, 10, 8);
            Led(177, 120, step == 3 ? Turquoise : AmberLight);
            Knob(194, 120, progress);
        }

        void Scatter(int hit)
        {
            int x = hit == 1 ? 132 : hit == 2 ? 189 : 160;
            int count = hit == 3 ? chips.Length : 14;
            for (int i = 0; i < count; i++)
            {
                float seed = i * 4.312f + hit;
                chips[i] = new Chip
                {
                    x = x + Cos(seed, 9), y = 104 + Sin(seed, 7), size = 1 + i % (hit == 3 ? 5 : 3),
                    dx = Cos(seed, 68 + Round(strike * 44)), dy = -80 - i * 13 % 75,
                    color = Tint(Crystal, Teal, (i % 3) * .14f)
                };
            }
        }

        void MoveChips(float dt)
        {
            for (int i = 0; i < chips.Length; i++)
            {
                var c = chips[i];
                if (c.size == 0 || c.dx == 0 && c.dy == 0) continue;
                c.x += c.dx * dt;
                c.dy += 390 * dt;
                c.y += c.dy * dt;
                if (c.x < 87 || c.x > 233) { c.dx *= -.56f; c.x = Mathf.Clamp(c.x, 87, 233); }
                int floor = 115 + i * 7 % 14;
                if (c.y > floor && c.dy > 0)
                {
                    c.y = floor;
                    c.dy *= -.34f;
                    c.dx *= .6f;
                    if (Mathf.Abs(c.dy) < 14) c.dy = c.dx = 0;
                }
                chips[i] = c;
            }
        }

        void Hammer()
        {
            Ground(83);
            Case(76, 80, 169, 57, Steel);
            art.Box(80, 84, 159, 46, InkDark);
            art.Box(83, 87, 153, 40, Coal);
            for (int i = 0; i < 52; i++) art.Line(84 + i * 21 % 140, 89 + i * 17 % 35, 91 + i * 21 % 140, 88 + i * 17 % 35, Steel, 1, 135);
            if (step < 3)
            {
                for (int i = 0; i < 38; i++)
                {
                    int inset = Mathf.Abs(i - 19) / 4;
                    art.Box(97 + inset, 88 + i, 127 - inset * 2, 1, Tint(Crystal, Teal, i > 30 ? .53f : .19f));
                }
                for (int i = 0; i < 56; i++)
                {
                    int x = 105 + i * 37 % 111, y = 91 + i * 23 % 23;
                    art.Line(x, y, x + i % 7, y + 2, i % 2 == 0 ? Crystal : Glint, 1, 130);
                }
                art.Box(101, 88, 117, 1, Glint);
                art.Box(100, 118, 121, 1, Glint);
                for (int j = 0; j < step; j++)
                {
                    int x = j == 0 ? 132 : 189;
                    for (int i = 0; i < 12; i++)
                    {
                        float a = i * .53f;
                        int u = x + Cos(a, 15), v = 103 + Sin(a + .22f, 9);
                        int ex = x + Cos(a + .25f, 27), ey = 103 + Sin(a, 15);
                        art.Line(x, 103, u, v, Glint, 3);
                        art.Line(x, 103, u, v, Teal);
                        art.Line(u, v, ex, ey, Teal);
                    }
                    CrystalChip(x, 103, 4, Teal);
                }
                int target = step == 0 ? 132 : step == 1 ? 189 : 160;
                int pulse = Sin(clock * 5, 2);
                art.Disc(target, 103, 7 + pulse, 4, AmberLight, 155);
                art.Box(target - 6, 103, 13, 1, Brass);
                art.Box(target, 99, 1, 9, Brass);
            }
            foreach (var chip in chips)
                if (chip.size != 0) CrystalChip(Round(chip.x), Round(chip.y), chip.size, chip.color);
            if (step == 3 && impact <= 0) return;
            int aim = step == 0 ? 132 : step == 1 ? 189 : 160;
            int oldAim = step == 1 ? 132 : step == 2 ? 189 : 160;
            float recoil = Mathf.Pow(impact / .32f, 2);
            int cx = Round(Mathf.Lerp(aim, oldAim, Mathf.Clamp01(impact * 5)));
            int cy = 74 - Round(charging ? Force * 17 : 0) + Round(recoil * 20);
            art.Line(cx + 2, cy, cx + 64, cy - 25, InkDark, 10);
            art.Line(cx + 2, cy, cx + 64, cy - 25, Brass, 7);
            art.Line(cx + 2, cy - 2, cx + 64, cy - 27, Sand, 2);
            for (int i = 0; i < 7; i++) art.Line(cx + 38 + i * 4, cy - 18 - i * 2, cx + 42 + i * 4, cy - 10 - i * 2, Coal, 3);
            art.Box(cx - 10, cy - 19, 21, 34, InkDark);
            art.Box(cx - 9, cy - 17, 18, 31, Steel);
            art.Box(cx - 8, cy - 17, 5, 31, Enamel);
            art.Box(cx - 7, cy - 17, 2, 31, Glint);
            art.Box(cx - 12, cy - 16, 25, 4, Coal);
            art.Box(cx - 12, cy + 10, 25, 5, Coal);
            art.Box(cx - 12, cy + 11, 25, 2, Enamel);
            Screw(cx, cy - 2);
            if (impact > .2f) art.Glow(cx, 103, 35, 16, Light, 180);
        }

        void Balance()
        {
            Ground(79);
            Case(78, 111, 165, 23, Trim);
            int tilt = (left - right) * 4;
            art.Box(155, 72, 11, 40, Coal);
            art.Box(157, 72, 3, 40, Enamel);
            art.Line(108, 84 + tilt, 212, 84 - tilt, InkDark, 7);
            art.Line(108, 83 + tilt, 212, 83 - tilt, Brass, 4);
            art.Line(108, 81 + tilt, 212, 81 - tilt, Light);
            for (int i = 0; i < 2; i++)
            {
                int x = i == 0 ? 110 : 211;
                int count = i == 0 ? left : right;
                int y = 81 + (i == 0 ? tilt : -tilt);
                bool selected = (mouse.x < 640) == (i == 0) && step != 6;
                art.Box(x - 25, 117, 50, 12, InkDark);
                art.Box(x - 23, 118, 46, 10, 0x143933);
                art.Disc(x, y, 29, 6, Coal);
                art.Disc(x, y - 2, 29, 4, selected ? AmberLight : Enamel);
                art.Disc(x, y - 2, 24, 3, Steel);
                art.Box(x - 18, y - 36, 37, 34, 0x1B3941, 212);
                art.Box(x - 17, y - 35, 35, 32, 0x93BCC0, 120);
                for (int j = 0; j < count; j++)
                    for (int k = 0; k < 4; k++)
                        CrystalChip(x - 11 + k * 7 + j % 2, y - 7 - j * 7 - k % 2, 4, Crystal);
                art.Line(x - 18, y - 34, x - 17, y - 3, Glint);
                art.Line(x + 18, y - 34, x + 17, y - 3, Glint);
                art.Box(x - 19, y - 38, 39, 3, Glint);
                art.Box(x - 19, y - 34, 39, 1, step == 6 ? Red : Steel);
                art.Box(x - 15, y - 33, 2, 24, Glint, 160);
                art.Line(x - 10, y - 21, x - 1, y - 30, Glint, 2, 145);
                if (selected) art.Glow(x, y - 3, 35, 11, AmberLight, 80);
            }
            Case(144, 76, 33, 26, Coal);
            art.Box(148, 80, 24, 15, Light);
            art.Box(158, 80, 5, 5, Teal);
            art.Line(160, 94, 160 - tilt, 82, Red, 2);
            Screw(160, 94);
            Led(160, 122, Mathf.Abs(left - right) <= 1 ? Turquoise : Red);
            if (step < 6)
            {
                int yy = 53 + Sin(clock * 4, 2);
                art.Glow(160, yy, 24, 18, Crystal, 90);
                CrystalChip(160, yy, 9, Crystal);
                for (int i = 0; i < 6 - step; i++) art.Box(150 + i * 4, 68, 3, 2, Light);
            }
        }
    }
}
