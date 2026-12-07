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
