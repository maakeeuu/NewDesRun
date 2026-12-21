using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;

namespace DesertRun
{
    public static class TripStore
    {
        const int Version = 1;
        const int MaxBytes = 65536;

        [Serializable]
        sealed class Record
        {
            public int version, slot, actor;
            public Journey state;
        }

        [Serializable]
        sealed class Envelope
        {
            public string payload, checksum;
        }

        static string PathFor(int slot) =>
            Path.Combine(Application.persistentDataPath, "Trips", "slot-" + slot + ".json");

        static string Checksum(string payload)
        {
            using (var hash = SHA256.Create())
                return Convert.ToBase64String(hash.ComputeHash(Encoding.UTF8.GetBytes(payload)));
        }

        static bool ValidTraveler(Traveler t)
        {
            return (t.cabin == 0 || t.cabin == 1) && t.busy >= 0 && t.busy <= 2 &&
                t.x >= 25 && t.x <= 615 && t.y >= 207 && t.y <= 318 &&
                t.face >= 0 && t.face <= 3 && t.thirst >= 0 && t.thirst <= 100;
        }

        static bool Valid(Journey j, int actor)
        {
            return (actor == 0 || actor == 1) && ValidTraveler(j.walt) && ValidTraveler(j.jesse) &&
                j.day > 0 && j.clock >= 0 && j.clock < 24 && j.visit >= 0 &&
                j.stop >= 0 && j.stop < Route.Names.Length && j.weather >= 0 && j.weather < Route.Forecast.Length &&
                j.kits >= 0 && j.kits <= int.MaxValue - 2 && j.parts >= 0 && j.damage >= 0 &&
                j.cash >= 0 && j.fuel >= 0 && j.water >= 0 && j.food >= 0 && j.batches >= 0 &&
                j.quality >= 0 && j.quality <= 100 && j.level >= 0 && j.level <= 3 &&
                j.bee >= 0 && j.bee <= 1 && j.ending >= 0 && j.ending <= 3 &&
                j.endless >= 0 && j.endless <= 1 && j.price > 0;
        }

        // A live player's bench stays untouched. A restored player starts with their kit back.
        static void RecoverBench(ref Traveler traveler, ref int kits)
        {
            if (traveler.busy != 0) kits++;
            traveler.busy = traveler.walking = 0;
        }

        static bool Read(string file, int slot, out Record record)
        {
            record = null;
            try
            {
                var info = new FileInfo(file);
                if (!info.Exists || info.Length == 0 || info.Length > MaxBytes) return false;
                var envelope = JsonUtility.FromJson<Envelope>(File.ReadAllText(file));
                if (envelope == null || string.IsNullOrEmpty(envelope.payload) ||
                    envelope.checksum != Checksum(envelope.payload)) return false;
                var parsed = JsonUtility.FromJson<Record>(envelope.payload);
                if (parsed == null || parsed.version != Version || parsed.slot != slot ||
                    !Valid(parsed.state, parsed.actor)) return false;
                record = parsed;
                return true;
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is ArgumentException)
            {
                return false;
            }
        }

        public static bool Load(int slot, out Journey state, out int actor)
        {
            state = default;
            actor = 0;
            if (slot < 1 || slot > 3) return false;
            var file = PathFor(slot);
            if (!Read(file, slot, out var saved) && !Read(file + ".bak", slot, out saved)) return false;
            actor = saved.actor;
            state = saved.state;
            RecoverBench(ref state.walt, ref state.kits);
            RecoverBench(ref state.jesse, ref state.kits);
            return true;
        }

        public static bool Save(int slot, Journey state, int actor)
        {
            if (slot < 1 || slot > 3 || !Valid(state, actor)) return false;
            var file = PathFor(slot);
            var backup = file + ".bak";
            var temp = file + ".tmp";
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(file));
                var payload = JsonUtility.ToJson(new Record { version = Version, slot = slot, actor = actor, state = state });
                var json = JsonUtility.ToJson(new Envelope { payload = payload, checksum = Checksum(payload) });
                var bytes = Encoding.UTF8.GetBytes(json);
                using (var stream = new FileStream(temp, FileMode.Create, FileAccess.Write, FileShare.None))
                {
                    stream.Write(bytes, 0, bytes.Length);
                    stream.Flush(true);
                }
                if (!Read(temp, slot, out _)) return false;
                // Never rotate a broken primary over a valid backup.
                if (File.Exists(file))
                    File.Replace(temp, file, Read(file, slot, out _) ? backup : null);
                else File.Move(temp, file);
                if (!Read(backup, slot, out _)) File.Copy(file, backup, true);
                return true;
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is ArgumentException)
            {
                Debug.LogWarning("Не удалось записать слот " + slot + ". " + e.Message);
                return false;
            }
        }
    }
}
