const C='jlpt-v235';
const SC='jlpt-strokes-1',SF=['n5','n4','n3','n2','n1'].map(l=>'strokes_'+l+'.json');
const FILES=['./','index.html','data.json','quiz.json','furi.json','kanji.json','exam.json','mock.json','vocab.json','vocab_n2.json','vocab_n3.json','vocab_n4.json','vocab_n5.json','silence.mp3','manifest.json','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C&&k!==SC).map(k=>caches.delete(k)))).then(()=>self.clients.claim()).then(()=>{caches.open(SC).then(async c=>{for(const f of SF)if(!await c.match(f))await c.add(f).catch(()=>{})})})));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  if(/\/strokes_n\d\.json$/.test(new URL(e.request.url).pathname)){e.respondWith(caches.open(SC).then(async c=>{const m=await c.match(e.request);if(m)return m;const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r}));return}
  e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});
