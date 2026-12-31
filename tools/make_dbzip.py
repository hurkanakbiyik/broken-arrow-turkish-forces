"""usage: make_dbzip.py <decrypted vanilla tables> <data/pack> <data/text.json> <out db.zip>
Builds the scenario database the game loads by itself from a scenario's folder (no mod loader)."""
import json, sys, zipfile, os
N = "Units Abilities UnitAbilities Ammunitions Armors Mobility FlyPresets UnitPropulsions Countries Turrets TurretUnits Weapons TurretWeapons WeaponAmmunitions SensorUnits Sensors SquadMembers SquadWeapons Modifications Options UnitArmors SpecializationAvailabilities Specializations TransportAvailabilities".split()
db, pack, text, out = sys.argv[1:5]
L = lambda p: json.load(open(p, encoding="utf-8-sig"))
eng = L(text)["eng"]; full = {}; van = {}
for i, n in enumerate(N):
    van[n] = L(f"{db}/{i:02d}.json"); p = f"{pack}/{n}.json"
    new = L(p) if os.path.exists(p) else []
    for r in new:
        for k in ("UIName", "UIDescription"):
            if r.get(k) in eng: r[k] = eng[r[k]]            # no translation files here, so write the text itself
    full[n] = van[n] + new
icon = {s["Illustration"]: s["Icon"] for s in van["Specializations"]}
for s in full["Specializations"]:
    if s["CountryId"] == 4: s["Icon"] = icon.get(s["Illustration"], "SPEC_US_Armored")   # own pictures need the DLL; borrow existing ones
# The editor's unit list only has Russia and USA buttons and skips specs of other countries. This extra "US" spec holds
# every Turkish unit, so its button (Russian Mechanized emblem, in the USA row) works as the Turkish filter.
FILTER = 146
base = next(s for s in van["Specializations"] if s["Id"] == 3)
full["Specializations"].append({**base, "Id": FILTER, "Name": "TR all units", "UIName": "Türkiye - all units", "UIDescription": "Every Turkish unit. Made for filtering in the mission editor.",
    "Icon": "SPEC_RU_Mechanized", **{k: 7 for k in base if k.endswith("Slots") and k != "MaxSlots"}, "MaxSlots": 49})
row = max(r["Id"] for r in full["SpecializationAvailabilities"]) + 1000
for i, u in enumerate(u for u in full["Units"] if u["CountryId"] == 4):
    full["SpecializationAvailabilities"].append({"Id": row + i, "SpecializationId": FILTER, "UnitId": u["Id"], "MaxAvailabilityXp0": 4, "MaxAvailabilityXp1": 2, "MaxAvailabilityXp2": 1, "MaxAvailabilityXp3": 0})
os.makedirs(os.path.dirname(out), exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n in N:
        # the game calls this table PlaneFlyPresets and its row type PlaneFlyPreset; unknown names are skipped, so write both
        for name in (["PlaneFlyPresets", "PlaneFlyPreset"] if n == "FlyPresets" else [n]): z.writestr(name + ".json", json.dumps(full[n], ensure_ascii=False, indent=1))
# read back and check
z = zipfile.ZipFile(out); assert z.testzip() is None; bad = 0
for n in N:
    rows = json.loads(z.read(("PlaneFlyPresets" if n == "FlyPresets" else n) + ".json").decode("utf-8")); ids = {r["Id"] for r in rows}
    ok = rows[:len(van[n])] == van[n] and len(ids) == len(rows) and all(set(r) == set(van[n][0]) for r in rows); bad += not ok
    if not ok: print("FAIL", n)
left = [r["UIName"] for n in ("Countries", "Specializations") for r in full[n] if str(r["UIName"]).startswith("tr_")]
print("country:", full["Countries"][-1]); print("specs:", [(s["UIName"], s["Icon"]) for s in full["Specializations"] if s["CountryId"] == 4])
print("untranslated:", left); print("db.zip", os.path.getsize(out) // 1024, "KB,", len(z.namelist()), "tables,", "ALL PASSED" if not bad and not left else "FAILED")
