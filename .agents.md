## Workflow outcomes and events

Before polling GitHub, read what the repo already records.

- **Where to look:** `.github/workflows/README.md` has a table with one outcome badge per workflow (Execution: Central or Local). Each badge URL on `workflows.hereliesaz.workers.dev` returns the latest outcome. Append `&view=run` for the run itself.
- **Logs:** per-run `outcome.json` and `logs.zip` live on the `workflow-outcomes` branch under `runs/<run-id>/<attempt>/`. Fetch the branch and read them before guessing why a run failed. Central hand-off runs are trackers, not execution.
- **Hooking in:** do not poll or sleep. Subscribe to the PR (`subscribe_pr_activity`). CI results, reviews and comments arrive as events. When nothing is left to do, end your turn. An event wakes you.
- **Bots:** summaries and "review unavailable" notices are information, not tasks. Act only on a finding you have verified.
- **Honesty:** if you could not run a check, say so. A pending check is not a passing one.

## Working agreements

How work is done in this repository. These are requirements, not suggestions.

- **Answer shape.** Solution only: no preamble, no explanation unless asked, no repetition. Concise and precise. If it can be inferred, let it be.
- **Scope.** No unsolicited changes. Ask before assuming scope; suggest before acting. No regressions.
- **Plan first** for anything non-trivial (three or more steps, or an architectural choice): write the plan to `tasks/todo.md` as checkable items, then build. If it goes sideways, stop and re-plan.
- **Verify before done.** Never mark work complete without proving it: run the tests and the build, and say plainly what you could not run.
- **Docs and regression tests move with the code.** Every behaviour change updates the documentation and adds or adjusts a regression test in the same change. Retired or deleted workflows and the tests that only covered them are deleted, not kept.
- **Latest stable dependencies.** Check versions against the registries (Maven Central, Google Maven, the Gradle Plugin Portal) rather than memory; never leave a pre-release in `gradle/libs.versions.toml`. Rebuild after a bump: a newer Compose can raise the required `compileSdk`.
- **Lessons.** After any correction, add the pattern to `tasks/lessons.md` and, where possible, a test that fails if it recurs. Read it at the start of a session.
- **Simplicity.** Smallest change that fixes the root cause. No temporary fixes. Ask whether there is a more elegant way before presenting non-trivial work.
- **Markdown.** Code blocks inside Markdown files use tildes (`~~~`), not backticks.
- **Do not wait.** Anything handled by CI or another system is not blocking: keep working through the todo list instead of idling on a result.

## Central workflows

Everything executable lives in `HereLiesAz/workflows`. Read `docs/CENTRAL_WORKFLOWS.md` before touching `.github/`.

- Do not add workflow implementations here. `.github/workflows/` holds only trigger contracts and the trackers the sync writes.
- Enable a workflow by listing it in `.github/workflow-request.yml`. Release workflows also need their contract hash and build profile merged into `HereLiesAz/workflows` **first** (`python3 scripts/render-contracts.py`); an unregistered contract is bound to an inert hand-off that silently does nothing.
- Release prerequisites: committed Gradle wrapper, `version.properties`, R8 on for release (Play needs `mapping.txt`), no Gradle `signingConfig` (signing is injected), secrets set by name in the target environment.
- To change central behaviour, describe the general capability in `new_workflow_request` and submit it to `HereLiesAz/workflows`; keep it repository-agnostic.
- Prefer `workflow-hygiene-audit` before adding automation: a workflow that a central one already covers is deleted, and one that does more is merged into the central workflow first.

## Project layout

~~~
shared/       common Compose UI (Android, desktop, web) and pure logic; tests in commonTest
androidApp/   Android application: R8, version from version.properties, daily update check
desktopApp/   Compose Desktop window and installers; Compose Hot Reload (docs/HOT_RELOAD.md)
webApp/       Kotlin/Wasm PWA (docs/PWA.md)
scripts/      render-contracts.py (central onboarding), rename.py (new app from this template)
docs/         CENTRAL_WORKFLOWS.md, HOT_RELOAD.md, PWA.md, DESKTOP.md
tasks/        todo.md (plan and review), lessons.md
~~~

Run `./gradlew :shared:desktopTest :androidApp:testDebugUnitTest` and `python3 scripts/test_render_contracts.py` before declaring work done.
