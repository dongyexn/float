"""시안 보기 페이지: python3 view.py <나갈 폴더> — dress_view.py(캐릭터 수정 창만 뗀 페이지)를 레이어드컷을 쓴 채로 열고, 시안 4면을 겹쳐 볼 단추를 붙인다"""
import subprocess,sys,os,cv2,base64
D=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1];subprocess.run([sys.executable,D+'/../../../dress_view.py',O],check=True);s=open(O+'/index.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
R('\\"hr\\": 4','\\"hr\\": 11');R('\\"hc\\": \\"#5f4433\\"','\\"hc\\": \\"#7b6754\\"');R('\\"sex\\": \\"f\\"','\\"sex\\": \\"m\\"')
R('\\"top\\": \\"셔츠\\", \\"bot\\": \\"스트레이트진\\"','\\"top\\": \\"반팔티\\", \\"bot\\": \\"반바지\\"');R('\\"body\\": \\"#f2efe8\\"','\\"body\\": \\"#4f77ad\\"');R('\\"pant\\": \\"#7f93ad\\"','\\"pant\\": \\"#b9a582\\"')
s=s.replace('FLOAT 캐릭터 수정</title>','FLOAT 쉐도우 가르마펌 시안</title>').replace('isle3d-hero','isle3d-hero-layer').replace('isle3d-meta','isle3d-meta-layer')
b=base64.b64encode(cv2.imencode('.jpg',cv2.imread(D+'/ref.png'),[1,82])[1]).decode()
R('<div id="dvn">','<style>#rf{position:fixed;left:16px;top:14px;z-index:30;font:500 13px/1.5 MISO,system-ui,sans-serif}#rf button{border:0;border-radius:99px;padding:7px 14px;background:#fff;color:#4c5a63;cursor:pointer;font:inherit}#rf img{display:block;margin-top:8px;width:min(260px,38vw);border-radius:12px}#rf.off img{display:none}</style><div id="rf"><button aria-expanded="true">시안 접기</button><img alt="시안 앞·옆·뒤·위" src="data:image/jpeg;base64,'+b+'"></div><script>{const r=document.getElementById("rf"),b=r.firstChild;b.onclick=()=>{const o=r.classList.toggle("off");b.textContent=o?"시안 보기":"시안 접기";b.setAttribute("aria-expanded",!o);};}</script><div id="dvn">')
R('const skip=()=>{if(window.__OUT||window.__CV)return true;','const skip=()=>{return true;')      # 타이틀이 뜨면 게임이 멈춰 사람이 안 나온다
R('not(#dvn)','not(#dvn):not(#rf)')
open(O+'/index.html','w',encoding='utf-8').write(s)
