# Android App Template

Modern Android application starter for HereLiesAz repositories. Android is the shipped platform by default; shared Compose and a desktop JVM development sandbox are built in for Hot Reload. Play publication, desktop distribution and PWA deployment are opt-in.

## Stack

- Kotlin 2.5.0 and Compose Multiplatform 1.13.0 (bundled Hot Reload)
- AGP 9.4.1 and Gradle wrapper 9.8.1: latest combination within the published Kotlin compatibility matrix, not unrelated newest toolchain versions
- Android API 37 target and 37.2 compile (Compose 1.13 needs compileSdk 37.1+); minSdk 28; Java 21 build toolchain, JVM 17 bytecode
- Version catalog, grouped Dependabot updates, edge-to-edge shared Material 3 UI and AzNavRail's standalone update checker

## Start a project

Run `python3 scripts/rename.py --package com.me.app --name "My App" --repository me/my-app`; it does the renames below in one step (the Windows installer UUID becomes a new random one) and leaves the update-check guards for the template's own repository alone. Review `git diff` afterwards. By hand, that means: rename com.hereliesaz.templateapp everywhere (including source directories, namespace, application ID, desktop entry point and bundle ID), rootProject.name, appName and appRepository in gradle.properties, Linux package name, Windows installer UUID, shared desktop/browser title and web manifest. Replace placeholder icons and complete docs/TERMS_OF_SERVICE.md before publishing. Never reset version counters for an existing product.

Install Android SDK 37 and JDK 21. Use the checked-in wrapper.

| Task | Command |
| --- | --- |
| Android | `./gradlew :app:assembleDebug` |
| Verification | `./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleRelease :shared:desktopTest` |
| Desktop preview | `./gradlew :shared:run` |
| Compose Hot Reload | `./gradlew :shared:hotRunDesktop --mainClass com.hereliesaz.templateapp.DesktopMainKt` |
| Play build (opt-in) | `./gradlew :app:bundleRelease -PenablePlayUpdates=true` |
| PWA build (opt-in) | `./gradlew :shared:wasmJsBrowserDistribution -PenablePwa=true && python3 scripts/prepare-pwa.py` |

Hot Reload uses the desktop target, not Android Live Edit. Install the Kotlin Multiplatform IDE plugin and select the desktop entry point with Compose Hot Reload; the Foojay resolver provisions JetBrains Runtime when needed. The MCP task `:shared:hotMcpServerDesktop` is available through the bundled Hot Reload tooling; configure it only when an agent needs it. No desktop release is triggered by running the sandbox.

Desktop packages: :shared:packageMsi (Windows), :shared:packageDmg (macOS), :shared:packageDeb and :shared:packageRpm (Linux). Install packaging tools as needed. These are development commands, not independent release publishers.

PWA resources live in shared/src/wasmJsMain. The post-build script generates a content-versioned service worker for offline installation, and all URLs are relative for project Pages. Production output is shared/build/dist/wasmJs/productionExecutable. Serve over HTTPS or localhost; test installation and offline reload before publishing. Run `python3 scripts/test_prepare_pwa.py` for the generator's independent fixtures.

## Workflows

Read [central workflow instructions](docs/WORKFLOWS.md) and [Android standards](AGENTS.md). Do **not** invent repository-local release implementations. Only CI runs locally. The remaining workflow templates are intentionally inert until reviewed and bound by HereLiesAz/workflows.

`.github/workflow-request.yml` records desired automation, not active bindings. Submit new non-CI implementations for [central review and onboarding](https://github.com/HereLiesAz/workflows/blob/main/docs/REPOSITORY_ONBOARDING.md). Ordinary CI runs in this repository; when adding CI, use the optional `HereLiesAz/workflows/.github/actions/ci-report@main` report step with `id-token: write`. The Worker routes admitted central workflows directly; reviewed CodeQL alone may overflow to the secondary executor. Releases and credentials stay primary. Do not add dispatch proxies or copy central secrets.

Read [workflow outcomes](.github/workflows/README.md) and [live progress](https://github.com/HereLiesAz/workflows/blob/main/docs/WORKFLOW_OUTCOMES.md#live-progress-subscriptions); use badge JSON for the exact execution and attempt, not the hand-off tracker. After cloning, verify the badge URL uses the new repository ID. Central archives follow the origin; local CI logs remain in native Actions.
