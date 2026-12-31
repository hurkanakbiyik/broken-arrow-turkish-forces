"""Freedom Arrow edition of the builder: the same Turkish roster, cloned from Freedom Arrow's own rows so that it follows their balance.
Prices follow their price of the donor unit, new weapon values keep their ratio to the original game, and some units use Freedom Arrow's models."""
import json
from builder import Builder, Fam, N, TS
r5 = lambda v: int(round(v / 5.0)) * 5
SENSOR = {1: 3}                       # recon sight in Freedom Arrow (they moved the vanilla recon units the same way)
WEAPON = {364: 60}                    # M249 T1 was removed there; M249E3 takes its place
MODEL = {"m48": 1281, "acv15apc": 1298, "tulpar": 1311}      # same skeleton as our donor, better looking model
C2, C0 = dict(CategoryType=2), dict(CategoryType=0)
SWAP = {   # key: another donor with everything that depends on it
    "altay": dict(base=1278, cost=255, ren={2019547: "ALTAY_FA"}, over=C2),
    "leo2a4": dict(base=1302, cost=140, ren={3300008: "RH120_FA"}, plate=(3300019, dict(KinArmorFront=0.85, HeatArmorFront=0.85))),
    "kaan": dict(base=1290, cost=240, ren={113: "BOZDOGAN", 118: "GOKDOGAN", 231: "GOKDOGAN", 379: "HGK82_FA", 377: "HGK84_FA", 392: "SDB"}, over=dict(Stealth=0.667, ModelFileName="US_F16block52")),
    "arma6": dict(base=1424, cost=35, mods={2021150: [(31380, None, 0), (31381, None, None)], 2021151: [(31383, None, 0), (31384, "40mm AGL", 5)]}, ren={3100049: "AGL40_FA"}, over=dict(InfantrySlots=8)),
    "firtina": dict(base=1425, cost=250, mods={2021168: [(31388, "MKE 155mm L/52", 0)]}, ren={646: "F155"}),
}
CAP = dict(HeatArmorFront=1000, KinArmorFront=700, HeatArmorSides=450)     # their best tanks: 1075 / 850 / 200-700
PLATE = {14: 2000455, 302: 2000012}   # M60 armour rows were renumbered

# ---- own 3D models ----
STRYKER = r"^turret_\d|^weapon_\d|^(Dragoon|ICV|RV|30mm|30mmJAVELIN)$|_skinned_(Dragoon|ICV|RV|30mm|30mmJAVELIN)$"      # their gun turrets stay
MATV = r"^turret_\d|^weapon_\d|^turret$|_skinned_turret$"; ASV = r"^turret_\d|^weapon_\d|^Turret (M1117|M1200|AAVP)$|_skinned_Turret "; PYLON = r"^turret_\d"
REAL = {   # unit: (model, donor parts that stay visible, length, width, height, weight in kg or None, text)
    "pars8": ("pars8", STRYKER, 8.0, 2.9, 2.4, 24500, "FNSS PARS III 8x8, built in Ankara and exported to Oman. Carries nine soldiers and swims."),
    "pars4": ("pars8", STRYKER, 8.0, 2.9, 2.4, 25000, "FNSS PARS IV for special forces: better mine protection than PARS III and a remote weapon station."),
    "pars_afv": ("pars8", STRYKER, 8.0, 2.9, 2.4, 26000, "PARS 8x8 with a 35 mm turret or a remote station with OMTAS missiles."),
    "pars8rec": ("pars8", STRYKER, 8.0, 2.9, 2.4, 25000, "PARS Alpha 8x8 with the engine at the front and a mast sight for reconnaissance."),
    "pars6": ("pars6", STRYKER, 7.0, 2.9, 2.4, 20000, "FNSS PARS 6x6 scout for the Turkish army and gendarmerie: thermal camera, laser and radar on a mast."),
    "kirpi1": ("kirpi4", MATV, 7.0, 2.5, 2.7, 16000, "BMC Kirpi (hedgehog), the mine resistant truck of the Turkish army since 2010. V-shaped hull, thirteen seats."),
    "kirpi_rec": ("kirpi4", MATV, 7.0, 2.5, 2.7, 16000, "Kirpi with observation equipment in place of the infantry squad."),
    "kirpi6": ("kirpi6", MATV, 7.3, 2.5, 2.7, 19000, "Three axle Kirpi with more room and payload."),
    "kirpi2": ("kirpi2", MATV, 7.2, 2.5, 2.7, 17500, "Second generation Kirpi with independent suspension and more firing ports."),
    "vuran": ("vuran", MATV, 6.2, 2.5, 2.7, 13500, "BMC Vuran 4x4 with a remote weapon station. Nine soldiers."),
    "cobra2": ("cobra2", ASV, 5.7, 2.5, 2.2, 13000, "Otokar Cobra II, larger and better protected than the first Cobra. Nine soldiers."),
    "ejder": ("ejder", ASV, 5.6, 2.5, 2.4, 14000, "Nurol Makina Ejder Yalçın 4x4. V-shaped hull, built for mines and roadside bombs."),
    "ejder_rec": ("ejder", ASV, 5.6, 2.5, 2.4, 14000, "Ejder Yalçın scout with a laser designator on the weapon station."),
    "zaha": ("zaha", "", 8.3, 3.3, 2.8, 30000, "FNSS ZAHA, the assault amphibian of the Turkish marines. Two water jets, eighteen marines, ÇAKA remote turret."),
    "kaplan_atgm": ("kaplan_sta", "", 5.5, 2.9, 2.6, 16000, "FNSS KAPLAN STA tank hunter: low tracked hull, unmanned turret with guided missiles."),
    "korkut": ("korkut", "", 5.6, 2.9, 3.6, 30000, "ASELSAN KORKUT: two 35 mm guns with airburst ammunition on an FNSS ACV-30 hull, with its own search radar."),
    "hisar_a": ("hisar_a", "", 5.7, 2.9, 4.6, 28000, "HİSAR-A: short range air defence missiles launched straight up from an ACV-30, radar on a folding mast."),
    "hisar_o": ("hisar_o", "", 7.4, 2.6, 3.2, 24000, "HİSAR-O+: medium range air defence missiles on a 6x6 truck, launched from an upright rack."),
    "siper": ("siper", "", 15.5, 2.8, 4.2, 38000, "SİPER: long range air defence by ASELSAN, Roketsan and TÜBİTAK SAGE. Launcher on a semi-trailer."),
    "bora": ("bora", "", 12.0, 2.9, 3.2, 40000, "Roketsan BORA: 610 mm ballistic missile with a range of 280 km, on an 8x8 truck."),
    "t300": ("kasirga", "", 11.5, 2.9, 3.4, 38000, "T-300 Kasırga with four tubes for the 300 mm TRG-300 guided rocket."),
    "pusu": ("pusu", "", 5.3, 2.0, 2.2, 3000, "Roketsan's pickup with a raised launcher for Cirit and UMTAS missiles. Easy to hide, no armour."),
    "tb2": ("tb2", "", 6.5, 12.0, 2.2, 650, "Bayraktar TB2 used only for observation. Its camera finds targets for artillery."),
    "tb2s": ("tb2", PYLON, 6.5, 12.0, 2.2, 700, "Bayraktar TB2S with satellite link and MAM guided munitions. 12 m span, 27 hours in the air."),
    "akinci": ("akinci", PYLON, 12.2, 20.0, 4.1, 6000, "Bayraktar AKINCI: twin turboprop attack drone, 20 m span, 1,500 kg of weapons up to the SOM cruise missile."),
    "aksungur": ("aksungur", PYLON, 12.0, 20.0, 3.8, 3300, "TAI AKSUNGUR: twin engine, twin boom drone that carries 750 kg for up to two days."),
    "anka_s": ("anka", PYLON, 8.6, 17.5, 3.3, 1700, "TAI ANKA-S with satellite link, MAM-L and Cirit."),
    "anka_b": ("anka", PYLON, 8.6, 17.5, 3.3, 1650, "TAI ANKA-B, the earlier service version with radar and camera."),
    "anka3": ("anka3", "", 7.8, 4.0, 2.5, 6500, "TAI ANKA-3: jet powered flying wing with internal weapon bays, hard to find on radar."),
    "kaan": ("kaan", "", 21.0, 4.0, 4.5, 27000, "TUSAŞ KAAN, the national combat aircraft. Two engines, internal weapon bays, first flight in February 2024."),
    "hurjet": ("hurjet", PYLON, 13.4, 3.0, 4.1, 9500, "TUSAŞ HÜRJET: supersonic trainer and light attack aircraft, first flight in April 2023."),
    "t129b": ("atak", PYLON, 13.5, 3.0, 3.4, 5000, "TUSAŞ T129B ATAK with UMTAS and Cirit missiles and a 20 mm gun that follows the crew's helmets."),
    "t129a": ("atak", PYLON, 13.5, 3.0, 3.4, 4800, "T129A EDH, the early ATAK version with gun and unguided rockets."),
}
FLYING = ("tb2", "akinci", "aksungur", "anka", "anka3", "kaan", "hurjet")      # landing gear only in the armory

def own_models(b):
    """card pictures, sizes and texts of the units with their own model; returns the entries for the model loader"""
    out = {}; P = "../TurkishForces/models/tr_"
    for key, (m, keep, l, w, h, kg, text) in REAL.items():
        u = b.ix["Units"][b.units[key]]; u.update(PortraitFileName=f"TR_{m}", ThumbnailFileName=f"TR_{m}-Label", Length=l, Width=w, Height=h, Weight=type(u["Weight"])(kg), Description=text)
        mods = {x["Id"] for x in b.out["Modifications"] if x["UnitId"] == u["Id"]}
        for o in b.out["Options"]:
            if o["ModificationId"] in mods: o.update(ThumbnailOverride=None, PortraitOverride=None)
        fly = "_b" if m in FLYING else ""
        out[u["Name"]] = dict(file=f"{P}{m}.fam", battle=f"{P}{m}{fly}.fam", lods=[f"{P}{m}_l1.fam", f"{P}{m}_l2.fam"], align=False, keep=keep)
    labels(b); return out

LABEL_OPT = {("btr60", "RU_BTR82-Label"): "btrags", ("btr80", "Custom_Option_2A72"): "btr82", ("btr80", "Custom_Option_AG17_AGL"): "btrags", ("tulpar_mt", "US_BOOKER_50MM-Label"): "tulpar_mt50", ("korkut_t", "RU_DERIVACIYA_SOSNA-Label"): "korkut_ts"}
def labels(b):
    """own label (the white symbol in decks and lists) for every unit, drawn by labels/make.py"""
    for key, uid in b.units.items():
        b.ix["Units"][uid]["ThumbnailFileName"] = f"TR_{key}-Label"; mods = {x["Id"] for x in b.out["Modifications"] if x["UnitId"] == uid}
        for o in b.out["Options"]:
            if o["ModificationId"] in mods and o["ThumbnailOverride"]: o["ThumbnailOverride"] = f"TR_{LABEL_OPT.get((key, o['ThumbnailOverride'])) or LABEL_OPT.get((key, o['UIName'])) or key}-Label"

class FaBuilder(Builder):
    country, single_ok = 6, True
    def __init__(s, fadir, vandir):
        super().__init__(fadir)
        s.van = {n: {r["Id"]: r for r in json.load(open(f"{vandir}/{i:02d}.json", encoding="utf-8"))} for i, n in enumerate(N)}
        for m in s.van["Modifications"]:                       # options they deleted are still usable as templates for our own options
            have = {o["Id"] for o in s.opts[m]}
            if m in s.ix["Modifications"]: s.opts[m] = s.opts[m] + [dict(o, _old=1) for o in s.van["Options"].values() if o["ModificationId"] == m and o["Id"] not in have]
        s.notes = []

    def ratio(s, table, i, col):
        a, b = s.van[table].get(i), s.ix[table].get(i)
        return b[col] / a[col] if a and b and a.get(col) and b.get(col) else 1.0

    def ammo(s, aid, f):
        """fixed numbers in a weapon family were chosen against the original game: keep their ratio"""
        fam = s.fams[f]
        if not getattr(fam, "scaled", False):
            fam.scaled = True; base = fam.base if isinstance(fam.base, int) else None
            def fit(d, i): return {k: (round(v * s.ratio("Ammunitions", i, k), 2) if isinstance(v, float) and v and i else v) for k, v in d.items()}
            fam.stats = fit(fam.stats, base or aid); fam.per = {i: fit(d, (fam.base or {}).get(i, i) if isinstance(fam.base, dict) else base or i) for i, d in fam.per.items()}
        return super().ammo(aid, f)

    def add(s, table, row, **over):
        row = {k: v for k, v in row.items() if k != "_old"}
        if table == "Options" and over.get("Cost", 0) < 0: over["Cost"] = 0      # a cheaper loadout is free, never a refund
        return super().add(table, row, **over)

    def armor(s, base, name, hp=None, **mult):
        base = PLATE.get(base, base); r = s.ix["Armors"][base]          # all their tanks have the same health, so ours keep the donor's
        return super().armor(base, name, None, **{k: min(v, max(1.0, CAP[k] / r[k])) if k in CAP and r[k] else v for k, v in mult.items()})

    def unit(s, key, base, name, cost, mods=None, ren=None, qty=None, over=None, desc=None, armor=None, sensor=None, ability=None, mobility=None, hidden=False):
        if key in SWAP:
            w = dict(SWAP[key]); base, cost = w["base"], w["cost"]; mods, ren, qty, over, sensor, ability = w.get("mods"), w.get("ren"), None, w.get("over"), w.get("sensor"), None
            armor = None
            if "plate" in w: p, k = w["plate"]; armor = {p: s.armor(p, name, **k)}
        else:
            cost = max(10, r5(cost * s.ratio("Units", base, "Cost"))); over = dict(over or {})
            if key in MODEL:
                d = s.ix["Units"][MODEL[key]]; over.update({c: d[c] for c in ("ModelFileName", "PortraitFileName", "ThumbnailFileName")})
            if armor: armor = {PLATE.get(k, k): v for k, v in armor.items()}
            if sensor:
                have = {r["SensorId"] for r in s.idx["SensorUnits"][base]}; to = SENSOR.get(next(iter(sensor.values())), next(iter(sensor.values())))
                sensor = {h: to for h in have} if not set(sensor) & have else {k: SENSOR.get(v, v) for k, v in sensor.items()}
            if mods:
                mods = {m: v and [((o := tuple(x) + (None, None, {})[len(x) - 1:]), (o[0], o[1], o[2] if not o[2] else r5(o[2] * s.ratio("Options", o[0], "Cost")), o[3]))[1] for x in v] for m, v in mods.items()}
        return super().unit(key, base, name, cost, mods, ren, qty, over, desc, armor, sensor, ability, mobility, hidden)

    def squad(s, key, tmpl, name, cost, men, *a, **k):
        fix = lambda w: (WEAPON.get(w[0], w[0]), w[1]) if isinstance(w, tuple) else WEAPON.get(w, w)
        return super().squad(key, tmpl, name, max(10, r5(cost * min(1.2, s.ratio("Units", tmpl, "Cost")))), [(c, fix(p), fix(q)) for c, p, q in men], *a, **k)

def families(F):
    F["ALTAY_FA"] = Fam("MKE 120mm L/55", {2019537: "120mm APFSDS-T", 2019539: "120mm HEAT-MP", 2019546: "TANOK"})
    F["RH120_FA"] = Fam("Rh-120 L/44", {3300008: "DM43 APFSDS", 577: "DM12 HEAT"})
    F["HGK82_FA"] = Fam("HGK-82", pat=r"GBU-54 LJDAM"); F["HGK84_FA"] = Fam("HGK-84", pat=r"GBU-56 LJDAM")
    F["AGL40_FA"] = Fam("40mm AGL")
    aa = dict(Damage=4.0, GroundRange=600.0, LowAltRange=750.0)      # the values of their own twin 35mm guns
    F["AA35"] = Fam("KDC-02 35mm", "35mm ATOM", per={62: aa, 454: aa, 201: aa, 266: dict(Damage=2.0)}); F["AA35"].scaled = True
    for k in ("MG3", "M60", "FNMAG"): F[k].base = None        # their infantry machine guns have their own ammunition row
    return F
