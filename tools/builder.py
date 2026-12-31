"""Builds Turkish faction rows by cloning vanilla rows. Every new row gets a new Id; vanilla rows are never changed."""
import json, re, copy, collections
N = "Units Abilities UnitAbilities Ammunitions Armors Mobility FlyPresets UnitPropulsions Countries Turrets TurretUnits Weapons TurretWeapons WeaponAmmunitions SensorUnits Sensors SquadMembers SquadWeapons Modifications Options UnitArmors SpecializationAvailabilities Specializations TransportAvailabilities".split()
PER_UNIT = "UnitArmors UnitPropulsions SensorUnits UnitAbilities TurretUnits WeaponAmmunitions".split()
TS = [f"Turret{i}Id" for i in range(21)]
KEEP = object()

class Fam:
    """A named Turkish weapon family: what the cloned weapon and its ammunition are called, plus stat overrides."""
    def __init__(s, hud, ammo=None, pat=None, base=None, per=None, w=None, **stats):
        s.hud, s.ammo, s.pat, s.base, s.per, s.w, s.stats = hud, ammo or hud, pat, base, per or {}, w or {}, stats

class Builder:
    country = 4
    single_ok = False   # allow modifications with one option
    def __init__(s, dbdir, unit0=140000, row0=140000):
        s.v = {n: json.load(open(f"{dbdir}/{i:02d}.json", encoding="utf-8")) for i, n in enumerate(N)}
        s.ix = {n: {r["Id"]: r for r in s.v[n]} for n in N}
        s.out = {n: [] for n in N}
        s.nid = {n: row0 for n in N}; s.nid["Units"] = unit0
        s.idx = {}
        for t in PER_UNIT + ["SquadMembers", "SquadWeapons", "Modifications"]:
            m = collections.defaultdict(list)
            for r in s.v[t]: m[r["UnitId"]].append(r)
            s.idx[t] = m
        s.opts = collections.defaultdict(list)
        for o in s.v["Options"]: s.opts[o["ModificationId"]].append(o)
        s.tw = collections.defaultdict(list)
        for r in s.v["TurretWeapons"]: s.tw[r["TurretId"]].append(r)
        s.wa = collections.defaultdict(collections.Counter)
        for r in s.v["WeaponAmmunitions"]: s.wa[r["WeaponId"]][(r["AmmunitionId"], r["Quantity"])] += 1
        s.cache = {}; s.fams = {}; s.units = {}; s.report = []

    def add(s, table, row, **over):
        r = copy.deepcopy(row); r.update(over); r["Id"] = s.nid[table]; s.nid[table] += 1
        s.out[table].append(r); s.ix[table][r["Id"]] = r
        return r["Id"]

    def once(s, key, make):
        if key not in s.cache: s.cache[key] = make()
        return s.cache[key]

    # ---- weapons ----
    def ammo(s, aid, f):
        fam = s.fams[f]; base = (fam.base.get(aid, aid) if isinstance(fam.base, dict) else fam.base) or aid
        ck = base if not fam.per and isinstance(fam.ammo, str) else (aid, base)
        def make():
            row = s.ix["Ammunitions"][base]; over = {}
            for k, v in {**fam.stats, **fam.per.get(aid, {})}.items():
                if k not in row: raise KeyError(k)
                over[k] = v(row[k]) if callable(v) else v
            hud = fam.ammo if isinstance(fam.ammo, str) else fam.ammo.get(aid, row["HUDName"])
            return s.add("Ammunitions", row, Name=f"TR {f} {row['Name']}", HUDName=hud, **over)
        return s.once(("a", ck, f), make)

    def weapon(s, wid, f):
        def make():
            row = s.ix["Weapons"][wid]
            return s.add("Weapons", row, Name=f"TR {f} {row['Name']}", HUDName=s.fams[f].hud, **s.fams[f].w)
        return s.once(("w", wid, f), make)

    def turret(s, tid, ren):
        """Clone of a turret with some weapons swapped for Turkish ones; unchanged turrets are shared."""
        use = tuple(sorted((r["WeaponId"], ren[r["WeaponId"]]) for r in s.tw[tid] if r["WeaponId"] in ren))
        if not use: return tid
        def make():
            row = s.ix["Turrets"][tid]
            n = s.add("Turrets", row, Name=f"TR {'+'.join(f for _, f in use)} {row['Name']}")
            d = dict(use)
            for r in s.tw[tid]:
                w = r["WeaponId"]
                s.tw[n].append(s.ix["TurretWeapons"][s.add("TurretWeapons", r, TurretId=n, WeaponId=s.weapon(w, d[w]) if w in d else w)])
            return n
        return s.once(("t", tid, use), make)

    def child(s, tid, parent):
        """Clone of a cupola that stands on another turret than the original."""
        def make():
            n = s.add("Turrets", s.ix["Turrets"][tid], Name=f"{s.ix['Turrets'][tid]['Name']} [on {parent}]", ParentTurretId=parent)
            for r in list(s.tw[tid]): s.tw[n].append(s.ix["TurretWeapons"][s.add("TurretWeapons", r, TurretId=n)])
            return n
        return s.once(("c", tid, parent), make)

    # ---- vehicles, aircraft ----
    def unit(s, key, base, name, cost, mods=None, ren=None, qty=None, over=None, desc=None, armor=None, sensor=None, ability=None, mobility=None, hidden=False):
        """mods: {vanilla modification Id: [option specs]}; an option spec is (option Id, name, cost, {extra}).
        extra: sub={turret: turret or (turret, family)}, set={field: value}, default=True."""
        mods, ren, qty = mods or {}, ren or {}, qty or {}
        B = s.ix["Units"][base]
        u = s.add("Units", B, HUDName=name, Name=name, CountryId=s.country, Cost=cost, OriginalName=None, IsUnitModification=hidden, **(over or {}))
        s.units[key] = u
        s.report.append((key, u, name, base, B["HUDName"]))
        for t, repl in (("UnitArmors", armor), ("SensorUnits", sensor), ("UnitAbilities", ability), ("UnitPropulsions", mobility)):
            col = {"UnitArmors": "ArmorId", "SensorUnits": "SensorId", "UnitAbilities": "AbilityId", "UnitPropulsions": "MobilityId"}[t]
            rows = s.idx[t][base]; m = repl or {}
            have = []
            for r in rows:
                x = m.get(r[col], r[col])
                if x and x not in have: have.append(x); s.add(t, r, UnitId=u, **{col: x})
            s.cache[("have", u, t)] = have
        tur, order = {}, {}
        wa = {}            # weapon -> list of (ammo, qty, order)
        for r in s.idx["WeaponAmmunitions"][base]:
            wa.setdefault(r["WeaponId"], []).append((r["AmmunitionId"], qty.get((r["WeaponId"], r["AmmunitionId"]), qty.get(r["WeaponId"], r["Quantity"])), r.get("Order", 0)))
        need = {}
        slot = {r["TurretId"]: (i, r["Order"]) for i, r in reversed(list(enumerate(s.idx["TurretUnits"][base])))}
        came = {}          # turret of this unit -> [turrets of the base unit it stands for, place in the base unit's list]
        opts = []          # the option rows written for this unit
        def use_t(t, extra=None, was=None):
            """register turret t (vanilla Id) for this unit in the place of turret `was`, return the Id to reference"""
            if not t: return t
            was = was or t
            rr = dict(ren)
            if extra:   # rename the main weapon only, never the machine guns mounted next to it
                ws = [r["WeaponId"] for r in s.tw[t]]; big = [w for w in ws if s.ix["Weapons"][w]["Type"] not in (27, 28, 61)] or ws
                rr = {w: extra for w in big}
            n = s.turret(t, rr)
            tur[n] = 1
            o = came.setdefault(n, [set(), slot.get(was, (999, 0))]); o[0].add(was); o[1] = min(o[1], slot.get(was, (999, 0)))
            for r in s.tw[t]:
                w = r["WeaponId"]; f = rr.get(w)
                src = wa.get(w) or [(a, q, 0) for (a, q), _ in s.wa[w].most_common(1)]
                if w not in wa and w in qty: src = [(a, qty[w], o) for a, q, o in src]
                nw = s.weapon(w, f) if f else w
                loc = {}
                for a, q, o in src:
                    k2 = (nw, s.ammo(a, f) if f else a); loc[k2] = (loc.get(k2, (0, 0))[0] + q, o)
                need.update(loc)
            return n
        fixed = {r["TurretId"] for r in s.idx["TurretUnits"][base]}
        modt = set()
        for m in s.idx["Modifications"][base]:
            for o in s.opts[m["Id"]]:
                for k in TS: modt.add(o[k])
        inmods = bool(modt - {0})
        for r in s.idx["TurretUnits"][base]:
            t = r["TurretId"]
            if t not in modt: use_t(t)
        for m in sorted(s.idx["Modifications"][base], key=lambda x: x["Order"]):
            spec = mods.get(m["Id"], KEEP)
            if spec is None: continue
            src = {o["Id"]: o for o in s.opts[m["Id"]]}
            if spec is KEEP: spec = [(o["Id"], None, None, {}) for o in sorted(src.values(), key=lambda o: o["Order"])]
            mid = s.add("Modifications", m, UnitId=u, Name=f"TR {key} {m['Name']}")
            spec = [tuple(x) + (None, None, {})[len(x) - 1:] if len(x) < 4 else x for x in spec]
            anyd = any(x[3].get("default") for x in spec) or any(src[x[0]]["IsDefault"] for x in spec)
            seen_default = False
            explicit = any(x[3].get("default") for x in spec)
            for i, (oid, nm, c, ex) in enumerate(spec):
                o = src[oid]; f = {}
                sub = ex.get("sub", {})
                changed = False
                for k in TS:
                    t = o[k]
                    if not t: continue
                    t2 = ex["all"] if "all" in ex and s.tw[t] else sub.get(t, t); fam = None
                    if isinstance(t2, tuple): t2, fam = t2
                    f[k] = use_t(t2, fam, t); changed |= f[k] != t
                for col, repl in (("ArmorId", armor), ("MobilityId", mobility), ("MainSensorId", sensor), ("ExtraSensorId", sensor), ("Ability1Id", ability), ("Ability2Id", ability), ("Ability3Id", ability)):
                    if o[col] and repl and o[col] in repl: f[col] = repl[o[col]]
                f.update(ex.get("set", {}))
                for col, t in (("ArmorId", "UnitArmors"), ("MobilityId", "UnitPropulsions"), ("MainSensorId", "SensorUnits"), ("ExtraSensorId", "SensorUnits"), ("Ability1Id", "UnitAbilities"), ("Ability2Id", "UnitAbilities"), ("Ability3Id", "UnitAbilities")):
                    x = f.get(col, o[col]); have = s.cache[("have", u, t)]
                    if x and x not in have:
                        have.append(x)
                        c2 = {"UnitArmors": "ArmorId", "SensorUnits": "SensorId", "UnitAbilities": "AbilityId", "UnitPropulsions": "MobilityId"}[t]
                        s.add(t, {"Id": 0, "UnitId": u, c2: x})
                ui = nm or (s.autoname(o["UIName"], ren) if changed else o["UIName"])
                dflt = bool(ex.get("default")) if explicit else o["IsDefault"]
                if dflt and seen_default: dflt = False
                seen_default |= dflt
                row = s.add("Options", o, ModificationId=mid, Name=f"TR {key} {o['Name']}", Order=i, UIName=ui, Cost=o["Cost"] if c is None else c,
                      IsDefault=dflt, ReplaceUnitId=0, ReplaceUnitName=None, ThumbnailOverride=o["ThumbnailOverride"], **f)
                opts.append(s.ix["Options"][row])
        # A cupola names the turret it stands on. The game finds a gun's bones by its place in the unit's turret list and by that link,
        # so the list keeps the order of the base unit, and a cupola on a renamed turret gets its own copy with the new link.
        inopt = {o[k] for o in opts for k in TS}
        def stand(t, among):
            p = s.ix["Turrets"][t]["ParentTurretId"]; return sorted({n for n in among if p in came[n][0]}) if p else None
        def moved(t, new):
            if s.ix["Turrets"][t]["ParentTurretId"] == new: return t
            n = s.child(t, new); came.setdefault(n, [set(came[t][0]), came[t][1]]); return n
        final = {}
        for o in opts:
            here = [o[k] for k in TS if o[k]]
            for k in TS:
                if not o[k]: continue
                ps = stand(o[k], here) or stand(o[k], list(tur))
                if ps is not None:
                    if len(ps) != 1: raise ValueError(f"{key}: {s.ix['Turrets'][o[k]]['Name']} can stand on {ps}")
                    o[k] = moved(o[k], ps[0])
                final[o[k]] = 1
        for t in list(tur):
            if t in inopt: continue
            ps = stand(t, list(tur))
            if ps is None: final[t] = 1; continue
            # no parent left: the cupola of a gun this unit is not offered with
            for p in ps: final[moved(t, p)] = 1
        for t in sorted(final, key=lambda t: came[t][1]):
            s.add("TurretUnits", {"Id": 0, "UnitId": u, "TurretId": t, "Order": came[t][1][1]})
        for (w, a), (q, o) in need.items():
            s.add("WeaponAmmunitions", {"Id": 0, "UnitId": u, "WeaponId": w, "AmmunitionId": a, "Order": o, "Quantity": q})
        return u

    def autoname(s, ui, ren):
        h = ui.replace("Custom_Option_", "").replace("_", " ") if ui.startswith("Custom_Option_") else ui
        n = h
        for f in dict.fromkeys(ren.values()):
            if s.fams[f].pat: n = re.sub(s.fams[f].pat, s.fams[f].hud, n)
        n = re.sub(r"\b(\d+)x(?=[^\s\d])", r"\1x ", n)
        return n if n != h or n != ui and n.lower() != h.lower() else ui

    # ---- infantry ----
    def squad(s, key, tmpl, name, cost, men, tier="Line", ammo=None, over=None, sensor=None, ability=None, airdrop=None, alt=None, optname=None, pic=None, hidden=False):
        """men: list of (count, primary, special); weapons are vanilla Ids or (Id, family)."""
        B = s.ix["Units"][tmpl]
        u = s.add("Units", B, HUDName=name, Name=name, CountryId=s.country, Cost=cost, IsUnitModification=hidden, **(over or {}))
        s.units[key] = u; s.report.append((key, u, name, tmpl, B["HUDName"]))
        n = sum(c for c, _, _ in men)
        lab = {"Line": f"Armor Infantry {n}Men", "Shock": f"Armor Infantry Shock {n}Men", "Elite": f"Armor Infantry Elite {n}Men"}[tier]
        val = {"Line": 6, "Shock": 8, "Elite": 10}[tier]
        arm = next((a["Id"] for a in s.ix["Armors"].values() if a["Name"].strip() == lab), None)
        if arm is None:
            arm = s.add("Armors", s.ix["Armors"][82], Name=lab, ArmorValue=val, MaxHealthPoints=n * 5)
        s.add("UnitArmors", {"Id": 0, "UnitId": u, "ArmorId": arm})
        mob = 190 if airdrop or (airdrop is None and tier != "Line") else 11
        s.add("UnitPropulsions", {"Id": 0, "UnitId": u, "MobilityId": mob})
        s.add("SensorUnits", {"Id": 0, "UnitId": u, "SensorId": sensor or s.idx["SensorUnits"][tmpl][0]["SensorId"]})
        s.add("UnitAbilities", {"Id": 0, "UnitId": u, "AbilityId": ability or s.idx["UnitAbilities"][tmpl][0]["AbilityId"]})
        wt = lambda w: s.ix["Weapons"][w[0] if isinstance(w, tuple) else w]["Type"] if w else 0
        pool = [(m["ModelFileName"], wt(m["PrimaryWeaponId"]), wt(m["SpecialWeaponId"])) for m in s.idx["SquadMembers"][tmpl]]
        spare = list(pool)
        HEAVY = {206: "US_Army_M2", 75: "US_Army_M2", 205: "US_Marine_TOW", 144: "US_Marine_TOW", 147: "US_Marine_TOW"}
        def pick(p, sp):
            """prefer the template soldier who already carries the same kind of weapon"""
            hv = [w[0] if isinstance(w, tuple) else w for w in (p, sp) if w]
            for w in hv:
                if w in HEAVY and not any(wt(w) in (a, c) for _, a, c in pool): return HEAVY[w]
            for test in (lambda m: (m[1], m[2]) == (wt(p), wt(sp)), lambda m: sp and m[2] == wt(sp), lambda m: m[1] == wt(p), lambda m: True):
                for m in spare:
                    if test(m): spare.remove(m); return m[0]
            spare.extend(pool); return pick(p, sp)
        seen, k = {}, 0
        prio = list(range(n))
        for c, p, sp in men:
            for _ in range(c):
                ids = []
                for w in (p, sp):
                    if not w: ids.append(0); continue
                    w, f = w if isinstance(w, tuple) else (w, None)
                    wid = s.weapon(w, f) if f else w; ids.append(wid)
                    if wid not in seen:
                        cand = s.wa[w].most_common(1)[0][0]
                        a, q = cand
                        if ammo and (w, f) in ammo or ammo and w in ammo: q = ammo.get((w, f), ammo.get(w))
                        seen[wid] = (s.ammo(a, f) if f else a, q)
                dp = 1 if k == 0 else (2 if sp else 3 + (k % 2))
                s.add("SquadMembers", {"Id": 0, "DeathPriority": dp, "ModelFileName": pick(p, sp), "PrimaryWeaponId": ids[0], "SpecialWeaponId": ids[1], "UnitId": u}); k += 1
        for i, (w, (a, q)) in enumerate(seen.items()):
            s.add("SquadWeapons", {"Id": 0, "WeaponId": w, "Order": i, "UnitId": u})
            s.add("WeaponAmmunitions", {"Id": 0, "UnitId": u, "WeaponId": w, "AmmunitionId": a, "Order": 0, "Quantity": q})
        if alt:
            t = next(m for m in s.v["Modifications"] if m["Id"] == 401); o = next(x for x in s.v["Options"] if x["Id"] == 1476)
            mid = s.add("Modifications", t, UnitId=u, Name=f"TR {key} loadout")
            s.add("Options", o, ModificationId=mid, Name=f"TR {key} base", UIName=optname, ReplaceUnitId=u, Order=0, IsDefault=True, OptionPicture=pic, Cost=0, ThumbnailOverride=None)
            for i, (akey, aname, apic) in enumerate(alt, 1):
                a = s.ix["Units"][s.units[akey]]
                s.add("Options", o, ModificationId=mid, Name=f"TR {key} {akey}", UIName=aname, ReplaceUnitId=a["Id"], Order=i, IsDefault=False, OptionPicture=apic, Cost=a["Cost"] - cost, ThumbnailOverride=None)
        return u

    def armor(s, base, name, hp=None, **mult):
        """new armour plate: vanilla plate scaled per side, e.g. HeatArmorFront=1.2"""
        def make():
            r = s.ix["Armors"][base]; o = {k: int(r[k] * v) for k, v in mult.items()}
            if hp: o["MaxHealthPoints"] = hp
            return s.add("Armors", r, Name=f"TR {name}", **o)
        return s.once(("arm", base, name), make)

    def avail(s, spec, key, n, transports=()):
        a = s.add("SpecializationAvailabilities", {"Id": 0, "SpecializationId": spec, "UnitId": s.units[key], "MaxAvailabilityXp0": n, "MaxAvailabilityXp1": 0, "MaxAvailabilityXp2": 0, "MaxAvailabilityXp3": 0})
        for t in transports: s.add("TransportAvailabilities", {"Id": 0, "SpecializationAvailabilityId": a, "UnitId": s.units[t]})
