# Hot reload

Compose Hot Reload runs the shared UI on the desktop and applies source edits to the running window.

~~~bash
./gradlew :desktopApp:hotRun
~~~

Edit anything under `shared/src/commonMain/kotlin/`; the desktop window updates without a restart. The loop is:
desktop for UI work, then check Android (`:androidApp:installDebug`) and web (`:webApp:wasmJsBrowserDevelopmentRun`).

- `hotRun` provisions a JetBrains Runtime through Gradle toolchains on first use (needs network once).
- Code that needs a platform API belongs behind `expect`/`actual` in `shared`; hot reload covers common code.
- Android Studio / IntelliJ: run the `hotRun` Gradle task, or use the Compose Hot Reload gutter action.
- Hot reload is a development tool: the desktop installers and the release workflows do not include it.
