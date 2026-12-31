"""앞머리 속 채우기 보기 페이지: python3 view.py <고치기 전 n1game.json> <나갈 폴더> — 캐릭터 수정 창만 뗀 페이지(dress_view.py)에 고치기 전 머리 둘을 더 넣고, 지금/고침을 단추로 바꿔 본다"""
import subprocess,sys,os,json
D=os.path.dirname(os.path.abspath(__file__));B,O=sys.argv[1:3];subprocess.run([sys.executable,D+'/../../dress_view.py',O],check=True);s=open(O+'/index.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
c=json.load(open(O+'/chr.json',encoding='utf-8'));old={h['id']:h for h in json.load(open(B))['hairs']}
for k in('sideb','wave','guile'):c['n1']['hairs'].append(dict(old[k],id=k+'0',name=old[k]['name']+' (지금)'))
json.dump(c,open(O+'/chr.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
R('\\"hr\\": 4','\\"hr\\": 12');R('\\"hc\\": \\"#5f4433\\"','\\"hc\\": \\"#7a5240\\"')
s=s.replace('FLOAT 캐릭터 수정</title>','FLOAT 앞머리 속 채우기 시안</title>').replace('isle3d-hero','isle3d-hero-cove').replace('isle3d-meta','isle3d-meta-cove')
R('<div id="dvn">','''<style>#rf{position:fixed;left:16px;top:14px;z-index:30;font:500 14px/1.4 MISO,system-ui,sans-serif;display:grid;gap:8px}#rf div{display:flex;gap:4px;background:#fff;border-radius:99px;padding:4px}#rf button{border:0;border-radius:99px;padding:8px 16px;background:none;color:#4c5a63;cursor:pointer;font:inherit}#rf button[aria-pressed=true]{background:#3f7fb0;color:#fff}#rf button:focus-visible{outline:2px solid #1f4f78}</style>
<div id="rf"><div role="group" aria-label="머리"><button data-h="0">사이드뱅</button><button data-h="1">긴웨이브</button><button data-h="2">가일컷</button></div><div role="group" aria-label="비교"><button data-v="0">지금</button><button data-v="1">고침</button></div><div role="group" aria-label="보는 쪽"><button data-s="0">왼쪽</button><button data-s="1">오른쪽</button></div></div>
<script>{const N=[[6,12],[7,11],[8,10]];let h=0,v=1,s=0;const B=[...document.querySelectorAll("#rf button")],go=()=>{B.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.h!=null?+b.dataset.h===h:b.dataset.s!=null?+b.dataset.s===s:+b.dataset.v===v)));const D=window.__DV,p=D&&D.me&&D.me();if(!p||!p.b15)return;p.bald=false;p.hr=N[h][v];D.head(p);D.need();},eye=()=>{const c=window.__DV&&__DV.cz();if(c){c.r=[[-.95,.6],[-.75,.75],[-.85,.8]][h][s];c.zk=.42;__DV.face();__DV.need();}};B.forEach(b=>b.onclick=()=>{if(b.dataset.h!=null){h=+b.dataset.h;eye();}else if(b.dataset.s!=null){s=+b.dataset.s;eye();}else v=+b.dataset.v;go();});go();const t=setInterval(()=>{const D=window.__DV;if(window.__ready===1&&D.me()&&D.me().b15&&D.cz()){clearInterval(t);go();eye();}},300);}</script><div id="dvn">''')
s=s.replace('CZ.zk=Math.max(.5,','CZ.zk=Math.max(.3,').replace('CZ.zk=Math.max(.62,','CZ.zk=Math.max(.3,')      # 앞머리 속이 보일 만큼 더 다가간다
R('const skip=()=>{if(window.__OUT||window.__CV)return true;','const skip=()=>{return true;')
# 다가갈 때 눈높이가 이마로 오르게
R('ty=T3.y+(p.hl?.24:p.snk?.2:.3)','ty=T3.y+(CZ&&CZ.zk<.8?(.8-CZ.zk)*.05:0)+(p.hl?.24:p.snk?.2:.3)')
# 카메라가 너무 붙으면 게임이 내 캐릭터를 숨기니, 거리는 두고 화각을 좁혀 확대한다
R('want=T3.zm?.02:Math.min((zc?1.15*(CZ.zk||1)','want=T3.zm?.02:Math.min((zc?1.15*Math.max(.5,CZ.zk||1)')
R('ff=T3.zm?(T3.zf||13):(M?M.f:58)+(34-(M?M.f:58))*cz_','ff=T3.zm?(T3.zf||13):(M?M.f:58)+(34*Math.min(1,(CZ&&CZ.zk||1)/.5*(CZ&&CZ.zk<=.5?1:9))-(M?M.f:58))*cz_')
s=s.replace('_v.x<1.12&&_v.y>-1.2&&','_v.x<1.12&&_v.y>-9&&')      # 얼굴만 크게 보면 발이 화면 밖이라 숨던 것
R('dr:czDress})','dr:czDress}),face:()=>czFace(CTL),get env_(){return ENV}')
R('not(#dvn)','not(#dvn):not(#rf)')
open(O+'/index.html','w',encoding='utf-8').write(s)
