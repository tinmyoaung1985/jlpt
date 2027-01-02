#!/usr/bin/env python3
"""Run this LAST, after every change to a .json file and after raising the version:  python3 tools/build.py

People who use the app then load only the files that really changed, not everything after each version.
1. exam.json (the file to edit) is cut into small files in exam/ : one per day of daily questions, and
   reading passages 40 by 40 for each level, with exam/index.json for the lists. The app reads those.
2. index.html gets HV (the version it was built for) and HH (a fingerprint of every data file).
If it is forgotten nothing breaks: HV no longer equals APPV, and the app loads all files whole again.
  python3 tools/build.py --check   exits 1 if a build is needed
"""
import json,hashlib,os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'; N=40
FILES=['data.json','quiz.json','furi.json','kanji.json','mock.json','vocab.json','vocab_n2.json','vocab_n3.json','vocab_n4.json','vocab_n5.json','strokes_n1.json','strokes_n2.json','strokes_n3.json','strokes_n4.json','strokes_n5.json']
J=lambda x: json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
H=lambda b: hashlib.sha1(b).hexdigest()[:8]
rd=lambda f: open(R+f,'rb').read()
def exam():
    d=json.loads(rd('exam.json')); old={}
    if os.path.exists(R+'exam/index.json'): old={x['id']:x['file'] for x in json.loads(rd('exam/index.json'))['items']}
    ids={x['id'] for x in d}; assert len(ids)==len(d),'an id is there twice in exam.json'
    put={}; size={}
    for i,f in old.items():
        if i in ids and f[0]=='r': size[f]=size.get(f,0)+1
    for x in d:                       # an item stays in its file, new ones go to the last file of the level
        if x['s']=='D': f='d-'+x['d'].replace('-','')
        elif x['id'] in old: f=old[x['id']]
        else:
            k=max([int(g.split('-')[2]) for g in size if g.startswith('r-'+x['lv']+'-')] or [1]); f=f"r-{x['lv']}-{k}"
            if size.get(f,0)>=N: f=f"r-{x['lv']}-{k+1}"
            size[f]=size.get(f,0)+1
        put.setdefault(f,[]).append(x)
    F={f+'.json':J(L) for f,L in put.items()}; at={x['id']:f for f,L in put.items() for x in L}
    flat=lambda p: ''.join(flat(q) for q in p) if isinstance(p,list) else p
    F['index.json']=J({'h':{f[:-5]:H(b) for f,b in sorted(F.items())},'items':[{**{k:x[k] for k in('id','lv','s','t','n','d') if k in x},'c':len(x['q']),'l':len(flat(x['p'])),'file':at[x['id']]} for x in d]})
    return F
def game():
    "the game's files are asked for with their fingerprint too, so a change loads only the files that changed"
    h=rd('game/index.html').decode()
    h=re.sub(r'(src|href)="([a-z]+\.(?:js|css))(?:\?h=\w*)?"',lambda m:'%s="%s?h=%s"'%(m[1],m[2],H(rd('game/'+m[2]))),h)
    vh={f[:-4]:H(rd('game/voices/'+f)) for f in sorted(os.listdir(R+'game/voices'))}
    return re.sub(r'const VH=\{.*?\};',lambda m:'const VH=%s;'%J(vh).decode(),h,count=1)
def run(check=False):
    F=exam(); h=rd('index.html').decode(); v=re.search(r"APPV='(\d+)'",h)[1]
    HH={f:H(rd(f)) for f in FILES}; HH['exam/index.json']=H(F['index.json'])
    n=re.sub(r"HV='\d*',HH=\{.*?\};",lambda m:"HV='%s',HH=%s;"%(v,J(HH).decode()),h,count=1)
    assert "HV='%s',HH="%v in n
    g=game(); same=n==h and g==rd('game/index.html').decode() and os.path.isdir(R+'exam') and set(os.listdir(R+'exam'))==set(F) and all(rd('exam/'+f)==b for f,b in F.items())
    if check: print('build up to date' if same else 'BUILD NEEDED: python3 tools/build.py'); return same
    os.makedirs(R+'exam',exist_ok=True)
    for f in os.listdir(R+'exam'):
        if f not in F: os.remove(R+'exam/'+f)
    for f,b in F.items():
        if not os.path.exists(R+'exam/'+f) or rd('exam/'+f)!=b: open(R+'exam/'+f,'wb').write(b)
    if n!=h: open(R+'index.html','w',encoding='utf8').write(n)
    if g!=rd('game/index.html').decode(): open(R+'game/index.html','w',encoding='utf8').write(g)
    assert rd('ver.txt').decode().strip()==v and 'jlpt-v'+v+"'" in rd('sw.js').decode(),'the version is not the same in ver.txt, index.html and sw.js'
    print('built for version',v,'·',len(F),'files in exam/'); return True
if __name__=='__main__': sys.exit(0 if run('--check' in sys.argv) else 1)
