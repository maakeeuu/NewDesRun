using System;
using UnityEngine;

namespace DesertRun
{
    // Tick owns all input and transitions. Drawing the bench never changes the batch.
    public sealed partial class Lab
    {
        static readonly string[] Titles = { "Смешивание", "Стабилизация", "Анализатор", "Холодильник", "Дробление", "Упаковка" };
        const string Amber = "F8BB56", Cream = "EFE5C2", Mint = "8FE2BD", Dark = "102420";
        const float CoolTime = 4;
        const TextAnchor Center = TextAnchor.MiddleCenter;
        public int Station { get; private set; }
        public bool CanLeave => Station == 3 && step == 3 && !finished;
        public int Quality => Mathf.Clamp(Mathf.RoundToInt(score), 0, bee ? 100 : 94);
        public float Cold => CanLeave ? Mathf.Clamp01((Time.realtimeSinceStartup - frozenAt) / CoolTime) : 0;
        public string Grade => Quality >= 95 ? "Легендарное" : Quality >= 85 ? "Превосходное" :
            Quality >= 70 ? "Высокое" : Quality >= 50 ? "Среднее" : Quality >= 25 ? "Низкое" : "Брак";

        Action<string> sound;
        Action<int> finish;
        Action leave;
        int level, step, left, right;
        bool bee, pro, turning, charging, finished;
        float progress, clock, age, delay, dial, angle, speed, score, lastAngle, lastSound;
        float frozenAt, charge, impact, strike, feedback;
        Vector2 mouse;
        string note;
        readonly BenchCanvas art = new BenchCanvas();
        readonly Chip[] chips = new Chip[54];
        struct Chip { public float x, y, dx, dy; public int size, color; }
        float Zone => .56f + .12f * Mathf.Sin(age * 1.55f);
        float Width => .125f + (pro ? .035f : 0) + .018f * level;
        bool OnTarget => Mathf.Abs(dial - Zone) <= Width;
        float Force => Mathf.PingPong(charge * 1.28f, 1);
        bool GoodHit => Force > .56f - level * .04f && Force < .87f;
        float Rate => 1 + level * .14f;

        public void Start(int actor, int level, bool bee, Action<string> play, Action<int> done, Action cancel)
        {
            this.level = Mathf.Clamp(level, 0, 3);
            pro = actor == 0;
            this.bee = bee;
            sound = play;
            finish = done;
            leave = cancel;
            score = 61 + this.level * 3 + (pro ? 4 : 0) + (bee ? 7 : 0);
            clock = angle = speed = charge = feedback = impact = 0;
            charging = turning = finished = false;
            left = right = 0;
            Array.Clear(chips, 0, chips.Length);
            Enter(0);
        }

        public void Resume() { delay = .15f; }

        void Enter(int station)
        {
            Station = station;
            age = progress = lastSound = 0;
            delay = .16f;
            step = 0;
            dial = .2f;
            feedback = 0;
            if (station > 0) sound("success");
        }

        public void Tick(float dt)
        {
            if (finished) return;
            dt = Mathf.Clamp(dt, 0, .08f);
            clock += dt;
            age += dt;
            delay -= dt;
            feedback -= dt;
            impact = Mathf.Max(0, impact - dt);
            var p = Input.mousePosition;
            float scale = Mathf.Max(.001f, Mathf.Min(Screen.width / 1280f, Screen.height / 720f));
            mouse = new Vector2(640 + (p.x - Screen.width * .5f) / scale, 360 - (p.y - Screen.height * .5f) / scale);
            bool click = Input.GetMouseButtonDown(0);
            if (Input.GetKeyDown(KeyCode.Escape) || (click && mouse.x >= 1030 && mouse.y <= 88))
            {
                if (!CanLeave) finished = true;
                leave();
                return;
            }
            if (Station == 4) MoveChips(dt);
            if (delay > 0) return;
            bool space = Input.GetKey(KeyCode.Space);
            bool down = space || Input.GetMouseButton(0);
            bool press = click || Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Return);
            switch (Station)
            {
                case 0: Mix(dt, space, down); break;
                case 1: Stabilise(dt, down); break;
                case 2: Scan(dt, press); break;
                case 3: Freeze(press); break;
                case 4: BreakSlab(dt, down, press); break;
                case 5: Pack(click, press); break;
            }
        }

        void Mix(float dt, bool space, bool down)
        {
            var offset = mouse - new Vector2(640, 320);
            float a = Mathf.Atan2(offset.y, offset.x);
            float delta = Mathf.DeltaAngle(lastAngle * Mathf.Rad2Deg, a * Mathf.Rad2Deg) * Mathf.Deg2Rad;
            lastAngle = a;
            float increment = space ? dt * 4.8f : (down && turning && offset.sqrMagnitude > 400 ?
                Mathf.Clamp(delta, -dt * 10, dt * 10) : 0);
            turning = down;
            angle += increment;
            speed = Mathf.Lerp(speed, Mathf.Abs(increment) / Mathf.Max(.001f, dt), dt * 9);
            float part = Mathf.Abs(increment) * Rate / 22;
            progress += part;
            score += part * (speed > 2 && speed < 8 ? 8 : 3);
            if (progress - lastSound > .13f) { lastSound = progress; sound("bubble"); }
            if (progress >= 1) Enter(1);
        }

        void Stabilise(float dt, bool down)
        {
            dial = Mathf.Clamp01(dial + dt * (down ? .63f : -.39f));
            if (OnTarget)
            {
                progress += dt * Rate / 3.1f;
                score += dt * Rate * 3;
                if (progress - lastSound > .23f) { lastSound = progress; sound("beep"); }
            }
            else if (progress > .01f) score = Mathf.Max(10, score - dt * 2.45f);
            if (progress >= 1) Enter(2);
        }

        void Scan(float dt, bool press)
        {
            if (step == 0 && press) { step = 1; sound("glass"); }
            if (step == 1)
            {
                progress = Mathf.Clamp01(progress + dt / 3);
                if (progress >= 1) { step = 2; sound("beep"); delay = .25f; }
            }
            else if (step == 2 && press) Enter(3);
        }

        void Freeze(bool press)
        {
            if (step == 3)
            {
                if (Cold >= 1 && progress < 1) sound("beep");
                progress = Cold;
                if (progress >= 1 && press) Enter(4);
                return;
            }
            if (!press) return;
            step++;
            delay = .38f;
            sound(step == 2 ? "glass" : "door");
            if (step == 3) frozenAt = Time.realtimeSinceStartup;
        }

        void BreakSlab(float dt, bool down, bool press)
        {
            if (step >= 3)
            {
                if (press) { sound("loot"); Enter(5); }
                return;
            }
            if (down)
            {
                if (!charging) { charging = true; charge = 0; sound("metal"); }
                charge += dt;
                return;
            }
            if (!charging) return;
            charging = false;
            bool good = GoodHit;
            if (Force < .11f) { Hint("Слабый удар. Задержите замах."); sound("thud"); return; }
            strike = Force;
            score += good ? 5 : (Force >= .87f ? -3 : 1);
            Hint(good ? "Точный удар!" : Force >= .87f ? "Слишком сильно" : "Есть трещина");
            impact = .32f;
            step++;
            progress = step / 3f;
            delay = step == 3 ? .55f : .27f;
            sound("hammer");
            Scatter(step);
        }

        void Pack(bool click, bool press)
        {
            if (step == 6)
            {
                if (!press) return;
                finished = true;
                sound("pack");
                finish(Quality);
                return;
            }
            bool l = Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A) || (click && mouse.x < 640);
            bool r = Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D) || (click && mouse.x >= 640);
            if (!l && !r) return;
            if ((l ? left : right) == 3) { Hint("Пакет полон. Выберите другой."); sound("fail"); return; }
            if (l) left++; else right++;
            step++;
            impact = .22f;
            progress = step / 6f;
            feedback = 0;
            if (Mathf.Abs(left - right) > 1) { score -= 2; Hint("Перекос весов"); }
            if (step == 6) delay = .35f;
            sound("pack");
        }

        void Hint(string text) { note = text; feedback = .8f; }

        string Prompt()
        {
            switch (Station)
            {
                case 0: return "Водите мышью по кругу с зажатой ЛКМ или удерживайте пробел.";
                case 1: return "Удерживайте стрелку в зелёной зоне. Нажмите ЛКМ или пробел, чтобы поднять её.";
                case 2: return step == 0 ? "ЛКМ или пробел, чтобы вставить образец" :
                    step == 1 ? "Идёт проверка образца" : "ЛКМ или пробел, чтобы забрать образец";
                case 3: return step == 0 ? "ЛКМ или пробел, чтобы открыть дверцу" :
                    step == 1 ? "ЛКМ или пробел, чтобы поставить лоток" :
                    step == 2 ? "ЛКМ или пробел, чтобы закрыть дверцу" :
                    progress < 1 ? "Лоток охлаждается. Нажмите Esc, чтобы отойти." : "ЛКМ или пробел, чтобы достать лоток";
                case 4: return step == 3 ? "ЛКМ или пробел, чтобы собрать осколки" :
                    "Зажмите ЛКМ или пробел. Отпустите на зелёной отметке.";
                default: return step == 6 ? "ЛКМ или пробел, чтобы запечатать партию" :
                    "Чередуйте пакеты, чтобы сохранить равновесие. Выбирайте мышью или клавишами A и D.";
            }
        }

        public void Draw()
        {
            Ink.Box(0, 0, 1280, 720, "09181360");
            Ink.Box(0, 0, 1280, 92, "0D1D1BF5");
            Ink.Text("СТАНЦИЯ " + "ABCDEF"[Station] + "    /    " + (pro ? "УОЛТЕР" : "ДЖЕССИ"), 40, 12, 16, Mint);
            Ink.Text(Titles[Station], 40, 33, 32, Cream, TextAnchor.UpperLeft, true);
            for (int i = 0; i < 6; i++)
            {
                float x = 502 + i * 48;
                string color = i == Station ? Amber : i < Station ? Mint : "90A89C";
                Ink.Text("ABCDEF"[i].ToString(), x + 17, 40, 20, color, Center, true);
                Ink.Box(x, 61, 34, 4, color);
            }
            bool hover = mouse.x >= 1030 && mouse.y <= 88;
            Ink.Text(CanLeave ? "Esc    Отойти" : "Esc    Отмена", 1236, 46, 20, hover ? Amber : Cream, TextAnchor.MiddleRight);
            DrawGear();
            Ink.Box(0, 588, 1280, 132, "0D1D1BF5");
            Ink.Text(Prompt(), 640, 622, 22, Cream, Center, true);
            if (Station == 4 && step < 3)
            {
                Ink.Box(360, 665, 560, 12, "63413C");
                Ink.Box(360 + (.56f - level * .04f) * 560, 665, (.31f + level * .04f) * 560, 12, Mint);
                Ink.Box(356 + (charging ? Force : 0) * 560, 660, 8, 22, Amber);
                Ink.Text(step + " / 3", 950, 670, 20, Cream, TextAnchor.MiddleLeft);
            }
            else
            {
                Ink.Box(360, 665, 560, 12, "365147");
                Ink.Box(360, 665, 560 * Mathf.Clamp01(progress), 12, progress >= 1 ? Mint : Amber);
                Ink.Text(Mathf.FloorToInt(progress * 100) + "%", 950, 670, 20, Cream, TextAnchor.MiddleLeft);
            }
            if (feedback > 0)
            {
                Ink.Box(428, 106, 424, 40, Dark);
                Ink.Text(note, 640, 126, 20, Amber, Center);
            }
        }
    }
}
