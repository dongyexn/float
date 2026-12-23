exec(open('/home/claude/new/tee/pv.py').read().split("for k,q in o.items()")[0])
ims=[]
for ry in(0,.7,1.57,3.14):
    im=np.full((S,S,3),225.);zb=np.full((S,S),-9.);ras(B,BF,np.array([240,200,175.]),bn,im,zb,-ry,np.array([0,.46,.095]),.20);ims.append(im)
Image.fromarray(np.uint8(np.hstack(ims))).save('/tmp/bodypv.png')
