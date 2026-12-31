using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace TurkishForces
{
    /// <summary>Pure data code with no game types, so it can be tested outside the game.</summary>
    public static class PackMerge
    {
        // The table format of the game's DataBaseCompiled asset: base64( 8-byte tag + 16-byte IV + AES-CBC JSON )
        static readonly byte[] Tag = Encoding.ASCII.GetBytes("fhk3s0g3"), Key = Encoding.ASCII.GetBytes("09234237536700238099172758697347");
        static readonly JsonSerializerOptions Opt = new() { Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping };

        public static string Decrypt(string b64)
        {
            var raw = Convert.FromBase64String(b64);
            if (raw.Length < 40 || !raw.AsSpan(0, 8).SequenceEqual(Tag)) throw new InvalidDataException("unknown database format - the game was probably updated");
            using var aes = Aes.Create(); aes.Key = Key;
            return Encoding.UTF8.GetString(aes.DecryptCbc(raw.AsSpan(24), raw.AsSpan(8, 16)));
        }
        public static string Encrypt(string json)
        {
            using var aes = Aes.Create(); aes.Key = Key; var iv = RandomNumberGenerator.GetBytes(16);
            var body = aes.EncryptCbc(Encoding.UTF8.GetBytes(json), iv); var o = new byte[24 + body.Length];
            Tag.CopyTo(o, 0); iv.CopyTo(o, 8); body.CopyTo(o, 24); return Convert.ToBase64String(o);
        }
        static HashSet<int> Ids(JsonDocument d) => d.RootElement.EnumerateArray().Select(r => r.GetProperty("Id").GetInt32()).ToHashSet();
        public static bool HasId(string json, int id) { using var d = JsonDocument.Parse(json); return Ids(d).Contains(id); }

        /// <summary>Adds the pack's rows behind the game's own rows. Throws before anything is changed if an Id is taken or a needed vanilla row no longer exists.</summary>
        public static Dictionary<string, string> Merge(IReadOnlyDictionary<string, JsonArray> pack, Func<string, string> vanilla)
        {
            var res = new Dictionary<string, string>(); var ids = new Dictionary<string, HashSet<int>>();
            HashSet<int> Known(string t)
            {
                if (ids.TryGetValue(t, out var s)) return s;
                using var d = JsonDocument.Parse(vanilla(t)); return ids[t] = Ids(d);
            }
            foreach (var (table, rows) in pack)
            {
                var text = vanilla(table).TrimEnd(); using var doc = JsonDocument.Parse(text);
                var have = ids[table] = Ids(doc); var cols = doc.RootElement[0].EnumerateObject().ToDictionary(p => p.Name, p => p.Value.Clone());
                var sb = new StringBuilder(text, 0, text.Length - 1, text.Length + rows.Count * 900);
                foreach (var r in rows)
                {
                    var o = r.AsObject(); int id = (int)o["Id"];
                    if (!have.Add(id)) throw new InvalidDataException($"{table}: Id {id} is already used by the game or another mod");
                    // columns added by a later game update get an empty value of the right kind; removed ones are left out
                    var n = new JsonObject();
                    foreach (var c in cols) n[c.Key] = o.ContainsKey(c.Key) ? JsonNode.Parse(o[c.Key]?.ToJsonString() ?? "null") : c.Value.ValueKind switch
                    { JsonValueKind.Number => JsonValue.Create(0), JsonValueKind.True or JsonValueKind.False => JsonValue.Create(false), _ => null };
                    sb.Append(',').Append(n.ToJsonString(Opt));
                }
                res[table] = sb.Append(']').ToString();
            }
            foreach (var (table, col, target) in Links)
                if (pack.TryGetValue(table, out var rows))
                    foreach (var r in rows)
                    {
                        int v = (int?)r[col] ?? 0;
                        if (v != 0 && !Known(target).Contains(v)) throw new InvalidDataException($"{table} {(int)r["Id"]}: {col} {v} does not exist in {target} - the mod needs an update for this game version");
                    }
            return res;
        }
        static readonly (string, string, string)[] Links = new[]
        {
            ("UnitArmors", "ArmorId", "Armors"), ("UnitPropulsions", "MobilityId", "Mobility"), ("SensorUnits", "SensorId", "Sensors"), ("UnitAbilities", "AbilityId", "Abilities"), ("TurretUnits", "TurretId", "Turrets"),
            ("TurretWeapons", "WeaponId", "Weapons"), ("WeaponAmmunitions", "WeaponId", "Weapons"), ("WeaponAmmunitions", "AmmunitionId", "Ammunitions"), ("SquadWeapons", "WeaponId", "Weapons"),
            ("SquadMembers", "PrimaryWeaponId", "Weapons"), ("SquadMembers", "SpecialWeaponId", "Weapons"), ("Options", "ArmorId", "Armors"), ("Options", "MobilityId", "Mobility"), ("Options", "MainSensorId", "Sensors"),
            ("Options", "Ability1Id", "Abilities"), ("Options", "Ability2Id", "Abilities"), ("Options", "Ability3Id", "Abilities"), ("Options", "ReplaceUnitId", "Units"), ("TransportAvailabilities", "UnitId", "Units"),
        }.Concat(Enumerable.Range(0, 21).Select(i => ("Options", $"Turret{i}Id", "Turrets"))).ToArray();
    }
}
