# Web app (PWA)

`webApp` is the shared Compose UI compiled to Kotlin/Wasm, packaged as an installable progressive web app.

~~~bash
./gradlew :webApp:wasmJsBrowserDevelopmentRun        # dev server with live reload
./gradlew :webApp:wasmJsBrowserDistribution          # production site
~~~

The production site is `webApp/build/dist/wasmJs/productionExecutable`.

What makes it a PWA (all under `webApp/src/wasmJsMain/resources/`):

- `manifest.webmanifest`: name, `display: standalone`, colours, 192/512 px and maskable icons.
- `sw.js`: a service worker with stale-while-revalidate caching of same-origin GETs, so it works offline after a
  first visit. Bump `CACHE` when the shell changes shape.
- `index.html`: links the manifest, registers the worker (https or localhost only).

Replace `icons/*.png` and the names/colours in the manifest. Publishing to GitHub Pages is the central
`github-pages-deploy` workflow (disabled in `.github/workflow-request.yml` until you bind it; see
`docs/CENTRAL_WORKFLOWS.md`). Relative URLs are used throughout, so the site works under `/<repository>/`.
