#!/usr/bin/env python3
"""Fotografli yil boyu seri (H1-PX01..10) tasarim uretici - AmberNookGifts.
Kullanim:
  python3 uret.py                 -> tum ornekler: cikti/pxNN-koyu.png (acik kumas icin koyu murekkep),
                                     cikti/pxNN-acik.png (koyu kumas icin acik murekkep), -baski-ornek.png
  python3 uret.py px02 --yuz a.png --yuz b.png --metin "MAMA" --alt "LIAM|EMMA" --renk koyu --cikti siparis.png
Yuz dosyasi: arka plani silinmis (seffaf) PNG kafa kesimi. --alt alanlari '|' ile ayrilir.
Tum susler vektor olarak (supersampling ile) cizilir; yazilarda efekt/hale yok."""
import os, math, argparse
from PIL import Image, ImageDraw, ImageFont, ImageChops

K = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(K, 'fonts'); FD0 = os.path.join(K, '..', 'fonts')
PARCA = os.path.join(K, '..', 'foto-seri', 'parca')
W, H = 4500, 5400
SS = 3  # vektor sekiller icin supersampling


def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def font(ad, boy, var=None):
    p = os.path.join(FD, ad)
    if not os.path.exists(p): p = os.path.join(FD0, ad)
    f = ImageFont.truetype(p, boy)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f


def kirp(im):
    b = im.getbbox(); return im.crop(b) if b else im


def T(t, fn, gen, renk, ara=0, maxboy=None, var=None):
    """Metni gen genisligine sigdirir (harf araligi ara = boyun %'si)."""
    d = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    def olc(b):
        ft = font(fn, b, var); return sum(d.textlength(c, font=ft) for c in t) + ara * b / 100 * (len(t) - 1)
    boy = int(400 * gen / olc(400))
    if maxboy: boy = min(boy, maxboy)
    ft = font(fn, boy, var); a = ara * boy / 100
    w = int(olc(boy)) + boy; im = Image.new('RGBA', (w, int(boy * 2.2)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = boy // 2
    for c in t:
        dd.text((x, boy * 0.4), c, font=ft, fill=renk); x += dd.textlength(c, font=ft) + a
    return kirp(im)


def yay(t, fn, boy, r, renk, ara=0, var=None, alt=False, aci_ofs=0):
    """Metni r yaricapli bir yay uzerine dizer (ust yay; alt=True ise alt yay)."""
    ft = font(fn, boy, var); d = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    gw = [d.textlength(c, font=ft) + ara * boy / 100 for c in t]
    top = sum(gw) - ara * boy / 100
    N = int(2 * (r + boy * 1.6)); C = Image.new('RGBA', (N, N), (0, 0, 0, 0)); cx = cy = N / 2
    aci = -top / r / 2
    for c, g in zip(t, gw):
        cw = d.textlength(c, font=ft)
        m = aci + cw / 2 / r
        g_im = Image.new('RGBA', (int(cw + boy), int(boy * 2)), (0, 0, 0, 0))
        ImageDraw.Draw(g_im).text((boy / 2, boy * 0.25), c, font=ft, fill=renk)
        if not alt:
            rot = g_im.rotate(-math.degrees(m), resample=Image.BICUBIC, expand=True)
            px = cx + (r + boy * 0.45) * math.sin(m); py = cy - (r + boy * 0.45) * math.cos(m)
        else:
            rot = g_im.rotate(math.degrees(m), resample=Image.BICUBIC, expand=True)
            px = cx + (r + boy * 0.55) * math.sin(m); py = cy + (r + boy * 0.55) * math.cos(m)
        C.alpha_composite(rot, (int(px - rot.width / 2), int(py - rot.height / 2)))
        aci += g / r
    return C


def sekil(w, h, ciz):
    """ciz(draw, s) ile s olcekli maske cizip yumusak kenarli L maske dondurur."""
    m = Image.new('L', (int(w * SS), int(h * SS)), 0); ciz(ImageDraw.Draw(m), SS)
    return m.resize((int(w), int(h)), Image.LANCZOS)


def boya(m, renk):
    r = Image.new('RGBA', m.size, renk + (0,)); r.putalpha(m); return r


def kalp(boy, renk):
    def c(d, s):
        n = boy * s
        d.ellipse((0, 0, n * 0.54, n * 0.54), fill=255); d.ellipse((n * 0.46, 0, n, n * 0.54), fill=255)
        d.polygon([(n * 0.03, n * 0.36), (n * 0.5, n * 0.96), (n * 0.97, n * 0.36), (n * 0.5, n * 0.18)], fill=255)
    return boya(sekil(boy, boy, c), renk)


def yildiz(boy, renk, kol=5, ic=0.45, aci=0):
    def c(d, s):
        n = boy * s; R = n / 2; pts = []
        for i in range(kol * 2):
            rr = R if i % 2 == 0 else R * ic; a = math.pi * i / kol - math.pi / 2 + aci
            pts.append((R + rr * math.cos(a), R + rr * math.sin(a)))
        d.polygon(pts, fill=255)
    return boya(sekil(boy, boy, c), renk)


def parilti(boy, renk):
    return yildiz(boy, renk, kol=4, ic=0.22)


def daire(boy, renk):
    return boya(sekil(boy, boy, lambda d, s: d.ellipse((0, 0, boy * s - 1, boy * s - 1), fill=255)), renk)


def cizgi(gen, kal, renk):
    return boya(sekil(gen, kal, lambda d, s: d.rounded_rectangle((0, 0, gen * s - 1, kal * s - 1), radius=kal * s / 2, fill=255)), renk)


def tac(boy, renk, tas):
    h = int(boy * 0.72)
    def c(d, s):
        n = boy * s; hh = h * s
        d.polygon([(n * .04, hh * .30), (n * .27, hh * .62), (n * .5, hh * .12), (n * .73, hh * .62), (n * .96, hh * .30),
                   (n * .88, hh * .86), (n * .12, hh * .86)], fill=255)
        d.rounded_rectangle((n * .11, hh * .80, n * .89, hh * .99), radius=hh * .05, fill=255)
        for x, y in ((.04, .30), (.5, .12), (.96, .30)):
            r = n * .055; d.ellipse((n * x - r, hh * y - r, n * x + r, hh * y + r), fill=255)
    im = boya(sekil(boy, h, c), renk)
    for x in (.3, .5, .7):
        g = daire(int(boy * .08), tas); im.alpha_composite(g, (int(boy * x - g.width / 2), int(h * .865 - g.height / 2)))
    return im


def pati(boy, renk):
    def c(d, s):
        n = boy * s
        d.ellipse((n * .22, n * .42, n * .78, n * .95), fill=255)
        for x, y in ((.02, .30), (.24, .06), (.52, .06), (.74, .30)):
            d.ellipse((n * x, n * y, n * x + n * .24, n * y + n * .30), fill=255)
    return boya(sekil(boy, boy, c), renk)


def yuzuk(boy, renk, tas):
    def c(d, s):
        n = boy * s; d.ellipse((n * .1, n * .38, n * .9, n * 1.0 - 1), outline=255, width=int(n * .085))
    im = boya(sekil(boy, boy, c), renk)
    def e(d, s):
        n = boy * s
        d.polygon([(n * .32, n * .16), (n * .42, n * .04), (n * .58, n * .04), (n * .68, n * .16), (n * .5, n * .40)], fill=255)
    im.alpha_composite(boya(sekil(boy, boy, e), tas))
    return im


def nabiz(gen, h, kal, renk):
    def c(d, s):
        y = h * s / 2; G = gen * s
        p = [(0, y), (G * .30, y), (G * .36, y - h * s * .18), (G * .42, y), (G * .46, y), (G * .51, y - h * s * .48),
             (G * .56, y + h * s * .45), (G * .61, y), (G * .66, y), (G * .70, y - h * s * .12), (G * .74, y), (G, y)]
        d.line(p, fill=255, width=int(kal * s), joint='curve')
        r = kal * s / 2
        for x, yy in (p[0], p[-1]): d.ellipse((x - r, yy - r, x + r, yy + r), fill=255)
    return boya(sekil(gen, h, c), renk)


def kalem(gen, govde, uc, silgi, metal):
    h = int(gen * .12); im = Image.new('RGBA', (gen, h), (0, 0, 0, 0))
    im.alpha_composite(boya(sekil(gen, h, lambda d, s: d.rectangle((gen * s * .12, 0, gen * s * .82, h * s), fill=255)), govde))
    im.alpha_composite(boya(sekil(gen, h, lambda d, s: d.rounded_rectangle((0, 0, gen * s * .09, h * s), radius=h * s * .3, fill=255)), silgi))
    im.alpha_composite(boya(sekil(gen, h, lambda d, s: d.rectangle((gen * s * .085, 0, gen * s * .125, h * s), fill=255)), metal))
    im.alpha_composite(boya(sekil(gen, h, lambda d, s: d.polygon([(gen * s * .82, 0), (gen * s, h * s / 2), (gen * s * .82, h * s)], fill=255)), uc))
    im.alpha_composite(boya(sekil(gen, h, lambda d, s: d.polygon([(gen * s * .955, h * s * .375), (gen * s, h * s / 2), (gen * s * .955, h * s * .625)], fill=255)), govde if False else metal))
    return im


def elma(boy, renk, yaprak):
    def c(d, s):
        n = boy * s
        d.ellipse((n * .02, n * .22, n * .56, n * .98), fill=255); d.ellipse((n * .44, n * .22, n * .98, n * .98), fill=255)
    im = boya(sekil(boy, boy, c), renk)
    im.alpha_composite(boya(sekil(boy, boy, lambda d, s: d.ellipse((boy * s * .50, 0, boy * s * .82, boy * s * .2), fill=255)), yaprak))
    return im


def gunes(boy, renkler, bosluk=0.045):
    """Retro gunes batimi: ust yarisi dolu, alt yarisi seritli daire."""
    m = sekil(boy, boy, lambda d, s: d.ellipse((0, 0, boy * s - 1, boy * s - 1), fill=255))
    im = Image.new('RGBA', (boy, boy), (0, 0, 0, 0)); n = len(renkler)
    y0 = boy * 0.0
    bant = boy / n
    for i, r in enumerate(renkler):
        ya = int(y0 + i * bant); yb = int(y0 + (i + 1) * bant)
        if i > n * 0.45:
            ya += int(boy * bosluk * (i - n * .45) / 1.2)
        katman = Image.new('RGBA', (boy, boy), r + (0,)); mm = Image.new('L', (boy, boy), 0)
        ImageDraw.Draw(mm).rectangle((0, ya, boy, yb), fill=255)
        katman.putalpha(ImageChops.multiply(m, mm)); im.alpha_composite(katman)
    return im


def yuz(yol, gen):
    p = yol if os.path.exists(str(yol)) else os.path.join(PARCA, yol + '.png')
    im = Image.open(p).convert('RGBA'); im = kirp(im)
    return im.resize((gen, int(im.height * gen / im.width)), Image.LANCZOS)


def etiket(boy, zemin, yazi, aci=-7):
    ft = font('Montserrat.ttf', boy, 'Black'); t = 'YOUR PHOTO HERE'
    w = int(ImageDraw.Draw(Image.new('RGBA', (9, 9))).textlength(t, font=ft))
    p = Image.new('RGBA', (w + boy * 2, int(boy * 2.0)), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
    pd.rounded_rectangle((0, 0, p.width - 1, p.height - 1), radius=p.height // 2, fill=zemin + (255,))
    pd.text((boy, boy * 0.42), t, font=ft, fill=yazi)
    return p.rotate(aci, resample=Image.BICUBIC, expand=True)


def rozet(yz, cap, dolgu, cerceve=None, kal=0, oran=0.80, alt_bosluk=0.05):
    """Daire icinde fotograf; basin ust kismi daireden disari tasar (pop-out)."""
    f = yuz(yz, int(cap * oran))
    ust = max(0, f.height - int(cap * (1 - alt_bosluk)))
    C = Image.new('RGBA', (cap, cap + ust), (0, 0, 0, 0))
    fx = (cap - f.width) // 2; fy = cap + ust - f.height - int(cap * alt_bosluk)
    fl = Image.new('RGBA', C.size, (0, 0, 0, 0)); fl.alpha_composite(f, (fx, fy))
    dm = Image.new('L', C.size, 0); dm.paste(sekil(cap, cap, lambda d, s: d.ellipse((0, 0, cap * s - 1, cap * s - 1), fill=255)), (0, ust))
    ImageDraw.Draw(dm).rectangle((0, 0, cap, ust + cap // 2), fill=255)
    fl.putalpha(ImageChops.multiply(fl.getchannel('A'), dm))
    R = Image.new('RGBA', C.size, (0, 0, 0, 0)); R.alpha_composite(daire(cap, dolgu), (0, ust))
    if cerceve and kal:
        hal = sekil(cap, cap, lambda d, s: d.ellipse((0, 0, cap * s - 1, cap * s - 1), outline=255, width=int(kal * s)))
        alt = Image.new('L', (cap, cap), 0); ImageDraw.Draw(alt).rectangle((0, cap * 0.45, cap, cap), fill=255)
        R.alpha_composite(boya(hal, cerceve), (0, ust)); R.alpha_composite(fl)
        R.alpha_composite(boya(ImageChops.multiply(hal, alt), cerceve), (0, ust))
    else:
        R.alpha_composite(fl)
    return kirp(R)


def yan(grp, ara, hiza='alt'):
    h = max(g.height for g in grp); w = sum(g.width for g in grp) + ara * (len(grp) - 1)
    R = Image.new('RGBA', (w, h), (0, 0, 0, 0)); x = 0
    for g in grp:
        y = h - g.height if hiza == 'alt' else (h - g.height) // 2
        R.alpha_composite(g, (x, y)); x += g.width + ara
    return R


def yigin(parcalar, maxw=W, maxh=H):
    w = max(p.width for p, _ in parcalar); h = sum(p.height + b for p, b in parcalar)
    R = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for p, b in parcalar:
        y += b; R.alpha_composite(p, ((w - p.width) // 2, y)); y += p.height
    R = kirp(R)
    s = min(maxw / R.width, maxh / R.height, 1)
    if s < 1: R = R.resize((int(R.width * s), int(R.height * s)), Image.LANCZOS)
    return R


def serp(im, parcalar):
    """[(sus, x_orani, y_orani)] ile tasarimin uzerine sus serpistirir."""
    for p, x, y in parcalar: im.alpha_composite(p, (int(im.width * x - p.width / 2), int(im.height * y - p.height / 2)))
    return im


def tuval(im):
    C = Image.new('RGBA', (W, H), (0, 0, 0, 0)); C.alpha_composite(im, ((W - im.width) // 2, 0)); return C


# ---------------------------------------------------------------- tasarimlar
PAL = {
 'px01': dict(koyu=dict(y='#4a2a1a', a='#c8562b'), acik=dict(y='#f6ead4', a='#f0a63a'), gunes=['#f3b33d', '#ee9a35', '#e2772e', '#c8562b', '#9c3d25']),
 'px02': dict(koyu=dict(y='#8c3a4b', a='#d4848f'), acik=dict(y='#fbe9e7', a='#f2b2b8')),
 'px03': dict(koyu=dict(y='#4b2a7b', a='#e0a526', b='#d35d8f'), acik=dict(y='#ffffff', a='#f4c247', b='#f59ac0')),
 'px04': dict(koyu=dict(y='#1f3a5f', a='#d9a441', d='#2f5a8a'), acik=dict(y='#f6efe0', a='#f0c060', d='#2f5a8a')),
 'px05': dict(koyu=dict(y='#16595c', a='#e2605b', d='#8fd0c8'), acik=dict(y='#f2fbfa', a='#ff8a80', d='#5fb8ae')),
 'px06': dict(koyu=dict(y='#2d4a3e', a='#c98a10', d='#2d4a3e', r='#c9463d'), acik=dict(y='#f7f1e3', a='#f2c14e', d='#3f6b58', r='#e0574c')),
 'px07': dict(koyu=dict(y='#7a3b22', a='#d0743c', d='#e9b77d'), acik=dict(y='#fbefe2', a='#f0a061', d='#d0743c')),
 'px08': dict(koyu=dict(y='#b3172e', a='#f08fa0'), acik=dict(y='#fff1f3', a='#ff6b81')),
 'px09': dict(koyu=dict(y='#2b2b2b', a='#c98d98', d='#f3d3d8'), acik=dict(y='#ffffff', a='#f3bfc8', d='#c98d98')),
 'px10': dict(koyu=dict(y='#24452f', a='#d1a33b', d='#cfe0c8'), acik=dict(y='#f5f0e1', a='#e9c060', d='#6f9a72')),
}
ORNEK_YUZ = {'px01': ['yuz-adam'], 'px02': ['yuz-kiz', 'yuz-bebek'], 'px03': ['yuz-kadin'], 'px04': ['yuz-dede'],
             'px05': ['yuz-kadin'], 'px06': ['yuz-kadin'], 'px07': ['yuz-kopek'], 'px08': ['yuz-adam'],
             'px09': ['yuz-kadin'], 'px10': ['yuz-dede', 'yuz-kadin', 'yuz-adam', 'yuz-kiz', 'yuz-bebek']}
ORNEK_METIN = {
 'px01': ('DAD', 'LIAM · EMMA · NOAH'), 'px02': ('MAMA', 'LILY|LEO'), 'px03': ('SOPHIA', '30'), 'px04': ('ROBERT', '1989 - 2027'),
 'px05': ('NURSE', 'JESSICA, RN'), 'px06': ('TEACHER', 'MRS. CARTER · 2ND GRADE'), 'px07': ('DOG MOM', 'Max & Bella'),
 'px08': ("HE'S MINE", ''), 'px09': ('NASHVILLE', 'JUNE 2027'), 'px10': ('THE JOHNSONS', 'FAMILY REUNION 2027'),
}


def tasarim(kod, v, yuzler=None, metin=None, alt=None, ilan=False):
    P = {k: hx(c) for k, c in PAL[kod][v].items()}; Y, A = P['y'], P['a']
    yz = yuzler or ORNEK_YUZ[kod]
    m0, a0 = ORNEK_METIN[kod]; m = (metin or m0); al = (alt if alt is not None else a0)
    et = lambda boy: etiket(boy, A if v == 'koyu' else Y, (255, 255, 255) if v == 'koyu' else hx('#333333'))
    E = None
    def tg(im, x, y, boy=90):
        if not ilan: return im
        e = et(boy); R = Image.new('RGBA', (im.width + e.width, im.height + e.height), (0, 0, 0, 0)); ox, oy = e.width // 2, e.height // 2
        R.alpha_composite(im, (ox, oy)); R.alpha_composite(e, (int(ox + im.width * x - e.width / 2), int(oy + im.height * y - e.height / 2))); return kirp(R)
    if kod == 'px01':
        g = gunes(2500, [hx(c) for c in PAL[kod]['gunes']])
        f = yuz(yz[0], 1500)
        C = Image.new('RGBA', (2500, 2500 + 700), (0, 0, 0, 0)); C.alpha_composite(g, (0, 700))
        fx = (2500 - f.width) // 2; fy = 700 + 2500 - f.height - 230
        C.alpha_composite(f, (fx, fy)); C = tg(kirp(C), .70, .90, 100)
        ust = T('BEST', 'Shrikhand-Regular.ttf', 2200, Y)
        p = [(ust, 0), (C, 120), (T(m + ' EVER' if len(m) <= 6 else m, 'BowlbyOneSC-Regular.ttf', 3900, Y, ara=2, maxboy=900), 150),
             (yan([cizgi(380, 34, A), T(al, 'Montserrat.ttf', 2300, Y, ara=12, var='ExtraBold', maxboy=230), cizgi(380, 34, A)], 80, 'orta'), 170)]
        im = yigin(p)
    elif kod == 'px02':
        kafalar = []
        adlar = (al.split('|') if al else [])
        for i, y in enumerate(yz[:4]):
            k = yuz(y, int(min(1700, 3700 / max(1, len(yz[:4])) - 150)))
            ad = adlar[i] if i < len(adlar) else ''
            kafalar.append(yigin([(k, 0), (T(ad, 'Caveat.ttf', min(900, k.width * 0.8), A, var='Bold', maxboy=330), 40)] if ad else [(k, 0)]))
        kafalar[-1] = tg(kafalar[-1], .74, .80, 80)
        sira = yan(kafalar, 180)
        kl = kalp(260, A)
        ust = T('blessed to be called', 'DancingScript.ttf', 2600, A, var='Bold')
        buyuk = T(m, 'AbrilFatface-Regular.ttf', 3900, Y, ara=4, maxboy=1500)
        p = [(ust, 0), (buyuk, 90), (yan([cizgi(900, 30, A), kl, cizgi(900, 30, A)], 70, 'orta'), 140), (sira, 200)]
        im = yigin(p)
    elif kod == 'px03':
        f = yuz(yz[0], 1600); t = tac(860, A, P['b'])
        C = Image.new('RGBA', (f.width + 400, f.height + t.height), (0, 0, 0, 0))
        C.alpha_composite(f, (200, t.height - int(f.height * 0.10))); C.alpha_composite(t, ((C.width - t.width) // 2, 0)); C = tg(kirp(C), .68, .88, 90)
        p = [(T("IT'S MY", 'LuckiestGuy-Regular.ttf', 2300, A, ara=3), 0), (C, 130),
             (T('BIRTHDAY', 'LuckiestGuy-Regular.ttf', 4000, Y, ara=3), 130),
             (yan([parilti(200, A), T((m + ' · ' + al) if al else m, 'Montserrat.ttf', 2400, P['b'], ara=10, var='Black', maxboy=300), parilti(200, A)], 90, 'orta'), 160)]
        im = yigin(p)
        im = serp(Image.new('RGBA', (im.width + 900, im.height), (0, 0, 0, 0)), [])
        im.alpha_composite(yigin(p), (450, 0))
        konf = [(parilti(230, A), .12, .30), (daire(90, P['b']), .20, .18), (yildiz(160, P['b']), .87, .22), (parilti(170, A), .80, .40),
                (daire(70, A), .10, .48), (yildiz(140, A), .9, .55), (daire(80, P['b']), .14, .62), (parilti(150, P['b']), .86, .08)]
        serp(im, konf); im = kirp(im)
    elif kod == 'px04':
        rz = rozet(yz[0], 2300, P['d'], A, 70, oran=0.78)
        y1 = yay('THE LEGEND HAS', 'Montserrat.ttf', 230, 1330, Y, ara=14, var='Black')
        C = Image.new('RGBA', (max(rz.width, y1.width), rz.height + 300), (0, 0, 0, 0))
        C.alpha_composite(y1, ((C.width - y1.width) // 2, 0))
        C.alpha_composite(rz, ((C.width - rz.width) // 2, C.height - rz.height))
        C = kirp(C)
        C = tg(C, .70, .93, 85)
        p = [(C, 0), (T('RETIRED', 'AbrilFatface-Regular.ttf', 3900, Y, ara=6), 140),
             (T('not my problem anymore', 'DancingScript.ttf', 2700, A, var='Bold'), 60),
             (yan([yildiz(170, A), T(m + ' · ' + al if al else m, 'Montserrat.ttf', 2500, Y, ara=12, var='ExtraBold', maxboy=230), yildiz(170, A)], 90, 'orta'), 160)]
        im = yigin(p)
    elif kod == 'px05':
        rz = rozet(yz[0], 2100, P['d'], Y, 60, oran=0.80)
        p = [(T("WORLD'S BEST", 'Montserrat.ttf', 2400, A, ara=16, var='Black'), 0), (tg(rz, .72, .90, 85), 150),
             (T(m, 'ArchivoBlack-Regular.ttf', 3900, Y, ara=4, maxboy=1300), 150), (nabiz(4100, 520, 60, A), 40),
             (T(al, 'Montserrat.ttf', 2200, Y, ara=12, var='ExtraBold', maxboy=240), 60)]
        im = yigin(p)
    elif kod == 'px06':
        f = yuz(yz[0], 1500)
        bw, bh = 2700, 1900
        C = Image.new('RGBA', (bw, bh + 600), (0, 0, 0, 0))
        tah = boya(sekil(bw, bh, lambda d, s: d.rounded_rectangle((0, 0, bw * s - 1, bh * s - 1), radius=140 * s, fill=255)), P['d'] if v == 'koyu' else P['d'])
        cer = boya(sekil(bw, bh, lambda d, s: d.rounded_rectangle((0, 0, bw * s - 1, bh * s - 1), radius=140 * s, outline=255, width=int(70 * s))), A)
        C.alpha_composite(tah, (0, 600)); C.alpha_composite(cer, (0, 600))
        fl = Image.new('RGBA', C.size, (0, 0, 0, 0)); fl.alpha_composite(f, ((bw - f.width) // 2, 600 + bh - f.height - 70))
        mk = Image.new('L', C.size, 255); ImageDraw.Draw(mk).rectangle((0, 600 + bh - 70, bw, C.height), fill=0)
        fl.putalpha(ImageChops.multiply(fl.getchannel('A'), mk)); C.alpha_composite(fl)
        C.alpha_composite(elma(330, P['r'], hx('#5a8f3c')), (bw - 520, 600 + bh - 420))
        C = tg(kirp(C), .70, .88, 85)
        kl = kalem(3200, A, hx('#f3d9b1'), hx('#e88a8a'), hx('#9aa3a8'))
        p = [(T('BEST', 'Caveat.ttf', 1300, A, var='Bold'), 0), (C, 60), (kl, 110),
             (T(m, 'ArchivoBlack-Regular.ttf', 3900, Y, ara=4, maxboy=1100), 120), (T('EVER', 'Caveat.ttf', 1200, A, var='Bold'), 20),
             (T(al, 'Montserrat.ttf', 2600, Y, ara=10, var='ExtraBold', maxboy=230), 110)]
        im = yigin(p)
    elif kod == 'px07':
        rz = rozet(yz[0], 2300, P['d'], None, 0, oran=0.86, alt_bosluk=0.10)
        C = Image.new('RGBA', (rz.width + 900, rz.height), (0, 0, 0, 0)); C.alpha_composite(rz, (450, 0))
        serp(C, [(pati(300, A), .06, .55), (pati(220, A), .12, .80), (pati(260, A), .94, .45), (pati(200, A), .88, .72)])
        p = [(tg(C, .66, .90, 85), 0), (T(m, 'Shrikhand-Regular.ttf', 3900, Y, maxboy=1200), 150),
             (T(al, 'DancingScript.ttf', 2600, A, var='Bold', maxboy=520), 100)]
        im = yigin(p)
    elif kod == 'px08':
        hb = 2700; f = yuz(yz[0], 1350)
        C = Image.new('RGBA', (hb, hb + 500), (0, 0, 0, 0)); C.alpha_composite(kalp(hb, A), (0, 500))
        fl = Image.new('RGBA', C.size, (0, 0, 0, 0)); fl.alpha_composite(f, ((hb - f.width) // 2, 500 + int(hb * 0.80) - f.height))
        C.alpha_composite(fl)
        serp(C, [(kalp(300, Y), .08, .22), (kalp(200, Y), .94, .30), (kalp(160, A), .02, .45), (kalp(240, A), .97, .12)])
        C = tg(kirp(C), .80, .40, 85)
        p = [(T('Hands off,', 'Lobster-Regular.ttf', 2600, A), 0), (C, 100), (T(m, 'ArchivoBlack-Regular.ttf', 3900, Y, ara=3, maxboy=1100), 150)]
        if al: p.append((T(al, 'Montserrat.ttf', 2200, Y, ara=12, var='ExtraBold', maxboy=230), 120))
        im = yigin(p)
    elif kod == 'px09':
        rz = rozet(yz[0], 2100, P['d'], A, 55, oran=0.80)
        yk = yuzuk(700, A, hx('#e9f4fb') if v == 'koyu' else hx('#ffffff'))
        C = Image.new('RGBA', (rz.width + 800, rz.height), (0, 0, 0, 0)); C.alpha_composite(rz, (400, 0))
        serp(C, [(yk, .90, .80), (parilti(220, A), .10, .30), (parilti(150, A), .16, .46), (parilti(180, A), .92, .30)])
        C = tg(kirp(C), .62, .90, 85)
        p = [(T('Bride Squad', 'Allura-Regular.ttf', 3400, A), 0), (C, 80),
             (T('BACHELORETTE', 'Montserrat.ttf', 4000, Y, ara=10, var='Black'), 160),
             (yan([cizgi(420, 26, A), T(m + ' · ' + al if al else m, 'Montserrat.ttf', 2500, Y, ara=14, var='SemiBold', maxboy=230), cizgi(420, 26, A)], 80, 'orta'), 150)]
        im = yigin(p)
    elif kod == 'px10':
        fw, fh = 3300, 2100
        foto = Image.new('RGBA', (fw, fh), P['d'] + (255,))
        ks = yz[:5]; n = len(ks)
        arka = ks[:(n + 1) // 2]; on = ks[(n + 1) // 2:]
        g = int(fw * 0.85 / max(len(arka), 1) * 0.9)
        for sira, yb, gg in ((arka, fh * 0.62, g), (on, fh * 1.04, int(g * 1.05))):
            if not sira: continue
            ks2 = [yuz(k, min(gg, 900)) for k in sira]; tw = sum(k.width for k in ks2) + 60 * (len(ks2) - 1)
            x = (fw - tw) // 2
            for k in ks2: foto.alpha_composite(k, (x, int(yb - k.height))); x += k.width + 60
        mk = sekil(fw, fh, lambda d, s: d.rounded_rectangle((0, 0, fw * s - 1, fh * s - 1), radius=120 * s, fill=255))
        foto.putalpha(ImageChops.multiply(foto.getchannel('A'), mk))
        cer = boya(sekil(fw, fh, lambda d, s: d.rounded_rectangle((0, 0, fw * s - 1, fh * s - 1), radius=120 * s, outline=255, width=int(60 * s))), A)
        foto.alpha_composite(cer); foto = tg(foto, .72, .88, 80)
        al2 = 'EST. 1965'
        ust = yay(m, 'AbrilFatface-Regular.ttf', 430, 2600, Y, ara=4)
        ust = kirp(ust)
        p = [(ust, 0), (yan([cizgi(300, 26, A), T(al2, 'Montserrat.ttf', 1500, A, ara=24, var='Black', maxboy=200), cizgi(300, 26, A)], 70, 'orta'), 40), (foto, 140),
             (T(al, 'BowlbyOneSC-Regular.ttf', 3900, Y, ara=2, maxboy=520), 160),
             (yan([yildiz(160, A), T('MAKING MEMORIES TOGETHER', 'Montserrat.ttf', 2600, A, ara=12, var='Bold'), yildiz(160, A)], 80, 'orta'), 110)]
        im = yigin(p)
    if E:
        e, x, y = E; im.alpha_composite(e, (int(im.width * x - e.width / 2), int(im.height * y - e.height / 2)))
    return tuval(im)


KODLAR = ['px%02d' % i for i in range(1, 11)]
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('kod', nargs='?'); ap.add_argument('--yuz', action='append')
    ap.add_argument('--metin'); ap.add_argument('--alt'); ap.add_argument('--renk', default='koyu'); ap.add_argument('--cikti')
    a = ap.parse_args(); os.makedirs(f'{K}/cikti', exist_ok=True)
    if a.yuz:
        tasarim(a.kod, a.renk, a.yuz, a.metin, a.alt).save(a.cikti or f'{K}/cikti/siparis.png', dpi=(300, 300))
    else:
        for k in ([a.kod] if a.kod else KODLAR):
            tasarim(k, 'koyu').save(f'{K}/cikti/{k}-baski-ornek.png', dpi=(300, 300))
            for v in ('koyu', 'acik'):
                tasarim(k, v, ilan=True).save(f'{K}/cikti/{k}-{v}.png')
                # mockup kontrast olcumu icin fotografsiz surum
                bos = f'{K}/cikti/_bos.png'; Image.new('RGBA', (100, 120), (0, 0, 0, 0)).save(bos)
                o = tasarim(k, v, [bos] * 5)
                # yalnizca ana yazi rengindeki pikseller (buyuk dolgu sekilleri olcumu yaniltmasin)
                import numpy as np
                a = np.array(o); y = np.array(hx(PAL[k][v]['y']))
                a[..., 3] = np.where(np.abs(a[..., :3].astype(int) - y).sum(-1) < 60, a[..., 3], 0)
                Image.fromarray(a).save(f'{K}/cikti/{k}-{v}.olcum.png')
            print(k)
