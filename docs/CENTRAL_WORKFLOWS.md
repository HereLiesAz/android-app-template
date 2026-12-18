# Working with the centralized workflows

Every `HereLiesAz/*` repository runs its automation from **HereLiesAz/workflows**. Nothing executable lives in
this repository's `.github/workflows/` except thin *trigger contracts* and the trackers the sync writes over them.

## The model

~~~
repository event ─▶ signed webhook ─▶ workflows.hereliesaz.workers.dev ─▶ gateway
                                                                         │ matches the event against the
                                                                         ▼ registered original `on:` rules
                                                              central implementation runs in HereLiesAz/workflows
                                                                         │
                                                              commit status ◀── back on this repository's commit
~~~

- A **trigger contract** is a tiny file (`render-contracts.py` writes them) that only says *when* a workflow
  runs. After sync it is replaced by a **tracker**: a one-job file that exists so the repository still lists it.
  Never edit a tracker; never add build steps to a contract.
- A **profile** says *how* to build: build command, artifact globs, signing mode, Java version. It lives in
  the central catalog, keyed by the sha256 of the contract file.
- **Outcomes:** `.github/workflows/README.md` has badge URLs; per-run logs are on the `workflow-outcomes` branch.

## The rule that surprises everyone: binding is by hash

A contract whose sha256 is **not** registered in `HereLiesAz/workflows` (`scripts/semantic_catalog.py`) is bound
to an inert hand-off that succeeds and does nothing. So enabling a release workflow is always two repositories,
in this order:

1. Run `python3 scripts/render-contracts.py --name "My App" --package com.me.app` (add `--all` for desktop and web).
   It prints, per workflow, the sha256 and the exact `source_hashes` and `PURPOSE_PROFILES` entries.
2. Open a PR in **HereLiesAz/workflows** adding them. Run its checks (`python3 scripts/test_*.py`, the
   `ruamel.yaml==0.18.15` requirement applies). Merge it.
3. Only then: `python3 scripts/render-contracts.py ... --write`, commit the contract files, uncomment the slug in
   `.github/workflow-request.yml`. The next sync registers and binds them.

Changing a contract's text changes its hash: re-register it, or it falls back to the inert hand-off.

## Checklist before a release workflow can work

~~~
Requirement                                    Why
---------------------------------------------  ----------------------------------------------------------------
./gradlew + gradle/wrapper/ committed          central workflows run `chmod +x gradlew` and `./gradlew`
version.properties (versionMajor/Minor/        the central version contract reads and writes it; the app reads
  Patch/Build); the build reads it             it for versionName/versionCode (see androidApp/build.gradle.kts)
R8 on for release (isMinifyEnabled = true)     the Play workflow requires mapping.txt and fails without it
no signingConfig in Gradle                     signing is injected: -Pandroid.injected.signing.*
compileSdk matching the Compose artifacts      newer Compose needs compileSdk 37.1+ (androidApp uses 37.2)
secrets (names only; values live in the        KEYSTORE_RAW, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD;
  target environment)                          Play adds PLAY_SERVICE_ACCOUNT_JSON
~~~

Release tags are **bare versions** (`0.1.0`, no `v`), grouped per `MAJOR.MINOR.PATCH`; exact four-part build tags
are immutable. The in-app update check accepts either form.

## Profiles for this template (what `render-contracts.py` emits)

~~~
Workflow                Build                                        Output
----------------------  -------------------------------------------  -----------------------------------------------
android-github-release  ./gradlew :androidApp:assembleRelease          androidApp/build/outputs/apk/release/*.apk
android-play-release    ./gradlew :androidApp:bundleRelease            androidApp/build/outputs/bundle/release/*.aab
desktop-package         :desktopApp:packageDeb / packageDmg / Msi      desktopApp/build/compose/binaries/main/{deb,dmg,msi}
github-pages-deploy     ./gradlew :webApp:wasmJsBrowserDistribution    webApp/build/dist/wasmJs/productionExecutable
~~~

`desktopApp` ships macOS installers, which reject a `MAJOR` of 0, so the installer version is `1.<minor>.<patch>`
while `0.x` is the app version (override with `-PdesktopPackageVersion`).

## Rules for changing central behaviour

- Do not implement workflows here. Describe the general capability in `new_workflow_request` and submit it to
  HereLiesAz/workflows (generalised: no repository names, package ids or paths hard-coded; reuse catalog secrets).
- A new secret needs a catalog entry with a plain-language purpose and a preflight message that names it.
- Do not poll for results or sleep on CI. Subscribe to the PR; events wake you. End your turn when nothing is left.
- Retired and deleted workflows go: do not keep dead contracts, trackers or tests for them. The central
  `workflow-hygiene-audit` reports legacy, disabled, deleted, duplicate and same-sort-of-output workflows;
  a workflow that a central one fully covers is deleted, and one that does more is merged into it first.

## When a central run fails

1. Read the badge in `.github/workflows/README.md`, then `runs/<run-id>/<attempt>/outcome.json` on `workflow-outcomes`.
2. "Hand-off succeeded, nothing happened": the contract hash is unregistered (see above).
3. "No such file gradlew": commit the wrapper. "mapping.txt not found": enable R8 for release.
4. A GitHub status stays pending: a central run is queued or the sync has not bound the file yet.
