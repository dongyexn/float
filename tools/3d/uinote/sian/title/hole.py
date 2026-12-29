# 외곽선 로고의 글자 틈 구멍을 외곽선 색으로 메운다
import cv2,numpy as np
p='/tmp/w/out/b3b.png';a=cv2.imread(p,-1);n,l,s,c=cv2.connectedComponentsWithStats((a[...,3]<250).astype(np.uint8))
for i in range(2,n):
    if s[i][4]<3000:m=cv2.dilate((l==i).astype(np.uint8),np.ones((3,3)))>0;a[m]=[62,16,30,255]
cv2.imwrite(p,a)
