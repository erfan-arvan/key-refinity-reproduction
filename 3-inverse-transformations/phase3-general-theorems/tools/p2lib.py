"""Builder for REFINITY .aer relational models (Phase 2 experiment)."""
import html, os

def esc(s): return html.escape(s, quote=True)

def expr(name, ty, frame="\\nothing", fp="\\nothing", exc="false", ensures=None):
    """Abstract expression with frame / footprint / behaviour spec."""
    lines = [f"assignable {frame};", f"accessible {fp};"]
    if ensures: lines.append(f"normal_behavior ensures {ensures};")
    lines.append(f"exceptional_behavior requires {exc};")
    body = "\n    @ ".join(lines)
    return f"(/*@ {body}\n    @*/\n   \\abstract_expression {ty} {name})"

def stmt(name, frame="\\nothing", fp="\\nothing", exc="false", ret="false",
         brk=None, cont=None, ensures=None, indent=""):
    lines = [f"assignable {frame};", f"accessible {fp};"]
    if ensures: lines.append(f"normal_behavior ensures {ensures};")
    lines.append(f"exceptional_behavior requires {exc};")
    lines.append(f"return_behavior requires {ret};")
    if brk is not None: lines.append(f"break_behavior requires {brk};")
    if cont is not None: lines.append(f"continue_behavior requires {cont};")
    body = f"\n{indent}  @ ".join(lines)
    return f"/*@ {body}\n{indent}  @*/\n{indent}\\abstract_statement {name};"

def cons(parts):
    if not parts: return ""
    return "/*@ ae_constraint\n  @   " + " &&\n  @   ".join(parts) + ";\n  @*/\n\n"

def ls_xml(name, rel):
    r = 0 if rel else -1
    return (f'        <locationSet funcName="{name}"><relevantOne>{r}</relevantOne>'
            f'<relevantTwo>{r}</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>')

def model(path, prog1, prog2, constraints=(), locs=(), preds=(), funcs=(), pvars=(),
          pre="", post="\\result_1==\\result_2", context="", relevant=True, prelude=""):
    """locs: names of abstract location sets (besides 'relevant').
    preds: (name, nargs).  funcs: (name, resultSort, [argSorts]).
    pvars: (type, name, observed: bool) -- observed vars are compared in the postcondition."""
    k = cons(list(constraints))
    L = ([ls_xml("relevant", True)] if relevant else []) + [ls_xml(l, False) if isinstance(l, str) else ls_xml(*l) for l in locs]
    P = [f'        <predicate predName="{n}">' + "".join("<argSort>any</argSort>" for _ in range(a)) + "</predicate>"
         for n, a in preds]
    F = []
    for n, rs, args in funcs:
        F.append(f'        <function funcName="{n}"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo>'
                 f'<resultSortName>{rs}</resultSortName>' + "".join(f"<argSort>{a}</argSort>" for a in args) + "</function>")
    V = []; idx = 1 if relevant else 0
    for ty, n, obs in pvars:
        r = idx if obs else -1
        if obs: idx += 1
        V.append(f'        <programVariable typeName="{ty}" varName="{n}"><relevantOne>{r}</relevantOne><relevantTwo>{r}</relevantTwo></programVariable>')
    x = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="{esc(pre)}" postCondition="{esc(post)}">
    <programOne>{esc(prelude + k + prog1)}</programOne>
    <programTwo>{esc(prelude + k + prog2)}</programTwo>
    <methodLevelContext>{esc(context)}</methodLevelContext>
    <locationSets>
{chr(10).join(L)}
    </locationSets>
    <functions>
{chr(10).join(F)}
    </functions>
    <predicates>
{chr(10).join(P)}
    </predicates>
    <programVariables>
{chr(10).join(V)}
    </programVariables>
</ns2:aeRelationalModel>
'''
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(x)
    return path

EXC_TYPES = ["java.lang.NullPointerException", "java.lang.ArrayIndexOutOfBoundsException",
             "java.lang.ArithmeticException", "java.lang.NegativeArraySizeException",
             "java.lang.ClassCastException", "java.lang.ArrayStoreException",
             "java.lang.IllegalArgumentException"]

def post_struct(nobs, types=("java.lang.NullPointerException", "java.lang.ArrayIndexOutOfBoundsException")):
    """Postcondition: return values and all observed locations equal (indices 0, 2..), and the thrown
    exceptions either identical objects, or both non-null with the same membership in every listed
    runtime-exception type (exceptions allocated separately in the two runs cannot be identical)."""
    eq = ["\\result_1[0] == \\result_2[0]"] + [f"\\result_1[{i}] == \\result_2[{i}]" for i in range(2, 2 + nobs)]
    e1, e2 = "((Object)\\result_1[1])", "((Object)\\result_2[1])"
    same_type = " && ".join(f"({e1} instanceof {t} <==> {e2} instanceof {t})" for t in types)
    exc = f"({e1} == {e2} || ({e1} != null && {e2} != null && {same_type}))"
    return " && ".join(eq + [exc])

import json
META = []
def reg(path, cat, kind, title, why, expect):
    """Record metadata for README generation. kind: main | variant | neg | probe."""
    META.append(dict(file=os.path.basename(path), cat=cat, kind=kind, title=title, why=why, expect=expect))
def save_meta(d, tag="x"):
    json.dump(META, open(os.path.join(d, f"meta-{tag}.json"), "w"), indent=1)
