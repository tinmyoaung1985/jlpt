#!/usr/bin/env python3
"""Fill `f` of every reading item in exam.json: furigana for the words beyond the item's level.
They are shown at all times, also before answering, as in the real exam.

f = [[text number, start, kanji, reading], ...]; texts are numbered title, passage
(table cells one by one), then each question followed by its options.
Beyond the level = listed at a higher level, not in the N5-N1 lists (has a gloss), or
written with a kanji of a higher level. Readings come from the app's own furigana code.
Only where it is needed (the owner's wish of 31 December 2026: a reading can give the answer away):
- the word has a kanji beyond the level; a hard word in kanji the learner knows gets none;
- once per item, at the first place in the passage; in a question or option only if the passage has not shown it.
Run by exam_words.py; run again after any change to a passage. Needs node.
"""
import json,re,subprocess,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import exam_words as W
KJ=json.load(open(W.R+'kanji.json',encoding='utf8'))['k']
KL={k[0]:W.LV.index(k[1]) for k in KJ}
KUN={k[0]:{re.split('[.．・(（-]',y)[0].strip('-~～') for y in k[4]} for k in KJ}
def easy(k,r,n):
    "a kanji the learner knows, with its ordinary reading, inside a harder word or phrase (手 in 手を抜く)"
    return len(k)==1 and KL.get(k,9)<max(n,1) and any(y==r or y.startswith(r) for y in KUN.get(k,()))
K=re.compile('[一-鿿々]')
def need(f,n,seen):
    "f = [text number, start, kanji, reading]"
    if not any(KL.get(c,9)>n for c in f[2] if K.match(c) and c!='々'): return False
    if f[0]==0: return True          # the title does not count as the first place
    if (f[2],f[3]) in seen: return False
    seen.add((f[2],f[3])); return True
def texts(x):
    yield x['n']; yield from W.texts(x)
def readings(T):
    h=open(W.R+'index.html',encoding='utf8').read()
    js=h[h.index('const isK=c=>'):h.index('/* a word can be split over several text nodes')]
    js='let FD=JSON.parse(require("fs").readFileSync(process.argv[1]));'+js+';console.log(JSON.stringify(JSON.parse(require("fs").readFileSync(0,"utf8")).map(segs)))'
    return json.loads(subprocess.run(['node','-e',js,W.R+'furi.json'],input=json.dumps(T),capture_output=True,text=True,check=True).stdout)
def spans(t,lv):
    n=W.LV.index(lv); S=[]; low=set()
    for k,w,l,h,y,a,b in W.words(t):
        if k=='app':
            if W.LV.index(l)>n and not W.bad(h,lv): S.append((a,b,w))
            elif W.LV.index(l)<=n and all(c in h for c in w if K.match(c)): low.update(range(a,b))
        elif W.G.get(w): S.append((a,b,w))
    c={i for a,b,_ in S for i in range(a,b)}
    S+=[(m.start(),m.end(),m[0]) for m in K.finditer(t) if m.start() not in c and KL.get(m[0],9)>n and m[0]!='々']
    return S
def run(show=False):
    d=json.load(open(W.R+'exam.json',encoding='utf8')); R=[x for x in d if x.get('s')=='R']
    A=[(x,i,t) for x in R for i,t in enumerate(texts(x))]; G=readings([t for *_,t in A])
    for x in R: x['f']=[]
    for (x,i,t),g in zip(A,G):
        S=spans(t,x['lv'])
        for a,l,r,q in g:
            if K.search(t[a:a+l]) and not easy(t[a:a+l],r,W.LV.index(x['lv'])) and any(a<e and b<a+l for b,e,_ in S): x['f'].append([i,a,t[a:a+l],r])
            if show and q and any(a<e and b<a+l for b,e,_ in S): print('single-kanji guess',x['lv'],t[max(0,a-6):a+l+6],t[a:a+l],r)
        got={j for a,l,*_ in g for j in range(a,a+l)}
        for b,e,w in S:
            for j in range(b,e):
                if K.match(t[j]) and j not in got: print('no reading for',t[j],'in',t[max(0,b-5):e+5])
    for x in R:
        n=W.LV.index(x['lv']); seen=set(); x['f']=[f for f in x['f'] if need(f,n,seen)]
    open(W.R+'exam.json','w',encoding='utf8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
    print('furigana beyond level:',{l:sum(len(x['f']) for x in R if x['lv']==l) for l in reversed(W.LV)})
if __name__=='__main__': run('--show' in sys.argv)
