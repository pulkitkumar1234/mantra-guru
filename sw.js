// Saves the whole app on the device so it works without internet.
// Change VERSION with every update, so installed copies fetch the new files.
const VERSION = 'mantra-guru-2';
const FILES = [
  './', 'manifest.webmanifest', 'audio/guru.mp3', 'audio/tanpura.mp3', 'audio/flute.mp3', 'audio/rhythm.mp3',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  'fonts/mukta-devanagari-400-normal.woff2', 'fonts/mukta-devanagari-600-normal.woff2', 'fonts/mukta-devanagari-700-normal.woff2',
  'fonts/mukta-latin-400-normal.woff2', 'fonts/mukta-latin-600-normal.woff2', 'fonts/mukta-latin-700-normal.woff2',
  'fonts/tiro-devanagari-sanskrit-devanagari-400-normal.woff2', 'fonts/tiro-devanagari-sanskrit-latin-400-normal.woff2'
];

self.addEventListener('install', e => e.waitUntil(
  caches.open(VERSION)
    .then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))
    .then(() => self.skipWaiting())
));

self.addEventListener('activate', e => e.waitUntil(
  caches.keys()
    // other apps on the same address keep their caches
    .then(keys => Promise.all(keys.filter(k => k.startsWith('mantra-guru-') && k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
));

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  const key = e.request.mode === 'navigate' ? './' : e.request;
  e.respondWith(caches.open(VERSION).then(c => c.match(key)).then(hit => hit || fetch(e.request)));
});
