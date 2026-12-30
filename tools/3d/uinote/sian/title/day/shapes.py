# 생김새 그림 2단계: shapes.js가 만든 섬 칸을 부드러운 윤곽(SVG)으로 → title.html의 SV
import json,numpy as np,cv2
o=json.load(open('/tmp/w/shp.json'));pk=dict(round=1,oval=1,long=1,peninsula=1,bay=2,twin=1,crescent=2,triple=1,chain=2,archi=0,sea=1)
def path(m,b):
    k=8;u=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),None,fx=k,fy=k),(0,0),1.5*k);cs,_=cv2.findContours((u>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);s=''
    x0,y0,w=b
    for c in cs:
        if cv2.contourArea(c)<20*k*k:continue
        n=max(8,round(cv2.arcLength(c,True)/k/4.2));p=c[:,0][np.linspace(0,len(c),n,endpoint=False).astype(int)]/k;p=(p-[x0,y0])/w*40+4;q=(p+np.roll(p,-1,0))/2;f=lambda v:('%.1f'%v).rstrip('0').rstrip('.')
        s+='M'+f(q[-1][0])+' '+f(q[-1][1])+''.join('Q'+' '.join(map(f,[*a,*b_])) for a,b_ in zip(p,q))+'z'
    return s
R={}
for k,i in pk.items():
    g=o[k][i];m=np.array(g['L'],np.uint8).reshape(g['N'],-1);a=m>0;ys,xs=np.where(a);w=max(np.ptp(xs),np.ptp(ys))+1;b=((xs.min()+xs.max()+1-w)/2,(ys.min()+ys.max()+1-w)/2,w)
    if k=='sea':R[k]='<path opacity=".35" d="%s"/><path d="%s"/>'%(path(a,b),path(m==1,b))
    else:R[k]='<path d="%s"/>'%path(a,b)
R['']='<path fill="none" stroke="currentColor" stroke-width="4.6" stroke-linecap="round" d="M5 18h22a6 6 0 1 0-6-6M5 26h32a6 6 0 1 1-6 6M9 34h12a5 5 0 1 1-5 5"/>'
json.dump(R,open('/tmp/w/shp_svg.json','w'));print(len(json.dumps(R)))
