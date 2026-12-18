# Lessons

Patterns learned from corrections and failures. Add one after every correction; read before starting.

## Central workflows

- A contract is bound by the sha256 of its text. An unregistered contract binds to an inert hand-off that succeeds and does nothing. Register the hash and profile in `HereLiesAz/workflows` before committing the contract. (`scripts/render-contracts.py`)
- Changing a contract's text changes its hash. Re-register it.
- The central Android workflows run `./gradlew`. A repository without the wrapper fails on its first run.
- The Play workflow requires an R8 `mapping.txt`: enable `isMinifyEnabled` for release.
- Signing is injected (`-Pandroid.injected.signing.*`); do not add a `signingConfig`.
- Central release tags are bare versions (`0.1.0`), not `v0.1.0`.
- A trigger on `version.properties` loops: the central workflows commit that file.

## Builds

- Newer Compose artifacts can require a higher `compileSdk` (37.1+ at Compose BOM 2026.12). Bump deliberately and rebuild.
- `compileSdk { version = release(37) { minorApiLevel = 2 } }` is the AGP 9 syntax for a minor API level.
- `InputStream.readNBytes` needs API 33; minSdk is 28. Lint catches it: run `lintDebug`.
- A Maven mirror may answer 429 under load. Retry with backoff; it is not a build error.
- Kotlin/Wasm (`:webApp`) adds project repositories to download Node.js and Yarn, so `RepositoriesMode.FAIL_ON_PROJECT_REPOS` breaks `wasmJsBrowserDistribution`. The template uses `PREFER_PROJECT`.
- macOS installers reject a MAJOR of 0; desktop packaging maps 0.x to 1.x.

## Process

- Do not delete shared registry data on a guess: check whether anything else references it first.
- Heuristic checks need a filter system from day one (ignored items, thresholds, accepted-with-reason), or they drown the signal.
