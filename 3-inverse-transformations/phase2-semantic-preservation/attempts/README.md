# Superseded encodings and diagnostic runs

Nothing here is used for a verdict in the main README. It is kept so that each failed or superseded attempt can
be inspected. Each folder has the `.aer` sources (where they were regenerated, the matching `gen_*.py` versions are
in `superseded-runs/`), `results.tsv`, and open-goal dumps.

## superseded-runs/
| Folder | What it was | Outcome, and what replaced it |
|---|---|---|
| `D1-crashed-reftype-expr` | D1 with reference-type abstract expressions | KeY-AE crash "Type analysis for general expressions is currently not implemented" |
| `D1-exprsize-run` | D1 with `size()` as an `int` abstract expression next to `new Object[n]` | same crash |
| `D1-run2` | `size()` as an abstract statement; collection size `szVal(\value(footprintS))`; toArray frame includes `a[*]` | open (10 goals): frame `a.*` not instantiated |
| `D1-run3-elems`, `D1-run4-noelems` | model-field size `csz`; without `a[*]`; then extra local-separation constraints | open: the two runs allocate different fresh arrays (`o_4` vs `o_5`) |
| `D1-run5-stackoverflow` | same, before `-Xss256m` | JVM StackOverflowError inside KeY (not a verdict) |
| `D1-run6-freshalloc`, `D1-run7-order` | allocation as abstract statement; order model before stating size() effect-freedom / `\disjoint(a, footprintS)` | case3 proved; order open; final versions are in `models/D1` |
| `B2-run2` | B2 without the caller/callee separation of the helper local `res` | B2-main open (18 goals) |
| `B3-run1-without-fstab` | B3 without `\disjoint(frameF, footprintF)` | B3-main open |
| `gen_*.py` | earlier generator versions | |

## diagnostics/
| Folder | Purpose | Outcome |
|---|---|---|
| `d1`, `d1b` | D1-case3-main with heap-footprint size, with and without `a[*]` | open 10 / 18 |
| `ul1`, `ul3` | syntax probes for `\dl_unusedLocs` (unknown) and `\dl_freshLocs(\dl_heap())` (accepted) | crash / step-limited probe |
| `d1am`, `d1o2run` | D1 main models with abstract allocation; order model with `\disjoint(a, footprintS)` | case3 proved; order proved |
| `b2v3` | B2-main with the helper-local separation | proved (same as in `models/B2`) |
| `aS`, `b3S`, `b1arr` | the side-effect-free variants and the non-null B1 array models, as run (merged into `models/`) | proved |
| `c2pa`, `c2pb` | C2-step with `int` coupling (`2 * b.length` in JML int arithmetic), with `/ 2` and `* 2` | timeouts (900 s / 400 s) |
| `c2pc` | same, 2000-step limit, to see the sequent | open: Java-int case splits of the JML coupling |
| `csm4` | C2-step with `\bigint` coupling, Java semantics | open, 3 goals (wrap-around terms) = `models/C2/C2-step-main` |
| `csm5` | same with `arithmeticSemanticsCheckingOF` | open, 7 goals |
| `csm6` | same with the DefOps arithmetic strategy (`ARITH=defops`) | open, 3 goals (no change) |
| `c2pe` | same with the definitional lemma `\dl_moduloInt(z) == z` for in-range `z` | open, 3 goals |
| `c2pd`, `c2pf` | arithmetic form (`* 2`, `/ 2`) with Java semantics (open, 3) and with mathematical integers: shifts open (7), arithmetic form proved | basis of `C2-step-arith-*` |
| `full-loop-main` | C1-main and C2-main with 300,000 steps and 3600 s | both TIMEOUT |
| `full-loop-negatives` | C full-loop negatives with 300,000 steps and 2400 s | C1-N1 TIMEOUT; batch stopped, superseded by the step lemmas |
