#!/usr/bin/env python3
"""Builds the TapLab results page (README.md + screenshots) from all job artifacts.

Usage: report.py <artifacts_dir> <site_dir>
Also writes a summary table to $GITHUB_STEP_SUMMARY when set.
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
    return (int(t.group(1)) if t else 0, int(f.group(1)) if f else 0)


rows, problems = [], []
for d in sorted(glob.glob(os.path.join(src, "*"))):
    cfg = json.loads(read(f"{d}/config.json") or "{}")
    if not cfg:
        continue
    slug = os.path.basename(d)
    r = {"slug": slug, "cfg": cfg, "flows": flows(d), "crashes": [], "anrs": [],
         "start": None, "screens": None, "taps": None, "monkey": "—"}
    name = cfg.get("name", slug)
    if cfg["platform"] == "Android":
        api = int(cfg.get("api", 0))
        r["os"] = f"Android {ANDROID.get(api, api)} (API {api})"
        r["install"] = "Success" in read(f"{d}/install.txt")
        m = re.search(r"TotalTime: (\d+)", read(f"{d}/launch.txt"))
        r["start"] = int(m.group(1)) if m else None
        cr = json.loads(read(f"{d}/crawler.json") or "{}")
        if cr:
            r["screens"], r["taps"] = len(cr.get("screens", [])), cr.get("actions", 0)
            r["crashes"], r["anrs"] = cr.get("crashes", []), cr.get("anrs", [])
        mk = read(f"{d}/monkey.txt")
        ev = re.search(r"Events injected: (\d+)", mk)
        if "// CRASH" in mk:
            r["monkey"] = "💥 crash"
            problems.append((name, r["os"], "Random-tap test (monkey)", mk[mk.find("// CRASH"):][:2500], None, slug))
        elif "NOT RESPONDING" in mk:
            r["monkey"] = "⏳ ANR"
            problems.append((name, r["os"], "Random-tap test (monkey): app not responding", "", None, slug))
        elif ev:
            r["monkey"] = f"✅ {ev.group(1)} events"
        sort_key = (0, api, name)
    else:
        r["os"] = cfg.get("os", "iOS")
        r["install"] = cfg.get("installed", False)
        sort_key = (1, 0, name)

    for c in r["crashes"]:
        problems.append((name, r["os"], f"Crash after tapping “{c['after']}”", c.get("log", ""), c.get("shot"), slug))
    for c in r["anrs"]:
        problems.append((name, r["os"], f"App not responding after tapping “{c['after']}”", "", c.get("shot"), slug))

    r["ok"] = bool(r["install"]) and not r["crashes"] and not r["anrs"] and "✅" in r["monkey"] + ("✅" if cfg["platform"] != "Android" else "") \
        and (r["flows"] is None or r["flows"][1] == 0) and (cfg["platform"] == "Android" or r["flows"] is not None)

    shots = sorted(glob.glob(f"{d}/shots/*.png"))
    keep = [s for s in shots if "problem" in os.path.basename(s)] + [s for s in shots if "problem" not in os.path.basename(s)][:10]
    if keep:
        os.makedirs(f"{dst}/{slug}", exist_ok=True)
        for s in keep:
            shutil.copy(s, f"{dst}/{slug}/")
    r["shots"] = [f"{slug}/{os.path.basename(s)}" for s in sorted(keep)]
    r["sort"] = sort_key
    rows.append(r)

rows.sort(key=lambda r: r["sort"])
pkg = next((r["cfg"].get("package") for r in rows if r["cfg"].get("package")), "")
passed = sum(r["ok"] for r in rows)
run_url = os.environ.get("RUN_URL", "")
now = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")


def cell(v, unit=""):
    return "—" if v is None else f"{v}{unit}"


head = [
    "# TapLab results",
    "",
    f"**{passed} of {len(rows)} devices passed** · {len(problems)} problem(s) found · Android app: `{pkg}`",
    "",
    f"[Open the workflow run]({run_url}) · {now}",
    "",
    "| Result | Device | OS | Installed | Cold start | Screens explored | Auto taps | Random test | Scripted flows |",
    "|---|---|---|---|---:|---:|---:|---|---|",
]
for r in rows:
    fl = r["flows"]
    fl_txt = "—" if fl is None else (f"✅ {fl[0]} passed" if fl[1] == 0 else f"❌ {fl[1]} of {fl[0]} failed")
    head.append(f"| {'✅' if r['ok'] else '❌'} | {r['cfg'].get('name')} | {r['os']} | {'yes' if r['install'] else '**no**'} "
                f"| {cell(r['start'], ' ms')} | {cell(r['screens'])} | {cell(r['taps'])} | {r['monkey']} | {fl_txt} |")

body = ["", "## Problems found", ""]
if not problems:
    body.append("None — no crashes or freezes on any device. 🎉")
for name, os_, where, log, shot, slug in problems:
    body += [f"### {name} · {os_}", f"{where}", ""]
    if shot:
        body += [f'<img src="{slug}/{shot}" width="180">', ""]
    if log.strip():
        body += ["```", log.strip()[:2500], "```", ""]

gallery = ["", "## Screenshots", ""]
for r in rows:
    if r["shots"]:
        gallery += [f"### {r['cfg'].get('name')} · {r['os']}", "",
                    " ".join(f'<img src="{s}" width="150">' for s in r["shots"]), ""]

with open(f"{dst}/README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(head + body + gallery) + "\n")

summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a", encoding="utf-8") as f:
        f.write("\n".join(head + [line for line in body if not line.startswith("<img")]) + "\n")
print(f"{passed}/{len(rows)} passed, {len(problems)} problems")
