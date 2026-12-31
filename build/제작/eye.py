"""눈에 보이는 짙기. 살짝 흐리게 본 뒤(실눈) 먹이 있는 자리의 평균 짙기(찐하기)와 글자 칸 전체의 먹(양)을 잰다.
eye.py 글꼴... : 편차와 양 끝 글자"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from grey import H as SAM
S=100
def look(im,s=S):
    """im: 먹이 255인 그림. (찐하기, 먹의 양)"""
    b=np.asarray(im.filter(ImageFilter.GaussianBlur(s*.055)),float)/255; a=np.asarray(im,float)/255; t=a.sum()
    return (b*b).sum()/b.sum(),t/(s*s*.836)
def of(F,c,s=S):
    im=Image.new('L',(int(s*1.5),int(s*1.5)),0); ImageDraw.Draw(im).text((s*.25,s*.15),c,font=F,fill=255); return look(im,s)
if __name__=='__main__':
    for p in sys.argv[1:]:
        F=ImageFont.truetype(p,S); R={c:of(F,c) for c in SAM}
        for k,n in((0,'찐하기'),(1,'먹의 양')):
            v=np.array([r[k] for r in R.values()]); o=sorted(R,key=lambda c:R[c][k]); print('%-22s %s 평균 %.3f 편차 %.1f%% 양끝비 %.2f 옅음 %s 짙음 %s'%(p.split('/')[-1],n,v.mean(),v.std()/v.mean()*100,np.percentile(v,95)/np.percentile(v,5),''.join(o[:14]),''.join(o[-14:])))
