# python3 tools/3d/flt_sheet.py -> tools/3d/flt/atlas.webp
# 상점 그림 간판 묶음을 사용자가 준 아이콘 시트(flt/sheet_src.png, 6×6칸)에서 잘라 만든다(2026-12-19 사용자 결정: 모형 대신 그림을 그대로 굽는다).
# 칸마다 배경(연한 회청색)을 테두리에서부터 지워 투명하게 하고, 256칸 묶음(play_game.js FLTK_ 순서)에 담는다.
import os,re,numpy as np
from PIL import Image
from scipy import ndimage
D=os.path.dirname(os.path.abspath(__file__))
SHEET=[['cross','tooth','pill','meat','chicken','burger'],['icecream','cup','milk','bread','grain','pencil'],['tv','fist','tools','bowl','lotus','ball8'],
       ['won','pc','guitar','shirt','phone','heart'],['cart','flower','sandwich','toy','tee','shoe'],['pizza','donut','realty','book','game','fruit']]
K=re.search(r"const FLTK_=\[([^\]]*)\]",open(os.path.join(D,'play_game.js')).read()).group(1).replace("'","").split(',')
C,COLS=256,6;OW=7;HOLES={'donut'};ROWS=(len(K)+COLS-1)//COLS
# 카트 격자 칸은 흰색 그대로 둔다(사용자 결정)
src=Image.open(os.path.join(D,'flt','sheet_src.png')).convert('RGB');W,H=src.size;cw,ch=W/6,H/6
out=Image.new('RGBA',(COLS*C,ROWS*C),(0,0,0,0))
for r,row in enumerate(SHEET):
    for c,k in enumerate(row):
        if k not in K:continue
        im=np.array(src.crop((round(c*cw),round(r*ch),round((c+1)*cw),round((r+1)*ch)))).astype(float)
        bg=np.median(np.concatenate([im[0],im[-1],im[:,0],im[:,-1]]),axis=0)
        d=np.sqrt(((im-bg)**2).sum(-1))
        near=d<9;lab,n=ndimage.label(near);edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
        bgm=np.isin(lab,list(edge))  # 테두리에 닿은 배경만(흰 물건 속 연한 그늘은 배경색과 비슷해 남긴다)
        if k in HOLES:  # 안에 갇힌 배경은 구멍이 있는 것만: 거의 같은 색(d<7)이고 충분히 큰 덩어리
            tight=d<7;lt,nt=ndimage.label(tight);szt=ndimage.sum(tight,lt,range(nt+1));bgm|=(szt[lt]>25)&tight
        bgm=ndimage.binary_opening(bgm,iterations=1)|(bgm&~ndimage.binary_dilation(~bgm,iterations=1))  # 배경 가장자리 잡티 정리
        ring=ndimage.binary_dilation(bgm,iterations=1)&~bgm
        a=np.ones(d.shape);a[bgm]=0;a[ring]=np.clip((d[ring]-5)/14,0,1)  # 가장자리 한 픽셀만 반투명(흰 물건 테두리가 배경색으로 물들지 않게)
        fg=a>0;lf,nf=ndimage.label(fg);szf=ndimage.sum(fg,lf,range(nf+1));a[(szf[lf]<fg.sum()*.015)&fg]=0  # 따로 떨어진 작은 조각(반짝임 표시 등)은 지운다
        if k=='fruit':hh,ww=a.shape;yy,xx=np.mgrid[0:hh,0:ww];a[(yy<hh*.32)&(xx<ww*.4)&(im.min(-1)>200)]=0  # 사과 왼쪽 위 반짝임 표시 지움
        rgb=im.copy();m=ring&(a>0);rgb[m]=np.clip((im[m]-(1-a[m,None])*bg)/a[m,None],0,255)
        tile=Image.fromarray(np.dstack([rgb,a*255]).astype(np.uint8),'RGBA')
        bb=tile.getbbox();tile=tile.crop(bb);s=(C*.92-2*OW)/max(tile.size);tile=tile.resize((max(1,round(tile.size[0]*s)),max(1,round(tile.size[1]*s))),Image.LANCZOS)
        ta=np.array(tile).astype(float);P=OW+2;ta=np.pad(ta,((P,P),(P,P),(0,0)))
        dist=ndimage.distance_transform_edt(ta[...,3]<128);oa=np.clip(OW+.5-dist,0,1)  # 흰 테두리(스티커처럼): 누끼 가장자리 정리, 옆면도 흰색이 된다
        al=ta[...,3:]/255;ta[...,:3]=ta[...,:3]*al+255*(1-al);ta[...,3]=np.maximum(ta[...,3],oa*255);tile=Image.fromarray(ta.astype(np.uint8),'RGBA')
        i=K.index(k);x0=(i%COLS)*C+(C-tile.size[0])//2;y0=(i//COLS)*C+(C-tile.size[1])//2;out.alpha_composite(tile,(x0,y0))
# 추가 시트(2026-12-20, flt/sheet_src2.png): 칸 없이 흩어진 스티커 그림 — 덩어리를 찾아 위→아래·왼→오른 순으로 SHEET2에 맞춘다.
# 원본의 흰 스티커 테두리는 지우고(순백만, 크림색 생크림은 남김) 위와 같은 두께의 흰 테두리를 다시 두른다.
SHEET2=['hat','palette','cake','key','dog']
s2=np.array(Image.open(os.path.join(D,'flt','sheet_src2.png')).convert('RGB')).astype(float)
bg2=np.median(np.concatenate([s2[0],s2[-1],s2[:,0],s2[:,-1]]),axis=0);d2=np.sqrt(((s2-bg2)**2).sum(-1))
fg2=d2>20;lb2,n2=ndimage.label(fg2);sz2=ndimage.sum(fg2,lb2,range(n2+1));big=[i for i in range(1,n2+1) if sz2[i]>5000]
cs=[ndimage.center_of_mass(lb2==i) for i in big];big=[b for _,b in sorted(zip(cs,big),key=lambda t:(round(t[0][0]/200),t[0][1]))]
for k,bi in zip(SHEET2,big):
    if k not in K:continue
    ys,xs=np.where(lb2==bi);y0_,y1_,x0_,x1_=ys.min()-4,ys.max()+5,xs.min()-4,xs.max()+5
    im=s2[y0_:y1_,x0_:x1_];d=d2[y0_:y1_,x0_:x1_];own=ndimage.binary_dilation(lb2[y0_:y1_,x0_:x1_]==bi,iterations=2)
    shd=(im[...,2]>=im[...,0]+6)&(im.max(-1)-im.min(-1)<34)&(im.min(-1)>140);near=(d<12)|shd|~own;  # 스티커 아래 회청 그림자도 배경
    lab,n=ndimage.label(near);szn=ndimage.sum(near,lab,range(n+1))
    bgm=(szn[lab]>25)&near  # 바깥 배경 + 안쪽 구멍(팔레트·열쇠 구멍)
    white=(im.min(-1)>=222)&(im.max(-1)-im.min(-1)<16)
    bd=ndimage.binary_dilation(bgm,iterations=3);lw,nw=ndimage.label(white|bd);keep=set(np.unique(lw[bgm]))-{0};bgm=np.isin(lw,list(keep))|bgm;bgm|=ndimage.binary_dilation(bgm,iterations=3)&(d<55)&~(white&~bgm)  # 배경에 닿은 순백 = 원본 테두리
    bgm=ndimage.binary_opening(bgm,iterations=1)|(bgm&~ndimage.binary_dilation(~bgm,iterations=1))
    a=np.ones(d.shape);a[bgm]=0;ring=ndimage.binary_dilation(bgm,iterations=1)&~bgm;a[ring]=.5
    fg=a>0;lf,nf=ndimage.label(fg);szf=ndimage.sum(fg,lf,range(nf+1));a[(szf[lf]<fg.sum()*.015)&fg]=0
    tile=Image.fromarray(np.dstack([im,a*255]).astype(np.uint8),'RGBA');tile=tile.crop(tile.getbbox())
    sc=(C*.92-2*OW)/max(tile.size);tile=tile.resize((max(1,round(tile.size[0]*sc)),max(1,round(tile.size[1]*sc))),Image.LANCZOS)
    ta=np.array(tile).astype(float);P=OW+2;ta=np.pad(ta,((P,P),(P,P),(0,0)))
    dist=ndimage.distance_transform_edt(ta[...,3]<128);oa=np.clip(OW+.5-dist,0,1)
    al=ta[...,3:]/255;ta[...,:3]=ta[...,:3]*al+255*(1-al);ta[...,3]=np.maximum(ta[...,3],oa*255);tile=Image.fromarray(ta.astype(np.uint8),'RGBA')
    i=K.index(k);x0=(i%COLS)*C+(C-tile.size[0])//2;y0=(i//COLS)*C+(C-tile.size[1])//2;out.alpha_composite(tile,(x0,y0))
out=out.resize((out.size[0]//2,out.size[1]//2),Image.LANCZOS)  # 2026-12-20 메모리: 칸 256 → 128(간판은 화면에서 작다, GPU 16MB → 4MB)
p=os.path.join(D,'flt','atlas.webp');out.save(p,'WEBP',quality=92,method=6);print(p,out.size,os.path.getsize(p))
