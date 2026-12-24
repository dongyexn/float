import json,subprocess
js="""(async()=>{const T=__dbg.T3();const o=__dbg.chShot({obj:true,hr:3,hc:'#523b30',top:'반팔티',bot:'반바지',body:'#ece6d8',pant:'#6f86a8',sc:'#ece6d8',px:64});o.g.updateMatrixWorld(true);const out=[];const v=new T.Vector3();
o.g.traverse(m=>{if(!m.isMesh||!m.visible)return;const g=m.geometry,P=g.attributes.position,n=P.count,p=new Array(n*3);if(m.skeleton)m.skeleton.update();for(let i=0;i<n;i++){m.getVertexPosition(i,v);v.applyMatrix4(m.matrixWorld);p[i*3]=+v.x.toFixed(5);p[i*3+1]=+v.y.toFixed(5);p[i*3+2]=+v.z.toFixed(5);}
const M=Array.isArray(m.material)?m.material[0]:m.material;let tex=null;try{const im=M.map&&M.map.image;if(im){const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');if(im.data){const d=x.createImageData(im.width,im.height);d.data.set(im.data);x.putImageData(d,0,0);}else x.drawImage(im,0,0);tex=c.toDataURL('image/png');}}catch(e){tex='E'+e}
const A=k=>g.attributes[k]?Array.from({length:n*g.attributes[k].itemSize},(_,i)=>{const a=g.attributes[k];return +[a.getX,a.getY,a.getZ,a.getW][i%a.itemSize].call(a,Math.floor(i/a.itemSize)).toFixed(4)}):null;
out.push({name:m.name,p,c:A('color'),cs:g.attributes.color?g.attributes.color.itemSize:0,uv:A('uv'),i:g.index?Array.from(g.index.array):null,dr:g.drawRange.count,tex,col:M.color?'#'+M.color.getHexString():null,tr:M.transparent,side:M.side,at:Object.keys(g.attributes),fy:M.map?M.map.flipY:null,scale:o.g.scale.x});});return JSON.stringify(out);})()"""
json.dump([["eval",js+".then(s=>{window.__ex=s;return s.length})"],["save","'data:application/json;base64,'+btoa(__ex)","/home/claude/new/pp/now.json"]],open('/tmp/ex.json','w'))
r=subprocess.run(['python3','tcli.py','@/tmp/ex.json'],capture_output=True,text=True);print((r.stdout+r.stderr)[-600:])
d=json.load(open('/home/claude/new/pp/now.json'))
for m in d:
    y=m['p'][1::3];print(m['name'],len(m['p'])//3,m['cs'],m['uv'] is not None,len(m['i'] or []),(m['tex'] or '')[:30],len(m['tex'] or ''),m['col'],m['tr'],m['side'],m['at'],round(min(y),3),round(max(y),3),m['scale'])
