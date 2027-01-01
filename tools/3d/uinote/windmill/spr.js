window.__SP=(t,cx,cz,w,h,ppc,cl,o={})=>{/* (cx,cz) 바닥점을 화면 (w/2, h*o.ay)에 놓고 찍는다 */const [THREE,r]=__dbg.R3(),sc=__dbg.sc();__dbg.env({t,wx:'clear',sea:0,snap:1,auto:false});
 const hide=[],ltx=__dbg.ltx(),L=ltx.sun,CL=typeof __dbg.clouds==='function'?__dbg.clouds():__dbg.clouds;
 for(const c of sc.children){const m=c.material;if((m&&m.uniforms&&m.uniforms.cH)||c===__dbg.far()||c===CL||(c.isGroup&&c.children.some(q=>q.isInstancedMesh&&q.geometry.attributes.pao))){if(c.visible){hide.push(c);c.visible=false;}}}
 for(const g of window.__GRS||[])if(cl&&g.visible){hide.push(g);g.visible=false;}
 {const q=__dbg.ppl(),P=q&&(q.P||q)||[];for(const p of P)if(p.b15&&p.b15.g&&p.b15.g.visible){hide.push(p.b15.g);p.b15.g.visible=false;}if(q&&q.meshes)for(const m of q.meshes)if(m.visible){hide.push(m);m.visible=false;}}
 const N=50,el=28*Math.PI/180,D=90,ay=o.ay||.5,c=new THREE.OrthographicCamera(-w/2/ppc,w/2/ppc,h*ay/ppc,-h*(1-ay)/ppc,1,300),T=new THREE.Vector3(cx,.125,cz);
 c.position.set(T.x+Math.SQRT1_2*Math.cos(el)*D,T.y+Math.sin(el)*D,T.z+Math.SQRT1_2*Math.cos(el)*D);c.lookAt(T);c.updateMatrixWorld();
 {const d=new THREE.Vector3(.245,.75,.61).normalize();L.position.copy(L.target.position).addScaledVector(d,140);L.updateMatrixWorld();}
 const s=L.shadow,W=N*.8;s.camera.left=-W;s.camera.right=W;s.camera.top=W;s.camera.bottom=-W;s.camera.far=400;s.camera.updateProjectionMatrix();if(s.mapSize.x!==4096){s.mapSize.set(4096,4096);if(s.map){s.map.dispose();s.map=null;}}
 const fog=sc.fog,ff=fog&&[fog.near,fog.far];if(fog){fog.near=5000;fog.far=9000;}
 const z0=r.getSize(new THREE.Vector2()),pr=r.getPixelRatio();r.setPixelRatio(1);r.setSize(w,h,false);r.shadowMap.needsUpdate=true;r.setRenderTarget(null);r.setClearColor(0,0);r.clippingPlanes=cl?[new THREE.Plane(new THREE.Vector3(0,1,0),-(cl===true?.14:cl))]:[];r.clear();r.render(sc,c);r.clippingPlanes=[];
 const q=document.createElement('canvas');q.width=w;q.height=h;q.getContext('2d').drawImage(r.domElement,0,0);const u=q.toDataURL();r.setPixelRatio(pr);r.setSize(z0.x,z0.y,false);if(fog)[fog.near,fog.far]=ff;for(const g of hide)g.visible=true;return u;};
