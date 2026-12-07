"""Builds REPORT.md of the Phase 3 study from: models/<dir>/*.aer (exact sources KeY was run on), models/meta-*.json,
models/<dir>/results.tsv (KeY runs; the last line per model is the reported run), lemmas/*/results.txt (KeY JML
proofs), cex/Phase2Cex-output.txt and cex/Phase3Cex-output.txt (Java executions), report/*.md (prose).
Placeholders in the prose:
  {{SIDE:model}}     before/after side by side + relational pre/postcondition
  {{FORMAL:model}}   all declarations of the model (location sets, predicates, functions, program variables)
  {{KEY:model}}      the reported KeY result of one model
  {{RESULTS:dir}}    result table of every model in models/<dir>
  {{CEX:dir}}        Java executions linked to the negative models in models/<dir>
  {{CEX:id;id;...}}  the listed Java executions
  {{LEMMA:dir}}      result table of lemmas/<dir>/results.txt
usage: build_report3.py <phase3 root> [output file]"""
import os, re, json, html, glob, sys

R = sys.argv[1]
OUTF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, "REPORT.md")
M = os.path.join(R, "models")

meta = {}
for f in sorted(glob.glob(os.path.join(M, "meta-*.json"))):
    for e in json.load(open(f)): meta[e["file"][:-4]] = e
where, res = {}, {}
for d in sorted(glob.glob(os.path.join(M, "*", ""))):
    dn = os.path.basename(os.path.dirname(d))
    for a in glob.glob(os.path.join(d, "*.aer")): where[os.path.basename(a)[:-4]] = dn
    rf = os.path.join(d, "results.tsv")
    if os.path.exists(rf):
        for line in open(rf):
            if "\t" in line:
                n, r = line.rstrip("\n").split("\t", 1)
                res[n] = r                                     # last run wins

cex = {}
def read_cex(path, phase):
    cur = None
    for line in open(path):
        s = line.rstrip()
        m2 = re.match(r"^(\S.*?)\s{2,}(DIFFERENT|same)$", s)            # Phase 2 format: id  VERDICT
        m3 = re.match(r"^(SAME|DIFFERENT)\s+(\S+)(.*)$", s)              # Phase 3 format: VERDICT id (description)
        if m2 and not line.startswith(" "):
            cur = m2.group(1).split(" ")[0]; cex[cur] = {"verdict": m2.group(2).upper(), "desc": m2.group(1), "lines": [], "src": phase}
        elif m3 and not line.startswith(" "):
            cur = m3.group(2).rstrip(":"); cex[cur] = {"verdict": m3.group(1), "desc": (m3.group(2) + m3.group(3)).strip(), "lines": [], "src": phase}
        elif cur and line.startswith("  "): cex[cur]["lines"].append(s.strip())
read_cex(os.path.join(R, "cex", "Phase2Cex-output.txt"), "cex/Phase2Cex.java")
read_cex(os.path.join(R, "cex", "Phase3Cex-output.txt"), "cex/Phase3Cex.java")

# negative model -> Java executions demonstrating it
CEXMAP = {
    "A1-N1-e-writes-own-footprint": ["A2-N1-e-writes-own-footprint"],
    "A1-N2-A-writes-e-footprint": ["A2-N2-A-writes-e-footprint"],
    "A1-N3-e-effects-observable": ["A2-N4-e-effects-observable"],
    "C1-step-N1-counter-observed-body-throws": ["C1-N1-counter-observed-body-throws", "C1-N-counter-observed-after-exception"],
    "C1-step-N2-body-writes-array-variable": ["C1-N2-body-writes-array-variable"],
    "C1-step-N3-body-writes-counter": ["C1-N3-body-writes-counter"],
    "C2-step-N1-length-odd": ["C2-N1-length-odd", "C2-N-floor-odd"],
    "C2-step-N2-size-mismatch": ["C2-N2-size-mismatch", "C2-N-mismatch"],
    "C2-step-N4-body-reassigns-b": ["C2-N4-body-reassigns-b"],
}
for op in ("lt", "le", "gt", "ge"):
    CEXMAP[f"B1G-{op}-unrestricted"] = [f"B1-{op}-all-int"]
def cex_for(name):
    keys = CEXMAP.get(name, [name])
    return [c for c in cex if c in keys]

def keyres(name):
    r = res.get(name)
    if r is None: return None, "not run"
    flags = []
    m = re.search(r"POSTRULES (\S+) applied (\d+)", r)
    if m: flags.append(f"`{m.group(1)}` applied {m.group(2)}x")
    ms = re.search(r"MAXSTEPS=(\d+)", r)
    if ms: flags.append(f"step limit {ms.group(1)}")
    fl = (" (" + "; ".join(flags) + ")") if flags else ""
    if r.startswith("CRASH"):
        msg = r.split("\t")[0][len("CRASH/TIMEOUT:"):].strip()
        tm = re.search(r"TMO=(\d+)", r)
        if not msg: return "TIMEOUT", f"TIMEOUT (no result within {tm.group(1) if tm else '?'} s){fl}"
        return "CRASH", f"CRASH: {msg[:160]}"
    if "javaSemantics" not in r: raise SystemExit(f"{name}: result line does not record Java int semantics: {r}")
    st = "CLOSED" if "CLOSED" in r else "OPEN"
    nodes = re.search(r"NODES\s+(\d+)", r); goals = re.search(r"OPEN GOALS (\d+)", r); t = re.search(r"TIME ([\d.]+)s", r)
    return st, f"{st}, {nodes.group(1)} nodes, {goals.group(1)} open goals, {t.group(1)} s, Java int{fl}"

def verdict(name):
    e = meta.get(name, {}); st, _ = keyres(name)
    if st == "CLOSED": return "**proved**"
    hits = [c for c in cex_for(name) if cex[c]["verdict"] == "DIFFERENT"]
    if hits: return "**counterexample** (" + ", ".join(f"`{h}`" for h in hits) + ")"
    if e.get("kind") == "neg": return "not proved; no executable counterexample"
    if st == "TIMEOUT": return "open (timeout)"
    if st in (None, "CRASH"): return "open (no completed run)"
    return "open (KeY leaves open goals)"

def parse(path):
    t = open(path, encoding="utf-8").read()
    dec = html.unescape
    g = lambda tag: dec(re.search(rf"<{tag}>(.*?)</{tag}>", t, re.S).group(1))
    d = dict(one=g("programOne"), two=g("programTwo"), ctx=g("methodLevelContext"),
             pre=dec(re.search(r'preCondition="(.*?)"', t, re.S).group(1)),
             post=dec(re.search(r'postCondition="(.*?)"', t, re.S).group(1)))
    d["locs"] = re.findall(r'<locationSet funcName="([^"]+)"><relevantOne>(-?\d+)</relevantOne>', t)
    d["preds"] = [(m.group(1), re.findall(r"<argSort>([^<]+)</argSort>", m.group(2))) for m in re.finditer(
        r'<predicate predName="([^"]+)">(.*?)</predicate>', t, re.S)]
    d["funcs"] = []
    for m in re.finditer(r'<function funcName="([^"]+)"(.*?)</function>', t, re.S):
        sort = re.search(r'resultSortName="([^"]+)"', m.group(0)) or re.search(r"<resultSortName>([^<]+)</resultSortName>", m.group(0))
        d["funcs"].append((m.group(1), re.findall(r"<argSort>([^<]+)</argSort>", m.group(2)), sort.group(1) if sort else "?"))
    d["pvars"] = re.findall(r'<programVariable typeName="([^"]+)" varName="([^"]+)"><relevantOne>(-?\d+)</relevantOne>', t)
    d["rel"] = os.path.relpath(path, R)
    return d
def model(name):
    if name not in where: raise SystemExit(f"unknown model {name}")
    return parse(os.path.join(M, where[name], name + ".aer"))

def side(name):
    d = model(name)
    pre_ = lambda s: "<pre>" + html.escape(s.strip("\n")) + "</pre>"
    out = [f"**Model `{name}`**: {meta.get(name, {}).get('title', '')}. Exact source: [`{d['rel']}`]({d['rel']}). "
           f"KeY: {keyres(name)[1]}.\n",
           "<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>",
           f"<tr><td valign=\"top\">{pre_(d['one'])}</td><td valign=\"top\">{pre_(d['two'])}</td></tr></table>\n",
           f"- Relational precondition: `{d['pre'] or 'true'}`", f"- Relational postcondition: `{d['post']}`"]
    if d["ctx"].strip(): out.append("- Method-level context (available to both programs):\n\n```java\n" + d["ctx"].strip("\n") + "\n```")
    return "\n".join(out) + "\n"

def formal(name):
    d = model(name)
    L = [f"Complete declarations of `{name}` (everything the programs above may refer to):", "",
         "| Declaration | Name | Signature / observation |", "|---|---|---|"]
    L += [f"| abstract location set | `{n}` | {'observed (`relevant`)' if a != '-1' else 'not observed'} |" for n, a in d["locs"]]
    L += [f"| predicate (uninterpreted) | `{n}` | `({', '.join(s)})` |" for n, s in d["preds"]]
    L += [f"| function (uninterpreted unless constrained) | `{n}` | `({', '.join(a)}) -> {s}` |" for n, a, s in d["funcs"]]
    L += [f"| program variable | `{n}` | `{t}`; {'compared after the run (index ' + i + ')' if i != '-1' else 'not compared'} |" for t, n, i in d["pvars"]]
    L += ["", "The specification of every abstract placeholder is the JML comment in front of it in the program text; "
          "the `ae_constraint` block is identical in both programs.", ""]
    return "\n".join(L)

def results(dn):
    names = [n for n, w in where.items() if w == dn]
    order = {"main": 0, "variant": 1, "neg": 2}
    names.sort(key=lambda n: (order.get(meta.get(n, {}).get("kind"), 3), n))
    rows = ["| Model | Kind | What it states / what is removed | KeY result | Verdict |", "|---|---|---|---|---|"]
    for n in names:
        e = meta.get(n, {})
        title = (e.get("title", "") + (". " + e["why"] if e.get("why") else "")).replace("|", "\\|")
        rows.append(f"| `{n}` | {e.get('kind', '?')} | {title} | {keyres(n)[1]} | {verdict(n)} |")
    return "\n".join(rows) + "\n"

def cex_line(c):
    x = cex[c]
    return f"- **{x['verdict']}** `{x['desc']}` ({x['src']}): " + " / ".join(x["lines"])
def cexs(arg):
    if os.path.isdir(os.path.join(M, arg)):
        keys = []
        for n in sorted(n for n, w in where.items() if w == arg and meta.get(n, {}).get("kind") == "neg"):
            keys += [c for c in cex_for(n) if c not in keys]
    else:
        keys = arg.split(";")
        for k in keys:
            if k not in cex: raise SystemExit(f"unknown counterexample {k}")
    return "\n".join(cex_line(c) for c in keys) + "\n" if keys else "(no Java execution for these models)\n"

def lemma(dn):
    rows = ["| Contract | Int semantics | KeY result |", "|---|---|---|"]
    for line in open(os.path.join(R, "lemmas", dn, "results.txt")):
        f = line.rstrip("\n").split("\t")
        if not f[0].startswith("CONTRACT"): continue
        c = re.search(r"::(\w+\([^)]*\))", f[0]).group(1)
        rows.append(f"| `{c}` | {f[1].replace('INTRULES ', '')} | {f[2].replace('RESULT ', '')}, {f[3].replace('NODES ', '')} nodes, {f[4]} |")
    return "\n".join(rows) + f"\n\nSource: `lemmas/{dn}/`, driver `driver/RunJML.java`.\n"

def fill(text):
    for tag, fn in (("SIDE", side), ("FORMAL", formal), ("RESULTS", results), ("CEX", cexs), ("LEMMA", lemma),
                    ("KEY", lambda n: keyres(n)[1]), ("VERDICT", verdict)):
        text = re.sub(r"\{\{" + tag + r":([^}]+)\}\}", lambda m: fn(m.group(1)), text)
    left = re.findall(r"\{\{[^}]*\}\}", text)
    if left: raise SystemExit(f"unfilled placeholders: {left}")
    return text

parts = sorted(glob.glob(os.path.join(R, "report", "*.md")))
open(OUTF, "w").write("\n".join(fill(open(p).read()) for p in parts))
print("report written:", OUTF, "|", len(meta), "models with metadata,", len(res), "results,", len(cex), "Java executions")
