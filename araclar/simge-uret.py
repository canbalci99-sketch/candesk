"""CanDesk simgesini üretir: simge/ altındaki PNG ve ICO dosyaları.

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


def main() -> None:
    CIKTI.mkdir(exist_ok=True)
    buyuk = ciz()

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

    for d in sorted(CIKTI.iterdir()):
        print(f"{d.name:18} {d.stat().st_size:>7} bayt")


if __name__ == "__main__":
    main()
