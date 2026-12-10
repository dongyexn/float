import bpy,bmesh,json,sys,numpy as np
from mathutils import Vector
import os;SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','base15','hair02_lite.json')
d=json.load(open(SRC))
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def comps(v,f):
    key={};idx=np.zeros(len(v),int)
    for i,p in enumerate(np.round(v,5)):idx[i]=key.setdefault(tuple(p),len(key))
    par=list(range(len(key)))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    for t in f:
        a,b,c=idx[t]
        for x,y in ((a,b),(b,c)):
            ra,rb=fd(x),fd(y)
            if ra!=rb:par[ra]=rb
    lab=np.array([fd(idx[i]) for i in range(len(v))])
    return lab
def mkobj(name,v,f):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],[tuple(t) for t in f]);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);return ob
def act(ob):
    for o in bpy.context.selected_objects:o.select_set(False)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
def tipw(co,part):
    if part!='front':return 0.0
    x,y,z=co
    return max(0.0,min(1.0,(z-.26)/.12))*max(0.0,min(1.0,(1.16-y)/.1))
def build(opt):
    clear()
    v=np.array(d['hair']['v']).reshape(-1,3);f=np.array(d['hair']['f']).reshape(-1,3)
    lab=comps(v,f);front=set()
    for c in set(lab):
        q=v[lab==c]
        if q[:,2].mean()>0.03:front.add(c)
    fm=np.array([lab[t[0]] in front for t in f])
    cv=np.array(d['cap']['v']).reshape(-1,3);cf=np.array(d['cap']['f']).reshape(-1,3)
    out={}
    for part,mask in (('front',fm),('back',~fm)):
        F=f[mask];used=np.unique(F);remap={o:i for i,o in enumerate(used)};V=v[used];F2=np.vectorize(remap.get)(F)
        if part=='back':# 뒷머리는 헤어 베이스(두피)까지 품는다
            F2=np.vstack([F2,cf+len(V)]);V=np.vstack([V,cv])
        ob=mkobj(part,V,F2);act(ob)
        # 가는 가닥 끝이 복셀에 지워지지 않게 먼저 .02 부풀린다(게임 헤어도 .025 부풀림)
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.normal_update()
        for vt in bm.verts:vt.co+=vt.normal*.02*(1-.85*tipw(vt.co,part))
        bm.to_mesh(ob.data);bm.free()
        tgt=ob.copy();tgt.data=ob.data.copy();bpy.context.collection.objects.link(tgt);tgt.name=part+'_orig';act(ob)
        vs=.010 if opt=='A' else .012
        m=ob.modifiers.new('rm','REMESH');m.mode='VOXEL';m.voxel_size=vs;m.adaptivity=0
        bpy.ops.object.modifier_apply(modifier='rm')
        bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table();seen=set();kill=[];isl=[]
        for f0 in bm.faces:
            if f0.index in seen:continue
            st=[f0];grp=[]
            while st:
                x=st.pop()
                if x.index in seen:continue
                seen.add(x.index);grp.append(x)
                for e in x.edges:
                    for g in e.link_faces:
                        if g.index not in seen:st.append(g)
            vol=0
            for x in grp:
                p=[l.vert.co for l in x.loops]
                for i in range(1,len(p)-1):vol+=p[0].dot(p[i].cross(p[i+1]))/6
            isl.append((vol,len(grp)))
            if vol<=1e-5 or len(grp)<100:kill+=grp
        kv=list({v_ for f_ in kill for v_ in f_.verts});bmesh.ops.delete(bm,geom=kv,context='VERTS');bm.to_mesh(ob.data);bm.free()
        print(part,'islands',[(round(a,4),b) for a,b in isl],flush=True)
        # 앞머리 끝 보호: 앞쪽 아래(z>.3, y<1.12) 가중치 낮게
        vg=ob.vertex_groups.new(name='sm')
        for vt in ob.data.vertices:
            x,y,z=vt.co
            w=1.0
            if part=='front':
                prot=max(0.0,min(1.0,(z-.28)/.12))*max(0.0,min(1.0,(1.14-y)/.1))
                w=1.0-.85*prot
            vg.add([vt.index],w,'REPLACE')
        raw=ob.copy();raw.data=ob.data.copy();bpy.context.collection.objects.link(raw);raw.name=part+'_raw'
        act(ob)
        if opt=='B':
            # 닫힘 연산: .03 부풀려 리메시(홈을 메움) → .03 오므림. 앞머리 끝은 가중치만큼 덜
            W=[0.0]*len(ob.data.vertices)
            for vt in ob.data.vertices:
                for gg in vt.groups:W[vt.index]=gg.weight
            def push(o,dd):
                bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
                for vt in bm.verts:vt.co+=vt.normal*dd*(1-tipw(vt.co,part))
                bm.to_mesh(o.data);bm.free()
            push(ob,.03)
            m=ob.modifiers.new('rm3','REMESH');m.mode='VOXEL';m.voxel_size=.014;m.adaptivity=0;bpy.ops.object.modifier_apply(modifier='rm3')
            push(ob,-.03)
            lp=ob.modifiers.new('lp','LAPLACIANSMOOTH');lp.iterations=6;lp.lambda_factor=.6;lp.use_volume_preserve=True;bpy.ops.object.modifier_apply(modifier='lp')
        else:
            cs=ob.modifiers.new('cs','CORRECTIVE_SMOOTH');cs.iterations=4;cs.smooth_type='SIMPLE';cs.vertex_group='sm';cs.use_only_smooth=True
            bpy.ops.object.modifier_apply(modifier='cs')
        hi=ob;ob=raw;act(ob)
        ob=hi.copy();ob.data=hi.data.copy();bpy.context.collection.objects.link(ob);act(ob)
        m=ob.modifiers.new('rm2','REMESH');m.mode='VOXEL';m.voxel_size=.02;m.adaptivity=0;bpy.ops.object.modifier_apply(modifier='rm2')
        # 사각 메시를 고해상도 면에 다시 붙인다
        sw=ob.modifiers.new('sw','SHRINKWRAP');sw.target=hi;sw.wrap_method='NEAREST_SURFACEPOINT'
        bpy.ops.object.modifier_apply(modifier='sw')
        sm=ob.modifiers.new('rx','LAPLACIANSMOOTH');sm.iterations=3;sm.lambda_factor=.4;bpy.ops.object.modifier_apply(modifier='rx')
        sw=ob.modifiers.new('sw2','SHRINKWRAP');sw.target=hi;sw.wrap_method='NEAREST_SURFACEPOINT';bpy.ops.object.modifier_apply(modifier='sw2')
        if part=='front':
            vg2=ob.vertex_groups.new(name='tip')
            for vt in ob.data.vertices:vg2.add([vt.index],tipw(vt.co,part),'REPLACE')
            sw=ob.modifiers.new('tip','SHRINKWRAP');sw.target=tgt;sw.wrap_method='NEAREST_SURFACEPOINT';sw.vertex_group='tip';bpy.ops.object.modifier_apply(modifier='tip')
        me=ob.data
        V=[list(map(lambda a:round(a,5),vt.co)) for vt in me.vertices]
        Q=[list(p.vertices) for p in me.polygons]
        nq=sum(1 for q in Q if len(q)==4);nt=sum(1 for q in Q if len(q)!=4)
        out[part]={'v':[c for p in V for c in p],'q':Q,'quads':nq,'other':nt}
        print(opt,part,'verts',len(V),'quads',nq,'non-quad',nt,flush=True)
    json.dump({'opt':opt,'src':'hair02 v7','parts':out},open(f'hair02_2p_{opt}.json','w'))
for o in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['A','B']:
    build(o)
