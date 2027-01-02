"""가닥 사이 음영 누그러뜨리기(2027-01-02 사용자: 쉐도우펌 가닥 간 음영 보다 완화).
   가닥 사이 그늘(ao)을 밝은 쪽으로 당기고, 바깥을 보는 면의 방향을 머리 겉면 쪽으로 조금 모은다 — 모양은 그대로.
   shadow.py가 끝에서 부른다. 따로: python3 soften.py [n1game.json] (이미 누그러뜨린 것은 sft 표시로 건너뛴다)"""
import base64,json,os,sys,numpy as np
AK,NK=.50,.42   # 남길 그늘 · 모으는 세기
def soften(h):
    if h.get('sft'):return h
    u=lambda k,t:np.frombuffer(base64.b64decode(h[k]),t);b=lambda a:base64.b64encode(a.tobytes()).decode()
    P=u('p','<i2').reshape(-1,3)/16384.;N=u('n','i1').reshape(-1,3)/127.;A=u('ao','u1')/255.;S=u('sw','u1')/255.
    N=N/np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None];D=P-[0,.90,.03];D/=np.linalg.norm(D,axis=1)[:,None]
    o=np.clip(((N*D).sum(1)+.05)/.45,0,1)          # 안쪽 면은 그대로
    M=N+(D*(NK/(1-NK))*o[:,None]);M/=np.linalg.norm(M,axis=1)[:,None]
    top=np.percentile(A,90);A2=np.where(A<top,top-(top-A)*(1-(1-AK)*o),A)
    h.update(n=b(np.round(M*127).astype('i1')),ao=b(np.uint8(np.clip(np.round(A2*255),0,255))),sft=1);return h
if __name__=='__main__':
    p=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../n1game.json')
    G=json.load(open(p));[soften(h) for h in G['hairs'] if h['id']=='shadow'];json.dump(G,open(p,'w'),ensure_ascii=False,separators=(',',':'))
