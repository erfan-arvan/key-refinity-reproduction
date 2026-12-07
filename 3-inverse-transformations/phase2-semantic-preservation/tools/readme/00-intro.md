# Phase 2 inverse transformations: semantic preservation with KeY + REFINITY

This experiment asks which of the nine Phase 2 inverse transformations (Section 3 of *Phase 1: False-positive
causes and refactorings*) can be shown to preserve observable behaviour, and under which conditions. It uses the
same tool chain as the Inline Temp experiments: REFINITY relational models (`.aer`) proved with KeY 2.7-AE
(REFINITY 0.9.7), run headless.

The research repository was not touched. Everything is in this folder.

## How to read the verdicts

| Verdict | Meaning |
|---|---|
| **PROVED** | KeY closed the relational proof obligation generated from the model (0 open goals). |
| **DISPROVED** | KeY leaves open goals **and** a concrete Java program in `cex/Phase2Cex.java` shows different behaviour. |
| NOT PROVED / UNKNOWN | KeY leaves open goals (or times out / crashes) and there is no concrete counterexample. Nothing is claimed. |
| CRASH / TIMEOUT | KeY did not finish (exception, or the time limit of `run.sh`). Treated as UNKNOWN. |

No result is reported as proved unless KeY closed every goal. Crashes, timeouts and open goals are listed as such.

## What is compared

REFINITY's postcondition `\result_1 == \result_2` compares, between the two programs started in the same
state:
- the returned value (slot 0),
- the thrown exception (slot 1, `null` if none),
- the values of every location in the abstract location set `relevant` (slot 2: the observable heap and
  variables), and
- every program variable marked as observed.

Two runs are equivalent only if they agree on all of these. Because `relevant` is abstract, a proof holds for
*every* choice of observable locations that satisfies the stated constraints. Non-termination of the abstract
parts is not modelled (abstract statements and expressions always complete, normally or abruptly). Loops are
proved terminating with `decreases` clauses.

There are three deviations from the default:

1. **Java integer semantics.** REFINITY generates proofs with `intRules:arithmeticSemanticsIgnoringOF`, which
   treats `int` as mathematical integers. Every proof here was run with `intRules:javaSemantics` (two's
   complement overflow). The driver `driver/RunP2.java` rewrites the setting in the generated bundle and refuses
   to run if it cannot. The `INTRULES` column of `models/*/results.tsv` records the setting each proof used.
   Inputs of type `int` get `\dl_inInt(...)` preconditions, because KeY's symbolic inputs are otherwise unbounded.
2. **Exceptions allocated by the program.** When both programs throw a runtime exception that they allocate
   themselves (e.g. a `NullPointerException`), the two exception objects are different objects, and the default
   postcondition reports a spurious difference (probe `probes/Pb1`). Where this matters, the postcondition
   compares exceptions by type instead (`post_struct` in `tools/p2lib.py`, probes `Pb4` to `Pb6`).
3. **Loops.** C1 and C2 have two kinds of models. *Full-loop* models use concrete loops with an abstract loop
   body, and their invariants link both runs through an uninterpreted function `st(k)` ("body state after k
   iterations of the original loop"). *Iteration-step lemmas* are loop-free: one iteration of each loop from any
   state satisfying a coupling invariant. They are lifted to whole loops by a short pen-and-paper induction,
   stated in the C sections. The full-loop models time out or stay open, so the C verdicts rest on the step
   lemmas.
4. **Fresh allocation (D1).** Two symbolic runs that each execute `new Object[n]` get different arbitrary fresh
   objects, so nothing that depends on the new array can be shown equal across the runs. D1 models the allocation
   as an abstract statement that assigns the array variable deterministically. Java cannot observe which fresh
   object an allocation returns.
5. **Mathematical integers, only for one marked model.** `C2-step-arith-*` runs with
   `arithmeticSemanticsIgnoringOF`. It is paired with an exhaustive Java check (`cex/C2ArithLemma.java`) that
   every arithmetic operation in those models computes its mathematical value on every reachable iteration. The
   verdict column says so explicitly. Every other model uses Java semantics.

## How specifications are attached to code

- A JML comment directly in front of `\abstract_statement N;` or `\abstract_expression T N` is the
  specification of that placeholder:
  - `assignable` is its **frame**: the locations it may write. `\hasTo(x)` means it must write `x`.
  - `accessible` is its **footprint**: the locations it may read. Its result, its effects and whether it
    completes abruptly are functions of the values of its footprint.
  - `exceptional_behavior requires P(\value(footprint))` says *when* it throws. The predicate is uninterpreted,
    so the proof covers every choice; `requires false` means it never throws. `return_behavior`,
    `break_behavior` and `continue_behavior` work the same way.
  - `normal_behavior ensures Q` constrains its result or effect. This is where API contracts are stated.
- A placeholder with the same name in both programs stands for the **same** concrete code. Two placeholders with
  different names are unrelated.
- `/*@ ae_constraint ... @*/` states assumptions that hold at that program point. The block at the top of each
  program holds the global constraints of the transformation. It is identical in both programs.
- Frames, footprints and `relevant` are abstract location sets. They range over every set of heap locations and
  local variables, so **aliasing is covered**: a disjointness assumption speaks about actual locations, not
  names.
- Placeholders are deterministic functions of their footprint. Nondeterminism (time, random numbers, other
  threads) is modelled by putting the changing state into the footprint and naming who writes it. Concurrency is
  modelled as interference by another thread at a program point (an abstract statement there whose frame is what
  the other thread writes). Data races below the level of sequentially consistent interleaving are not covered.

## Kinds of assumptions

Each constraint in each model is one of these. The per-category tables say which is which.

- **[J] Java guarantee.** Holds for every Java program. Example: a called method cannot assign a caller's local
  variable. Nothing to check.
- **[S] Syntactic side condition.** Checkable on the code. Example: "the snippet does not reassign `v` between
  the check and the use". The transformation implementation (e.g. in Spoon) must check it.
- **[A] Semantic assumption** needed for equivalence. Example: "e does not change its own inputs", or an API
  contract. This is where a negative control shows the transformation fails without it.
- **[P] Prover aid.** A stronger-than-needed condition used because KeY-AE could not close the weaker one. Each
  is marked, together with the weaker condition that is not proved.

## Layout

| Path | Contents |
|---|---|
| `models/<CAT>/*.aer` | Exact model sources KeY was run on |
| `models/<CAT>/bundles/*.zproof` | The generated proof obligations, with the Java-semantics setting, as loaded by KeY |
| `models/<CAT>/goals/*.txt` | First open goals of unclosed proofs |
| `models/<CAT>/results.tsv` | KeY run results |
| `models/meta-*.json` | What each model states |
| `cex/Phase2Cex.java`, `cex/Phase2Cex-output.txt` | Executable counterexamples and their output |
| `probes/` | Feasibility probes for the encoding choices above (`probes/results.tsv`) |
| `attempts/` | Superseded encodings and diagnostic runs, kept so that every reported crash, timeout and failed encoding can be inspected (see `attempts/README.md`) |
| `tools/` | Generators (`gen_*.py`), model builder (`p2lib.py`), this README's builder |
| `driver/` | Headless KeY driver |
| `run.sh` | Batch runner. Environment: `TMO` (seconds per model), `MAXSTEPS`, `INTRULES` (`java` default, `ignoreOF`, `checkOF`), `ARITH` (`defops`), `JOPTS` (JVM options, default `-Xss256m`) |
| `cex/C2ArithLemma.java` | Exhaustive Java-int check used by the C2 arithmetic-form step lemma |

Every `.aer` file is produced by the generator in `tools/`. Rerunning `run.sh models/<CAT>` reproduces the
results.
