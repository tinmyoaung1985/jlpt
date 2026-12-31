const C='jlpt-v268',DC='jlpt-data-1';
const FILES=['./','index.html'],KEEP=['silence.mp3','manifest.json','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(async c=>{await c.addAll(FILES);for(const f of KEEP){const m=await caches.match(f);if(m)await c.put(f,m);else await c.add(f)}}).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C&&k!==DC).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==location.origin||u.pathname.endsWith('/ver.txt'))return;
  /* data files: the address changes when the content does (?h=, see tools/build.py), so a stored copy is always right */
  if(u.searchParams.has('h')){e.respondWith(caches.open(DC).then(async c=>{const m=await c.match(e.request);if(m)return m;try{const r=await fetch(e.request);if(r.ok)await c.put(e.request,r.clone());return r}catch(x){const o=await caches.match(e.request,{ignoreSearch:true});if(o)return o;throw x}}));return}
  e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});
