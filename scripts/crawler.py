#!/usr/bin/env python3
"""TapLab auto-explorer for Android.

Needs no test script: opens the app, taps every clickable element and list row on
every reachable screen, types into text fields, screenshots each new screen, and
records crashes, ANRs and UI problems:
  - tap target smaller than 48dp           - clickable elements overlapping
  - text cut off ("…")                      - icon button with no label for screen readers

Usage: crawler.py <package> <out_dir>
Env:   CRAWL_ACTIONS (max taps, default 60), CRAWL_SECONDS (time limit, default 300)
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

PKG, OUT = sys.argv[1], sys.argv[2]
MAX_ACTIONS = int(os.environ.get("CRAWL_ACTIONS", "60"))
TIME_LIMIT = int(os.environ.get("CRAWL_SECONDS", "300"))
SETTLE = 0.8  # seconds to wait after a tap
SKIP = re.compile(r"log ?out|sign ?out|delete|remove|uninstall|buy|purchase|pay|subscribe|reset|erase", re.I)
SHOTS = os.path.join(OUT, "shots")
os.makedirs(SHOTS, exist_ok=True)


def adb(*args, timeout=30, binary=False):
    try:
        r = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
        return r.stdout if binary else r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return b"" if binary else ""


def parse(x):
    i, j = x.find("<hierarchy"), x.rfind("</hierarchy>")
    if i < 0 or j < i:
        return None
    try:
        return ET.fromstring(x[i:j + len("</hierarchy>")])
    except ET.ParseError:
        return None


FAST_DUMP = True
DUMP_FAILS = 0


def dump():
    """One adb call (dump straight to stdout); falls back to dump-to-file on old images."""
    global FAST_DUMP, DUMP_FAILS
    for _ in range(3):
        if FAST_DUMP:
            root = parse(adb("exec-out", "uiautomator", "dump", "/dev/tty", timeout=25))
            if root is not None:
                return root
            FAST_DUMP = False
        adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", timeout=25)
        root = parse(adb("exec-out", "cat", "/sdcard/ui.xml"))
        if root is not None:
            return root
        time.sleep(0.7)
    DUMP_FAILS += 1
    return None


def launch():
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(2)


def focus():
    m = re.search(r"mCurrentFocus=Window\{\S+ \S+ ([^/}\s]+)", adb("shell", "dumpsys", "window"))
    return m.group(1) if m else ""


def nodes(root):
    return list(root.iter("node"))


def bounds(n):
    v = [int(x) for x in re.findall(r"-?\d+", n.get("bounds", ""))]
    return v if len(v) == 4 and v[2] > v[0] and v[3] > v[1] else None


def label(n):
    return (n.get("text") or n.get("content-desc") or n.get("resource-id", "").split("/")[-1]
            or n.get("class", "").split(".")[-1])


def key(n):
    return "|".join(n.get(k, "") for k in ("resource-id", "text", "content-desc", "class"))


def signature(root):
    parts = set()
    for n in nodes(root):
        if n.get("package") != PKG:
            continue
        t = n.get("text", "")
        t = t if len(t) < 30 and not re.fullmatch(r"[\d\s.,:%-]*", t) else ""
        parts.add(n.get("class", "") + "#" + n.get("resource-id", "") + "#" + t)
    return hashlib.md5("\n".join(sorted(parts)).encode()).hexdigest()[:10]


def usable(n):
    return (n.get("enabled") == "true" and n.get("package") == PKG and bounds(n)
            and not SKIP.search(n.get("text", "") + " " + n.get("content-desc", "")))


def clickables(root):
    """Clickable views plus list rows (rows are often not marked clickable)."""
    out, seen, rows = [], set(), 0
    for n in nodes(root):
        if n.get("clickable") == "true" and usable(n):
            out.append(n)
            seen.add(id(n))
    for parent in root.iter("node"):
        is_list = re.search(r"ListView|RecyclerView|GridView|ScrollView|LazyColumn|LazyList", parent.get("class", ""))
        if not (is_list or parent.get("scrollable") == "true"):
            continue
        for child in list(parent)[:8]:
            if usable(child) and id(child) not in seen and rows < 12:
                out.append(child)
                seen.add(id(child))
                rows += 1
    return out


def has_text(n):
    return any((c.get("text") or c.get("content-desc")) for c in n.iter("node"))


def ui_issues(root, density):
    """Layout and accessibility checks on one screen."""
    dp = density / 160.0
    found = []
    real = [n for n in nodes(root) if n.get("clickable") == "true" and n.get("package") == PKG and bounds(n)]
    for n in real:
        x1, y1, x2, y2 = bounds(n)
        w, h = (x2 - x1) / dp, (y2 - y1) / dp
        if min(w, h) < 44:  # Android guideline is 48dp; 44 leaves room for rounding
            found.append(("Small tap target", n, f"{w:.0f}×{h:.0f} dp (guideline: 48×48 dp)"))
        if not has_text(n) and re.search(r"Image|Button|View$|FrameLayout", n.get("class", "")):
            found.append(("No label for screen readers", n, "icon/button has no text or contentDescription"))
    for i, a in enumerate(real):
        for b in real[i + 1:]:
            ax1, ay1, ax2, ay2 = bounds(a)
            bx1, by1, bx2, by2 = bounds(b)
            ix, iy = min(ax2, bx2) - max(ax1, bx1), min(ay2, by2) - max(ay1, by1)
            if ix <= 0 or iy <= 0:
                continue
            inside = (ax1 <= bx1 and ay1 <= by1 and ax2 >= bx2 and ay2 >= by2) or \
                     (bx1 <= ax1 and by1 <= ay1 and bx2 >= ax2 and by2 >= ay2)
            small = min((ax2 - ax1) * (ay2 - ay1), (bx2 - bx1) * (by2 - by1))
            if not inside and ix * iy > 0.3 * small:
                found.append(("Overlapping buttons", a, f"overlaps “{label(b)}”"))
    for n in nodes(root):
        t = n.get("text", "")
        if n.get("package") == PKG and t.endswith(("…", "...")) and "EditText" not in n.get("class", ""):
            found.append(("Text cut off", n, f"shows “{t[-40:]}”"))
    return found


def problem(root):
    text = " ".join(n.get("text", "") for n in nodes(root))
    if re.search(r"has stopped|keeps stopping", text):
        return "crash"
    if re.search(r"isn.t responding|not responding", text):
        return "anr"
    return None


def tap_node(n):
    x1, y1, x2, y2 = bounds(n)
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))


def dismiss(root):
    for n in nodes(root):
        if re.fullmatch(r"Close app|OK|Close", n.get("text", ""), re.I) and bounds(n):
            tap_node(n)
            time.sleep(1)
            return
    adb("shell", "input", "keyevent", "4")


def screenshot(name):
    with open(os.path.join(SHOTS, name), "wb") as f:
        f.write(adb("exec-out", "screencap", "-p", binary=True, timeout=30))


m = re.findall(r"density: (\d+)", adb("shell", "wm", "density"))
DENSITY = int(m[-1]) if m else 420

screens, tapped, crashes, anrs, trail, issues, seen_issues = {}, {}, [], [], [], [], set()
all_elements = set()
actions, stuck, last = 0, 0, "app launch"
crash_len = len(adb("logcat", "-b", "crash", "-d"))
start = time.time()
launch()

while actions < MAX_ACTIONS and stuck < 8 and time.time() - start < TIME_LIMIT:
    root = dump()
    if root is None:
        stuck += 1
        launch()
        continue

    issue = problem(root)
    if issue:
        name = f"problem-{len(crashes) + len(anrs) + 1:02d}.png"
        screenshot(name)
        (crashes if issue == "crash" else anrs).append({"after": last, "shot": name, "log": ""})
        dismiss(root)
        launch()
        continue

    if not any(n.get("package") == PKG for n in nodes(root)) and focus() != PKG:
        adb("shell", "input", "keyevent", "4")
        time.sleep(0.8)
        if focus() != PKG:
            launch()
        stuck += 1
        continue

    sig = signature(root)
    if sig not in screens:
        shot = f"screen-{len(screens) + 1:02d}.png"
        screenshot(shot)
        title = next((n.get("text") for n in nodes(root) if n.get("package") == PKG and n.get("text")), "")
        screens[sig] = {"shot": shot, "title": title[:40], "reached_by": last}
        for kind, n, detail in ui_issues(root, DENSITY):
            k = (kind, key(n))
            if k not in seen_issues and len(issues) < 60:
                seen_issues.add(k)
                issues.append({"type": kind, "element": label(n)[:40], "detail": detail, "shot": shot})

    done = tapped.setdefault(sig, set())
    found = clickables(root)
    all_elements.update((sig, key(n)) for n in found)
    todo = [n for n in found if key(n) not in done]
    if not todo:
        stuck += 1
        adb("shell", "input", "keyevent", "4")
        time.sleep(SETTLE)
        continue

    stuck = 0
    n = todo[0]
    done.add(key(n))
    last = label(n)
    tap_node(n)
    actions += 1
    trail.append(last)
    if "EditText" in n.get("class", ""):
        adb("shell", "input", "text", "test123")
        if "mInputShown=true" in adb("shell", "dumpsys", "input_method"):
            adb("shell", "input", "keyevent", "4")
    time.sleep(SETTLE)

    log = adb("logcat", "-b", "crash", "-d")
    if len(log) > crash_len:
        new, crash_len = log[crash_len:], len(log)
        if PKG in new:
            name = f"problem-{len(crashes) + len(anrs) + 1:02d}.png"
            screenshot(name)
            crashes.append({"after": last, "shot": name, "log": new[-3000:]})
            launch()

result = {"actions": actions, "seconds": round(time.time() - start), "screens": list(screens.values()),
          "crashes": crashes, "anrs": anrs, "issues": issues, "trail": trail,
          "elements_found": len(all_elements), "elements_tapped": sum(len(v) for v in tapped.values())}
with open(os.path.join(OUT, "crawler.json"), "w") as f:
    json.dump(result, f, indent=1)
print(f"dump failures: {DUMP_FAILS}, fast dump: {FAST_DUMP}")
print(f"Explored {len(screens)} screens with {actions} taps in {result['seconds']}s; "
      f"{len(crashes)} crashes, {len(anrs)} ANRs, {len(issues)} UI issues")
