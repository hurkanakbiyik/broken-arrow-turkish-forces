"""Infantry labels: Turkish insignia above, the weapons that give the squad its role below."""
from draw import *
import weapons as w
C = 208
def tab(cv, text, size=25, y=10, wide=None):
    """curved shoulder tab with the text cut out"""
    f = F(size); L = [f.getlength(c) + size * K * .07 for c in text]; R = 330 * K; tot = sum(L); half = (tot / 2 + 15 * K) / R; h = (size + 13) * K; cy = y * K + R; d = ImageDraw.Draw(cv); cx = C * K
    band = lambda r0, r1, a: [(cx + r1 * math.sin(t), cy - r1 * math.cos(t)) for t in (a * (i / 30 - .5) * 2 for i in range(31))] + [(cx + r0 * math.sin(t), cy - r0 * math.cos(t)) for t in (a * (.5 - i / 30) * 2 for i in range(31))]
    d.polygon(band(R - h, R, half), fill=255); g = 2.6 * K; d.polygon(band(R - h + g, R - g, half - g / R), fill=0); d.polygon(band(R - h + g * 1.75, R - g * 1.75, half - g * 1.75 / R), fill=255); a = -tot / 2 / R
    for ch, l in zip(text, L):
        t = a + l / 2 / R; r = R - h / 2; q = int(size * K * 2); im = Image.new("L", (q, q)); ImageDraw.Draw(im).text((q / 2, q / 2 + size * K * .36), ch, font=f, fill=255, anchor="ms"); im = im.rotate(-math.degrees(t), resample=Image.BICUBIC); cv.paste(0, (int(cx + r * math.sin(t) - q / 2), int(cy - r * math.cos(t) - q / 2)), im); a += l / R
def star(d, x, y, r, a=0, f=1): d.P([(x + (r if i % 2 == 0 else r * .382) * math.cos(math.radians(a + 36 * i)), y + (r if i % 2 == 0 else r * .382) * math.sin(math.radians(a + 36 * i))) for i in range(10)], f)
def crescent(d, x, y, r, f=1): d.C(x, y, r, f).C(x + r * .25, y, r * .8, 1 - f); star(d, x + r * .98, y, r * .46, 180, f)
def E_anchor(d): d.O(0, 40, 9, 5).R(-3.4, -36, 3.4, 33).R(-18, 20, 18, 27, 2); d.P([(q[0], q[1]) for q in [(34 * math.sin(t), -6 - 34 * math.cos(t)) for t in (math.radians(-78 + i * 7.8) for i in range(21))] + [(25 * math.sin(t), 0 - 32 * math.cos(t)) for t in (math.radians(78 - i * 7.8) for i in range(21))]]); [d.P([(s * 40, -4), (s * 34, 12), (s * 22, -2)]) for s in (-1, 1)]
def E_trident(d): d.R(-3.4, -46, 3.4, 44).P([(-7, 34), (0, 50), (7, 34)]); d.P([(30 * math.cos(math.radians(180 + i * 9)), 14 + 26 * math.sin(math.radians(180 + i * 9))) for i in range(21)] + [(22 * math.cos(math.radians(360 - i * 9)), 14 + 18 * math.sin(math.radians(360 - i * 9))) for i in range(21)]); [d.R(s * 26 - 4, 12, s * 26 + 4, 34).P([(s * 26 - 8, 32), (s * 26, 48), (s * 26 + 8, 32)]) for s in (-1, 1)]; d.R(-14, -30, 14, -24, 2)
def E_tower(d): d.P([(0, 50), (50, 0), (0, -50), (-50, 0)]).P([(0, 43), (43, 0), (0, -43), (-43, 0)], 0).P([(0, 38), (38, 0), (0, -38), (-38, 0)]).P([(-15, -19), (-12, 8), (-17, 8), (-17, 20), (-10, 20), (-10, 14), (-4, 14), (-4, 20), (4, 20), (4, 14), (10, 14), (10, 20), (17, 20), (17, 8), (12, 8), (15, -19)], 0).R(-4, -19, 4, -7, 3)
def E_para(d): d.P([(44 * math.cos(math.radians(i * 9)), 8 + 40 * math.sin(math.radians(i * 9))) for i in range(21)]); [d.C(-33 + i * 22, 6, 11, 0) for i in range(4)]; [d.L([(x, 9), (0, -36)], 2.6) for x in (-42, -21, 0, 21, 42)]; d.R(-7, -48, 7, -32, 2); [d.L([(x * .5, 47 - abs(x) * .25), (x, 14)], 2, 0) for x in (-22, 22)]
def E_shield(d): d.P(sm([(-36, 40), (0, 46), (36, 40), (36, 2), (22, -30), (0, -46), (-22, -30), (-36, 2)], 4)).P(sm([(-29, 34), (0, 39), (29, 34), (29, 2), (17, -26), (0, -38), (-17, -26), (-29, 2)], 4), 0); crescent(d, -6, 3, 21)
def E_wheel(d): d.O(0, 0, 44, 13).O(0, 0, 13, 7); [d.L([(12 * math.cos(math.radians(a)), 12 * math.sin(math.radians(a))), (34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a)))], 6) for a in range(0, 360, 60)]; [d.L([(46 * math.cos(math.radians(a)), 46 * math.sin(math.radians(a))), (40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a)))], 3, 0) for a in range(0, 360, 20)]
def E_scope(d): d.O(0, 0, 40, 6); [d.L([(math.cos(math.radians(a)) * 50, math.sin(math.radians(a)) * 50), (math.cos(math.radians(a)) * 12, math.sin(math.radians(a)) * 12)], 5) for a in (0, 90, 180, 270)]; d.C(0, 0, 5)
def E_eye(d): d.P([(-54, 0)] + [(-54 + i * 5.4, 34 * math.sin(math.pi * i / 20)) for i in range(21)] + [(54 - i * 5.4, -34 * math.sin(math.pi * i / 20)) for i in range(21)]).C(0, 0, 25, 0).C(0, 0, 17).C(6, 7, 5, 0)
def E_sabres(d):
    for s in (-1, 1):
        A = [(-46, 34), (-30, 28), (0, 4), (26, -22), (30, -18), (4, 12), (-26, 34)]; A = [(s * x, y) for x, y in A]; d.halo(A, 2.6).L([(s * 20, -26), (s * 34, -12)], 6).L([(s * 28, -20), (s * 42, -36)], 7).C(s * 43, -37, 5)
def E_star(d): crescent(d, -10, 0, 42)
def emblem(cv, fn, text=None, h=66, y=6):
    d = D(120, 120, 8, 60, 60); fn(d); a = fit(d.crop(), 90 * K, h * K); f = F(46); tw = f.getlength(text) / K + 12 if text else 0; aw = a.width / K; x0 = C - (aw + tw) / 2; put(cv, a, x0 + aw / 2, y + h / 2, 0)
    if text: ImageDraw.Draw(cv).text(((x0 + aw + 12) * K, (y + h / 2) * K), text, font=f, fill=255, anchor="lm")
def gun(cv, a, cx, cy, wd, ht, ang=0, flip=False, gap=3):
    a = a.crop() if hasattr(a, "crop") and isinstance(a, D) else a; a = a.transpose(Image.FLIP_LEFT_RIGHT) if flip else a; a = a.rotate(ang, expand=True, resample=Image.BICUBIC) if ang else a; a = a.crop(a.getbbox()); put(cv, fit(a, wd * K, ht * K).point(lambda v: 255 if v > 127 else 0), cx, cy, gap)
def under(cv, *g):
    """one or two weapons below the insignia"""
    if len(g) == 1: gun(cv, g[0], C, 140, 336, 110)
    else: gun(cv, g[0], 158, 110, 250, 74); gun(cv, g[1], 260, 162, 250, 74)
def tall(cv, *g):
    """no insignia: the weapons use the whole label, the corners stay free for count and price"""
    if len(g) == 1: gun(cv, g[0], C, 126, 350, 138)
    else: gun(cv, g[0], 186, 74, 236, 112, 24); gun(cv, g[1], 236, 150, 300, 92)
def cross(cv, a, b2): gun(cv, a, C, 112, 300, 170, 33); gun(cv, b2, C, 112, 300, 170, 33, True)
T = lambda t, *g, s=25: lambda cv: (tab(cv, t, s), under(cv, *g)); M = lambda e, *g, text=None: lambda cv: (emblem(cv, e, text), under(cv, *g)); A = lambda *g: lambda cv: tall(cv, *g)
OK, BB = "ÖZEL KUVVETLER", "BORDO BERELİ"
INF = dict(
    cmd_recce=T("KOMANDO", w.pkm(), w.mpt76()), mak=M(E_para, w.hk416(), text="MAK"), cmd_eryx=T("KOMANDO", w.kornet()), cmd_atgm=T("KOMANDO", w.karaok()), cmd_mk19=T("KOMANDO", w.mk19()), cmd_m2=T("KOMANDO", w.m2()),
    kmd1=T("1. KOMANDO", w.law(), w.mpt76()), kmd2at=T("2. KOMANDO", w.rpg7(), w.mpt76()), kmd2=T("2. KOMANDO", w.minimi(), w.mpt76(True)),
    suvari_aa=M(E_sabres, w.stinger()), suvari=M(E_sabres, w.cg()), army_snip=M(E_scope, w.l115()), sappers5=A(w.law(), w.mpt76(True)), rpgteam=A(w.rpg7(), w.mpt76()), mech_eryx=A(w.eryx(), w.mg3()), piyade=A(w.mg3(), w.mpt76()), stinger=A(w.stinger()), agir=A(w.karaok(), w.m2()),
    okk_snip=T(OK, w.m82(), s=20), jtac=M(E_scope, w.mg4(), text="JTAC"), fist=T(BB, w.minimi(), w.m14(), s=22), okk_kmd=T(OK, w.hk416(), s=20), okk_manga_dmr=T(OK, w.knt76(), w.mpt55(), s=20), okk_manga=T(OK, w.uts15(), w.mpt55(True), s=20), eng_cg=M(E_tower, w.cg()), agl=A(w.mk19()), bordo_aa=T(BB, w.stinger(), s=22),
    sat_at=M(E_trident, w.law(), w.m4(), text="SAT"), sat=M(E_trident, w.m4(True), text="SAT"), sas_snip=M(E_anchor, w.m82(), text="SAS"), sas_at=M(E_anchor, w.rpg7(), text="SAS"), sas=M(E_anchor, w.mpt55(True), text="SAS"),
    amf_rpg=M(E_anchor, w.rpg7(), w.mpt76()), amf=M(E_anchor, w.mg3(), w.mpt76()), amf_omtas=M(E_anchor, w.omtas()), amf_wpn=M(E_anchor, w.m2()), amf_at=M(E_anchor, w.cg()),
    kesif=M(E_eye, w.svd()), moto_mgl=M(E_wheel, w.mgl()), moto=M(E_wheel, w.mag()), sappers=M(E_tower, w.rpg7(), w.mpt76()), poh=M(E_shield, w.uts15(), w.m4(True), text="PÖH"), moto_mk19=M(E_wheel, w.mk19()), yedek=T("YEDEK", w.g3()), moto_cqc=M(E_wheel, w.uts15(), w.cg()), moto_rat=M(E_wheel, w.omtas()), moto_wpn=M(E_wheel, w.stinger()), milan=A(w.milan()))
