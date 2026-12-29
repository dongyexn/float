# 링크 미리보기 그림(카톡·디스코드 등) — 타이틀의 흰 구름 로고·게임에서 찍은 섬·구름이를 한 하늘에 얹는다.
import sys,os
from PIL import Image,ImageFilter,ImageDraw
D=os.path.dirname(os.path.abspath(__file__));S=2
def sky(w,h):
    a,b=(0x4F,0xAE,0xF2),(0xBF,0xE8,0xFB);m=Image.new('RGB',(1,h))
    for y in range(h):t=y/(h-1);m.putpixel((0,y),tuple(round(p+(q-p)*t) for p,q in zip(a,b)))
    return m.resize((w,h)).convert('RGBA')
def put(B,n,cx,cy,w,op=1,sh=0,flip=0,k=1):# 가운데 자리·폭(1200x630 기준)
    m=Image.open(os.path.join(D,n+'.webp')).convert('RGBA');w=round(w*S*k);m=m.resize((w,round(m.height*w/m.width)),Image.LANCZOS)
    if flip:m=m.transpose(Image.FLIP_LEFT_RIGHT)
    a=m.getchannel('A')
    if op<1:m.putalpha(a.point(lambda v:round(v*op)))
    x,y=round(cx*S*k-m.width/2),round(cy*S*k-m.height/2)
    if sh:
        L=Image.new('L',B.size,0);L.paste(a,(x,y+round(9*S*k)));L=L.filter(ImageFilter.GaussianBlur(11*S*k)).point(lambda v:round(v*sh));B.paste(Image.new('RGBA',B.size,(24,84,160,255)),(0,0),L)
    B.alpha_composite(m,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))
def ga(B,k,dy=0,isl=('resort_day',370,335,700)):# 가(2026-12-29 사용자: 섬은 왼쪽): 왼쪽 섬, 오른쪽 로고와 구름이
    P=lambda n,x,y,w,**o:put(B,n,x,y+dy,w,k=k,**o)
    P('c1_day',150,95,220,op=.75);P('c3_day',455,72,160,op=.6)
    P(*isl);P('c2_day',110,590,370,op=.97,flip=1);P('c0_day',555,612,360,op=.97)
    P('la_day',885,158,500,sh=.28);P('goorm',900,425,440,sh=.3)
def na(B,k,dy=0):# 나: 가운데 로고와 큰 구름이, 양옆 섬
    P=lambda n,x,y,w,**o:put(B,n,x,y+dy,w,k=k,**o)
    P('c1_day',150,95,210,op=.7);P('c3_day',1060,90,190,op=.7)
    P('farm_day',210,390,540);P('resort_day',990,380,540)
    P('c0_day',130,610,360,op=.97);P('c2_day',1080,610,380,op=.97,flip=1)
    P('goorm',600,440,520,sh=.3);P('la_day',600,135,560,sh=.28)
def make(f,w=1200,h=630):
    k=w/1200;B=sky(w*S,h*S);f(B,k,dy=(h/k-630)/2);return B.convert('RGB').resize((w,h),Image.LANCZOS)
if __name__=='__main__':# python3 tools/icon/og/og.py [na] -> icons/og.jpg
    make(na if sys.argv[1:]==['na'] else ga).save(os.path.join(D,'../../../icons/og.jpg'),quality=88,optimize=True,progressive=True)
