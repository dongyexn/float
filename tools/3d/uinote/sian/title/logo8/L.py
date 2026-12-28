import bpy,numpy as np,json,math,sys,cv2
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
G='/tmp/w/g/uinote/load/'
def lin(h):
    c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):t=np.asarray(t)[...,None];return a*(1-t)+b*t
def arc(cx,cy,rx,ry,a0,a1,n=28):return [(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in np.linspace(a0,a1,n)]
P=math.pi
LET={'F':([[(0,0),(0,1),(.52,1)],[(.12,.5),(.42,.5)]],.52),'L':([[(0,1),(0,0),(.52,0)]],.52),'O':([arc(.43,.5,.43,.5,0,2*P,60)],.86),
 'A':([[(0,0)]+[(.045,.2)]+arc(.45,.72,.27,.28,P*.95,P*.05)+[(.855,.2),(.9,0)],[(.20,.3),(.70,.3)]],.9),'T':([[(0,1),(.82,1)],[(.41,.88),(.41,0)]],.82)}
def seg(X,Y,pl):
    d=np.full(X.shape,9.)
    for (a,b),(c,e) in zip(pl[:-1],pl[1:]):
        dx,dy=c-a,e-b;t=np.clip(((X-a)*dx+(Y-b)*dy)/(dx*dx+dy*dy+1e-12),0,1);d=np.minimum(d,np.hypot(X-a-dx*t,Y-b-dy*t))
    return d
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def sd2(ch,X,Y,R,k=.06):
    d=None
    for pl in LET[ch][0]:
        q=seg(X,Y,pl)-R;d=q if d is None else smin(d,q,k)
    return d
def grid(w,h0,h1,D,s,m=.4):
    x=np.arange(-m,w+m,s);y=np.arange(h0,h1,s);z=np.arange(-D,D+s,s);return x,y,z
def pillow(d2,z,hz,r):  # d2[x,y] → 3D, 둥근 모서리
    a=d2[:,:,None]+r;b=np.abs(z)[None,None]-hz+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def mc(F,x,y,z):
    s=x[1]-x[0];v,f,_,_=marching_cubes(F.astype(np.float32),0,spacing=(s,s,z[1]-z[0]))
    return v+np.array([x[0],y[0],z[0]]),f[:,::-1]
def wav(x,s=0):return .5*np.sin(x*7+s)+.3*np.sin(x*13.7+s*2.1)+.2*np.sin(x*23+s*.7)
_m={}
def mat(name='v',rough=.8,emit=0,spec=.3,sss=0):
    if name in _m:return _m[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='c'
    n.links.new(a.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    if emit:n.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.1,.1,.12);b.inputs['Subsurface Scale'].default_value=.5
    _m[name]=m;return m
def rot(v,rx=0,ry=0,rz=0):
    for a,(i,j) in ((rx,(1,2)),(ry,(2,0)),(rz,(0,1))):
        if a:
            c,s=math.cos(a),math.sin(a);v=v.copy();p,q=v[:,i].copy(),v[:,j].copy();v[:,i]=c*p-s*q;v[:,j]=s*p+c*q
    return v
def add(v,f,c,m,smooth=True):
    """v: x 오른쪽, y 위, z 앞 → 블렌더(x,-z,y)"""
    v=np.asarray(v,float);f=np.asarray(f);me=bpy.data.meshes.new('m');me.vertices.add(len(v));me.vertices.foreach_set('co',np.stack([v[:,0],-v[:,2],v[:,1]],1).ravel())
    k=f.shape[1];me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32));
    me.update(calc_edges=True)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    c=np.broadcast_to(np.asarray(c,float),(len(v),3));a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(v))].ravel().astype(np.float32))
    me.materials.append(m);o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);return o
def norms(v,f):
    n=np.zeros_like(v);t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],t)
    vol=(v[f[:,0]]*t).sum();n=n if vol>0 else -n
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def sample(v,f,n,rg):
    t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);a=np.linalg.norm(t,axis=1);i=rg.choice(len(f),n,p=a/a.sum());u,w=rg.random(n),rg.random(n);q=u+w>1;u[q],w[q]=1-u[q],1-w[q]
    N=norms(v,f);p=v[f[i,0]]*(1-u-w)[:,None]+v[f[i,1]]*u[:,None]+v[f[i,2]]*w[:,None];m=N[f[i,0]]*(1-u-w)[:,None]+N[f[i,1]]*u[:,None]+N[f[i,2]]*w[:,None];return p,m/np.linalg.norm(m,axis=1,keepdims=True)
def leaves(p,n,rg,size=.034,cd='#4c8a1f',cm='#74ab30',ct='#98c544'):
    """게임 풀 블록처럼 작은 잎 뭉치(다섯 잎)를 겉면에 덮는다"""
    N=len(p);k=11;a=np.linspace(0,2*P,k,endpoint=False);rr=np.where(np.arange(k)%2==0,1.,.72)
    dn=np.array([0,-1.,0]);t=dn-n*(n@dn)[:,None];t+=rg.normal(0,.9,(N,3));t-=n*(t*n).sum(1)[:,None];t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(n,t)
    s=size*(.65+.7*rg.random(N));tl=.05+.16*rg.random(N)
    V=[p+n*(.006+.016*rg.random(N))[:,None]]
    for q,r in zip(a,rr):
        x,y=math.cos(q)*r,math.sin(q)*r;V.append(V[0]+(t*x+b*y)*s[:,None]+n*(tl*x*s*.9)[:,None])
    V=np.stack(V,1).reshape(-1,3);b0=np.arange(N)[:,None]*(k+1);F=np.concatenate([np.stack([b0[:,0],b0[:,0]+1+i,b0[:,0]+1+(i+1)%k],1) for i in range(k)])
    up=ss(-.1,.85,n[:,1]+rg.normal(0,.12,N));r=rg.random(N);c=mix(mix(lin(cd),lin(cm),ss(-.6,.35,n[:,1]+(r-.5)*.5)),lin(ct),up*.9)*(.86+.28*r)[:,None]
    return V,F,np.repeat(c,k+1,0)
def card(name,x,y,z,w,rz=0,rx=0,ry=0,flip=False,g=1.):
    """불러오기 화면의 실제 그림(꽃·잎)을 그대로 붙인다"""
    a=cv2.imread(G+name+'.webp',-1);p='/tmp/w/'+name+'.png';cv2.imwrite(p,a);h=a.shape[0]/a.shape[1]*w
    v=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]]);v=rot(v,rx,ry,rz)+np.array([x,y,z]);m=_m.get('i'+name)
    if not m:
        m=bpy.data.materials.new('i'+name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(p);e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=g;T=t.nodes.new('ShaderNodeBsdfTransparent');M=t.nodes.new('ShaderNodeMixShader');o=t.nodes.new('ShaderNodeOutputMaterial')
        t.links.new(i.outputs[0],e.inputs[0]);t.links.new(i.outputs[1],M.inputs[0]);t.links.new(T.outputs[0],M.inputs[1]);t.links.new(e.outputs[0],M.inputs[2]);t.links.new(M.outputs[0],o.inputs[0]);_m['i'+name]=m
    o=add(v,np.array([[0,1,2,3]]),[1,1,1],m,False);u=o.data.uv_layers.new();uv=[(0,0),(1,0),(1,1),(0,1)]
    if flip:uv=[(1,0),(0,0),(0,1),(1,1)]
    for i,q in enumerate(uv):u.data[i].uv=q
    return o
_T=None
def tree(kind,x,y,z,s,ry=0,cs=(1,1,1),cy=0,wood=True,leaf=True,lo=None,hi=None):
    global _T
    _T=_T or json.load(open('/tmp/w/tree.json'))
    for k in ('wood','leaf'):
        if (k=='wood' and not wood)or(k=='leaf' and not leaf):continue
        d=_T[kind+'_'+k];v=np.array(d['p']).reshape(-1,3);f=np.array(d['i'] or range(len(v))).reshape(-1,3);c=np.array(d['c']).reshape(-1,3);v=rot(v,0,ry,0)
        if k=='leaf':
            pal=np.array(d['pal']);t=np.clip(c[:,0],0,1)*(len(pal)-1);i=np.minimum(t.astype(int),len(pal)-2);c=mix(pal[i],pal[i+1],t-i)*(.55+.45*c[:,1:2])*1.55;v=v*np.array(cs)+np.array([0,cy,0])
        if k=='wood':v=v*np.array(cs)
        add(v*s+np.array([x,y,z]),f,c,mat('tree',.85,0,.2))
def rbox(w,h,d,r,s=.02,wob=0,sd=0):
    x=np.arange(-w/2-.06,w/2+.06,s);y=np.arange(-h/2-.06,h/2+.06,s);z=np.arange(-d/2-.06,d/2+.06,s);X,Y=np.meshgrid(x,y,indexing='ij');a,b=np.abs(X)-w/2+r,np.abs(Y)-h/2+r+wob*wav(X*.6,sd)
    q=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r;return mc(pillow(q,z,d/2,min(r,d/2)*.9),x,y,z)
def layout(gap,R,word='FLOAT',kern={'LO':-.05,'AT':-.07,'OA':-.02}):
    x=R;o=[]
    for i,c in enumerate(word):
        o.append(x);x+=LET[c][1]+2*R+gap+kern.get(word[i:i+2],0)
    return o,x-gap-R
def render(name,W,H,cx,cy,span,el=14,az=0,spp=80,sun=3.2,fill=.95,sd=(-.45,.75,.62)):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=12;s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.resolution_x=W;s.render.resolution_y=H;s.render.threads_mode='AUTO';s.render.use_persistent_data=False
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;bg=n.nodes['Background'];g=n.nodes.new('ShaderNodeTexGradient');tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,P/2,0);cr=n.nodes.new('ShaderNodeValToRGB')
    sx=n.nodes.new('ShaderNodeSeparateXYZ');ma=n.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.5;ma.inputs[2].default_value=.5
    n.links.new(tc.outputs['Generated'],sx.inputs[0]);n.links.new(sx.outputs[2],ma.inputs[0]);n.links.new(ma.outputs[0],cr.inputs[0]);cr.color_ramp.elements[0].color=(*lin('#8fbdf5'),1);cr.color_ramp.elements[1].color=(*lin('#ffffff'),1);cr.color_ramp.elements[1].position=.62;n.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=fill
    from mathutils import Vector
    l=bpy.data.lights.new('s','SUN');l.energy=sun;l.angle=.18;l.color=(1,.95,.86);o=bpy.data.objects.new('s',l);bpy.context.collection.objects.link(o);d=Vector((sd[0],-sd[2],sd[1]));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=span;k=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(k);e=math.radians(el);a=math.radians(az);D=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));k.location=Vector((cx,0,cy))+D*12;k.rotation_euler=D.to_track_quat('Z','Y').to_euler();s.camera=k
    s.render.filepath='/tmp/w/out/'+name+'.png';bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
