# Inline Temp: REFINITY / KeY formalization artifacts

These are the exact files from the proof run reported on 2026-12-06 (model files written 16:01:55, proofs run 16:02:02 to 16:03:12 container time). Nothing below was rewritten or regenerated: every code block is read from the files in this folder by `tools/build_readme.py`, and `SHA256SUMS` lists every file.

**Transformation (Fowler's Inline Temp):** replace a local variable `x` by its defining expression `e` at its single use site.

| Model | Shape | Result |
| --- | --- | --- |
| A `A-exact` | `x = e; r = x * 2;`  becomes  `r = (e) * 2;` | Proved |
| B `B-general` | `x = e; S; r = x * 2;`  becomes  `S; r = (e) * 2;` | Proved |
| C `C-conditional-unobservable-e` | `x = e; if (c) { r = x * 2; }`  becomes  `if (c) { r = (e) * 2; }` | Proved |
| 4 negative controls for B, 2 for C | B or C with one condition removed | All fail to prove; each has a concrete Java counterexample |

**Tool:** `key-2.7-AE.jar` (KeY 2.7 with Abstract Execution, REFINITY v0.9.7) from key-project.org, OpenJDK 21, KeY automatic mode with the settings embedded in each generated `.proof` file.

## How a result was produced

1. `tools/gen_inline.py` wrote the nine `.aer` models.
2. `tools/RunAER.java` loaded each model (`AERelationalModel.fromPath`), wrote the proof bundle (`RelationalProofBundleConverter.save`, the step behind REFINITY's Play button) to `<model>.zproof`, loaded that bundle into KeY and ran automatic mode.
3. The driver printed `RESULT`, `NODES`, `OPEN GOALS` and `TIME`; those lines are `result.txt` in each model folder and `inline-results.tsv` at the top.

Checked when this folder was assembled: for all nine models, the `left` and `right` methods in the bundle's `Problem.java` equal the model's `programOne` and `programTwo` after normalising whitespace and the two rewrites REFINITY itself applies (a `\dl_` prefix on declared symbols, and an inserted `{ ; }` block after `ae_constraint`).

## Limits of these artifacts

- **No saved proof trees.** `RunAER` proves the obligation in memory and prints the outcome; it does not save the closed proof. The `.zproof` bundles contain the proof obligation, not the proof. The proofs can be reproduced with `java -Xmx4G -Djava.awt.headless=true -cp key-2.7-AE.jar:tools RunAER <model>.aer out.zproof` after compiling `tools/RunAER.java`; KeY's automatic mode is deterministic for a given obligation and settings, but the trees from the reported run were not kept.
- **`r` instead of `return`.** KeY 2.7-AE throws a `TermCreationException` on any `return <expr>;` inside a model fragment, so the use-site value is stored in the relevant program variable `r`. The constraints `\disjoint(r, ...)` state that no fragment code reads or writes `r`, as for a method's return slot. Without them, model B left one goal that differed only by an identity update `heap:=heap`, which KeY's strategy does not remove when it is not the first element of a parallel update.
- **`x` is a free program variable**, not a local declaration, with `\disjoint(x, relevant)` stating that `x` is dead after the use. A local declared inside a fragment is still counted as observable memory by the generated obligation.
- **Counterexamples are hand-written.** `counterexamples/Cex.java` gives one concrete Java instance per negative control; they were not extracted from KeY's open goals. In `b2i` (after-version of `B-neg-S-reads-x`), `int x = 0;` stands in for the value `x` holds when it is no longer assigned by `e`, because Java would not compile a read of an unassigned local. The `B-neg-S-returns-or-throws` instance shows only the early-return case.
- **Superseded attempts are excluded.** Earlier model versions (with `return`, with `assignable \nothing` for a pure `e`, and with only a `\mutex` condition in B) are not part of these results.
