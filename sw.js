/* Gemeente-app: opent snel en werkt zonder internet met alles wat al eens geopend is. */
/* de notentekenaar en de instrumenten zijn groot en blijven daarom bij een nieuwe versie van de app gewoon staan */
const VT='gemeente-noten-6.5',KT='gemeente-klank-4',C='gemeente-v92',KERN=['./','manifest.json','icon-192.png','data/agenor-Regular.woff2','data/agenor-Bold.woff2','data/gilroy-Bold.woff2','data/roboto.woff2','data/roboto-i.woff2','data/ssl/index.js','data/ssl/2027h1.js','data/ssl/wijding-2027h1.js','data/egw/index.js','data/egwk/index.js','data/liederen.js','data/noten.js','data/jezus.js','data/kanaal.js','data/dagtekst.js','data/plannen.js','data/verhalen.js','data/studies.js','data/overons.js'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>Promise.all(KERN.map(u=>c.add(new Request(u,{cache:'reload'})).catch(()=>{})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('gemeente-')&&x!==C&&x!==VT&&x!==KT).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
/* eerst het net, na ms de bewaarde versie */
function net(req,sleutel,ms){return new Promise(g=>{let klaar=false;const oud=()=>caches.open(C).then(c=>c.match(sleutel)).then(m=>{if(!klaar&&m){klaar=true;g(m)}return m});const t=setTimeout(oud,ms);
 fetch(req).then(r=>{clearTimeout(t);if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put(sleutel,k))}if(!klaar){klaar=true;g(r)}},()=>{clearTimeout(t);oud().then(m=>{if(!klaar&&!m){klaar=true;g(Response.error())}})})})}
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('/sw.js'))return;
 if(r.mode==='navigate'){e.respondWith(net(new Request(u.pathname,{cache:'no-cache'}),'./',3500));return}
 const vast=u.pathname.endsWith('/data/verovio.js')?VT:/\/data\/(klank|kaart)\//.test(u.pathname)?KT:0;if(vast){e.respondWith(caches.open(vast).then(c=>c.match(r,{ignoreSearch:true}).then(m=>m||fetch(r).then(x=>{if(x.ok)c.put(r,x.clone());return x}))));return}
 if(u.pathname.endsWith('/content/gemeente.js')){e.respondWith(net(r,'content/gemeente.js',4000));return}
 if(u.pathname.endsWith('/data/youtube.js')){e.respondWith(net(r,'data/youtube.js',4000));return}
 /* de app vraagt een andere versie dan hier bewaard is: niet het oude bestand geven */
 if(/^\?v(ers)?\d+$/.test(u.search)&&u.search!=='?'+C.slice(9)){e.respondWith(net(r,u.origin+u.pathname,8000));return}
 e.respondWith(caches.open(C).then(c=>c.match(r,{ignoreSearch:true}).then(m=>{const n=fetch(r).then(x=>{if(x.ok)c.put(r,x.clone());return x});if(m){e.waitUntil(n.catch(()=>{}));return m}return n})))});
