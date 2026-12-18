# Android App Template

Compose Multiplatform starter for HereLiesAz apps: Android first, with a desktop app and a PWA ready to switch on.
Everything executable lives in `HereLiesAz/workflows`; this repository carries only code, docs and request metadata.

## Stack

- Android Gradle Plugin 9.5.3, Kotlin 2.5.0, Compose Multiplatform 1.13.0, Compose Hot Reload 1.3.0
- Gradle 9.9.4 (wrapper committed), Java 17 toolchain, Java 21 on CI
- compileSdk 37.2 / targetSdk 37 / minSdk 28
- Versions are the latest stable at the time of writing; they live in `gradle/libs.versions.toml`

## Modules

~~~
shared/       common Compose UI and pure logic (Android library, desktop JVM, Kotlin/Wasm); tests in commonTest
androidApp/   Android application
desktopApp/   Compose Desktop window and native installers; Compose Hot Reload
webApp/       Kotlin/Wasm progressive web app
~~~

## Included by default

- **Update check (Android).** Once a day, polls the GitHub Releases of `updateRepository` (set in `gradle.properties`;
  empty disables it) and leaves a notification when a newer release exists. Once per release. Sends no user data and
  never installs anything. The version comparison is shared code with tests.
- **One version source.** `version.properties` drives Android `versionName`/`versionCode` and the desktop installer
  version. The central release workflows write it.
- **R8 for release.** Shrinking and obfuscation are on; the central Play workflow requires the mapping file.
- **Hot reload.** Edit `shared/` and watch the desktop window update.
- **Tests.** `shared` (`SemVerTest`), `androidApp` (`UpdateCheckerTest`), and the repository scripts.
- **Working agreements** for people and agents: `AGENTS.md`, `tasks/todo.md`, `tasks/lessons.md`.

## Present but disabled

Listed, documented and buildable, but not bound to any central workflow until you choose to:

~~~
Extra                      Module / file                         Central workflow          Bound by
-------------------------  ------------------------------------  ------------------------  ----------------------------------
GitHub Release (APK)       androidApp                            android-github-release    contract hash + profile (central PR)
Google Play (AAB)          androidApp                            android-play-release      contract hash + profile; manual only
Desktop installers         desktopApp                            desktop-package           contract hash + profile; manual only
Web app to GitHub Pages    webApp (PWA)                          github-pages-deploy       contract hash + profile
Combined release           all                                   multi-platform-app-release contract hash + profile
~~~

How to enable one: `docs/CENTRAL_WORKFLOWS.md`. In short: `python3 scripts/render-contracts.py`, merge its snippets into
`HereLiesAz/workflows`, then commit the contracts and uncomment the slug in `.github/workflow-request.yml`.

## Commands

~~~bash
./gradlew :desktopApp:hotRun                         # desktop with hot reload
./gradlew :androidApp:installDebug                   # Android
./gradlew :webApp:wasmJsBrowserDevelopmentRun        # web dev server
./gradlew :shared:desktopTest :androidApp:testDebugUnitTest
./gradlew :androidApp:assembleRelease :androidApp:bundleRelease
./gradlew :webApp:wasmJsBrowserDistribution          # production PWA
./gradlew :desktopApp:packageDeb                     # Linux installer (packageDmg / packageMsi elsewhere)
python3 scripts/test_render_contracts.py && python3 scripts/test_rename.py
~~~

## Starting a new app from this template

~~~bash
python3 scripts/rename.py --package com.me.app --name "My App"
~~~

Then replace the icons (`androidApp/src/main/res`, `webApp/src/wasmJsMain/resources/icons`), set `updateRepository`,
and follow `docs/CENTRAL_WORKFLOWS.md` for whichever releases you want.

## Docs

- `docs/CENTRAL_WORKFLOWS.md`: how the centralized workflows work, binding by hash, release checklist, failures
- `docs/HOT_RELOAD.md`, `docs/PWA.md`, `docs/DESKTOP.md`

## Verified

Built and run on Linux with AGP 9.5.3, Kotlin 2.5.0, Gradle 9.9.4, Compose 1.13.0:

~~~
Passed   :shared:desktopTest (SemVer), :shared:compileKotlinWasmJs, :desktopApp:compileKotlin
Passed   :androidApp:testDebugUnitTest (UpdateChecker), :androidApp:assembleRelease (R8 mapping.txt produced)
Passed   :androidApp:lintDebug (no issues), :desktopApp:packageDeb (templateapp_1.1.0_amd64.deb)
Passed   python3 scripts/test_render_contracts.py, python3 scripts/test_rename.py
Not run  :webApp:wasmJsBrowserDistribution, :desktopApp:hotRun, packageDmg/packageMsi, any central workflow run
~~~

`:webApp` reached Node and Yarn setup (the repository fix in `settings.gradle.kts` was needed to get that far) but the
sandbox blocked Yarn's download of a Kotlin test-runner tarball from `codeload.github.com`, so the production PWA build
is unverified. Hot reload needs a display. Contracts and profiles are generated, not yet registered centrally.
