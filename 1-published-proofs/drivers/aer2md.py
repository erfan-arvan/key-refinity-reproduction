"""Render a REFINITY .aer model as markdown: declarations, pre/post, constraint, programs side by side (verbatim)."""
import sys, re, xml.etree.ElementTree as ET, hashlib

def parse(path):
    raw = open(path, 'rb').read()
    root = ET.fromstring(raw)
    d = {'sha': hashlib.sha256(raw).hexdigest(), 'pre': root.get('preCondition') or '',
         'post': root.get('postCondition') or ''}
    g = lambda tag: (root.find(tag).text or '') if root.find(tag) is not None else ''
    d['one'], d['two'], d['ctx'] = g('programOne'), g('programTwo'), g('methodLevelContext')
    def rel(e):
        return int(e.findtext('relevantOne', '-1')), int(e.findtext('relevantTwo', '-1'))
    d['locs'] = [(e.get('funcName'), [a.text for a in e.findall('argSort')], rel(e)) for e in root.iter('locationSet')]
    d['funcs'] = [(e.get('funcName'), e.findtext('resultSortName'), [a.text for a in e.findall('argSort')]) for e in root.iter('function')]
    d['preds'] = [(e.get('predName'), [a.text for a in e.findall('argSort')]) for e in root.iter('predicate')]
    d['pvars'] = [(e.get('varName'), e.get('typeName'), rel(e)) for e in root.iter('programVariable')]
    return d

CON = re.compile(r'^\s*/\*@\s*ae_constraint.*?@\*/\s*\n?', re.S)

def split_constraint(p):
    m = CON.match(p)
    return (m.group(0).rstrip(), p[m.end():]) if m else ('', p)

def side_by_side(a, b, la='BEFORE (program one)', lb='AFTER (program two)'):
    A = a.expandtabs(4).strip('\n').split('\n'); B = b.expandtabs(4).strip('\n').split('\n')
    w = max([len(x) for x in A] + [len(la)]) + 3
    out = [la.ljust(w) + '| ' + lb, '-' * (w) + '+-' + '-' * max(len(lb), 20)]
    for i in range(max(len(A), len(B))):
        x = A[i] if i < len(A) else ''; y = B[i] if i < len(B) else ''
        out.append((x.ljust(w) + '| ' + y).rstrip())
    return '\n'.join(out)

def sig(n, args): return n + ('(' + ', '.join(args) + ')' if args else '')

def render(path, title, rel_path, result):
    d = parse(path)
    c1, p1 = split_constraint(d['one']); c2, p2 = split_constraint(d['two'])
    L = [f'### {title}', '',
         f'File `{rel_path}` (SHA-256 `{d["sha"][:16]}…`). Result: {result}.', '']
    observed = sorted([(r[0], sig(n, a)) for n, a, r in d['locs'] if r[0] >= 0] +
                      [(r[0], n) for n, t, r in d['pvars'] if r[0] >= 0])
    decl = []
    decl.append('Relational precondition:  ' + (d['pre'].strip() or '(none: true)'))
    decl.append('Relational postcondition: ' + d['post'].strip())
    decl.append('Relevant locations:       ' + (', '.join(f'\\result[{k+2}] = {x}' for k, x in observed) or '(none)') + '   (\\result[0] = returned value, \\result[1] = thrown exception)')
    decl.append('Abstract location sets:  ' + ', '.join(sig(n, a) for n, a, _ in d['locs']))
    if d['funcs']: decl.append('Functions:               ' + ', '.join(f'{r} {sig(n, a)}' for n, r, a in d['funcs']))
    if d['preds']: decl.append('Predicates:              ' + ', '.join(sig(n, a) for n, a in d['preds']))
    if d['pvars']: decl.append('Program variables:       ' + ', '.join(f'{t} {n}' + (' (observed)' if r[0] >= 0 else '') for n, t, r in d['pvars']))
    L += ['```text', *decl, '```', '']
    if c1 or c2:
        if c1 == c2:
            L += ['Constraint (`ae_constraint`, identical in both programs):', '', '```java', c1, '```', '']
            L += ['Programs after the constraint, side by side:', '', '```java', side_by_side(p1, p2), '```', '']
        else:
            L += ['Programs side by side (the constraint blocks differ, so both are shown in place):', '',
                  '```java', side_by_side(d['one'], d['two']), '```', '']
    else:
        L += ['Programs side by side (any `ae_constraint` appears in place):', '', '```java', side_by_side(d['one'], d['two']), '```', '']
    if d['ctx'].strip():
        L += ['Method-level context (shared by both programs):', '', '```java', d['ctx'].expandtabs(4).strip('\n'), '```', '']
    return '\n'.join(L)

if __name__ == '__main__':
    print(render(sys.argv[1], 'Test', sys.argv[1], 'x'))
