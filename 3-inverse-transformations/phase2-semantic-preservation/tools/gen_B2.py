"""B2: method semantics encapsulation.
   before:  <inline computation E of b from s>;   if (b) T else F
   after :  b = helper(s);                          if (b) T else F
   with     private static boolean helper(String s) { boolean res = false; <the same computation E, writing res>; return res; }
E is an abstract statement (as in the bundled Extract Method model): it must assign its result variable (\\hasTo), may
read s and footprintE, may write frameE, and may throw (exception determined by its inputs)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2lib import *
D = sys.argv[1]
def E(res, name="E", frame="frameE", fp="footprintE", exc="throwsExcE"):
    return stmt(name, f"\\hasTo({res}), {frame}", f"s, {fp}", f"{exc}(s, \\value({fp}))", "false", indent="    ")
T = stmt("T", "frameT", "footprintT", "throwsExcT(\\value(footprintT))", "returnsT(\\value(footprintT))", indent="    ")
F = stmt("F", "frameF", "footprintF", "throwsExcF(\\value(footprintF))", "returnsF(\\value(footprintF))", indent="    ")
TAIL = f"if (b) {{\n    {T}\n}} else {{\n    {F}\n}}"
LOCS = ["frameE", "footprintE", "frameT", "footprintT", "frameF", "footprintF"]
PREDS = [("throwsExcE", 2), ("throwsExcT", 1), ("returnsT", 1), ("throwsExcF", 1), ("returnsF", 1)]
PV = [("java.lang.String", "s", False), ("boolean", "b", False)]
# b is a local: after an escaping exception it is dead, so it is not observed; T and F read it.
BASE = ["\\disjoint(b, relevant)", "\\disjoint(b, footprintE)", "\\disjoint(s, frameE)", "\\disjoint(b, frameT)", "\\disjoint(b, frameF)"]
# res is the helper's local. In Java the caller's code (T, F) cannot read or write it, but KeY keeps the callee local in the
# symbolic state after the call returns, so its separation from the caller's frames and footprints is stated explicitly [J].
RESLOC = ("\\disjoint(res, footprintT)", "\\disjoint(res, footprintF)", "\\disjoint(res, frameT)", "\\disjoint(res, frameF)")
def helper(body, extra_cons=("\\disjoint(res, relevant)", "\\disjoint(res, footprintE)", "\\disjoint(res, frameE)") + RESLOC):
    return f"""private static boolean helper(String s) {{
    boolean res = false;
    /*@ ae_constraint
      @   {" &&\n      @   ".join(extra_cons)};
      @*/
    {body}
    return res;
}}"""
def b2(name, kind, title, why, expect, before, ctx, cons=BASE, locs=LOCS, preds=PREDS):
    path = model(f"{D}/B2/{name}.aer", f"{before}\n{TAIL}", f"b = helper(s);\n{TAIL}", cons, locs, preds, pvars=PV, context=ctx)
    reg(path, "B2", kind, title, why, expect)

b2("B2-main", "main", "B2 main theorem: inline computation vs call of a non-overridable helper with the same body",
   "helper is private/static (no dynamic dispatch); argument is a local (evaluated once in both); helper body = the inline computation, including side effects and exceptions",
   "CLOSED", E("b"), helper(E("res")))
b2("B2-N1-helper-body-differs", "neg", "the helper computes something else (e.g. isNotBlank instead of isNotEmpty)",
   "helper body uses a different abstract computation E2", "OPEN", E("b"),
   helper(E("res", "E2", "frameE2", "footprintE2", "throwsExcE2"), ("\\disjoint(res, relevant)",) + RESLOC),
   locs=LOCS + ["frameE2", "footprintE2"], preds=PREDS + [("throwsExcE2", 2)])
X = stmt("X", "frameX", "footprintX", "false", "false", indent="    ")
b2("B2-N2-helper-extra-side-effect", "neg", "the helper has an additional side effect (logging, caching, statistics)",
   "helper body = E; X with X writing frameX (observable)", "OPEN", E("b"), helper(E("res") + "\n    " + X),
   locs=LOCS + ["frameX", "footprintX"])
b2("B2-N3-helper-swallows-exception", "neg", "the helper handles exceptions differently (e.g. null-safe helper vs. inline s.length())",
   "helper body = try { E } catch (Throwable t) { res = false; }", "OPEN", E("b"),
   helper("try {\n    " + E("res") + "\n    } catch (Throwable t) {\n        res = false;\n    }"))
# concrete instance: Case 11 / document example, with Dubbo's StringUtils implementation
CTX11 = """private static boolean isEmpty(String str) {
    return str == null || str.isEmpty();
}
private static boolean isNotEmpty(String str) {
    return !isEmpty(str);
}"""
path = model(f"{D}/B2/B2-case11-isNotEmpty-concrete.aer", f"b = s != null && !s.isEmpty();\n{TAIL}", f"b = isNotEmpty(s);\n{TAIL}",
             ["\\disjoint(b, frameT)", "\\disjoint(b, frameF)"], LOCS[2:], PREDS[1:], pvars=PV, context=CTX11)
reg(path, "B2", "main", "Concrete: s != null && !s.isEmpty()  vs  isNotEmpty(s) with Dubbo's StringUtils.isNotEmpty/isEmpty bodies",
    "concrete helper bodies (Dubbo StringUtils); String.isEmpty is a library call", "CLOSED")
save_meta(D, "B2")
