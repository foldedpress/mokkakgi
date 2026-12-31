"""주사선체의 짙기 맞추기. 줄 자리는 grid.py의 Scan이 정하고, 여기서는 줄의 길이와 굵기만 고른다.
REF=1 level_px.py : 표본을 풀어 첫닿자와 받침마다 기준 값(even_Scan_ref.json)을 얻는다. 같은 닿자의 양감이 글자마다 달라지지 않게, 본 풀이에서는 이 둘레에서만 움직인다
level_px.py [값=...] : 11172자를 풀어 even_Scan.json에 [첫닿자 폭, 기둥 폭, 받침 폭, 세로획 줄 굵기, [가로획마다 줄 굵기]]로 적는다"""
import sys,os,json,math
import level      # 셈 줄기 수를 numpy보다 먼저 정한다
import numpy as np
from PIL import Image,ImageDraw
from level import S,Q,N,look,blur,run,LOOK
from level_st import close,strokes,Solver,main
from cover import cover
U=36; HS=12.; DY=3; WX=27; TRAIL=4.5      # 칸, 줄의 반 굵기, 한글을 내리는 줄 수, 글자 너비(칸), 꼬리의 한도
def tail(g): return min(TRAIL,g*.5) if 3<g<99 else 2 if g>2 else 1.5 if g==2 else .5
def table(px):
    """줄마다 이어진 칸 (줄, 왼 칸, 오른 칸, 꼬리)"""
    R={}
    for x,y in px: R.setdefault(y,[]).append(x)
    o=[]
    for y in sorted(R):
        v=sorted(R[y]); r=[]
        for x in v:
            if r and r[-1][1]==x: r[-1][1]=x+1
            else: r.append([x,x+1])
        o+=[(y,a,b,tail(r[i+1][0]-b if i+1<len(r) else 99)) for i,(a,b) in enumerate(r)]
    return o
def span(p,w):
    """줄 하나의 왼쪽, 몸통 끝, 꼬리 끝. w는 몸통 길이의 배율(한가운데를 두고)"""
    y,a,b,e=p; x0=(a-.1)*U; x1=(b-.25)*U; d=(x1-x0)*(w-1)/2; return x0-d,x1+d,(b+e)*U+d
def ink(P,z,w):
    k=S/1008; C=[]
    for p,t,v in zip(P,z,w):
        x0,x1,e=span(p,v); m=level.OY-((p[0]+.5)*U+6)*k; h=HS*t*k; X=lambda x:x*k+level.OX; l=12.6*k; a,b,c=X(x0),X(x1),X(e)
        C.append([(a,m),(a+l*.3,m-h*.75),(a+l,m-h),(b,m-h),((b+c)/2,m-h*.42),(c,m),((b+c)/2,m+h*.42),(b,m+h),(a+l,m+h),(a+l*.3,m+h*.75)])
    return cover(C,N)
def box(p,t,w):
    x0,x1,e=span(p,w); k=S/1008; m=(p[0]+.5)*U+6; h=HS*t; return slice(max(0,int(level.OY-(m+h)*k)),int(level.OY-(m-h)*k)+1),slice(max(0,int(x0*k+level.OX)),int((x1+e)/2*k+level.OX)+1)
def kinds(P,a):
    m=close(a)>.5; h=run(m); v=run(m.T).T; H=(h>v*1.15)&m; V=(v>=h*1.15)&m; o=[]
    for p in P: b=box(p,1,1); o.append(bool(H[b].sum()>V[b].sum() and p[2]-p[1]>=5))
    return o
class Scan(Solver):
    def __init__(s,ref=None,**k):
        from grid import SCAN,SCAN0,key; from grey import H as SAM; s.E=SCAN0; s.dc=key; s.ref=ref; s.ec=.03; s.ef=.06; s.r=1.; s.g=1.; s.part=.3; s.gap=.06; s.b2=1.15; s.b3=.92; s.bv=.88; s.h=(.86,1.25); s.v=(.78,1.12); s.t=(.95,1.06); s.up=.98; s.look=(.1,.4,.5); s.lo,s.hi=s.h; s.__dict__.update(k); s.h=(s.lo,s.hi); level.weigh_look(s.look)
        s.M=[1.]*len(LOOK); X=[]
        for c in SAM: P=s.base(ord(c)-0xAC00)[0]; o=[1]*len(P); X.append((P,ink(P,o,o)))
        s.M=[float(np.mean([(a*blur(a,z)).sum()/a.sum() for _,a in X])) for z,_ in LOOK]
        s.T=float(np.mean([s.weigh(P,a,[1]*len(P),[1]*len(P),kinds(P,a))[0] for P,a in X]))*s.up
        s.E=SCAN      # 목표 짙기는 1.001의 줄 자리로 재고, 그릴 때는 새 줄 자리로 그린다
    def base(s,i):
        E=s.E; k=s.dc(i); d=(WX-E.W)//2; q=E.syl(*k); P=table({(x+d,y-DY) for x,y in q}); return P,k,d
    def make(s,b,*w): return b[0],b[1:]
    def row(s,p): return p[0]
    def whose(s,P,b):
        """줄 토막마다 첫닿자(c), 홀자(v), 받침(f) 가운데 어디 것인가"""
        k,d=b; r=s.E.rows(*k); q=s.E.cols(*k,r); vv=r['vv']; f1=r.get('f1',-9); o=[]; post=set()
        edge=(q['s1']+d if vv else 99); low=f1+1 if k[2]!='ㄴ' else r['f0']+r['z']+1 if k[2] else 0
        if r['hv'] in tuple('ㅗㅛㅜㅠ'): y=r['b1'] if r['hv'] in 'ㅗㅛ' else r['b0']-1; post={(a,e) for z,a,e,_ in P if z+DY==y and e<=edge+1}      # 보에 붙은 짧은 기둥의 자리
        for z,a,e,_ in P:
            y=z+DY
            if vv and y>=low and (a>=edge or e>edge and a>=edge-q['arm']): w='v'
            elif r['hv'] and r['b0']<=y<r['b1'] and y<r['c0']: w='v'
            elif (a,e) in post and (r['b1']<=y if r['hv'] in 'ㅗㅛ' else y<r['b0']) and not(k[2] and y<f1 and r['hv'] in 'ㅗㅛ'): w='v'
            else: w='c' if y>=r['c0'] else 'f' if k[2] and y<f1 else 'v'
            o.append(w)
        return o
    def parts(s,P,b):
        one=[1.]*len(P); H=kinds(P,ink(P,one,one)); W=s.whose(P,b); B=[(None,a*U,y*44.,e*U,y*44.+30) for y,a,e,_ in P]; G=[g for w in 'cvf' for g in strokes(B,[h and x==w for h,x in zip(H,W)])]; return H,W,G,{w:[j for j,h in enumerate(H) if not h and W[j]==w] for w in 'cvf'}
    def spans(s,P,H,W,G,w3,vt,ms):
        """토막마다 굵기와 길이의 배율"""
        w=dict(zip('cvf',w3)); t=[vt]*len(P); L=[1. if h else w[x] for h,x in zip(H,W)]
        for g,m in zip(G,ms):
            for j in g: t[j]=m
        return t,L
    def tell(s,P,H,W,G,w3,vt,ms): t,L=s.spans(P,H,W,G,w3,vt,ms); return s.weigh(P,ink(P,t,L),t,L,H)
    def weigh(s,P,a,z,w,H):
        b=look(a,s.M); e=a*b; E=0; R=[]
        for p,q,v,h in zip(P,z,w,H): u=box(p,q,v); n=float(a[u].sum()); t=float(e[u].sum())/(s.r if h else 1); R.append((t,n)); E+=t
        return E/max(1e-6,sum(n for _,n in R)),R
    def posts(s,P,H,k):
        """기둥에 드는 토막. 세로 모음의 줄기는 글자 오른쪽에서 여섯 줄 넘게 같은 자리에 선다"""
        if not k or not any(v in k[1] for v in 'ㅏㅑㅓㅕㅣㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ'): return set()
        C={}
        for i,(y,a,b,e) in enumerate(P):
            if not H[i] and b-a<=4: C.setdefault((a,b),[]).append(i)
        far=max(P[i][2] for i in range(len(P))); o=set()
        for (a,b),q in C.items():
            ys=sorted(P[i][0] for i in q); n=1; best=1
            for u,v in zip(ys,ys[1:]): n=n+1 if v==u+1 else 1; best=max(best,n)
            if best>=6 and a>=far-9 and max(ys)>=max(p[0] for p in P)-1: o|=set(q)
        return o
    def fit(s,P,k,n=10):
        """로마자와 숫자. 폭과 굵기를 한꺼번에 푼다"""
        one=[1.]*len(P); H=kinds(P,ink(P,one,one)); G=strokes([(None,a*U,y*44.,b*U,y*44.+30) for y,a,b,e in P],H); K=s.posts(P,H,k); J=[j for j,h in enumerate(H) if not h and j not in K]; K=sorted(K); jv=sv=vt=1.; ms=[1.]*len(G); best=None; clip=lambda x,l:min(l[1],max(l[0],x))
        for z in range(n+1):
            t,w=s.spread(P,H,G,K,jv,sv,vt,ms); a=ink(P,t,w); D,R=s.weigh(P,a,t,w,H)
            if z>2 and(best is None or abs(D/s.T-1)<best[0]): best=abs(D/s.T-1),[round(jv,3),round(sv,3),round(vt,3),[round(m,3) for m in ms]],D      # 두 값 사이를 오가는 글자는 목표에 가장 가까웠던 때로 돌아간다
            if z==n or z>2 and abs(D/s.T-1)<.005: break
            d=lambda I:(lambda v,n:(v/n,n) if n>8 else None)(sum(R[j][0] for j in I),sum(R[j][1] for j in I)); gs=[d(q) for q in G]; dj=d(J); ds=d(K); L=[x for x in gs+[dj,ds] if x]; W=sum(n for _,n in L); av=sum(v*n for v,n in L)/W
            want=lambda v:(s.T*(v/av)**(1-s.part)/v)**s.g; f=(s.T/D)**.45
            if dj: jv*=want(dj[0])
            if ds: sv*=want(ds[0])
            ms=[m*(want(x[0]) if x else 1) for m,x in zip(ms,gs)]
            be=[s.b2 if len({P[j][0] for j in q})<3 else s.b3 for q in G]; c=math.exp((sum(x[1]*math.log(m/e) for m,x,e in zip(ms,gs,be) if x)+(dj[1]*math.log(jv/s.bv) if dj else 0)+(ds[1]*math.log(sv/s.bv) if ds else 0))/W); lim=lambda x,e:min(c*e*(1+s.gap),max(c*e/(1+s.gap),x))      # 줄 수마다 바탕 배율이 있고, 한 글자 안에서는 그 둘레 gap 안에서만 달라진다
            jv=clip(lim(jv,s.bv)*f,s.v); sv=clip(lim(sv,s.bv)*f,s.v); ms=[clip(lim(m,e)*f,s.h) for m,e in zip(ms,be)]
            if dj or ds: vt=clip(vt*(s.T/D)**.3,s.t)
        for _ in range(6):      # 아직 옅거나 짙으면 부위의 균형은 두고 모두 함께 굵히거나 가늘게 한다
            if best[0]<.006: break
            _,(a,b,c,m),D=best; f=(s.T/D)**.9; q=[round(clip(a*f,s.v),3),round(clip(b*f,s.v),3),round(clip(c*f**.5,s.t),3),[round(clip(x*f,s.h),3) for x in m]]; t,w=s.spread(P,H,G,K,*q); D=s.weigh(P,ink(P,t,w),t,w,H)[0]
            if abs(D/s.T-1)>=best[0]: break
            best=abs(D/s.T-1),q,D
        return best[1:]
    def spread(s,P,H,G,K,jv,sv,vt,ms):
        """토막마다 굵기와 길이의 배율"""
        t=[vt]*len(P); w=[1. if h else jv for h in H]
        for j in K: w[j]=sv
        for q,m in zip(G,ms):
            for j in q: t[j]=m
        return t,w
    def rows(s,i,K):
        """푼 값을 건 토막들: (줄, 왼 칸, 오른 칸, 꼬리, 굵기 배율, 길이 배율)"""
        b=s.base(i); P,q=s.make(b); H,W,G,V=s.parts(P,q); t,L=s.spans(P,H,W,G,K[:3],*K[3:]); return [(*p,a,w) for p,a,w in zip(P,t,L)]
    def lay(s,P,k,K):
        one=[1.]*len(P); H=kinds(P,ink(P,one,one)); G=strokes([(None,a*U,y*44.,b*U,y*44.+30) for y,a,b,e in P],H); t,w=s.spread(P,H,G,sorted(s.posts(P,H,k)),*K); return [(*p,a,b) for p,a,b in zip(P,t,w)]
    def draw(s,i,K):
        from vec import Path; o=Path(); O=o.getPen()
        for y,a,b,e,t,w in s.rows(i,K):
            x0,x1,c=span((y,a,b,e),w); m=(y+.5)*U+6; h=HS*t; l=12.6; q=.4142
            O.moveTo((x0+l,m-h)); O.lineTo((x1,m-h)); O.qCurveTo((x1+(c-x1)*2/3,m),(c,m)); O.qCurveTo((x1+(c-x1)*2/3,m),(x1,m+h)); O.lineTo((x0+l,m+h)); O.qCurveTo((x0+l-l*q,m+h),(x0,m+h*q),(x0,m)); O.qCurveTo((x0,m-h*q),(x0+l-l*q,m-h),(x0+l,m-h)); O.closePath()
        return o
def snap(R):
    """굽기 좋게 굵기는 1, 길이는 한쪽에 1씩 끊는다. 굵기를 끊고 남는 몫은 다음 줄로 넘겨 획 전체의 굵기는 푼 값 그대로다"""
    T={}; left={}
    for y,t in sorted({(r[0],r[4]) for r in R}): x=2*HS*t+left.get(t,0); T[y,t]=n=round(x); left[t]=x-n
    return {(y,a):(b-a,e,T[y,t],round((b-a-.15)*U*(w-1)/2)) for y,a,b,e,t,w in R}
def baked(I):
    K=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'even_Scan.json'))); F=Scan(); return [(i,snap(F.rows(i,K[chr(0xAC00+i)]))) for i in I]
if __name__=='__main__': import level_px; main(level_px.Scan,'Scan')
