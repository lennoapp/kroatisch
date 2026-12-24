/* Offline-Betrieb: Die Seite kommt zuerst aus dem Netz (so kommen Updates von selbst an), ohne oder bei langsamem Netz aus dem Speicher. */
const CACHE = 'pricamo-5edffd77cd';
const DATEIEN = ["./", "app.webmanifest", "archivo-600-ext.woff2", "archivo-600.woff2", "archivo-800-ext.woff2", "archivo-800.woff2", "atkinson-400-ext.woff2", "atkinson-400.woff2", "atkinson-700-ext.woff2", "atkinson-700.woff2", "icon-180.png", "icon-192.png", "icon-512.png"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(DATEIEN.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('pricamo-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (e.request.mode === 'navigate') {
    e.respondWith((async () => {
      const alt = await caches.match('./');
      const netz = fetch(e.request).then(async r => {
        if (r.ok) await (await caches.open(CACHE)).put('./', r.clone());
        return r;
      });
      if (!alt) return netz;
      netz.catch(() => {});
      const warten = new Promise(ok => setTimeout(ok, 2500, alt));
      return Promise.race([netz.then(r => r.ok ? r : alt), warten]).catch(() => alt);
    })());
    return;
  }
  e.respondWith(caches.match(e.request).then(r => r || fetch(e.request)));
});
