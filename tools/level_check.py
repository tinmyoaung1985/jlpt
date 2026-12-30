#!/usr/bin/env python3
"""Compare the reading items in exam.json with the length and types of the real exam (jlpt.jp, 大問のねらい).
  python3 tools/level_check.py ID ID ...   the named items; exits 1 if one is outside
  python3 tools/level_check.py             all items, only those outside
Length = characters of the passage without spaces, marks and braces; tables included, questions not.
"""
import json,os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
T={'N1':{'短文':(200,200),'内容理解':(500,500),'長文':(1000,1000),'統合理解':(600,600),'主張理解':(1000,1000),'情報検索':(700,700)},
   'N2':{'短文':(200,200),'内容理解':(500,500),'統合理解':(600,600),'主張理解':(900,900),'情報検索':(700,700)},
   'N3':{'短文':(150,200),'内容理解':(350,350),'長文':(550,550),'情報検索':(600,600)},
   'N4':{'短文':(100,200),'内容理解':(450,450),'情報検索':(400,400)},
   'N5':{'短文':(80,80),'内容理解':(250,250),'情報検索':(250,250)}}
flat=lambda p: ''.join(map(flat,p)) if isinstance(p,list) else p
def size(x): return len(re.sub(r'[\s{}]','',flat(x['p'])))
def judge(x):
    r=T[x['lv']].get(x['t'])
    if not r: return 'this type is not in the real exam of the level'
    lo,hi=round(r[0]*.85),round(r[1]*1.25); n=size(x)
    return '' if lo<=n<=hi else f'{n} characters, should be {lo}-{hi}'
if __name__=='__main__':
    ids=sys.argv[1:]; bad=0; d={x['id']:x for x in json.load(open(R+'exam.json',encoding='utf8')) if x['s']=='R'}
    for i in ids or d:
        m=judge(d[i]) if i in d else 'no such item'
        if m: bad+=1
        if m or ids: print(i,d[i]['t'] if i in d else '',m or f'ok ({size(d[i])})')
    print(bad,'outside'); sys.exit(1 if bad and ids else 0)
