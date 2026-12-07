# Can Claude Code prove method-level transformation rules?

Stage 1 of our semantic-equivalence verification strategy establishes equivalence by checking whether a sound transformation converts one method into the other. This repository collects an investigation of whether Claude Code can develop the soundness proofs for such transformation rules with KeY and REFINITY (Abstract Execution).

The summary report is [`report/stage1-proof-feasibility-report.pdf`](report/stage1-proof-feasibility-report.pdf) ([`.docx`](report/stage1-proof-feasibility-report.docx)). This README is a guide to the evidence behind it.

**Terms.** *Proved*: KeY closed the proof (0 open goals). *Open*: proof search ended without closing it; an open proof is not a counterexample. *Counterexample*: an executed Java program that behaves differently before and after the transformation. *Handwritten*: reasoning that KeY did not check.

## The three investigations

| # | What I asked Claude to do | What the result establishes | Report and artifacts |
|---|---|---|---|
| 1 | Execute the published transformation proofs (FM 2019, APLAS 2020, ISoLA 2020) in KeY 2.7-AE / REFINITY. | Claude can operate the verifier without hand-written obligations. Of 34 catalogue entries, 23 were proved automatically, 2 only by replaying the authors' saved proofs, 6 deliberately incorrect models stayed open as intended, 1 model marked correct stayed open, and 2 FM 2019 files did not load in 2.7-AE (both prove in the FM 2019 build). All 24 FM 2019 tests passed. | [`1-published-proofs/`](1-published-proofs/README.md), catalogue [`catalogue.pdf`](1-published-proofs/catalogue.pdf) |
| 2 | Prove Inline Temp, which is not among the published examples, as a general rule; then generalize the use site and weaken the applicability conditions. | Claude can construct and prove a new general rule. KeY proved models with a fixed use site (A, B, C) and with an arbitrary use context (`M-main`, plus `W1`, `W2` by case split). Removing a condition produced a Java counterexample in each negative control. The conditional-hole and two-statement models are open. | [`2-inline-temp/`](2-inline-temp/README.md) |
| 3 | Formalize the nine inverse-transformation categories of the verifiability–comprehensibility study as general rules, weaken restrictive conditions and revise the candidate-selection table. | KeY proved models for seven of the nine categories under documented conditions and modeling restrictions; some cover general schemas, others need stronger conditions such as side-effect-free expressions. For C1 and C2, KeY proved iteration lemmas; whole-loop equivalence is a handwritten induction. | [`3-inverse-transformations/`](3-inverse-transformations/README.md), final [Section 3](3-inverse-transformations/section3-revised/Section3_revised.pdf) |

Together, the investigations show that Claude can construct and prove general transformation models from written descriptions of transformation rules. KeY checks each model, but not that the model represents the intended Java transformation; that correspondence has to be established by us.

## Limitations and unresolved questions

- **Arithmetic semantics.** Investigations 1 and 2 treat `int` values as mathematical integers (`arithmeticSemanticsIgnoringOF`), so they do not cover behavior that depends on overflow. Investigation 3 uses Java `int` semantics throughout; there, B1's ordering comparisons require that the subtraction does not overflow.
- **Side effects.** Several results hold only for side-effect-free expressions, because KeY did not prove the effectful models. The cause is not established. Non-interference and purity conditions must be justified for the concrete code.
- **Loops.** No whole-loop equivalence in investigation 3 is machine-checked; two of the published loop examples needed the authors' interactive proofs. The iteration lemmas do not show that Claude can prove loop transformations automatically.
- **Modeling restrictions.** REFINITY models abstract code: abstract code is assumed to terminate, and thread interleavings, dynamic dispatch, allocation identity, `OutOfMemoryError` and stack depth are outside the models. Name capture and the number of replaced uses are side conditions outside the models. A model compares the return value, the thrown exception and selected memory locations, not the set of external calls our strategy observes; a pure call can disappear without changing a proved model.
- **Proof trees.** The new runs keep proof obligations (`.zproof` bundles) and logs, not proof trees. The only proof trees are the authors' saved proofs in investigation 1.
- **Spoon implementations: untested.** Claude received descriptions of the rules, not their Spoon implementations. Whether Claude can derive and prove a transformation's soundness from an existing Spoon implementation remains untested; it is the next experiment (see [Next steps](#next-steps)).

## Next steps

- Select a small set of method-level transformation rules for Stage 1, starting with suitable rules already proved in the published KeY/REFINITY models and in our experiments. Before adopting a rule, establish that its formalization captures our definition of semantic equivalence and that its applicability conditions can be checked conservatively using Spoon. For additional rules, Claude develops the formalizations, proves their soundness and investigates their applicability conditions.
- The next experiment evaluates whether Claude can establish the soundness of existing Spoon-based transformation implementations: given an implementation, whether the applicability checks it performs are sufficient to guarantee semantic preservation.

## Layout

```
report/                            summary report (Word and PDF)
1-published-proofs/                investigation 1: catalogue, models, obligations, logs, drivers
2-inline-temp/                     investigation 2
  inline-temp-v1-A-B-C/            generation 1: fixed use site, negative controls, counterexamples
  inline-temp-v2-U-context/        generation 2: general use context, weakened conditions, open attempts
3-inverse-transformations/         investigation 3
  section3-revised/                final revised Section 3 with the exact formalizations (Appendix A)
  phase3-general-theorems/         final models, lemmas, counterexamples, logs, drivers, report
  phase2-semantic-preservation/    first round, superseded by Phase 3, with its unsuccessful attempts
```

Each package has a `SHA256SUMS` manifest of its files (the two Inline Temp manifests predate and omit their package README).

## Reproducing

All experiments need Java 11 or later and `key-2.7-AE.jar` (KeY 2.7 with Abstract Execution and REFINITY 0.9.7), which is not included: <https://www.key-project.org/material/AbstractExecution/key-2.7-AE.jar>. Investigation 3 also needs Python 3 for the generators. Each investigation README gives the exact commands; in short:

1. Compile the driver of the package against the jar (`javac -cp key-2.7-AE.jar ...`).
2. Run a model headless with the driver (investigations 1 and 2: `RunAER model.aer out.zproof`) or a model directory with `run.sh` (investigation 3).
3. Compare the printed `RESULT`, `NODES` and `OPEN GOALS` lines with the logs in the package. Node counts and times can differ slightly between machines and JDKs.

Check file integrity with `sha256sum -c SHA256SUMS` in each package. Raw logs are kept as recorded and may mention paths of the container in which they were produced; the scripts and instructions contain none.

## References

1. D. Steinhöfel. REFINITY to Model and Prove Program Transformation Rules. APLAS 2020. https://doi.org/10.1007/978-3-030-64437-6_16
2. D. Steinhöfel, R. Hähnle. Abstract Execution. FM 2019. https://doi.org/10.1007/978-3-030-30942-8_20
3. R. Hähnle et al. Safer Parallelization. ISoLA 2020. https://doi.org/10.1007/978-3-030-61470-6_8
