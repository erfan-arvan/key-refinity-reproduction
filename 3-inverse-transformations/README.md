# Investigation 3: Formalizing the nine inverse-transformation categories

**Question.** Can Claude formalize less familiar transformation rules and identify applicability conditions under which they preserve behavior? The rules are the nine inverse-transformation categories (A1–A3, B1–B3, C1, C2, D1) from the verifiability–comprehensibility study. They introduce false-positive warnings without changing behavior. I asked for general proofs, not proofs of the 15 example cases, then asked Claude to generalize the models, weaken restrictive conditions and revise the candidate-selection table to match the evidence.

All proofs here use Java `int` semantics (`intRules:javaSemantics`, two's-complement overflow); the drivers set it and print it with each result.

## Results

The authoritative statement is the final revised Section 3: [`section3-revised/Section3_revised.pdf`](section3-revised/Section3_revised.pdf) ([`.docx`](section3-revised/Section3_revised.docx)). Its Appendix A copies every model it relies on verbatim from `phase3-general-theorems/models/`.

| Category | Status (Section 3) | Machine-checked model(s) |
|---|---|---|
| A1 Local variable elimination | Proved (restricted): side-effect-free call, `int`-valued | `A1-S-side-effect-free` |
| A2 Repeated evaluation introduction | Proved (restricted): side-effect-free call, `int`-valued | `A2-S-side-effect-free` |
| A3 Expression-to-variable substitution | Fresh local: proved (general), with evaluation-order, frequency and condition requirements. Reuse: proved (restricted), side-effect-free | `A3-fresh-local-at-use`, `A3-S-side-effect-free` |
| B1 Indirect predicate substitution | Proved (general), all six operators; `<`, `<=`, `>`, `>=` need no overflow of the subtraction, a condition that is also necessary (lemma `B1Exact`) | `B1G-*`, `lemmas/B1` |
| B2 Method semantics encapsulation | Proved (restricted) to a single local-variable argument and a statically bound helper | `B2-main` |
| B3 Conditional control-flow restructuring | Proved (restricted): side-effect-free, non-throwing guards and computations | `B3-main`, `B3-case1-S-side-effect-free` |
| C1 Independent counter introduction | Iteration lemma + handwritten induction | `C1-step-main` |
| C2 Indirect index introduction | Iteration lemma + handwritten induction | `C2-step-main` (with `POSTRULES=mod_axiom`) |
| D1 Alternative API invocation | Proved (general) for both shapes, under the named API-contract conditions | `D1-order-main`, `D1-case3-main`, `D1-case3-W-may-shrink` |

What the results establish, and what they do not:

- **Proved** means KeY closed the model with 0 open goals. No category is machine-checked in full generality for arbitrary Java code.
- **Handwritten:** the whole-loop induction for C1 and C2 (Section 3, App. A.7, A.8); the generalization from `int`-valued expressions in A1–A3; composing single-occurrence results for several replaced uses. The whole-loop models (`C1-main`, `C2-main-weak`) did not finish (3000 s).
- **Open:** the effectful variants (`A1-main`, `A2-main`, `A3-main`, `B3-case1-main` and the `-W` models). Why KeY leaves these open is not established. The Phase 3 report attributes it to a missing rule for abstract updates; that is a hypothesis supported by probes X1–X4, not a demonstrated limitation of KeY.
- **Counterexamples** are executed Java programs (`cex/`), never open goals.
- **Outside the models:** termination of abstract code, thread interleavings, dynamic dispatch, allocation identity, `OutOfMemoryError` and stack depth. The conditions exclude the instances Phase 3 identified (concurrent modification, overridable helpers).
- Section 3 also corrects the original table: C1's "destination has sufficient capacity" and D1's "non-null elements" are safety conditions, not preservation conditions.

Note on labels: the Phase 3 report uses its own status names. It lists B2 as "general theorem proved", but the theorem carries the condition that the argument is a local variable, which Section 3 reports as restricted. It lists C1 and C2 as "open", meaning no whole-loop proof. Where the labels differ, Section 3 is the classification to cite.

## Layout

```
section3-revised/             final Section 3 (table, notes, Appendix A with the exact formalizations)
phase3-general-theorems/      final technical package
  REPORT.md                   full report (generated from report/*.md by tools/build_report3.py)
  models/<CAT>/               .aer models, bundles/ (obligations), goals/ (open-goal dumps), results.tsv
  lemmas/                     JML lemmas (B1Exact; two false contracts that must stay open)
  cex/                        Java counterexamples and witnesses, with their outputs
  exp/                        experiments that are not results (earlier encodings, probes X1–X4, crashes)
  logs/  driver/  tools/  run.sh  SHA256SUMS
phase2-semantic-preservation/ first round, superseded by Phase 3 (kept for provenance)
  README.md                   Phase 2 report
  attempts/  probes/          unsuccessful and diagnostic proof attempts
  models/  cex/  driver/  tools/  run.sh  SHA256SUMS
  IDENTICAL-IN-PHASE3.tsv     154 Phase 2 files byte-identical to Phase 3 files, stored only in Phase 3
```

Phase 3 reran every model it took over from Phase 2 with its own driver; all verdicts are unchanged except `C2-step-main`, which Phase 3 closed under Java semantics. To restore the original Phase 2 tree, copy each file listed in `IDENTICAL-IN-PHASE3.tsv` from its `stored_at` path; the third column is its SHA-256.

No proof trees were saved: `bundles/*.zproof` are proof obligations, and `goals/` holds the open goals of unclosed runs.

## Reproducing

Requirements: Java 11+, Python 3 and `key-2.7-AE.jar` (download link in [`../1-published-proofs/README.md`](../1-published-proofs/README.md); SHA-256 `471f0669283f078e0b74526d6ad2ff55a211b01687663e8b16410c05976dad60`). In `phase3-general-theorems/`:

```bash
javac -cp key-2.7-AE.jar -d driver driver/*.java
```

```bash
KEY_JAR=key-2.7-AE.jar TMO=900 ./run.sh models/B1
```

```bash
KEY_JAR=key-2.7-AE.jar POSTRULES=mod_axiom TMO=900 ./run.sh models/C2s
```

`run.sh` appends one line per model to `models/<CAT>/results.tsv`; the last line per model is the reported one. A second argument writes the results to another file. Whole-loop models need `POSTRULES=mod_axiom TMO=3000 MAXSTEPS=400000`. Lemmas, Java counterexamples and model regeneration are described in `REPORT.md`, section "Package contents and reproduction". Phase 2 runs the same way with its own `run.sh` and driver.

Check the files with `sha256sum -c SHA256SUMS` inside each package.
