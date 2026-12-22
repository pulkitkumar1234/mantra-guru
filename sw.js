// Saves the whole app on the device so it works without internet.
// Change VERSION with every update (and "Version" in index.html), so installed copies fetch the new files.
const VERSION = 'mantra-guru-3';
const FILES = [
  './', 'manifest.webmanifest', 'audio/guru.mp3', 'audio/tanpura.mp3', 'audio/flute.mp3', 'audio/rhythm.mp3',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  'fonts/mukta-devanagari-400-normal.woff2', 'fonts/mukta-devanagari-600-normal.woff2', 'fonts/mukta-devanagari-700-normal.woff2',
  'fonts/mukta-latin-400-normal.woff2', 'fonts/mukta-latin-600-normal.woff2', 'fonts/mukta-latin-700-normal.woff2',
  'fonts/tiro-devanagari-sanskrit-devanagari-400-normal.woff2', 'fonts/tiro-devanagari-sanskrit-latin-400-normal.woff2'
];

self.addEventListener('install', e => e.waitUntil(
  caches.open(VERSION)
    // ?v= gets past copies that GitHub's servers may still hold of the older files
    .then(c => Promise.all(FILES.map(async f => {
      const r = await fetch(f + '?v=' + VERSION, { cache: 'reload' });
      if (!r.ok) throw new Error(f + ' ' + r.status);
      await c.put(f, r);
    })))
    .then(() => self.skipWaiting())
));

self.addEventListener('activate', e => e.waitUntil((async () => {
  // other apps on the same address keep their caches
  const old = (await caches.keys()).filter(k => k.startsWith('mantra-guru-') && k !== VERSION);
  await Promise.all(old.map(k => caches.delete(k)));
  await self.clients.claim();
  // versions 1 and 2 cannot reload themselves, so do it for them
  if (old.some(k => /-[12]$/.test(k)))
    for (const c of await self.clients.matchAll({ type: 'window' })) c.navigate(c.url).catch(() => {});
})()));

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  const key = e.request.mode === 'navigate' ? './' : e.request;
  e.respondWith(caches.open(VERSION).then(c => c.match(key)).then(hit => hit || fetch(e.request)));
});
