"""층짜임: 줄무늬 벌(Mokkakgi Stripe)의 낱자마다 줄 자리를 먼저 정해 두고 앉힌다.
1.001까지는 글자마다 남는 자리를 낱자 몫대로 나눠서, 받침이 복잡하면 첫닿자가 낮아지고 획도 두 줄이 됐다.
이제 첫닿자는 모임꼴마다 높이, 획 줄 수, 폭이 하나고 홀자 자리도 하나다. 받침이 남은 줄에 맞춘다. 받침도 닿자마다 높이가 하나다."""
import math, bands, bold
from bands import ORG,PER,GAP,ROWS,levels,settle,held,lay,miter,lines
from han import Han,DBL,CV,last
from vec import *
Y=lambda r:ORG+PER*r            # r째 줄의 밑
T=lambda r:Y(r)-GAP             # 줄 r의 바로 아랫줄 위
hi=lambda k:k*PER-GAP           # k줄짜리 획의 키
TWO=set('ㄹㅌㅊㅎㄺㄻㄼㄽㄾㄿㅀㄵㄶㄳㅄ')      # 가로획이 셋 넘게 쌓이는 닿자는 두 줄 획
# 받침이 쓰는 줄 수: 가로모임(강 발), 세로모임과 섞임(공 볼 관)
FT=dict(zip('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ',(8,8,9,8,9,10,9,10,10,10,10,10,10,10,10,9,9,9,9,9,9,9,10,9,10,9,10)))
FB=dict(zip('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ',(7,7,8,7,8,9,8,8,8,8,8,8,8,8,9,8,8,8,8,8,8,8,9,8,8,8,9)))
FC=dict(zip('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ',(6,6,7,6,8,9,7,8,8,8,8,8,8,8,9,7,8,8,7,7,7,8,9,7,8,7,9)))
OPT={}
class Rows(dict): __getattr__=dict.get
def tiers(l,v,t):
    """글자의 줄 자리. c 첫닿자 (밑줄, 윗줄 다음), kc 획 줄 수, b 보, p 짧은 기둥, f 받침 윗줄 다음, kf, s 기둥 (밑줄, 윗줄 다음), a 곁줄기들"""
    vs=CV.get(v,v); hv=vs[0] if vs[0] in 'ㅗㅛㅜㅠㅡ' else ''; vv=vs[-1] if vs[-1] not in 'ㅗㅛㅜㅠㅡ' else ''; j=last(l); tall=j in 'ㅊㅎ'; r=Rows(hv=hv,vv=vv,under=hv=='ㅜ' and vv in('ㅓ','ㅔ')); hang=hv in 'ㅜㅠ' and hv; two=2 if j in 'ㄹㅌㅊㅎ' or l=='ㅃ' and hv else 3
    r.s=(0,21); legs=j in 'ㅅㅈㅊ'; hook=j in 'ㄱㅋ' and l!='ㄲ'
    if t and not hv:      # 가로모임: 강 발
        r.c=(10 if tall else 11,21); r.kc=two; r.f=min(FT[t],r.c[0]-1); r.kf=2 if t in TWO else 3; r.s=(5 if t=='ㄴ' else r.f+1,21)
        r.a=arms(vv,15 if vv in 'ㅏㅑㅐㅒ' else 16,2,4)
        if j=='ㅌ' and vv in 'ㅓㅔ': r.a=[(13,15)]                # ㅌ의 곁줄기는 가운데 보와 나란하면 한 줄로 이어져 보인다. 그 아래 칸에 둔다
        if j=='ㄴ' and vv in 'ㅕㅖ': r.a=[(18,20),(15,17)]        # 년 녕: 두 곁줄기 모두 ㄴ 안으로
    elif t:               # 세로모임, 섞임: 공 볼 관
        r.f=FB[t]; r.kc=r.kf=2; big=r.f==9; r.c=(12 if tall and not big else 13,21); r.b=(9,11) if not big and (not hang or tall) else (10,12); r.s=(r.f+1,21)
        if hv in 'ㅗㅛ':      # ㅗ의 기둥은 ㄱㅋ 안으로, ㅅㅈㅊ 다리 사이로 올라간다
            up=2 if hook and j=='ㄱ' else 1 if hook or legs and hv=='ㅗ' and l not in 'ㅆㅉ' else -9; r.p=(r.b[1],max(r.b[1]+1,r.c[0]+up))
        if hang: r.p=(6 if t=='ㄴ' else r.f+1 if r.b[0]-r.f>1 else r.f,r.b[0])
        r.a=arms(vv,15,2,4)
        if hang and vv and t=='ㄴ': r.p=(r.f+1,r.b[0])
        if r.under: r.f=6 if t in 'ㄱㄲㄴ' else 7; r.c=(13,21); r.b=(10,12); r.a=[(r.f+1,9)]; r.p=(r.f+1,10); r.s=(r.f+1,21)
    elif not hv:          # 받침 없는 가로모임: 가 바
        r.c={'ㄴ':(3,19),'ㄱ':(2,20),'ㅋ':(2,20),'ㅈ':(2,20),'ㅊ':(2,21),'ㅎ':(2,21)}.get(j,(3,20)); r.kc=3; r.a=arms(vv,10.5 if vv in 'ㅏㅑㅐㅒ' else 11.5,3,6)
        if j=='ㅌ' and vv in 'ㅓㅔ': r.a=[(7,10)]
    elif not hang:        # 고 브 과 의
        r.c=(8,20); r.kc=two; r.b=(2,5)
        if hv!='ㅡ': r.p=(5,11 if hook and j=='ㄱ' else 8 if legs or hook else 7)
        r.a=arms(vv,12.5,3,6)
    else:                 # 구 귀 궈
        r.c=(8,21) if tall else (9,21); r.kc=two; r.b=(5,8) if not tall else (4,7); r.p=(0,r.b[0]); r.a=[(1,3)] if r.under else []
    return r
def arms(vv,m,n,d):
    """곁줄기 n줄이 앉는 자리. m은 가운데 높이, d는 두 곁줄기의 사이"""
    if not vv or vv=='ㅣ': return []
    a=math.floor(m-n/2+.5); return [(a,a+n)] if vv in 'ㅏㅐㅓㅔ' else [(a+d//2,a+d//2+n),(a-d//2,a-d//2+n)]
def berth(H,p,a,b,k,hold):
    """낱자 하나를 a부터 b 앞까지의 줄에 가로획 k줄로 앉힌다. hold에 처음 앉힌 줄을 적어 두고 같은 닿자는 늘 그 줄에 앉힌다"""
    L,bar,gap,step,wid,tall,E,own=levels(p); bands.HOLD=hold
    try: r=held(L)
    finally: bands.HOLD=None
    if r is None:
        best=None
        for kk in range(k,1,-1):
            for go in ([(2,False,True)],[(2,False,False)],[(1,False,True),(1,True,True)],[(1,False,False),(1,True,False)]):
                for low,cap,firm in go:
                    q=settle(L,bar,gap,step,wid,tall,kk,True,ROWS+1,{},low,cap,(a,b),firm,False)
                    if q and (best is None or q[1]<best[1]): best=q
                if best: break
            if best: break
        r=(best or settle(L,bar,gap,step,wid,tall,1,True,ROWS+1,{},1,True,(a,b),False,False))[0]; hold.update(zip(L,r))
    return lay(p,L,E,own,r)[1]
def slab(x0,a,x1,b): q=rect(x0,Y(a),x1,T(b)); return q,q,lambda y:y
def slabs(U):
    q=union([slab(*u)[0] for u in U]); return q,q,lambda y:y
class Tier:
    TH=110.9                    # 폭을 나눌 때 쓰는 가로줄기 굵기. 글자가 빽빽해도 하나로 둔다
    def __init__(s,H): s.H=H; s.canon={}
    def frame(s,l,v,t):
        """줄 자리를 건 자리표"""
        H=s.H; R=tiers(l,v,t); o=H.plan(l,v,t,1); o.update(c0=Y(R.c[0]),c1=T(R.c[1]),thc=hi(R.kc),th=s.TH,R=R)
        if t: o.update(f0=Y(0),f1=T(R.f),thf=hi(R.kf))
        if R.hv: o.update(b0=Y(R.b[0]),b1=T(R.b[1]))
        if 'u0' in o: o['u0']=Y(0)
        keep=H.INTO; H.INTO={k:x for k,x in keep.items() if k in 'ㄴㄷㅅㅈㅊ' or k!='ㅌ' and o['ty']=='R'}      # 곁줄기는 들어갈 칸이 넉넉한 닿자에만 파고든다
        try: H._cols(o,1)
        finally: H.INTO=keep
        return o
    def part(s,j,b,tv,th,pos,key,rows,k):
        """닿자 하나: (앉은 토막들, 깎을 자리들)"""
        H=s.H; H.raw=[]
        try: p=H.union(H.jamo(j,b,tv,th,pos)); m=list({tuple(round(v,1) if isinstance(v,float) else v if not isinstance(v,tuple) else tuple(round(w,4) for w in v) for v in q):q for q in H.raw}.values())
        finally: H.raw=None
        return berth(H,p,*rows,k,s.canon.setdefault((key,j,pos,rows,k),{})),m
    def draw(s,o,cv=1,sv=1,fv=1):
        """폭의 배율을 건 글자. 줄은 긋지 않은 채로"""
        H=s.H; R=o['R']; q=bold.knob(o,(cv,1,1,sv,1,fv,1)); q['cap']=o['cap']*sv; q['tv']=o['tv']*sv; C=(q['cx0'],q['c0'],q['cx1'],q['c1'])
        S,M=s.part(o['l'],C,q['tc'],o['thc'],o['ty'],'l',R.c,R.kc)
        if o['t']: a,m=s.part(o['t'],(q['fx0'],q['f0'],q['fx1'],q['f1']),q['tf'],o['thf'],'T','t',(0,R.f),R.kf); S=S+a; M=M+m
        if R.hv:
            S.append(slab(q['hx0'],R.b[0],q['hx1'],R.b[1]))
            if R.p:
                q['posts']=[(x.bounds[0],x.bounds[2]) for x in Han.beam(H,q,C)[1:]]; S+=[slab(x0,R.p[0],x1,R.p[1]) for x0,x1 in q['posts']]
        if R.vv:
            y0,y1=R.s; m=2 if not o['t'] else 0; x=q['s2']; w=q['tv']; U=[(x,y0,x+w,y1)]; ps=[]      # 받침이 없으면 안쪽 기둥을 위아래 두 줄씩 짧게
            for a,b in R.a:
                if R.vv in 'ㅏㅑ': ps.append(slab(x+w+H.cw,a,q['xe'],b))
                elif R.vv in 'ㅐㅒ': U.append((q['s1']+w+H.cw,a,x+1,b))      # 바깥 기둥에 붙는다
                elif R.vv!='ㅣ': ps.append(slab(q['s1']-q['arm'],a,q['s1']-H.cw,b))
            ps.append(slabs(U))
            if o['two']: ps.append(slab(q['s1'],y0+m,q['s1']+w,y1-m))
            S+=ps
        return miter(None,H,M,S=S),q
    def whose(s,p,q):
        """줄 토막 p(꼭짓점, 왼, 밑, 오른, 위, 윤곽)가 첫닿자(c), 홀자(v), 받침(f) 가운데 어디 것인가"""
        R=q['R']; r=math.floor(((p[2]+p[4])/2-ORG)/PER); x=(p[1]+p[3])/2
        if R.hv and R.b[0]<=r<R.b[1] and r<R.c[0] and not(q['t'] and r<R.f): return 'v'
        if R.vv and r>=R.s[0] and p[1]>=(q['s1'] if q['two'] else q['s2'])-(q['arm'] if R.vv in 'ㅓㅔㅕㅖ' and any(a<=r<b for a,b in R.a) else 0)-4: return 'v'
        if R.p and R.p[0]<=r<R.p[1] and any(abs(x-(a+b)/2)<6 for a,b in q.get('posts',())): return 'v'
        return 'c' if r>=R.c[0] else 'f' if q['t'] and r<R.f else 'v'
