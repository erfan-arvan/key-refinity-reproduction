"""Inline Temp with an abstract use context U[.] containing exactly one occurrence of x.

U[x] is decomposed at its single hole:  Upre;  h = <hole>;  Upost;
  before:  x = e;  S;  Upre;  h = x;  Upost;
  after:          S;  Upre;  h = e;  Upost;
h is a fresh temporary carrying the hole's value into the rest of the context.
"""
import sys, html, os
out = sys.argv[1]
def esc(s): return html.escape(s, quote=False)

def expr(name, ty, frame, fp, exc):
    return f"""(/*@ assignable {frame};
    @ accessible {fp};
    @ exceptional_behavior requires {exc};
    @*/
   \\abstract_expression {ty} {name})"""
def stmt(name, frame, fp, exc, ret):
    return f"""/*@ assignable {frame};
  @ accessible {fp};
  @ exceptional_behavior requires {exc};
  @ return_behavior requires {ret};
  @*/
\\abstract_statement {name};"""

E_NOTHROW = expr("e", "int", "frameE", "footprintE", "false")
E_THROWS  = expr("e", "int", "frameE", "footprintE", "throwsExcE(\\value(footprintE))")
S_NORMAL  = stmt("S", "frameS", "footprintS", "false", "false")
S_ABRUPT  = stmt("S", "frameS", "footprintS", "throwsExcS(\\value(footprintS))", "returnsS(\\value(footprintS))")
UPRE_NORMAL = stmt("Upre", "frameUpre", "footprintUpre", "false", "false")
UPRE_ABRUPT = stmt("Upre", "frameUpre", "footprintUpre", "throwsExcUpre(\\value(footprintUpre))", "returnsUpre(\\value(footprintUpre))")
UPOST = stmt("Upost", "frameUpost", "footprintUpost", "throwsExcUpost(\\value(footprintUpost))", "returnsUpost(\\value(footprintUpost))")
G = expr("g", "boolean", "frameG", "footprintG", "throwsExcG(\\value(footprintG))")

# ---- constraint groups -------------------------------------------------------
X_SCOPE   = ["\\disjoint(x, relevant)",              # x is dead after U
             "\\disjoint(x, frameE)", "\\disjoint(x, footprintE)"]   # e does not mention x (declaration form)
SINGLE_USE = ["\\disjoint(x, frameS)", "\\disjoint(x, footprintS)",
              "\\disjoint(x, frameUpre)", "\\disjoint(x, footprintUpre)",
              "\\disjoint(x, frameUpost)", "\\disjoint(x, footprintUpost)"]
H_FRESH   = ["\\disjoint(h, relevant)",
             "\\disjoint(h, frameE)", "\\disjoint(h, footprintE)",
             "\\disjoint(h, frameS)", "\\disjoint(h, footprintS)",
             "\\disjoint(h, frameUpre)", "\\disjoint(h, footprintUpre)"]
ORDER     = ["\\disjoint(frameS, footprintE)", "\\disjoint(frameUpre, footprintE)",     # nothing between writes what e reads
             "\\disjoint(frameE, footprintS)", "\\disjoint(frameE, footprintUpre)",     # e writes nothing they read
             "\\disjoint(frameE, frameS)", "\\disjoint(frameE, frameUpre)"]             # no write-write overlap
MAIN = X_SCOPE + SINGLE_USE + H_FRESH + ORDER

LOCS = ["frameE","footprintE","frameS","footprintS","frameUpre","footprintUpre","frameUpost","footprintUpost"]
BASE_PREDS = ["throwsExcUpost","returnsUpost"]

def cons(parts):
    return "/*@ ae_constraint\n  @   " + " &&\n  @   ".join(parts) + ";\n  @*/\n\n"

def model(name, cs, e, s, upre, pre="", extra_locs=(), preds=(), nullary=(), hole_before="h = x;", hole_after=None, wrap=None):
    k = cons(cs)
    hole_after = hole_after or f"h = {e};"
    hb, ha = (wrap(hole_before), wrap(hole_after)) if wrap else (hole_before, hole_after)
    p1 = k + f"x = {e};\n\n{s}\n\n{upre}\n\n{hb}\n\n{UPOST}"
    p2 = k + f"{s}\n\n{upre}\n\n{ha}\n\n{UPOST}"
    ls = "\n".join(f'        <locationSet funcName="{l}"><relevantOne>{0 if l=="relevant" else -1}</relevantOne><relevantTwo>{0 if l=="relevant" else -1}</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>'
                   for l in ["relevant"] + LOCS + list(extra_locs))
    pr = "\n".join([f'        <predicate predName="{p}"><argSort>any</argSort></predicate>' for p in BASE_PREDS + list(preds)]
                   + [f'        <predicate predName="{p}"/>' for p in nullary])
    pv = "\n".join(f'        <programVariable typeName="int" varName="{v}"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>' for v in ["x","h"])
    xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="{html.escape(pre)}" postCondition="\\result_1==\\result_2">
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

def drop(lst, item):
    assert item in lst, item
    return [c for c in lst if c != item]

# ---- 1. main model -------------------------------------------------------------
model("U-main", MAIN, E_NOTHROW, S_NORMAL, UPRE_NORMAL)

# ---- 2. weaker exception / abrupt-completion conditions (case split) -----------
PRE_WEAK = ("eNeverThrows <==> (\\forall any fp; !throwsExcE(fp)) &&\n"
            "betweenNormal <==> ((\\forall any fp; !throwsExcS(fp) && !returnsS(fp)) &&\n"
            "                    (\\forall any fp; !throwsExcUpre(fp) && !returnsUpre(fp)))")
WEAK = ["((eNeverThrows && betweenNormal) ||\n  @    (eNeverThrows && \\disjoint(frameE, relevant)) ||\n  @    (betweenNormal && \\disjoint(frameS, relevant) && \\disjoint(frameUpre, relevant)))"]
model("U-weak-abrupt", MAIN + WEAK, E_THROWS, S_ABRUPT, UPRE_ABRUPT, pre=PRE_WEAK,
      preds=["throwsExcE","throwsExcS","returnsS","throwsExcUpre","returnsUpre"], nullary=["eNeverThrows","betweenNormal"])

# ---- 3. hole evaluated at most once (under a guard inside U) -------------------
COND = MAIN + ["\\disjoint(x, frameG)", "\\disjoint(x, footprintG)", "\\disjoint(h, frameG)", "\\disjoint(h, footprintG)",
               "\\disjoint(frameG, footprintE)", "\\disjoint(frameE, footprintG)", "\\disjoint(frameE, frameG)",
               "\\disjoint(frameE, footprintUpost)", "\\disjoint(frameE, relevant)"]
wrapg = lambda hole: f"if ({G}) {{\n  {hole}\n}}"
model("Ucond-main", COND, E_NOTHROW, S_NORMAL, UPRE_NORMAL, extra_locs=["frameG","footprintG"], preds=["throwsExcG"], wrap=wrapg)

# ---- 4. negative controls (one important assumption dropped) -------------------
NEG = {
  "N1-x-live-after-U":        drop(MAIN, "\\disjoint(x, relevant)"),
  "N2-Upost-reads-x":         drop(MAIN, "\\disjoint(x, footprintUpost)"),
  "N3-Upre-writes-x":         drop(MAIN, "\\disjoint(x, frameUpre)"),
  "N4-S-writes-e-footprint":  drop(MAIN, "\\disjoint(frameS, footprintE)"),
  "N5-Upre-writes-e-footprint": drop(MAIN, "\\disjoint(frameUpre, footprintE)"),
  "N6-e-writes-Upre-footprint": drop(MAIN, "\\disjoint(frameE, footprintUpre)"),
  "N7-e-S-write-write":       drop(MAIN, "\\disjoint(frameE, frameS)"),
}
for n, cs in NEG.items():
    model(n, cs, E_NOTHROW, S_NORMAL, UPRE_NORMAL)
model("N8-e-may-throw", MAIN, E_THROWS, S_NORMAL, UPRE_NORMAL, preds=["throwsExcE"])
model("N9-Upre-may-complete-abruptly", MAIN, E_NOTHROW, S_NORMAL, UPRE_ABRUPT, preds=["throwsExcUpre","returnsUpre"])
model("N10-cond-hole-observable-e", drop(COND, "\\disjoint(frameE, relevant)"), E_NOTHROW, S_NORMAL, UPRE_NORMAL,
      extra_locs=["frameG","footprintG"], preds=["throwsExcG"], wrap=wrapg)
model("N11-weak-without-case-split", MAIN, E_THROWS, S_ABRUPT, UPRE_ABRUPT,
      preds=["throwsExcE","throwsExcS","returnsS","throwsExcUpre","returnsUpre"])

# ---- 5. minimality probes (constraint suspected unnecessary, dropped) ----------
PROBE = {
  "P1-no-x-frameUpost":   drop(MAIN, "\\disjoint(x, frameUpost)"),   # Upost may write x (x is dead)
  "P2-no-x-frameE":       drop(MAIN, "\\disjoint(x, frameE)"),       # e may write x (overwritten / dead)
  "P3-no-x-footprintE":   drop(MAIN, "\\disjoint(x, footprintE)"),   # e may read x (x unchanged until the hole)
}
for n, cs in PROBE.items():
    model(n, cs, E_NOTHROW, S_NORMAL, UPRE_NORMAL)
print("ok")
