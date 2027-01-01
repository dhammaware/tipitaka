// Giữ trang học Pātimokkha trong máy để học khi không có mạng. Chỉ lo các trang trong /patimokkha/.
// VERSION là mã băm của các tệp trong thư mục này, do tools/patimokkha_page.py ghi: tệp đổi thì người học nhận trọn bộ mới.
'use strict';
const VERSION = '2e6917be6f0b';
const PREFIX = 'patimokkha-', CACHE = PREFIX + VERSION;
// Tệp riêng của trang: luôn đi cùng một bộ, lấy từ máy trước
const OWN = ['/patimokkha/vi', '/patimokkha/en', '/patimokkha/study.css', '/patimokkha/study.js', '/patimokkha/rules.json'];
// Tệp dùng chung của Tipiṭaka: có mạng thì lấy bản mới, không có thì lấy bản trong máy. Phông chữ không đổi nên lấy từ máy trước.
const FONTS = ['Inter-base-400', 'Inter-base-600', 'Inter-ext-400', 'Inter-ext-600', 'NotoSerifMyanmar-400', 'NotoSerifMyanmar-600',
  'SourceSerif4-latin-400', 'SourceSerif4-latin-600', 'SourceSerif4-latin-ext-400', 'SourceSerif4-latin-ext-600', 'SourceSerif4-vietnamese-400', 'SourceSerif4-vietnamese-600'
].map((f) => '/assets/fonts/' + f + '.woff2');
const SHARED = ['tk.css', 'fonts.css', 'info-tip.css', 'tk.js', 'reader.js', 'info-tip.js', 'pali-script.js', 'i18n/languages.json', 'i18n/vi.json', 'i18n/en.json',
  'logo.svg', 'logo-dark.svg', 'logo-mark.svg', 'favicon.svg'].map((f) => '/assets/' + f);
const ALL = OWN.concat(FONTS, SHARED);
const WAIT_MS = 4000;   // mạng chậm quá mức này thì dùng bản trong máy

let filling = null;

async function tell(message) {
  for (const client of await self.clients.matchAll({ includeUncontrolled: true })) {
    if (new URL(client.url).pathname.startsWith('/patimokkha/')) client.postMessage(Object.assign({ type: 'patimokkha-offline', total: ALL.length }, message));
  }
}

// Câu trả lời đã qua chuyển hướng thì trình duyệt không cho dùng để mở trang, nên chép lại thành câu trả lời thường
async function store(cache, path, response) {
  const copy = response.redirected ? new Response(await response.blob(), { headers: response.headers }) : response;
  await cache.put(path, copy);
}

// Tải những tệp còn thiếu, đếm theo những gì thật sự đã có trong máy
async function fill() {
  const cache = await caches.open(CACHE);
  let have = 0, failed = false;
  for (const path of ALL) {
    try {
      if (!await cache.match(path)) {
        const response = await fetch(path, { cache: 'no-cache' });
        if (!response.ok) throw new Error(path + ': ' + response.status);
        await store(cache, path, response);
      }
      have++;
      await tell({ have });
    } catch (e) { failed = true; }
  }
  await tell({ have, failed });
  if (failed) throw new Error('chưa tải đủ');
}
function fillOnce() {
  if (!filling) filling = fill().finally(() => { filling = null; });
  return filling;
}

self.addEventListener('install', (e) => e.waitUntil(fillOnce().then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  for (const name of await caches.keys()) if (name.startsWith(PREFIX) && name !== CACHE) await caches.delete(name);
  await self.clients.claim();
})()));
self.addEventListener('message', (e) => { if (e.data === 'status') e.waitUntil(fillOnce().catch(() => {})); });

async function fromNetwork(event, path) {
  const cache = await caches.open(CACHE), saved = await cache.match(path);
  const fresh = fetch(event.request).then(async (r) => { if (r.ok) await store(cache, path, r.clone()); return r; });
  event.waitUntil(fresh.catch(() => {}));
  if (!saved) return fresh;
  const late = new Promise((done) => setTimeout(done, WAIT_MS, saved));
  return Promise.race([fresh.then((r) => (r.ok ? r : saved), () => saved), late]);
}
async function fromDevice(event, path) {
  return await (await caches.open(CACHE)).match(path) || fetch(event.request);
}
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url), path = url.pathname.replace(/\.html$/, '');
  if (e.request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (OWN.includes(path) || FONTS.includes(path)) e.respondWith(fromDevice(e, path));
  else if (SHARED.includes(path)) e.respondWith(fromNetwork(e, path));
});
