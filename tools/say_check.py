#!/usr/bin/env python3
"""Are the words, grammar patterns and example sentences read aloud with the right reading?
  python3 tools/say_check.py            every place where the reading may be wrong
  python3 tools/say_check.py N2-72 V-88 only these ids (shows the text that goes to the voice)
The phone voice itself cannot be heard here. The text sent to it is taken from the app's own code (index.html),
read by a Japanese dictionary (UniDic), and compared with the furigana / reading that the app shows.
A difference is a suspicion, not a proof: judge each one. Places judged right stand in tools/say_ok.txt.
Needs node and `pip install fugashi unidic-lite`.
"""
import json,os,re,subprocess,sys,difflib
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
JS=r'''
const fs=require('fs'),R=process.argv[1],h=fs.readFileSync(R+'index.html','utf8'),J=f=>JSON.parse(fs.readFileSync(R+f));
const cut=(a,b)=>{const i=h.indexOf(a),j=h.indexOf(b,i);if(i<0||j<0)throw a;return h.slice(i,j)};
const F=new Function(cut('const clean=t=>','const IOS=/iP(hone')+cut('const noSp=','async function jaSpeak')+';return {clean,gsay,waM,exSay,jread,wsay,spk}')();
const segs=new Function('FD',cut('const isK=c=>','/* a word can be split over several text nodes')+';return segs')(J('furi.json'));
const kana=t=>{let o='',p=0;for(const [a,l,r] of segs(t)){if(a<p)continue;o+=t.slice(p,a)+r;p=a+l}return o+t.slice(p)};
const out=[],G=J('data.json'),strip=t=>t.replace(/<span class="lab[^>]*>[\s\S]*?<\/span>/g,''),rub=t=>F.clean(t.replace(/<ruby[^>]*>[\s\S]*?<rt[^>]*>([\s\S]*?)<\/rt>[\s\S]*?<\/ruby>/gi,'$1'));
for(const lv of ['N1','N2','N3','N4','N5'])for(const g of G[lv])for(const x of g.items){const id=lv+'-'+x.no;out.push([id,'pattern',F.clean(x.p),kana(rub(x.p)),F.spk(F.gsay(x.p))]);
 for(const m of (x.e||'').matchAll(/<div class="jp">([\s\S]*?)<\/div>/g)){const t=F.clean(strip(m[1]));out.push([id,'example',t,kana(t),F.spk(F.waM(t))])}}
for(const [f,p] of [['vocab.json','V-'],['vocab_n2.json','V2-'],['vocab_n3.json','V3-'],['vocab_n4.json','V4-'],['vocab_n5.json','V5-']]){const D=J(f),HD=new Set(D.hide||[]);D.w.forEach((w,i)=>{if(HD.has(i))return;const o={h:w[0]||w[1],k:w[0],y:w[1],ex:w[6]};out.push([p+i,'word',o.h,F.jread(o),F.spk(F.wsay(o))]);if(w[6]){const t=F.clean(w[6][0]);out.push([p+i,'example',t,kana(t),F.spk(F.exSay(o))])}})}
console.log(JSON.stringify(out));
'''
import fugashi
T=fugashi.Tagger()
H=lambda s:''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s)
NRM=str.maketrans('はへをづぢゎ','わえおずじわ')
# where only the dictionary differs: phone voices read these the usual way
SAME=[('わたくし','わたし'),('にっぽん','にほん'),('にぽん','にほん'),('あす','あした'),('ゆう','いう'),('ようひ','ようび'),('なんも','なにも'),('なんか','なにか'),('よんがつ','しがつ'),('きゅうじ','くじ'),('ななじ','しちじ'),('ふじやま','ふじさん'),('ふそく','ぶそく')]
def norm(s):
    s=re.sub('[^ぁ-んー]','',H(s))
    for a,b in SAME: s=s.replace(a,b)
    return s.translate(NRM)
def read(t):
    o=''
    for w in T(t):
        k=getattr(w.feature,'kana',None)
        o+=w.surface if not re.search('[一-鿿々0-9０-９]',w.surface) or not k or k=='*' else k
    return norm(o)
def items():
    p=subprocess.run(['node','-e',JS,R],capture_output=True,text=True)
    if p.returncode: sys.exit(p.stderr[-800:])
    return json.loads(p.stdout)
def main():
    A=items(); ids=set(sys.argv[1:]); f=R+'tools/say_ok.txt'
    OK={l.rstrip('\n') for l in open(f,encoding='utf8')} if os.path.exists(f) else set(); n=0
    for i,kind,shown,want,said in A:
        if ids:
            if i in ids: print(i,kind,'|',shown,'| to the voice:',said,'| read:',read(said))
            continue
        if f'{i}\t{shown}' in OK: continue
        a,b=norm(want),read(said); bad=[]
        if re.search('[0-9０-９]',shown): continue        # numbers are written with figures in the furigana
        if ' / ' in shown or '／' in shown: a=b            # alternatives are joined for the voice
        if a!=b:
            for op,x,y,u,v in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
                if op!='equal': bad.append(f'{a[max(0,x-2):y+2]} -> {b[max(0,u-2):v+2]}')
        if re.search('いう(?:え[にでのはわ]|ち[にはわの])',said): bad.append('い+う is heard as ゆう')
        if bad: n+=1; print(i,kind,'|',shown,'| to the voice:',said if said!=shown else '=','|','; '.join(bad))
    if not ids: print('texts read:',len(A),'· to look at:',n)
if __name__=='__main__': main()
