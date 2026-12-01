#!/usr/bin/env python3
"""Builds the results for one run from all device artifacts.

Usage: report.py <artifacts_dir> <site_dir>
Writes <site_dir>/results.json (read by the TapLab web app), README.md (readable on
GitHub) and screenshots; adds a summary table to $GITHUB_STEP_SUMMARY when set.
Env: RUN_ID, RUN_URL, SETTINGS (JSON from the plan job).
"""
import glob
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
ANDROID = {26: "8.0", 27: "8.1", 28: "9", 29: "10", 30: "11", 31: "12", 32: "12L", 33: "13", 34: "14", 35: "15"}
MODES = {"normal": "Normal", "dark": "Dark mode", "font": "Large font", "landscape": "Landscape", "large-text": "Large text"}


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def flows(d):
    x = read(f"{d}/maestro.xml")
    if not x:
        return None
    t, f = re.search(r'tests="(\d+)"', x), re.search(r'failures="(\d+)"', x)
    fails = re.findall(r'<testcase[^>]*name="([^"]*)"[^>]*>\s*<failure[^>]*message="([^"]*)"', x)
    return {"total": int(t.group(1)) if t else 0, "failed": int(f.group(1)) if f else 0,
            "failures": [{"flow": a, "message": b[:300]} for a, b in fails]}


LIB = ("androidx.", "com.google.", "com.facebook.", "leakcanary.", "com.squareup.", "com.android.",
       "dev.mobile.maestro", "com.razorpay.", "com.stripe.", "io.flutter.plugins.")
declared_all, opened_all = [], set()


def opened_activities(d, pkg):
    found = set()
    for m in re.finditer(r"(?:cmp=|Displayed )([\w.]+)/([\w.$]+)", read(f"{d}/activities.log")):
        if m.group(1) != pkg:
            continue
        name = m.group(2)
        found.add(pkg + name if name.startswith(".") else name)
    return found


devices, problems, ui = [], [], {}
for d in sorted(glob.glob(os.path.join(src, "*"))):
    cfg = json.loads(read(f"{d}/config.json") or "{}")
    if not cfg:
        continue
    slug = os.path.basename(d)
    r = {"id": cfg.get("id", slug), "platform": cfg["platform"], "name": cfg.get("name", slug),
         "mode": MODES.get(cfg.get("mode", "normal"), cfg.get("mode", "")), "package": cfg.get("package"),
         "app": cfg.get("app"), "version": cfg.get("version"), "flows": flows(d), "start_ms": None,
         "screens": None, "taps": None, "monkey": None, "crashes": 0, "anrs": 0, "ui_issues": 0}
    crawl = json.loads(read(f"{d}/crawler.json") or "{}")
    if cfg["platform"] == "Android":
        api = int(cfg.get("api", 0))
        r["os"] = f"Android {ANDROID.get(api, api)}"
        r["api"] = api
        r["installed"] = "Success" in read(f"{d}/install.txt")
        if not r["installed"]:
            problems.append({"device": r["id"], "kind": "Install failed", "where": "adb install",
                             "log": read(f"{d}/install.txt")[-1500:], "shot": None})
        m = re.search(r"TotalTime: (\d+)", read(f"{d}/launch.txt"))
        r["start_ms"] = int(m.group(1)) if m else None
        declared = [x.strip() for x in read(f"{d}/activities_all.txt").splitlines() if x.strip()]
        if declared and not declared_all:
            declared_all.extend(declared)
        opened = opened_activities(d, cfg.get("package"))
        opened_all.update(opened)
        r["activities_opened"] = len([a for a in opened if not a.startswith(LIB)])
        mk = read(f"{d}/monkey.txt")
        ev = re.search(r"Events injected: (\d+)", mk)
        if "// CRASH" in mk:
            r["monkey"] = "crash"
            problems.append({"device": r["id"], "kind": "Crash", "where": "Random-tap test (monkey)",
                             "log": mk[mk.find("// CRASH"):][:2500], "shot": None})
        elif "NOT RESPONDING" in mk:
            r["monkey"] = "anr"
            problems.append({"device": r["id"], "kind": "Freeze (ANR)", "where": "Random-tap test (monkey)",
                             "log": "", "shot": None})
        elif ev:
            r["monkey"] = f"ok:{ev.group(1)}"
    else:
        r["os"] = cfg.get("os", "iOS")
        r["installed"] = bool(cfg.get("installed"))

    shots = sorted(glob.glob(f"{d}/shots/*.png"))
    if shots:
        os.makedirs(f"{dst}/{slug}", exist_ok=True)
        for s in shots[:30]:
            shutil.copy(s, f"{dst}/{slug}/")
    r["shots"] = [f"{slug}/{os.path.basename(s)}" for s in shots[:30]]
    shot_path = lambda name: f"{slug}/{name}" if name else None

    if crawl:
        r["screens"], r["taps"] = len(crawl.get("screens", [])), crawl.get("actions", 0)
        for c in crawl.get("crashes", []):
            problems.append({"device": r["id"], "kind": "Crash", "where": f"Auto-explorer, after tapping “{c['after']}”",
                             "log": c.get("log", ""), "shot": shot_path(c.get("shot"))})
        for c in crawl.get("anrs", []):
            problems.append({"device": r["id"], "kind": "Freeze (ANR)", "where": f"Auto-explorer, after tapping “{c['after']}”",
                             "log": "", "shot": shot_path(c.get("shot"))})
        r["crashes"], r["anrs"] = len(crawl.get("crashes", [])), len(crawl.get("anrs", []))
        r["ui_issues"] = len(crawl.get("issues", []))
        r["elements_found"], r["elements_tapped"] = crawl.get("elements_found"), crawl.get("elements_tapped")
        for i in crawl.get("issues", []):
            k = (i["type"], i["element"])
            g = ui.setdefault(k, {"type": i["type"], "element": i["element"], "detail": i["detail"],
                                  "devices": [], "shot": shot_path(i.get("shot"))})
            if r["id"] not in g["devices"]:
                g["devices"].append(r["id"])
    if r["flows"]:
        for fl in r["flows"]["failures"] or ([{"flow": "flow", "message": "failed"}] if r["flows"]["failed"] else []):
            problems.append({"device": r["id"], "kind": "Scripted test failed", "where": fl["flow"],
                             "log": fl["message"], "shot": None})
    r["passed"] = (r["installed"] and r["crashes"] == 0 and r["anrs"] == 0
                   and (r["platform"] != "Android" or (r["monkey"] or "").startswith("ok"))
                   and (r["flows"] is None or r["flows"]["failed"] == 0)
                   and (r["platform"] == "Android" or r["flows"] is not None))
    devices.append(r)

devices.sort(key=lambda r: (r["platform"] != "Android", r.get("api", 0), r["name"]))
settings = json.loads(os.environ.get("SETTINGS") or "{}")
app = next((r for r in devices if r["platform"] == "Android" and r.get("package")), {})
app_acts = [a for a in declared_all if not a.startswith(LIB)]
pkg_name = app.get("package") or ""
short = lambda a: a[len(pkg_name):] if pkg_name and a.startswith(pkg_name + ".") else a
hit = [a for a in app_acts if a in opened_all]
andr = [r for r in devices if r["platform"] == "Android"]
coverage = {
    "activities_total": len(app_acts),
    "activities_opened": len(hit),
    "percent": round(100 * len(hit) / len(app_acts)) if app_acts else None,
    "opened": [short(a) for a in hit],
    "not_opened": [short(a) for a in app_acts if a not in opened_all],
    "screens_discovered": max([r["screens"] or 0 for r in andr] or [0]),
    "elements_found": max([r.get("elements_found") or 0 for r in andr] or [0]),
    "elements_tapped": max([r.get("elements_tapped") or 0 for r in andr] or [0]),
}
result = {
    "run_id": os.environ.get("RUN_ID", ""),
    "run_url": os.environ.get("RUN_URL", ""),
    "finished": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "settings": settings,
    "app": {"package": app.get("package"), "name": app.get("app"), "version": app.get("version")},
    "summary": {"devices": len(devices), "passed": sum(r["passed"] for r in devices),
                "problems": len(problems), "ui_issues": len(ui), "coverage": coverage["percent"]},
    "devices": devices,
    "problems": problems,
    "ui_issues": sorted(ui.values(), key=lambda g: (-len(g["devices"]), g["type"])),
    "coverage": coverage,
}
with open(f"{dst}/results.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=1, ensure_ascii=False)

# Plain README for reading on GitHub
names = {r["id"]: f"{r['name']} · {r['os']} · {r['mode']}" for r in devices}
md = ["# TapLab results", "",
      f"**{result['summary']['passed']} of {len(devices)} devices passed** · {len(problems)} problem(s) · "
      f"{len(ui)} UI issue(s) · App: `{app.get('package') or '—'}`", "",
      f"[Workflow run]({result['run_url']})", "",
      "| Result | Device | OS | Mode | Cold start | Screens | Taps | Crashes | UI issues | Scripted |",
      "|---|---|---|---|---:|---:|---:|---:|---:|---|"]
for r in devices:
    fl = r["flows"]
    md.append(f"| {'✅' if r['passed'] else '❌'} | {r['name']} | {r['os']} | {r['mode']} | "
              f"{r['start_ms'] or '—'} | {r['screens'] if r['screens'] is not None else '—'} | "
              f"{r['taps'] if r['taps'] is not None else '—'} | {r['crashes'] + (r['monkey'] == 'crash')} | "
              f"{r['ui_issues']} | {'—' if not fl else ('✅' if fl['failed'] == 0 else '❌')} |")
md += ["", "## Problems", ""] + (["None 🎉"] if not problems else [])
for p in problems:
    md += [f"### {p['kind']} — {names.get(p['device'], p['device'])}", p["where"], ""]
    if p["shot"]:
        md += [f'<img src="{p["shot"]}" width="180">', ""]
    if p["log"].strip():
        md += ["```", p["log"].strip()[:2000], "```", ""]
if coverage["activities_total"]:
    md += ["", "## Coverage", "",
           f"**{coverage['percent']}% of screens (activities) opened** — {coverage['activities_opened']} of {coverage['activities_total']} · "
           f"explorer found {coverage['screens_discovered']} unique screens, tapped {coverage['elements_tapped']} of {coverage['elements_found']} elements", "",
           "<details><summary>Not opened</summary>", "", *[f"- {a}" for a in coverage["not_opened"]], "", "</details>"]
md += ["", "## UI and accessibility issues", ""] + (["None found."] if not ui else [])
for g in result["ui_issues"][:40]:
    md.append(f"- **{g['type']}** — “{g['element']}”: {g['detail']} ({len(g['devices'])} device(s))")
with open(f"{dst}/README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")

summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a", encoding="utf-8") as f:
        f.write("\n".join(line for line in md if not line.startswith("<img")) + "\n")
print(f"{result['summary']['passed']}/{len(devices)} passed, {len(problems)} problems, {len(ui)} UI issues")
