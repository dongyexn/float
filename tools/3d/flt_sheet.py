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
C,COLS=256,6;ROWS=(len(K)+COLS-1)//COLS
src=Image.open(os.path.join(D,'flt','sheet_src.png')).convert('RGB');W,H=src.size;cw,ch=W/6,H/6
out=Image.new('RGBA',(COLS*C,ROWS*C),(0,0,0,0))
for r,row in enumerate(SHEET):
    for c,k in enumerate(row):
        if k not in K:continue
        im=np.array(src.crop((round(c*cw),round(r*ch),round((c+1)*cw),round((r+1)*ch)))).astype(float)
        bg=np.median(np.concatenate([im[0],im[-1],im[:,0],im[:,-1]]),axis=0)
        d=np.sqrt(((im-bg)**2).sum(-1))
        near=d<16;lab,n=ndimage.label(near);edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
        sz=ndimage.sum(near,lab,range(n+1));bgm=np.isin(lab,list(edge))|((sz[lab]>30)&near)  # 테두리에 닿은 배경 + 안에 갇힌 배경(도넛 구멍·카트 틈)
        ring=ndimage.binary_dilation(bgm,iterations=2)&~bgm
        a=np.ones(d.shape);a[bgm]=0;a[ring]=np.clip((d[ring]-10)/26,0,1)
        rgb=im.copy();m=ring&(a>0);rgb[m]=np.clip((im[m]-(1-a[m,None])*bg)/a[m,None],0,255)
        tile=Image.fromarray(np.dstack([rgb,a*255]).astype(np.uint8),'RGBA')
        bb=tile.getbbox();tile=tile.crop(bb);s=(C*.92)/max(tile.size);tile=tile.resize((max(1,round(tile.size[0]*s)),max(1,round(tile.size[1]*s))),Image.LANCZOS)
        i=K.index(k);x0=(i%COLS)*C+(C-tile.size[0])//2;y0=(i//COLS)*C+(C-tile.size[1])//2;out.alpha_composite(tile,(x0,y0))
p=os.path.join(D,'flt','atlas.webp');out.save(p,'WEBP',quality=92,method=6);print(p,out.size,os.path.getsize(p))
