import sys; sys.path.insert(0, '.')
from p2lib import *
D = sys.argv[1]
pb = [("int[]", "a", False), ("int", "r", True)]
model(f"{D}/Pb4-npe-struct2.aer", "r = a.length;", "r = a.length;", pvars=pb, relevant=False, post=post_struct(1))
model(f"{D}/Pb5-neg-npe-vs-aioobe.aer", "r = a.length;", "r = a[a.length];", pvars=pb, relevant=False, post=post_struct(1))
model(f"{D}/Pb6-neg-npe-vs-none.aer", "r = a.length;", "if (a != null) r = a.length;", pvars=pb, relevant=False, post=post_struct(1))
for op in ["==", "<"]:
    n = 'eq' if op == '==' else 'lt'
    model(f"{D}/Pd2-sub-{n}.aer", f"d = x - y;\nif (x {op} y) r = 1; else r = 2;",
          f"d = x - y;\nif (d {op} 0) r = 1; else r = 2;", pvars=[("int","x",False),("int","y",False),("int","d",True),("int","r",True)],
          relevant=False, pre="\\dl_inInt(x) && \\dl_inInt(y)")
EB = lambda v: expr("E", "boolean", "frameE", f"{v}, footprintE", f"throwsExcE(\\value({v}), \\value(footprintE))")
ctx = f"""private static boolean helper(String s) {{
    boolean res;
    res = {EB('s')};
    return res;
}}"""
model(f"{D}/Pc2-helper-abstract-expr.aer", f"b = {EB('s')};", "b = helper(s);",
      ["\\disjoint(b, frameE)", "\\disjoint(b, footprintE)", "\\disjoint(s, frameE)"],
      ["frameE", "footprintE"], [("throwsExcE", 2)], pvars=[("boolean", "b", True), ("java.lang.String", "s", False)], context=ctx)
