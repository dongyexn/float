"""보기 페이지를 올릴 묶음으로: python3 char/n2/view/pub.py <폴더> [job|gown|…](먼저 mkplay.py). 한 파일이 32MB를 넘으므로 주민 자료(chr)를 chr.json으로 떼어 index.html이 불러온다"""
import re,sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));D=sys.argv[1];os.makedirs(D,exist_ok=True);f=D+'/index.html';subprocess.run([sys.executable,H+'/jacket.py',f,sys.argv[2] if len(sys.argv)>2 else 'job'],check=True);s=open(f,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="chr">)(.*?)(</script>)',s,re.S);open(D+'/chr.json','w',encoding='utf-8').write(m[2]);s=s[:m.start(2)]+s[m.end(2):]
a='<script type="module">';assert s.count(a)==1,s.count(a);s=s.replace(a,a+"document.getElementById('chr').textContent=await (await fetch('chr.json')).text();\n");open(f,'w',encoding='utf-8').write(s);print({k:os.path.getsize(D+'/'+k)//1000 for k in('index.html','chr.json')},'KB')
