/* Service Worker der Physiologie-App: Seite zuerst aus dem Netz (immer aktuell), offline aus dem Speicher.
   Gleiche Domain wie andere Apps (leonyx23.github.io) → nur Caches mit Präfix "physiologie-" anfassen. */
const CACHE = 'physiologie-v1';
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
const FRIST = 3000; /* Wackel-Empfang: so lange aufs Netz warten, dann die gespeicherte Seite zeigen */

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith('physiologie-') && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  const netz = fetch(req).then((res) => {
    if (res.ok) { const copy = res.clone(); return caches.open(CACHE).then((c) => c.put(req, copy)).then(() => res); }
    return res;
  });
  const gespeichert = () => caches.match(req).then((hit) => hit || caches.match('index.html'));
  e.waitUntil(netz.catch(() => {}));  // Speicher auch dann auffrischen, wenn schon die gespeicherte Seite angezeigt wird
  const sicher = netz.catch(gespeichert);
  if (req.mode !== 'navigate') {
    e.respondWith(sicher);
    return;
  }
  const frist = new Promise((ok) => setTimeout(ok, FRIST)).then(() => caches.match(req)).then((hit) => hit || sicher);
  e.respondWith(Promise.race([sicher, frist]));
});
