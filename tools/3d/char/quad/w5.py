from v2 import *
bones();C=pickle.load(open('C.pkl','rb'));hd=head();hd.P=warp(hd.P);hd.N=vn(hd.P,hd.F);ims=[]
bare=[M(*(lambda X,Q,A,_:(shift(X,A,.018),Q)+b2.pack4(A))(*(lambda B:b2.mirror(B['X'],B['Q'],B['A'],B['S']))(pickle.load(open('B.pkl','rb')))))]
t=[bmask(C['반팔티']),cloth('반팔티')];sl=[bmask(C['민소매']),cloth('민소매')]
p1=dict(upper_armL=Z(.5));p2=dict(upper_armL=Z(.9));p3=dict(upper_armL=Z(1.5))
for m in(bare,t):
    for x,p,ry in((.2,{},0),(.2,p1,0),(.2,p2,0),(.17,p3,0),(-.2,wave(.12),0)):ims.append(draw(m,ry,c=(x,.4,.09),half=.15,S=380,pose=p,legd=.018))
for m in(bare,t+[pants()],sl+[pants('반팔티')]):ims.append(draw(m+[hd],-90,c=(0,.3,.09),half=.33,S=380,legd=.018))
ims.append(draw(t+[pants(),shoes(),hd],-90,c=(0,.62,.05),half=.68,S=380,legd=.018));ims.append(draw(bare+[hd],-45,c=(0,.3,.09),half=.33,S=380,legd=.018))
sheet(ims,5,'w4.png')
from glb import load
g,o=load('/home/claude/float/tools/3d/base15/base15.glb');b0=[M(o[0][1],o[0][2],None,None,(1,.86,.72),True)]
ims=[];h2=head()
full=bare+[hd]
for m in(b0,full,t+[pants(),shoes(),hd]):
    for ry,c,h in((-90,(0,.68,.06),.72),(-45,(0,.68,.06),.72),(0,(0,.68,.06),.72),(180,(0,.68,.06),.72),(-90,(0,.3,.09),.33)):ims.append(draw(m,ry,c=c,half=h,S=400,legd=.018))
sheet(ims,5,'w5.png')
