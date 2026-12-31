"""usage: python build.py <vanilla db dir> <output dir> [<Freedom Arrow db dir>]   -> writes the additive pack (one JSON file per table) and checks it.
With the third folder (tables from fa_apply.py) it builds the Freedom Arrow edition: country 6, their stats, prices and models."""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from builder import Builder, N, TS
import roster
db, out = sys.argv[1:3]; FA = sys.argv[3] if len(sys.argv) > 3 else None
if FA:
    from builder_fa import FaBuilder
    b = FaBuilder(FA, db)
else: b = Builder(db)
TR_ID, BUDGET = b.country, 5250 if FA else 5000
b.out["Countries"].append(dict(Id=TR_ID, Name="Turkiye", UIName="tr_country_name", FlagFileName="turkiye flag", MaxPoints=2 * BUDGET, Hidden=False, ContentMembership=-1))
CATS = ["Recon", "Infantry", "Combat", "Support", "Logistics", "Helicopters", "Air"]
SPECS = [  # Id, name, key, icon, illustration, points per category (sum 5000)
    (141, "Commando Brigades", "cmd", "SPEC_TR_CMD", "US_SPEC_AIRBORNE", (500, 1250, 500, 1000, 0, 500, 1250)),
    (142, "Armoured Corps", "arm", "SPEC_TR_ARM", "US_SPEC_ARMORED", (750, 1250, 1750, 1250, 0, 0, 0)),
    (143, "Special Forces Command", "sof", "SPEC_TR_SOF", None, (1000, 1250, 0, 750, 0, 750, 1250)),
    (144, "Amphibious Marine Brigade", "mar", "SPEC_TR_MAR", "US_SPEC_USMC", (750, 1000, 1250, 1000, 0, 1000, 0)),
    (145, "Thunder Corps", "thu", "SPEC_TR_THU", None, (1000, 1500, 250, 1000, 0, 500, 750))]
ill = {s["Id"]: s["Illustration"] for s in b.v["Specializations"]}
fall = {143: ill[13], 145: ill[6]}
roster.build(b)
cnt = collections.Counter((a["SpecializationId"], b.ix["Units"][a["UnitId"]]["CategoryType"]) for a in b.out["SpecializationAvailabilities"])
for sid, name, k, icon, il, pts in SPECS:
    pts = list(pts); pts[pts.index(max(pts))] += BUDGET - sum(pts)      # Freedom Arrow gives every specialization 250 more
    r = dict(Id=sid, CountryId=TR_ID, Name=name, UIName=f"tr_spec_{k}_name", UIDescription=f"tr_spec_{k}_description", Icon=icon, Illustration=il or fall[sid], ShowInHangar=True, ContentMembership=-1)
    slots = [min(8, cnt[(sid, i)]) for i in range(7)]
    for i, c in enumerate(CATS): r[c + "Slots"] = slots[i]
    r["MaxSlots"] = sum(slots)
    for i, c in enumerate(CATS): r[c + "Points"] = pts[i]
    b.out["Specializations"].append(r); b.ix["Specializations"][sid] = r

if FA:
    from builder_fa import own_models
    json.dump(own_models(b), open(f"{out}/../models_fa.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# Turkish spelling for everything the player reads (the game ships a Turkish localisation, so its fonts carry these letters)
TR = [("Kesif", "Keşif"), ("Mangasi", "Mangası"), ("Tugayi", "Tugayı"), ("Suvari", "Süvari"), ("Izci", "İzci"), ("Nisanci", "Nişancı"), ("Agir Silah", "Ağır Silah"), ("Istihkam", "İstihkâm"), ("Avcilari", "Avcıları"),
      ("Firtina", "Fırtına"), ("Kasirga", "Kasırga"), ("HISAR", "HİSAR"), ("SIPER", "SİPER"), ("KARAOK", "KARAOK"), ("Gokdogan", "Gökdoğan"), ("Bozdogan", "Bozdoğan"), ("Gokhan", "Gökhan"),
      ("Simsek", "Şimşek"), ("Kemankes", "Kemankeş"), ("OZGUR", "ÖZGÜR"), ("OKK", "ÖKK"), ("POH", "PÖH"), ("Hurjet", "Hürjet"), ("GURZ", "GÜRZ"), ("AKINCI", "AKINCI"), ("Zipkin", "Zıpkın"), ("Atilgan", "Atılgan"), ("Kirpi", "Kirpi"), ("Akbaba", "Akbaba")]
def tr(v):
    if isinstance(v, str):
        for a, c in TR: v = v.replace(a, c)
    return v
for t, cols in (("Units", ["HUDName"]), ("Weapons", ["HUDName"]), ("Ammunitions", ["HUDName"]), ("Options", ["UIName"])):
    for r in b.out[t]:
        for c in cols:
            if r[c] and not r[c].startswith(("Custom_", "dlc_", "ui_")): r[c] = tr(r[c])

# ---- checks ----
err = []
FK = {"UnitArmors": [("UnitId", "Units"), ("ArmorId", "Armors")], "UnitPropulsions": [("UnitId", "Units"), ("MobilityId", "Mobility")], "SensorUnits": [("UnitId", "Units"), ("SensorId", "Sensors")],
      "UnitAbilities": [("UnitId", "Units"), ("AbilityId", "Abilities")], "TurretUnits": [("UnitId", "Units"), ("TurretId", "Turrets")], "TurretWeapons": [("TurretId", "Turrets"), ("WeaponId", "Weapons")],
      "WeaponAmmunitions": [("UnitId", "Units"), ("WeaponId", "Weapons"), ("AmmunitionId", "Ammunitions")], "SquadWeapons": [("UnitId", "Units"), ("WeaponId", "Weapons")], "SquadMembers": [("UnitId", "Units"), ("PrimaryWeaponId", "Weapons"), ("SpecialWeaponId", "Weapons")],
      "Modifications": [("UnitId", "Units")], "Options": [("ModificationId", "Modifications"), ("ArmorId", "Armors"), ("MobilityId", "Mobility"), ("MainSensorId", "Sensors"), ("ExtraSensorId", "Sensors"), ("Ability1Id", "Abilities"), ("Ability2Id", "Abilities"), ("Ability3Id", "Abilities"), ("ReplaceUnitId", "Units")] + [(k, "Turrets") for k in TS],
      "SpecializationAvailabilities": [("SpecializationId", "Specializations"), ("UnitId", "Units")], "TransportAvailabilities": [("SpecializationAvailabilityId", "SpecializationAvailabilities"), ("UnitId", "Units")], "Units": [("CountryId", "Countries")]}
b.ix["Countries"][TR_ID] = b.out["Countries"][0]
van = {n: {r["Id"] for r in b.v[n]} for n in N}
G = lambda t: collections.defaultdict(list)
for t in N:
    ids = [r["Id"] for r in b.out[t]]
    if len(ids) != len(set(ids)): err.append(f"{t}: duplicate Ids")
    if van[t] & set(ids): err.append(f"{t}: clashes with vanilla {sorted(van[t] & set(ids))[:3]}")
    want = set(b.v[t][0])
    for r in b.out[t]:
        opt = {k for k in set(r) ^ want}
        if opt: err.append(f"{t} {r['Id']}: columns differ {opt}")
        for c, tt in FK.get(t, []):
            if r[c] and r[c] not in b.ix[tt]: err.append(f"{t} {r['Id']}: {c}={r[c]} missing in {tt}")
by = {t: collections.defaultdict(list) for t in ("Modifications", "TurretUnits", "WeaponAmmunitions", "SquadWeapons", "SquadMembers", "UnitArmors", "UnitPropulsions", "SensorUnits", "UnitAbilities")}
for t in by:
    for r in b.out[t]: by[t][r["UnitId"]].append(r)
ob = collections.defaultdict(list)
for o in b.out["Options"]: ob[o["ModificationId"]].append(o)
basedefault = {u: base for _, u, _, base, _ in b.report}
def turret_check(key, u, base):
    """Every gun must find its bones: by its place in the turret list, by the slot of its option and, for cupolas, by the turret below."""
    T = b.ix["Turrets"]; mine = by["TurretUnits"][u]; place = {r["TurretId"]: i for i, r in enumerate(mine)}
    theirs = {}
    for r in b.idx["TurretUnits"][base]: theirs.setdefault((T[r["TurretId"]]["ModelFileName"], T[r["TurretId"]]["ParentTurretId"] is None), set()).add(r["Order"])
    for r in mine:
        t = T[r["TurretId"]]; p = t["ParentTurretId"]
        if p and p not in place: err.append(f"{key}: {t['Name']} stands on turret {p}, which the unit does not have")
        elif p and place[p] > place[t["Id"]]: err.append(f"{key}: {t['Name']} is listed before the turret it stands on")
        o = theirs.get((t["ModelFileName"], p is None))
        if o and r["Order"] not in o: err.append(f"{key}: {t['Name']} has order {r['Order']}, the base unit {sorted(o)}")
    ammo = {r["WeaponId"] for r in by["WeaponAmmunitions"][u] if r["Quantity"]}; armed = lambda ts, am: any(r["WeaponId"] in am for t in ts for r in b.tw[t])
    def first(x, mods, opts, rows):
        ts, om = [], set()
        for m in mods:
            os_ = sorted(opts[m["Id"]], key=lambda o: o["Order"]); om |= {o[k] for o in os_ for k in TS}
            if os_: d = next((o for o in os_ if o["IsDefault"]), os_[0]); ts += [d[k] for k in TS if d[k]]
        return ts + [r["TurretId"] for r in rows if r["TurretId"] not in om]
    if armed(first(base, b.idx["Modifications"][base], b.opts, b.idx["TurretUnits"][base]), {r["WeaponId"] for r in b.idx["WeaponAmmunitions"][base]}) \
       and not armed(first(u, by["Modifications"][u], ob, mine), ammo): err.append(f"{key}: no loaded gun in the first loadout, the base unit has one")
for key, u, name, base, bn in b.report:
    U = b.ix["Units"][u]
    if U["ContentMembership"] != -1: err.append(f"{key}: uses DLC base {bn}")
    if not by["UnitArmors"][u] or not by["UnitPropulsions"][u] or not by["SensorUnits"][u]: err.append(f"{key}: armour/mobility/sensor missing")
    tur = {r["TurretId"] for r in by["TurretUnits"][u]}; wam = {r["WeaponId"] for r in by["WeaponAmmunitions"][u]}
    for t in tur:
        for r in b.tw[t]:
            if r["WeaponId"] not in wam and b.wa.get(r["WeaponId"]): err.append(f"{key}: weapon {r['WeaponId']} on turret {t} has no ammunition")
    if U["Type"] != 2: turret_check(key, u, base)
    for m in by["Modifications"][u]:
        os_ = ob[m["Id"]]
        if len(os_) < 2 and not b.single_ok: err.append(f"{key}: modification {m['Name']} has {len(os_)} option")
        if sum(bool(o["IsDefault"]) for o in os_) > 1: err.append(f"{key}: {m['Name']} has several defaults")
        names = [o["UIName"] for o in os_]
        if len(set(names)) != len(names): err.append(f"{key}: {m['Name']} repeats option names {names}")
        if len({o["Order"] for o in os_}) != len(os_): err.append(f"{key}: option order clash")
        for o in os_:
            for k in TS:
                if o[k] and o[k] not in tur: err.append(f"{key}: option {o['UIName']} turret {o[k]} not in TurretUnits")
    if U["Type"] == 2:
        sw = {r["WeaponId"] for r in by["SquadWeapons"][u]}
        for r in by["SquadMembers"][u]:
            for c in ("PrimaryWeaponId", "SpecialWeaponId"):
                if r[c] and (r[c] not in sw or r[c] not in wam): err.append(f"{key}: soldier weapon {r[c]} not registered")
for s_ in b.out["Specializations"]:
    if sum(s_[c + "Points"] for c in CATS) != BUDGET: err.append(f"spec {s_['Id']} points")
seats = {u: b.ix["Units"][u]["InfantrySlots"] for u in b.ix["Units"]}
ta = collections.defaultdict(list)
for r in b.out["TransportAvailabilities"]: ta[r["SpecializationAvailabilityId"]].append(r["UnitId"])
for a in b.out["SpecializationAvailabilities"]:
    u = a["UnitId"]
    if b.ix["Units"][u]["Type"] == 2:
        n = max(len(by["SquadMembers"][x]) for x in [u] + [o["ReplaceUnitId"] for m in by["Modifications"][u] for o in ob[m["Id"]]])
        if not ta[a["Id"]]: err.append(f"{b.ix['Units'][u]['HUDName']}: infantry without transport")
        for t in ta[a["Id"]]:
            if seats[t] < n: err.append(f"{b.ix['Units'][u]['HUDName']} ({n} men) does not fit {b.ix['Units'][t]['HUDName']} ({seats[t]} seats)")
used = {a["UnitId"] for a in b.out["SpecializationAvailabilities"]} | {r["UnitId"] for r in b.out["TransportAvailabilities"]} | {o["ReplaceUnitId"] for o in b.out["Options"]}
for key, u, *_ in b.report:
    if u not in used: err.append(f"{key}: never available anywhere")
os.makedirs(out, exist_ok=True)
for t in N:
    if b.out[t]: json.dump(b.out[t], open(f"{out}/{t}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
with open(f"{out}/../unit_list.csv", "w", encoding="utf-8-sig") as f:
    f.write("Id,Turkish unit,3D model and picture borrowed from\n"); [f.write(f"{u},{tr(n)},{bn.strip()}\n") for _, u, n, _, bn in b.report]
print({t: len(b.out[t]) for t in N if b.out[t]}); print("slots", [(s_["Name"], s_["MaxSlots"]) for s_ in b.out["Specializations"]])
print("CHECKS:", "all passed" if not err else f"{len(err)} problems"); [print(" -", e) for e in err[:60]]
sys.exit(bool(err))
