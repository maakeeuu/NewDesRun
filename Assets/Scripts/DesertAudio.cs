using System.Collections.Generic;
using UnityEngine;

namespace DesertRun
{
    /// <summary>Original score, ambience transitions, pooled 2D foley and subtitle chirps.</summary>
    [DisallowMultipleComponent]
    public sealed class DesertAudio : MonoBehaviour
    {
        static readonly string[] Sand = { "step", "step1", "step2" };
        static readonly string[] Floor = { "metal", "metal1", "metal2" };
        static readonly string[] Blips = { "talk0", "talk1", "talk2", "talk3" };
        static readonly string[] Beds = { "outside", "cabin", "lab", "drive" };

        readonly Dictionary<string, AudioClip> library = new Dictionary<string, AudioClip>();
        readonly AudioSource[] ambience = new AudioSource[Beds.Length];
        readonly AudioSource[] voices = new AudioSource[10];
        readonly float[] levels = new float[10];
        readonly float[] fades = new float[Beds.Length];
        // Independent random stream so playing a sound never advances the game's seed.
        readonly System.Random noise = new System.Random();
        AudioSource score;
        float musicGain = .8f, effectGain = .85f;
        float scoreLevel, scoreTarget, ambientTarget, duckUntil, nextBlip;
        int selectedBed, voiceIndex, previousFoot;

        AudioSource Source(string loop = null)
        {
            var source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.spatialBlend = 0f;
            source.ignoreListenerPause = true;
            source.volume = 0f;
            if (loop != null && library.TryGetValue(loop, out var clip))
            {
                source.loop = true;
                source.clip = clip;
            }
            return source;
        }

        void Awake()
        {
            foreach (var clip in Resources.LoadAll<AudioClip>("Sound"))
                library[clip.name] = clip;

            score = Source("mile89");
            for (int i = 0; i < ambience.Length; i++)
                ambience[i] = Source(Beds[i]);
            for (int i = 0; i < voices.Length; i++)
                voices[i] = Source();
            Scene("menu");
        }

        void OnEnable()
        {
            if (score.clip != null && !score.isPlaying)
                score.Play();
        }

        void OnDisable()
        {
            score.Stop();
            foreach (var source in ambience) source.Stop();
            foreach (var source in voices) source.Stop();
        }

        public void Scene(string name)
        {
            switch (name)
            {
                case "cabin":   selectedBed = 1; scoreTarget = .22f; ambientTarget = .19f; break;
                case "lab":     selectedBed = 2; scoreTarget = .15f; ambientTarget = .20f; break;
                case "drive":   selectedBed = 3; scoreTarget = .48f; ambientTarget = .41f; break;
                case "outside": selectedBed = 0; scoreTarget = .32f; ambientTarget = .36f; break;
                default:        selectedBed = 0; scoreTarget = .56f; ambientTarget = .26f; break;
            }
        }

        public void Volume(float music, float fx)
        {
            musicGain = Mathf.Clamp01(music);
            effectGain = Mathf.Clamp01(fx);
            if (score == null) return;
            score.volume = scoreLevel * musicGain;
            for (int i = 0; i < ambience.Length; i++)
                ambience[i].volume = fades[i] * effectGain;
            for (int i = 0; i < voices.Length; i++)
                voices[i].volume = levels[i] * effectGain;
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            bool duck = Time.unscaledTime < duckUntil;
            scoreLevel = Mathf.MoveTowards(scoreLevel, scoreTarget * (duck ? .55f : 1f),
                dt * (duck ? 1.8f : .45f));
            score.volume = musicGain * scoreLevel;

            for (int i = 0; i < ambience.Length; i++)
            {
                var source = ambience[i];
                float target = i == selectedBed ? ambientTarget : 0f;
                fades[i] = Mathf.MoveTowards(fades[i], target, dt * .64f);
                source.volume = effectGain * fades[i];
                if (fades[i] > 0f && !source.isPlaying && source.clip != null) source.Play();
                else if (fades[i] == 0f && source.isPlaying) source.Stop();
            }
        }

        public void Talk(int actor)
        {
            float now = Time.unscaledTime;
            if (now < nextBlip) return;
            nextBlip = now + .074f + (float)noise.NextDouble() * .028f;
            duckUntil = Mathf.Max(duckUntil, now + .36f);
            Trigger(Blips[Mathf.Clamp(actor, 0, 3)], .42f, .11f);
        }

        public void Play(string id)
        {
            if (string.IsNullOrEmpty(id)) return;
            switch (id)
            {
                case "step":
                case "metal":
                    previousFoot = (previousFoot + 1 + noise.Next(2)) % 3;
                    Trigger((id == "step" ? Sand : Floor)[previousFoot], .37f, .11f);
                    break;
                case "click":
                case "beep": Trigger(id, .39f, .05f); break;
                case "bubble":
                case "glass": Trigger(id, .40f, .12f); break;
                case "rare":
                case "success":
                case "fail":
                    duckUntil = Mathf.Max(duckUntil, Time.unscaledTime + .95f);
                    Trigger(id, .65f, 0f);
                    break;
                case "hammer": Trigger(id, .72f, .095f); break;
                case "engine": Trigger(id, .52f, .03f); break;
                default: Trigger(id, .55f, .065f); break;
            }
        }

        void Trigger(string id, float gain, float spread)
        {
            if (!isActiveAndEnabled || effectGain <= 0f || !library.TryGetValue(id, out var clip))
                return;
            // Prefer a free voice. Under heavy input only steal the oldest sound.
            int index = voiceIndex;
            for (int j = 0; j < voices.Length; j++)
            {
                int candidate = (voiceIndex + j) % voices.Length;
                if (voices[candidate].isPlaying) continue;
                index = candidate;
                break;
            }
            voiceIndex = (index + 1) % voices.Length;
            var source = voices[index];
            source.clip = clip;
            source.pitch = 1f + ((float)noise.NextDouble() * 2f - 1f) * spread;
            levels[index] = gain * (.9f + .1f * (float)noise.NextDouble());
            source.volume = effectGain * levels[index];
            source.Play();
        }
    }
}
