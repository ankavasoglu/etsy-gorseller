#!/usr/bin/env python3
"""Gunluk canta (H1-TC17..26, 3300x1050 serit, koyu murekkep) ve onluk (H1-AP11..20, 2400 genis, -koyu/-acik) tasarimlari.
AP11-15 Sevgililer Gunu, AP16-20 gunluk.  python3 uret.py -> cikti/
Siparis: python3 uret.py tc19 --a "DOG MOM" --b "BELLA · MAX" --cikti x.png   |   uret.py ap12 --a "MR. RIGHT" --b "EST. 2019" --renk acik --cikti x.png"""
import os, sys, argparse
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
import uret as u
from PIL import Image
T, yan, hx, yigin, kalp, yildiz, cizgi, pati, parilti, daire = u.T, u.yan, u.hx, u.yigin, u.kalp, u.yildiz, u.cizgi, u.pati, u.parilti, u.daire
M = 'Montserrat.ttf'
MUR = hx('#28242a')
CV = dict(tc17='#1f6f6b', tc18='#3f7a3a', tc19='#b4552d', tc20='#1e7fa6', tc21='#3f7a3a', tc22='#7a4a2a', tc23='#2f8f4e', tc24='#a23b72', tc25='#963c46', tc26='#c0572c')
CO = dict(tc17=("YOUR NAME'S", 'GYM BAG', 'SWEAT NOW · SHINE LATER'), tc18=('Farmers Market', 'YOUR NAME', 'FRESH · LOCAL · MINE'),
          tc19=('DOG MOM', 'YOUR DOGS NAMES', ''), tc20=('Beach Please', 'YOUR NAME', ''), tc21=('PLANT LADY', 'YOUR NAME', 'one more plant won\'t hurt'),
          tc22=('But First, Coffee', 'YOUR NAME', ''), tc23=('PICKLEBALL', 'YOUR NAME', 'DINK RESPONSIBLY'), tc24=("Your Name's", 'YARN STASH', 'DO NOT COUNT THE SKEINS'),
          tc25=("MOM'S BAG", 'OF TRICKS', 'SNACKS · WIPES · SANITY'), tc26=('OUT OF OFFICE', 'YOUR NAME', 'see you never'))
AO = dict(ap11=('KISS THE COOK', 'and do the dishes', 'CHEF YOUR NAME'), ap12=('MRS. ALWAYS RIGHT', 'EST. YOUR YEAR', ''),
          ap13=('Love at first bite', "YOUR NAME'S KITCHEN", ''), ap14=('I LOVE YOU', 'A WAFFLE LOT', 'YOUR NAMES'),
          ap15=('WILL COOK', 'FOR KISSES', 'YOUR NAME'), ap16=("YOUR NAME'S", 'KITCHEN', 'seasoned with love'),
          ap17=('THE', 'GRILLFATHER', 'YOUR NAME · EST. YEAR'), ap18=('PIZZA NIGHT', 'CREW', 'THE YOUR NAME FAMILY'),
          ap19=("YOUR NAME'S", 'GARDEN', 'grown with love'), ap20=("Your Name's", 'ART STUDIO', 'MAKING A MESS SINCE YEAR'))
AV = dict(ap11='#c2334a', ap12='#c2334a', ap13='#c2334a', ap14='#c8562b', ap15='#c2334a', ap16='#b4552d', ap17='#b4552d', ap18='#c8442b', ap19='#3f7a3a', ap20='#2f6f9a')


def yaprak(boy, renk):
    from PIL import ImageChops
    m1 = u.sekil(boy, boy, lambda d, s: d.ellipse((-boy * s * .45, boy * s * .05, boy * s * .95, boy * s * 1.45), fill=255))
    m2 = u.sekil(boy, boy, lambda d, s: d.ellipse((boy * s * .05, -boy * s * .45, boy * s * 1.45, boy * s * .95), fill=255))
    return u.kirp(u.boya(ImageChops.multiply(m1, m2), renk))


def ortali(t, renk, A, g=2300, boy=150, sus=None, var='ExtraBold'):
    s = sus or cizgi(300, 16, A); return yan([s, T(t, M, g, renk, ara=14, var=var, maxboy=boy), s], 70, 'orta')


def canta(kod, a=None, b=None, c=None):
    o = CO[kod]; a = a or o[0]; b = b or o[1]; c = o[2] if c is None else c; Y = MUR; A = hx(CV[kod])
    if kod == 'tc17':
        p = [(T(a, M, 1700, A, ara=16, var='Black', maxboy=170), 0), (T(b, 'Anton-Regular.ttf', 3200, Y, ara=4, maxboy=560), 60), (ortali(c, A, A, 2200, 120), 80)]
    elif kod == 'tc18':
        p = [(T(a, 'Pacifico-Regular.ttf', 2700, Y, maxboy=560), 0), (ortali(b, A, A, 2000, 170, yaprak(130, A)), 50), (T(c, M, 1500, Y, ara=18, var='Bold', maxboy=95), 60)]
    elif kod == 'tc19':
        p = [(yan([pati(260, A), T(a, 'BowlbyOneSC-Regular.ttf', 2500, Y, ara=3, maxboy=620), pati(260, A)], 110, 'orta'), 0), (ortali(b, A, A, 2300, 150, kalp(90, A)), 90)]
    elif kod == 'tc20':
        g = u.gunes(330, [hx(x) for x in ('#f3b33d', '#ee9a35', '#e2772e', '#c8562b')])
        p = [(yan([T(a, 'Lobster-Regular.ttf', 2500, A, maxboy=640), g], 110, 'orta'), 0), (ortali(b, Y, A, 2300, 160), 80)]
    elif kod == 'tc21':
        p = [(yan([yaprak(230, A), T(a, 'AbrilFatface-Regular.ttf', 2500, Y, ara=4, maxboy=520), yaprak(230, A).transpose(Image.FLIP_LEFT_RIGHT)], 90, 'orta'), 0),
             (T(b, M, 2000, A, ara=18, var='ExtraBold', maxboy=150), 80), (T(c, 'Caveat.ttf', 2000, Y, var='Bold', maxboy=180), 40)]
    elif kod == 'tc22':
        p = [(T(a, 'KaushanScript-Regular.ttf', 3100, Y, maxboy=600), 0), (ortali(b, A, A, 2200, 160, daire(60, A)), 90)]
    elif kod == 'tc23':
        top = lambda: daire(210, A)
        p = [(yan([top(), T(a, 'Righteous-Regular.ttf', 2500, Y, ara=4, maxboy=520), top()], 100, 'orta'), 0), (T(b, M, 2200, A, ara=16, var='Black', maxboy=180), 80),
             (T(c, M, 1800, Y, ara=22, var='Bold', maxboy=100), 60)]
    elif kod == 'tc24':
        p = [(T(a, 'Sacramento-Regular.ttf', 2200, A, maxboy=420), 0), (T(b, 'DMSerifDisplay-Regular.ttf', 3000, Y, ara=5, maxboy=480), 10), (ortali(c, A, A, 2200, 105, daire(70, A)), 80)]
    elif kod == 'tc25':
        p = [(yan([T(a, 'LuckiestGuy-Regular.ttf', 1500, Y, ara=3, maxboy=420), T(b, 'LuckiestGuy-Regular.ttf', 1500, A, ara=3, maxboy=420)], 110, 'orta'), 0),
             (ortali(c, Y, A, 2300, 130, kalp(90, A)), 110)]
    else:
        p = [(T(a, 'BebasNeue-Regular.ttf', 3100, Y, ara=8, maxboy=560), 0), (T(c, 'Sacramento-Regular.ttf', 1700, A, maxboy=330), 10), (ortali(b, Y, A, 2000, 130), 50)]
    im = yigin(p, 3200, 1040); C = Image.new('RGBA', (3300, 1050), (0, 0, 0, 0)); C.alpha_composite(im, ((3300 - im.width) // 2, (1050 - im.height) // 2)); return C


def onluk(kod, v, a=None, b=None, c=None):
    o = AO[kod]; a = a or o[0]; b = b or o[1]; c = o[2] if c is None else c
    Y = hx('#2a2a2e') if v == 'koyu' else hx('#f5efe0'); A = hx(AV[kod]) if v == 'koyu' else hx({'#3f7a3a': '#9ad08f', '#2f6f9a': '#8cc6ea'}.get(AV[kod], '#ff8a8a' if AV[kod] == '#c2334a' else '#f0b35a'))
    kl = lambda n=3, b_=130: yan([kalp(b_, A)] * n, 60)
    if kod == 'ap11':
        p = [(kalp(520, A), 0), (T(a, 'BowlbyOneSC-Regular.ttf', 2350, Y, ara=2, maxboy=520), 70), (T(b, 'Pacifico-Regular.ttf', 1900, A, maxboy=330), 40), (ortali(c, Y, A, 1700, 130), 110)]
    elif kod == 'ap12':
        ks = a.split(' ', 1)
        p = [(kl(), 0), (T(ks[0], 'AbrilFatface-Regular.ttf', 1500, A, ara=4, maxboy=520), 80), (T(ks[-1], 'AbrilFatface-Regular.ttf', 2350, Y, ara=3, maxboy=520), 50), (ortali(b, Y, A, 1500, 140), 110)]
    elif kod == 'ap13':
        p = [(T(a, 'Lobster-Regular.ttf', 2350, A, maxboy=560), 0), (yan([cizgi(500, 18, A), kalp(170, A), cizgi(500, 18, A)], 60, 'orta'), 90), (T(b, M, 2300, Y, ara=10, var='Black', maxboy=230), 100)]
    elif kod == 'ap14':
        def waf(boy, renk):
            def cz(d, s):
                n = boy * s; d.rounded_rectangle((0, 0, n - 1, n - 1), radius=n * .16, fill=255)
                for i in range(3):
                    for j in range(3): d.rounded_rectangle((n * (.11 + i * .28), n * (.11 + j * .28), n * (.33 + i * .28), n * (.33 + j * .28)), radius=n * .03, fill=0)
            return u.boya(u.sekil(boy, boy, cz), renk)
        p = [(yan([kalp(190, A), waf(520, A), kalp(190, A)], 90, 'orta'), 0), (T(a, 'LuckiestGuy-Regular.ttf', 2000, Y, ara=3, maxboy=420), 90), (T(b, 'LuckiestGuy-Regular.ttf', 2350, A, ara=3, maxboy=520), 40), (ortali(c, Y, A, 1600, 140), 100)]
    elif kod == 'ap15':
        p = [(T(a, 'Anton-Regular.ttf', 2350, Y, ara=4, maxboy=640), 0), (yan([kalp(260, A), T(b, 'Anton-Regular.ttf', 1800, A, ara=4, maxboy=640), kalp(260, A)], 80, 'orta'), 60), (ortali(c, Y, A, 1600, 140), 110)]
    elif kod == 'ap16':
        p = [(T(a, M, 2000, A, ara=18, var='Black', maxboy=210), 0), (T(b, 'PlayfairDisplay.ttf', 2350, Y, ara=6, var='Black', maxboy=640), 60), (yan([cizgi(380, 16, A), kalp(130, A), cizgi(380, 16, A)], 60, 'orta'), 80), (T(c, 'DancingScript.ttf', 2000, A, var='Bold', maxboy=300), 50)]
    elif kod == 'ap17':
        p = [(yan([yildiz(120, A), T(a, 'Rye-Regular.ttf', 600, A, maxboy=260), yildiz(120, A)], 70, 'orta'), 0), (T(b, 'Rye-Regular.ttf', 2350, Y, maxboy=520), 50), (cizgi(1900, 20, A), 80), (T(c, M, 2100, Y, ara=14, var='ExtraBold', maxboy=150), 70)]
    elif kod == 'ap18':
        def dilim(boy, renk):
            def cz(d, s):
                n = boy * s; d.pieslice((-n * .2, -n * 1.0, n * 1.2, n * .98), 62, 118, fill=255)
                for x, y in ((.5, .30), (.42, .52), (.58, .5), (.5, .72)): d.ellipse((n * (x - .055), n * (y - .055), n * (x + .055), n * (y + .055)), fill=0)
            return u.boya(u.sekil(boy, boy, cz), renk)
        p = [(dilim(620, A), 0), (T(a, 'Righteous-Regular.ttf', 2350, Y, ara=3, maxboy=500), 30), (T(b, 'Righteous-Regular.ttf', 1500, A, ara=10, maxboy=500), 40), (ortali(c, Y, A, 1900, 130), 100)]
    elif kod == 'ap19':
        p = [(yan([yaprak(260, A), yaprak(340, A), yaprak(260, A).transpose(Image.FLIP_LEFT_RIGHT)], 30), 0), (T(a, M, 2000, A, ara=18, var='Black', maxboy=210), 70), (T(b, 'DMSerifDisplay-Regular.ttf', 2350, Y, ara=6, maxboy=640), 50), (T(c, 'Sacramento-Regular.ttf', 1900, A, maxboy=380), 30)]
    else:
        nk = lambda r: daire(170, hx(r))
        p = [(yan([nk('#e0574c'), nk('#f2c14e'), nk('#5fb8ae'), nk('#7a6fd0')], 50), 0), (T(a, 'KaushanScript-Regular.ttf', 2000, A, maxboy=420), 60), (T(b, 'LuckiestGuy-Regular.ttf', 2350, Y, ara=3, maxboy=520), 60), (T(c, M, 2200, A, ara=12, var='ExtraBold', maxboy=120), 80)]
    return yigin(p, 2400, 3000)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('kod', nargs='?')
    for k in 'abc': ap.add_argument('--' + k)
    ap.add_argument('--renk', default='koyu'); ap.add_argument('--cikti'); x = ap.parse_args()
    if x.cikti:
        (canta(x.kod, x.a, x.b, x.c) if x.kod.startswith('tc') else onluk(x.kod, x.renk, x.a, x.b, x.c)).save(x.cikti)
    else:
        for k in CO: canta(k).save(f'{K}/cikti/{k}.png')
        for k in AO:
            for v in ('koyu', 'acik'): onluk(k, v).save(f'{K}/cikti/{k}-{v}.png')
        print('ok')
