# Inline Temp with an abstract use context `U[x]`: REFINITY / KeY experiment

Separate experiment, 2026-12-06. The earlier Inline Temp models (A, B, C) and their artifacts were not changed.

**Transformation.**

```
before:  x = e;  S;  U[x];        after:  S;  U[e];
```

where `U[.]` is an arbitrary statement context containing exactly one occurrence of `x`.

## Result

| Claim | Model(s) | KeY result |
| --- | --- | --- |
| Main theorem: inlining is behaviour-preserving under the conditions in "Assumptions" below | `3-mid/M-main` | **Proved** automatically |
| Weaker exception / abrupt-completion conditions (case split) | `3-mid/M-main` + `4-case-split/W1-...` + `4-case-split/W2-...` | **All three proved**, so the case-split theorem holds |
| Same theorem with S and Upre as two separate abstract statements | `1-separate-S-and-Upre/U-main` | Not proved (prover limitation, see "What could not be proved") |
| Hole evaluated at most once (under a guard inside `U`) | `5-conditional-hole/*` (4 encodings) | **Not proved**; 3 open goals remain in the best encoding |
| 9 negative controls for the main theorem + 1 for the case split | `3-mid/N1`...`N9`, `N11` | All fail; each has a concrete Java counterexample |
| Minimality probes | `3-mid/P1`, `P2`, `P3` | P1 and P2 **proved** (constraint unnecessary); P3 not proved (prover limitation) |

## How `U[x]` is represented

REFINITY cannot substitute an expression into an abstract statement, so `U[x]` is represented by splitting the context at its single hole:

```
U[.]  =  Upre;  h = [.];  Upost;
```

- `Upre` is everything in `U` evaluated before the hole (preceding statements, operands to the left of the hole, argument evaluation before it). `Upost` is everything evaluated after it, including the operation that consumes the hole's value.
- `h` is a fresh temporary that carries the hole's value from the hole to `Upost`. It is an encoding device: Java evaluates operands left to right and stores intermediate values, which is what `h` stands for.
- Any context in which the hole is evaluated **exactly once** is an instance of this shape, with `Upre` and `Upost` arbitrary abstract statements (they may throw, return, read and write anything their frames and footprints allow).

**Single use.** "Exactly one occurrence of `x` in `U`" is represented by frame/footprint disjointness: `x` is in neither the frame nor the footprint of `Upre` and `Upost`, so the only access to `x` in `U` is the read at the hole. The same constraints for `S` express that `S` contains no occurrence of `x` either.

**`S; Upre` as one abstract statement `Mid`.** Everything executed between the definition of `x` and the hole is one abstract statement `Mid`. For concrete `S` and `Upre`, `S; Upre` is a statement whose frame and footprint are contained in the unions of theirs, and which completes normally exactly when both do; `S` and `Upre` need identical conditions, so the constraints on `Mid` are equivalent to the constraints on `S` and `Upre` separately. A proof for every `Mid` therefore covers every pair `S, Upre`. The model with two separate statements (`1-separate-S-and-Upre`) is semantically the same claim but does not close automatically (see below).

## Proved main model `3-mid/M-main` (verbatim programs)

Result (`3-mid/M-main/result.txt`):

```
M-main	RESULT  CLOSED (proved) NODES   2612   OPEN GOALS 0   TIME 13.412s 
```

Constraints (`ae_constraint`, identical in both programs):

```java
/*@ ae_constraint
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(x, frameMid) &&
  @   \disjoint(x, footprintMid) &&
  @   \disjoint(x, frameUpost) &&
  @   \disjoint(x, footprintUpost) &&
  @   \disjoint(h, relevant) &&
  @   \disjoint(h, frameE) &&
  @   \disjoint(h, footprintE) &&
  @   \disjoint(h, frameMid) &&
  @   \disjoint(h, footprintMid) &&
  @   \disjoint(frameMid, footprintE) &&
  @   \disjoint(frameE, footprintMid) &&
  @   \disjoint(frameE, frameMid);
  @*/
```

Input program (after the constraint block):

```java
x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

/*@ assignable frameMid;
  @ accessible footprintMid;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Mid;

h = x;

/*@ assignable frameUpost;
  @ accessible footprintUpost;
  @ exceptional_behavior requires throwsExcUpost(\value(footprintUpost));
  @ return_behavior requires returnsUpost(\value(footprintUpost));
  @*/
\abstract_statement Upost;
```

Output program:

```java
/*@ assignable frameMid;
  @ accessible footprintMid;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement Mid;

h = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

/*@ assignable frameUpost;
  @ accessible footprintUpost;
  @ exceptional_behavior requires throwsExcUpost(\value(footprintUpost));
  @ return_behavior requires returnsUpost(\value(footprintUpost));
  @*/
\abstract_statement Upost;
```

Declarations: location sets `relevant` (observable state, the only relevant location set), `frameE`, `footprintE`, `frameMid`, `footprintMid`, `frameUpost`, `footprintUpost`; predicates `throwsExcUpost(any)`, `returnsUpost(any)`; program variables `x`, `h` (both `int`, not relevant); relational precondition empty; relational postcondition `\result_1==\result_2` (same returned value, same thrown exception, same final value of `relevant`). The complete file is `3-mid/M-main/M-main.aer`; the generated KeY proof obligation is in `3-mid/M-main/bundle-extracted/`.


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


## All proof results (verbatim `result.txt` lines)


### `1-separate-S-and-Upre`

```
1-separate-S-and-Upre/N1-x-live-after-U	RESULT  OPEN NODES   4049   OPEN GOALS 9   TIME 23.206s
1-separate-S-and-Upre/N10-cond-hole-observable-e	RESULT  OPEN NODES   14302   OPEN GOALS 49   TIME 190.338s
1-separate-S-and-Upre/N11-weak-without-case-split	RESULT  OPEN NODES   9136   OPEN GOALS 18   TIME 39.006s
1-separate-S-and-Upre/N2-Upost-reads-x	RESULT  OPEN NODES   4020   OPEN GOALS 9   TIME 25.516s
1-separate-S-and-Upre/N3-Upre-writes-x	RESULT  OPEN NODES   4073   OPEN GOALS 9   TIME 24.706s
1-separate-S-and-Upre/N4-S-writes-e-footprint	RESULT  OPEN NODES   4118   OPEN GOALS 9   TIME 25.786s
1-separate-S-and-Upre/N5-Upre-writes-e-footprint	RESULT  OPEN NODES   4103   OPEN GOALS 9   TIME 36.562s
1-separate-S-and-Upre/N6-e-writes-Upre-footprint	RESULT  OPEN NODES   4158   OPEN GOALS 9   TIME 24.862s
1-separate-S-and-Upre/N7-e-S-write-write	RESULT  OPEN NODES   4136   OPEN GOALS 9   TIME 29.099s
1-separate-S-and-Upre/N8-e-may-throw	RESULT  OPEN NODES   4984   OPEN GOALS 10   TIME 27.468s
1-separate-S-and-Upre/N9-Upre-may-complete-abruptly	RESULT  OPEN NODES   5529   OPEN GOALS 11   TIME 33.172s
1-separate-S-and-Upre/P1-no-x-frameUpost	RESULT  OPEN NODES   4071   OPEN GOALS 9   TIME 27.165s
1-separate-S-and-Upre/P2-no-x-frameE	RESULT  OPEN NODES   4059   OPEN GOALS 9   TIME 23.888s
1-separate-S-and-Upre/P3-no-x-footprintE	RESULT  OPEN NODES   4109   OPEN GOALS 9   TIME 28.103s
1-separate-S-and-Upre/U-main	RESULT  OPEN NODES   4157   OPEN GOALS 9   TIME 28.953s
1-separate-S-and-Upre/U-weak-abrupt	RESULT  OPEN NODES   26431   OPEN GOALS 421   TIME 176.135s
1-separate-S-and-Upre/Ucond-main	RESULT  OPEN NODES   14436   OPEN GOALS 49   TIME 216.27s
```


### `2-diagnosis-one-statement-between`

```
2-diagnosis-one-statement-between/D1-without-Upre	RESULT  CLOSED (proved) NODES   2762   OPEN GOALS 0   TIME 12.576s
2-diagnosis-one-statement-between/D2-without-S	RESULT  CLOSED (proved) NODES   2762   OPEN GOALS 0   TIME 11.861s
```


### `3-mid`

```
3-mid/M-cond	RESULT  OPEN NODES   11030   OPEN GOALS 37   TIME 70.88s
3-mid/M-main	RESULT  CLOSED (proved) NODES   2612   OPEN GOALS 0   TIME 13.412s
3-mid/M-weak-abrupt	RESULT  OPEN NODES   6144   OPEN GOALS 46   TIME 22.841s
3-mid/N1-x-live-after-U	RESULT  OPEN NODES   2592   OPEN GOALS 3   TIME 13.738s
3-mid/N10-cond-observable-e	RESULT  OPEN NODES   10874   OPEN GOALS 37   TIME 66.797s
3-mid/N11-weak-without-case-split	RESULT  OPEN NODES   4728   OPEN GOALS 5   TIME 17.413s
3-mid/N2-Upost-reads-x	RESULT  OPEN NODES   3238   OPEN GOALS 9   TIME 19.986s
3-mid/N3-Mid-writes-x	RESULT  OPEN NODES   3313   OPEN GOALS 9   TIME 16.015s
3-mid/N4-Mid-reads-x	RESULT  OPEN NODES   3405   OPEN GOALS 9   TIME 20.921s
3-mid/N5-Mid-writes-e-footprint	RESULT  OPEN NODES   3314   OPEN GOALS 9   TIME 21.819s
3-mid/N6-e-writes-Mid-footprint	RESULT  OPEN NODES   3289   OPEN GOALS 9   TIME 19.023s
3-mid/N7-e-Mid-write-write	RESULT  OPEN NODES   3325   OPEN GOALS 9   TIME 18.104s
3-mid/N8-e-may-throw	RESULT  OPEN NODES   3189   OPEN GOALS 1   TIME 16.141s
3-mid/N9-Mid-may-complete-abruptly	RESULT  OPEN NODES   4017   OPEN GOALS 2   TIME 18.35s
3-mid/P1-no-x-frameUpost	RESULT  CLOSED (proved) NODES   2580   OPEN GOALS 0   TIME 13.967s
3-mid/P2-no-x-frameE	RESULT  CLOSED (proved) NODES   2579   OPEN GOALS 0   TIME 15.194s
3-mid/P3-no-x-footprintE	RESULT  OPEN NODES   3367   OPEN GOALS 9   TIME 19.204s
```


### `4-case-split`

```
4-case-split/W1-e-never-throws-Mid-may-be-abrupt-e-unobservable	RESULT  CLOSED (proved) NODES   4062   OPEN GOALS 0   TIME 20.846s
4-case-split/W2-e-may-throw-Mid-normal-Mid-unobservable	RESULT  CLOSED (proved) NODES   3218   OPEN GOALS 0   TIME 17.307s
```


### `5-conditional-hole`

```
5-conditional-hole/a-guard-computed-by-Mid/Mcv-cond	RESULT  OPEN NODES   9564   OPEN GOALS 36   TIME 47.071s
5-conditional-hole/a-guard-computed-by-Mid/N10cv-cond-observable-e	RESULT  OPEN NODES   9538   OPEN GOALS 36   TIME 49.76s
5-conditional-hole/a-guard-computed-by-Mid/N12cv-cond-Upost-reads-e-effects	RESULT  OPEN NODES   9487   OPEN GOALS 36   TIME 51.16s
5-conditional-hole/a-guard-computed-by-Mid/N13cv-cond-e-may-throw	RESULT  OPEN NODES   10865   OPEN GOALS 40   TIME 55.911s
5-conditional-hole/b-guard-as-input/Mcvin-cond	RESULT  OPEN NODES   5776   OPEN GOALS 18   TIME 31.536s
5-conditional-hole/b-guard-as-input/N10cvin-cond-observable-e	RESULT  OPEN NODES   5753   OPEN GOALS 18   TIME 32.585s
5-conditional-hole/b-guard-as-input/N12cvin-cond-Upost-reads-e-effects	RESULT  OPEN NODES   5726   OPEN GOALS 18   TIME 30.053s
5-conditional-hole/b-guard-as-input/N13cvin-cond-e-may-throw	RESULT  OPEN NODES   8602   OPEN GOALS 28   TIME 44.804s
5-conditional-hole/c-guard-rigid-constant/Mgv-cond	RESULT  OPEN NODES   5444   OPEN GOALS 3   TIME 21.228s
5-conditional-hole/c-guard-rigid-constant/N10gv-cond-observable-e	RESULT  OPEN NODES   5449   OPEN GOALS 3   TIME 22.679s
5-conditional-hole/c-guard-rigid-constant/N12gv-cond-Upost-reads-e-effects	RESULT  OPEN NODES   5852   OPEN GOALS 9   TIME 22.671s
5-conditional-hole/c-guard-rigid-constant/N13gv-cond-e-may-throw	RESULT  OPEN NODES   6852   OPEN GOALS 7   TIME 25.255s
5-conditional-hole/d-rigid-plus-frameUpost/Mgv5-cond-strengthened	RESULT  OPEN NODES   5443   OPEN GOALS 3   TIME 22.053s
5-conditional-hole/d-rigid-plus-frameUpost/N10gv5-cond-observable-e	RESULT  OPEN NODES   5448   OPEN GOALS 3   TIME 20.298s
5-conditional-hole/d-rigid-plus-frameUpost/N12gv5-cond-Upost-reads-e-effects	RESULT  OPEN NODES   5795   OPEN GOALS 9   TIME 21.781s
5-conditional-hole/d-rigid-plus-frameUpost/N13gv5-cond-e-may-throw	RESULT  OPEN NODES   6859   OPEN GOALS 7   TIME 23.555s
```


## Counterexample output

`counterexamples/Cex2-output.txt`:

```
N1-x-live-after-U              DIFFERENT
                                 before: res=14 log=7 counter=0 a=3
                                 after:  res=14 log=0 counter=0 a=3
N2-Upost-reads-x               DIFFERENT
                                 before: res=14 log=0 counter=0 a=3
                                 after:  res=7 log=0 counter=0 a=3
N3-Mid-writes-x                DIFFERENT
                                 before: res=200 log=0 counter=0 a=3
                                 after:  res=14 log=0 counter=0 a=3
N4-Mid-reads-x                 DIFFERENT
                                 before: res=14 log=7 counter=0 a=3
                                 after:  res=14 log=0 counter=0 a=3
N5-Mid-writes-e-footprint      DIFFERENT
                                 before: res=14 log=0 counter=0 a=0
                                 after:  res=8 log=0 counter=0 a=0
N6-e-writes-Mid-footprint      DIFFERENT
                                 before: res=2 log=1 counter=1 a=3
                                 after:  res=2 log=0 counter=1 a=3
N7-e-Mid-write-write           DIFFERENT
                                 before: res=2 log=0 counter=10 a=3
                                 after:  res=22 log=0 counter=11 a=3
N8-e-may-throw                 DIFFERENT
                                 before: threw, res=0 log=0 counter=0 a=0
                                 after:  threw, res=0 log=1 counter=0 a=0
N9-Mid-may-complete-abruptly   DIFFERENT
                                 before: returned, res=0 log=0 counter=1 a=3
                                 after:  returned, res=0 log=0 counter=0 a=3
N10-cond-observable-e          DIFFERENT
                                 before: res=0 log=0 counter=1 a=3
                                 after:  res=0 log=0 counter=0 a=3
N11-weak-without-case-split    DIFFERENT
                                 before: threw, res=0 log=0 counter=0 a=0
                                 after:  returned, res=0 log=0 counter=0 a=0
```

`counterexamples/Cex3-output.txt`:

```
N12-cond-Upost-reads-e-effects DIFFERENT
                                 before: res=0 log=1
                                 after:  res=0 log=0
N13-cond-e-may-throw           DIFFERENT
                                 before: threw, res=0 log=0
                                 after:  res=0 log=0
```


## Goal classification of the negative controls

`goal-analysis/neg-classification.tsv` (open goals of each `3-mid` negative control whose before/after result sequences differ by more than identity updates; this is a syntactic check and only rules out the identity-update limitation):

```
N1-x-live-after-U	goals_with_real_difference=3 identity_update_only=0 other_shape=0
N10-cond-observable-e	goals_with_real_difference=37 identity_update_only=0 other_shape=0
N11-weak-without-case-split	goals_with_real_difference=5 identity_update_only=0 other_shape=0
N2-Upost-reads-x	goals_with_real_difference=9 identity_update_only=0 other_shape=0
N3-Mid-writes-x	goals_with_real_difference=9 identity_update_only=0 other_shape=0
N4-Mid-reads-x	goals_with_real_difference=9 identity_update_only=0 other_shape=0
N5-Mid-writes-e-footprint	goals_with_real_difference=9 identity_update_only=0 other_shape=0
N6-e-writes-Mid-footprint	goals_with_real_difference=9 identity_update_only=0 other_shape=0
N7-e-Mid-write-write	goals_with_real_difference=9 identity_update_only=0 other_shape=0
N8-e-may-throw	goals_with_real_difference=1 identity_update_only=0 other_shape=0
N9-Mid-may-complete-abruptly	goals_with_real_difference=2 identity_update_only=0 other_shape=0
```


## Folder layout

- `1-separate-S-and-Upre/`: round 1, `S` and `Upre` as two abstract statements (not proved; record only).
- `2-diagnosis-one-statement-between/`: `D1` (no `Upre`), `D2` (no `S`); both proved.
- `3-mid/`: main model `M-main`, `M-weak-abrupt`, negative controls `N1` to `N11`, probes `P1` to `P3`.
- `4-case-split/`: `W1`, `W2`.
- `5-conditional-hole/a` to `d`: the four conditional-hole encodings with their controls.
- Each model folder: the `.aer`, the proof bundle `RunAER` wrote and KeY loaded (`.zproof`), its extracted obligation (`bundle-extracted/`), and `result.txt`.
- `results/`: the result files of each run. `tools/`: generators (`gen_inline2.py` for stage 1; `gen_inline2_mid.py` for stages 3 to 5, extended in rounds; after each extension every earlier model regenerated byte-identical), the driver `RunAER.java` (unchanged from the earlier experiment), `summ.py`. `goal-analysis/`: `DebugAER.java` (dumps full open goals) and `classify_goals.py`.

## Reproducing a result

```
javac -cp key-2.7-AE.jar -d . tools/RunAER.java
java -Xmx6G -Djava.awt.headless=true -cp key-2.7-AE.jar:. RunAER 3-mid/M-main/M-main.aer /tmp/out.zproof
```

As in the earlier experiment, `RunAER` does not save closed proof trees; `result.txt` is its console output.
