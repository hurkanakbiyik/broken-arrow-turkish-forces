"""blender -b --factory-startup -P run.py -- <model> <out dir> [draft | look]
builds one model: textures (baked), .fam files with detail levels, card images"""
import bpy, sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trlib, kit, models, shade
from mathutils import Vector as V
name, out = sys.argv[sys.argv.index("--") + 1:][:2]; draft = "draft" in sys.argv; T0 = time.time()
spec = models.MODELS[name]; SIZE = spec.get("tex", 4096); os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(HERE, "decals"); TEX = f"../TurkishForces/models/tr_{name}.png"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e: print("GPU not used:", e)
sc.view_settings.view_transform = "Standard"

# ---------- build ----------
def node(nt, t, **k):                         # used by cards.py
    n = nt.nodes.new(t)
    for a, v in k.items():
        if a.startswith("i_"): n.inputs[int(a[2:]) if a[2:].isdigit() else a[2:]].default_value = v
        else: setattr(n, a, v)
    return n
lin = shade.lin; T = {}
def mode(which):
    for d in T.values():
        if which == "lit": d["nt"].links.new(d["bs"].outputs[0], d["out"].inputs[0])
        else: d["nt"].links.new(d[which], d["em"].inputs[0]); d["nt"].links.new(d["em"].outputs[0], d["out"].inputs[0])
b = kit.K(); b.air = bool(spec["paint"].get("air")); b.round = .006 if b.air else .012; b.seams = not b.air; spec["build"](b); objs = b.objects(spec.get("smooth", 34))
import bmesh, numpy as np
from mathutils.bvhtree import BVHTree
def cull(objs):
    """removes faces that lie inside a closed body: they cost triangles and texture space"""
    bm = bmesh.new(); [bm.from_mesh(o.data) for o in objs if "img" not in o and "bits" not in o and not o["bone"].startswith("_")]; bm.normal_update(); bm.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm); D = [V((.31, .52, .79)).normalized(), V((-.67, .33, .66)).normalized(), V((.12, -.81, .57)).normalized()]; n = 0
    def inside(p):
        for d in D:
            for e in (d, -d):
                h = tree.ray_cast(p, e)
                if h[0] is None or h[1].dot(e) <= 0: return False
        return True
    for o in objs:
        if "img" in o or "bits" in o or o["bone"].startswith("_"): continue
        q = bmesh.new(); q.from_mesh(o.data); kill = []
        for f in q.faces:
            c = f.calc_center_median(); e = f.normal * .0015; vs = [v.co for v in f.verts]; S = [c] + [c.lerp(v, .93) for v in vs] + [c.lerp((a + b_) / 2, .93) for a, b_ in zip(vs, vs[1:] + vs[:1])] + [c.lerp(v, .5) for v in vs]
            if all(inside(p + e) for p in S): kill.append(f)
        n += len(kill)
        if kill: bmesh.ops.delete(q, geom=kill, context="FACES"); normals = None
        if kill: q.to_mesh(o.data)
        q.free()
    return n
t1 = time.time(); killed = cull(objs); print("hidden faces removed", killed, round(time.time() - t1, 1), "s")
area = sum(p.area for o in objs if not o["bone"].startswith("_") for p in o.data.polygons); texel = (SIZE * SIZE * .55 / area) ** .5; mats = []
for k in trlib.MATS[:-1]: m, T[k] = shade.paint(k, spec, IMG, texel); mats.append(m)
for o in objs:
    if "img" in o:
        k = "decal_" + o["img"]
        if k not in T:
            pl = o["img"] == "panel"; m, T[k] = shade.paint("camo" if pl else "decal", spec, IMG, texel, None if pl else o["img"]); m.name = k
        o.data.materials.append(bpy.data.materials[k])
    else:
        for i, m in enumerate(mats): o.data.materials[i] = m
ship = [o for o in objs if not o["bone"].startswith("_")]; tris = sum(len(p.vertices) - 2 for o in ship for p in o.data.polygons); print("built", name, "tris", tris, "area", round(area), "texel/m", round(texel), round(time.time() - T0), "s")
def select(os_):
    for x in bpy.data.objects: x.select_set(False)
    for x in os_: x.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
def unwrap():
    """charts for every shell once; repeated parts share the charts of a few of them"""
    global own, rest
    twins, seen = [], {}
    for o in ship:
        o.data.uv_layers.active = o.data.uv_layers["bake"]
        if "R00" in o["bone"] and "img" not in o and "bits" not in o: k = (len(o.data.loops), len(o.data.polygons)); twins.append((o, seen[k])) if k in seen else seen.setdefault(k, o)
    tw = {t[0].name for t in twins}; own = [o for o in ship if o.name not in tw and "bits" not in o]; rest = []; bits = [o for o in ship if "bits" in o]; I = {}; info_ = {}
    for o in bits:
        n = len(o.data.polygons); inst = np.zeros(n, np.int32); o.data.attributes["inst"].data.foreach_get("value", inst); st = np.zeros(n, np.int32); o.data.polygons.foreach_get("loop_start", st); ct = np.zeros(n, np.int32); o.data.polygons.foreach_get("loop_total", ct); ce = np.zeros(n * 3, np.float32); o.data.polygons.foreach_get("center", ce); ce = ce.reshape(-1, 3); info_[o.name] = inst
        cut = np.flatnonzero(np.diff(inst)) + 1
        for fs in np.split(np.arange(n), cut): I.setdefault((b.keys[o.name][inst[fs[0]]], len(fs), int(ct[fs].sum())), []).append((o, int(inst[fs[0]]), int(st[fs[0]]), int(ct[fs].sum()), ce[fs].mean(0)))
    pick = {}
    for k, L in I.items(): n = min(len(L), 10 if len(L) < 200 else 16); pick[k] = [L[int(i * len(L) / n)] for i in range(n)]
    reps = []
    for o in bits:
        keep = {q[1] for L in pick.values() for q in L if q[0] is o}; sel = np.isin(info_[o.name], list(keep))
        for flag, lst, nm in ((sel, reps, "_rep"), (~sel, rest, "_rest")):
            if not flag.any(): continue
            q = bmesh.new(); q.from_mesh(o.data); bmesh.ops.delete(q, geom=[f for f, s in zip(list(q.faces), flag) if not s], context="FACES"); me = o.data.copy(); q.to_mesh(me); q.free(); r = bpy.data.objects.new(o.name + nm, me); r["bone"] = o["bone"]; sc.collection.objects.link(r); lst.append(r); r["src"] = o.name
    own += reps; select(own); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=.0, margin_method="ADD"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(margin=2.2 / SIZE, margin_method="FRACTION", rotate=True, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
    for o, src in twins: uv = np.zeros(2 * len(o.data.loops), np.float32); src.data.uv_layers["bake"].data.foreach_get("uv", uv); o.data.uv_layers["bake"].data.foreach_set("uv", uv)
    ruv = {}
    for r in reps:
        n = len(r.data.polygons); inst = np.zeros(n, np.int32); r.data.attributes["inst"].data.foreach_get("value", inst); st = np.zeros(n, np.int32); r.data.polygons.foreach_get("loop_start", st); ct = np.zeros(n, np.int32); r.data.polygons.foreach_get("loop_total", ct); uv = np.zeros(2 * len(r.data.loops), np.float32); r.data.uv_layers["bake"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
        for i in np.unique(inst): f = np.flatnonzero(inst == i); ruv[(r["src"], int(i))] = uv[st[f[0]]:st[f[-1]] + ct[f[-1]]]
    dst = {o.name: np.zeros((len(o.data.loops), 2), np.float32) for o in bits}
    for k, L in I.items():
        C = np.array([q[4] for q in pick[k]])
        for o, i, s0, n, c in L: q = pick[k][int(((C - c) ** 2).sum(1).argmin())]; dst[o.name][s0:s0 + n] = ruv[(q[0].name, q[1])]
    for o in bits: o.data.uv_layers["bake"].data.foreach_set("uv", dst[o.name].ravel()); o.hide_render = True
    print("unwrapped", len(own), "objects", round(time.time() - T0), "s")

exec(open(os.path.join(HERE, "look.py"), encoding="utf-8").read())
# ---------- cards ----------
exec(open(os.path.join(HERE, "cards.py"), encoding="utf-8").read())
if draft: print("DONE", name, "tris", tris, round(time.time() - T0), "s"); sys.exit()

# ---------- textures ----------
show_all(); unwrap()
def bake(kind, suffix, size, data=False, samples=8):
    im = bpy.data.images.new(name + suffix, size, size, alpha=True, is_data=data, float_buffer=False); im.generated_color = (.5, .5, 1, 0) if kind == "NORMAL" else (.05, .05, .05, 0)
    for d in T.values():
        n = d.get("t") or d["nt"].nodes.new("ShaderNodeTexImage"); d["t"] = n; n.image = im; d["nt"].nodes.active = n
    sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.render.bake.margin = 4; sc.render.bake.use_clear = False; select([whole])
    bpy.ops.object.bake(type=kind) if kind != "NORMAL" else bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT"); return im
def save(im, path): im.filepath_raw = path; im.file_format = "PNG"; im.save(); print("saved", os.path.basename(path), round(time.time() - T0), "s")
# one joined mesh bakes in a single pass; the separate objects leave the scene meanwhile, or they would shade it
cp = [bpy.data.objects.new(o.name + "_w", o.data.copy()) for o in own]; [sc.collection.objects.link(o) for o in cp]; select(cp); len(cp) > 1 and bpy.ops.object.join(); whole = bpy.context.view_layer.objects.active; whole.data.uv_layers.active = whole.data.uv_layers["bake"]
for o in own: o.hide_render = True
mode("color"); save(bake("EMIT", "", SIZE), f"{out}/tr_{name}.png")
mode("mask"); save(bake("EMIT", "_mask", SIZE // 2, True), f"{out}/tr_{name}_mask.png")          # metal, occlusion, smoothness; fat.py sorts the channels
mode("lit"); save(bake("NORMAL", "_n", SIZE, True), f"{out}/tr_{name}_n.png")

# ---------- game files ----------
for o in rest: bpy.data.objects.remove(o)
info = dict(tris=tris, parts=sorted({o["bone"] for o in ship}))
SMALL = ("bolt", "capbolt", "rimbolt", "rib", "roadcap", "latch", "gearbolt", "stud", "clamp"); FAR = SMALL + ("grab", "hinge", "dring", "scope", "lug", "smoke", "roadbolt", "sprbolt", "slat", "step", "tooth")
def thin(o, ratio):
    """fewer triangles; normals anew from the edge angles, since rounded edges may be gone"""
    md = o.modifiers.new("d", "DECIMATE"); md.ratio = ratio; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(md)
    if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
    if "sharp_face" in me.attributes: me.attributes.remove(me.attributes["sharp_face"])
    me.set_sharp_from_angle(angle=math.radians(33)); return me
def slim(o, ratio):
    me = thin(o, ratio); q = bpy.data.objects.new(o.name + "_s", me); q["bone"] = o["bone"]; return q
info["kinds"] = {}
for o in ship:
    if "bits" in o:
        inst = np.zeros(len(o.data.polygons), np.int32); o.data.attributes["inst"].data.foreach_get("value", inst)
        for i, c in zip(*np.unique(inst, return_counts=True)): k = b.keys[o.name][i].rstrip("0123456789."); k = k.split("0.")[0].split("1.")[0]; info["kinds"][k] = info["kinds"].get(k, 0) + int(c)
    else: k = "wheels" if "R00" in o["bone"] else "body"; info["kinds"][k] = info["kinds"].get(k, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
def fam(suffix, goal, skip=()):
    """goal = wanted number of triangles; small parts are dropped first, the rest is thinned out"""
    ratio = 1
    if goal:
        drop = SMALL if goal > 4e4 else FAR; N = B = 0
        for o in ship:
            if o["bone"] in skip: continue
            n = np.array([len(p.vertices) - 2 for p in o.data.polygons])
            if "bits" in o: inst = np.zeros(len(n), np.int32); o.data.attributes["inst"].data.foreach_get("value", inst); K = b.keys[o.name]; keep = ~np.array([k.startswith(drop) for k in K]); shoe = np.array([k.startswith("shoe") for k in K]) & (goal < 4e4); B += int(n[(keep & ~shoe)[inst]].sum()) + 12 * len(np.unique(inst[shoe[inst]]))
            else: N += int(n.sum())
        ratio = min(.97, max(.2 if goal > 4e4 else goal / tris * .55, (goal - B) / N))
    os_ = [o for o in ship if o["bone"] not in skip]; made = []
    if ratio == 1 and suffix == "" and tris > 2.1e5: return trlib.write_fam(f"{out}/tr_{name}.fam", [Part(slim(o, 1.7e5 / tris)) if len(o.data.polygons) > 60 and "bits" not in o and "img" not in o else Part(o) for o in os_], TEX)
    if ratio == 1: return trlib.write_fam(f"{out}/tr_{name}{suffix}.fam", [Part(o) for o in os_], TEX)
    for o in os_:
        if "bits" in o:
            n = len(o.data.polygons); inst = np.zeros(n, np.int32); o.data.attributes["inst"].data.foreach_get("value", inst); bad = np.array([k.startswith(drop) for k in b.keys[o.name]]); shoe = np.array([k.startswith("shoe") for k in b.keys[o.name]]); first = np.r_[0, np.flatnonzero(np.diff(inst)) + 1]; at0 = np.zeros(n, np.int32); at0[first] = first; at0 = np.maximum.accumulate(at0); kill = bad[inst]
            if goal < 4e4: kill |= shoe[inst] & (np.arange(n) - at0 >= 6)          # far away a track shoe is a plate
            if kill.all(): continue
            q = bmesh.new(); q.from_mesh(o.data); bmesh.ops.delete(q, geom=[f for f, k in zip(list(q.faces), kill) if k], context="FACES"); me = o.data.copy(); q.to_mesh(me); q.free()
        elif "img" in o: me = o.data if goal > 1.5e4 or o.data.polygons[0].area > .02 else None
        elif len(o.data.polygons) > 60: me = thin(o, ratio)
        else: me = o.data
        if me: q = bpy.data.objects.new(o.name + suffix, me); q["bone"] = o["bone"]; made.append(q)
    return trlib.write_fam(f"{out}/tr_{name}{suffix}.fam", [Part(o) for o in made], TEX)
class Part:      # landing gear is a part of the hull in the hangar model and missing in the flying one
    def __init__(s, o): s.o, s.data, s.matrix_world, s.name = o, o.data, o.matrix_world, o.name
    def __getitem__(s, k): return "root" if s.o["bone"] == "gear" else s.o["bone"]
fly = ("gear",) if any(o["bone"] == "gear" for o in ship) else (); k = min(1, 48000 / tris)
info["fam"] = [fam("", 0), fam("_b", 6e4, fly), fam("_l1", 2.2e4, fly), fam("_l2", 7e3, fly)]
co = [o.matrix_world @ V(c) for o in ship for c in o.bound_box]; info["size"] = [round(max(c[i] for c in co) - min(c[i] for c in co), 2) for i in range(3)]
json.dump(info, open(f"{out}/tr_{name}.info.json", "w")); print("DONE", name, {k: v for k, v in info.items() if k != "parts"}, round(time.time() - T0), "s")
