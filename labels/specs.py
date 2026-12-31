"""The five specialization badges, drawn like the game's own: pale solid shapes, cut lines, a soft shadow, no frame.
   python specs.py <output folder> [preview.png]"""
import sys, math, os
from PIL import Image, ImageDraw, ImageFilter
Z = 1024; INK = (227, 246, 227)

class Mark:
    def __init__(s): s.im = Image.new("L", (Z, Z), 0); s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, v=255, gap=0):
        if gap: s.d.line(list(pts) + [pts[0], pts[1]], fill=0, width=gap * 2, joint="curve")
        s.d.polygon(pts, fill=v)
    def disc(s, x, y, r, v=255, ry=None): ry = ry or r; s.d.ellipse((x - r, y - ry, x + r, y + ry), fill=v)
    def line(s, pts, w, v=255):
        s.d.line(pts, fill=v, width=w, joint="curve"); [s.disc(x, y, w / 2, v) for x, y in (pts[0], pts[-1])]
    def box(s, x0, y0, x1, y1, v=255, r=0): s.d.rounded_rectangle((x0, y0, x1, y1), r, fill=v)
    def under(s, other, gap=14):
        """put `other` on top, with a clear line around it"""
        m = other.im.filter(ImageFilter.MaxFilter(3)); m = m.filter(ImageFilter.GaussianBlur(gap * .72)).point(lambda p: 255 if p > 22 else 0)
        s.im.paste(0, (0, 0), m); s.im.paste(255, (0, 0), other.im); s.d = ImageDraw.Draw(s.im)
    def mirror(s): s.im.paste(255, (0, 0), s.im.transpose(Image.FLIP_LEFT_RIGHT)); s.d = ImageDraw.Draw(s.im)

def rot(pts, a, c=(0, 0), at=(0, 0)):
    k, q = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(at[0] + (x - c[0]) * k - (y - c[1]) * q, at[1] + (x - c[0]) * q + (y - c[1]) * k) for x, y in pts]
def curve(p0, p1, p2, n=24): return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(p0, p1, p2)) for t in (i / n for i in range(n + 1))]
def star(x, y, r, a=-90, k=.4): return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(a + 36 * i)), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(a + 36 * i))) for i in range(10)]
def moon(m, x, y, r, hole=0):
    """crescent and star; `hole` clears a round field for it first"""
    if hole: m.disc(x + r * .1, y, r * hole, 0)
    c = Mark(); c.disc(x, y, r); c.disc(x + r * .27, y, r * .79, 0); c.poly(star(x + r * .62, y, r * .46, 180)); m.under(c, 10)

def leaf(L, W): return curve((0, 0), (W, L * .42), (0, L)) + curve((0, L), (-W, L * .42), (0, 0))[1:]
def wreath(m, cx, cy, R, a0, a1, n, L=120, W=44, rx=1.0):
    """laurel on both sides; angles from the bottom upwards"""
    h = Mark(); h.line([(cx - rx * R * math.sin(math.radians(a)), cy + R * math.cos(math.radians(a))) for a in range(a0, a1 - 6, 3)], 15)
    for i in range(n):
        a = a0 + 6 + (a1 - a0 - 6) * i / (n - 1); x, y = cx - rx * R * math.sin(math.radians(a)), cy + R * math.cos(math.radians(a)); k = 1 - .25 * i / n
        for side in (-1, 1): h.poly(rot(leaf(L * k, W * k), a + 90 + side * 38 - 0, at=(x, y)), 255, 5)
    if n: h.poly(rot(leaf(L * .8, W * .8), a1 + 90, at=(cx - rx * R * math.sin(math.radians(a1 - 6)), cy + R * math.cos(math.radians(a1 - 6)))), 255, 5)
    h.mirror(); m.under(h, 8)

def wings(m, y, x0, span, rows=((9, 1.0, 58), (7, .62, 54)), drop=.55, lift=150):
    """a spread pair of wings: long primaries fanned from the shoulder, a second row of short feathers on top"""
    h = Mark()
    for n, k, w in rows:
        for i in reversed(range(n)):
            t = i / (n - 1); L = span * k * (1 - .5 * t); a = 200 - 0 + (-1) * (-6) + (-t * 74); bx, by = 512 - x0 - (1 - t) * span * .26, y - (1 - t) * lift * .55 + t * 46
            f = [(0, -w * .32), (L * .8, -w * .5), (L * .97, -w * .22), (L, w * .1), (L * .9, w * .42), (0, w * .32)]
            h.poly(rot(f, a, at=(bx, by)), 255, 6)
    top = curve((512 - x0 + 8, y + 36), (512 - x0 - span * .12, y - lift * .75), (512 - x0 - span * .48, y - lift * .62)) + curve((512 - x0 - span * .46, y - lift * .4), (512 - x0 - span * .16, y - lift * .3), (512 - x0 + 8, y + 86))
    h.poly(top, 255, 6); h.mirror(); m.under(h, 10)

def dagger(top, tip, w=62, guard=250, grip=170):
    """a straight commando dagger, point down"""
    d = Mark(); g = top + grip + 62
    d.disc(512, top + 30, 36); d.box(512 - 27, top + 48, 512 + 27, g + 6, 255, 10); [d.box(512 - 40, top + 78 + i * 34, 512 + 40, top + 88 + i * 34, 0) for i in range(int((grip - 20) / 34))]
    d.poly(curve((512 - guard / 2, g - 16), (512, g + 22), (512 + guard / 2, g - 16)) + curve((512 + guard / 2, g + 22), (512, g + 56), (512 - guard / 2, g + 22))); [d.disc(512 + s * guard / 2, g + 3, 25) for s in (-1, 1)]
    d.poly([(512 - w, g + 50), (512 + w, g + 50), (512 + w * .86, tip - 170), (512, tip), (512 - w * .86, tip - 170)]); d.box(512 - 5, g + 74, 512 + 5, tip - 120, 0); return d

def commando():
    m = Mark(); wings(m, 650, 62, 372)
    c = Mark(); cx, top, R = 512, 40, 268
    c.d.pieslice((cx - R, top, cx + R, top + 2 * R * 1.04), 180, 360, fill=255); yb = top + R * 1.04
    n = 5; xs = [cx - R + 2 * R * i / n for i in range(n + 1)]
    for a, b in zip(xs, xs[1:]): c.disc((a + b) / 2, yb + 4, (b - a) / 2 - 1, 0, 34)
    for i in range(1, n): x = xs[i]; c.line(curve((cx, top - 6), (cx + (x - cx) * 1.06, top + 90), (x, yb)), 11, 0)
    for x in xs: c.line([(x + (cx - x) * .02, yb - 4), (cx + (x - cx) * .1, 742)], 14)
    m.under(c, 12); m.under(dagger(520, 1000, 44, 190, 96), 13); moon(m, 512 - 12, 196, 88, 1.34); return m

def armour():
    m = Mark(); wreath(m, 512, 560, 410, 14, 146, 9, 128, 46)
    t = Mark()
    t.poly([(300, 690), (724, 690), (748, 770), (724, 800), (300, 800), (276, 770)])                       # lower hull
    for s in (-1, 1):
        x = 512 + s * 236; t.box(x - 62, 640, x + 62, 850, 255, 18); [t.box(x - 70, 668 + i * 36, x + 70, 677 + i * 36, 0) for i in range(5)]
    t.poly([(262, 610), (762, 610), (790, 664), (762, 690), (262, 690), (234, 664)], 255, 8)               # upper hull and skirts
    t.poly([(352, 470), (420, 418), (604, 418), (672, 470), (716, 560), (690, 602), (334, 602), (308, 560)], 255, 9)   # turret front
    t.line([(512, 440), (512, 600)], 9, 0); [t.poly([(512 + s * 40, 470), (512 + s * 146, 484), (512 + s * 176, 556), (512 + s * 44, 572)], 0) for s in (-1, 1)]; [t.poly([(512 + s * 52, 484), (512 + s * 138, 496), (512 + s * 160, 546), (512 + s * 54, 560)]) for s in (-1, 1)]
    t.disc(512, 520, 66, 0); t.disc(512, 520, 54); t.disc(512, 520, 30, 0); t.disc(512, 520, 13)              # the gun, seen from the front
    t.box(430, 372, 520, 412, 255, 8); t.box(566, 384, 618, 412, 255, 6); t.line([(476, 360), (476, 318)], 13); [t.disc(512 + s * 196, 650, 17, 0) for s in (-1, 1)]
    m.under(t, 14); moon(m, 500, 190, 122); return m

def special():
    m = Mark(); wreath(m, 512, 560, 392, 16, 128, 9, 124, 46)
    c = Mark(); c.disc(512, 590, 236); c.disc(512, 520, 190, 0); m.under(c, 13)
    d = dagger(56, 1010, 60, 310, 170); d.disc(512, 86, 46, 0); d.poly(star(512, 74, 72)); m.under(d, 15); return m

def marine():
    m = Mark(); wreath(m, 512, 520, 418, 62, 146, 7, 118, 44)
    a = Mark(); cx = 512; a.disc(cx, 118, 86); a.disc(cx, 118, 46, 0); a.poly([(cx - 40, 196), (cx + 40, 196), (cx + 54, 880), (cx - 54, 880)])
    a.box(cx - 212, 252, cx + 212, 318, 255, 20); [a.disc(cx + s * 214, 285, 44) for s in (-1, 1)]
    for s in (-1, 1):
        a.poly(curve((cx, 1004), (cx + s * 330, 950), (cx + s * 352, 640)) + curve((cx + s * 268, 660), (cx + s * 240, 846), (cx, 872))); a.poly([(cx + s * 404, 716), (cx + s * 360, 548), (cx + s * 208, 664), (cx + s * 300, 700)])
    m.under(a, 17); rope = Mark(); p = curve((cx + 62, 150), (cx + 236, 260), (cx + 20, 384)) + curve((cx + 20, 384), (cx - 200, 470), (cx - 40, 640))[1:] + curve((cx - 40, 640), (cx + 170, 760), (cx + 84, 930))[1:]
    rope.line(p, 40); [rope.line([(x - 22, y + 16), (x + 22, y - 16)], 8, 0) for x, y in p[2:-1:3]]; m.under(rope, 10); moon(m, cx - 14, 560, 112, 1.3); return m

def thunder():
    m = Mark(); wings(m, 440, 44, 392, ((10, 1.0, 54), (8, .62, 48)), lift=190)
    b = Mark(); b.poly([(452, 236), (636, 236), (566, 486), (678, 486), (424, 1006), (486, 622), (366, 622)]); m.under(b, 17)
    g = Mark(); g.poly([(468, 660), (430, 880), (330, 800), (362, 720), (300, 700)]); g.mirror(); m.under(g, 10); m.under(b, 17); moon(m, 498, 118, 104); return m

def finish(m, size=256):
    bb = m.im.getbbox(); w, h = bb[2] - bb[0], bb[3] - bb[1]; k = (size * .94) / max(w, h); im = m.im.crop(bb).resize((round(w * k), round(h * k)), Image.LANCZOS)
    a = Image.new("L", (size, size), 0); a.paste(im, ((size - im.width) // 2, (size - im.height) // 2 - 2))
    sh = Image.new("L", (size, size), 0); sh.paste(a, (3, 5)); sh = sh.filter(ImageFilter.GaussianBlur(3.2)).point(lambda p: int(p * .62))
    out = Image.new("RGBA", (size, size), (20, 24, 22, 0)); out.putalpha(sh); ink = Image.new("RGBA", (size, size), INK + (255,)); ink.putalpha(a); return Image.alpha_composite(out, ink)

ALL = {"SPEC_TR_CMD": commando, "SPEC_TR_ARM": armour, "SPEC_TR_SOF": special, "SPEC_TR_MAR": marine, "SPEC_TR_THU": thunder}
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); done = {n: finish(f()) for n, f in ALL.items()}
    for n, im in done.items(): im.save(f"{sys.argv[1]}/{n}.png")
    if len(sys.argv) > 2:
        s = Image.new("RGB", (5 * 290, 400), (60, 62, 66))
        for i, im in enumerate(done.values()): s.paste(im, (i * 290 + 17, 10), im); t = im.resize((96, 96), Image.LANCZOS); s.paste(t, (i * 290 + 40, 285), t); t = im.resize((48, 48), Image.LANCZOS); s.paste(t, (i * 290 + 170, 310), t)
        s.save(sys.argv[2])
