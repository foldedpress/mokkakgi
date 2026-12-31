"""줄무늬 벌(Mokkakgi Stripe)의 짙기 맞추기. 줄 자리는 tier.py가 정하고, 여기서는 획의 폭과 줄 굵기만 고른다.
REF=1 level_st.py : 표본을 풀어 첫닿자와 받침마다 기준 값(even_Stripe_ref.json)을 얻는다. 같은 닿자의 양감이 글자마다 달라지지 않게, 본 풀이에서는 이 둘레에서만 움직인다
level_st.py [값=...] : 11172자를 풀어 even_Stripe.json에 [첫닿자 폭, 기둥 폭, 받침 폭, 세로획 줄 굵기, [가로획마다 줄 굵기]]로 적는다"""
import sys,os,json,math,collections
import level      # 셈 줄기 수를 numpy보다 먼저 정한다
import bands
import numpy as np
from PIL import Image,ImageDraw
from vec import flatten,Path
from cover import cover
from level import S,Q,N,OX,OY,XU,YU,look,blur,run,LOOK
from bands import lines,miter,low_,ROWS,ORG,PER,GAP,CRUMB
CHIP=110      # 남겨 둘 모서리 토막의 가장 작은 넓이
def pieces(q):
    """줄 토막마다 (꼭짓점, 왼, 밑, 오른, 위, 윤곽)"""
    out=[]
    for c in q.contours: f=np.array(flatten(c)); out.append((f,*f.min(0),*f.max(0),c))
    return out
def ink(P,z):
    k=S/1000; return cover([np.c_[f[:,0]*k+OX,OY-((y0+y1)/2+(f[:,1]-(y0+y1)/2)*t)*k] for (f,x0,y0,x1,y1,_),t in zip(P,z)],N)
def close(a,k=2):
    mx=lambda a:np.max([np.roll(a,i,0) for i in range(-k,k+1)],0); return -mx(-mx(a))
def box(p,t=1):
    """줄 토막이 놓인 화소의 네모"""
    _,x0,y0,x1,y1,_=p; k=S/1000; m=(y0+y1)/2; h=(y1-y0)/2*t; return slice(max(0,int(OY-(m+h)*k)),int(OY-(m-h)*k)+1),slice(max(0,int(x0*k+OX)),int(x1*k+OX)+1)
def kinds(P,a):
    """토막마다 가로획인가"""
    m=close(a)>.5; h=run(m); v=run(m.T).T; H=(h>v*1.15)&m; V=(v>=h*1.15)&m; o=[]
    for p in P: b=box(p); o.append(H[b].sum()>V[b].sum() and p[3]-p[1]>150)
    return o
def strokes(P,H):
    """가로획 토막을 획마다 묶는다: 바로 위아래 줄이고 옆으로 많이 겹치면 한 획"""
    I=[i for i,h in enumerate(H) if h]; g={i:i for i in I}
    def top(i):
        while g[i]!=i: i=g[i]
        return i
    for a in I:
        for b in I:
            if a<b and abs((P[a][2]+P[a][4])-(P[b][2]+P[b][4]))/2<48 and min(P[a][3],P[b][3])-max(P[a][1],P[b][1])>.6*min(P[a][3]-P[a][1],P[b][3]-P[b][1]): g[top(a)]=top(b)
    G={}
    for i in I: G.setdefault(top(i),[]).append(i)
    return sorted(G.values(),key=lambda q:(-round(sum(P[i][4] for i in q)/len(q)/20),min(P[i][1] for i in q)))
class Solver:
    """줄무늬 벌과 주사선체가 함께 쓰는 풀이. 값은 [첫닿자 폭, 기둥 폭, 받침 폭, 세로획 줄 굵기, [가로획마다 줄 굵기]]"""
    def key(s,i):
        """첫닿자와 받침의 기준 값을 함께 쓰는 갈래: 홀자가 놓이는 꼴이 같은 글자끼리"""
        l,v,t=s.dc(i); r=tuple('ㅏㅑㅓㅕㅣ ㅐㅒㅔㅖ ㅗㅛㅡ ㅜㅠ ㅘㅚㅢ ㅙ ㅝㅟ ㅞ'.split()); c=[n for n,x in enumerate(r) if v in x][0]; return 'c%s%d%s'%(l,c,'+' if t else ''),'f%s%d'%(t,c) if t else ''
    def solve(s,i,n=9):
        o=s.base(i); made=None; best=None; clip=lambda x,l:min(l[1],max(l[0],x)); kc,kf=s.key(i); rc=s.ref and s.ref.get(kc); rf=s.ref and kf and s.ref.get(kf); w3=[1.,1.,1.]; vt=1.; ms=None
        if rc: w3[0]=rc[0]
        if rf: w3[2]=rf[0]
        def lim(L):      # 기준 값이 있으면 첫닿자와 받침은 그 둘레에서만 움직인다
            nc=sum(W[g[0]]=='c' for g in G); nf=sum(W[g[0]]=='f' for g in G); n=len(G); a=lambda x,e:(x*(1-e),x*(1+e)); B=[s.h]*n
            same=lambda r,m:r if len(r)==m else [sum(r)/len(r)]*m      # ㅅ처럼 비스듬한 획은 폭이 조금만 달라도 묶음 수가 바뀐다. 그때는 기준 값의 평균을 쓴다
            if rc and rc[1] and nc: B[:nc]=[a(x,s.ec) for x in same(rc[1],nc)]
            if rf and rf[1] and nf: B[n-nf:]=[a(x,s.ef) for x in same(rf[1],nf)]
            return [clip(clip(m,b),s.h) for m,b in zip(L,B)]
        wid=[(rc[0]*(1-s.ec),rc[0]*(1+s.ec)) if rc else s.v,s.v,(rf[0]*(1-s.ef),rf[0]*(1+s.ef)) if rf else s.v]
        tell=lambda ms,vt:s.tell(P,H,W,G,w3,vt,ms)
        for z in range(n+1):
            if made is None or max(abs(a/b-1) for a,b in zip(w3,made))>.004:
                w3=[round(x,3) for x in w3]; P,q=s.make(o,*w3); H,W,G,V=s.parts(P,q); made=list(w3)
            if ms is None: ms=[s.b2 if len({s.row(P[j]) for j in g})<3 else s.b3 for g in G]; ms=lim(ms); cs=[s.row(P[g[0]])*PER for g in G]
            elif len(ms)!=len(G): old=list(zip(cs,ms)); cs=[s.row(P[g[0]])*PER for g in G]; ms=[min(old,key=lambda t:abs(t[0]-c))[1] if old else 1. for c in cs]
            vt=round(vt,3); ms=[round(m,3) for m in ms]; D,R=tell(ms,vt)
            if z>2 and(best is None or abs(D/s.T-1)<best[0]): best=abs(D/s.T-1),[*made,vt,list(ms)],D; s.own=''.join(W[g[0]] for g in G)
            if z==n or z>2 and abs(D/s.T-1)<.005: break
            d=lambda I:(lambda v,w:(v/w,w) if w>8 else None)(sum(R[k][0] for k in I),sum(R[k][1] for k in I)); gs=[d(g) for g in G]; dv=[d(V[w]) for w in 'cvf']; L=[x for x in gs+dv if x]; U=sum(w for _,w in L); av=sum(v*w for v,w in L)/U
            want=lambda v:(s.T*(v/av)**(1-s.part)/v)**s.g; f=(s.T/D)**.45
            w3=[x*want(y[0]) if y else x for x,y in zip(w3,dv)]; ms=[m*(want(x[0]) if x else 1) for m,x in zip(ms,gs)]
            be=[s.b2 if len({s.row(P[j]) for j in g})<3 else s.b3 for g in G]; c=math.exp((sum(x[1]*math.log(m/e) for m,x,e in zip(ms,gs,be) if x)+sum(y[1]*math.log(x/s.bv) for x,y in zip(w3,dv) if y))/U); near=lambda x,e:min(c*e*(1+s.gap),max(c*e/(1+s.gap),x))      # 줄 수마다 바탕 배율이 있고, 한 글자 안에서는 그 둘레 gap 안에서만 달라진다
            w3=[clip(near(x,s.bv)*f,l) for x,l in zip(w3,wid)]; ms=lim([near(m,e)*f for m,e in zip(ms,be)])
            vt=clip(vt*(s.T/D)**.3,s.t)
        for u in range(12):      # 아직 옅거나 짙으면 부위의 균형은 두고 모두 함께 굵히거나 가늘게 한다. 한도에 닿은 부위는 그 자리에 선다. 그래도 모자라면 한도를 조금 넓힌다
            if best[0]<.005: break
            wide=u>=6; _,(a,b,e,vt,ms),D=best; f=(s.T/D)**(1.3 if not wide else 1); more=lambda l,d:(l[0]*(1-d),l[1]*(1+d)); w3=[round(clip(x*f,more(l,.045 if wide else 0)),3) for x,l in zip((a,b,e),wid)]; P,q=s.make(o,*w3); H,W,G,V=s.parts(P,q)
            if len(G)!=len(ms): break
            z=[m*f for m in ms]; ms=[round(clip(clip(m,(y*.965,y*1.035) if wide else (y,y)),more(s.h,.03)),3) for m,y in zip(z,lim(z))]; vt=round(clip(vt*f**.5,more(s.t,.03 if wide else 0)),3); D,R=tell(ms,vt)
            if abs(D/s.T-1)>=best[0]-2e-4:
                if wide: break
                continue
            best=abs(D/s.T-1),[*w3,vt,ms],D; s.own=''.join(W[g[0]] for g in G)
        return best[1:]      # 그릴 때와 같은 폭으로 잰 값
class Stripe(Solver):
    """2027-01-01부터 줄 자리는 tier.py가 정한다. 여기서는 폭과 줄 굵기만 맞춘다. 값은 [첫닿자 폭, 기둥 폭, 받침 폭, 세로획 줄 굵기, [가로획마다 줄 굵기]]"""
    def __init__(s,ref=None,**k):
        import bold,tier; from tone import dc,SAMPLE,mean,tuned; s.H=bold.Miter(); s.H.CLEAR=False; s.dc=dc; s.was=bold.was; s.tuned=tuned
        with s.was(s.H): s.A0=mean(s.H)
        s.r=1.; s.g=1.; s.part=.3; s.gap=.06; s.b2=1.08; s.b3=.92; s.look=(.1,.4,.5); s.bv=.98; s.up=.98; s.v=(.82,1.15); s.t=(.95,1.05); s.lo,s.hi=(.9,1.14); s.ec=.03; s.ef=.06; s.__dict__.update(k); s.h=(s.lo,s.hi); level.weigh_look(s.look)
        s.M=[1.]*len(LOOK); X=[]
        with s.was(s.H):      # 목표 짙기는 1.001의 표본 글자를 그때의 줄 자리로 그려 잰다
            for c in SAMPLE: P=s.old(ord(c)-0xAC00); X.append((P,ink(P,[1]*len(P))))
        s.M=[float(np.mean([(a*blur(a,z)).sum()/a.sum() for _,a in X])) for z,_ in LOOK]
        s.T=float(np.mean([s.weigh(P,a,[1]*len(P),kinds(P,a))[0] for P,a in X]))*s.up      # 등 공 동처럼 가로 두 줄뿐인 글자는 한도까지 굵혀도 옅어서, 모두의 목표를 2% 낮춘다
        s.F=tier.Tier(s.H); s.ref=ref
    def old(s,i):
        """1.001의 짜임으로 그린 글자"""
        H=s.H; k=s.dc(i); H.hit=not(k[1] in 'ㅜㅝ' and k[0] in 'ㄱㄲㅅㅆㅈㅉㅊㅋ'); _,f=s.tuned(H,i,s.A0,*H.tone); o,g=H.fit(*k,1 if abs(f-1)<.004 else f)
        H.plan_.clear(); p=H.put(o,g,(1,)*7); a,m=H.plain(H.plan_[id(p)][1]); return pieces(lines(miter(a,H,m,(2,ROWS-1) if low_(0xAC00+i) else None),CRUMB))
    def base(s,i): return s.F.frame(*s.dc(i))
    def row(s,p): return math.floor(((p[2]+p[4])/2-ORG)/PER)
    def tell(s,P,H,W,G,w3,vt,ms):
        t=[vt]*len(P)
        for g,m in zip(G,ms):
            for k in g: t[k]=m
        return s.weigh(P,ink(P,t),t,H)
    def make(s,o,cv,sv,fv): g,q=s.F.draw(o,cv,sv,fv); return pieces(lines(g,clean=True)),q
    def weigh(s,P,a,z,H):
        b=look(a,s.M); e=a*b; t=a.sum(); E=0; R=[]
        for p,q,h in zip(P,z,H): u=box(p,q); w=float(a[u].sum()); v=float(e[u].sum())/(s.r if h else 1); R.append((v,w)); E+=v
        return E/max(1e-6,sum(w for _,w in R)),R
    def parts(s,P,q):
        """가로획 묶음과 낱자별 세로획: H 가로획인가, W 어느 낱자 것인가, G 가로획 묶음, V 낱자마다의 세로획"""
        H=kinds(P,ink(P,[1]*len(P))); W=[s.F.whose(p,q) for p in P]; G=[g for w in 'cvf' for g in strokes(P,[h and x==w for h,x in zip(H,W)])]; return H,W,G,{w:[k for k,h in enumerate(H) if not h and W[k]==w] for w in 'cvf'}
    def roman(s,q,n=8):
        """로마자와 숫자: 폭은 두고 줄 굵기만 맞춘다"""
        P=pieces(q); H=kinds(P,ink(P,[1]*len(P))); G=strokes(P,H); V=[k for k,h in enumerate(H) if not h]; vt=1.; be=[s.b2 if len({P[j][2] for j in g})<3 else s.b3 for g in G]; ms=list(be); clip=lambda x,l:min(l[1],max(l[0],x))
        for z in range(n+1):
            t=[vt]*len(P)
            for g,m in zip(G,ms):
                for k in g: t[k]=m
            D,R=s.weigh(P,ink(P,t),t,H)
            if z==n or abs(D/s.T-1)<.005: return thick(P,t)
            f=(s.T/D)**.8; vt=clip(vt*f,(.78,1.16)); ms=[clip(m*f,(.8,1.18)) for m in ms]
    def draw(s,i,K):
        """푼 값으로 그린 글자"""
        a,b,e,vt,ms=K; P,q=s.make(s.base(i),a,b,e); H,W,G,V=s.parts(P,q); t=[vt]*len(P)
        for g,m in zip(G,ms):
            for k in g: t[k]=m
        return thick(P,t)
def thick(P,t):
    """줄 굵기를 건다. 구울 때 좌표가 정수로 끊겨 굵기가 두 단위씩 튀지 않게, 줄마다 정수 굵기로 잡고 남는 몫은 다음 줄로 넘긴다(31.4면 31과 32를 섞는다)"""
    o=Path(); O=o.getPen(); h=PER-GAP; row=lambda p:math.floor(((p[2]+p[4])/2-ORG)/PER); T={}; left={}
    for r,z in sorted({(row(p),z) for p,z in zip(P,t)}): x=h*z+left.get(z,0); T[r,z]=n=round(x); left[z]=x-n
    for p,z in zip(P,t): r=row(p); n=T[r,z]; b=ORG+PER*r; k=n/h; q=Path(); p[5].draw(q.getPen()); q.transform(1,0,0,k,0,b+h/2-n//2-b*k).draw(O)
    return o
MADE={}
def work(a):
    cls,opt,ref,I=a; k=repr((cls,opt,ref and len(ref)))
    if k not in MADE: MADE[k]=cls(ref,**opt)      # 프로세스마다 한 번만 차린다
    F=MADE[k]; return [(i,*F.solve(i),F.own) for i in I],F.T
def allof(cls,opt,I,jobs,ref=None):
    from concurrent.futures import ProcessPoolExecutor
    I=list(I); n=max(jobs,min(jobs*8,len(I)//20)); parts=[(cls,opt,ref,I[j::n]) for j in range(n)]
    with ProcessPoolExecutor(jobs) as X: R=list(X.map(work,parts))
    return {i:(k,D/T,w) for r,T in R for i,k,D,w in r}
def norm(K,F):
    """첫닿자와 받침마다 한 벌씩의 기준 값: 갈래에 든 글자들의 가운데 값"""
    G=collections.defaultdict(list)
    for i,(k,_,w) in K.items():
        kc,kf=F.key(i); G[kc].append((k[0],[m for m,x in zip(k[4],w) if x=='c']))
        if kf: G[kf].append((k[2],[m for m,x in zip(k[4],w) if x=='f']))
    o={}
    for k,L in G.items(): n=collections.Counter(len(m) for _,m in L).most_common(1)[0][0]; o[k]=[round(float(np.median([a for a,_ in L])),3),[round(float(np.median(c)),3) for c in zip(*[m for _,m in L if len(m)==n])]]
    return o
def main(cls,name):
    f='even_%s.json'%name; ref='even_%s_ref.json'%name; opt={a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[1:]}; J=int(os.environ.get('JOBS',9)); I=[ord(c)-0xAC00 for c in os.environ['ONLY'] if '가'<=c<='힣'] if 'ONLY' in os.environ else range(11172)
    if 'REF' in os.environ:      # 먼저 표본을 자유롭게 풀어 낱자마다 기준 값을 얻는다
        T=[0,1,4,8,16,17,19,21]; K=allof(cls,opt,sorted({a*28+t for a in range(399) for t in T}|{(l*21+v)*28+t for l in(0,2,7,11) for v in range(21) for t in range(28)}),J); json.dump(norm(K,cls()),open(ref,'w'),ensure_ascii=False); print('기준 값',len(K),'자에서'); return
    K=allof(cls,opt,I,J,None if 'FREE' in os.environ else json.load(open(ref))); v=np.array([d for _,d,_ in K.values()]); print(name,len(K),'자 짙기 편차 %.2f%%, 가장 옅은 %.3f 가장 짙은 %.3f'%(v.std()*100,v.min(),v.max()))
    o=sorted(K,key=lambda i:K[i][1]); print('  옅음',''.join(chr(0xAC00+i) for i in o[:30]),' 짙음',''.join(chr(0xAC00+i) for i in o[-30:]))
    new={chr(0xAC00+i):k for i,(k,*_) in sorted(K.items())}; out=os.environ.get('OUT')
    if 'ONLY' in os.environ and not out: new={**json.load(open(f)),**new}      # ONLY를 걸면 그 글자만 풀어 있던 값에 끼워 넣는다
    json.dump(new,open(out or f,'w'),ensure_ascii=False)
if __name__=='__main__': import level_st; level_st.main(level_st.Stripe,'Stripe')
