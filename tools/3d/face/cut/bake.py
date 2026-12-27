"""프리셋 76장을 게임 텍스처(512×384)로 미리 굽는다: python3 bake.py → w/<이름>.webp
   주민은 거의 다 프리셋 얼굴이라 이 그림을 바로 쓰고, 부위를 바꾼 얼굴·표정만 게임 안에서 그린다. parts.json·parts.js를 고치면 다시 굽는다"""
import asyncio,os,io,base64
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
D=os.path.dirname(os.path.abspath(__file__))+'/'
async def main():
    os.makedirs(D+'w',exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);g=await b.new_page();await g.set_content('<script type="application/json" id="fp-parts">'+open(D+'parts.json').read()+'</script>');await g.add_script_tag(content=open(D+'parts.js').read());n=0
        for k in await g.evaluate('FP.FACES'):
            u=await g.evaluate("""async k=>{const o=await FP.tex(FP.FACE(k),'기본');let s='';for(let i=0;i<o.length;i+=32768)s+=String.fromCharCode(...o.subarray(i,i+32768));return btoa(s)}""",k)
            a=np.frombuffer(base64.b64decode(u),np.uint8).reshape(384,512,4)[::-1]
            f=io.BytesIO();Image.fromarray(a,'RGBA').save(f,'WEBP',quality=88,alpha_quality=100,method=6,exact=True);open(D+'w/'+k+'.webp','wb').write(f.getvalue());n+=len(f.getvalue())
        for q in os.listdir(D+'w'):
            if q[:-5] not in await g.evaluate('FP.FACES'):os.remove(D+'w/'+q)
        print('구움',len(os.listdir(D+'w')),round(n/1024),'KB');await b.close()
asyncio.run(main())
