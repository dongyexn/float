"""쉐도우펌 시안 보기 페이지: python3 view.py <나갈 폴더> — 단추로 댄디컷·쉐도우 가르마펌과 견준다"""
import subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1];subprocess.run([sys.executable,D+'/../../../dress_view.py',O],check=True);s=open(O+'/index.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
R('\\"hr\\": 4','\\"hr\\": 15');R('\\"hc\\": \\"#5f4433\\"','\\"hc\\": \\"#3d3c42\\"');
R('\\"top\\": \\"셔츠\\", \\"bot\\": \\"스트레이트진\\"','\\"top\\": \\"반팔티\\", \\"bot\\": \\"반바지\\"');R('\\"body\\": \\"#f2efe8\\"','\\"body\\": \\"#4f77ad\\"');R('\\"pant\\": \\"#7f93ad\\"','\\"pant\\": \\"#b9a582\\"')
s=s.replace('FLOAT 캐릭터 수정</title>','FLOAT 쉐도우펌 시안</title>').replace('isle3d-hero','isle3d-hero-shadow').replace('isle3d-meta','isle3d-meta-shadow')
import cv2,base64;IMG=base64.b64encode(cv2.imencode('.jpg',cv2.imread(D+'/ref.png'),[1,84])[1]).decode()
R('<div id="dvn">','<style>#rfi{position:fixed;left:16px;bottom:44px;z-index:29;width:min(260px,26vw);border-radius:12px}@media(max-width:760px){#rfi{width:30vw}}#rf{position:fixed;left:16px;top:14px;z-index:30;font:500 14px/1.4 MISO,system-ui,sans-serif;display:flex;gap:4px;background:#fff;border-radius:99px;padding:4px}#rf button{border:0;border-radius:99px;padding:8px 16px;background:none;color:#4c5a63;cursor:pointer;font:inherit}#rf button[aria-pressed=true]{background:#3f7fb0;color:#fff}#rf button:focus-visible{outline:2px solid #1d4f78;outline-offset:2px}</style><div id="rf" role="group" aria-label="머리 비교"><button data-h="15">쉐도우펌</button><button data-h="3">댄디컷</button><button data-h="11">쉐도우 가르마펌</button></div><img id="rfi" alt="사용자가 준 쉐도우펌 시안 네 면" src="data:image/jpeg;base64,'+IMG+'"><script>{const B=[...document.querySelectorAll("#rf button")],go=h=>{B.forEach(b=>b.setAttribute("aria-pressed",String(+b.dataset.h===h)));const D=window.__DV,p=D&&D.me&&D.me();if(!p||!p.b15)return;p.bald=false;p.hr=h;D.head(p);D.need();};B.forEach(b=>b.onclick=()=>go(+b.dataset.h));B[0].setAttribute("aria-pressed","true");}</script><div id="dvn">')
R('const skip=()=>{if(window.__OUT||window.__CV)return true;','const skip=()=>{return true;')      # 타이틀이 뜨면 게임이 멈춰 사람이 안 나온다
R('not(#dvn)','not(#dvn):not(#rf):not(#rfi)')
open(O+'/index.html','w',encoding='utf-8').write(s)
