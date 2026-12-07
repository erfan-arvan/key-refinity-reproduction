"""Inline Temp with an abstract use context U[.] containing exactly one occurrence of x.

U[x] is decomposed at its single hole:   U[.]  =  Upre;  h = [.];  Upost;
h is a fresh temporary that carries the hole's value into the rest of the context.

  before:  x = e;  S;  Upre;  h = x;  Upost;
  after:           S;  Upre;  h = e;  Upost;

S;Upre is modelled by ONE abstract statement Mid (everything executed between the
definition of x and the hole). Every concrete pair S, Upre is an instance of Mid with
frameMid = frameS u frameUpre, footprintMid = footprintS u footprintUpre, and Mid completes
normally iff both do; S and Upre need identical conditions. (KeY-AE auto mode does not close
the variant with two separate abstract statements S; Upre: see U-main-separate.)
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

E_NOTHROW  = expr("e", "int", "frameE", "footprintE", "false")
E_THROWS   = expr("e", "int", "frameE", "footprintE", "throwsExcE(\\value(footprintE))")
MID_NORMAL = stmt("Mid", "frameMid", "footprintMid", "false", "false")
MID_ABRUPT = stmt("Mid", "frameMid", "footprintMid", "throwsExcMid(\\value(footprintMid))", "returnsMid(\\value(footprintMid))")
UPOST      = stmt("Upost", "frameUpost", "footprintUpost", "throwsExcUpost(\\value(footprintUpost))", "returnsUpost(\\value(footprintUpost))")
G          = expr("g", "boolean", "frameG", "footprintG", "throwsExcG(\\value(footprintG))")

# ---- constraint groups -------------------------------------------------------
X_SCOPE    = ["\\disjoint(x, relevant)",                                  # x is dead after U
              "\\disjoint(x, frameE)", "\\disjoint(x, footprintE)"]        # e does not mention x
SINGLE_USE = ["\\disjoint(x, frameMid)", "\\disjoint(x, footprintMid)",    # no occurrence of x before the hole
              "\\disjoint(x, frameUpost)", "\\disjoint(x, footprintUpost)"]  # ... or after it
H_FRESH    = ["\\disjoint(h, relevant)", "\\disjoint(h, frameE)", "\\disjoint(h, footprintE)",
              "\\disjoint(h, frameMid)", "\\disjoint(h, footprintMid)"]    # h: fresh, read only by Upost
ORDER      = ["\\disjoint(frameMid, footprintE)",                          # code before the hole does not change e's inputs
              "\\disjoint(frameE, footprintMid)",                          # e's side effects are not read by it
              "\\disjoint(frameE, frameMid)"]                              # no write-write overlap
MAIN = X_SCOPE + SINGLE_USE + H_FRESH + ORDER

LOCS = ["frameE","footprintE","frameMid","footprintMid","frameUpost","footprintUpost"]
BASE_PREDS = ["throwsExcUpost","returnsUpost"]

def cons(parts):
    return "/*@ ae_constraint\n  @   " + " &&\n  @   ".join(parts) + ";\n  @*/\n\n"

def model(name, cs, e, mid, pre="", extra_locs=(), preds=(), nullary=(), wrap=None):
    k = cons(cs)
    hb, ha = "h = x;", f"h = {e};"
    if wrap: hb, ha = wrap(hb), wrap(ha)
    p1 = k + f"x = {e};\n\n{mid}\n\n{hb}\n\n{UPOST}"
    p2 = k + f"{mid}\n\n{ha}\n\n{UPOST}"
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
model("M-main", MAIN, E_NOTHROW, MID_NORMAL)

# ---- 2. weaker exception / abrupt-completion conditions (case split) -----------
PRE_WEAK = ("eNeverThrows <==> (\\forall any fp; !throwsExcE(fp)) &&\n"
            "midNormal <==> (\\forall any fp; !throwsExcMid(fp) && !returnsMid(fp))")
WEAK = ["((eNeverThrows && midNormal) ||\n  @    (eNeverThrows && \\disjoint(frameE, relevant)) ||\n  @    (midNormal && \\disjoint(frameMid, relevant)))"]
model("M-weak-abrupt", MAIN + WEAK, E_THROWS, MID_ABRUPT, pre=PRE_WEAK,
      preds=["throwsExcE","throwsExcMid","returnsMid"], nullary=["eNeverThrows","midNormal"])

# ---- 3. hole evaluated at most once (under a guard g inside U, after Upre) ----
COND = MAIN + ["\\disjoint(x, frameG)", "\\disjoint(x, footprintG)", "\\disjoint(h, frameG)", "\\disjoint(h, footprintG)",
               "\\disjoint(frameG, footprintE)", "\\disjoint(frameE, footprintG)", "\\disjoint(frameE, frameG)",
               "\\disjoint(frameE, footprintUpost)", "\\disjoint(frameE, relevant)"]
wrapg = lambda hole: f"if ({G}) {{\n  {hole}\n}}"
model("M-cond", COND, E_NOTHROW, MID_NORMAL, extra_locs=["frameG","footprintG"], preds=["throwsExcG"], wrap=wrapg)

# ---- 4. negative controls (one important assumption dropped) -------------------
NEG = {
  "N1-x-live-after-U":        drop(MAIN, "\\disjoint(x, relevant)"),
  "N2-Upost-reads-x":         drop(MAIN, "\\disjoint(x, footprintUpost)"),
  "N3-Mid-writes-x":          drop(MAIN, "\\disjoint(x, frameMid)"),
  "N4-Mid-reads-x":           drop(MAIN, "\\disjoint(x, footprintMid)"),
  "N5-Mid-writes-e-footprint": drop(MAIN, "\\disjoint(frameMid, footprintE)"),
  "N6-e-writes-Mid-footprint": drop(MAIN, "\\disjoint(frameE, footprintMid)"),
  "N7-e-Mid-write-write":     drop(MAIN, "\\disjoint(frameE, frameMid)"),
}
for n, cs in NEG.items():
    model(n, cs, E_NOTHROW, MID_NORMAL)
model("N8-e-may-throw", MAIN, E_THROWS, MID_NORMAL, preds=["throwsExcE"])
model("N9-Mid-may-complete-abruptly", MAIN, E_NOTHROW, MID_ABRUPT, preds=["throwsExcMid","returnsMid"])
model("N10-cond-observable-e", drop(COND, "\\disjoint(frameE, relevant)"), E_NOTHROW, MID_NORMAL,
      extra_locs=["frameG","footprintG"], preds=["throwsExcG"], wrap=wrapg)
model("N11-weak-without-case-split", MAIN, E_THROWS, MID_ABRUPT, preds=["throwsExcE","throwsExcMid","returnsMid"])

# ---- 5. minimality probes (constraint suspected unnecessary, dropped) ----------
PROBE = {
  "P1-no-x-frameUpost":  drop(MAIN, "\\disjoint(x, frameUpost)"),   # Upost may write x (x is dead)
  "P2-no-x-frameE":      drop(MAIN, "\\disjoint(x, frameE)"),       # e may write x
  "P3-no-x-footprintE":  drop(MAIN, "\\disjoint(x, footprintE)"),   # e may read x
}
for n, cs in PROBE.items():
    model(n, cs, E_NOTHROW, MID_NORMAL)
print("ok")

# =====================================================================================
# Round 2 (added after round-1 results; round-1 models above are unchanged)
# =====================================================================================
# (a) The 3-way case split of M-weak-abrupt as three separate models. Their conjunction is
#     exactly the M-weak-abrupt theorem.
model("W1-e-never-throws-Mid-may-be-abrupt-e-unobservable",
      MAIN + ["\\disjoint(frameE, relevant)"], E_NOTHROW, MID_ABRUPT, preds=["throwsExcMid","returnsMid"])
model("W2-e-may-throw-Mid-normal-Mid-unobservable",
      MAIN + ["\\disjoint(frameMid, relevant)"], E_THROWS, MID_NORMAL, preds=["throwsExcE"])
# (W0, both well-behaved, is M-main.)

# (b) Hole under a guard inside U, with the guard computed by Mid into a fresh boolean cv:
#     U[.] = Upre; if (g) { h = [.]; } Upost  ==  Upre; cv = g; if (cv) { h = [.]; } Upost
#     and Mid := S; Upre; cv = g  (one abstract statement before the hole).
def model_cv(name, cs, e):
    k = cons(cs)
    p1 = k + f"x = {e};\n\n{MID_NORMAL}\n\nif (cv) {{\n  h = x;\n}}\n\n{UPOST}"
    p2 = k + f"{MID_NORMAL}\n\nif (cv) {{\n  h = {e};\n}}\n\n{UPOST}"
    ls = "\n".join(f'        <locationSet funcName="{l}"><relevantOne>{0 if l=="relevant" else -1}</relevantOne><relevantTwo>{0 if l=="relevant" else -1}</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>'
                   for l in ["relevant"] + LOCS)
    pr = "\n".join(f'        <predicate predName="{p}"><argSort>any</argSort></predicate>' for p in BASE_PREDS + (["throwsExcE"] if "throwsExcE" in e else []))
    pv = "\n".join([f'        <programVariable typeName="int" varName="{v}"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>' for v in ["x","h"]]
                   + ['        <programVariable typeName="boolean" varName="cv"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>'])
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
CV = MAIN + ["\\disjoint(cv, relevant)", "\\disjoint(cv, frameE)", "\\disjoint(cv, footprintE)",   # cv: fresh guard temporary
             "\\disjoint(frameE, relevant)",          # e's side effects not observable (hole may be skipped)
             "\\disjoint(frameE, footprintUpost)"]    # ... nor read by the rest of U
model_cv("Mcv-cond", CV, E_NOTHROW)
model_cv("N10cv-cond-observable-e", drop(CV, "\\disjoint(frameE, relevant)"), E_NOTHROW)
model_cv("N12cv-cond-Upost-reads-e-effects", drop(CV, "\\disjoint(frameE, footprintUpost)"), E_NOTHROW)
model_cv("N13cv-cond-e-may-throw", CV, E_THROWS)
print("round 2 ok")

# =====================================================================================
# Round 3: guard value cv as a free input that no code writes (rounds 1-2 unchanged)
# =====================================================================================
# The guard is computed from state that e does not write, so it has the same value in both
# runs; for any concrete initial state, setting cv to that value reproduces both executions.
CVIN = MAIN + ["\\disjoint(cv, relevant)",
               "\\disjoint(cv, frameE)", "\\disjoint(cv, frameMid)", "\\disjoint(cv, frameUpost)",   # nobody writes cv
               "\\disjoint(frameE, relevant)",          # e's side effects not observable (hole may be skipped)
               "\\disjoint(frameE, footprintUpost)"]    # ... nor read by the rest of U
model_cv("Mcvin-cond", CVIN, E_NOTHROW)
model_cv("N10cvin-cond-observable-e", drop(CVIN, "\\disjoint(frameE, relevant)"), E_NOTHROW)
model_cv("N12cvin-cond-Upost-reads-e-effects", drop(CVIN, "\\disjoint(frameE, footprintUpost)"), E_NOTHROW)
model_cv("N13cvin-cond-e-may-throw", CVIN, E_THROWS)
print("round 3 ok")

# =====================================================================================
# Round 4: guard value as a rigid constant guardVal, produced by an abstract expression g that
# writes nothing, reads nothing and never throws (rounds 1-3 unchanged)
# =====================================================================================
G_RIGID = """(/*@ assignable \\nothing;
    @ accessible \\nothing;
    @ normal_behavior ensures (boolean) \\result <==> guardVal;
    @ exceptional_behavior requires false;
    @*/
   \\abstract_expression boolean g)"""
def model_gv(name, cs, e):
    k = cons(cs)
    p1 = k + f"x = {e};\n\n{MID_NORMAL}\n\nif ({G_RIGID}) {{\n  h = x;\n}}\n\n{UPOST}"
    p2 = k + f"{MID_NORMAL}\n\nif ({G_RIGID}) {{\n  h = {e};\n}}\n\n{UPOST}"
    ls = "\n".join(f'        <locationSet funcName="{l}"><relevantOne>{0 if l=="relevant" else -1}</relevantOne><relevantTwo>{0 if l=="relevant" else -1}</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>'
                   for l in ["relevant"] + LOCS)
    pr = "\n".join([f'        <predicate predName="{p}"><argSort>any</argSort></predicate>' for p in BASE_PREDS + (["throwsExcE"] if "throwsExcE" in e else [])]
                   + ['        <predicate predName="guardVal"/>'])
    pv = "\n".join(f'        <programVariable typeName="int" varName="{v}"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>' for v in ["x","h"])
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
GV = MAIN + ["\\disjoint(frameE, relevant)",          # e's side effects not observable (hole may be skipped)
             "\\disjoint(frameE, footprintUpost)"]    # ... nor read by the rest of U
model_gv("Mgv-cond", GV, E_NOTHROW)
model_gv("N10gv-cond-observable-e", drop(GV, "\\disjoint(frameE, relevant)"), E_NOTHROW)
model_gv("N12gv-cond-Upost-reads-e-effects", drop(GV, "\\disjoint(frameE, footprintUpost)"), E_NOTHROW)
model_gv("N13gv-cond-e-may-throw", GV, E_THROWS)
print("round 4 ok")

# Round 5: Mgv-cond strengthened with \disjoint(frameE, frameUpost) (probe; rounds 1-4 unchanged)
GV5 = GV + ["\\disjoint(frameE, frameUpost)"]
model_gv("Mgv5-cond-strengthened", GV5, E_NOTHROW)
model_gv("N10gv5-cond-observable-e", drop(GV5, "\\disjoint(frameE, relevant)"), E_NOTHROW)
model_gv("N12gv5-cond-Upost-reads-e-effects", drop(GV5, "\\disjoint(frameE, footprintUpost)"), E_NOTHROW)
model_gv("N13gv5-cond-e-may-throw", GV5, E_THROWS)
print("round 5 ok")
