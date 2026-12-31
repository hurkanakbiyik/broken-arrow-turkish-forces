"""Turkish Armed Forces roster, after the RTAM fan concept (r2, July 2025). Numbers in brackets are vanilla row Ids."""
from builder import Fam
x = lambda k: (lambda v: round(v * k, 2))
def families():
    F = {}
    # guided weapons
    F["UMTAS"] = Fam("UMTAS", base=456, pat=r"JAGM|Hellfire( FF)?|TOW2?[AB]?( ATGM)?")
    F["OMTAS"] = Fam("OMTAS", base=44, pat=r"TOW2?[AB]?( ATGM)?|Javelin", GroundRange=750.0)
    F["KORNET"] = Fam("Kornet-E", "9M133", base=63)
    F["KARAOK"] = Fam("KARAOK", base=44, GroundRange=600.0)
    F["ERYX"] = Fam("ERYX", base=345, GroundRange=500.0)
    F["MILAN"] = Fam("MILAN 2", "MILAN 2", base=98, GroundRange=650.0)
    F["CIRIT"] = Fam("Cirit", pat=r"(Hydra )?APKWS( AAM)?|DAGR", GroundRange=x(1.1))
    F["CIRIT_T"] = Fam("Cirit", base=501, LowAltRange=0.0, HighAltRange=0.0)
    F["MAML"] = Fam("MAM-L", base=47, pat=r"Hellfire")
    F["MAMC"] = Fam("MAM-C", base=402, pat=r"Griffin")
    # bombs and stand-off weapons
    F["TEBER82"] = Fam("TEBER-82"); F["TEBER81"] = Fam("TEBER-81", base=351)
    F["HGK82"] = Fam("HGK-82"); F["HGK83"] = Fam("HGK-83"); F["HGK84"] = Fam("HGK-84")
    F["LGK82"] = Fam("LGK-82"); F["LGK83"] = Fam("LGK-83"); F["LGK84"] = Fam("LGK-84")
    F["SDB"] = Fam("GBU-39 SDB", pat=r"GBU-53 StormBreaker"); F["TOLUN"] = Fam("TOLUN")
    F["SOMJ"] = Fam("SOM-J"); F["SOM"] = Fam("SOM"); F["SIMSEK"] = Fam("Super Simsek", Damage=x(0.75))
    F["POPEYE"] = Fam("Popeye", Damage=x(1.4), GroundRange=2000.0); F["KEMANKES"] = Fam("Kemankes", base=402, GroundRange=1400.0)
    F["AKBABA"] = Fam("Akbaba", pat=r"AGM-88 HARM", GroundRange=4500.0)
    # air to air, SAM
    F["GOKDOGAN"] = Fam("Gokdogan", pat=r"AIM-120( AMRAAM)?")
    F["BOZDOGAN"] = Fam("Bozdogan", pat=r"AIM-9( Sidewinder)?", LowAltRange=x(1.1), HighAltRange=x(1.1))
    F["GOKHAN"] = Fam("Gokhan", LowAltRange=4500.0, HighAltRange=4500.0)
    F["SUNGUR"] = Fam("Sungur", LowAltRange=1100.0, HighAltRange=1100.0)
    F["HISARA"] = Fam("HISAR-A", LowAltRange=1000.0, HighAltRange=1000.0)
    F["HISARO"] = Fam("HISAR-O+", base=225)
    F["SIPER"] = Fam("SIPER"); F["HAWK"] = Fam("HAWK XXI", "MIM-23K")
    F["RAPIER"] = Fam("Rapier 2000", "Rapier Mk.2", base=28, LowAltRange=950.0, HighAltRange=950.0)
    # guns, artillery
    F["AA35"] = Fam("KDC-02 35mm", "35mm ATOM", per={62: dict(Damage=3.4, GroundRange=550.0, LowAltRange=850.0), 454: dict(Damage=3.4, GroundRange=550.0, LowAltRange=850.0),
                    201: dict(Damage=3.4, LowAltRange=900.0), 266: dict(Damage=2.0)})
    F["QUAD"] = Fam("M45 4x M2", "12.7x99mm", Damage=1.1, GroundRange=450.0, LowAltRange=550.0)
    F["AC35"] = Fam("KDC 35mm", {22: "35x228mm AP", 53: "35x228mm HE"}, base={22: 569, 53: 570}, pat=r"Bushmaster ?(II|2)?( autocannon)?")
    F["L7"] = Fam("L7A3 105mm", {23: "105mm APFSDS", 24: "105mm HESH"})
    F["L7V"] = Fam("L7A3 105mm", {23: "105mm APFSDS", 24: "105mm HESH"}, w=dict(AimTimeMin=1.5), GroundRange=650.0)
    F["M68"] = Fam("M68 105mm", {23: "105mm APFSDS", 24: "105mm HESH"})
    F["MKE120"] = Fam("MKE 120mm", {23: "120mm APFSDS-T", 24: "120mm HEAT-MP"}, base={23: 257, 24: 260})
    F["RH120"] = Fam("Rh-120 L/44", {257: "DM43 APFSDS", 260: "DM12 HEAT"})
    F["ALTAY"] = Fam("MKE 120mm L/55", {256: "120mm APFSDS-T", 253: "120mm HEAT-MP"}, per={256: dict(PenetrationAtMinRange=x(1.12), PenetrationAtGroundRange=x(1.12))}, GroundRange=700.0)
    F["CT105"] = Fam("Cockerill 105mm", {})
    F["F155"] = Fam("MKE 155mm L/52", {}); F["F155L"] = Fam("MKE 155mm L/52", {}, GroundRange=x(1.1))
    F["M110"] = Fam("M201A1 203mm", {}); F["T122"] = Fam("T-122 Sakarya", {}); F["T300"] = Fam("TRG-300", {})
    F["T230"] = Fam("TRLG-230", {928: "230mm HE", 929: "230mm Cluster"}); F["BORA"] = Fam("Bora", {218: "610mm HE", 566: "610mm Cluster"}, Damage=x(0.9))
    F["AGS17"] = Fam("AGS-17", "30mm VOG-17", base=99)
    F["PKT"] = Fam("PKT")
    # small arms
    F["MPT76"] = Fam("MPT-76", "7.62x51mm", base=274); F["G3"] = Fam("G3A7", "7.62x51mm", base=274)
    F["MPT55"] = Fam("MPT-55", "5.56x45mm"); F["HK33"] = Fam("HK33E A3", "5.56x45mm"); F["HK416"] = Fam("HK416", "5.56x45mm")
    F["KNT76"] = Fam("KNT-76", "7.62x51mm"); F["JNG90"] = Fam("JNG-90 Bora", "7.62x51mm", base=369); F["MAM15"] = Fam("MAM-15", "12.7x99mm")
    F["L115"] = Fam("L115A3 AWM", ".338 LM"); F["SSG08"] = Fam("SSG 08", ".308 Win"); F["M14"] = Fam("M14 DMR", "7.62x51mm", base=40); F["M82"] = Fam("M82A1", "12.7x99mm")
    F["MG3"] = Fam("MG3", "7.62x51mm", base=153); F["M60"] = Fam("M60", "7.62x51mm", base=153); F["FNMAG"] = Fam("FN MAG", "7.62x51mm", base=153)
    F["MINIMI"] = Fam("Minimi", "5.56x45mm"); F["MG4"] = Fam("MG4", "5.56x45mm"); F["HAR66"] = Fam("HAR-66 LAW", "66mm HEAT"); F["MGL"] = Fam("MKE MGL", "40x46mm")
    F["UTS15"] = Fam("UTS-15", "12ga SLUG")
    return F

# rifles and support weapons as (vanilla weapon Id, family)
MPT, G3, MPT55, HK33, HK416, MPT55K = (71, "MPT76"), (71, "G3"), (50, "MPT55"), (362, "HK33"), (722, "HK416"), (722, "MPT55")
KNT, JNG, MAM, AWM, SSG, M14, M82 = (54, "KNT76"), (73, "JNG90"), (56, "MAM15"), (674, "L115"), (64, "SSG08"), (57, "M14"), (56, "M82")
MG3, M60, MAG, MINI, MG4, PKM, RPK, SVD = (63, "MG3"), (63, "M60"), (63, "FNMAG"), (364, "MINIMI"), (364, "MG4"), 158, 501, 167
LAW, RPG, CG, MGL, M203, M320, UTS, FB = (1019, "HAR66"), 32, 36, (68, "MGL"), 58, 533, (45, "UTS15"), 590
STG, ERYX, KORN, KARA, OMT, MILAN, TOW, M2, MK19 = 65, (506, "ERYX"), 144, (62, "KARAOK"), (62, "OMTAS"), (147, "MILAN"), 205, 206, 75
FIRTINA, SPARROW = 247, 526   # M109A6 stand-in, AIM-7 pylon
CMD, ARM, SOF, MAR, THU = 141, 142, 143, 144, 145

def build(b):
    b.fams = families()
    if b.country == 6: import builder_fa; builder_fa.families(b.fams)
    U, S, A = b.unit, b.squad, b.armor
    R0 = dict(CategoryType=0)
    # ============ TRANSPORTS ============
    LAV8 = {4: [(15, "35mm turret", 20), (9, "12.7mm RCWS", 0)]}
    U("pars8", 22, "PARS III 8x8", 45, LAV8, {23: "AC35"}, over=dict(InfantrySlots=9))
    U("pars4", 22, "PARS IV 8x8", 50, {4: [(9, "12.7mm RCWS", 0), (15, "35mm turret", 25)]}, {23: "AC35"}, over=dict(InfantrySlots=9))
    U("kirpi1", 467, "Kirpi I 4x4", 45, {578: [(2047, None, 0), (2048, None, 5)]}, over=dict(InfantrySlots=13))
    U("kirpi6", 467, "Kirpi I 6x6", 50, {578: [(2047, None, 0), (2048, None, 5)]}, over=dict(InfantrySlots=15))
    U("kirpi2", 467, "Kirpi II", 50, {578: [(2047, None, 0), (2048, None, 5)]}, over=dict(InfantrySlots=13))
    U("vuran", 467, "Vuran MRAP", 45, {578: [(2047, None, 0), (2048, None, 0)]}, over=dict(InfantrySlots=9))
    U("t70", 81, "T-70 Black Hawk", 80, over=dict(InfantrySlots=12))
    U("s70a", 81, "S-70A-28D", 75, over=dict(InfantrySlots=12))
    U("uh1h", 159, "UH-1H", 60, {103: [(281, None, 0), (282, None, 5)], 104: [(283, None, 0), (284, None, 30)]}, over=dict(InfantrySlots=12))
    U("cougar_al", 159, "AS532 Cougar AL", 85, {103: [(281, None, 0), (2103, None, 10)], 104: [(283, None, 0), (285, "14x Cirit", 20)]}, {223: "CIRIT", 548: "CIRIT"}, over=dict(InfantrySlots=9))
    U("cougar_ul", 81, "AS532 Cougar UL", 75, over=dict(InfantrySlots=22))
    U("acv15ifv", 15, "ACV-15 IFV", 45, ren={25: "OMTAS"}, over=dict(InfantrySlots=11))
    U("acv15apc", 185, "ACV-15 APC", 35, over=dict(InfantrySlots=13))
    U("tulpar", 16, "Tulpar IFV", 80, ren={25: "UMTAS"}, over=dict(InfantrySlots=9))
    U("cobra2", 35, "Otokar Cobra II", 40, {12: [(28, None, 0), (29, None, 0), (30, None, 15)]}, over=dict(InfantrySlots=9))
    U("cobra1", 249, "Otokar Cobra I", 35, over=dict(InfantrySlots=6))
    U("ejder", 35, "Ejder 4x4 TTZA", 40, {12: [(28, None, 0), (29, None, 0), (30, None, 15)]}, over=dict(InfantrySlots=7))
    U("ejder_rec", 35, "Ejder 4x4 Recce", 60, {12: [(2085, "12.7mm RCWS, laser", 0), (2086, "Mk19 RCWS, laser", 0)]}, over=dict(InfantrySlots=7, **R0))
    U("engerek", 184, "Otokar Engerek", 40, {142: [(386, "AGS-17", 0), (384, None, 0)]}, {260: "AGS17"})
    U("btr60", 425, "BTR-60PB", 35, {527: [(1879, None, 0), (1987, None, 10)]}, over=dict(InfantrySlots=14))
    U("btr80", 425, "BTR-80", 45, over=dict(InfantrySlots=8))
    U("m113", 185, "M113A2T2", 30, over=dict(InfantrySlots=11))
    U("zaha", 78, "ZAHA", 65, over=dict(InfantrySlots=18))
    U("ab412", 159, "AB-412", 75, {103: [(281, None, 0), (2103, None, 10)], 104: [(283, None, 0), (284, None, 30)]}, over=dict(InfantrySlots=14))
    U("arma6", 29, "Arma 6x6", 55, over=dict(InfantrySlots=8))
    U("mi17", 7, "Mi-17-1V", 70, over=dict(InfantrySlots=21))

    # ============ COMMANDO BRIGADES ============
    S("cmd_recce", 65, "Komando Kesif", 80, [(2, PKM, 0), (4, MPT, LAW), (2, MPT, 0)], "Shock", airdrop=True)
    S("mak", 276, "MAK Timi", 75, [(1, MINI, 0), (1, 54, 0), (3, HK416, 0)], "Elite")
    U("akinci", 103, "Bayraktar AKINCI", 150, {74: [(207, "4x MAM-L", 20), (1555, "2x TEBER-82", 10), (1555, "8x GBU-39 SDB", 25, {"sub": {531: (550, "SDB")}}), (1555, "2x SOM-J", 60, {"sub": {531: (911, "SOMJ")}})],
        122: [(332, None, 0), (331, "4x MAM-L", 15), (331, "4x UMTAS", 30, {"sub": {1252: (157, "UMTAS")}}), (1557, "2x TEBER-81", 5, {"sub": {531: (531, "TEBER81")}}), (1558, "2x Bozdogan", 15)]}, {961: "MAML", 375: "TEBER82", 113: "BOZDOGAN"})
    U("pars6", 21, "PARS 6x6 Recon", 70, {19: [(757, None, 0), (51, None, 5), (1896, "35mm turret", 25), (1897, "35mm turret, OMTAS", 55)]}, {23: "AC35", 76: "OMTAS"}, over=dict(InfantrySlots=5))
    S("cmd_eryx", 147, "Komando Kornet", 85, [(1, PKM, 0), (2, MPT, KORN), (1, KNT, 0)], "Shock", hidden=True, airdrop=True)
    S("cmd_atgm", 147, "Komando ATGM", 95, [(1, MINI, 0), (2, MPT, KARA), (1, KNT, 0)], "Shock", airdrop=True, optname="2x KARAOK", pic="INF_JAVELIN", alt=[("cmd_eryx", "2x Kornet", "INF_KORNET")])
    S("cmd_mk19", 149, "Komando Mk19", 50, [(1, MK19, 0), (3, MPT, 0)], "Shock", hidden=True, airdrop=True)
    S("cmd_m2", 148, "Komando M2", 40, [(1, M2, 0), (3, MPT, 0)], "Shock", airdrop=True, optname="M2 Browning", pic="INF_M2", alt=[("cmd_mk19", "Mk19", "INF_MK19")])
    S("kmd1", 64, "1. Komando Tugayi", 90, [(1, PKM, 0), (1, JNG, 0), (6, MPT, LAW)], "Shock")
    S("kmd2at", 64, "2. Komando Tugayi", 85, [(1, MINI, 0), (1, MPT, RPG), (3, MPT, LAW), (2, MPT, 0)], "Shock", hidden=True)
    S("kmd2", 64, "2. Komando Tugayi", 75, [(2, MINI, 0), (3, MPT, M203), (2, MPT, 0)], "Shock", optname="Anti infantry", pic="INF_M249", alt=[("kmd2at", "Anti armor", "INF_RPG7L")])
    def tank(nm, hp, heat, kin, era=20, first="Standard", second="Reactive armor", h2=1.4, aps=0):
        """armour choices for the M60-based tanks: standard plate, reactive armour and (optionally) reactive armour plus APS"""
        base = A(14, nm, hp, HeatArmorFront=heat, KinArmorFront=kin); more = A(14, nm + " ERA", hp, HeatArmorFront=heat * h2, KinArmorFront=kin * 1.05, HeatArmorSides=1.6)
        opts = [(1904, first, 0, {"default": True, "set": {"ArmorId": base}}), (1904, second, era, {"set": {"ArmorId": more}})]
        if aps: opts.append((1904, second + ", APS", era + aps, {"set": {"ArmorId": more, "Ability1Id": 2}}))
        return dict(mods={532: opts}, armor={14: base, 302: 0})
    U("leo1a5", 14, "Leopard 1A5T Volkan", 110, ren={11: "L7V"}, sensor={2: 23}, **tank("Leopard 1A5T", 16, 0.8, 0.7, aps=30))
    U("leo1a3", 14, "Leopard 1A3T", 85, ren={11: "L7"}, **tank("Leopard 1A3T", 16, 0.7, 0.65, second="Up-armored", era=10, h2=1.2))
    U("kaplan_atgm", 187, "Kaplan STA", 80, ren={25: "UMTAS"})
    U("acv15atgm", 187, "ACV-15 TOW", 50)
    U("miclic", 185, "ACV-30 Engineer", 45, over=dict(InfantrySlots=6))
    U("hawk", 163, "HAWK XXI", 130, ren={236: "HAWK", 238: "HAWK"})
    U("t122", 92, "T-122 Sakarya", 110, {445: [(1605, "122mm HE", 25), (1606, "122mm Cluster", 75), (1609, "122mm Incendiary", 75)]}, {92: "T122", 571: "T122", 573: "T122", 712: "T122"})
    U("t300", 93, "TRG-300 Kasirga", 250, {446: [(1607, "300mm HE", 0), (1608, "300mm Cluster", 0), (1981, "TRG-300 guided HE", 100)]}, {93: "T300", 572: "T300", 677: "T300", 678: "T300"})
    U("bmc235", 52, "BMC 235-16", 40)
    U("m110", 422, "M110A2", 200, ren={636: "M110", 710: "M110"})
    U("hisar_a", 389, "HISAR-A", 100, {497: [(1795, "4x HISAR-A", 0), (1797, "6x HISAR-A", 30)]}, {619: "HISARA", 620: "HISARA"})
    U("cobra_f", 87, "AH-1F Cobra", 65, {61: [(1743, None, 30), (1744, None, 45), (179, None, 30)], 60: [(172, None, 10), (173, None, 30), (172, "14x Cirit", 20, {"sub": {162: (213, "CIRIT"), 723: (722, "CIRIT")}})]})
    U("cobra_s", 87, "AH-1S Cobra", 60, {61: [(1743, None, 30), (1744, None, 45), (178, None, 10)], 60: [(172, None, 10), (173, None, 30)]})
    U("c130e", 302, "C-130E", 90, over=dict(InfantrySlots=64))
    A2A = {299: [(854, "2x AIM-9 Sidewinder", 25), (855, "4x AIM-9 Sidewinder", 40), (856, "2x AIM-120 AMRAAM", 35), (857, "4x AIM-120 AMRAAM", 60), (858, "2x AIM-9, 2x AIM-120", 45)]}
    in82 = lambda fam, nm, c: (871, nm, c, {"sub": {529: (534, fam)}})
    U("f16b40", 285, "F-16C Block 40", 115, {**A2A, 301: [(867, None, 20), in82("LGK82", "4x LGK-82", 50), (871, "2x LGK-83", 60, {"sub": {529: (532, "LGK83")}}), (871, "2x LGK-84", 100, {"sub": {529: (533, "LGK84")}})],
        300: [(860, None, 35), (866, "2x HGK-83", 60, {"sub": {529: (532, "HGK83")}}), (866, "2x SOM-J", 75, {"sub": {529: (911, "SOMJ")}}), (864, None, None)]})
    U("f16b50", 285, "F-16C Block 50", 120, {**A2A, 301: [(867, None, 20), in82("LGK82", "4x LGK-82", 50), (868, None, None)], 300: [(860, None, 35), (861, None, None), (862, None, None)]})
    U("f16b50p", 285, "F-16C Block 50+", 140, {**A2A, 301: [(867, None, 20), in82("LGK82", "4x LGK-82", 50), in82("HGK82", "4x HGK-82", 50), (871, "2x HGK-84", 100, {"sub": {529: (533, "HGK84")}}), (871, "2x AGM-154 JSOW", 90, {"sub": {529: 551}})],
        300: [(860, None, 35), (866, "2x AGM-88 HARM", 80, {"sub": {529: 554}}), (861, None, None)]})
    TR_AA = {113: "BOZDOGAN", 118: "GOKDOGAN"}
    TRO = [(836, "2x Bozdogan", 25), (837, "4x Bozdogan", 40), (838, "2x Gokdogan", 35), (839, "4x Gokdogan", 60), (840, "2x Bozdogan, 2x Gokdogan", 45, {"default": True})]
    sb = lambda t, nm, c, k=850: (k, nm, c, {"sub": {551: t}})
    U("ozgur", 284, "F-16 OZGUR", 160, {295: TRO, 297: [(847, None, 20), sb((534, "LGK82"), "4x LGK-82", 50), sb((533, "LGK84"), "2x LGK-84", 100), (851, "8x GBU-39 SDB", 30), sb((911, "SOMJ"), "2x SOM-J", 75, 850)],
        296: [(2007, "2x Gokdogan", 35), sb((554, "AKBABA"), "2x Akbaba", 90, 845), (846, "8x GBU-39 SDB", 30), sb((911, "SIMSEK"), "2x Super Simsek", 50, 845)]}, {**TR_AA, 392: "SDB", 231: "GOKDOGAN"})

    # ============ ARMOURED CORPS ============
    S("suvari_aa", 277, "Suvari Izciler", 90, [(1, MPT, MGL), (2, MG3, 0), (1, KNT, 0), (1, MPT, STG), (5, MPT, 0)], hidden=True)
    S("suvari", 277, "Suvari Izciler", 85, [(1, MPT, MGL), (2, MG3, 0), (1, KNT, 0), (1, MPT, CG), (5, MPT, 0)], optname="Carl Gustaf", pic="INF_Carl_M3", alt=[("suvari_aa", "FIM-92 Stinger", "INF_STINGER_F")])
    S("army_snip", 278, "Keskin Nisanci", 80, [(1, AWM, 0), (1, KNT, 0), (1, MPT, 0)], "Shock")
    U("tulpar_rec", 21, "Tulpar Recon", 65, {19: [(757, None, 0), (51, None, 5), (52, None, 5)]})
    U("acv15rec", 15, "ACV-15 Recce", 60, ren={25: "OMTAS"}, over=dict(InfantrySlots=4, Stealth=0.8, **R0), sensor={2: 1})
    U("anka_s", 363, "ANKA-S", 90, {431: [(1548, "2x MAM-L", 10), (1550, "4x MAM-C", 15), (1548, "14x Cirit", 15, {"all": (213, "CIRIT")})], 432: [(1551, "2x MAM-L", 10), (1551, "2x UMTAS", 20, {"all": (157, "UMTAS")}), (1553, "4x MAM-C", 15)]}, {961: "MAML", 958: "MAML", 553: "MAMC"})
    S("sappers5", 146, "RPG Timi", 60, [(1, MG3, 0), (3, MPT, LAW), (1, MPT, M203)], hidden=True)
    S("rpgteam", 146, "RPG Timi", 60, [(3, MPT, RPG), (2, MPT, 0)], optname="3x RPG-7", pic="INF_RPG7L", alt=[("sappers5", "Sappers", "INF_LAW")])
    S("mech_eryx", 57, "Mekanize Piyade", 90, [(2, MG3, 0), (1, MPT, M203), (2, MPT, ERYX), (4, MPT, 0)])
    S("piyade", 62, "Piyade", 75, [(2, MG3, 0), (5, MPT, LAW), (3, MPT, M320)])
    S("stinger", 69, "FIM-92C Stinger", 85, [(2, MPT, STG), (2, MPT, 0)])
    S("agir", 66, "Agir Silah Timi", 100, [(1, M2, 0), (1, JNG, 0), (2, HK33, KARA), (5, HK33, 0)])
    U("m60tm", 14, "M60TM", 175, ren={11: "MKE120"}, qty={(11, 24): 22, (11, 23): 20}, sensor={2: 23}, **tank("M60TM", 18, 1.6, 1.9, aps=35))
    U("m60mzk", 14, "M60 MZK", 150, ren={11: "MKE120"}, qty={(11, 24): 22, (11, 23): 20}, sensor={2: 23}, **tank("M60 MZK", 17, 1.4, 1.6, aps=35))
    U("m60a3", 14, "M60A3 TTS", 85, ren={11: "M68"}, sensor={2: 23}, **tank("M60A3 TTS", 17, 1.0, 1.0))
    U("sabra", 14, "M60T Sabra", 160, ren={11: "MKE120"}, qty={(11, 24): 22, (11, 23): 20}, sensor={2: 23}, **tank("M60T Sabra", 17, 1.5, 1.75))
    U("leo2a4", 53, "Leopard 2A4 TR", 200, ren={42: "RH120"})
    U("tulpar_mt", 453, "Tulpar MT", 130, ren={657: "CT105"})
    U("m125", 189, "M125A1", 65)
    U("acv15mc", 40, "ACV-15 MC", 85)
    U("korkut_t", 211, "Tulpar Korkut", 120, {182: [(482, "35mm AHEAD", 0), (483, "35mm AHEAD, Sungur", 45)]}, {302: "AA35", 283: "SUNGUR"})
    U("gurz", 20, "GURZ", 120, {545: [(1935, "35mm, 2x Stinger", 0), (1936, "35mm, 4x Stinger", 50), (1938, "35mm, 4x Sungur", 70)]}, {40: "AA35", 26: "SUNGUR", 653: "SUNGUR"})
    U("firtina", FIRTINA, "T-155 Firtina", 200, ren={344: "F155L"})
    U("yavuz", FIRTINA, "T-155 Yavuz", 170, ren={344: "F155"})
    U("m270", 376, "M270A1 ATACMS", 200)
    U("seyit", 242, "Seyit 8x8", 75); U("bmc380", 390, "BMC 380-26", 55)

    # ============ SPECIAL FORCES COMMAND ============
    S("okk_snip", 68, "OKK Keskin Nisanci", 90, [(1, MAM, 0), (1, KNT, 0)], "Elite")
    S("jtac", 350, "JTAC Timi", 80, [(1, MG4, 0), (1, M14, 0), (1, HK416, RPG), (1, M82, 0), (1, HK416, 0)], "Elite", ability=28)
    U("tb2", 447, "Bayraktar TB2 ISR", 60)
    U("tb2s", 362, "Bayraktar TB2S", 75, {429: [(1542, "1x MAM-L", 5), (1544, "2x MAM-C", 10), (1544, "2x Kemankes", 20, {"sub": {748: (748, "KEMANKES")}})], 430: [(1545, "1x MAM-L", 5), (1547, "2x MAM-C", 10), (1547, "2x Kemankes", 20, {"sub": {748: (748, "KEMANKES")}})]}, {958: "MAML", 553: "MAMC"})
    U("anka3", 294, "ANKA-3", 190, {326: [(1031, "4x TOLUN", 20), (1028, "1x TEBER-82", 20), (1941, "1x SOM-J", 50)], 327: [(1036, "4x TOLUN", 20), (1033, "1x TEBER-82", 20), (1940, "1x SOM-J", 50)]}, {392: "TOLUN", 375: "TEBER82", 655: "SOMJ", 118: "GOKDOGAN"}, over=dict(CategoryType=0, Role=100))
    U("pusu", 6, "Roketsan Pusu", 60, {41: [(101, "4x Cirit", 0), (102, "UMTAS", 25, {"sub": {80: (80, "UMTAS")}})]}, {4: "CIRIT_T"}, over=dict(InfantrySlots=0, Stealth=0.8, **R0), sensor={2: 1})
    S("fist", 72, "FIST", 65, [(1, MINI, 0), (1, M14, 0), (1, MPT, M203), (1, MINI, LAW)], "Shock")
    S("okk_kmd", 177, "OKK Komando", 75, [(1, MINI, 0), (1, HK416, M203), (1, JNG, 0), (1, HK416, FB)], "Elite", over=dict(CategoryType=1, Role=36))
    S("okk_manga_dmr", 150, "OKK Manga", 120, [(2, MINI, 0), (3, MPT55K, M320), (2, MPT55K, LAW), (2, KNT, 0)], "Elite", hidden=True)
    S("okk_manga", 150, "OKK Manga", 120, [(2, MINI, 0), (3, MPT55K, M320), (2, MPT55K, LAW), (2, UTS, 0)], "Elite", optname="UTS-15", pic="INF_M1014", alt=[("okk_manga_dmr", "KNT-76 DMR", "INF_M110")])
    S("eng_cg", 449, "Istihkam CG", 85, [(1, MINI, 0), (2, 50, CG), (2, 50, LAW), (4, 50, 0)], "Shock")
    S("agl", 149, "AGL Timi", 55, [(2, MK19, 0), (2, MPT, 0)], "Shock")
    S("bordo_aa", 73, "Bordo Bereliler AA", 100, [(1, M60, 0), (2, 50, M203), (1, 50, CG), (1, 50, STG)], "Elite")
    U("siper", 251, "SIPER", 180, ren={347: "SIPER", 366: "SIPER"})
    U("korkut", 188, "Korkut", 95, ren={261: "AA35"})
    U("bora", 226, "BORA", 225, {201: [(527, "2x Bora HE", 0), (2080, "2x Bora Cluster", 0)]}, {316: "BORA", 711: "BORA"})
    U("m45", 188, "M113 M45 Quad", 55, ren={261: "QUAD"}, qty={261: 400})
    U("m939", 52, "M939 5T", 35, over=dict(InfantrySlots=10))
    U("rapier", 389, "Rapier 2000", 85, {497: [(1795, "4x Rapier", 0), (1797, "6x Rapier", 30)]}, {619: "RAPIER", 620: "RAPIER"})
    U("t129b", 86, "T129B ATAK", 115, {57: [(165, "14x Cirit", 20), (164, None, 30), (166, "8x UMTAS", 100)], 58: [(167, None, 0), (169, "14x Cirit", 20), (168, None, 30), (1745, "8x UMTAS", 100)], 59: [(170, None, 0), (1530, "4x ATAS", 40, {"sub": {717: 486}})]}, {611: "UMTAS", 223: "CIRIT", 548: "CIRIT"})
    U("yarasa", 262, "S-70 Yarasa", 105, over=dict(InfantrySlots=9))
    U("cn235", 302, "CN-235 CASA", 70, over=dict(InfantrySlots=35)); U("c160", 302, "C-160 Transall", 85, over=dict(InfantrySlots=61))
    U("f4e", 287, "F-4E 2020", 140, {308: [(900, None, 0), (902, None, None), (901, None, None)], 307: [(3341, None, 0), (894, None, None), (895, None, None), (2061, None, None)],
        306: [(888, None, None), (3339, None, None), (893, "2x LGK-84", 100, {"sub": {533: (533, "LGK84")}}), (893, "2x Popeye", 90, {"sub": {533: (235, "POPEYE")}}), (893, "2x SOM", 110, {"sub": {533: (911, "SOM")}})],
        305: [(883, "1x AIM-9, 1x AIM-7", 20, {"sub": {548: SPARROW}}), (885, None, None), (884, "2x AIM-9, 2x AIM-7", 40, {"sub": {548: SPARROW}})]})
    kb = lambda side, d: [(d[0], "1x Gokdogan", 20), (d[1], "2x Gokdogan", 35), (d[1], "2x Gokhan", 60, {"sub": {573: (573, "GOKHAN")}}), (d[2], "1x Akbaba", 50, {"sub": {554: (554, "AKBABA")}}), (d[3], "1x TEBER-82", 20), (d[4], "1x HGK-84", 75), (d[5], "1x SOM-J", 50)]
    U("kaan", 294, "MMU KAAN", 250, {326: kb(0, (1027, 1891, 1888, 1028, 1029, 1941)), 327: kb(1, (1032, 1890, 1889, 1033, 1034, 1940))}, {118: "GOKDOGAN", 231: "GOKDOGAN", 375: "TEBER82", 377: "HGK84", 655: "SOMJ"}, over=dict(Stealth=0.667))
    U("hurjet", 285, "Hurjet", 80, {299: [(854, "2x Bozdogan", 25), (855, "4x Bozdogan", 40), (857, "4x Gokdogan", 60)], 301: [(867, None, 20), (871, "2x HGK-82", 30, {"sub": {529: (531, "HGK82")}}), (871, "2x LGK-83", 60, {"sub": {529: (532, "LGK83")}})], 300: [(2108, "2x Bozdogan", 25), (860, "2x Gokdogan", 35), (864, None, None)]}, TR_AA)

    # ============ AMPHIBIOUS MARINES ============
    S("sat_at", 70, "SAT Komando", 105, [(1, RPK, 0), (1, 50, RPG), (3, 50, LAW), (1, SVD, 0), (3, 50, 0)], "Elite", hidden=True, over=R0)
    S("sat", 70, "SAT Komando", 100, [(1, RPK, 0), (1, 50, RPG), (1, SVD, 0), (1, 50, M203), (5, 50, 0)], "Elite", over=R0, optname="Anti infantry", pic="INF_M4A1", alt=[("sat_at", "Anti armor", "INF_RPG7L")])
    S("sas_snip", 76, "SAS Keskin Nisanci", 90, [(1, 56, 0), (4, 50, 0)], "Elite")
    S("sas_at", 61, "SAS Izci Timi", 80, [(1, MINI, 0), (2, MPT55, RPG), (3, MPT55, LAW)], "Elite", hidden=True)
    S("sas", 61, "SAS Izci Timi", 70, [(1, MINI, 0), (1, MPT55, M203), (1, MPT55, RPG), (3, MPT55, 0)], "Elite", optname="Anti infantry", pic="INF_M4A1", alt=[("sas_at", "Anti armor", "INF_RPG7L")])
    U("pars8rec", 21, "PARS Alpha 8x8 Recce", 75, {19: [(51, None, 0), (757, None, 0), (52, None, 5)]}, over=dict(InfantrySlots=0))
    U("cobra1rec", 51, "Cobra I Recce", 55)
    U("m113rec", 185, "M113 Recce", 40, over=dict(InfantrySlots=4, Stealth=0.8, **R0), sensor={2: 1})
    U("kaplan_rec", 183, "Kaplan Recon", 110, {140: [(380, "105mm", 0), (380, "105mm, up gunned", 15, {"sub": {273: (273, "CT105")}})]}, over=dict(Stealth=0.8, **R0), sensor={23: 1})
    S("amf_rpg", 59, "Amfibi Piyade", 65, [(1, MG3, 0), (1, MPT, RPG), (4, MPT, 0)], "Shock", hidden=True)
    S("amf", 59, "Amfibi Piyade", 65, [(2, MG3, 0), (4, MPT, LAW)], "Shock", optname="4x HAR-66", pic="INF_LAW", alt=[("amf_rpg", "RPG-7", "INF_RPG7L")])
    S("amf_omtas", 416, "Amfibi OMTAS", 85, [(1, KNT, 0), (2, MPT, OMT), (1, MPT, 0)], "Shock", hidden=True)
    S("amf_wpn", 148, "Amfibi Silah Timi", 45, [(1, M2, 0), (1, KNT, 0), (2, MPT, 0)], "Shock", optname="M2 Browning", pic="INF_M2", alt=[("amf_omtas", "2x OMTAS", "INF_JAVELIN")])
    S("amf_at", 74, "Amfibi Tank Avcilari", 80, [(1, MG3, 0), (1, MPT, CG), (2, MPT, LAW), (1, KNT, 0), (1, MPT, 0)], "Shock")
    U("altay", 245, "Altay", 245, ren={342: "ALTAY"}, armor={k: A(k, f"Altay {k}", None, KinArmorFront=1.1, HeatArmorFront=1.1) for k in (198, 200, 202)})
    U("m48", 14, "M48A5T2", 70, ren={11: "M68"}, **tank("M48A5T2", 16, 0.85, 0.85, second="Up-armored", era=10, h2=1.2))
    U("cobra2at", 6, "Cobra II ATGM", 55, {41: [(101, "TOW-2A", 0), (102, "UMTAS", 25, {"sub": {80: (80, "UMTAS")}})]})
    U("m113at", 187, "M113 TOW", 50)
    U("pars_mgs", 24, "PARS 8x8 MGS", 95, ren={24: "CT105"})
    U("pars_afv", 22, "PARS 8x8 AFV", 75, {4: [(15, "35mm turret", 0), (11, "12.7mm, OMTAS", 10), (12, "Mk19, OMTAS", 10)]}, {23: "AC35", 76: "OMTAS"}, over=dict(InfantrySlots=6))
    U("m106", 189, "M106A2", 75); U("pars_mc", 5, "PARS 8x8 120mm", 80); U("unimog", 52, "Unimog U1300", 25, over=dict(InfantrySlots=7))
    U("bmc215", 52, "BMC 215-09", 40); U("bmc10t", 390, "BMC 10 Ton", 50)
    U("vuran_aa", 10, "Vuran AA", 85, {25: [(65, "4x Stinger", 0), (66, "8x Sungur", 45)]}, {16: "SUNGUR"})
    U("atilgan", 27, "ACV-15 Atilgan", 100, {6: [(16, "25mm, 4x Stinger", 0), (17, "30mm, 8x Stinger", 20)]})
    U("ah1w", 87, "AH-1W Super Cobra", 80)
    U("ch47f", 17, "CH-47F Chinook", 110)
    U("sh70b", 81, "SH-70B Seahawk", 85, over=dict(InfantrySlots=12))

    # ============ THUNDER CORPS ============
    S("kesif", 277, "Kesif Mangasi", 80, [(1, SVD, 0), (2, MG3, 0), (4, G3, LAW), (3, G3, 0)])
    S("moto_mgl", 350, "Motorize Kesif", 60, [(1, HK33, MGL), (1, 54, 0), (2, HK33, 0)], hidden=True)
    S("moto", 350, "Motorize Kesif", 55, [(1, MAG, 0), (1, JNG, 0), (2, MPT, 0)], optname="FN MAG, JNG-90", pic="INF_M240L", alt=[("moto_mgl", "MGL, M110", "INF_M32")])
    U("kirpi_rec", 467, "Kirpi I Recce", 60, {578: [(2047, None, 0), (2048, None, 5)]}, over=dict(InfantrySlots=0, **R0), sensor={1: 3}, ability=None)
    U("ejder_r2", 51, "Ejder TTZA Recce", 55, over=dict(InfantrySlots=4))
    U("anka_b", 362, "ANKA-B", 75, {429: [(1542, "1x Hellfire", 5), (1543, None, 10), (1542, "1x TEBER-81", 10, {"sub": {1249: (531, "TEBER81")}})], 430: [(1545, "1x Hellfire", 5), (1546, None, 10), (1545, "1x TEBER-81", 10, {"sub": {1249: (531, "TEBER81")}})]})
    U("aksungur", 103, "TAI AKSUNGUR", 115, {74: [(207, "4x MAM-L", 20), (1555, "2x TEBER-82", 10)], 122: [(332, None, 0), (331, "4x MAM-L", 15), (331, "4x UMTAS", 30, {"sub": {1252: (157, "UMTAS")}}), (1557, "2x TEBER-81", 5, {"sub": {531: (531, "TEBER81")}})]}, {961: "MAML", 375: "TEBER82"})
    S("sappers", 449, "Istihkam", 80, [(2, MPT, RPG), (4, MPT, LAW), (3, MPT, 0)])
    S("poh", 409, "POH CQC", 80, [(1, SSG, 0), (2, UTS, 0), (1, 50, M203), (2, 50, FB)], "Shock", hidden=True)
    S("moto_mk19", 75, "Motorize Mk19", 75, [(2, MK19, 0), (4, MPT, 0)], optname="2x Mk19", pic="INF_MK19", alt=[("poh", "POH CQC", "INF_M1014")])
    S("yedek", 407, "Yedek Piyade", 65, [(2, MG3, 0), (6, G3, LAW), (4, G3, 0)])
    S("moto_cqc", 72, "Motorize Silah Timi", 90, [(1, MINI, 0), (2, UTS, 0), (1, 50, CG), (2, 50, LAW)], hidden=True)
    S("moto_rat", 416, "Motorize Silah Timi", 130, [(1, MAG, 0), (2, MPT, OMT), (1, KNT, 0), (2, MPT, 0)], hidden=True)
    S("moto_wpn", 371, "Motorize Silah Timi", 85, [(1, MAG, 0), (2, MPT, STG), (3, MPT, 0)], optname="2x Stinger", pic="INF_STINGER_F", alt=[("moto_cqc", "Close quarters", "INF_M1014"), ("moto_rat", "2x OMTAS", "INF_JAVELIN")])
    S("milan", 147, "MILAN Timi", 85, [(1, HK33, MILAN), (2, MAG, 0), (2, HK33, M203), (3, HK33, LAW), (1, HK33, 0)])
    U("pars4at", 6, "PARS 4x4 STA", 65, {41: [(101, "Kornet-E", 0), (102, "OMTAS", 20, {"sub": {80: (80, "OMTAS")}})]}, {4: "KORNET"}, over=dict(InfantrySlots=0))
    U("hemtt", 242, "HEMTT", 75); U("man6", 390, "MAN 6x6", 50)
    U("hisar_o", 389, "HISAR-O+", 130, {497: [(1795, "4x HISAR-O+", 0), (1797, "6x HISAR-O+", 40)]}, {619: "HISARO", 620: "HISARO"})
    U("zipkin", 10, "KMS Zipkin", 85)
    U("t230", 11, "TRLG-230", 170, {44: [(110, "6x 230mm HE", 90), (111, "6x 230mm Cluster", 90)]}, {10: "T230", 254: "T230"})
    U("vuran_mc", 5, "Vuran MC", 70, {441: [(1587, None, 0), (1588, None, 0)]})
    U("ab212", 159, "AB-212", 65, {103: [(281, None, 0), (2103, None, 10)], 104: [(283, None, 0), (284, None, 30)]}, over=dict(InfantrySlots=6))
    U("b429", 267, "Bell 429 Emniyet", 50, over=dict(InfantrySlots=6))
    U("t129a", 86, "T129A EDH", 100, {57: [(165, "14x Cirit", 20), (164, None, 30), (166, "8x UMTAS", 100)], 58: [(167, None, 0), (169, "14x Cirit", 20), (168, None, 30)]}, {611: "UMTAS", 223: "CIRIT", 548: "CIRIT"}, ability={26: 25})
    U("a400m", 305, "A400M Atlas", 160, over=dict(InfantrySlots=116))
    U("f16b30", 285, "F-16C Block 30", 105, {**A2A, 301: [(867, None, 20), (868, None, None), (870, None, None)], 300: [(863, None, None), (861, None, None), (866, None, None), (866, "2x LGK-82", 30, {"sub": {529: (531, "LGK82")}})]})
    U("f16b70", 284, "F-16V Block 70", 145)

    a = b.avail
    def spec(sid, rows, tr):
        for k, n in rows: a(sid, k, n, tr.get(k, ()))
    spec(CMD, [("cmd_recce", 4), ("mak", 4), ("akinci", 2), ("pars6", 4), ("cmd_atgm", 4), ("cmd_m2", 4), ("kmd1", 8), ("kmd2", 8), ("leo1a5", 4), ("leo1a3", 4), ("kaplan_atgm", 4), ("acv15atgm", 4), ("miclic", 2),
        ("hawk", 2), ("t122", 2), ("t300", 2), ("bmc235", 4), ("m110", 2), ("hisar_a", 4), ("cobra_f", 4), ("cobra_s", 4), ("c130e", 2), ("f16b40", 2), ("f16b50", 2), ("f16b50p", 2), ("ozgur", 2)],
        {"cmd_recce": ("kirpi1", "t70"), "mak": ("cougar_al", "uh1h"), "cmd_atgm": ("kirpi1",), "cmd_m2": ("kirpi1", "pars8"), "kmd1": ("t70", "kirpi1"), "kmd2": ("kirpi1", "pars8")})
    spec(ARM, [("suvari", 4), ("army_snip", 4), ("tulpar_rec", 4), ("acv15rec", 4), ("anka_s", 2), ("mech_eryx", 8), ("rpgteam", 6), ("piyade", 8), ("stinger", 4), ("agir", 4), ("m60tm", 4), ("m60mzk", 4), ("m60a3", 6), ("sabra", 4), ("leo2a4", 4), ("tulpar_mt", 4),
        ("m125", 4), ("acv15mc", 4), ("korkut_t", 4), ("gurz", 4), ("firtina", 2), ("yavuz", 2), ("m270", 2), ("seyit", 4), ("bmc380", 4)],
        {"suvari": ("acv15apc", "cougar_ul"), "army_snip": ("acv15apc", "cobra2"), "mech_eryx": ("acv15apc", "acv15ifv", "tulpar"), "rpgteam": ("acv15apc",), "piyade": ("acv15apc",), "stinger": ("acv15apc", "acv15ifv", "tulpar"), "agir": ("acv15apc", "tulpar")})
    spec(SOF, [("okk_snip", 4), ("jtac", 4), ("tb2", 4), ("tb2s", 4), ("anka3", 1), ("pusu", 4), ("okk_kmd", 6), ("okk_manga", 6), ("fist", 4), ("eng_cg", 4), ("agl", 4), ("bordo_aa", 4), ("siper", 2), ("korkut", 4), ("bora", 1), ("m45", 4), ("m939", 4), ("rapier", 4),
        ("t129b", 4), ("yarasa", 4), ("cn235", 2), ("c160", 2), ("f4e", 2), ("kaan", 1), ("hurjet", 2)],
        {"okk_snip": ("btr80", "engerek", "ejder_rec"), "jtac": ("engerek",), "okk_kmd": ("engerek", "pars4"), "okk_manga": ("pars4", "btr60"), "fist": ("engerek",), "eng_cg": ("btr60", "pars4"), "agl": ("engerek", "btr80"), "bordo_aa": ("pars4",)})
    spec(MAR, [("sat", 4), ("sas_snip", 4), ("sas", 4), ("pars8rec", 4), ("cobra1rec", 4), ("m113rec", 4), ("kaplan_rec", 2), ("amf", 8), ("amf_wpn", 6), ("amf_at", 6), ("altay", 2), ("m48", 6), ("cobra2at", 4), ("m113at", 4), ("pars_mgs", 4), ("pars_afv", 4),
        ("m106", 4), ("unimog", 4), ("bmc215", 4), ("vuran_aa", 4), ("pars_mc", 4), ("atilgan", 4), ("bmc10t", 4), ("ah1w", 4), ("ch47f", 4), ("sh70b", 4)],
        {"sat": ("zaha",), "sas_snip": ("ejder", "m113"), "sas": ("m113", "ab412"), "amf": ("m113", "zaha"), "amf_wpn": ("ejder", "zaha"), "amf_at": ("zaha", "ab412")})
    spec(THU, [("kesif", 4), ("moto", 6), ("kirpi_rec", 4), ("ejder_r2", 4), ("anka_b", 4), ("aksungur", 2), ("sappers", 4), ("moto_mk19", 4), ("yedek", 8), ("moto_wpn", 6), ("milan", 4), ("pars4at", 6), ("hemtt", 4), ("hisar_o", 2), ("zipkin", 4), ("t230", 2), ("man6", 4), ("vuran_mc", 4),
        ("ab212", 4), ("b429", 4), ("t129a", 4), ("a400m", 2), ("f16b30", 4), ("f16b70", 2)],
        {"kesif": ("kirpi6",), "moto": ("vuran", "arma6", "s70a"), "sappers": ("kirpi2", "vuran"), "moto_mk19": ("cobra1", "s70a"), "yedek": ("kirpi2", "mi17"), "moto_wpn": ("vuran", "kirpi6"), "milan": ("vuran",)})
