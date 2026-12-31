"""Drawing helpers for the unit labels: flat shapes with thin cuts, like the game's own. y points up."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W, H, K = 416, 216, 4
def rot(p, a, c=(0, 0)): a = math.radians(a); x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
def sm(pts, n=8):
    """smooth closed curve through the points"""
    o = []; N = len(pts)
    for i in range(N):
        a, b, c, d = (pts[(i + j) % N] for j in (-1, 0, 1, 2))
        for k in range(n):
            t = k / n; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return o
class D:
    def __init__(s, w, h, u, ox=0, oy=0): s.u, s.ox, s.oy, s.h = u, ox, oy, int(h * u); s.im = Image.new("L", (int(w * u), s.h)); s.d = ImageDraw.Draw(s.im)
    def t(s, p): return ((p[0] + s.ox) * s.u, s.h - (p[1] + s.oy) * s.u)
    def P(s, pts, f=1): s.d.polygon([s.t(p) for p in pts], fill=255 * f); return s
    def L(s, pts, w, f=1):
        q = [s.t(p) for p in pts]; w = w * s.u; s.d.line(q, fill=255 * f, width=max(1, round(w)), joint="curve"); [s.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255 * f) for x, y in q] if w > 3 else None; return s
    def C(s, x, y, r, f=1): a, b = s.t((x, y)); r *= s.u; s.d.ellipse((a - r, b - r, a + r, b + r), fill=255 * f); return s
    def R(s, x0, y0, x1, y1, r=0, f=1): a, b = s.t((min(x0, x1), max(y0, y1))); c, e = s.t((max(x0, x1), min(y0, y1))); s.d.rounded_rectangle((a, b, c, e), r * s.u, fill=255 * f); return s
    def O(s, x, y, r, w): return s.C(x, y, r).C(x, y, r - w, 0)
    def halo(s, pts, g): s.L(list(pts) + [pts[0]], g * 2, 0); return s.P(pts)             # shape with a gap around it
    def crop(s): return s.im.crop(s.im.getbbox())
def fit(a, w, h): k = min(w / a.width, h / a.height); return a.resize((max(1, round(a.width * k)), max(1, round(a.height * k))), Image.LANCZOS)
def put(cv, a, cx, cy, gap=3):
    """paste with a gap around it, centre in label pixels"""
    p = (int(cx * K - a.width / 2), int(cy * K - a.height / 2)); big = Image.new("L", cv.size); big.paste(a, p); cv.paste(0, (0, 0), big.filter(ImageFilter.GaussianBlur(gap * K * .6)).point(lambda v: 255 if v > 22 else 0)); cv.paste(255, (0, 0), big.point(lambda v: 255 if v > 127 else 0))
def finish(m, outline=False):
    m = m.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: 255 if v > 127 else 0)
    if outline: m = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(13)))
    m = m.resize((W, H), Image.LANCZOS); sh = ImageChops.offset(m, 2, 3).filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: int(v * .6)); out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.putalpha(sh); t = Image.new("RGBA", (W, H), (255, 255, 255, 0)); t.putalpha(m); out.alpha_composite(t); return out
def blank(): return Image.new("L", (W * K, H * K))
def vehicle(a, w=.86, h=.66): m = blank(); s = fit(a, W * w * K, H * h * K).point(lambda v: 255 if v > 127 else 0); m.paste(s, ((W * K - s.width) // 2, int(H * .9 * K) - s.height)); return m
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(s * K))
