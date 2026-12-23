s=open('page.html').read();s=s.replace('/*DATA*/',open('data.json').read());open('index.html','w').write(s);print(len(s))
