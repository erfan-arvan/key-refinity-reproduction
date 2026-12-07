# Phase 2 inverse transformations: general semantic-preservation theorems (final study)

This report sets out general behaviour-preservation theorems for the nine inverse-transformation schemas A1–D1
(Section 3 of *Phase 1: False-positive causes and refactorings*). Its subject is the schemas, not the 15 example
cases. The document's applicability conditions are treated as hypotheses: for every category the condition is
derived again from the Java semantics, compared with the document's, weakened where possible, and tested for
necessity by removing it and looking for a concrete Java counterexample.

Tool chain: REFINITY relational models (`.aer`) proved with KeY 2.7-AE (Abstract Execution), run headless, plus
plain KeY JML proofs for arithmetic lemmas. **Every proof runs under Java `int` semantics**
(`intRules:javaSemantics`, two's-complement overflow). The setting is recorded in each result line and checked by
the driver. No result in this report uses mathematical integers.

The research repository and the original document were not touched. The earlier study (Phase 2 package) is
in `../phase2-semantic-preservation/`. Models taken over from it are copied byte-for-byte into `models/` and were
rerun with the Phase 3 driver. New and revised models are produced by the generators in `tools/`.

## Status categories

Every theorem and every model is classified with the categories requested for this study:

| Status | Meaning in this report |
|---|---|
| **General theorem proved** | KeY closed (0 open goals, Java semantics) a model of the *general schema* under conditions that are not stronger than the semantically justified ones (except for [J] Java facts). |
| **Proved only under stronger conditions** | KeY closed a model of the schema, but with an extra restriction that is not semantically necessary. The gap is stated. |
| **Counterexample** | A concrete Java program (`cex/`) shows different behaviour under the stated (or the document's) conditions. Reported only with an executable counterexample. A failed proof alone is never called a counterexample. |
| **Open: prover limitation** | The model states the intended theorem, KeY leaves open goals or times out, there is no counterexample, and the open goals point to a known missing capability of the prover. |
| **Modelling limitation** | Part of the behaviour cannot be expressed or is abstracted away in AE (stated explicitly). |
| **Not investigated** | Outside what was formalized. |

Per model, the result columns say exactly what KeY did: `CLOSED` (proof found), `OPEN` (open goals when the
automatic strategy stopped), `TIMEOUT` (no result within the time limit) or `CRASH`. Handwritten arguments and
executions of Java test programs are reported separately and are never counted as proofs. An execution showing
*equal* behaviour on one input is labelled a *witness*, not evidence of correctness.

Some per-model paragraphs are taken over from the Phase 2 report. There, **PROVED** means CLOSED, **NOT PROVED**
means OPEN or TIMEOUT without a counterexample ("open" in the categories above), and **DISPROVED** means open
with a Java counterexample. Each section ends with a **Status** paragraph in the Phase 3 categories.

## What is compared

REFINITY's postcondition `\result_1 == \result_2` compares the two programs started in the same arbitrary state.
It compares the returned value, the thrown exception (`null` if none), the values of all locations in the
abstract location set `relevant` (the observable heap and variables), and each program variable marked as
observed. `relevant` is abstract, so a proof holds for **every** choice of observable locations allowed by the
constraints. For the loop models, the observable state is the whole state the loop body can write (`frameB`),
plus the exception.

Abstract statements and expressions always complete: normally, by an exception, or by `return`/`break`/`continue`
where allowed. Non-termination of the abstract parts is not modelled. Loops are proved to terminate with
`decreases` clauses.

## How specifications are attached to code

- A JML comment directly in front of `\abstract_statement N;` or `\abstract_expression T N` specifies that
  placeholder: `assignable` is its frame (`\hasTo(x)` = must assign `x`), and `accessible` is its footprint. Its
  result, effects and completion mode are functions of the values of its footprint (and of the named locals).
  `exceptional_behavior requires P(...)` says *when* it throws. The predicate is uninterpreted, so every choice is
  covered. `normal_behavior ensures Q` states a contract (API contracts, Java facts).
- A placeholder name used in both programs stands for the **same** code. Different names are unrelated code.
- `/*@ ae_constraint ... @*/` at the top of both programs lists the global assumptions (identical in both).
- Location sets range over all sets of heap locations and locals, so aliasing is covered. Disjointness speaks about
  actual locations, not names.
- Concurrency is modelled as interference at a program point: an abstract statement whose frame is what another
  thread may write there. Data races below sequentially consistent interleaving are not covered.

## Kinds of assumptions

- **[J] Java guarantee.** True for every Java program (a callee cannot write the caller's locals; an `int` value is in
  `int` range; an array's length is non-negative and immutable).
- **[S] Syntactic side condition.** Checkable on the code (a variable is not reassigned; a local is dead).
- **[A] Semantic assumption.** Needed for preservation. Where possible, necessity is shown by a counterexample
  after removing it.
- **[P] Prover aid.** Stronger than needed; used because KeY-AE could not close the weaker version. Each [P] is
  listed with the weaker condition that remains unproved.
- **[D] Definitional constant.** An uninterpreted symbol whose meaning is fixed by its defining axioms, such as
  "`nok` = the index of the first iteration in which the body throws". Such a symbol exists for every concrete
  execution, so it adds no assumption.

## Proof-search devices (no assumptions)

1. **Java semantics, checked.** `driver/RunP3.java` rewrites REFINITY's default `intRules` setting
   (overflow-ignoring) to `javaSemantics` in the generated bundle, refuses to run if it cannot, and prints the
   setting KeY actually used.
2. **`POSTRULES=mod_axiom`.** For the shift arithmetic of C2, KeY's automatic strategy stops on terms
   `(2^31 + n) % 2^32` inside function arguments: it does not expand `%` at such positions, although the bound
   facts it needs are already in the sequent. When `POSTRULES` is set, the driver applies KeY's own taclet
   `mod_axiom` (`a % b = a - (a/b)*b`, in `intDiv.key`) at every such position after the automatic strategy
   stops, then restarts it. This is an ordinary, sound calculus rule applied by a script, as a user would apply it
   interactively. It adds no assumption, and every result line records whether it was used.
3. **Loop encoding.** Whole loops are verified with loop invariants in both programs, linked through uninterpreted
   functions (`st(k)`: the body state after `k` iterations, defined by primitive recursion over the body's
   step function `stepF`) and the [D] constants above. This is the functional loop encoding of REFINITY's loop
   examples. No step lemma and no induction outside KeY is used for a "proved" verdict.
