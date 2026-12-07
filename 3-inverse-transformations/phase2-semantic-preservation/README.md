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

Exact source: [`models/A2/A2-main.aer`](models/A2/A2-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


### What KeY establishes for A2

- **A2-main (side effects allowed but unobservable): NOT PROVED.** KeY result: OPEN, 6555 nodes, 3 open goals, 106.242 s. It is not a
  step limit: the proof search stops with 3 open goals. In each one the after-version contains the second
  abstract update of `e`, applied after `A`'s update, and KeY would have to show that this update leaves
  `\value(footprintB)` and `\value(relevant)` unchanged. That follows from `\disjoint(frameE, footprintB)` and
  `\disjoint(frameE, relevant)`, but KeY-AE has no rule that drops an abstract update under a disjoint location set
  when another abstract update sits between it and the use. The semantic argument above is a pen-and-paper proof
  only and is **not** machine-checked.
- **A2-S-side-effect-free: PROVED.** CLOSED, 6192 nodes, 0 open goals, 102.039 s. This is the same model with `e` declared
  `assignable \nothing`. `e` may still read arbitrary heap state (`footprintE`) and throw (`throwsExcE`), and
  `C`, `A`, `B` are unrestricted apart from the [A] stability constraints and the [S] no-reassignment constraint. This is
  the machine-checked conditional theorem for A2. It covers getters, `Map.get`, `String.length()` and similar
  calls that have no side effects.
- The difference between the two (effects that exist but are never observed, e.g. caching or lazy
  initialisation) is the only part that remains unproved.

## Results

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `A2-main` | main | A2 main theorem | OPEN, 6555 nodes, 3 open goals, 106.242 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `A2-S-side-effect-free` | variant | Stronger assumption: e is side-effect free (may read the heap and throw) | CLOSED, 6192 nodes, 0 open goals, 102.039 s | **PROVED** |
| `A2-W-idempotent-effects` | variant | Weaker: e's side effects observable but idempotent (nothing else writes frameE between the evaluations) | OPEN, 7652 nodes, 9 open goals, 127.016 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `A2-N1-e-writes-own-footprint` | neg | e modifies its own inputs (e.g. it.next(), counter.incrementAndGet(), a call that allocates) | OPEN, 8322 nodes, 12 open goals, 402.275 s | **DISPROVED** (KeY open; Java counterexample) |
| `A2-N2-A-writes-e-footprint` | neg | code between the evaluations changes e's inputs (e.g. map.put(k, ...), or another thread) | OPEN, 7830 nodes, 12 open goals, 244.177 s | **DISPROVED** (KeY open; Java counterexample) |
| `A2-N3-guard-writes-e-footprint` | neg | the guard changes e's inputs | OPEN, 8324 nodes, 12 open goals, 189.653 s | **DISPROVED** (KeY open; Java counterexample) |
| `A2-N4-e-effects-observable` | neg | e's side effects are observable and may be clobbered (no unobservability, no idempotence condition) | OPEN, 7177 nodes, 9 open goals, 138.203 s | **DISPROVED** (KeY open; Java counterexample) |
| `A2-N5-A-reassigns-v` | neg | the local v is reassigned between the check and the use | OPEN, 7701 nodes, 9 open goals, 161.869 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `A2-N1-e-writes-own-footprint` (DIFFERENT): e = it.next(): v = it.next(); if (v != null) use(v)  ->  use(it.next()) / before: returns 1 / after : returns 2
- `A2-N2-A-writes-e-footprint` (DIFFERENT): v = map.get(k); if (v != null) { <other thread removes k>; use(v) }  ->  use(map.get(k)) / before: returns 8 / after : throws NullPointerException
- `A2-N3-guard-writes-e-footprint` (DIFFERENT): v = list.size(); if (v > 0 && list.add("x")) use(v)  ->  use(list.size()) / before: returns 1 / after : returns 2
- `A2-N4-e-effects-observable` (DIFFERENT): e = lookup() which records each call; observable: number of calls / before: returns 1 / after : returns 2
- `A2-N5-A-reassigns-v` (DIFFERENT): v = map.get(k); if (v != null) { v = 0; use(v) }  ->  ... use(map.get(k)) / before: returns 0 / after : returns 7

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
| Section 3 A2 example (`map.get(k)` checked, then re-fetched) | A2-main | the map entry does not change between the two `get` calls (no `put`/`remove` in between, no concurrent modification). `HashMap.get` has no side effects. |
| Case 4 (`partitionToFileGroupsMap.get(partition)`) | A2-main (`C` is `fileGroups == null \|\| fileGroups.isEmpty()`, `A` is empty, the use is the `ArrayList` constructor argument) | Same as the document: no concurrent modification of the map between the lookups. This is an assumption about the environment; the proof cannot discharge it. |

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

Exact source: [`models/A1/A1-main.aer`](models/A1/A1-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


### What KeY establishes for A1

- **A1-main (side effects of `e` allowed but unobservable): NOT PROVED.** KeY result: OPEN, 7424 nodes, 3 open goals, 106.072 s. The
  search stops (no step limit is reached) with 3 open goals of the same kind as in A2: one version contains an
  extra abstract update of `e`, which is harmless only because its frame is disjoint from what is read or observed
  later, and KeY-AE cannot drop it through the intervening abstract updates.
- **A1-W-idempotent-effects: NOT PROVED** (OPEN, 7845 nodes, 9 open goals, 116.653 s), for the same reason (A2 section).
- **A1-S-side-effect-free: PROVED.** CLOSED, 6431 nodes, 0 open goals, 92.994 s. `e` is `assignable \nothing` but may read
  arbitrary heap state and throw. All other constraints are as in A1-main. This is the machine-checked
  conditional theorem for A1.
- `A1-N4-v-still-read-later` crashed KeY-AE ("Type analysis for general expressions is currently not implemented";
  `v` is mentioned only in `B`'s specification in the after-program), so it has no KeY verdict. In Java a leftover
  `v` either does not compile (the declaration is gone) or silently binds to a field `v`. The Java counterexample
  `A1-N4` shows the second case.

## Results

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `A1-main` | main | A1 main theorem | OPEN, 7424 nodes, 3 open goals, 106.072 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `A1-S-side-effect-free` | variant | Stronger assumption: e is side-effect free (may read the heap and throw) | CLOSED, 6431 nodes, 0 open goals, 92.994 s | **PROVED** |
| `A1-W-idempotent-effects` | variant | Weaker: e's side effects observable but idempotent | OPEN, 7845 nodes, 9 open goals, 116.653 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `A1-N1-e-writes-own-footprint` | neg | e modifies its own inputs | OPEN, 8561 nodes, 12 open goals, 462.28 s | **DISPROVED** (KeY open; Java counterexample) |
| `A1-N2-A-writes-e-footprint` | neg | receiver/arguments change between the evaluations (other code or another thread) | OPEN, 8118 nodes, 12 open goals, 209.537 s | **DISPROVED** (KeY open; Java counterexample) |
| `A1-N3-e-effects-observable` | neg | e's side effects observable | OPEN, 7822 nodes, 9 open goals, 112.957 s | **DISPROVED** (KeY open; Java counterexample) |
| `A1-N4-v-still-read-later` | neg | an occurrence of v is left (B still reads v) but its definition is removed | CRASH/TIMEOUT: Error: Type analysis for general expressions is currently not implemented: de.uka.ilkd.key.java.recoderext.AbstractExpression@473c491 <de.uka.ilkd.key.java.recoderext.AbstractExpression> Error: Type analysis for general expressions is currently not implemented: de.uka.ilkd.key.java.recoderext.Abstra | **DISPROVED** (Java counterexample; no completed KeY run) |


## Counterexamples

A1-N1 to N3 have the same phenomena as A2 and reuse its counterexamples (iterator, intervening `remove` by
another thread, logged calls). A1-N4 has its own: if an occurrence is left and the declaration is removed, Java
either rejects the program or, worse, the name silently binds to a **field** of the same name.

- `A2-N1-e-writes-own-footprint` (DIFFERENT): e = it.next(): v = it.next(); if (v != null) use(v)  ->  use(it.next()) / before: returns 1 / after : returns 2
- `A2-N2-A-writes-e-footprint` (DIFFERENT): v = map.get(k); if (v != null) { <other thread removes k>; use(v) }  ->  use(map.get(k)) / before: returns 8 / after : throws NullPointerException
- `A2-N4-e-effects-observable` (DIFFERENT): e = lookup() which records each call; observable: number of calls / before: returns 1 / after : returns 2
- `A1-N4-v-still-read-later` (DIFFERENT): String name = m.getName(); ... ; return name   (name also a field)  ->  return name resolves to the field / before: returns local / after : returns field

## Coverage of document examples

The machine-checked theorem behind the rows below is **A1-S-side-effect-free**, because A1-main is not proved.
It applies because `Method.getName()` and `Field.getName()` only return a field and have no side effects.

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 A1 example (`m.getName()`) | A1-main | `Method.getName()` returns the same `String` (an interned field) and has no side effects. `m` is not reassigned in between. |
| Case 2 (`field.getName()` in `startsWith` check and `substring`) | A1-main (the use is inside `try`, under a second condition; both are part of `A`) | as above; `Field.getName()` stable |
| Case 6 (`method.getName()`, three occurrences) | A1-main + A2 (induction) | as above |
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

Exact source: [`models/A3/A3-main.aer`](models/A3/A3-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


### What KeY establishes for A3

- **A3-main (side effects of `e` allowed but unobservable): NOT PROVED.** KeY result: OPEN, 4568 nodes, 3 open goals, 62.405 s. The
  search stops (no step limit is reached) with 3 open goals of the same kind as in A2: one version contains an
  extra abstract update of `e`, which is harmless only because its frame is disjoint from what is read or observed
  later, and KeY-AE cannot drop it through the intervening abstract updates.
- **A3-W-idempotent-effects: NOT PROVED** (OPEN, 5874 nodes, 9 open goals, 74.634 s), for the same reason (A2 section).
- **A3-S-side-effect-free: PROVED.** CLOSED, 4831 nodes, 0 open goals, 58.05 s. `e` is `assignable \nothing` but may read
  arbitrary heap state and throw. All other constraints are as in A3-main. This is the machine-checked
  conditional theorem for A3.
- `A3-fresh-local-at-use` (introducing a fresh local exactly at the use, `g = e` vs `len = e; g = len`): PROVED
  (CLOSED, 2257 nodes, 0 open goals, 24.398 s) with no assumption on `e` at all. Only the *reuse of an earlier* value needs the
  stability and effect conditions.

## Results

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `A3-main` | main | A3 main theorem (stored value reused at a later check; Case 14 shape) | OPEN, 4568 nodes, 3 open goals, 62.405 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `A3-S-side-effect-free` | variant | Stronger assumption: e is side-effect free (may read the heap and throw) | CLOSED, 4831 nodes, 0 open goals, 58.05 s | **PROVED** |
| `A3-W-idempotent-effects` | variant | Weaker: effects of the removed evaluation observable but idempotent | OPEN, 5874 nodes, 9 open goals, 74.634 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `A3-fresh-local-at-use` | variant | A3 with a fresh local introduced right at the use (doc example: int len = s.length(); if (len > 1) ...) | CLOSED, 2257 nodes, 0 open goals, 24.398 s | **PROVED** |
| `A3-N1-Mid-reassigns-x` | neg | the stored local is reassigned in between (e.g. hostLen = ...) | OPEN, 5037 nodes, 9 open goals, 55.415 s | **DISPROVED** (KeY open; Java counterexample) |
| `A3-N2-Mid-writes-e-footprint` | neg | the receiver or arguments change in between (e.g. host = other; list.add(...)) | OPEN, 5765 nodes, 12 open goals, 74.898 s | **DISPROVED** (KeY open; Java counterexample) |
| `A3-N3-e-writes-own-footprint` | neg | e modifies its own inputs | OPEN, 5753 nodes, 12 open goals, 114.938 s | **DISPROVED** (KeY open; Java counterexample) |
| `A3-N4-e-effects-observable` | neg | the removed evaluation had observable side effects | OPEN, 5814 nodes, 9 open goals, 60.434 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `A3-N1-Mid-reassigns-x` (DIFFERENT): int len = s.length(); len = 0; if (s.length() > 1) ...  ->  if (len > 1) ... / before: returns true / after : returns false
- `A3-N2-Mid-writes-e-footprint` (DIFFERENT): int len = sb.length(); sb.append("xy"); if (sb.length() > 1) ...  ->  if (len > 1) / before: returns true / after : returns false
- `A3-N3-e-writes-own-footprint` (DIFFERENT): x = it.next(); ...; g = it.next()  ->  g = x / before: returns 2 / after : returns 1
- `A3-N4-e-effects-observable` (DIFFERENT): x = e(); ...; g = e()  ->  g = x, with e() recording each call / before: returns 2 / after : returns 1

## Coverage of document examples

The machine-checked theorem behind the rows below is **A3-S-side-effect-free** (A3-main is not proved). It
applies because `String.length()` has no side effects. `A3-fresh-local-at-use` (PROVED, no assumptions) covers the
Section 3 example where the local is introduced right at the use.

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 A3 example (`int len = s.length(); if (len > 1)`) | A3-fresh-local-at-use | none |
| Case 14 (`hostLen` computed at method start, reused in `if (hostLen > 1 && ...)` and `host.charAt(hostLen - 1)`) | A3-main, applied to each occurrence | `host` is not reassigned in between (it is a parameter, not assigned); `String.length()` is pure and `String` is immutable. No concurrency concern: an immutable object and a local reference. |

---

# B1: Indirect predicate substitution

**Document (Section 3).** Before (verifiable): `int d = a.length - b.length; if (a.length == b.length) {...}`.
After: `int d = a.length - b.length; if (d == 0) {...}`. Case 9 is the Phase 1 instance.

## General formalization

```
before:  d = x - y;  if (x OP y)      { P } else { Q }
after :  d = x - y;  if (d OP 0)      { P } else { Q }        OP in { ==, !=, <, <=, >, >= }
```

| Element | Stands for | Specification |
|---|---|---|
| `x`, `y` (`int` program variables) | the operand values (e.g. `a.length`, `b.length`) | inputs; precondition `\dl_inInt(x) && \dl_inInt(y)` (they are Java ints) |
| `d` | the intermediate value, still computed in both versions | observed |
| `P`, `Q` (abstract statements) | the two branches | read `d` and their footprints; may throw or return |

Proved under **Java int semantics** (two's-complement subtraction). With REFINITY's default
overflow-ignoring semantics, every variant would be "proved", including the false ones.

The operands are modelled as values (locals). If the original predicate re-evaluates operand *expressions* (e.g.
`list1.size() == list2.size()` while `d` was computed from earlier calls), replacing them by `d` removes
evaluations. That is A3's lemma (stable inputs, unobservable effects of the removed evaluations) and needs A3's
assumptions. `.length` of an array is immutable and side-effect free, so Case 9 needs nothing more.

## Results by operator and precondition

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `B1-arrays-eq` | main | Case 9 shape with arrays: a.length == b.length vs d == 0 (a, b may be null) | CLOSED, 5302 nodes, 0 open goals, 41.323 s | **PROVED** |
| `B1-arrays-gt` | main | Case 9 shape with arrays: a.length > b.length vs d > 0 (a, b may be null) | CLOSED, 4705 nodes, 0 open goals, 48.222 s | **PROVED** |
| `B1-eq-all-int` | main | x == y  vs  (x - y) == 0, precondition: no precondition beyond x, y being ints | CLOSED, 4546 nodes, 0 open goals, 32.156 s | **PROVED** |
| `B1-ge-no-overflow` | main | x >= y  vs  (x - y) >= 0, precondition: the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4234 nodes, 0 open goals, 38.169 s | **PROVED** |
| `B1-ge-nonneg` | main | x >= y  vs  (x - y) >= 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4116 nodes, 0 open goals, 37.604 s | **PROVED** |
| `B1-gt-no-overflow` | main | x > y  vs  (x - y) > 0, precondition: the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4252 nodes, 0 open goals, 51.395 s | **PROVED** |
| `B1-gt-nonneg` | main | x > y  vs  (x - y) > 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4158 nodes, 0 open goals, 51.831 s | **PROVED** |
| `B1-le-no-overflow` | main | x <= y  vs  (x - y) <= 0, precondition: the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4264 nodes, 0 open goals, 47.297 s | **PROVED** |
| `B1-le-nonneg` | main | x <= y  vs  (x - y) <= 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4150 nodes, 0 open goals, 50.055 s | **PROVED** |
| `B1-lt-no-overflow` | main | x < y  vs  (x - y) < 0, precondition: the mathematical difference x - y is representable as an int (exact condition) | CLOSED, 4254 nodes, 0 open goals, 54.2 s | **PROVED** |
| `B1-lt-nonneg` | main | x < y  vs  (x - y) < 0, precondition: x >= 0 && y >= 0 (array lengths, sizes, string lengths) | CLOSED, 4168 nodes, 0 open goals, 50.679 s | **PROVED** |
| `B1-ne-all-int` | main | x != y  vs  (x - y) != 0, precondition: no precondition beyond x, y being ints | CLOSED, 4562 nodes, 0 open goals, 41.028 s | **PROVED** |
| `B1-ge-all-int` | neg | x >= y  vs  (x - y) >= 0, precondition: no precondition beyond x, y being ints | OPEN, 8709 nodes, 18 open goals, 80.018 s | **DISPROVED** (KeY open; Java counterexample) |
| `B1-gt-all-int` | neg | x > y  vs  (x - y) > 0, precondition: no precondition beyond x, y being ints | OPEN, 8709 nodes, 18 open goals, 105.799 s | **DISPROVED** (KeY open; Java counterexample) |
| `B1-le-all-int` | neg | x <= y  vs  (x - y) <= 0, precondition: no precondition beyond x, y being ints | OPEN, 8722 nodes, 18 open goals, 97.022 s | **DISPROVED** (KeY open; Java counterexample) |
| `B1-lt-all-int` | neg | x < y  vs  (x - y) < 0, precondition: no precondition beyond x, y being ints | OPEN, 8755 nodes, 18 open goals, 91.872 s | **DISPROVED** (KeY open; Java counterexample) |


**What this establishes.**
- `==` and `!=`: equivalent for **all** ints. `x - y == 0` iff `x == y` even when the subtraction overflows,
  because subtraction is a bijection modulo 2^32. The document's "array lengths are non-negative" is therefore
  not needed for `==`/`!=`.
- `<`, `<=`, `>`, `>=`: **disproved** for arbitrary ints. The counterexamples use `x = Integer.MIN_VALUE, y = 1`
  and `x = Integer.MAX_VALUE, y = -1`.
- `<`, `<=`, `>`, `>=`: **proved** under the exact condition "the mathematical difference fits in an int"
  (`\dl_inInt((\bigint)x - (\bigint)y)`). This is also necessary: if the difference overflows, the sign of `d`
  is wrong and the strict comparison differs. The "no-overflow" models are therefore the weakest condition.
  `x, y >= 0` (lengths, sizes) is a convenient sufficient case and is proved separately.

The array models (Case 9 shape, with `a.length` read twice) assume non-null arrays. If `a` or `b` is null, both
versions throw a `NullPointerException` at the same, unchanged first statement `d = a.length - b.length`. KeY's
allocation of that exception introduces an internal-variable difference the prover cannot discharge (see the
first array runs' goal files), so the null case is argued rather than proved.

## Counterexamples

- `B1-ge-all-int x=-2147483648 y=1` (DIFFERENT): x ge y  vs  (x - y) ge 0 / before: returns false / after : returns true
- `B1-ge-all-int x=2147483647 y=-1` (DIFFERENT): x ge y  vs  (x - y) ge 0 / before: returns true / after : returns false
- `B1-gt-all-int x=-2147483648 y=1` (DIFFERENT): x gt y  vs  (x - y) gt 0 / before: returns false / after : returns true
- `B1-gt-all-int x=2147483647 y=-1` (DIFFERENT): x gt y  vs  (x - y) gt 0 / before: returns true / after : returns false
- `B1-le-all-int x=-2147483648 y=1` (DIFFERENT): x le y  vs  (x - y) le 0 / before: returns true / after : returns false
- `B1-le-all-int x=2147483647 y=-1` (DIFFERENT): x le y  vs  (x - y) le 0 / before: returns false / after : returns true
- `B1-lt-all-int x=-2147483648 y=1` (DIFFERENT): x lt y  vs  (x - y) lt 0 / before: returns true / after : returns false
- `B1-lt-all-int x=2147483647 y=-1` (DIFFERENT): x lt y  vs  (x - y) lt 0 / before: returns false / after : returns true

## Coverage of document examples

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 B1 example (`d == 0` vs `a.length == b.length`) | B1-eq-all-int, B1-arrays-eq | none (a, b non-null; null case: same NPE at the unchanged first statement) |
| Case 9 (`value = types1.length - types2.length; if (value == 0)`) | B1-arrays-eq | none. Note: `value` is reassigned inside the loop body. That body is the same code in both versions (`P`), so this is covered. |
| Case 8 (secondary B1: `i >= 0` vs `contains`) | B3, not B1 | API contract, see B3 |
| Any `d > 0` / `d < 0` variant | B1-*-no-overflow or B1-*-nonneg | the difference must not overflow (automatic for lengths and sizes) |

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

Exact source: [`models/B2/B2-main.aer`](models/B2/B2-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`
- Method-level context (helper methods available to both programs):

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


## Results

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `B2-case11-isNotEmpty-concrete` | main | Concrete: s != null && !s.isEmpty()  vs  isNotEmpty(s) with Dubbo's StringUtils.isNotEmpty/isEmpty bodies | OPEN, 1902 nodes, 1 open goals, 20.103 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `B2-main` | main | B2 main theorem: inline computation vs call of a non-overridable helper with the same body | CLOSED, 4150 nodes, 0 open goals, 31.279 s | **PROVED** |
| `B2-N1-helper-body-differs` | neg | the helper computes something else (e.g. isNotBlank instead of isNotEmpty) | OPEN, 11718 nodes, 49 open goals, 68.057 s | **DISPROVED** (KeY open; Java counterexample) |
| `B2-N2-helper-extra-side-effect` | neg | the helper has an additional side effect (logging, caching, statistics) | OPEN, 11315 nodes, 36 open goals, 161.796 s | **DISPROVED** (KeY open; Java counterexample) |
| `B2-N3-helper-swallows-exception` | neg | the helper handles exceptions differently (e.g. null-safe helper vs. inline s.length()) | OPEN, 4787 nodes, 3 open goals, 45.489 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `B2-N1-helper-body-differs` (DIFFERENT): s != null && !s.isEmpty()  ->  isNotBlank(s)   (s = "  ") / before: returns true / after : returns false
- `B2-N2-helper-extra-side-effect` (DIFFERENT): s != null && !s.isEmpty()  ->  isNotEmptyLogged(s); observable: call counter / before: returns true/0 / after : returns true/1
- `B2-N3-helper-swallows-exception` (DIFFERENT): s.length() == 0  ->  nullSafeLength(s) == 0   (s = null) / before: throws NullPointerException / after : returns true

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

Exact source: [`models/B3/B3-main.aer`](models/B3/B3-main.aer) (the file KeY was run on).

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

Exact source: [`models/B3/B3-case1-main.aer`](models/B3/B3-case1-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


### What KeY establishes for B3

- **B3-main: PROVED** (CLOSED, 4508 nodes, 0 open goals, 29.272 s), with `q` side-effect free ([P], see above) and `f` stable
  (`\disjoint(frameF, footprintF)`, [A]).
- **B3-W-Q-effects-unobservable** (`q` may have side effects that are unobservable and do not touch `f`'s inputs):
  NOT PROVED (OPEN, 5636 nodes, 3 open goals, 30.598 s). As in A2, the open goals need an abstract update (`q`'s)
  to be dropped through a later abstract update (`f`'s). This is a prover limitation, not a counterexample.
- **B3-case1-main** (re-evaluated `p` and `v` with unobservable effects): NOT PROVED
  (OPEN, 6399 nodes, 3 open goals, 45.161 s) for the same reason.
- **B3-case1-S-side-effect-free: PROVED** (CLOSED, 4623 nodes, 0 open goals, 38.608 s). Here `p` and `v` are
  `assignable \nothing` but may read the heap and throw. This covers Case 1, where `p` and `v` are
  `StringUtils.isEmpty(...)` calls, which have no side effects.

## Results

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `B3-case1-main` | main | Case 1 shape: merged empty-checks split back into isEmpty(p) && isEmpty(v) / isEmpty(p) \|\| isEmpty(v) | OPEN, 6399 nodes, 3 open goals, 45.161 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `B3-main` | main | B3 main theorem: guard substitution with relocation of the guarded computation | CLOSED, 4508 nodes, 0 open goals, 29.272 s | **PROVED** |
| `B3-W-Q-effects-unobservable` | variant | Weaker: the new guard Q may have side effects, as long as they are unobservable and do not affect f, A, B | OPEN, 5636 nodes, 3 open goals, 30.598 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `B3-case1-S-side-effect-free` | variant | Case 1 shape with side-effect-free conditions p, v (may read the heap and throw) | CLOSED, 4623 nodes, 0 open goals, 38.608 s | **PROVED** |
| `B3-N1-contract-broken` | neg | Q is not equivalent to P(f) (e.g. contains("::") vs lastIndexOf(':') >= 0) | OPEN, 8716 nodes, 21 open goals, 35.402 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-N2-f-throws-on-else-path` | neg | f may throw where the guard is false | OPEN, 5336 nodes, 3 open goals, 29.896 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-N3-f-effects-observable` | neg | f has observable side effects (skipped on the else path after the transformation) | OPEN, 5425 nodes, 9 open goals, 30.42 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-N4-Q-effect-observable` | neg | the new guard Q has an observable side effect | OPEN, 6143 nodes, 7 open goals, 40.152 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-N5-Q-changes-f-inputs` | neg | evaluating Q changes f's inputs | OPEN, 12071 nodes, 40 open goals, 55.66 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-N6-i-used-on-else-path` | neg | i is still read on the else path (or after the if) | OPEN, 5705 nodes, 9 open goals, 39.223 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-case1-N1-p-effect-observable` | neg | p has an observable side effect (now evaluated twice) | OPEN, 6380 nodes, 6 open goals, 39.488 s | **DISPROVED** (KeY open; Java counterexample) |
| `B3-case1-N2-v-changes-p-inputs` | neg | evaluating v changes p's inputs (p is re-evaluated after v) | OPEN, 7512 nodes, 7 open goals, 50.953 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `B3-N1-contract-broken` (DIFFERENT): i = s.lastIndexOf(':'); if (i >= 0) ...  ->  if (s.contains("::")) ...   (s = "a:b") / before: returns a / after : returns none
- `B3-N2-f-throws-on-else-path` (DIFFERENT): i = Integer.parseInt(s); if (i >= 0) A else B  ->  if (s.matches("[0-9]+")) { i = parseInt(s); A } else B   (s = "x") / before: throws NumberFormatException / after : returns B
- `B3-N3-f-effects-observable` (DIFFERENT): f records each call; on the else path f is no longer evaluated / before: returns B1 / after : returns B0
- `B3-N4-Q-effect-observable` (DIFFERENT): new guard Q records each call / before: returns A0 / after : returns A1
- `B3-N5-Q-changes-f-inputs` (DIFFERENT): i = list.lastIndexOf(":"); if (i >= 0) use(i)  ->  if (list.remove(":")) { i = list.lastIndexOf(":"); use(i) } / before: returns A1 / after : returns A-1
- `B3-N6-i-used-on-else-path` (DIFFERENT): i is a variable declared earlier and read after the if / before: returns -1 / after : returns -7
- `B3-case1-N1-p-effect-observable` (DIFFERENT): isEmpty(pattern) records each call (now evaluated twice) / before: returns true/1 / after : returns false/2
- `B3-case1-N2-v-changes-p-inputs` (DIFFERENT): p = (sbP.length() == 0); evaluating v appends to sbP (p is re-evaluated after v) / before: returns false / after : returns true

## Coverage of document examples

For Case 1 the machine-checked theorem is **B3-case1-S-side-effect-free**, because B3-case1-main is not proved.
It applies because `StringUtils.isEmpty` has no side effects (see B2).

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 B3 example (`lastIndexOf` / `contains`) | B3-main with f = `s.lastIndexOf(':')`, P = `i >= 0`, Q = `s.contains(":")` | the String contract above; `s != null`. If `s` is null, both versions throw an NPE (from `lastIndexOf` resp. `contains`) before any other effect, so that case is equivalent too, but it is outside the model, which requires Q not to throw. |
| Case 8 (`filterLocalHost`) | B3-main inside the `else` branch of the `contains("://")` test. An if-statement with equal guards and equivalent branches is equivalent, so the proved theorem applies inside that branch. | as above; `host` is non-null there (checked at the method start) |
| Case 1 (`isMatchGlobPattern`) | B3-case1-main (with B2 for `isEmpty`, see B2) | `StringUtils.isEmpty` = `s == null \|\| s.isEmpty()`: no side effects, never throws |

---

# C1: Independent counter introduction

**Document (Section 3).** Before (verifiable): `for (int i = 0; i < a.length; i++) b[i] = convert(a[i]);`.
After: `int i = 0; for (T e : a) b[i++] = convert(e);`. Case 10 is the Phase 1 instance.

## General formalization

Both loops are modelled in full, with loop invariants. No loop is unrolled and no bound on the array length is assumed.
The loop body is reduced to what matters: the iteration's inputs (the destination index and the element), and one
abstract statement `Body` that stands for the "relevant operation" (`b[i] = convert(a[i])`, or anything else).

```
before:                                          after:
for (i = 0; i < a.length; i++) {                 i = 0;
    x = a[i];                                    for (Object e : a) {
    j = i;                                           x = e;
    GhostSetter;   // oldB := \value(frameB)         j = i++;
    Body;          // reads j, x                     GhostSetter;
}                                                    Body;
                                                 }
```

| Element | Stands for | Specification (how it is attached) |
|---|---|---|
| `a` (`Object[]` program variable) | the source array | precondition `a != null` (see below) |
| `x`, `j` | the element and the destination index passed to the operation | locals; `Body` reads them |
| `Body` (abstract statement) | the relevant operation, e.g. `b[j] = convert(x)` | JML block directly before the statement: `assignable frameB; accessible j, x, oldB, frameB, footprintB;` **ensures** `\value(frameB) == stepF(oldB, j, x)`; `exceptional_behavior requires throwsB(oldB, j, x)`; `return/break/continue_behavior requires false` |
| `frameB` (location set, **observed**) | everything the operation writes (`b[*]`, fields changed by `convert`, ...) | marked as the relevant location set: its final value is compared |
| `footprintB` | additional state the operation reads | |
| `stepF` (uninterpreted function) | the operation's effect as a function of its state and inputs | none. **Any** deterministic operation is an instance |
| `throwsB` (uninterpreted predicate) | when the operation throws | none. The operation may throw in any iteration |
| `oldB` (ghost `\seq`), `GhostSetter` (abstract statement, `\hasTo(oldB)`, ensures `oldB == \value(frameB)`) | a snapshot of `frameB` taken just before `Body`, so the body's contract can refer to the pre-state | [P] prover aid, the same pattern as the bundled StrongestLoopInv model; it has no runtime counterpart |
| `st(k)` (uninterpreted function) | the state of `frameB` after `k` iterations of the **original** loop | defined in the ae_constraint by primitive recursion: `st(0) == \value(frameB)` and `st(k+1) == stepF(st(k), k, a[k])` for `0 <= k < a.length`. This is a definition, not an assumption: it is satisfiable for every `stepF` |
| loop invariants | `0 <= i <= a.length && \value(frameB) == st(i)` (before); `i == \index && ... ` (after; `\index` is the for-each iteration count) | [P] needed by KeY to reason about unbounded loops |

| Constraint | Kind | Meaning |
|---|---|---|
| `\disjoint(frameB, i)`, `\disjoint(frameB, j)`, `\disjoint(frameB, x)`, `\disjoint(frameB, oldB)` | [J]/[S] | the operation does not assign the loop's own locals (it is code that uses them, not code that changes them) |
| `\disjoint(frameB, a)` | [A] | the operation does not reassign the array **variable**. The for-each loop iterates over the array it captured at the start, the indexed loop re-reads `a` (N2) |
| `\disjoint(frameB, a[*])` | [A] | the operation does not write the source array's **elements**. In `b[i] = convert(a[i])` this means `b` and `a` are not aliased (or `convert` does not modify `a`) |
| `\disjoint(footprintB, i/j/x/oldB)`, `\disjoint(frameB, footprintB)` | [P] | the operation reads its inputs only through the declared parameters; this keeps the body's specification functional |
| `a != null` | [J] | if `a` is null both versions throw a `NullPointerException` immediately (at `a.length` and at the start of the for-each); not modelled to avoid the `__NEW__` asymmetry noted in B1 |
| counter not observed after the loop | [S] | the counter `i` is dead after the loop (both document examples). If it is used afterwards, see the variant and N1 |

Not needed: anything about `convert` being pure, total or non-throwing. The operation may throw in any iteration,
have arbitrary effects on `frameB`, and read arbitrary state outside the loop's locals. Integer overflow cannot
occur because `i <= a.length <= Integer.MAX_VALUE`, and `i++` runs only when an element exists.

Exact source: [`models/C1/C1-main.aer`](models/C1/C1-main.aer) (the file KeY was run on).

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
  @   a != null &amp;&amp; st(0) == \value(frameB) &amp;&amp; (\forall int k; 0 &lt;= k &amp;&amp; k &lt; a.length ==&gt; st(k + 1) == stepF(st(k), k, a[k]));
  @*/

/*@ loop_invariant 0 &lt;= i &amp;&amp; i &lt;= a.length &amp;&amp; \value(frameB) == st(i);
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
  @   a != null &amp;&amp; st(0) == \value(frameB) &amp;&amp; (\forall int k; 0 &lt;= k &amp;&amp; k &lt; a.length ==&gt; st(k + 1) == stepF(st(k), k, a[k]));
  @*/

i = 0;
/*@ loop_invariant i == \index &amp;&amp; 0 &lt;= i &amp;&amp; i &lt;= a.length &amp;&amp; \value(frameB) == st(i);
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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


## C1 iteration-step lemma (loop-free)

The full-loop model needs KeY to find relational proofs through two loop invariants, and it is expensive. Its result
is in the table below. The step lemma checks the inductive step of the standard simulation argument instead, with
no loop invariant and no `stepF`/`st` encoding. The for-each loop is replaced by its JLS 14.14.2 expansion for
arrays, `T[] src = a; for (int q = 0; q < src.length; q++) { T e = src[q]; ... }`, and one iteration of each loop
is executed from a shared state in which the coupling holds and the guard is true:

```
coupling (ae_constraint):  a != null && src == a && q == i && 0 <= i && i < a.length

before (one iteration):          after (one iteration):
x = a[i];                        x = src[q];
j = i;                           j = i++;
Body;   // reads j, x            Body;   // reads j, x
i++;                             q++;
cnd = i < a.length;              cnd = q < src.length;
al = a;                          al = src;
```

`Body` is the same abstract statement in both: `assignable frameB; accessible j, x, footprintB`, may throw iff
`throwsB(j, x, \value(footprintB))`. Observed: the return value, the exception, `\value(relevant)` for an
**arbitrary** location set `relevant` (so the whole heap and every non-loop variable), and, **if no exception
occurred**, `i`, the next guard `cnd`, and `al` (the array the next iteration reads). After an exception the loop
is left and the counter is dead, which is exactly the counter condition of C1.

What KeY proves (C1-step-main): one iteration of each loop ends in the same way (normal or the same exception) with
equal heaps; after a normal iteration the counter, the next guard and the traversed array agree, and the coupling
(`src == a`, `q == i`) holds again. **Induction (pen and paper):** both loops start with `i = q = 0` and the
same heap; by the step lemma they evaluate the same guard after every iteration, so they run the same number of
iterations and end in equal states. This yields equivalence of the whole loops, including termination: both
terminate after `a.length` iterations or at the same exception.

Constraints of the step lemma:

| Constraint | Kind | Meaning |
|---|---|---|
| `\disjoint(frameB, i/q/j/x/cnd/al/src)` | [J]/[S] | the operation does not assign the loop's own variables |
| `\disjoint(frameB, a)` | [A] | the operation does not reassign the array variable (N2) |
| `\disjoint(footprintB, i/q/j/x/cnd/al/src)` | [S] | the operation reads the counter only through the index value `j` (in the after-version `i` is already incremented when the body runs) |
| locals disjoint from `relevant` | [J] | the loop variables are locals, compared separately |

**Weaker than the full-loop model:** the step lemma does *not* need `\disjoint(frameB, a[*])`. If the body writes
elements of the source array, both loops read the updated element in the next iteration: for-each over an array
does not copy the elements. The full-loop model needs that constraint only because its invariant describes the
state in terms of the initial elements. The step lemma is the stronger result.

Exact source: [`models/C1/C1-step-main.aer`](models/C1/C1-step-main.aer) (the file KeY was run on).

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, q) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, x) &amp;&amp;
  @   \disjoint(frameB, cnd) &amp;&amp;
  @   \disjoint(frameB, al) &amp;&amp;
  @   \disjoint(frameB, src) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, q) &amp;&amp;
  @   \disjoint(footprintB, cnd) &amp;&amp;
  @   \disjoint(footprintB, al) &amp;&amp;
  @   \disjoint(footprintB, src) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, x) &amp;&amp;
  @   \disjoint(i, relevant) &amp;&amp;
  @   \disjoint(q, relevant) &amp;&amp;
  @   \disjoint(j, relevant) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(cnd, relevant) &amp;&amp;
  @   \disjoint(al, relevant) &amp;&amp;
  @   \disjoint(src, relevant) &amp;&amp;
  @   \disjoint(frameB, a) &amp;&amp;
  @   a != null &amp;&amp; src == a &amp;&amp; q == i &amp;&amp; 0 &lt;= i &amp;&amp; i &lt; a.length;
  @*/

x = a[i];
j = i;
/*@ assignable frameB;
  @ accessible j, x, footprintB;
  @ exceptional_behavior requires throwsB(j, x, \value(footprintB));
  @ return_behavior requires false;
  @ break_behavior requires false;
  @ continue_behavior requires false;
  @*/
\abstract_statement Body;
i++;
cnd = i &lt; a.length;
al = a;</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, q) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, x) &amp;&amp;
  @   \disjoint(frameB, cnd) &amp;&amp;
  @   \disjoint(frameB, al) &amp;&amp;
  @   \disjoint(frameB, src) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, q) &amp;&amp;
  @   \disjoint(footprintB, cnd) &amp;&amp;
  @   \disjoint(footprintB, al) &amp;&amp;
  @   \disjoint(footprintB, src) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, x) &amp;&amp;
  @   \disjoint(i, relevant) &amp;&amp;
  @   \disjoint(q, relevant) &amp;&amp;
  @   \disjoint(j, relevant) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(cnd, relevant) &amp;&amp;
  @   \disjoint(al, relevant) &amp;&amp;
  @   \disjoint(src, relevant) &amp;&amp;
  @   \disjoint(frameB, a) &amp;&amp;
  @   a != null &amp;&amp; src == a &amp;&amp; q == i &amp;&amp; 0 &lt;= i &amp;&amp; i &lt; a.length;
  @*/

x = src[q];
j = i++;
/*@ assignable frameB;
  @ accessible j, x, footprintB;
  @ exceptional_behavior requires throwsB(j, x, \value(footprintB));
  @ return_behavior requires false;
  @ break_behavior requires false;
  @ continue_behavior requires false;
  @*/
\abstract_statement Body;
q++;
cnd = q &lt; src.length;
al = src;</pre></td></tr></table>

- Relational precondition: `(none)`
- Relational postcondition: `\result_1[0] == \result_2[0] && ((Object)\result_1[1]) == ((Object)\result_2[1]) && \result_1[2] == \result_2[2] && (((Object)\result_1[1]) == null ==> (\result_1[3] == \result_2[3] && \result_1[4] == \result_2[4] && \result_1[5] == \result_2[5]))`


## Results

- **Full-loop model C1-main: UNKNOWN (TIMEOUT)** after 3600 s with a 300,000-step limit. No result is claimed from it.
  The full-loop negatives were not run to completion. `C1-N1` timed out after 2400 s, and the rest were stopped in
  favour of the step lemma. Their verdicts rest on the Java counterexamples.
- **Step lemma C1-step-main: PROVED** under Java int semantics. With the pen-and-paper induction above, this is the
  C1 result. The step-lemma negatives stay open, and each has a Java counterexample.

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `C1-main` | main | C1: indexed loop vs. for-each loop with an independent counter (b[i] = f(a[i]) vs b[i++] = f(e)) | CRASH/TIMEOUT: (3600 s limit, MAXSTEPS 300000) | UNKNOWN (no completed run) |
| `C1-step-main` | main | C1 iteration-step lemma: one iteration of the indexed loop vs. one iteration of the for-each loop (JLS expansion) | CLOSED, 12062 nodes, 0 open goals, 64.987 s | **PROVED** |
| `C1-counter-observed-normal` | variant | C1 with the counter i observed after the loop, body never throws | not run | UNKNOWN (no completed run) |
| `C1-N1-counter-observed-body-throws` | neg | counter i is used after the loop although the body may throw (i++ runs before the body in the for-each version) | CRASH/TIMEOUT: (2400 s limit, MAXSTEPS 300000) | **DISPROVED** (Java counterexample; no completed KeY run) |
| `C1-N2-body-writes-array-variable` | neg | the body reassigns the array variable a (the for-each loop keeps traversing the old array) | not run | **DISPROVED** (Java counterexample; no completed KeY run) |
| `C1-N3-body-writes-counter` | neg | the body assigns the loop counter | not run | **DISPROVED** (Java counterexample; no completed KeY run) |
| `C1-step-N1-counter-observed-body-throws` | neg | step lemma with the counter compared also after an exception (i++ runs before the body in the for-each version) | OPEN, 2901 nodes, 2 open goals, 19.358 s | **DISPROVED** (KeY open; Java counterexample) |
| `C1-step-N2-body-writes-array-variable` | neg | step lemma where the body may reassign the array variable a | OPEN, 26155 nodes, 12 open goals, 142.451 s | **DISPROVED** (KeY open; Java counterexample) |
| `C1-step-N3-body-writes-counter` | neg | step lemma where the body may assign the counter i | OPEN, 17794 nodes, 8 open goals, 116.897 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `C1-N1-counter-observed-body-throws` (DIFFERENT): for (i...) b[i] = f(a[i]) vs for (e : a) b[i++] = f(e); f throws at "b"; i read in the handler / before: returns i=1 / after : returns i=2
- `C1-N2-body-writes-array-variable` (DIFFERENT): the body reassigns the traversed array variable / before: returns a / after : returns abc
- `C1-N3-body-writes-counter` (DIFFERENT): the body assigns the counter / before: returns ac / after : returns abc
- `C1-N1-counter-observed-body-throws` (DIFFERENT): for (i...) b[i] = f(a[i]) vs for (e : a) b[i++] = f(e); f throws at "b"; i read in the handler / before: returns i=1 / after : returns i=2
- `C1-N2-body-writes-array-variable` (DIFFERENT): the body reassigns the traversed array variable / before: returns a / after : returns abc
- `C1-N3-body-writes-counter` (DIFFERENT): the body assigns the counter / before: returns ac / after : returns abc


## Coverage of document examples (C1)

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 C1 example (`b[i] = convert(a[i])` vs `b[i++] = convert(e)`) | C1-step-main + induction | `convert`/the assignment do not reassign `a` or the counter (they cannot assign the loop variable in either version: both are locals not passed to `convert`) |
| Case 10 (`getArgTypes`: `methodArgTypes[i] = parameterTypes[i].getName()` vs. for-each with `index++`) | C1-step-main + induction, Body = `methodArgTypes[j] = x.getName()` | `methodArgTypes` is a fresh array distinct from `parameterTypes` (it is allocated just before). `index` is not used after the loop. `getName()` may throw (it does not for non-null elements), which is covered: the counter is then dead. |

---

# C2: Indirect index introduction

**Document (Section 3).** Before (verifiable): `for (int j = 0; j < b.length; j++) b[j] = decode(j << 1);`.
After: `for (int i = 0; i < length; i += 2) b[i >>> 1] = decode(i);`, with `length` non-negative and even and
`b.length == length / 2`. Cases 5 and 15 are the Phase 1 instances.

## General formalization

```
before:                                          after:
for (j = 0; j < b.length; j++) {                 for (i = 0; i < len; i += 2) {
    k = j;          // destination index             k = i >>> 1;
    m = j << 1;     // argument                      m = i;
    GhostSetter;                                     GhostSetter;
    Body;           // reads k, m                    Body;
}                                                }
```

`Body`, `frameB`, `footprintB`, `stepF`, `throwsB`, `oldB`, `GhostSetter` as in C1, with inputs `(k, m)`. The original
loop's state after `q` iterations is `st(q)`, defined by `st(0) == \value(frameB)` and
`st(q+1) == stepF(st(q), q, q*2)` for `0 <= q < b.length`.

| Constraint | Kind | Meaning |
|---|---|---|
| `b != null` | [J] | as in C1 |
| `\dl_inInt(len)` | [J] | `len` is a Java `int` |
| `len >= 0` | [A] | from the document; see the note on N3 below |
| `len % 2 == 0` | [A] | **necessary** (N1): with odd `len` the stride-2 loop runs one extra iteration |
| `b.length == len / 2` | [A] | **necessary** (N2): the loops must have the same number of iterations |
| `\disjoint(frameB, i/j/k/m/oldB/len/b)` | [J]/[A] | the operation does not assign the loop locals, the bound `len`, or the array variable `b` (N4) |
| `\disjoint(frameB, footprintB)`, `\disjoint(footprintB, i/j/k/m/oldB)` | [P] | as in C1 |

Proved under **Java int semantics**. `j << 1` is computed modulo 2^32; it equals `i` because `j < b.length = len/2`,
so `2j < len <= Integer.MAX_VALUE`. `i += 2` cannot overflow before the loop exits, because `i <= len` and `len` is
even (an odd `len == Integer.MAX_VALUE` would make `i += 2` wrap).

Exact source: [`models/C2/C2-main.aer`](models/C2/C2-main.aer) (the file KeY was run on).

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
  @   b != null &amp;&amp; \dl_inInt(len) &amp;&amp; len &gt;= 0 &amp;&amp; len % 2 == 0 &amp;&amp; b.length == len / 2 &amp;&amp; st(0) == \value(frameB) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; b.length ==&gt; st(q + 1) == stepF(st(q), q, q * 2));
  @*/

/*@ loop_invariant 0 &lt;= j &amp;&amp; j &lt;= b.length &amp;&amp; \value(frameB) == st(j);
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
  @   b != null &amp;&amp; \dl_inInt(len) &amp;&amp; len &gt;= 0 &amp;&amp; len % 2 == 0 &amp;&amp; b.length == len / 2 &amp;&amp; st(0) == \value(frameB) &amp;&amp; (\forall int q; 0 &lt;= q &amp;&amp; q &lt; b.length ==&gt; st(q + 1) == stepF(st(q), q, q * 2));
  @*/

/*@ loop_invariant 0 &lt;= i &amp;&amp; i &lt;= len + 1 &amp;&amp; i % 2 == 0 &amp;&amp; \value(frameB) == st(i / 2);
  @ assignable frameB, k, m, oldB;
  @ decreases len + 2 - i;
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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


## C2 iteration-step lemma (loop-free)

```
coupling (ae_constraint, mathematical integers):
    b != null && \dl_inInt(len) && (\bigint)i == 2*(\bigint)j && 0 <= j && j < b.length && (\bigint)len == 2*(\bigint)b.length

before (one iteration):          after (one iteration):
k = j;                           k = i >>> 1;
m = j << 1;                      m = i;
Body;   // reads k, m            Body;   // reads k, m
j++;                             i += 2;
cnd = j < b.length;              cnd = i < len;
idx = j << 1;                    idx = i;
```

Observed: return value, exception, `\value(relevant)` (arbitrary), the next guard `cnd` and `idx` (re-establishes
`i == 2j`). The same induction as for C1 lifts the step to the whole loops.

The coupling is written in `\bigint` arithmetic on purpose. In KeY's JML, `2 * b.length` is evaluated with Java
(overflowing) int arithmetic, and the first attempt did not finish within 900 s.

**Result in three parts.**
1. `C2-step-main` (the shifts exactly as in the document, Java int semantics): **NOT PROVED** (see table). All
   remaining goals are of one kind: KeY's automatic strategy does not reduce the Java wrap-around
   `-2^31 + (2^31 + x) % 2^32` to `x` for `x = j` or `x = 2j`, although the in-range facts are in the sequent.
   Switching to `arithmeticSemanticsCheckingOF`, the DefOps arithmetic strategy, or adding the definitional lemma
   `\dl_moduloInt(z) == z` for in-range `z` did not help. Under mathematical integers the shifts stay
   unsimplified too.
2. `C2-step-arith-main`: the same lemma with `j << 1` written as `j * 2` and `i >>> 1` as `i / 2`, proved by KeY
   with **mathematical integers** (`arithmeticSemanticsIgnoringOF`).
3. `cex/C2ArithLemma.java` checks **exhaustively**, in Java int arithmetic, for every `j` the coupling admits
   (`0 <= j <= 1073741822`, 1,073,741,823 values), that `(j << 1) == 2j`, `((2j) >>> 1) == j == (2j) / 2`, and
   that `j + 1` and `i + 2` do not overflow. Result: `C2ArithLemma: j in [0, 1073741822], checked 1073741823 values, violations 0`. So every operation of both
   iterations computes its mathematical value, and part 2 applies to the Java program.

Together, parts 2 and 3 establish the C2 step for Java; the whole-loop result follows by the induction. This is
a **decomposed** proof (KeY + exhaustive arithmetic check + pen-and-paper induction), not a single KeY proof, and
the summary reports it as such.

Exact source: [`models/C2/C2-step-main.aer`](models/C2/C2-step-main.aer) (the file KeY was run on).

<table><tr><th>Before (verifiable, programOne)</th><th>After (transformed, programTwo)</th></tr>
<tr><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, k) &amp;&amp;
  @   \disjoint(frameB, m) &amp;&amp;
  @   \disjoint(frameB, len) &amp;&amp;
  @   \disjoint(frameB, cnd) &amp;&amp;
  @   \disjoint(frameB, idx) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, cnd) &amp;&amp;
  @   \disjoint(footprintB, idx) &amp;&amp;
  @   \disjoint(footprintB, k) &amp;&amp;
  @   \disjoint(footprintB, m) &amp;&amp;
  @   \disjoint(i, relevant) &amp;&amp;
  @   \disjoint(j, relevant) &amp;&amp;
  @   \disjoint(k, relevant) &amp;&amp;
  @   \disjoint(m, relevant) &amp;&amp;
  @   \disjoint(cnd, relevant) &amp;&amp;
  @   \disjoint(idx, relevant) &amp;&amp;
  @   \disjoint(len, relevant) &amp;&amp;
  @   \disjoint(frameB, b) &amp;&amp;
  @   b != null &amp;&amp; \dl_inInt(len) &amp;&amp; (\bigint)i == 2 * (\bigint)j &amp;&amp; 0 &lt;= j &amp;&amp; j &lt; b.length &amp;&amp; (\bigint)len == 2 * (\bigint)b.length;
  @*/

k = j;
m = j &lt;&lt; 1;
/*@ assignable frameB;
  @ accessible k, m, footprintB;
  @ exceptional_behavior requires throwsB(k, m, \value(footprintB));
  @ return_behavior requires false;
  @ break_behavior requires false;
  @ continue_behavior requires false;
  @*/
\abstract_statement Body;
j++;
cnd = j &lt; b.length;
idx = j &lt;&lt; 1;</pre></td><td valign="top"><pre>/*@ ae_constraint
  @   \disjoint(frameB, i) &amp;&amp;
  @   \disjoint(frameB, j) &amp;&amp;
  @   \disjoint(frameB, k) &amp;&amp;
  @   \disjoint(frameB, m) &amp;&amp;
  @   \disjoint(frameB, len) &amp;&amp;
  @   \disjoint(frameB, cnd) &amp;&amp;
  @   \disjoint(frameB, idx) &amp;&amp;
  @   \disjoint(footprintB, i) &amp;&amp;
  @   \disjoint(footprintB, j) &amp;&amp;
  @   \disjoint(footprintB, cnd) &amp;&amp;
  @   \disjoint(footprintB, idx) &amp;&amp;
  @   \disjoint(footprintB, k) &amp;&amp;
  @   \disjoint(footprintB, m) &amp;&amp;
  @   \disjoint(i, relevant) &amp;&amp;
  @   \disjoint(j, relevant) &amp;&amp;
  @   \disjoint(k, relevant) &amp;&amp;
  @   \disjoint(m, relevant) &amp;&amp;
  @   \disjoint(cnd, relevant) &amp;&amp;
  @   \disjoint(idx, relevant) &amp;&amp;
  @   \disjoint(len, relevant) &amp;&amp;
  @   \disjoint(frameB, b) &amp;&amp;
  @   b != null &amp;&amp; \dl_inInt(len) &amp;&amp; (\bigint)i == 2 * (\bigint)j &amp;&amp; 0 &lt;= j &amp;&amp; j &lt; b.length &amp;&amp; (\bigint)len == 2 * (\bigint)b.length;
  @*/

k = i &gt;&gt;&gt; 1;
m = i;
/*@ assignable frameB;
  @ accessible k, m, footprintB;
  @ exceptional_behavior requires throwsB(k, m, \value(footprintB));
  @ return_behavior requires false;
  @ break_behavior requires false;
  @ continue_behavior requires false;
  @*/
\abstract_statement Body;
i += 2;
cnd = i &lt; len;
idx = i;</pre></td></tr></table>

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


## Results

- **Full-loop model C2-main: UNKNOWN (TIMEOUT)** after 3600 s with a 300,000-step limit. An earlier run with
  30,000 steps stopped at the step limit with 5 open goals. No result is claimed from either.
- **Step lemma, shifts as in the document (C2-step-main): NOT PROVED** under Java semantics. The 3 open goals are
  Java int wrap-around terms that KeY does not simplify (see above).
- **Step lemma, arithmetic form (C2-step-arith-main): PROVED** with mathematical integers. Together with the
  exhaustive Java check and the induction, this is the C2 result (a decomposed proof).

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `C2-main` | main | C2: direct index j over b (argument j << 1) vs stride-2 index i over length (index i >>> 1) | CRASH/TIMEOUT: (3600 s limit, MAXSTEPS 300000) | UNKNOWN (no completed run) |
| `C2-step-arith-main` | main | C2 step lemma, index arithmetic as j * 2 and i / 2, mathematical integers (with C2ArithLemma: the Java shifts compute the same values without overflow) | CLOSED, 2756 nodes, 0 open goals, 18.681 s | **PROVED** with mathematical integers; faithful to Java ints by the exhaustive check `cex/C2ArithLemma.java` |
| `C2-step-main` | main | C2 iteration-step lemma: one iteration with direct index j vs. one iteration with stride-2 index i | OPEN, 3857 nodes, 3 open goals, 21.949 s | UNKNOWN / NOT PROVED (KeY leaves open goals) |
| `C2-N1-length-odd` | neg | length may be odd | not run | **DISPROVED** (Java counterexample; no completed KeY run) |
| `C2-N2-size-mismatch` | neg | b.length is not length / 2 | not run | **DISPROVED** (Java counterexample; no completed KeY run) |
| `C2-N3-length-negative` | neg | length may be negative | not run | UNKNOWN (no completed run) |
| `C2-N4-body-reassigns-b` | neg | the body reassigns the array variable b (the direct loop's bound changes) | not run | **DISPROVED** (Java counterexample; no completed KeY run) |
| `C2-step-N1-length-odd` | neg | step lemma with odd length (len == 2 * b.length + 1) | OPEN, 4032 nodes, 3 open goals, 33.538 s | **DISPROVED** (KeY open; Java counterexample) |
| `C2-step-N2-size-mismatch` | neg | step lemma with b.length != length / 2 (len == 2 * b.length + 2) | OPEN, 3954 nodes, 3 open goals, 29.209 s | **DISPROVED** (KeY open; Java counterexample) |
| `C2-step-N4-body-reassigns-b` | neg | step lemma where the body may reassign the array variable b | OPEN, 4375 nodes, 7 open goals, 28.691 s | **DISPROVED** (KeY open; Java counterexample) |
| `C2-step-arith-N1-length-odd` | neg | arithmetic-form step lemma with odd length | OPEN, 3001 nodes, 1 open goals, 21.041 s | **DISPROVED** (KeY open; Java counterexample) |
| `C2-step-arith-N2-size-mismatch` | neg | arithmetic-form step lemma with b.length != length / 2 | OPEN, 2961 nodes, 1 open goals, 17.617 s | **DISPROVED** (KeY open; Java counterexample) |
| `C2-step-arith-N4-body-reassigns-b` | neg | arithmetic-form step lemma where the body may reassign b | OPEN, 3447 nodes, 4 open goals, 17.824 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `C2-N1-length-odd len=5` (DIFFERENT): for (j < b.length) b[j] = d(j << 1)  vs  for (i < len; i += 2) b[i >>> 1] = d(i), b = new byte[len >>> 1] / before: returns [0, 2] / after : throws ArrayIndexOutOfBoundsException
- `C2-N2-size-mismatch` (DIFFERENT): b allocated with length / 2 + 1 elements (len = 4) / before: returns [1, 3, 5] / after : returns [1, 3, 0]
- `C2-N4-body-reassigns-b` (DIFFERENT): the body reassigns b (the direct loop's bound changes) / before: returns [1, 0] / after : throws ArrayIndexOutOfBoundsException
- `C2-N1-length-odd len=5` (DIFFERENT): for (j < b.length) b[j] = d(j << 1)  vs  for (i < len; i += 2) b[i >>> 1] = d(i), b = new byte[len >>> 1] / before: returns [0, 2] / after : throws ArrayIndexOutOfBoundsException
- `C2-N2-size-mismatch` (DIFFERENT): b allocated with length / 2 + 1 elements (len = 4) / before: returns [1, 3, 5] / after : returns [1, 3, 0]
- `C2-N4-body-reassigns-b` (DIFFERENT): the body reassigns b (the direct loop's bound changes) / before: returns [1, 0] / after : throws ArrayIndexOutOfBoundsException
- `C2-N1-length-odd len=5` (DIFFERENT): for (j < b.length) b[j] = d(j << 1)  vs  for (i < len; i += 2) b[i >>> 1] = d(i), b = new byte[len >>> 1] / before: returns [0, 2] / after : throws ArrayIndexOutOfBoundsException
- `C2-N2-size-mismatch` (DIFFERENT): b allocated with length / 2 + 1 elements (len = 4) / before: returns [1, 3, 5] / after : returns [1, 3, 0]
- `C2-N4-body-reassigns-b` (DIFFERENT): the body reassigns b (the direct loop's bound changes) / before: returns [1, 0] / after : throws ArrayIndexOutOfBoundsException


**Length condition.** `length >= 0` (model C2-N3) is implied by the other two conditions: `b.length == length / 2`
with `b.length >= 0` and `length` even forces `length >= 0`. The step lemma's coupling `len == 2 * b.length` states
both at once.

## Coverage of document examples (C2)

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 C2 example / Case 15 (`decodeHexDump`: `bytes[j] = decodeHexByte(hexDump, fromIndex + (j << 1))` vs. `bytes[i >>> 1] = decodeHexByte(hexDump, fromIndex + i)`) | C2-step-arith-main + `C2ArithLemma` + induction (decomposed); C2-step-main itself NOT PROVED | The method checks `length >= 0` and even and allocates `bytes = new byte[length >>> 1]` before the loop, so the coupling holds initially. Body = `b[k] = decodeHexByte(hexDump, fromIndex + m)`: `fromIndex + m` is computed from the same `m` in both versions, so even its overflow is identical. |
| Case 5 (`collectBounds`: iterator loop `for (j = 0; j + 1 < result.length; j += 2) { d = it.next(); ... }` vs. `for (i < dims.size()) { d = dims.get(i); result[i*2] ...}`) | **Only the index part.** The stride-2 vs. direct index mapping is the C2 pattern, with guard `j + 1 < result.length` instead of `i < len`. The switch from `it.next()` to `dims.get(i)` is an API substitution that is **not formalized**. | Needs the `List` contract (the iterator visits elements in index order) and no structural modification of `dims` during the loop (the loop body calls `lower`/`upper` on the elements). Not proved; UNKNOWN for Case 5 as a whole. |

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

Exact source: [`models/D1/D1-case3-main.aer`](models/D1/D1-case3-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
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

Exact source: [`models/D1/D1-order-main.aer`](models/D1/D1-order-main.aer) (the file KeY was run on).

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

- Relational precondition: `(none)`
- Relational postcondition: `\result_1==\result_2`


## Results

| Model | Kind | What it states / removes | KeY result | Verdict |
|---|---|---|---|---|
| `D1-case3-main` | main | toArray(new T[size()]) result vs. the pre-allocated array (Case 3) | CLOSED, 5747 nodes, 0 open goals, 99.178 s | **PROVED** |
| `D1-order-main` | main | Array argument created inline vs. in a separate statement before the call (Case 13), receiver given by an expression R | CLOSED, 5646 nodes, 0 open goals, 48.265 s | **PROVED** |
| `D1-case3-W-may-shrink` | variant | Weaker: the collection may change in between, as long as it does not grow beyond the allocated length | CLOSED, 5739 nodes, 0 open goals, 117.12 s | **PROVED** |
| `D1-case3-N1-no-toArray-contract` | neg | a collection whose toArray(a) does not return a although it fits (contract violated) | OPEN, 5485 nodes, 1 open goals, 96.391 s | **DISPROVED** (KeY open; Java counterexample) |
| `D1-case3-N2-collection-grows` | neg | the collection grows between size() and toArray (another thread, or code in between) | OPEN, 5696 nodes, 1 open goals, 116.41 s | **DISPROVED** (KeY open; Java counterexample) |
| `D1-case3-N3-size-changes-collection` | neg | size() does not report the size the collection has afterwards (e.g. size() itself adds elements) | OPEN, 5676 nodes, 1 open goals, 126.5 s | **DISPROVED** (KeY open; Java counterexample) |
| `D1-order-N1-R-changes-size-inputs` | neg | evaluating the receiver expression changes what size() reads (e.g. getSet() refills the set) | OPEN, 5149 nodes, 4 open goals, 28.261 s | **DISPROVED** (KeY open; Java counterexample) |
| `D1-order-N2-both-may-throw` | neg | receiver expression and size() may both throw (different exception first) | OPEN, 6618 nodes, 2 open goals, 31.362 s | **DISPROVED** (KeY open; Java counterexample) |
| `D1-order-N3-size-throws-after-R-effect` | neg | size() may throw (e.g. NullPointerException on a null collection) and R has an observable side effect | OPEN, 6429 nodes, 1 open goals, 42.202 s | **DISPROVED** (KeY open; Java counterexample) |
| `D1-order-N4-size-effect-R-throws` | neg | size() has an observable side effect and R may throw | OPEN, 6258 nodes, 1 open goals, 50.721 s | **DISPROVED** (KeY open; Java counterexample) |


## Counterexamples

- `D1-case3-N1-no-toArray-contract` (DIFFERENT): list = set.toArray(new String[n]); list[0] = "Z" observable via the returned array vs the allocated one / before: returns [a] / after : returns [null]
- `D1-case3-N2-collection-grows` (DIFFERENT): the collection grows between size() and toArray / before: returns [a, late] / after : returns [null]
- `D1-case3-N3-size-changes-collection` (DIFFERENT): size() adds an element / before: returns [a, s1] / after : returns [null]
- `D1-order-N1-R-changes-size-inputs` (DIFFERENT): getSet().toArray(new String[set.size()]) where getSet() removes an element / before: returns [] / after : returns [null]
- `D1-order-N2-both-may-throw` (DIFFERENT): receiver expression throws IllegalStateException, size() throws UnsupportedOperationException / before: throws IllegalStateException / after : throws UnsupportedOperationException
- `D1-order-N3-size-throws-after-R-effect` (DIFFERENT): receiver expression logs, then size() throws NullPointerException (collection null) / before: returns NullPointerException log=[R] / after : returns NullPointerException log=[]
- `D1-order-N4-size-effect-R-throws` (DIFFERENT): size() counts its calls, receiver expression throws / before: returns IllegalStateException calls=0 / after : returns IllegalStateException calls=1

## Coverage of document examples

| Example | Covered by | Additional assumptions |
|---|---|---|
| Section 3 D1 example / Case 13 (`return emptyNames.toArray(new String[emptyNames.size()])` vs. separate allocation) | D1-order-main with `R` = local variable | none beyond `size() >= 0` |
| Case 3 (`set.toArray(list)` then `Arrays.sort(list); return list`) | D1-case3-main (or the weaker D1-case3-W-may-shrink) | `HashSet` satisfies the `toArray(T[])` contract; the set is local and not shared, so no other thread changes it |

---

# Summary

## Per transformation

Legend: **PROVED** = KeY closed the relational obligation (Java int semantics unless noted). NOT PROVED = KeY left
open goals or timed out, no counterexample. DISPROVED = open goals and a concrete Java counterexample.
[A] semantic assumption, [S] syntactic side condition, [J] Java guarantee, [P] prover aid (see the introduction).

| Transformation | General proof | Required assumptions | Negative controls | Limitations |
|---|---|---|---|---|
| **A1** Local variable elimination (`v = e; ... v ...` → `... e ...`) | **PROVED** for side-effect-free `e` (A1-S). **NOT PROVED** when `e` has side effects that are unobservable (A1-main), or observable but idempotent (A1-W): KeY-AE cannot drop the extra abstract update. | [A] `e` side-effect free (reads the heap, may throw); [A] nothing between the definition and each former use changes `e`'s inputs (code or other threads); [S] every occurrence of `v` replaced and `v` not reassigned; [J] locals not touched by callees | N1 `e` changes its own inputs (`it.next()`), N2 inputs changed in between, N3 observable effects: DISPROVED. N4 leftover `v`: KeY crash, Java counterexample (field shadowing) | Fresh-object results (`getParameterTypes()`, Case 7) violate the stability condition. Correctness there needs a content-only argument, which is not formalized (a Java test agrees). The induction over several occurrences (Case 6) is pen-and-paper. |
| **A2** Repeated evaluation introduction (`v = e; if (C[v]) use(v)` → `use(e)` under the check) | **PROVED** for side-effect-free `e` (A2-S). **NOT PROVED** for unobservable effects (A2-main) or idempotent effects (A2-W). | as A1, plus [S] `v` not reassigned between check and use; `e` may throw; no purity assumed for the guard or the code between | N1 to N5 (own inputs, intermediate writes, guard writes, observable effects, reassigned `v`): DISPROVED | `LinkedHashMap` in access order: `get` has a side effect, so only the unproved A2-main condition covers it. Concurrent map updates are excluded by assumption, not handled. |
| **A3** Expression-to-variable substitution (`x = e; ...; g = e` → `g = x`) | **PROVED** for side-effect-free `e` (A3-S). **PROVED with no assumptions** when the local is introduced at the use (`A3-fresh-local-at-use`). **NOT PROVED** for unobservable or idempotent effects (A3-main, A3-W). | [S] `x` not reassigned in between; [A] code in between does not change `e`'s inputs; [A] `e` side-effect free | N1 to N4: DISPROVED | as A1 |
| **B1** Indirect predicate substitution (`x OP y` → `d OP 0` with `d = x - y`) | `==`, `!=`: **PROVED for all ints**. `<`, `<=`, `>`, `>=`: **DISPROVED** for all ints, **PROVED** iff `x - y` does not overflow (`\dl_inInt((\bigint)x - (\bigint)y)`, the weakest condition), and PROVED for `x, y >= 0`. Array form (Case 9) PROVED. | Java int semantics; for ordering operators [A] no overflow of the difference; operands are values (if they are re-evaluated calls, the A3 conditions apply) | `<`, `<=`, `>`, `>=` without the overflow condition: DISPROVED (`MIN_VALUE`, `1` and `MAX_VALUE`, `-1`) | Null arrays are argued, not modelled (both versions throw the same `NullPointerException` at the unchanged first statement). |
| **B2** Method semantics encapsulation (inline condition → `helper(s)`) | **PROVED** (B2-main) | [S] helper `private`/`static`/`final` (no dynamic dispatch); [S] argument a local or side-effect-free stable expression; [A] helper body = inline computation, **including** null handling, exceptions and side effects; [J] caller and callee locals separate | N1 different body (e.g. `isNotBlank` vs `isNotEmpty`), N2 extra side effect, N3 swallowed exception: DISPROVED; dynamic dispatch and an argument evaluated twice: Java counterexamples only | The concrete Dubbo instance is UNKNOWN in KeY (no contract for `String.isEmpty`); its match with B2-main is argued (De Morgan). Stack depth and stack traces are not modelled. |
| **B3** Conditional control-flow restructuring (`i = f; if (p(i)) A else B` → `if (q) { i = f; A } else B`) | **PROVED** (B3-main) with `q` side-effect free; Case 1 shape **PROVED** for side-effect-free conditions (B3-case1-S). **NOT PROVED**: `q` with unobservable effects (B3-W), Case 1 shape with unobservable effects (B3-case1-main). | [A] API contract `q ⇔ p(f)` on the same inputs; [A] if `f` throws, then `p(f)` holds (`f` may only throw where the original branch is taken); [A] `f` stable and its effects unobservable on the else path; [S] `i` dead on the else path; [P] `q` side-effect free (the weaker unobservable-effects condition is not proved) | B3: N1 to N6; Case 1: N1, N2: DISPROVED | The contract (e.g. `lastIndexOf(c) >= 0 ⇔ contains(c)`) is assumed, not derived from the JDK. |
| **C1** Independent counter introduction (indexed loop → for-each + counter) | Full-loop model: **UNKNOWN** (timeout). Iteration-step lemma: **PROVED** (C1-step-main), lifted to the whole loops by a pen-and-paper induction. | [S] the body does not assign the loop variables; [A] it does not reassign the array variable; [S] the counter is used only as the index value and is dead after an exceptional exit. **Not needed:** a pure/total body, or a body that leaves the source elements alone (the step lemma is weaker than the full-loop model there). | step N1 (counter observed after an exception), N2 (array variable reassigned), N3 (counter assigned): DISPROVED | The induction step is not machine-checked. The full-loop proof did not finish. |
| **C2** Indirect index introduction (`j < b.length; ... j << 1` ↔ `i < len; i += 2; ... i >>> 1`) | Full-loop: **UNKNOWN** (timeout). Step lemma with the shifts under Java semantics: **NOT PROVED** (3 goals, wrap-around terms). Step lemma with `* 2` and `/ 2` under mathematical integers: **PROVED**, plus an **exhaustive** Java check that the shifts compute these values without overflow for all 1,073,741,823 admissible `j`. **Decomposed proof** (KeY + exhaustive check + induction). | [A] `length` even and `b.length == length / 2` (both necessary; `length >= 0` follows); [S] the body does not assign `i`, `j`, `length` or `b`; Java int semantics via the exhaustive check | N1 odd length, N2 size mismatch, N4 `b` reassigned: DISPROVED (step and arithmetic-form step) | No single KeY proof under Java semantics; the induction and the arithmetic lemma are separate. Case 5 (iterator ↔ `get(i)`) is not covered. |
| **D1** Alternative API invocation (`toArray(new T[size()])` variants) | Case 3 shape (`toArray`'s result ↔ the pre-allocated array): **PROVED** (D1-case3-main), and **PROVED** under the weaker "collection may shrink" condition (W). Moving the allocation out of the call (Case 13 shape): **PROVED** (D1-order-main). | [A] `Collection` contract: `size() >= 0`, and `toArray(a)` returns `a` when the collection fits; [A] the collection does not grow between `size()` and `toArray` (code or other threads); [A] for D1-order: `size()` side-effect free and non-throwing, and the receiver expression does not change what `size()` reads; [P] allocation modelled as a deterministic abstract statement (Java cannot observe which fresh object it gets); [P] collection size as a model-field local | Case 3: N1 contract violated, N2 collection grows, N3 `size()` wrong: DISPROVED. Order: N1 receiver changes `size()` inputs, N2 both may throw, N3 `size()` throws after receiver effects, N4 `size()` effect with throwing receiver: DISPROVED | `OutOfMemoryError` is not modelled. Element contents are compared only through the abstract `relevant` set. |

## Proof status by Phase 1 case

| Case | Category | Status | Conditions to check on the snippet |
|---|---|---|---|
| 1 | B3 (+B2) | PROVED (B3-case1-S, B2-main) | `StringUtils.isEmpty` side-effect free; helper static |
| 2 | A1 | PROVED (A1-S) | `field.getName()` side-effect free; `field` not reassigned |
| 3 | D1 | PROVED (D1-case3-main) | `HashSet` meets the `toArray(T[])` contract; set local and not shared |
| 4 | A2 | PROVED (A2-S) | no concurrent modification of the map between the lookups; `HashMap.get` side-effect free |
| 5 | C2 (+ iterator↔`get`) | UNKNOWN | index part only by analogy; iterator substitution not formalized |
| 6 | A1 (several occurrences) | PROVED per occurrence (A1-S); combination by induction | as Case 2 |
| 7 | A1 | not covered by the proved theorem (fresh copy); Java test agrees | uses only read `.length` / `[0]` |
| 8 | B3 | PROVED (B3-main) | `lastIndexOf` / `contains` contract; `host` non-null |
| 9 | B1 | PROVED (B1-arrays-eq) | arrays non-null (else the same NPE) |
| 10 | C1 | PROVED by step lemma + induction | `index` dead after the loop |
| 11 | B2 | PROVED (B2-main); concrete bodies UNKNOWN in KeY | helper static, De Morgan step argued |
| 12 | B2 (+B1-style) | PROVED (B2-main) for `length(s) == 0`; second check argued | null-safe `length(s)` |
| 13 | D1 | PROVED (D1-order-main) | receiver a local variable |
| 14 | A3 | PROVED (A3-S) | `host` not reassigned; `String.length()` side-effect free |
| 15 | C2 | PROVED by decomposition (step lemma, arithmetic form + exhaustive check + induction) | `length` checked non-negative and even before the loop |

## What could not be established, and why

- **Side effects that are present but unobservable** (A1, A2, A3, B3-W, B3-case1). Semantically these are
  equivalent, and the argument is in each section. KeY-AE cannot drop an abstract update whose frame is disjoint from
  everything read later when another abstract update sits in between, and it has no idempotence rule
  (`U || U = U`). The proved theorems therefore require side-effect-free expressions. All the concrete calls in
  the document cases are side-effect free.
- **Whole-loop proofs** (C1, C2) did not finish within 1 hour each. The loop results rest on loop-free step lemmas
  and a pen-and-paper induction.
- **Java shift arithmetic** in C2 is not simplified by KeY's automation. It is handled by an exhaustive check over
  every admissible value instead.
- **Library code without contracts** (`String.isEmpty` in the concrete B2 instance) stops the proof.
- **Encoding crashes.** In KeY-AE, abstract *expressions* of reference type, abstract expressions inside helper
  methods, and abstract expressions next to array allocation crash with "Type analysis for general expressions
  is currently not implemented". Those models were re-encoded with abstract *statements*. A1-N4 could not be
  re-encoded and is reported as a crash.
