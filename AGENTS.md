## Workflow outcomes and events

Before polling GitHub, read what the repo already records.

- **Where to look:** `.github/workflows/README.md` has a table with one outcome badge per workflow (Execution: Central or Local). Each badge URL on `workflows.hereliesaz.workers.dev` returns the latest outcome. Append `&view=run` for the run itself.
- **Logs:** per-run `outcome.json` and `logs.zip` live on the `workflow-outcomes` branch under `runs/<run-id>/<attempt>/`. Fetch the branch and read them before guessing why a run failed. Central hand-off runs are trackers, not execution.
- **Hooking in:** do not poll or sleep. Subscribe to the PR (`subscribe_pr_activity`). CI results, reviews and comments arrive as events. When nothing is left to do, end your turn. An event wakes you.
- **Bots:** summaries and "review unavailable" notices are information, not tasks. Act only on a finding you have verified.
- **Honesty:** if you could not run a check, say so. A pending check is not a passing one.

## Android application standards

- Start with Compose Multiplatform: shared UI and business logic in commonMain, Android platform services in app, desktop sandbox for Hot Reload. Keep Play-only APIs out of shared and GitHub builds. Android is the default distribution; desktop/PWA releases remain disabled until requested.
- Use latest **stable compatible** versions for every direct dependency, plugin, wrapper and SDK; verify authoritative releases and the Kotlin/AGP/Gradle/Compose matrix. Never use dynamic versions, alpha/beta/RC, snapshots or SHA dependencies as a substitute for stable releases. Document unavoidable compatibility pins, their source and the condition to remove them. Review transitive vulnerabilities; run builds and tests before merging upgrades. Do not reduce versions just to make CI green.
- Prefer a version catalog and checked-in verified Gradle wrapper. Use built-in Android Kotlin with AGP 9+ and the Android KMP library plugin for shared modules. Keep Android edge-to-edge or explicitly hide bars; respect safe insets, touch/stylus/mouse, keyboard, resizing and accessibility. Maintain responsive UI; no hard-coded system-bar offsets.
- Use the actual app label, icon and package identity. Reuse AzNavRail where navigation needs it and the standalone AzUpdateChecker for updates; wire existing updater UI to its query API instead of duplicating checks. Play builds query Play only, GitHub builds query GitHub, unrelated stores/debug are suppressed by default.
- No credentials, personal data or signing keys in Git. Ask for permissions only when needed; minimize exported components, storage and network authority. Keep legal/privacy docs accurate and app-specific. Use current stable platform APIs and test actual release/R8 builds.
- Four-part release versions and Android versionCode are exclusively allocated by central workflows. Preserve version.properties, lifetime build high-water mark and immutable exact build tags. Do not implement local publishing, bump logic, force tags or destructive release replacement.

## Engineering and verification

- Inspect current source, architecture and call sites before editing; grep for equivalent behavior before introducing symbols or files. Preserve KDocs and existing docs, tests and unrelated changes. Verify every documented behavior against code. Test expected values independently of implementation; before marking a TODO done, confirm a non-test caller.
- State original reasons for architectural decisions; flag drift. Before pushing, enumerate invariants with actual file:line enforcement or state unenforced. Run focused tests, relevant build and a cold independent GLEE audit on substantial changes; verify findings rather than accepting them blindly. Explicitly disclose unavailable checks. End with changed paths from git status (or the remote diff when no checkout is available).
- Work one feature at a time, preserve state in the repository, use branch/PR and verify merged commit and actual CI. Address review findings and failures at their source. Do not poll, sleep or add runner-consuming tracker workflows. A hand-off is not a successful central build.
- Read docs/WORKFLOWS.md before changing workflow setup. New general implementations, secret declarations, profiles and trigger admissions belong in HereLiesAz/workflows. Only local CI is allowed by default, declared using ci-report. Never copy central release executors into this repository.
