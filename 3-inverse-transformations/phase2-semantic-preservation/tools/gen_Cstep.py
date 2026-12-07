"""C1 / C2 iteration-step lemmas (loop-free).
The full-loop models (gen_C.py) need loop invariants and are expensive. These models prove the inductive step of the
standard simulation argument instead: from ANY state in which the coupling invariant holds and the loop guard is true,
one iteration of the original loop and one iteration of the transformed loop end in the same exception or normal
completion, with equal heaps (the relevant location set is arbitrary) and equal values of the next guard, and they
re-establish the coupling. Together with the trivially equal initial states (i = j = 0) this gives equivalence of the
whole loops by induction on the number of iterations (pen-and-paper step, stated in the README).
The for-each loop is modelled by its JLS 14.14.2 expansion for arrays:
    T[] src = a; for (int q = 0; q < src.length; q++) { T e = src[q]; ... }"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
os.makedirs(f"{D}/C1", exist_ok=True); os.makedirs(f"{D}/C2", exist_ok=True)

def body(inputs, ind=""):
    return stmt("Body", "frameB", f"{inputs}, footprintB", f"throwsB({inputs}, \\value(footprintB))", "false",
                brk="false", cont="false", indent=ind)

# ---------------- C1 ----------------
E1, E2 = "((Object)\\result_1[1])", "((Object)\\result_2[1])"
def guarded_post(nobs):
    """Return value, exception and heap always equal; the observed loop variables equal after a normal step.
    After an exceptional step the loop is left and the counter is dead (it is a local of the loop's method)."""
    base = ["\\result_1[0] == \\result_2[0]", f"{E1} == {E2}", "\\result_1[2] == \\result_2[2]"]
    obs = " && ".join(f"\\result_1[{k}] == \\result_2[{k}]" for k in range(3, 3 + nobs))
    return " && ".join(base) + f" && ({E1} == null ==> ({obs}))"
C1_PV = [("int", "i", True), ("boolean", "cnd", True), ("java.lang.Object[]", "al", True),
         ("java.lang.Object[]", "a", False), ("java.lang.Object[]", "src", False), ("int", "q", False),
         ("int", "j", False), ("java.lang.Object", "x", False)]
C1_COUP = "a != null && src == a && q == i && 0 <= i && i < a.length"
C1_LOC = ["\\disjoint(frameB, i)", "\\disjoint(frameB, q)", "\\disjoint(frameB, j)", "\\disjoint(frameB, x)",
          "\\disjoint(frameB, cnd)", "\\disjoint(frameB, al)", "\\disjoint(frameB, src)",
          "\\disjoint(footprintB, i)", "\\disjoint(footprintB, q)", "\\disjoint(footprintB, cnd)", "\\disjoint(footprintB, al)",
          "\\disjoint(footprintB, src)", "\\disjoint(footprintB, j)", "\\disjoint(footprintB, x)",
          "\\disjoint(i, relevant)", "\\disjoint(q, relevant)", "\\disjoint(j, relevant)", "\\disjoint(x, relevant)",
          "\\disjoint(cnd, relevant)", "\\disjoint(al, relevant)", "\\disjoint(src, relevant)"]
C1_A = ["\\disjoint(frameB, a)"]
def c1(name, kind, title, why, expect, drop=(), post=None):
    p1 = f"""x = a[i];
j = i;
{body("j, x")}
i++;
cnd = i < a.length;
al = a;"""
    p2 = f"""x = src[q];
j = i++;
{body("j, x")}
q++;
cnd = q < src.length;
al = src;"""
    k = [c for c in C1_LOC + C1_A if c not in drop] + [C1_COUP]
    path = model(f"{D}/C1/{name}.aer", p1, p2, k, ["frameB", "footprintB"], [("throwsB", 3)], pvars=C1_PV,
                 post=post or guarded_post(3))
    reg(path, "C1", kind, title, why, expect)
c1("C1-step-main", "main", "C1 iteration-step lemma: one iteration of the indexed loop vs. one iteration of the for-each loop (JLS expansion)",
   "coupling: src == a, q == i, guard true; body may throw and write anything except the loop variables and the array variable a; counter dead after an exception", "CLOSED")
c1("C1-step-N1-counter-observed-body-throws", "neg", "step lemma with the counter compared also after an exception (i++ runs before the body in the for-each version)",
   "counter compared unconditionally", "OPEN", post="\\result_1==\\result_2")
c1("C1-step-N2-body-writes-array-variable", "neg", "step lemma where the body may reassign the array variable a", "drops \\disjoint(frameB, a)",
   "OPEN", drop=C1_A)
c1("C1-step-N3-body-writes-counter", "neg", "step lemma where the body may assign the counter i", "drops \\disjoint(frameB, i)",
   "OPEN", drop=["\\disjoint(frameB, i)"])

# ---------------- C2 ----------------
C2_PV = [("boolean", "cnd", True), ("int", "idx", True), ("byte[]", "b", False), ("int", "len", False),
         ("int", "i", False), ("int", "j", False), ("int", "k", False), ("int", "m", False)]
# coupling stated in mathematical (\\bigint) arithmetic: JML int arithmetic would itself be Java (overflowing) arithmetic
C2_COUP = {"main": "(\\bigint)len == 2 * (\\bigint)b.length", "odd": "(\\bigint)len == 2 * (\\bigint)b.length + 1",
           "mismatch": "(\\bigint)len == 2 * (\\bigint)b.length + 2"}
C2_BASE = "b != null && \\dl_inInt(len) && (\\bigint)i == 2 * (\\bigint)j && 0 <= j && j < b.length"
C2_LOC = ["\\disjoint(frameB, i)", "\\disjoint(frameB, j)", "\\disjoint(frameB, k)", "\\disjoint(frameB, m)",
          "\\disjoint(frameB, len)", "\\disjoint(frameB, cnd)", "\\disjoint(frameB, idx)",
          "\\disjoint(footprintB, i)", "\\disjoint(footprintB, j)", "\\disjoint(footprintB, cnd)", "\\disjoint(footprintB, idx)",
          "\\disjoint(footprintB, k)", "\\disjoint(footprintB, m)",
          "\\disjoint(i, relevant)", "\\disjoint(j, relevant)", "\\disjoint(k, relevant)", "\\disjoint(m, relevant)",
          "\\disjoint(cnd, relevant)", "\\disjoint(idx, relevant)", "\\disjoint(len, relevant)"]
C2_B = ["\\disjoint(frameB, b)"]
def c2(name, kind, title, why, expect, coup="main", drop=(), arith=False):
    sh, ush = ("j * 2", "i / 2") if arith else ("j << 1", "i >>> 1")
    p1 = f"""k = j;
m = {sh};
{body("k, m")}
j++;
cnd = j < b.length;
idx = {sh};"""
    p2 = f"""k = {ush};
m = i;
{body("k, m")}
i += 2;
cnd = i < len;
idx = i;"""
    k = [c for c in C2_LOC + C2_B if c not in drop] + [f"{C2_BASE} && {C2_COUP[coup]}"]
    path = model(f"{D}/C2/{name}.aer", p1, p2, k, ["frameB", "footprintB"], [("throwsB", 3)], pvars=C2_PV)
    reg(path, "C2", kind, title, why, expect)
c2("C2-step-main", "main", "C2 iteration-step lemma: one iteration with direct index j vs. one iteration with stride-2 index i",
   "coupling i == 2j, guard j < b.length true, len == 2 * b.length (length even, b.length == length / 2); body does not assign the loop variables, len or b; Java int semantics", "CLOSED")
c2("C2-step-N1-length-odd", "neg", "step lemma with odd length (len == 2 * b.length + 1)", "coupling with odd length", "OPEN", coup="odd")
c2("C2-step-N2-size-mismatch", "neg", "step lemma with b.length != length / 2 (len == 2 * b.length + 2)", "coupling with size mismatch", "OPEN", coup="mismatch")
c2("C2-step-N4-body-reassigns-b", "neg", "step lemma where the body may reassign the array variable b", "drops \\disjoint(frameB, b)", "OPEN", drop=C2_B)
# Arithmetic form: the index expressions written as j * 2 and i / 2. Run with mathematical integers (intRules
# arithmeticSemanticsIgnoringOF); the Java-int facts that make this faithful are checked exhaustively by
# cex/C2ArithLemma.java for every j the coupling allows.
c2("C2-step-arith-main", "main", "C2 step lemma, index arithmetic as j * 2 and i / 2, mathematical integers (with C2ArithLemma: the Java shifts compute the same values without overflow)",
   "as C2-step-main; arithmetic faithfulness discharged by the exhaustive Java check", "CLOSED", arith=True)
c2("C2-step-arith-N1-length-odd", "neg", "arithmetic-form step lemma with odd length", "coupling with odd length", "OPEN", coup="odd", arith=True)
c2("C2-step-arith-N2-size-mismatch", "neg", "arithmetic-form step lemma with b.length != length / 2", "coupling with size mismatch", "OPEN", coup="mismatch", arith=True)
c2("C2-step-arith-N4-body-reassigns-b", "neg", "arithmetic-form step lemma where the body may reassign b", "drops \\disjoint(frameB, b)", "OPEN", drop=C2_B, arith=True)
save_meta(D, "Cstep")
