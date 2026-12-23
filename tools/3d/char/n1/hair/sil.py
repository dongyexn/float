# 윤곽 비교: 그림(기준) - 우리 (700px 패널)
from PIL import Image;import numpy as np
a=np.asarray(Image.open('ref/r1.png').convert('RGB')).astype(int);b=np.asarray(Image.open('n.png').convert('RGB').crop((0,0,2100,700))).astype(int)
def m(i):bg=i[5,5];return (np.abs(i-np.array(bg)).sum(2)>90)
A,B=m(a),m(b)
for k,n in enumerate('FSB'):
    P,Q=A[:,k*700:k*700+700],B[:,k*700:k*700+700]
    f=lambda M,y:(lambda x:(x[0],x[-1]) if len(x) else (-1,-1))(np.where(M[y])[0])
    print(n,'행 y: 기준(왼,오) 우리(왼,오)');print('  '.join(f'{y}:{f(P,y)[0]},{f(P,y)[1]}|{f(Q,y)[0]},{f(Q,y)[1]}' for y in range(60,460,40)))
    g=lambda M,x:(lambda y:y[0] if len(y) else -1)(np.where(M[:,x])[0]);print('  꼭대기',' '.join(f'{x}:{g(P,x)}|{g(Q,x)}' for x in range(100,660,50)))

import pickle,sys;from PIL import ImageDraw
L=pickle.load(open('lines.pkl','rb'));o=Image.new('RGB',(2100,980));r=Image.open('ref/r1.png').convert('RGB');n=Image.open('n.png').convert('RGB').crop((0,0,2100,700)).point(lambda x:min(255,int((x/255)**.6*285)));d=ImageDraw.Draw(n)
for j,k in enumerate('FSB'):
    for _,w,q in L[k]:d.line([(j*700+a,b) for a,b in q],fill=(255,30,60),width=2)
o.paste(r.crop((0,0,2100,490)),(0,0));o.paste(n.crop((0,0,2100,490)),(0,490));o.save('ov.png')
