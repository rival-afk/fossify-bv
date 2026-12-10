<#
  fossify-bv release helper.

  Usage:
    .\make x   # bump major: 1.10.1 -> 2.0.0
    .\make y   # bump minor: 1.10.1 -> 1.11.0
    .\make z   # bump patch: 1.10.1 -> 1.10.2

  Without an argument (or with anything other than x/y/z) it refuses to run.
  It bumps the version, builds the signed release APK, commits+pushes the bump,
  and publishes the APK as a GitHub release.
#>
param([string]$Part)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot

if ($Part -notin @('x', 'y', 'z')) {
    Write-Host 'Usage: .\make x | .\make y | .\make z' -ForegroundColor Yellow
    Write-Host '  x = major, y = minor, z = patch. No arguments are not allowed.'
    exit 2
}

$propsPath = Join-Path $root 'gradle.properties'
$original = Get-Content $propsPath -Raw
$version = ([regex]::Match($original, '(?m)^VERSION_NAME=(.+)$')).Groups[1].Value.Trim()
$code = [int]([regex]::Match($original, '(?m)^VERSION_CODE=(.+)$')).Groups[1].Value.Trim()
$segments = $version.Split('.')
if ($segments.Count -ne 3) { throw "Unsupported VERSION_NAME '$version' (expected x.y.z)" }

[int]$major = $segments[0]
[int]$minor = $segments[1]
[int]$patch = $segments[2]
switch ($Part) {
    'x' { $major++; $minor = 0; $patch = 0 }
    'y' { $minor++; $patch = 0 }
    'z' { $patch++ }
}
$newVersion = "$major.$minor.$patch"
$newCode = $code + 1
$tag = "v$newVersion"

Write-Host "Version: $version ($code) -> $newVersion ($newCode)"

try {
    $updated = $original -replace '(?m)^VERSION_NAME=.*$', "VERSION_NAME=$newVersion"
    $updated = $updated -replace '(?m)^VERSION_CODE=.*$', "VERSION_CODE=$newCode"
    Set-Content -Path $propsPath -Value $updated -NoNewline

    $env:JAVA_HOME = 'F:\libs\jdk17'
    $env:ANDROID_HOME = 'C:\Users\afa76\AppData\Local\Android\Sdk'
    $env:ANDROID_SDK_ROOT = $env:ANDROID_HOME

    Write-Host '== Building release APK =='
    & (Join-Path $root 'gradlew.bat') --no-daemon :app:assembleFossRelease
    if ($LASTEXITCODE -ne 0) { throw 'Gradle build failed' }

    $apk = Join-Path $root "app\build\outputs\apk\foss\release\launcher-$newCode-foss-release.apk"
    if (-not (Test-Path $apk)) { throw "APK not found: $apk" }
    Write-Host "APK: $apk ($((Get-Item $apk).Length) bytes)"

    Write-Host '== Committing and pushing =='
    & git -C $root add -A
    & git -C $root commit -m "Release $tag"
    if ($LASTEXITCODE -ne 0 -and $LASTEXITCODE -ne 1) { throw 'git commit failed' }
    & git -C $root push origin HEAD
    if ($LASTEXITCODE -ne 0) { throw 'git push failed' }

    Write-Host '== Publishing GitHub release =='
    $notes = "Battery-first tablet fork of Fossify Launcher 1.10.0. Landscape layout, flat graphite wallpaper, 6x5 home grid. No WebView, no INTERNET permission. Built from commit $((& git -C $root rev-parse --short HEAD).Trim())."
    & gh release create $tag $apk --title "fossify-bv $newVersion" --notes $notes
    if ($LASTEXITCODE -ne 0) { throw 'gh release create failed' }
} catch {
    # Leave the repository exactly as it was if anything went wrong.
    Set-Content -Path $propsPath -Value $original -NoNewline
    Write-Error $_
    exit 1
}
