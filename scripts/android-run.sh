#!/usr/bin/env bash
# Runs every TapLab check on the booted emulator. Never fails the job:
# results are written to out/ and judged by scripts/report.py.
set -u
PKG="$1"
OUT=out
mkdir -p "$OUT/shots"

adb wait-for-device
echo "== Install $PKG"
if ! adb install -r -g app.apk > "$OUT/install.txt" 2>&1; then
  cat "$OUT/install.txt"
  exit 0
fi
cat "$OUT/install.txt"

echo "== Cold start time"
ACT=$(adb shell cmd package resolve-activity --brief "$PKG" | tail -n 1 | tr -d '\r')
adb shell am start -W -n "$ACT" > "$OUT/launch.txt" 2>&1
cat "$OUT/launch.txt"
sleep 3
adb exec-out screencap -p > "$OUT/shots/00-launch.png"
adb shell am force-stop "$PKG"

if [ -d "flows/$PKG" ]; then
  echo "== Scripted Maestro flows"
  maestro test "flows/$PKG" --format junit --output "$OUT/maestro.xml" > "$OUT/maestro.txt" 2>&1
  tail -n 20 "$OUT/maestro.txt"
  find . -maxdepth 3 -name '*.png' -not -path './out/*' -exec mv {} "$OUT/shots/" \; 2>/dev/null
  adb shell am force-stop "$PKG"
fi

echo "== Auto-explorer (no script needed)"
# Maestro's driver keeps the UiAutomation connection, which blocks uiautomator dump.
for d in dev.mobile.maestro.test dev.mobile.maestro; do adb shell am force-stop "$d" >/dev/null 2>&1; adb uninstall "$d" >/dev/null 2>&1; done
sleep 2
timeout 420 python3 scripts/crawler.py "$PKG" "$OUT" > "$OUT/crawler.log" 2>&1
tail -n 8 "$OUT/crawler.log"
adb shell am force-stop "$PKG"

echo "== Monkey: 800 random events"
adb shell monkey -p "$PKG" -s 42 --throttle 60 --pct-syskeys 0 --ignore-security-exceptions -v 800 > "$OUT/monkey.txt" 2>&1
grep -E "Events injected|// CRASH|NOT RESPONDING|Monkey finished" "$OUT/monkey.txt" | head -n 5

adb logcat -d -b crash > "$OUT/crash.txt" 2>&1
exit 0
