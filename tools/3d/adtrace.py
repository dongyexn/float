#!/usr/bin/env python3
"""백화점 패션 광고 굽기: 주민 사진 두 장(투명 바탕) → 광고 한 장 → 색면 윤곽(OpenCV) → adfig.js
쓰기: python3 adtrace.py 여자.png 남자.png Jost-ExtraBold.ttf   (사진은 시험 페이지 __dbg.chShot 으로 찍는다. 옷·자세는 KMOD.md '백화점 광고')
게임은 사진 파일을 받지 않고 이 윤곽을 칠한다. 끝에 원본과의 색 차이를 잰다."""
import sys,json,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1000,600;S=2;INK='#8c2530';BG='#e8d3b0'
def comp(a,b,font,txt=1,lay='A'):
    """실제 백화점 대형 광고 짜임(2027-01-01 사진 조사): 바탕은 한 색, 모델 둘이 붙어 서고, 굵은 글자는 모델 사이에 끼우지 않는다.
    A 맨 위를 가로지르는 한 줄(머리가 글자를 살짝 가린다) · B 왼쪽 두 줄 덩어리 + 오른쪽 모델"""
    c=Image.new('RGB',(W*S,H*S),BG);d=ImageDraw.Draw(c)
    def w_(t,f,sp):return sum(f.getlength(q)+sp*S for q in t)-sp*S
    def tx(t,x,y,sz,sp,col,al='c',fw=0):
        f=ImageFont.truetype(font,int(sz*S))
        if fw:# 폭에 맞춤
            sz=sz*fw*S/w_(t,f,sp);f=ImageFont.truetype(font,int(sz*S))
        w=w_(t,f,sp);x=x*S-(w/2 if al=='c' else w if al=='r' else 0)
        for q in t:d.text((x,y*S),q,font=f,fill=col,anchor='ls');x+=f.getlength(q)+sp*S
    if txt and lay=='A':tx('NEW SEASON',W/2,136,100,0,INK,'c',928)
    if txt and lay=='B':tx('NEW',44,250,100,0,INK,'l',300);tx('SEASON',44,388,100,0,INK,'l',440);tx('THE CIRRUS',48,452,34,5,INK,'l')
    P=((b,662,160,1.06),(a,392,143,1.10)) if lay=='A' else ((b,842,96,1.10),(a,628,60,1.16))
    for p,cx,top,k in P:
        im=Image.open(p).convert('RGBA');bb=im.getbbox();im=im.crop(bb);h=int(H*S*k*.86);w=int(im.width*h/im.height);im=im.resize((w,h),Image.LANCZOS);c.paste(im,(cx*S-w//2,top*S),im)
    if txt and lay=='A':tx('THE',34,522,37,2,INK,'l');tx('CIRRUS',34,564,37,2,INK,'l');tx('2027',W-36,522,37,2,INK,'r');tx('S/S',W-36,564,37,2,INK,'r')
    return c.resize((W,H),Image.LANCZOS)
def trace(im,K=26,eps=.7,mn=14):
    A=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);F=cv2.pyrMeanShiftFiltering(A,5,14);L=cv2.cvtColor(F,cv2.COLOR_BGR2LAB).reshape(-1,3).astype(np.float32)
    cv2.setRNGSeed(7);_,lb,ct=cv2.kmeans(L,K,None,(3,60,.3),4,cv2.KMEANS_PP_CENTERS);lb=lb.reshape(H,W).astype(np.uint8);lb=cv2.medianBlur(lb,3)
    col=cv2.cvtColor(np.clip(ct,0,255).astype(np.uint8)[None],cv2.COLOR_LAB2RGB)[0];out=[]
    for k in np.argsort(-np.bincount(lb.ravel(),minlength=K)):
        m=(lb==k).astype(np.uint8);cs,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);s=''
        for q in cs:
            if cv2.contourArea(q)<mn:continue
            p=cv2.approxPolyDP(q,eps,True)[:,0]
            if len(p)<3:continue
            dd=np.diff(p,axis=0);s+='M%d %dl'%tuple(p[0])+' '.join('%d %d'%tuple(v) for v in dd).replace(' -','-')+'z'
        if s:out.append(['#%02x%02x%02x'%tuple(int(v) for v in col[k]),s])
    return out
if __name__=='__main__':
    import os
    im=comp(*sys.argv[1:4]);im.save('/tmp/adw/ad.png');im0=comp(*sys.argv[1:4],txt=0);o=trace(im0)
    # 글자는 사람과 따로 또렷하게 뜬다(4배로 키워 문턱값을 끊고 네 배 좌표로 적는다)
    m=np.abs(np.array(im).astype(int)-np.array(im0)).max(2).astype(np.uint8);m=cv2.resize(m,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);m=(m>m.max()*.5).astype(np.uint8);t=''
    for q in cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(q)<30:continue
        v=cv2.approxPolyDP(q,1.6,True)[:,0];t+='M%d %dl'%tuple(v[0])+' '.join('%d %d'%tuple(e) for e in np.diff(v,axis=0)).replace(' -','-')+'z'
    # 입처럼 가는 선은 색 묶기에서 지워진다: 피부 위의 짙고 얇은 선만 따로 떠서 얹는다(4배 좌표)
    B=cv2.resize(np.array(im0)[...,::-1],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);G=cv2.cvtColor(B,cv2.COLOR_BGR2GRAY);bh=cv2.morphologyEx(G,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)));bg=cv2.morphologyEx(G,cv2.MORPH_CLOSE,np.ones((41,41)));m=((bh>38)&(bg>205)).astype(np.uint8);mo=''
    nl,lb,st,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,nl):
        x,y,w,h,ar=st[i]
        if w<90 or w<h*2.4 or y<380*4 or y+h>450*4:continue
        for q in cv2.findContours((lb==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
            v=cv2.approxPolyDP(q,1.2,True)[:,0];mo+='M%d %dl'%tuple(v[0])+' '.join('%d %d'%tuple(e) for e in np.diff(v,axis=0)).replace(' -','-')+'z'
        print('입',x//4,y//4,w//4,h//4)
    if mo:o.append(['#6a3a30',mo,.25])
    o.append([INK,t,.25]);p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'adfig.js')
    s='/* adtrace.py가 만든다 — 손으로 고치지 않는다. 백화점 패션 광고(모델은 게임 주민) 1000×600, [색, 윤곽] */window.__ADF='+json.dumps(o,separators=(',',':'))+';\n';open(p,'w').write(s);print(len(s)//1024,'KB',len(o),'색')
