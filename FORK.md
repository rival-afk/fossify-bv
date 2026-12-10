# fossify-bv

A small tablet/battery-oriented fork of [Fossify Launcher](https://github.com/FossifyOrg/Launcher) 1.10.0.

Upstream stays intact — this fork carries only four local changes.

## Changes from upstream

1. `app/src/main/AndroidManifest.xml`
   - removed `android:screenOrientation="portrait"` from `MainActivity` so the launcher works in landscape on tablets;
   - added `android.permission.SET_WALLPAPER` for the one-time flat wallpaper below.
2. `app/src/main/kotlin/org/fossify/home/helpers/Constants.kt`
   - default home grid 6 columns × 5 rows (was 5 × 6);
   - drawer defaults to 6 columns in both orientations.
3. `app/src/main/kotlin/org/fossify/home/helpers/Config.kt`
   - drawer column default comes from the shared tablet constant instead of `portrait_column_count`.
4. `app/src/main/kotlin/org/fossify/home/activities/MainActivity.kt`
   - on first launch only, sets a flat graphite `#141516` wallpaper, replacing the factory glossy 3D wallpaper. No live wallpaper, no color extraction.

Everything else — the View-based UI, native search, app drawer, icon cache, widget support — is upstream Fossify code.
No WebView, no `INTERNET` permission, no background services are added.

## Design direction

Quiet, exact, instrument-like home for a long-running tablet. One neutral graphite ramp, no gradients/glows/emoji as icons,
no decorative widgets. The app grid is the only "rich" element.

## Build

```powershell
$env:JAVA_HOME = 'F:\libs\jdk17'
$env:ANDROID_HOME = 'C:\Users\afa76\AppData\Local\Android\Sdk'
.\gradlew.bat --no-daemon :app:assembleFossDebug
```

APK: `app/build/outputs/apk/foss/debug/app-foss-debug.apk` (debug key, package `org.fossify.home`).

## Credit and license

Based on Fossify Launcher by the Fossify contributors, successor to Simple Launcher by Simple Mobile Tools.
Licensed under GPL-3.0 — see [LICENSE](LICENSE). This fork is not affiliated with Fossify.
