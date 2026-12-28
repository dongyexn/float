# 단추용 나무 팻말: 도톰한 판(가장자리 물결) + 부드러운 나뭇결 + 나무못 + (선택) 윗변 풀·새싹·덩굴·꽃
import bpy,sys,math,random,numpy as np
from mathutils import Vector,noise,Matrix
L='/home/claude/float/tools/3d/uinote/load/'
def go(name,W,H,seed,grass=0,vine=None,sprout=None,flowers=(),nails=1,px=260,tone=(1,1,1),smp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(seed);P=.55
    # ---- 판: 둥근 네모를 촘촘한 격자로, 테두리는 물결, 두께는 가장자리에서 둥글게
    n=lambda *a:noise.noise(Vector(a))
    R=min(W,H)*.17;T=.17;nx=int(W*42);ny=int(H*42);V=[];F=[]
    def sd(x,y):
        hw=W/2+.018*n(y*2.2,seed,3)+.006*n(y*7,seed,9);hh=H/2+.026*n(x*1.15,seed+5,1)+.011*n(x*3.6,seed,7)
        qx=abs(x)-hw+R;qy=abs(y)-hh+R;return math.hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)-R
    B=.085
    # 극좌표식 대신 거리장으로 높이를 준 격자를 만들고 바깥은 버린다(경계는 거리 0으로 당긴다)
    xs=np.linspace(-W/2-.05,W/2+.05,nx);ys=np.linspace(-H/2-.05,H/2+.05,ny);ix={}
    dx=xs[1]-xs[0]
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            d=sd(x,y)
            if d>dx*1.5:continue
            X,Y=x,y
            for _ in range(3):
                d=sd(X,Y)
                if d>0:
                    e=.002;gx=(sd(X+e,Y)-d)/e;gy=(sd(X,Y+e)-d)/e;X-=gx*d;Y-=gy*d
            d=min(0,sd(X,Y));t=min(1,-d/B);z=T/2-B+B*math.sqrt(max(0,1-(1-t)**2))
            u=X*.55;v=Y*2.6+.35*n(X*.45,Y*.8,seed);g=math.sin((v+.55*n(u,v*.7,seed+2))*5.2)
            z+=(.007*g+.005*n(X*1.1,Y*5,seed+4))*t
            ix[i,j]=len(V);V.append((X,Y,z))
    for j in range(ny-1):
        for i in range(nx-1):
            q=[ix.get(k) for k in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            if None not in q:F.append(q)
    m=bpy.data.meshes.new('p');m.from_pydata(V,[],F);m.update();o=bpy.data.objects.new('p',m);S.collection.objects.link(o);m.shade_smooth()
    pass
    # 색: 결을 정점 색으로
    ca=m.color_attributes.new('c','FLOAT_COLOR','POINT');KN=[(random.uniform(-.36,.36)*W,random.uniform(-.22,.22)*H,random.uniform(.05,.08))for _ in range(1 if W<2 else 2)]
    lt=np.array([.60,.300,.115]);dk=np.array([.315,.125,.040])
    for i,(x,y,z) in enumerate(V):
        wx=x;wy=y;k=0
        for a,b,r in KN:
            q=math.hypot((x-a)*.62,y-b);k=max(k,math.exp(-(q/(r*2.2))**2));wy+=(y-b)*0+math.copysign(1,y-b+1e-6)*-.10*math.exp(-(q/(r*3))**2)
        v=wy*2.7+.5*n(wx*.42,wy*.9,seed)+.16*n(wx*1.4,wy*2,seed+8);g=.5+.5*math.sin((v+.5*n(wx*.5,v*.7,seed+2))*5.2);f=.5+.5*n(wx*1.0,wy*22,seed+3)
        a=.15+.52*g+.17*f
        for A,Bb,r in KN:
            q=math.hypot((x-A)*.62,y-Bb);w=math.exp(-(q/(r*1.5))**2);a=a*(1-w)+w*(.42+.24*math.sin(q/r*9))
        e=min(1,-sd(x,y)/.05+.1);a=a*1.06;a*=.72+.28*max(0,e)
        c=(dk+(lt-dk)*max(0,min(1,a)))*np.array(tone);ca.data[i].color=(*c,1)
    import bmesh;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.005);bmesh.ops.dissolve_degenerate(bm,dist=.002,edges=bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();m.shade_smooth()
    M=bpy.data.materials.new('w');M.use_nodes=True;N=M.node_tree;b=N.nodes['Principled BSDF'];at=N.nodes.new('ShaderNodeVertexColor');at.layer_name='c';N.links.new(at.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.62;b.inputs['Specular IOR Level'].default_value=.35;m.materials.append(M)
    def mat(nm,col,r=.6,sss=0):
        M=bpy.data.materials.new(nm);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;return M
    if nails:
        nm=mat('n',(.20,.10,.05),.5);xs_=[(-1,0),(1,0)] if H<.95 else [(-1,.0),(1,.0)]
        for sx,yy in xs_:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.05,location=(sx*(W/2-.155),yy,T/2+.012),segments=32,ring_count=16);q=bpy.context.object;q.scale=(1,1,.62);bpy.ops.object.shade_smooth();q.data.materials.append(nm)
    # 그림 조각(게임의 잎·꽃): 살짝 휜 판
    def card(img,x,y,z,s,rot,ar=1,curl=.12,flip=0,mul=1,px0=.5,py0=.5):
        k=8;V=[];F=[];U=[]
        for j in range(k+1):
            for i in range(k+1):
                a=i/k;c=j/k;V.append(((a-px0)*s,(c-py0)*s*ar,curl*s*(1-(2*a-1)**2)*.6));U.append((1-a if flip else a,c))
        for j in range(k):
            for i in range(k):q=j*(k+1)+i;F.append((q,q+1,q+k+2,q+k+1))
        me=bpy.data.meshes.new('c');me.from_pydata(V,[],F);uv=me.uv_layers.new()
        for l in me.loops:uv.data[l.index].uv=U[l.vertex_index]
        me.shade_smooth();ob=bpy.data.objects.new('c',me);S.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler=(random.uniform(-.15,.15),random.uniform(-.15,.15),rot)
        kx=(img,round(mul,2));M=bpy.data.materials.get(str(kx))
        if not M:
            M=bpy.data.materials.new(str(kx));M.use_nodes=True;N=M.node_tree;b=N.nodes['Principled BSDF'];t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(L+img,check_existing=True);h=N.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=mul;h.inputs['Hue'].default_value=.5
            N.links.new(t.outputs[0],h.inputs['Color']);N.links.new(h.outputs[0],b.inputs['Base Color']);N.links.new(t.outputs[1],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.6
        me.materials.append(M);return ob
    if grass:
        # 윗변 풀: 둥근 띠 + 드리운 방울 모양 → 겉에 작은 잎조각을 촘촘히
        from skimage.measure import marching_cubes
        x0,x1=-W/2-.045,W/2+.045;D=[];x=x0+.12
        while x<x1-.06:D.append((x,random.uniform(.08,.19),random.uniform(.10,.17)));x+=random.uniform(.17,.32)
        h=.02;gx=np.arange(x0-.12,x1+.12,h);gy=np.arange(H/2-.42,H/2+.2,h);gz=np.arange(-.22,.3,h);X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij')
        top=H/2+.012;d=np.sqrt(np.maximum(np.maximum(x0+.12-X,X-x1+.12),0)**2+((Y-top)/1.0)**2+((Z)/1.25)**2)-.135
        for a,l,r in D:
            t=np.clip((top-Y)/l,0,1);q=np.sqrt((X-a)**2+(Y-(top-l*t))**2+(Z-.075)**2)-r*(.72-.22*t);k=.07;hh=np.clip(.5+.5*(d-q)/k,0,1);d=d*(1-hh)+q*hh-k*hh*(1-hh)
        v,f,_,_=marching_cubes(d,0,spacing=(h,h,h));v+=np.array([gx[0],gy[0],gz[0]]);f=f[:,::-1]
        me=bpy.data.meshes.new('g');me.from_pydata(v.tolist(),[],f.tolist());me.shade_smooth();g=bpy.data.objects.new('g',me);S.collection.objects.link(g);me.materials.append(mat('gb',(.10,.30,.02),.8))
        a,b_,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];nr=np.cross(b_-a,c-a);ar=np.linalg.norm(nr,axis=1);nr/=ar[:,None]+1e-9
        if (nr*((a+b_+c)/3-np.array([0,top-.05,.0]))).sum()<0:nr=-nr
        rg=np.random.default_rng(seed);K=int(ar.sum()/2*5200);pk=rg.choice(len(f),K,p=ar/ar.sum());r1,r2=rg.random(K),rg.random(K);s=r1+r2>1;r1[s]=1-r1[s];r2[s]=1-r2[s];p=a[pk]+(b_-a)[pk]*r1[:,None]+(c-a)[pk]*r2[:,None];nn=nr[pk]
        dn=np.array([0,-1,0.]);dr=dn-nn*(nn@dn)[:,None]+rg.normal(0,.55,(K,3));dr/=np.linalg.norm(dr,axis=1)[:,None];sd_=np.cross(dr,nn);ln=rg.uniform(.034,.056,K)[:,None];wd=ln*.42;base=p+nn*.004;V=np.stack([base-dr*ln*.5,base+sd_*wd+nn*.008,base+dr*ln*.5+nn*.018,base-sd_*wd+nn*.008],1).reshape(-1,3)
        me=bpy.data.meshes.new('gl');me.from_pydata(V.tolist(),[],[(4*i,4*i+1,4*i+2,4*i+3)for i in range(K)]);ca=me.color_attributes.new('c','FLOAT_COLOR','POINT');yy=np.clip((p[:,1]-(top-.2))/.32,0,1);q=rg.uniform(.82,1.15,K);c0=np.array([.13,.36,.025]);c1=np.array([.42,.72,.075]);C=(c0+(c1-c0)*yy[:,None])*q[:,None];C=np.repeat(np.c_[C,np.ones(K)],4,0);ca.data.foreach_set('color',C.astype('f').ravel())
        g=bpy.data.objects.new('gl',me);S.collection.objects.link(g);M=bpy.data.materials.new('gm');M.use_nodes=True;N=M.node_tree;b=N.nodes['Principled BSDF'];t=N.nodes.new('ShaderNodeVertexColor');t.layer_name='c';N.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7;me.materials.append(M)
    if sprout is not None:
        for f in(0,1):card('leaf.webp',sprout,H/2+.12,.16,.36,(math.pi+.42 if f else -.42)*-1 if f else .42,.6,.1,0,1.1,.04,.5)
    if vine:
        # 모서리를 타는 덩굴: 안쪽에서 끝으로 갈수록 작아지는 하트 잎
        sx,sy,la,lb=vine;pts=[]
        cxx=sx*(W/2-.02);cyy=sy*(H/2-.02);k=int((la+lb)/.070)
        for i in range(k):
            t=i/(k-1)*(la+lb)-lb
            if t<0:pts.append((cxx-sx*(-t),cyy+sy*.01*math.sin(i),t/lb,(1 if sx<0 else -1,0)))
            else:pts.append((cxx+sx*.01*math.sin(i),cyy-sy*t,t/la,(0,-sy)))
        for i,(x,y,t,(tx,ty)) in enumerate(pts):
            sz=.245*(1-.42*abs(t)**1.5)*random.uniform(.92,1.08);an=math.atan2(ty,tx)+(1 if i%2 else -1)*random.uniform(.6,1.0);hx,hy=heart(card,S,x+random.uniform(-.015,.015),y,T/2+.03+.012*(i%3),sz,an,mat,random.uniform(.85,1.12),i)
    for x,y,s in flowers:card('flower.webp',x,y,T/2+.13,s,random.uniform(0,6),1,.1)
    # ---- 빛·카메라: 로고와 같게 왼쪽 위의 따뜻한 해, 하늘빛 되비침
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.90,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.85
    l=bpy.data.lights.new('s','SUN');l.energy=3.3;l.angle=.25;l.color=(1,.95,.86);lo=bpy.data.objects.new('s',l);S.collection.objects.link(lo);lo.rotation_euler=(math.radians(-38),math.radians(-24),0)
    pt=.34 if (sprout is not None) else .2 if grass else .1;pb=.16 if vine else .08;ps=.14
    fw,fh=W+2*ps,H+pt+pb;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(fw,fh);co=bpy.data.objects.new('c',c);S.collection.objects.link(co);co.location=(0,(pt-pb)/2,6);S.camera=co
    S.render.engine='CYCLES';S.cycles.samples=smp;S.cycles.use_denoising=True;S.cycles.device='CPU';S.render.film_transparent=True;S.render.resolution_x=int(fw*px);S.render.resolution_y=int(fh*px);S.view_settings.view_transform='Standard';S.render.image_settings.color_mode='RGBA';S.cycles.max_bounces=4
    S.render.filepath=f'/tmp/w/{name}.png';bpy.ops.render.render(write_still=True);print('OK',name,int(fw*px),int(fh*px),'판 자리',ps/fw,pt/fh,W/fw,H/fh,flush=True)
_H=[None]
def heart(card,S,x,y,z,s,an,mat,mul,i):
    k=7;V=[];F=[]
    prof=[(0,0),(.10,.30),(.26,.44),(.46,.42),(.66,.30),(.84,.14),(1,0)]
    for a,b in prof:V+=[(a,-b*.95,-.10*b),(a,0,.05*math.sin(a*3)),(a,b*.95,-.10*b)]
    for q in range(len(prof)-1):
        for r in(0,1):A=q*3+r;F.append((A,A+3,A+4,A+1))
    me=bpy.data.meshes.new('h');me.from_pydata(V,[],F);ob=bpy.data.objects.new('h',me);S.collection.objects.link(ob)
    m=ob.modifiers.new('s','SUBSURF');m.levels=2;m.render_levels=2;me.shade_smooth();ob.location=(x,y,z);ob.scale=(s,s,s);ob.rotation_euler=(0,-.28,an)
    q=i%4;c=[(.15,.34,.035),(.21,.42,.05),(.12,.28,.03),(.27,.47,.07)][q];nm=f'hv{q}';me.materials.append(bpy.data.materials.get(nm) or mat(nm,c,.55));return x,y
A=sys.argv[1:]
J={'main':lambda:go('main',4.5,1.12,3,grass=1,sprout=-1.05,vine=(-1,-1,.62,.85),flowers=((2.02,.60,.27),(-2.2,-.5,.24))),
'b1':lambda:go('b1',3.7,.80,11),'b2':lambda:go('b2',3.7,.80,27,vine=(1,-1,.42,.55),flowers=((1.80,-.35,.21),)),'b3':lambda:go('b3',3.7,.80,42),
's1':lambda:go('s1',1.0,.98,7,nails=0),'s2':lambda:go('s2',1.0,.98,19,nails=0),
'n1':lambda:go('n1',2.7,.66,55),
'board':lambda:go('board',5.4,4.3,61,nails=0,grass=1,vine=(1,-1,.8,1.0),flowers=((2.62,-2.02,.27),),px=230)}
for a in A:J[a]()
