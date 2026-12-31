# 1.100: 모깎기체의 획 굵기를 부위마다, 가로획과 세로획을 따로 맞춘다. bold.py 끝에서 bold의 이름 공간으로 실행된다
# 글자마다 배율 하나로 가로세로를 함께 굵히면 가로획뿐인 '그 으 르'와 세로획뿐인 '니 나 서'가 서로 다른 짙기로 남고, 빨의 ㅃ처럼 글자 안에서 뭉친 곳도 그대로다
# 배율은 level.py가 풀어서 even_*.json에 적는다. 아래쪽에서는 받침 있는 글자의 자리와, 좁은 자리에서 깎는 모의 크기를 고친다
KNOB='cv','ch','bh','sv','ah','fv','fh'      # 첫닿자 세로, 첫닿자 가로, 보, 기둥, 곁줄기, 받침 세로, 받침 가로
def knob(o,k):
    """부위마다 배율을 건 자리표. 획은 제 한가운데를 두고 굵어지거나 가늘어진다"""
    cv,ch,bh,sv,ah,fv,fh=k; th=o['th']; hc,hb,hf=o.get('base',(1,1,1)); q=dict(o,k=k,tc=o['tc']*cv,cap=o['cap']*cv,thc=th*hc*ch,tha=th*min(hc,hb)*ah,thf=th*hf*fh)      # base: 앉힐 자리를 정해 둔 글자에서 첫닿자, 보, 받침의 바탕 굵기
    if o['hv']: d=th*hb*(bh-1); u=.5 if 'base' not in o else .25 if o['hv'] in 'ㅗㅛ' else .75 if o['hv'] in 'ㅜㅠ' else .5; q['b0']-=d*(1-u); q['b1']+=d*u      # 받침 있는 글자의 보는 짧은 기둥이 없는 쪽으로 더 굵어진다(꼭 혼의 기둥이 납작해지지 않게)
    if o['vv']:
        e=o['tv']*(sv-1); q['tv']+=e; q['s1']-=e/2; q['s2']-=e/2; q['arm']-=e/2
        if o['hv']: q['hx1']-=e/2
    else: q['tv']=o['tv']*cv
    if o['t']: q['tf']=o['tf']*fv
    return q
def cho_(s,o,C): return s.jamo(o['l'],C,o['tc'],o.get('thc',o['th']),o['ty'])
def jong_(s,o): return s.jamo(o['t'],(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],o.get('thf',o['th']),'T')
def _draw(s,o):
    C=(o['cx0'],o['c0'],o['cx1'],o['c1']); out=list(cho_(s,o,C))
    if o['hv']: out+=s.beam(o,C)
    if o['vv']: out+=s.stem(o,C)
    if o['t']: out+=jong_(s,o)
    return s.union(out)
def _mdraw(s,o): p=_draw(s,o); s.plan_[id(p)]=(s,o,p.bounds); return p
def _plain(s,o):
    s.raw=[]
    try: return _draw(s,o),list({tuple(round(v,1) if isinstance(v,float) else v if not isinstance(v,tuple) else tuple(round(w,4) for w in v) for v in m):m for m in s.raw}.values())
    finally: s.raw=None
def _mbeam(s,o,C):
    hv,t=o['hv'],o['t']; s.free=not t or o['under']; r=Han.beam(s,dict(o,th=o.get('thc',o['th']) if hv in 'ㅗㅛ' or not t else o.get('thf',o['th'])),C)
    if hv in 'ㅗㅛ' and last(o['l']) in 'ㅅㅈㅊ':
        far=union([grow(q,s.cw) for q in cho_(s,o,C)]); r=r[:1]+[s.root(minus(q,far),1) for q in r[1:]]
    if hv in 'ㅜㅠ' and t and not o['under']:
        if hv=='ㅜ' and o['vv'] and t=='ㄴ': r[1]=r[1].transform(1,0,0,1,max(0,o['fx0']+o['tf']+s.cw+2-r[1].bounds[0]),0)
        far=union([grow(q,s.cw) for q in jong_(s,o)]); r=r[:1]+[s.root(minus(q,far),-1) for q in r[1:]]
    return r
def _mstem(s,o,C):
    a=o.get('tha',o['th']); r=Han.stem(s,dict(o,th=a),C); n=2 if o['two'] else 1
    if len(r)==n+2:      # ㅑㅕㅒㅖ: 두 곁줄기 사이가 1.001보다 좁아지면서 한 틈도 남지 않게는 굵히지 않는다
        gp=lambda r:max(r[-1].bounds[1],r[-2].bounds[1])-min(r[-1].bounds[3],r[-2].bounds[3])
        if a>o['th'] and gp(r)<s.cw-.5:
            g0=min(gp(Han.stem(s,o,C)),s.cw)-.5
            while a>o['th'] and gp(r)<g0: a=max(o['th'],a*.98); r=Han.stem(s,dict(o,th=a),C)
    if o['vv'] in 'ㅓㅕㅔㅖ' and not o['under']: far=union([grow(q,s.cw) for q in cho_(s,o,C)]); r=[minus(q,far) for q in r]
    return r
def _fit(s,l,v,t,f=1):
    """획 사이(slit)를 정해 앉힌 자리표. Han.syl의 앞부분"""
    if t and s.SEAT: return s.seated(l,v,t,f),s.slit
    o=s.plan(l,v,t,f)
    if not s.FLEX or o['th']>=s.th*f*s.THCAP*.97: return o,s.slit
    keep=s.slit
    try:
        for k in(.9,.8,.7,.6,.5):
            if k<s.FLEX: break
            s.slit=keep*k; o=s.plan(l,v,t,f)
            if o['th']>=s.th*f*s.THCAP*.97: break
        return o,s.slit
    finally: s.slit=keep
def _syl(s,l,v,t,f=1,k=None):
    if k is None: return Han.syl(s,l,v,t,f)
    o,g=s.fit(l,v,t,f); return s.put(o,g,k)
def _put(s,o,g,k):
    keep=s.slit; s.slit=g
    try: return s.draw(knob(o,k))
    finally: s.slit=keep
# 받침 있는 글자의 자리. 1.001까지는 남는 높이를 글자마다 나눠서, 같은 ㅂ이 박에서는 479이고 발에서는 369였다
# 이제 첫닿자, 보, 받침이 앉을 높이를 모임꼴과 닿자마다 하나로 정해 둔다. 획 굵기의 바탕도 그 높이에서 나오므로 같은 닿자는 어느 글자에서나 같은 덩치다
def tab(x): return {j:float(n) for w in x.split() for j,n in [(w.rstrip('0123456789-.'),w.lstrip('ㄱㄲㄳㄴㄵㄶㄷㄸㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅃㅄㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'))]}
SEAT_B=dict(gg=.62,
    RC=tab('ㄱ338 ㄲ330 ㄴ352 ㄷ344 ㄸ344 ㄹ326 ㅁ348 ㅂ340 ㅃ340 ㅅ344 ㅆ344 ㅇ342 ㅈ332 ㅉ332 ㅊ326 ㅋ332 ㅌ326 ㅍ344 ㅎ322'),      # 가로모임의 첫닿자 밑: 강 발
    RF=tab('ㄱ236 ㄲ240 ㄳ256 ㄴ226 ㄵ274 ㄶ294 ㄷ268 ㄹ290 ㄺ290 ㄻ290 ㄼ290 ㄽ290 ㄾ290 ㄿ290 ㅀ294 ㅁ266 ㅂ274 ㅄ274 ㅅ256 ㅆ256 ㅇ270 ㅈ274 ㅊ290 ㅋ274 ㅌ290 ㅍ270 ㅎ294'),      # 받침 위
    BC=tab('ㄱ462 ㄲ460 ㄴ474 ㄷ464 ㄸ464 ㄹ432 ㅁ464 ㅂ464 ㅃ464 ㅅ470 ㅆ470 ㅇ464 ㅈ452 ㅉ452 ㅊ436 ㅋ444 ㅌ432 ㅍ464 ㅎ424'),      # 세로모임과 섞임: 공 볼 관
    BF=tab('ㄱ186 ㄲ190 ㄳ206 ㄴ180 ㄵ232 ㄶ280 ㄷ222 ㄹ246 ㄺ246 ㄻ246 ㄼ246 ㄽ246 ㄾ246 ㄿ246 ㅀ280 ㅁ222 ㅂ228 ㅄ228 ㅅ206 ㅆ206 ㅇ224 ㅈ232 ㅊ270 ㅋ232 ㅌ246 ㅍ226 ㅎ280'),
    o=(90,98),u=(44,98),e=(74,98),big=12,sp=(28,72),arm=(296,250),w=(44,92),WC=(496,472),WF=(170,204,216),up=dict(RT=-2,BT=3,MT=0))      # up: 글자를 통째로 올리는 값. 무게중심마다 달리 올리면 같은 닿자의 높이가 받침마다 21까지 벌어져서, 모임꼴마다 하나로 둔다      # ㅗ ㅜ ㅡ: 첫닿자와 보 사이, 보 굵기. big: ㅎㅊ 받침에서 보와 첫닿자를 올리는 값, sp: 보와 받침 사이의 가장 좁은 틈(ㅗㅛㅡ, ㅜㅠ)
SEAT_L=dict(gg=.8,
    RC=tab('ㄱ306 ㄲ306 ㄴ342 ㄷ346 ㄸ346 ㄹ334 ㅁ346 ㅂ336 ㅃ336 ㅅ328 ㅆ328 ㅇ340 ㅈ322 ㅉ322 ㅊ326 ㅋ306 ㅌ334 ㅍ344 ㅎ326'),
    RF=tab('ㄱ232 ㄲ234 ㄳ250 ㄴ222 ㄵ258 ㄶ286 ㄷ248 ㄹ274 ㄺ280 ㄻ276 ㄼ282 ㄽ276 ㄾ276 ㄿ276 ㅀ286 ㅁ246 ㅂ262 ㅄ264 ㅅ248 ㅆ248 ㅇ256 ㅈ258 ㅊ280 ㅋ258 ㅌ270 ㅍ246 ㅎ286'),
    BC=tab('ㄱ428 ㄲ430 ㄴ452 ㄷ448 ㄸ448 ㄹ426 ㅁ442 ㅂ438 ㅃ438 ㅅ442 ㅆ442 ㅇ446 ㅈ426 ㅉ426 ㅊ424 ㅋ418 ㅌ426 ㅍ442 ㅎ424'),
    BF=tab('ㄱ192 ㄲ196 ㄳ212 ㄴ182 ㄵ222 ㄶ252 ㄷ208 ㄹ234 ㄺ240 ㄻ236 ㄼ242 ㄽ236 ㄾ236 ㄿ236 ㅀ252 ㅁ206 ㅂ222 ㅄ224 ㅅ208 ㅆ208 ㅇ216 ㅈ218 ㅊ240 ㅋ218 ㅌ232 ㅍ206 ㅎ252'),
    o=(80,52.8),u=(80,52.8),e=(70,52.8),big=8,sp=(56,70),arm=(290,254),w=(74,52.8),WC=(470,456),WF=(172,194,212),up=dict(RT=0,BT=5,MT=1))
def _seated(s,l,v,t,f=1):
    S=s.SEAT; o=s.plan(l,v,t,f); H=s.H; ty,hv,j=o['ty'],o['hv'],last(l); th=o['th']=s.th*f*s.THCAP; mt,_=s.margins(l,ty,100*th/H); o['c1']=s.Y0+H-mt*H/100; o['f0']=s.Y0
    fit=lambda x,h:min(th,h/(INK_(x)+mx(HOLE,x)*S['gg']))/th      # 낱자의 키에 맞는 가로획의 바탕 굵기
    hb=1.
    if ty=='RT': o['c0']=S['RC'][l]; o['f1']=S['RF'][t]
    else:
        k=l in 'ㄹㅌㅎㅊㅋ'; g,b=S['w' if o['under'] else 'o' if hv in 'ㅗㅛ' else 'e' if hv=='ㅡ' else 'u']; up=S['big'] if last(t) in 'ㅎㅊ' else 0; o['c0']=S['BC'][l]+up; o['f1']=S['BF'][t]
        if o['under']: o['c0']=S['WC'][k]; o['f1']=S['WF'][0 if t in 'ㄱㄲㄴ' else 2 if any(x in 'ㄹㅌㅎㅊ' for x in DBL.get(t,t)) else 1]      # ㅝ ㅞ: 보와 받침 사이에 곁줄기가 한 층 더 든다
        up_=hv in 'ㅗㅛ'; g*=1-(.1 if up_ else .16)*k; b*=1-.1*k
        if not o['under']:      # 보와 받침 사이가 너무 붙으면(좋 끓 뚫 줄) 첫닿자와 보 사이, 보 굵기에서 조금씩 덜고, 그래도 모자란 만큼만 첫닿자를 올린다
            need=o['f1']+S['sp'][hv in 'ㅜㅠ']-(o['c0']-g-b)
            if need>0: x=min(need,g*(.2 if up_ else .12)); y=min(need-x,b*.08); g-=x; b-=y; o['c0']+=need-x-y
        o['b1']=o['c0']-g; o['b0']=o['b1']-b; hb=b/th
        if 'u0' in o: o['u0']=o['f1']
    o['base']=fit(l,o['c1']-o['c0']),hb,fit(t,o['f1']-o['f0']); o['arm0']=S['arm'][ty!='RT']; s._cols(o,f); return o
_arms=Miter.armpos
def _armpos(s,o,C,y0,y1): return _arms(s,o,C,o.get('arm0',y0),y1)      # 곁줄기 높이도 받침과 상관없이 하나
_reach1=Miter.reach
def _reach(s,o,C,x,tv):
    """Light의 ㄲ: ㅗ 기둥이 두 다리 사이로 올라가느냐가 글자마다 갈렸다(꽐만 오르고 꽉 꽝은 아래에 남음). 꽤 꾀 꼬처럼 꽈와 그 받침 글자도 모두 올린다"""
    if o['l']=='ㄲ' and s.lace and s.SEAT and o['hv']=='ㅗ':
        m,n=s.split('ㄲ',C,o['tc'],o['ty']); g=s.slit*.72
        if m+g<=x and x+tv<=C[2]-o['tc']-g: s.hit=False; return min(C[1]+(C[3]-C[1])*.45,C[3]-o['th']-s.slit*1.1)
    return _reach1(s,o,C,x,tv)
Miter.reach=_reach
Miter.SEAT=SEAT_B; MiterLight.SEAT=SEAT_L; Miter.seated=_seated; Miter.armpos=_armpos
Miter.draw=_mdraw; Miter.plain=_plain; Miter.beam=_mbeam; Miter.stem=_mstem; Miter.fit=_fit; Miter.syl=_syl; Miter.put=_put
# 안쪽 모를 깎은 귀가 가운데 보(ㅂ ㅃ ㅌ ㅋ)의 끝에 닿거나 실금만 남던 것: 보 둘레로 다른 데와 같은 폭의 틈을 낸다. 보가 붙은 기둥은 그대로 둔다. 줄무늬 벌은 줄 칸에 앉힌 뒤에 따로 낸다
from vec import clip as _clip,orient as _orient
Miter.CLEAR=True; MiterLight.CLEAR=False
def _spare(s,ps,I):
    out=[_orient(p) for p in ps]
    for i in I:
        B=out[i]; b=B.bounds; F=grow(B,s.cw); half=_clip(F,rect(-900,-900,(b[0]+b[2])/2,1900))
        for j,p in enumerate(out):
            if j in I: continue
            o=Path(); O=o.getPen()
            for c in p.contours:
                q=Path(); c.draw(q.getPen()); on=sum(abs(k.area) for k in _clip(q,B).contours)>30; G=F if not on else half if q.bounds[0]<b[0]-1 else None
                for k in (minus(q,G) if G is not None else q).contours:
                    if abs(k.area)>600: k.draw(O)
            out[j]=o
    return out
def _spared(nm,pick):
    base=getattr(Miter,nm)
    def f(s,b,tv,th,pos):
        r=list(base(s,b,tv,th,pos))
        if not s.CLEAR or s.raw is not None: return r
        r=s.spare(r,pick(len(r))); return s.plug(r) if nm=='bb' else r
    setattr(Miter,nm,f)
def _plug(s,ps):
    """ㅃ: 가운데 기둥이 가늘어지면 밑의 틈 끝과 기둥 사이에 바늘 같은 홈이 남는다. 그 홈을 메운다"""
    L,m=ps[0],ps[1].bounds; u=L.bounds; o=Path(); O=o.getPen(); add=[]
    for c in L.contours:
        c.draw(O); b=c.bounds
        if b[0]<m[0] and b[2]>m[2] and b[0]>u[0]+1 and b[2]<u[2]-1:
            for x,v in((m[0],[p for p in flatten(c) if p[0]<m[0]]),(m[2],[p for p in flatten(c) if p[0]>m[2]])):
                t=max(v,key=lambda p:p[1])
                if abs(t[0]-x)<18: add.append(rect(min(t[0],x)-1,(b[1]+t[1])/2,max(t[0],x)+1,t[1]))
    return [union([o]+add) if add else o]+ps[1:]
Miter.spare=_spare; Miter.plug=_plug
for _n,_p in(('jb',lambda n:[1]),('bb',lambda n:[2,3]),('jt',lambda n:[n-1])): _spared(_n,_p)
_jk1=Miter.jk
def _jk(s,b,tv,th,pos):
    """ㅋ: 가운데 보는 다리만 따라 깎고(윗보의 귀가 보를 파먹지 않게), 윗보의 귀는 보에서 한 틈 위에서 끊는다"""
    if not s.CLEAR or s.raw is not None: return _jk1(s,b,tv,th,pos)
    g,B=super(Miter,s).jk(b,tv,th,pos); C=[c for c in _orient(g).contours if abs(c.area)>600]
    if len(C)!=2: return _jk1(s,b,tv,th,pos)
    P=[]
    for c in sorted(C,key=lambda c:c.bounds[0]+(-900 if c.bounds[3]>b[3]-1 else 0)): q=Path(); c.draw(q.getPen()); P.append(q)
    top,leg=P; B=minus(minus(B,_orient(leg.transform(1,0,0,1,-s.cw*1.1,0))),leg); u=B.bounds[3]; return [minus(top,rect(-900,u-1,1900,u+s.cw)),leg,B]
Miter.jk=_jk
# ㄷ ㅌ. 모 크기가 어디서나 170이라, 키가 작은 ㄷ에서는 위아래 모가 맞닿아 왼쪽 기둥이 사라지고 <처럼 뾰족했다
# 모는 제 키의 DK배까지만, 속의 모는 속 높이의 DI배까지만 깎는다. 모 크기가 키에 맞게 줄어 다의 ㄷ과 같은 꼴이 된다. Light는 모가 작아(68) 그대로다
Miter.DK=.28; Miter.DI=.28; MiterLight.DK=0
_jd1=Miter.jd
def _jd(s,b,tv,th,pos):
    h=b[3]-b[1]; R=s.R; k=h*s.DK
    if not s.DK or R<=k: return _jd1(s,b,tv,th,pos)
    n=max(0,h-2*th)*s.DI; s.R=k; s.ri=lambda r,a,c:max(0,min(r-s.RIK*(a+c),n))
    try: return _jd1(s,b,tv,th,pos)
    finally: s.R=R; del s.ri
Miter.jd=_jd
# ㄹ. 모(170)와 속의 모(139)가 ㄹ의 좁은 속보다 훨씬 커서, 모서리 틈이 속공간을 건너가 가운데 획에 칼자국을 냈고
# (줄무늬 벌은 가운데 획의 줄이 끊겼고) 두 등은 기둥이 사라져 < > 로 뾰족했다. ㄷ과 같은 규칙으로, 모는 꺾이는 등 높이의 RK배까지만, 속의 모는 속 높이의 RI배까지만 깎는다
Miter.RK=.36; Miter.RS=.4; Miter.RI=.3; MiterLight.RK=0      # RS는 줄무늬 벌: 윗줄 끝에 세모 부스러기가 남지 않는 값. Light는 모가 작아(68) 그대로다
_jr1=Miter.jr
def _jr3(s,b,tv,th,pos):
    w=b[2]-b[0]; h=b[3]-b[1]; t=min(th,max(h*.21,th*.78)) if w<400 else th; R=s.R; k=(h+t)/2*(s.RK if s.CLEAR else s.RS)
    if not s.RK or R<=k: return _jr1(s,b,tv,th,pos)
    n=max(0,(h-3*t)/2)*s.RI; s.R=k; s.ri=lambda r,a,c:max(0,min(r-s.RIK*(a+c),n))
    try: return _jr1(s,b,tv,th,pos)
    finally: s.R=R; del s.ri
Miter.jr=_jr3
# 겹받침 ㄵ ㄶ의 ㄴ. 칸이 좁아 모와 굵은 기둥이 폭을 다 차지해서 가로획이 사라지고 \\처럼 남았다. 앉 않 많 끊이 모두 그랬다(1.001에도)
# 모는 제 폭의 NK배까지만, 속의 모는 보이는 가로획의 NI배까지만 깎고, 기둥은 제 폭의 NV배까지만 둔다(겹받침의 ㄹ ㅂ ㅅ에 거는 slim과 같은 뜻). Light는 획이 가늘어 그대로다
Miter.NK=.36; Miter.NI=.34; Miter.NV=.5; MiterLight.NK=0
_jn1=Miter.jn
def _jn(s,b,tv,th,pos):
    w=b[2]-b[0]
    if not s.NK or w>=400 or pos[-1:]!='2': return _jn1(s,b,tv,th,pos)
    tv=min(tv,w*s.NV); n=(w-tv)*s.NI; R=s.R; s.R=min(R,w*s.NK); s.ri=lambda r,a,c:max(0,min(r-s.RIK*(a+c),n))
    try: return _jn1(s,b,tv,th,pos)
    finally: s.R=R; del s.ri
Miter.jn=_jn
# ㅂ ㅃ도 폭이 좁으면 밑변이 모에 먹혀 V처럼 뾰족했다(값 없 넓 밟의 받침은 밑변이 아예 없었고 배 베도 거의 없었다). 바 박 비 빨도 속이 뾰족하고 빨 뺨은 속이 막혔다
# 바깥 모는 제 폭의 BK배까지만, 속의 모는 속 폭(well)의 BI배까지만 깎아 겉과 속의 밑변을 모두 남긴다. 보 부처럼 넓은 ㅂ은 모가 이미 한도 안이라 그대로다
Miter.BK=.32; Miter.BI=.32      # Light도 같은 값이다. 모가 작아(68) 빠 빨 뻬처럼 좁은 ㅃ의 속만 걸린다
Miter.well=lambda s,nm,w,tv: max(0,w-3.1*tv if nm=='bb' else w-2*(min(tv,w*.3) if w<400 else tv))      # ㅃ은 두 칸을 더한 폭. 좁은 칸의 ㅂ은 slim이 기둥을 줄인 뒤의 속 폭
def _nib(nm):
    base=getattr(Miter,nm)
    def f(s,b,tv,th,pos):
        if not s.BK: return base(s,b,tv,th,pos)
        w=b[2]-b[0]; R=s.R; n=s.well(nm,w,tv)*s.BI; s.R=min(R,w*s.BK); s.ri=lambda r,a,c:max(0,min(r-s.RIK*(a+c),n))
        try: return base(s,b,tv,th,pos)
        finally: s.R=R; del s.ri
    setattr(Miter,nm,f)
for _n in('jb','bb'): _nib(_n)
from contextlib import contextmanager as _cm
@_cm
def was(H):
    """목표 짙기, 높이, 줄 자리를 잡는 동안은 1.001의 ㄷ ㄹ ㅂ으로 잰다. 그래야 고치지 않은 글자는 하나도 달라지지 않고, 고친 글자도 줄 자리가 그대로다"""
    k={n:H.__dict__.get(n) for n in('DK','BK','RK','NK','SEAT')}; H.DK=H.BK=H.RK=H.NK=0; H.SEAT=None
    try: yield H
    finally:
        for n,v in k.items(): delattr(H,n) if v is None else setattr(H,n,v)
