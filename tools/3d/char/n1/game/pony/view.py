"""시안 보기 페이지: python3 view.py <나갈 폴더> — twin/view.py와 같은 식. 포니테일로 열고 단추로 반묶음과 바꾼다"""
import subprocess,sys,os,cv2,base64,numpy as np
D=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1];subprocess.run([sys.executable,D+'/../../../dress_view.py',O],check=True);s=open(O+'/index.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
R('\\"hr\\": 4','\\"hr\\": 13');R('\\"hc\\": \\"#5f4433\\"','\\"hc\\": \\"#6b4a3c\\"');
R('\\"top\\": \\"셔츠\\", \\"bot\\": \\"스트레이트진\\"','\\"top\\": \\"반팔티\\", \\"bot\\": \\"반바지\\"');R('\\"body\\": \\"#f2efe8\\"','\\"body\\": \\"#4f77ad\\"');R('\\"pant\\": \\"#7f93ad\\"','\\"pant\\": \\"#b9a582\\"')
s=s.replace('FLOAT 캐릭터 수정</title>','FLOAT 포니테일 · 반묶음 시안</title>').replace('isle3d-hero','isle3d-hero-pony').replace('isle3d-meta','isle3d-meta-pony')
b=base64.b64encode(cv2.imencode('.jpg',np.vstack([cv2.imread(D+'/ref_%s.png'%k)[150:600] for k in('pony','half')]),[1,82])[1]).decode()
R('<div id="dvn">','<style>#rf{position:fixed;left:16px;top:14px;z-index:30;font:500 13px/1.5 MISO,system-ui,sans-serif}#rf button{border:0;border-radius:99px;padding:7px 14px;background:#fff;color:#4c5a63;cursor:pointer;font:inherit}#rf img{display:block;margin-top:8px;width:min(260px,38vw);border-radius:12px}#rf.off img{display:none}</style><div id="rf"><button aria-expanded="true">시안 접기</button><img alt="포니테일과 반묶음 시안" src="data:image/jpeg;base64,'+b+'"></div><script>{const r=document.getElementById("rf"),b=r.firstChild;b.onclick=()=>{const o=r.classList.toggle("off");b.textContent=o?"시안 보기":"시안 접기";b.setAttribute("aria-expanded",!o);};}</script><div id="dvn">')
R('const skip=()=>{if(window.__OUT||window.__CV)return true;','const skip=()=>{return true;')      # 타이틀이 뜨면 게임이 멈춰 사람이 안 나온다
R('not(#dvn)','not(#dvn):not(#rf)')
open(O+'/index.html','w',encoding='utf-8').write(s)
