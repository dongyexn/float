import cairocffi as C,numpy as np,cv2,math
E=lambda X,Y:(535+X/9,305+Y/9)
M_=lambda X,Y:(465+X/7,425+Y/7)
CX=514.
def rgb(c,h,a=1):c.set_source_rgba(int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
def spline(c,segs,f,close=True):
    """segs: 모서리에서 끊은 점 묶음들. 묶음 안은 캣멀롬으로 매끈하게"""
    first=True
    for s in segs:
        p=[f(*q) for q in s]
        if first:c.move_to(*p[0]);first=False
        else:c.line_to(*p[0])
        for i in range(len(p)-1):
            a=p[max(i-1,0)];b=p[i];d=p[i+1];e=p[min(i+2,len(p)-1)]
            c.curve_to(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
    if close:c.close_path()
def ell(c,x,y,rx,ry,rot,f,s):
    c.save();c.translate(*f(x,y));c.rotate(math.radians(rot));c.scale(rx/s,ry/s);c.new_path();c.arc(0,0,1,0,2*math.pi);c.restore()
def taper(c,pts,w,f,s):
    """끝으로 갈수록 가늘어지는 획"""
    P=np.array(pts,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t/=t[-1];from scipy.interpolate import PchipInterpolator as PC
    q=np.linspace(0,1,60);X=PC(t,P[:,0])(q);Y=PC(t,P[:,1])(q);dx=np.gradient(X);dy=np.gradient(Y);l=np.hypot(dx,dy);h=w/2*np.sin(np.pi*np.clip(q,.0,1)**.8)**.75
    A=np.c_[X-dy/l*h,Y+dx/l*h];B=np.c_[X+dy/l*h,Y-dx/l*h][::-1];c.new_path();[c.line_to(*f(*p)) for p in np.r_[A,B]];c.close_path()
LASH=[[(117,683),(190,612),(290,545),(410,514),(520,510)],[(520,510),(580,482),(613,440)],[(613,440),(605,482),(580,518)],[(580,518),(640,532),(690,542)],[(690,542),(755,524),(803,492)],[(803,492),(788,532),(750,565)],[(750,565),(800,588),(858,584),(928,555)],[(928,555),(905,605),(865,642)],[(865,642),(915,658),(972,657)],[(972,657),(930,708),(865,738)],[(865,738),(845,790),(805,848)],[(805,848),(814,780),(804,728)],[(804,728),(720,664),(612,622)],[(612,622),(540,607),(430,603),(330,614),(262,640),(215,672)],[(215,672),(160,712),(120,768)],[(120,768),(133,705),(162,655)],[(162,655),(142,665),(117,683)]]
WHITE=[[(215,650),(165,722),(142,800),(150,890),(190,975),(245,1028),(290,1048)],[(290,1048),(430,1062),(560,1052)],[(560,1052),(640,1028),(712,985),(770,920),(802,840),(812,735)],[(812,735),(720,640),(612,600),(430,580),(215,650)]]
IRIS=[[(430,585),(290,600),(222,670),(195,760),(191,840),(206,925),(240,1000),(285,1046)],[(285,1046),(350,1062),(430,1067),(510,1062),(570,1044)],[(570,1044),(628,975),(660,885),(668,800),(655,710),(612,620),(520,590),(430,585)]]
INN=[[(430,585),(310,600),(240,690),(217,770),(214,840),(228,915),(258,985),(302,1032)],[(302,1032),(360,1048),(430,1052),(500,1048),(552,1030)],[(552,1030),(603,965),(634,880),(641,800),(628,715),(585,630),(500,595),(430,585)]]
AMB=[[(228,915),(245,872),(300,842),(360,828),(415,824),(480,828),(545,842),(600,875),(620,915),(612,950),(585,1000),(552,1030)],[(552,1030),(500,1048),(430,1052),(360,1048),(302,1032)],[(302,1032),(262,985),(228,915)]]
BROW=[[(140,185),(205,128),(290,99),(390,94),(520,108),(650,145),(780,204),(890,272)],[(890,272),(780,224),(650,184),(520,161),(390,152),(270,158),(140,185)]]
def eye(c,brow='#cd7888',iris=('#6d4a3c','#c1945d','#d6b684','#4a3530'),flip=0):
    f=E;s=9.;hx=lambda x:860-x if flip else x;hr=-1 if flip else 1
    def g(segs,col,a=1):c.new_path();spline(c,segs,f);rgb(c,col,a);c.fill()
    g(WHITE,'#fbf8f7')
    # 흰자 윗그늘(속눈썹 밑)
    c.save();c.new_path();spline(c,WHITE,f);c.clip()
    for i in range(24):
        c.save();c.translate(0,(40+i*2.4)/s);c.new_path();spline(c,LASH,f);rgb(c,'#8d7f92',.045);c.fill();c.restore()
    c.restore()
    g(IRIS,iris[3]);g(INN,iris[0])
    c.save();c.new_path();spline(c,INN,f);c.clip()
    L=C.LinearGradient(*f(0,600),*f(0,840));L.add_color_stop_rgba(0,.24,.17,.15,.55);L.add_color_stop_rgba(1,.24,.17,.15,0);c.set_source(L);c.paint()
    g(AMB,iris[1]);c.new_path();spline(c,AMB,f);c.clip();ell(c,415,1003,116,72,0,f,s);rgb(c,iris[2]);c.fill();c.restore()
    ell(c,415,808,81,119,0,f,s);rgb(c,'#4d3832');c.fill()
    ell(c,hx(327),708,72,62,-14*hr,f,s);rgb(c,'#ffffff');c.fill()
    ell(c,hx(561),783,32,26,0,f,s);rgb(c,'#fbfbe6');c.fill()
    ell(c,hx(569),949,50,25,30*hr,f,s);rgb(c,'#f1ece8');c.fill()
    taper(c,[(135,577),(205,505),(320,460),(430,452),(540,460),(640,482),(742,514)],15,f,s);rgb(c,'#b9775a');c.fill()
    taper(c,[(133,460),(165,408),(225,366),(340,345)],19,f,s);rgb(c,'#b9775a');c.fill()
    g(LASH,'#3b2320')
    c.new_path();spline(c,[[(262,1036),(350,1058),(430,1064),(520,1063),(600,1050)],[(600,1050),(655,1038),(668,1072)],[(668,1072),(630,1058),(585,1069)],[(585,1069),(480,1073),(370,1068),(262,1036)]],f);rgb(c,'#4a2c26');c.fill()
    g([[(655,1026),(690,1012),(710,992)],[(710,992),(720,1022),(738,1042)],[(738,1042),(700,1030),(655,1026)]],'#6b3f33')
    g(BROW,brow)
def mouth(c):
    f=M_;S=lambda p:[(330+(x-330),y) for x,y in p]
    top=[(107,230),(200,241),(330,250),(460,241),(553,230)];bot=[(553,230),(540,288),(478,338),(330,361),(182,338),(120,288),(107,230)]
    c.new_path();spline(c,[top,bot],f);rgb(c,'#fcfafa');c.fill_preserve();c.save();c.clip()
    L=C.LinearGradient(*f(0,235),*f(0,300));L.add_color_stop_rgba(0,.55,.5,.55,.35);L.add_color_stop_rgba(1,.55,.5,.55,0);c.set_source(L);c.paint();c.restore()
    for x in(1,-1):taper(c,[(330+x*212,276),(330+x*170,281),(330+x*122,283)],7,f,7.);rgb(c,'#c98468');c.fill()
    c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND)
    c.new_path();spline(c,[bot],f,False);c.set_line_width(9/7);rgb(c,'#d98a70');c.stroke()
    c.new_path();spline(c,[top],f,False);c.set_line_width(9/7);rgb(c,'#7c4a3c');c.stroke()
    for x in(1,-1):taper(c,[(330+x*224,226),(330+x*221,256),(330+x*200,296)],17,f,7.);rgb(c,'#b86848');c.fill()
def blush(c,line=1):
    f=M_
    c.save();c.translate(*f(935,135));c.scale(31,20);R=C.RadialGradient(0,0,0,0,0,1);
    for i in range(11):t=i/10;R.add_color_stop_rgba(t,.95,.52,.45,.46*(1-t*t)**2)
    c.set_source(R);c.rectangle(-1,-1,2,2);c.fill();c.restore()
    if line:
        for a,b in(((780,182),(835,78)),((843,195),(908,67)),((905,195),(970,73)),((972,193),(1035,70)),((1040,185),(1085,94))):
            taper(c,[a,((a[0]+b[0])/2,(a[1]+b[1])/2),b],8,f,7.);rgb(c,'#e07f70',.9);c.fill()
def hatch(c):
    f=M_
    for a,b in(((780,182),(835,78)),((843,195),(908,67)),((905,195),(970,73)),((972,193),(1035,70)),((1040,185),(1085,94))):
        taper(c,[a,((a[0]+b[0])/2,(a[1]+b[1])/2),b],8,f,7.);rgb(c,'#e07f70',.9);c.fill()
LG=[0,25,40,60,80,105,130,160,190,215,240,255];LO=[49,56,66,85,116,148,181,205,222,233,240,244]
def comp(t):
    """게임 낮 조명에서 나온 색이 고른 색과 같아지도록 거꾸로 맞춘다"""
    r=t.copy();r[...,:3]=np.interp(t[...,:3],LO,LG).astype(np.uint8);return r
def smile(c):
    f=M_;taper(c,[(150,252),(200,292),(265,316),(330,322),(395,316),(460,292),(510,252)],12,f,7.);rgb(c,'#8a5040');c.fill()
def nose(c):
    c.save();c.translate(CX+1,434);c.scale(10,8);R=C.RadialGradient(0,0,0,0,0,1)
    for i in range(11):t=i/10;R.add_color_stop_rgba(t,.80,.48,.34,.12*(1-t*t)**2)
    c.set_source(R);c.rectangle(-1,-1,2,2);c.fill();c.restore()
def tex(W=2048,H=1536,ux=.925,uy=.985,yo=.0,brow='#cd7888',kind='face',iris=None,mo=1):
    """시안 정면 좌표 → 얼굴 판 그림 좌표. D(시안 맞춤)에 넣으면 시안과 같은 자리·크기가 된다"""
    s=.002248;sf=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(sf);kx=1.2524*s/ux*W;ky=1.7336*s/uy*H
    yh=lambda yr:.555+(507-yr)*s
    # 입(465)을 기준으로 세로 배율
    v0=1.7336*(yh(466)+.040+yo)-.9354
    c.translate(.4995*W,(1-v0)*H);c.scale(kx,ky);c.translate(-CX,-466)
    for m in(0,1):
        c.save()
        if m:c.translate(2*CX,0);c.scale(-1,1)
        blush(c,0);eye(c,brow,iris or ('#6d4a3c','#c1945d','#d6b684','#4a3530'),m);c.restore()
    nose(c);hatch(c);c.save();c.translate(2*CX-2*(465+935/7),0);hatch(c);c.restore()
    c.save();c.translate(CX-(465+330/7),0);(mouth if mo else smile)(c);c.restore()
    a=np.frombuffer(sf.get_data(),np.uint8).reshape(H,W,4).copy();al=a[...,3:4].astype(float);col=np.where(al>0,a[...,:3]*255./np.maximum(al,1),190);return np.concatenate([np.clip(col,0,255),al],-1).astype(np.uint8)
def texH(W=1024,H=768,brow='#c06478',mo=1,sx=.00240,sy=.00250,ey=.8405):
    """새 두상용: u=.5+x/.8, v=(y-.55)/.6. 민머리 시트에서 잰 눈 간격·높이·크기"""
    sf=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(sf);c.translate(W/2,(1-(ey-.55)/.6)*H);c.scale(sx/.8*W,sy/.6*H);c.translate(-CX,-393)
    for m in(0,1):
        c.save()
        if m:c.translate(2*CX,0);c.scale(-1,1)
        blush(c,0);eye(c,brow,flip=m);c.restore()
    for (oy,rx,ry,al,co) in((443,8,6.5,.18,(.74,.44,.32)),(436.5,3.2,2.6,.45,(1,.97,.93))):
        c.save();c.translate(CX,oy);c.scale(rx,ry);G_=C.RadialGradient(0,0,0,0,0,1)
        for i in range(11):t=i/10;G_.add_color_stop_rgba(t,*co,al*(1-t*t)**2)
        c.set_source(G_);c.rectangle(-1,-1,2,2);c.fill();c.restore()
    hatch(c);c.save();c.translate(2*CX-2*(465+935/7),0);hatch(c);c.restore()
    c.save();c.translate(CX-(465+330/7),0);(mouth if mo else smile)(c);c.restore()
    a=np.frombuffer(sf.get_data(),np.uint8).reshape(H,W,4).copy();al=a[...,3:4].astype(float);col=np.where(al>0,a[...,:3]*255./np.maximum(al,1),190);return comp(np.concatenate([np.clip(col,0,255),al],-1).astype(np.uint8))
if __name__=='__main__':
    # 원본과 나란히·겹쳐 보기
    k=9;sf=C.ImageSurface(C.FORMAT_ARGB32,1170,1170);c=C.Context(sf);rgb(c,'#e3cbb8');c.paint();c.scale(k,k);c.translate(-535,-305);eye(c)
    a=np.frombuffer(sf.get_data(),np.uint8).reshape(1170,1170,4)[...,:3].copy();o=cv2.imread('e1.png')
    cv2.imwrite('cmpe.png',cv2.resize(cv2.hconcat([o,a,cv2.addWeighted(o,.5,a,.5,0)]),None,fx=.55,fy=.55,interpolation=3))
    t=tex(1024,768);cv2.imwrite('tex.png',comp(t));cv2.imwrite('tex2.png',comp(tex(1024,768,mo=0)));cv2.imwrite('texm.png',comp(tex(1024,768,brow='#6b4a3c')));cv2.imwrite('texm2.png',comp(tex(1024,768,brow='#6b4a3c',mo=0)));al=t[...,3:]/255.;cv2.imwrite('texv.png',(t[...,:3]*al+np.array([190,215,235])*(1-al)).astype('uint8'))
