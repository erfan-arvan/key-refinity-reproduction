"""For each open goal: does the before/after result sequence differ by more than identity updates `heap:=heap`?"""
import re, sys, difflib
def args(name, s):
    out=[]; i=0
    while True:
        k=s.find(name+'(',i)
        if k<0: break
        d=0
        for j in range(k+len(name), len(s)):
            if s[j]=='(': d+=1
            elif s[j]==')':
                d-=1
                if d==0: break
        out.append(s[k+len(name)+1:j]); i=j
    return out
def tok(s): return re.split(r'(\|\||:=|\{|\}|,)',s)
t=open(sys.argv[1]).read()
real=ident=other=0
for g in t.split('==== goal ')[1:]:
    g=re.sub(r'\s+','',g.split('\n',1)[1])
    if '==>' not in g: other+=1; continue
    ante,succ=g.split('==>',1)
    P=args('_P',ante); Q=args('_Q',ante)
    if not (P and Q): other+=1; continue
    a,b=tok(P[0]),tok(Q[0])
    ds=[''.join(a[i1:i2])+'|'+''.join(b[j1:j2]) for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal']
    if not ds: other+=1
    elif all(d.replace('|','').replace('||heap:=heap','')=='' for d in ds): ident+=1
    else: real+=1
print(f"goals_with_real_difference={real} identity_update_only={ident} other_shape={other}")
