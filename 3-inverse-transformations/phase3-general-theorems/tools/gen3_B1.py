"""Phase 3, B1 (indirect predicate substitution), general operand computations.
Schema:  before  if (E1 OP E2) P else Q          after  int d = E1 - E2; if (d OP 0) P else Q
E1, E2 are arbitrary int-valued computations: they may read and write the heap (any locations, also each other's
inputs) and may throw. P, Q arbitrary statements (may throw / return). d is a fresh local.
[J] Java typing: an int-typed computation yields a value in int range (KeY-AE does not know this for abstract
expressions / \\hasTo-assigned locals, so it is stated as the ensures clause \\dl_inInt(...) of each operand).
The operands are evaluated into fresh temporaries t1, t2 first. For the ordering operators the hypothesis "E1 - E2 does not overflow" refers to the operand VALUES at the comparison,
so it is attached to E2's normal completion. The temporaries are exact (JLS 15.7.1/15.7.2: the left operand is evaluated
completely before the right one, both before the operator; this is the same in both programs).
(An earlier version used abstract expressions in place for == and != ; with the int-range ensures clause KeY-AE
crashes with 'Type analysis for general expressions is currently not implemented', see exp/.) Java int semantics."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
E1 = expr("e1", "int", "frame1", "footprint1", "throws1(\\value(footprint1))", ensures="\\dl_inInt(\\result)")
E2 = expr("e2", "int", "frame2", "footprint2", "throws2(\\value(footprint2))", ensures="\\dl_inInt(\\result)")
def S1(): return stmt("E1", "\\hasTo(t1), frame1", "footprint1", "throws1(\\value(footprint1))", "false", ensures="\\dl_inInt(t1)")
def S2(hyp): return stmt("E2", "\\hasTo(t2), frame2", "footprint2", "throws2(\\value(footprint2))", "false", ensures="\\dl_inInt(t2)" + (" && " + hyp if hyp else ""))
P = stmt("P", "frameP", "footprintP", "throwsP(\\value(footprintP))", "returnsP(\\value(footprintP))", indent="    ")
Q = stmt("Q", "frameQ", "footprintQ", "throwsQ(\\value(footprintQ))", "returnsQ(\\value(footprintQ))", indent="    ")
LOCS = ["frame1", "footprint1", "frame2", "footprint2", "frameP", "footprintP", "frameQ", "footprintQ"]
PREDS = [("throws1", 1), ("throws2", 1), ("throwsP", 1), ("returnsP", 1), ("throwsQ", 1), ("returnsQ", 1)]
def fresh(v):  # a fresh local is not part of any abstract location set [J]
    return [f"\\disjoint({v}, {l})" for l in ["relevant"] + LOCS]
OPS = {"eq": "==", "ne": "!=", "lt": "<", "le": "<=", "gt": ">", "ge": ">="}
NOOF = "\\dl_inInt((\\bigint)t1 - (\\bigint)t2)"
for on, op in OPS.items():
    conds = (("all-int", None),) if on in ("eq", "ne") else (("no-overflow", NOOF), ("unrestricted", None))
    for cn, hyp in conds:
        p1 = f"{S1()}\n{S2(hyp)}\nif (t1 {op} t2) {{\n    {P}\n}} else {{\n    {Q}\n}}"
        p2 = f"{S1()}\n{S2(hyp)}\nd = t1 - t2;\nif (d {op} 0) {{\n    {P}\n}} else {{\n    {Q}\n}}"
        name = f"B1G-{on}-{cn}"
        path = model(f"{D}/B1/{name}.aer", p1, p2, fresh("d") + fresh("t1") + fresh("t2"), LOCS, PREDS,
                     pvars=[("int", "t1", False), ("int", "t2", False), ("int", "d", False)])
        if on in ("eq", "ne"):
            reg(path, "B1", "main", f"B1 general, {op}: E1 {op} E2 vs d = E1 - E2; d {op} 0, arbitrary operand computations, all int values",
                "no condition beyond Java typing (operands may have any side effects and may throw)", "CLOSED")
        elif hyp:
            reg(path, "B1", "main", f"B1 general, {op}: E1 {op} E2 vs d = E1 - E2; d {op} 0, arbitrary operand computations, no overflow of the difference",
                "the mathematical difference of the operand values is an int", "CLOSED")
        else:
            reg(path, "B1", "neg", f"B1 general, {op}, without the no-overflow hypothesis", "drops the no-overflow hypothesis", "OPEN")
save_meta(D, "B1G")
