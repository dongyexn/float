# 타이틀에서 도는 날개 그림(MILL)을 kmod.js millB의 치수로 그려 title.html에 넣는다. 한 칸 = 100/1.36
import re,os
K=100/1.36;f=lambda v:('%.1f'%(v*K)).rstrip('0').rstrip('.') if '.' in '%.1f'%(v*K) else '%.1f'%(v*K);P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../title.html')
W1,W2,W3,WL='#C08A4E','#A8713A','#8F5F38','#DDB47E';y0,L,w=.30,1.36,.315;st=(L-.02-y0)/6
R=lambda x0,x1,a,b:f'M{f(x0)} {f(-b)}H{f(x1)}V{f(-a)}H{f(x0)}z'
arm=f'<path fill="#FBF3E4" d="{R(.008,w,y0,y0+4*st)}"/><path fill="#F8E0BE" d="{R(.008,w,y0+4*st,y0+5*st)}"/><path fill="#E9946F" d="{R(.008,w,y0+5*st,y0+6*st)}"/><path fill="{W1}" d="'+''.join(R(-.055,w+.012,y0+i*st-.011,y0+i*st+.011) for i in range(7))+R(w*.5-.008,w*.5+.008,y0,L-.02)+f'"/><path fill="{WL}" d="{R(w-.009,w+.015,y0-.02,L)}{R(-.068,-.046,y0-.02,L)}"/><path fill="{W2}" d="M{f(-.030)} 0L{f(-.018)} {f(-L)}H{f(.018)}L{f(.030)} 0z"/>'
bul=''.join(f'<circle cx="{f(w+.004)}" cy="{f(-(y0+.02+i*(L-y0-.06)/6))}" r="2"/>' for i in range(7))
S=lambda c,a,d,t='':f'<svg class="{c}" viewBox="-100 -100 200 200" aria-hidden="true"><defs><g id="{d}">{a}</g></defs>'+''.join(f'<g transform="rotate({k*90})">{a}</g>' for k in range(4))+t+'</svg>'
S=lambda c,a,t='':f'<svg class="{c}" viewBox="-100 -100 200 200" aria-hidden="true">'+''.join(f'<g transform="rotate({k*90})">{a}</g>' for k in range(4))+t+'</svg>'
M=S('bd',arm,f'<circle r="{f(.085)}" fill="{W3}"/><circle r="{f(.062)}" fill="#F0C24A"/>')+S('bl',f'<g fill="#FFEFC0">{bul}</g>')
s=open(P).read();s,n=re.subn(r"const MILL='.*?'",lambda m:"const MILL='"+M+"'",s,count=1,flags=re.S);assert n==1;open(P,'w').write(s);print(len(M))
