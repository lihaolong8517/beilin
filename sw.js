/* 中医碑林 · 添加到桌面的最小 Service Worker
   它存在的唯一理由：Chrome 要求「可安装网页」必须注册一个带 fetch 处理器的 SW。
   这里故意不缓存、不拦截，所有请求照常走网络 —— 页面更新永远即时生效，
   不会出现「装了桌面图标还看到旧版」的问题；代价是离线打不开。 */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function () { /* 放行：不调用 respondWith，浏览器按默认网络请求处理 */ });
