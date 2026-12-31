using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using HarmonyLib;
using Il2CppBrokenArrow.Client.Ecs.AI;
using Il2CppBrokenArrow.Client.Ecs.Configs.UserProgress;
using Il2CppBrokenArrow.Client.Ecs.UI;
using Il2CppBrokenArrow.Shared.Ecs;
using Il2CppBrokenArrow.Shared.Ecs.Localization;
using Il2CppBrokenArrow.Client.Ecs.Spawn;
using Il2CppBrokenArrow.DataBase.Models;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using Il2CppNetworkCommon.Enums;
using MelonLoader;
using UnityEngine;

#if FREEDOM_ARROW
[assembly: MelonInfo(typeof(TurkishForces.Mod), "Turkish Forces for Freedom Arrow", "0.5.0", "TurkishForcesMod")]
[assembly: MelonAdditionalDependencies("FreedomArrow.Runtime")]   // load after Freedom Arrow; without it MelonLoader reports the missing mod
[assembly: MelonPriority(100)]
#else
[assembly: MelonInfo(typeof(TurkishForces.Mod), "Turkish Forces", "0.1.1", "TurkishForcesMod")]
#endif
[assembly: MelonGame(null, null)]

namespace TurkishForces
{
    public class Mod : MelonMod
    {
#if FREEDOM_ARROW
        internal const int TurkeyId = 6;        // Freedom Arrow uses 4 (China) and 5 (European Coalition)
#else
        internal const int TurkeyId = 4;
#endif
        internal static MelonLogger.Instance Log;
        internal static MelonPreferences_Entry<bool> Enabled, KeepInScenarios;
        static float _next;
        static bool _late;

        public override void OnInitializeMelon()
        {
            Log = LoggerInstance;
            var c = MelonPreferences.CreateCategory("TurkishForces");
            Enabled = c.CreateEntry("Enabled", true, description: "Add Turkey as a third faction.");
            KeepInScenarios = c.CreateEntry("KeepInScenarios", true, description: "Maps that bring their own unit database would remove the Turkish units; true ignores those databases.");
            Pack.Load();
#if FREEDOM_ARROW
            Models.Install(HarmonyInstance);
#endif
            Log.Msg($"{Pack.Rows.Sum(t => t.Value.Count)} rows in {Pack.Rows.Count} tables ready. For single-player use only.");
        }

        public override void OnSceneWasInitialized(int index, string name)
        {
            if (!Enabled.Value) return;
            Icons.Seed();
            if (_late) return;
            _late = true;
            Guard.Run("late reload", () =>
            {
                var db = DataBaseService._instance;
                if (!Merger.Done && db != null && db.IsLoaded) { Log.Warning("Database was loaded before the mod - reloading it."); DataBaseService.Reload(); }
            });
        }

        public override void OnUpdate()
        {
            if (!Enabled.Value || Time.unscaledTime < _next) return;
            _next = Time.unscaledTime + 2f;
#if FREEDOM_ARROW
            Models.Relink(); Models.Report();
#endif
            Icons.Seed(); Text.Seed(); Bots.Seed(); Progress.Seed();
        }
    }

    /// <summary>Runs game-facing code so that a failure is logged once and never breaks the game.</summary>
    internal static class Guard
    {
        static readonly HashSet<string> Told = new();
        internal static void Run(string what, Action a)
        {
            try { a(); }
            catch (Exception e) { if (Told.Add(what)) Mod.Log.Error($"[{what}] failed: {e}"); }
        }
        internal static void Once(string msg) { if (Told.Add(msg)) Mod.Log.Msg(msg); }
    }

    internal static class Pack
    {
        internal static readonly Dictionary<string, JsonArray> Rows = new();
        internal static readonly Dictionary<string, byte[]> Icons = new();
        internal static readonly Dictionary<string, Dictionary<string, string>> Text = new();
        internal static JsonObject Models;
        internal static string[] BotNames = Array.Empty<string>();

        internal static void Load()
        {
            var asm = Assembly.GetExecutingAssembly();
            foreach (var n in asm.GetManifestResourceNames())
            {
                using var s = asm.GetManifestResourceStream(n); using var m = new MemoryStream(); s.CopyTo(m); var b = m.ToArray();
                if (n.StartsWith("pack/")) Rows[Path.GetFileNameWithoutExtension(n)] = JsonNode.Parse(b).AsArray();
                else if (n.StartsWith("icons/")) Icons[Path.GetFileNameWithoutExtension(n)] = b;
                else if (n == "models.json") Models = JsonNode.Parse(b).AsObject();
                else if (n == "text.json")
                    foreach (var kv in JsonNode.Parse(b).AsObject())
                        if (kv.Key == "bots") BotNames = kv.Value.AsArray().Select(x => (string)x).ToArray();
                        else Text[kv.Key] = kv.Value.AsObject().ToDictionary(x => x.Key, x => (string)x.Value);
            }
        }
    }

    internal static class Merger
    {
        internal static bool Done;
        static readonly Dictionary<string, (Func<DataBaseCompiled, string> get, Action<DataBaseCompiled, string> set)> T = new()
        {
            ["Units"] = (d => d.Units, (d, v) => d.Units = v), ["Abilities"] = (d => d.AbilitiesJson, (d, v) => d.AbilitiesJson = v),
            ["UnitAbilities"] = (d => d.UnitAbilitiesJson, (d, v) => d.UnitAbilitiesJson = v), ["Ammunitions"] = (d => d.AmmunitionsJson, (d, v) => d.AmmunitionsJson = v),
            ["Armors"] = (d => d.ArmorsJson, (d, v) => d.ArmorsJson = v), ["Mobility"] = (d => d.MobilityJson, (d, v) => d.MobilityJson = v),
            ["FlyPresets"] = (d => d.FlyPresetsJson, (d, v) => d.FlyPresetsJson = v), ["UnitPropulsions"] = (d => d.UnitPropulsionsJson, (d, v) => d.UnitPropulsionsJson = v),
            ["Countries"] = (d => d.CountriesJson, (d, v) => d.CountriesJson = v), ["Turrets"] = (d => d.TurretsJson, (d, v) => d.TurretsJson = v),
            ["TurretUnits"] = (d => d.TurretUnitsJson, (d, v) => d.TurretUnitsJson = v), ["Weapons"] = (d => d.WeaponsJson, (d, v) => d.WeaponsJson = v),
            ["TurretWeapons"] = (d => d.TurretWeaponsJson, (d, v) => d.TurretWeaponsJson = v), ["WeaponAmmunitions"] = (d => d.WeaponAmmunitionsJson, (d, v) => d.WeaponAmmunitionsJson = v),
            ["SensorUnits"] = (d => d.SensorUnitsJson, (d, v) => d.SensorUnitsJson = v), ["Sensors"] = (d => d.SensorsJson, (d, v) => d.SensorsJson = v),
            ["SquadMembers"] = (d => d.SquadMembersJson, (d, v) => d.SquadMembersJson = v), ["SquadWeapons"] = (d => d.SquadWeaponsJson, (d, v) => d.SquadWeaponsJson = v),
            ["Modifications"] = (d => d.ModificationsJson, (d, v) => d.ModificationsJson = v), ["Options"] = (d => d.OptionsJson, (d, v) => d.OptionsJson = v),
            ["UnitArmors"] = (d => d.UnitArmorsJson, (d, v) => d.UnitArmorsJson = v), ["SpecializationAvailabilities"] = (d => d.SpecializationAvailabilitiesJson, (d, v) => d.SpecializationAvailabilitiesJson = v),
            ["Specializations"] = (d => d.SpecializationsJson, (d, v) => d.SpecializationsJson = v), ["TransportAvailabilities"] = (d => d.TransportAvailabilitiesJson, (d, v) => d.TransportAvailabilitiesJson = v),
        };

        internal static void Apply(DataBaseCompiled db)
        {
            if (db == null || !Mod.Enabled.Value || !db.MainBuildDatabase) return;
#if FREEDOM_ARROW
            // Freedom Arrow checks the untouched tables first and then writes its own. Turkey may only be added after that.
            if (!FreedomArrowGate.Applied) { Guard.Once("Freedom Arrow has not changed the unit database (see its messages above), so Turkey is not added."); return; }
#endif
            Guard.Run("database merge", () =>
            {
                var countries = PackMerge.Decrypt(db.CountriesJson);
                if (PackMerge.HasId(countries, Mod.TurkeyId)) return;      // this copy already has Turkey
                // merge everything in memory first, so a problem leaves the vanilla database untouched
                var merged = PackMerge.Merge(Pack.Rows, t => PackMerge.Decrypt(T[t].get(db)));
                foreach (var kv in merged) T[kv.Key].set(db, PackMerge.Encrypt(kv.Value));
                Done = true;
                Mod.Log.Msg($"Turkey added to database '{db.name}': {Pack.Rows["Units"].Count} units, {Pack.Rows["Specializations"].Count} specializations.");
            });
        }
    }

#if FREEDOM_ARROW
    /// <summary>Freedom Arrow's own "tables applied" flag (FreedomArrow.Runtime.IsApplied).</summary>
    internal static class FreedomArrowGate
    {
        static readonly PropertyInfo Flag = AccessTools.TypeByName("FreedomArrow.Runtime")?.GetProperty("IsApplied", BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
        internal static bool Applied => Flag?.GetValue(null) is true;
    }
    // Freedom Arrow's prefix on the same method has priority 800; Priority.Last (0) runs after it.
    [HarmonyPatch(typeof(DataBaseCompiled), nameof(DataBaseCompiled.LoadSource))]
    static class P_LoadSource { [HarmonyPriority(Priority.Last)] static void Prefix(DataBaseCompiled __instance) => Merger.Apply(__instance); }
#else
    [HarmonyPatch(typeof(DataBaseCompiled), nameof(DataBaseCompiled.LoadSource))]
    static class P_LoadSource { static void Prefix(DataBaseCompiled __instance) => Merger.Apply(__instance); }
    [HarmonyPatch(typeof(DataBaseService), nameof(DataBaseService.LoadCompiled))]
    static class P_LoadCompiled { static void Prefix(DataBaseCompiled dataBase) => Merger.Apply(dataBase); }
#endif

    // Scenario maps can replace the whole unit database, which would drop the Turkish units mid-game.
    static class Scenario
    {
        internal static bool Skip(string path)
        {
            if (!Mod.Enabled.Value || !Mod.KeepInScenarios.Value) return false;
            Guard.Once($"Map '{Path.GetFileName(path ?? "")}': its own unit database (if it has one) is ignored so that Turkey stays available."); return true;
        }
    }
    [HarmonyPatch(typeof(DataBaseService), "TryLoadScenario")]
    static class P_TryLoadScenario { static bool Prefix(string __0, ref bool __result) { if (!Scenario.Skip(__0)) return true; __result = false; return false; } }
    [HarmonyPatch(typeof(DataBaseService), "LoadScenario")]
    static class P_LoadScenario { static bool Prefix(string __0) => !Scenario.Skip(__0); }
    [HarmonyPatch(typeof(DataBaseService), "LoadByScenario")]
    static class P_LoadByScenario { static bool Prefix(string __0) => !Scenario.Skip(__0); }

    /// <summary>Card pictures and labels of the units that have their own model: UserData/TurkishForces/cards.</summary>
    internal static class Cards
    {
        static Dictionary<string, string> _files;
        internal static Dictionary<string, string> Files
        {
            get
            {
                if (_files != null) return _files;
                _files = new();
                var dir = Path.Combine(MelonLoader.Utils.MelonEnvironment.UserDataDirectory, "TurkishForces", "cards");
                if (Directory.Exists(dir))
                    foreach (var f in Directory.GetFiles(dir))
                    {
                        var n = Path.GetFileNameWithoutExtension(f);
                        if (n.EndsWith("_EMBLEM")) continue;
                        if (n.EndsWith("_OUTLINE")) _files["outline\\" + n.Substring(0, n.Length - 8)] = f;
                        else { _files[n] = f; if (n.EndsWith("-Label")) _files["small\\" + n] = f; }
                    }
                return _files;
            }
        }
    }

    internal static class Icons
    {
        static readonly Dictionary<string, Sprite> Made = new();
        static void Shrink(Texture2D tex) { tex.Compress(true); tex.Apply(false, true); }      // labels only: a quarter of the memory
        static Sprite Get(string name, byte[] png, bool shrink = false)
        {
            if (Made.TryGetValue(name, out var s) && s != null && !s.WasCollected) return s;
            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false) { hideFlags = HideFlags.HideAndDontSave };
            if (!ImageConversion.LoadImage(tex, (Il2CppStructArray<byte>)png, false)) throw new InvalidDataException(name);
            tex.wrapMode = TextureWrapMode.Clamp;
            if (shrink) try { Shrink(tex); } catch (Exception e) { Guard.Once($"Labels stay uncompressed: {e.Message}"); }
            s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(.5f, .5f), 100f); s.name = name; s.hideFlags = HideFlags.HideAndDontSave;
            return Made[name] = s;
        }
        internal static void Seed() => Guard.Run("icons", () =>
        {
            var cache = IconsLoader._sprites; if (cache == null) return;
            foreach (var kv in Pack.Icons)
                foreach (var key in new[] { kv.Key, "small\\" + kv.Key, "outline\\" + kv.Key })
                    if (!cache.ContainsKey(key) || cache[key] == null) cache[key] = Get(kv.Key, kv.Value);
            foreach (var kv in Cards.Files)
                if (!cache.ContainsKey(kv.Key) || cache[kv.Key] == null) cache[kv.Key] = Get(kv.Key.StartsWith("small\\") ? kv.Key.Substring(6) : kv.Key, kv.Value);
        });
        static Sprite Get(string name, string file) => Made.TryGetValue(name, out var s) && s != null && !s.WasCollected ? s : Get(name, File.ReadAllBytes(file), name.EndsWith("-Label"));      // each file is read once
        internal static Sprite Find(string name) => Pack.Icons.TryGetValue(name, out var b) ? Get(name, b) : null;
    }
    [HarmonyPatch(typeof(IconsLoader), nameof(IconsLoader.ClearCache))]
    static class P_ClearCache { static void Postfix() { if (Mod.Enabled.Value) Icons.Seed(); } }
    [HarmonyPatch(typeof(IconsLoader), nameof(IconsLoader.LoadSpecIcon))]
    static class P_SpecIcon      // the picture cache can lose entries without ClearCache
    {
        static void Prefix(string __0) { if (Mod.Enabled.Value && __0 != null && Pack.Icons.ContainsKey(__0)) Icons.Seed(); }
    }

    internal static class Text
    {
        internal static LocalizationService Service;
        internal static void Seed()
        {
            if (Service == null) return;
            Guard.Run("text", () =>
            {
                var lang = Service.CurrentLanguage ?? "eng";
                var own = Pack.Text.TryGetValue(lang.ToLowerInvariant(), out var t) ? t : Pack.Text["eng"];
                foreach (var d in new[] { (Service._currentDictionary, own), (Service._defaultDictionary, Pack.Text["eng"]) })
                    if (d.Item1 != null) foreach (var kv in d.Item2) if (!d.Item1.ContainsKey(kv.Key) || d.Item1[kv.Key] != kv.Value) d.Item1[kv.Key] = kv.Value;
            });
        }
    }
    [HarmonyPatch(typeof(LocalizationService), nameof(LocalizationService.Initialize))]
    static class P_LocInit { static void Postfix(LocalizationService __instance) { Text.Service = __instance; Text.Seed(); } }
    [HarmonyPatch(typeof(LocalizationService), nameof(LocalizationService.ChangeLanguage))]
    static class P_LocChange { static void Postfix(LocalizationService __instance) { Text.Service = __instance; Text.Seed(); } }

    /// <summary>Bot opponents: the lobby needs Turkish names and at least one bot profile per country.</summary>
    internal static class Bots
    {
        static readonly (string key, int a, int b, string ia, string ib)[] Decks =
        {
            ("Demir", 142, 141, "SPEC_TR_ARM", "SPEC_TR_CMD"), ("Yildirim", 145, 143, "SPEC_TR_THU", "SPEC_TR_SOF"), ("Anadolu", 144, 142, "SPEC_TR_MAR", "SPEC_TR_ARM"),
        };
        static readonly HashSet<IntPtr> DoneFor = new();
        internal static void Seed()
        {
            Guard.Run("bots", () =>
            {
                foreach (var o in Resources.FindObjectsOfTypeAll(Il2CppInterop.Runtime.Il2CppType.Of<AiConfig>()))
                {
                    var cfg = o.TryCast<AiConfig>();
                    if (cfg == null || !DoneFor.Add(cfg.Pointer)) continue;
                    Names(cfg); Presets(cfg);
                }
            });
        }
        static void Names(AiConfig cfg) => Guard.Run("bot names", () =>
        {
            var d = cfg.AiNames; var tr = (Country)Mod.TurkeyId; if (d == null) return;
            if (d.ContainsKey(tr)) return;
            int used = 0;                                   // the game sends the name as one byte, so all names together must stay below 256
            for (int i = 0; i < 16; i++) { var c = (Country)i; if (d.ContainsKey(c) && d[c] != null) used += d[c].Length; }     // other mods add nations too
            var mine = Pack.BotNames.Take(Math.Max(0, 255 - used)).ToArray();
            if (mine.Length == 0) { Mod.Log.Warning("No free bot name numbers left."); return; }
            d[tr] = (Il2CppStringArray)mine; cfg._aiNames = null;
        });
        static void Presets(AiConfig cfg) => Guard.Run("bot profiles", () =>
        {
            var list = cfg.AiProfilePresets; if (list == null || list.Count == 0) return;
            AiProfilePreset model = null; int max = 0;
            for (int i = 0; i < list.Count; i++)
            {
                var p = list[i]; if (p == null) continue;
                if ((int)p.Country == Mod.TurkeyId) return;
                max = Math.Max(max, p.Id); if (model == null || p.Country == Country.USA && p.ContentMembership == model.ContentMembership) model = p;
            }
            foreach (var k in Decks)
            {
                if (++max > 255) { Mod.Log.Warning("No free bot profile number left."); break; }
                list.Add(new AiProfilePreset
                {
                    Id = max, TechName = "TR " + k.key, DisplayNameLoc = "tr_bot_" + k.key.ToLowerInvariant(), ContentMembership = model.ContentMembership, AvatarId = model.AvatarId, AvatarPreview = model.AvatarPreview,
                    FrameId = model.FrameId, FramePreview = model.FramePreview, PatchId = model.PatchId, PatchPreview = model.PatchPreview, IconId = model.IconId, IconPreview = model.IconPreview,
                    EpauletLevel = model.EpauletLevel, EpauletType = model.EpauletType, EpauletPreview = model.EpauletPreview, EpauletLevelPreview = model.EpauletLevelPreview,
                    Country = (Country)Mod.TurkeyId, Spec1Id = k.a, Spec1Preview = Icons.Find(k.ia), Spec2Id = k.b, Spec2Preview = Icons.Find(k.ib)
                });
            }
            Mod.Log.Msg($"{Decks.Length} Turkish bot profiles added ({list.Count} in total).");
        });
    }

    /// <summary>End-of-battle progress screen: the game has no nation progress for Turkey, so it is shown the US curve with empty spec lists.</summary>
    internal static class Progress
    {
        static readonly HashSet<IntPtr> DoneFor = new();
        internal static void Seed() => Guard.Run("nation progress", () =>
        {
            foreach (var o in Resources.FindObjectsOfTypeAll(Il2CppInterop.Runtime.Il2CppType.Of<UserProgressConfig>()))
            {
                var cfg = o.TryCast<UserProgressConfig>(); if (cfg == null || cfg.Specs == null || !DoneFor.Add(cfg.Pointer)) continue;
                var tr = (Country)Mod.TurkeyId; var us = cfg.GetNationData(Country.USA);
                if (us == null || cfg.GetNationData(tr) != null) continue;
                cfg.Specs[tr] = new NationProgressData { TotalExp = us.TotalExp, Experience = us.Experience, Specs = new Il2CppReferenceArray<SpecProgressData>(0), SpecCombinations = new Il2CppReferenceArray<SpecCombinationProgressData>(0) };
            }
        });
    }

#if FREEDOM_ARROW
    /// <summary>
    /// Own 3D models, shown through Freedom Arrow's model loader (FAModels). The entries of data/models_fa.json are added to its list in memory;
    /// no Freedom Arrow file is changed. If the loader is missing or different, nothing is added and the units keep the stand-in models.
    /// </summary>
    internal static class Models
    {
        static readonly Dictionary<string, Regex> Keep = new();          // unit name -> parts of the donor that stay visible (guns, missiles)
        static readonly List<(Transform root, string tag, float until)> Late = new();
        static readonly HashSet<int> Roots = new();                       // models that use a part file of this mod
        static readonly List<(UnitPrefabRoot root, Units unit, float at)> Look = new();
        static readonly Regex Gun = new(@"^(turret|weapon)_\d+$");
        static Dictionary<int, Regex> _keepByRoot;

        internal static void Install(HarmonyLib.Harmony harmony) => Guard.Run("own models", () =>
        {
            if (Pack.Models == null || Pack.Models.Count == 0) return;
            const BindingFlags F = BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
            var mod = AccessTools.TypeByName("FAModels.Mod");
            var map = mod?.GetField("map", F)?.GetValue(null) as System.Collections.IDictionary;
            var find = mod?.GetMethod("Find", F, null, new[] { typeof(Transform), typeof(string) }, null); var after = mod?.GetMethod("After", F);
            _keepByRoot = mod?.GetField("keepByRoot", F)?.GetValue(null) as Dictionary<int, Regex>;
            if (map == null || find == null || after == null || _keepByRoot == null) { Mod.Log.Warning("Freedom Arrow's model loader was not found or has changed: the Turkish units keep their stand-in models."); return; }
            var entry = map.GetType().GetGenericArguments()[1]; var dir = Path.Combine(MelonLoader.Utils.MelonEnvironment.UserDataDirectory, "FAModels"); var ready = new Dictionary<string, object>(); int missing = 0;
            foreach (var kv in Pack.Models)
            {
                var e = kv.Value.AsObject(); var files = new[] { (string)e["file"], (string)e["battle"] }.Concat(e["lods"].AsArray().Select(x => (string)x)).Where(x => !string.IsNullOrEmpty(x));
                if (files.Any(f => !File.Exists(Path.Combine(dir, f)))) { missing++; continue; }
                ready[kv.Key] = System.Text.Json.JsonSerializer.Deserialize(e.ToJsonString(), entry);
                if ((string)e["keep"] is { Length: > 0 } k) Keep[kv.Key] = new Regex(k, RegexOptions.IgnoreCase);
            }
            harmony.Patch(find, new HarmonyMethod(typeof(Models), nameof(FindPart))); harmony.Patch(after, new HarmonyMethod(typeof(Models), nameof(KeepFirst)));
            foreach (var kv in ready) if (!map.Contains(kv.Key)) map[kv.Key] = kv.Value;
            Mod.Log.Msg($"{ready.Count} units use their own Turkish model{(missing > 0 ? $"; {missing} keep a stand-in because files are missing in UserData/TurkishForces/models" : "")}.");
        });

        // Freedom Arrow hides the donor before it knows what has to stay visible, so it is told first.
        static void KeepFirst(UnitModelInfo unitModel, Units unitData) => Guard.Run("keep donor weapons", () =>
        {
            var root = unitModel?.PrefabRootScript; if (root == null || unitData == null) return;
            if (Keep.TryGetValue(unitData.Name ?? "", out var re)) _keepByRoot[root.gameObject.GetInstanceID()] = re;
            if (unitData.CountryId != Mod.TurkeyId) return;
            if (Pack.Models.ContainsKey(unitData.Name ?? "")) { if (Roots.Count > 4096) Roots.Clear(); Roots.Add(root.gameObject.transform.GetInstanceID()); }
            if (Look.Count < 64) Look.Add((root, unitData, Time.unscaledTime + 4f));
        });

        // Says in the log, once per unit and loadout, whether every gun of a Turkish unit has found its place on the model.
        internal static void Report()
        {
            for (int i = Look.Count - 1; i >= 0; i--)
            {
                var (root, unit, at) = Look[i];
                if (root == null || root.WasCollected) { Look.RemoveAt(i); continue; }
                if (Time.unscaledTime < at) continue;
                Look.RemoveAt(i);
                Guard.Run("gun report", () =>
                {
                    var turrets = unit.Turrets; var main = root.MainTurrets; if (turrets == null) return;
                    var good = new List<string>(); var bad = new List<string>();
                    for (int k = 0; k < turrets.Count; k++)
                    {
                        var t = turrets[k]; if (t == null) continue;
                        if (t.ParentTurretId.HasValue) { if (!Has(turrets, t.ParentTurretId.Value)) bad.Add($"{k} '{t.Name}' stands on missing turret {t.ParentTurretId.Value}"); continue; }
                        int guns = t.Weapons?.Count ?? 0; if (guns == 0) continue;
                        if (main == null || !main.ContainsKey(k) || main[k] == null) { bad.Add($"{k} '{t.Name}' ({guns} weapon(s)) has no place on the model"); continue; }
                        int cups = t.ChildTurrets?.Count ?? 0, on = main[k].ChildTurrets?.Count ?? 0; if (cups > on) bad.Add($"{k} '{t.Name}': {on} of {cups} cupola(s) in place");
                        good.Add($"{k} '{t.Name}' at {PathOf(main[k].transform, root.transform)}");
                    }
                    if (bad.Count == 0) Guard.Once($"Guns of {unit.HUDName}: all in place ({string.Join("; ", good)}).");
                    else Mod.Log.Warning($"Guns of {unit.HUDName}: {string.Join("; ", bad)}. In place: {(good.Count == 0 ? "none" : string.Join("; ", good))}. Turret bones: {string.Join(", ", Bones(root.transform))}.");
                });
            }
        }
        static bool Has(Il2CppSystem.Collections.Generic.List<Turrets> list, int id) { for (int i = 0; i < list.Count; i++) if (list[i] != null && list[i].Id == id) return true; return false; }
        static List<string> Bones(Transform root)
        {
            var found = new List<string>();
            void Go(Transform t) { for (int i = 0; i < t.childCount && found.Count < 12; i++) { var c = t.GetChild(i); if (c.name.StartsWith("turret_", StringComparison.OrdinalIgnoreCase)) found.Add(PathOf(c, root)); Go(c); } }
            Go(root); if (found.Count == 0) found.Add("none"); return found;
        }

        // "TRP|root/L003/LR002": a part that belongs to one exact bone. Some skeletons use the same wheel name twice, so the name alone is not enough.
        static bool FindPart(Transform __0, string __1, ref Transform __result)
        {
            if (__1 == null) return true;
            bool exact = __1.StartsWith("TRP|", StringComparison.Ordinal);
            if (!exact && !(Gun.IsMatch(__1) && __0 != null && Roots.Contains(__0.GetInstanceID()))) return true;      // a launcher part named only turret_0 or weapon_0 waits for its mount too
            __result = null;
            if (__0 == null) return false;
            var tag = __1; var root = __0; __result = exact ? Bone(root, tag.Substring(4)) : Search(root, new[] { tag });
            if (__result == null && !Late.Any(x => x.tag == tag && x.root == root)) Late.Add((root, tag, Time.unscaledTime + 20f));      // weapons can be put on the hull a little later
            return false;
        }
        static string Spot(string tag) => tag.StartsWith("TRP|", StringComparison.Ordinal) ? tag.Substring(4) : tag;
        // The game's own list of mounted turrets: knows the bone even when it has another name or parent than in the files.
        static Transform Mounted(Transform root, string path)
        {
            var names = path.Split('/'); var last = names[^1]; if (!Gun.IsMatch(last)) return null;
            var main = root.GetComponent<UnitPrefabRoot>()?.MainTurrets; var turret = names.LastOrDefault(n => n.StartsWith("turret_")) ?? "turret_0";
            if (main == null || !int.TryParse(turret.Substring(7), out int t) || !main.ContainsKey(t) || main[t] == null) return null;
            if (last.StartsWith("turret_")) return main[t].transform;
            var guns = main[t].Weapons; int w = int.Parse(last.Substring(7)); return guns != null && w < guns.Length ? guns[w]?.WeaponTransform : null;
        }
        static Transform Bone(Transform root, string path)
        {
            var t = root.Find(path); if (t != null) return t;
            var names = path.Split('/'); if (names[0] == "root") names = names.Skip(1).ToArray();
            return Search(root, names);
        }
        static Transform Search(Transform t, string[] names)
        {
            if (t.name == names[^1])
            {
                var p = t; int i = names.Length - 1;
                while (i >= 0 && p != null && p.name == names[i]) { p = p.parent; i--; }
                if (i < 0) return t;
            }
            for (int i = 0; i < t.childCount; i++) { var r = Search(t.GetChild(i), names); if (r != null) return r; }
            return null;
        }
        // The launcher of a mount can sit under another parent than in the files: accept the bone if its last two names (or a turret's own name) occur only once.
        static Transform Only(Transform root, string path)
        {
            var names = path.Split('/'); var last = names[^1]; var parent = names.Length > 1 && last.StartsWith("weapon_") ? names[^2] : null;
            if (!last.StartsWith("turret_") && !last.StartsWith("weapon_")) return null;
            var found = new List<Transform>(); Named(root, last, parent, found); return found.Count == 1 ? found[0] : null;
        }
        static void Named(Transform t, string name, string parent, List<Transform> found)
        {
            for (int i = 0; i < t.childCount; i++) { var c = t.GetChild(i); if (c.name == name && (parent == null || t.name == parent)) found.Add(c); Named(c, name, parent, found); }
        }
        static string PathOf(Transform t, Transform root) { var s = t.name; for (var p = t.parent; p != null && p != root; p = p.parent) s = p.name + "/" + s; return s; }
        internal static void Relink() => Guard.Run("late parts", () =>
        {
            for (int i = Late.Count - 1; i >= 0; i--)
            {
                var (root, tag, until) = Late[i];
                if (root == null || root.WasCollected) { Late.RemoveAt(i); continue; }
                var path = Spot(tag);
                if (Time.unscaledTime > until) { Guard.Once($"{path}: bone not found on {root.name}, the part stays fixed."); Late.RemoveAt(i); continue; }
                var bone = Bone(root, path) ?? Mounted(root, path) ?? Only(root, path); if (bone == null) continue;
                var parts = new List<Transform>(); Collect(root, "FAM_" + tag, parts); if (parts.Count == 0) continue;      // the model itself is not there yet
                var move = parts.Where(p => p.parent != bone).ToList(); foreach (var p in move) p.SetParent(bone, true);
                if (move.Count > 0) Guard.Once($"{path}: {move.Count} part(s) joined late to {PathOf(bone, root)}.");
                Late.RemoveAt(i);
            }
        });
        static void Collect(Transform t, string name, List<Transform> found)
        {
            for (int i = 0; i < t.childCount; i++) { var c = t.GetChild(i); if (c.name == name || c.name == name + "_L1" || c.name == name + "_L2") found.Add(c); else Collect(c, name, found); }
        }
    }
#endif
}
