#!/usr/bin/env python3
"""극장 그림(간판 2·포스터 6)에 나오는 주민·동물·구름이 모으기: 게임 모형을 찍은 투명 사진 → 한 장(webp) + 바깥 윤곽(OpenCV, 뒤에서 드는 빛 테두리용) → cnfig.js
쓰기: python3 figshot.py 사진폴더 제목글꼴.ttf   (사진은 시험 페이지에서 __dbg.chShot·__dbg.petSh·__CLD 로 찍는다. 차림·얼굴은 KMOD.md '극장 그림')
색면 윤곽만으로 칠해 보니 눈이 뭉개지고 살색이 얼룩졌다 → 사진을 그대로 쓴다. 배경·배치는 kmod.js '극장 그림'."""
import sys,os,io,json,base64,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
# 이름: 사진, 높이(픽셀)
F={'girl':('c0',330),'boy':('c1',310),'det':('m0',300),'lg':('c3',250),'lb':('m11',250),'cheese':('e0',230),'grey':('e1',150),'cal':('e2',180),'siam':('e3',130),'pers':('e4',150),
 'shiba':('e5',170),'corgi':('e6',170),'bich':('e7',170),'gold':('e8',200),'cld':('w3',190),'cldn':('w1',210)}
T=['별똥별 여행','고양이 섬','달나라 낮잠','구름이 대소동','탐정 몽','첫눈 오는 날','명견 삼총사','달빛 고양이']
pth=lambda q,e:(lambda p:'' if len(p)<3 else 'M%d %dl'%tuple(p[0])+' '.join('%d %d'%tuple(v) for v in np.diff(p,axis=0)).replace(' -','-')+'z')(cv2.approxPolyDP(q,e,True)[:,0])
cont=lambda m,e,mn,md=cv2.RETR_CCOMP:''.join(pth(q,e) for q in cv2.findContours(m,md,cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(q)>=mn)
def title(t,ft):
    f=ImageFont.truetype(ft,200);x0,y0,x1,y1=f.getbbox(t);im=Image.new('L',(x1-x0+8,y1-y0+8));ImageDraw.Draw(im).text((4-x0,4-y0),t,font=f,fill=255)
    a=(np.array(im)>127).astype(np.uint8);return {'w':a.shape[1],'h':a.shape[0],'p':cont(a,1.3,20)}
if __name__=='__main__':
    L=[];O={}
    for k,(p,h) in F.items():
        im=Image.open(os.path.join(sys.argv[1],p+'.png')).convert('RGBA');im=im.crop(im.getchannel('A').point(lambda v:255*(v>100)).getbbox());im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
        al=im.getchannel('A');im=ImageEnhance.Color(im.convert('RGB')).enhance(1.12);im.putalpha(al);L.append((k,im))
    L.sort(key=lambda q:-q[1].height);W=1024;x=y=rh=0;P=[]
    for k,im in L:
        if x+im.width>W:x=0;y+=rh+2;rh=0
        P.append((k,im,x,y));x+=im.width+2;rh=max(rh,im.height)
    A=Image.new('RGBA',(W,y+rh))
    for k,im,x,y in P:
        A.paste(im,(x,y));m=(np.array(im)[...,3]>120).astype(np.uint8);O[k]={'x':x,'y':y,'w':im.width,'h':im.height,'o':cont(m,.8,40,cv2.RETR_EXTERNAL)}
    b=io.BytesIO();A.save(b,'WEBP',quality=84,method=6,alpha_quality=80);A.save('/tmp/cnatlas.png');O['t']=[title(t,sys.argv[2]) for t in T]
    s='/* figshot.py가 만든다 — 손으로 고치지 않는다. 극장 그림 속 주민·동물·구름이(게임 모형을 찍은 그림 한 장)와 제목. 무늬를 굽기 전에 풀려 있어야 해서 여기서 기다린다 */window.__CNF='+json.dumps(O,separators=(',',':'))+';\n'
    s+="window.__CNF.im=await(async()=>{try{const i=new Image();i.src='data:image/webp;base64,"+base64.b64encode(b.getvalue()).decode()+"';await i.decode();return i;}catch(e){return null;}})();\n"
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cnfig.js'),'w').write(s);print(A.size,len(s)//1024,'KB')
