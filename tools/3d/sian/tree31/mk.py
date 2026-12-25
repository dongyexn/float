s=open('trees.js').read().replace('export default function(','const TREES=(function(',1).rstrip();s=s+')'
h=open('page.html').read().replace('/*TREES*/',s);open('index.html','w').write(h);print(len(h))
