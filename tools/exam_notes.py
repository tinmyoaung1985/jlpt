#!/usr/bin/env python3
"""Fill `j` of every reading item in exam.json: the notes under the passage, as in the real exam.

A word beyond the item's level that is written with kanji gets *1, *2 ... where it first appears, and is explained under
the passage in Japanese that stays within the level. The explanations are kept in
tools/exam_notes.json ({level: {word: explanation}}); null = needs no note.
j = [[text number, end, word, reading, explanation], ...] in reading order; texts are numbered
title, passage (table cells one by one), then each question followed by its options.
Run by exam_words.py. Prints words that still need a note, and notes that use a word beyond the level.
"""
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import exam_words as W
MAX=12
import wakachi
def run():
    KJ=re.compile('[一-鿿]'); KL={k[0]:W.LV.index(k[1]) for k in json.load(open(W.R+'kanji.json',encoding='utf8'))['k']}
    N=json.load(open(W.R+'tools/exam_notes.json',encoding='utf8')); d=json.load(open(W.R+'exam.json',encoding='utf8')); miss={}; n=0
    for x in d:
        if x.get('s')!='R': continue
        lv=W.LV.index(x['lv']); M=N.get(x['lv'],{}); seen=set(); J=[]; rd={w[0]:w[1] for w in x.get('w',[])}
        for i,t in enumerate([x['n'],*W.texts(x)]):
            for k,w,l,h,y,a,b in W.words(t):
                if h in seen: continue
                r=y if k=='app' else W.G[w][0] if W.G.get(w) else ''
                if not KJ.search(t[a:b]): continue          # written in kana: no note (owner's rule, 30 Dec 2026)
                if M.get(h): seen.add(h); o=w in W.AL and not w.endswith('する') or h==w+'に'; y0=r or rd.get(h,''); J.append([i,b,w if o else h,y0[:-1] if o and h[-1]=='な' and w[-1]!='な' else y0,M[h]])
                elif h not in M and k=='app' and W.LV.index(l)>lv and not W.bad(h,x['lv']): miss.setdefault((x['lv'],h),t[:40])
        # words the tokenizer cuts differently (idioms): look for them as written
        for h,e in M.items():
            if not e or h in seen: continue
            s=h[:-2] if h.endswith('する') else h[:-1] if len(h)>3 and h[-1] in 'うくぐすつぬぶむる' else h
            if not KJ.search(s): continue
            for i,t in enumerate([x['n'],*W.texts(x)]):
                a=t.find(s)
                if a>=0 and not(len(s)==1 and KJ.search(t[max(0,a-1):a]+t[a+1:a+2])):
                    seen.add(h); J.append([i,a+len(s),h,rd.get(h,'') or (W.G.get(h) or [''])[0],e]); break
        # no fixed limit, about five or six is usual (owner's rule, 2 Jan 2027); MAX only stops a runaway list: the passage itself before the
        # questions, then words with a kanji beyond the level, then the words furthest above the level
        if len(J)>MAX:
            q0=1+sum(sum(map(len,p)) if isinstance(p,list) else 1 for p in x['p'])
            hard=lambda s: any(KJ.match(c) and KL.get(c,9)>lv for c in s)
            gap=lambda h: (W.LV.index(W.H[h][0]) if h in W.H else 5)-lv
            J=sorted(J,key=lambda j:(j[0]>=q0,not hard(j[2]),-gap(j[2]),j[:2]))[:MAX]
        J.sort(key=lambda j:j[:2])
        if x['lv'] in wakachi.LVS: J=[[*j[:4],wakachi.text(j[4])] for j in J]      # a space between phrases
        x['j']=J; n+=len(J)
    open(W.R+'exam.json','w',encoding='utf8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
    print('notes:',n)
    for (l,h),t in miss.items(): print('  needs a note in exam_notes.json (or null):',l,h,'|',t)
    for l,m in N.items():
        for h,e in m.items():
            b=[c for c in e or '' if KJ.match(c) and KL.get(c,9)>W.LV.index(l)]
            if b: print('  kanji beyond the level in the note:',l,h,''.join(b),'|',e)
            for k,w,q,g,*_ in W.words(e or ''):
                if k=='app' and W.LV.index(q)>W.LV.index(l) and not W.bad(g,l): print('  note beyond its level:',l,h,'uses',g,q,'|',e)
if __name__=='__main__': run()
