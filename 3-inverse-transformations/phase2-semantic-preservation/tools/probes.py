import sys; sys.path.insert(0, '.')
from p2lib import *
D = sys.argv[1]
E = expr("e", "int", "frameE", "footprintE", "throwsExcE(\\value(footprintE))")
LOC = ["frameE", "footprintE"]
PV = [("int", "h", True), ("int", "x", True)]
# P-a: two evaluations of the same abstract expression in one program
model(f"{D}/Pa-reeval-det.aer", f"x = {E};\nh = x;", f"x = {E};\nh = {E};",
      ["\\disjoint(frameE, footprintE)", "\\disjoint(x, footprintE)", "\\disjoint(h, footprintE)",
       "\\disjoint(x, frameE)", "\\disjoint(h, frameE)"], LOC, [("throwsExcE", 1)], pvars=PV)
model(f"{D}/Pa-neg-e-writes-own-fp.aer", f"x = {E};\nh = x;", f"x = {E};\nh = {E};",
      ["\\disjoint(x, footprintE)", "\\disjoint(h, footprintE)",
       "\\disjoint(x, frameE)", "\\disjoint(h, frameE)"], LOC, [("throwsExcE", 1)], pvars=PV)
# P-b: concrete NPE in both programs; default vs. structural exception comparison
pb = [("int[]", "a", False), ("int", "r", True)]
model(f"{D}/Pb1-npe-default-post.aer", "r = a.length;", "r = a.length;", pvars=pb, relevant=False)
POSTX = ("\\result_1[0] == \\result_2[0] && \\result_1[2] == \\result_2[2] && "
         "((Object)\\result_1[1] == null <==> (Object)\\result_2[1] == null) && "
         "((Object)\\result_1[1] != null ==> \\typeof((Object)\\result_1[1]) == \\typeof((Object)\\result_2[1]))")
model(f"{D}/Pb2-npe-structural-post.aer", "r = a.length;", "r = a.length;", pvars=pb, relevant=False, post=POSTX)
model(f"{D}/Pb3-neg-structural-post.aer", "r = a.length;", "r = 0;", pvars=pb, relevant=False, post=POSTX)
# P-c: abstract expression inside a helper method in the method-level context
EB = lambda v: expr("E", "boolean", "frameE", f"{v}, footprintE", f"throwsExcE(\\value({v}), \\value(footprintE))")
ctx = f"""private static boolean helper(String s) {{
    boolean res = {EB('s')};
    return res;
}}"""
model(f"{D}/Pc-helper-abstract-expr.aer", f"b = {EB('s')};", "b = helper(s);",
      ["\\disjoint(b, frameE)", "\\disjoint(b, footprintE)", "\\disjoint(s, frameE)"],
      LOC, [("throwsExcE", 2)], pvars=[("boolean", "b", True), ("java.lang.String", "s", False)], context=ctx)
# P-d: int semantics
for op, ok in [("==", 1), ("<", 0)]:
    model(f"{D}/Pd-sub-{'eq' if op=='==' else 'lt'}.aer", f"d = x - y;\nif (x {op} y) r = 1; else r = 2;",
          f"d = x - y;\nif (d {op} 0) r = 1; else r = 2;", pvars=[("int","x",False),("int","y",False),("int","d",True),("int","r",True)], relevant=False)
# P-e: enhanced for over an array
model(f"{D}/Pe-foreach.aer", "s = 0; for (int i = 0; i < a.length; i++) { s = s + a[i]; }",
      "s = 0; for (int v : a) { s = s + v; }", pvars=[("int[]","a",False),("int","s",True)], relevant=False)
