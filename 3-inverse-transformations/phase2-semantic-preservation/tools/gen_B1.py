"""B1: indirect predicate substitution.   d = x - y; if (x OP y) P else Q   ->   d = x - y; if (d OP 0) P else Q
Java int semantics (intRules:javaSemantics). x, y are the operand values (locals); their initial values are int-range."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
P = stmt("P", "frameP", "d, footprintP", "throwsExcP(d, \\value(footprintP))", "returnsP(d, \\value(footprintP))", indent="    ")
Q = stmt("Q", "frameQ", "d, footprintQ", "throwsExcQ(d, \\value(footprintQ))", "returnsQ(d, \\value(footprintQ))", indent="    ")
LOCS = ["frameP", "footprintP", "frameQ", "footprintQ"]
PREDS = [("throwsExcP", 2), ("returnsP", 2), ("throwsExcQ", 2), ("returnsQ", 2)]
K = ["\\disjoint(d, frameP)", "\\disjoint(d, frameQ)"]  # not needed for soundness; keeps d unmodified by P/Q? (no: same code both sides)
K = []
INT = "\\dl_inInt(x) && \\dl_inInt(y)"
OPS = {"eq": "==", "ne": "!=", "lt": "<", "le": "<=", "gt": ">", "ge": ">="}
CONDS = {"all-int": ("", "no precondition beyond x, y being ints"),
         "nonneg": (" && x >= 0 && y >= 0", "x >= 0 && y >= 0 (array lengths, sizes, string lengths)"),
         "no-overflow": (" && \\dl_inInt((\\bigint)x - (\\bigint)y)", "the mathematical difference x - y is representable as an int (exact condition)")}
for on, op in OPS.items():
    for cn, (pre, desc) in CONDS.items():
        if on in ("eq", "ne") and cn != "all-int": continue
        p1 = f"d = x - y;\nif (x {op} y) {{\n    {P}\n}} else {{\n    {Q}\n}}"
        p2 = f"d = x - y;\nif (d {op} 0) {{\n    {P}\n}} else {{\n    {Q}\n}}"
        name = f"B1-{on}-{cn}"
        path = model(f"{D}/B1/{name}.aer", p1, p2, K, LOCS, PREDS,
                     pvars=[("int", "x", False), ("int", "y", False), ("int", "d", True)], pre=INT + pre)
        exp = "CLOSED" if (on in ("eq", "ne") or cn != "all-int") else "OPEN"
        kind = "main" if exp == "CLOSED" else "neg"
        reg(path, "B1", kind, f"x {op} y  vs  (x - y) {op} 0, precondition: {desc}", desc, exp)
# Case 9 shape: concrete arrays, a or b may be null (NullPointerException in both versions, compared by type)
for on, op in [("eq", "=="), ("gt", ">")]:
    p1 = f"d = a.length - b.length;\nif (a.length {op} b.length) {{\n    {P}\n}} else {{\n    {Q}\n}}"
    p2 = f"d = a.length - b.length;\nif (d {op} 0) {{\n    {P}\n}} else {{\n    {Q}\n}}"
    path = model(f"{D}/B1/B1-arrays-{on}.aer", p1, p2, K + ["a != null && b != null"], LOCS, PREDS,
                 pvars=[("int[]", "a", False), ("int[]", "b", False), ("int", "d", True)])
    reg(path, "B1", "main", f"Case 9 shape with arrays: a.length {op} b.length vs d {op} 0 (a, b non-null; if one is null both versions throw the same NullPointerException at the unchanged first statement)",
        "array lengths are non-negative and immutable; re-reading .length is stable", "CLOSED")
save_meta(D, "B1")
