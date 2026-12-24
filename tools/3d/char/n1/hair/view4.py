"""시안 카메라(cams.json)로 두상 좌표 → 그림 화소(864x1152)"""
import json,numpy as np
CAM=json.load(open('/home/claude/new/hair/cams.json'));OFF=np.array([0,.019,0.]);PIT=0.
import os
if os.path.exists('/home/claude/new/hair/pose.json'):_p=json.load(open('/home/claude/new/hair/pose.json'));OFF=np.array(_p['off']);PIT=_p['pit']
PV=np.array([0,.60,0])
def world(V):
    q=V-PV;c,s=np.cos(PIT),np.sin(PIT);return np.stack([q[...,0],q[...,1]*c-q[...,2]*s,q[...,1]*s+q[...,2]*c],-1)+PV+OFF
def project(V,k):
    ry,rx,cx,cy,h=CAM[k];p=world(V);c,s=np.cos(ry),np.sin(ry);x=p[...,0]*c+p[...,2]*s;z=-p[...,0]*s+p[...,2]*c;y=p[...,1];D=h/np.tan(np.radians(11))
    f=np.array([0,-np.sin(rx),-np.cos(rx)]);u=np.array([0,np.cos(rx),-np.sin(rx)]);X=x-cx;Y=y-(cy+np.sin(rx)*D);Z=z-np.cos(rx)*D;de=Y*f[1]+Z*f[2];up=Y*u[1]+Z*u[2];t=np.tan(np.radians(11))
    return 432+X/(de*t)*576,576-up/(de*t)*576,de
def campos(k):   # 두상 좌표(회전 전)에서 본 카메라 위치
    ry,rx,cx,cy,h=CAM[k];D=h/np.tan(np.radians(11));P=np.array([cx,cy+np.sin(rx)*D,np.cos(rx)*D]);c,s=np.cos(ry),np.sin(ry);P=np.array([P[0]*c-P[2]*s,P[1],P[0]*s+P[2]*c])-OFF-PV;c,s=np.cos(-PIT),np.sin(-PIT);return np.array([P[0],P[1]*c-P[2]*s,P[1]*s+P[2]*c])+PV
