#!/usr/bin/env python3
"""Picks which devices to run from devices.json, based on workflow inputs.

Settings come from the "Run workflow" form (env PLATFORM, DEVICES, CUSTOM, APK_URL,
CRAWL_TAPS) or, for runs started by the TapLab web app, from run-request.json.
  platform: both | android | ios      devices: one | quick | full | custom
  custom:   list of device ids         apk_url, crawl_taps, title
Writes the device matrices and run settings to $GITHUB_OUTPUT.
"""
import json
import os

MAX_JOBS = 20  # GitHub free plan: 20 concurrent jobs per account

DEFAULT_APK = "https://github.com/appium/android-apidemos/releases/download/v6.0.2/ApiDemos-debug.apk"
cat = json.load(open("devices.json"))
req = {}
if os.environ.get("EVENT") != "workflow_dispatch" and os.path.exists("run-request.json"):
    req = json.load(open("run-request.json"))
platform = os.environ.get("PLATFORM") or req.get("platform") or "both"
devices = os.environ.get("DEVICES") or req.get("devices") or "quick"
raw_custom = os.environ.get("CUSTOM") or ",".join(req.get("custom", []))
custom = {x.strip() for x in raw_custom.replace("\n", ",").split(",") if x.strip()}
apk_url = os.environ.get("APK_URL") or req.get("apk_url") or DEFAULT_APK
taps = str(int(os.environ.get("CRAWL_TAPS") or req.get("crawl_taps") or 60))
title = (req.get("title") or os.environ.get("TITLE") or "").replace("\n", " ")[:80]


def pick(items):
    if devices == "full":
        return items
    if devices == "one":
        return [d for d in items if d.get("one")]
    if devices == "custom":
        return [d for d in items if d["id"] in custom]
    return [d for d in items if d.get("quick")]


android = pick(cat["android"]) if platform in ("both", "android") else []
ios = pick(cat["ios"]) if platform in ("both", "ios") else []

if devices == "custom":
    unknown = custom - {d["id"] for d in cat["android"] + cat["ios"]}
    if unknown:
        print("::warning::Unknown device ids ignored: " + ", ".join(sorted(unknown)))

for d in android:
    d.setdefault("arch", "x86_64")

ios_par = max(1, min(len(ios), 5))  # free plan: 5 concurrent macOS jobs
android_par = max(1, MAX_JOBS - (ios_par if ios else 0))

out = {
    "android": json.dumps(android),
    "ios": json.dumps(ios),
    "android_count": str(len(android)),
    "ios_count": str(len(ios)),
    "android_parallel": str(android_par),
    "ios_parallel": str(ios_par),
    "apk_url": apk_url,
    "crawl_taps": taps,
    "crawl_seconds": str(min(600, 60 + int(taps) * 4)),
    "settings": json.dumps({"platform": platform, "devices": devices, "custom": sorted(custom),
                            "apk_url": apk_url, "crawl_taps": int(taps), "title": title}),
}
with open(os.environ.get("GITHUB_OUTPUT", "/dev/stdout"), "a") as f:
    for k, v in out.items():
        f.write(f"{k}={v}\n")

summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        f.write(f"### Plan: {platform} · {devices}\n\n")
        f.write(f"- Android ({len(android)}): " + (", ".join(f"{d['name']} API {d['api']} [{d['mode']}]" for d in android) or "none") + "\n")
        f.write(f"- iOS ({len(ios)}): " + (", ".join(f"{d['name']} [{d['mode']}]" for d in ios) or "none") + "\n")
print(f"android={len(android)} ios={len(ios)}")
