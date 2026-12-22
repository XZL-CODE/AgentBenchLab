/* 离线版本：构建时自动填入文件清单。只缓存本应用自己的文件，不碰你的内容。 */
const VERSION = '__VERSION__';
const FILES = __FILES__;
const CACHE = `jinnang-files-${VERSION}`;

self.addEventListener('install', (e) => {
  e.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE);
      // 分批取，避免一次发出几百个请求
      for (let i = 0; i < FILES.length; i += 24) {
        await Promise.all(
          FILES.slice(i, i + 24).map(async (f) => {
            const res = await fetch(f, { cache: 'no-cache' });
            if (!res.ok) throw new Error(`${f}: ${res.status}`);
            await cache.put(f, res);
          }),
        );
      }
      await self.skipWaiting();
    })(),
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    (async () => {
      for (const k of await caches.keys()) if (k.startsWith('jinnang-files-') && k !== CACHE) await caches.delete(k);
      await self.clients.claim();
    })(),
  );
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (e.request.mode === 'navigate') {
    // 服务器开着就用最新的页面，没开就用离线版本
    e.respondWith(
      fetch(e.request)
        .then((res) => (res.ok ? res : Promise.reject(new Error(String(res.status)))))
        .catch(async () => (await caches.match('./index.html', { cacheName: CACHE })) ?? Response.error()),
    );
    return;
  }
  e.respondWith(caches.match(e.request, { cacheName: CACHE, ignoreSearch: true }).then((hit) => hit ?? fetch(e.request)));
});
