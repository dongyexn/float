"""포니테일·반묶음 시안(사용자가 준 5면 그림 두 장, 2026-12-31)을 게임 화면(chShot 900칸, hh .42, f .66) 자리로 옮긴다.
 앞·뒤는 정수리~턱과 머리 폭으로, 옆은 얼굴 앞·귀·뒤통수 세 점으로 맞춘다(시안 머리가 우리 두상보다 앞뒤로 얕아 옆만 구간마다 늘린다).
 python3 ref.py <pony|half> <폴더> — 옮긴 그림·격자"""
import cv2,numpy as np,os,sys
D0=os.path.dirname(os.path.abspath(__file__));PX=900
VW=dict(front=dict(cam=[0,.25,4],ry=0),side=dict(cam=[0,.25,4],ry=-np.pi/2),back=dict(cam=[0,.25,4],ry=np.pi),top=dict(cam=[0,3.46,2],ry=0))
def ln(xs,ys,a,b):      # 구간 직선 + 양 끝 기울기
    xs,ys=[xs[0]-300,*xs,xs[-1]+300],[ys[0]-300*a,*ys,ys[-1]+300*b];return xs,ys
SX,SY=3.04,3.08
MAP=dict(pony=dict(front=(ln([143],[450],SX,SX),ln([401],[685],SY,SY)),side=(ln([275.8,297.4,380.8,480],[40,96,372,742],2.7,SX),ln([401],[676],SY,SY)),back=(ln([961],[450],SX,SX),ln([401],[685],SY,SY)),top=(ln([1199],[450],SX,SX),ln([300],[170],SY,SY))),
 half=dict(front=(ln([144.6],[450],SX,SX),ln([387],[685],SY,SY)),side=(ln([292.7,314,401,505],[40,96,372,748],2.7,SX),ln([386.3],[676],SY,SY)),back=(ln([935],[450],SX,SX),ln([387],[685],SY,SY)),top=(ln([1199],[450],SX,SX),ln([300],[170],SY,SY))))
def img(K,k,w=PX,h=PX):
    im=cv2.imread(D0+'/ref_%s.png'%K);(ax,bx),(ay,by)=MAP[K][k];u=np.interp(np.arange(w),bx,ax).astype(np.float32);v=np.interp(np.arange(h),by,ay).astype(np.float32);return cv2.remap(im,*np.meshgrid(u,v),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def hair(im):      # 갈색(살·눈·입은 뺀다)
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);m=(((h[...,0]<16)|(h[...,0]>172))&(h[...,1]>95)&(h[...,2]<175)&(h[...,2]>22)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(m)
    return np.isin(l,[i for i in range(1,n) if s[i,4]>2500]).astype(np.uint8)
if __name__=='__main__':
    K,D=sys.argv[1:3]
    for k in VW:
        W=1040 if k=='side' else 900;g=img(K,k,W,1100);cv2.imwrite(f'{D}/r_{K}_{k}.png',g);z=cv2.cvtColor(g,cv2.COLOR_BGR2LAB);z[...,0]=cv2.createCLAHE(3.,(6,6)).apply(z[...,0]);z=cv2.cvtColor(z,cv2.COLOR_LAB2BGR);z=cv2.resize(z,None,fx=1.7,fy=1.7)
        for i in range(0,1100,50):
            j=int(i*1.7);c=(230,230,230) if i%100 else (255,255,120);cv2.line(z,(j,0),(j,1900),c,1);cv2.line(z,(0,j),(1800,j),c,1);cv2.putText(z,str(i),(j+2,12),0,.45,(0,0,200),1);cv2.putText(z,str(i),(2,j+14),0,.45,(0,0,200),1)
        cv2.imwrite(f'{D}/g_{K}_{k}.png',z)
