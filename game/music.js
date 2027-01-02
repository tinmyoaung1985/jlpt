/* MUSIC: tunes written for this game. In TU and ST a number is a note of the scale and a dot holds it. */
const SC5=[146.83,164.81,196,220,246.94,293.66,329.63,392,440,493.88,587.33],IN5=[146.83,155.56,196,220,233.08,293.66,311.13,392,440,466.16,587.33];
const TU=['5.674.3.','234.3...','6.786.5.','4.3.2...','8.765.6.','654.5...','3.456.54','3.2.3...'],LO=[0,2,0,3,4,3,2,0];
const ST=['5...4.2.','3.......','2.3.5...','4.......'];
const pluck=(f,n,v)=>{tone(M,f,n,v,'triangle',.75);tone(M,f*2,n,v*.35,'sine',.35);tone(M,f*3.01,n,v*.12,'sine',.12)},flute=(f,n,v,l)=>{tone(M,f*2,n,v,'sine',l,1,.07);tone(M,f*4,n,v*.12,'sine',l*.8,1,.09)},taiko=(n,v)=>tone(M,120,n,v,'sine',.3,.42),clack=(n,v)=>tone(M,1300,n,v,'square',.035,.7);
function play(){if(!ac||ac.state!=='running')return;const t=ac.currentTime;if(nextT<t-.3)nextT=t+.05;while(nextT<t+.35){
 const b=bar,T=tune,e={build:.3,study:.48,flee:.145,party:.215,rest:.1}[T],q=(c)=>c==='.'?-1:+c;
 if(T==='rest');else if(T==='study'){[...ST[b%4]].forEach((c,i)=>q(c)>=0&&pluck(IN5[q(c)],nextT+i*e,.2));tone(M,IN5[b%2?3:0]/2,nextT,.16,'sine',e*7,1,.3)}
 else if(T==='flee'){for(let i=0;i<8;i++){pluck(IN5[[0,5,3,5,1,6,3,5][i]+(b%2?1:0)]*1.5,nextT+i*e,.15);i%2||taiko(nextT+i*e,i%4?.35:.6);clack(nextT+i*e,.05)}}
 else{const p=T==='party',L=TU[b%8];[...L].forEach((c,i)=>{if(q(c)<0)return;pluck(SC5[q(c)]*(p?1.1225:1),nextT+i*e,.2);if(p||b%16>7){let l=1;while(L[i+l]==='.')l++;flute(SC5[q(c)]*(p?1.1225:1),nextT+i*e,.055,l*e*.95)}});
  const r=SC5[LO[b%8]]/2*(p?1.1225:1);[0,3,4,6].forEach(i=>pluck(r*(i==3||i==6?1.5:1),nextT+i*e,.13));taiko(nextT,p?.55:.2);if(p){[3,4,6].forEach(i=>taiko(nextT+i*e,.38));[0,2,4,5,6].forEach(i=>clack(nextT+i*e,.045))}else clack(nextT+4*e,.03)}
 nextT+=8*e;bar++}}
const music=t=>{if(t!==tune){tune=t;bar=0;if(ac)nextT=Math.min(nextT,ac.currentTime+.6)}};
