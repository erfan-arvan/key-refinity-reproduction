
## Assumptions

`frameX` / `footprintX` = locations `X` may write / read. **Necessary** = removing it makes the proof fail and a concrete Java counterexample exists. **Unnecessary** = removing it still proves.

| Category | Assumption (constraint) | Status | Evidence |
| --- | --- | --- | --- |
| Variable scope | `x` is dead after `U`: `\disjoint(x, relevant)` | Necessary | N1; counterexample: `log = x` after `U` gives 7 before, 0 after |
| Single use | `Upost` does not read `x`: `\disjoint(x, footprintUpost)` | Necessary | N2; `U[.] = res = [.] + x` gives 14 before, 7 after |
| Single use | `S`/`Upre` do not write `x`: `\disjoint(x, frameMid)` | Necessary | N3; `x = 100;` before the hole gives 200 before, 14 after |
| Single use | `S`/`Upre` do not read `x`: `\disjoint(x, footprintMid)` | Necessary | N4; `log = x;` before the hole gives 7 before, 0 after |
| Single use | `Upost` does not write `x`: `\disjoint(x, frameUpost)` | **Unnecessary** | P1 proved (`x` is dead) |
| Variable scope | `e` does not write `x`: `\disjoint(x, frameE)` | **Unnecessary** | P2 proved |
| Variable scope | `e` does not read `x`: `\disjoint(x, footprintE)` | Kept; semantically unnecessary but not proved | P3 open; every open goal differs only by an identity update `heap:=heap`. In `int x = e` Java forbids `e` reading `x` anyway |
| Evaluation order | `S`/`Upre` do not write what `e` reads: `\disjoint(frameMid, footprintE)` | Necessary | N5; `a = 0;` before the hole gives 14 before, 8 after |
| Evaluation order / side effects | `e` does not write what `S`/`Upre` read: `\disjoint(frameE, footprintMid)` | Necessary | N6; `log = counter` before the hole sees `e`'s increment only before inlining |
| Side effects | `e` and `S`/`Upre` do not write the same location: `\disjoint(frameE, frameMid)` | Necessary | N7; final `counter` is 10 before, 11 after |
| Exceptions | `e` never throws (`exceptional_behavior requires false`) | Necessary unless the W2 case applies | N8; `S` has run before `e` throws only after inlining |
| Abrupt completion | `S`/`Upre` complete normally (no throw, no return) | Necessary unless the W1 case applies | N9; an early return skips `e`'s side effect only after inlining |
| Encoding | `h` fresh: `\disjoint(h, relevant)`, `\disjoint(h, frameE)`, `\disjoint(h, footprintE)`, `\disjoint(h, frameMid)`, `\disjoint(h, footprintMid)` | Part of the context encoding, not an assumption of the refactoring | |

`Upost` is otherwise unconstrained: it may read and write anything except `x` (and may write `x` per P1), throw, or return.

**Weaker exception and abrupt-completion conditions (proved by case split).** The two conditions "`e` never throws" and "`S`/`Upre` complete normally" can be replaced by: at least one of

1. `e` never throws and `S`/`Upre` complete normally (`M-main`);
2. `e` never throws and `e`'s side effects are not observable, `\disjoint(frameE, relevant)`; `S`/`Upre` may throw or return (`W1`);
3. `S`/`Upre` complete normally and their side effects are not observable, `\disjoint(frameMid, relevant)`; `e` may throw (`W2`).

All three models prove, so the disjunction holds. N11 (both `e` may throw and `S`/`Upre` may complete abruptly, with no unobservability) fails; counterexample: `e` throws before inlining, `S` returns after. The single model stating the disjunction directly (`3-mid/M-weak-abrupt`) does not close automatically (46 open goals); the three separate models are the same theorem split by cases.

**Not captured by the model: name capture.** Abstract Execution reasons about locations, not names. Inlining `e` at the hole is only correct if every variable name in `e` denotes the same location at the hole as at the definition: no local declared in `S` or `Upre` may shadow a name used in `e`, and every local `e` reads must still be in scope at the hole. This is a syntactic side condition that a Spoon implementation must check separately.

## What could not be proved

1. **Two separate abstract statements `S; Upre`** (`1-separate-S-and-Upre/U-main`, 9 open goals). In the open goals, `e`'s value is computed from the initial heap before inlining and from the heap after the combined update `{U_S || U_Upre}` after inlining. These are equal because both frames are disjoint from `footprintE`, but KeY does not simplify the combination of two abstract updates. With either statement removed (`2-diagnosis-one-statement-between/D1`, `D2`) the model proves; hence the `Mid` formulation. All round-1 negative controls fail with the same 9 goals and are therefore uninformative; they are kept only as a record.
2. **Hole evaluated at most once** (`5-conditional-hole`). Four encodings were tried, each with three negative controls:
   - a. guard computed by `Mid` into a fresh boolean `cv`: 36 open goals, in which the two programs take different branches; KeY cannot show the guard values are equal.
   - b. `cv` as a free input no code writes (sound: the guard reads nothing `e` writes, so it has the same value in both runs): 18 open goals, all in the guard-true branch, caused by an identity update `cv:=TRUE || heap:=heap`.
   - c. guard value as a rigid constant `guardVal` returned by an abstract expression that reads and writes nothing (same soundness argument): **3 open goals**, all in the guard-false branch. The only difference is that `e`'s writes remain in the final heap before inlining; the needed facts `frameE ∩ relevant = {}` and `footprintUpost ∩ frameE = {}` are in the antecedent, but KeY does not push `e`'s update through `Upost`'s frame update.
   - d. as c plus `\disjoint(frameE, frameUpost)`: same 3 goals.

   The conditional-hole claim is therefore **not established by KeY**. Its negative controls fail, but since the main conditional model also fails they show nothing by themselves; the Java counterexamples N10, N12, N13 show those conditions are needed.

## Negative controls: counterexamples

`counterexamples/Cex2.java` (N1 to N11) and `Cex3.java` (N12, N13) instantiate `e`, `Mid` and `U` with concrete code that violates exactly the dropped assumption. Comparisons exclude `x` (dead, not observable). They are hand-written instances, not extracted from KeY. `goal-analysis/neg-classification.tsv` records, for each round-1 `Mid` negative control, that its open goals differ by more than identity updates.
