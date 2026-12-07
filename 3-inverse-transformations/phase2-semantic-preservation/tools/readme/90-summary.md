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
