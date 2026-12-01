# TapLab device tests

Runs real Android emulator tests on GitHub Actions with [Maestro](https://maestro.mobile.dev).

Each run boots emulators (Android 10 / API 29 and Android 13 / API 33), installs the APK,
runs every flow in `flows/`, and uploads screenshots plus a JUnit report.

## Run it
- **Automatically:** every push to `main`.
- **Manually with any APK:** Actions → *Device test* → *Run workflow* → paste a direct APK download URL.

## Results
Open the run → **Summary** for pass/fail, and **Artifacts** for screenshots (`01-home.png`, …) and `report.xml`.

## Test your own app
Copy `flows/apidemos_smoke.yaml`, set `appId` to your package name, and write steps
(`launchApp`, `tapOn`, `inputText`, `assertVisible`, `scroll`, `back`, `takeScreenshot`).
