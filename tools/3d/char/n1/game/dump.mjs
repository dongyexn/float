import {load,G} from './load.mjs';import fs from 'fs';const C=load(),PK=C.PK,o={};console.time('t');
for(const k of['없음/없음','없음/없음|s','없음/없음|o'])o['B:'+k]=G(C.legSh(C.bodyGeoQ(k)));
for(const k of Object.keys(PK.outfits))for(const m of PK.outfits[k].m)if(!o['C:'+m])o['C:'+m]=G(C.legSh(C.meshGeoC(m,'sn')));
for(const s of['sn','ss','ch','db','bt','rb','sl','sd'])o['S:'+s]=G(C.shoeGeo(s));o['V']=G(C.legSh(C.vestGeo()));o.outfits=Object.fromEntries(Object.entries(PK.outfits).map(([k,v])=>[k,v.m]));
o['Bs:']={};for(const k of['반팔티/반바지|s','긴팔티/슬랙스|s','민소매/반바지'])o['B:'+k]=G(C.legSh(C.bodyGeoQ(k)));o.q=Array.from(C.QD.F);o.nb=C.QD.nb;fs.writeFileSync('/tmp/gd.json',JSON.stringify(o));console.timeEnd('t');for(const k in o)if(o[k].p)console.log(k,o[k].p.length/3,o[k].i&&o[k].i.length/3);console.log(Object.keys(o.outfits).length)
