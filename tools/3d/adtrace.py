#!/usr/bin/env python3
"""백화점 패션 광고 굽기: 주민 사진 두 장(투명 바탕) → 광고 한 장 → 색면 윤곽(OpenCV) → adfig.js
쓰기: python3 adtrace.py 여자.png 남자.png JosefinSans.ttf   (사진은 시험 페이지 __dbg.chShot 으로 찍는다. 옷·자세는 KMOD.md '백화점 광고')
게임은 사진 파일을 받지 않고 이 윤곽을 칠한다. 끝에 원본과의 색 차이를 잰다."""
import sys,json,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1000,600;S=2;INK='#7d2f34';CX=492
def comp(a,b,font,txt=1):
    c=Image.new('RGB',(W*S,H*S),'#e6c7a4');d=ImageDraw.Draw(c)
    d.rectangle([W*S//2,0,W*S,H*S],fill='#a9bfcc')
    d.ellipse([S*(W//2-225),S*65,S*(W//2+225),S*515],fill='#f6ead6')
    for p,cx,top,k in ((a,212,14,1.30),(b,790,48,1.24)):
        im=Image.open(p).convert('RGBA');bb=im.getbbox();im=im.crop(bb);h=int(H*S*k*.86);w=int(im.width*h/im.height);im=im.resize((w,h),Image.LANCZOS);c.paste(im,(cx*S-w//2,top*S),im)
    def tx(t,y,sz,sp,col):
        f=ImageFont.truetype(font,sz*S);w=sum(f.getlength(q)+sp*S for q in t)-sp*S;x=CX*S-w/2
        for q in t:d.text((x,y*S),q,font=f,fill=col,anchor='ls');x+=f.getlength(q)+sp*S
    if txt:tx('NEW',262,74,8,INK);tx('SEASON',314,43,4,INK);tx('THE CIRRUS',356,21,2,INK)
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
        if w<90 or w<h*2.4 or y<330*4 or y+h>385*4:continue
        for q in cv2.findContours((lb==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
            v=cv2.approxPolyDP(q,1.2,True)[:,0];mo+='M%d %dl'%tuple(v[0])+' '.join('%d %d'%tuple(e) for e in np.diff(v,axis=0)).replace(' -','-')+'z'
        print('입',x//4,y//4,w//4,h//4)
    if mo:o.append(['#6a3a30',mo,.25])
    o.append([INK,t,.25]);p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'adfig.js')
    s='/* adtrace.py가 만든다 — 손으로 고치지 않는다. 백화점 패션 광고(모델은 게임 주민) 1000×600, [색, 윤곽] */window.__ADF='+json.dumps(o,separators=(',',':'))+';\n';open(p,'w').write(s);print(len(s)//1024,'KB',len(o),'색')
