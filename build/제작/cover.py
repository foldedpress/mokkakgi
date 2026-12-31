"""윤곽이 화소마다 덮은 넓이를 어림 없이 셈한다. PIL로 세 배 크게 칠해 줄이면 가는 줄의 굵기가 화소 단위로 끊겨 짙기가 2~5%씩 튀었다"""
import numpy as np
def cover(polys,n,m=None):
    """polys: 화소 자리의 꼭짓점 목록(아래로 갈수록 y가 크다). 같은 쪽으로 도는 윤곽은 먹, 거꾸로 도는 윤곽은 구멍. n×m 그림(0~1)"""
    m=m or n; A=[np.asarray(f,float) for f in polys if len(f)>2]
    if not A: return np.zeros((n,m),np.float32)
    a=np.concatenate(A); b=np.concatenate([np.roll(f,-1,0) for f in A]); q=a[:,1]!=b[:,1]; a=a[q]; b=b[q]; d=b-a; E=len(a); e=np.arange(E); I=[e,e]; T=[np.zeros(E),np.ones(E)]
    for j in(0,1):      # 화소의 금을 지나는 자리마다 변을 끊는다
        lo=np.minimum(a[:,j],b[:,j]); hi=np.maximum(a[:,j],b[:,j]); s=np.floor(lo)+1; c=np.maximum(0,np.ceil(hi)-s).astype(int); i=np.repeat(e,c)
        if len(i): k=s[i]+np.arange(len(i))-np.repeat(np.cumsum(c)-c,c); I.append(i); T.append((k-a[i,j])/d[i,j])
    I=np.concatenate(I); T=np.concatenate(T); o=np.lexsort((T,I)); I=I[o]; T=T[o]; k=I[1:]==I[:-1]; i=I[1:][k]; t0=T[:-1][k]; t1=T[1:][k]; tm=(t0+t1)/2
    x=a[i,0]+d[i,0]*tm; y=a[i,1]+d[i,1]*tm; h=d[i,1]*(t1-t0); px=np.floor(x).astype(int); py=np.floor(y).astype(int); u=(py>=0)&(py<n); px=np.clip(px,0,m-1); f=np.clip(x-px,0,1); w=m+1
    r=np.bincount((py*w+px)[u],(h*(1-f))[u],n*w)+np.bincount((py*w+px+1)[u],(h*f)[u],n*w); g=np.cumsum(r.reshape(n,w),1)[:,:m]; return np.clip(np.abs(g),0,1).astype(np.float32)
