import os, re, sys, html, hashlib, difflib, xml.etree.ElementTree as ET
D = sys.argv[1]
def rd(p): return open(os.path.join(D, p), encoding="utf-8").read()
def fence(txt, lang=""):
    n = 3
    while "`" * n in txt: n += 1
    return "`" * n + lang + "\n" + txt.rstrip("\n") + "\n" + "`" * n + "\n"
def sha(p): return hashlib.sha256(open(os.path.join(D, p), "rb").read()).hexdigest()

def decls(aerp):
    r = ET.parse(os.path.join(D, aerp)).getroot()
    out = []
    pre = r.get("preCondition"); post = r.get("postCondition")
    out.append("**Relational precondition** (`preCondition` attribute): " + ("`" + pre + "`" if pre else "empty string (no precondition)") )
    out.append("\n**Relational postcondition** (`postCondition` attribute): `" + post + "`\n")
    out.append("**Abstract location sets** (`<locationSets>`; relevantOne/Two = position in `\\result_i` after index 1, -1 = not a relevant location):\n")
    out.append("| Name | Sort | relevantOne | relevantTwo |\n| --- | --- | --- | --- |")
    for l in r.find("locationSets"):
        out.append(f"| `{l.get('funcName')}` | `{l.findtext('resultSortName')}` | {l.findtext('relevantOne')} | {l.findtext('relevantTwo')} |")
    out.append("\n**Abstract predicates** (`<predicates>`):\n")
    for p in r.find("predicates"):
        out.append(f"- `{p.get('predName')}({', '.join(a.text for a in p.findall('argSort'))})`")
    if not list(r.find("predicates")): out.append("- none")
    fn = r.find("functions")
    out.append("\n**Abstract functions** (`<functions>`): " + ("none" if fn is None or not list(fn) else ", ".join(f.get("funcName") for f in fn)))
    out.append("\n**Free program variables** (`<programVariables>`):\n")
    out.append("| Name | Type | relevantOne | relevantTwo |\n| --- | --- | --- | --- |")
    for v in r.find("programVariables"):
        out.append(f"| `{v.get('varName')}` | `{v.get('typeName')}` | {v.findtext('relevantOne')} | {v.findtext('relevantTwo')} |")
    ctx = (r.findtext("methodLevelContext") or "").strip()
    out.append("\n**Method-level context** (`<methodLevelContext>`): " + ("empty" if not ctx else "\n" + fence(ctx, "java")))
    p1 = r.findtext("programOne"); p2 = r.findtext("programTwo")
    c1 = re.findall(r"/\*@ ae_constraint.*?@\*/", p1, re.S); c2 = re.findall(r"/\*@ ae_constraint.*?@\*/", p2, re.S)
    out.append("\n**`ae_constraint` (transformation preconditions)**, identical in input and output program: " + str(c1 == c2) + "\n")
    out.append(fence("\n".join(c1) if c1 else "(none)", "java"))
    out.append("**Abstract placeholders with their specifications** (verbatim, in order of appearance):\n")
    for label, prog in (("Input (programOne)", p1), ("Output (programTwo)", p2)):
        aps = re.findall(r"(/\*@(?:(?!ae_constraint).)*?\*/\s*\\abstract_(?:statement|expression)[^;)]*)", prog, re.S)
        out.append(f"*{label}:*\n")
        out.append(fence("\n\n".join(a.strip() for a in aps), "java"))
    return "\n".join(out), p1, p2

def assumptions(proofp):
    t = rd(proofp)
    m = re.search(r"\\problem \{\s*(.*?)\s*&\s*\{result:=null", t, re.S)
    return m.group(1) if m else "(not found)"

def cex_methods(names):
    src = rd("counterexamples/Cex.java").splitlines()
    out = []
    for i, l in enumerate(src):
        if any(re.search(r"static String " + n + r"\(", l) for n in names) or (l.strip().startswith("//") and i + 1 < len(src) and any(re.search(r"static String " + n + r"\(", src[i+1]) for n in names)):
            out.append(l)
    return "\n".join(out)

POS = [("A", "A-exact", "A/A-exact"), ("B", "B-general", "B/B-general"), ("C", "C-conditional-unobservable-e", "C/C-conditional-unobservable-e")]
NEG = {"B": [("B-neg-S-reads-x", ["b2", "b2i"]), ("B-neg-S-writes-e-fp", ["b1", "b1i"]), ("B-neg-e-throws", ["b3", "b3i"]), ("B-neg-S-returns-or-throws", ["b4", "b4i"])],
       "C": [("C-neg-observable-side-effect", ["c1", "c1i"]), ("C-neg-e-throws", ["c2", "c2i"])]}
cexout = rd("counterexamples/Cex-output.txt")

doc = []
doc.append(open(os.path.join(os.path.dirname(sys.argv[0]), "readme_head.md")).read())
for key, name, folder in POS:
    aer = f"{folder}/{name}.aer"
    proof = f"{folder}/bundle-extracted/inline-{name}.proof"
    java = f"{folder}/bundle-extracted/src/Problem.java"
    d, p1, p2 = decls(aer)
    doc.append(f"\n---\n\n# Model {key}: `{name}`\n\nFolder: `{folder}/`\n")
    doc.append(f"## {key}.1 Proof result\n\nConsole output of `RunAER` in the reported run (`{folder}/result.txt`, verbatim):\n")
    doc.append(fence(rd(f"{folder}/result.txt")))
    doc.append(f"## {key}.2 Input and output abstract program schemas\n\nThe `<programOne>` (input) and `<programTwo>` (output) elements of the `.aer`, XML-unescaped, verbatim:\n")
    doc.append("*Input program (`programOne`):*\n\n" + fence(p1, "java"))
    doc.append("*Output program (`programTwo`):*\n\n" + fence(p2, "java"))
    doc.append(f"## {key}.3 Declarations, conditions and constraints\n\nExtracted programmatically from the `.aer` by `tools/build_readme.py`.\n\n" + d)
    doc.append(f"\n**Assumptions REFINITY adds to the proof obligation** (antecedent of `\\problem` in the generated `.proof`, verbatim):\n\n" + fence(assumptions(proof)))
    doc.append(f"## {key}.4 Complete REFINITY model: `{aer}`\n\n" + fence(rd(aer), "xml"))
    doc.append(f"## {key}.5 Generated KeY proof obligation\n\nFrom the bundle `{folder}/{name}.zproof` that `RunAER` wrote and KeY loaded in the reported run.\n\n*`src/Problem.java` (abstract programs as methods `left` and `right`):*\n\n" + fence(rd(java), "java"))
    doc.append(f"*`inline-{name}.proof` (KeY problem file: settings, declarations, Java DL proof goal):*\n\n" + fence(rd(proof)))
    for nname, meths in NEG.get(key, []):
        nf = f"{folder.split('/')[0]}/negative-controls/{nname}"
        naer = f"{nf}/{nname}.aer"
        diff = "".join(difflib.unified_diff(rd(aer).splitlines(True), rd(naer).splitlines(True), fromfile=aer, tofile=naer))
        line = [l for l in cexout.splitlines() if l.startswith(nname + " ") or l.split()[0] == nname]
        doc.append(f"\n## Negative control: `{nname}`\n\nFolder: `{nf}/` (contains the `.aer`, the generated bundle and its extracted obligation).\n\n*Proof result (`result.txt`, verbatim):*\n\n" + fence(rd(f"{nf}/result.txt")))
        doc.append(f"*Difference from the proved model {key} (unified diff of the two `.aer` files):*\n\n" + fence(diff, "diff"))
        doc.append(f"*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `{meths[0]}` = before, `{meths[1]}` = after):*\n\n" + fence(cex_methods(meths), "java"))
        doc.append("*Output (`counterexamples/Cex-output.txt`):*\n\n" + fence("\n".join(line)))
        doc.append(f"*Complete model `{naer}`:*\n\n" + fence(rd(naer), "xml"))

doc.append("\n---\n\n# Counterexample program\n\n`counterexamples/Cex.java`, verbatim:\n\n" + fence(rd("counterexamples/Cex.java"), "java") + "\nFull output:\n\n" + fence(cexout))
doc.append("\n# Tools used\n\n`tools/RunAER.java` (headless driver, as compiled for the reported run):\n\n" + fence(rd("tools/RunAER.java"), "java"))
doc.append("`tools/gen_inline.py` (the generator that wrote the nine `.aer` files, unchanged since):\n\n" + fence(rd("tools/gen_inline.py"), "python"))
files = sorted(os.path.relpath(os.path.join(a, f), D) for a, _, fs in os.walk(D) for f in fs if f not in ("README.md", "SHA256SUMS"))
open(os.path.join(D, "SHA256SUMS"), "w").write("".join(f"{sha(f)}  {f}\n" for f in files))
doc.append("\n# Checksums\n\n`SHA256SUMS` (verify with `sha256sum -c SHA256SUMS` inside this folder):\n\n" + fence(rd("SHA256SUMS")))
open(os.path.join(D, "README.md"), "w").write("\n".join(doc))
print("README lines:", sum(1 for _ in open(os.path.join(D, "README.md"))), "files:", len(files))
