#!/usr/bin/env bash
# RustDesk kaynağına CanDesk değişikliklerini uygular.
# RustDesk kaynak ağacının kökünde çalıştırılır:   bash <candesk>/yama/uygula.sh
#
# Her değişiklikten sonra beklenen metin dosyada aranır; bulunamazsa betik durur.
# Böylece RustDesk'in yeni bir sürümünde satır değiştiyse sessizce "yamasız" derleme çıkmaz.
set -euo pipefail

AD="CanDesk"
SUNUCU="candesk.teknogretim.online"
ANAHTAR="6YUWxVzuW4aIlk/MmQWT4Bt7BBGsa42TwVp/MNkhC1A="   # sunucunun AÇIK anahtarı (gizli değil)

CANDESK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for d in libs/hbb_common/src/config.rs Cargo.toml libs/portable/Cargo.toml flutter/windows/runner/Runner.rc; do
  [ -f "$d" ] || { echo "HATA: $d yok. Betik RustDesk kaynak kökünde çalışmalı."; exit 1; }
done

# degistir <dosya> <sed ifadesi> <sonra dosyada bulunması gereken metin>
degistir() {
  sed -i -e "$2" "$1"
  grep -qF -- "$3" "$1" || { echo "YAMA TUTMADI: $1  (beklenen: $3)"; exit 1; }
  echo "  tamam  $1  ->  $3"
}

echo "== 1. Ad, sunucu ve anahtar (libs/hbb_common/src/config.rs) =="
C=libs/hbb_common/src/config.rs
degistir "$C" "s|pub static ref APP_NAME: RwLock<String> = RwLock::new(\"RustDesk\".to_owned());|pub static ref APP_NAME: RwLock<String> = RwLock::new(\"$AD\".to_owned());|" \
  "pub static ref APP_NAME: RwLock<String> = RwLock::new(\"$AD\".to_owned());"
degistir "$C" "s|pub const RENDEZVOUS_SERVERS: &\[&str\] = &\[\"rs-ny.rustdesk.com\"\];|pub const RENDEZVOUS_SERVERS: \&[\&str] = \&[\"$SUNUCU\"];|" \
  "pub const RENDEZVOUS_SERVERS: &[&str] = &[\"$SUNUCU\"];"
degistir "$C" "s|pub const RS_PUB_KEY: &str = \"OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=\";|pub const RS_PUB_KEY: \&str = \"$ANAHTAR\";|" \
  "pub const RS_PUB_KEY: &str = \"$ANAHTAR\";"
if grep -qE 'rs-ny\.rustdesk\.com|OeVuKk5nlHiXp' "$C"; then echo "HATA: $C içinde eski sunucu ya da anahtar kaldı."; exit 1; fi

echo "== 2. Dosya özellikleri (Windows'ta sağ tık > Özellikler) =="
for T in Cargo.toml libs/portable/Cargo.toml; do
  degistir "$T" "s|^ProductName = \"RustDesk\"|ProductName = \"$AD\"|" "ProductName = \"$AD\""
  degistir "$T" "s|^FileDescription = \"RustDesk Remote Desktop\"|FileDescription = \"$AD\"|" "FileDescription = \"$AD\""
  degistir "$T" "s|^OriginalFilename = \"rustdesk.exe\"|OriginalFilename = \"$AD.exe\"|" "OriginalFilename = \"$AD.exe\""
done
R=flutter/windows/runner/Runner.rc
degistir "$R" "s|VALUE \"FileDescription\", \"RustDesk Remote Desktop\"|VALUE \"FileDescription\", \"$AD\"|" "VALUE \"FileDescription\", \"$AD\""
degistir "$R" "s|VALUE \"InternalName\", \"rustdesk\"|VALUE \"InternalName\", \"$AD\"|" "VALUE \"InternalName\", \"$AD\""
degistir "$R" "s|VALUE \"OriginalFilename\", \"rustdesk.exe\"|VALUE \"OriginalFilename\", \"$AD.exe\"|" "VALUE \"OriginalFilename\", \"$AD.exe\""
degistir "$R" "s|VALUE \"ProductName\", \"RustDesk\"|VALUE \"ProductName\", \"$AD\"|" "VALUE \"ProductName\", \"$AD\""
# Bu derlemeyi RustDesk'in sahibi şirket yapmadı; şirket adı alanına onu yazmak yanıltıcı olur.
# Telif satırına (LegalCopyright) dokunulmaz: kod onların, lisans bildirimin kalmasını ister.
degistir "$R" "s|VALUE \"CompanyName\", \"Purslane Tech Pte. Ltd.\"|VALUE \"CompanyName\", \"$AD (unofficial RustDesk build)\"|" \
  "VALUE \"CompanyName\", \"$AD (unofficial RustDesk build)\""

echo "== 3. Simgeler =="
S="$CANDESK/simge"
kopyala() { [ -f "$1" ] || { echo "HATA: $1 yok"; exit 1; }; [ -f "$2" ] || { echo "HATA: hedef $2 yok (RustDesk yerleşimi değişmiş)"; exit 1; }; cp -f "$1" "$2"; echo "  tamam  $2"; }
kopyala "$S/icon.ico"        res/icon.ico
kopyala "$S/tray-icon.ico"   res/tray-icon.ico
kopyala "$S/icon.png"        res/icon.png
kopyala "$S/32x32.png"       res/32x32.png
kopyala "$S/64x64.png"       res/64x64.png
kopyala "$S/128x128.png"     res/128x128.png
kopyala "$S/128x128@2x.png"  "res/128x128@2x.png"
kopyala "$S/icon.ico"        flutter/windows/runner/resources/app_icon.ico
kopyala "$S/icon.svg"        flutter/assets/icon.svg

echo "== 4. macOS: uygulama adı, paket kimliği, simgeler =="
# Bu bölüm yalnız Mac derlemesinde kullanılan dosyalara dokunur; Windows derlemesini etkilemez.
# Paket kimliği (bundle identifier) macOS'un uygulamayı tanıdığı addır: izinler ona bağlanır.
# RustDesk'inkini (com.carriez.rustdesk) kullanmak, aynı Mac'te resmî RustDesk varsa ikisini
# karıştırır ve bu derlemeyi onlarınmış gibi gösterir. Program paket kimliğini çalışırken
# sistemden okur (src/platform/macos.rs: get_bundle_id, correct_app_name), sabit beklemez.
PAKET_KIMLIGI="online.teknogretim.candesk"
for d in flutter/macos/Runner/Configs/AppInfo.xcconfig flutter/macos/Runner.xcodeproj/project.pbxproj \
         flutter/macos/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme \
         flutter/macos/Runner/Base.lproj/MainMenu.xib build.py; do
  [ -f "$d" ] || { echo "HATA: $d yok (RustDesk yerleşimi değişmiş)."; exit 1; }
done

# Uygulamanın adı: çıkan paket CanDesk.app, içindeki program CanDesk olur. Program kendini
# /Applications/<ad>.app/Contents/MacOS/<ad> yolunda arar; ad ile paket adı aynı olmak zorunda.
degistir flutter/macos/Runner/Configs/AppInfo.xcconfig "s|^PRODUCT_NAME = RustDesk|PRODUCT_NAME = $AD|" "PRODUCT_NAME = $AD"

P=flutter/macos/Runner.xcodeproj/project.pbxproj
degistir "$P" "s|RustDesk\.app|$AD.app|g" "path = $AD.app;"
degistir "$P" "s|PRODUCT_BUNDLE_IDENTIFIER = com\.carriez\.rustdesk;|PRODUCT_BUNDLE_IDENTIFIER = $PAKET_KIMLIGI;|g" \
  "PRODUCT_BUNDLE_IDENTIFIER = $PAKET_KIMLIGI;"
if grep -qE 'RustDesk\.app|com\.carriez\.rustdesk' "$P"; then echo "HATA: $P içinde eski ad ya da paket kimliği kaldı."; exit 1; fi

degistir flutter/macos/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme \
  "s|BuildableName = \"RustDesk\.app\"|BuildableName = \"$AD.app\"|g" "BuildableName = \"$AD.app\""
# Arayüz dosyası Swift sınıflarını modül adıyla arar; modül adı uygulama adından türer.
degistir flutter/macos/Runner/Base.lproj/MainMenu.xib "s|customModule=\"RustDesk\"|customModule=\"$AD\"|g" "customModule=\"$AD\""
if grep -q 'customModule="RustDesk"' flutter/macos/Runner/Base.lproj/MainMenu.xib; then echo "HATA: MainMenu.xib içinde eski modül adı kaldı."; exit 1; fi
# build.py, arka plan hizmetini derlenen paketin içine kopyalar; paket adı değiştiği için yol da değişir.
degistir build.py "s|Products/Release/RustDesk\.app/Contents/MacOS/'|Products/Release/$AD.app/Contents/MacOS/'|" \
  "./build/macos/Build/Products/Release/$AD.app/Contents/MacOS/')"

kopyala "$S/mac/AppIcon.icns"            flutter/macos/Runner/AppIcon.icns
kopyala "$S/mac/mac-icon.png"            res/mac-icon.png
kopyala "$S/mac/mac-tray-dark-x2.png"    res/mac-tray-dark-x2.png
kopyala "$S/mac/mac-tray-light-x2.png"   res/mac-tray-light-x2.png

echo "== Bitti: $AD, sunucu $SUNUCU =="
