"""CanDesk simgesini üretir: simge/ altındaki PNG ve ICO dosyaları, simge/mac/ altındaki macOS dosyaları.

Biçim simge/icon.svg ile aynı geometridir (256 birimlik kare):
  - yeşil yuvarlak köşeli kare (yarıçap 58)
  - merkez (128,128), yarıçap 70, kalınlık 30 beyaz "C" yayı, sağa açık (±45°), yuvarlak uçlu
  - ortada 64×44 beyaz ekran dikdörtgeni (yarıçap 8)

Kullanım:  python araclar/simge-uret.py
"""
from pathlib import Path
import math

from PIL import Image, ImageDraw

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "simge"
YESIL = (14, 159, 110, 255)   # #0E9F6E
BEYAZ = (255, 255, 255, 255)
BIRIM = 256
OLCEK = 8                      # 2048 px'te çiz, sonra küçült (kenar yumuşatma)


def ciz() -> Image.Image:
    n = BIRIM * OLCEK
    resim = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(resim)

    def o(v: float) -> float:
        return v * OLCEK

    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=o(58), fill=YESIL)

    mx, my, r, kalin = 128, 128, 70, 30
    kutu = [o(mx - r - kalin / 2), o(my - r - kalin / 2), o(mx + r + kalin / 2), o(my + r + kalin / 2)]
    # PIL açıları saat 3'ten saat yönünde ölçer: 45° → 315° sol taraftan dolaşan 270°'lik yay.
    d.arc(kutu, start=45, end=315, fill=BEYAZ, width=int(o(kalin)))
    for aci in (45, 315):  # yuvarlak uçlar
        ux = mx + r * math.cos(math.radians(aci))
        uy = my + r * math.sin(math.radians(aci))
        d.ellipse([o(ux - kalin / 2), o(uy - kalin / 2), o(ux + kalin / 2), o(uy + kalin / 2)], fill=BEYAZ)

    d.rounded_rectangle([o(96), o(106), o(160), o(150)], radius=o(8), fill=BEYAZ)
    return resim


def ciz_tepsi(renk: tuple[int, int, int, int], kenar: int, bosluk: int) -> Image.Image:
    """macOS menü çubuğu simgesi: zeminsiz, tek renk "C" yayı ve ekran dikdörtgeni.

    macOS bu resmi "şablon" olarak kullanır: yalnız saydamlığa bakar, rengi açık/koyu
    menü çubuğuna göre kendi verir. O yüzden yeşil kare yok, yalnız biçim var.
    """
    mx, my, r, kalin = 128, 128, 70, 30
    yari = r + kalin / 2                       # biçimin merkezden en uzak noktası (85 birim)
    n = 1024
    resim = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(resim)
    k = n / (2 * yari)                         # biçim tuvali tam doldursun

    def o(v: float, merkez: float) -> float:
        return (v - merkez + yari) * k

    d.arc([o(mx - yari, mx), o(my - yari, my), o(mx + yari, mx), o(my + yari, my)], start=45, end=315,
          fill=renk, width=int(kalin * k))
    for aci in (45, 315):
        ux = mx + r * math.cos(math.radians(aci))
        uy = my + r * math.sin(math.radians(aci))
        d.ellipse([o(ux - kalin / 2, mx), o(uy - kalin / 2, my), o(ux + kalin / 2, mx), o(uy + kalin / 2, my)], fill=renk)
    d.rounded_rectangle([o(96, mx), o(106, my), o(160, mx), o(150, my)], radius=8 * k, fill=renk)

    ic = kenar - 2 * bosluk
    tuval = Image.new("RGBA", (kenar, kenar), (0, 0, 0, 0))
    tuval.alpha_composite(resim.resize((ic, ic), Image.Resampling.LANCZOS), (bosluk, bosluk))
    return tuval


def mac_uret(buyuk: Image.Image) -> None:
    """macOS dosyaları: simge/mac/ altına uygulama simgesi (.icns, .png) ve menü çubuğu simgeleri."""
    hedef = CIKTI / "mac"
    hedef.mkdir(exist_ok=True)

    # Apple'ın ölçüsü: 1024'lük tuvalde biçim 824 piksel, dört yanda 100 piksel boşluk.
    # Boşluksuz simge Dock'ta diğerlerinden iri durur.
    tuval = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    tuval.alpha_composite(buyuk.resize((824, 824), Image.Resampling.LANCZOS), (100, 100))
    tuval.save(hedef / "mac-icon.png")
    # .icns içindeki her boy ayrı küçültülür (Pillow kendi küçültmesini yapmasın diye elden verilir).
    boylar = [512, 256, 128, 64, 32]
    tuval.save(hedef / "AppIcon.icns", format="ICNS",
               append_images=[tuval.resize((b, b), Image.Resampling.LANCZOS) for b in boylar])

    # RustDesk'in dosyalarıyla aynı ölçüler: koyu 60×60 (48'lik biçim), açık 48×48 (boşluksuz).
    ciz_tepsi((26, 26, 26, 255), kenar=60, bosluk=6).save(hedef / "mac-tray-dark-x2.png")
    ciz_tepsi(BEYAZ, kenar=48, bosluk=0).save(hedef / "mac-tray-light-x2.png")


def main() -> None:
    CIKTI.mkdir(exist_ok=True)
    buyuk = ciz()
    mac_uret(buyuk)

    def boy(px: int) -> Image.Image:
        return buyuk.resize((px, px), Image.Resampling.LANCZOS)

    boy(512).save(CIKTI / "icon.png")
    boy(32).save(CIKTI / "32x32.png")
    boy(64).save(CIKTI / "64x64.png")
    boy(128).save(CIKTI / "128x128.png")
    boy(256).save(CIKTI / "128x128@2x.png")

    # Windows'un %100-200 ölçekte istediği bütün boylar: anlık yeniden ölçekleme olmasın.
    boylar = [256, 128, 96, 64, 48, 40, 32, 24, 20, 16]
    kareler = [boy(b) for b in boylar]
    kareler[0].save(CIKTI / "icon.ico", format="ICO", sizes=[(b, b) for b in boylar], append_images=kareler[1:])
    # Tepsi simgesi tek 32×32: kabuk en büyük girdiyi alıp küçültüyor, 256'lık girdi tırtıklı çıkar.
    boy(32).save(CIKTI / "tray-icon.ico", format="ICO", sizes=[(32, 32)])

    for d in sorted(p for p in CIKTI.rglob("*") if p.is_file()):
        print(f"{d.relative_to(CIKTI).as_posix():26} {d.stat().st_size:>7} bayt")


if __name__ == "__main__":
    main()
