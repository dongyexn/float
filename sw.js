/* 홈 화면 앱: network first (always the newest build when online), cached copy when offline */
const C='isle-3d-v736-snd12',A=['./','./manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(A)));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x!=='float-ttl'/* 타이틀의 내 섬 그림 */&&x!=='float-pk'/* 큰 자료 조각은 페이지가 스스로 관리한다(uinote/load/pk.js) */).map(x=>caches.delete(x)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin||/\/pk\/\w+\.bin$/.test(r.url))return;
  e.respondWith(fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));}return res;}).catch(()=>caches.match(r).then(m=>m||caches.match('./'))));});
