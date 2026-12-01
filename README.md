# TapLab device tests

Real device testing on GitHub Actions — **up to 20 Android emulators + 3 iOS simulators in parallel**.

## Start a test
- **Web app:** open the TapLab page (GitHub Pages, `taplab-results` branch) → pick app, platform (Android / iOS / both),
  devices (one / quick / full / pick your own) and depth → **Start test**. Watch every device live; results and screenshots appear when done.
- **GitHub:** Actions → *Device test* → *Run workflow* (when this workflow is on the default branch).
- **Push:** any push to `taplab-tests` runs the settings in `run-request.json` (quick set by default).

## What runs on every device
| Check | Needs a script? | Finds |
|---|---|---|
| Install + cold start | No | Install failures, slow launch |
| Auto-explorer (`scripts/crawler.py`) | No | Taps every button and list row on every reachable screen; crashes, freezes |
| Layout & accessibility | No | Small tap targets, overlapping buttons, cut-off text, unlabeled icons |
| Modes (dark, large font, landscape) | No | Each device tests one mode (see `devices.json`) |
| Monkey (800 random events) | No | Crashes under random use |
| Maestro flows (`flows/<package>/`) | Yes | Your end-to-end test cases |

iOS builds `ios-sample/` and runs `flows-ios/` on iPhone 16, iPhone SE (large text) and iPad (dark).

## Devices
Edit `devices.json` to add devices, change modes, or choose the quick set.
