# TapLab device tests

Real device testing on GitHub Actions — **20 Android emulators + 3 iOS simulators in parallel**.

## What runs on every device
| Check | Needs a script? | What it finds |
|---|---|---|
| Install + cold start time | No | Install failures, slow launch |
| **Auto-explorer** (`scripts/crawler.py`) | No | Taps every button on every reachable screen, types into fields, screenshots each new screen, catches crashes and freezes |
| **Monkey** (800 random events) | No | Crashes under random use |
| Maestro flows (`flows/<package>/`) | Yes | Your exact user journeys, e.g. login |

iOS jobs build `ios-sample/` and run `flows-ios/` on iPhone 16, iPhone SE and iPad simulators.

## Results
After each run, open the **`taplab-results`** branch: a page with a pass/fail table for all devices, every problem with its stack trace and screenshot, and screenshots from every device.

## Test your own Android app
Actions → **Device test** → **Run workflow** → paste a direct APK download URL.
Optional: add Maestro flows in `flows/<your.package.name>/`.
