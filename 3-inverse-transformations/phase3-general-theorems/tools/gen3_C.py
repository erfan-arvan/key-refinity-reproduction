"""Phase 3, C1 / C2 whole-loop relational models (no iteration-step decomposition).
Technique (functional loop encoding, as in REFINITY's bundled loop models): the loop body is one abstract statement
Body; just before it a ghost snapshot oldB := \\value(frameB) is taken (abstract statement GhostSetter), and Body's
normal completion is pinned by  \\value(frameB) == stepF(oldB, <inputs>)  (Body is deterministic in its inputs and
its own state; nothing else is assumed). st(k), the body state after k iterations, is defined by primitive recursion
over stepF in the ae_constraint; both loops get the invariant \\value(frameB) == st(<iterations so far>).
Body may throw in any iteration (exceptional_behavior requires throwsB(...)); each invariant records that no earlier
iteration threw (a consequence of the loop semantics, not an assumption), which lets KeY match the iteration in which
the two loops throw. The observed state is \\value(frameB)
(the location set frameB is the relevant set), the exception, and the variables marked observed.
All arithmetic in the specifications is \\bigint (mathematical); the programs run with Java int semantics."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
GDECL = "//@ ghost \\seq oldB;\n\n"
def GHOST(ind):
    return stmt("GhostSetter", "\\hasTo(oldB)", "frameB", "false", "false", brk="false", cont="false",
                ensures="oldB == \\value(frameB)", indent=ind)
def BODY(ind, inputs, exc=True, extra=""):
    return stmt("Body", "frameB", f"{inputs}, oldB, frameB, footprintB",
                f"throwsB(oldB, {inputs})" if exc else "false", "false", brk="false", cont="false",
                ensures=f"\\value(frameB) == stepF(oldB, {inputs}){extra}", indent=ind)
META_C = []

# ---------------- C1: indexed loop  ->  for-each loop with an independent counter ----------------
# before: for (i = 0; i < a.length; i++) { x = a[i]; j = i;   Body(j, x) }
# after : i = 0; for (Object e : a)      { x = e;    j = i++; Body(j, x) }
# (x and j are the element and index values the body uses; in the source the body contains a[i] / e and i / i++.)
C1_LOC = ["\\disjoint(frameB, i)", "\\disjoint(frameB, j)", "\\disjoint(frameB, x)", "\\disjoint(frameB, oldB)", "\\disjoint(frameB, a)",
          "\\disjoint(footprintB, i)", "\\disjoint(footprintB, j)", "\\disjoint(footprintB, x)", "\\disjoint(footprintB, oldB)",
          "\\disjoint(frameB, footprintB)"]
C1_SRC = ["\\disjoint(frameB, a[*])"]
def c1(name, kind, title, why, expect, drop=(), exc=True, obs_i=False, elems=False):
    ind = "    "
    if elems:  # body may write the array elements: their contents are a function of the body state (elemF)
        inv_e = " && (\\forall int q; 0 <= q && q < a.length ==> a[q] == elemF(\\value(frameB), q))"
        st_def = "(\\forall int q; 0 <= q && q < a.length ==> st((\\bigint)q + 1) == stepF(st(q), q, elemF(st(q), q)))"
        init = "(\\forall int q; 0 <= q && q < a.length ==> a[q] == elemF(\\value(frameB), q))"
        extra = " && (\\forall int q; 0 <= q && q < a.length ==> a[q] == elemF(\\value(frameB), q))"
        nothrow = "(\\forall int q; 0 <= q && q < {c} ==> !throwsB(st(q), q, elemF(st(q), q)))"
        funcs = [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"]), ("elemF", "java.lang.Object", ["Seq", "int"])]
    else:
        inv_e = ""
        st_def = "(\\forall int q; 0 <= q && q < a.length ==> st((\\bigint)q + 1) == stepF(st(q), q, a[q]))"
        init = "true"
        extra = ""
        nothrow = "(\\forall int q; 0 <= q && q < {c} ==> !throwsB(st(q), q, a[q]))"
        funcs = [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"])]
    nt1 = " && " + nothrow.format(c="i")
    p1 = f"""/*@ loop_invariant 0 <= i && i <= a.length && \\value(frameB) == st(i){inv_e}{nt1};
  @ assignable frameB, x, j, oldB;
  @ decreases a.length - i;
  @*/
for (i = 0; i < a.length; i++) {{
    x = a[i];
    j = i;
    {GHOST(ind)}
    {BODY(ind, "j, x", exc, extra)}
}}"""
    p2 = f"""i = 0;
/*@ loop_invariant i == \\index && 0 <= i && i <= a.length && \\value(frameB) == st(i){inv_e}{nt1};
  @ assignable frameB, x, j, oldB, i;
  @ decreases a.length - \\index;
  @*/
for (Object e : a) {{
    x = e;
    j = i++;
    {GHOST(ind)}
    {BODY(ind, "j, x", exc, extra)}
}}"""
    cons_ = [c for c in C1_LOC + ([] if elems else C1_SRC) if c not in drop] + \
            [f"a != null && st(0) == \\value(frameB) && {init} && {st_def}"]
    path = model(f"{D}/C1/{name}.aer", p1, p2, cons_, [("frameB", True), "footprintB"], [("throwsB", 3)], funcs,
                 pvars=[("java.lang.Object[]", "a", False), ("int", "i", obs_i), ("int", "j", False), ("java.lang.Object", "x", False)],
                 relevant=False, prelude=GDECL)
    reg(path, "C1", kind, title, why, expect)

# ---------------- C2: direct index  <->  stride-2 index ----------------
# before: for (j = 0; j < b.length; j++) { k = j;      m = j << 1; Body(k, m) }
# after : for (i = 0; i < len; i += 2)  { k = i >>> 1; m = i;      Body(k, m) }
C2_LOC = ["\\disjoint(frameB, i)", "\\disjoint(frameB, j)", "\\disjoint(frameB, k)", "\\disjoint(frameB, m)", "\\disjoint(frameB, oldB)",
          "\\disjoint(frameB, len)", "\\disjoint(frameB, b)", "\\disjoint(frameB, footprintB)",
          "\\disjoint(footprintB, i)", "\\disjoint(footprintB, j)", "\\disjoint(footprintB, k)", "\\disjoint(footprintB, m)", "\\disjoint(footprintB, oldB)"]
L, BL = "(\\bigint)len", "(\\bigint)b.length"
C2_COND = {
  # weakest condition: both loops run the same number of iterations with the same (k, m) and i += 2 never wraps
  "weak": f"({L} == 2 * {BL} || ({L} == 2 * {BL} - 1 && len < 2147483647) || (len < 0 && b.length == 0))",
  "even": f"({L} == 2 * {BL})",                          # the document's condition: len >= 0, even, b.length == len / 2
  "N-floor-odd": f"({L} == 2 * {BL} + 1)",               # b = new byte[len / 2] with odd len (Case 15 allocation, odd input)
  "N-max-odd": f"({L} == 2 * {BL} - 1)",                 # odd length up to Integer.MAX_VALUE: i += 2 can wrap
  "N-mismatch": f"({L} == 2 * {BL} + 2)",
}
def c2(name, kind, title, why, expect, cond="weak", drop=()):
    ind = "    "
    st_def = "(\\forall int q; 0 <= q && q < b.length ==> st((\\bigint)q + 1) == stepF(st(q), q, 2 * (\\bigint)q))"
    nt = "(\\forall int q; 0 <= q && q < {c} ==> !throwsB(st(q), q, 2 * (\\bigint)q))"
    p1 = f"""/*@ loop_invariant 0 <= j && j <= b.length && \\value(frameB) == st(j) && {nt.format(c="j")};
  @ assignable frameB, k, m, oldB;
  @ decreases b.length - j;
  @*/
for (j = 0; j < b.length; j++) {{
    k = j;
    m = j << 1;
    {GHOST(ind)}
    {BODY(ind, "k, m")}
}}"""
    p2 = f"""/*@ loop_invariant 0 <= i && i % 2 == 0 && (\\bigint)i <= 2 * (\\bigint)b.length && \\value(frameB) == st(i / 2)
  @   && ((\\bigint)i < 2 * (\\bigint)b.length ==> (\\bigint)i < (\\bigint)len) && {nt.format(c="i / 2")};
  @ assignable frameB, k, m, oldB;
  @ decreases 2 * (\\bigint)b.length - (\\bigint)i;
  @*/
for (i = 0; i < len; i += 2) {{
    k = i >>> 1;
    m = i;
    {GHOST(ind)}
    {BODY(ind, "k, m")}
}}"""
    if cond.startswith("N-"):   # negatives: no invariant can hold, use a trivially true one so that KeY reaches the comparison
        p2 = p2.replace("&& ((\\bigint)i < 2 * (\\bigint)b.length ==> (\\bigint)i < (\\bigint)len)", "")
    kk = [c for c in C2_LOC if c not in drop] + [f"b != null && st(0) == \\value(frameB) && {C2_COND[cond]} && {st_def}"]
    path = model(f"{D}/C2/{name}.aer", p1, p2, kk, [("frameB", True), "footprintB"], [("throwsB", 3)],
                 [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"])],
                 pvars=[("byte[]", "b", False), ("int", "len", False), ("int", "i", False), ("int", "j", False),
                        ("int", "k", False), ("int", "m", False)], relevant=False, prelude=GDECL)
    reg(path, "C2", kind, title, why, expect)


# ---------------- version 2 (quantifier-free invariants) ----------------
# The loop invariants of the first encoding contained quantified, heap-reading facts (no earlier iteration threw);
# KeY instantiated them at many indices and timed out (exp/cw-*, exp/cwdiag). Version 2 moves every quantifier into the
# precondition and uses two DEFINITIONAL constants, which exist for every concrete execution, so they add no assumption:
#   el(q)  the value of a[q] in the initial state (C1; the body does not write the elements in this theorem);
#   nok    the index of the first iteration in which Body throws, or the number of iterations if none throws.
# Invariants are then quantifier-free: 0 <= i <= nok and \value(frameB) == st(i).
def c1v2(name, kind, title, why, expect, drop=(), obs_i=False):
    ind = "    "
    pre = ("a != null && st(0) == \\value(frameB) && 0 <= nok && nok <= a.length"
           " && (\\forall int q; 0 <= q && q < a.length ==> a[q] == el(q))"
           " && (\\forall int q; 0 <= q && q < a.length ==> st((\\bigint)q + 1) == stepF(st(q), q, el(q)))"
           " && (\\forall int q; 0 <= q && q < nok ==> !throwsB(st(q), q, el(q)))"
           " && (nok < a.length ==> throwsB(st(nok), nok, el(nok)))")
    p1 = f"""/*@ loop_invariant 0 <= i && i <= nok && \\value(frameB) == st(i);
  @ assignable frameB, x, j, oldB;
  @ decreases a.length - i;
  @*/
for (i = 0; i < a.length; i++) {{
    x = a[i];
    j = i;
    {GHOST(ind)}
    {BODY(ind, "j, x")}
}}"""
    p2 = f"""i = 0;
/*@ loop_invariant i == \\index && 0 <= i && i <= nok && \\value(frameB) == st(i);
  @ assignable frameB, x, j, oldB, i;
  @ decreases a.length - \\index;
  @*/
for (Object e : a) {{
    x = e;
    j = i++;
    {GHOST(ind)}
    {BODY(ind, "j, x")}
}}"""
    loc = C1_LOC + C1_SRC + ["\\disjoint(frameB, nok)", "\\disjoint(footprintB, nok)"]
    cons_ = [c for c in loc if c not in drop] + [pre]
    path = model(f"{D}/C1/{name}.aer", p1, p2, cons_, [("frameB", True), "footprintB"], [("throwsB", 3)],
                 [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"]), ("el", "java.lang.Object", ["int"])],
                 pvars=[("java.lang.Object[]", "a", False), ("int", "i", obs_i), ("int", "j", False), ("java.lang.Object", "x", False),
                        ("int", "nok", False)], relevant=False, prelude=GDECL)
    reg(path, "C1", kind, title, why, expect)

def c2v2(name, kind, title, why, expect, cond="weak", drop=()):
    ind = "    "
    pre = (f"b != null && st(0) == \\value(frameB) && {C2_COND[cond]} && 0 <= nok && nok <= b.length"
           " && (\\forall int q; 0 <= q && q < b.length ==> st((\\bigint)q + 1) == stepF(st(q), q, 2 * (\\bigint)q))"
           " && (\\forall int q; 0 <= q && q < nok ==> !throwsB(st(q), q, 2 * (\\bigint)q))"
           " && (nok < b.length ==> throwsB(st(nok), nok, 2 * (\\bigint)nok))")
    p1 = f"""/*@ loop_invariant 0 <= j && j <= nok && \\value(frameB) == st(j);
  @ assignable frameB, k, m, oldB;
  @ decreases b.length - j;
  @*/
for (j = 0; j < b.length; j++) {{
    k = j;
    m = j << 1;
    {GHOST(ind)}
    {BODY(ind, "k, m")}
}}"""
    inv2 = "0 <= i && i % 2 == 0 && i / 2 <= nok && \\value(frameB) == st(i / 2)"
    if not cond.startswith("N-"):
        inv2 += "\n  @   && ((\\bigint)i < 2 * (\\bigint)b.length ==> (\\bigint)i < (\\bigint)len)"
    p2 = f"""/*@ loop_invariant {inv2};
  @ assignable frameB, k, m, oldB;
  @ decreases 2 * (\\bigint)b.length - (\\bigint)i;
  @*/
for (i = 0; i < len; i += 2) {{
    k = i >>> 1;
    m = i;
    {GHOST(ind)}
    {BODY(ind, "k, m")}
}}"""
    loc = C2_LOC + ["\\disjoint(frameB, nok)", "\\disjoint(footprintB, nok)"]
    kk = [c for c in loc if c not in drop] + [pre]
    path = model(f"{D}/C2/{name}.aer", p1, p2, kk, [("frameB", True), "footprintB"], [("throwsB", 3)],
                 [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"])],
                 pvars=[("byte[]", "b", False), ("int", "len", False), ("int", "i", False), ("int", "j", False),
                        ("int", "k", False), ("int", "m", False), ("int", "nok", False)], relevant=False, prelude=GDECL)
    reg(path, "C2", kind, title, why, expect)

if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "v2"
    if which in ("v1", "c1"):
        c1("C1W-main-src-unmodified", "main", "C1 whole loop: indexed loop vs for-each + counter; body does not write the array elements",
           "body may throw, may write anything except i, j, x, a and the elements of a; counter dead after the loop", "CLOSED")
        c1("C1W-main-src-written", "main", "C1 whole loop: indexed loop vs for-each + counter; body may also write the array elements",
           "body may throw, may write anything except the locals i, j, x, a; counter dead after the loop", "CLOSED", elems=True)
    if which in ("v1", "c2"):
        c2("C2W-main-weak", "main", "C2 whole loop under the weakest condition (same iteration count, no wrap of i += 2)",
           "len == 2*b.length, or len == 2*b.length - 1 < MAX_VALUE, or (len < 0 and b.length == 0); body does not assign i, j, k, m, len, b", "CLOSED")
    if which == "v2":
        c1v2("C1-main", "main", "C1 whole loops: indexed loop vs for-each loop with an independent counter (b[i] = f(a[i]) vs b[i++] = f(e))",
             "body may throw in any iteration and may write anything except the locals i, j, x, a and the elements of a; counter dead after the loop", "CLOSED")
        c2v2("C2-main-weak", "main", "C2 whole loops: direct index j (j << 1) vs stride-2 index i (i >>> 1), weakest iteration condition",
             "len == 2*b.length, or len == 2*b.length - 1 with len < Integer.MAX_VALUE, or len < 0 and b.length == 0; body may throw and write anything except i, j, k, m, len, b", "CLOSED")
    if which == "v2neg":
        c2v2("C2-main-even", "variant", "C2 whole loops under the document's condition (len >= 0, even, b.length == len / 2)",
             "len == 2*b.length (the first disjunct of the weak condition)", "CLOSED", cond="even")
        c1v2("C1-N1-counter-observed", "neg", "C1 whole loops with the counter compared after the loop",
             "counter i observed: differs after an exception (i++ ran before the body)", "OPEN", obs_i=True)
        c1v2("C1-N2-body-reassigns-array", "neg", "C1 whole loops; the body may reassign the array variable a",
             "drops \\disjoint(frameB, a)", "OPEN", drop=("\\disjoint(frameB, a)",))
        c1v2("C1-N3-body-writes-counter", "neg", "C1 whole loops; the body may assign the counter i",
             "drops \\disjoint(frameB, i)", "OPEN", drop=("\\disjoint(frameB, i)",))
        for c, t in (("N-floor-odd", "len == 2*b.length + 1"), ("N-max-odd", "len == 2*b.length - 1 without len < MAX_VALUE"),
                     ("N-mismatch", "len == 2*b.length + 2")):
            c2v2("C2-" + c, "neg", f"C2 whole loops with {t}", f"weak condition replaced by {t}", "OPEN", cond=c)
        c2v2("C2-N4-body-reassigns-b", "neg", "C2 whole loops; the body may reassign the array variable b",
             "drops \\disjoint(frameB, b)", "OPEN", drop=("\\disjoint(frameB, b)",))
    save_meta(D, "C3-" + which)
