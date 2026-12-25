#!/usr/bin/env bash
# Usage: take-shots.sh <out-dir>. Boots a simulator, then plays the first case in EN and TR.
set -uo pipefail
OUT="$1"; FLOW="$PWD/.maestro/ios-store.yaml"; mkdir -p "$OUT"
export MAESTRO_CLI_NO_ANALYTICS=1 MAESTRO_DRIVER_STARTUP_TIMEOUT=240000 PATH="$PATH:$HOME/.maestro/bin"
command -v maestro >/dev/null || (curl -fsSL "https://get.maestro.mobile.dev" | bash) >/dev/null 2>&1
java -version 2>&1 | head -1; maestro --version
W=$(mktemp -d); curl -fsSL "$APP_URL" | tar -xz -C "$W"
APP=$(find "$W" -maxdepth 2 -name '*.app' | head -1)
UDID=$(xcrun simctl list devices available | grep -E "iPhone 1[67] Pro Max" | tail -1 | grep -oE "[0-9A-F-]{36}")
xcrun simctl list devices available | grep "$UDID"
fail=0
for lang in en tr; do
  if [ $lang = tr ]; then
    set -- -e "CASES=Vaka arşivini aç" -e "CASE=Kayıp 11 Dakika" -e "START=İncelemeyi başlat" -e "DISPATCH=Görev Mesajı" -e "TICKET=Bakım Talebi" -e "EVENT=Bakım Modu Olayı" -e "FLIGHT=Uçuş Kaydı" -e "DESK=Delil Masası" -e "TIMELINE=Zaman Çizelgesi" -e "DOWN=aşağı taşı" -e "UP=yukarı taşı" -e "CHECK=Sırayı kontrol et" -e "RETURN=Delil masasına dön" -e "PREPARE=Raporu hazırla" -e "HYPOTHESIS=Planlı bakım modu" -e "SUBMIT=Raporu gönder" -e "CLOSED=DOSYA KAPANDI" -e "HINT=İpucu" -e "SETTINGS=Ayarlar"
    region=tr_TR
  else
    set -- -e "CASES=Open case archive" -e "CASE=The Missing 11 Minutes" -e "START=Start investigation" -e "DISPATCH=Dispatch Message" -e "TICKET=Maintenance Request" -e "EVENT=Maintenance Mode Event" -e "FLIGHT=Flight Log" -e "DESK=Evidence Desk" -e "TIMELINE=Timeline" -e "DOWN=move down" -e "UP=move up" -e "CHECK=Check order" -e "RETURN=Return to evidence desk" -e "PREPARE=Prepare report" -e "HYPOTHESIS=Scheduled maintenance mode" -e "SUBMIT=Submit report" -e "CLOSED=CASE CLOSED" -e "HINT=Hint" -e "SETTINGS=Settings"
    region=en_US
  fi
  xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b >/dev/null
  xcrun simctl spawn "$UDID" defaults write -g AppleLanguages -array $lang
  xcrun simctl spawn "$UDID" defaults write -g AppleLocale -string $region
  xcrun simctl shutdown "$UDID"; xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b >/dev/null
  xcrun simctl status_bar "$UDID" override --time 9:41 --batteryState charged --batteryLevel 100 --wifiBars 3 --cellularBars 4
  xcrun simctl install "$UDID" "$APP"
  mkdir -p "$OUT/$lang"; ( cd "$OUT/$lang" && maestro --device "$UDID" test "$@" --debug-output "$OUT/$lang/debug" "$FLOW" ) || fail=1
  xcrun simctl io "$UDID" screenshot "$OUT/$lang/zz-final.png"
  xcrun simctl shutdown "$UDID"
done
find "$OUT" -name '*.png'
exit $fail
