// Space 360 service worker: lets the installed app open with no internet.
// The page is checked online first so updates arrive; three.js comes from the cache.
const VERSION = 's360-2026-12-30-sim1';
const CORE = ['./', './index.html', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png', './icons/maskable-512.png', './icons/apple-touch-icon.png', './icons/favicon-48.png'];
const LIBS = ['https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.module.js',
  'https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.core.js',
  'https://cdn.jsdelivr.net/npm/three@0.188.0/examples/jsm/controls/OrbitControls.js'];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSION);
    await c.addAll(CORE);
    await Promise.all(LIBS.map(async u => { try { const r = await fetch(u, { mode: 'cors' }); if (r.ok) await c.put(u, r); } catch (_) {} }));
    self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== VERSION) await caches.delete(k);
    await self.clients.claim();
  })());
});

const timeout = (ms) => new Promise((_, no) => setTimeout(() => no(new Error('slow')), ms));

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // Libraries: cache first, they never change for this version number.
  if (url.hostname === 'cdn.jsdelivr.net') {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
      if (r.ok) { const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
      return r;
    })));
    return;
  }
  if (url.origin !== self.location.origin) return; // videos, NASA pages: always online
  // big texture files stream from the network and are not kept; small 2K maps and the asset lists are kept for offline use
  if (url.pathname.includes('/assets/') && !/\/2k_|lroc_color_2k|\.json$/.test(url.pathname)) return;
  // The app's own files: network first (4 s), then the saved copy.
  e.respondWith((async () => {
    const c = await caches.open(VERSION);
    try {
      const r = await Promise.race([fetch(req), timeout(4000)]);
      if (r && r.ok) c.put(req.mode === 'navigate' ? './index.html' : req, r.clone());
      return r;
    } catch (_) {
      return (await c.match(req, { ignoreSearch: true })) ||
        (req.mode === 'navigate' ? await c.match('./index.html') : undefined) ||
        new Response('Offline', { status: 503, statusText: 'Offline' });
    }
  })());
});
