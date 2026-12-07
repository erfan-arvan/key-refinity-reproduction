import sys; sys.path.insert(0, '.')
from p2lib import *
D = sys.argv[1]
E = expr("e", "int", "frameE", "footprintE", "throwsExcE(\\value(footprintE))")
LOC = ["frameE", "footprintE"]
PV = [("int", "h", True), ("int", "x", True)]
base = ["\\disjoint(frameE, footprintE)", "\\disjoint(x, footprintE)", "\\disjoint(h, footprintE)",
        "\\disjoint(x, frameE)", "\\disjoint(h, frameE)"]
model(f"{D}/Pa2-reeval-unobs.aer", f"x = {E};\nh = x;", f"x = {E};\nh = {E};",
      base + ["\\disjoint(frameE, relevant)"], LOC, [("throwsExcE", 1)], pvars=PV)
model(f"{D}/Pa3-reeval-nothing.aer", f"x = {E.replace('frameE','\\\\nothing',1)};\nh = x;", f"x = {E.replace('frameE','\\\\nothing',1)};\nh = {E.replace('frameE','\\\\nothing',1)};",
      ["\\disjoint(x, footprintE)", "\\disjoint(h, footprintE)"], LOC, [("throwsExcE", 1)], pvars=PV)
