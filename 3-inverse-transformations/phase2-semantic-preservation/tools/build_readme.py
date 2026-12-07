"""Builds README.md for the Phase 2 experiment from: models/*/*.aer (exact sources), models/meta-*.json,
models/*/results.tsv (KeY runs), cex/Phase2Cex-output.txt (Java counterexamples), tools/readme/*.md (prose)."""
import os, re, json, html, glob, sys
R = sys.argv[1]                      # package root
M = os.path.join(R, "models")
meta = {}
for f in glob.glob(os.path.join(M, "meta-*.json")):
    for e in json.load(open(f)): meta[e["file"][:-4]] = e
res = {}
for f in glob.glob(os.path.join(M, "*", "results.tsv")):
    for line in open(f):
        if "\t" not in line: continue
        n, r = line.rstrip("\n").split("\t", 1)
        res[n] = r                                    # last run wins
cex = {}
cur = None
for line in open(os.path.join(R, "cex", "Phase2Cex-output.txt")):
    m = re.match(r"^(\S.*?)\s{2,}(DIFFERENT|same)$", line.rstrip())
    if m: cur = m.group(1); cex[cur] = {"verdict": m.group(2), "lines": []}
    elif cur and line.startswith("    "): cex[cur]["lines"].append(line.strip())
CEXMAP = {"A1-N1-e-writes-own-footprint": "A2-N1-e-writes-own-footprint", "A1-N2-A-writes-e-footprint": "A2-N2-A-writes-e-footprint",
          "A1-N3-e-effects-observable": "A2-N4-e-effects-observable",
          "C1-step-N1-counter-observed-body-throws": "C1-N1-counter-observed-body-throws",
          "C1-step-N2-body-writes-array-variable": "C1-N2-body-writes-array-variable",
          "C1-step-N3-body-writes-counter": "C1-N3-body-writes-counter",
          "C2-step-N1-length-odd": "C2-N1-length-odd", "C2-step-N2-size-mismatch": "C2-N2-size-mismatch",
          "C2-step-N4-body-reassigns-b": "C2-N4-body-reassigns-b",
          "C2-step-arith-N1-length-odd": "C2-N1-length-odd", "C2-step-arith-N2-size-mismatch": "C2-N2-size-mismatch",
          "C2-step-arith-N4-body-reassigns-b": "C2-N4-body-reassigns-b"}
def cex_for(name):
    k = CEXMAP.get(name, name)
    hits = [c for c in cex if c == k or c.startswith(k + " ")]
    return hits
def keyres(name):
    r = res.get(name)
    if r is None: return None, "not run"
    if r.startswith("CRASH"):
        return "CRASH", ("TIMEOUT (no result within the time limit)" if r.strip() == "CRASH/TIMEOUT:" else r)
    st = "CLOSED" if "CLOSED" in r else "OPEN"
    nodes = re.search(r"NODES\s+(\d+)", r); goals = re.search(r"OPEN GOALS (\d+)", r); t = re.search(r"TIME ([\d.]+)s", r)
    return st, f"{st}, {nodes.group(1)} nodes, {goals.group(1)} open goals, {t.group(1)} s"
def verdict(name):
    e = meta[name]; st, _ = keyres(name)
    if st == "CLOSED" and "IgnoringOF" in res.get(name, ""):
        return "**PROVED** with mathematical integers; faithful to Java ints by the exhaustive check `cex/C2ArithLemma.java`"
    if st == "CLOSED": return "**PROVED**"
    hits = [c for c in cex_for(name) if cex[c]["verdict"] == "DIFFERENT"]
    if st in (None, "CRASH"):
        if hits: return "**DISPROVED** (Java counterexample; no completed KeY run)"
        return "UNKNOWN (no completed run)"
    if hits: return "**DISPROVED** (KeY open; Java counterexample)"
    if e["kind"] == "neg": return "NOT PROVED (KeY open; no concrete counterexample)"
    return "UNKNOWN / NOT PROVED (KeY leaves open goals)"
def programs(name):
    p = glob.glob(os.path.join(M, "*", name + ".aer"))[0]
    t = open(p).read()
    one = html.unescape(re.search(r"<programOne>(.*?)</programOne>", t, re.S).group(1))
    two = html.unescape(re.search(r"<programTwo>(.*?)</programTwo>", t, re.S).group(1))
    ctx = html.unescape(re.search(r"<methodLevelContext>(.*?)</methodLevelContext>", t, re.S).group(1))
    pre = html.unescape(re.search(r'preCondition="(.*?)"', t, re.S).group(1))
    post = html.unescape(re.search(r'postCondition="(.*?)"', t, re.S).group(1))
    return one, two, ctx, pre, post, os.path.relpath(p, R)
def side(name):
    one, two, ctx, pre, post, rel = programs(name)
    def pre_(s): return "<pre>" + html.escape(s) + "</pre>"
    out = [f"Exact source: [`{rel}`]({rel}) (the file KeY was run on).\n",
           "<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>",
           f"<tr><td valign=\"top\">{pre_(one)}</td><td valign=\"top\">{pre_(two)}</td></tr></table>\n",
           f"- Relational precondition: `{pre or '(none)'}`", f"- Relational postcondition: `{post}`"]
    if ctx.strip(): out.append("- Method-level context (helper methods available to both programs):\n\n```java\n" + ctx + "\n```")
    return "\n".join(out) + "\n"
def results(cat):
    rows = ["| Model | Kind | What it states / removes | KeY result | Verdict |", "|---|---|---|---|---|"]
    order = {"main": 0, "variant": 1, "neg": 2}
    for n, e in sorted(((n, e) for n, e in meta.items() if e["cat"] == cat), key=lambda x: (order.get(x[1]["kind"], 3), x[0])):
        _, txt = keyres(n)
        title = e['title'].replace("|", "\\|")
        rows.append(f"| `{n}` | {e['kind']} | {title} | {txt} | {verdict(n)} |")
    return "\n".join(rows) + "\n"
def cexs(cat):
    out = []
    for n, e in sorted(meta.items()):
        if e["cat"] != cat or e["kind"] != "neg": continue
        for c in cex_for(n):
            out.append(f"- `{c}` ({cex[c]['verdict']}): " + " / ".join(cex[c]["lines"]))
    return "\n".join(out) + "\n" if out else "(no counterexample for this category)\n"
def fill(text):
    text = re.sub(r"\{\{SIDE:([^}]+)\}\}", lambda m: side(m.group(1)), text)
    text = re.sub(r"\{\{RESULTS:([^}]+)\}\}", lambda m: results(m.group(1)), text)
    text = re.sub(r"\{\{CEX:([^}]+)\}\}", lambda m: cexs(m.group(1)), text)
    text = re.sub(r"\{\{KEY:([^}]+)\}\}", lambda m: keyres(m.group(1))[1], text)
    ap = os.path.join(R, "cex", "C2ArithLemma-output.txt")
    text = text.replace("{{ARITH}}", open(ap).read().strip() if os.path.exists(ap) else "not run")
    return text
parts = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "readme", "*.md")))
open(os.path.join(R, "README.md"), "w").write("\n".join(fill(open(p).read()) for p in parts))
print("README written;", len(meta), "models,", len(res), "results,", len(cex), "counterexamples")
