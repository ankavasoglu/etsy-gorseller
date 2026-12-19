#!/usr/bin/env python3
"""Kitap sever tasarimi (ozgun): desenli kitap yigini + JUST ONE MORE CHAPTER.
  python3 uret.py  -> cikti/bk01-koyu.png (acik kumas), bk01-acik.png (koyu kumas)"""
import os, sys
from PIL import Image, ImageDraw
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
import uret as B
from uret import T, yay, yigin, tuval, kirp, hx, kalp

KREM = '#f3e6cf'


def desen(w, h, zemin, renk, tur):
    im = Image.new('RGBA', (w, h), hx(zemin) + (255,)); d = ImageDraw.Draw(im)
    if tur == 'nokta':
        a = 120
        for j, y in enumerate(range(a // 2, h, a)):
            for x in range(a // 2 + (a // 2 if j % 2 else 0), w, a): d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=renk)
    elif tur == 'cizgi':
        for x in range(0, w, 130): d.rectangle([x, 0, x + 50, h], fill=renk)
    elif tur == 'ekose':
        a = 150; yari = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dy = ImageDraw.Draw(yari)
        for x in range(0, w, a * 2): dy.rectangle([x, 0, x + a, h], fill=hx(renk) + (120,))
        im.alpha_composite(yari); yari = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dy = ImageDraw.Draw(yari)
        for y in range(0, h, a * 2): dy.rectangle([0, y, w, y + a], fill=hx(renk) + (120,))
        im.alpha_composite(yari)
    elif tur == 'baklava':
        a = 170
        for j, y in enumerate(range(0, h + a, a // 2)):
            for x in range((a // 2 if j % 2 else 0), w + a, a): d.polygon([(x, y - 48), (x + 48, y), (x, y + 48), (x - 48, y)], fill=renk)
    return im


def kitap(w, h, zemin, renk, tur, sirt, yon=1):
    """Yatay duran kitap: desenli kapak, sirt bantlari, diger uçta sayfa blogu."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 4, fill=255)
    im.paste(desen(w, h, zemin, renk, tur), (0, 0), m); d = ImageDraw.Draw(im)
    sw = int(w * 0.13)                                    # sirt
    d.rounded_rectangle([0, 0, sw + h // 4, h - 1], radius=h // 4, fill=sirt); d.rectangle([sw, 0, sw + h // 4, h - 1], fill=sirt)
    im.paste(desen(w, h, zemin, renk, tur).crop((sw + 1, 0, sw + h // 4 + 1, h)), (sw + 1, 0))
    for x in (int(sw * 0.3), int(sw * 0.62)): d.rectangle([x, 0, x + 22, h], fill=KREM)
    pw = int(w * 0.035); p0 = int(h * 0.16)               # sayfalar (acik uc)
    d.rounded_rectangle([w - int(w * 0.20), p0, w - pw, h - p0], radius=30, fill=KREM)
    d.rectangle([w - int(w * 0.20), p0, w - int(w * 0.12), h - p0], fill=KREM)
    for i in range(1, 5):
        y = p0 + (h - 2 * p0) * i // 5; d.line([w - int(w * 0.19), y, w - pw - 30, y], fill=hx(sirt) + (255,), width=7)
    # kapagin sayfa uzerindeki ust/alt kenari
    d.rectangle([w - int(w * 0.20), 0, w - int(w * 0.20) + 26, h], fill=sirt)
    return im if yon == 1 else im.transpose(Image.FLIP_LEFT_RIGHT)


def tasarim(v):
    y = dict(koyu='#2f4a3a', acik='#f6efe0')[v]; a = dict(koyu='#b5533c', acik='#f0a58f')[v]
    ust = kirp(yay('JUST ONE MORE', 'DMSerifDisplay-Regular.ttf', 470, 2600, y, ara=9))
    ks = [kitap(2500, 430, '#d98d7a', '#f3e6cf', 'nokta', '#8f3f30', 1), kitap(2950, 500, '#f3e6cf', '#55735c', 'ekose', '#2f4a3a', -1),
          kitap(2650, 450, '#dba63f', '#f3e6cf', 'baklava', '#8a5a14', 1), kitap(3150, 520, '#3f5f77', '#f3e6cf', 'cizgi', '#1f3347', -1)]
    ofs = [-170, 120, -60, 40]
    Wk = 3600; yg = Image.new('RGBA', (Wk, sum(k.height for k in ks) + 400), (0, 0, 0, 0))
    kp = kalp(330, hx(a)).rotate(-12, resample=Image.BICUBIC, expand=True); yy = 0
    yg.alpha_composite(kp, (Wk // 2 - 60, yy)); yy += kp.height - 40
    for k, o in zip(ks, ofs): yg.alpha_composite(k, ((Wk - k.width) // 2 + o, yy)); yy += k.height
    alt = T('CHAPTER', 'AbrilFatface-Regular.ttf', 3900, y, ara=3)
    el = T('book lover club', 'Sacramento-Regular.ttf', 1900, a)
    return tuval(yigin([(ust, 0), (kirp(yg), -330), (alt, 170), (el, 90)], maxw=4300, maxh=5300))


if __name__ == '__main__':
    os.makedirs(os.path.join(K, 'cikti'), exist_ok=True)
    for v in ('koyu', 'acik'):
        tasarim(v).save(os.path.join(K, 'cikti', f'bk01-{v}.png'))
