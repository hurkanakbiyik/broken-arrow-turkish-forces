"""Detail kit: extends trlib.B with fine shapes (rounded edges, bolts, hatches, grilles, tools, tyres, tracks, pipes).
Everything goes through B.faces. b.at(...) sets a local frame: x right, y up along the surface, z away from it."""
import bpy, bmesh, math, contextlib
from mathutils import Vector as V, Matrix
import trlib
from trlib import B, MATS
for m in ("steel", "canvas", "amber", "wood", "rubber", "chrome", "warn", "soot", "intake", "green", "canopy", "burnt"): 
    if m not in MATS: MATS.insert(-1, m)
T2 = 2 * math.pi
def pchip(xs, ys, x):
    """smooth curve through the points without overshoot"""
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]; m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]) for i in range(1, n - 1)] + [d[-1]]
    i = max(0, min(n - 2, next((k for k in range(n - 1) if x <= xs[k + 1]), n - 2))); t = (x - xs[i]) / h[i]
    return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (3 * t * t - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]

class K(B):
    def __init__(s): super().__init__(); s.M = None; s.bits = {}; s.key = None; s.round = .012; s.par = None; s.seams = True
    # ---------- base ----------
    @contextlib.contextmanager
    def at(s, c, n=(0, 0, 1), up=(0, 1, 0)):
        n = V(n).normalized(); u = V(up); u = (u - n * u.dot(n)).normalized(); r = u.cross(n); M = Matrix((r, u, n)).transposed().to_4x4(); M.translation = V(c); old = s.M; s.M = old @ M if old else M
        try: yield s
        finally: s.M = old
    @contextlib.contextmanager
    def soft(s, w):
        old, s.round = s.round, w
        try: yield s
        finally: s.round = old
    @contextlib.contextmanager
    def bit(s, key):
        """repeated small part: all copies share a few pieces of the texture"""
        old, s.key = s.key, key; s.bits.setdefault(s.bone, dict(bm=bmesh.new(), log=[])); s.bits[s.bone]["log"].append([key, len(s.bits[s.bone]["bm"].faces), 0])
        try: yield s
        finally: s.bits[s.bone]["log"][-1][2] = len(s.bits[s.bone]["bm"].faces); s.key = old
    @property
    def bm(s):
        if s.key: return s.bits[s.bone]["bm"]
        return super().bm
    def faces(s, pts, faces, mat, M=None):
        if s.M: M = s.M @ M if M else s.M
        bm = s.bm; P = [M @ V(p) if M else V(p) for p in pts]; vs = [bm.verts.new(p) for p in P]; out = []; par = s.par; s.par = None
        lay = bm.loops.layers.uv.get("par") or bm.loops.layers.uv.new("par"); bw = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
        for f in faces:
            try: q = bm.faces.new([vs[i] for i in f])
            except ValueError: continue
            q.material_index = MATS.index(mat); out.append(q)
            for l, i in zip(q.loops, f): l[lay].uv = par[i] if par else (-99, -99)
            if par:                                  # the ring closes here: do not run the panels backwards
                us = [l[lay].uv.x for l in q.loops]
                if max(us) - min(us) > par.get("wrap", 1e9) / 2:
                    for l in q.loops:
                        if l[lay].uv.x < par["wrap"] / 2: l[lay].uv.x += par["wrap"]
        if not s.key and s.round and not par and len(P) >= 8:          # never on wings: rounding a razor edge throws spikes
            d = sorted(max(p[i] for p in P) - min(p[i] for p in P) for i in range(3))
            if d[1] > .09 and d[2] > .14:
                w = min(s.round, d[0] * .22 if d[0] > .004 else 0, d[1] * .12)
                for q in out: q.normal_update()
                for e in {e for q in out for e in q.edges}:
                    if len(e.link_faces) == 2 and .5 < e.calc_face_angle(0) < 2.8 and e.calc_length() > w * 2.5: e[bw] = min(1, w / .03)
        return out
    def ptube(s, pts, r, seg=8, mat="dark", fillet=.03, n=3, cap=True):
        """pipe along points with rounded bends"""
        P = [V(p) for p in pts]; Q = [P[0]]
        for a, b, c in zip(P, P[1:], P[2:]):
            f = min(fillet, (a - b).length * .45, (c - b).length * .45); p0, p1 = b + (a - b).normalized() * f, b + (c - b).normalized() * f
            Q += [p0.lerp(b, t).lerp(b.lerp(p1, t), t) for t in [i / n for i in range(n + 1)]]
        Q.append(P[-1]); Q = [q for i, q in enumerate(Q) if i == 0 or (q - Q[i - 1]).length > 1e-4]; d = (Q[1] - Q[0]).normalized(); u = d.orthogonal().normalized(); R = []
        for i, q in enumerate(Q):
            t = ((Q[min(i + 1, len(Q) - 1)] - q).normalized() + (q - Q[max(i - 1, 0)]).normalized()).normalized(); u = (u - t * u.dot(t)).normalized(); w = t.cross(u); R.append([q + (u * math.cos(T2 * k / seg) + w * math.sin(T2 * k / seg)) * r for k in range(seg)])
        return s.loft(R, mat, cap)
    def rail(s, pts, r=.02, mat="dark", seg=8): s.ptube(pts, r, seg, mat, .05)
    def weld(s, a, b, r=.007): 
        if (V(b) - V(a)).length > .08: s.cyl(a, b, r, mat="camo", seg=5, cap=False)
    def cyl(s, a, b, r, r1=None, mat="metal", seg=16, cap=True):
        seg = max(seg, 5 if r < .012 else 8 if r < .03 else 14 if r < .06 else 24 if r < .2 else 36) if seg > 6 else seg; return super().cyl(a, b, r, r1, mat, seg, cap)
    def lathe(s, a, d, prof, mat="metal", seg=20, cap=None):
        """turned part; an end is closed only when the profile stops there, not when it folds back inwards (rims, tubes, rings)"""
        n = max(seg, min(56, int(16 + 60 * max(r for _, r in prof)))) if seg > 8 else seg; a, d = V(a), V(d).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); R = [[a + d * t + (u * math.cos(T2 * i / n) + w * math.sin(T2 * i / n)) * max(r, .002) for i in range(n)] for t, r in prof]
        c0 = prof[0][1] > .004 and (prof[1][0] > prof[0][0] + 1e-6 or prof[1][1] < prof[0][1]) if cap is None else cap; c1 = prof[-1][1] > .004 and prof[-1][0] > prof[-2][0] + 1e-6 if cap is None else cap; m = len(R)
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + ([tuple(range(n))[::-1]] if c0 else []) + ([tuple((m - 1) * n + j for j in range(n))] if c1 else []); return s.faces([p for r in R for p in r], F, mat)
    # ---------- aircraft skins, with panel coordinates ----------
    def fus(s, st, mat="camo", seg=48, cx=0, step=.16):
        st = sorted(st, key=lambda q: -q[0]); ys = [-q[0] for q in st]; Y = []
        for a, b in zip(ys, ys[1:]): n = max(1, math.ceil((b - a) / step)); Y += [a + (b - a) * i / n for i in range(n)]
        Y.append(ys[-1]); C = [[pchip(ys, [q[k] for q in st], y) for y in Y] for k in range(1, 5)]; R = []; par = {}; per = math.pi * (max(q[2] for q in st) + max(q[3] for q in st)); i0 = 0
        for y, z, rx, rz, e in zip(Y, *C):
            ring = []
            for i in range(seg): t = T2 * i / seg; c, q = math.cos(t), math.sin(t); ring.append((cx + rx * math.copysign(abs(c) ** (2 / e), c), -y, z + rz * math.copysign(abs(q) ** (2 / e), q))); par[i0] = (per * i / seg, -y + 50); i0 += 1
            R.append(ring)
        par["wrap"] = per; s.par = par; return s.loft(R, mat)
    def foil(s, st, n=(0, 0, 1), mat="camo", flaps=(), low=.72, smooth=False, gap=.012):
        """lifting surface: stations (leading edge point, chord, thickness), thickness along n. flaps: (span from, to, chord fraction), measured along the stations' length"""
        n = V(n).normalized(); f = lambda x: 5 * (.2969 * math.sqrt(max(x, 0)) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4); st = [(V(p), c, t) for p, c, t in st]; L = [0]
        for a, b_ in zip(st, st[1:]): d = b_[0] - a[0]; d.y = 0; L.append(L[-1] + max(1e-4, d.length))
        def at(x):
            if smooth: return V([pchip(L, [q[0][k] for q in st], x) for k in range(3)]), pchip(L, [q[1] for q in st], x), pchip(L, [q[2] for q in st], x)
            i = max(0, min(len(L) - 2, next((k for k in range(len(L) - 1) if x <= L[k + 1] + 1e-9), len(L) - 2))); q = (x - L[i]) / (L[i + 1] - L[i]); return st[i][0].lerp(st[i + 1][0], q), st[i][1] + (st[i + 1][1] - st[i][1]) * q, st[i][2] + (st[i + 1][2] - st[i][2]) * q
        cut = sorted({round(v, 4) for v in L + [q for a in flaps for q in a[:2]]}); 
        if smooth: cut = sorted({round(v, 4) for a, b_ in zip(cut, cut[1:]) for v in [a + (b_ - a) * i / max(1, math.ceil((b_ - a) / .3)) for i in range(max(1, math.ceil((b_ - a) / .3)) + 1)]})
        full = [(1 - math.cos(math.pi * i / 15)) / 2 for i in range(16)]
        def ring(x, A, flat=False, nose=False):
            p, c, t = at(x); up, lo = [], []
            for a in A:
                h = f(a); k = min(1, ((a - A[0]) * c / (.35 * t * f(A[0]) + 1e-4)) ** .5) if nose else 1; up.append(p + V((0, -a * c, 0)) + n * t * h * k); lo.append(p + V((0, -a * c, 0)) - n * t * h * k * low)
            r = up + (lo[::-1] if A[-1] < 1 else lo[:-1][::-1]); return r if A[0] > 0 else r[:-1]
        def skin(xs, A, nose=False):
            R = [ring(x, A, nose=nose) for x in xs]; m = len(R[0]); s.par = {i * m + j: (xs[i] + 20 + (0 if j < len(A) else 40), q.y + 50) for i, r in enumerate(R) for j, q in enumerate(r)}; s.par["wrap"] = 1e9; s.loft(R, mat)
        i = 0; runs = []
        for a, b_ in zip(cut, cut[1:]):
            fl = next((q for q in flaps if q[0] - 1e-3 <= a and b_ <= q[1] + 1e-3), None)
            if runs and runs[-1][0] == fl: runs[-1][1].append(b_)
            else: runs.append((fl, [a, b_]))
        for fl, xs in runs:
            if not fl: skin(xs, full); continue
            q = fl[2]; skin(xs, [a * q for a in full]); g = gap / max(.3, at(xs[0])[1]); ys = [xs[0] + gap * .6] + xs[1:-1] + [xs[-1] - gap * .6]; skin(ys, [q + g + (1 - q - g) * a for a in full], nose=True)
            for x in (xs[0] + (xs[-1] - xs[0]) * .22, xs[0] + (xs[-1] - xs[0]) * .78):      # hinge fairings
                if abs(n.z) > .7 and xs[-1] - xs[0] > .8: p, c, t = at(x); c_ = p + V((0, -c * q, 0)) - n * t * f(q) * low; s.box(tuple(c_ - n * .018), (.035, c * .22, .05), mat, top=(1, 1))
    def wing(s, st, mat="camo", mirror=True, vertical=False, th=None, flaps=(), smooth=False):
        for m in ((1, -1) if mirror else (1,)): s.foil([((m * z, y, x) if vertical else (m * x, y, z), c, t) for x, y, c, z, t in st], (1, 0, 0) if vertical else (0, 0, 1), mat, flaps, 1. if vertical else .72, smooth)
    def skin(s, st, mat="camo", corners=(), n=4, step=.2):
        """smooth body: stations (y, [(half width, z) bottom to top]); listed points stay sharp (chines)"""
        st = sorted(st, key=lambda q: -q[0]); ys = [-q[0] for q in st]; Y = []; k = len(st[0][1])
        for a, b_ in zip(ys, ys[1:]): c = max(1, math.ceil((b_ - a) / step)); Y += [a + (b_ - a) * i / c for i in range(c)]
        Y.append(ys[-1]); C = [[[pchip(ys, [q[1][j][m] for q in st], y) for m in (0, 1)] for j in range(k)] for y in Y]; R = []; par = {}; i0 = 0; hard = set(corners) | {2 * k - 1 - c for c in corners}
        for y, pts in zip(Y, C):
            ring = pts + [[-w, z] for w, z in reversed(pts)]; m = len(ring); out = []; u = 0
            for i in range(m):
                p0, p1, p2, p3 = (ring[(i + q) % m] for q in (-1, 0, 1, 2)); t1 = [(p2[q] - p0[q]) / 2 for q in (0, 1)] if i not in hard else [(p2[q] - p1[q]) for q in (0, 1)]; t2 = [(p3[q] - p1[q]) / 2 for q in (0, 1)] if (i + 1) % m not in hard else [(p2[q] - p1[q]) for q in (0, 1)]; ln = math.dist(p1, p2)
                lim = lambda t: [v * min(1, 1.0 * ln / max(1e-6, math.hypot(*t))) for v in t]; t1, t2 = lim(t1), lim(t2)
                for j in range(n):
                    t = j / n; a, b2, c, d = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, 3 * t * t - 2 * t ** 3, t ** 3 - t * t; out.append((a * p1[0] + b2 * t1[0] + c * p2[0] + d * t2[0], -y, a * p1[1] + b2 * t1[1] + c * p2[1] + d * t2[1])); par[i0] = ((i + t) / m * s.per(st), -y + 50); i0 += 1
            R.append(out)
        par["wrap"] = s.per(st); s.par = par; return s.loft(R, mat)
    def per(s, st): return max(2 * sum(math.dist(a, b_) for a, b_ in zip(q[1], q[1][1:])) + 2 * q[1][0][0] + 2 * q[1][-1][0] for q in st)
    def nozzle(s, c, r0, r1, L, petals=22, d=(0, -1, 0)):
        """afterburner nozzle: overlapping petals, inner liner, flame holder"""
        c, d = V(c), V(d).normalized(); s.lathe(c, d, [(0, r0 * 1.02), (L * .12, r0 * 1.02), (L * .12, r0 * .98)], "burnt", 48, False)
        for i in range(petals):
            t = T2 * i / petals
            with s.at(c, d, (0, 0, 1)), s.bit(f"petal{r0:.2f}"):
                for q, (w, lift) in enumerate(((.56, .0), (.3, .012))):
                    a = t + (math.pi / petals if q else 0); R = []
                    for f in (.1, .4, .75, 1): rr = r0 + (r1 - r0) * f ** 1.4 + lift; h = T2 / petals * w; R.append([(rr * math.cos(a - h), rr * math.sin(a - h), L * f), (rr * math.cos(a + h), rr * math.sin(a + h), L * f), ((rr - .012) * math.cos(a + h), (rr - .012) * math.sin(a + h), L * f), ((rr - .012) * math.cos(a - h), (rr - .012) * math.sin(a - h), L * f)])
                    s.loft(R, "burnt" if q == 0 else "steel")
        s.lathe(c, d, [(L * .97, r1 * .97), (L * .5, (r0 + r1) / 2 * .95), (0, r0 * .93), (-L * .5, r0 * .9)], "soot", 48, False); s.lathe(c, d, [(-L * .45, r0 * .92), (-L * .44, r0 * .3), (-L * .2, .01)], "soot", 36, False)
        for q in (.35, .62): s.lathe(c, d, [(-L * .3, r0 * q), (-L * .27, r0 * (q + .05)), (-L * .3, r0 * (q + .1))], "burnt", 36, False)
    def blade(s, x, y, z, h=.2, c=.16, k=1): s.foil([((x, y, z - .01 * k), c, .022), ((x, y - h * .45, z + h * k), c * .55, .012)], (1, 0, 0), "white", low=1)
    def dome(s, x, y, z, r=.08, k=1): s.lathe((x, y, z), (0, 0, k), [(0, r), (r * .18, r * .97), (r * .4, r * .7), (r * .52, r * .3), (r * .54, .004)], "white", 24)
    def wick(s, p, l=.13): s.cyl(p, V(p) + V((0, -l, 0)), .004, .002, "rubber", 5)
    def nav(s, x, y, z, mat, l=.14): s.lathe((x, y, z), (0, -1, 0), [(0, .004), (.02, .016), (l * .5, .022), (l, .012)], mat, 12)
    def store(s, x, y, ztop, zbot, l=.8, w=.07):
        """pair of pylons with rounded nose, sway braces and bolts"""
        if x < 0: return
        for k in (-1, 1):
            R = [[(k * x + q * w / 2 * m, y + l / 2 * e * g, z) for q, m, e, g in ((0, 0, 1, 1), (1, .7, 1, .9), (1, 1, 1, .6), (1, 1, -1, .6), (1, .5, -1, .92), (0, 0, -1, 1), (-1, .5, -1, .92), (-1, 1, -1, .6), (-1, 1, 1, .6), (-1, .7, 1, .9))] for z, g2 in ((zbot, 0), (ztop, 0))]; s.loft(R, "camo")
            for e in (-1, 1): s.box((k * x, y + e * l * .22, zbot + .015), (w * 2.6, .045, .03), "dark"); [s.cyl((k * x + q * w * 1.2, y + e * l * .22, zbot - .035), (k * x + q * w * 1.2, y + e * l * .22, zbot + .02), .012, mat="steel", seg=8) for q in (-1, 1)]
            for q in (-1, 1):
                with s.at((k * x + q * w / 2, y, (ztop + zbot) / 2), (q, 0, 0), (0, 0, 1)): [s.bolt(-l * .25 + i * l * .1, j * (ztop - zbot) * .28, .008) for i in range(6) for j in (-1, 1)]
    def stencil(s, c, u, v, n): s.decal(c, u, v, f"st_{n}.png")
    def hull(s, st, mat="camo"):
        o = super().hull(st, mat)
        if s.seams and mat == "camo":
            R = [[(w, y, z) for w, z in c] for y, c in st]
            for k in (1, -1):
                q = lambda p: (p[0] * k, p[1], p[2])
                for a, b in zip(R, R[1:]): [s.weld(q(a[i]), q(b[i])) for i in range(1, len(a)) if abs(a[i][1] - b[i][1]) > .02]
                for r, nx in zip(R[1:-1], R[2:]): abs(r[1][1] - nx[1][1]) > .02 and [s.weld(q(r[i]), q(r[i + 1])) for i in range(1, len(r) - 1)]
        return o
    # ---------- fasteners and fittings (local frame) ----------
    def bolt(s, x, y, r=.013, h=.009, z=0, mat="camo"):
        with s.bit(f"bolt{mat}{r:.3f}{h:.3f}"): B.cyl(s, (x, y, z - .001), (x, y, z + h), r, r * .92, mat, 6)
    def bolts(s, w, h, step=.16, inset=.03, r=.012, z=0):
        for k, l, t in ((w, h, 0), (h, w, 1)):
            n = max(1, round((k - 2 * inset) / step))
            for i in range(n + 1 if t == 0 else n - 1):
                a = -k / 2 + inset + (k - 2 * inset) * (i + (1 if t else 0)) / n
                for q in (-1, 1): b_ = q * (l / 2 - inset); s.bolt(*((a, b_) if t == 0 else (b_, a)), r, z=z)
    def plate(s, w, h, t=.02, bolts=.18, mat="camo", x=0, y=0, z=0, inset=.032):
        s.box((x, y, z + t / 2), (w, h, t), mat)
        if bolts:
            M = s.M; s.M = (M or Matrix()) @ Matrix.Translation((x, y, z + t)); s.bolts(w, h, bolts, inset); s.M = M
    def grab(s, l=.22, h=.05, r=.009, x=0, y=0, z=0, vertical=False, mat="dark"):
        q = (lambda a, b: (x, y + a, z + b)) if vertical else (lambda a, b: (x + a, y, z + b))
        with s.bit(f"grab{l:.2f}{h:.2f}{r:.3f}{vertical}{mat}"): s.ptube([q(-l / 2, -.002), q(-l / 2, h), q(l / 2, h), q(l / 2, -.002)], r, 6, mat, .025, 2); [s.box((q(k * l / 2, 0)[0], q(k * l / 2, 0)[1], z + .003), (.035, .035, .006), mat) for k in (-1, 1)]
    def hinge(s, x, y, l=.12, r=.012, vertical=False, z=0, mat="camo"):
        a, b_ = ((x, y - l / 2, z + r * .7), (x, y + l / 2, z + r * .7)) if vertical else ((x - l / 2, y, z + r * .7), (x + l / 2, y, z + r * .7))
        with s.bit(f"hinge{l:.2f}{vertical}{mat}"): B.cyl(s, a, b_, r, mat=mat, seg=8); s.box((x, y, z + .004), (l * .8, .07, .008) if not vertical else (.07, l * .8, .008), mat)
    def latch(s, x, y, a=0, z=0):
        with s.bit(f"latch{a}"): B.cyl(s, (x, y, z), (x, y, z + .02), .018, mat="dark", seg=8); s.box((x + .03 * math.cos(a), y + .03 * math.sin(a), z + .017), (.075, .016, .01), "dark", rot=(0, 0, math.degrees(a)))
    def hatch(s, w, h, t=.05, x=0, y=0, handle=True, side=1, z=0):
        """rectangular hatch: coaming, rubber gap, rounded lid, hinges, handle, latches"""
        s.box((x, y, z + t * .3), (w + .06, h + .06, t * .6)); s.box((x, y, z + t * .55), (w + .012, h + .012, t * .5), "rubber"); s.box((x, y, z + t * .85), (w - .012, h - .012, t * .6), top=(.985, .985)); s.box((x, y, z + t * 1.2), (w * .72, h * .72, .012), top=(.95, .95))
        for k in (-1, 1): s.hinge(x + k * w * .3, y + side * (h / 2 + .005), .13, .016, z=z + t * .95); s.latch(x + k * w * .36, y - side * h * .42, 1.57, z=z + t * 1.15)
        if handle: s.grab(.2, .05, .009, x, y - side * h * .25, z + t * 1.18)
    def rhatch(s, r, x=0, y=0, t=.06, scopes=0, z=0, face=90):
        """round hatch with rim, bolts, hinge, handle and periscopes"""
        s.lathe((x, y, z), (0, 0, 1), [(0, r * 1.18), (t * .45, r * 1.17), (t * .5, r * 1.08), (t * .5, r * 1.02), (t * .35, r * 1.01)], "camo", 40); s.lathe((x, y, z + t * .3), (0, 0, 1), [(0, r * .99), (t * .55, r * .985), (t * .8, r * .93), (t * .95, r * .6), (t, r * .1)], "camo", 40)
        for i in range(16): a = T2 * i / 16; s.bolt(x + math.cos(a) * r * 1.125, y + math.sin(a) * r * 1.125, .011, z=z + t * .47)
        s.box((x, y - r * 1.06, z + t * .7), (r * .6, r * .3, t * .5)); s.hinge(x, y - r * 1.13, r * .8, .02, z=z + t * .85); s.grab(r * .7, .05, .01, x, y + r * .45, z + t * 1.1); s.latch(x + r * .55, y, .6, z=z + t * 1.12)
        for i in range(scopes): s.scope(x, y, r * 1.36, math.radians(face + (i - (scopes - 1) / 2) * 42), z=z)
    def scope(s, x, y, r, a, z=0, w=.2):
        c, q = math.cos(a), math.sin(a); d = math.degrees(a) - 90
        with s.bit(f"scope{w}"): s.box((x + c * r, y + q * r, z + .05), (w, .12, .1), rot=(0, 0, d), top=(.95, .75), shift=(0, .012)); s.box((x + c * (r + .055), y + q * (r + .055), z + .055), (w * .82, .025, .055), "glass", rot=(0, 0, d)); s.box((x + c * (r + .06), y + q * (r + .06), z + .1), (w * 1.02, .06, .012), "dark", rot=(0, 0, d))
    def grille(s, w, h, n=8, along="x", mat="camo", x=0, y=0, t=.035, tilt=35, z=0):
        """louvred grille: frame, dark hollow, tilted slats, bolts"""
        s.box((x, y, z + .004), (w, h, .008), "intake")
        for k in (-1, 1): s.box((x + k * (w / 2 - .0125), y, z + t / 2), (.025, h, t), mat); s.box((x, y + k * (h / 2 - .0125), z + t / 2), (w, .025, t), mat)
        L, D = (w, h) if along == "x" else (h, w)
        for i in range(n):
            p = -D / 2 + (i + .5) * D / n
            with s.bit(f"slat{L:.2f}{D / n:.3f}{along}{tilt}{mat}"):
                if along == "x": s.box((x, y + p, z + t * .5), (L - .04, D / n * .75, .007), mat, rot=(tilt, 0, 0))
                else: s.box((x + p, y, z + t * .5), (D / n * .75, L - .04, .007), mat, rot=(0, tilt, 0))
        for i in (-1, 1): [s.bolt(x + i * (w / 2 - .0125), y + j * (h / 2 - .0125), .008, z=z + t) for j in (-1, 1)]
    def dring(s, x, y, z=0, r=.04):
        with s.bit(f"dring{r}"): s.box((x, y, z + .006), (r * 1.6, r * 1.3, .012)); s.ptube([(x - r, y, z + .012), (x - r * .8, y + r * .4, z + .02), (x - r * .5, y + r * 1.3, z + .02), (x + r * .5, y + r * 1.3, z + .02), (x + r * .8, y + r * .4, z + .02), (x + r, y, z + .012)], .008, 6, "dark", .02, 2)
    def shackle(s, c, d=(0, 1, 0), k=1):
        c = V(c); d = V(d).normalized(); r = V((1, 0, 0)) if abs(d.x) < .7 else V((0, 1, 0)); w = .045 * k
        s.box(tuple(c), (.05 * k, .1 * k, .13 * k), "camo"); s.ptube([c + r * w + d * .02 * k, c + r * w + d * .1 * k, c + r * w * .8 + d * .17 * k, c - r * w * .8 + d * .17 * k, c - r * w + d * .1 * k, c - r * w + d * .02 * k], .016 * k, 8, "steel", .05 * k, 4); s.cyl(c - r * w * 1.5 + d * .035 * k, c + r * w * 1.5 + d * .035 * k, .018 * k, mat="steel", seg=8)
    def jerry(s, c, k=(1, 0, 0), mat="camo"):
        """jerry can standing at c, broad side facing k"""
        with s.at(c, k, (0, 0, 1)):
            for q in (-1, 1): s.box((0, .22, q * .042), (.33, .42, .08), mat, top=(.94, .95)) if q > 0 else s.box((0, .22, -.042), (.33, .42, .08), mat, top=(1.0, 1.0))
            s.box((0, .22, 0), (.345, .435, .014), mat); [s.box((0, .22, .083), (.36, .03, .006), mat, rot=(0, 0, a)) for a in (48, -48)]; [s.cyl((-.1, .46, z), (.06, .46, z), .011, mat=mat, seg=8) for z in (-.045, 0, .045)]; s.box((-.02, .445, 0), (.18, .04, .1), mat); s.cyl((.12, .43, 0), (.15, .48, 0), .028, mat=mat, seg=12)
            for y in (.1, .34): s.box((0, y, 0), (.355, .025, .18), "canvas")
    def shovel(s, l=1.05):
        """tools lie along local y"""
        s.cyl((0, -l * .5, .035), (0, l * .22, .035), .016, mat="wood", seg=10); s.ptube([(-.055, -l * .5, .035), (.055, -l * .5, .035)], .013, 8, "wood"); s.loft([[(-.03, l * .2, .03), (.03, l * .2, .03), (.03, l * .2, .045), (-.03, l * .2, .045)], [(-.11, l * .27, .02), (.11, l * .27, .02), (.11, l * .27, .027), (-.11, l * .27, .027)], [(-.105, l * .43, .025), (.105, l * .43, .025), (.105, l * .43, .031), (-.105, l * .43, .031)], [(-.02, l * .5, .03), (.02, l * .5, .03), (.02, l * .5, .036), (-.02, l * .5, .036)]], "steel"); s.clamp(0, -l * .3); s.clamp(0, l * .1)
    def axe(s, l=.85):
        s.cyl((0, -l * .5, .035), (0, l * .48, .035), .015, mat="wood", seg=10); s.loft([[(-.05, l * .38, .02), (-.05, l * .46, .02), (-.05, l * .46, .05), (-.05, l * .38, .05)], [(.03, l * .38, .02), (.03, l * .46, .02), (.03, l * .46, .05), (.03, l * .38, .05)], [(.14, l * .33, .033), (.14, l * .5, .033), (.14, l * .5, .037), (.14, l * .33, .037)]], "steel"); s.clamp(0, -l * .25); s.clamp(0, l * .2)
    def bar(s, l=1.2): s.cyl((0, -l / 2, .03), (0, l / 2, .03), .014, mat="steel", seg=8); s.clamp(0, -l * .3); s.clamp(0, l * .3)
    def clamp(s, x, y):
        with s.bit("clamp"): s.box((x, y, .012), (.1, .035, .024), "dark"); s.box((x, y, .045), (.05, .03, .02), "dark")
    def cable(s, pts, r=.013):
        s.ptube(pts, r, 8, "steel", .12, 6)
        for a, b_ in ((pts[0], pts[1]), (pts[-1], pts[-2])): d = (V(a) - V(b_)).normalized(); s.cyl(V(a) - d * .12, V(a), r * 1.7, mat="steel", seg=10); s.ring(V(a) + d * .05, d, .045, .014)
    def ring(s, c, d, R, r, mat="steel", n=14, seg=8, axis=None):
        c, d = V(c), V(d).normalized(); w = V(axis).normalized() if axis else (d.orthogonal().normalized()); u = d; rr = []
        for i in range(n + 1): a = T2 * i / n; q = u * math.cos(a) + w.cross(u).normalized() * math.sin(a); rr.append([c + q * R + (q * math.cos(T2 * k / seg) + w * math.sin(T2 * k / seg)) * r for k in range(seg)])
        s.loft(rr, mat, False)
    def extinguisher(s, c, d=(0, 0, 1)): s.lathe(c, d, [(0, .05), (.02, .062), (.3, .062), (.35, .04), (.37, .02), (.42, .02)], "red", 20)
    def aerial(s, c, l=1.9, lean=(-.05, 0)):
        c = V(c); s.box(tuple(c + V((0, 0, .015))), (.13, .13, .03)); s.lathe(c + V((0, 0, .03)), (0, 0, 1), [(0, .05), (.05, .045), (.07, .028), (.12, .03)] + [(.12 + i * .012, .026 if i % 2 else .032) for i in range(10)] + [(.25, .02), (.33, .014)], "rubber", 14); e = c + V((lean[1] * l, lean[0] * l, l)); s.cyl(c + V((0, 0, .34)), c.lerp(e, .55), .008, .006, "dark", 6); s.cyl(c.lerp(e, .55), e, .006, .0025, "dark", 6)
    def camera(s, c, d=(0, 1, 0), k=1):
        with s.at(c, d, (0, 0, 1)): s.box((0, 0, -.06 * k), (.11 * k, .1 * k, .13 * k)); s.box((0, .055 * k, -.03 * k), (.13 * k, .012, .19 * k)); s.lathe((0, 0, 0), (0, 0, 1), [(0, .042 * k), (.02 * k, .042 * k), (.02 * k, .034 * k), (.006, .032 * k)], "dark", 14); s.cyl((0, 0, .001), (0, 0, .008), .03 * k, mat="glass", seg=14); s.box((0, -.09 * k, -.06 * k), (.05 * k, .1 * k, .05 * k), "dark")
    def wiper(s, x, y, l=.4, a=60):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); s.cyl((x, y, 0), (x, y, .03), .02, mat="dark", seg=8); s.ptube([(x, y, .025), (x + c * l * .8, y + q * l * .8, .02)], .006, 6); s.box((x + c * l * .75, y + q * l * .75, .012), (l * .9, .012, .018), "rubber", rot=(0, 0, a + 12))
    def step(s, c, w=.4, d=.14, mat="dark"):
        x, y, z = c
        with s.bit(f"step{w}{d}{mat}"): s.ptube([(x, y - w / 2, z + .16), (x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + .16)], .014, 8, mat); s.box((x, y, z), (d * .6, w * .92, .018), mat); [s.box((x, y - w * .4 + i * w * .16, z + .012), (d * .6, .012, .01), mat) for i in range(6)]
    def headlight(s, x, y, z, r=.085, guard=True, d=(0, 1, 0), square=False):
        """lamp unit in a housing; local z is forward"""
        with s.at((x, y, z), d, (0, 0, 1)):
            if square: s.box((0, 0, -.03), (r * 2.5, r * 2.1, .1), "dark"); s.box((0, 0, .022), (r * 2.15, r * 1.75, .012), "chrome"); s.box((0, 0, .03), (r * 2.1, r * 1.7, .01), "light"); [s.box((k * r * .7, 0, .036), (.006, r * 1.6, .004), "chrome") for k in (-1, 0, 1)]
            else: s.lathe((0, 0, -.1), (0, 0, 1), [(0, r * .7), (.03, r * 1.05), (.1, r * 1.12), (.115, r * 1.1), (.115, r * .98), (.105, r * .96)], "dark", 28); s.lathe((0, 0, -.02), (0, 0, 1), [(0, r * .96), (.018, r * .93), (.032, r * .7), (.038, r * .3), (.04, .003)], "light", 28); s.ring((0, 0, .018), (1, 0, 0), r * 1.0, .007, "chrome", 28, 6, (0, 0, 1))
            if guard:
                w = r * 1.35
                for k in (-.5, .5): s.ptube([(k * w, w, -.06), (k * w, w * .95, .06), (k * w, -w * .95, .06), (k * w, -w, -.06)], .007, 6, "dark", .03, 2)
                for k in (-.45, .45): s.ptube([(w * 1.02, k * w, -.06), (w, k * w, .07), (-w, k * w, .07), (-w * 1.02, k * w, -.06)], .007, 6, "dark", .03, 2)
    def marker(s, c, d=(0, 1, 0), w=.1, h=.05, mat="amber"):
        with s.at(c, d, (0, 0, 1)): s.box((0, 0, .012), (w * 1.18, h * 1.3, .024), "dark"); s.box((0, 0, .03), (w, h, .02), mat, top=(.92, .85))
    def lamps(s, x, y, z, w=.17, h=.11):
        r = h * .8
        for k in (-1, 1): s.headlight(k * x, y + .05, z, r, True, square=w > h * 1.2); s.marker((k * (x + w * .95), y + .0, z + .01), (0, 1, 0), .06, .07); s.marker((k * (x - w * .95), y + .03, z - h * .2), (0, 1, 0), .045, .035, "light")
    def tail(s, x, y, z):
        for k in (-1, 1):
            with s.at((k * x, y, z), (0, -1, 0), (0, 0, 1)):
                s.box((0, 0, .02), (.13, .36, .04), "dark"); [s.box((0, .12 - i * .1, .045), (.095, .08, .014), m, top=(.92, .92)) for i, m in enumerate(("red", "amber", "light", ))]; [s.ptube([(q * .055, .19, .02), (q * .055, .19, .08), (q * .055, -.19, .08), (q * .055, -.19, .02)], .006, 6) for q in (-1, 1)]
    def mirror(s, x, y, z, k2=1):
        for k in (-1, 1):
            s.ptube([(k * x * .82, y - .12, z - .3), (k * (x - .02), y, z - .24), (k * x, y, z - .2), (k * x, y, z + .22), (k * (x - .02), y, z + .25), (k * x * .82, y - .12, z + .2)], .011, 8, "dark", .05); s.cyl((k * x * .8, y - .13, z - .31), (k * x * .83, y - .11, z - .29), .03, mat="dark", seg=10)
            s.box((k * (x + .02), y + .012, z + .05), (.2, .06, .3), "dark", top=(.9, .9)); s.box((k * (x + .02), y - .02, z + .05), (.17, .008, .26), "chrome"); s.box((k * (x + .02), y + .01, z - .16), (.18, .05, .1), "dark"); s.box((k * (x + .02), y - .017, z - .16), (.15, .006, .075), "chrome")
    def smoke(s, c, k=1, n=4, ang=35):
        """bank of grenade launchers on a bracket"""
        c = V(c); s.box(tuple(c + V((k * .06, -.09, .03))), (.2, .34, .03), "camo", rot=(0, 0, -k * 25)); 
        for row in range(2):
            for i in range(n):
                t = math.radians(8 + i * 62 / max(1, n - 1)) * k; e = V((math.sin(t) * .78, math.cos(t) * .78, .62)).normalized(); a = c + V((k * i * .058, -i * .055 - row * .1, .04 + row * .06))
                with s.at(a, e, (0, 0, 1)), s.bit("smoke"): s.lathe((0, 0, -.03), (0, 0, 1), [(0, .03), (.02, .044), (.05, .046), (.05, .042), (.2, .042), (.2, .047), (.225, .047), (.225, .036), (.18, .034)], "dark", 14); s.lathe((0, 0, .17), (0, 0, 1), [(0, .035), (.03, .03), (.035, .01)], "rubber", 12)
    # ---------- running gear ----------
    def wheel(s, x, y, z, r, w, hub="camo", lugs=26, studs=10, n=34):
        """military cross-country tyre with block tread, side ribs, dished rim with studs and tyre pressure line"""
        k = 1 if x > 0 else -1; d = (k, 0, 0); h = w / 2; X = lambda q: (x + k * q, y, z); a = X(-h)
        s.lathe(a, d, [(w * .16, r * .56), (w * .06, r * .6), (w * .015, r * .68), (0, r * .78), (w * .01, r * .87), (w * .05, r * .93), (w * .12, r * .955), (w * .88, r * .955), (w * .95, r * .93), (w * .99, r * .87), (w, r * .78), (w * .985, r * .68), (w * .94, r * .6), (w * .84, r * .56)], "tire", 48)
        for q in (.7, .735, .84): s.ring(X(h * (.985 if q < .8 else .97)), (0, 1, 0), r * q, .006, "tire", 48, 4, (1, 0, 0))
        for i in range(n):
            t = T2 * i / n
            for side in (-1, 1):
                for row, (x0, x1, sk, L, hh) in enumerate(((.5, .98, .35, .62, .05), (.06, .44, -.45, .6, .046))):
                    tt = t + (math.pi / n if (side > 0) else 0) + (math.pi / n * .7 if row else 0); st = T2 / n * L / 2; P = []
                    for rr in (r * .94, r * (1 + hh * .02)):
                        for q, e in ((x0, -1), (x1, -1), (x1, 1), (x0, 1)):
                            drop = r * .035 if q > .9 else 0; a_ = e * st * (.92 if rr > r * .95 else 1) + sk * (q - x0) * T2 / n; P.append((side * h * q * (.985 if rr > r * .95 else 1), (rr - drop) * math.sin(a_), (rr - drop) * math.cos(a_)))
                    with s.at((x, y, z), (0, math.sin(tt), math.cos(tt)), (0, math.cos(tt), -math.sin(tt))), s.bit(f"lug{r:.2f}{w:.2f}{row}{side}"): s.faces([(-p[0], p[1], p[2]) for p in P], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "tire")
                with s.at(X(side * h * .985), (side, 0, 0), (0, math.cos(t), math.sin(t))), s.bit(f"rib{r:.2f}{w:.2f}"): s.box((0, r * .885, 0), (r * .045, r * .07, .012), "tire")
        o = h * .55
        s.lathe(X(-h * .8), d, [(0, r * .575), (.02, r * .6), (.03, r * .56), (w * .5, r * .54), (h * .8 + o - .035, r * .55), (h * .8 + o + .02, r * .575), (h * .8 + o + .035, r * .59), (h * .8 + o + .04, r * .57), (h * .8 + o + .02, r * .53), (h * .8 + o - .02, r * .5), (h * .8 + o - .05, r * .46), (h * .8 + o - .055, r * .38), (h * .8 + o - .02, r * .35), (h * .8 + o - .015, r * .25), (h * .8 + o - .01, r * .24)], hub, 44)
        s.lathe(X(o - .02), d, [(0, r * .25), (.05, r * .24), (.075, r * .2), (.08, r * .13), (.12, r * .12), (.13, r * .1), (.135, .004)], hub, 32)
        for i in range(studs):
            t = T2 * i / studs
            with s.at(X(o - .02), d, (0, math.cos(t), math.sin(t))), s.bit(f"stud{r:.2f}"): B.cyl(s, (0, r * .305, 0), (0, r * .305, .022), r * .036, mat="steel", seg=6); B.cyl(s, (0, r * .305, .02), (0, r * .305, .042), r * .018, mat="steel", seg=6)
        for i in range(20):
            t = T2 * i / 20
            with s.at(X(o - .012), d, (0, math.cos(t), math.sin(t))), s.bit(f"rimbolt{r:.2f}"): B.cyl(s, (0, r * .515, 0), (0, r * .515, .014), r * .015, mat=hub, seg=6)
        for i in range(6):
            t = T2 * (i + .5) / 6
            with s.at(X(o + .055), d, (0, math.cos(t), math.sin(t))), s.bit(f"capbolt{r:.2f}"): B.cyl(s, (0, r * .165, 0), (0, r * .165, .012), r * .016, mat="steel", seg=6)
        s.ptube([X(o + .11), (x + k * (o + .13), y + r * .2, z + .02), (x + k * (o + .03), y + r * .5, z + .04), (x + k * (o - .0), y + r * .56, z + .04)], .008, 6, "rubber", .05)
    def tracks(s, x, w, road, r, front, rear, links=.15, thick=.05, skirt=None, teeth=11, returns=()):
        links = .125
        for k in (-1, 1):
            X = k * x
            def arc(y, z, R, a0, a1, n=12): return [(y + R * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + R * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            top0, top1 = (front[0], front[1] + front[2] + thick), (rear[0], rear[1] + rear[2] + thick); sag = [(top1[0] + (top0[0] - top1[0]) * i / 14, top1[1] + (top0[1] - top1[1]) * i / 14 - .035 * math.sin(math.pi * i / 14) - .012 * math.sin(3 * math.pi * i / 14) ** 2) for i in range(1, 14)]
            P = arc(front[0], front[1], front[2] + thick, 90, -35) + [(max(road) + r * .5, 0.045), (max(road) + r * .25, .03)] + [(min(road) - r * .25, 0.03), (min(road) - r * .5, .045)] + arc(rear[0], rear[1], rear[2] + thick, 215, 90) + sag; P.append(P[0]); L = [0]
            for a, b_ in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b_))
            n = round(L[-1] / links); q = L[-1] / n
            for i in range(n):
                d = q * (i + .5); j = max(m for m in range(len(P) - 1) if L[m] <= d); f = (d - L[j]) / max(1e-6, L[j + 1] - L[j]); a, b_ = P[j], P[j + 1]; e = V((0, b_[0] - a[0], b_[1] - a[1])).normalized(); c = (X, a[0] + (b_[0] - a[0]) * f, a[1] + (b_[1] - a[1]) * f); out = V((0, e.z, -e.y)); out = -out if out.dot(V((0, c[1] - (front[0] + rear[0]) / 2, c[2] - .45))) < 0 else out
                with s.at(c, out, e), s.bit(f"shoe{w:.2f}"):
                    s.box((0, 0, -.004), (w, q * .72, .024), "steel"); [B.cyl(s, (-w / 2 - .012, m * q * .36, -.004), (w / 2 + .012, m * q * .36, -.004), .016, mat="steel", seg=6) for m in (-1, 1)]; [s.box((m * w * .25, 0, .02), (w * .4, q * .62, .03), "rubber", top=(.9, .75)) for m in (-1, 1)]; s.box((0, 0, .014), (w * .06, q * .7, .026), "steel"); [s.box((m * (w / 2 - .012), 0, 0), (.03, q * .85, .045), "steel") for m in (-1, 1)]; s.box((0, 0, -.045), (.035, q * .5, .07), "steel", rot=(180, 0, 0), top=(.5, .45))
            for i, y in enumerate(road):
                c = r + .058
                for m in (-.26, .26):
                    s.lathe((X + m * w - .05, y, c), (1, 0, 0), [(0, r * .84), (.004, r * .985), (.02, r), (.08, r), (.096, r * .985), (.1, r * .84)], "rubber", 40, False); s.lathe((X + m * w - .046, y, c), (1, 0, 0), [(0, r * .3), (0, r * .8), (.006, r * .85), (.086, r * .85), (.092, r * .8), (.092, r * .3)], "camo", 40)
                o = X + k * (.26 * w + .045)
                s.lathe((o - k * .005, y, c), (k, 0, 0), [(0, r * .78), (-.02, r * .7), (-.035, r * .5), (-.01, r * .42), (.012, r * .4), (.02, r * .3), (.05, r * .28), (.06, r * .24), (.065, r * .1), (.066, .003)], "camo", 36)
                for j in range(8):
                    t = T2 * j / 8
                    with s.at((o, y, c), (k, 0, 0), (0, math.cos(t), math.sin(t))), s.bit("roadbolt"): B.cyl(s, (0, r * .355, 0), (0, r * .355, .022), .014, mat="steel", seg=6)
                    if j % 2 == 0:
                        with s.at((o, y, c), (k, 0, 0), (0, math.cos(t), math.sin(t))), s.bit("roadcap"): B.cyl(s, (0, r * .2, .05), (0, r * .2, .066), .009, mat="steel", seg=6)
                s.box((X - k * w * .62, y + .16, c + .06), (.07, .42, .12), "dark", rot=(-20, 0, 0))
            for m, (y, z, R) in enumerate((front, rear)):
                if m == 0:
                    for e in (-.28, .28):
                        s.lathe((X + e * w - .018, y, z), (1, 0, 0), [(0, R * .5), (0, R * .9), (.036, R * .9), (.036, R * .5)], "steel", 36)
                        for j in range(teeth):
                            t = T2 * j / teeth
                            with s.at((X + e * w, y, z), (0, math.cos(t), math.sin(t)), (0, -math.sin(t), math.cos(t))), s.bit("tooth"): s.box((0, 0, R * .97), (.034, R * .34, R * .22), "steel", top=(.9, .45))
                    s.lathe((X - k * w * .3, y, z), (k, 0, 0), [(0, R * .62), (w * .56, R * .62), (w * .6, R * .52), (w * .56, R * .4), (w * .64, R * .36), (w * .72, R * .3), (w * .73, .01)], "camo", 32)
                    for j in range(10):
                        t = T2 * j / 10
                        with s.at((X + k * w * .29, y, z), (k, 0, 0), (0, math.cos(t), math.sin(t))), s.bit("sprbolt"): B.cyl(s, (0, R * .55, 0), (0, R * .55, .022), .014, mat="steel", seg=6)
                else:
                    for e in (-.26, .26): s.lathe((X + e * w - .04, y, z), (1, 0, 0), [(0, R * .4), (0, R * .9), (.01, R), (.07, R), (.08, R * .9), (.08, R * .4)], "camo", 36)
                    s.lathe((X + k * w * .33, y, z), (k, 0, 0), [(0, R * .6), (.01, R * .4), (.05, R * .32), (.06, .01)], "camo", 28)
            for y, z, R in returns: [s.lathe((X + e * w - .03, y, z), (1, 0, 0), [(0, R * .5), (0, R), (.06, R), (.06, R * .5)], "rubber", 24) for e in (-.24, .24)]
    def strut(s, a, b, wheel_r, wheel_w, r=.05, fork=None, door=None):
        """landing gear leg: oleo, torque links, brace, brake line, wheel with hub"""
        a, b = V(a), V(b); m = a.lerp(b, .55); s.cyl(a, m, r * 1.15, mat="white", seg=16); s.cyl(m, b, r * .72, mat="chrome", seg=16); s.lathe(m - (b - a).normalized() * .03, b - a, [(0, r * 1.2), (.0, r * 1.45), (.05, r * 1.45), (.06, r * .8)], "white", 16); x, y, z = b; k = 1 if x > .05 else -1 if x < -.05 else 0; cx = x + (k * (wheel_w * .5 + r) if k else 0); p, q = m + V((0, -r * 1.2, -.02)), b + V((0, -r * .8, .03)); e = (p + q) / 2 + V((0, -r * 2.8, 0))
        for u, v in ((p, e), (e, q)): s.box(tuple((u + v) / 2), (r * 1.1, .016, (u - v).length), "white", rot=(-math.degrees(math.atan2((u - v).y, (u - v).z)), 0, 0))
        s.ptube([a + V((r * 1.3, 0, -.03)), m + V((r * 1.6, 0, 0)), b + V((r * 1.2, .01, .04))], max(.005, r * .13), 6, "rubber", .05); s.cyl((cx - wheel_w * .62, y, z), (cx + wheel_w * .62, y, z), r * .5, mat="steel", seg=12)
        if not k: [s.box((q_ * wheel_w * .68, y, z + wheel_r * .55), (r * .5, r * 1.3, wheel_r * 1.25), "white") for q_ in (-1, 1)]; s.box((0, y, z + wheel_r * 1.18), (wheel_w * 1.55, r * 1.5, r * .9), "white")
        w = wheel_w; s.lathe((cx - w / 2, y, z), (1, 0, 0), [(w * .1, wheel_r * .55), (0, wheel_r * .66), (0, wheel_r * .82), (w * .1, wheel_r * .94), (w * .28, wheel_r), (w * .36, wheel_r), (w * .37, wheel_r * .975), (w * .41, wheel_r * .975), (w * .42, wheel_r), (w * .58, wheel_r), (w * .59, wheel_r * .975), (w * .63, wheel_r * .975), (w * .64, wheel_r), (w * .72, wheel_r), (w * .9, wheel_r * .94), (w, wheel_r * .82), (w, wheel_r * .66), (w * .9, wheel_r * .55)], "tire", 40)
        s.lathe((cx - w * .42, y, z), (1, 0, 0), [(0, wheel_r * .2), (w * .06, wheel_r * .28), (w * .02, wheel_r * .5), (0, wheel_r * .57), (w * .84, wheel_r * .57), (w * .82, wheel_r * .5), (w * .78, wheel_r * .28), (w * .84, wheel_r * .2)], "white", 32)
        for i in range(8):
            t = T2 * i / 8
            for e_ in (-1, 1):
                with s.at((cx + e_ * w * .36, y, z), (e_, 0, 0), (0, math.cos(t), math.sin(t))), s.bit(f"gearbolt{wheel_r:.2f}"): B.cyl(s, (0, wheel_r * .39, 0), (0, wheel_r * .39, .012), wheel_r * .045, mat="steel", seg=6)
    def prop(s, c, r, blades=3, d=(0, 1, 0), chord=.16, spin=.25):
        c, d = V(c), V(d).normalized(); s.lathe(c - d * .12, d, [(0, r * .125), (.02, r * .13), (.1, r * .125), (.16, r * .112), (.22, r * .088), (.27, r * .06), (.31, r * .028), (.325, .003)], "dark", 32); u = d.orthogonal().normalized(); w = d.cross(u)
        for i in range(blades):
            t = T2 * i / blades; a = u * math.cos(t) + w * math.sin(t); t1 = d.cross(a); R = []; s.cyl(c + a * r * .06, c + a * r * .17, r * .035, mat="steel", seg=12)
            for f in (.12, .2, .32, .45, .6, .75, .88, .96, 1.0):
                q = pchip([.12, .3, .6, .9, 1], [.35, 1.05, 1.0, .72, .28], f); tw = math.radians(58 - 38 * f ** .8); e = (t1 * math.cos(tw) + d * math.sin(tw)) * chord * q / 2; n = a.cross(e).normalized() * chord * (.11 - .08 * f); p = c + a * r * f; R.append([p + e * math.cos(T2 * k / 12) + n * math.sin(T2 * k / 12) * (1 if math.sin(T2 * k / 12) > 0 else .4) for k in range(12)])
            n = len(R[0]); [s.faces([p for r_ in R[i0:i1 + 1] for p in r_], [(m * n + j, m * n + (j + 1) % n, (m + 1) * n + (j + 1) % n, (m + 1) * n + j) for m in range(i1 - i0) for j in range(n)] + ([tuple((i1 - i0) * n + j for j in range(n))] if i1 == 8 else [tuple(range(n))[::-1]]), mt) for i0, i1, mt in ((0, 7, "dark"), (7, 8, "amber"))]
    # ---------- finish ----------
    def decal(s, c, u, v, img, th=0):
        """marking (or plate with thickness th): laid onto the skin below it. centre, half vectors right and up"""
        c, u, v = V(c), V(u), V(v)
        if u.cross(v).normalized().z < -.6 and not th: u = -u                       # read from above, not mirrored
        if s.M: R = s.M.to_3x3(); c, u, v = s.M @ c, R @ u, R @ v
        s.decals.append((s.bone, c, u, v, img, th))
    def patch(s, c, w, h, side=1, th=.007, top=False):
        """access panel following a curved skin: on the side (w along y, h along z) or on top (w along x, h along y)"""
        s.decal(c, *(((w / 2, 0, 0), (0, h / 2 * side, 0)) if top else ((0, side * w / 2, 0), (0, 0, h / 2))), "panel", th)
    def wrap(s, shells):
        from mathutils.bvhtree import BVHTree
        T = {}; out = []
        for o in shells:
            if "bits" in o: continue
            k = "_" if o["bone"].startswith("_") else o["bone"]; T.setdefault(k, bmesh.new()).from_mesh(o.data)
        T = {k: BVHTree.FromBMesh(q) for k, q in T.items()}
        for i, (bone, c, u, v, img, th) in enumerate(s.decals):
            n = u.cross(v).normalized(); rd = img.startswith("round"); nx, ny = (12, 12) if rd else (max(4, min(20, round(u.length * 2 / .03))), max(4, min(14, round(v.length * 2 / .03)))); P, UV = [], []; tree = T.get(bone)
            hits = []
            for j in range(ny + 1):
                for k in range(nx + 1):
                    x, y = 2 * k / nx - 1, 2 * j / ny - 1
                    if rd: x, y = x * math.sqrt(1 - y * y / 2) * .97, y * math.sqrt(1 - x * x / 2) * .97
                    p = c + u * x + v * y; h = tree.ray_cast(p + n * .16, -n, .5) if tree else (None,); UV.append((x / 2 + .5, y / 2 + .5)); hits.append((h[0] - p).dot(n) if h[0] else None); P.append(p)
            ok = [h for h in hits if h is not None]; mid = sorted(ok)[len(ok) // 2] if ok else 0; lim = .35 * max(u.length, v.length) + .02; D = [mid if h is None or abs(h - mid) > lim else h for h in hits]; P = [p + n * (d + .004 + th) for p, d in zip(P, D)]; F = [(j * (nx + 1) + k, j * (nx + 1) + k + 1, (j + 1) * (nx + 1) + k + 1, (j + 1) * (nx + 1) + k) for j in range(ny) for k in range(nx)]
            if not rd:                                                                  # rim down into the skin, so no gap shows under the edge
                E = [k for k in range(nx + 1)] + [j * (nx + 1) + nx for j in range(1, ny + 1)] + [ny * (nx + 1) + k for k in range(nx - 1, -1, -1)] + [j * (nx + 1) for j in range(ny - 1, 0, -1)]; b0 = len(P); P += [P[e] - n * (th + .006) for e in E]; UV += [UV[e] for e in E]; m = len(E); F += [(E[(q + 1) % m], E[q], b0 + q, b0 + (q + 1) % m) for q in range(m)]
            me = bpy.data.meshes.new(f"decal{i}"); me.from_pydata([tuple(p) for p in P], [], F); L = [me.uv_layers.new(name=q) for q in ("src", "bake", "par")]
            for l in me.loops: L[0].data[l.index].uv = UV[l.vertex_index]; L[2].data[l.index].uv = (-99, -99)
            for f in me.polygons: f.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(40)); o = bpy.data.objects.new(me.name, me); o["bone"] = bone; o["img"] = img; bpy.context.scene.collection.objects.link(o); out.append(o)
        return out
    def objects(s, angle=32):
        out = []; dg = bpy.context.evaluated_depsgraph_get(); log = {b_: d["log"] for b_, d in s.bits.items()}; mesh = [(b_, bm, None) for b_, bm in s.parts.items()] + [(b_, d["bm"], d["log"]) for b_, d in s.bits.items()]; dec = s.decals; s.parts, s.decals = {}, []
        for bone, bm, lg in mesh:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); [bm.loops.layers.uv.new(q) for q in ("src", "bake")]
            if lg:
                g = bm.faces.layers.int.new("inst"); bm.faces.ensure_lookup_table()
                for i, (key, a, z) in enumerate(lg):
                    for q in range(a, z): bm.faces[q][g] = i
            for f in bm.faces: f.smooth = True
            nm = bone + ("_bits" if lg else ""); me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); [me.materials.append(bpy.data.materials.get("slot_" + q) or bpy.data.materials.new("slot_" + q)) for q in MATS[:-1]]; o = bpy.data.objects.new(nm, me); o["bone"] = bone; bpy.context.scene.collection.objects.link(o)
            if not lg: m = o.modifiers.new("b", "BEVEL"); m.limit_method = "WEIGHT"; m.width = .03; m.segments = 2; m.use_clamp_overlap = True; m.harden_normals = False; m.miter_outer = "MITER_ARC"
            bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; me2.set_sharp_from_angle(angle=math.radians(angle))
            w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 60; bpy.context.view_layer.update(); me3 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me3
            if lg: o["bits"] = 1; s.keys = getattr(s, "keys", {}); s.keys[o.name] = [q[0] for q in lg]
            far = max((abs(c) for v in me3.vertices for c in v.co), default=0)
            if not far < 30: raise ValueError(f"{nm}: stray geometry at {far:.0f} m")
            out.append(o)
        s.decals = dec; return out + s.wrap(out)
