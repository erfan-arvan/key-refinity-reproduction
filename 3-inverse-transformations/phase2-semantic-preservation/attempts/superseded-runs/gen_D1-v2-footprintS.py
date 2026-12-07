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
S = stmt("size", "\\hasTo(n), frameS", "footprintS", "false", "false", ensures="n == szVal(\\value(footprintS)) && n >= 0")
def TA(res, contract=True):
    return stmt("toArray", f"\\hasTo({res}), frameTA, a[*]", "a, footprintTA", "throwsExcTA(\\value(footprintTA))", "false",
                ensures=f"(szVal(\\value(footprintS)) <= a.length ==> {res} == a)" if contract else None)
def INTF(ens=None):
    return stmt("Intf", "frameI", "footprintI", "false", "false", ensures=ens)
LOCS = ["frameS", "footprintS", "frameTA", "footprintTA", "frameI", "footprintI"]
PREDS = [("throwsExcTA", 1)]
FUNCS = [("szVal", "int", ["any"])]
PV = [("int", "n", False), ("java.lang.Object[]", "a", False), ("java.lang.Object", "list", False), ("java.lang.Object", "t", False),
      ("java.lang.Object", "out", True)]
LOCAL = ["\\disjoint(n, footprintS)", "\\disjoint(n, frameTA)", "\\disjoint(n, frameI)", "\\disjoint(a, frameS)", "\\disjoint(a, frameTA)",
         "\\disjoint(a, frameI)", "\\disjoint(list, frameTA)", "\\disjoint(list, frameI)", "\\disjoint(t, frameI)",
         "\\disjoint(out, frameS)", "\\disjoint(out, frameTA)", "\\disjoint(out, frameI)",
         "\\disjoint(list, relevant)", "\\disjoint(t, relevant)", "\\disjoint(n, relevant)", "\\disjoint(a, relevant)"]
STAB = ["\\disjoint(frameS, footprintS)", "\\disjoint(frameTA, footprintS)"]
NOGROW = ["\\disjoint(frameI, footprintS)"]
ALL = LOCAL + STAB + NOGROW
def d3(name, kind, title, why, expect, drop=(), add=(), contract=True, intf=None):
    p1 = f"{S}\na = new Object[n];\n{INTF(intf)}\n{TA('list', contract)}\nout = list;"
    p2 = f"{S}\na = new Object[n];\nlist = a;\n{INTF(intf)}\n{TA('t', contract)}\nout = list;"
    k = [c for c in ALL if c not in drop] + list(add)
    path = model(f"{D}/D1/{name}.aer", p1, p2, k, LOCS, PREDS, FUNCS, pvars=PV)
    reg(path, "D1", kind, title, why, expect)
d3("D1-case3-main", "main", "toArray(new T[size()]) result vs. the pre-allocated array (Case 3)",
   "Collection contract: size() >= 0 and toArray(a) returns a when the collection fits; size() and toArray do not change the collection; nothing in between (code or other threads) changes it", "CLOSED")
d3("D1-case3-W-may-shrink", "variant", "Weaker: the collection may change in between, as long as it does not grow beyond the allocated length",
   "Intf may write the collection's state but ensures size() <= n", "CLOSED", drop=NOGROW, intf="szVal(\\value(footprintS)) <= n")
d3("D1-case3-N1-no-toArray-contract", "neg", "a collection whose toArray(a) does not return a although it fits (contract violated)",
   "toArray has no contract", "OPEN", contract=False)
d3("D1-case3-N2-collection-grows", "neg", "the collection grows between size() and toArray (another thread, or code in between)",
   "drops \\disjoint(frameI, footprintS)", "OPEN", drop=NOGROW)
d3("D1-case3-N3-size-changes-collection", "neg", "size() itself modifies the collection state it reports on", "drops \\disjoint(frameS, footprintS)",
   "OPEN", drop=["\\disjoint(frameS, footprintS)"])
# ---- D1-order ----
R = stmt("recv", "\\hasTo(rv), frameR", "footprintR", "throwsExcR(\\value(footprintR))", "false")
S2 = stmt("size", "\\hasTo(n), frameS", "footprintS", "throwsExcS(\\value(footprintS))", "false", ensures="n >= 0")
TA2 = stmt("toArray", "\\hasTo(r), frameTA, a[*]", "rv, a, footprintTA", "throwsExcTA(\\value(footprintTA))", "false")
L2 = ["frameR", "footprintR", "frameS", "footprintS", "frameTA", "footprintTA"]
P2 = [("throwsExcR", 1), ("throwsExcS", 1), ("throwsExcTA", 1)]
PV2 = [("java.lang.Object", "rv", False), ("int", "n", False), ("java.lang.Object[]", "a", False), ("java.lang.Object", "r", False),
       ("java.lang.Object", "out", True)]
OL = ["\\disjoint(rv, frameS)", "\\disjoint(rv, footprintS)", "\\disjoint(rv, frameTA)", "\\disjoint(rv, relevant)", "\\disjoint(rv, footprintR)",
      "\\disjoint(n, frameR)", "\\disjoint(n, footprintR)", "\\disjoint(n, footprintS)", "\\disjoint(n, frameTA)", "\\disjoint(n, relevant)",
      "\\disjoint(a, frameR)", "\\disjoint(a, footprintR)", "\\disjoint(a, frameS)", "\\disjoint(a, frameTA)", "\\disjoint(a, relevant)",
      "\\disjoint(r, frameR)", "\\disjoint(r, frameS)", "\\disjoint(r, relevant)", "\\disjoint(r, footprintTA)",
      "\\disjoint(out, frameR)", "\\disjoint(out, frameS)", "\\disjoint(out, frameTA)"]
ONI = ["\\disjoint(frameR, footprintS)", "\\disjoint(frameS, footprintR)", "\\disjoint(frameR, frameS)"]
OEX = ["\\mutex(throwsExcR(\\value(footprintR)), throwsExcS(\\value(footprintS)))"]
def dord(name, kind, title, why, expect, drop=()):
    p1 = f"{R}\n{S2}\na = new Object[n];\n{TA2}\nout = r;"
    p2 = f"{S2}\na = new Object[n];\n{R}\n{TA2}\nout = r;"
    k = [c for c in OL + ONI + OEX if c not in drop]
    path = model(f"{D}/D1/{name}.aer", p1, p2, k, L2, P2, pvars=PV2)
    reg(path, "D1", kind, title, why, expect)
dord("D1-order-main", "main", "Array argument created inline vs. in a separate statement before the call (Case 13), receiver given by an expression R",
     "R and size() do not interfere (frames/footprints disjoint) and cannot both throw; size() >= 0 (Collection contract). If R is a local variable (Cases 3, 13) all of this holds trivially",
     "CLOSED")
dord("D1-order-N1-R-changes-size-inputs", "neg", "evaluating the receiver expression changes what size() reads (e.g. getSet() refills the set)",
     "drops \\disjoint(frameR, footprintS)", "OPEN", drop=["\\disjoint(frameR, footprintS)"])
dord("D1-order-N2-both-may-throw", "neg", "receiver expression and size() may both throw (different exception first)", "drops the \\mutex", "OPEN", drop=OEX)
save_meta(D, "D1")
