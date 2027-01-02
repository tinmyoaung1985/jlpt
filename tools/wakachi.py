#!/usr/bin/env python3
"""N5 and N4 text is written with a space between phrases, as in the real exam (N3 and above without).
spaced(text) puts the spaces in; a text that already has some stays as it is.
Needs: pip install fugashi unidic-lite
"""
import re,sys
_T=None
MARK='{}〔〕'; END='、。！？!?」』）)・…～〜：:，,　 \n'; OPEN='「『（(【'
HOJO=set('居る 下さる 呉れる 貰う 頂く 上げる 遣る 仕舞う 置く 見る 来る 行く 有る 御座る 為さる 欲しい'.split())
JOIN2=set('始める 過ぎる 出す 続ける 終わる 易い 難い 直す 合う 込む 切る 掛ける 付ける 換える 替える 上がる 上げる 付く 回る 掛かる 取る 入れる 立てる 忘れる 抜く'.split())
def toks(t):
    global _T
    if _T is None:
        import fugashi; _T=fugashi.Tagger()
    p=0; R=[]
    for w in _T(t):
        a=t.index(w.surface,p); p=a+len(w.surface); R.append((a,w))
    return R
_K=None
def kana():
    global _K
    if _K is None:
        import json,os
        r=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vocab_n%d.json'); _K={'おとこの人','おんなの人','男の人','女の人','男の子','女の子'}
        for l in(5,4):
            for w in json.load(open(r%l,encoding='utf8'))['w']:
                if len(w[1])>=4 and re.fullmatch('[ぁ-んー]+',w[1]) and w[5] in('n','d'): _K.add(w[1])
    return _K
def lem(w): return re.sub('-.*','',w.feature.lemma or w.surface)
def cuts(t):
    "positions in t where a new phrase begins"
    C=set(); P=None; PP=None
    for a,w in toks(t):
        f=w.feature; s=w.surface; p1=f.pos1; new=False
        if a and P is not None:
            pf=P.feature; q1=pf.pos1; ps=P.surface
            te=q1=='助詞' and pf.pos2=='接続助詞' and ps in('て','で')
            if t[a-1] in END or t[a-1] in OPEN: new=False
            elif t[a-1]=='\n': new=False
            elif s=='ばかり' and ps in('た','だ'): new=True
            elif s in OPEN: new=s not in '（(' and q1!='接頭辞'
            elif p1 in('補助記号','記号','空白','助詞','接尾辞'): new=False
            elif p1=='助動詞': new=False
            elif q1=='接頭辞': new=False
            elif p1=='動詞':
                L=lem(w)
                if L=='為る' and (q1=='名詞' and (pf.pos3 or '').startswith('サ変') or q1=='副詞' and False): new=False
                elif q1 in('動詞',) and (pf.cForm or '').startswith('連用形') : new=False
                elif q1=='動詞' and L in JOIN2: new=False
                elif L=='過ぎる' and q1 in('形容詞','形状詞') or L in('為る','致す') and PP is not None and PP.surface in('お','ご'): new=False
                elif s.startswith('せ') and L=='為る' and q1=='動詞': new=False
                elif q1=='名詞' and PP is not None and PP.feature.pos1=='接頭辞' and L in('為る','致す'): new=False
                else: new=True
            elif p1=='形容詞':
                L=lem(w)
                if L=='無い' and (q1=='形容詞' or q1=='助動詞' or ps=='じゃ' or ps=='は' and PP is not None and PP.surface=='で' or q1=='形状詞'): new=False
                elif q1=='動詞' and (pf.cForm or '').startswith('連用形') and L in('易い','難い','良い'): new=False
                else: new=True
            elif p1=='形状詞':
                new=not((f.pos2 or '')=='助動詞語幹' and lem(w) in('そう','みたい') or q1=='動詞' and False)
            elif p1=='名詞':
                if q1=='名詞' and pf.pos2 in('普通名詞','固有名詞','数詞'):
                    time=(pf.pos3 or '')=='副詞可能'
                    if f.pos2=='数詞': new=pf.pos2!='数詞' and (time or (pf.pos3 or '')=='一般')
                    elif time: new=(f.pos3 or '')!='助数詞可能' and s not in('後','前','中','以外','以上','ごろ','日','ご飯','ごはん')
                    else: new=False
                elif q1=='接尾辞': new=(pf.pos3 or '')=='副詞可能' or pf.pos2=='名詞的' and (pf.pos3 or '')=='助数詞' and f.pos2!='数詞' and s not in('前','後','目','間','半','以上','以内')
                elif q1=='動詞' and (pf.cForm or '')=='連用形-一般' : new=False
                elif q1=='形状詞' : new=False
                else: new=True
            else: new=True     # adverb, pronoun, adnominal, conjunction, interjection
        if new: C.add(a)
        PP=P; P=w
    for m in re.finditer('どうして|一生懸命|書かせ|書きにくい',t): C-=set(range(m.start()+1,m.end()))
    for a,b in (('私はねる',2),('木のはは',2),('おべんとうはいりません',6),('後ろではくしゅの',3),('みどりのはが',4)):
        i=t.find(a)
        if i>=0: C-=set(range(i+1,i+len(a))); C.add(i+b)
    for k in kana():       # a word the tokenizer cannot see because it stands in kana
        i=t.find(k)
        while i>=0:
            if not(i and re.match('[一-鿿ぁ-ん]',t[i-1])) or i in C: C-=set(range(i+1,i+len(k)))
            i=t.find(k,i+1)
    return C
def spaced(t,fill=None):
    "fill: the right answer, put in place of （　）to find the phrases"
    if not re.search('[ぁ-んァ-ン一-鿿]',t): return t
    m=re.search('（[ 　]*）',t); body=t if not m else re.sub('（[ 　]*）','',t)
    if re.search('[ぁ-んァ-ヶ一-鿿。、」）}〕][ 　][^＿]',re.sub('＿[^ァ-ヶぁ-ん一-鿿]*','＿',body)): return t
    X=[]                 # (char, position in t); gap = its answer, all at the gap
    i=0
    while i<len(t):
        if m and i==m.start():
            for c in (fill or 'それ'): X.append((c,None))
            i=m.end(); continue
        if t[i] not in MARK: X.append((t[i],i))
        i+=1
    s=''.join(c for c,_ in X); ins=set()
    for a in cuts(s):
        if a==0: continue
        b=X[a][1]; q=X[a-1][1]
        if b is None and q is None: continue
        at=m.end() if q is None else q+1
        while at<len(t) and t[at] in '}〕': at+=1
        ins.add(at)
    return ''.join((' ' if i in ins else '')+c for i,c in enumerate(t))
def text(t,fill=None):
    "a text made of pieces: columns with wide spaces, the note about the underlined word"
    return ''.join(spaced(p,fill) for p in re.split('((?<!（)　+(?!）)|（下線.*$)',t))
def html(h):
    "a sentence with tags: a space never stands inside the marked part at its edge"
    P=re.split(r'(<span class="lab">.*?</span>|<rt>.*?</rt>|<[^>]+>)',h); s=''.join(P[::2])
    if re.search('[ぁ-んァ-ヶ一-鿿。、）] ',s): return h
    C=cuts(s); b=0; J=[]
    for k in range(0,len(P),2):
        t=P[k]; o=''
        for j,c in enumerate(t):
            if b+j in C and b+j:
                if j==0 and k>1 and P[k-1].startswith('<b'): J.append(k-1)
                else: o+=' '
            o+=c
        b+=len(t); P[k]=o
    for k in J: P[k]=' '+P[k]
    return ''.join(P)
def parts(L):
    "cut the sentence made of the parts L: the same parts with spaces inside, and the joints where a phrase begins"
    s=''.join(L); C=cuts(s) if not re.search('[ぁ-んァ-ヶ一-鿿。、）] ',s) else None
    if C is None: return L,set()
    out=[]; J=set(); b=0
    for k,t in enumerate(L):
        out.append(''.join((' ' if j and b+j in C else '')+c for j,c in enumerate(t)))
        if b in C and k: J.add(k)
        b+=len(t)
    return out,J
R=__file__.rsplit('/',2)[0]+'/' if __file__.count('/')>1 else './'
LVS=('N5','N4')
def run():
    "every N5 and N4 question, option and passage of the app"
    import json
    rd=lambda f:json.load(open(R+f,encoding='utf8'))
    def wr(f,d): open(R+f,'w',encoding='utf8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))
    q=rd('quiz.json')
    for x in q['fill']:
        if x['id'][:2] in LVS:
            o,J=parts([a for a,_ in x['s']]); h=[b for _,b in x['s']]
            for k in J:
                if not h[k-1]: o[k-1]+=' '
                elif not h[k]: o[k]=' '+o[k]
            x['s']=[[a,b] for a,b in zip(o,h)]; x['a']='…'.join(a for a,b in x['s'] if b)
    for x in q['star']:
        if x['id'][:2] in LVS:
            o,_=parts([x['pre'],*x['ch'],x['post']]); x['pre'],x['ch'],x['post']=o[0],o[1:5],o[5]
    wr('quiz.json',q)
    d=rd('exam.json')
    for x in d:
        if x['lv'] not in LVS: continue
        x['p']=[[[text(c) for c in r] for r in p] if isinstance(p,list) else text(p) for p in x['p']]
        for y in x['q']:
            y['q']=' '.join(spaced(p) for p in y['q'].split(' ')) if '＿' in y['q'] else text(y['q'],y['o'][0]); y['o']=[o if len(o)<8 else text(o) for o in y['o']]   # short options can be wrong spellings on purpose (よおい): left as they are
    wr('exam.json',d)
    # example sentences of the words: the spaced form is kept beside the plain one (which the voice reads), third place
    for l in LVS:
        f='vocab_'+l.lower()+'.json'; v=rd(f)
        for w in v['w']:
            if len(w)>6 and w[6]: w[6]=[*w[6][:2],spaced(w[6][0])]
        wr(f,v)
    # example sentences of the grammar
    g=rd('data.json')
    for l in LVS:
        for G in g[l]:
            for x in G['items']: x['e']=re.sub(r'(<div class="jp">)(.*?)(</div>)',lambda m:m[1]+html(m[2])+m[3],x['e'],flags=re.S)
    wr('data.json',g)
if __name__=='__main__':
    if len(sys.argv)>1:
        for x in sys.argv[1:]: print(spaced(x))
    else: run()
