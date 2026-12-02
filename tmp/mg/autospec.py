import json,re,sys
KW=[('timer',r'\b(minute|minutes|seconds|hour|hours)\b'),('calendar',r'\b(days|week|weeks|daily|month)\b'),
    ('night',r'\b(night|sleep|bed|bedtime|tonight|dark)\b'),('sun',r'\b(sun|morning|sunscreen|uv)\b'),
    ('meter',r'(\%|percent|\$|money|save|saving|budget|debt)'),('grow',r'\b(grow|growth|habit|build|progress|stronger)\b'),
    ('shine',r'\b(shine|glow|clear|clean|fresh)\b')]
SYM=[(r'\b(email|message|write|letter)\b','✉'),(r'\b(phone|app|alert)\b','☏'),(r'\b(money|pay|\$|bank|budget)\b','$'),
     (r'\b(heart|calm|breathe|breath)\b','♡'),(r'\b(think|mind|worry|idea)\b','◎'),(r'\b(job|work|career|interview)\b','★'),
     (r'\b(ai|chatgpt|prompt)\b','✦'),(r'\b(hair|wash|water)\b','≈'),(r'\b(no|stop|avoid|never)\b','✕')]
def build(name,W,ch1,book):
    # sentences
    sents=[];cur=[]
    for w in W:
        cur.append(w)
        if re.search(r'[.?!]$',w[2]):sents.append(cur);cur=[]
    if cur:sents.append(cur)
    def clean(t):
        t=re.sub(r'\s+([.,!?])',r'\1',t);t=re.sub(r'\b([ap])\s?\.\s?m\.',r'\1.m.',t)
        t=re.sub(r'(\d)\s?\.(\d\d)\b',r'\1:\2',t);t=re.sub(r'\b(\d), (\d\d)\b(?!,)',r'\1:\2',t);return t
    txt=lambda s:clean(' '.join(w[2] for w in s))
    # drop the CTA sentence on chapter 1
    end_t=W[-1][1]
    if ch1:
        k=[i for i,s in enumerate(sents) if re.search(r'full book',txt(s),re.I)]
        if k: end_t=sents[k[0]][0][0]-.05; sents=sents[:k[0]]
    # group: merge short sentences (<2.2 s) with the next, unless a marker starts the next
    marker=lambda t:re.match(r'(Step \d+|Do it today|Chapter \d+|Small steps|Why|What to do|The fix|Here)',t,re.I)
    groups=[]
    for s in sents:
        if groups and not marker(txt(s)) and (groups[-1][-1][1]-groups[-1][0][0]<2.2) and len(txt(groups[-1]))+len(txt(s))<110:
            groups[-1]=groups[-1]+s
        else: groups.append(list(s))
    secs=[];used=[]
    for gi,g in enumerate(groups):
        t=max(0,g[0][0]-.15) if gi else 0
        T=txt(g).strip()
        sec={'t':round(t,2)}
        m=re.match(r'(Step (\d+)[.:]?)\s*(.*)',T,re.I)
        mc=re.match(r'^(?:Chapter\s*)?(\d+)[.:]\s+(.*)',T,re.I) if gi==0 else None
        if mc: sec['label']='CHAPTER '+mc.group(1);T=mc.group(2);sec['anim']='hook'
        elif gi==0 and re.match(r'chapter',T,re.I):
            mm=re.match(r'(Chapter \w+[.:]?)\s*(.*)',T,re.I);sec['label']=mm.group(1).rstrip('.:').upper();T=mm.group(2) or T;sec['anim']='hook'
        elif m: sec['label']='STEP '+m.group(2);T=m.group(3) or T;sec['anim']='focus';sec['sym']=m.group(2)
        elif re.match(r'do it today',T,re.I):
            T=re.sub(r'^do it today[.:]?\s*','',T,flags=re.I);sec['label']='DO IT TODAY'
            parts=[p.strip(' .') for p in re.split(r',| and |\. ',T) if len(p.strip())>2][:4]
            cut=lambda p:p if len(p)<=30 else p[:30].rsplit(' ',1)[0]
            sec['anim']='checklist';sec['p']={'items':[cut(p) for p in parts[:3]]}
        elif re.match(r'small steps',T,re.I):
            sec['anim']='end';sec['lines']=['Small steps.','Every day.'];sec['hl']=['Every','day.']
            if not ch1: sec['sub']='bazzbooks.store'
            secs.append(sec);continue
        elif gi==0: sec['anim']='hook'
        else:
            a=None
            ps=[p.strip(' .') for p in T.split(',')]
            if len(ps)>=3 and all(len(p)<=20 for p in ps): a='tags';sec['p']={'items':ps[:5]}
            if not a:
                for k,rx in KW:
                    if re.search(rx,T,re.I) and k not in used[-3:]: a=k;break
            if not a:a='focus'
            sec['anim']=a
            if a=='focus':
                for rx,sy in SYM:
                    if re.search(rx,T,re.I):sec['sym']=sy;break
        used.append(sec['anim'])
        sec['say']=T
        # highlight the longest word
        ws=[w.strip('.,!?') for w in T.split()];
        if ws: sec['hl']=[max(ws,key=len)]
        secs.append(sec)
    return {'book':book,'nochar':True,'dur':round(end_t+1.0,2),'secs':secs}
if __name__=='__main__':
    n,book=sys.argv[1],sys.argv[2];W=json.load(open(f'tr/{n}.json'))
    sp=build(n,W,n.endswith('_ch1'),book)
    open(f'nc/{n}.js','w').write('window.SPEC='+json.dumps(sp,ensure_ascii=False)+';')
    print(n,len(sp['secs']),sp['dur'])
