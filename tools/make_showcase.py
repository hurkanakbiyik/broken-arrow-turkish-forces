"""usage: make_showcase.py <template .bascr> <template meta.json> <db.zip> <new scenario folder>
Writes a mission editor scenario on Test_map with every Turkish unit of db.zip standing in rows. Refuses to touch an existing folder."""
import json, sys, zipfile, os, uuid, time, shutil
from Crypto.Cipher import AES
KEY, TAG = b"09234237536700238099172758697347", b"fhk3s0g3"
def dec(b): p = AES.new(KEY, AES.MODE_CBC, b[8:24]).decrypt(b[24:]); return p[:-p[-1]].decode("utf-8-sig")
def enc(s): b = s.encode("utf-8"); n = 16 - len(b) % 16; iv = os.urandom(16); return TAG + iv + AES.new(KEY, AES.MODE_CBC, iv).encrypt(b + bytes([n]) * n)
tpl, tmeta, dbz, out = sys.argv[1:5]; name = os.path.basename(out.rstrip("/\\"))
if os.path.exists(out): sys.exit(f"{out} already exists, nothing written")
z = zipfile.ZipFile(tpl); head = json.loads(dec(z.read("head.bam"))); nodes = dec(z.read("nodes.bam")); objs = [o for o in json.loads(dec(z.read("objects.bam"))) if o["_type"] in (3, 13)]
for o in objs:
    if o["_type"] == 13: o["deckList"] = []; o["deckRestric"] = {}
player = next(o["_uid"] for o in objs if o.get("_dname") == "Alpha Player 1"); uid = max(o["_uid"] for o in objs)
d = zipfile.ZipFile(dbz); T = lambda n: json.loads(d.read(n + ".json").decode("utf-8")); Un = {u["Id"]: u for u in T("Units")}; mods = {}; opts = {}
for m in T("Modifications"): mods.setdefault(m["UnitId"], []).append(m)
for o in T("Options"): opts.setdefault(o["ModificationId"], []).append(o)
shown, variant = [], {}
for u in Un.values():
    if u["CountryId"] != 4: continue
    if not u["IsUnitModification"]: shown.append((u, {}))
    for m in mods.get(u["Id"], []):
        for o in opts[m["Id"]]:
            if o["ReplaceUnitId"] and o["ReplaceUnitId"] != u["Id"]: variant[o["ReplaceUnitId"]] = (u, {m["Id"]: o["Id"]}, o["UIName"])
default = lambda m: sorted(opts[m["Id"]], key=lambda o: (not o["IsDefault"], o["Order"], o["Id"]))[0]["Id"]   # same choice the editor makes
GROUPS = [("Infantry", lambda u: u["Type"] == 2, 22), ("Recon vehicles", lambda u: u["Type"] == 4 and u["CategoryType"] == 0, 20), ("Tanks and combat vehicles", lambda u: u["Type"] == 4 and u["CategoryType"] == 2, 20),
          ("Support vehicles", lambda u: u["Type"] == 4 and u["CategoryType"] in (1, 3, 4), 24), ("Helicopters", lambda u: u["Type"] == 8, 32), ("Drones and jets", lambda u: u["Type"] == 16 and u["Length"] < 25, 32), ("Transport aircraft", lambda u: u["Type"] == 16, 70)]
X0, WIDTH, GROUND = 4500.0, 500.0, 100.5; zpos = 4000.0; done = set(); table = []; pts = []
V = lambda x, y, zz: {"X": x, "Y": y, "Z": zz, "SqrMagnitude": x * x + y * y + zz * zz}
items = shown + [(v[0], v[1]) for v in variant.values()]
for title, test, gap in GROUPS:
    g = [(u, c) for u, c in items if (u["Id"], tuple(c.items())) not in done and test(u)]; per = int(WIDTH // gap) + 1; g.sort(key=lambda t: t[0]["Id"])
    for i in range(0, len(g), per):
        r = g[i:i + per]
        for j, (u, c) in enumerate(r):
            done.add((u["Id"], tuple(c.items()))); uid += 1; x = round(X0 + (j - (len(r) - 1) / 2) * gap, 2); real = Un[next((o["ReplaceUnitId"] for m, oid in c.items() for o in opts[m] if o["Id"] == oid), u["Id"])]
            it = [{"mod": m["Id"], "opt": c.get(m["Id"], default(m))} for m in mods.get(u["Id"], [])]; pts.append((x, zpos)); table.append((title, real["HUDName"], real["Id"]))
            o = {"uid": u["Id"], "visible": True, "mods": {"items": it, "skin": 0}, "group": "", "player": {"id": player, "type": 13}, "isPartOfDeck": True, "cacpureNearBuilt": False, "CargoGroup": "", "way_type": 91,
                 "imrtl": True, "hp": 100.0, "holdFire": True, "PercentOfAmmo": 100, "CriticalEffects": {"Optics": 0, "Mobility": 0, "Targeting": 0, "Loading": 0, "HasValues": False}, "PresenceProbability": 100,
                 "pos": V(x, GROUND, zpos), "rotate": {"X": 0.0, "Y": 1.0, "Z": 0.0, "W": 0.0}, "scale": {"X": 1.0, "Y": 1.0, "Z": 1.0, "SqrMagnitude": 3.0}, "v": 2, "_uid": uid, "_type": 1, "_dname": f"{title} - {real['HUDName']}"}
            if u["Type"] in (8, 16): o["infFuel"] = True
            objs.append(o)
        zpos += gap + 8
    print(f"{title}: {len(g)}")
now = int(time.time()); g = str(uuid.uuid4())
head.update(guid=g, name=name, desc="All Turkish units side by side", map="Test_map", date=now, updatedDate=now, dlc=[], editorCamPos=V(4500.0, 250.0, 3830.0), editorCamRot={"X": 0.34202, "Y": 0.0, "Z": 0.0, "W": 0.93969})
meta = json.load(open(tmeta, encoding="utf-8-sig")); meta.update(guid=g, desc=head["desc"], sceneName="Test_map", createdDate=now, updatedDate=now, scenario=name, files=[])
if "dlc" in meta: meta["dlc"] = []
for t in meta["teams"]:
    for s in t["slots"]: s["deckList"] = []; s["deckRestric"] = {}
os.makedirs(out); shutil.copyfile(dbz, os.path.join(out, "db.zip")); f = os.path.join(out, name + ".bascr")
with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as w:
    for n, s in (("head.bam", json.dumps(head, ensure_ascii=False, indent=2)), ("objects.bam", json.dumps(objs, ensure_ascii=False, indent=2)), ("nodes.bam", nodes)): w.writestr(n, enc(s))
json.dump(meta, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
# read back and check
b = zipfile.ZipFile(f); o2 = json.loads(dec(b.read("objects.bam"))); h2 = json.loads(dec(b.read("head.bam"))); us = [o for o in o2 if o["_type"] == 1]; tr = {u["Id"] for u in Un.values() if u["CountryId"] == 4}
dist = min(((a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2) ** .5 for i, a in enumerate(pts) for c in pts[:i])
checks = {"every Turkish unit is there": {t[2] for t in table} == tr and len(table) == len(tr), "object ids unique": len({o["_uid"] for o in o2}) == len(o2), "nobody overlaps": dist >= 20,
          "one valid option per modification": all(len(o["mods"]["items"]) == len(mods.get(o["uid"], [])) and all(any(x["Id"] == i["opt"] for x in opts[i["mod"]]) for i in o["mods"]["items"]) for o in us),
          "same fields as an editor-made unit": all(set(o) - {"infFuel"} == set(us[0]) - {"infFuel"} for o in us), "head and meta agree": h2["guid"] == meta["guid"] and h2["name"] == meta["scenario"]}
for k, v in checks.items(): print("PASS" if v else "FAIL", k)
print(len(us), "units, x", min(p[0] for p in pts), "-", max(p[0] for p in pts), " z", min(p[1] for p in pts), "-", max(p[1] for p in pts), "closest pair", dist)
