/* furigana built kanji by kanji: prints words whose joined reading looks wrong (small っ, ぱ/ば sounds). Run: node tools/furi_check.js */
const fs=require('fs');const R=require('path').join(__dirname,'..')+'/';const h=fs.readFileSync(R+'index.html','utf8');
const a=h.indexOf("const isK=c=>/[一-鿿"),b=h.indexOf('/* a word can be split over'),sk=h.indexOf("const CTX=[");
const code=h.slice(a,h.indexOf('const SKIP=',a))+h.slice(sk,b);
const FD=JSON.parse(fs.readFileSync(R+'furi.json'));
const segs=new Function('FD',code+';return segs')(FD);
const out=new Map();
const T=s=>{s=s.replace(/<rt[^>]*>.*?<\/rt>/g,'').replace(/<[^>]+>/g,'').replace(/[{}]/g,'');if(!/[一-鿿]/.test(s))return;const S=segs(s);
 for(let i=0;i<S.length-1;i++){const x=S[i],y=S[i+1];if(x[0]+x[1]!==y[0])continue;if(!(x[3]||y[3]))continue;
  const p=x[2].slice(-1),q=y[2][0];let f='';
  if('つち'.includes(p)&&x[2].length>1&&/[かきくけこさしすせそたちつてとはひふへほ]/.test(q))f='A';else if(p==='く'&&x[2].length>1&&/[かきくけこ]/.test(q))f='B';else if(p==='ん'&&/[はひふへほ]/.test(q))f='C';
  if(!f)continue;let l=i,r=i+1;while(l>0&&S[l-1][0]+S[l-1][1]===S[l][0])l--;while(r<S.length-1&&S[r][0]+S[r][1]===S[r+1][0])r++;
  const w=s.slice(S[l][0],S[r][0]+S[r][1]),k=f+' '+w+' '+S.slice(l,r+1).map(z=>z[2]+(z[3]?'':'*')).join('|');
  if(!out.has(k))out.set(k,[0,s.slice(Math.max(0,S[l][0]-10),S[r][0]+14)]);out.get(k)[0]++}};
const W=o=>{if(typeof o==='string')T(o);else if(o&&typeof o==='object')Object.values(o).forEach(W)};
for(const f of ['data','exam','quiz','kanji','vocab','vocab_n2','vocab_n3','vocab_n4','vocab_n5'])W(JSON.parse(fs.readFileSync(R+f+'.json')));
for(const m of h.matchAll(/[^<>'"`\n]*[一-鿿][^<>'"`\n]*/g))T(m[0]);
const L=[...out].sort().filter(([k,v])=>{const w=k.split(' ')[1];return w.length<=8&&v[1].trim()!==w});L.forEach(([k,v])=>console.log(k,'x'+v[0],v[1].replace(/\s+/g,' ')));console.log('words to look at',L.length);
