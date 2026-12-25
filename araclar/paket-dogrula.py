"""CanDesk kurulum dosyasını ÇALIŞTIRMADAN açar ve içini denetler.

Kullanım:
    python -I araclar/paket-dogrula.py CanDesk-1.5.5-x64.exe [--cikar KLASOR]

Tek dosyalık kurulum programı (RustDesk'in "portable packer"ı), asıl programın dosyalarını
brotli ile sıkıştırıp kendi içine gömer (biçim: libs/portable/generate.py ve bin_reader.rs).
Bu betik o gömülü paketi bulur, her dosyayı açar, MD5'ini karşılaştırır ve şunlara bakar:
  - başlatılacak dosya CanDesk.exe mi,
  - programın içinde bizim sunucu adresimiz ve açık anahtarımız var mı,
  - RustDesk'in genel sunucusu ve anahtarı kalmış mı (kalmamalı).

Gereken: pip install brotli
"""
import argparse
import hashlib
import io
import pathlib
import sys

import brotli

IMZA = b"rustdesk"
MD5_UZUNLUK = 32

BEKLENEN_BASLATICI = "candesk.exe"
OLMALI = {
    "sunucu adresi": b"candesk.teknogretim.online",
    "açık anahtar": b"6YUWxVzuW4aIlk/MmQWT4Bt7BBGsa42TwVp/MNkhC1A=",
}
OLMAMALI = {
    "RustDesk genel sunucusu": b"rs-ny.rustdesk.com",
    "RustDesk genel anahtarı": b"OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=",
}


def paketi_coz(veri: bytes, bas: int):
    """bas konumundaki paketi çözer; (dosyalar, başlatıcı) ya da None döner."""
    konum = bas + len(IMZA)
    dosyalar = []
    while True:
        if veri[konum:konum + len(IMZA)] == IMZA:
            konum += len(IMZA)
            break
        if konum + 4 > len(veri):
            return None
        yol_boyu = int.from_bytes(veri[konum:konum + 4], "big")
        konum += 4
        if not 0 < yol_boyu < 1024:
            return None
        try:
            yol = veri[konum:konum + yol_boyu].decode("utf-8")
        except UnicodeDecodeError:
            return None
        konum += yol_boyu
        boy = int.from_bytes(veri[konum:konum + 4], "big")
        konum += 4
        if konum + boy + MD5_UZUNLUK > len(veri):
            return None
        ham = veri[konum:konum + boy]
        konum += boy
        md5 = veri[konum:konum + MD5_UZUNLUK]
        konum += MD5_UZUNLUK
        dosyalar.append((yol, ham, md5))
    # Paketin sonunda başlatıcının yolu durur ama uzunluğu yazılı değildir; derlenmiş programda
    # hemen ardından başka metinler gelir. Başlatıcı paketteki dosyalardan biri olmak zorunda
    # olduğundan, kuyruğun başına uyan en uzun dosya yolu başlatıcıdır.
    kuyruk = veri[konum:konum + 1024]
    uyanlar = [yol for yol, _, _ in dosyalar if kuyruk.startswith(yol.encode("utf-8"))]
    if uyanlar:
        return dosyalar, max(uyanlar, key=len)
    son = 0
    while son < len(kuyruk) and 32 <= kuyruk[son] < 127:
        son += 1
    return dosyalar, "(pakette olmayan) " + kuyruk[:min(son, 80)].decode("ascii")


def paketi_bul(veri: bytes):
    """Dosyanın içinde geçerli biçimde çözülebilen ilk paketi bulur."""
    bas = -1
    while True:
        bas = veri.find(IMZA, bas + 1)
        if bas < 0:
            return None
        sonuc = paketi_coz(veri, bas)
        if sonuc and sonuc[0]:
            return sonuc


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("kurulum", type=pathlib.Path)
    ap.add_argument("--cikar", type=pathlib.Path, help="dosyaları bu klasöre yaz (çalıştırmaz)")
    a = ap.parse_args()

    veri = a.kurulum.read_bytes()
    print(f"{a.kurulum.name}: {len(veri):,} bayt, SHA-256 {hashlib.sha256(veri).hexdigest()}")
    sonuc = paketi_bul(veri)
    if not sonuc:
        print("HATA: dosyanın içinde paket bulunamadı")
        return 2
    dosyalar, baslatici = sonuc

    hatalar = []
    acik = {}
    for yol, ham, md5 in dosyalar:
        icerik = brotli.decompress(ham)
        if hashlib.md5(icerik).hexdigest().encode() != md5:
            hatalar.append(f"MD5 tutmuyor: {yol}")
        acik[yol.replace("\\", "/").removeprefix("./")] = icerik
    toplam = sum(len(v) for v in acik.values())
    print(f"paket: {len(acik)} dosya, açılmış boyut {toplam:,} bayt, başlatıcı {baslatici!r}")

    ad = baslatici.replace("\\", "/").removeprefix("./")
    if ad.lower() != BEKLENEN_BASLATICI:
        hatalar.append(f"başlatıcı {ad!r}, beklenen CanDesk.exe")
    if ad not in acik:
        hatalar.append(f"başlatıcı pakette yok: {ad}")

    # Sabitler Rust kitaplığının (librustdesk.dll) içindedir; yine de bütün dosyalara bakılır.
    for etiket, aranan in OLMALI.items():
        nerede = sorted(y for y, v in acik.items() if aranan in v)
        print(f"  {etiket:<26} {'VAR: ' + ', '.join(nerede) if nerede else 'YOK'}")
        if not nerede:
            hatalar.append(f"bulunamadı: {etiket}")
    for etiket, aranan in OLMAMALI.items():
        nerede = sorted(y for y, v in acik.items() if aranan in v)
        print(f"  {etiket:<26} {'KALMIŞ: ' + ', '.join(nerede) if nerede else 'yok (iyi)'}")
        if nerede:
            hatalar.append(f"kalmış: {etiket} ({', '.join(nerede)})")

    print("en büyük dosyalar:")
    for yol, v in sorted(acik.items(), key=lambda kv: -len(kv[1]))[:8]:
        print(f"  {len(v):>12,}  {yol}")

    if a.cikar:
        kok = a.cikar.resolve()
        for yol, v in acik.items():
            hedef = (kok / yol).resolve()
            if kok != hedef and kok not in hedef.parents:  # paket içindeki yol klasörün dışına çıkmasın
                hatalar.append(f"şüpheli yol, yazılmadı: {yol}")
                continue
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(v)
        print(f"dosyalar yazıldı: {kok}")

    if hatalar:
        print("SONUÇ: SORUN VAR")
        for h in hatalar:
            print("  -", h)
        return 1
    print("SONUÇ: denetimlerin hepsi geçti")
    return 0


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
