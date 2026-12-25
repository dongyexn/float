import json
E=json.load(open('eyes.json'));M=json.load(open('parts.json'))
E['M10']['e']['sp']='dia';E['F34']['e']['sp']='fl'
for k,v in E.items():
    if v['b'] and 'cr' in v['b']:v['e']['cr']=v['b'].pop('cr');v['e']['cc']=v['b'].pop('cc')
M['faces']['F34']['m']='F25';M['faces']['M23']['m']='M44';del M['mouths']['F34'],M['mouths']['M23']
o='Object.assign(FACE.P,'+json.dumps(dict(eyes={k:v['e'] for k,v in E.items()},brows={k:v['b'] for k,v in E.items()},mouths=M['mouths'],gag=M['gag']),ensure_ascii=False,separators=(',',':'))+');\nFACE.F='+json.dumps(M['faces'],ensure_ascii=False,separators=(',',':'))+";\nFACE.F.U13={gag:'점눈',m:'U13'};\n"
open('facedata.js','w').write(o);print(len(o))
