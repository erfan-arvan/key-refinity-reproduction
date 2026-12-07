import re,sys,html,xml.etree.ElementTree as ET
for p in sys.argv[1:]:
    r=ET.parse(p).getroot()
    def g(t):
        e=r.find(t); return e.text or '' if e is not None else ''
    def strip(s):
        cons=re.findall(r'ae_constraint(.*?)@?\*/',s,re.S)
        s=re.sub(r'/\*.*?\*/','',s,flags=re.S); s=re.sub(r'//[^\n]*','',s)
        s=re.sub(r'\n\s*\n+','\n',s).strip()
        return s,[re.sub(r'\s*@\s*',' ',c).strip() for c in cons]
    a,ca=strip(g('programOne')); b,cb=strip(g('programTwo'))
    print('#####',p.split('abstract_execution/')[-1]); print('pre:',r.get('preCondition'),'| post:',r.get('postCondition'))
    ctx=g('methodLevelContext').strip()
    if ctx: print('context:',re.sub(r'/\*.*?\*/','',ctx,flags=re.S).strip()[:600])
    print('constraints:',ca or cb)
    print('--- before\n'+a+'\n--- after\n'+b+'\n')
