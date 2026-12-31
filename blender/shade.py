"""Procedural paint. X wraps a shader socket so that layers can be written as formulas."""
import bpy, os
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)
class X:
    nt = None
    def __init__(s, o): s.o = o
    @staticmethod
    def new(t, **k):
        n = X.nt.nodes.new(t); [setattr(n, a, v) for a, v in k.items()]; return n
    @staticmethod
    def put(v, sock): 
        if isinstance(v, X): X.nt.links.new(v.o, sock)
        else: sock.default_value = v
    @staticmethod
    def math(op, *a, clamp=False):
        n = X.new("ShaderNodeMath", operation=op, use_clamp=clamp); [X.put(v, n.inputs[i]) for i, v in enumerate(a)]; return X(n.outputs[0])
    def __add__(s, v): return X.math("ADD", s, v)
    __radd__ = __add__
    def __sub__(s, v): return X.math("SUBTRACT", s, v)
    def __rsub__(s, v): return X.math("SUBTRACT", v, s)
    def __mul__(s, v): return X.math("MULTIPLY", s, v)
    __rmul__ = __mul__
    def __truediv__(s, v): return X.math("DIVIDE", s, v)
    def __gt__(s, v): return X.math("GREATER_THAN", s, v)
    def __lt__(s, v): return X.math("LESS_THAN", s, v)
    def __pow__(s, v): return X.math("POWER", s, v)
    def abs(s): return X.math("ABSOLUTE", s)
    def mod(s, v): return X.math("FLOORED_MODULO", s, v)
    def floor(s): return X.math("FLOOR", s)
    def min(s, v): return X.math("MINIMUM", s, v)
    def max(s, v): return X.math("MAXIMUM", s, v)
    def sat(s): return X.math("ADD", s, 0.0, clamp=True)
    def step(s, a, b, lo=0., hi=1.):
        n = X.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); [X.put(v, n.inputs[i]) for i, v in enumerate((s, a, b, lo, hi))]; return X(n.outputs[0])
    def xyz(s): n = X.new("ShaderNodeSeparateXYZ"); X.put(s, n.inputs[0]); return [X(o) for o in n.outputs]
def vec(x, y, z): n = X.new("ShaderNodeCombineXYZ"); [X.put(v, n.inputs[i]) for i, v in enumerate((x, y, z))]; return X(n.outputs[0])
def noise(p, scale, detail=2, rough=.5, dist=0, size=(1, 1, 1), off=0):
    m = X.new("ShaderNodeMapping"); X.put(p, m.inputs[0]); m.inputs["Scale"].default_value = size; m.inputs["Location"].default_value = (off * 7.3, off * 4.1, off * 2.7); n = X.new("ShaderNodeTexNoise"); X.nt.links.new(m.outputs[0], n.inputs["Vector"])
    for k, v in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", dist)): n.inputs[k].default_value = v
    return X(n.outputs[0])
def mix(a, b, f):
    n = X.new("ShaderNodeMix", data_type="RGBA"); X.put(f, n.inputs[0]); X.put(a, n.inputs[6]); X.put(b, n.inputs[7]); return X(n.outputs[2])
def scale(c, f): n = X.new("ShaderNodeVectorMath", operation="SCALE"); X.put(c, n.inputs[0]); X.put(f, n.inputs["Scale"]); return X(n.outputs[0])
def rgb(h): n = X.new("ShaderNodeRGB"); n.outputs[0].default_value = lin(h); return X(n.outputs[0])
def fmix(a, b, f): return a + (b - a) * f if isinstance(a, X) or isinstance(b, X) else X.math("ADD", X.math("MULTIPLY", f, b - a), a)

# colour, roughness, metal, how much dust sticks
PAL = {"dark": ("#1f2123", .56, 0, .8), "tire": ("#1b1a19", .84, 0, 1.25), "rubber": ("#171717", .78, 0, .9), "glass": ("#0a1013", .05, 0, .25), "metal": ("#5d5f61", .42, .75, .6), "steel": ("#47443f", .48, .8, 1.0), "chrome": ("#a9abad", .16, 1, .3),
       "white": ("#c4c7c8", .42, 0, .5), "red": ("#8f1219", .3, 0, .5), "amber": ("#b4570c", .25, 0, .4), "light": ("#c9ccc6", .1, .15, .3), "canvas": ("#59573f", .92, 0, .9), "wood": ("#74563a", .7, 0, .6), "warn": ("#b99a1f", .5, 0, .6), "soot": ("#15130f", .8, .3, .2), "intake": ("#0c0d0e", .75, 0, .4), "green": ("#0c6b3a", .25, 0, .4), "canopy": ("#15130c", .04, .25, .1), "burnt": ("#4d4741", .38, .9, .1)}
def paint(kind, spec, imgdir, texel, img=None):
    """returns (material, dict of sockets for the bakes)"""
    m = bpy.data.materials.new(kind if not img else "decal_" + img); m.use_nodes = True; nt = X.nt = m.node_tree; nt.nodes.clear(); p = spec["paint"]; air = p.get("air")
    tc = X.new("ShaderNodeTexCoord"); P = X(tc.outputs["Object"]); g = X.new("ShaderNodeNewGeometry"); N = X(g.outputs["Normal"]); isl = X(g.outputs["Random Per Island"]); x, y, z = P.xyz(); nx, ny, nz = N.xyz()
    bev = X.new("ShaderNodeBevel", samples=6); bev.inputs[0].default_value = .012 if not air else .006
    dt = X.new("ShaderNodeVectorMath", operation="DOT_PRODUCT"); nt.links.new(bev.outputs[0], dt.inputs[0]); nt.links.new(g.outputs["Normal"], dt.inputs[1]); edge = X(dt.outputs["Value"]).step(.995, .86)
    ao1 = X.new("ShaderNodeAmbientOcclusion", samples=12); ao1.inputs["Distance"].default_value = .1; ao2 = X.new("ShaderNodeAmbientOcclusion", samples=16); ao2.inputs["Distance"].default_value = .9; cav, occ = X(ao1.outputs["AO"]), X(ao2.outputs["AO"])
    big, mid, fine = noise(P, .55, 3, .55), noise(P, 3.2, 6, .6, off=1), noise(P, 38, 5, .65, off=2); side = 1 - nz.abs().step(.35, .75); top = nz.step(.25, .8); height = None; metal = 0.
    if img: edge = edge * 0; nt.links.new(g.outputs["Normal"], dt.inputs[0])          # painted markings have no worn rim
    ink = None
    if img and img.startswith("st_"): kind, ink, img, isl = "camo", img, None, X.math("ADD", isl * 0, .5)
    if img:
        im = X.new("ShaderNodeTexImage", image=bpy.data.images.load(os.path.join(imgdir, img), check_existing=True)); uv = X.new("ShaderNodeUVMap", uv_map="src"); nt.links.new(uv.outputs[0], im.inputs[0]); col = scale(X(im.outputs[0]), .6); rough, dust = .55, .8
    elif kind == "camo":
        c = p["colors"]; f = p.get("scale", .55); col = rgb(c[0]); rough = .46 if air else .66; dust = .16 if air else 1.; dig = p.get("digital")
        for i, h in enumerate(c[1:]):
            if p.get("belly") and i == 0 and len(c) == 2: t = (nz + (mid - .5) * .12).step(-.32, -.1)
            elif dig:
                sn = X.new("ShaderNodeVectorMath", operation="SNAP"); X.put(P, sn.inputs[0]); sn.inputs[1].default_value = (.05,) * 3; t = noise(X(sn.outputs[0]), 1.6 * f, 3, .7, off=i + 1) > p.get("cover", (.55, .62))[i]
            else: th = p.get("cover", (.55, .62, .64))[i]; t = (noise(P, 1.6, 1.4, .4, .55, (f * .8, f, f * .7), i + 1) + (fine - .5) * .012).step(th - .004, th + .004)
            col = mix(col, rgb(h), t)
    else: h, rough, metal, dust = PAL[kind]; col = rgb(h); dust = dust * (.25 if air else 1)
    if ink:
        im = X.new("ShaderNodeTexImage", image=bpy.data.images.load(os.path.join(imgdir, ink), check_existing=True)); uv = X.new("ShaderNodeUVMap", uv_map="src"); nt.links.new(uv.outputs[0], im.inputs[0]); col = mix(col, rgb(p.get("ink", "#1b1d20")), X(im.outputs[0]).xyz()[0] * noise(P, 60, 4, .6, off=13).step(.3, .5, .55, .95))
    painted = kind in ("camo", "white") or bool(img)
    # paint fades unevenly, every plate a little different, lighter where the sun hits
    col = scale(col, (big - .5) * .5 + (mid - .5) * .22 + (isl - .5) * (.05 if air else .13) + 1)
    if kind == "camo": col = mix(col, scale(rgb("#c9c4b0"), .62), top * (.05 if air else .09))
    height = (noise(P, 260, 2, .5, off=4) - .5) * (.12 if air else .3) + (noise(P, 14, 2, .5, off=5) - .5) * (.25 if air else .5)      # paint grain and slightly uneven sheet, in mm
    if air and kind == "camo":                       # panels follow the skin: lines, screws and tone per panel
        uv = X.new("ShaderNodeUVMap", uv_map="par"); u, v, _ = X(uv.outputs[0]).xyz(); on = u > -50; pw, ph = p.get("panel", 1.0) * .62, p.get("panel", 1.0) * 1.15; lw = max(.0035, .75 / texel)
        row = (u / pw).floor(); shift = (row * .37).mod(1.0); a = (u / pw).mod(1.0) * pw; w = (v / ph + shift); b = w.mod(1.0) * ph; da, db = a.min(pw - a), b.min(ph - b); d = da.min(db); line = (1 - d.step(lw * .5, lw * 1.25)) * on
        n = X.new("ShaderNodeTexWhiteNoise", noise_dimensions="2D"); X.put(vec(row, w.floor(), 0), n.inputs["Vector"]); tone = X(n.outputs["Value"]); col = scale(col, (tone - .5) * .085 * on + 1)
        rs, rr = max(.03, 5 / texel), max(.0032, .8 / texel); al = ((da < db) * b + (1 - (da < db)) * a).mod(rs) - rs / 2; dd = d - .02 - rr; riv = (1 - ((al * al + dd * dd) ** .5).step(rr * .6, rr * 1.15)) * on * (texel > 150)
        col = mix(col, (.012, .012, .014, 1), line * .62); col = mix(col, (.03, .03, .032, 1), riv * .3); height = height - line * .9 - riv * .35; rough = rough + line * .2
        soot = (1 - d.step(0., .055)) * (noise(P, 6, 5, .7, size=(1, .35, 1), off=6)).step(.45, .7) * on; col = mix(col, scale(rgb("#3b3731"), 1.), soot * .3)
    if painted or kind in ("dark", "steel", "metal"):
        chip = edge * (noise(P, 30, 6, .72, off=7) + (big - .5) * .5).step(.5, .58) * (.45 if air else 1.); scuff = edge * mid.step(.35, .65) * .4
        col = mix(col, scale(col, 1.55), scuff); col = mix(col, rgb("#2b2824" if kind == "camo" and not air else "#8b8c8c"), chip * .8); metal = fmix(metal, .65, chip * .8) if kind != "dark" else metal; rough = fmix(rough, .4, chip * .7); height = height - chip * .35
        if not air:
            spot = (noise(P, 21, 3, .6, off=8)).step(.7, .735) * big.step(.45, .6); col = mix(col, scale(col, .52), spot * .55)
    grime = (1 - cav.step(.25, .95)) * (mid * .7 + .45); col = mix(col, rgb("#1d1812" if not air else "#24211d"), (grime * (.72 if not air else .5)).sat())
    if kind not in ("glass", "canopy"):
        run = noise(P, 9, 4, .6, size=(1, 1, .055), off=9).step(.52, .74) * side; col = mix(col, scale(col, .62), run * (.42 if not air else .16)); run2 = noise(P, 12, 4, .6, size=(1, 1, .05), off=10).step(.56, .76) * side
        if not air: col = mix(col, rgb("#8c7a5e"), run2 * .2 * dust)
    if not air:                                      # dust from the road: low parts, upper faces, hollows
        low = z.step(1.7, .15); dn = noise(P, 2.4, 7, .68, off=11); du = ((low ** 1.6) * dn.step(.22, .72) * .78 + top * dn.step(.4, .75) * .3 + (1 - cav) * .22 * dn) * dust; mud = (noise(P, 7.5, 8, .74, off=12) + low * .3).step(.8, .87) * low
        tan = mix(rgb("#8a7657"), rgb("#6d5b41"), mid); col = mix(col, tan, du.sat()); col = mix(col, rgb("#54442f"), (mud * .75 * dust).sat()); rough = fmix(rough, .93, (du + mud * .5).sat()); height = height + mud * 1.1 * dust; metal = metal * (1 - du.sat()) if isinstance(metal, X) or metal else metal
    rough = (rough + (fine - .5) * .12 + (mid - .5) * .16) if kind not in ("glass", "canopy", "chrome", "light") else rough + (mid - .5) * .05 if kind not in ("glass", "canopy") else X.math("ADD", (mid - .5) * .04, rough)
    rough = rough.sat() if isinstance(rough, X) else rough
    bs = X.new("ShaderNodeBsdfPrincipled"); X.put(rough, bs.inputs["Roughness"]); X.put(metal, bs.inputs["Metallic"]); X.put(col, bs.inputs["Base Color"])
    if kind in ("glass", "canopy"): nt.links.new(bev.outputs[0], bs.inputs["Normal"])
    else: bp = X.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .001; X.put(height, bp.inputs["Height"]); (img or ink) or nt.links.new(bev.outputs[0], bp.inputs["Normal"]); nt.links.new(bp.outputs[0], bs.inputs["Normal"])
    out = X.new("ShaderNodeOutputMaterial"); em = X.new("ShaderNodeEmission"); cb = X.new("ShaderNodeCombineColor"); X.put(metal, cb.inputs[0]); X.put(occ, cb.inputs[1]); X.put(1 - rough if isinstance(rough, X) else 1 - rough, cb.inputs[2]); final = scale(col, occ.step(0, 1, .62, 1.))
    nt.links.new(bs.outputs[0], out.inputs[0]); return m, dict(nt=nt, out=out, em=em, bs=bs, color=final.o, mask=cb.outputs[0])
