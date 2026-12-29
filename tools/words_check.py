"""Structure checks for the word lists. Run: python3 tools/words_check.py
--pairs N M  prints the synonym pairs N..M (synp then synp2) with both Burmese meanings, for reading."""
import json,sys,os,collections
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
F=[('N1','vocab'),('N2','vocab_n2'),('N3','vocab_n3'),('N4','vocab_n4'),('N5','vocab_n5')]
V={l:json.load(open(os.path.join(R,f+'.json'),encoding='utf8')) for l,f in F}
na=lambda s:s[:-1] if s.endswith('な') and len(s)>1 else s
head=collections.defaultdict(list);same=collections.defaultdict(list);bad=0
for l,v in V.items():
    H=set(v.get('hide',[]))
    if len(v['w'])!=len(v['rd']):print('LENGTH',l,'w and rd differ');bad+=1
    for g in v['g']:
        for x in g[2]:
            for i in x[1]:
                if i>=len(v['w']) or i in H:print('GROUP',l,x[0],'points to a missing or hidden word',i);bad+=1
    for i,w in enumerate(v['w']):
        if i in H:continue
        h=na(w[0] or w[1]);head[h].append((l,w));head[h+'@'+na(w[1])].append((l,w));same[(h,na(w[1]))].append((l,i,w[2]))
d=V['N1'];S=[list(p) for p in d['synp']+d['synp2']]
if '--pairs' in sys.argv:
    k=sys.argv.index('--pairs');a,b=int(sys.argv[k+1]),int(sys.argv[k+2])
    m=lambda t:' / '.join(f'{l} {w[2]}' for l,w in head[na(t)]) or '-'
    for i,(p,q) in enumerate(S[a:b],a):print(i,p,'=',q,'|',m(p),'|',m(q))
    print('pairs in all',len(S));sys.exit()
for k,L in same.items():
    if len(L)>1:print('DUPLICATE',k[0],k[1],L);bad+=1
fs=lambda K:collections.Counter(frozenset(map(na,p)) for k in K for p in d[k])
s,r,a=fs(['synp','synp2']),fs(['relp']),fs(['antp','antp2'])
for n,x,y in(('synonym and related',s,r),('synonym and opposite',s,a)):
    for p in x.keys()&y.keys():print('BOTH',n,*p);bad+=1
for p in s:
    if any(na(t) not in head for t in p):print('UNKNOWN WORD in a pair',*p);bad+=1
print('synonym pairs',len(S),'related',len(d['relp']),'problems',bad)
