#!/usr/bin/env bash
# Runs every TapLab check on the booted emulator. Never fails the job:
# results go to out/ and are judged by scripts/report.py.
# Usage: android-run.sh <package> <mode: normal|dark|font|landscape>
set -u
PKG="$1"
MODE="${2:-normal}"
OUT=out
mkdir -p "$OUT/shots"
export MAESTRO_CLI_NO_ANALYTICS=1

adb wait-for-device
echo "== Install $PKG"
if ! adb install -r -g app.apk > "$OUT/install.txt" 2>&1; then
  cat "$OUT/install.txt"
  exit 0
fi
cat "$OUT/install.txt"

# Big log buffer so every activity start during the run is kept (for coverage)
adb logcat -G 16M >/dev/null 2>&1
adb logcat -c

echo "== Mode: $MODE"
case "$MODE" in
  dark)      adb shell cmd uimode night yes ;;
  font)      adb shell settings put system font_scale 1.3 ;;
  landscape) adb shell settings put system accelerometer_rotation 0
             adb shell settings put system user_rotation 1 ;;
esac
sleep 1

echo "== Cold start time"
ACT=$(adb shell cmd package resolve-activity --brief "$PKG" | tail -n 1 | tr -d '\r')
adb shell am start -W -n "$ACT" > "$OUT/launch.txt" 2>&1
cat "$OUT/launch.txt"
sleep 2
adb exec-out screencap -p > "$OUT/shots/00-launch.png"
adb shell am force-stop "$PKG"

if [ -d "flows/$PKG" ]; then
  echo "== Scripted Maestro flows"
  maestro test "flows/$PKG" --format junit --output "$OUT/maestro.xml" > "$OUT/maestro.txt" 2>&1
  tail -n 20 "$OUT/maestro.txt"
  # takeScreenshot files land in the working folder or Maestro's test output folder
  find . "$HOME/.maestro/tests" -name '*.png' -not -path './out/*' -not -name 'screenshot-*' -exec mv {} "$OUT/shots/" \; 2>/dev/null
  adb shell am force-stop "$PKG"
  # Maestro's driver holds the UiAutomation connection, which blocks uiautomator dump.
  for d in dev.mobile.maestro.test dev.mobile.maestro; do
    adb shell am force-stop "$d" >/dev/null 2>&1
    adb uninstall "$d" >/dev/null 2>&1
  done
fi

echo "== Auto-explorer (no script needed)"
timeout $(( ${CRAWL_SECONDS:-300} + 60 )) python3 scripts/crawler.py "$PKG" "$OUT" > "$OUT/crawler.log" 2>&1
tail -n 4 "$OUT/crawler.log"
adb shell am force-stop "$PKG"

echo "== Monkey: ${MONKEY_EVENTS:-800} random events"
adb shell monkey -p "$PKG" -s 42 --throttle 50 --pct-syskeys 0 --ignore-security-exceptions -v "${MONKEY_EVENTS:-800}" > "$OUT/monkey.txt" 2>&1
grep -E "Events injected|// CRASH|NOT RESPONDING" "$OUT/monkey.txt" | head -n 3

adb logcat -d -b crash > "$OUT/crash.txt" 2>&1
adb logcat -d -b main -b system | grep -E "START u0|Displayed " | grep -F "$PKG" > "$OUT/activities.log" 2>/dev/null
echo "== Activities opened: $(grep -oE "cmp=[^ }]+|Displayed [^:]+" "$OUT/activities.log" | sort -u | wc -l)"
exit 0
