"""D1: alternative API invocation (toArray).
 D1-case3 (Case 3; return value vs. the pre-allocated array):
   before:  n = size();  a = new Object[n];  Intf;  list = toArray(a);             out = list;
   after :  n = size();  a = new Object[n];  list = a;  Intf;  t = toArray(a);   out = list;
 D1-order (Case 13; array creation inlined into the call vs. a separate local; receiver given by an expression R):
   before:  rv = R;  n = size();  a = new Object[n];  r = toArray(a);   out = r;   (Java: receiver before arguments)
   after :  n = size();  a = new Object[n];  rv = R;  r = toArray(a);   out = r;
 Intf stands for whatever happens between size() and toArray: code in between, or interference by another thread at
 that point (sequentially consistent interleaving).
 KeY-AE cannot type abstract *expressions* of reference type, so toArray and R are abstract statements assigning their
 result variable (\\hasTo). Such a statement could assign its result and then throw, which a Java assignment
 x = call() cannot; the comparison therefore observes 'out', assigned only on normal completion, and not the local
 receiving the call result (a local is dead once an exception escapes)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
# size() is an abstract STATEMENT that must assign n (\\hasTo(n)); an int abstract expression next to `new Object[n]`
# crashes KeY-AE ("Type analysis for general expressions is currently not implemented").
# The collection's abstract size is modelled as a model-field-like local csz ([P] encoding): a heap footprint
# (szVal(\\value(footprintS))) cannot be shown unchanged by `new Object[n]`, because a rigid location set may contain
# the fresh array's locations, although a real collection's size cannot depend on an array that nothing references yet.
def S(contract=True):
    return stmt("size", "\\hasTo(n), frameS", "csz, footprintS", "false", "false",
                ensures="n == csz && n >= 0" if contract else "n >= 0")
def TA(res, contract=True):
    return stmt("toArray", f"\\hasTo({res}), frameTA", "a, csz, footprintTA", "throwsExcTA(\\value(footprintTA))", "false",
                ensures=f"(csz <= a.length ==> {res} == a)" if contract else None)
# [P] `new Object[n]` as an abstract statement: two separate symbolic runs allocate different fresh objects (KeY
# chooses an arbitrary fresh object in each), so references to the new array could never be shown equal across the
# two programs. Alloc assigns a (\\hasTo(a)) deterministically from n; Java cannot observe which fresh object it gets.
ALLOC = stmt("Alloc", "\\hasTo(a), frameAl", "n, footprintAl", "false", "false", ensures="a != null && a.length == n")
def INTF(ens=None):
    return stmt("Intf", "frameI", "footprintI", "false", "false", ensures=ens)
LOCS = ["frameS", "footprintS", "frameTA", "footprintTA", "frameI", "footprintI", "frameAl", "footprintAl"]
PREDS = [("throwsExcTA", 1)]
FUNCS = []
PV = [("int", "csz", False), ("int", "n", False), ("java.lang.Object[]", "a", False), ("java.lang.Object", "list", False),
      ("java.lang.Object", "t", False), ("java.lang.Object", "out", True)]
LOCAL = ["\\disjoint(n, footprintS)", "\\disjoint(n, frameTA)", "\\disjoint(n, frameI)", "\\disjoint(a, frameS)", "\\disjoint(a, frameTA)",
         "\\disjoint(a, frameI)", "\\disjoint(list, frameTA)", "\\disjoint(list, frameI)", "\\disjoint(t, frameI)",
         "\\disjoint(out, frameS)", "\\disjoint(out, frameTA)", "\\disjoint(out, frameI)",
         "\\disjoint(list, relevant)", "\\disjoint(t, relevant)", "\\disjoint(n, relevant)", "\\disjoint(a, relevant)",
         "\\disjoint(csz, relevant)", "\\disjoint(n, csz)"]
# [J] the method's own locals (list, t, out, n, a) are not read by the abstract code (size(), Intf, toArray read the
# collection, not the caller's locals; toArray reads a only through its argument)
LOCAL += [f"\\disjoint({v}, {fp})" for v in ("list", "t", "out") for fp in ("footprintS", "footprintI", "footprintTA")] + \
         [f"\\disjoint({v}, {fp})" for v in ("n", "a") for fp in ("footprintI", "footprintTA")] + \
         ["\\disjoint(list, frameS)", "\\disjoint(t, frameS)", "\\disjoint(t, frameTA)"] + \
         [f"\\disjoint({v}, frameAl)" for v in ("n", "csz", "list", "t", "out")] + \
         [f"\\disjoint({v}, footprintAl)" for v in ("list", "t", "out", "a")]
STAB = ["\\disjoint(csz, frameS)", "\\disjoint(csz, frameTA)"]
NOGROW = ["\\disjoint(csz, frameI)"]
ALL = LOCAL + STAB + NOGROW
def d3(name, kind, title, why, expect, drop=(), add=(), contract=True, intf=None, scontract=True):
    p1 = f"{S(scontract)}\n{ALLOC}\n{INTF(intf)}\n{TA('list', contract)}\nout = list;"
    p2 = f"{S(scontract)}\n{ALLOC}\nlist = a;\n{INTF(intf)}\n{TA('t', contract)}\nout = list;"
    k = [c for c in ALL if c not in drop] + list(add)
    path = model(f"{D}/D1/{name}.aer", p1, p2, k, LOCS, PREDS, FUNCS, pvars=PV)
    reg(path, "D1", kind, title, why, expect)
d3("D1-case3-main", "main", "toArray(new T[size()]) result vs. the pre-allocated array (Case 3)",
   "Collection contract: size() >= 0 and toArray(a) returns a when the collection fits; size() and toArray do not change the collection; nothing in between (code or other threads) changes it", "CLOSED")
d3("D1-case3-W-may-shrink", "variant", "Weaker: the collection may change in between, as long as it does not grow beyond the allocated length",
   "Intf may write the collection's size but ensures csz <= n", "CLOSED", drop=NOGROW, intf="csz <= n")
d3("D1-case3-N1-no-toArray-contract", "neg", "a collection whose toArray(a) does not return a although it fits (contract violated)",
   "toArray has no contract", "OPEN", contract=False)
d3("D1-case3-N2-collection-grows", "neg", "the collection grows between size() and toArray (another thread, or code in between)",
   "drops \\disjoint(csz, frameI)", "OPEN", drop=NOGROW)
d3("D1-case3-N3-size-changes-collection", "neg", "size() does not report the size the collection has afterwards (e.g. size() itself adds elements)",
   "size() contract weakened to n >= 0 and size() may write csz", "OPEN", drop=["\\disjoint(csz, frameS)"], scontract=False)
# ---- D1-order ----
R = stmt("recv", "\\hasTo(rv), frameR", "footprintR", "throwsExcR(\\value(footprintR))", "false")
S2 = stmt("size", "\\hasTo(n), frameS", "footprintS", "throwsExcS(\\value(footprintS))", "false", ensures="n >= 0")
TA2 = stmt("toArray", "\\hasTo(r), frameTA", "rv, a, footprintTA", "throwsExcTA(\\value(footprintTA))", "false")
L2 = ["frameR", "footprintR", "frameS", "footprintS", "frameTA", "footprintTA", "frameAl", "footprintAl"]
P2 = [("throwsExcR", 1), ("throwsExcS", 1), ("throwsExcTA", 1)]
PV2 = [("java.lang.Object", "rv", False), ("int", "n", False), ("java.lang.Object[]", "a", False), ("java.lang.Object", "r", False),
       ("java.lang.Object", "out", True)]
OL = ["\\disjoint(rv, frameS)", "\\disjoint(rv, footprintS)", "\\disjoint(rv, frameTA)", "\\disjoint(rv, relevant)", "\\disjoint(rv, footprintR)",
      "\\disjoint(n, frameR)", "\\disjoint(n, footprintR)", "\\disjoint(n, footprintS)", "\\disjoint(n, frameTA)", "\\disjoint(n, relevant)",
      "\\disjoint(a, frameR)", "\\disjoint(a, footprintR)", "\\disjoint(a, frameS)", "\\disjoint(a, frameTA)", "\\disjoint(a, relevant)",
      "\\disjoint(r, frameR)", "\\disjoint(r, frameS)", "\\disjoint(r, relevant)", "\\disjoint(r, footprintTA)",
      "\\disjoint(out, frameR)", "\\disjoint(out, frameS)", "\\disjoint(out, frameTA)",
      "\\disjoint(out, footprintR)", "\\disjoint(out, footprintS)", "\\disjoint(out, footprintTA)", "\\disjoint(r, footprintR)",
      "\\disjoint(r, footprintS)", "\\disjoint(r, frameR)", "\\disjoint(n, footprintTA)", "\\disjoint(a, footprintTA)",
      "\\disjoint(rv, footprintTA)", "\\disjoint(a, footprintS)", "\\disjoint(r, footprintAl)", "\\disjoint(a, footprintAl)",
      "\\disjoint(r, footprintTA)"]
# [A] R and the allocation do not interfere (R does not read the new array, which only the local a references;
# the allocation does not change what R reads or writes)
FRESH = ["\\disjoint(frameR, footprintAl)", "\\disjoint(frameAl, footprintR)", "\\disjoint(frameAl, frameR)",
         "\\disjoint(rv, frameAl)", "\\disjoint(rv, footprintAl)", "\\disjoint(r, frameAl)", "\\disjoint(out, frameAl)",
         "\\disjoint(n, frameAl)"]
ONI = FRESH + ["\\disjoint(frameR, footprintS)", "\\disjoint(frameS, footprintR)", "\\disjoint(frameR, frameS)"]
OEX = ["\\mutex(throwsExcR(\\value(footprintR)), throwsExcS(\\value(footprintS)))"]
# Main theorem: size() is side-effect free and does not throw (Collection.size() on the evaluated receiver, [A]);
# the allocation changes no existing location ([J]; OutOfMemoryError not modelled). R may throw and have effects.
S2P = stmt("size", "\\hasTo(n)", "footprintS", "false", "false", ensures="n >= 0")
S2T = stmt("size", "\\hasTo(n)", "footprintS", "throwsExcS(\\value(footprintS))", "false", ensures="n >= 0")
S2E = stmt("size", "\\hasTo(n), frameS", "footprintS", "false", "false", ensures="n >= 0")
ALLOC2 = stmt("Alloc", "\\hasTo(a)", "n, footprintAl", "false", "false", ensures="a != null && a.length == n")
def dord(name, kind, title, why, expect, drop=(), s=S2P):
    p1 = f"{R}\n{s}\n{ALLOC2}\n{TA2}\nout = r;"
    p2 = f"{s}\n{ALLOC2}\n{R}\n{TA2}\nout = r;"
    k = [c for c in OL + ONI + OEX if c not in drop]
    path = model(f"{D}/D1/{name}.aer", p1, p2, k, L2, P2, pvars=PV2)
    reg(path, "D1", kind, title, why, expect)
dord("D1-order-main", "main", "Array argument created inline vs. in a separate statement before the call (Case 13), receiver given by an expression R",
     "size() is side-effect free and does not throw, and its result is >= 0 (Collection contract); R does not change size()'s inputs; R may throw and have side effects. If R is a local variable (Cases 3, 13) the R conditions hold trivially",
     "CLOSED")
dord("D1-order-N1-R-changes-size-inputs", "neg", "evaluating the receiver expression changes what size() reads (e.g. getSet() refills the set)",
     "drops \\disjoint(frameR, footprintS)", "OPEN", drop=["\\disjoint(frameR, footprintS)"])
dord("D1-order-N2-both-may-throw", "neg", "receiver expression and size() may both throw (different exception first)", "size() may throw; drops the \\mutex",
     "OPEN", drop=OEX, s=S2T)
dord("D1-order-N3-size-throws-after-R-effect", "neg", "size() may throw (e.g. NullPointerException on a null collection) and R has an observable side effect",
     "size() may throw (R and size() still never both throw)", "OPEN", s=S2T)
dord("D1-order-N4-size-effect-R-throws", "neg", "size() has an observable side effect and R may throw",
     "size() writes frameS", "OPEN", s=S2E)
save_meta(D, "D1")
