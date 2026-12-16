// Only production distributions get a generated service worker.
if ("serviceWorker" in navigator && window.isSecureContext) {
  fetch("./service-worker.js", { method: "HEAD", cache: "no-store" })
    .then(response => {
      if (response.ok && /javascript/.test(response.headers.get("content-type") || "")) {
        return navigator.serviceWorker.register("./service-worker.js");
      }
    })
    .catch(error => console.warn("Offline installation unavailable", error));
}
