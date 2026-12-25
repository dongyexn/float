# python3 tools/3d/pages.py  -> index.html (GitHub Pages: 3D 섬 도시). mkplay.py 결과(play.html)를 문서 머리말·매니페스트·서비스워커와 함께 감싼다.
import os,subprocess,sys
D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(D))
subprocess.run([sys.executable,os.path.join(D,'mkplay.py'),'11'],check=True,stdout=subprocess.DEVNULL)
body=open(os.path.join(D,'play.html')).read()
t=body.index('</style>')+len('</style>')
head='<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">\n<meta name="theme-color" content="#3fa2f5">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png?g1">\n<link rel="icon" type="image/png" sizes="96x96" href="icons/favicon-96.png?g1">\n<link rel="apple-touch-icon" href="icons/apple-touch-icon.png?g1">\n'
out=head+body[:t]+'\n</head>\n<body>\n<script>window.__PUB=1</script>\n'+body[t:]+"<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));</script>\n</body>\n</html>\n"
import shutil;os.makedirs(os.path.join(R,'bgm'),exist_ok=True)
for f in os.listdir(os.path.join(D,'bgm')):
    if f.endswith('.mp3'):shutil.copy(os.path.join(D,'bgm',f),os.path.join(R,'bgm',f))   # 배경음 파일은 index.html 옆 bgm/에
os.makedirs(os.path.join(R,'amb'),exist_ok=True)
for f in os.listdir(os.path.join(D,'amb')):
    if f.endswith('.mp3'):shutil.copy(os.path.join(D,'amb',f),os.path.join(R,'amb',f))   # 환경음(2026-12-19, sfx/mkamb.py)도 index.html 옆 amb/에
open(os.path.join(R,'index.html'),'w').write(out);os.remove(os.path.join(D,'play.html'));print('index.html',len(out))
