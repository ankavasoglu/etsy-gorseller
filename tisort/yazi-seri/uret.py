#!/usr/bin/env python3
"""Yazili yil boyu seri (H1-TY01..10): fotografsiz, tamamen kisisellestirilebilir tisort tasarimlari.
  python3 uret.py                      -> cikti/tyNN-koyu.png (acik kumas) ve -acik.png (koyu kumas), yer tutuculu
  python3 uret.py ty02 --a "MAMA" --b "EST. 2019" --c "LILY · LEO" --renk acik --cikti siparis.png
Alanlar a/b/c tasarima gore degisir (ORNEK tablosuna bak). 4500x5400, 300 dpi, seffaf."""
import os, sys, argparse
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
import uret as u
from PIL import Image
T, yay, yan, yigin, hx = u.T, u.yay, u.yan, u.yigin, u.hx

PAL = {
 'ty01': dict(koyu=('#1f2a44', '#c8562b'), acik=('#f6efe0', '#f0a63a')),
 'ty02': dict(koyu=('#8c3a4b', '#d4848f'), acik=('#fbe9e7', '#f2b2b8')),
 'ty03': dict(koyu=('#16595c', '#e2605b'), acik=('#f2fbfa', '#ff8a80')),
 'ty04': dict(koyu=('#2d4a3e', '#c9463d'), acik=('#f7f1e3', '#f2c14e')),
 'ty05': dict(koyu=('#4b2a7b', '#e0a526'), acik=('#ffffff', '#f4c247')),
 'ty06': dict(koyu=('#24452f', '#d1a33b'), acik=('#f5f0e1', '#e9c060')),
 'ty07': dict(koyu=('#2b2b2b', '#c98d98'), acik=('#ffffff', '#f3bfc8')),
 'ty08': dict(koyu=('#b3172e', '#f08fa0'), acik=('#fff1f3', '#ff6b81')),
 'ty09': dict(koyu=('#7a3b22', '#d0743c'), acik=('#fbefe2', '#f0a061')),
 'ty10': dict(koyu=('#5a3d6b', '#d98aa5'), acik=('#fdf3f6', '#f5b5c8')),
}
ORNEK = {
 'ty01': ('YOUR COMPANY NAME', 'EST. YEAR', 'YOUR SLOGAN HERE'),
 'ty02': ('MAMA', 'EST. YEAR', 'KIDS NAMES'),
 'ty03': ('Your Name', 'REGISTERED NURSE', 'YOUR UNIT'),
 'ty04': ('Mrs. Your Name', 'YOUR GRADE', 'YOUR SCHOOL'),
 'ty05': ('BIRTHDAY QUEEN', 'YOUR NAME', 'YOUR AGE'),
 'ty06': ('YOUR FAMILY NAME', 'FAMILY REUNION', 'YOUR CITY · YEAR'),
 'ty07': ('Bride', 'YOUR CITY', 'YOUR DATE'),
 'ty08': ('TOGETHER SINCE', 'YEAR', 'NAME & NAME'),
 'ty09': ('DOG MOM', 'PET NAMES', ''),
 'ty10': ('Nana', 'EST. YEAR', 'GRANDKIDS NAMES'),
}

def kirp(im): return u.kirp(im)
def ust_yay(t, fn, boy, r, renk, ara=4, var=None): return kirp(yay(t, fn, boy, r, renk, ara=ara, var=var))

def tasarim(kod, v, a=None, b=None, c=None):
    Y, A = (hx(x) for x in PAL[kod][v]); o = ORNEK[kod]
    a = a or o[0]; b = o[1] if b is None else b; c = o[2] if c is None else c
    M = 'Montserrat.ttf'
    if kod == 'ty01':
        p = [(yan([u.yildiz(150, A), T(b, M, 1500, A, ara=26, var='Black', maxboy=210), u.yildiz(150, A)], 90, 'orta'), 0)]
        ks = a.split(' '); sat = [a] if len(a) <= 12 else [' '.join(ks[:len(ks) // 2 + len(ks) % 2]), ' '.join(ks[len(ks) // 2 + len(ks) % 2:])]
        for i, s in enumerate(sat): p.append((T(s, 'BowlbyOneSC-Regular.ttf', 4000, Y, ara=2, maxboy=1000), 170 if i == 0 else 90))
        p += [(u.cizgi(3600, 34, A), 150), (T(c, M, 3300, Y, ara=14, var='ExtraBold', maxboy=250), 130)]
    elif kod == 'ty02':
        p = [(T(a, 'AbrilFatface-Regular.ttf', 3900, Y, ara=5, maxboy=1500), 0),
             (yan([u.cizgi(520, 28, A), T(b, M, 1700, A, ara=24, var='Black', maxboy=230), u.cizgi(520, 28, A)], 80, 'orta'), 130),
             (yan([u.kalp(230, A), T(c, 'DancingScript.ttf', 2700, Y, var='Bold', maxboy=520), u.kalp(230, A)], 110, 'orta'), 190)]
    elif kod == 'ty03':
        p = [(T(a, 'Sacramento-Regular.ttf', 3900, Y, maxboy=1500), 0), (u.nabiz(3900, 520, 56, A), 10),
             (T(b, M, 3600, Y, ara=14, var='Black', maxboy=330), 60), (T(c, M, 2200, A, ara=22, var='ExtraBold', maxboy=220), 110)]
    elif kod == 'ty04':
        el = u.elma(620, A, hx('#4f8a5b'))
        p = [(el, 0), (T(a, 'DancingScript.ttf', 3900, Y, var='Bold', maxboy=1250), 60),
             (yan([u.cizgi(420, 28, A), T(b, M, 2400, Y, ara=18, var='Black', maxboy=280), u.cizgi(420, 28, A)], 80, 'orta'), 130),
             (T(c, M, 2400, A, ara=20, var='ExtraBold', maxboy=220), 110)]
    elif kod == 'ty05':
        ks = a.split(' ', 1)
        p = [(u.tac(1100, A, Y), 0), (T(ks[0], M, 3000, A, ara=20, var='Black', maxboy=420), 110),
             (T(ks[-1], 'AbrilFatface-Regular.ttf', 3900, Y, ara=4, maxboy=1400), 110),
             (yan([u.parilti(230, A), T(b + ' · ' + c if c else b, M, 3000, Y, ara=14, var='ExtraBold', maxboy=270), u.parilti(230, A)], 100, 'orta'), 170)]
    elif kod == 'ty06':
        p = [(ust_yay(a, 'AbrilFatface-Regular.ttf', 520, 2700, Y), 0),
             (yan([u.yildiz(190, A), u.yildiz(260, A), u.yildiz(190, A)], 90, 'orta'), 60),
             (T(b.split(' ')[0], 'BowlbyOneSC-Regular.ttf', 3900, Y, ara=2, maxboy=1100), 100),
             (T(' '.join(b.split(' ')[1:]) or ' ', 'BowlbyOneSC-Regular.ttf', 3900, A, ara=2, maxboy=900), 80),
             (u.cizgi(3400, 30, Y), 130), (T(c, M, 3000, Y, ara=16, var='ExtraBold', maxboy=260), 120)]
    elif kod == 'ty07':
        p = [(u.yuzuk(800, A, Y), 0), (T(a, 'Allura-Regular.ttf', 3600, Y, maxboy=2300), 20),
             (yan([u.cizgi(460, 26, A), T(b, M, 2300, Y, ara=22, var='Black', maxboy=270), u.cizgi(460, 26, A)], 80, 'orta'), 90),
             (T(c, M, 1900, A, ara=22, var='ExtraBold', maxboy=220), 110)]
    elif kod == 'ty08':
        p = [(u.kalp(1300, A), 0), (T(a, M, 3600, Y, ara=16, var='Black', maxboy=380), 120),
             (T(b, 'AbrilFatface-Regular.ttf', 3400, Y, ara=6, maxboy=1500), 90),
             (T(c, 'DancingScript.ttf', 3000, A, var='Bold', maxboy=560), 120)]
    elif kod == 'ty09':
        ks = a.split(' ', 1)
        p = [(yan([u.pati(420, A), u.pati(620, Y), u.pati(420, A)], 120, 'alt'), 0),
             (T(ks[0], 'BowlbyOneSC-Regular.ttf', 3900, Y, ara=2, maxboy=1300), 120),
             (T(ks[-1], 'BowlbyOneSC-Regular.ttf', 3900, A, ara=2, maxboy=1300), 70),
             (yan([u.kalp(200, A), T(b, 'DancingScript.ttf', 2800, Y, var='Bold', maxboy=520), u.kalp(200, A)], 110, 'orta'), 150)]
    elif kod == 'ty10':
        p = [(yan([u.kalp(200, A), u.kalp(300, A), u.kalp(200, A)], 80, 'orta'), 0),
             (T(a, 'Sacramento-Regular.ttf', 3700, Y, maxboy=2200), 30),
             (yan([u.cizgi(480, 26, A), T(b, M, 1700, A, ara=24, var='Black', maxboy=230), u.cizgi(480, 26, A)], 80, 'orta'), 60),
             (T(c, M, 3300, Y, ara=14, var='ExtraBold', maxboy=270), 150)]
    return u.tuval(yigin(p))

KODLAR = sorted(ORNEK)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('kod', nargs='?')
    for k in 'abc': ap.add_argument('--' + k)
    ap.add_argument('--renk', default='koyu'); ap.add_argument('--cikti'); x = ap.parse_args()
    if x.cikti: tasarim(x.kod, x.renk, x.a, x.b, x.c).save(x.cikti, dpi=(300, 300))
    else:
        for k in ([x.kod] if x.kod else KODLAR):
            for v in ('koyu', 'acik'): tasarim(k, v).save(f'{K}/cikti/{k}-{v}.png', dpi=(300, 300))
            print(k)
