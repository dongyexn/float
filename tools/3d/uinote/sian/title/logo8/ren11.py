src=open('/tmp/w/n8/ren8.py').read().replace('m.npz','m11.npz').split('for k in AV')[0];exec(src)
def fur(name,V,c):
    # 짧은 털: 정점 색을 뿌리로 이어받는다
    m=bpy.data.materials['m']
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        bpy.context.view_layer.objects.active=o;o.modifiers.new('h','PARTICLE_SYSTEM');p=o.particle_systems[0].settings;p.type='HAIR';p.count=int(len(o.data.vertices)*.32);p.hair_length=.036;p.hair_step=3;p.render_step=3;p.child_type='INTERPOLATED';p.rendered_child_count=7;p.child_length=1;p.clump_factor=.25;p.roughness_1=.012;p.roughness_2=.018;p.roughness_endpoint=.012;p.brownian_factor=.012;p.root_radius=.55;p.tip_radius=.12;p.radius_scale=.011;p.use_hair_bspline=False;p.material=1
def go9(name,st,mt,E=(.9,.8,1),px=1500,spp=64):
    bpy.ops.wm.read_factory_settings(use_empty=True);_L._m.clear();V=[N[f'p{i}v'] for i in range(5)];A=np.concatenate(V);lo,hi=A.min(0),A.max(0);c=(lo+hi)/2
    m=bpy.data.materials.new('m');m.use_nodes=True;T=m.node_tree;b=T.nodes['Principled BSDF'];a=T.nodes.new('ShaderNodeVertexColor');a.layer_name='c';T.links.new(a.outputs[0],b.inputs['Base Color'])
    for k,v in mt.items():b.inputs[k].default_value=v
    if True:
        g=T.nodes.new('ShaderNodeNewGeometry');x=T.nodes.new('ShaderNodeSeparateXYZ');r=T.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=(lo-c)[1];r.inputs[2].default_value=(hi-c)[1];R=T.nodes.new('ShaderNodeValToRGB');[R.color_ramp.elements.new(.5) for _ in range(len(st)-2)]
        for e,(p_,k_) in zip(R.color_ramp.elements,st):e.position=p_;e.color=(*lin(k_),1)
        T.links.new(g.outputs['Position'],x.inputs[0]);T.links.new(x.outputs[2],r.inputs[0]);T.links.new(r.outputs[0],R.inputs[0]);T.links.new(R.outputs[0],b.inputs['Base Color'])
    for i in range(5):
        v,f=V[i]-c,N[f'p{i}f'];t=(v[:,1]-(lo-c)[1])/(hi-lo)[1];add(v,f,grad(t+.05*np.sin(v[:,0]*1.5+.6),st),m)
    W=hi-lo;span=W[0]+.3;hh=W[1]+.3
    area(-3.5,4.5,4.5,3.4,1.3,230*E[2]);area(4.4,.8,4.,.7,3.0,80,(1,.95,.98));area(0,-4,3.5,7,1.6,190*E[2],(1,.90,.82));area(0,5,-1.5,6,1.5,160*E[2])
    bpy.context.scene.render.film_transparent=True
    fur(name,V,c) if True else None
    render('../n8/'+name,px,int(px*hh/span),0,0,span,el=-5,sun=E[0],fill=E[1],sd=(-.5,.8,.7),spp=spp);print('OK',name,flush=True)
G={'Roughness':.27,'Specular IOR Level':.5,'Subsurface Weight':.3,'Subsurface Radius':(1,.45,.3),'Subsurface Scale':.14,'Coat Weight':.4,'Coat Roughness':.07}
M_={'Roughness':.75,'Specular IOR Level':.2}
E_=(2.0,.95,1.05)
O={'1':([(0,'#f59a6c'),(.30,'#fbc58f'),(.62,'#fbe6c2'),(1,'#fdf3de')],M_,E_),'2':([(0,'#f0708a'),(.34,'#f99a9a'),(.68,'#fdcdb8'),(1,'#fdeedd')],M_,E_),'3':([(0,'#f2a03c'),(.34,'#f9c25a'),(.68,'#fde09a'),(1,'#fdf2cf')],M_,E_)}
for k in AV:go9('f'+k,*O[k])
