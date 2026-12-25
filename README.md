# CanDesk

CanDesk, açık kaynak [RustDesk](https://github.com/rustdesk/rustdesk) uzak masaüstü programının
**gayriresmî**, yeniden adlandırılmış bir derlemesidir. RustDesk ekibiyle bir bağı yoktur; onlar
tarafından üretilmez, desteklenmez.

RustDesk 1.5.5 kaynağına göre farkı üç şeydir:

1. Programın adı `CanDesk`.
2. Varsayılan buluşma sunucusu `candesk.teknogretim.online`, sunucunun açık anahtarı gömülü.
   Kuran kişinin ayar yapması gerekmez.
3. Simge.

Başka hiçbir davranış değiştirilmedi. Gömülü ortak parola, gizli kurulum ya da görünmeden çalışma
yoktur: program saatin yanında simgesiyle durur, her bilgisayarın parolasını o bilgisayarın sahibi
belirler.

## Kaynak ve değişiklikler

- Temel: `rustdesk/rustdesk`, etiket `1.5.5` (commit `c8fcee54fa301850cbe22190e0c2dc38ba4f67bf`).
- Değişikliklerin tamamı: [`yama/uygula.sh`](yama/uygula.sh). Betik, RustDesk kaynağının üstüne
  çalıştırılır; her satırı ne değiştirdiğini yazar.
- Simge: [`simge/`](simge/), üretici betik [`araclar/simge-uret.py`](araclar/simge-uret.py).
- Derleme: [`.github/workflows/derle.yml`](.github/workflows/derle.yml). RustDesk'in kendi Windows
  x64 derleme adımlarıdır; yalnız yama adımı eklendi. Her derleme, uygulanan farkı
  `candesk-degisiklikler.patch` olarak çıktısına koyar.

Aynı sonucu elde etmek için: RustDesk'i yukarıdaki commit'ten alın, kökünde
`bash yama/uygula.sh` çalıştırın, RustDesk'in derleme yönergelerini izleyin.

## Lisans

RustDesk, GNU Affero General Public License 3.0 ile lisanslıdır; telif hakkı sahiplerine aittir.
Bu depodaki betikler ve derleme tarifi de aynı lisansla sunulur ([`LICENCE`](LICENCE)). Derleme
tarifindeki bazı fikirler [rdgen](https://github.com/bryangerlach/rdgen) (GPL-3.0) projesinden
esinlenmiştir.

CanDesk'i birine verdiğinizde bu deponun adresini de verin: lisans, programı alan herkesin
kaynağına ulaşabilmesini şart koşar.

---

**English:** CanDesk is an *unofficial*, renamed build of RustDesk 1.5.5 (AGPL-3.0). It is not
affiliated with or endorsed by the RustDesk authors. The only changes are the application name,
the default rendezvous server and its public key, and the icon; they are all in
[`yama/uygula.sh`](yama/uygula.sh).
