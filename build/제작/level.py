"""부위마다 짙기 맞추기. 글자를 세 거리에서 흐리게 본 값을 섞어(LOOK) 부위와 방향마다 짙기를 재고, 모두 한 값에 모이게 굵기 배율을 푼다.
REF=1 level.py Miter|MiterLight : 표본을 풀어 첫닿자와 받침마다 기준 배율(even_이름_ref.json)을 얻는다. 본 풀이에서는 이 둘레에서만 움직여, 같은 닿자의 양감이 글자마다 달라지지 않는다
level.py Miter|MiterLight [값=...] : 11172자를 풀어 even_이름.json에 적는다(여러 코어로 나눠 돈다)"""
import sys,os,json,math,functools
for _k in("VECLIB_MAXIMUM_THREADS","OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"): os.environ.setdefault(_k,"1")      # 여러 코어로 나눠 돌리므로 하나씩은 한 줄기로
import numpy as np
from PIL import Image,ImageDraw
from vec import flatten
from cover import cover
S,Q=100,3; N=150; OX,OY=25.5,112.5
LOOK=[(.035,.3),(.055,.42),(.09,.28)]      # 흐리기(em 몫)와 섞는 몫: 제목 크기, 보통, 멀리서 본 글줄
@functools.lru_cache(None)
def ker(s): x=np.arange(N,dtype=np.float32); k=np.exp(-.5*((x[:,None]-x[None])/s)**2); return (k/(s*math.sqrt(2*math.pi))).astype(np.float32)
def ink(p,upm=1000):
    k=S/upm; return cover([[(x*k+OX,OY-y*k) for x,y in flatten(c)] for c in p.contours],N)
def blur(a,s): k=ker(s*S); return k@a@k
def weigh_look(w):
    """흐리기 셋(제목, 보통, 멀리)을 섞는 몫"""
    LOOK[:]=[(s,x/sum(w)) for (s,_),x in zip(LOOK,w)]
def look(a,M): return sum(w*blur(a,s)/m for (s,w),m in zip(LOOK,M))
def run(m):
    """화소마다 가로로 이어진 먹의 길이"""
    n=m.shape[1]; i=np.arange(n); l=np.maximum.accumulate(np.where(m,-1,i),1); r=np.minimum.accumulate(np.where(m,n,i)[:,::-1],1)[:,::-1]; return np.where(m,r-l-1,0)
def way(a):
    """(가로획 화소, 세로획 화소)"""
    m=a>.5; h=run(m); v=run(m.T).T; return (h>v*1.15)&m,(v>=h*1.15)&m
XU=((np.arange(N)+.5-OX)*1000/S)[None,:]; YU=((OY-np.arange(N)-.5)*1000/S)[:,None]
def zones(q):
    """자리표에서 부위마다의 네모: 첫닿자, 보, 기둥, 받침"""
    st=np.zeros((N,N),bool); be=st.copy(); jo=st.copy()
    if q['vv']:
        for s in([q['s2']]+([q['s1']] if q['two'] else [])): st|=(XU>=s-4)&(XU<=s+q['tv']+4)
        if q['t']: st&=YU>q['f1']+2
    if q['hv']: be=(YU>=q['b0']-4)&(YU<=q['b1']+4)&(XU<=q['hx1']+4)&~st
    if q['t']: jo=(YU<=q['f1']+4)&~be&~st
    ch=(YU>=q['c0']-4)&(XU>=q['cx0']-6)&(XU<=q['cx1']+6)&~st&~be&~jo; return ch,be,st,jo
def measure(p,q,M,r):
    """(글자 짙기, 부위마다 (짙기, 먹의 몫)). 가로획은 같은 굵기의 세로획보다 짙어 보이므로 r로 나눈다"""
    a=ink(p); b=look(a,M); H,V=way(a); g=np.full((N,N),1/math.sqrt(r),np.float32); g[H]=1/r; g[V]=1; e=a*b*g; t=a.sum(); ch,be,st,jo=zones(q)
    w=lambda z:(float(e[z].sum()/max(1e-6,a[z].sum())),float(a[z].sum()/t)); return float(e.sum()/t),[w(ch&V),w(ch&H),w(be),w(st),None,w(jo&V),w(jo&H)]
SLOPE=set('ㅅㅆㅈㅉㅊ')
KIND=tuple('ㅏㅑㅓㅕㅣ ㅐㅒㅔㅖ ㅗㅛㅡ ㅜㅠ ㅘㅚㅢ ㅙ ㅝㅟ ㅞ'.split())
def key(l,v,t):
    """첫닿자와 받침의 기준 값을 함께 쓰는 갈래: 홀자가 놓이는 꼴이 같은 글자끼리"""
    c=[n for n,x in enumerate(KIND) if v in x][0]; return 'c%s%d%s'%(l,c,'+' if t else ''),'f%s%d'%(t,c) if t else ''
class Font:
    def __init__(s,n,ref=None,**k):
        import bold; from tone import dc,SAMPLE
        s.n=n; s.H=getattr(bold,n)(); s.dc=dc; L=n=='MiterLight'; s.r=.96 if L else .97; s.g=1.25; s.part=.25; s.gap=.06      # gap: 한 글자 안에서 부위의 배율이 가운데값에서 벌어질 수 있는 한도
        s.look=(.2,.42,.38) if L else (.22,.42,.36)
        s.box=dict(v=(.74,1.22),h=(.76,1.36)) if L else dict(v=(.8,1.16),h=(.8,1.28)); s.ref=ref; s.ec=.03; s.ef=.06; s.__dict__.update(k); weigh_look(s.look)
        P=[]
        with bold.was(s.H):
            for c in SAMPLE: o,gg=s.H.fit(*dc(ord(c)-0xAC00)); P.append((s.H.put(o,gg,(1,)*7),o))
        A=[ink(p) for p,_ in P]; s.M=[float(np.mean([(a*blur(a,z)).sum()/a.sum() for a in A])) for z,_ in LOOK]
        s.T=float(np.mean([measure(p,o,s.M,s.r)[0] for p,o in P]))*getattr(s,'up',1)
    def solve(s,i,n=11):
        """글자 전체가 T에 오게 하면서(먼저), 부위끼리의 차이는 part 몫만큼 없앤다"""
        H=s.H; o,gg=H.fit(*s.dc(i)); k=[1.]*7; R='vhhvhvh'; best=None; from bold import knob; from han import last; box=[s.box[r] for r in R]
        if s.n=='Miter' and o.get('base') and last(o['t'] or 'ㄱ')=='ㅎ': box[6]=box[6][0],min(box[6][1],90/(o['base'][2]*o['th']))      # ㅎ 받침은 가로획이 90을 넘으면 속이 실처럼 막힌다(꿇 굻)
        for n_,J,e in zip(key(*s.dc(i)),((0,1),(5,6)),(s.ec,s.ef)):      # 기준 값이 있으면 첫닿자와 받침은 그 둘레에서만 움직인다
            r=s.ref and s.ref.get(n_)
            for j,x in zip(J,r or ()): k[j]=x; box[j]=max(box[j][0],x*(1-e)),min(box[j][1],x*(1+e))
        for z in range(n+1):
            q=knob(o,k); p=H.put(o,gg,k); D,B=measure(p,q,s.M,s.r)
            if z>3 and(best is None or abs(D/s.T-1)<best[0]): best=abs(D/s.T-1),list(k),D      # 두 값 사이를 오가는 글자는 목표에 가장 가까웠던 때로 돌아간다
            if z==n or z>3 and abs(D/s.T-1)<.004 and step<.006: break
            k0=list(k)
            L=[(j,d,w) for j,x in enumerate(B) if x for d,w in[x] if w>.02]
            if not L: best=None; break
            W=sum(w for _,_,w in L); av=sum(d*w for _,d,w in L)/W
            for j,d,w in L: want=s.T*(d/av)**(1-s.part); k[j]*=(want/d)**(s.g*.8)
            for j,_,_ in L: lo,hi=box[j]; k[j]=min(hi,max(lo,k[j]))
            for a,b in((0,1),(5,6)):      # 빗금뿐인 ㅅㅈㅊ은 가로세로를 나누지 않는다
                if (o['l'] if a==0 else o['t']) in SLOPE:
                    G=[(j,w) for j,_,w in L if j in(a,b)]
                    if G: m=math.exp(sum(w*math.log(k[j]) for j,w in G)/sum(w for _,w in G)); k[a]=k[b]=m
            m=math.exp(sum(w*math.log(k[j]) for j,_,w in L)/W); f=(s.T/D)**(s.g*.35)
            for j,_,_ in L: lo,hi=box[j]; k[j]=min(hi,max(lo,min(m*(1+s.gap),max(m/(1+s.gap),k[j]))*f))
            if not B[0] or B[0][1]<=.02: k[0]=k[1]
            k[4]=k[1]; step=max(abs(a/b-1) for a,b in zip(k,k0))
        for _ in range(6 if best else 0):      # 아직 옅거나 짙으면 부위의 균형은 두고 모두 함께 굵히거나 가늘게 한다
            if best[0]<.006: break
            f=(s.T/best[2])**.9; k=[min(b[1],max(b[0],x*f)) for b,x in zip(box,best[1])]; k[4]=k[1]; q=knob(o,k); d=measure(H.put(o,gg,k),q,s.M,s.r)[0]
            if abs(d/s.T-1)>=best[0]: break
            best=abs(d/s.T-1),k,d
        if best: _,k,D=best
        return [round(x,3) for x in k],D
MADE={}
def work(a):
    n,opt,ref,I=a; k=repr((n,opt,ref and len(ref)))
    if k not in MADE: MADE[k]=Font(n,ref,**opt)      # 프로세스마다 한 번만 차린다
    F=MADE[k]; return [(i,*F.solve(i)) for i in I],F.T
def allof(n,opt,I,jobs=9,ref=None):
    from concurrent.futures import ProcessPoolExecutor
    I=list(I); m=max(jobs,min(jobs*8,len(I)//20)); parts=[(n,opt,ref,I[j::m]) for j in range(m)]
    with ProcessPoolExecutor(jobs) as X: R=list(X.map(work,parts))
    return {i:(k,D/T) for r,T in R for i,k,D in r}
def norm(K,dc):
    """첫닿자와 받침마다 한 벌씩의 기준 배율: 갈래에 든 글자들의 가운데 값"""
    G={}
    for i,(k,_) in K.items():
        for n,J in zip(key(*dc(i)),((0,1),(5,6))):
            if n: G.setdefault(n,[]).append([k[j] for j in J])
    return {n:[round(float(np.median(c)),3) for c in zip(*v)] for n,v in G.items()}
if __name__=='__main__':
    from tone import dc
    n=sys.argv[1]; opt={a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[2:]}; I=[ord(c)-0xAC00 for c in os.environ['ONLY'] if '가'<=c<='힣'] if 'ONLY' in os.environ else range(11172); J=int(os.environ.get('JOBS',9)); f='even_%s.json'%n; rf='even_%s_ref.json'%n; out=os.environ.get('OUT')
    if 'REF' in os.environ:      # 먼저 표본을 자유롭게 풀어 낱자마다 기준 배율을 얻는다
        T=[0,1,4,8,16,17,19,21]; K=allof(n,opt,sorted({a*28+t for a in range(399) for t in T}|{(l*21+v)*28+t for l in(0,2,7,11) for v in range(21) for t in range(28)}),J); json.dump(norm(K,dc),open(rf,'w'),ensure_ascii=False); print('기준 배율',len(K),'자에서'); sys.exit()
    K=allof(n,opt,I,J,None if 'FREE' in os.environ else json.load(open(rf))); v=np.array([d for _,d in K.values()]); k=np.array([k for k,_ in K.values()]); print(n,len(K),'자 짙기 편차 %.2f%%, 가장 옅은 %.3f 가장 짙은 %.3f'%(v.std()*100,v.min(),v.max()),'배율 범위',' '.join('%.2f~%.2f'%(a,b) for a,b in zip(k.min(0),k.max(0))))
    o=sorted(K,key=lambda i:K[i][1]); print('  옅음',''.join(chr(0xAC00+i) for i in o[:30]),' 짙음',''.join(chr(0xAC00+i) for i in o[-30:]))
    new={chr(0xAC00+i):k for i,(k,_) in sorted(K.items())}
    if 'ONLY' in os.environ and not out: new={**json.load(open(f)),**new}      # ONLY를 걸면 그 글자만 풀어 있던 값에 끼워 넣는다
    json.dump(new,open(out or f,'w'),ensure_ascii=False)
