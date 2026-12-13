#!/usr/bin/env python3
"""Onluk tasarimlari H1-AP05..07 (2400 px genis, seffaf). python3 uret.py -> cikti/apNN-koyu.png, -acik.png
Siparis: python3 uret.py ap06 --a "CHEF" --b "Marco" --renk acik --cikti x.png"""
import os, sys, argparse
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
import uret as u
from PIL import Image
T, yan, hx = u.T, u.yan, u.hx
MUR = dict(koyu=(hx('#2a2a2e'), hx('#b4552d')), acik=(hx('#f5efe0'), hx('#f0b35a')))
ORNEK = {'ap05': ('YOUR LOGO', 'YOUR COMPANY NAME', 'YOUR SLOGAN HERE'), 'ap06': ('CHEF', 'Your Name', 'KITCHEN BOSS'),
         'ap07': ("YOUR NAME'S", 'BAKERY', 'Baked with Love · Est. Year')}
def sapka(boy, renk):
    def c(d, s):
        n = boy * s
        for x, y, r in ((.28, .34, .24), (.5, .26, .27), (.72, .34, .24)): d.ellipse((n*(x-r), n*(y-r), n*(x+r), n*(y+r)), fill=255)
        d.rounded_rectangle((n*.2, n*.42, n*.8, n*.86), radius=n*.04, fill=255)
        d.rectangle((n*.2, n*.70, n*.8, n*.73), fill=0)
    return u.boya(u.sekil(boy, boy, c), renk)
def tasarim(kod, v, a=None, b=None, c=None):
    Y, A = MUR[v]; o = ORNEK[kod]; a = a or o[0]; b = b or o[1]; c = o[2] if c is None else c; M = 'Montserrat.ttf'
    if kod == 'ap05':
        cap = 900
        hal = u.boya(u.sekil(cap, cap, lambda d, s: d.ellipse((20*s, 20*s, (cap-20)*s, (cap-20)*s), outline=255, width=int(26*s))), A)
        ks = a.split(' '); ic = u.yigin([(T(ks[0], M, 520, Y, ara=10, var='Black', maxboy=160), 0), (T(' '.join(ks[1:]) or 'HERE', M, 520, Y, ara=10, var='Black', maxboy=160), 45)]) if len(ks) > 1 else T(a, M, 700, Y, var='Black')
        hal.alpha_composite(ic, ((cap - ic.width)//2, (cap - ic.height)//2))
        p = [(hal, 0), (T(b.rsplit(' ',1)[0], 'BowlbyOneSC-Regular.ttf', 2380, Y, ara=2, maxboy=420), 110), (T(b.rsplit(' ',1)[-1], 'BowlbyOneSC-Regular.ttf', 2380, Y, ara=2, maxboy=520), 50), (u.cizgi(1900, 20, A), 80), (T(c, M, 2100, A, ara=14, var='ExtraBold', maxboy=170), 70)]
    elif kod == 'ap06':
        p = [(sapka(760, A), 0), (T(a, 'BowlbyOneSC-Regular.ttf', 2300, Y, ara=6, maxboy=620), 40), (T(b, 'DancingScript.ttf', 2300, A, var='Bold', maxboy=680), 40),
             (yan([u.yildiz(100, A), T(c, M, 1500, Y, ara=18, var='ExtraBold', maxboy=130), u.yildiz(100, A)], 60, 'orta'), 110)]
    else:
        p = [(yan([u.kalp(150, A), sapka(560, A), u.kalp(150, A)], 60, 'orta'), 0), (T(a, M, 2000, A, ara=20, var='Black', maxboy=230), 60),
             (T(b, 'LuckiestGuy-Regular.ttf', 2300, Y, ara=3, maxboy=760), 60), (T(c, 'DancingScript.ttf', 2200, A, var='Bold', maxboy=300), 80)]
    return u.yigin(p, 2400, 3000)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('kod', nargs='?')
    for k in 'abc': ap.add_argument('--' + k)
    ap.add_argument('--renk', default='koyu'); ap.add_argument('--cikti'); x = ap.parse_args()
    if x.cikti: tasarim(x.kod, x.renk, x.a, x.b, x.c).save(x.cikti)
    else:
        for k in ORNEK:
            for v in ('koyu', 'acik'): tasarim(k, v).save(f'{K}/cikti/{k}-{v}.png')
