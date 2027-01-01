"""보기 페이지 묶기: python3 pub.py <폴더> [view|wear] — view 품종 시안, wear 옷·액세서리 시안"""
import sys,os,shutil
D=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1];w=len(sys.argv)>2 and sys.argv[2]=='wear';os.makedirs(O,exist_ok=True)
for a,b in((('wear.html','index.html'),('wear.js','wear.js')) if w else (('view.html','index.html'),('../dog.glb','old_dog.glb'),('../cat.glb','old_cat.glb')))+(('petkit.js','petkit.js'),('pets2.json','pets2.json')):shutil.copy(D+'/'+a,O+'/'+b)
