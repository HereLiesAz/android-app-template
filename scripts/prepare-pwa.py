#!/usr/bin/env python3
"""Generate a content-versioned, scope-local offline cache for the built PWA."""
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

site = Path("shared/build/dist/wasmJs/productionExecutable")
if not (site / "index.html").is_file() or not (site / "templateApp.js").is_file():
    raise SystemExit("Build the production Wasm distribution first.")
files = sorted(p for p in site.rglob("*") if p.is_file() and p.name != "service-worker.js")
if any(p.is_symlink() for p in files):
    raise SystemExit("Unexpected symlink in PWA output.")
digest = hashlib.sha256()
assets = []
for path in files:
    relative = path.relative_to(site).as_posix()
    digest.update(relative.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    assets.append("./" + quote(relative, safe="/"))
prefix = "template-pwa-" + digest.hexdigest()[:20]
(site / "service-worker.js").write_text(
    "const VERSION = " + json.dumps(prefix) + ";\n"
    "const ASSETS = " + json.dumps(assets) + ";\n"
    """const PREFIX = self.registration.scope + "template-pwa-";
const CACHE = self.registration.scope + VERSION;
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(ASSETS)));
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys
    .filter(key => key.startsWith(PREFIX) && key !== CACHE)
    .map(key => caches.delete(key)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", event => {
  if (event.request.method !== "GET" || !event.request.url.startsWith(self.registration.scope)) return;
  event.respondWith(caches.open(CACHE).then(async cache => {
    if (event.request.mode === "navigate") {
      try { return await fetch(event.request); }
      catch { return await cache.match("./index.html") || Response.error(); }
    }
    return await cache.match(event.request) || fetch(event.request);
  }));
});
""", encoding="utf-8")
(site / ".nojekyll").touch()
