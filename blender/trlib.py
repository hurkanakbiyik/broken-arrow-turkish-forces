"""Small hard-surface toolkit for the Turkish models. Coordinates: X right, Y forward, Z up, metres (game: x, z, y)."""
import bpy, bmesh, math, struct, json, os
from mathutils import Vector, Matrix
MATS = ["camo", "dark", "tire", "glass", "metal", "white", "red", "light", "decal"]
V = Vector

class B:
    def __init__(s): s.parts = {}; s.bone = "root"; s.decals = []
    def part(s, bone): s.bone = bone; return s
    @property
    def bm(s):
        if s.bone not in s.parts: s.parts[s.bone] = bmesh.new()
        return s.parts[s.bone]
    def faces(s, pts, faces, mat, M=None):
        bm = s.bm; vs = [bm.verts.new(M @ V(p) if M else V(p)) for p in pts]; out = []
        for f in faces:
            try: q = bm.faces.new([vs[i] for i in f])
            except ValueError: continue
            q.material_index = MATS.index(mat); out.append(q)
        return out
    def loft(s, rings, mat="camo", cap=True, close=True, M=None):
        n = len(rings[0]); pts = [p for r in rings for p in r]; F = []
        for i in range(len(rings) - 1):
            for j in range(n if close else n - 1):
                k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        if cap: F += [tuple(range(n))[::-1], tuple((len(rings) - 1) * n + j for j in range(n))]
        return s.faces(pts, F, mat, M)
    def box(s, c, d, mat="camo", rot=(0, 0, 0), top=(1, 1), shift=(0, 0)):
        """centre, size; top = scale of the upper face, shift = its offset; rot in degrees"""
        x, y, z = (k / 2 for k in d); a, b = top; u, w = shift
        P = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * a + u, -y * b + w, z), (x * a + u, -y * b + w, z), (x * a + u, y * b + w, z), (-x * a + u, y * b + w, z)]
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
        return s.faces(P, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, M)
    def box2(s, c, d, mat="camo", **k): s.box((c[0], c[1], c[2]), d, mat, **k); k = dict(k); r = k.get("rot", (0, 0, 0)); k["rot"] = (r[0], -r[1], -r[2]); sh = k.get("shift", (0, 0)); k["shift"] = (-sh[0], sh[1]); s.box((-c[0], c[1], c[2]), d, mat, **k)
    def cyl(s, a, b, r, r1=None, mat="metal", seg=16, cap=True):
        a, b = V(a), V(b); r1 = r if r1 is None else r1; d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
        R = lambda c, q: [c + (u * math.cos(t) + w * math.sin(t)) * q for t in (2 * math.pi * i / seg for i in range(seg))]
        return s.loft([R(a, r), R(b, r1)], mat, cap)
    def lathe(s, a, d, prof, mat="metal", seg=20):
        """profile [(distance along d, radius)...] around axis from a"""
        a, d = V(a), V(d).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
        return s.loft([[a + d * t + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * max(r, .002) for i in range(seg)] for t, r in prof], mat)
    def fus(s, st, mat="camo", seg=24, cx=0):
        """fuselage: stations (y, z centre, half width, half height, exponent) as super-ellipses"""
        R = []
        for y, z, rx, rz, e in st:
            ring = []
            for i in range(seg):
                t = 2 * math.pi * i / seg; c, q = math.cos(t), math.sin(t)
                ring.append((cx + rx * math.copysign(abs(c) ** (2 / e), c), y, z + rz * math.copysign(abs(q) ** (2 / e), q)))
            R.append(ring)
        return s.loft(R, mat)
    def wing(s, st, mat="camo", mirror=True, vertical=False, th=None):
        """stations (span x, leading edge y, chord, z, thickness); aerofoil cross-section. vertical: span is z, z is x"""
        prof = [(0, 0), (.03, .28), (.12, .47), (.32, .5), (.62, .32), (.85, .13), (1, .015)]
        def ring(x, y, c, z, t, m):
            up = [(y - c * a, z + t * b) for a, b in prof]; lo = [(y - c * a, z - t * b * .72) for a, b in prof[1:]][::-1]
            return [((m * z2, y2, x) if vertical else (m * x, y2, z2)) for y2, z2 in up + lo]
        for m in ((1, -1) if mirror else (1,)): s.loft([ring(*q, m) for q in st], mat)
    def hull(s, st, mat="camo"):
        """vehicle body: stations (y, [(half width, z), ... bottom to top]) mirrored in x"""
        return s.loft([[(w, y, z) for w, z in c] + [(-w, y, z) for w, z in reversed(c)] for y, c in st], mat)
    def slab(s, prof, x0, x1, mat="camo"):
        """side profile [(y, z)...] extruded from x0 to x1"""
        return s.loft([[(x0, y, z) for y, z in prof], [(x1, y, z) for y, z in prof]], mat)
    def wheel(s, x, y, z, r, w, hub="camo", lugs=26):
        k = 1 if x > 0 else -1; a = (x - k * w / 2, y, z); d = (k, 0, 0)
        s.lathe(a, d, [(0, r * .55), (0, r * .9), (w * .12, r * .975), (w * .88, r * .975), (w, r * .9), (w, r * .62), (w * .86, r * .6)], "tire", 28)
        s.lathe((x + k * w * .28, y, z), d, [(0, r * .6), (w * .1, r * .59), (w * .1, r * .5), (w * .02, r * .44), (w * .05, r * .26), (w * .24, r * .24), (w * .26, r * .1)], hub, 20)
        for i in range(8): t = i * math.pi / 4; s.cyl((x + k * w * .3, y + r * .33 * math.cos(t), z + r * .33 * math.sin(t)), (x + k * w * .37, y + r * .33 * math.cos(t), z + r * .33 * math.sin(t)), r * .035, mat="metal", seg=6)
        for i in range(lugs):
            t = 2 * math.pi * i / lugs
            for q in (-1, 1):
                t2 = t + (math.pi / lugs if q > 0 else 0)
                s.box((x + q * w * .24, y + math.cos(t2) * r * .975, z + math.sin(t2) * r * .975), (w * .44, r * .105, r * .06), "tire", rot=(math.degrees(t2) - 90, 0, 0))
    def tracks(s, x, w, road, r, front, rear, links=.15, thick=.05, skirt=None):
        """both tracks: road = y of the road wheels, front/rear = (y, z, radius) of sprocket and idler"""
        for k in (-1, 1):
            X = k * x; c = []
            def arc(y, z, R, a0, a1, n=7): return [(y + R * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + R * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            path = arc(front[0], front[1], front[2] + thick, 95, -35) + [(max(road) + r * .35, 0.03)] + [(min(road) - r * .35, 0.03)] + arc(rear[0], rear[1], rear[2] + thick, 215, 85)
            L = [0]; P = path + path[:1]
            for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
            n = int(L[-1] / links)
            for i in range(n):
                d = L[-1] * i / n; j = max(q for q in range(len(P) - 1) if L[q] <= d); f = (d - L[j]) / max(1e-6, L[j + 1] - L[j]); a, b = P[j], P[j + 1]
                y, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                s.box((X, y, z), (w, links * .86, thick), "dark", rot=(t, 0, 0)); s.box((X, y, z), (w * .8, links * .3, thick * 1.7), "tire", rot=(t, 0, 0))
            for y in road:
                for q in (-.24, .24): s.lathe((X + q * w - .05, y, r + .055), (1, 0, 0), [(0, r * .5), (0, r), (.1, r), (.1, r * .5)], "tire", 20)
                s.lathe((X - k * w * .1, y, r + .055), (k, 0, 0), [(0, r * .78), (w * .52, r * .78), (w * .5, r * .3), (w * .62, r * .26), (w * .62, .01)], "camo", 18)
            for y, z, R in (front, rear): s.lathe((X - w * .35, y, z), (1, 0, 0), [(0, R * .8), (0, R), (w * .7, R), (w * .7, R * .8), (w * .78, R * .3)], "camo", 14)
    def rail(s, pts, r=.02, mat="dark", seg=6):
        for a, b in zip(pts, pts[1:]): s.cyl(a, b, r, mat=mat, seg=seg)
    def smoke(s, c, k=1, n=4, ang=35):
        for i in range(n):
            t = math.radians(15 + i * 50 / max(1, n - 1)) * k; d = V((math.sin(t), math.cos(t), .7)).normalized(); a = V(c) + V((k * i * .055, -i * .05, 0)); s.cyl(a, a + d * .22, .045, mat="dark", seg=10)
    def prop(s, c, r, blades=3, d=(0, 1, 0), chord=.16, spin=.25):
        c, d = V(c), V(d).normalized(); s.lathe(c - d * .12, d, [(0, r * .12), (.14, r * .115), (.26, r * .07), (.34, .01)], "dark", 16); u = d.orthogonal().normalized(); w = d.cross(u)
        for i in range(blades):
            t = 2 * math.pi * i / blades; a = u * math.cos(t) + w * math.sin(t); t1 = d.cross(a)
            R = []
            for f, q in ((.08, .7), (.3, 1.1), (.7, .85), (1, .35)):
                tw = math.radians(55 - 35 * f); e = (t1 * math.cos(tw) + d * math.sin(tw)) * chord * q / 2; n = a.cross(e).normalized() * chord * .06; p = c + a * r * f; R.append([p + e, p + n, p - e, p - n])
            s.loft(R, "dark")
    def decal(s, c, u, v, img): s.decals.append((s.bone, V(c), V(u), V(v), img))      # centre, half vectors right and up
    def strut(s, a, b, wheel_r, wheel_w, r=.05):
        s.cyl(a, b, r, mat="white", seg=10); x, y, z = b; k = 1 if x > .05 else -1 if x < -.05 else 0
        s.lathe((x + (k * .06 if k else 0) - wheel_w / 2, y, z), (1, 0, 0), [(0, wheel_r * .5), (0, wheel_r * .92), (wheel_w * .2, wheel_r), (wheel_w * .8, wheel_r), (wheel_w, wheel_r * .92), (wheel_w, wheel_r * .5)], "tire", 20)
        s.lathe((x + (k * .06 if k else 0) - wheel_w * .45, y, z), (1, 0, 0), [(0, wheel_r * .55), (wheel_w * .9, wheel_r * .55)], "white", 14)

    # ---------- finish ----------
    def objects(s, angle=32):
        out = []
        for bone, bm in s.parts.items():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3) < math.radians(angle)
            for f in bm.faces: f.smooth = True
            bm.loops.layers.uv.new("src"); bm.loops.layers.uv.new("bake")
            me = bpy.data.meshes.new(bone); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(bone, me); o["bone"] = bone; bpy.context.scene.collection.objects.link(o); out.append(o)
        for i, (bone, c, u, v, img) in enumerate(s.decals):
            P = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if not img.startswith("round") else [(math.cos(t * math.pi / 14) * .97, math.sin(t * math.pi / 14) * .97) for t in range(28)]
            me = bpy.data.meshes.new(f"decal{i}"); me.from_pydata([c + u * x + v * y for x, y in P], [], [tuple(range(len(P)))]); l = me.uv_layers.new(name="src"); me.uv_layers.new(name="bake"); q = me.uv_layers.new(name="par"); [setattr(e, "uv", (-99, -99)) for e in q.data]
            for k, (x, y) in enumerate(P): l.data[k].uv = (x / 2 + .5, y / 2 + .5)
            o = bpy.data.objects.new(me.name, me); o["bone"] = bone; o["img"] = img; bpy.context.scene.collection.objects.link(o); out.append(o)
        return out

def write_fam(path, objs, tex):
    """objects (already with 'bake' UVs) -> FAM1 file; every object group with the same bone is one part"""
    parts = {}
    for o in objs: parts.setdefault(o["bone"], []).append(o)
    st = lambda t: struct.pack("<i", len(t.encode())) + t.encode(); tris = 0
    with open(path, "wb") as f:
        f.write(b"FAM1" + struct.pack("<i", len(parts)))
        for bone, os_ in parts.items():
            pos, nrm, uv, idx, seen = [], [], [], [], {}
            for o in os_:
                me = o.data; me.calc_loop_triangles(); cn = me.corner_normals; ul = me.uv_layers["bake"].data; M = o.matrix_world
                for t in me.loop_triangles:
                    tris += 1; tri = []
                    for li in t.loops:
                        vi = me.loops[li].vertex_index; n = cn[li].vector; q = ul[li].uv; key = (o.name, vi, round(n.x, 3), round(n.y, 3), round(n.z, 3), round(q.x, 5), round(q.y, 5))
                        if key not in seen:
                            seen[key] = len(pos) // 3; p = M @ me.vertices[vi].co; pos += (p.x, p.z, p.y); nrm += (n.x, n.z, n.y); uv += (q.x, q.y)
                        tri.append(seen[key])
                    idx += (tri[0], tri[2], tri[1])          # swapping two axes mirrors, so turn the winding
            n = len(pos) // 3; f.write(st(bone) + struct.pack("<i", 1) + st(tex) + struct.pack("<4f", 1, 1, 1, 1) + struct.pack("<i", n))
            for a in (pos, nrm, uv): f.write(struct.pack(f"<{len(a)}f", *a))
            f.write(struct.pack("<i", len(idx)) + struct.pack(f"<{len(idx)}i", *idx))
    json.dump({f"{tex}|1.0000,1.0000,1.0000,1.0000": dict(metallic=0.0, smoothness=0.5, alpha="OPAQUE", cutoff=0.5, emissive=[0.0, 0.0, 0.0], unlit=False)}, open(os.path.splitext(path)[0] + ".mat.json", "w"), indent=1)
    return tris
