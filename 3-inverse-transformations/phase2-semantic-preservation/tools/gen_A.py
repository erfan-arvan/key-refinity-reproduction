"""A-family: re-evaluation of a defining expression.
   A2  repeated evaluation introduction  v = e; if (C) { A; h = v; B }   ->  v = e; if (C) { A; h = e; B }
   A1  local variable elimination        v = e; g = v; if (C) {A; h = v; B} -> g = e; if (C) {A; h = e; B}
   A3  expression-to-variable subst.     x = e; Mid; g = e; Post         ->  x = e; Mid; g = x; Post
"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]

E = expr("e", "int", "frameE", "footprintE", "throwsExcE(\\value(footprintE))")
# side-effect-free variant of e (assignable \\nothing); it may still read the heap and throw
EP = expr("e", "int", "\\nothing", "footprintE", "throwsExcE(\\value(footprintE))")
def C(rd):  return expr("c", "boolean", "frameC", f"{rd}, footprintC", f"throwsExcC({rd}, \\value(footprintC))")
def A(rd):  return stmt("A", "frameA", f"{rd}, footprintA", f"throwsExcA({rd}, \\value(footprintA))", f"returnsA({rd}, \\value(footprintA))", indent="    ")
def B(rd):  return stmt("B", "frameB", f"{rd}, footprintB", f"throwsExcB({rd}, \\value(footprintB))", f"returnsB({rd}, \\value(footprintB))", indent="    ")
ELS = stmt("Els", "frameEl", "footprintEl", "throwsExcEl(\\value(footprintEl))", "returnsEl(\\value(footprintEl))", indent="    ")
LOCS = ["frameE", "footprintE", "frameC", "footprintC", "frameA", "footprintA", "frameB", "footprintB", "frameEl", "footprintEl"]
PREDS = [("throwsExcE", 1), ("throwsExcC", 2), ("throwsExcA", 2), ("returnsA", 2), ("throwsExcB", 2), ("returnsB", 2), ("throwsExcEl", 1), ("returnsEl", 1)]

# ---------------- A2 ----------------
def a2(name, kind, title, why, expect, drop=(), add=(), E=E):
    p1 = f"v = {E};\nif ({C('v')}) {{\n    {A('v')}\n    h = v;\n    {B('h')}\n}} else {{\n    {ELS}\n}}"
    p2 = f"v = {E};\nif ({C('v')}) {{\n    {A('v')}\n    h = {E};\n    {B('h')}\n}} else {{\n    {ELS}\n}}"
    k = [c for c in A2_ALL if c not in drop] + list(add)
    path = model(f"{D}/A2/{name}.aer", p1, p2, k, LOCS, PREDS, pvars=[("int", "v", True), ("int", "h", True)])
    reg(path, "A2", kind, title, why, expect)

A2_LOCAL = ["\\disjoint(v, frameE)", "\\disjoint(v, footprintE)", "\\disjoint(h, frameE)", "\\disjoint(h, footprintE)",
            "\\disjoint(v, frameC)", "\\disjoint(h, frameC)", "\\disjoint(h, footprintC)",
            "\\disjoint(h, frameA)", "\\disjoint(h, footprintA)"]
A2_NOREASSIGN = ["\\disjoint(v, frameA)"]
A2_STAB = ["\\disjoint(frameE, footprintE)", "\\disjoint(frameC, footprintE)", "\\disjoint(frameA, footprintE)"]
A2_UNOBS = ["\\disjoint(frameE, relevant)", "\\disjoint(frameE, footprintB)"]
A2_IDEM = ["\\disjoint(frameE, frameC)", "\\disjoint(frameE, frameA)"]
A2_ALL = A2_LOCAL + A2_NOREASSIGN + A2_STAB + A2_UNOBS

a2("A2-main", "main", "A2 main theorem", "locals, no reassignment of v, stability of e's inputs, re-evaluation side effects unobservable; e, C, A, B may throw / return", "CLOSED")
a2("A2-W-idempotent-effects", "variant", "Weaker: e's side effects observable but idempotent (nothing else writes frameE between the evaluations)",
   "replaces 'unobservable effects' by 'C and A do not write frameE'", "?", drop=A2_UNOBS, add=A2_IDEM)
a2("A2-N1-e-writes-own-footprint", "neg", "e modifies its own inputs (e.g. it.next(), counter.incrementAndGet(), a call that allocates)",
   "drops \\disjoint(frameE, footprintE)", "OPEN", drop=["\\disjoint(frameE, footprintE)"])
a2("A2-N2-A-writes-e-footprint", "neg", "code between the evaluations changes e's inputs (e.g. map.put(k, ...), or another thread)",
   "drops \\disjoint(frameA, footprintE)", "OPEN", drop=["\\disjoint(frameA, footprintE)"])
a2("A2-N3-guard-writes-e-footprint", "neg", "the guard changes e's inputs", "drops \\disjoint(frameC, footprintE)", "OPEN", drop=["\\disjoint(frameC, footprintE)"])
a2("A2-N4-e-effects-observable", "neg", "e's side effects are observable and may be clobbered (no unobservability, no idempotence condition)",
   "drops \\disjoint(frameE, relevant) and \\disjoint(frameE, footprintB)", "OPEN", drop=A2_UNOBS)
a2("A2-N5-A-reassigns-v", "neg", "the local v is reassigned between the check and the use", "drops \\disjoint(v, frameA)", "OPEN", drop=A2_NOREASSIGN)

# ---------------- A1 ----------------
def a1(name, kind, title, why, expect, drop=(), add=(), E=E, breads="h"):
    p1 = f"v = {E};\ng = v;\nif ({C('g')}) {{\n    {A('g')}\n    h = v;\n    {B(breads)}\n}} else {{\n    {ELS}\n}}"
    p2 = f"g = {E};\nif ({C('g')}) {{\n    {A('g')}\n    h = {E};\n    {B(breads)}\n}} else {{\n    {ELS}\n}}"
    k = [c for c in A1_ALL if c not in drop] + list(add)
    path = model(f"{D}/A1/{name}.aer", p1, p2, k, LOCS, PREDS,
                 pvars=[("int", "v", False), ("int", "g", True), ("int", "h", True)])
    reg(path, "A1", kind, title, why, expect)

A1_LOCAL = ["\\disjoint(v, frameE)", "\\disjoint(v, footprintE)", "\\disjoint(g, frameE)", "\\disjoint(g, footprintE)",
            "\\disjoint(h, frameE)", "\\disjoint(h, footprintE)",
            "\\disjoint(v, frameC)", "\\disjoint(g, frameC)", "\\disjoint(h, frameC)", "\\disjoint(h, footprintC)",
            "\\disjoint(g, frameA)", "\\disjoint(h, frameA)", "\\disjoint(h, footprintA)"]
A1_DEAD = ["\\disjoint(v, relevant)", "\\disjoint(v, footprintC)", "\\disjoint(v, footprintA)", "\\disjoint(v, footprintB)", "\\disjoint(v, frameA)", "\\disjoint(v, footprintEl)"]
A1_ALL = A1_LOCAL + A1_DEAD + A2_STAB + A2_UNOBS
a1("A1-main", "main", "A1 main theorem", "every occurrence of v replaced (v dead), stability of e's inputs, re-evaluation effects unobservable", "CLOSED")
a1("A1-W-idempotent-effects", "variant", "Weaker: e's side effects observable but idempotent", "replaces unobservability by 'C and A do not write frameE'",
   "?", drop=A2_UNOBS, add=A2_IDEM)
a1("A1-N1-e-writes-own-footprint", "neg", "e modifies its own inputs", "drops \\disjoint(frameE, footprintE)", "OPEN", drop=["\\disjoint(frameE, footprintE)"])
a1("A1-N2-A-writes-e-footprint", "neg", "receiver/arguments change between the evaluations (other code or another thread)",
   "drops \\disjoint(frameA, footprintE)", "OPEN", drop=["\\disjoint(frameA, footprintE)"])
a1("A1-N3-e-effects-observable", "neg", "e's side effects observable", "drops unobservability", "OPEN", drop=A2_UNOBS)
a1("A1-N4-v-still-read-later", "neg", "an occurrence of v is left (B still reads v) but its definition is removed",
   "drops \\disjoint(v, footprintB)", "OPEN", drop=["\\disjoint(v, footprintB)"], breads="h, v")

# ---------------- A3 ----------------
MID = stmt("Mid", "frameMid", "x, footprintMid", "throwsExcMid(x, \\value(footprintMid))", "returnsMid(x, \\value(footprintMid))")
POST = stmt("Post", "framePost", "g, x, footprintPost", "throwsExcPost(g, \\value(footprintPost))", "returnsPost(g, \\value(footprintPost))")
L3 = ["frameE", "footprintE", "frameMid", "footprintMid", "framePost", "footprintPost"]
P3 = [("throwsExcE", 1), ("throwsExcMid", 2), ("returnsMid", 2), ("throwsExcPost", 2), ("returnsPost", 2)]
A3_LOCAL = ["\\disjoint(x, frameE)", "\\disjoint(x, footprintE)", "\\disjoint(g, frameE)", "\\disjoint(g, footprintE)",
            "\\disjoint(g, frameMid)", "\\disjoint(g, footprintMid)"]
A3_NOREASSIGN = ["\\disjoint(x, frameMid)"]
A3_STAB = ["\\disjoint(frameE, footprintE)", "\\disjoint(frameMid, footprintE)"]
A3_UNOBS = ["\\disjoint(frameE, relevant)", "\\disjoint(frameE, footprintPost)"]
A3_ALL = A3_LOCAL + A3_NOREASSIGN + A3_STAB + A3_UNOBS
def a3(name, kind, title, why, expect, drop=(), add=(), E=E):
    p1 = f"x = {E};\n{MID}\ng = {E};\n{POST}"
    p2 = f"x = {E};\n{MID}\ng = x;\n{POST}"
    k = [c for c in A3_ALL if c not in drop] + list(add)
    path = model(f"{D}/A3/{name}.aer", p1, p2, k, L3, P3, pvars=[("int", "x", True), ("int", "g", True)])
    reg(path, "A3", kind, title, why, expect)
a3("A3-main", "main", "A3 main theorem (stored value reused at a later check; Case 14 shape)",
   "x not reassigned, Mid does not change e's inputs, e does not change its own inputs, effects of the removed evaluation unobservable", "CLOSED")
a3("A3-W-idempotent-effects", "variant", "Weaker: effects of the removed evaluation observable but idempotent", "replaces unobservability by \\disjoint(frameE, frameMid)",
   "?", drop=A3_UNOBS, add=["\\disjoint(frameE, frameMid)"])
a3("A3-N1-Mid-reassigns-x", "neg", "the stored local is reassigned in between (e.g. hostLen = ...)", "drops \\disjoint(x, frameMid)", "OPEN", drop=A3_NOREASSIGN)
a3("A3-N2-Mid-writes-e-footprint", "neg", "the receiver or arguments change in between (e.g. host = other; list.add(...))",
   "drops \\disjoint(frameMid, footprintE)", "OPEN", drop=["\\disjoint(frameMid, footprintE)"])
a3("A3-N3-e-writes-own-footprint", "neg", "e modifies its own inputs", "drops \\disjoint(frameE, footprintE)", "OPEN", drop=["\\disjoint(frameE, footprintE)"])
a3("A3-N4-e-effects-observable", "neg", "the removed evaluation had observable side effects", "drops unobservability", "OPEN", drop=A3_UNOBS)
# trivial extract-variable variant
pv = [("int", "len", False), ("int", "g", True)]
path = model(f"{D}/A3/A3-fresh-local-at-use.aer", f"g = {E};\n{POST.replace('g, x, ', 'g, ')}", f"len = {E};\ng = len;\n{POST.replace('g, x, ', 'g, ')}",
      ["\\disjoint(len, relevant)", "\\disjoint(len, frameE)", "\\disjoint(len, footprintE)", "\\disjoint(len, footprintPost)",
       "\\disjoint(g, frameE)", "\\disjoint(g, footprintE)"], ["frameE", "footprintE", "framePost", "footprintPost"],
      [("throwsExcE", 1), ("throwsExcPost", 2), ("returnsPost", 2)], pvars=pv)
reg(path, "A3", "variant", "A3 with a fresh local introduced right at the use (doc example: int len = s.length(); if (len > 1) ...)",
    "len fresh and dead elsewhere; no other condition", "CLOSED")

# ---- stronger-assumption variants: e has no side effects at all (assignable \nothing) ----
a2("A2-S-side-effect-free", "variant", "Stronger assumption: e is side-effect free (may read the heap and throw)",
   "e assignable \\nothing; C and A do not change e's inputs; v not reassigned", "CLOSED", E=EP)
a1("A1-S-side-effect-free", "variant", "Stronger assumption: e is side-effect free (may read the heap and throw)",
   "e assignable \\nothing; C and A do not change e's inputs; v dead", "CLOSED", E=EP)
a3("A3-S-side-effect-free", "variant", "Stronger assumption: e is side-effect free (may read the heap and throw)",
   "e assignable \\nothing; Mid does not change e's inputs; x not reassigned", "CLOSED", E=EP)
save_meta(D, "A")
