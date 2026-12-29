import sys;AV=sys.argv[1:];sys.argv=sys.argv[:1];sys.path.insert(0,'/tmp/w')
from L import *;import L as _L
from mathutils import Vector
N=np.load('/tmp/w/n8/m.npz')
def area(x,y,z,w,h,e,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);p=Vector((x,-z,y));o.location=p;o.rotation_euler=p.to_track_quat('Z','Y').to_euler()
def grad(t,st):
    t=np.clip(t,0,1);xs=[a for a,_ in st];C=np.array([lin(c) for _,c in st]);return np.stack([np.interp(t,xs,C[:,k]) for k in range(3)],1)
def go(k,px=1500,spp=64):
    bpy.ops.wm.read_factory_settings(use_empty=True);_L._m.clear();V=[N[f'{k}{i}v'] for i in range(5)];A=np.concatenate(V);lo,hi=A.min(0),A.max(0);c=(lo+hi)/2
    m=bpy.data.materials.new('m');m.use_nodes=True;T=m.node_tree;b=T.nodes['Principled BSDF'];a=T.nodes.new('ShaderNodeVertexColor');a.layer_name='c';T.links.new(a.outputs[0],b.inputs['Base Color'])
    if k=='p':
        b.inputs['Roughness'].default_value=.33;b.inputs['Specular IOR Level'].default_value=.55;b.inputs['Subsurface Weight'].default_value=.35;b.inputs['Subsurface Radius'].default_value=(1,.45,.3);b.inputs['Subsurface Scale'].default_value=.16;b.inputs['Sheen Weight'].default_value=.25;b.inputs['Sheen Roughness'].default_value=.4;b.inputs['Coat Weight'].default_value=.22;b.inputs['Coat Roughness'].default_value=.16
    else:
        b.inputs['Roughness'].default_value=.05;b.inputs['Transmission Weight'].default_value=.72;b.inputs['IOR'].default_value=1.30;b.inputs['Subsurface Weight'].default_value=1.;b.inputs['Subsurface Radius'].default_value=(1,.6,.5);b.inputs['Subsurface Scale'].default_value=.35;b.inputs['Coat Weight'].default_value=.6;b.inputs['Coat Roughness'].default_value=.02
    for i in range(5):
        v,f=V[i]-c,N[f'{k}{i}f'];t=(v[:,1]-(lo-c)[1])/(hi-lo)[1]
        if k=='p':col=grad(t*.86+.07+.04*np.sin(v[:,0]*1.3),[(0,'#ffd9a0'),(.30,'#ffab86'),(.62,'#ff7fa3'),(1,'#f7679a')])
        else:u=(v[:,0]-(lo-c)[0])/(hi-lo)[0];col=grad(u,[(0,'#ff7d9c'),(.35,'#ff9d5c'),(.65,'#ffcc4d'),(1,'#9fdf6a')])
        add(v,f,col,m)
    W=hi-lo;span=W[0]+.25;hh=W[1]+.25
    if k=='p':area(-3.5,4.5,4.5,3.2,1.6,260);area(4.2,1.0,4.5,.9,3.2,90,(1,.93,.98));area(0,-4,3.5,6,1.2,70,(1,.82,.7));area(0,5,-1.5,6,1.5,160)
    else:area(-3.2,4.2,4.2,2.2,1.0,230);area(3.8,2.4,4.2,.5,2.4,60);area(0,2,-4.5,7,4,420,(1,.95,.88));area(0,-4,2,6,1,60,(1,.9,.8))
    s=bpy.context.scene;s.render.film_transparent=True
    if k=='j':s.cycles.film_transparent_glass=True
    render('../n8/'+k,px,int(px*hh/span),0,0,span,el=-4,sun=1.0 if k=='p' else .8,fill=.62 if k=='p' else .9,sd=(-.4,.8,.8),spp=spp);print('OK',k,flush=True)
for k in AV:go(k)
