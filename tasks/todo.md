# Template plan and review

## Done

- [x] Compose Multiplatform structure: `shared` (Android, desktop, Wasm), `androidApp`, `desktopApp`, `webApp`
- [x] Latest stable dependencies in `gradle/libs.versions.toml` (AGP 9.5.3, Kotlin 2.5.0, Compose 1.13.0, Hot Reload 1.3.0)
- [x] Version from `version.properties` for Android and desktop; R8 on for release; Gradle wrapper
- [x] Daily update check with notification (Android), shared `SemVer` with tests
- [x] Compose Hot Reload on the desktop module (`docs/HOT_RELOAD.md`)
- [x] PWA: manifest, service worker, icons (`docs/PWA.md`); desktop installers (`docs/DESKTOP.md`)
- [x] Central workflows: request menu with the extras present but disabled; `scripts/render-contracts.py` and its test; `docs/CENTRAL_WORKFLOWS.md`
- [x] Agent instructions and working agreements in `AGENTS.md`

## Review

Verified locally: see the README "Verified" section for what was and was not run. Open risk: the PWA production build (:webApp:wasmJsBrowserDistribution) has not been run end to end.

## Open

- [ ] Replace the placeholder icons and names (`scripts/rename.py`).
- [ ] Publish a first release so the update check has something to find.
