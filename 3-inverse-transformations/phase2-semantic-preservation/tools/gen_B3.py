"""B3: conditional control-flow restructuring.
 B3-main (guard substitution with relocation of the computation; Case 8 / document example):
   before:  i = f;  if (P(i)) { A } else { B }
   after :  if (Q) { i = f; A } else { B }
   API contract (the applicability condition): Q evaluates to P(value of f) in the same state.
 B3-case1 (Case 1: merged empty-checks re-split, with re-evaluated conditions p, v):
   before:  if (p) { r = v; } else if (v) { r = false; } else { REST }
   after :  if (p && v) { r = true; } else if (p || v) { r = false; } else { REST }"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
F_ = lambda: expr("f", "int", "frameF", "footprintF", "throwsExcF(\\value(footprintF))", ensures="\\result == fVal(\\value(footprintF))")
P_ = expr("p", "boolean", "\\nothing", "i", "false", ensures="(boolean) \\result <==> pP(i)")
def Q_(contract=True, pure=False):
    return expr("q", "boolean", "\\nothing" if pure else "frameQ", "footprintQ", "false",
                ensures="(boolean) \\result <==> pP(fVal(\\value(footprintF)))" if contract else None)
A = stmt("A", "frameA", "i, footprintA", "throwsExcA(i, \\value(footprintA))", "returnsA(i, \\value(footprintA))", indent="    ")
def B(rd="footprintB"):
    return stmt("B", "frameB", rd, "throwsExcB(\\value(footprintB))", "returnsB(\\value(footprintB))", indent="    ")
LOCS = ["frameF", "footprintF", "frameQ", "footprintQ", "frameA", "footprintA", "frameB", "footprintB"]
PREDS = [("pP", 1), ("throwsExcF", 1), ("throwsExcA", 2), ("returnsA", 2), ("throwsExcB", 1), ("returnsB", 1)]
FUNCS = [("fVal", "int", ["any"])]
FSTAB = ["\\disjoint(frameF, footprintF)"]   # f does not change its own inputs: its contract refers to its post-state
LOCAL = FSTAB + ["\\disjoint(i, frameF)", "\\disjoint(i, footprintF)", "\\disjoint(i, frameQ)", "\\disjoint(i, footprintQ)"]
SCOPE = ["\\disjoint(i, relevant)", "\\disjoint(i, footprintB)"]
FRELOC = ["\\disjoint(frameF, relevant)", "\\disjoint(frameF, footprintB)"]
QEFF = ["\\disjoint(frameQ, relevant)", "\\disjoint(frameQ, footprintF)", "\\disjoint(frameQ, footprintA)", "\\disjoint(frameQ, footprintB)"]
ALL = LOCAL + SCOPE + FRELOC + QEFF
PRE_EXC = "(\\forall any fp; (throwsExcF(fp) ==> pP(fVal(fp))))"
def b3(name, kind, title, why, expect, drop=(), add=(), pre=PRE_EXC, contract=True, brd="footprintB", qpure=True):
    p1 = f"i = {F_()};\nif ({P_}) {{\n    {A}\n}} else {{\n    {B(brd)}\n}}"
    p2 = f"if ({Q_(contract, qpure)}) {{\n    i = {F_()};\n    {A}\n}} else {{\n    {B(brd)}\n}}"
    k = [c for c in ALL if c not in drop and not (qpure and "frameQ" in c)] + list(add)
    path = model(f"{D}/B3/{name}.aer", p1, p2, k, LOCS, PREDS, FUNCS, pvars=[("int", "i", False)], pre=pre)
    reg(path, "B3", kind, title, why, expect)
b3("B3-main", "main", "B3 main theorem: guard substitution with relocation of the guarded computation",
   "contract Q <=> P(f); f's effects unobservable on the else path; f throws only where the guard holds; Q side-effect-unobservable, non-throwing, does not change f's or A's/B's inputs; i dead outside the then-branch", "CLOSED")
b3("B3-N1-contract-broken", "neg", "Q is not equivalent to P(f) (e.g. contains(\"::\") vs lastIndexOf(':') >= 0)", "Q has no contract", "OPEN", contract=False)
b3("B3-N2-f-throws-on-else-path", "neg", "f may throw where the guard is false", "precondition linking f's exceptions to the guard removed", "OPEN", pre="")
b3("B3-N3-f-effects-observable", "neg", "f has observable side effects (skipped on the else path after the transformation)", "drops f-relocation unobservability", "OPEN", drop=FRELOC)
b3("B3-W-Q-effects-unobservable", "variant", "Weaker: the new guard Q may have side effects, as long as they are unobservable and do not affect f, A, B",
   "Q writes frameQ with frameQ disjoint from relevant and from the footprints of f, A, B", "?", qpure=False)
b3("B3-N4-Q-effect-observable", "neg", "the new guard Q has an observable side effect", "drops \\disjoint(frameQ, relevant)", "OPEN", drop=["\\disjoint(frameQ, relevant)"], qpure=False)
b3("B3-N5-Q-changes-f-inputs", "neg", "evaluating Q changes f's inputs", "drops \\disjoint(frameQ, footprintF)", "OPEN", drop=["\\disjoint(frameQ, footprintF)"], qpure=False)
b3("B3-N6-i-used-on-else-path", "neg", "i is still read on the else path (or after the if)", "B reads i", "OPEN", drop=["\\disjoint(i, footprintB)"], brd="i, footprintB")

# ---- Case 1 shape ----
p = expr("p", "boolean", "frameP", "footprintP", "throwsExcP(\\value(footprintP))")
v = expr("v", "boolean", "frameV", "footprintV", "throwsExcV(\\value(footprintV))")
REST = stmt("REST", "frameR", "footprintR", "throwsExcR(\\value(footprintR))", "returnsR(\\value(footprintR))", indent="        ")
L1 = ["frameP", "footprintP", "frameV", "footprintV", "frameR", "footprintR"]
P1 = [("throwsExcP", 1), ("throwsExcV", 1), ("throwsExcR", 1), ("returnsR", 1)]
C1L = ["\\disjoint(r, frameP)", "\\disjoint(r, frameV)", "\\disjoint(r, footprintP)", "\\disjoint(r, footprintV)"]
C1S = ["\\disjoint(frameP, footprintP)", "\\disjoint(frameV, footprintV)", "\\disjoint(frameP, footprintV)", "\\disjoint(frameV, footprintP)"]
C1U = ["\\disjoint(frameP, relevant)", "\\disjoint(frameV, relevant)", "\\disjoint(frameP, footprintR)", "\\disjoint(frameV, footprintR)"]
pS = expr("p", "boolean", "\\nothing", "footprintP", "throwsExcP(\\value(footprintP))")
vS = expr("v", "boolean", "\\nothing", "footprintV", "throwsExcV(\\value(footprintV))")
def c1(name, kind, title, why, expect, drop=(), p=p, v=v):
    p1 = f"if ({p}) {{\n    r = {v};\n}} else {{\n    if ({v}) {{\n        r = false;\n    }} else {{\n        {REST}\n    }}\n}}"
    p2 = f"if ({p} && {v}) {{\n    r = true;\n}} else {{\n    if ({p} || {v}) {{\n        r = false;\n    }} else {{\n        {REST}\n    }}\n}}"
    k = [c for c in C1L + C1S + C1U if c not in drop]
    path = model(f"{D}/B3/{name}.aer", p1, p2, k, L1, P1, pvars=[("boolean", "r", True)])
    reg(path, "B3", kind, title, why, expect)
c1("B3-case1-main", "main", "Case 1 shape: merged empty-checks split back into isEmpty(p) && isEmpty(v) / isEmpty(p) || isEmpty(v)",
   "p and v are re-evaluated: they must not change their own or each other's inputs, and their effects must be unobservable; p, v may throw", "CLOSED")
c1("B3-case1-N1-p-effect-observable", "neg", "p has an observable side effect (now evaluated twice)", "drops \\disjoint(frameP, relevant)", "OPEN", drop=["\\disjoint(frameP, relevant)"])
c1("B3-case1-N2-v-changes-p-inputs", "neg", "evaluating v changes p's inputs (p is re-evaluated after v)", "drops \\disjoint(frameV, footprintP)", "OPEN", drop=["\\disjoint(frameV, footprintP)"])
c1("B3-case1-S-side-effect-free", "variant", "Case 1 shape with side-effect-free conditions p, v (may read the heap and throw)",
   "p, v assignable \\nothing", "CLOSED", p=pS, v=vS)
save_meta(D, "B3")
