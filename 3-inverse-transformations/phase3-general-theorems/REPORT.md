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

---

# A2: Repeated evaluation introduction

**Document (Section 3).** Before (verifiable): `List<T> v = map.get(k); if (v != null) use(v);`.
After: `List<T> v = map.get(k); if (v != null) use(map.get(k));`. Case 4 is the Phase 1 instance.

A2 is treated first because A1 and A3 reuse its core lemma: replacing a use of `v` by a re-evaluation of its
defining expression `e`.

## General formalization

```
before:  v = e;  if (C[v]) { A;  h = v;  B }
after :  v = e;  if (C[v]) { A;  h = e;  B }
```

| Element | Stands for | Specification |
|---|---|---|
| `e` (abstract expression, `int`) | the defining expression, e.g. `map.get(k)` | writes `frameE`, reads `footprintE`; throws iff `throwsExcE(\value(footprintE))` |
| `c` (abstract expression, `boolean`) | the safety check, e.g. `v != null` | reads `v` and `footprintC`, writes `frameC`; may throw |
| `A` (abstract statement) | code between the check and the use | reads `v`, `footprintA`; writes `frameA`; may throw or return |
| `h = v` / `h = e` | the use site; `h` is a fresh temporary carrying the value into the rest of the use | |
| `B` (abstract statement) | the rest, after the use | reads `h`, `footprintB`; writes `frameB`; may throw or return |
| observed | `relevant`, `v`, `h`, return value, exception | |

The use site sits inside the conditional, so the theorem covers "check, then use under the check". `e` is
evaluated unconditionally at the definition in both programs, so the inline-temp problem with conditional holes
does not arise. `C`, `A` and `B` may complete abruptly, and then the use is not reached in either program.

## Assumptions of the main theorem (A2-main)

| Constraint | Kind | Meaning |
|---|---|---|
| `\disjoint(v, frameE)`, `\disjoint(v, footprintE)`, `\disjoint(h, frameE/footprintE)`, `\disjoint(v, frameC)`, `\disjoint(h, frameC/footprintC)`, `\disjoint(h, frameA/footprintA)` | [J]/[S] | `e` and the check do not mention the local `v`, and `h` is fresh. For called methods this is guaranteed by Java (callees cannot touch caller locals). |
| `\disjoint(v, frameA)` | [S] | `v` is not reassigned between the check and the use |
| `\disjoint(frameE, footprintE)` | [A] | **`e` does not change its own inputs.** Excludes `it.next()`, counters, and calls that allocate a fresh result (`getParameterTypes()` returns a fresh copy): allocation writes the allocator state the result depends on. |
| `\disjoint(frameC, footprintE)`, `\disjoint(frameA, footprintE)` | [A] | **Nothing between the two evaluations changes `e`'s inputs**: the receiver, the arguments and the state `e` reads (the map entry in Case 4). Interference by another thread at that point is part of `A`'s frame. |
| `\disjoint(frameE, relevant)`, `\disjoint(frameE, footprintB)` | [A], see below | The side effects of the additional evaluation of `e` are unobservable. |

**Not assumed:**
- `e` may throw. Whether it throws is a function of its inputs, and these are unchanged, so the second
  evaluation throws iff the first did. Since the first did not (otherwise the use is not reached), neither does
  the second.
- `e` need not be pure. It may have side effects, as long as they are unobservable or (see below) idempotent.
- No assumption about aliasing: location sets are abstract.

**Weaker condition, not proved.** With observable but idempotent effects (nothing writes `frameE` between the two
evaluations), the second evaluation rewrites the same values, so the programs should be equivalent. KeY-AE has no
rule for applying the same abstract update twice (`U_e || U_e = U_e`), so model `A2-W-idempotent-effects` stays
open. The open goal contains only that difference; see probe `probes/Pa-reeval-det` and the goal file.
Idempotence also fails in real Java when `e` allocates.

**Model `A2-main`**: A2 main theorem. Exact source: [`models/A2/A2-main.aer`](models/A2/A2-main.aer). KeY: OPEN, 6555 nodes, 3 open goals, 108.821 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(v, frameE) &amp;&amp;
  @   \disjoint(v, footprintE) &amp;&amp;
  @   \disjoint(h, frameE) &amp;&amp;
  @   \disjoint(h, footprintE) &amp;&amp;
  @   \disjoint(v, frameC) &amp;&amp;
  @   \disjoint(h, frameC) &amp;&amp;
  @   \disjoint(h, footprintC) &amp;&amp;
  @   \disjoint(h, frameA) &amp;&amp;
  @   \disjoint(h, footprintA) &amp;&amp;
  @   \disjoint(v, frameA) &amp;&amp;
  @   \disjoint(frameE, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameA, footprintE) &amp;&amp;
  @   \disjoint(frameE, relevant) &amp;&amp;
  @   \disjoint(frameE, footprintB);
  @*/

v = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
if ((/*@ assignable frameC;
    @ accessible v, footprintC;
    @ exceptional_behavior requires throwsExcC(v, \value(footprintC));
    @*/
   \abstract_expression boolean c)) {
    /*@ assignable frameA;
      @ accessible v, footprintA;
      @ exceptional_behavior requires throwsExcA(v, \value(footprintA));
      @ return_behavior requires returnsA(v, \value(footprintA));
      @*/
    \abstract_statement A;
    h = v;
    /*@ assignable frameB;
      @ accessible h, footprintB;
      @ exceptional_behavior requires throwsExcB(h, \value(footprintB));
      @ return_behavior requires returnsB(h, \value(footprintB));
      @*/
    \abstract_statement B;
} else {
    /*@ assignable frameEl;
      @ accessible footprintEl;
      @ exceptional_behavior requires throwsExcEl(\value(footprintEl));
      @ return_behavior requires returnsEl(\value(footprintEl));
      @*/
    \abstract_statement Els;
}</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(v, frameE) &amp;&amp;
  @   \disjoint(v, footprintE) &amp;&amp;
  @   \disjoint(h, frameE) &amp;&amp;
  @   \disjoint(h, footprintE) &amp;&amp;
  @   \disjoint(v, frameC) &amp;&amp;
  @   \disjoint(h, frameC) &amp;&amp;
  @   \disjoint(h, footprintC) &amp;&amp;
  @   \disjoint(h, frameA) &amp;&amp;
  @   \disjoint(h, footprintA) &amp;&amp;
  @   \disjoint(v, frameA) &amp;&amp;
  @   \disjoint(frameE, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameA, footprintE) &amp;&amp;
  @   \disjoint(frameE, relevant) &amp;&amp;
  @   \disjoint(frameE, footprintB);
  @*/

v = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
if ((/*@ assignable frameC;
    @ accessible v, footprintC;
    @ exceptional_behavior requires throwsExcC(v, \value(footprintC));
    @*/
   \abstract_expression boolean c)) {
    /*@ assignable frameA;
      @ accessible v, footprintA;
      @ exceptional_behavior requires throwsExcA(v, \value(footprintA));
      @ return_behavior requires returnsA(v, \value(footprintA));
      @*/
    \abstract_statement A;
    h = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
    /*@ assignable frameB;
      @ accessible h, footprintB;
      @ exceptional_behavior requires throwsExcB(h, \value(footprintB));
      @ return_behavior requires returnsB(h, \value(footprintB));
      @*/
    \abstract_statement B;
} else {
    /*@ assignable frameEl;
      @ accessible footprintEl;
      @ exceptional_behavior requires throwsExcEl(\value(footprintEl));
      @ return_behavior requires returnsEl(\value(footprintEl));
      @*/
    \abstract_statement Els;
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


## Derived condition and assessment of the document's condition

The document requires that "the retrieved value and its relevant properties remain stable between the check and
the use" and that "reevaluation introduces no observable side effects or different exceptions". Deriving the
condition from the schema gives the following.

- **Same value and same completion of the second evaluation.** Determinism means `e`'s result and whether it throws
  are functions of the state it reads. It is therefore sufficient that nothing between the two evaluations (`C`,
  `A`, another thread, or `e` itself) writes what `e` reads: `footprintE` is disjoint from `frameC`, `frameA` and
  `frameE`. "No different exceptions" needs no separate assumption, because it follows from the same inputs.
  Necessity: dropping any one of the three disjointness facts gives a counterexample (N1, N2, N3 below). These
  frame conditions are **sufficient, not necessary**. An `e` whose writes to its own inputs do not change its result
  (a memoizing getter, lazy initialization) is also fine but violates `\disjoint(frameE, footprintE)`. The exact
  condition ("the second evaluation yields the same value") is a behavioural property that has no frame
  formulation.
- **Effects of the extra evaluation.** It suffices that they are unobservable (`frameE` disjoint from `relevant` and
  from what `B` reads) **or** idempotent (nothing writes `frameE` in between; then the second evaluation writes the
  same values again). Neither condition implies the other. Dropping both gives a counterexample (N4).
- **No reassignment of `v`** [S] (N5).
- **Not needed:** purity of `e`, absence of exceptions in `e`, `C`, `A` or `B`, or any aliasing restriction.

**What is machine-checked.** KeY proves the theorem with `e` side-effect free (`assignable \nothing`; `e` may still
read the heap and throw): **A2-S-side-effect-free**. The general condition (effects allowed but unobservable,
A2-main, or idempotent, A2-W) is **open because of a prover limitation**. The new probes `exp/xa` (X1–X4)
additionally assumed that `e`'s frame is disjoint from the frames of `B`, of `C`/`A`, of all other parts, and even
from every other frame and footprint (a fully private effect). Every variant still stops with the same 3 open
goals. KeY-AE has no rule that commutes or drops an abstract update (`U_e`) past a later abstract update (`U_B`).
It can drop an update only directly in front of the term it does not affect, so no frame condition helps.

Complete declarations of `A2-S-side-effect-free` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frameE` | not observed |
| abstract location set | `footprintE` | not observed |
| abstract location set | `frameC` | not observed |
| abstract location set | `footprintC` | not observed |
| abstract location set | `frameA` | not observed |
| abstract location set | `footprintA` | not observed |
| abstract location set | `frameB` | not observed |
| abstract location set | `footprintB` | not observed |
| abstract location set | `frameEl` | not observed |
| abstract location set | `footprintEl` | not observed |
| predicate (uninterpreted) | `throwsExcE` | `(any)` |
| predicate (uninterpreted) | `throwsExcC` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcA` | `(any, any)` |
| predicate (uninterpreted) | `returnsA` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcB` | `(any, any)` |
| predicate (uninterpreted) | `returnsB` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcEl` | `(any)` |
| predicate (uninterpreted) | `returnsEl` | `(any)` |
| program variable | `v` | `int`; compared after the run (index 1) |
| program variable | `h` | `int`; compared after the run (index 2) |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Status

**Proved only under stronger conditions:** side-effect-free `e` (A2-S). The gap to the derived general condition
(effects unobservable or idempotent) is **open: prover limitation**. A Java witness and the semantic argument
above support the general condition, but nothing beyond A2-S is machine-checked.


### What KeY establishes for A2

- **A2-main (side effects allowed but unobservable): NOT PROVED.** KeY result: OPEN, 6555 nodes, 3 open goals, 108.821 s, Java int. It is not a
  step limit: the proof search stops with 3 open goals. In each one the after-version contains the second
  abstract update of `e`, applied after `A`'s update, and KeY would have to show that this update leaves
  `\value(footprintB)` and `\value(relevant)` unchanged. That follows from `\disjoint(frameE, footprintB)` and
  `\disjoint(frameE, relevant)`, but KeY-AE has no rule that drops an abstract update under a disjoint location set
  when another abstract update sits between it and the use. The semantic argument above is a pen-and-paper proof
  only and is **not** machine-checked.
- **A2-S-side-effect-free: PROVED.** CLOSED, 6192 nodes, 0 open goals, 66.642 s, Java int. This is the same model with `e` declared
  `assignable \nothing`. `e` may still read arbitrary heap state (`footprintE`) and throw (`throwsExcE`), and
  `C`, `A`, `B` are unrestricted apart from the [A] stability constraints and the [S] no-reassignment constraint. This is
  the machine-checked conditional theorem for A2. It covers getters, `Map.get`, `String.length()` and similar
  calls that have no side effects.
- The difference between the two (effects that exist but are never observed, e.g. caching or lazy
  initialisation) is the only part that remains unproved.

## Results

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `A2-main` | main | A2 main theorem. locals, no reassignment of v, stability of e's inputs, re-evaluation side effects unobservable; e, C, A, B may throw / return | OPEN, 6555 nodes, 3 open goals, 108.821 s, Java int | open (KeY leaves open goals) |
| `A2-S-side-effect-free` | variant | Stronger assumption: e is side-effect free (may read the heap and throw). e assignable \nothing; C and A do not change e's inputs; v not reassigned | CLOSED, 6192 nodes, 0 open goals, 66.642 s, Java int | **proved** |
| `A2-W-idempotent-effects` | variant | Weaker: e's side effects observable but idempotent (nothing else writes frameE between the evaluations). replaces 'unobservable effects' by 'C and A do not write frameE' | OPEN, 7652 nodes, 9 open goals, 151.657 s, Java int | open (KeY leaves open goals) |
| `A2-N1-e-writes-own-footprint` | neg | e modifies its own inputs (e.g. it.next(), counter.incrementAndGet(), a call that allocates). drops \disjoint(frameE, footprintE) | OPEN, 8322 nodes, 12 open goals, 441.524 s, Java int | **counterexample** (`A2-N1-e-writes-own-footprint`) |
| `A2-N2-A-writes-e-footprint` | neg | code between the evaluations changes e's inputs (e.g. map.put(k, ...), or another thread). drops \disjoint(frameA, footprintE) | OPEN, 7830 nodes, 12 open goals, 278.925 s, Java int | **counterexample** (`A2-N2-A-writes-e-footprint`) |
| `A2-N3-guard-writes-e-footprint` | neg | the guard changes e's inputs. drops \disjoint(frameC, footprintE) | OPEN, 8324 nodes, 12 open goals, 220.628 s, Java int | **counterexample** (`A2-N3-guard-writes-e-footprint`) |
| `A2-N4-e-effects-observable` | neg | e's side effects are observable and may be clobbered (no unobservability, no idempotence condition). drops \disjoint(frameE, relevant) and \disjoint(frameE, footprintB) | OPEN, 7177 nodes, 9 open goals, 136.258 s, Java int | **counterexample** (`A2-N4-e-effects-observable`) |
| `A2-N5-A-reassigns-v` | neg | the local v is reassigned between the check and the use. drops \disjoint(v, frameA) | OPEN, 7701 nodes, 9 open goals, 171.128 s, Java int | **counterexample** (`A2-N5-A-reassigns-v`) |


## Counterexamples

- **DIFFERENT** `A2-N1-e-writes-own-footprint` (cex/Phase2Cex.java): e = it.next(): v = it.next(); if (v != null) use(v)  ->  use(it.next()) / before: returns 1 / after : returns 2
- **DIFFERENT** `A2-N2-A-writes-e-footprint` (cex/Phase2Cex.java): v = map.get(k); if (v != null) { <other thread removes k>; use(v) }  ->  use(map.get(k)) / before: returns 8 / after : throws NullPointerException
- **DIFFERENT** `A2-N3-guard-writes-e-footprint` (cex/Phase2Cex.java): v = list.size(); if (v > 0 && list.add("x")) use(v)  ->  use(list.size()) / before: returns 1 / after : returns 2
- **DIFFERENT** `A2-N4-e-effects-observable` (cex/Phase2Cex.java): e = lookup() which records each call; observable: number of calls / before: returns 1 / after : returns 2
- **DIFFERENT** `A2-N5-A-reassigns-v` (cex/Phase2Cex.java): v = map.get(k); if (v != null) { v = 0; use(v) }  ->  ... use(map.get(k)) / before: returns 0 / after : returns 7

Allocation (relevant to A1 and A2, Case 7):
- `A-fresh-object-mutated` and `A-fresh-object-identity` show that a call returning a **fresh copy** (`clone()`,
  `Method.getParameterTypes()`) breaks equivalence when the use mutates the result or compares identity.
- `A-fresh-object-content-only (Case 7)` shows that it is harmless when the uses only read the contents
  (`.length`, `[0]`), as in Case 7.

The proved theorem does not cover this content-only case, because a fresh result violates
`\disjoint(frameE, footprintE)`. Case 7 therefore needs an additional, unformalized argument: the uses read only
the array contents, and each copy has the same contents.

## Coverage of document examples

The machine-checked theorem behind the rows below is **A2-S-side-effect-free**, because A2-main is not proved.
It applies because the re-evaluated call has no side effects: `HashMap.get` and `Map.get` on the maps in these
cases. A `LinkedHashMap` in *access order* would be an exception, because its `get` reorders entries: that is an
observable side effect, so only the unproved A2-main condition would cover it.

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 A2 example (`map.get(k)` checked, then re-fetched) | A2-S-side-effect-free | the map entry does not change between the two `get` calls (no `put`/`remove` in between, no concurrent modification). `HashMap.get` has no side effects. |
| Case 4 (`partitionToFileGroupsMap.get(partition)`) | A2-S-side-effect-free (`C` is `fileGroups == null \|\| fileGroups.isEmpty()`, `A` is empty, the use is the `ArrayList` constructor argument) | Same as the document: no concurrent modification of the map between the lookups. This is an assumption about the environment; the proof cannot discharge it. |

---

# A1: Local variable elimination

**Document (Section 3).** Before (verifiable): `String n = m.getName(); if (n.length() > 3) use(n.substring(3));`.
After: `if (m.getName().length() > 3) use(m.getName().substring(3));`. Cases 2, 6 and 7 are the Phase 1
instances.

## General formalization

```
before:  v = e;  g = v;  if (C[g]) { A;  h = v;  B } else { Els }
after :          g = e;  if (C[g]) { A;  h = e;  B } else { Els }
```

The first occurrence of `v` is the operand of the check (`n` in `n.length() > 3`). It is the first thing
evaluated after the definition, so in the transformed program `e` is evaluated at exactly the same point (`g`
carries the value into the check). The second occurrence is the use under the check. After the transformation
`v` no longer exists: it is dead and no part reads it.

Elements and specifications are as in A2 (`e`, `c`, `A`, `B`, `Els`). Additionally:

| Constraint | Kind | Meaning |
|---|---|---|
| `\disjoint(v, relevant)`, `\disjoint(v, footprintC/footprintA/footprintB/footprintEl)`, `\disjoint(v, frameA)` | [S] | **every** occurrence of `v` is replaced. `v` is not read anywhere else and not observable afterwards. |
| stability and unobservability | [A] | as in A2: `e` does not change its own inputs; `C` and `A` do not change `e`'s inputs; effects of the extra evaluation are unobservable |

More than two occurrences follow by induction. Apply the A2 lemma once per later occurrence (keeping `v`), then
remove the dead definition `v = e; g = v` into `g = e` (A1 with no further uses). The base and the step are the
two mechanized theorems; the induction itself is a meta-argument.

**Model `A1-main`**: A1 main theorem. Exact source: [`models/A1/A1-main.aer`](models/A1/A1-main.aer). KeY: OPEN, 7424 nodes, 3 open goals, 137.726 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(v, frameE) &amp;&amp;
  @   \disjoint(v, footprintE) &amp;&amp;
  @   \disjoint(g, frameE) &amp;&amp;
  @   \disjoint(g, footprintE) &amp;&amp;
  @   \disjoint(h, frameE) &amp;&amp;
  @   \disjoint(h, footprintE) &amp;&amp;
  @   \disjoint(v, frameC) &amp;&amp;
  @   \disjoint(g, frameC) &amp;&amp;
  @   \disjoint(h, frameC) &amp;&amp;
  @   \disjoint(h, footprintC) &amp;&amp;
  @   \disjoint(g, frameA) &amp;&amp;
  @   \disjoint(h, frameA) &amp;&amp;
  @   \disjoint(h, footprintA) &amp;&amp;
  @   \disjoint(v, relevant) &amp;&amp;
  @   \disjoint(v, footprintC) &amp;&amp;
  @   \disjoint(v, footprintA) &amp;&amp;
  @   \disjoint(v, footprintB) &amp;&amp;
  @   \disjoint(v, frameA) &amp;&amp;
  @   \disjoint(v, footprintEl) &amp;&amp;
  @   \disjoint(frameE, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameA, footprintE) &amp;&amp;
  @   \disjoint(frameE, relevant) &amp;&amp;
  @   \disjoint(frameE, footprintB);
  @*/

v = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
g = v;
if ((/*@ assignable frameC;
    @ accessible g, footprintC;
    @ exceptional_behavior requires throwsExcC(g, \value(footprintC));
    @*/
   \abstract_expression boolean c)) {
    /*@ assignable frameA;
      @ accessible g, footprintA;
      @ exceptional_behavior requires throwsExcA(g, \value(footprintA));
      @ return_behavior requires returnsA(g, \value(footprintA));
      @*/
    \abstract_statement A;
    h = v;
    /*@ assignable frameB;
      @ accessible h, footprintB;
      @ exceptional_behavior requires throwsExcB(h, \value(footprintB));
      @ return_behavior requires returnsB(h, \value(footprintB));
      @*/
    \abstract_statement B;
} else {
    /*@ assignable frameEl;
      @ accessible footprintEl;
      @ exceptional_behavior requires throwsExcEl(\value(footprintEl));
      @ return_behavior requires returnsEl(\value(footprintEl));
      @*/
    \abstract_statement Els;
}</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(v, frameE) &amp;&amp;
  @   \disjoint(v, footprintE) &amp;&amp;
  @   \disjoint(g, frameE) &amp;&amp;
  @   \disjoint(g, footprintE) &amp;&amp;
  @   \disjoint(h, frameE) &amp;&amp;
  @   \disjoint(h, footprintE) &amp;&amp;
  @   \disjoint(v, frameC) &amp;&amp;
  @   \disjoint(g, frameC) &amp;&amp;
  @   \disjoint(h, frameC) &amp;&amp;
  @   \disjoint(h, footprintC) &amp;&amp;
  @   \disjoint(g, frameA) &amp;&amp;
  @   \disjoint(h, frameA) &amp;&amp;
  @   \disjoint(h, footprintA) &amp;&amp;
  @   \disjoint(v, relevant) &amp;&amp;
  @   \disjoint(v, footprintC) &amp;&amp;
  @   \disjoint(v, footprintA) &amp;&amp;
  @   \disjoint(v, footprintB) &amp;&amp;
  @   \disjoint(v, frameA) &amp;&amp;
  @   \disjoint(v, footprintEl) &amp;&amp;
  @   \disjoint(frameE, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameA, footprintE) &amp;&amp;
  @   \disjoint(frameE, relevant) &amp;&amp;
  @   \disjoint(frameE, footprintB);
  @*/

g = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
if ((/*@ assignable frameC;
    @ accessible g, footprintC;
    @ exceptional_behavior requires throwsExcC(g, \value(footprintC));
    @*/
   \abstract_expression boolean c)) {
    /*@ assignable frameA;
      @ accessible g, footprintA;
      @ exceptional_behavior requires throwsExcA(g, \value(footprintA));
      @ return_behavior requires returnsA(g, \value(footprintA));
      @*/
    \abstract_statement A;
    h = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
    /*@ assignable frameB;
      @ accessible h, footprintB;
      @ exceptional_behavior requires throwsExcB(h, \value(footprintB));
      @ return_behavior requires returnsB(h, \value(footprintB));
      @*/
    \abstract_statement B;
} else {
    /*@ assignable frameEl;
      @ accessible footprintEl;
      @ exceptional_behavior requires throwsExcEl(\value(footprintEl));
      @ return_behavior requires returnsEl(\value(footprintEl));
      @*/
    \abstract_statement Els;
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


## Derived condition and assessment of the document's condition

The document's condition for A1 ("repeated evaluations produce behaviourally equivalent results and introduce no
observable side effects or different exceptions; receiver and arguments remain stable") is the right *kind* of
condition. Made precise, it is the A2 condition applied to every replaced occurrence, plus the syntactic
requirement that **every** occurrence of `v` is replaced. Leaving one occurrence makes the name bind to something
else or not compile (N4). The first occurrence (the check operand) is evaluated at the definition point in both
versions, so it needs no condition. Only later occurrences are re-evaluations. A1 adds no condition beyond A2's.

Complete declarations of `A1-S-side-effect-free` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frameE` | not observed |
| abstract location set | `footprintE` | not observed |
| abstract location set | `frameC` | not observed |
| abstract location set | `footprintC` | not observed |
| abstract location set | `frameA` | not observed |
| abstract location set | `footprintA` | not observed |
| abstract location set | `frameB` | not observed |
| abstract location set | `footprintB` | not observed |
| abstract location set | `frameEl` | not observed |
| abstract location set | `footprintEl` | not observed |
| predicate (uninterpreted) | `throwsExcE` | `(any)` |
| predicate (uninterpreted) | `throwsExcC` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcA` | `(any, any)` |
| predicate (uninterpreted) | `returnsA` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcB` | `(any, any)` |
| predicate (uninterpreted) | `returnsB` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcEl` | `(any)` |
| predicate (uninterpreted) | `returnsEl` | `(any)` |
| program variable | `v` | `int`; not compared |
| program variable | `g` | `int`; compared after the run (index 1) |
| program variable | `h` | `int`; compared after the run (index 2) |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Status

**Proved only under stronger conditions:** side-effect-free `e` (A1-S, one re-evaluated occurrence). The general
condition (unobservable or idempotent effects) is **open: prover limitation**, as in A2. Several occurrences
(Case 6) follow from the single-occurrence theorem by an induction that is **not** machine-checked.


### What KeY establishes for A1

- **A1-main (side effects of `e` allowed but unobservable): NOT PROVED.** KeY result: OPEN, 7424 nodes, 3 open goals, 137.726 s, Java int. The
  search stops (no step limit is reached) with 3 open goals of the same kind as in A2: one version contains an
  extra abstract update of `e`, which is harmless only because its frame is disjoint from what is read or observed
  later, and KeY-AE cannot drop it through the intervening abstract updates.
- **A1-W-idempotent-effects: NOT PROVED** (OPEN, 7845 nodes, 9 open goals, 156.667 s, Java int), for the same reason (A2 section).
- **A1-S-side-effect-free: PROVED.** CLOSED, 6431 nodes, 0 open goals, 68.984 s, Java int. `e` is `assignable \nothing` but may read
  arbitrary heap state and throw. All other constraints are as in A1-main. This is the machine-checked
  conditional theorem for A1.
- `A1-N4-v-still-read-later` crashed KeY-AE ("Type analysis for general expressions is currently not implemented";
  `v` is mentioned only in `B`'s specification in the after-program), so it has no KeY verdict. In Java a leftover
  `v` either does not compile (the declaration is gone) or silently binds to a field `v`. The Java counterexample
  `A1-N4` shows the second case.

## Results

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `A1-main` | main | A1 main theorem. every occurrence of v replaced (v dead), stability of e's inputs, re-evaluation effects unobservable | OPEN, 7424 nodes, 3 open goals, 137.726 s, Java int | open (KeY leaves open goals) |
| `A1-S-side-effect-free` | variant | Stronger assumption: e is side-effect free (may read the heap and throw). e assignable \nothing; C and A do not change e's inputs; v dead | CLOSED, 6431 nodes, 0 open goals, 68.984 s, Java int | **proved** |
| `A1-W-idempotent-effects` | variant | Weaker: e's side effects observable but idempotent. replaces unobservability by 'C and A do not write frameE' | OPEN, 7845 nodes, 9 open goals, 156.667 s, Java int | open (KeY leaves open goals) |
| `A1-N1-e-writes-own-footprint` | neg | e modifies its own inputs. drops \disjoint(frameE, footprintE) | OPEN, 8561 nodes, 12 open goals, 457.073 s, Java int | **counterexample** (`A2-N1-e-writes-own-footprint`) |
| `A1-N2-A-writes-e-footprint` | neg | receiver/arguments change between the evaluations (other code or another thread). drops \disjoint(frameA, footprintE) | OPEN, 8118 nodes, 12 open goals, 256.169 s, Java int | **counterexample** (`A2-N2-A-writes-e-footprint`) |
| `A1-N3-e-effects-observable` | neg | e's side effects observable. drops unobservability | OPEN, 7822 nodes, 9 open goals, 152.643 s, Java int | **counterexample** (`A2-N4-e-effects-observable`) |
| `A1-N4-v-still-read-later` | neg | an occurrence of v is left (B still reads v) but its definition is removed. drops \disjoint(v, footprintB) | CRASH: Error: Type analysis for general expressions is currently not implemented: de.uka.ilkd.key.java.recoderext.AbstractExpression@473c491 <de.uka.ilkd.key.java.reco | **counterexample** (`A1-N4-v-still-read-later`) |


## Counterexamples

A1-N1 to N3 have the same phenomena as A2 and reuse its counterexamples (iterator, intervening `remove` by
another thread, logged calls). A1-N4 has its own: if an occurrence is left and the declaration is removed, Java
either rejects the program or, worse, the name silently binds to a **field** of the same name.

- **DIFFERENT** `A2-N1-e-writes-own-footprint` (cex/Phase2Cex.java): e = it.next(): v = it.next(); if (v != null) use(v)  ->  use(it.next()) / before: returns 1 / after : returns 2
- **DIFFERENT** `A2-N2-A-writes-e-footprint` (cex/Phase2Cex.java): v = map.get(k); if (v != null) { <other thread removes k>; use(v) }  ->  use(map.get(k)) / before: returns 8 / after : throws NullPointerException
- **DIFFERENT** `A2-N4-e-effects-observable` (cex/Phase2Cex.java): e = lookup() which records each call; observable: number of calls / before: returns 1 / after : returns 2
- **DIFFERENT** `A1-N4-v-still-read-later` (cex/Phase2Cex.java): String name = m.getName(); ... ; return name   (name also a field)  ->  return name resolves to the field / before: returns local / after : returns field

## Coverage of document examples

The machine-checked theorem behind the rows below is **A1-S-side-effect-free**, because A1-main is not proved.
It applies because `Method.getName()` and `Field.getName()` only return a field and have no side effects.

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 A1 example (`m.getName()`) | A1-S-side-effect-free | `Method.getName()` returns the same `String` (an interned field) and has no side effects. `m` is not reassigned in between. |
| Case 2 (`field.getName()` in `startsWith` check and `substring`) | A1-S-side-effect-free (the use is inside `try`, under a second condition; both are part of `A`) | as above; `Field.getName()` stable |
| Case 6 (`method.getName()`, three occurrences) | A1-S-side-effect-free per occurrence; the combination is a (not machine-checked) induction | as above |
| Case 7 (`constructor.getParameterTypes()`) | **not covered by the proved theorem.** `getParameterTypes()` returns a fresh copy each call, so it writes the allocator state it depends on (`\disjoint(frameE, footprintE)` fails). | The transformation is still correct for Case 7, because the uses only read `.length` and `[0]` of the copy (`A-fresh-object-content-only`: same). It would be incorrect if the array were mutated or compared by identity (`A-fresh-object-mutated`, `A-fresh-object-identity`: different). Not mechanized. |

---

# A3: Expression-to-variable substitution

**Document (Section 3).** Before (verifiable): `if (s.length() > 1) use(s.charAt(0));`.
After: `int len = s.length(); if (len > 1) use(s.charAt(0));`. Case 14 is the Phase 1 instance. There the local
`hostLen = host.length()` already exists at the top of the method, with code in between (an early return for
`ipv4`, a `StringBuilder` allocation).

Two shapes:

1. **Fresh local at the use** (the document's literal example): `g = e` becomes `len = e; g = len`. This is
   Extract Variable with no movement of `e`. Proved without any condition other than `len` being fresh
   (`A3-fresh-local-at-use`).
2. **Reuse of an earlier local** (Case 14). This is the A2 lemma in the opposite direction: one evaluation of
   `e` is *removed*.

```
before:  x = e;  Mid;  g = e;  Post
after :  x = e;  Mid;  g = x;  Post
```

| Element | Specification |
|---|---|
| `e` (abstract expression) | writes `frameE`, reads `footprintE`, may throw |
| `Mid` (abstract statement) | everything between the definition of `x` and the check; reads `x`; may throw or return |
| `Post` (abstract statement) | the rest (the check and what follows); reads `g`, `x` |

| Constraint | Kind | Meaning |
|---|---|---|
| `\disjoint(x, frameMid)` | [S] | the stored local is not reassigned in between |
| `\disjoint(frameE, footprintE)` | [A] | `e` does not change its own inputs |
| `\disjoint(frameMid, footprintE)` | [A] | `Mid` (or another thread) does not change `e`'s inputs: receiver and arguments are stable (`host` not reassigned; `String` immutable) |
| `\disjoint(frameE, relevant)`, `\disjoint(frameE, footprintPost)` | [A] | the effects of the removed evaluation were unobservable |
| `x`, `g` not mentioned by `e`; `g` fresh | [J]/[S] | |

`e` may throw. If it threw in the removed evaluation, it would have thrown already at the definition.

**Model `A3-main`**: A3 main theorem (stored value reused at a later check; Case 14 shape). Exact source: [`models/A3/A3-main.aer`](models/A3/A3-main.aer). KeY: OPEN, 4568 nodes, 3 open goals, 43.467 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(g, frameE) &amp;&amp;
  @   \disjoint(g, footprintE) &amp;&amp;
  @   \disjoint(g, frameMid) &amp;&amp;
  @   \disjoint(g, footprintMid) &amp;&amp;
  @   \disjoint(x, frameMid) &amp;&amp;
  @   \disjoint(frameE, footprintE) &amp;&amp;
  @   \disjoint(frameMid, footprintE) &amp;&amp;
  @   \disjoint(frameE, relevant) &amp;&amp;
  @   \disjoint(frameE, footprintPost);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
/*@ assignable frameMid;
  @ accessible x, footprintMid;
  @ exceptional_behavior requires throwsExcMid(x, \value(footprintMid));
  @ return_behavior requires returnsMid(x, \value(footprintMid));
  @*/
\abstract_statement Mid;
g = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
/*@ assignable framePost;
  @ accessible g, x, footprintPost;
  @ exceptional_behavior requires throwsExcPost(g, \value(footprintPost));
  @ return_behavior requires returnsPost(g, \value(footprintPost));
  @*/
\abstract_statement Post;</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(g, frameE) &amp;&amp;
  @   \disjoint(g, footprintE) &amp;&amp;
  @   \disjoint(g, frameMid) &amp;&amp;
  @   \disjoint(g, footprintMid) &amp;&amp;
  @   \disjoint(x, frameMid) &amp;&amp;
  @   \disjoint(frameE, footprintE) &amp;&amp;
  @   \disjoint(frameMid, footprintE) &amp;&amp;
  @   \disjoint(frameE, relevant) &amp;&amp;
  @   \disjoint(frameE, footprintPost);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
/*@ assignable frameMid;
  @ accessible x, footprintMid;
  @ exceptional_behavior requires throwsExcMid(x, \value(footprintMid));
  @ return_behavior requires returnsMid(x, \value(footprintMid));
  @*/
\abstract_statement Mid;
g = x;
/*@ assignable framePost;
  @ accessible g, x, footprintPost;
  @ exceptional_behavior requires throwsExcPost(g, \value(footprintPost));
  @ return_behavior requires returnsPost(g, \value(footprintPost));
  @*/
\abstract_statement Post;</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


## Derived condition and assessment of the document's condition

The document's condition ("the stored property remains valid at the substituted occurrences; moving or storing its
evaluation preserves observable behaviour") is again correct in kind. Derived precisely:
- **Fresh local at the use** (the document's own example): **no condition at all**. `A3-fresh-local-at-use` is
  proved with arbitrary `e` (side effects, exceptions).
- **Reuse of an earlier local** (Case 14): the removed evaluation must yield the stored value (`x` not reassigned
  [S], `Mid` and `e` do not change `e`'s inputs [A]), and its effects must have been unobservable or idempotent.
  Each condition is necessary in the sense that dropping it gives a counterexample (N1–N4). As in A2, the frame
  conditions are sufficient, not the weakest.

Complete declarations of `A3-S-side-effect-free` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frameE` | not observed |
| abstract location set | `footprintE` | not observed |
| abstract location set | `frameMid` | not observed |
| abstract location set | `footprintMid` | not observed |
| abstract location set | `framePost` | not observed |
| abstract location set | `footprintPost` | not observed |
| predicate (uninterpreted) | `throwsExcE` | `(any)` |
| predicate (uninterpreted) | `throwsExcMid` | `(any, any)` |
| predicate (uninterpreted) | `returnsMid` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcPost` | `(any, any)` |
| predicate (uninterpreted) | `returnsPost` | `(any, any)` |
| program variable | `x` | `int`; compared after the run (index 1) |
| program variable | `g` | `int`; compared after the run (index 2) |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Status

**General theorem proved** for the document's shape (fresh local at the use, no assumptions). For the reuse shape
(Case 14): **proved only under stronger conditions** (side-effect-free `e`, A3-S). The general condition is **open:
prover limitation** (same missing rule as in A2).


### What KeY establishes for A3

- **A3-main (side effects of `e` allowed but unobservable): NOT PROVED.** KeY result: OPEN, 4568 nodes, 3 open goals, 43.467 s, Java int. The
  search stops (no step limit is reached) with 3 open goals of the same kind as in A2: one version contains an
  extra abstract update of `e`, which is harmless only because its frame is disjoint from what is read or observed
  later, and KeY-AE cannot drop it through the intervening abstract updates.
- **A3-W-idempotent-effects: NOT PROVED** (OPEN, 5874 nodes, 9 open goals, 61.749 s, Java int), for the same reason (A2 section).
- **A3-S-side-effect-free: PROVED.** CLOSED, 4831 nodes, 0 open goals, 32.116 s, Java int. `e` is `assignable \nothing` but may read
  arbitrary heap state and throw. All other constraints are as in A3-main. This is the machine-checked
  conditional theorem for A3.
- `A3-fresh-local-at-use` (introducing a fresh local exactly at the use, `g = e` vs `len = e; g = len`): PROVED
  (CLOSED, 2257 nodes, 0 open goals, 13.309 s, Java int) with no assumption on `e` at all. Only the *reuse of an earlier* value needs the
  stability and effect conditions.

## Results

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `A3-main` | main | A3 main theorem (stored value reused at a later check; Case 14 shape). x not reassigned, Mid does not change e's inputs, e does not change its own inputs, effects of the removed evaluation unobservable | OPEN, 4568 nodes, 3 open goals, 43.467 s, Java int | open (KeY leaves open goals) |
| `A3-S-side-effect-free` | variant | Stronger assumption: e is side-effect free (may read the heap and throw). e assignable \nothing; Mid does not change e's inputs; x not reassigned | CLOSED, 4831 nodes, 0 open goals, 32.116 s, Java int | **proved** |
| `A3-W-idempotent-effects` | variant | Weaker: effects of the removed evaluation observable but idempotent. replaces unobservability by \disjoint(frameE, frameMid) | OPEN, 5874 nodes, 9 open goals, 61.749 s, Java int | open (KeY leaves open goals) |
| `A3-fresh-local-at-use` | variant | A3 with a fresh local introduced right at the use (doc example: int len = s.length(); if (len > 1) ...). len fresh and dead elsewhere; no other condition | CLOSED, 2257 nodes, 0 open goals, 13.309 s, Java int | **proved** |
| `A3-N1-Mid-reassigns-x` | neg | the stored local is reassigned in between (e.g. hostLen = ...). drops \disjoint(x, frameMid) | OPEN, 5037 nodes, 9 open goals, 72.25 s, Java int | **counterexample** (`A3-N1-Mid-reassigns-x`) |
| `A3-N2-Mid-writes-e-footprint` | neg | the receiver or arguments change in between (e.g. host = other; list.add(...)). drops \disjoint(frameMid, footprintE) | OPEN, 5765 nodes, 12 open goals, 94.737 s, Java int | **counterexample** (`A3-N2-Mid-writes-e-footprint`) |
| `A3-N3-e-writes-own-footprint` | neg | e modifies its own inputs. drops \disjoint(frameE, footprintE) | OPEN, 5753 nodes, 12 open goals, 144.131 s, Java int | **counterexample** (`A3-N3-e-writes-own-footprint`) |
| `A3-N4-e-effects-observable` | neg | the removed evaluation had observable side effects. drops unobservability | OPEN, 5814 nodes, 9 open goals, 65.332 s, Java int | **counterexample** (`A3-N4-e-effects-observable`) |


## Counterexamples

- **DIFFERENT** `A3-N1-Mid-reassigns-x` (cex/Phase2Cex.java): int len = s.length(); len = 0; if (s.length() > 1) ...  ->  if (len > 1) ... / before: returns true / after : returns false
- **DIFFERENT** `A3-N2-Mid-writes-e-footprint` (cex/Phase2Cex.java): int len = sb.length(); sb.append("xy"); if (sb.length() > 1) ...  ->  if (len > 1) / before: returns true / after : returns false
- **DIFFERENT** `A3-N3-e-writes-own-footprint` (cex/Phase2Cex.java): x = it.next(); ...; g = it.next()  ->  g = x / before: returns 2 / after : returns 1
- **DIFFERENT** `A3-N4-e-effects-observable` (cex/Phase2Cex.java): x = e(); ...; g = e()  ->  g = x, with e() recording each call / before: returns 2 / after : returns 1

## Coverage of document examples

The machine-checked theorem behind the rows below is **A3-S-side-effect-free** (A3-main is not proved). It
applies because `String.length()` has no side effects. `A3-fresh-local-at-use` (PROVED, no assumptions) covers the
Section 3 example where the local is introduced right at the use.

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 A3 example (`int len = s.length(); if (len > 1)`) | A3-fresh-local-at-use | none |
| Case 14 (`hostLen` computed at method start, reused in `if (hostLen > 1 && ...)` and `host.charAt(hostLen - 1)`) | A3-main, applied to each occurrence (machine-checked: A3-S-side-effect-free) | `host` is not reassigned in between (it is a parameter, not assigned); `String.length()` is pure and `String` is immutable. No concurrency concern: an immutable object and a local reference. |

---

# B1: Indirect predicate substitution

**Document (Section 3).** Before (verifiable): `int d = a.length - b.length; if (a.length == b.length) {...}`.
After: `int d = a.length - b.length; if (d == 0) {...}`. Case 9 is the Phase 1 instance. The document's condition
is "the predicates are semantically equivalent in the relevant execution context, accounting for arithmetic
behaviour, evaluation order, and side effects". That condition is correct but not a checkable condition. Below it
is replaced by an exact one.

## General schema

<table><tr><th>Before</th><th>After</th></tr><tr><td><pre>
if (E1 OP E2) { P } else { Q }
</pre></td><td><pre>
int d = E1 - E2;
if (d OP 0) { P } else { Q }
</pre></td></tr></table>

`OP` is one of `==`, `!=`, `<`, `<=`, `>`, `>=`. `E1` and `E2` are **arbitrary `int`-valued computations**: they
may read and write any heap location (including each other's inputs) and may throw. `P` and `Q` are arbitrary
statements (they may throw or return), and `d` is a fresh local. The Phase 2 study modelled only operand *values*
(locals `x`, `y`). Phase 3 generalizes this to operand *computations*. The Phase 2 value models, including the
document's shape where `d` already exists before the transformation, are kept and rerun (`models/B1v`).

## Deriving the condition

1. **Evaluation order.** In both versions `E1` is evaluated completely, then `E2` (JLS 15.7.1, 15.7.2), each
   exactly once, and no other code runs in between. Both versions therefore perform the same effects and throw
   the same exception, if any, before the comparison is reached. The only possible difference is the boolean
   value of the test.
2. **Value of the test.** For operand values `x`, `y` (Java ints), `x OP y` and `(x - y) OP 0` with Java's
   wrapping subtraction:
   - agree for **all** `x`, `y` when `OP` is `==` or `!=`: subtraction modulo 2^32 is a bijection in each
     argument, so `x - y == 0` iff `x == y`;
   - agree **if and only if** the mathematical difference `x - y` is an `int` when `OP` is `<`, `<=`, `>` or
     `>=`. If the difference overflows, the wrapped result has the opposite sign of the true difference and is
     never 0, so every ordering comparison flips.
3. Hence the transformation preserves behaviour for every `E1`, `E2`, `P`, `Q` iff, **whenever the comparison is
   reached**, `(\bigint)x - (\bigint)y` is in `int` range (ordering operators). No condition is needed for `==` and
   `!=`. Because the per-pair statement in step 2 is an equivalence, no weaker condition on the operand values
   exists. In particular the document's implicit requirement for `==` ("lengths are non-negative") is unnecessary.

Step 2 is machine-checked separately as six JML contracts (`lemmas/B1/B1Exact.java`), proved by KeY under Java
`int` semantics. For example:

```java
/*@ public normal_behavior
  @ ensures \result <==> \dl_inInt((\bigint)x - (\bigint)y);
  @*/
public static boolean lt(int x, int y) { return (x < y) == (x - y < 0); }
```

| Contract | Int semantics | KeY result |
|---|---|---|
| `ne(int,int)` | intRules:javaSemantics | CLOSED (proved), 481 nodes, OPEN GOALS 0 |
| `eq(int,int)` | intRules:javaSemantics | CLOSED (proved), 477 nodes, OPEN GOALS 0 |
| `ge(int,int)` | intRules:javaSemantics | CLOSED (proved), 768 nodes, OPEN GOALS 0 |
| `gt(int,int)` | intRules:javaSemantics | CLOSED (proved), 774 nodes, OPEN GOALS 0 |
| `le(int,int)` | intRules:javaSemantics | CLOSED (proved), 723 nodes, OPEN GOALS 0 |
| `lt(int,int)` | intRules:javaSemantics | CLOSED (proved), 725 nodes, OPEN GOALS 0 |

Source: `lemmas/B1/`, driver `driver/RunJML.java`.


The `ensures` clause is a biconditional. KeY therefore proves both directions: no overflow implies agreement
(sufficiency), and agreement implies no overflow (necessity). The same driver leaves two deliberately false
contracts open (`lemmas/sanity`), which confirms that a closed proof is not an artefact of the driver.

## Formalization

The operands are evaluated into fresh temporaries `t1`, `t2` by two abstract statements `E1`, `E2`. This is
exact: JLS evaluates a binary operator's operands left to right, completely, before the operator, and the
temporaries are fresh and dead afterwards. The no-overflow hypothesis refers to the operand *values* at the
comparison, so it is attached to `E2`'s normal completion. That is where both values first exist.

| Element | Specification | Kind |
|---|---|---|
| `E1` | `assignable \hasTo(t1), frame1; accessible footprint1`; throws iff `throws1(\value(footprint1))`; ensures `\dl_inInt(t1)` | the range fact is [J] (Java typing) |
| `E2` | `assignable \hasTo(t2), frame2; accessible footprint2`; throws iff `throws2(...)`; ensures `\dl_inInt(t2)` and, for ordering operators, `\dl_inInt((\bigint)t1 - (\bigint)t2)` | [J] range; [A] no overflow |
| `P`, `Q` | arbitrary frame and footprint; may throw or return | none |
| `d`, `t1`, `t2` | fresh locals: disjoint from every abstract location set | [J] |
| frames and footprints of `E1`, `E2`, `P`, `Q` | **no** disjointness assumed between them | none |

The range facts `\dl_inInt(t1)`, `\dl_inInt(t2)` state a Java guarantee that KeY-AE does not provide for locals
assigned by abstract statements. Without them KeY leaves goals in which the "int" operands are unbounded
(first run, `exp/b1-first-run-no-range`). An attempt to keep `E1 == E2` as abstract *expressions* in place crashed
KeY-AE (`exp/b1-second-run-expr-crash`), which is why temporaries are used for all six operators.

**Model `B1G-lt-no-overflow`**: B1 general, <: E1 < E2 vs d = E1 - E2; d < 0, arbitrary operand computations, no overflow of the difference. Exact source: [`models/B1/B1G-lt-no-overflow.aer`](models/B1/B1G-lt-no-overflow.aer). KeY: CLOSED, 6038 nodes, 0 open goals, 46.806 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(d, relevant) &amp;&amp;
  @   \disjoint(d, frame1) &amp;&amp;
  @   \disjoint(d, footprint1) &amp;&amp;
  @   \disjoint(d, frame2) &amp;&amp;
  @   \disjoint(d, footprint2) &amp;&amp;
  @   \disjoint(d, frameP) &amp;&amp;
  @   \disjoint(d, footprintP) &amp;&amp;
  @   \disjoint(d, frameQ) &amp;&amp;
  @   \disjoint(d, footprintQ) &amp;&amp;
  @   \disjoint(t1, relevant) &amp;&amp;
  @   \disjoint(t1, frame1) &amp;&amp;
  @   \disjoint(t1, footprint1) &amp;&amp;
  @   \disjoint(t1, frame2) &amp;&amp;
  @   \disjoint(t1, footprint2) &amp;&amp;
  @   \disjoint(t1, frameP) &amp;&amp;
  @   \disjoint(t1, footprintP) &amp;&amp;
  @   \disjoint(t1, frameQ) &amp;&amp;
  @   \disjoint(t1, footprintQ) &amp;&amp;
  @   \disjoint(t2, relevant) &amp;&amp;
  @   \disjoint(t2, frame1) &amp;&amp;
  @   \disjoint(t2, footprint1) &amp;&amp;
  @   \disjoint(t2, frame2) &amp;&amp;
  @   \disjoint(t2, footprint2) &amp;&amp;
  @   \disjoint(t2, frameP) &amp;&amp;
  @   \disjoint(t2, footprintP) &amp;&amp;
  @   \disjoint(t2, frameQ) &amp;&amp;
  @   \disjoint(t2, footprintQ);
  @*/

/*@ assignable \hasTo(t1), frame1;
  @ accessible footprint1;
  @ normal_behavior ensures \dl_inInt(t1);
  @ exceptional_behavior requires throws1(\value(footprint1));
  @ return_behavior requires false;
  @*/
\abstract_statement E1;
/*@ assignable \hasTo(t2), frame2;
  @ accessible footprint2;
  @ normal_behavior ensures \dl_inInt(t2) &amp;&amp; \dl_inInt((\bigint)t1 - (\bigint)t2);
  @ exceptional_behavior requires throws2(\value(footprint2));
  @ return_behavior requires false;
  @*/
\abstract_statement E2;
if (t1 &lt; t2) {
    /*@ assignable frameP;
      @ accessible footprintP;
      @ exceptional_behavior requires throwsP(\value(footprintP));
      @ return_behavior requires returnsP(\value(footprintP));
      @*/
    \abstract_statement P;
} else {
    /*@ assignable frameQ;
      @ accessible footprintQ;
      @ exceptional_behavior requires throwsQ(\value(footprintQ));
      @ return_behavior requires returnsQ(\value(footprintQ));
      @*/
    \abstract_statement Q;
}</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(d, relevant) &amp;&amp;
  @   \disjoint(d, frame1) &amp;&amp;
  @   \disjoint(d, footprint1) &amp;&amp;
  @   \disjoint(d, frame2) &amp;&amp;
  @   \disjoint(d, footprint2) &amp;&amp;
  @   \disjoint(d, frameP) &amp;&amp;
  @   \disjoint(d, footprintP) &amp;&amp;
  @   \disjoint(d, frameQ) &amp;&amp;
  @   \disjoint(d, footprintQ) &amp;&amp;
  @   \disjoint(t1, relevant) &amp;&amp;
  @   \disjoint(t1, frame1) &amp;&amp;
  @   \disjoint(t1, footprint1) &amp;&amp;
  @   \disjoint(t1, frame2) &amp;&amp;
  @   \disjoint(t1, footprint2) &amp;&amp;
  @   \disjoint(t1, frameP) &amp;&amp;
  @   \disjoint(t1, footprintP) &amp;&amp;
  @   \disjoint(t1, frameQ) &amp;&amp;
  @   \disjoint(t1, footprintQ) &amp;&amp;
  @   \disjoint(t2, relevant) &amp;&amp;
  @   \disjoint(t2, frame1) &amp;&amp;
  @   \disjoint(t2, footprint1) &amp;&amp;
  @   \disjoint(t2, frame2) &amp;&amp;
  @   \disjoint(t2, footprint2) &amp;&amp;
  @   \disjoint(t2, frameP) &amp;&amp;
  @   \disjoint(t2, footprintP) &amp;&amp;
  @   \disjoint(t2, frameQ) &amp;&amp;
  @   \disjoint(t2, footprintQ);
  @*/

/*@ assignable \hasTo(t1), frame1;
  @ accessible footprint1;
  @ normal_behavior ensures \dl_inInt(t1);
  @ exceptional_behavior requires throws1(\value(footprint1));
  @ return_behavior requires false;
  @*/
\abstract_statement E1;
/*@ assignable \hasTo(t2), frame2;
  @ accessible footprint2;
  @ normal_behavior ensures \dl_inInt(t2) &amp;&amp; \dl_inInt((\bigint)t1 - (\bigint)t2);
  @ exceptional_behavior requires throws2(\value(footprint2));
  @ return_behavior requires false;
  @*/
\abstract_statement E2;
d = t1 - t2;
if (d &lt; 0) {
    /*@ assignable frameP;
      @ accessible footprintP;
      @ exceptional_behavior requires throwsP(\value(footprintP));
      @ return_behavior requires returnsP(\value(footprintP));
      @*/
    \abstract_statement P;
} else {
    /*@ assignable frameQ;
      @ accessible footprintQ;
      @ exceptional_behavior requires throwsQ(\value(footprintQ));
      @ return_behavior requires returnsQ(\value(footprintQ));
      @*/
    \abstract_statement Q;
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


Complete declarations of `B1G-lt-no-overflow` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frame1` | not observed |
| abstract location set | `footprint1` | not observed |
| abstract location set | `frame2` | not observed |
| abstract location set | `footprint2` | not observed |
| abstract location set | `frameP` | not observed |
| abstract location set | `footprintP` | not observed |
| abstract location set | `frameQ` | not observed |
| abstract location set | `footprintQ` | not observed |
| predicate (uninterpreted) | `throws1` | `(any)` |
| predicate (uninterpreted) | `throws2` | `(any)` |
| predicate (uninterpreted) | `throwsP` | `(any)` |
| predicate (uninterpreted) | `returnsP` | `(any)` |
| predicate (uninterpreted) | `throwsQ` | `(any)` |
| predicate (uninterpreted) | `returnsQ` | `(any)` |
| program variable | `t1` | `int`; not compared |
| program variable | `t2` | `int`; not compared |
| program variable | `d` | `int`; not compared |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Results

General schema (operand computations):

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `B1G-eq-all-int` | main | B1 general, ==: E1 == E2 vs d = E1 - E2; d == 0, arbitrary operand computations, all int values. no condition beyond Java typing (operands may have any side effects and may throw) | CLOSED, 5875 nodes, 0 open goals, 54.659 s, Java int | **proved** |
| `B1G-ge-no-overflow` | main | B1 general, >=: E1 >= E2 vs d = E1 - E2; d >= 0, arbitrary operand computations, no overflow of the difference. the mathematical difference of the operand values is an int | CLOSED, 6032 nodes, 0 open goals, 56.824 s, Java int | **proved** |
| `B1G-gt-no-overflow` | main | B1 general, >: E1 > E2 vs d = E1 - E2; d > 0, arbitrary operand computations, no overflow of the difference. the mathematical difference of the operand values is an int | CLOSED, 5996 nodes, 0 open goals, 55.655 s, Java int | **proved** |
| `B1G-le-no-overflow` | main | B1 general, <=: E1 <= E2 vs d = E1 - E2; d <= 0, arbitrary operand computations, no overflow of the difference. the mathematical difference of the operand values is an int | CLOSED, 6040 nodes, 0 open goals, 56.328 s, Java int | **proved** |
| `B1G-lt-no-overflow` | main | B1 general, <: E1 < E2 vs d = E1 - E2; d < 0, arbitrary operand computations, no overflow of the difference. the mathematical difference of the operand values is an int | CLOSED, 6038 nodes, 0 open goals, 46.806 s, Java int | **proved** |
| `B1G-ne-all-int` | main | B1 general, !=: E1 != E2 vs d = E1 - E2; d != 0, arbitrary operand computations, all int values. no condition beyond Java typing (operands may have any side effects and may throw) | CLOSED, 5899 nodes, 0 open goals, 41.891 s, Java int | **proved** |
| `B1G-ge-unrestricted` | neg | B1 general, >=, without the no-overflow hypothesis. drops the no-overflow hypothesis | OPEN, 9491 nodes, 18 open goals, 83.314 s, Java int | **counterexample** (`B1-ge-all-int`) |
| `B1G-gt-unrestricted` | neg | B1 general, >, without the no-overflow hypothesis. drops the no-overflow hypothesis | OPEN, 9528 nodes, 18 open goals, 79.574 s, Java int | **counterexample** (`B1-gt-all-int`) |
| `B1G-le-unrestricted` | neg | B1 general, <=, without the no-overflow hypothesis. drops the no-overflow hypothesis | OPEN, 9516 nodes, 18 open goals, 84.491 s, Java int | **counterexample** (`B1-le-all-int`) |
| `B1G-lt-unrestricted` | neg | B1 general, <, without the no-overflow hypothesis. drops the no-overflow hypothesis | OPEN, 9511 nodes, 18 open goals, 71.212 s, Java int | **counterexample** (`B1-lt-all-int`) |


Value-level models from Phase 2 (operands are locals, `d` computed in both versions as in the document's
example; array models for Case 9), rerun with the Phase 3 driver:

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `B1-arrays-eq` | main | Case 9 shape with arrays: a.length == b.length vs d == 0 (a, b may be null). array lengths are non-negative and immutable; re-reading .length is stable | CLOSED, 5302 nodes, 0 open goals, 43.453 s, Java int | **proved** |
| `B1-arrays-gt` | main | Case 9 shape with arrays: a.length > b.length vs d > 0 (a, b may be null). array lengths are non-negative and immutable; re-reading .length is stable | CLOSED, 4705 nodes, 0 open goals, 51.602 s, Java int | **proved** |
| `B1-eq-all-int` | main | x == y  vs  (x - y) == 0, precondition: no precondition beyond x, y being ints. no precondition beyond x, y being ints | CLOSED, 4546 nodes, 0 open goals, 40.492 s, Java int | **proved** |
| `B1-ge-no-overflow` | main | x >= y  vs  (x - y) >= 0, precondition: the mathematical difference x - y is representable as an int (exact condition). the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4234 nodes, 0 open goals, 48.764 s, Java int | **proved** |
| `B1-ge-nonneg` | main | x >= y  vs  (x - y) >= 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths). x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4116 nodes, 0 open goals, 48.096 s, Java int | **proved** |
| `B1-gt-no-overflow` | main | x > y  vs  (x - y) > 0, precondition: the mathematical difference x - y is representable as an int (exact condition). the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4252 nodes, 0 open goals, 51.463 s, Java int | **proved** |
| `B1-gt-nonneg` | main | x > y  vs  (x - y) > 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths). x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4158 nodes, 0 open goals, 52.063 s, Java int | **proved** |
| `B1-le-no-overflow` | main | x <= y  vs  (x - y) <= 0, precondition: the mathematical difference x - y is representable as an int (exact condition). the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4264 nodes, 0 open goals, 52.294 s, Java int | **proved** |
| `B1-le-nonneg` | main | x <= y  vs  (x - y) <= 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths). x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4150 nodes, 0 open goals, 46.256 s, Java int | **proved** |
| `B1-lt-no-overflow` | main | x < y  vs  (x - y) < 0, precondition: the mathematical difference x - y is representable as an int (exact condition). the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4254 nodes, 0 open goals, 48.927 s, Java int | **proved** |
| `B1-lt-nonneg` | main | x < y  vs  (x - y) < 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths). x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4168 nodes, 0 open goals, 48.811 s, Java int | **proved** |
| `B1-ne-all-int` | main | x != y  vs  (x - y) != 0, precondition: no precondition beyond x, y being ints. no precondition beyond x, y being ints | CLOSED, 4562 nodes, 0 open goals, 43.84 s, Java int | **proved** |
| `B1-ge-all-int` | neg | x >= y  vs  (x - y) >= 0, precondition: no precondition beyond x, y being ints. no precondition beyond x, y being ints | OPEN, 8709 nodes, 18 open goals, 99.646 s, Java int | **counterexample** (`B1-ge-all-int`) |
| `B1-gt-all-int` | neg | x > y  vs  (x - y) > 0, precondition: no precondition beyond x, y being ints. no precondition beyond x, y being ints | OPEN, 8709 nodes, 18 open goals, 101.863 s, Java int | **counterexample** (`B1-gt-all-int`) |
| `B1-le-all-int` | neg | x <= y  vs  (x - y) <= 0, precondition: no precondition beyond x, y being ints. no precondition beyond x, y being ints | OPEN, 8722 nodes, 18 open goals, 103.345 s, Java int | **counterexample** (`B1-le-all-int`) |
| `B1-lt-all-int` | neg | x < y  vs  (x - y) < 0, precondition: no precondition beyond x, y being ints. no precondition beyond x, y being ints | OPEN, 8755 nodes, 18 open goals, 98.358 s, Java int | **counterexample** (`B1-lt-all-int`) |


## Counterexamples

- **DIFFERENT** `B1-lt-all-int x=2147483647 y=-1` (cex/Phase2Cex.java): x lt y  vs  (x - y) lt 0 / before: returns false / after : returns true
- **DIFFERENT** `B1-le-all-int x=2147483647 y=-1` (cex/Phase2Cex.java): x le y  vs  (x - y) le 0 / before: returns false / after : returns true
- **DIFFERENT** `B1-gt-all-int x=2147483647 y=-1` (cex/Phase2Cex.java): x gt y  vs  (x - y) gt 0 / before: returns true / after : returns false
- **DIFFERENT** `B1-ge-all-int x=2147483647 y=-1` (cex/Phase2Cex.java): x ge y  vs  (x - y) ge 0 / before: returns true / after : returns false


## Status

**General theorem proved** for all six operators, with arbitrary operand computations (side effects, exceptions,
aliasing) and arbitrary branches. The condition is "none" for `==`/`!=` and "the difference does not overflow"
for the ordering operators. That condition is both necessary and sufficient on the operand values (KeY lemma
above). The only modelling facts are [J] (`int` range of `int` values, fresh temporaries).

---

# B2: Method semantics encapsulation

**Document (Section 3).** Before (verifiable): `if (s != null && !s.isEmpty()) use(s.charAt(0));`.
After: `if (isNotEmpty(s)) use(s.charAt(0));`. Cases 11 and 12 (and Case 1 secondary) are the Phase 1 instances.

## General formalization

```
before:  <E: computes b from s>;         if (b) { T } else { F }
after :  b = helper(s);                   if (b) { T } else { F }
         private static boolean helper(String s) { boolean res = false; <E: computes res from s>; return res; }
```

`E` is one abstract statement used in both places, in the style of the bundled *Extract Method* model. Using the
same placeholder name means "the same code": the helper's body is the inline computation, with the result
variable renamed (`b` vs `res`) and the argument bound to the parameter `s`.

| Element | Specification |
|---|---|
| `E` | `assignable \hasTo(b) (resp. res), frameE; accessible s, footprintE`; throws iff `throwsExcE(s, \value(footprintE))`; cannot `return` (it is an expression in the original) |
| `T`, `F` | branches; may throw or return |
| `helper` | `private static`: the call is statically bound |

| Constraint | Kind | Meaning |
|---|---|---|
| helper is `private`/`static`/`final` (no overriding) | [S] | the call resolves to this body. Not expressible in AE beyond declaring it so; see the dispatch counterexample. |
| argument is a local variable (or another side-effect-free, stable expression) | [S] | the inline form may evaluate the argument several times and conditionally (`s != null && !s.isEmpty()` reads `s` twice); the call evaluates it once. For a non-trivial argument expression, the A1/A2 conditions apply. See `B2-argument-evaluated-twice`. |
| helper body = inline computation, **including** exceptions, null handling and side effects | [A] | the core applicability condition; negatives N1 to N3 |
| `\disjoint(s, frameE)`, `\disjoint(b, footprintE)` | [J] | the computation does not assign the argument variable and does not read its own result variable |
| `\disjoint(b, relevant)`: `b` is not observed | [J] | `b` is a local used only by the `if`. If `E` assigns `b` and then throws, `b` holds a partial value in the inline version and its old value after the call. The exception propagates and `b` is dead, so this difference cannot be observed. Comparing `b` anyway gives spurious open goals. |
| inside the helper: `\disjoint(res, relevant/footprintE/frameE)` and `\disjoint(res, footprintT/footprintF/frameT/frameF)` | [J] | `res` is the helper's local. Java scoping guarantees that the caller's code cannot read or write it. KeY keeps the callee's local in the symbolic state after the call returns, so this must be stated. Without the last four constraints B2-main stays open (18 goals, all of the form "T's footprint might contain `res`"). |

Not modelled by KeY at all: the extra stack frame. A deep call chain can hit a `StackOverflowError` one frame
earlier, and stack traces differ. Both are normally not considered observable behaviour. They are listed as
limitations.

**Model `B2-main`**: B2 main theorem: inline computation vs call of a non-overridable helper with the same body. Exact source: [`models/B2/B2-main.aer`](models/B2/B2-main.aer). KeY: CLOSED, 4150 nodes, 0 open goals, 19.896 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(b, relevant) &amp;&amp;
  @   \disjoint(b, footprintE) &amp;&amp;
  @   \disjoint(s, frameE) &amp;&amp;
  @   \disjoint(b, frameT) &amp;&amp;
  @   \disjoint(b, frameF);
  @*/

/*@ assignable \hasTo(b), frameE;
      @ accessible s, footprintE;
      @ exceptional_behavior requires throwsExcE(s, \value(footprintE));
      @ return_behavior requires false;
      @*/
    \abstract_statement E;
if (b) {
    /*@ assignable frameT;
      @ accessible footprintT;
      @ exceptional_behavior requires throwsExcT(\value(footprintT));
      @ return_behavior requires returnsT(\value(footprintT));
      @*/
    \abstract_statement T;
} else {
    /*@ assignable frameF;
      @ accessible footprintF;
      @ exceptional_behavior requires throwsExcF(\value(footprintF));
      @ return_behavior requires returnsF(\value(footprintF));
      @*/
    \abstract_statement F;
}</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(b, relevant) &amp;&amp;
  @   \disjoint(b, footprintE) &amp;&amp;
  @   \disjoint(s, frameE) &amp;&amp;
  @   \disjoint(b, frameT) &amp;&amp;
  @   \disjoint(b, frameF);
  @*/

b = helper(s);
if (b) {
    /*@ assignable frameT;
      @ accessible footprintT;
      @ exceptional_behavior requires throwsExcT(\value(footprintT));
      @ return_behavior requires returnsT(\value(footprintT));
      @*/
    \abstract_statement T;
} else {
    /*@ assignable frameF;
      @ accessible footprintF;
      @ exceptional_behavior requires throwsExcF(\value(footprintF));
      @ return_behavior requires returnsF(\value(footprintF));
      @*/
    \abstract_statement F;
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`
- Method-level context (available to both programs):

```java
private static boolean helper(String s) {
    boolean res = false;
    /*@ ae_constraint
      @   \disjoint(res, relevant) &&
      @   \disjoint(res, footprintE) &&
      @   \disjoint(res, frameE) &&
      @   \disjoint(res, footprintT) &&
      @   \disjoint(res, footprintF) &&
      @   \disjoint(res, frameT) &&
      @   \disjoint(res, frameF);
      @*/
    /*@ assignable \hasTo(res), frameE;
      @ accessible s, footprintE;
      @ exceptional_behavior requires throwsExcE(s, \value(footprintE));
      @ return_behavior requires false;
      @*/
    \abstract_statement E;
    return res;
}
```


## Derived condition and assessment of the document's condition

The document's condition ("the method preserves the original expression's semantics, including null handling,
exceptions and side effects; it is statically bound") was re-derived from the schema. Calling a method with the
inline computation as its body differs from the inline computation only in: (i) **which body runs** (dispatch:
[S] private/static/final, else `B2-dispatch-overridden-helper`); (ii) **how often the argument is evaluated** (the
call evaluates it once, the inline form possibly several times or conditionally: [S] the argument is a local or a
stable, effect-free expression, else `B2-argument-evaluated-twice`); (iii) **the body itself** (helper body equal
to the inline computation including null handling, exceptions and effects: [A], N1–N3); (iv) the extra stack
frame (not observable at the level of this study, see Limitations). Nothing else is needed: the computation may
throw, have side effects and read the heap. The document's condition matches the derived one. Each part is
necessary (counterexamples), and together they are sufficient (B2-main).

Complete declarations of `B2-main` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frameE` | not observed |
| abstract location set | `footprintE` | not observed |
| abstract location set | `frameT` | not observed |
| abstract location set | `footprintT` | not observed |
| abstract location set | `frameF` | not observed |
| abstract location set | `footprintF` | not observed |
| predicate (uninterpreted) | `throwsExcE` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcT` | `(any)` |
| predicate (uninterpreted) | `returnsT` | `(any)` |
| predicate (uninterpreted) | `throwsExcF` | `(any)` |
| predicate (uninterpreted) | `returnsF` | `(any)` |
| program variable | `s` | `java.lang.String`; not compared |
| program variable | `b` | `boolean`; not compared |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Status

**General theorem proved** (B2-main) for an arbitrary computation `E` (effects, exceptions), under the [S]
conditions "statically bound helper" and "local argument", which are necessary. **Modelling limitation:** dynamic
dispatch and the extra stack frame (`StackOverflowError` depth) are outside the AE model. For dispatch, a Java
counterexample shows the [S] condition is needed. The concrete Dubbo instance (Case 11) is a cross-check that
stays open at `String.isEmpty()` (no library contract). The general theorem covers it after the hand-checked De
Morgan step stated below; that step is not machine-checked.

## Results

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `B2-case11-isNotEmpty-concrete` | main | Concrete: s != null && !s.isEmpty()  vs  isNotEmpty(s) with Dubbo's StringUtils.isNotEmpty/isEmpty bodies. concrete helper bodies (Dubbo StringUtils); String.isEmpty is a library call | OPEN, 1902 nodes, 1 open goals, 7.036 s, Java int | open (KeY leaves open goals) |
| `B2-main` | main | B2 main theorem: inline computation vs call of a non-overridable helper with the same body. helper is private/static (no dynamic dispatch); argument is a local (evaluated once in both); helper body = the inline computation, including side effects and exceptions | CLOSED, 4150 nodes, 0 open goals, 19.896 s, Java int | **proved** |
| `B2-N1-helper-body-differs` | neg | the helper computes something else (e.g. isNotBlank instead of isNotEmpty). helper body uses a different abstract computation E2 | OPEN, 11718 nodes, 49 open goals, 58.667 s, Java int | **counterexample** (`B2-N1-helper-body-differs`) |
| `B2-N2-helper-extra-side-effect` | neg | the helper has an additional side effect (logging, caching, statistics). helper body = E; X with X writing frameX (observable) | OPEN, 11315 nodes, 36 open goals, 101.227 s, Java int | **counterexample** (`B2-N2-helper-extra-side-effect`) |
| `B2-N3-helper-swallows-exception` | neg | the helper handles exceptions differently (e.g. null-safe helper vs. inline s.length()). helper body = try { E } catch (Throwable t) { res = false; } | OPEN, 4787 nodes, 3 open goals, 21.72 s, Java int | **counterexample** (`B2-N3-helper-swallows-exception`) |


## Counterexamples

- **DIFFERENT** `B2-N1-helper-body-differs` (cex/Phase2Cex.java): s != null && !s.isEmpty()  ->  isNotBlank(s)   (s = "  ") / before: returns true / after : returns false
- **DIFFERENT** `B2-N2-helper-extra-side-effect` (cex/Phase2Cex.java): s != null && !s.isEmpty()  ->  isNotEmptyLogged(s); observable: call counter / before: returns true/0 / after : returns true/1
- **DIFFERENT** `B2-N3-helper-swallows-exception` (cex/Phase2Cex.java): s.length() == 0  ->  nullSafeLength(s) == 0   (s = null) / before: throws NullPointerException / after : returns true

Two counterexamples have no AE model: `B2-dispatch-overridden-helper` (dynamic dispatch) and
`B2-argument-evaluated-twice` (argument with side effects).

## Coverage of document examples

B2-main (PROVED) is the theorem for all rows. The concrete instance `B2-case11-isNotEmpty-concrete`, with the real
Dubbo method bodies, is **UNKNOWN**: KeY stops at the library call `String.isEmpty()`, for which REFINITY loads no
contract (1 open goal). It was only a cross-check. `isNotEmpty(s)` is `!(s == null || s.isEmpty())`, which equals
`s != null && !s.isEmpty()` by De Morgan's law. Both forms evaluate `s == null` first and call `s.isEmpty()` only
when `s` is non-null, so the evaluation order and exceptions also agree. Inlining the two helper bodies therefore
gives exactly the inline condition, and B2-main applies with this computation as `E`. The De Morgan step is
argued here, not checked by KeY.

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 B2 example / Case 11 (`isNotEmpty(fieldName)`) | B2-main; concrete instance B2-case11-isNotEmpty-concrete (Dubbo's `isNotEmpty`/`isEmpty` bodies) | Dubbo's `StringUtils.isNotEmpty(s)` is `!isEmpty(s)` and `isEmpty(s)` is `s == null \|\| s.isEmpty()`: identical null handling, no side effects, static. |
| Case 12 (`StringUtils.length(source)`) | B2-main for `length(s) == 0` vs. `s == null \|\| s.isEmpty()`, plus B1-style reasoning for `length > 1` vs `s.length() > 1` | `length(s)` = `s == null ? 0 : s.length()` (null-safe, no side effects). The second check is only reached with `s != null`, so `length(s) == s.length()` there. Counterexample N3 shows that the null handling matters. |
| Case 1 (secondary B2: `StringUtils.isEmpty`) | B2-main | as Case 11 |

---

# B3: Conditional control-flow restructuring

**Document (Section 3).** Before (verifiable): `int i = s.lastIndexOf(':'); if (i >= 0) use(s.substring(0, i));`.
After: `if (s.contains(":")) { int i = s.lastIndexOf(':'); use(s.substring(0, i)); }`. Cases 8 (else-if
restructuring with `contains`/`lastIndexOf`) and 1 (merged empty checks) are the Phase 1 instances.

B3 is a family. Two formalizations cover the two documented shapes.

## B3-main: guard substitution with relocation of the guarded computation (document example, Case 8)

```
before:  i = f;  if (P(i)) { A } else { B }
after :  if (Q)  { i = f;  A } else { B }
```

| Element | Stands for | Specification |
|---|---|---|
| `f` (abstract expression, `int`) | the computation, e.g. `s.lastIndexOf(':')` | writes `frameF`, reads `footprintF`; result `fVal(\value(footprintF))`; throws iff `throwsExcF(\value(footprintF))` |
| `p` (abstract expression, `boolean`) | the original guard on `i`, e.g. `i >= 0` | reads only `i`, writes nothing, never throws; result `pP(i)` |
| `q` (abstract expression, `boolean`) | the new guard, e.g. `s.contains(":")` | writes nothing (main theorem) or `frameQ` (variant), reads `footprintQ`, never throws; **contract:** result `<==> pP(fVal(\value(footprintF)))` |
| `A`, `B` (abstract statements) | the branches; `A` reads `i` | may throw or return |
| `fVal`, `pP` | uninterpreted function and predicate | the proof holds for every `f` and every predicate `P` |

The contract on `q` is the document's applicability condition "each original and restructured condition holds
on exactly the same inputs", stated in the language of the model. For Case 8 it is the `String` API fact
`s.contains(":") <==> s.lastIndexOf(':') >= 0`. That fact follows from the JDK specification (`contains(cs)` is
`indexOf(cs.toString()) >= 0`, and a character occurs iff its last index is non-negative). It is an
**assumption** here: KeY 2.7's `String` model has no `contains`.

| Constraint | Kind | Meaning |
|---|---|---|
| contract on `q` | [A] | Q is equivalent to P(f) in the state where Q is evaluated |
| `\disjoint(frameF, relevant)`, `\disjoint(frameF, footprintB)` | [A] | `f`'s side effects are unobservable on the else path, where the transformed program no longer evaluates `f` |
| precondition `\forall fp; throwsExcF(fp) ==> pP(fVal(fp))` | [A] | `f` may throw, but only in states where the guard holds. There the transformed program also evaluates `f` and throws the same exception. Weaker than "f never throws". |
| `q` never throws | [A] | the added evaluation of `Q` cannot introduce an exception |
| `q` assignable `\nothing` (main theorem) | **[P]** | Semantically it suffices that Q's effects are unobservable and do not change what `f`, `A`, `B` read (`\disjoint(frameQ, relevant/footprintF/footprintA/footprintB)`, model `B3-W-Q-effects-unobservable`). KeY-AE does not simplify the two consecutive abstract updates of `Q` and `f` (the same limitation as in the Inline Temp U-context experiment), so that variant is reported separately. |
| `\disjoint(frameF, footprintF)` | [A]/[P] | `f` does not change its own inputs. The contract of an abstract expression is evaluated in its post-state, and AE has no `\old` for expressions, so the contract can only be related to the pre-state under this assumption. True for `lastIndexOf`. |
| `\disjoint(i, relevant)`, `\disjoint(i, footprintB)` | [S] | `i` is not used outside the then-branch (it is declared inside the block after the transformation) |
| `\disjoint(i, frame/footprint of f, q)` | [J] | `f` and `q` do not mention `i` |

**Model `B3-main`**: B3 main theorem: guard substitution with relocation of the guarded computation. Exact source: [`models/B3/B3-main.aer`](models/B3/B3-main.aer). KeY: CLOSED, 4508 nodes, 0 open goals, 16.963 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(frameF, footprintF) &amp;&amp;
  @   \disjoint(i, frameF) &amp;&amp;
  @   \disjoint(i, footprintF) &amp;&amp;
  @   \disjoint(i, footprintQ) &amp;&amp;
  @   \disjoint(i, relevant) &amp;&amp;
  @   \disjoint(i, footprintB) &amp;&amp;
  @   \disjoint(frameF, relevant) &amp;&amp;
  @   \disjoint(frameF, footprintB);
  @*/

i = (/*@ assignable frameF;
    @ accessible footprintF;
    @ normal_behavior ensures \result == fVal(\value(footprintF));
    @ exceptional_behavior requires throwsExcF(\value(footprintF));
    @*/
   \abstract_expression int f);
if ((/*@ assignable \nothing;
    @ accessible i;
    @ normal_behavior ensures (boolean) \result &lt;==&gt; pP(i);
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression boolean p)) {
    /*@ assignable frameA;
      @ accessible i, footprintA;
      @ exceptional_behavior requires throwsExcA(i, \value(footprintA));
      @ return_behavior requires returnsA(i, \value(footprintA));
      @*/
    \abstract_statement A;
} else {
    /*@ assignable frameB;
      @ accessible footprintB;
      @ exceptional_behavior requires throwsExcB(\value(footprintB));
      @ return_behavior requires returnsB(\value(footprintB));
      @*/
    \abstract_statement B;
}</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(frameF, footprintF) &amp;&amp;
  @   \disjoint(i, frameF) &amp;&amp;
  @   \disjoint(i, footprintF) &amp;&amp;
  @   \disjoint(i, footprintQ) &amp;&amp;
  @   \disjoint(i, relevant) &amp;&amp;
  @   \disjoint(i, footprintB) &amp;&amp;
  @   \disjoint(frameF, relevant) &amp;&amp;
  @   \disjoint(frameF, footprintB);
  @*/

if ((/*@ assignable \nothing;
    @ accessible footprintQ;
    @ normal_behavior ensures (boolean) \result &lt;==&gt; pP(fVal(\value(footprintF)));
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression boolean q)) {
    i = (/*@ assignable frameF;
    @ accessible footprintF;
    @ normal_behavior ensures \result == fVal(\value(footprintF));
    @ exceptional_behavior requires throwsExcF(\value(footprintF));
    @*/
   \abstract_expression int f);
    /*@ assignable frameA;
      @ accessible i, footprintA;
      @ exceptional_behavior requires throwsExcA(i, \value(footprintA));
      @ return_behavior requires returnsA(i, \value(footprintA));
      @*/
    \abstract_statement A;
} else {
    /*@ assignable frameB;
      @ accessible footprintB;
      @ exceptional_behavior requires throwsExcB(\value(footprintB));
      @ return_behavior requires returnsB(\value(footprintB));
      @*/
    \abstract_statement B;
}</pre></td></tr></table>

- Relational precondition: `(\forall any fp; (throwsExcF(fp) ==> pP(fVal(fp))))`
- Relational postcondition: `\result_1==\result_2`


## B3-case1: merged checks split back (Case 1)

```
before:  if (p) { r = v; } else if (v) { r = false; } else { REST }
after :  if (p && v) { r = true; } else if (p || v) { r = false; } else { REST }
```

Here `p` = `isEmpty(pattern)` and `v` = `isEmpty(value)`, as abstract boolean expressions that may throw and
have side effects. After the transformation, `p` is evaluated twice on every path and `v` up to twice. Required:
- `p` and `v` do not change their own or each other's inputs: `\disjoint(frameP, footprintP)`,
  `\disjoint(frameV, footprintV)`, `\disjoint(frameP, footprintV)`, `\disjoint(frameV, footprintP)` [A];
- their effects are unobservable: `\disjoint(frameP|frameV, relevant)`, `\disjoint(frameP|frameV, footprintR)` [A].

Exceptions need no assumption. A re-evaluation sees the same inputs, so it throws iff the first evaluation did.

**Model `B3-case1-main`**: Case 1 shape: merged empty-checks split back into isEmpty(p) && isEmpty(v) / isEmpty(p) || isEmpty(v). Exact source: [`models/B3/B3-case1-main.aer`](models/B3/B3-case1-main.aer). KeY: OPEN, 6399 nodes, 3 open goals, 29.491 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(r, frameP) &amp;&amp;
  @   \disjoint(r, frameV) &amp;&amp;
  @   \disjoint(r, footprintP) &amp;&amp;
  @   \disjoint(r, footprintV) &amp;&amp;
  @   \disjoint(frameP, footprintP) &amp;&amp;
  @   \disjoint(frameV, footprintV) &amp;&amp;
  @   \disjoint(frameP, footprintV) &amp;&amp;
  @   \disjoint(frameV, footprintP) &amp;&amp;
  @   \disjoint(frameP, relevant) &amp;&amp;
  @   \disjoint(frameV, relevant) &amp;&amp;
  @   \disjoint(frameP, footprintR) &amp;&amp;
  @   \disjoint(frameV, footprintR);
  @*/

if ((/*@ assignable frameP;
    @ accessible footprintP;
    @ exceptional_behavior requires throwsExcP(\value(footprintP));
    @*/
   \abstract_expression boolean p)) {
    r = (/*@ assignable frameV;
    @ accessible footprintV;
    @ exceptional_behavior requires throwsExcV(\value(footprintV));
    @*/
   \abstract_expression boolean v);
} else {
    if ((/*@ assignable frameV;
    @ accessible footprintV;
    @ exceptional_behavior requires throwsExcV(\value(footprintV));
    @*/
   \abstract_expression boolean v)) {
        r = false;
    } else {
        /*@ assignable frameR;
          @ accessible footprintR;
          @ exceptional_behavior requires throwsExcR(\value(footprintR));
          @ return_behavior requires returnsR(\value(footprintR));
          @*/
        \abstract_statement REST;
    }
}</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(r, frameP) &amp;&amp;
  @   \disjoint(r, frameV) &amp;&amp;
  @   \disjoint(r, footprintP) &amp;&amp;
  @   \disjoint(r, footprintV) &amp;&amp;
  @   \disjoint(frameP, footprintP) &amp;&amp;
  @   \disjoint(frameV, footprintV) &amp;&amp;
  @   \disjoint(frameP, footprintV) &amp;&amp;
  @   \disjoint(frameV, footprintP) &amp;&amp;
  @   \disjoint(frameP, relevant) &amp;&amp;
  @   \disjoint(frameV, relevant) &amp;&amp;
  @   \disjoint(frameP, footprintR) &amp;&amp;
  @   \disjoint(frameV, footprintR);
  @*/

if ((/*@ assignable frameP;
    @ accessible footprintP;
    @ exceptional_behavior requires throwsExcP(\value(footprintP));
    @*/
   \abstract_expression boolean p) &amp;&amp; (/*@ assignable frameV;
    @ accessible footprintV;
    @ exceptional_behavior requires throwsExcV(\value(footprintV));
    @*/
   \abstract_expression boolean v)) {
    r = true;
} else {
    if ((/*@ assignable frameP;
    @ accessible footprintP;
    @ exceptional_behavior requires throwsExcP(\value(footprintP));
    @*/
   \abstract_expression boolean p) || (/*@ assignable frameV;
    @ accessible footprintV;
    @ exceptional_behavior requires throwsExcV(\value(footprintV));
    @*/
   \abstract_expression boolean v)) {
        r = false;
    } else {
        /*@ assignable frameR;
          @ accessible footprintR;
          @ exceptional_behavior requires throwsExcR(\value(footprintR));
          @ return_behavior requires returnsR(\value(footprintR));
          @*/
        \abstract_statement REST;
    }
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


## Derived condition and assessment of the document's condition

The document's condition ("each original and restructured condition holds on exactly the same inputs") is
necessary (N1: contract broken) but not sufficient. Deriving the condition from the B3-main schema
`i = f; if (P(i)) A else B` → `if (Q) { i = f; A } else B` gives:
1. **Guard equivalence** `Q <==> P(f)` in the state where `Q` is evaluated [A] (N1).
2. **The removed evaluation of `f` on the else path is unobservable**: its effects do not reach `relevant` or
   `B`'s inputs [A] (N3), and it may throw only where the guard holds, `throwsF ==> P(fVal)` [A] (N2). This
   condition is missing in the document. `f` need not be exception-free.
3. **The added evaluation of `Q` is harmless**: `Q` does not throw [A], and its effects are unobservable and do not
   change `f`'s or the branches' inputs [A] (N4, N5).
4. `i` is dead outside the then-branch [S] (N6).
For Case 1 (B3-case1) the derived condition is the A2 condition for the re-evaluated `p`/`v` (inputs stable,
effects unobservable). Exceptions need no extra assumption.

These are not claimed to be the weakest conditions: as in A2, the frame conditions in 2 and 3 are sufficient
formulations of "unobservable".

Complete declarations of `B3-main` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frameF` | not observed |
| abstract location set | `footprintF` | not observed |
| abstract location set | `frameQ` | not observed |
| abstract location set | `footprintQ` | not observed |
| abstract location set | `frameA` | not observed |
| abstract location set | `footprintA` | not observed |
| abstract location set | `frameB` | not observed |
| abstract location set | `footprintB` | not observed |
| predicate (uninterpreted) | `pP` | `(any)` |
| predicate (uninterpreted) | `throwsExcF` | `(any)` |
| predicate (uninterpreted) | `throwsExcA` | `(any, any)` |
| predicate (uninterpreted) | `returnsA` | `(any, any)` |
| predicate (uninterpreted) | `throwsExcB` | `(any)` |
| predicate (uninterpreted) | `returnsB` | `(any)` |
| function (uninterpreted unless constrained) | `fVal` | `(any) -> int` |
| program variable | `i` | `int`; not compared |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Status

**Proved only under stronger conditions.** B3-main is proved with `Q` side-effect free ([P] for condition 3).
B3-case1 is proved with `p`, `v` side-effect free (B3-case1-S). The derived general conditions (effectful `Q`,
`p`, `v` with unobservable effects: B3-W, B3-case1-main) are **open: prover limitation**, the same missing
abstract-update rule as in A2. `f` itself may have effects and throw in the proved theorem.

### What KeY establishes for B3

- **B3-main: PROVED** (CLOSED, 4508 nodes, 0 open goals, 16.963 s, Java int), with `q` side-effect free ([P], see above) and `f` stable
  (`\disjoint(frameF, footprintF)`, [A]).
- **B3-W-Q-effects-unobservable** (`q` may have side effects that are unobservable and do not touch `f`'s inputs):
  NOT PROVED (OPEN, 5636 nodes, 3 open goals, 24.866 s, Java int). As in A2, the open goals need an abstract update (`q`'s)
  to be dropped through a later abstract update (`f`'s). This is a prover limitation, not a counterexample.
- **B3-case1-main** (re-evaluated `p` and `v` with unobservable effects): NOT PROVED
  (OPEN, 6399 nodes, 3 open goals, 29.491 s, Java int) for the same reason.
- **B3-case1-S-side-effect-free: PROVED** (CLOSED, 4623 nodes, 0 open goals, 16.768 s, Java int). Here `p` and `v` are
  `assignable \nothing` but may read the heap and throw. This covers Case 1, where `p` and `v` are
  `StringUtils.isEmpty(...)` calls, which have no side effects.

## Results

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `B3-case1-main` | main | Case 1 shape: merged empty-checks split back into isEmpty(p) && isEmpty(v) / isEmpty(p) \|\| isEmpty(v). p and v are re-evaluated: they must not change their own or each other's inputs, and their effects must be unobservable; p, v may throw | OPEN, 6399 nodes, 3 open goals, 29.491 s, Java int | open (KeY leaves open goals) |
| `B3-main` | main | B3 main theorem: guard substitution with relocation of the guarded computation. contract Q <=> P(f); f's effects unobservable on the else path; f throws only where the guard holds; Q side-effect-unobservable, non-throwing, does not change f's or A's/B's inputs; i dead outside the then-branch | CLOSED, 4508 nodes, 0 open goals, 16.963 s, Java int | **proved** |
| `B3-W-Q-effects-unobservable` | variant | Weaker: the new guard Q may have side effects, as long as they are unobservable and do not affect f, A, B. Q writes frameQ with frameQ disjoint from relevant and from the footprints of f, A, B | OPEN, 5636 nodes, 3 open goals, 24.866 s, Java int | open (KeY leaves open goals) |
| `B3-case1-S-side-effect-free` | variant | Case 1 shape with side-effect-free conditions p, v (may read the heap and throw). p, v assignable \nothing | CLOSED, 4623 nodes, 0 open goals, 16.768 s, Java int | **proved** |
| `B3-N1-contract-broken` | neg | Q is not equivalent to P(f) (e.g. contains("::") vs lastIndexOf(':') >= 0). Q has no contract | OPEN, 8716 nodes, 21 open goals, 30.686 s, Java int | **counterexample** (`B3-N1-contract-broken`) |
| `B3-N2-f-throws-on-else-path` | neg | f may throw where the guard is false. precondition linking f's exceptions to the guard removed | OPEN, 5336 nodes, 3 open goals, 18.662 s, Java int | **counterexample** (`B3-N2-f-throws-on-else-path`) |
| `B3-N3-f-effects-observable` | neg | f has observable side effects (skipped on the else path after the transformation). drops f-relocation unobservability | OPEN, 5425 nodes, 9 open goals, 20.308 s, Java int | **counterexample** (`B3-N3-f-effects-observable`) |
| `B3-N4-Q-effect-observable` | neg | the new guard Q has an observable side effect. drops \disjoint(frameQ, relevant) | OPEN, 6143 nodes, 7 open goals, 26.447 s, Java int | **counterexample** (`B3-N4-Q-effect-observable`) |
| `B3-N5-Q-changes-f-inputs` | neg | evaluating Q changes f's inputs. drops \disjoint(frameQ, footprintF) | OPEN, 12071 nodes, 40 open goals, 59.56 s, Java int | **counterexample** (`B3-N5-Q-changes-f-inputs`) |
| `B3-N6-i-used-on-else-path` | neg | i is still read on the else path (or after the if). B reads i | OPEN, 5705 nodes, 9 open goals, 23.282 s, Java int | **counterexample** (`B3-N6-i-used-on-else-path`) |
| `B3-case1-N1-p-effect-observable` | neg | p has an observable side effect (now evaluated twice). drops \disjoint(frameP, relevant) | OPEN, 6380 nodes, 6 open goals, 28.592 s, Java int | **counterexample** (`B3-case1-N1-p-effect-observable`) |
| `B3-case1-N2-v-changes-p-inputs` | neg | evaluating v changes p's inputs (p is re-evaluated after v). drops \disjoint(frameV, footprintP) | OPEN, 7512 nodes, 7 open goals, 32.313 s, Java int | **counterexample** (`B3-case1-N2-v-changes-p-inputs`) |


## Counterexamples

- **DIFFERENT** `B3-N1-contract-broken` (cex/Phase2Cex.java): i = s.lastIndexOf(':'); if (i >= 0) ...  ->  if (s.contains("::")) ...   (s = "a:b") / before: returns a / after : returns none
- **DIFFERENT** `B3-N2-f-throws-on-else-path` (cex/Phase2Cex.java): i = Integer.parseInt(s); if (i >= 0) A else B  ->  if (s.matches("[0-9]+")) { i = parseInt(s); A } else B   (s = "x") / before: throws NumberFormatException / after : returns B
- **DIFFERENT** `B3-N3-f-effects-observable` (cex/Phase2Cex.java): f records each call; on the else path f is no longer evaluated / before: returns B1 / after : returns B0
- **DIFFERENT** `B3-N4-Q-effect-observable` (cex/Phase2Cex.java): new guard Q records each call / before: returns A0 / after : returns A1
- **DIFFERENT** `B3-N5-Q-changes-f-inputs` (cex/Phase2Cex.java): i = list.lastIndexOf(":"); if (i >= 0) use(i)  ->  if (list.remove(":")) { i = list.lastIndexOf(":"); use(i) } / before: returns A1 / after : returns A-1
- **DIFFERENT** `B3-N6-i-used-on-else-path` (cex/Phase2Cex.java): i is a variable declared earlier and read after the if / before: returns -1 / after : returns -7
- **DIFFERENT** `B3-case1-N1-p-effect-observable` (cex/Phase2Cex.java): isEmpty(pattern) records each call (now evaluated twice) / before: returns true/1 / after : returns false/2
- **DIFFERENT** `B3-case1-N2-v-changes-p-inputs` (cex/Phase2Cex.java): p = (sbP.length() == 0); evaluating v appends to sbP (p is re-evaluated after v) / before: returns false / after : returns true

## Coverage of document examples

For Case 1 the machine-checked theorem is **B3-case1-S-side-effect-free**, because B3-case1-main is not proved.
It applies because `StringUtils.isEmpty` has no side effects (see B2).

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 B3 example (`lastIndexOf` / `contains`) | B3-main with f = `s.lastIndexOf(':')`, P = `i >= 0`, Q = `s.contains(":")` | the String contract above; `s != null`. If `s` is null, both versions throw an NPE (from `lastIndexOf` resp. `contains`) before any other effect, so that case is equivalent too, but it is outside the model, which requires Q not to throw. |
| Case 8 (`filterLocalHost`) | B3-main inside the `else` branch of the `contains("://")` test. An if-statement with equal guards and equivalent branches is equivalent, so the proved theorem applies inside that branch. | as above; `host` is non-null there (checked at the method start) |
| Case 1 (`isMatchGlobPattern`) | B3-case1-S-side-effect-free (with B2 for `isEmpty`, see B2) | `StringUtils.isEmpty` = `s == null \|\| s.isEmpty()`: no side effects, never throws |

---

# C1: Independent counter introduction

**Document (Section 3).** Before (verifiable): `for (int i = 0; i < a.length; i++) b[i] = convert(a[i]);`.
After: `int i = 0; for (T e : a) b[i++] = convert(e);`. Case 10 is the Phase 1 instance. The document's condition
is that "the counter is incremented exactly once per iteration, is not modified elsewhere, and the destination
has sufficient capacity".

## General schema

<table><tr><th>Before</th><th>After</th></tr><tr><td><pre>
for (int i = 0; i &lt; a.length; i++) {
    Body(i, a[i]);
}
</pre></td><td><pre>
int i = 0;
for (T e : a) {
    Body(i++, e);
}
</pre></td></tr></table>

`Body(k, x)` is an **arbitrary** statement that receives the index value `k` and the element value `x` (in the
document: `b[k] = convert(x)`). It may read and write any heap location, and it may throw in any iteration. JLS
14.14.2 defines the for-each loop over an array as `T[] #a = a; for (int #q = 0; #q < #a.length; #q++) { T e =
#a[#q]; ... }`: the array **reference** is captured once, and each element is read from the live array at the start
of its iteration.

## Deriving the condition

Both loops perform the same sequence of operations iff, at each iteration `q`, the body receives the same index
and element values and the loops make the same decision to continue.

1. **Same index value.** The before-loop passes `i = q`. The after-loop passes the old value of `i`, which is `q`
   if nothing else changes `i`. **Condition [S]: `Body` does not assign `i`** (necessary, N3). `Body` must also
   read the counter only through `k`: in the after-version `i` is already `q + 1` when the body runs. In the
   document's shape `b[i++] = convert(e)` this is a syntactic fact (the right-hand side does not mention `i`).
2. **Same element value.** The before-loop reads `a[q]` from the array currently in `a`; the after-loop reads `#a[q]`
   from the captured array. **Condition [A]: `Body` does not reassign the variable `a`** (necessary, N2). Writes to
   the *elements* of `a` are harmless at this level: both loops read the element of iteration `q` from the same
   live array at the start of iteration `q` (Java witness `C1-body-writes-later-elements`: SAME).
   *Schema boundary:* the schema passes the element as a value. If the original body reads `a[i]` again **after**
   writing it, the transformed `e` is stale (`C1-N-reread-after-write`: DIFFERENT). That program is not an instance
   of the schema, since its body is not a function of `(i, a[i])` evaluated once.
3. **Same continuation.** Both loops continue iff `q + 1 < a.length` (same array by 2). An exception in `Body`
   leaves both loops in iteration `q`.
4. **Counter after the loop.** After normal completion both counters are `a.length`. After an exception in
   iteration `q`, the before-counter is `q` and the after-counter is `q + 1` (`i++` ran before the body).
   **Condition [S]: the counter is not used after the loop exits abruptly** (necessary, N1,
   `C1-N-counter-observed-after-exception`). In both document examples it is a dead local.
5. **Overflow.** `i <= a.length <= Integer.MAX_VALUE`, and `i++` runs only when an element exists, so no counter
   overflows. Integer semantics need no condition.
6. **`a == null`.** Both versions throw `NullPointerException` before the first iteration (at `a.length` and at the
   capture). The models assume `a != null` [J] to avoid modelling the two throw points separately.

**Not needed:** "the destination has sufficient capacity". If `b` is too small, both versions throw the same
`ArrayIndexOutOfBoundsException` in the same iteration with the same partial result (`C1-small-destination`: SAME).
That condition is about the absence of an exception, not about equivalence. Also not needed: `convert` pure, total
or non-throwing.

The derived conditions 1, 2 and 4 are each necessary (counterexamples below). By the argument
above they are also sufficient (handwritten; see Status for what is machine-checked). In this sense they are
the weakest conditions *for an arbitrary body*: a specific body that,
say, never uses its index could tolerate more.

## Formalization (whole loops, unbounded)

Both loops are modelled completely, with loop invariants and `decreases` clauses: no unrolling, no bound on
`a.length`. `Body` is one abstract statement with inputs `j` (index) and `x` (element):

| Element | Specification | Kind |
|---|---|---|
| `Body` | `assignable frameB; accessible j, x, oldB, frameB, footprintB`; `normal_behavior ensures \value(frameB) == stepF(oldB, j, x)`; `exceptional_behavior requires throwsB(oldB, j, x)` | none: `stepF`, `throwsB` are uninterpreted, so **every** deterministic body (any effect on `frameB`, any exception) is an instance |
| `frameB` | everything the body writes; **observed** (compared at the end) | |
| `footprintB` | other state the body reads | |
| `GhostSetter` | `\hasTo(oldB)`, ensures `oldB == \value(frameB)`: snapshot of `frameB` before the body | [P] proof device; no runtime counterpart |
| `st(k)` | the value of `frameB` after `k` original iterations: `st(0) == \value(frameB)`, `st(q+1) == stepF(st(q), q, el(q))` | [D] |
| `el(q)` | the initial contents of `a`: `a[q] == el(q)` | [D] |
| `nok` | the first iteration whose body throws (`throwsB(st(nok), nok, el(nok))`, none before), or `a.length` if none throws | [D] |
| `\disjoint(frameB, a)` | the body does not reassign `a` | [A] (N2) |
| `\disjoint(frameB, i/j/x/oldB/nok)` | the body does not assign the loop's locals | [S] (N3) / [J] |
| `\disjoint(footprintB, i/j/x/oldB/nok)`, `\disjoint(frameB, footprintB)` | the body reads its inputs through `j`, `x` only | [S] for `i` (condition 1); otherwise [P] |
| `\disjoint(frameB, a[*])` | the body does not write elements of `a` | **[P]**: needed by this encoding, which describes the elements through `el(q)`. Not semantically necessary (condition 2) |
| counter `i` | not compared (dead) | [S] (condition 4) |

Loop invariants: before `0 <= i <= nok && \value(frameB) == st(i)`; after
`i == \index && 0 <= i <= nok && \value(frameB) == st(i)` (`\index` is the for-each iteration count). The
invariants are quantifier-free. The quantified facts about `st`, `el` and `throwsB` are global constraints.
Phase 2's whole-loop model quantified over heap contents inside the invariant, which made the proof search explode.

**Model `C1-main`**: C1 whole loops: indexed loop vs for-each loop with an independent counter (b[i] = f(a[i]) vs b[i++] = f(e)). Exact source: [`models/C1/C1-main.aer`](models/C1/C1-main.aer). KeY: TIMEOUT (no result within 3000 s) (step limit 400000).

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>//@ ghost \seq oldB;

/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, x) &amp;&amp;
  @   \disjoint(frameB, oldB) &amp;&amp;
  @   \disjoint(frameB, a) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, x) &amp;&amp;
  @   \disjoint(footprintB, oldB) &amp;&amp;
  @   \disjoint(frameB, footprintB) &amp;&amp;
  @   \disjoint(frameB, a[*]) &amp;&amp;
  @   \disjoint(frameB, nok) &amp;&amp;
  @   \disjoint(footprintB, nok) &amp;&amp;
  @   a != null &amp;&amp; st(0) == \value(frameB) &amp;&amp; 0 &lt;= nok &amp;&amp; nok &lt;= a.length &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; a.length ==&gt; a[q] == el(q)) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; a.length ==&gt; st((\bigint)q + 1) == stepF(st(q), q, el(q))) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; nok ==&gt; !throwsB(st(q), q, el(q))) &amp;&amp; (nok &lt; a.length ==&gt; throwsB(st(nok), nok, el(nok)));
  @*/

/*@ loop_invariant 0 &lt;= i &amp;&amp; i &lt;= nok &amp;&amp; \value(frameB) == st(i);
  @ assignable frameB, x, j, oldB;
  @ decreases a.length - i;
  @*/
for (i = 0; i &lt; a.length; i++) {
    x = a[i];
    j = i;
    /*@ assignable \hasTo(oldB);
      @ accessible frameB;
      @ normal_behavior ensures oldB == \value(frameB);
      @ exceptional_behavior requires false;
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement GhostSetter;
    /*@ assignable frameB;
      @ accessible j, x, oldB, frameB, footprintB;
      @ normal_behavior ensures \value(frameB) == stepF(oldB, j, x);
      @ exceptional_behavior requires throwsB(oldB, j, x);
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement Body;
}</pre></td><td valign="top"><pre>//@ ghost \seq oldB;

/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, x) &amp;&amp;
  @   \disjoint(frameB, oldB) &amp;&amp;
  @   \disjoint(frameB, a) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, x) &amp;&amp;
  @   \disjoint(footprintB, oldB) &amp;&amp;
  @   \disjoint(frameB, footprintB) &amp;&amp;
  @   \disjoint(frameB, a[*]) &amp;&amp;
  @   \disjoint(frameB, nok) &amp;&amp;
  @   \disjoint(footprintB, nok) &amp;&amp;
  @   a != null &amp;&amp; st(0) == \value(frameB) &amp;&amp; 0 &lt;= nok &amp;&amp; nok &lt;= a.length &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; a.length ==&gt; a[q] == el(q)) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; a.length ==&gt; st((\bigint)q + 1) == stepF(st(q), q, el(q))) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; nok ==&gt; !throwsB(st(q), q, el(q))) &amp;&amp; (nok &lt; a.length ==&gt; throwsB(st(nok), nok, el(nok)));
  @*/

i = 0;
/*@ loop_invariant i == \index &amp;&amp; 0 &lt;= i &amp;&amp; i &lt;= nok &amp;&amp; \value(frameB) == st(i);
  @ assignable frameB, x, j, oldB, i;
  @ decreases a.length - \index;
  @*/
for (Object e : a) {
    x = e;
    j = i++;
    /*@ assignable \hasTo(oldB);
      @ accessible frameB;
      @ normal_behavior ensures oldB == \value(frameB);
      @ exceptional_behavior requires false;
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement GhostSetter;
    /*@ assignable frameB;
      @ accessible j, x, oldB, frameB, footprintB;
      @ normal_behavior ensures \value(frameB) == stepF(oldB, j, x);
      @ exceptional_behavior requires throwsB(oldB, j, x);
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement Body;
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


Complete declarations of `C1-main` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `frameB` | observed (`relevant`) |
| abstract location set | `footprintB` | not observed |
| predicate (uninterpreted) | `throwsB` | `(any, any, any)` |
| function (uninterpreted unless constrained) | `st` | `(int) -> Seq` |
| function (uninterpreted unless constrained) | `stepF` | `(any, any, any) -> Seq` |
| function (uninterpreted unless constrained) | `el` | `(int) -> java.lang.Object` |
| program variable | `a` | `java.lang.Object[]`; not compared |
| program variable | `i` | `int`; not compared |
| program variable | `j` | `int`; not compared |
| program variable | `x` | `java.lang.Object`; not compared |
| program variable | `nok` | `int`; not compared |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Iteration-step lemma (separate evidence, not counted as a proof)

The Phase 2 step lemma is kept and rerun (`models/C1s`). It verifies one iteration of each loop from a shared
coupled state (for-each replaced by its JLS expansion). Its condition omits `\disjoint(frameB, a[*])`, so it
supports condition 2 (element writes allowed). Lifting it to whole loops needs an induction that is **not**
machine-checked, so its result is not counted as a proof of the whole-loop theorem.

## Results

Whole loops:

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `C1-main` | main | C1 whole loops: indexed loop vs for-each loop with an independent counter (b[i] = f(a[i]) vs b[i++] = f(e)). body may throw in any iteration and may write anything except the locals i, j, x, a and the elements of a; counter dead after the loop | TIMEOUT (no result within 3000 s) (step limit 400000) | open (timeout) |


Iteration-step lemma (Phase 2 models, rerun):

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `C1-step-main` | main | C1 iteration-step lemma: one iteration of the indexed loop vs. one iteration of the for-each loop (JLS expansion). coupling: src == a, q == i, guard true; body may throw and write anything except the loop variables and the array variable a; counter dead after an exception | CLOSED, 12062 nodes, 0 open goals, 90.127 s, Java int | **proved** |
| `C1-step-N1-counter-observed-body-throws` | neg | step lemma with the counter compared also after an exception (i++ runs before the body in the for-each version). counter compared unconditionally | OPEN, 2901 nodes, 2 open goals, 22.864 s, Java int | **counterexample** (`C1-N1-counter-observed-body-throws`, `C1-N-counter-observed-after-exception`) |
| `C1-step-N2-body-writes-array-variable` | neg | step lemma where the body may reassign the array variable a. drops \disjoint(frameB, a) | OPEN, 26155 nodes, 12 open goals, 171.737 s, Java int | **counterexample** (`C1-N2-body-writes-array-variable`) |
| `C1-step-N3-body-writes-counter` | neg | step lemma where the body may assign the counter i. drops \disjoint(frameB, i) | OPEN, 17794 nodes, 8 open goals, 148.392 s, Java int | **counterexample** (`C1-N3-body-writes-counter`) |


## Counterexamples and witnesses

- **DIFFERENT** `C1-N1-counter-observed-body-throws` (cex/Phase2Cex.java): for (i...) b[i] = f(a[i]) vs for (e : a) b[i++] = f(e); f throws at "b"; i read in the handler / before: returns i=1 / after : returns i=2
- **DIFFERENT** `C1-N-counter-observed-after-exception` (cex/Phase3Cex.java): before: i=1 threw NullPointerException / after : i=2 threw NullPointerException
- **DIFFERENT** `C1-N2-body-writes-array-variable` (cex/Phase2Cex.java): the body reassigns the traversed array variable / before: returns a / after : returns abc
- **DIFFERENT** `C1-N3-body-writes-counter` (cex/Phase2Cex.java): the body assigns the counter / before: returns ac / after : returns abc

- **SAME** `C1-small-destination (b.length < a.length): same exception, same partial result` (cex/Phase3Cex.java): before: [x, y] threw java.lang.ArrayIndexOutOfBoundsException: Index 2 out of bounds for length 2 / after : [x, y] threw java.lang.ArrayIndexOutOfBoundsException: Index 2 out of bounds for length 2
- **SAME** `C1-body-writes-later-elements: equivalent` (cex/Phase3Cex.java): before: [10, 1021, 1032, 1043] [1, 102, 103, 104] / after : [10, 1021, 1032, 1043] [1, 102, 103, 104]
- **DIFFERENT** `C1-N-reread-after-write (body writes a[i], then reads a[i] again; e is a copy)` (cex/Phase3Cex.java): before: [0, 0, 0] / after : [1, 2, 3]


## Status

**Open: prover limitation (proof search does not complete).** The whole-loop theorem C1-main states the
general schema with the derived conditions, plus one [P] (`\disjoint(frameB, a[*])`). KeY did not finish it:
TIMEOUT after 3000 s with a 400,000-step limit. A diagnostic run with a 6,000-step limit stopped with 62 open
goals (`models/C1/goals/C1-main-diag-6000steps.txt`). The goals inspected are unfinished iteration steps, for
example `_a[i_0]` read in the loop heap still to be related to `el(i_0)`. They contain no false-looking
obligation, but this is not proof that the search would succeed. **No whole-loop result is claimed.**

Separate evidence (not counted as a proof): the one-iteration lemma C1-step-main is proved under Java semantics,
and its negatives each have a Java counterexample. The derived conditions 1, 2 and 4 are shown **necessary** by
executable counterexamples. Their **sufficiency** rests on the argument above and on the step lemma. Neither is a
machine-checked whole-loop proof. The whole-loop negative models were generated (`exp/cw2neg`) but not run: while
the positive model is open, their open goals would show nothing.

---

# C2: Indirect index introduction

**Document (Section 3).** Before (verifiable): `for (int j = 0; j < b.length; j++) b[j] = decode(j << 1);`.
After: `for (int i = 0; i < length; i += 2) b[i >>> 1] = decode(i);`. The document's condition is "`length` is
non-negative and even, and `b.length == length / 2`". Case 15 is the Phase 1 instance. (Case 5 combines the index
pattern with an iterator-to-`get(i)` change and is treated in the case table.)

## General schema

<table><tr><th>Before</th><th>After</th></tr><tr><td><pre>
for (int j = 0; j &lt; b.length; j++) {
    Body(j, j &lt;&lt; 1);
}
</pre></td><td><pre>
for (int i = 0; i &lt; len; i += 2) {
    Body(i &gt;&gt;&gt; 1, i);
}
</pre></td></tr></table>

`Body(k, m)` is an arbitrary statement receiving the destination index `k` and the argument `m` (in the document:
`b[k] = decode(m)`). It may have any effect and throw in any iteration. `len` and `b` are not assigned by the body.

## Deriving the condition (Java int semantics)

Let `n = b.length` (`0 <= n <= 2^31 - 1`). The before-loop calls `Body(q, 2q)` for `q = 0 .. n-1` (in Java
`q << 1` equals `2q` since `2q <= 2^31 - 2`). The after-loop calls `Body(i >>> 1, i)` for
`i = 0, 2, 4, ...` while `i < len`. For even `i >= 0`, `i >>> 1 == i / 2`. So the after-loop also calls
`Body(q, 2q)` in iteration `q`, as long as it runs. Behaviour is preserved for every body iff both loops run the
same number of iterations, **`n`**, and `i += 2` does not wrap first:

- The after-loop runs iteration `q` iff `2q < len`, so it runs exactly `max(0, ceil(len / 2))` iterations, provided
  `i` never wraps. Equal to `n` iff `len == 2n`, or `len == 2n - 1` (`n >= 1`), or `len <= 0` and `n == 0`.
- **Wrap-around.** After `n` iterations `i == 2n`. For `len == 2n - 1 == Integer.MAX_VALUE` (so `n == 2^30`), the
  guard `i < len` is true for every `int` `i` up to `2^31 - 2`. `i += 2` then wraps to a negative number, and the
  loop runs on (`C2-N-max-odd`: DIFFERENT, more than 3·2^30 iterations instead of 2^30). For
  `len == 2n <= 2^31 - 2` and for odd `len < Integer.MAX_VALUE`, the final `i` is at most `2^31 - 1`: no wrap.

**Derived condition (C2-weak):**

```
len == 2 * b.length  ||  (len == 2 * b.length - 1 && len < Integer.MAX_VALUE)  ||  (len < 0 && b.length == 0)
```

with `\bigint` arithmetic in the condition itself, plus [A] `Body` does not assign `i`, `j`, `len` or the variable
`b` (N4). This condition is **exact for an arbitrary body**. If it fails, the loops run a different number of
iterations (or the after-loop wraps). A body that logs its arguments then distinguishes them. Java executions:
`C2-N-floor-odd` (`len = 2n + 1`), `C2-N-mismatch` (`len = 2n + 2`) and `C2-N-max-odd` are DIFFERENT; `C2-even-len`,
`C2-odd-len-2n-1` and `C2-negative-len` are SAME.

**Comparison with the document.** The document's condition ("`len >= 0`, even, `b.length == len / 2`") equals
the first disjunct. It is sufficient but **not necessary**: odd `len = 2n - 1 < Integer.MAX_VALUE`, and negative
`len` with an empty `b`, also preserve behaviour. "Even" is not the essential property. The property that matters
is "the stride-2 loop visits exactly `b.length` values", plus the one wrap-around exception. Note on the Phase 2
model name `C2-step-N1-length-odd`: that model sets `len = 2 * b.length + 1` (the floor case, which *does* break
behaviour). It does not show that every odd length breaks it, and `len = 2 * b.length - 1` does not.

## Formalization (whole loops, unbounded)

Same body encoding as C1 (`Body` with inputs `k`, `m`, uninterpreted `stepF`/`throwsB`, snapshot `oldB`). The
[D] constants are `st(q)` (state after `q` original iterations, `st(q+1) == stepF(st(q), q, 2q)`) and `nok` (first
throwing iteration, or `b.length`). The weak condition is the global constraint. Loop invariants: before
`0 <= j <= nok && \value(frameB) == st(j)`; after
`0 <= i && i % 2 == 0 && i / 2 <= nok && \value(frameB) == st(i / 2) && (i < 2 * b.length ==> i < len)`, with
`decreases 2 * b.length - i`. All shifts and `i += 2` are Java `int` operations (Java semantics); only the
constraint uses `\bigint`.

**Model `C2-main-weak`**: C2 whole loops: direct index j (j << 1) vs stride-2 index i (i >>> 1), weakest iteration condition. Exact source: [`models/C2/C2-main-weak.aer`](models/C2/C2-main-weak.aer). KeY: TIMEOUT (no result within 3000 s) (step limit 400000).

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>//@ ghost \seq oldB;

/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, k) &amp;&amp;
  @   \disjoint(frameB, m) &amp;&amp;
  @   \disjoint(frameB, oldB) &amp;&amp;
  @   \disjoint(frameB, len) &amp;&amp;
  @   \disjoint(frameB, b) &amp;&amp;
  @   \disjoint(frameB, footprintB) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, k) &amp;&amp;
  @   \disjoint(footprintB, m) &amp;&amp;
  @   \disjoint(footprintB, oldB) &amp;&amp;
  @   \disjoint(frameB, nok) &amp;&amp;
  @   \disjoint(footprintB, nok) &amp;&amp;
  @   b != null &amp;&amp; st(0) == \value(frameB) &amp;&amp; ((\bigint)len == 2 * (\bigint)b.length || ((\bigint)len == 2 * (\bigint)b.length - 1 &amp;&amp; len &lt; 2147483647) || (len &lt; 0 &amp;&amp; b.length == 0)) &amp;&amp; 0 &lt;= nok &amp;&amp; nok &lt;= b.length &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; b.length ==&gt; st((\bigint)q + 1) == stepF(st(q), q, 2 * (\bigint)q)) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; nok ==&gt; !throwsB(st(q), q, 2 * (\bigint)q)) &amp;&amp; (nok &lt; b.length ==&gt; throwsB(st(nok), nok, 2 * (\bigint)nok));
  @*/

/*@ loop_invariant 0 &lt;= j &amp;&amp; j &lt;= nok &amp;&amp; \value(frameB) == st(j);
  @ assignable frameB, k, m, oldB;
  @ decreases b.length - j;
  @*/
for (j = 0; j &lt; b.length; j++) {
    k = j;
    m = j &lt;&lt; 1;
    /*@ assignable \hasTo(oldB);
      @ accessible frameB;
      @ normal_behavior ensures oldB == \value(frameB);
      @ exceptional_behavior requires false;
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement GhostSetter;
    /*@ assignable frameB;
      @ accessible k, m, oldB, frameB, footprintB;
      @ normal_behavior ensures \value(frameB) == stepF(oldB, k, m);
      @ exceptional_behavior requires throwsB(oldB, k, m);
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement Body;
}</pre></td><td valign="top"><pre>//@ ghost \seq oldB;

/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, k) &amp;&amp;
  @   \disjoint(frameB, m) &amp;&amp;
  @   \disjoint(frameB, oldB) &amp;&amp;
  @   \disjoint(frameB, len) &amp;&amp;
  @   \disjoint(frameB, b) &amp;&amp;
  @   \disjoint(frameB, footprintB) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, k) &amp;&amp;
  @   \disjoint(footprintB, m) &amp;&amp;
  @   \disjoint(footprintB, oldB) &amp;&amp;
  @   \disjoint(frameB, nok) &amp;&amp;
  @   \disjoint(footprintB, nok) &amp;&amp;
  @   b != null &amp;&amp; st(0) == \value(frameB) &amp;&amp; ((\bigint)len == 2 * (\bigint)b.length || ((\bigint)len == 2 * (\bigint)b.length - 1 &amp;&amp; len &lt; 2147483647) || (len &lt; 0 &amp;&amp; b.length == 0)) &amp;&amp; 0 &lt;= nok &amp;&amp; nok &lt;= b.length &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; b.length ==&gt; st((\bigint)q + 1) == stepF(st(q), q, 2 * (\bigint)q)) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; nok ==&gt; !throwsB(st(q), q, 2 * (\bigint)q)) &amp;&amp; (nok &lt; b.length ==&gt; throwsB(st(nok), nok, 2 * (\bigint)nok));
  @*/

/*@ loop_invariant 0 &lt;= i &amp;&amp; i % 2 == 0 &amp;&amp; i / 2 &lt;= nok &amp;&amp; \value(frameB) == st(i / 2)
  @   &amp;&amp; ((\bigint)i &lt; 2 * (\bigint)b.length ==&gt; (\bigint)i &lt; (\bigint)len);
  @ assignable frameB, k, m, oldB;
  @ decreases 2 * (\bigint)b.length - (\bigint)i;
  @*/
for (i = 0; i &lt; len; i += 2) {
    k = i &gt;&gt;&gt; 1;
    m = i;
    /*@ assignable \hasTo(oldB);
      @ accessible frameB;
      @ normal_behavior ensures oldB == \value(frameB);
      @ exceptional_behavior requires false;
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement GhostSetter;
    /*@ assignable frameB;
      @ accessible k, m, oldB, frameB, footprintB;
      @ normal_behavior ensures \value(frameB) == stepF(oldB, k, m);
      @ exceptional_behavior requires throwsB(oldB, k, m);
      @ return_behavior requires false;
      @ break_behavior requires false;
      @ continue_behavior requires false;
      @*/
    \abstract_statement Body;
}</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


Complete declarations of `C2-main-weak` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `frameB` | observed (`relevant`) |
| abstract location set | `footprintB` | not observed |
| predicate (uninterpreted) | `throwsB` | `(any, any, any)` |
| function (uninterpreted unless constrained) | `st` | `(int) -> Seq` |
| function (uninterpreted unless constrained) | `stepF` | `(any, any, any) -> Seq` |
| program variable | `b` | `byte[]`; not compared |
| program variable | `len` | `int`; not compared |
| program variable | `i` | `int`; not compared |
| program variable | `j` | `int`; not compared |
| program variable | `k` | `int`; not compared |
| program variable | `m` | `int`; not compared |
| program variable | `nok` | `int`; not compared |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Iteration-step lemma (separate evidence, not counted as a proof)

The Phase 2 step lemma with the document's shifts (`models/C2s`, coupling `len == 2 * b.length`) was **not proved**
in Phase 2 under Java semantics: KeY stopped at `%` terms of the wrap-around. With the `mod_axiom` device
(introduction) it is **now proved under Java int semantics** (C2-step-main below). This removes Phase 2's reliance
on mathematical integers plus an exhaustive Java check. It still covers one iteration only and is not counted as
a whole-loop proof.

## Results

Whole loops:

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `C2-main-weak` | main | C2 whole loops: direct index j (j << 1) vs stride-2 index i (i >>> 1), weakest iteration condition. len == 2*b.length, or len == 2*b.length - 1 with len < Integer.MAX_VALUE, or len < 0 and b.length == 0; body may throw and write anything except i, j, k, m, len, b | TIMEOUT (no result within 3000 s) (step limit 400000) | open (timeout) |


Iteration-step lemma (Phase 2 models, rerun under Java semantics with `mod_axiom`):

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `C2-step-main` | main | C2 iteration-step lemma: one iteration with direct index j vs. one iteration with stride-2 index i. coupling i == 2j, guard j < b.length true, len == 2 * b.length (length even, b.length == length / 2); body does not assign the loop variables, len or b; Java int semantics | CLOSED, 4265 nodes, 0 open goals, 38.384 s, Java int (`mod_axiom` applied 48x) | **proved** |
| `C2-step-N1-length-odd` | neg | step lemma with odd length (len == 2 * b.length + 1). coupling with odd length | OPEN, 4439 nodes, 1 open goals, 43.077 s, Java int (`mod_axiom` applied 48x) | **counterexample** (`C2-N1-length-odd`, `C2-N-floor-odd`) |
| `C2-step-N2-size-mismatch` | neg | step lemma with b.length != length / 2 (len == 2 * b.length + 2). coupling with size mismatch | OPEN, 4382 nodes, 1 open goals, 39.725 s, Java int (`mod_axiom` applied 48x) | **counterexample** (`C2-N2-size-mismatch`, `C2-N-mismatch`) |
| `C2-step-N4-body-reassigns-b` | neg | step lemma where the body may reassign the array variable b. drops \disjoint(frameB, b) | OPEN, 5474 nodes, 4 open goals, 47.048 s, Java int (`mod_axiom` applied 118x) | **counterexample** (`C2-N4-body-reassigns-b`) |


## Counterexamples and witnesses

- **DIFFERENT** `C2-N1-length-odd len=5` (cex/Phase2Cex.java): for (j < b.length) b[j] = d(j << 1)  vs  for (i < len; i += 2) b[i >>> 1] = d(i), b = new byte[len >>> 1] / before: returns [0, 2] / after : throws ArrayIndexOutOfBoundsException
- **DIFFERENT** `C2-N-floor-odd (len = 2n + 1 = 11, b = new byte[len / 2]): extra iteration` (cex/Phase3Cex.java): before:  iterations=5 calls=5 hash=-1403550005 last=4:8 / after :  iterations=6 calls=6 hash=-558740967 last=5:10
- **DIFFERENT** `C2-N2-size-mismatch` (cex/Phase2Cex.java): b allocated with length / 2 + 1 elements (len = 4) / before: returns [1, 3, 5] / after : returns [1, 3, 0]
- **DIFFERENT** `C2-N-mismatch (len = 2n + 2 = 12)` (cex/Phase3Cex.java): before:  iterations=5 calls=5 hash=-1403550005 last=4:8 / after :  iterations=6 calls=6 hash=-558740967 last=5:10
- **DIFFERENT** `C2-N4-body-reassigns-b` (cex/Phase2Cex.java): the body reassigns b (the direct loop's bound changes) / before: returns [1, 0] / after : throws ArrayIndexOutOfBoundsException

- **SAME** `C2-even-len (len = 2n = 10)` (cex/Phase3Cex.java): before:  iterations=5 calls=5 hash=-1403550005 last=4:8 / after :  iterations=5 calls=5 hash=-1403550005 last=4:8
- **SAME** `C2-odd-len-2n-1 (len = 2n - 1 = 9): outside the document's condition, still equivalent` (cex/Phase3Cex.java): before:  iterations=5 calls=5 hash=-1403550005 last=4:8 / after :  iterations=5 calls=5 hash=-1403550005 last=4:8
- **SAME** `C2-negative-len (len = -4, n = 0)` (cex/Phase3Cex.java): before:  iterations=0 calls=0 hash=1 last=- / after :  iterations=0 calls=0 hash=1 last=-
- **DIFFERENT** `C2-N-max-odd (len = Integer.MAX_VALUE = 2n - 1, n = 2^30): i += 2 wraps around` (cex/Phase3Cex.java): before:  iterations=1073741824 calls=1073741824 last=(1073741823,2147483646) / after :  ...(more than 3221225472 iterations) calls=3221225472 last=(1073741823,2147483646)


## Status

**Open: prover limitation (proof search does not complete).** The whole-loop theorem C2-main-weak (the derived
exact condition, Java int semantics) did not finish: TIMEOUT after 3000 s with a 400,000-step limit. A diagnostic
run with a 6,000-step limit stopped with 71 open goals. The variant with only the document's condition
(`C2-main-even`, `exp/cw2neg`) was not run successfully: the attempt failed at start-up because of a wrong file
path (`logs/cw2even.txt`), so its status is **not investigated**. **No whole-loop result is claimed.**

Separate evidence (not counted as a proof): the one-iteration lemma C2-step-main is now proved under Java
semantics (coupling `len == 2 * b.length`, i.e. the document's condition). The derived condition is **exact for
an arbitrary body** by the iteration-count argument above. Java executions confirm both directions at the
boundaries (SAME for `2n`, `2n - 1` and negative `len`; DIFFERENT for `2n + 1`, `2n + 2` and the
`Integer.MAX_VALUE` wrap). That argument is handwritten and is reported as such.

---

# D1: Alternative API invocation (toArray)

**Document (Section 3).** Before (verifiable): `return set.toArray(new String[set.size()]);`.
After: `String[] a = new String[set.size()]; return set.toArray(a);`. Cases 3 and 13 are the Phase 1 instances.
They differ in an important way:
- **Case 13** keeps using the *return value* of `toArray`. The transformation only moves the array creation into
  a separate statement (D1-order).
- **Case 3** ignores the return value and uses the *pre-allocated array* afterwards (`set.toArray(list);
  Arrays.sort(list); return list;`). This is only correct because of the `Collection.toArray(T[])` contract
  (D1-case3).

## D1-case3: result of toArray vs. the pre-allocated array

```
before:  n = size();  a = new Object[n];  Intf;  list = toArray(a);
after :  n = size();  a = new Object[n];  list = a;  Intf;  t = toArray(a);
```

| Element | Specification |
|---|---|
| `csz` (`int` program variable, not observed) | the collection's abstract size, like a JML model field `size`. See the encoding note below |
| `size` (abstract **statement**) | `assignable \hasTo(n), frameS; accessible csz, footprintS`; **contract:** `n == csz && n >= 0` (`Collection.size()`); never throws |
| `Alloc` (abstract statement standing for `new Object[n]`) | `assignable \hasTo(a), frameAl; accessible n, footprintAl`; ensures `a != null && a.length == n`; see the encoding note |
| `Intf` (abstract statement) | whatever runs between `size()` and `toArray`: code in between, or **another thread** (writes `frameI`) |
| `toArray` (abstract statement) | `assignable \hasTo(list) (resp. t), frameTA, a[*]; accessible a, csz, footprintTA`; may throw iff `throwsExcTA(\value(footprintTA))` (e.g. `ArrayStoreException`); **contract:** `csz <= a.length ==> list == a` ("if the collection fits, it is stored in `a` and `a` is returned", `Collection.toArray(T[])` Javadoc) |
| observed | `relevant` and `out` (the array the code continues with) |

| Constraint | Kind | Meaning |
|---|---|---|
| contracts above | [A] | the `Collection` API contract. A collection class violating it breaks the transformation (N1, N3). |
| `\disjoint(csz, frameS)`, `\disjoint(csz, frameTA)` | [A] | `size()` and `toArray` do not change the collection's size |
| `\disjoint(csz, frameI)` (main), or **`Intf` ensures `csz <= n`** (weaker variant W) | [A] | the collection does not grow beyond the allocated length between `size()` and `toArray`. Shrinking is harmless, because `a` still fits. |
| locals `n`, `a`, `list`, `t`, `out` not written by the abstract parts and not observed (except `out`) | [J] | |

**Encoding notes (prover aids, [P]).**
- `size()` and `toArray` are abstract *statements* that assign their result variable (`\hasTo`). An `int`/reference
  abstract *expression* placed next to `new Object[n]` crashes KeY-AE ("Type analysis for general expressions is
  currently not implemented"). The first D1 attempt ended that way and is reported as a crash, not a result.
- The collection's size is the local `csz` instead of `szVal(\value(footprintS))` over a heap footprint. With a
  heap footprint, KeY cannot show that `new Object[n]` leaves the footprint's value unchanged: a rigid location set
  may contain locations of the array that is about to be created. That attempt left 10 open goals (18 after also
  removing `a[*]` from the frame) and is reported as NOT PROVED for that encoding. The model-field encoding loses
  nothing real: a collection's size cannot depend on an array that nothing references yet.
- `new Object[n]` is the abstract statement `Alloc`, which assigns `a` deterministically from `n`. With a concrete
  `new`, KeY picks an arbitrary fresh object in each of the two symbolic runs (`o_4` and `o_5` in the goal files),
  so the arrays, and every result or exception that depends on them, can never be shown equal across the two
  programs. With the concrete allocation, D1-case3-main stayed open with 13 goals, all about this difference.
  Java has no way to tell which fresh object an allocation returns, so this abstraction is faithful.
  `OutOfMemoryError` is not modelled.
- Element writes of `toArray` into `a` are part of the abstract `frameTA`. An explicit `a[*]` in the frame left
  KeY-AE's frame condition uninstantiated.

Not needed for **behaviour**: the document's "the collection contains non-null elements". That condition matters
for the nullness *type* the checker infers, not for which array is returned.

**Model `D1-case3-main`**: toArray(new T[size()]) result vs. the pre-allocated array (Case 3). Exact source: [`models/D1/D1-case3-main.aer`](models/D1/D1-case3-main.aer). KeY: CLOSED, 5747 nodes, 0 open goals, 125.512 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(n, footprintS) &amp;&amp;
  @   \disjoint(n, frameTA) &amp;&amp;
  @   \disjoint(n, frameI) &amp;&amp;
  @   \disjoint(a, frameS) &amp;&amp;
  @   \disjoint(a, frameTA) &amp;&amp;
  @   \disjoint(a, frameI) &amp;&amp;
  @   \disjoint(list, frameTA) &amp;&amp;
  @   \disjoint(list, frameI) &amp;&amp;
  @   \disjoint(t, frameI) &amp;&amp;
  @   \disjoint(out, frameS) &amp;&amp;
  @   \disjoint(out, frameTA) &amp;&amp;
  @   \disjoint(out, frameI) &amp;&amp;
  @   \disjoint(list, relevant) &amp;&amp;
  @   \disjoint(t, relevant) &amp;&amp;
  @   \disjoint(n, relevant) &amp;&amp;
  @   \disjoint(a, relevant) &amp;&amp;
  @   \disjoint(csz, relevant) &amp;&amp;
  @   \disjoint(n, csz) &amp;&amp;
  @   \disjoint(list, footprintS) &amp;&amp;
  @   \disjoint(list, footprintI) &amp;&amp;
  @   \disjoint(list, footprintTA) &amp;&amp;
  @   \disjoint(t, footprintS) &amp;&amp;
  @   \disjoint(t, footprintI) &amp;&amp;
  @   \disjoint(t, footprintTA) &amp;&amp;
  @   \disjoint(out, footprintS) &amp;&amp;
  @   \disjoint(out, footprintI) &amp;&amp;
  @   \disjoint(out, footprintTA) &amp;&amp;
  @   \disjoint(n, footprintI) &amp;&amp;
  @   \disjoint(n, footprintTA) &amp;&amp;
  @   \disjoint(a, footprintI) &amp;&amp;
  @   \disjoint(a, footprintTA) &amp;&amp;
  @   \disjoint(list, frameS) &amp;&amp;
  @   \disjoint(t, frameS) &amp;&amp;
  @   \disjoint(t, frameTA) &amp;&amp;
  @   \disjoint(n, frameAl) &amp;&amp;
  @   \disjoint(csz, frameAl) &amp;&amp;
  @   \disjoint(list, frameAl) &amp;&amp;
  @   \disjoint(t, frameAl) &amp;&amp;
  @   \disjoint(out, frameAl) &amp;&amp;
  @   \disjoint(list, footprintAl) &amp;&amp;
  @   \disjoint(t, footprintAl) &amp;&amp;
  @   \disjoint(out, footprintAl) &amp;&amp;
  @   \disjoint(a, footprintAl) &amp;&amp;
  @   \disjoint(csz, frameS) &amp;&amp;
  @   \disjoint(csz, frameTA) &amp;&amp;
  @   \disjoint(csz, frameI);
  @*/

/*@ assignable \hasTo(n), frameS;
  @ accessible csz, footprintS;
  @ normal_behavior ensures n == csz &amp;&amp; n &gt;= 0;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement size;
/*@ assignable \hasTo(a), frameAl;
  @ accessible n, footprintAl;
  @ normal_behavior ensures a != null &amp;&amp; a.length == n;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Alloc;
/*@ assignable frameI;
  @ accessible footprintI;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Intf;
/*@ assignable \hasTo(list), frameTA;
  @ accessible a, csz, footprintTA;
  @ normal_behavior ensures (csz &lt;= a.length ==&gt; list == a);
  @ exceptional_behavior requires throwsExcTA(\value(footprintTA));
  @ return_behavior requires false;
  @*/
\abstract_statement toArray;
out = list;</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(n, footprintS) &amp;&amp;
  @   \disjoint(n, frameTA) &amp;&amp;
  @   \disjoint(n, frameI) &amp;&amp;
  @   \disjoint(a, frameS) &amp;&amp;
  @   \disjoint(a, frameTA) &amp;&amp;
  @   \disjoint(a, frameI) &amp;&amp;
  @   \disjoint(list, frameTA) &amp;&amp;
  @   \disjoint(list, frameI) &amp;&amp;
  @   \disjoint(t, frameI) &amp;&amp;
  @   \disjoint(out, frameS) &amp;&amp;
  @   \disjoint(out, frameTA) &amp;&amp;
  @   \disjoint(out, frameI) &amp;&amp;
  @   \disjoint(list, relevant) &amp;&amp;
  @   \disjoint(t, relevant) &amp;&amp;
  @   \disjoint(n, relevant) &amp;&amp;
  @   \disjoint(a, relevant) &amp;&amp;
  @   \disjoint(csz, relevant) &amp;&amp;
  @   \disjoint(n, csz) &amp;&amp;
  @   \disjoint(list, footprintS) &amp;&amp;
  @   \disjoint(list, footprintI) &amp;&amp;
  @   \disjoint(list, footprintTA) &amp;&amp;
  @   \disjoint(t, footprintS) &amp;&amp;
  @   \disjoint(t, footprintI) &amp;&amp;
  @   \disjoint(t, footprintTA) &amp;&amp;
  @   \disjoint(out, footprintS) &amp;&amp;
  @   \disjoint(out, footprintI) &amp;&amp;
  @   \disjoint(out, footprintTA) &amp;&amp;
  @   \disjoint(n, footprintI) &amp;&amp;
  @   \disjoint(n, footprintTA) &amp;&amp;
  @   \disjoint(a, footprintI) &amp;&amp;
  @   \disjoint(a, footprintTA) &amp;&amp;
  @   \disjoint(list, frameS) &amp;&amp;
  @   \disjoint(t, frameS) &amp;&amp;
  @   \disjoint(t, frameTA) &amp;&amp;
  @   \disjoint(n, frameAl) &amp;&amp;
  @   \disjoint(csz, frameAl) &amp;&amp;
  @   \disjoint(list, frameAl) &amp;&amp;
  @   \disjoint(t, frameAl) &amp;&amp;
  @   \disjoint(out, frameAl) &amp;&amp;
  @   \disjoint(list, footprintAl) &amp;&amp;
  @   \disjoint(t, footprintAl) &amp;&amp;
  @   \disjoint(out, footprintAl) &amp;&amp;
  @   \disjoint(a, footprintAl) &amp;&amp;
  @   \disjoint(csz, frameS) &amp;&amp;
  @   \disjoint(csz, frameTA) &amp;&amp;
  @   \disjoint(csz, frameI);
  @*/

/*@ assignable \hasTo(n), frameS;
  @ accessible csz, footprintS;
  @ normal_behavior ensures n == csz &amp;&amp; n &gt;= 0;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement size;
/*@ assignable \hasTo(a), frameAl;
  @ accessible n, footprintAl;
  @ normal_behavior ensures a != null &amp;&amp; a.length == n;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Alloc;
list = a;
/*@ assignable frameI;
  @ accessible footprintI;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Intf;
/*@ assignable \hasTo(t), frameTA;
  @ accessible a, csz, footprintTA;
  @ normal_behavior ensures (csz &lt;= a.length ==&gt; t == a);
  @ exceptional_behavior requires throwsExcTA(\value(footprintTA));
  @ return_behavior requires false;
  @*/
\abstract_statement toArray;
out = list;</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


## D1-order: array creation inside the call vs. in a separate statement

```
before:  rv = R;  n = size();  a = new Object[n];  r = toArray(a);      (Java evaluates the receiver first)
after :  n = size();  a = new Object[n];  rv = R;  r = toArray(a);
```

With a receiver that is a local variable (Cases 3 and 13), `R` reads a local, and the two programs are
identical up to the name of the array variable. The model allows an arbitrary receiver expression `R`.

Assumptions of D1-order-main:
- `size()` is side-effect free (`assignable \hasTo(n)` only) and does not throw, and its result is `>= 0` [A, Collection
  contract on a non-null receiver]. It moves across `R`. If it could throw, `R`'s side effects would happen only in
  the before-version (N3). If it had side effects and `R` threw, they would happen only in the after-version (N4).
- The allocation changes no existing location [J] (`Alloc` is `assignable \hasTo(a)` only).
- `R` does not change what `size()` reads: `\disjoint(frameR, footprintS)` [A] (N1). `R` may throw and may have
  side effects.
- `R` and the allocation do not interfere: `\disjoint(frameR, footprintAl)`, `\disjoint(frameAl, footprintR)` [J].
- Locals `rv`, `n`, `a`, `r`, `out` are not read or written by the abstract parts [J].

With a receiver that is a local variable (Cases 3 and 13), `R` reads a local and has no effects, so only the
`size()` conditions remain. These hold for every `java.util` collection when the receiver is non-null. If the
receiver is `null`, the before-version throws `NullPointerException` at `set.size()` (arguments are evaluated before
the null check of the receiver), and so does the after-version, at the same `set.size()`.

**Model `D1-order-main`**: Array argument created inline vs. in a separate statement before the call (Case 13), receiver given by an expression R. Exact source: [`models/D1/D1-order-main.aer`](models/D1/D1-order-main.aer). KeY: CLOSED, 5646 nodes, 0 open goals, 36.599 s, Java int.

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(rv, frameS) &amp;&amp;
  @   \disjoint(rv, footprintS) &amp;&amp;
  @   \disjoint(rv, frameTA) &amp;&amp;
  @   \disjoint(rv, relevant) &amp;&amp;
  @   \disjoint(rv, footprintR) &amp;&amp;
  @   \disjoint(n, frameR) &amp;&amp;
  @   \disjoint(n, footprintR) &amp;&amp;
  @   \disjoint(n, footprintS) &amp;&amp;
  @   \disjoint(n, frameTA) &amp;&amp;
  @   \disjoint(n, relevant) &amp;&amp;
  @   \disjoint(a, frameR) &amp;&amp;
  @   \disjoint(a, footprintR) &amp;&amp;
  @   \disjoint(a, frameS) &amp;&amp;
  @   \disjoint(a, frameTA) &amp;&amp;
  @   \disjoint(a, relevant) &amp;&amp;
  @   \disjoint(r, frameR) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, relevant) &amp;&amp;
  @   \disjoint(r, footprintTA) &amp;&amp;
  @   \disjoint(out, frameR) &amp;&amp;
  @   \disjoint(out, frameS) &amp;&amp;
  @   \disjoint(out, frameTA) &amp;&amp;
  @   \disjoint(out, footprintR) &amp;&amp;
  @   \disjoint(out, footprintS) &amp;&amp;
  @   \disjoint(out, footprintTA) &amp;&amp;
  @   \disjoint(r, footprintR) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(r, frameR) &amp;&amp;
  @   \disjoint(n, footprintTA) &amp;&amp;
  @   \disjoint(a, footprintTA) &amp;&amp;
  @   \disjoint(rv, footprintTA) &amp;&amp;
  @   \disjoint(a, footprintS) &amp;&amp;
  @   \disjoint(r, footprintAl) &amp;&amp;
  @   \disjoint(a, footprintAl) &amp;&amp;
  @   \disjoint(r, footprintTA) &amp;&amp;
  @   \disjoint(frameR, footprintAl) &amp;&amp;
  @   \disjoint(frameAl, footprintR) &amp;&amp;
  @   \disjoint(frameAl, frameR) &amp;&amp;
  @   \disjoint(rv, frameAl) &amp;&amp;
  @   \disjoint(rv, footprintAl) &amp;&amp;
  @   \disjoint(r, frameAl) &amp;&amp;
  @   \disjoint(out, frameAl) &amp;&amp;
  @   \disjoint(n, frameAl) &amp;&amp;
  @   \disjoint(frameR, footprintS) &amp;&amp;
  @   \disjoint(frameS, footprintR) &amp;&amp;
  @   \disjoint(frameR, frameS) &amp;&amp;
  @   \mutex(throwsExcR(\value(footprintR)), throwsExcS(\value(footprintS)));
  @*/

/*@ assignable \hasTo(rv), frameR;
  @ accessible footprintR;
  @ exceptional_behavior requires throwsExcR(\value(footprintR));
  @ return_behavior requires false;
  @*/
\abstract_statement recv;
/*@ assignable \hasTo(n);
  @ accessible footprintS;
  @ normal_behavior ensures n &gt;= 0;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement size;
/*@ assignable \hasTo(a);
  @ accessible n, footprintAl;
  @ normal_behavior ensures a != null &amp;&amp; a.length == n;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Alloc;
/*@ assignable \hasTo(r), frameTA;
  @ accessible rv, a, footprintTA;
  @ exceptional_behavior requires throwsExcTA(\value(footprintTA));
  @ return_behavior requires false;
  @*/
\abstract_statement toArray;
out = r;</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(rv, frameS) &amp;&amp;
  @   \disjoint(rv, footprintS) &amp;&amp;
  @   \disjoint(rv, frameTA) &amp;&amp;
  @   \disjoint(rv, relevant) &amp;&amp;
  @   \disjoint(rv, footprintR) &amp;&amp;
  @   \disjoint(n, frameR) &amp;&amp;
  @   \disjoint(n, footprintR) &amp;&amp;
  @   \disjoint(n, footprintS) &amp;&amp;
  @   \disjoint(n, frameTA) &amp;&amp;
  @   \disjoint(n, relevant) &amp;&amp;
  @   \disjoint(a, frameR) &amp;&amp;
  @   \disjoint(a, footprintR) &amp;&amp;
  @   \disjoint(a, frameS) &amp;&amp;
  @   \disjoint(a, frameTA) &amp;&amp;
  @   \disjoint(a, relevant) &amp;&amp;
  @   \disjoint(r, frameR) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, relevant) &amp;&amp;
  @   \disjoint(r, footprintTA) &amp;&amp;
  @   \disjoint(out, frameR) &amp;&amp;
  @   \disjoint(out, frameS) &amp;&amp;
  @   \disjoint(out, frameTA) &amp;&amp;
  @   \disjoint(out, footprintR) &amp;&amp;
  @   \disjoint(out, footprintS) &amp;&amp;
  @   \disjoint(out, footprintTA) &amp;&amp;
  @   \disjoint(r, footprintR) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(r, frameR) &amp;&amp;
  @   \disjoint(n, footprintTA) &amp;&amp;
  @   \disjoint(a, footprintTA) &amp;&amp;
  @   \disjoint(rv, footprintTA) &amp;&amp;
  @   \disjoint(a, footprintS) &amp;&amp;
  @   \disjoint(r, footprintAl) &amp;&amp;
  @   \disjoint(a, footprintAl) &amp;&amp;
  @   \disjoint(r, footprintTA) &amp;&amp;
  @   \disjoint(frameR, footprintAl) &amp;&amp;
  @   \disjoint(frameAl, footprintR) &amp;&amp;
  @   \disjoint(frameAl, frameR) &amp;&amp;
  @   \disjoint(rv, frameAl) &amp;&amp;
  @   \disjoint(rv, footprintAl) &amp;&amp;
  @   \disjoint(r, frameAl) &amp;&amp;
  @   \disjoint(out, frameAl) &amp;&amp;
  @   \disjoint(n, frameAl) &amp;&amp;
  @   \disjoint(frameR, footprintS) &amp;&amp;
  @   \disjoint(frameS, footprintR) &amp;&amp;
  @   \disjoint(frameR, frameS) &amp;&amp;
  @   \mutex(throwsExcR(\value(footprintR)), throwsExcS(\value(footprintS)));
  @*/

/*@ assignable \hasTo(n);
  @ accessible footprintS;
  @ normal_behavior ensures n &gt;= 0;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement size;
/*@ assignable \hasTo(a);
  @ accessible n, footprintAl;
  @ normal_behavior ensures a != null &amp;&amp; a.length == n;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Alloc;
/*@ assignable \hasTo(rv), frameR;
  @ accessible footprintR;
  @ exceptional_behavior requires throwsExcR(\value(footprintR));
  @ return_behavior requires false;
  @*/
\abstract_statement recv;
/*@ assignable \hasTo(r), frameTA;
  @ accessible rv, a, footprintTA;
  @ exceptional_behavior requires throwsExcTA(\value(footprintTA));
  @ return_behavior requires false;
  @*/
\abstract_statement toArray;
out = r;</pre></td></tr></table>

- Relational precondition: `true`
- Relational postcondition: `\result_1==\result_2`


## Derived condition and assessment of the document's condition

For **D1-order** (array creation moved before the receiver), the derived condition is: `size()` is not moved past
anything it depends on (`R` does not write `size()`'s inputs, N1), and the reordering of `size()` and `R` is
invisible: not both may throw (N2), and if one has effects the other must not throw (N3, N4). The proved theorem
takes the common case (`size()` effect-free and non-throwing, `R` arbitrary). The document gives no condition for
this shape, and none is needed for a local receiver.

For **D1-case3** (using the pre-allocated array instead of the return value), the derived condition is the
`Collection.toArray(T[])` contract ("if the collection fits, `a` is returned") plus "the collection does not grow
between `size()` and `toArray`" (N2). Shrinking is allowed (D1-case3-W). The document's "non-null elements" is not
needed for behaviour.

Complete declarations of `D1-case3-W-may-shrink` (everything the programs above may refer to):

| Declaration | Name | Signature / observation |
|---|---|---|
| abstract location set | `relevant` | observed (`relevant`) |
| abstract location set | `frameS` | not observed |
| abstract location set | `footprintS` | not observed |
| abstract location set | `frameTA` | not observed |
| abstract location set | `footprintTA` | not observed |
| abstract location set | `frameI` | not observed |
| abstract location set | `footprintI` | not observed |
| abstract location set | `frameAl` | not observed |
| abstract location set | `footprintAl` | not observed |
| predicate (uninterpreted) | `throwsExcTA` | `(any)` |
| program variable | `csz` | `int`; not compared |
| program variable | `n` | `int`; not compared |
| program variable | `a` | `java.lang.Object[]`; not compared |
| program variable | `list` | `java.lang.Object`; not compared |
| program variable | `t` | `java.lang.Object`; not compared |
| program variable | `out` | `java.lang.Object`; compared after the run (index 1) |

The specification of every abstract placeholder is the JML comment in front of it in the program text; the `ae_constraint` block is identical in both programs.


## Status

**General theorem proved** for both shapes under the derived [A] API conditions (D1-order-main, D1-case3-main and
the weaker D1-case3-W-may-shrink), with Java semantics. **Modelling limitations:** the allocation is abstracted
(fresh-object identity, `OutOfMemoryError` not modelled), and the collection's size is a model variable (see the
encoding notes). For D1-order, the alternative where `size()` has effects but `R` cannot throw was not modelled:
**not investigated**.

## Results

| Model | Kind | What it states / what is removed | KeY result | Verdict |
|---|---|---|---|---|
| `D1-case3-main` | main | toArray(new T[size()]) result vs. the pre-allocated array (Case 3). Collection contract: size() >= 0 and toArray(a) returns a when the collection fits; size() and toArray do not change the collection; nothing in between (code or other threads) changes it | CLOSED, 5747 nodes, 0 open goals, 125.512 s, Java int | **proved** |
| `D1-order-main` | main | Array argument created inline vs. in a separate statement before the call (Case 13), receiver given by an expression R. size() is side-effect free and does not throw, and its result is >= 0 (Collection contract); R does not change size()'s inputs; R may throw and have side effects. If R is a local variable (Cases 3, 13) the R conditions hold trivially | CLOSED, 5646 nodes, 0 open goals, 36.599 s, Java int | **proved** |
| `D1-case3-W-may-shrink` | variant | Weaker: the collection may change in between, as long as it does not grow beyond the allocated length. Intf may write the collection's size but ensures csz <= n | CLOSED, 5739 nodes, 0 open goals, 129.587 s, Java int | **proved** |
| `D1-case3-N1-no-toArray-contract` | neg | a collection whose toArray(a) does not return a although it fits (contract violated). toArray has no contract | OPEN, 5485 nodes, 1 open goals, 109.921 s, Java int | **counterexample** (`D1-case3-N1-no-toArray-contract`) |
| `D1-case3-N2-collection-grows` | neg | the collection grows between size() and toArray (another thread, or code in between). drops \disjoint(csz, frameI) | OPEN, 5696 nodes, 1 open goals, 146.716 s, Java int | **counterexample** (`D1-case3-N2-collection-grows`) |
| `D1-case3-N3-size-changes-collection` | neg | size() does not report the size the collection has afterwards (e.g. size() itself adds elements). size() contract weakened to n >= 0 and size() may write csz | OPEN, 5676 nodes, 1 open goals, 156.245 s, Java int | **counterexample** (`D1-case3-N3-size-changes-collection`) |
| `D1-order-N1-R-changes-size-inputs` | neg | evaluating the receiver expression changes what size() reads (e.g. getSet() refills the set). drops \disjoint(frameR, footprintS) | OPEN, 5149 nodes, 4 open goals, 33.284 s, Java int | **counterexample** (`D1-order-N1-R-changes-size-inputs`) |
| `D1-order-N2-both-may-throw` | neg | receiver expression and size() may both throw (different exception first). size() may throw; drops the \mutex | OPEN, 6618 nodes, 2 open goals, 39.817 s, Java int | **counterexample** (`D1-order-N2-both-may-throw`) |
| `D1-order-N3-size-throws-after-R-effect` | neg | size() may throw (e.g. NullPointerException on a null collection) and R has an observable side effect. size() may throw (R and size() still never both throw) | OPEN, 6429 nodes, 1 open goals, 42.927 s, Java int | **counterexample** (`D1-order-N3-size-throws-after-R-effect`) |
| `D1-order-N4-size-effect-R-throws` | neg | size() has an observable side effect and R may throw. size() writes frameS | OPEN, 6258 nodes, 1 open goals, 43.803 s, Java int | **counterexample** (`D1-order-N4-size-effect-R-throws`) |


## Counterexamples

- **DIFFERENT** `D1-case3-N1-no-toArray-contract` (cex/Phase2Cex.java): list = set.toArray(new String[n]); list[0] = "Z" observable via the returned array vs the allocated one / before: returns [a] / after : returns [null]
- **DIFFERENT** `D1-case3-N2-collection-grows` (cex/Phase2Cex.java): the collection grows between size() and toArray / before: returns [a, late] / after : returns [null]
- **DIFFERENT** `D1-case3-N3-size-changes-collection` (cex/Phase2Cex.java): size() adds an element / before: returns [a, s1] / after : returns [null]
- **DIFFERENT** `D1-order-N1-R-changes-size-inputs` (cex/Phase2Cex.java): getSet().toArray(new String[set.size()]) where getSet() removes an element / before: returns [] / after : returns [null]
- **DIFFERENT** `D1-order-N2-both-may-throw` (cex/Phase2Cex.java): receiver expression throws IllegalStateException, size() throws UnsupportedOperationException / before: throws IllegalStateException / after : throws UnsupportedOperationException
- **DIFFERENT** `D1-order-N3-size-throws-after-R-effect` (cex/Phase2Cex.java): receiver expression logs, then size() throws NullPointerException (collection null) / before: returns NullPointerException log=[R] / after : returns NullPointerException log=[]
- **DIFFERENT** `D1-order-N4-size-effect-R-throws` (cex/Phase2Cex.java): size() counts its calls, receiver expression throws / before: returns IllegalStateException calls=0 / after : returns IllegalStateException calls=1

## Coverage of document examples

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 D1 example / Case 13 (`return emptyNames.toArray(new String[emptyNames.size()])` vs. separate allocation) | D1-order-main with `R` = local variable | none beyond `size() >= 0` |
| Case 3 (`set.toArray(list)` then `Arrays.sort(list); return list`) | D1-case3-main (or the weaker D1-case3-W-may-shrink) | `HashSet` satisfies the `toArray(T[])` contract; the set is local and not shared, so no other thread changes it |

---

# Status of the nine theorems

"Proved" always means: KeY closed the model with 0 open goals under Java `int` semantics. Conditions are
labelled [J] Java guarantee, [S] syntactic, [A] semantic, [P] prover aid, [D] definitional (see the introduction).

| # | Transformation | Status | Strongest theorem proved (model) | Derived condition (with kinds) | Gap / what is not proved |
|---|---|---|---|---|---|
| A1 | Local variable elimination | **Proved only under stronger conditions** | A1-S: `e` side-effect free (may read the heap and throw) | [A] `e`'s inputs unchanged between definition and each use; [A] `e`'s extra effects unobservable or idempotent; [S] every occurrence replaced, `v` not reassigned | Effectful `e` (A1-main, A1-W): **open, prover limitation** (no abstract-update commutation in KeY-AE; probes X1–X4). Several occurrences: induction not machine-checked |
| A2 | Repeated evaluation introduction | **Proved only under stronger conditions** | A2-S: `e` side-effect free | as A1, plus [S] `v` not reassigned between check and use; guard, intermediate code and `e` may throw | Effectful `e` (A2-main, A2-W): **open, prover limitation** |
| A3 | Expression-to-variable substitution | **General theorem proved** (document shape) / **proved only under stronger conditions** (reuse shape) | A3-fresh-local-at-use: no condition at all; A3-S for reuse of an earlier local (Case 14) | reuse: [S] `x` not reassigned; [A] inputs of `e` unchanged; [A] effects unobservable or idempotent | Reuse with effectful `e` (A3-main, A3-W): **open, prover limitation** |
| B1 | Indirect predicate substitution | **General theorem proved** | B1G-*: arbitrary operand computations (effects, exceptions, aliasing), all six operators | `==`, `!=`: none. `<`, `<=`, `>`, `>=`: [A] `x - y` does not overflow at the comparison. **Exact**: KeY-proved biconditional lemma | none for the schema. The general models need [J] range facts for `\hasTo` locals |
| B2 | Method semantics encapsulation | **General theorem proved** | B2-main: arbitrary computation (effects, exceptions) | [S] statically bound helper; [S] argument a local (or stable, effect-free); [A] helper body = inline computation | **Modelling limitation:** dispatch and stack depth not in AE (dispatch: Java counterexample). Concrete Case 11 bodies open at `String.isEmpty` (no contract) |
| B3 | Conditional control-flow restructuring | **Proved only under stronger conditions** | B3-main (`Q` side-effect free; `f` may have effects and throw); B3-case1-S | [A] `Q ⇔ P(f)`; [A] `f` throws only where `P(f)` holds; [A] `f`'s effects unobservable on the else path; [A] `Q` non-throwing, effects unobservable; [S] `i` dead outside the then-branch | Effectful `Q` (B3-W) and effectful `p`, `v` (B3-case1-main): **open, prover limitation** |
| C1 | Independent counter introduction | **Open: prover limitation** (whole-loop search does not complete) | none for whole loops. Separate evidence: one-iteration lemma C1-step-main (proved) | [A] body does not reassign `a`; [S] body does not assign the counter and reads it only via the index value; [S] counter dead after an abrupt exit. Not needed: destination capacity, pure/non-throwing body, untouched source elements | C1-main (with [P] `\disjoint(frameB, a[*])`): TIMEOUT 3000 s. Necessity of each condition: Java counterexamples. Sufficiency: handwritten argument + step lemma only |
| C2 | Indirect index introduction | **Open: prover limitation** (whole-loop search does not complete) | none for whole loops. Separate evidence: one-iteration lemma C2-step-main (proved, Java semantics, `len == 2*b.length`) | [A] `len == 2*b.length` or (`len == 2*b.length - 1` and `len < MAX_VALUE`) or (`len < 0` and `b.length == 0`), exact for an arbitrary body; [A] body does not assign `i`, `j`, `len`, `b` | C2-main-weak: TIMEOUT 3000 s. Exactness: handwritten iteration-count argument + Java executions at every boundary. The document-condition variant was not run (not investigated) |
| D1 | Alternative API invocation | **General theorem proved** (both shapes) | D1-order-main; D1-case3-main and D1-case3-W-may-shrink | order: [A] `R` does not change `size()`'s inputs; `size()` effect-free, non-throwing. case3: [A] `toArray(T[])` contract; [A] collection does not grow (may shrink) | **Modelling limitation:** allocation abstracted, `OutOfMemoryError` not modelled. Effectful `size()` with non-throwing `R`: **not investigated** |

# Mapping of the 15 Phase 1 cases

A case is covered only if its code is an instance of the schema *and* the theorem's conditions hold for it. The
extra assumptions are what must hold on the concrete snippet.

| Case | Category | Theorem applied | Covered? | Additional assumptions on the snippet |
|---|---|---|---|---|
| 1 | B3 (+B2) | B3-case1-S-side-effect-free; B2-main for `isEmpty` | **yes** | `StringUtils.isEmpty` side-effect free and static |
| 2 | A1 | A1-S-side-effect-free | **yes** | `field.getName()` side-effect free; `field` not reassigned in between |
| 3 | D1 | D1-case3-main (or W) | **yes** | `HashSet` meets the `toArray(T[])` contract; the set is a local, not shared with other threads |
| 4 | A2 | A2-S-side-effect-free | **yes** | `HashMap.get` side-effect free; no concurrent modification of the map between the two lookups |
| 5 | C2 + iterator → `get(i)` | none | **no** | the index part is the C2 pattern with guard `j + 1 < result.length`; the iterator-to-`get(i)` substitution is not formalized (needs the `List` contract and no structural modification) |
| 6 | A1 (three occurrences) | A1-S-side-effect-free, once per occurrence | **partly** | `method.getName()` side-effect free. Composing the three single-occurrence results is an induction that is **not machine-checked** |
| 7 | A1 | none | **no** | `getParameterTypes()` returns a fresh copy, so `e`'s value is not the same object at each evaluation (violates the derived condition). Equivalence holds only for the content read (`.length`, `[0]`): a content-only argument, not formalized; a Java witness agrees |
| 8 | B3 | B3-main, inside the else-branch of the unchanged `contains("://")` test | **yes** | `s.contains(":") ⇔ s.lastIndexOf(':') >= 0` (JDK contract, assumed); `host` non-null |
| 9 | B1 | B1G-eq-all-int (general) and B1-arrays-eq (value model) | **yes** | none (`==` needs no condition); null arrays throw the same NPE in both |
| 10 | C1 | C1 (whole-loop theorem open); C1-step-main as separate evidence | **no** (no machine-checked whole-loop theorem) | `methodArgTypes` freshly allocated (not aliased with `parameterTypes`); `index` dead after the loop; `getName()` may throw (covered) |
| 11 | B2 | B2-main | **yes** (concrete bodies: hand-checked De Morgan step) | `isNotEmpty` static; `isNotEmpty(s) == !(s == null \|\| s.isEmpty())` |
| 12 | B2 (+B1-style) | B2-main for `length(s) == 0` | **partly** | null-safe `length(s)`; the second check `length > 1` vs `s.length() > 1` is argued (reached only with `s != null`), not modelled |
| 13 | D1 | D1-order-main | **yes** | receiver a local variable; `size() >= 0` |
| 14 | A3 (reuse) | A3-S-side-effect-free | **yes** | `host` not reassigned; `String.length()` side-effect free |
| 15 | C2 | C2 (whole-loop theorem open); C2-step-main as separate evidence | **no** (no machine-checked whole-loop theorem) | `length` checked `>= 0` and even, `bytes = new byte[length >>> 1]`: so `len == 2 * b.length`, inside the weak condition; the body `bytes[k] = decodeHexByte(hexDump, fromIndex + m)` does not assign the loop variables or `bytes` |

# Revisions with respect to Phase 2

- **Java semantics everywhere.** C2's step lemma, which Phase 2 proved only with mathematical integers plus an
  exhaustive Java check, is now proved under Java semantics (`mod_axiom` device). No Phase 3 verdict uses
  mathematical integers.
- **B1** generalized from operand values to arbitrary operand computations, and the condition is shown to be exact
  (KeY lemma, both directions).
- **C2 condition corrected and weakened.** The document's "even length" is sufficient but not necessary. The
  derived exact condition admits `len = 2n - 1` (below `Integer.MAX_VALUE`) and negative `len` with empty `b`.
  Phase 2's model name "length-odd" covered only `len = 2n + 1`.
- **C1 condition corrected.** "Destination has sufficient capacity" is not needed for equivalence. Element writes
  to the source array are allowed (schema-level argument, step lemma). The counter condition is "dead after an
  abrupt exit".
- **Loops.** Phase 2 reported C1/C2 via step lemmas plus a pen-and-paper induction. Phase 3 no longer counts that
  as a proof. The whole-loop models were re-encoded (quantifier-free invariants, [D] constants), but KeY still
  times out, so C1 and C2 are reported as **open**. Cases 10 and 15 are therefore no longer counted as covered.
- **A family / B3.** New probes (X1–X4) show that the open goals do not depend on how weak the frame conditions are.
  The gap is a missing calculus rule, so the status is "open: prover limitation", not "condition too weak".
- All Phase 2 models that were taken over were rerun unchanged with the Phase 3 driver. Every verdict is the same
  as in Phase 2, except C2-step-main, which is now closed (`mod_axiom`). The Phase 2 arithmetic-form C2 models
  (mathematical integers) were not taken over. The Phase 2 package is
  in `../phase2-semantic-preservation/`.

# Limitations and unresolved questions

1. **Effectful re-evaluation (A1, A2, A3, B3).** The semantically derived condition "effects unobservable or
   idempotent" is not machine-checked. KeY-AE 2.7 has no rule to move or drop an abstract update past another
   abstract update. Proving it would need such a rule (sound when the frames are disjoint from everything read
   later) or a different tool. All concrete cases use side-effect-free calls, so the case table does not depend
   on this gap.
2. **"Weakest" claims.** Only B1 (KeY-proved biconditional), C2 (exact iteration-count argument for an arbitrary
   body, with Java witnesses for each boundary) and the C1 counter conditions (counterexamples) are claimed to be
   weakest, and only *for an arbitrary body/operand*. The frame-based conditions of A1–A3, B3 and D1 are
   sufficient formulations. Each element is necessary in the sense that dropping it yields a Java counterexample,
   but they are not the weakest possible conditions.
3. **Modelling scope.** Abstract parts always terminate (non-termination is not compared). Allocation identity,
   `OutOfMemoryError`, `StackOverflowError` depth, dynamic dispatch and data races below sequential consistency are
   outside the models. API facts (`contains`/`lastIndexOf`, `toArray(T[])`, `Collection.size()`) are assumed
   contracts.
4. **Prover-aid assumptions.** [P] conditions are listed per theorem. The main ones are: side-effect-free `e`/`Q`
   (A, B3), `\disjoint(frameB, a[*])` for the C1 whole-loop model, and body-input disjointness in C1/C2.
5. **Whole-loop proofs (C1, C2).** Both time out at 3000 s / 400,000 steps. Possible next steps: an interactive
   proof in the KeY GUI starting from the saved bundles, or a loop-coupling (synchronized) relational rule.
6. **Not investigated:** the C2 document-condition whole-loop variant (the run failed at start-up); D1-order with an effectful `size()` and a non-throwing receiver; iterator-to-index
   substitution (Case 5); content-only stability (Case 7).

---

# Package contents and reproduction

| Path | Contents |
|---|---|
| `REPORT.md` | this report (generated by `tools/build_report3.py` from `report/*.md` and the result files) |
| `models/<dir>/` | the exact `.aer` models KeY was run on, `bundles/` (proof obligations KeY loaded), `goals/` (open-goal dumps), `results.tsv` (every run; the last line per model is reported) |
| `models/meta-*.json` | per-model metadata (category, kind, statement, assumptions) |
| `lemmas/` | JML lemma classes and their KeY results (`B1`: exactness lemma; `sanity`: two false contracts that must stay open) |
| `cex/` | Java counterexamples and witnesses (`Phase2Cex.java` from Phase 2, `Phase3Cex.java` new) and their outputs |
| `exp/` | experiments that are **not** results (earlier encodings, probes X1–X4, diagnostic runs, crashes, generated but unrun whole-loop negatives) |
| `logs/` | raw driver output of every Phase 3 run |
| `driver/` | `RunP3.java` (relational models; Java semantics check; `POSTRULES`), `RunJML.java` (JML contracts) |
| `tools/` | generators (`gen3_B1.py`, `gen3_C.py`, `exp_A.py`, `p2lib.py`) and the report builder |
| `../phase2-semantic-preservation/` | the Phase 2 package (in this repository; files identical to Phase 3 files are stored only here, see its `IDENTICAL-IN-PHASE3.tsv`) |
| `SHA256SUMS` | checksums of every file |

**Requirements.** Java 11+, Python 3, and `key-2.7-AE.jar` (KeY 2.7 with Abstract Execution, as distributed with
REFINITY; not included; SHA-256 `471f0669283f078e0b74526d6ad2ff55a211b01687663e8b16410c05976dad60`). Set
`KEY_JAR` to the jar (default `./key-2.7-AE.jar`) and compile the driver with
`javac -cp key-2.7-AE.jar driver/*.java`.

**Rerun a model directory**, e.g. B1 or C2's step lemma:

```bash
TMO=900 ./run.sh models/B1
```

```bash
POSTRULES=mod_axiom TMO=900 ./run.sh models/C2s
```

Whole-loop models: `POSTRULES=mod_axiom TMO=3000 MAXSTEPS=400000`. Lemmas:
`java -cp key-2.7-AE.jar:driver RunJML lemmas/B1`. Java executions: `javac cex/Phase3Cex.java && java -cp cex Phase3Cex`.
Regenerate models: `python3 tools/gen3_B1.py <dir>`, `python3 tools/gen3_C.py <dir> v2` (or `v2neg`). Models copied
from Phase 2 are regenerated by the Phase 2 generators in `../phase2-semantic-preservation/tools/`.
