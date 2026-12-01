#!/usr/bin/env python3
"""Keeps the run history on the results branch: adds the new run to runs.json,
keeps the newest 15 runs and deletes older run folders.

Usage: index_runs.py <pub_dir> <run_id>
"""
import json
import os
import shutil
import sys

pub, run_id = sys.argv[1], sys.argv[2]
KEEP = 15
path = os.path.join(pub, "runs.json")
try:
    runs = json.load(open(path))
except (OSError, ValueError):
    runs = []

res = json.load(open(os.path.join(pub, "runs", run_id, "results.json")))
entry = {"run_id": run_id, "finished": res["finished"], "summary": res["summary"],
         "settings": res.get("settings", {}), "app": res.get("app", {})}
runs = [entry] + [r for r in runs if str(r.get("run_id")) != str(run_id)]
for old in runs[KEEP:]:
    shutil.rmtree(os.path.join(pub, "runs", str(old["run_id"])), ignore_errors=True)
runs = runs[:KEEP]
with open(path, "w") as f:
    json.dump(runs, f, indent=1)
print(f"{len(runs)} runs in history")
