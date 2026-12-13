#!/usr/bin/env python3
"""Isletme serisi 1: "Your Company Name / Your Slogan / Your Logo" temali, her biri farkli font ve duzen.
  ct01..ct10 tisort (4500x5400, -koyu acik kumas / -acik koyu kumas), tc12..tc16 canta (3300x1050 serit),
  ap08..ap10 onluk (2400 genis, -koyu / -acik).
  python3 uret.py                 -> cikti/ altina hepsi (yer tutuculu)
  python3 uret.py ct03 --a "OAK STREET CAFE" --b "FRESH DAILY" --c "EST. 2015" --renk acik --cikti x.png
a = sirket adi, b = slogan, c = yil / ek satir. Logo alani (YOUR LOGO) sipariste musterinin logosuyla degistirilir."""
import os, sys, argparse
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
import uret as u
from PIL import Image
T, yay, yan, yigin, hx = u.T, u.yay, u.yan, u.yigin, u.hx
M, O = 'Montserrat.ttf', 'Oswald.ttf'

PAL = {
 'ct01': dict(koyu=('#1d2b3a', '#a8752a'), acik=('#f4ecdc', '#e0b262')),
 'ct02': dict(koyu=('#7a1f2b', '#2b2b2b'), acik=('#fff4ec', '#f3b05a')),
 'ct03': dict(koyu=('#4a2c17', '#b5532a'), acik=('#f3e3c3', '#e8a04a')),
 'ct04': dict(koyu=('#22301f', '#b8791f'), acik=('#eef0e6', '#f2b233')),
 'ct05': dict(koyu=('#1f4e5f', '#e07a3f'), acik=('#fdf1dc', '#f6a04d')),
 'ct06': dict(koyu=('#1b1b1f', '#c23b3b'), acik=('#ffffff', '#ff6f61')),
 'ct07': dict(koyu=('#3d2b3d', '#b8848f'), acik=('#fbeff1', '#e9b7c0')),
 'ct08': dict(koyu=('#234a7a', '#e58a2f'), acik=('#eef6ff', '#ffc857')),
 'ct09': dict(koyu=('#111418', '#d1452f'), acik=('#f7f7f2', '#ff7d5c')),
 'ct10': dict(koyu=('#20402f', '#b98a2c'), acik=('#f2ecd8', '#e5bd5f')),
}
ORNEK = {k: ('YOUR COMPANY NAME', 'YOUR SLOGAN HERE', 'EST. YEAR') for k in
         ['ct%02d' % i for i in range(1, 11)] + ['tc%02d' % i for i in range(12, 17)] + ['ap08', 'ap09', 'ap10']}
MUR = dict(koyu=(hx('#2a2a2e'), hx('#b4552d')), acik=(hx('#f5efe0'), hx('#f0b35a')))
CANTA = (hx('#28242a'), hx('#963c46'))


def iki(a):
    """Sirket adini iki satira boler (son kelime ayri)."""
    ks = a.split(' ')
    return (a, '') if len(ks) == 1 else (' '.join(ks[:-1]), ks[-1])


def bas(t): return ' '.join(w[:1].upper() + w[1:].lower() for w in t.split(' '))


def halka(cap, kal, renk):
    return u.boya(u.sekil(cap, cap, lambda d, s: d.ellipse((kal*s/2, kal*s/2, (cap-kal/2)*s, (cap-kal/2)*s), outline=255, width=int(kal*s))), renk)


def logo(cap, cerceve, yazi, kal=None, fn=M, var='Black'):
    """Icinde YOUR LOGO yazan daire: musterinin logosunun gelecegi yer."""
    h = halka(cap, kal or max(8, cap // 34), cerceve)
    ic = yigin([(T('YOUR', fn, cap * .52, yazi, ara=10, var=var, maxboy=int(cap * .17)), 0),
                (T('LOGO', fn, cap * .52, yazi, ara=10, var=var, maxboy=int(cap * .17)), int(cap * .05))])
    h.alpha_composite(ic, ((cap - ic.width) // 2, (cap - ic.height) // 2)); return h


def cerceve(w, h, kal, renk, r=0):
    return u.boya(u.sekil(w, h, lambda d, s: d.rounded_rectangle((kal*s/2, kal*s/2, (w-kal/2)*s, (h-kal/2)*s), radius=r*s, outline=255, width=int(kal*s))), renk)


def muhur(a, b, c, Y, A, R=1500, boy=330, fn=O, var='Bold', ic=None):
    """Dairesel muhur: ad ustte yay, slogan altta yay, ortada logo ya da yil."""
    N = int(2 * (R + boy * 1.6)); C = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    C.alpha_composite(yay(a, fn, boy, R, Y, ara=6, var=var))
    alt = yay(b, fn, int(boy * .62), R + int(boy * .1), A, ara=10, var=var, alt=True)
    C.alpha_composite(alt, ((N - alt.width) // 2, (N - alt.height) // 2))
    for cap, kal in ((int(2 * R - boy * .35), max(10, boy // 14)),):
        h = halka(cap, kal, Y); C.alpha_composite(h, ((N - cap) // 2, (N - cap) // 2))
    for sx in (-1, 1):
        st = u.yildiz(int(boy * .5), A); C.alpha_composite(st, (int(N / 2 + sx * (R + boy * .5) - st.width / 2), int(N / 2 - st.height / 2)))
    ic = ic or logo(int(R * 1.15), A, Y)
    C.alpha_composite(ic, ((N - ic.width) // 2, (N - ic.height) // 2))
    return u.kirp(C)


def tisort(kod, v, a, b, c):
    Y, A = (hx(x) for x in PAL[kod][v]); a1, a2 = iki(a)
    if kod == 'ct01':    # klasik serif, cift cizgi
        p = [(T(c, M, 1500, A, ara=30, var='Bold', maxboy=190), 0), (u.cizgi(3800, 16, Y), 110), (u.cizgi(3800, 44, Y), 40),
             (T(a1, 'PlayfairDisplay.ttf', 3800, Y, ara=4, var='Black', maxboy=900), 170),
             (T(a2 or ' ', 'PlayfairDisplay.ttf', 3800, Y, ara=4, var='Black', maxboy=1300), 110),
             (u.cizgi(3800, 44, Y), 190), (u.cizgi(3800, 16, Y), 40), (T(b, M, 3300, A, ara=22, var='Bold', maxboy=230), 130)]
    elif kod == 'ct02':  # el yazisi + alt cizgi
        p = [(T(bas(a1), 'Lobster-Regular.ttf', 3900, Y, maxboy=1250), 0), (T(bas(a2) or ' ', 'Lobster-Regular.ttf', 3000, Y, maxboy=1500), 40),
             (yan([u.cizgi(2900, 46, A), u.daire(90, A)], 60, 'orta'), 120),
             (T(b, O, 3200, A, ara=20, var='Medium', maxboy=300), 150), (T(c, O, 1400, Y, ara=26, var='Regular', maxboy=200), 110)]
    elif kod == 'ct03':  # western
        p = [(u.kirp(yay(a1, 'Rye-Regular.ttf', 560, 2600, Y, ara=3)), 0),
             (yan([u.yildiz(200, A), u.cizgi(900, 26, A), u.yildiz(300, A), u.cizgi(900, 26, A), u.yildiz(200, A)], 90, 'orta'), 80),
             (T(a2 or ' ', 'Rye-Regular.ttf', 3900, Y, ara=2, maxboy=1300), 130),
             (yan([u.cizgi(700, 26, A), T(c, 'Rye-Regular.ttf', 1500, A, ara=6, maxboy=240), u.cizgi(700, 26, A)], 90, 'orta'), 150),
             (T(b, O, 3200, Y, ara=18, var='SemiBold', maxboy=260), 130)]
    elif kod == 'ct04':  # sablon / is kiyafeti
        p = [(u.cizgi(3900, 90, A), 0), (T(a1, 'BlackOpsOne-Regular.ttf', 3900, Y, ara=3, maxboy=950), 130),
             (T(a2 or ' ', 'BlackOpsOne-Regular.ttf', 3900, Y, ara=3, maxboy=1300), 90), (u.cizgi(3900, 90, A), 150),
             (T(b, O, 3900, Y, ara=22, var='Bold', maxboy=290), 120), (T(c, O, 1300, A, ara=30, var='Bold', maxboy=200), 100)]
    elif kod == 'ct05':  # retro gunes
        g = u.gunes(1500, [A] * 5)
        p = [(g, 0), (T(a1, 'Righteous-Regular.ttf', 3900, Y, ara=3, maxboy=820), 110),
             (T(a2 or ' ', 'Righteous-Regular.ttf', 3900, A, ara=3, maxboy=1250), 90),
             (yan([u.daire(70, Y), T(b, M, 3100, Y, ara=18, var='ExtraBold', maxboy=230), u.daire(70, Y)], 80, 'orta'), 160)]
    elif kod == 'ct06':  # logo + ad
        p = [(logo(1700, A, Y, kal=60), 0), (T(a1, 'ArchivoBlack-Regular.ttf', 3900, Y, ara=2, maxboy=620), 200), (T(a2 or ' ', 'ArchivoBlack-Regular.ttf', 3900, Y, ara=2, maxboy=1000), 90),
             (yan([u.cizgi(500, 30, A), T(b, M, 2500, Y, ara=18, var='Bold', maxboy=210), u.cizgi(500, 30, A)], 80, 'orta'), 130)]
    elif kod == 'ct07':  # zarif butik
        p = [(yan([u.parilti(160, A), u.parilti(260, A), u.parilti(160, A)], 70, 'orta'), 0),
             (T(bas(a1), 'DancingScript.ttf', 3900, Y, var='Bold', maxboy=1100), 60), (T(bas(a2) or ' ', 'DancingScript.ttf', 3200, Y, var='Bold', maxboy=1500), 20),
             (yan([u.cizgi(520, 18, A), T(b, 'DMSerifDisplay-Regular.ttf', 2700, A, ara=22, maxboy=230), u.cizgi(520, 18, A)], 80, 'orta'), 120),
             (T(c, M, 1200, Y, ara=34, var='Medium', maxboy=150), 110)]
    elif kod == 'ct08':  # yuvarlak, sicak
        p = [(T(bas(a1), 'Fredoka.ttf', 3900, Y, var='Bold', maxboy=1100), 0), (T(bas(a2) or ' ', 'Fredoka.ttf', 3600, A, var='Bold', maxboy=1500), 60),
             (yan([u.kalp(190, A), T(bas(b), 'Caveat.ttf', 2800, Y, var='Bold', maxboy=520), u.kalp(190, A)], 100, 'orta'), 130)]
    elif kod == 'ct09':  # modern, ust uste, esit genislik
        ks = a.split(' '); p = []
        for i, w in enumerate(ks): p.append((T(w, O, 3600, A if i == len(ks) - 1 else Y, ara=1, var='Bold'), 0 if i == 0 else 110))
        p += [(u.cizgi(3600, 40, Y), 150), (T(b, O, 3600, Y, ara=14, var='Light', maxboy=330), 110)]
    else:                # muhur
        p = [(muhur(a, b, c, Y, A, R=1650, boy=400), 0), (T(c, O, 1500, Y, ara=30, var='SemiBold', maxboy=220), 150)]
    return u.tuval(yigin(p))


def canta(kod, a, b, c):
    Y, A = CANTA; a1, a2 = iki(a); W, H = 3300, 1050
    if kod == 'tc12':    # el yazisi
        im = yigin([(T(bas(a), 'Lobster-Regular.ttf', 3200, Y, maxboy=560), 0), (u.cizgi(2200, 14, A), 55),
                    (T(b, O, 2400, A, ara=24, var='Medium', maxboy=130), 70)], W, H)
    elif kod == 'tc13':  # kalin, iki cizgi arasinda
        im = yigin([(u.cizgi(3200, 30, Y), 0), (T(a, O, 3200, Y, ara=3, var='Bold', maxboy=520), 70), (u.cizgi(3200, 30, Y), 80),
                    (T(b, M, 2700, A, ara=26, var='Bold', maxboy=120), 70)], W, H)
    elif kod == 'tc14':  # logo solda, ad sagda
        sag = yigin([(T(a1, 'PlayfairDisplay.ttf', 2200, Y, ara=4, var='Black', maxboy=330), 0), (T(a2, 'PlayfairDisplay.ttf', 2200, Y, ara=4, var='Black', maxboy=330), 60),
                     (T(b, M, 2000, A, ara=22, var='Bold', maxboy=105), 90)], 2300, 1000)
        im = yigin([(yan([logo(820, A, Y, kal=26), sag], 150, 'orta'), 0)], W, H)
    elif kod == 'tc15':  # western
        im = yigin([(yan([u.yildiz(110, A), T(c, 'Rye-Regular.ttf', 900, A, ara=6, maxboy=120), u.yildiz(110, A)], 70, 'orta'), 0),
                    (T(a, 'Rye-Regular.ttf', 3200, Y, ara=2, maxboy=520), 70), (T(b, O, 2600, Y, ara=22, var='SemiBold', maxboy=130), 80)], W, H)
    else:                # retro, yil iki yanda
        e = c.replace('EST. ', '').replace('Est. ', '')
        orta = yigin([(T(a, 'Righteous-Regular.ttf', 2500, Y, ara=3, maxboy=520), 0), (T(b, M, 2300, A, ara=22, var='ExtraBold', maxboy=120), 90)], 2500, 1000)
        yanl = lambda t: yigin([(u.cizgi(260, 16, A), 0), (T(t, M, 260, Y, ara=12, var='Black', maxboy=110), 40), (u.cizgi(260, 16, A), 40)], 300, 400)
        im = yigin([(yan([yanl('EST.'), orta, yanl(e)], 110, 'orta'), 0)], W, H)
    C = Image.new('RGBA', (W, H), (0, 0, 0, 0)); C.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2)); return C


def onluk(kod, v, a, b, c):
    Y, A = MUR[v]; a1, a2 = iki(a)
    if kod == 'ap08':    # el yazisi
        p = [(T(bas(a1), 'KaushanScript-Regular.ttf', 2350, Y, maxboy=620), 0), (T(bas(a2) or ' ', 'KaushanScript-Regular.ttf', 2000, Y, maxboy=760), 30),
             (yan([u.cizgi(360, 16, A), T(c, M, 900, A, ara=24, var='Bold', maxboy=110), u.cizgi(360, 16, A)], 60, 'orta'), 90),
             (T(b, O, 2100, Y, ara=20, var='Medium', maxboy=170), 80)]
    elif kod == 'ap09':  # muhur + logo
        p = [(muhur(a, b, c, Y, A, R=900, boy=210), 0)]
    else:                # kalin, cerceveli
        ks = a.split(' '); q = [(T(w, 'BowlbyOneSC-Regular.ttf', 1750, A if i == len(ks) - 1 else Y, ara=2, maxboy=560), 0 if i == 0 else 70) for i, w in enumerate(ks)]
        ic = yigin(q + [(u.cizgi(1700, 22, Y), 110), (T(b, M, 1750, Y, ara=14, var='ExtraBold', maxboy=170), 80)], 1950, 2600)
        cw, ch = ic.width + 360, ic.height + 320; R = cerceve(cw, ch, 30, A, r=70); R.alpha_composite(ic, ((cw - ic.width) // 2, (ch - ic.height) // 2)); p = [(R, 0)]
    return yigin(p, 2400, 3000)


def tasarim(kod, v='koyu', a=None, b=None, c=None):
    o = ORNEK[kod]; a = (a or o[0]).upper() if kod not in () else a; b = (b or o[1]).upper(); c = (o[2] if c is None else c).upper()
    if kod.startswith('ct'): return tisort(kod, v, a, b, c)
    if kod.startswith('tc'): return canta(kod, a, b, c)
    return onluk(kod, v, a, b, c)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('kod', nargs='?')
    for k in 'abc': ap.add_argument('--' + k)
    ap.add_argument('--renk', default='koyu'); ap.add_argument('--cikti'); x = ap.parse_args()
    if x.cikti: tasarim(x.kod, x.renk, x.a, x.b, x.c).save(x.cikti, dpi=(300, 300))
    else:
        os.makedirs(f'{K}/cikti', exist_ok=True)
        for k in ([x.kod] if x.kod else sorted(ORNEK)):
            if k.startswith('tc'): tasarim(k).save(f'{K}/cikti/{k}.png', dpi=(300, 300))
            else:
                for v in ('koyu', 'acik'): tasarim(k, v).save(f'{K}/cikti/{k}-{v}.png', dpi=(300, 300))
            print(k)
