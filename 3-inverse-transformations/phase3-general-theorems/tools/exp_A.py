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


def a2(name, kind, title, why, expect, drop=(), add=(), E=E):
    p1 = f"v = {E};\nif ({C('v')}) {{\n    {A('v')}\n    h = v;\n    {B('h')}\n}} else {{\n    {ELS}\n}}"
    p2 = f"v = {E};\nif ({C('v')}) {{\n    {A('v')}\n    h = {E};\n    {B('h')}\n}} else {{\n    {ELS}\n}}"
    k = [c for c in A2_ALL if c not in drop] + list(add)
    path = model(f"{D}/{name}.aer", p1, p2, k, LOCS, PREDS, pvars=[("int", "v", True), ("int", "h", True)])
    reg(path, "A2", kind, title, why, expect)

A2_LOCAL = ["\\disjoint(v, frameE)", "\\disjoint(v, footprintE)", "\\disjoint(h, frameE)", "\\disjoint(h, footprintE)",
            "\\disjoint(v, frameC)", "\\disjoint(h, frameC)", "\\disjoint(h, footprintC)",
            "\\disjoint(h, frameA)", "\\disjoint(h, footprintA)"]
A2_NOREASSIGN = ["\\disjoint(v, frameA)"]
A2_STAB = ["\\disjoint(frameE, footprintE)", "\\disjoint(frameC, footprintE)", "\\disjoint(frameA, footprintE)"]
A2_UNOBS = ["\\disjoint(frameE, relevant)", "\\disjoint(frameE, footprintB)"]
A2_IDEM = ["\\disjoint(frameE, frameC)", "\\disjoint(frameE, frameA)"]
A2_ALL = A2_LOCAL + A2_NOREASSIGN + A2_STAB + A2_UNOBS


a2("X1-frameB", "probe", "A2-main + frameE # frameB", "", "?", add=["\\disjoint(frameE, frameB)"])
a2("X2-frameCA", "probe", "A2-main + frameE # frameC, frameA", "", "?", add=A2_IDEM)
a2("X3-allframes", "probe", "A2-main + frameE # frameB, frameC, frameA, frameEl", "", "?", add=A2_IDEM+["\\disjoint(frameE, frameB)", "\\disjoint(frameE, frameEl)"])
a2("X4-private", "probe", "frameE disjoint from all other frames and footprints", "", "?",
   add=A2_IDEM+["\\disjoint(frameE, frameB)", "\\disjoint(frameE, frameEl)", "\\disjoint(frameE, footprintC)", "\\disjoint(frameE, footprintA)", "\\disjoint(frameE, footprintEl)"])
save_meta(D, "Xa")
