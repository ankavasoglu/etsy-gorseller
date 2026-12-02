"""Dynamic Mockups ile ilan gorseli uretir.

tisort/dm/istek.json icindeki her kayit icin: tasarimi kirpar (istenirse tek renge cevirir),
repoya koyar, Dynamic Mockups Render API'sini cagirir ve sonucu tisort/dm/cikti/ altina indirir.
Anahtar DYNAMIC_MOCKUPS_API_KEY ortam degiskeninden okunur, hicbir yere yazilmaz.
"""
import json, os, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
from PIL import Image

KOK = Path(__file__).resolve().parents[1]
DM = KOK / "dm"
API = "https://app.dynamicmockups.com/api/v1"
KEY = os.environ.get("DYNAMIC_MOCKUPS_API_KEY", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "")


def api(method, yol, govde=None):
    veri = json.dumps(govde).encode() if govde is not None else None
    req = urllib.request.Request(API + yol, data=veri, method=method, headers={
        "x-api-key": KEY, "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, {"hata": e.read().decode()[:1000]}


def hazirla(tasarim, tek_renk):
    """Seffaf kenarlari kirpar; tek_renk verilirse butun pikselleri o renge boyar."""
    ad = Path(tasarim).stem + ("-" + tek_renk.lstrip("#") if tek_renk else "") + ".png"
    hedef = DM / "hazir" / ad
    if hedef.exists():
        return hedef
    im = Image.open(KOK / "tasarimlar" / tasarim).convert("RGBA")
    kutu = im.getchannel("A").getbbox()
    if kutu:
        im = im.crop(kutu)
    if tek_renk:
        r, g, b = (int(tek_renk.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        duz = Image.new("RGBA", im.size, (r, g, b, 255))
        duz.putalpha(im.getchannel("A"))
        im = duz
    if im.width > 2400:
        im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    im.save(hedef, optimize=True)
    return hedef


def git(*a):
    return subprocess.run(["git", *a], cwd=KOK.parent, capture_output=True, text=True)


def main():
    if not KEY:
        sys.exit("DYNAMIC_MOCKUPS_API_KEY tanimli degil")
    istek = json.loads((DM / "istek.json").read_text())
    sablonlar = json.loads((DM / "sablonlar.json").read_text())
    (DM / "bilgi").mkdir(parents=True, exist_ok=True)
    (DM / "cikti").mkdir(parents=True, exist_ok=True)

    # 1) sablon bilgileri (smart object kimlikleri) - gizli veri icermez
    for ad, s in sablonlar.items():
        if ad.startswith("_"):
            continue
        kod, cevap = api("GET", "/mockup/" + s["mockup_uuid"])
        (DM / "bilgi" / (ad + ".json")).write_text(json.dumps(cevap, indent=1, ensure_ascii=False))
        print("sablon", ad, kod)
        # kimlikleri sablondan oku: baski alani = "Print Area ...", renk = tum urun (product_all_over)
        for so in (cevap.get("data") or {}).get("smart_objects", []):
            if so.get("kind") == "product_all_over":
                s["renk_so"] = so["uuid"]
            elif "tasarim_so_bulundu" not in s:
                s["tasarim_so"] = so["uuid"]
                s["tasarim_so_bulundu"] = True

    # 2) tasarimlari hazirla ve repoya gonder (API herkese acik URL istiyor)
    for k in istek["gorseller"]:
        k["_dosya"] = hazirla(k["tasarim"], k.get("tek_renk"))
    git("config", "user.name", "gorsel-bot")
    git("config", "user.email", "gorsel-bot@users.noreply.github.com")
    git("add", "-A", "tisort/dm")
    if git("diff", "--cached", "--quiet").returncode:
        git("commit", "-m", "DM: hazir tasarimlar")
        for _ in range(3):
            git("pull", "--rebase", "-q", "origin", "main")
            if git("push").returncode == 0:
                break
            time.sleep(5)
    sha = git("rev-parse", "HEAD").stdout.strip()
    time.sleep(8)

    # 3) render
    rapor = []
    for k in istek["gorseller"]:
        s = sablonlar[k["sablon"]]
        url = "https://raw.githubusercontent.com/%s/%s/tisort/dm/hazir/%s" % (REPO, sha, k["_dosya"].name)
        tasarim_so = {"uuid": s["tasarim_so"], "asset": {"url": url}}
        if s.get("print_area_preset_uuid"):
            tasarim_so["print_area_preset_uuid"] = s["print_area_preset_uuid"]
        nesneler = [tasarim_so]
        if s.get("renk_so") and k.get("renk"):
            nesneler.append({"uuid": s["renk_so"], "color": k["renk"]})
        govde = {"mockup_uuid": s["mockup_uuid"], "smart_objects": nesneler,
                 "export_label": k["cikti"], "export_options": {"image_format": "jpg", "image_size": 2000}}
        kod, cevap = api("POST", "/renders", govde)
        yol = (cevap.get("data") or {}).get("export_path")
        if kod == 200 and yol:
            hedef = DM / "cikti" / (k["cikti"] + ".jpg")
            hedef.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(yol, hedef)
            rapor.append("OK   " + k["cikti"])
        else:
            rapor.append("HATA %s %s %s" % (k["cikti"], kod, json.dumps(cevap)[:400]))
        print(rapor[-1])
    (DM / "rapor.txt").write_text("\n".join(rapor) + "\n")
    (DM / "istek.json").unlink()


if __name__ == "__main__":
    main()
