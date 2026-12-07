import sys, html, os
out = sys.argv[1]
def esc(s): return html.escape(s, quote=False)

E_IMPURE = """(/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\\value(footprintE));
    @*/
   \\abstract_expression int e)"""
E_PURE = """(/*@ assignable \\nothing;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \\abstract_expression int e)"""
S = """/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires throwsExcS(\\value(footprintS));
  @ return_behavior requires returnsS(\\value(footprintS));
  @*/
\\abstract_statement S;"""
C = """(/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\\value(footprintC));
    @*/
   \\abstract_expression boolean c)"""

def cons(parts):
    if not parts: return ""
    locs = [l for l in ["frameE","footprintE","frameS","footprintS","frameC","footprintC"] if any(l in q for q in parts) or l in ("frameE","footprintE")]
    parts = [f"\\disjoint(r, {l})" for l in locs] + parts
    return "/*@ ae_constraint\n  @   " + " &&\n  @   ".join(parts) + ";\n  @*/\n\n"

X_UNUSED_S = ["\\disjoint(x, frameS)", "\\disjoint(x, footprintS)"]
X_DEAD     = ["\\disjoint(x, relevant)", "\\disjoint(x, frameE)", "\\disjoint(x, footprintE)"]
NOINTERF   = ["\\disjoint(frameS, footprintE)", "\\disjoint(frameE, footprintS)", "\\disjoint(frameE, frameS)"]
MUTEX      = ["\\mutex(throwsExcE(\\value(footprintE)), throwsExcS(\\value(footprintS)), returnsS(\\value(footprintS)))"]

def model(name, p1, p2, locsets, preds, pvars):
    ls = "\n".join(f'        <locationSet funcName="{l}"><relevantOne>{0 if l=="relevant" else -1}</relevantOne><relevantTwo>{0 if l=="relevant" else -1}</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>' for l in ["relevant"]+locsets)
    pr = "\n".join(f'        <predicate predName="{p}"><argSort>any</argSort></predicate>' for p in preds)
    pv = '        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>\n' + "\n".join(f'        <programVariable typeName="int" varName="{v}"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>' for v in pvars)
    xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\\result_1==\\result_2">
    <programOne>{esc(p1)}</programOne>
    <programTwo>{esc(p2)}</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
{ls}
    </locationSets>
    <functions/>
    <predicates>
{pr}
    </predicates>
    <programVariables>
{pv}
    </programVariables>
</ns2:aeRelationalModel>
'''
    open(os.path.join(out, name + ".aer"), "w").write(xml)

# A: the user's exact shape, local declaration, nothing in between, NO constraints
model("A-exact",
      cons(X_DEAD) + f"x = {E_IMPURE};\nr = x * 2;",
      cons(X_DEAD) + f"r = {E_IMPURE} * 2;",
      ["frameE","footprintE"], ["throwsExcE"], ["x"])

E_NOTHROW = """(/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \\abstract_expression int e)"""
S_NORMAL = """/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\\abstract_statement S;"""

# B: general, statement S between definition and use
def B(name, cs, e, s, preds):
    k = cons(cs)
    model(name,
          k + f"x = {e};\n\n{s}\n\nr = x * 2;",
          k + f"{s}\n\nr = {e} * 2;",
          ["frameE","footprintE","frameS","footprintS"], preds, ["x"])
B("B-general",           X_UNUSED_S + X_DEAD + NOINTERF, E_NOTHROW, S_NORMAL, [])
B("B-neg-S-reads-x",     ["\\disjoint(x, frameS)"] + X_DEAD + NOINTERF, E_NOTHROW, S_NORMAL, [])
B("B-neg-S-writes-e-fp", X_UNUSED_S + X_DEAD + NOINTERF[1:], E_NOTHROW, S_NORMAL, [])
B("B-neg-e-throws",      X_UNUSED_S + X_DEAD + NOINTERF, E_IMPURE, S_NORMAL, ["throwsExcE"])
B("B-neg-S-returns-or-throws", X_UNUSED_S + X_DEAD + NOINTERF + MUTEX, E_NOTHROW.replace("exceptional_behavior requires false","exceptional_behavior requires throwsExcE(\\value(footprintE))"), S, ["throwsExcE","throwsExcS","returnsS"])

# C: use site under a condition
def Cm(name, e, cs, locs, preds):
    k = cons(cs)
    model(name,
          k + f"x = {e};\n\nif ({C}) {{\n  r = x * 2;\n}}",
          k + f"if ({C}) {{\n  r = {e} * 2;\n}}",
          locs, preds, ["x"])
CX = ["\\disjoint(x, frameC)", "\\disjoint(x, footprintC)", "\\disjoint(x, relevant)", "\\disjoint(x, frameE)", "\\disjoint(x, footprintE)",
      "\\disjoint(frameC, footprintE)", "\\disjoint(frameE, footprintC)", "\\disjoint(frameE, frameC)"]
Cm("C-conditional-unobservable-e", E_NOTHROW, CX + ["\\disjoint(frameE, relevant)"],
   ["frameE","footprintE","frameC","footprintC"], ["throwsExcC"])
Cm("C-neg-observable-side-effect", E_NOTHROW, CX,
   ["frameE","footprintE","frameC","footprintC"], ["throwsExcC"])
Cm("C-neg-e-throws", E_IMPURE, CX + ["\\disjoint(frameE, relevant)"],
   ["frameE","footprintE","frameC","footprintC"], ["throwsExcE","throwsExcC"])
print("ok")
