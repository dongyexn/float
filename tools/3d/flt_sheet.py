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
C,COLS=256,6;HOLES={'donut','cart'};ROWS=(len(K)+COLS-1)//COLS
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
        if k=='cart':  # 카트 격자 칸: 바구니 안쪽의 연한 푸른 흰색(물건이 없는 칸)은 모두 비운다 — 노랑·주황·초록·베이지 물건은 남김
            f=im.astype(int);mx=f.max(-1);mn=f.min(-1);pale=(mn>165)&(f[...,2]>=f[...,0]-2)&(mx-mn<48)
            blue=(f[...,2]>f[...,0]+45)&(f[...,2]>150);bas=ndimage.binary_fill_holes(ndimage.binary_closing(blue,iterations=4));pale&=ndimage.binary_erosion(bas,iterations=1)  # 파란 바구니 안쪽만(은색 손잡이·바퀴대는 남김)
            lp,npl=ndimage.label(pale);szp=ndimage.sum(pale,lp,range(npl+1));bgm|=(szp[lp]>12)&pale
        bgm=ndimage.binary_opening(bgm,iterations=1)|(bgm&~ndimage.binary_dilation(~bgm,iterations=1))  # 배경 가장자리 잡티 정리
        ring=ndimage.binary_dilation(bgm,iterations=1)&~bgm
        a=np.ones(d.shape);a[bgm]=0;a[ring]=np.clip((d[ring]-5)/14,0,1)  # 가장자리 한 픽셀만 반투명(흰 물건 테두리가 배경색으로 물들지 않게)
        fg=a>0;lf,nf=ndimage.label(fg);szf=ndimage.sum(fg,lf,range(nf+1));a[(szf[lf]<fg.sum()*.015)&fg]=0  # 따로 떨어진 작은 조각(반짝임 표시 등)은 지운다
        if k=='fruit':hh,ww=a.shape;yy,xx=np.mgrid[0:hh,0:ww];a[(yy<hh*.32)&(xx<ww*.4)&(im.min(-1)>200)]=0  # 사과 왼쪽 위 반짝임 표시 지움
        rgb=im.copy();m=ring&(a>0);rgb[m]=np.clip((im[m]-(1-a[m,None])*bg)/a[m,None],0,255)
        tile=Image.fromarray(np.dstack([rgb,a*255]).astype(np.uint8),'RGBA')
        bb=tile.getbbox();tile=tile.crop(bb);s=(C*.92)/max(tile.size);tile=tile.resize((max(1,round(tile.size[0]*s)),max(1,round(tile.size[1]*s))),Image.LANCZOS)
        i=K.index(k);x0=(i%COLS)*C+(C-tile.size[0])//2;y0=(i//COLS)*C+(C-tile.size[1])//2;out.alpha_composite(tile,(x0,y0))
p=os.path.join(D,'flt','atlas.webp');out.save(p,'WEBP',quality=92,method=6);print(p,out.size,os.path.getsize(p))
