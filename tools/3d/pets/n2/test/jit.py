"""떨림 검사: python3 jit.py 옷번호 동작 — 품종마다 5초(60프레임/초) 동안 목 고리가 한 프레임에 가슴뼈 기준으로 얼마나 튀는지(mm 대신 몸 길이 단위 x1000)"""
import asyncio,sys;from serve import *
J='''([k,a])=>{const R=[];for(const n of Object.keys(D)){const p=K.make(D,n,0);p.S=1;p.g.scale.setScalar(1);p.seed=1;PW.wear(p,{st:[k,0]});p.act(a);for(let i=0;i<150;i++)p.tick(1/60,{x:0,y:0,z:0,hd:0,gy:()=>0});let o=null,mx=0,sum=0,d1=null,jk=0;const C=[...Array(9)].map(()=>new THREE.Vector3()),q=new THREE.Quaternion();for(let i=0;i<600;i++){p.tick(1/60,{x:0,y:0,z:0,hd:0,gy:()=>0});PW.posed(p,p.bd,C);const b=p.B[1];q.copy(b.quaternion).invert();const P=C.map((c,j)=>{const v=c.clone();if(!j)v.sub(b.position);return v.applyQuaternion(q);});if(o){const d=P.map((v,j)=>v.clone().sub(o[j])),s=Math.max(...d.map(v=>v.length()));mx=Math.max(mx,s);sum+=s;if(d1)jk=Math.max(jk,...d.map((v,j)=>v.distanceTo(d1[j])));d1=d;}o=P;}R.push([n,p.bd.kx.map(x=>x.map(y=>y.toFixed(3)).join('/')).join(' '),(mx*1000).toFixed(1),(sum/600*1000).toFixed(2),(jk*1000).toFixed(1)].join(' '));}return R.join('\\n');}'''
async def m():
    async with async_playwright() as p:
        b,pg=await open_page(p,'http://l/pets/n2/test/w.html',400,300);await pg.wait_for_function('window.ok',timeout=180000)
        for a in sys.argv[2].split(','):print(a,'최대 한 프레임 | 평균 | 꺾임');print(await pg.evaluate(J,[int(sys.argv[1]),a]))
        await b.close()
asyncio.run(m())
