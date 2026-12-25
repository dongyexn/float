"""빠른 미리보기(화가 알고리즘): views(각도) × [면, 와이어]"""
import numpy as np, cairocffi as c
def draw(parts,out,angs=(0,40,90,180),cy=.32,hh=.36,px=460,wire=(0,1),pit=.06):
    W=c.ImageSurface(c.FORMAT_RGB24,px*len(angs),px*len(wire));x=c.Context(W);x.set_source_rgb(.87,.9,.93);x.paint()
    for r,w in enumerate(wire):
        for k,a in enumerate(angs):
            t=np.radians(a);R=np.array([[np.cos(t),0,-np.sin(t)],[0,1,0],[np.sin(t),0,np.cos(t)]]);Rx=np.array([[1,0,0],[0,np.cos(pit),-np.sin(pit)],[0,np.sin(pit),np.cos(pit)]]);L=np.array([-.35,.55,.76]);x.save();x.rectangle(k*px,r*px,px,px);x.clip();A=[]
            for X,N,Q,col in parts:
                P=(X-[0,cy,.096])@R.T@Rx.T;M=N@R.T@Rx.T;fn=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3]]-P[Q[:,1]]);v=fn[:,2]>0;s=.62+.38*np.clip(M[Q].mean(1)@L,0,1);z=P[Q][:,:,2].mean(1)
                for i in np.nonzero(v)[0]:A.append((z[i],P[Q[i]][:,:2],s[i],col))
            for z,p,s,col in sorted(A,key=lambda e:e[0]):
                q=np.stack([k*px+px/2+p[:,0]/hh*px/2,r*px+px/2-p[:,1]/hh*px/2],1);x.move_to(*q[0]);[x.line_to(*e) for e in q[1:]];x.close_path();x.set_source_rgb(*[s*e for e in col]);x.fill_preserve();x.set_line_width(.7);
                if w:x.set_source_rgba(.45,.2,.08,.75)
                x.stroke()
            x.restore()
    W.write_to_png(out)
SK=(1,.90,.80)
if __name__=='__main__':
    import body as B
    f,X,N,Q,I=B.body();X,(N,),Q,o,s=B.mirror(X,[N],Q);draw([(X,N,Q,SK)],'/tmp/n2.png');draw([(X,N,Q,SK)],'/tmp/n2z.png',angs=(0,35,70,150),cy=.50,hh=.17)
