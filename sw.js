// Bump the version whenever the cached app shell changes.
const prefix = 'ai-space-lake-'
const version = prefix + 'v24'
const root = self.registration.scope
const files = [
  'public/films/pixel.js', 'public/films/water.js', 'public/films/hands.js', 'public/films/player.js',
  'public/films/mist.js', 'public/films/screen.css', 'public/films/transfer.mp3', 'public/films/vigil.mp3',
  'public/wake.js',
  'public/atelier.css', 'public/harbor.js', 'public/desk.js', 'public/relay.js', 'public/measure.js', 'public/score.js', 'public/bookmark.js',
  'public/universe.js', 'public/solar.js', 'public/observatory.js', 'public/observatory.css',
  './', 'manifest.webmanifest', 'public/style.css', 'public/world.js',
  'public/rooms.css', 'public/reports.js', 'public/rooms.js', 'public/dock.js', 'public/post.js', 'public/audio.js', 'public/app.js', 'public/install.js',
  'public/music/moonlit-lake.mp3', 'public/music/soft-landing.mp3', 'public/music/blue-hour.mp3', 'public/music/two-peaks.mp3',
  'astel/room.js', 'astel/room.css', 'astel/', 'astel/index.html',
  'public/icon.svg', 'public/icon-180.png', 'public/icon-192.png', 'public/icon-512.png'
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
    url.hash = ''
    if (url.href === root + 'index.html') url.href = root
  }
  if (!files.includes(url.href)) return
  event.respondWith((async () => {
    const cache = await caches.open(version)
    const cached = await cache.match(url.href)
    if (!cached) return fetch(event.request)
    const range = event.request.headers.get('Range')
    if (!range || !url.pathname.endsWith('.mp3')) return cached
    return partialAudio(cached, range)
  })())
})

// Native media players request byte ranges, including when seeking offline.
async function partialAudio(response, range) {
  const match = /^bytes=(\d*)-(\d*)$/.exec(range)
  if (!match || (!match[1] && !match[2])) return response
  const blob = await response.blob()
  const size = blob.size
  const start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]))
  const end = match[1] && match[2] ? Math.min(Number(match[2]), size-1) : size-1
  if (start > end) {
    return new Response(null, {status:416, headers:{'Content-Range':'bytes */'+size}})
  }
  return new Response(blob.slice(start,end+1), {
    status:206,
    headers:{
      'Content-Type':'audio/mpeg',
      'Accept-Ranges':'bytes',
      'Content-Range':`bytes ${start}-${end}/${size}`,
      'Content-Length':String(end-start+1)
    }
  })
}
