"""트윈테일 시안(사용자가 준 빨간 머리 4면 그림, 2026-12-30)을 게임 화면(chShot 900칸, hh .42, f .66) 자리로 옮긴다.
 시안 카메라는 얼굴로 맞췄다: 정수리~턱, 코끝, 귀, 뒤통수. python3 ref.py <폴더> — 옮긴 그림·격자"""
import cv2,numpy as np,os,sys
D0=os.path.dirname(os.path.abspath(__file__));PX=900
VW=dict(front=dict(cam=[0,.25,4],ry=0),side=dict(cam=[0,.25,4],ry=-np.pi/2),back=dict(cam=[0,.25,4],ry=np.pi),top=dict(cam=[0,3.46,2],ry=0))
MP=dict(front=(305.5,43.,3.21,3.21,450,32),side=(757.,43.,3.30,3.21,80,32),back=(305.,468.,3.21,3.21,450,32),top=(845.,527.,3.15,3.15,450,100))      # 시안 기준점 u,v / 배율 / 화면 자리
def r2g(k,P):u,v,a,b,x,y=MP[k];P=np.asarray(P,float);return np.stack([x+(P[...,0]-u)*a,y+(P[...,1]-v)*b],-1)
def img(k,size=PX,ext=0):
    im=cv2.imread(D0+'/ref.png');u,v,a,b,x,y=MP[k];S=size+ext;M=np.float32([[a,0,x-u*a],[0,b,y-v*b]]);return cv2.warpAffine(im,M,(size,S),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def hair(im):
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);m=(((h[...,0]>168)|(h[...,0]<4))&(h[...,1]>120)&(h[...,2]>40)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(m)
    return np.isin(l,[i for i in range(1,n) if s[i,4]>2500]).astype(np.uint8)
if __name__=='__main__':
    D=sys.argv[1]
    for k in VW:
        g=img(k,900,60);cv2.imwrite(f'{D}/r_{k}.png',g);z=cv2.cvtColor(g,cv2.COLOR_BGR2LAB);z[...,0]=cv2.createCLAHE(3.,(6,6)).apply(z[...,0]);z=cv2.cvtColor(z,cv2.COLOR_LAB2BGR);z=cv2.resize(z,None,fx=1.7,fy=1.7)
        for i in range(0,960,50):
            j=int(i*1.7);cv2.line(z,(j,0),(j,1700),(230,230,230) if i%100 else (255,255,120),1);cv2.line(z,(0,j),(1530,j),(230,230,230) if i%100 else (255,255,120),1);cv2.putText(z,str(i),(j+2,12),0,.45,(120,255,255),1);cv2.putText(z,str(i),(2,j+14),0,.45,(120,255,255),1)
        cv2.imwrite(f'{D}/g_{k}.png',z)
