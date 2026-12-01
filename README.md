# TapLab results

**20 of 22 devices passed** · 2 problem(s) found · Android app: `io.appium.android.apis`

[Open the workflow run](https://github.com/Shubham1630/RecyclerView/actions/runs/46743802914) · 01 Dec 2026, 21:15 UTC

| Result | Device | OS | Installed | Cold start | Screens explored | Auto taps | Random test | Scripted flows |
|---|---|---|---|---:|---:|---:|---|---|
| ✅ | Nexus 5 (small) | Android 8.0 (API 26) | yes | 1011 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 8.0 (API 26) | yes | 1236 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 8.1 (API 27) | yes | 1257 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel C (tablet) | Android 8.1 (API 27) | yes | 1674 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 3a | Android 9 (API 28) | yes | 1924 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ❌ | Pixel 6 | Android 9 (API 28) | yes | 1239 ms | 25 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 10 (API 29) | yes | 1849 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel C (tablet) | Android 10 (API 29) | yes | 1976 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Nexus 5 (small) | Android 11 (API 30) | yes | 1724 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 11 (API 30) | yes | 1364 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 4 | Android 12 (API 31) | yes | 2084 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 12 (API 31) | yes | 1968 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 12L (API 32) | yes | 1953 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel C (tablet) | Android 12L (API 32) | yes | 2610 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ❌ | Pixel 3a | Android 13 (API 33) | yes | 1397 ms | 23 | 60 | 💥 crash | ✅ 1 passed |
| ✅ | Pixel 6 | Android 13 (API 33) | yes | 1412 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 14 (API 34) | yes | 2177 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel C (tablet) | Android 14 (API 34) | yes | 3268 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 4 | Android 15 (API 35) | yes | 1872 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | Pixel 6 | Android 15 (API 35) | yes | 1631 ms | 23 | 60 | ✅ 800 events | ✅ 1 passed |
| ✅ | iPad (10th generation) | iOS 26.2 | yes | — | — | — | — | ✅ 1 passed |
| ✅ | iPhone 16 | iOS 26.2 | yes | — | — | — | — | ✅ 1 passed |

## Problems found

### Pixel 6 · Android 9 (API 28)
Crash after tapping “TOGGLE TAB MODE”

<img src="android-28-p6/problem-01.png" width="180">

```
ava.lang.IllegalStateException: Could not execute method for android:onClick
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.view.View$DeclaredOnClickListener.onClick(View.java:5634)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.view.View.performClick(View.java:6597)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.view.View.performClickInternal(View.java:6574)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.view.View.access$3100(View.java:778)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.view.View$PerformClick.run(View.java:25885)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.os.Handler.handleCallback(Handler.java:873)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.os.Handler.dispatchMessage(Handler.java:99)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.os.Looper.loop(Looper.java:193)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.app.ActivityThread.main(ActivityThread.java:6669)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at java.lang.reflect.Method.invoke(Native Method)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at com.android.internal.os.RuntimeInit$MethodAndArgsCaller.run(RuntimeInit.java:493)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at com.android.internal.os.ZygoteInit.main(ZygoteInit.java:858)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: Caused by: java.lang.reflect.InvocationTargetException
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at java.lang.reflect.Method.invoke(Native Method)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.view.View$DeclaredOnClickListener.onClick(View.java:5629)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	... 11 more
12-01 21:04:45.697  5311  5311 E AndroidRuntime: Caused by: java.lang.IllegalStateException: Fragment io.appium.android.apis.app.ActionBarTabs.TabContentFragment must be a public static class to be  properly recreated from instance state.
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.app.BackStackRecord.doAddOp(BackStackRecord.java:429)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at android.app.BackStackRecord.add(BackStackRecord.java:419)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at io.appium.android.apis.app.ActionBarTabs$TabListener.onTabSelected(ActionBarTabs.java:97)
12-01 21:04:45.697  5311  5311 E AndroidRuntime: 	at com.android.internal.app.WindowDecorActionBar.selectTab(WindowDecorActionBar.java:63
```

### Pixel 3a · Android 13 (API 33)
Random-tap test (monkey)

```
// CRASH: com.google.android.apps.nexuslauncher (pid 1010)
// Short Msg: java.lang.NullPointerException
// Long Msg: java.lang.NullPointerException: Attempt to invoke virtual method 'java.lang.Class java.lang.Object.getClass()' on a null object reference
// Build Label: google/sdk_gphone64_x86_64/emu64x:13/TE1A.240213.009/12342917:userdebug/dev-keys
// Build Changelist: 12342917
// Build Time: 1725920748000
// java.lang.NullPointerException: Attempt to invoke virtual method 'java.lang.Class java.lang.Object.getClass()' on a null object reference
// 	at y1.u0.a(Unknown Source:3)
// 	at B0.I.run(Unknown Source:59)
// 	at android.os.Handler.handleCallback(Handler.java:942)
// 	at android.os.Handler.dispatchMessage(Handler.java:99)
// 	at android.os.Looper.loopOnce(Looper.java:201)
// 	at android.os.Looper.loop(Looper.java:288)
// 	at android.os.HandlerThread.run(HandlerThread.java:67)
// 
** Monkey aborted due to error.
Events injected: 252
:Sending rotation degree=0, persist=false
:Dropped: keys=0 pointers=0 trackballs=0 flips=0 rotations=0
## Network stats: elapsed time=8013ms (0ms mobile, 0ms wifi, 8013ms not connected)
** System appears to have crashed at event 252 of 800 using seed 42
```


## Screenshots

### Nexus 5 (small) · Android 8.0 (API 26)

<img src="android-26-n5/00-launch.png" width="150"> <img src="android-26-n5/screen-01.png" width="150"> <img src="android-26-n5/screen-02.png" width="150"> <img src="android-26-n5/screen-03.png" width="150"> <img src="android-26-n5/screen-04.png" width="150"> <img src="android-26-n5/screen-05.png" width="150"> <img src="android-26-n5/screen-06.png" width="150"> <img src="android-26-n5/screen-07.png" width="150"> <img src="android-26-n5/screen-08.png" width="150"> <img src="android-26-n5/screen-09.png" width="150">

### Pixel 6 · Android 8.0 (API 26)

<img src="android-26-p6/00-launch.png" width="150"> <img src="android-26-p6/screen-01.png" width="150"> <img src="android-26-p6/screen-02.png" width="150"> <img src="android-26-p6/screen-03.png" width="150"> <img src="android-26-p6/screen-04.png" width="150"> <img src="android-26-p6/screen-05.png" width="150"> <img src="android-26-p6/screen-06.png" width="150"> <img src="android-26-p6/screen-07.png" width="150"> <img src="android-26-p6/screen-08.png" width="150"> <img src="android-26-p6/screen-09.png" width="150">

### Pixel 6 · Android 8.1 (API 27)

<img src="android-27-p6/00-launch.png" width="150"> <img src="android-27-p6/screen-01.png" width="150"> <img src="android-27-p6/screen-02.png" width="150"> <img src="android-27-p6/screen-03.png" width="150"> <img src="android-27-p6/screen-04.png" width="150"> <img src="android-27-p6/screen-05.png" width="150"> <img src="android-27-p6/screen-06.png" width="150"> <img src="android-27-p6/screen-07.png" width="150"> <img src="android-27-p6/screen-08.png" width="150"> <img src="android-27-p6/screen-09.png" width="150">

### Pixel C (tablet) · Android 8.1 (API 27)

<img src="android-27-pc/00-launch.png" width="150"> <img src="android-27-pc/screen-01.png" width="150"> <img src="android-27-pc/screen-02.png" width="150"> <img src="android-27-pc/screen-03.png" width="150"> <img src="android-27-pc/screen-04.png" width="150"> <img src="android-27-pc/screen-05.png" width="150"> <img src="android-27-pc/screen-06.png" width="150"> <img src="android-27-pc/screen-07.png" width="150"> <img src="android-27-pc/screen-08.png" width="150"> <img src="android-27-pc/screen-09.png" width="150">

### Pixel 3a · Android 9 (API 28)

<img src="android-28-p3a/00-launch.png" width="150"> <img src="android-28-p3a/screen-01.png" width="150"> <img src="android-28-p3a/screen-02.png" width="150"> <img src="android-28-p3a/screen-03.png" width="150"> <img src="android-28-p3a/screen-04.png" width="150"> <img src="android-28-p3a/screen-05.png" width="150"> <img src="android-28-p3a/screen-06.png" width="150"> <img src="android-28-p3a/screen-07.png" width="150"> <img src="android-28-p3a/screen-08.png" width="150"> <img src="android-28-p3a/screen-09.png" width="150">

### Pixel 6 · Android 9 (API 28)

<img src="android-28-p6/00-launch.png" width="150"> <img src="android-28-p6/problem-01.png" width="150"> <img src="android-28-p6/screen-01.png" width="150"> <img src="android-28-p6/screen-02.png" width="150"> <img src="android-28-p6/screen-03.png" width="150"> <img src="android-28-p6/screen-04.png" width="150"> <img src="android-28-p6/screen-05.png" width="150"> <img src="android-28-p6/screen-06.png" width="150"> <img src="android-28-p6/screen-07.png" width="150"> <img src="android-28-p6/screen-08.png" width="150"> <img src="android-28-p6/screen-09.png" width="150">

### Pixel 6 · Android 10 (API 29)

<img src="android-29-p6/00-launch.png" width="150"> <img src="android-29-p6/screen-01.png" width="150"> <img src="android-29-p6/screen-02.png" width="150"> <img src="android-29-p6/screen-03.png" width="150"> <img src="android-29-p6/screen-04.png" width="150"> <img src="android-29-p6/screen-05.png" width="150"> <img src="android-29-p6/screen-06.png" width="150"> <img src="android-29-p6/screen-07.png" width="150"> <img src="android-29-p6/screen-08.png" width="150"> <img src="android-29-p6/screen-09.png" width="150">

### Pixel C (tablet) · Android 10 (API 29)

<img src="android-29-pc/00-launch.png" width="150"> <img src="android-29-pc/screen-01.png" width="150"> <img src="android-29-pc/screen-02.png" width="150"> <img src="android-29-pc/screen-03.png" width="150"> <img src="android-29-pc/screen-04.png" width="150"> <img src="android-29-pc/screen-05.png" width="150"> <img src="android-29-pc/screen-06.png" width="150"> <img src="android-29-pc/screen-07.png" width="150"> <img src="android-29-pc/screen-08.png" width="150"> <img src="android-29-pc/screen-09.png" width="150">

### Nexus 5 (small) · Android 11 (API 30)

<img src="android-30-n5/00-launch.png" width="150"> <img src="android-30-n5/screen-01.png" width="150"> <img src="android-30-n5/screen-02.png" width="150"> <img src="android-30-n5/screen-03.png" width="150"> <img src="android-30-n5/screen-04.png" width="150"> <img src="android-30-n5/screen-05.png" width="150"> <img src="android-30-n5/screen-06.png" width="150"> <img src="android-30-n5/screen-07.png" width="150"> <img src="android-30-n5/screen-08.png" width="150"> <img src="android-30-n5/screen-09.png" width="150">

### Pixel 6 · Android 11 (API 30)

<img src="android-30-p6/00-launch.png" width="150"> <img src="android-30-p6/screen-01.png" width="150"> <img src="android-30-p6/screen-02.png" width="150"> <img src="android-30-p6/screen-03.png" width="150"> <img src="android-30-p6/screen-04.png" width="150"> <img src="android-30-p6/screen-05.png" width="150"> <img src="android-30-p6/screen-06.png" width="150"> <img src="android-30-p6/screen-07.png" width="150"> <img src="android-30-p6/screen-08.png" width="150"> <img src="android-30-p6/screen-09.png" width="150">

### Pixel 4 · Android 12 (API 31)

<img src="android-31-p4/00-launch.png" width="150"> <img src="android-31-p4/screen-01.png" width="150"> <img src="android-31-p4/screen-02.png" width="150"> <img src="android-31-p4/screen-03.png" width="150"> <img src="android-31-p4/screen-04.png" width="150"> <img src="android-31-p4/screen-05.png" width="150"> <img src="android-31-p4/screen-06.png" width="150"> <img src="android-31-p4/screen-07.png" width="150"> <img src="android-31-p4/screen-08.png" width="150"> <img src="android-31-p4/screen-09.png" width="150">

### Pixel 6 · Android 12 (API 31)

<img src="android-31-p6/00-launch.png" width="150"> <img src="android-31-p6/screen-01.png" width="150"> <img src="android-31-p6/screen-02.png" width="150"> <img src="android-31-p6/screen-03.png" width="150"> <img src="android-31-p6/screen-04.png" width="150"> <img src="android-31-p6/screen-05.png" width="150"> <img src="android-31-p6/screen-06.png" width="150"> <img src="android-31-p6/screen-07.png" width="150"> <img src="android-31-p6/screen-08.png" width="150"> <img src="android-31-p6/screen-09.png" width="150">

### Pixel 6 · Android 12L (API 32)

<img src="android-32-p6/00-launch.png" width="150"> <img src="android-32-p6/screen-01.png" width="150"> <img src="android-32-p6/screen-02.png" width="150"> <img src="android-32-p6/screen-03.png" width="150"> <img src="android-32-p6/screen-04.png" width="150"> <img src="android-32-p6/screen-05.png" width="150"> <img src="android-32-p6/screen-06.png" width="150"> <img src="android-32-p6/screen-07.png" width="150"> <img src="android-32-p6/screen-08.png" width="150"> <img src="android-32-p6/screen-09.png" width="150">

### Pixel C (tablet) · Android 12L (API 32)

<img src="android-32-pc/00-launch.png" width="150"> <img src="android-32-pc/screen-01.png" width="150"> <img src="android-32-pc/screen-02.png" width="150"> <img src="android-32-pc/screen-03.png" width="150"> <img src="android-32-pc/screen-04.png" width="150"> <img src="android-32-pc/screen-05.png" width="150"> <img src="android-32-pc/screen-06.png" width="150"> <img src="android-32-pc/screen-07.png" width="150"> <img src="android-32-pc/screen-08.png" width="150"> <img src="android-32-pc/screen-09.png" width="150">

### Pixel 3a · Android 13 (API 33)

<img src="android-33-p3a/00-launch.png" width="150"> <img src="android-33-p3a/screen-01.png" width="150"> <img src="android-33-p3a/screen-02.png" width="150"> <img src="android-33-p3a/screen-03.png" width="150"> <img src="android-33-p3a/screen-04.png" width="150"> <img src="android-33-p3a/screen-05.png" width="150"> <img src="android-33-p3a/screen-06.png" width="150"> <img src="android-33-p3a/screen-07.png" width="150"> <img src="android-33-p3a/screen-08.png" width="150"> <img src="android-33-p3a/screen-09.png" width="150">

### Pixel 6 · Android 13 (API 33)

<img src="android-33-p6/00-launch.png" width="150"> <img src="android-33-p6/screen-01.png" width="150"> <img src="android-33-p6/screen-02.png" width="150"> <img src="android-33-p6/screen-03.png" width="150"> <img src="android-33-p6/screen-04.png" width="150"> <img src="android-33-p6/screen-05.png" width="150"> <img src="android-33-p6/screen-06.png" width="150"> <img src="android-33-p6/screen-07.png" width="150"> <img src="android-33-p6/screen-08.png" width="150"> <img src="android-33-p6/screen-09.png" width="150">

### Pixel 6 · Android 14 (API 34)

<img src="android-34-p6/00-launch.png" width="150"> <img src="android-34-p6/screen-01.png" width="150"> <img src="android-34-p6/screen-02.png" width="150"> <img src="android-34-p6/screen-03.png" width="150"> <img src="android-34-p6/screen-04.png" width="150"> <img src="android-34-p6/screen-05.png" width="150"> <img src="android-34-p6/screen-06.png" width="150"> <img src="android-34-p6/screen-07.png" width="150"> <img src="android-34-p6/screen-08.png" width="150"> <img src="android-34-p6/screen-09.png" width="150">

### Pixel C (tablet) · Android 14 (API 34)

<img src="android-34-pc/00-launch.png" width="150"> <img src="android-34-pc/screen-01.png" width="150"> <img src="android-34-pc/screen-02.png" width="150"> <img src="android-34-pc/screen-03.png" width="150"> <img src="android-34-pc/screen-04.png" width="150"> <img src="android-34-pc/screen-05.png" width="150"> <img src="android-34-pc/screen-06.png" width="150"> <img src="android-34-pc/screen-07.png" width="150"> <img src="android-34-pc/screen-08.png" width="150"> <img src="android-34-pc/screen-09.png" width="150">

### Pixel 4 · Android 15 (API 35)

<img src="android-35-p4/00-launch.png" width="150"> <img src="android-35-p4/screen-01.png" width="150"> <img src="android-35-p4/screen-02.png" width="150"> <img src="android-35-p4/screen-03.png" width="150"> <img src="android-35-p4/screen-04.png" width="150"> <img src="android-35-p4/screen-05.png" width="150"> <img src="android-35-p4/screen-06.png" width="150"> <img src="android-35-p4/screen-07.png" width="150"> <img src="android-35-p4/screen-08.png" width="150"> <img src="android-35-p4/screen-09.png" width="150">

### Pixel 6 · Android 15 (API 35)

<img src="android-35-p6/00-launch.png" width="150"> <img src="android-35-p6/screen-01.png" width="150"> <img src="android-35-p6/screen-02.png" width="150"> <img src="android-35-p6/screen-03.png" width="150"> <img src="android-35-p6/screen-04.png" width="150"> <img src="android-35-p6/screen-05.png" width="150"> <img src="android-35-p6/screen-06.png" width="150"> <img src="android-35-p6/screen-07.png" width="150"> <img src="android-35-p6/screen-08.png" width="150"> <img src="android-35-p6/screen-09.png" width="150">

### iPad (10th generation) · iOS 26.2

<img src="ios-ipad/ios-99-final.png" width="150">

### iPhone 16 · iOS 26.2

<img src="ios-iphone16/ios-99-final.png" width="150">

