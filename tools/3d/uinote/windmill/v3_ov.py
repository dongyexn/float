L['items']+=[dict(k='p14',x=6,y=14,r=1),dict(k='p62',x=16,y=11,r=0),dict(k='p78',x=12,y=15,r=0)]
L['path'].remove('11,15')

L['items']+=[dict(k='p93',x=8,y=9,r=1),dict(k='p93',x=9,y=9,r=1),dict(k='p93',x=10,y=10,r=2),dict(k='p94',x=16,y=5,r=1)]
for o in L['items']:
    if o['k']=='p1' and (o['x'],o['y'])==(3,4):o['x']=1
    elif o['k']=='p79' and (o['x'],o['y'])==(1,4):o['x']=3
