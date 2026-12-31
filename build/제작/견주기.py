"""전후 비교 그림. 견주기.py 나올그림 "라벨=글꼴" ...   위에는 또렷한 글, 아래에는 같은 글을 흐리게 본 띠를 나란히 놓는다.
글꼴의 윤곽을 꺼내 넓이대로 칠한다(화소 맞춤이 끼어들지 않게). 크기는 두 배(2800화소)로, 가는 줄이 뭉개져 짙어 보이지 않게 한다"""
import sys,level,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
from pathops import Path
from vec import flatten
from cover import cover
T=[(124,'다고나서물을골글기빨'),(60,'나는 어제 비 오는 골목에서 오래된 책을 읽었다'),(60,'빨래를 널고 창문을 닫으니 저녁이 왔다 고기 값'),(36,'회색조는 글자마다 고르게 보여야 한다 그 스님은 물 먹는 소리를 들었다')]
J='/System/Library/Fonts/AppleSDGothicNeo.ttc'; Z=2; W=1400; H=480
def sheet(n,f):
    F=TTFont(f,lazy=True); gs=F.getGlyphSet(); cm=F.getBestCmap(); u=F['head'].unitsPerEm; a=np.zeros((H*Z,W*Z),np.float32); y=50*Z; B=[]
    for s,t in T:
        x=50*Z; k=s*Z/u; b=y+s*.88*Z; B.append((y,y+int(s*1.3)*Z))
        for c in t:
            g=cm[ord(c)]
            if c!=' ':
                p=Path(); gs[g].draw(p.getPen(glyphSet=gs)); p.simplify(fix_winding=True,clockwise=False); m=int(s*1.4)*Z; x0,y0=int(x)-int(s*.15)*Z,int(y)-int(s*.12)*Z; q=cover([[(v*k+x-x0,b-w*k-y0) for v,w in flatten(o)] for o in p.contours],m,m); r=a[y0:y0+m,x0:x0+m]; np.maximum(r,q[:r.shape[0],:r.shape[1]],out=r)
            x+=F['hmtx'][g][0]*k
        y+=int(s*1.3)*Z
    im=Image.fromarray((255-a*255+.5).astype(np.uint8)); ImageDraw.Draw(im).text((50*Z,16*Z),n,font=ImageFont.truetype(J,20*Z),fill=0); return im,B
if __name__=='__main__':
    out,*V=sys.argv[1:]; R=[(v.split('=',1)[0],*sheet(*v.split('=',1))) for v in V]; h=(H-20)*Z; S=184*Z; im=Image.new('L',(W*Z,h*len(R)+S*len(R)+20*Z),255); y=0
    for n,r,_ in R: im.paste(r.crop((0,0,W*Z,h)),(0,y)); y+=h
    d=ImageDraw.Draw(im)
    for n,r,B in R: d.text((50*Z,y),n+', 흐리게 본 것',font=ImageFont.truetype(J,20*Z),fill=0); im.paste(r.crop((0,B[1][0]-8*Z,W*Z,B[2][1]-4*Z)).filter(ImageFilter.GaussianBlur(3.3*Z)),(0,y+26*Z)); y+=S
    im.save(out,optimize=True)
