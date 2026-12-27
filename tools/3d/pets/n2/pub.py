"""보기 페이지 묶기: view.html + petkit.js + pets2.json + 옛 모델 → 폴더. python3 pub.py <폴더>"""
import sys,os,shutil
D=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1];os.makedirs(O,exist_ok=True)
for a,b in(('view.html','index.html'),('petkit.js','petkit.js'),('pets2.json','pets2.json'),('../dog.glb','old_dog.glb'),('../cat.glb','old_cat.glb')):shutil.copy(D+'/'+a,O+'/'+b)
