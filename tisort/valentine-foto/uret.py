#!/usr/bin/env python3
"""Sevgililer Gunu fotografli mizahi seri (H1-VP01..20) - AmberNookGifts.
  python3 uret.py                -> cikti/vpNN-koyu.png, -acik.png, .olcum.png, -baski-ornek.png
  python3 uret.py vp07 --yuz a.png --yuz b.png --metin "STUCK WITH ME" --alt "SINCE 2019" --renk koyu --cikti x.png
Yuz dosyasi: arka plani silinmis kafa PNG. Yardimcilar foto-seri2/uret.py icinden gelir."""
import os, sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageChops
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
import uret as B
from uret import T, yay, kalp, yildiz, parilti, daire, cizgi, pati, yuz, rozet, yan, yigin, serp, tuval, kirp, hx, sekil, boya

R1 = dict(koyu=dict(y='#b3172e', a='#e0526b'), acik=dict(y='#fff1f3', a='#ff6b81'))      # kirmizi / pembe
R2 = dict(koyu=dict(y='#7a1232', a='#d9566f'), acik=dict(y='#fde8ec', a='#ff8fa3'))      # bordo
R3 = dict(koyu=dict(y='#222222', a='#e0314b'), acik=dict(y='#ffffff', a='#ff5a73'))      # siyah / kirmizi
R4 = dict(koyu=dict(y='#c2185b', a='#e85a94'), acik=dict(y='#ffe3ee', a='#ff80ab'))      # fusya
R5 = dict(koyu=dict(y='#4a2a1a', a='#c8442b'), acik=dict(y='#f6ead4', a='#ff7a5c'))      # kahve / kiremit
R6 = dict(koyu=dict(y='#1f3a5f', a='#e0314b'), acik=dict(y='#f4f1ea', a='#ff6b81'))      # lacivert / kirmizi
PAL = dict(vp01=R3, vp02=R6, vp03=R5, vp04=R6, vp05=R5, vp06=R3, vp07=R1, vp08=R4, vp09=R6, vp10=R5,
           vp11=R4, vp12=R2, vp13=R3, vp14=R1, vp15=R2, vp16=R4, vp17=R6, vp18=R1, vp19=R2, vp20=R3)
YUZ = dict(vp01=['yuz-adam'], vp02=['yuz-kadin'], vp03=['yuz-kopek'], vp04=['yuz-kadin'], vp05=['yuz-adam'], vp06=['yuz-adam'],
           vp07=['yuz-adam', 'yuz-kadin'], vp08=['yuz-adam'], vp09=['yuz-adam'], vp10=['yuz-adam'],
           vp11=['yuz-kadin', 'yuz-kiz', 'yuz-kadin'], vp12=['yuz-adam'], vp13=['yuz-adam'], vp14=['yuz-kadin'], vp15=['yuz-adam'],
           vp16=['yuz-kopek'], vp17=['yuz-kadin'], vp18=['yuz-kiz', 'yuz-bebek'], vp19=['yuz-adam', 'yuz-kadin'], vp20=['yuz-kadin'])
# (ana metin, alt satir) - siparis modunda --metin / --alt ile degisir
METIN = dict(vp01=('BOYFRIEND', ''), vp02=('SORRY LADIES', 'SHE ALREADY CALLED DIBS'), vp03=('MY VALENTINE', 'HAS FOUR PAWS'),
             vp04=('YOUR NAME', 'FAN CLUB PRESIDENT'), vp05=('TACOS', 'and I really love tacos'), vp06=('YOUR NAME', 'NO RETURNS · NO REFUNDS'),
             vp07=('STUCK WITH ME', 'SINCE YOUR YEAR'), vp08=('PAIN IN THE BUTT', 'happy valentine\'s day'), vp09=('BOYFRIEND', 'but I\'m all yours'),
             vp10=('FOR STEALING MY HEART', 'REWARD: UNLIMITED KISSES'), vp11=('GALENTINES', 'who needs a valentine?'),
             vp12=('THIS WEIRDO', 'YOUR NAME'), vp13=('OFF THE MARKET', 'SOLD TO: YOUR NAME'), vp14=('QUITE LIKE YOU', ''),
             vp15=('ANNOY YOU', 'FOREVER'), vp16=('SORRY BOYS', 'MY DOG IS MY VALENTINE'), vp17=('OUT OF MY LEAGUE', 'and I know it'),
             vp18=('VALENTINES', 'sorry, Dad'), vp19=("CUPID'S GOT NOTHING ON US", 'EST. YOUR YEAR'), vp20=('SWIPED RIGHT', 'BEST DECISION EVER'))
KISI = dict(vp01='kadin', vp02='erkek', vp09='erkek', vp11='kadin', vp16='kadin', vp17='erkek', vp18='kadin')
MO = 'Montserrat.ttf'


def kalpli(yz, hb, A, Y, fw=0.5, sus=True):
    f = yuz(yz, int(hb * fw)); C = Image.new('RGBA', (hb, hb + 500), (0, 0, 0, 0)); C.alpha_composite(kalp(hb, A), (0, 500))
    C.alpha_composite(f, ((hb - f.width) // 2, 500 + int(hb * 0.80) - f.height))
    if sus: serp(C, [(kalp(300, Y), .08, .22), (kalp(200, Y), .94, .30), (kalp(160, A), .02, .45), (kalp(240, A), .97, .12)])
    return kirp(C)


def cerceve(im, pay, kal, renk, r=120):
    w, h = im.width + 2 * pay, im.height + 2 * pay
    C = boya(sekil(w, h, lambda d, s: d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=r * s, outline=255, width=int(kal * s))), renk)
    C.alpha_composite(im, (pay, pay)); return C


def tasarim(kod, v, yuzler=None, metin=None, alt=None, ilan=False):
    P = {k: hx(c) for k, c in PAL[kod][v].items()}; Y, A = P['y'], P['a']
    yz = yuzler or YUZ[kod]; m0, a0 = METIN[kod]; m = metin or m0; al = a0 if alt is None else alt
    def tg(im, x, y, boy=85):
        if not ilan: return im
        e = B.etiket(boy, A if v == 'koyu' else Y, (255, 255, 255) if v == 'koyu' else hx('#333333'))
        R = Image.new('RGBA', (im.width + e.width, im.height + e.height), (0, 0, 0, 0)); ox, oy = e.width // 2, e.height // 2
        R.alpha_composite(im, (ox, oy)); R.alpha_composite(e, (int(ox + im.width * x - e.width / 2), int(oy + im.height * y - e.height / 2))); return kirp(R)
    alt_satir = lambda t, g=2600, boy=230, f=MO, var='ExtraBold', ara=12, c=None: T(t, f, g, c or Y, ara=ara, var=var, maxboy=boy)
    if kod == 'vp01':
        ust = yan([T('I', 'Anton-Regular.ttf', 420, Y), kalp(1150, A), T('MY', 'Anton-Regular.ttf', 1500, Y)], 200, 'orta')
        p = [(ust, 0), (T(m, 'Anton-Regular.ttf', 3900, Y, ara=2, maxboy=1300), 150), (tg(yuz(yz[0], 1900), .78, .80), 170)]
    elif kod == 'vp02':
        rz = rozet(yz[0], 2200, A, Y, 60, oran=.80)
        p = [(T(m, 'AlfaSlabOne-Regular.ttf', 3900, Y, maxboy=900), 0), (tg(rz, .74, .90), 170),
             (alt_satir(al, 3600, 330, 'Oswald.ttf', 'Bold', 6), 170), (yan([kalp(170, A)] * 3, 90), 110)]
    elif kod == 'vp03':
        rz = rozet(yz[0], 2300, A, None, 0, oran=.86, alt_bosluk=.10)
        C = Image.new('RGBA', (rz.width + 900, rz.height), (0, 0, 0, 0)); C.alpha_composite(rz, (450, 0))
        serp(C, [(pati(300, Y), .06, .55), (kalp(230, Y), .12, .82), (kalp(260, Y), .94, .45), (pati(220, Y), .88, .74)])
        p = [(T(m, 'Shrikhand-Regular.ttf', 3700, Y, maxboy=1000), 0), (tg(C, .66, .90), 130), (T(al, 'BowlbyOneSC-Regular.ttf', 3700, A, ara=2, maxboy=620), 150)]
    elif kod == 'vp04':
        rz = rozet(yz[0], 2300, A, Y, 70, oran=.78); y1 = yay('OFFICIAL  PRESIDENT  OF  THE', MO, 215, 1330, Y, ara=10, var='Black')
        C = Image.new('RGBA', (max(rz.width, y1.width), rz.height + 300), (0, 0, 0, 0)); C.alpha_composite(y1, ((C.width - y1.width) // 2, 0))
        C.alpha_composite(rz, ((C.width - rz.width) // 2, C.height - rz.height)); C = tg(kirp(C), .70, .93)
        p = [(C, 0), (T(m, 'BebasNeue-Regular.ttf', 3900, Y, ara=4, maxboy=1100), 150),
             (yan([yildiz(190, A), T('FAN CLUB', 'BebasNeue-Regular.ttf', 2300, A, ara=10, maxboy=620), yildiz(190, A)], 110, 'orta'), 80),
             (alt_satir('MEMBER NO. 001 · LIFETIME', 2700, 200), 130)]
    elif kod == 'vp05':
        p = [(T('I love you', 'Pacifico-Regular.ttf', 3300, A), 0), (T('MORE THAN', 'BowlbyOneSC-Regular.ttf', 3000, Y, ara=3), 90),
             (tg(kalpli(yz[0], 2300, A, Y), .82, .42), 110), (T(m, 'BowlbyOneSC-Regular.ttf', 3900, Y, ara=3, maxboy=1200), 130),
             (T(al, 'Caveat.ttf', 2900, A, var='Bold', maxboy=420), 60)]
    elif kod == 'vp06':
        ic = yigin([(T('PROPERTY OF', 'BlackOpsOne-Regular.ttf', 3200, Y, ara=4), 0), (tg(yuz(yz[0], 1700), .80, .82), 140),
                    (T(m, 'BlackOpsOne-Regular.ttf', 3300, A, ara=3, maxboy=760), 130), (alt_satir(al, 2900, 210, var='Black'), 130)])
        p = [(cerceve(ic, 190, 60, Y, 60), 0), (yan([kalp(150, A), alt_satir('HANDLE WITH LOVE', 2000, 200, c=A), kalp(150, A)], 80, 'orta'), 110)]
    elif kod == 'vp07':
        ik = yan([yuz(yz[0], 1500), kalp(520, A), yuz(yz[-1], 1500)], 90, 'orta')
        p = [(T("You're", 'Lobster-Regular.ttf', 1900, A), 0), (T(m, 'ArchivoBlack-Regular.ttf', 3900, Y, ara=2, maxboy=900), 60), (tg(ik, .86, .90), 150),
             (yan([cizgi(360, 30, A), alt_satir(al, 2500, 260), cizgi(360, 30, A)], 80, 'orta'), 160), (T('no take backs', 'Caveat.ttf', 2000, A, var='Bold', maxboy=380), 50)]
    elif kod == 'vp08':
        p = [(T("YOU'RE MY FAVORITE", 'Righteous-Regular.ttf', 3600, A, ara=3), 0), (tg(kalpli(yz[0], 2500, A, Y), .82, .42), 110),
             (T(m, 'LuckiestGuy-Regular.ttf', 3900, Y, ara=2, maxboy=900), 150), (T(al, 'DancingScript.ttf', 2700, A, var='Bold', maxboy=430), 90)]
    elif kod == 'vp09':
        rz = rozet(yz[0], 2200, A, Y, 60, oran=.80)
        C = Image.new('RGBA', (rz.width + 900, rz.height), (0, 0, 0, 0)); C.alpha_composite(rz, (450, 0))
        serp(C, [(yildiz(260, Y), .07, .40), (yildiz(170, A), .13, .66), (yildiz(240, Y), .93, .40), (yildiz(160, A), .88, .68)])
        p = [(T("WORLD'S OKAYEST", 'Oswald.ttf', 3700, Y, ara=5, var='Bold'), 0), (tg(C, .66, .92), 140),
             (T(m, 'AbrilFatface-Regular.ttf', 3900, Y, ara=3, maxboy=1000), 140), (T(al, 'Sacramento-Regular.ttf', 2800, A, maxboy=560), 60)]
    elif kod == 'vp10':
        ic = yigin([(T('WANTED', 'Rye-Regular.ttf', 3300, Y, ara=4), 0), (yan([yildiz(150, A), alt_satir('DEAD OR IN LOVE', 1900, 190, c=A), yildiz(150, A)], 80, 'orta'), 80),
                    (tg(yuz(yz[0], 1750), .80, .82), 140), (T(m, 'Rye-Regular.ttf', 3300, Y, maxboy=400), 140), (alt_satir(al, 3000, 210, c=A, var='Black'), 110)])
        p = [(cerceve(ic, 200, 55, Y, 40), 0)]
    elif kod == 'vp11':
        ks = [yuz(y, int(min(1300, 3700 / len(yz[:4]) - 130))) for y in yz[:4]]; sira = yan(ks, 130)
        p = [(T(m, 'Shrikhand-Regular.ttf', 3900, Y, maxboy=1100), 0), (T('GANG', 'BowlbyOneSC-Regular.ttf', 1900, A, ara=10), 70), (tg(sira, .84, .88), 170),
             (yan([kalp(190, A), T(al, 'DancingScript.ttf', 2900, Y, var='Bold', maxboy=460), kalp(190, A)], 100, 'orta'), 170)]
    elif kod == 'vp12':
        p = [(T('my heart belongs to', 'KaushanScript-Regular.ttf', 3500, A), 0), (T(m, 'ArchivoBlack-Regular.ttf', 3900, Y, ara=3, maxboy=1000), 110),
             (tg(kalpli(yz[0], 2400, A, Y), .82, .42), 130), (yan([cizgi(420, 30, A), alt_satir(al, 2200, 280), cizgi(420, 30, A)], 80, 'orta'), 150)]
    elif kod == 'vp13':
        rz = rozet(yz[0], 2000, A, Y, 60, oran=.80)
        bant = T('SOLD', 'Bungee-Regular.ttf', 1500, (255, 255, 255) if v == 'koyu' else hx('#222222'))
        bz = boya(sekil(bant.width + 260, bant.height + 150, lambda d, s: d.rounded_rectangle((0, 0, (bant.width + 260) * s - 1, (bant.height + 150) * s - 1), radius=50 * s, fill=255)), A)
        bz.alpha_composite(bant, (130, 75)); bz = bz.rotate(-9, resample=Image.BICUBIC, expand=True)
        C = Image.new('RGBA', (rz.width + 700, rz.height + 200), (0, 0, 0, 0)); C.alpha_composite(rz, (350, 0)); C.alpha_composite(bz, (C.width - bz.width, C.height - bz.height - 60))
        p = [(T('OFFICIALLY', MO, 2600, A, ara=22, var='Black'), 0), (T(m, 'Bungee-Regular.ttf', 3900, Y, maxboy=700), 90), (tg(kirp(C), .22, .88), 130),
             (alt_satir(al, 3300, 300, var='Black'), 150)]
    elif kod == 'vp14':
        st = lambda t, c, g=3300: T(t, 'DMSerifDisplay-Regular.ttf', g, c, ara=3, maxboy=470)
        p = [(st('ROSES ARE RED,', A), 0), (st('VIOLETS ARE BLUE,', Y), 70), (st('NOBODY ANNOYS ME', A, 3700), 70),
             (T(m, 'DMSerifDisplay-Regular.ttf', 3800, Y, ara=3, maxboy=700), 70), (tg(kalpli(yz[0], 2200, A, Y), .82, .42), 130)]
    elif kod == 'vp15':
        p = [(T("I'm just here to", 'Lobster-Regular.ttf', 3100, A), 0), (T(m, 'LuckiestGuy-Regular.ttf', 3900, Y, ara=2, maxboy=1100), 110),
             (tg(yuz(yz[0], 1900), .80, .82), 120), (T(al, 'LuckiestGuy-Regular.ttf', 3400, A, ara=4, maxboy=900), 130),
             (yan([kalp(170, Y), alt_satir("HAPPY VALENTINE'S DAY", 2600, 200), kalp(170, Y)], 90, 'orta'), 110)]
    elif kod == 'vp16':
        C = kalpli(yz[0], 2500, A, Y, fw=.56, sus=False)
        C2 = Image.new('RGBA', (C.width + 800, C.height), (0, 0, 0, 0)); C2.alpha_composite(C, (400, 0))
        serp(C2, [(pati(280, Y), .06, .40), (pati(200, Y), .12, .68), (pati(260, Y), .94, .36), (pati(190, Y), .89, .66)])
        p = [(T(m, 'Righteous-Regular.ttf', 3800, Y, ara=3, maxboy=950), 0), (tg(C2, .70, .36), 110), (T(al, 'BowlbyOneSC-Regular.ttf', 3900, Y, ara=2, maxboy=520), 150),
             (T('he never forgets dinner', 'Caveat.ttf', 2700, A, var='Bold', maxboy=400), 60)]
    elif kod == 'vp17':
        rz = rozet(yz[0], 2200, A, Y, 60, oran=.80)
        p = [(T('I MARRIED WAY', 'Oswald.ttf', 3300, A, ara=6, var='Bold'), 0), (T(m, 'AlfaSlabOne-Regular.ttf', 3900, Y, maxboy=760), 90), (tg(rz, .74, .90), 160),
             (T(al, 'Pacifico-Regular.ttf', 2400, A, maxboy=520), 110)]
    elif kod == 'vp18':
        ks = [yuz(y, int(min(1500, 3700 / len(yz[:4]) - 150))) for y in yz[:4]]; sira = yan(ks, 170)
        p = [(T("Mom's favorite", 'DancingScript.ttf', 3200, A, var='Bold'), 0), (T(m, 'AbrilFatface-Regular.ttf', 3900, Y, ara=3, maxboy=1000), 70),
             (yan([cizgi(800, 30, A), kalp(240, A), cizgi(800, 30, A)], 70, 'orta'), 120), (tg(sira, .84, .88), 170),
             (T('(' + al + ')', 'Caveat.ttf', 2000, A, var='Bold', maxboy=430), 120)]
    elif kod == 'vp19':
        hb = 2900; C = Image.new('RGBA', (hb, hb + 400), (0, 0, 0, 0)); C.alpha_composite(kalp(hb, A), (0, 400))
        f1, f2 = yuz(yz[0], 1150), yuz(yz[-1], 1150); yb = 400 + int(hb * .74)
        C.alpha_composite(f1, (hb // 2 - f1.width - 20, yb - f1.height)); C.alpha_composite(f2, (hb // 2 + 20, yb - f2.height))
        sat = m.split(' ', 1) if ' ' in m else [m, '']
        p = [(T(sat[0], 'PlayfairDisplay.ttf', 2700, Y, ara=4, var='Black', maxboy=800), 0), (T(sat[1], 'PlayfairDisplay.ttf', 3900, Y, ara=3, var='Black', maxboy=520), 70),
             (tg(kirp(C), .84, .40), 110), (yan([parilti(180, A), alt_satir(al, 2400, 260), parilti(180, A)], 90, 'orta'), 150)]
    elif kod == 'vp20':
        tk = lambda renk, ciz: boya(sekil(700, 700, ciz), renk)
        x = tk(Y, lambda d, s: (d.line((120 * s, 120 * s, 580 * s, 580 * s), fill=255, width=int(110 * s)), d.line((580 * s, 120 * s, 120 * s, 580 * s), fill=255, width=int(110 * s))))
        k2 = Image.new('RGBA', (700, 700), (0, 0, 0, 0)); k2.alpha_composite(kalp(600, A), (50, 60))
        kart = cerceve(yuz(yz[0], 1700), 170, 55, Y, 150)
        p = [(T(m, 'Righteous-Regular.ttf', 3900, Y, ara=3, maxboy=900), 0), (tg(yan([x, kart, k2], 150, 'orta'), .62, .86), 150),
             (T(al, 'BebasNeue-Regular.ttf', 3700, A, ara=6, maxboy=640), 160), (T("it's a match", 'Sacramento-Regular.ttf', 2300, Y, maxboy=520), 50)]
    return tuval(yigin(p))


KODLAR = ['vp%02d' % i for i in range(1, 21)]
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('kod', nargs='?'); ap.add_argument('--yuz', action='append')
    ap.add_argument('--metin'); ap.add_argument('--alt'); ap.add_argument('--renk', default='koyu'); ap.add_argument('--cikti')
    a = ap.parse_args(); os.makedirs(f'{K}/cikti', exist_ok=True)
    if a.yuz:
        tasarim(a.kod, a.renk, a.yuz, a.metin, a.alt).save(a.cikti or f'{K}/cikti/siparis.png', dpi=(300, 300))
    else:
        bos = '/tmp/_bos.png'; Image.new('RGBA', (100, 120), (0, 0, 0, 0)).save(bos)
        for k in ([a.kod] if a.kod else KODLAR):
            tasarim(k, 'koyu').save(f'{K}/cikti/{k}-baski-ornek.png', dpi=(300, 300))
            for v in ('koyu', 'acik'):
                tasarim(k, v, ilan=True).save(f'{K}/cikti/{k}-{v}.png')
                o = np.array(tasarim(k, v, [bos] * 5)); y = np.array(hx(PAL[k][v]['y']))
                o[..., 3] = np.where(np.abs(o[..., :3].astype(int) - y).sum(-1) < 60, o[..., 3], 0)
                Image.fromarray(o).save(f'{K}/cikti/{k}-{v}.olcum.png')
            print(k, flush=True)
