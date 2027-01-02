/* CORE: small helpers used by every other file */
const $=i=>document.getElementById(i),mix=a=>{a=[...a];for(let i=a.length;i>1;){const j=Math.random()*i--|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const store={get(k,d){try{return JSON.parse(localStorage.getItem('muneage-'+k))??d}catch(e){return d}},set(k,v){try{localStorage.setItem('muneage-'+k,JSON.stringify(v))}catch(e){}}};
const r=(x,y,w,h,f,o='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${o}/>`,rep=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('');
