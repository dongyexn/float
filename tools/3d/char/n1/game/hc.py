# 모자 밑 머리 비침 세기: 빨간 머리·초록 모자를 여러 방향에서 그려, 모자 한가운데 띠에 섞인 빨간 점을 센다
import sys,cv2,numpy as np
from gs import go
B="hh:.42,f:[0,.68],hc:'#d02010',top:'반팔티',body:'#ece6d8'"
H=['버킷','볼캡','베레모','페도라'];R=[(3.14,1.2),(2.4,.8),(1.57,.4),(.6,.6)]
S=["{%s,hat:'%s',hr:%d,ry:%s,cam:[0,%s,4]}"%(B,t,h,r,c) for t in H for h in(2,3) for r,c in R]
go(S,'/tmp/x.png',8,300);go(S,sys.argv[1],8,300)
im=cv2.imread(sys.argv[1]).astype(int);b,g,r=im[...,0],im[...,1],im[...,2];red=((r>110)&(g<80)).astype(np.uint8);hat=((g>r+5)&(g>120)).astype(np.uint8)
for i,t in enumerate(H):
    o=[]
    for k in range(8):
        a=red[i*300:i*300+300,k*300:k*300+300];h=hat[i*300:i*300+300,k*300:k*300+300];n=0
        for x in range(300):
            y=np.where(h[:,x])[0]
            if len(y):n+=int(a[y[0]:y[-1],x].sum())
        o.append(n)
    print(t,o)
