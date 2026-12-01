#!/usr/bin/env python3
"""Reads `aapt dump xmltree app.apk AndroidManifest.xml` on stdin and prints every
declared activity / activity-alias (full class name), one per line.
Usage: aapt dump xmltree app.apk AndroidManifest.xml | manifest_activities.py <package>
"""
import re
import sys

pkg = sys.argv[1]
current, captured, out = None, True, []
for line in sys.stdin:
    e = re.match(r"\s*E: ([\w-]+)", line)
    if e:
        current, captured = e.group(1), False
        continue
    a = re.match(r'\s*A: android:name\(0x01010003\)="([^"]+)"', line)
    if a and current in ("activity", "activity-alias") and not captured:
        name = a.group(1)
        out.append(pkg + name if name.startswith(".") else name)
        captured = True
for name in dict.fromkeys(out):
    print(name)
