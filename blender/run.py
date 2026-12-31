"""blender -b --factory-startup -P run.py -- <model> <out dir> [draft]
builds one model: textures (baked), .fam files with detail levels, card images"""
import bpy, sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trlib, models
from mathutils import Vector as V
name, out = sys.argv[sys.argv.index("--") + 1:][:2]; draft = "draft" in sys.argv; T0 = time.time()
spec = models.MODELS[name]; SIZE = 1024 if draft else 2048; os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(HERE, "decals"); TEX = f"../TurkishForces/models/tr_{name}.png"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e: print("GPU not used:", e)
sc.view_settings.view_transform = "Standard"

# ---------- paint ----------
def node(nt, t, **k):
    n = nt.nodes.new(t)
    for a, v in k.items():
        if a.startswith("i_"): n.inputs[int(a[2:]) if a[2:].isdigit() else a[2:]].default_value = v
        else: setattr(n, a, v)
    return n
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)
PAL = {"camo": None, "dark": ("#23262a", .55, .3), "tire": ("#191919", .85, 0), "glass": ("#10181f", .08, .0), "metal": ("#6d7074", .38, .8), "white": ("#c9ccce", .45, .1), "red": ("#b3101c", .5, 0), "light": ("#d9dcd2", .15, .1), "decal": None}
def paint(kind, img=None):
    m = bpy.data.materials.new(kind if not img else "decal_" + img); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    geo = node(nt, "ShaderNodeTexCoord"); air = spec["paint"].get("air"); col = None; rough, metal = .55, .0
    if img:
        im = node(nt, "ShaderNodeTexImage", image=bpy.data.images.load(os.path.join(IMG, img), check_existing=True)); uv = node(nt, "ShaderNodeUVMap", uv_map="src"); L(uv.outputs[0], im.inputs[0]); col = im.outputs[0]
    elif kind == "camo":
        c = spec["paint"]["colors"]; col = node(nt, "ShaderNodeRGB"); col.outputs[0].default_value = lin(c[0]); col = col.outputs[0]; rough = .5 if air else .68
        for i, h in enumerate(c[1:]):
            mp = node(nt, "ShaderNodeMapping"); mp.inputs["Location"].default_value = (7.3 * i + 3, 4.1 * i, 2.7 * i); f = spec["paint"].get("scale", .55); mp.inputs["Scale"].default_value = (f * .8, f, f * .7); L(geo.outputs["Object"], mp.inputs[0]); src = mp.outputs[0]
            if spec["paint"].get("digital"):
                sn = node(nt, "ShaderNodeVectorMath", operation="SNAP"); sn.inputs[1].default_value = (.045,) * 3; L(src, sn.inputs[0]); src = sn.outputs[0]
            nz = node(nt, "ShaderNodeTexNoise", i_Detail=1.2 if not spec["paint"].get("digital") else 3, i_Roughness=.4 if not spec["paint"].get("digital") else .7, i_Distortion=.6 if not spec["paint"].get("digital") else 0); nz.inputs["Scale"].default_value = 1.6; L(src, nz.inputs["Vector"])
            th = node(nt, "ShaderNodeMath", operation="GREATER_THAN"); th.inputs[1].default_value = spec["paint"].get("cover", (.55, .62, .64))[i]; L(nz.outputs[0], th.inputs[0])
            if spec["paint"].get("belly") and i == 0 and len(c) == 2:       # two tones: light belly, darker top
                sp = node(nt, "ShaderNodeSeparateXYZ"); g2 = node(nt, "ShaderNodeNewGeometry"); L(g2.outputs["Normal"], sp.inputs[0]); L(sp.outputs[2], th.inputs[0]); th.inputs[1].default_value = -.2
            mx = node(nt, "ShaderNodeMix", data_type="RGBA"); mx.inputs[7].default_value = lin(h); L(th.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); col = mx.outputs[2]
        if air:      # thin panel lines
            for ax, sc_ in ((0, spec["paint"].get("panel", 1.1)), (1, spec["paint"].get("panel", 1.1))):
                sp = node(nt, "ShaderNodeSeparateXYZ"); L(geo.outputs["Object"], sp.inputs[0]); a = node(nt, "ShaderNodeMath", operation="PINGPONG"); a.inputs[1].default_value = sc_ * .5; L(sp.outputs[ax], a.inputs[0]); q = node(nt, "ShaderNodeMath", operation="LESS_THAN"); q.inputs[1].default_value = .006; L(a.outputs[0], q.inputs[0])
                mu = node(nt, "ShaderNodeMath", operation="MULTIPLY"); mu.inputs[1].default_value = .38; L(q.outputs[0], mu.inputs[0]); mx = node(nt, "ShaderNodeMix", data_type="RGBA"); mx.inputs[7].default_value = (.03, .03, .035, 1); L(mu.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); col = mx.outputs[2]
    else:
        h, rough, metal = PAL[kind]; col = node(nt, "ShaderNodeRGB"); col.outputs[0].default_value = lin(h); col = col.outputs[0]
    base = col
    # weathering: slight value noise, worn edges, dust from below
    nz = node(nt, "ShaderNodeTexNoise", i_Detail=6); nz.inputs["Scale"].default_value = 5; L(geo.outputs["Object"], nz.inputs["Vector"]); rm = node(nt, "ShaderNodeMapRange"); rm.inputs[3].default_value = .8; rm.inputs[4].default_value = 1.2; L(nz.outputs[0], rm.inputs[0])
    mu = node(nt, "ShaderNodeVectorMath", operation="SCALE"); L(col, mu.inputs[0]); L(rm.outputs[0], mu.inputs["Scale"]); col = mu.outputs[0]
    bev = node(nt, "ShaderNodeBevel", samples=8); bev.inputs[0].default_value = .012
    if kind == "camo" and not img:
        g = node(nt, "ShaderNodeNewGeometry"); dt = node(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT"); L(bev.outputs[0], dt.inputs[0]); L(g.outputs["Normal"], dt.inputs[1]); ed = node(nt, "ShaderNodeMapRange"); ed.inputs[1].default_value = .995; ed.inputs[2].default_value = .9; ed.inputs[4].default_value = .35; L(dt.outputs["Value"], ed.inputs[0])
        lt = node(nt, "ShaderNodeVectorMath", operation="SCALE"); lt.inputs["Scale"].default_value = 1.7; L(col, lt.inputs[0]); mx = node(nt, "ShaderNodeMix", data_type="RGBA"); L(ed.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); L(lt.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    if not air and kind != "glass":
        sp = node(nt, "ShaderNodeSeparateXYZ"); L(geo.outputs["Object"], sp.inputs[0]); du = node(nt, "ShaderNodeMapRange"); du.inputs[1].default_value = 1.15; du.inputs[2].default_value = .1; du.inputs[4].default_value = .5; L(sp.outputs[2], du.inputs[0]); n2 = node(nt, "ShaderNodeMath", operation="MULTIPLY"); L(du.outputs[0], n2.inputs[0]); L(nz.outputs[0], n2.inputs[1])
        mx = node(nt, "ShaderNodeMix", data_type="RGBA"); mx.inputs[7].default_value = lin("#7b6a50"); L(n2.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); col = mx.outputs[2]
    bs = node(nt, "ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal; L(col, bs.inputs["Base Color"]); L(bev.outputs[0], bs.inputs["Normal"])
    ao = node(nt, "ShaderNodeAmbientOcclusion", samples=16); ao.inputs["Distance"].default_value = .8; o = node(nt, "ShaderNodeOutputMaterial"); em = node(nt, "ShaderNodeEmission")
    am = node(nt, "ShaderNodeMapRange"); am.inputs[3].default_value = .45; L(ao.outputs["AO"], am.inputs[0]); ca = node(nt, "ShaderNodeVectorMath", operation="SCALE"); L(col, ca.inputs[0]); L(am.outputs[0], ca.inputs["Scale"])
    rgb = node(nt, "ShaderNodeCombineColor"); rgb.inputs[0].default_value = metal; rgb.inputs[2].default_value = 1 - rough; L(ao.outputs["AO"], rgb.inputs[1])
    m["k"] = kind; m["_"] = 0; T[m.name] = dict(nt=nt, out=o, em=em, bs=bs, color=ca.outputs[0], mask=rgb.outputs[0]); L(bs.outputs[0], o.inputs[0]); return m
T = {}
def mode(which):
    for d in T.values():
        if which == "lit": d["nt"].links.new(d["bs"].outputs[0], d["out"].inputs[0])
        else: d["nt"].links.new(d[which], d["em"].inputs[0]); d["nt"].links.new(d["em"].outputs[0], d["out"].inputs[0])

# ---------- build ----------
b = trlib.B(); spec["build"](b); objs = b.objects(spec.get("smooth", 32)); mats = [paint(k) for k in trlib.MATS[:-1]]
for o in objs:
    if "img" in o: o.data.materials.append(bpy.data.materials.get("decal_" + o["img"]) or paint("decal", o["img"]))
    else: [o.data.materials.append(m) for m in mats]
def select(os_):
    for x in bpy.data.objects: x.select_set(False)
    for x in os_: x.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
ship = [o for o in objs if not o["bone"].startswith("_")]
twins, seen = [], {}                          # identical wheels share one piece of the texture
for o in ship:
    o.data.uv_layers.active = o.data.uv_layers["bake"]
    if "R00" in o["bone"] and "img" not in o:
        k = (len(o.data.loops), len(o.data.polygons)); twins.append((o, seen[k])) if k in seen else seen.setdefault(k, o)
own = [o for o in ship if o not in [t[0] for t in twins]]
select(own); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=.0); bpy.ops.uv.pack_islands(margin=.0015, rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
for o, src in twins:
    uv = [0.0] * (2 * len(o.data.loops)); src.data.uv_layers["bake"].data.foreach_get("uv", uv); o.data.uv_layers["bake"].data.foreach_set("uv", uv)
tris = sum(len(p.vertices) - 2 for o in ship for p in o.data.polygons)

# ---------- cards ----------
exec(open(os.path.join(HERE, "cards.py"), encoding="utf-8").read())
if draft: print("DONE", name, "tris", tris, round(time.time() - T0), "s"); sys.exit()

# ---------- textures ----------
show_all()
def bake(kind, suffix, size, data=False, samples=8):
    im = bpy.data.images.new(name + suffix, size, size, alpha=True, is_data=data); im.generated_color = (.5, .5, 1, 1) if kind == "NORMAL" else (0, 0, 0, 1)
    for d in T.values():
        n = d.get("t") or node(d["nt"], "ShaderNodeTexImage"); d["t"] = n; n.image = im; d["nt"].nodes.active = n
    sc.cycles.samples = samples; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; select(own)
    bpy.ops.object.bake(type=kind) if kind != "NORMAL" else bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT"); return im
import numpy as np
def save(im, path, alpha=None):
    a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4); a[:, 3] = 1 if alpha is None else a[:, alpha]
    if alpha is not None: a[:, 2] = 0
    if path.endswith("_n.png"): a[a[:, 2] < .55] = (.5, .5, 1, 1)      # faces buried in the hull
    im.pixels = a.ravel().tolist(); im.filepath_raw = path; im.file_format = "PNG"; im.save()
mode("color"); save(bake("EMIT", "", SIZE), f"{out}/tr_{name}.png")
mode("mask"); save(bake("EMIT", "_mask", SIZE // 2, True), f"{out}/tr_{name}_mask.png", 2)          # metal, occlusion, -, smoothness
mode("lit"); save(bake("NORMAL", "_n", SIZE // 2, True), f"{out}/tr_{name}_n.png")

# ---------- game files ----------
info = dict(tris=tris, parts=sorted({o["bone"] for o in ship}))
def fam(suffix, ratio, skip=()):
    os_ = [o for o in ship if o["bone"] not in skip]; made = []
    if ratio < 1:
        for o in os_:
            if len(o.data.polygons) > 60:
                md = o.modifiers.new("d", "DECIMATE"); md.ratio = ratio; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(md); q = bpy.data.objects.new(o.name + suffix, me); q["bone"] = o["bone"]; made.append(q)
            elif "img" not in o or ratio > .3: made.append(o)
        os_ = made
    return trlib.write_fam(f"{out}/tr_{name}{suffix}.fam", [Part(o) for o in os_], TEX)
class Part:      # landing gear is a part of the hull in the hangar model and missing in the flying one
    def __init__(s, o): s.o, s.data, s.matrix_world, s.name = o, o.data, o.matrix_world, o.name
    def __getitem__(s, k): return "root" if s.o["bone"] == "gear" else s.o["bone"]
fly = ("gear",) if any(o["bone"] == "gear" for o in ship) else ()
info["fam"] = [fam("", 1), fam("_b", 1, fly) if fly else 0, fam("_l1", .45, fly), fam("_l2", .16, fly)]
co = [o.matrix_world @ V(c) for o in ship for c in o.bound_box]; info["size"] = [round(max(c[i] for c in co) - min(c[i] for c in co), 2) for i in range(3)]
json.dump(info, open(f"{out}/tr_{name}.info.json", "w")); print("DONE", name, info, round(time.time() - T0), "s")
