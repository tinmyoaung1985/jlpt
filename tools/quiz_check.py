#!/usr/bin/env python3
"""Check quiz.json: no grammar question may repeat, or closely follow, an example sentence of its pattern in data.json.

  python3 tools/quiz_check.py                 # exits 1 and lists the problems
  python3 tools/quiz_check.py --few N1 20     # the 20 patterns of a level with the fewest gap sentences
  python3 tools/quiz_check.py --few --star N1 10   # the same for sentence ordering
"""
import json,re,html,difflib,collections,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
Q=json.load(open(R+'quiz.json',encoding='utf8')); D=json.load(open(R+'data.json',encoding='utf8'))
def cl(t):
    t=re.sub(r'<rt[^>]*>.*?</rt>','',t,flags=re.S); t=re.sub(r'<span class="lab">.*?</span>','',t); return html.unescape(re.sub(r'<[^>]+>','',t)).strip()
n=lambda s:re.sub(r'[\s、。「」（）()＿★　①-⑳]','',s)
EX={}; NAME={}
for lv in ('N1','N2','N3','N4','N5'):
    for g in D[lv]:
        for it in g['items']:
            i=f"{lv}-{it['no']}"; NAME[i]=cl(it['p']); EX[i]=[n(cl(m)) for m in re.findall(r'<div class="jp">(.*?)</div>',it['e'],flags=re.S)]
ALL={e for v in EX.values() for e in v}
if '--few' in sys.argv:
    kind='star' if '--star' in sys.argv else 'fill'; lv,k=sys.argv[-2],int(sys.argv[-1]); c=collections.Counter(x['id'] for x in Q[kind])
    if kind=='star':
        for i in sorted((i for i in EX if i[:2]==lv and any(x['id']==i for x in Q['fill'])),key=lambda i:c[i])[:k]: print(i,NAME[i],'|',' / '.join(x['pre']+''.join(x['ch'])+x['post'] for x in Q['star'] if x['id']==i))
        sys.exit()
    for i in sorted((i for i in EX if i[:2]==lv and c[i]),key=lambda i:c[i])[:k]: print(i,NAME[i],'|',' / '.join(''.join(a for a,_ in x['s']) for x in Q['fill'] if x['id']==i))
    sys.exit()
bad=[]; seen=set()
for kind,L in (('fill',[(x,''.join(a for a,_ in x['s'])) for x in Q['fill']]),('star',[(x,x['pre']+''.join(x['ch'])+x['post']) for x in Q['star']])):
    for x,t in L:
        if x['id'] not in EX: bad.append((kind,'unknown id',x['id'])); continue
        r=max((difflib.SequenceMatcher(None,n(t),e).ratio() for e in EX[x['id']]),default=0)
        if n(t) in ALL or r>.8: bad.append((kind,'too close to an example',x['id'],t))
        if (kind,n(t)) in seen: bad.append((kind,'twice',x['id'],t))
        seen.add((kind,n(t)))
        if kind=='fill' and x['a']!='…'.join(a for a,h in x['s'] if h): bad.append((kind,'answer does not match the gap',x['id'],t))
        if kind=='star' and len({c.strip('、。') for c in x['ch']})<4: bad.append((kind,'two pieces are the same',x['id'],t))
        if kind=='star' and len(x['ch'])!=4: bad.append((kind,'needs 4 pieces',x['id'],t))
print('(before pushing: python3 tools/build.py, see tools/STANDARD.md)'); print('fill',len(Q['fill']),'star',len(Q['star']),'problems',len(bad)); [print(' ',*b) for b in bad]; sys.exit(bool(bad))
