#!/usr/bin/env python3
"""TapLab auto-explorer for Android.

Needs no test script: it opens the app, taps every clickable element on every
screen it can reach, types into text fields, screenshots each new screen, and
records crashes and ANRs ("app not responding").

Usage: crawler.py <package> <out_dir>      (env CRAWL_ACTIONS = max taps, default 60)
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
TIME_LIMIT = 360  # seconds
SKIP = re.compile(r"log ?out|sign ?out|delete|remove|uninstall|buy|purchase|pay|subscribe|reset|erase", re.I)
SHOTS = os.path.join(OUT, "shots")
os.makedirs(SHOTS, exist_ok=True)


def adb(*args, timeout=30, binary=False):
    try:
        r = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
        return r.stdout if binary else r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return b"" if binary else ""


def launch():
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(2.5)


DUMP_FAILS = 0


def dump():
    global DUMP_FAILS
    for _ in range(3):
        adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", timeout=25)
        x = adb("exec-out", "cat", "/sdcard/ui.xml")
        i, j = x.find("<hierarchy"), x.rfind("</hierarchy>")
        if i >= 0 and j > i:
            try:
                return ET.fromstring(x[i:j + len("</hierarchy>")])
            except ET.ParseError:
                pass
        time.sleep(1)
    DUMP_FAILS += 1
    if DUMP_FAILS <= 2:
        print("uiautomator dump failed:", adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", timeout=25).strip()[:200])
    return None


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
    """Buttons and other clickable views, plus rows of lists (ListView/RecyclerView
    rows are often not marked clickable because the list handles the tap)."""
    out, seen, rows = [], set(), 0
    for n in nodes(root):
        if n.get("clickable") == "true" and usable(n) and id(n) not in seen:
            out.append(n)
            seen.add(id(n))
    for parent in root.iter("node"):
        is_list = re.search(r"ListView|RecyclerView|GridView|ScrollView|LazyColumn|LazyList", parent.get("class", ""))
        if not (is_list or parent.get("scrollable") == "true"):
            continue
        for child in list(parent)[:8]:  # first rows only, to keep exploring broad
            if usable(child) and id(child) not in seen and rows < 12:
                out.append(child)
                seen.add(id(child))
                rows += 1
    return out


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


screens, tapped, crashes, anrs, trail = {}, {}, [], [], []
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

    if focus() != PKG and not any(n.get("package") == PKG for n in nodes(root)):
        adb("shell", "input", "keyevent", "4")
        time.sleep(1)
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

    done = tapped.setdefault(sig, set())
    if len(screens) == 1 and not tapped.get("_logged"):
        tapped["_logged"] = True
        print(f"first screen: {len(nodes(root))} nodes, {len(clickables(root))} tappable, focus={focus()}")
    todo = [n for n in clickables(root) if key(n) not in done]
    if not todo:
        stuck += 1
        adb("shell", "input", "keyevent", "4")  # back to the previous screen
        time.sleep(1.2)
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
            adb("shell", "input", "keyevent", "4")  # hide keyboard
    time.sleep(1.2)

    log = adb("logcat", "-b", "crash", "-d")
    if len(log) > crash_len:
        new, crash_len = log[crash_len:], len(log)
        if PKG in new:
            name = f"problem-{len(crashes) + len(anrs) + 1:02d}.png"
            screenshot(name)
            crashes.append({"after": last, "shot": name, "log": new[-3000:]})
            launch()

result = {
    "actions": actions,
    "seconds": round(time.time() - start),
    "screens": list(screens.values()),
    "crashes": crashes,
    "anrs": anrs,
    "trail": trail,
}
with open(os.path.join(OUT, "crawler.json"), "w") as f:
    json.dump(result, f, indent=1)
print(f"dump failures: {DUMP_FAILS}")
print(f"Explored {len(screens)} screens with {actions} taps; {len(crashes)} crashes, {len(anrs)} ANRs")
