// usage: MergeTest <folder with the 24 decrypted tables NN.json (vanilla, or Freedom Arrow applied)> <data/pack or data/pack_fa>  - exercises the exact merge code the mod runs in the game
using System.Text.Json; using System.Text.Json.Nodes; using TurkishForces;
string[] N = "Units Abilities UnitAbilities Ammunitions Armors Mobility FlyPresets UnitPropulsions Countries Turrets TurretUnits Weapons TurretWeapons WeaponAmmunitions SensorUnits Sensors SquadMembers SquadWeapons Modifications Options UnitArmors SpecializationAvailabilities Specializations TransportAvailabilities".Split(' ');
var enc = N.Select((n, i) => (n, PackMerge.Encrypt(File.ReadAllText(Path.Combine(args[0], $"{i:00}.json"))))).ToDictionary(x => x.n, x => x.Item2);
var pack = Directory.GetFiles(args[1], "*.json").ToDictionary(f => Path.GetFileNameWithoutExtension(f)!, f => JsonNode.Parse(File.ReadAllText(f))!.AsArray());
int turkey = (int)pack["Countries"][0]!["Id"]!; int bad = 0; void Check(string what, bool ok) { Console.WriteLine($"{(ok ? "PASS" : "FAIL")}  {what}"); if (!ok) bad++; }
bool Throws(Action a, string part) { try { a(); return false; } catch (InvalidDataException e) { return e.Message.Contains(part); } }
var sw = System.Diagnostics.Stopwatch.StartNew(); var m = PackMerge.Merge(pack, t => PackMerge.Decrypt(enc[t])); 
var final = N.ToDictionary(n => n, n => m.TryGetValue(n, out var v) ? PackMerge.Decrypt(PackMerge.Encrypt(v)) : PackMerge.Decrypt(enc[n])); Console.WriteLine($"merge + encrypt took {sw.ElapsedMilliseconds} ms");
Check("every pack table is a known game table", pack.Keys.All(N.Contains));
foreach (var n in N)
{
    using var a = JsonDocument.Parse(PackMerge.Decrypt(enc[n])); using var b = JsonDocument.Parse(final[n]); int va = a.RootElement.GetArrayLength(), vb = b.RootElement.GetArrayLength(), add = pack.TryGetValue(n, out var p) ? p.Count : 0;
    bool same = a.RootElement.EnumerateArray().Zip(b.RootElement.EnumerateArray()).All(z => z.First.GetRawText() == z.Second.GetRawText()); int ids = b.RootElement.EnumerateArray().Select(r => r.GetProperty("Id").GetInt32()).Distinct().Count();
    var shape = a.RootElement[0].EnumerateObject().Select(x => x.Name).ToHashSet(); bool cols = b.RootElement.EnumerateArray().Skip(va).All(r => shape.SetEquals(r.EnumerateObject().Select(x => x.Name)));
    bool kinds = b.RootElement.EnumerateArray().Skip(va).All(r => r.EnumerateObject().All(x => x.Value.ValueKind == JsonValueKind.Null || a.RootElement.EnumerateArray().Take(400).Any(o => K(o.GetProperty(x.Name)) == K(x.Value) ) ));
    bool ints = true; foreach (var c in shape) { bool isInt = a.RootElement.EnumerateArray().All(o => !o.GetProperty(c).GetRawText().Contains('.')); if (isInt && b.RootElement.EnumerateArray().Skip(va).Any(o => o.GetProperty(c).ValueKind == JsonValueKind.Number && o.GetProperty(c).GetRawText().Contains('.'))) { ints = false; Console.WriteLine($"   {n}.{c} is whole-number only in the game"); } }
    Check($"{n}: {va} vanilla + {add} new, vanilla untouched, unique Ids, same columns and value types", vb == va + add && same && ids == vb && cols && kinds && ints);
}
static string K(JsonElement e) => e.ValueKind is JsonValueKind.True or JsonValueKind.False ? "b" : e.ValueKind.ToString();
Check("Turkey is recognised after merging, not before", PackMerge.HasId(final["Countries"], turkey) && !PackMerge.HasId(PackMerge.Decrypt(enc["Countries"]), turkey));
Check("merging twice is refused instead of doubling rows", Throws(() => PackMerge.Merge(pack, t => final[t]), "already used"));
Check("a vanilla row removed by a game update is reported", Throws(() => PackMerge.Merge(pack, t => t == "Turrets" ? "[" + JsonNode.Parse(PackMerge.Decrypt(enc[t]))!.AsArray()[0]!.ToJsonString() + "]" : PackMerge.Decrypt(enc[t])), "does not exist"));
Check("a changed encryption format is reported", Throws(() => PackMerge.Decrypt(Convert.ToBase64String(new byte[64])), "unknown database format"));
Console.WriteLine(bad == 0 ? "ALL PASSED" : $"{bad} FAILED"); return bad;
