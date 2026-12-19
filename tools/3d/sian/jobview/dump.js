(()=>{const THREE=__dbg.T3(),b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));return btoa(s);};
const texU=new Map(),tex=t=>{if(texU.has(t.uuid))return texU.get(t.uuid);const im=t.image,c=document.createElement('canvas');c.width=Math.min(512,im.width||256);c.height=Math.min(512,im.height||256);c.getContext('2d').drawImage(im,0,0,c.width,c.height);const u={u:c.toDataURL('image/png'),fy:t.flipY,rep:[t.repeat.x,t.repeat.y],off:[t.offset.x,t.offset.y]};texU.set(t.uuid,u);return u;};
const out=[];for(const [i,label] of window.__DL){const p=__dbg.pp(i),o=p.b15,g=o.g;g.updateMatrixWorld(true);const inv=new THREE.Matrix4().copy(g.matrixWorld).invert(),v=new THREE.Vector3(),M=[];
 g.traverse(m=>{if(!m.isMesh||!m.geometry||!m.geometry.attributes.position)return;let vis=true;for(let q=m;q&&q!==g.parent;q=q.parent)if(!q.visible)vis=false;if(!vis)return;const mats=Array.isArray(m.material)?m.material:[m.material];if(mats[0].blending===THREE.CustomBlending||m.userData.olk)return;
  const G=m.geometry,P=G.attributes.position,n=P.count,pos=new Float32Array(n*3),X=new THREE.Matrix4().multiplyMatrices(inv,m.matrixWorld);if(m.isSkinnedMesh)m.skeleton.update();
  for(let k=0;k<n;k++){if(m.isSkinnedMesh){m.getVertexPosition(k,v);}else v.fromBufferAttribute(P,k);v.applyMatrix4(X);pos[k*3]=v.x;pos[k*3+1]=v.y;pos[k*3+2]=v.z;}
  const e={n:m.name,p:b64(pos)};if(G.index)e.i=b64(G.index.array instanceof Uint32Array?G.index.array:new Uint32Array(G.index.array));
  const mt=mats.map(a=>{const d={c:a.color?a.color.getHex():0xffffff,r:a.roughness??.8,m:a.metalness??0,e:a.emissive?a.emissive.getHex():0,ei:a.emissiveIntensity??1,vc:!!a.vertexColors,tr:!!a.transparent,op:a.opacity??1,ds:a.side===THREE.DoubleSide,at:a.alphaTest||0};if(a.map&&a.map.image)d.map=tex(a.map);return d;});e.mt=mt;if(G.groups&&G.groups.length&&mats.length>1)e.gr=G.groups.map(q=>[q.start,q.count,q.materialIndex]);
  if(mt.some(d=>d.vc)&&G.attributes.color)e.col=b64(new Float32Array(G.attributes.color.array));if(mt.some(d=>d.map)&&G.attributes.uv)e.uv=b64(new Float32Array(G.attributes.uv.array));
  const kind=m.userData.vest?'vest':(mats[0].customProgramCacheKey&&mats[0].customProgramCacheKey()==='hatStraw')?'straw':'';if(kind){e.k=kind;e.vr=b64(new Float32Array(P.array));}
  e.ro=m.renderOrder||0;M.push(e);});
 out.push({label,job:p.dly.job,nm:p.nm,M});}
const s=JSON.stringify(out);window.__DS=s.length;return 'data:application/json;base64,'+btoa(unescape(encodeURIComponent(s)));})()
