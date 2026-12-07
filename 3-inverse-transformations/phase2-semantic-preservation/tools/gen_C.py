"""C1 / C2: loop restructurings, full-loop relational proofs.
The loop body is one abstract statement Body (the 'relevant operation', e.g. b[i] = convert(a[i])), which reads the
iteration's inputs (k: destination index, x or m: element / argument) and its own state frameB, and writes frameB.
Its effect is pinned by  \\value(frameB) == stepF(oldB, k, x)  where oldB is a ghost snapshot of \\value(frameB) taken
just before the body (GhostSetter, as in the bundled StrongestLoopInv model): the body is deterministic in its inputs,
nothing else is assumed about it. st(k) (uninterpreted) is the body state after k iterations of the ORIGINAL loop;
its definition is given as a precondition (primitive recursion over stepF, consistent for every stepF).
Observed: \\value(frameB) (marked as the relevant location set) and the loop counter where stated."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
GDECL = "//@ ghost \\seq oldB;\n\n"
def GHOST(ind):
    return stmt("GhostSetter", "\\hasTo(oldB)", "frameB", "false", "false", brk="false", cont="false",
                ensures="oldB == \\value(frameB)", indent=ind)
def BODY(ind, inputs, exc=True):
    return stmt("Body", "frameB", f"{inputs}, oldB, frameB, footprintB",
                f"throwsB(oldB, {inputs.replace(', ', ', ')})" if exc else "false", "false", brk="false", cont="false",
                ensures=f"\\value(frameB) == stepF(oldB, {inputs})", indent=ind)

# ---------------- C1 ----------------
C1_LOC = ["\\disjoint(frameB, i)", "\\disjoint(frameB, j)", "\\disjoint(frameB, x)", "\\disjoint(frameB, oldB)", "\\disjoint(frameB, a)",
          "\\disjoint(footprintB, i)", "\\disjoint(footprintB, j)", "\\disjoint(footprintB, x)", "\\disjoint(footprintB, oldB)", "\\disjoint(frameB, footprintB)"]
C1_SRC = ["\\disjoint(frameB, a[*])"]
C1_PRE = ("a != null && st(0) == \\value(frameB) && "
          "(\\forall int k; 0 <= k && k < a.length ==> st(k + 1) == stepF(st(k), k, a[k]))")
def c1(name, kind, title, why, expect, drop=(), exc=True, obs_i=False, before_body_writes_i=False):
    ind = "    "
    inv1 = "0 <= i && i <= a.length && \\value(frameB) == st(i)"
    p1 = f"""/*@ loop_invariant {inv1};
  @ assignable frameB, x, j, oldB;
  @ decreases a.length - i;
  @*/
for (i = 0; i < a.length; i++) {{
    x = a[i];
    j = i;
    {GHOST(ind)}
    {BODY(ind, "j, x", exc)}
}}"""
    inv2 = "i == \\index && 0 <= i && i <= a.length && \\value(frameB) == st(i)"
    p2 = f"""i = 0;
/*@ loop_invariant {inv2};
  @ assignable frameB, x, j, oldB, i;
  @ decreases a.length - \\index;
  @*/
for (Object e : a) {{
    x = e;
    j = i++;
    {GHOST(ind)}
    {BODY(ind, "j, x", exc)}
}}"""
    k = [c for c in C1_LOC + C1_SRC if c not in drop] + [C1_PRE]
    path = model(f"{D}/C1/{name}.aer", p1, p2, k, [("frameB", True), "footprintB"], [("throwsB", 3)],
                 [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"])],
                 pvars=[("java.lang.Object[]", "a", False), ("int", "i", obs_i), ("int", "j", False), ("java.lang.Object", "x", False)],
                 relevant=False, prelude=GDECL)
    reg(path, "C1", kind, title, why, expect)
c1("C1-main", "main", "C1: indexed loop vs. for-each loop with an independent counter (b[i] = f(a[i]) vs b[i++] = f(e))",
   "body may throw and have arbitrary effects on frameB; it does not assign the loop variables or the array variable a, and does not write a's elements; counter dead after the loop", "CLOSED")
c1("C1-counter-observed-normal", "variant", "C1 with the counter i observed after the loop, body never throws",
   "after normal completion both versions leave i == a.length", "CLOSED", exc=False, obs_i=True)
c1("C1-N1-counter-observed-body-throws", "neg", "counter i is used after the loop although the body may throw (i++ runs before the body in the for-each version)",
   "i observed, body may throw", "OPEN", obs_i=True)
c1("C1-N2-body-writes-array-variable", "neg", "the body reassigns the array variable a (the for-each loop keeps traversing the old array)",
   "drops \\disjoint(frameB, a)", "OPEN", drop=["\\disjoint(frameB, a)"])
c1("C1-N3-body-writes-counter", "neg", "the body assigns the loop counter", "drops \\disjoint(frameB, i)", "OPEN", drop=["\\disjoint(frameB, i)"])

# ---------------- C2 ----------------
C2_LOC = ["\\disjoint(frameB, i)", "\\disjoint(frameB, j)", "\\disjoint(frameB, k)", "\\disjoint(frameB, m)", "\\disjoint(frameB, oldB)",
          "\\disjoint(frameB, len)", "\\disjoint(frameB, b)", "\\disjoint(frameB, footprintB)",
          "\\disjoint(footprintB, i)", "\\disjoint(footprintB, j)", "\\disjoint(footprintB, k)", "\\disjoint(footprintB, m)", "\\disjoint(footprintB, oldB)"]
C2_DEF = "st(0) == \\value(frameB) && (\\forall int q; 0 <= q && q < b.length ==> st(q + 1) == stepF(st(q), q, q * 2))"
C2_PRE = {"nonneg": "len >= 0", "even": "len % 2 == 0", "size": "b.length == len / 2"}
def c2(name, kind, title, why, expect, drop_pre=(), drop=()):
    ind = "    "
    pre = " && ".join(["b != null", "\\dl_inInt(len)"] + [v for kk, v in C2_PRE.items() if kk not in drop_pre] + [C2_DEF])
    p1 = f"""/*@ loop_invariant 0 <= j && j <= b.length && \\value(frameB) == st(j);
  @ assignable frameB, k, m, oldB;
  @ decreases b.length - j;
  @*/
for (j = 0; j < b.length; j++) {{
    k = j;
    m = j << 1;
    {GHOST(ind)}
    {BODY(ind, "k, m")}
}}"""
    p2 = f"""/*@ loop_invariant 0 <= i && i <= len + 1 && i % 2 == 0 && \\value(frameB) == st(i / 2);
  @ assignable frameB, k, m, oldB;
  @ decreases len + 2 - i;
  @*/
for (i = 0; i < len; i += 2) {{
    k = i >>> 1;
    m = i;
    {GHOST(ind)}
    {BODY(ind, "k, m")}
}}"""
    kk = [c for c in C2_LOC if c not in drop] + [pre]
    path = model(f"{D}/C2/{name}.aer", p1, p2, kk, [("frameB", True), "footprintB"], [("throwsB", 3)],
                 [("st", "Seq", ["int"]), ("stepF", "Seq", ["any", "any", "any"])],
                 pvars=[("byte[]", "b", False), ("int", "len", False), ("int", "i", False), ("int", "j", False),
                        ("int", "k", False), ("int", "m", False)], relevant=False, prelude=GDECL)
    reg(path, "C2", kind, title, why, expect)
c2("C2-main", "main", "C2: direct index j over b (argument j << 1) vs stride-2 index i over length (index i >>> 1)",
   "length >= 0, length even, b.length == length / 2 (established by the method before the loop in Case 15); body does not assign i, j, b, length; Java int semantics", "CLOSED")
c2("C2-N1-length-odd", "neg", "length may be odd", "drops length % 2 == 0", "OPEN", drop_pre=("even",))
c2("C2-N2-size-mismatch", "neg", "b.length is not length / 2", "drops b.length == length / 2", "OPEN", drop_pre=("size",))
c2("C2-N3-length-negative", "neg", "length may be negative", "drops length >= 0", "OPEN", drop_pre=("nonneg",))
c2("C2-N4-body-reassigns-b", "neg", "the body reassigns the array variable b (the direct loop's bound changes)", "drops \\disjoint(frameB, b)", "OPEN", drop=["\\disjoint(frameB, b)"])
save_meta(D, "C")
