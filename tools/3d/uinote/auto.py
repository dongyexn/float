"""play_ui.html의 어두운 유리 색을 종이 색으로 바꾼 덮어쓰기 규칙을 만든다(손으로 하나하나 고치지 않게)."""
import re
SKIP=re.compile(r'#(sun|moon|stars|haze|cv|t3v|lgw|lf|xh|joy|jbtn|shotc|f3|sfx)\b|@keyframes|:root|\.hue|\.cd\b|\.sv\b|\.more')
INK='#4B4038';MUT='#75675A'
def conv(d,rule):
    on=re.search(r'var\(--on\)|#3E71D2|--b600|#d9534f|#ff6f91|#ffb020|rgba\(0,0,0,\.55',rule);p,_,v=d.partition(':');p=p.strip();o=v
    if p=='color':
        if on:return None
        if re.search(r'#fff\b|rgba\(255,255,255',v):v=INK if not re.search(r',\.(6|7)\d?\)',v) else MUT
    else:
        v=re.sub(r'rgba\(255,255,255,(\.0?\d+)\)',lambda m:'rgba(112,88,56,%.3f)'%(float(m[1])*.85),v) if p.startswith(('background','border')) else v
        v=re.sub(r'rgba\((?:26,29,38|28,32,42|28,28,30|20,24,30|20,22,28),[^)]*\)','#FBF7EC',v)
    v=v.replace('#3E71D2','#2E7AA8').replace('62,113,210','46,122,168')
    return None if v==o else p+':'+v
def make(css):
    css=re.sub(r'/\*.*?\*/','',css,flags=re.S);out=[];i=0;med=None
    for m in re.finditer(r'(@media[^{]*)\{|([^{}]+)\{([^{}]*)\}|\}',css):
        if m[1]:med=m[1];out.append(med+'{');continue
        if m[0]=='}':
            if med:out.append('}');med=None
            continue
        sel,body=m[2].strip(),m[3]
        if SKIP.search(sel) or sel in('from','to'):continue
        ds=[c for c in (conv(d,body) for d in body.split(';') if ':' in d) if c]
        if ds:out.append(sel+'{'+';'.join(ds)+'}')
    return '\n'.join(out)
