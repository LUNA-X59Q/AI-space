// Bump the version whenever the cached app shell changes.
const prefix = 'ai-space-lake-'
const version = prefix + 'v3'
const root = self.registration.scope
const files = [
  './', 'manifest.webmanifest', 'public/style.css', 'public/world.js',
  'public/audio.js', 'public/app.js', 'public/install.js',
  'public/music/moonlit-lake.mp3', 'public/music/soft-landing.mp3', 'public/music/blue-hour.mp3',
  'public/icon-180.png', 'public/icon-192.png', 'public/icon-512.png'
].map(path => new URL(path, root).href)

// addAll commits the batch only after every download succeeds.
async function fillCache(urls) {
  const cache = await caches.open(version)
  await cache.addAll(urls.map(url => new Request(url, {cache: 'reload'})))
}

self.addEventListener('install', event => {
  event.waitUntil(fillCache(files).then(() => self.skipWaiting()))
})

self.addEventListener('message', event => {
  if (event.data !== 'refresh' || !event.ports[0]) return
  const port = event.ports[0]
  event.waitUntil(fillCache(files).then(
    () => port.postMessage(true),
    () => port.postMessage(false)
  ))
})

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith(prefix) && key !== version) await caches.delete(key)
    }
    await self.clients.claim()
  })())
})

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return
  const url = new URL(event.request.url)
  if (event.request.mode === 'navigate') {
    url.search = ''
    if (url.href === root + 'index.html') url.href = root
  }
  if (!files.includes(url.href)) return
  event.respondWith((async () => {
    const cache = await caches.open(version)
    return (await cache.match(url.href)) || fetch(event.request)
  })())
})
