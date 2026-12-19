"""Tạo sw.js từ danh sách GAMES trong index.html: python gen_sw.py"""
import re, time
s = open('index.html', encoding='utf8').read()
urls = ['/'] + re.findall(r"\{ url: '(/[a-z0-9-]+/)'", s)
urls += ['/manifest.webmanifest', '/icons/icon-192.png', '/icons/icon-512.png']
ver = time.strftime('%Y%m%d%H%M')
sw = r"""/* Service worker: lưu các game để chơi khi không có mạng. Tạo bởi gen_sw.py */
const VER = 'gg-__VER__', CORE = __URLS__;
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(VER).then(c => Promise.all(CORE.map(u => c.add(new Request(u, { cache: 'reload' })).catch(() => { }))))); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('gg-') && k !== VER).map(k => caches.open(k).then(old => old.keys().then(rs => caches.open(VER).then(nw => Promise.all(rs.map(r => nw.match(r).then(m => m ? 0 : old.match(r).then(res => res && nw.put(r, res)))))))).then(() => caches.delete(k))))).then(() => self.clients.claim())); });
const netFirst = async req => { const c = await caches.open(VER); try { const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 4000); const r = await fetch(req, { signal: ctl.signal }); clearTimeout(t); if (r.ok) c.put(req, r.clone()); return r; } catch (e) { const m = await c.match(req, { ignoreSearch: true }); if (m) return m; throw e; } };
const cacheFirst = async req => { const c = await caches.open(VER), m = await c.match(req); if (m) return m; const r = await fetch(req); if (r.ok || r.type === 'opaque') c.put(req, r.clone()); return r; };
self.addEventListener('fetch', e => { const req = e.request; if (req.method !== 'GET' || req.headers.has('range') || req.cache === 'no-store') return; const u = new URL(req.url);
  if (u.origin === location.origin) e.respondWith(netFirst(req));
  else if (/cdn\.jsdelivr\.net|storage\.googleapis\.com|fonts\.(googleapis|gstatic)\.com/.test(u.host)) e.respondWith(cacheFirst(req)); });
""".replace('__VER__', ver).replace('__URLS__', repr(urls).replace("'", '"'))
open('sw.js', 'w', encoding='utf8', newline='\n').write(sw)
print(len(urls), 'urls', ver)
