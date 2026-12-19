#!/usr/bin/env python3
"""Fotograf posteri sablonu (H1-FP01): siyah beyaz kumlu fotograf + ustte ve altta altin sikisik serif yazi.
  python3 uret.py --foto ornek.jpg                         -> cikti/fp01.png (CUSTOM TEXT / CUSTOM PHOTO yer tutuculu)
  python3 uret.py --foto musteri.jpg --ust "BIRTHDAY GIRL" --alt "EMMA IS 30" --cikti siparis.png
Tek surum her kumas renginde basilir (fotograf opak dikdortgen)."""
import os, sys, argparse
import numpy as np
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(K, '..', 'foto-seri2'))
from uret import T

W, H = 4500, 5400
ALTIN = '#c9a25c'
FX, FY, FW, FH = 150, 340, 4200, 4720        # fotograf kutusu
YH = 640                                      # yazi yuksekligi


def foto(yol):
    im = ImageOps.exif_transpose(Image.open(yol)).convert('L')
    im = ImageOps.fit(im, (FW, FH), Image.LANCZOS, centering=(0.5, 0.35))
    im = ImageOps.autocontrast(im, cutoff=1); im = ImageEnhance.Contrast(im).enhance(1.25)
    a = np.asarray(im).astype(np.int16)
    rng = np.random.default_rng(7)
    kum = rng.normal(0, 22, (FH // 3, FW // 3)).astype(np.float32)          # iri kum (eski fotokopi havasi)
    kum = np.asarray(Image.fromarray(kum).resize((FW, FH), Image.BICUBIC))
    a = np.clip(a * 0.86 + 14 + kum, 0, 255).astype(np.uint8)                # siyahlar tam siyah olmasin (mat baski)
    # kenarlar: hafif yipranmis
    m = np.full((FH, FW), 255, np.uint8); b = 46
    g = rng.random((FH // 6, FW // 6)).astype(np.float32); g = np.asarray(Image.fromarray(g).resize((FW, FH), Image.BICUBIC))
    yy, xx = np.mgrid[0:FH, 0:FW]; d = np.minimum.reduce([xx, yy, FW - 1 - xx, FH - 1 - yy]).astype(np.float32)
    m[(d < b) & (g > 0.35 + 0.6 * d / b)] = 0
    r = Image.merge('RGBA', [Image.fromarray(a)] * 3 + [Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.5))])
    return r


def yazi(t):
    y = T(t.upper(), 'PlayfairDisplay.ttf', 3000, ALTIN, ara=1, var='Bold')
    w = min(FW + 160, int(y.width * YH / y.height * 0.62))                    # dar ve uzun harfler
    return y.resize((max(w, 10), YH), Image.LANCZOS)


def tasarim(yol, ust='CUSTOM TEXT', alt='CUSTOM PHOTO'):
    C = Image.new('RGBA', (W, H), (0, 0, 0, 0)); C.alpha_composite(foto(yol), (FX, FY))
    O = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for t, y0 in ((ust, 0), (alt, H - YH)):
        if not t: continue
        y = yazi(t); C.alpha_composite(y, ((W - y.width) // 2, y0)); O.alpha_composite(y, ((W - y.width) // 2, y0))
    return C, O


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--foto', required=True); ap.add_argument('--ust', default='CUSTOM TEXT')
    ap.add_argument('--alt', default='CUSTOM PHOTO'); ap.add_argument('--cikti', default=os.path.join(K, 'cikti', 'fp01.png'))
    x = ap.parse_args(); os.makedirs(os.path.dirname(x.cikti) or '.', exist_ok=True)
    C, O = tasarim(x.foto, x.ust, x.alt); C.save(x.cikti); O.save(os.path.splitext(x.cikti)[0] + '.olcum.png')
