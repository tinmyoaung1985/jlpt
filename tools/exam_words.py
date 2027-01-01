#!/usr/bin/env python3
"""Fill the study-word list `w` of every reading item in exam.json.

An entry is [word, reading, Burmese meaning]. When the word is in the app's own
vocabulary the meaning is left empty (""): the app looks the word up and links to it.
Words that are not in the app get their meaning from tools/exam_gloss.json
({"word": ["reading", "meaning"]}, or null for a word that needs no entry).

  pip install fugashi unidic-lite
  python3 tools/exam_words.py          # fills w, then f (exam_furi.py); prints words that still need a gloss
"""
import json,re,sys,os,collections
import fugashi
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
LV=['N5','N4','N3','N2','N1']; F={'N1':'vocab','N2':'vocab_n2','N3':'vocab_n3','N4':'vocab_n4','N5':'vocab_n5'}
hira=lambda s:''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ヶ' else c for c in s or '')
isk=lambda s:bool(re.search('[一-鿿々]',s))
norm=lambda s:re.sub(r'(?:（[^）]*）|\([^)]*\)|[~～〜])','',s)
H={}; Y=collections.defaultdict(list)
for l in LV:
    for w in json.load(open(R+F[l]+'.json',encoding='utf8'))['w']:
        h=w[0] or w[1]
        for a in dict.fromkeys([norm(h),re.sub('(な|する|と|に)$','',norm(h)) if len(norm(h))>2 else norm(h)]):
            H.setdefault(a,(l,h,w[1]))
        for a in dict.fromkeys([hira(norm(w[1])),re.sub('な$','',hira(norm(w[1])))]): Y[a].append((l,h,w[1]))
# another way of writing a word the app has: linked to that word, not listed as missing from the vocabulary
AL={"空しい": "むなしい", "仕掛け": "しかけ", "手持ちぶさた": "手持無沙汰な", "呼びかける": "呼び掛ける", "当てはまる": "あてはまる", "思いがけない": "思い掛けない", "勤勉": "勤勉な", "便せん": "便箋", "思いつく": "思い付く", "鳩": "ハト", "とりあえず": "取りあえず", "しっかりする": "しっかり", "うっかりする": "うっかり", "寝坊する": "寝坊", "わたす": "渡す", "たのむ": "頼む", "塩からい": "塩辛い", "さんせいする": "賛成", "出発する": "出発", "引っこす": "引っ越す", "引っこし": "引っ越し", "保存する": "保存", "はくしゅ": "拍手", "まん中": "真ん中", "あたたかい": "暖かい", "やわらかい": "柔らかい", "夕がた": "夕方", "先ぱい": "先輩", "意外に": "意外", "片づける": "片付ける", "鞄": "かばん", "りんご": "リンゴ", "飲みもの": "飲み物"}
for a,b in AL.items():
    if norm(b) in H: H[a]=H[norm(b)]
    else: print('alias target not in the app:',b)
T=fugashi.Tagger(); G=json.load(open(R+'tools/exam_gloss.json',encoding='utf8')) if os.path.exists(R+'tools/exam_gloss.json') else {}
for a in AL: G.pop(a,None)
SKIP={'助詞','助動詞','補助記号','記号','空白','接尾辞','接頭辞'}
def words(text):
    """yield (kind, word, level, head, reading, start, end) in order of appearance"""
    t=list(T(text)); i=0; at=[]; c=0
    for s in t: c=text.index(s.surface,c); at.append((c,c+len(s.surface))); c+=len(s.surface)
    while i<len(t):
        hit=None
        for n in range(min(6,len(t)-i),0,-1):
            seg=t[i:i+n]
            if any(s.feature.pos1 in('補助記号','記号','空白') for s in seg): continue
            if n==1 and seg[0].feature.pos1 in SKIP: continue
            if n>1 and seg[0].feature.pos1 in('助詞','助動詞'): continue
            pre=''.join(s.surface for s in seg[:-1]); la=seg[-1]; base=la.feature.orthBase or la.surface
            c=list(dict.fromkeys([pre+base,pre+la.surface])) if la.feature.pos1 in('動詞','形容詞') else list(dict.fromkeys([pre+la.surface,pre+base]))
            for a in c:
                if G.get(a) and n<=4: hit=(n,a,None); break
                if a in H and (n==1 or isk(a) or len(a)>3) and not(n==1 and len(a)==1 and not isk(a)): hit=(n,a,H[a]); break
            if not hit and not isk(pre+base):          # written in kana: accept only the word the dictionary means
                y=[v for v in Y.get(hira(pre+base),[]) if v[1]!='市内'];  # しない in kana is する + ない
                lem=re.sub('-.*','',la.feature.lemma or '') if n==1 else ''
                m=[x for x in y if norm(x[1]) in(lem,lem+'な')] or ([y[0]] if len(y)==1 and len(pre+base)>=3 and (n>1 or not isk(lem)) else [])
                if m: hit=(n,pre+base,m[0])
            if hit: break
        if hit:
            e=(at[i][0],at[i+hit[0]-1][1])
            yield ('app',hit[1],*hit[2],*e) if hit[2] else ('new',hit[1],None,hit[1],'',*e); i+=hit[0]; continue
        s=t[i]; f=s.feature
        if f.pos1 not in SKIP and f.pos2 not in('数詞','固有名詞') and f.pos1 not in('代名詞','感動詞') and (isk(s.surface) or f.pos1 in('動詞','形容詞','副詞','形状詞','名詞')):
            # join a run of kanji nouns / suffixes: that is how an unlisted compound is learnt
            j=i+1; w=s.surface
            if f.pos1 in('名詞','形状詞') and isk(w):
                while j<len(t) and isk(t[j].surface) and t[j].feature.pos1 in('名詞','接尾辞') and t[j].feature.pos2!='数詞' and not any(''.join(x.surface for x in t[j:j+k]) in H for k in(1,2,3)) and not any(G.get(''.join(x.surface for x in t[j:j+k])) for k in(1,2,3)): w+=t[j].surface; j+=1
            else: w=f.orthBase or w
            rd=''.join(hira(x.feature.kana) for x in t[i:j]) if j>i+1 or f.pos1 not in('動詞','形容詞') else hira(f.kanaBase)
            yield ('new',w,None,w,rd,at[i][0],at[j-1][1]); i=j; continue
        i+=1
def texts(x):
    for p in x['p']:
        if isinstance(p,list):
            for r in p: yield from r
        else: yield p
    for q in x['q']: yield q['q']; yield from q['o']
# words the tokenizer finds by mistake: everywhere, or only in kana-heavy N5 / N4 text
NOT=set('死体 はっと いやに (お)しまい ことに もつ 来 思い 様 割と よって まめ いくらか 何分 金 数 こたえる そのうち 買い手 澄んだ かっと 絶つ 目にする 目にあう いかに イルカ'.split())
NOTL={'N5':set('なさる おる 行き 勝手 却って 以内 振る ところで 一時 扱う 厚い 切る 済む 変える さらに 得る 髪 取れる 仕舞う'.split()),'N4':set('はう 仕舞う 済む 何で 起こる 取れる 一時 より さらに 得る 以内'.split()),'N3':set(['より','どうか','仕舞う'])}
def bad(h,lv): return h in NOT or h in NOTL.get(lv,()) or h[0] in '～~' or h[-1] in '～~'
def fill(d):
    miss=collections.OrderedDict()
    for x in d:
        if x.get('s')!='R': continue
        lv=LV.index(x['lv']); seen=set(); out=[]
        for s in texts(x):
            for k,w,l,h,y,*_ in words(s.replace('なぜか。','なぜ。')):   # the question word, not なぜか = somehow
                if h in seen: continue
                seen.add(h)
                if k=='app':
                    if bad(h,x['lv']): continue
                    if LV.index(l)>=lv: out.append([h,y,''])
                elif w in G:
                    if G[w]: out.append([w,G[w][0],G[w][1]])
                else: miss.setdefault(w,(y,x['lv'],x['n'],s[:40]))
        # entries written by hand stay
        old=[e for e in x.get("w",[]) if e[2] and e[0] not in G and e[0] not in AL and not(norm(e[0]) in H and H[norm(e[0])][2]==e[1] and any(o[0]==H[norm(e[0])][1] for o in out))]
        for e in old:
            if any(o[1]==e[0] and not o[2] for o in out): continue
            k=next((i for i,o in enumerate(out) if o[0]==e[0]),None)
            if k is None: out.append(e)
            else: out[k]=e
        x['_w']=out
    return miss
if __name__=='__main__':
    d=json.load(open(R+'exam.json',encoding='utf8')); m=fill(d)
    if '--stat' in sys.argv:
        for l in reversed(LV): print(l,[len(x['_w']) for x in d if x['lv']==l and x['s']=='R'])
    else:
        for x in d:
            if x['s']=='R': x['w']=x.pop('_w')
        open(R+'exam.json','w',encoding='utf8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
        print('items',sum(x['s']=='R' for x in d),'entries',sum(len(x.get('w',[])) for x in d))
    if '--stat' not in sys.argv:
        import exam_furi,exam_notes; exam_furi.run(); exam_notes.run()
    skip=set(open(R+'tools/exam_skip.txt',encoding='utf8').read().split()) if os.path.exists(R+'tools/exam_skip.txt') else set()
    n=[(w,v) for w,v in m.items() if w not in skip and isk(w+'') or (w not in skip and len(w)>2)]
    print('not in the app and without a gloss (add to exam_gloss.json, or to exam_skip.txt if too easy or not a word):',len(n))
    for w,(y,l,t,c) in n: print(' ',l,w,y,'|',t,'|',c)
    print('(before pushing: python3 tools/build.py, see tools/STANDARD.md)')
