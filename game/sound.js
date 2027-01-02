/* SOUND: volume, voices (files in voices/, o_ = owner, d_ = carpenter), knocking, barking, xylophone */
let ac;
const VO=['o_oya','o_last','o_kora','o_good','o_go','o_mig','o_ha','d_yoi','d_yosh','d_shi','d_run','d_ob','d_mou','d_yat','d_tada'];
let vol={m:store.get('vm',45),v:store.get('vv',85)},M,V,duck,buf={},tune='build',bar=0,nextT=0,tick=0;
const ctx=()=>{if(ac)return ac;try{try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}ac=new(window.AudioContext||webkitAudioContext)();const out=ac.createDynamicsCompressor();out.connect(ac.destination);M=ac.createGain();duck=ac.createGain();V=ac.createGain();M.connect(duck).connect(out);V.connect(out);setVol();clearInterval(tick);for(const k of VO){if(buf[k])continue;fetch('voices/'+k+'.mp3?h='+(VH[k]||'0')).then(x=>{if(!x.ok)throw 0;return x.arrayBuffer()}).then(a=>ac.decodeAudioData(a,x=>buf[k]=x,()=>{})).catch(()=>{})}nextT=ac.currentTime+.15;tick=setInterval(play,90)}catch(e){ac=null}return ac};
const setVol=()=>{if(M){M.gain.value=(vol.m/100)**1.4*2.4;V.gain.value=(vol.v/100)**1.4*1.25}};
/* phones let sound begin only inside a tap, and may stop it after a call or another app: a stopped player that does not come back is replaced by a new one at the next tap */
let stuck=0;
const wake=()=>{if(document.hidden)return;if(stuck&&ac&&ac.state!=='running'){try{ac.close()}catch(e){}ac=null}stuck=0;const c=ctx();if(!c)return;if(c.state!=='running'){c.resume().catch(()=>{});try{const s=c.createBufferSource();s.buffer=c.createBuffer(1,1,22050);s.connect(c.destination);s.start(0)}catch(e){}setTimeout(()=>{if(ac===c&&c.state!=='running')stuck=1},500)}};
['touchend','pointerup','click','keydown'].forEach(e=>addEventListener(e,wake,{capture:true,passive:true}));
document.addEventListener('visibilitychange',()=>{if(ac&&!document.hidden){stuck=ac.state!=='running';ac.resume().catch(()=>{})}else if(ac)ac.suspend().catch(()=>{})});
const tone=(out,f,n,v,type,len,to=1,at=.004)=>{const o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.setValueAtTime(f,n);if(to!==1)o.frequency.exponentialRampToValueAtTime(f*to,n+len*.7);g.gain.setValueAtTime(.0001,n);g.gain.exponentialRampToValueAtTime(v,n+at);g.gain.exponentialRampToValueAtTime(.0001,n+len);o.connect(g).connect(out);o.start(n);o.stop(n+len+.03)};
const snd=(f,t=0,v=.45,type='triangle',to=.5,len=.16)=>{if(ac&&V)tone(V,f,ac.currentTime+t,v,type,len,to)};
const bark=t=>{for(const[a,b]of[[0,1],[.2,.9]]){snd(620*b,t+a,.3,'sawtooth',.35,.12);snd(310*b,t+a,.35,'square',.5,.1);snd(1250*b,t+a,.08,'sawtooth',.4,.06)}};
const voice=(k,t=0)=>{if(!ac)return;if(!buf[k])return;const n=ac.currentTime+t,s=ac.createBufferSource(),d=buf[k].duration;s.buffer=buf[k];s.connect(V);s.start(n);duck.gain.cancelScheduledValues(n);duck.gain.setTargetAtTime(.18,n,.03);duck.gain.setTargetAtTime(1,n+d,.25);const e=$(k[0]=='o'?'ow':'DKf');setTimeout(()=>e.classList.add('talk'),t*1000);setTimeout(()=>e.classList.remove('talk'),(t+d)*1000)};
/* right answer: a small wooden xylophone run */
const chime=s=>{if(ac)[0,2,4].forEach((d,i)=>{const f=[523.25,587.33,659.25,783.99,880,1046.5,1174.7,1318.5,1568,1760,2093,2349][Math.min(11,s-1+(d>>1)+(i==2))]*.75;tone(V,f,ac.currentTime+.62+i*.085,.3,'sine',.3);tone(V,f*4,ac.currentTime+.62+i*.085,.07,'sine',.07)})};
