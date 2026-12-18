# Desktop app

`desktopApp` is the shared Compose UI in a native window, packaged with Compose Desktop (jpackage).

~~~bash
./gradlew :desktopApp:run            # run
./gradlew :desktopApp:hotRun         # run with hot reload (docs/HOT_RELOAD.md)
./gradlew :desktopApp:packageDeb     # Linux installer (also packageDmg on macOS, packageMsi on Windows)
~~~

The Linux `.deb` needs `fakeroot` on the build machine (`sudo apt-get install fakeroot`); the central `desktop-package` profile installs it. Installers are built per operating system, which is why the central `desktop-package` workflow uses an OS matrix.
Installer versions need `MAJOR.MINOR.PATCH` and macOS rejects a `MAJOR` of 0, so `0.x` ships as `1.x` in the
installer metadata only (`-PdesktopPackageVersion` overrides). Builds are unsigned; document the Gatekeeper and
SmartScreen prompts in your release notes.
