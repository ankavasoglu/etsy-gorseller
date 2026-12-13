#!/usr/bin/env python3
"""Two Color Totebag (INKTEO 0042) tasarimlari. Baski alani 11x6 inc; on yuzde kurdele ust kismi
orttugu icin tasarimlar yatay serit: 3300x1050 px (11 x 3.5 inc, 300 dpi), seffaf PNG, koyu murekkep.
  python3 uret.py            -> cikti/tcNN.png (yer tutuculu ornekler)
  python3 uret.py tc01 --ad "Emily" --alt "MAID OF HONOR" --cikti x.png   (siparis)
"""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont
K = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(K, "..", "foto-seri2", "fonts")
W, H = 3300, 1050
MUR = (40, 36, 42, 255); VURGU = (150, 60, 70, 255)

def font(ad, boy, kalin=None):
    f = ImageFont.truetype(os.path.join(F, ad), boy)
    if kalin:
        try: f.set_variation_by_axes([kalin])
        except Exception: pass
    return f

def sig(d, xy, yazi, ad, boy, maxw, kalin=None, **kw):
    f = font(ad, boy, kalin)
    while d.textlength(yazi, font=f) > maxw and boy > 60:
        boy -= 10; f = font(ad, boy, kalin)
    d.text(xy, yazi, font=f, anchor="mm", **kw); return f

def ara(s): return " ".join(s) if False else " ".join(s)
def kalp(d, cx, cy, r, renk):
    d.ellipse((cx - r, cy - r, cx, cy), fill=renk); d.ellipse((cx, cy - r, cx + r, cy), fill=renk)
    d.polygon([(cx - r * 0.97, cy - r * 0.3), (cx + r * 0.97, cy - r * 0.3), (cx, cy + r * 1.05)], fill=renk)
def cizgi(d, y, x0, x1, renk, w=7): d.line((x0, y, x1, y), fill=renk, width=w)

def tc00(d, ad, alt):   # genel yer tutucu
    sig(d, (W / 2, 400), ad or "YOUR DESIGN", "DMSerifDisplay-Regular.ttf", 520, 3100, fill=MUR)
    sig(d, (W / 2, 860), ara(alt or "HERE"), "Montserrat.ttf", 170, 2600, 600, fill=VURGU)
def tc01(d, ad, alt):   # isim + rol (nedime, gelin ekibi)
    sig(d, (W / 2, 420), ad or "Your Name", "Sacramento-Regular.ttf", 820, 3100, fill=MUR)
    sig(d, (W / 2, 910), ara(alt or "BRIDESMAID"), "Montserrat.ttf", 150, 2600, 600, fill=VURGU)
def tc02(d, ad, alt):   # ogretmen
    sig(d, (W / 2, 400), ad or "Mrs. Your Name", "DancingScript.ttf", 640, 3100, 700, fill=MUR)
    f = sig(d, (W / 2, 900), ara(alt or "BEST TEACHER EVER"), "Montserrat.ttf", 140, 2300, 600, fill=VURGU)
    tw = d.textlength(ara(alt or "BEST TEACHER EVER"), font=f)
    kalp(d, W / 2 - tw / 2 - 150, 895, 55, VURGU); kalp(d, W / 2 + tw / 2 + 150, 895, 55, VURGU)
def tc03(d, ad, alt):   # anne + cocuk isimleri
    sig(d, (W / 2, 390), ara(ad or "MAMA"), "PlayfairDisplay.ttf", 620, 3000, 800, fill=MUR)
    f = sig(d, (W / 2, 890), ara(alt or "KIDS NAMES"), "Montserrat.ttf", 150, 2300, 600, fill=VURGU)
    tw = d.textlength(ara(alt or "KIDS NAMES"), font=f)
    cizgi(d, 890, W / 2 - tw / 2 - 520, W / 2 - tw / 2 - 110, VURGU); cizgi(d, 890, W / 2 + tw / 2 + 110, W / 2 + tw / 2 + 520, VURGU)
def tc04(d, ad, alt):   # klasik isim + yil
    cizgi(d, 80, 500, W - 500, MUR, 9)
    sig(d, (W / 2, 420), ara(ad or "YOUR NAME"), "DMSerifDisplay-Regular.ttf", 520, 3000, fill=MUR)
    sig(d, (W / 2, 830), ara(alt or "EST. YEAR"), "Montserrat.ttf", 150, 2300, 600, fill=VURGU)
    cizgi(d, 990, 500, W - 500, MUR, 9)
def tc05(d, ad, alt):   # hemsire
    sig(d, (W / 2, 400), ad or "Your Name, RN", "Sacramento-Regular.ttf", 780, 3100, fill=MUR)
    y = 900; x = 350; pts = [(x, y), (1150, y), (1230, y - 90), (1330, y + 110), (1450, y - 170), (1560, y + 90), (1640, y), (1760, y)]
    d.line(pts, fill=VURGU, width=16, joint="curve"); kalp(d, 1900, y - 5, 70, VURGU)
    d.line([(2040, y), (W - 350, y)], fill=VURGU, width=16)
def tc06(d, ad, alt):   # gelin
    sig(d, (W / 2, 250), ara(alt or "FUTURE"), "Montserrat.ttf", 150, 2300, 600, fill=VURGU)
    sig(d, (W / 2, 660), ad or "Mrs. Last Name", "Allura-Regular.ttf", 760, 3100, fill=MUR)
def tc07(d, ad, alt):   # isletme
    cizgi(d, 70, 400, W - 400, VURGU, 9)
    sig(d, (W / 2, 400), ara(ad or "YOUR COMPANY NAME"), "DMSerifDisplay-Regular.ttf", 480, 3100, fill=MUR)
    sig(d, (W / 2, 840), ara(alt or "YOUR SLOGAN HERE"), "Montserrat.ttf", 150, 2500, 600, fill=VURGU)
def tc08(d, ad, alt):   # monogram
    d.ellipse((W / 2 - 500, 25, W / 2 + 500, 1025), outline=VURGU, width=18)
    d.ellipse((W / 2 - 450, 75, W / 2 + 450, 975), outline=MUR, width=6)
    sig(d, (W / 2, 505), ad or "A", "PlayfairDisplay.ttf", 760, 760, 800, fill=MUR)
    f = font("Montserrat.ttf", 120, 600); t = ara(alt or "YOUR TEXT")
    for x, an in ((W / 2 - 620, "rm"), (W / 2 + 620, "lm")):
        d.text((x, 525), t, font=f, anchor=an, fill=VURGU)
def tc09(d, ad, alt):   # buyukanne
    sig(d, (W / 2, 400), ad or "Nana", "Sacramento-Regular.ttf", 900, 3000, fill=MUR)
    f = sig(d, (W / 2, 910), ara(alt or "GRANDKIDS NAMES"), "Montserrat.ttf", 140, 2300, 600, fill=VURGU)
    tw = d.textlength(ara(alt or "GRANDKIDS NAMES"), font=f)
    kalp(d, W / 2 - tw / 2 - 150, 905, 55, VURGU); kalp(d, W / 2 + tw / 2 + 150, 905, 55, VURGU)
def tc10(d, ad, alt):   # kitap kulubu
    sig(d, (W / 2, 420), ad or "Book Club", "DancingScript.ttf", 700, 3000, 700, fill=MUR)
    f = sig(d, (W / 2, 910), ara(alt or "YOUR CLUB NAME"), "Montserrat.ttf", 150, 2600, 600, fill=VURGU)
    tw = d.textlength(ara(alt or "YOUR CLUB NAME"), font=f)
    cizgi(d, 910, W / 2 - tw / 2 - 480, W / 2 - tw / 2 - 110, VURGU); cizgi(d, 910, W / 2 + tw / 2 + 110, W / 2 + tw / 2 + 480, VURGU)
def tc11(d, ad, alt):   # kizlar gezisi
    sig(d, (W / 2, 390), ara(ad or "GIRLS TRIP"), "PlayfairDisplay.ttf", 600, 3000, 800, fill=MUR)
    f = sig(d, (W / 2, 890), ara(alt or "YOUR CITY · YEAR"), "Montserrat.ttf", 150, 2300, 600, fill=VURGU)
    tw = d.textlength(ara(alt or "YOUR CITY · YEAR"), font=f)
    cizgi(d, 890, W / 2 - tw / 2 - 520, W / 2 - tw / 2 - 110, VURGU); cizgi(d, 890, W / 2 + tw / 2 + 110, W / 2 + tw / 2 + 520, VURGU)
T = dict(tc07=tc07, tc08=tc08, tc09=tc09, tc10=tc10, tc11=tc11, tc00=tc00, tc01=tc01, tc02=tc02, tc03=tc03, tc04=tc04, tc05=tc05, tc06=tc06)

def uret(kod, ad=None, alt=None):
    S = 2; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); T[kod](ImageDraw.Draw(im), ad, alt); return im

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("kod", nargs="?"); p.add_argument("--ad"); p.add_argument("--alt"); p.add_argument("--cikti")
    a = p.parse_args()
    if a.kod: uret(a.kod, a.ad, a.alt).save(a.cikti or f"{a.kod}-siparis.png")
    else:
        for k in T: uret(k).save(os.path.join(K, "cikti", k + ".png")); print(k)
