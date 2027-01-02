const C='jlpt-v287',DC='jlpt-data-1';
const FILES=['./','index.html'],KEEP=['silence.mp3','manifest.json','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(async c=>{await c.addAll(FILES);for(const f of KEEP){const m=await caches.match(f);if(m)await c.put(f,m);else await c.add(f)}}).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C&&k!==DC).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==location.origin||u.pathname.endsWith('/ver.txt'))return;
  /* data files: the address changes when the content does (?h=, see tools/build.py), so a stored copy is always right */
  /* when the new copy takes over 5 seconds and an older one is stored, the older one opens now and the new one is stored for the next opening ('reload': the page's own background loading, which waits for the new one) */
  if(u.searchParams.has('h')){e.respondWith((async()=>{const c=await caches.open(DC),m=await c.match(e.request);if(m)return m;
    const o=(await c.matchAll(e.request,{ignoreSearch:true})).pop();
    if(!o){const r=await fetch(e.request);if(r.ok){const k=r.clone();c.put(e.request,k).catch(()=>{})}return r}
    const n=fetch(u.href).then(async r=>{if(!r.ok)throw 0;await c.put(u.href,r.clone());return r}).catch(()=>o);
    if(e.request.cache==='reload')return n;
    return Promise.race([n,new Promise(r=>setTimeout(()=>r(o),5000))])})());return}
  e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});
