/* 梵音殿 · Obenno — service worker
   策略：
   1) 页面：网络优先（拿到最新 HTML），断网或请求失败才回落缓存；
   2) 静态资源：缓存优先 + 后台静默更新；
   3) 安装只预缓存极小的外壳，不再预下载 index.html / 字体 / 大图（首访少下约 4.5 MB）；
   4) 2026-11-23：缓存名由 fxy-v30 改为 obenno-v31，换代后旧缓存自动清除，离线兜底页换为新的 404。
   5) 2026-12-18：缓存名改为 obenno-v32，随邮件订阅入口上线刷新静态资源。
   6) 2026-12-31：缓存名改为 obenno-v33；预缓存清单改用实际被页面引用的 site.webmanifest，删除重复且无人引用的 manifest.json。
*/
const CACHE = 'obenno-v33';
const SHELL = [
  './404.html',
  './site.webmanifest',
  './assets/icon-192.png',
  './assets/apple-touch-icon.png'
];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) {
    return c.addAll(SHELL);
  }).catch(function () {}));
  self.skipWaiting();
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function isNavigation(req) {
  if (req.mode === 'navigate') return true;
  var u = new URL(req.url);
  return u.pathname === '/' || /\/index\.html$/.test(u.pathname);
}

function put(req, res) {
  if (!res || res.status !== 200 || (res.type !== 'basic' && res.type !== 'default')) return;
  var copy = res.clone();
  caches.open(CACHE).then(function (c) { c.put(req, copy); }).catch(function () {});
}

/* —— 推送通知（后端 Web Push 触发；无推送事件时不触发） —— */
self.addEventListener('push', function (e) {
  var fallback = { title: '梵音殿 OBENNO', body: '今日功课：上香、诵咒、叩钟、静坐，做一件即可。' };
  var data = fallback;
  try { data = e.data ? e.data.json() : fallback; } catch (err) { data = fallback; }
  var opts = {
    body: data.body || fallback.body,
    icon: '/assets/icon-192.png',
    badge: '/assets/icon-192.png',
    data: { url: '/' }
  };
  e.waitUntil(self.registration.showNotification(data.title || fallback.title, opts));
});

self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || '/';
  e.waitUntil(self.clients.matchAll({ type: 'window' }).then(function (list) {
    for (var i = 0; i < list.length; i++) { if (list[i] && list[i].focus) { return list[i].focus(); } }
    return self.clients.openWindow(url);
  }));
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (url.pathname.indexOf('/cdn-cgi/') === 0) return;

  if (isNavigation(req)) {
    e.respondWith(fetch(req).then(function (res) { put(req, res); return res; }).catch(function () {
      return caches.match(req, { ignoreSearch: true }).then(function (hit) {
        return hit || caches.match('./404.html').then(function (p) {
          return p || new Response('离线，且本页尚未缓存。', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
        });
      });
    }));
    return;
  }

  e.respondWith(caches.match(req).then(function (hit) {
    var network = fetch(req).then(function (res) { put(req, res); return res; });
    if (hit) {
      network.catch(function () {});
      return hit;
    }
    return network.catch(function () {
      return new Response('', { status: 504 });
    });
  }));
});
