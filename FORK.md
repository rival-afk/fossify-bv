# fossify-bv

A small tablet/battery-oriented fork of [Fossify Launcher](https://github.com/FossifyOrg/Launcher) 1.10.0.

Upstream stays intact — this fork carries only a handful of local changes.

## Changes from upstream

1. `app/src/main/AndroidManifest.xml`
   - removed `android:screenOrientation="portrait"` from `MainActivity` so the launcher works in landscape on tablets;
   - added `SET_WALLPAPER` for the one-time static wallpaper below.
2. Grid defaults (`helpers/Constants.kt`, `helpers/Config.kt`)
   - home grid 6 columns × 5 rows (was 5 × 6); drawer defaults to 6 columns.
3. Smaller icons (`res/values/dimens.xml`)
   - `launcher_icon_size` 55dp → 36dp.
4. Populated home screen (`activities/MainActivity.kt`)
   - default dialer/messenger/browser/store/camera are placed as regular grid items with labels instead of an unlabeled dock;
   - six extra shortcuts (Settings, Termux, VLC, F-Droid, ZArchiver, Brave) on the top row;
   - on first launch only, applies the static bundled wallpaper `wallpaper_contour.png`. No live wallpaper.
5. Wallpaper assets (`app/src/main/res/drawable-nodpi/`)
   - `wallpaper_contour.png` and `wallpaper_arcs.png`, 2880×1920, generated procedurally: dark graphite, thin contour/arc geometry, one quiet amber mark. No gradients, glows or WebView.
6. Debug builds keep the canonical package `org.fossify.home`; release builds are signed with the standard Android debug key, so a release APK can be installed with `adb install`.

Everything else — the View-based UI, native search, app drawer, icon cache, widget support — is upstream Fossify code.
No WebView, no `INTERNET` permission, no new background services are added.

## Wallpapers

Both files are copied to the tablet at `/sdcard/Wallpapers/` (`contour.png`, `arcs.png`).
Pick either one from Android Settings → Wallpaper; the launcher only sets a default on its very first launch.

## Design direction

Quiet, exact, instrument-like home for a long-running tablet. One neutral graphite ramp, no gradients/glows/emoji as icons,
no decorative widgets. The app grid and the contour drawing are the only visual interest.

## Build and release

```powershell
$env:JAVA_HOME = 'F:\libs\jdk17'
$env:ANDROID_HOME = 'C:\Users\afa76\AppData\Local\Android\Sdk'
.\gradlew.bat --no-daemon :app:assembleFossDebug
```

Release helper (a version argument is mandatory):

```powershell
.\make.bat x   # major: 1.10.1 -> 2.0.0
.\make.bat y   # minor: 1.10.1 -> 1.11.0
.\make.bat z   # patch: 1.10.1 -> 1.10.2
```

It bumps `VERSION_NAME`/`VERSION_CODE`, builds the signed release APK, commits and pushes to `main`, then creates a
GitHub release with the APK attached. Without x/y/z it refuses to run.

## Credit and license

Based on Fossify Launcher by the Fossify contributors, successor to Simple Launcher by Simple Mobile Tools.
Licensed under GPL-3.0 — see [LICENSE](LICENSE). This fork is not affiliated with Fossify.
