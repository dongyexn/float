import sys;from gs import go
def fr(kind,ph,ry,extra='',o="hr:3,hc:'#523b30'"):
    if kind=='walk':b="const sw=S*.65,lL=sw*.8,lR=-sw*.8;T('thighL',lL);T('thighR',lR);T('shinL',Math.max(0,lL)*.7);T('shinR',Math.max(0,lR)*.7);T('upper_armL',-sw);T('upper_armR',sw);T('forearmL',-.35);T('forearmR',-.35);"
    else:b="T('thighL',S*1.05);T('thighR',-S*1.05);T('shinL',.35+.9*Math.max(0,-S));T('shinR',.35+.9*Math.max(0,S));T('upper_armL',-S*1.1);T('upper_armR',S*1.1);T('forearmL',-1.35);T('forearmR',-1.35);"
    if extra:b=extra
    return "{hh:.6,cam:[0,.3,4],%s,ry:%s,fx:(T,Z,o,Q)=>{const ph=%s,S=Math.sin(ph),C=Math.cos(ph);%s}}"%(o,ry,ph,b)

def main():
    P=[k*.785 for k in range(8)];W="o.g.position.y+=Q.b15Gait(o,ph,1,false,false)*o.g.scale.y";Rn="o.g.position.y+=Q.b15Gait(o,ph,1,true,false)*o.g.scale.y";O="hr:3,hc:'#523b30',bot:'슬랙스',pant:'#3a3d45'"
    go([fr('',p,1.2,W,O) for p in P]+[fr('',p,1.2,Rn,O) for p in P],'/tmp/wk.png',cols=8,px=230)
    go([fr('',1.57,.5,W),fr('',1.57,.5,Rn),fr('',.785,0,W),fr('',.785,0,Rn)],'/tmp/wk2.png')
def sh():
    B="hh:.17,f:[.0,.38],cam:[0,.4,4],hr:3,hc:'#523b30'"
    go(["{%s}"%B,"{%s,ry:.7}"%B,"{%s,ry:3.14}"%B,"{%s,ry:2.4}"%B,"{%s,top:'긴팔티'}"%B,"{%s,top:'셔츠',ry:.5}"%B,"{%s,top:'긴팔티',ry:.7}"%B,"{%s,top:'민소매',ry:.7}"%B],'/tmp/sh.png')
def pt():
    B="hh:.25,f:[0,.22],cam:[0,.2,4],hr:3"
    go(["{%s,bot:'%s',ry:%s}"%(B,b,r) for b in('슬랙스','스트레이트진','스키니진') for r in(0,.8,1.57,3.14)],'/tmp/pt.png')
def sd():
    B="hh:.30,f:[0,.2],cam:[0,.1,4],hr:3"
    go(["{%s,bot:'%s',ry:%s}"%(B,b,r) for b in('슬랙스','스트레이트진') for r in(1.57,2.3)]+["{%s,bot:'%s',ry:.8}"%(B,b) for b in('조거팬츠','트레이닝팬츠','반바지','스키니진')],'/tmp/sd.png')
def hr():
    B="hh:.34,f:[0,.7],cam:[0,.2,4]"
    go(["{%s,hr:%d,ry:%s,hc:'%s'}"%(B,h,r,c) for h in(3,2) for r,c in((0,'#523b30'),(.6,'#523b30'),(1.4,'#523b30'),(3.14,'#523b30'))]+["{%s,hr:%d,ry:.4,hc:'%s'}"%(B,h,c) for c in('#36343a','#b98c62') for h in(3,2)],'/tmp/hr.png')
if __name__=="__main__":
    go(['{hr:2}','{hr:3}'],'/tmp/x.png');[globals()[a]() for a in sys.argv[1:]]
