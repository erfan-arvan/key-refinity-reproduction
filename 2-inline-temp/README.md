# Investigation 2: A general proof of Inline Temp

**Question.** Can Claude construct and prove a transformation rule that is not among the published examples? Inline Temp replaces a local variable `x` by its defining expression `e` at its single use. The goal was a rule for a class of methods, not the equivalence of two concrete methods.

All models use KeY 2.7-AE (REFINITY 0.9.7) with `intRules:arithmeticSemanticsIgnoringOF`: `int` values are mathematical integers, so overflow is not modeled.

## Results

**Generation 1, fixed use site** ([`inline-temp-v1-A-B-C/`](inline-temp-v1-A-B-C/README.md)). The use is `r = x * 2`.

| Model | Shape | Result |
|---|---|---|
| A | `x = e; r = x * 2;` → `r = (e) * 2;` | Proved |
| B | `x = e; S; r = x * 2;` → `S; r = (e) * 2;` | Proved |
| C | `x = e; if (c) { r = x * 2; }` → `if (c) { r = (e) * 2; }` | Proved |
| 6 negative controls (B: 4, C: 2) | one condition removed | Open; each has a Java counterexample |

**Generation 2, general use context** ([`inline-temp-v2-U-context/`](inline-temp-v2-U-context/README.md)). The use is an arbitrary context `U[x]` with one occurrence of `x`. REFINITY has no construct for a context with an expression hole, so `U[x]` is split at the evaluation of the hole: `Mid` is the code before it, `h` a fresh variable for its value, `Upost` the code after it.

| Claim | Model | Result |
|---|---|---|
| Main theorem | `3-mid/M-main` | Proved |
| Weaker abrupt-completion conditions, by case split | `M-main`, `4-case-split/W1-*`, `4-case-split/W2-*` | All three proved |
| The same disjunction as one model | `3-mid/M-weak-abrupt` | Open (46 goals) |
| `S` and `Upre` as two separate abstract statements | `1-separate-S-and-Upre/U-main` | Open (9 goals); each statement alone is proved (`2-diagnosis-*/D1`, `D2`) |
| Hole evaluated at most once (under a guard) | `5-conditional-hole/*`, 4 encodings | Open (3 goals in the best encoding) |
| Negative controls N1–N9, N11 | `3-mid/N*` | Open; each has a Java counterexample |
| Minimality probes | `3-mid/P1`, `P2`, `P3` | P1, P2 proved (condition unnecessary); P3 open |

Applicability conditions of `M-main`: `e` does not throw and `Mid` completes normally (`Upost` may throw or return); neither of `e` and `Mid` writes a location the other reads, and they write no common location; `x` is dead after `U` and is not read or written by `e`, `Mid` or `Upost`; `h` is fresh. `W1` lets `Mid` complete abruptly if `e` writes no observed location; `W2` lets `e` throw if `Mid` writes no observed location. The exact constraints, and which of them are necessary, are listed in the package README.

## What this establishes

- KeY proved the general rule `M-main` and its case-split weakening. The conditions are **sufficient**; necessity is shown only for the conditions whose removal produced a Java counterexample.
- The conditional-hole rule, the two-statement encoding and the single-disjunction model are **not proved**. Why the two-statement model stays open is not established; the package README describes its open goals.
- Name capture (shadowing of names used in `e`) and the restriction to one occurrence of `x` are side conditions outside the model.
- Overflow is not covered.

## Layout

Each package is self-contained, with its own README (models, constraints, verbatim results), `SHA256SUMS`, generators in `tools/`, obligations (`.zproof` bundles: obligations, not proof trees), result logs and hand-written counterexamples in `counterexamples/`. No proof trees were saved.

```
inline-temp-v1-A-B-C/       A/, B/, C/ (one folder per model), inline-results.tsv, counterexamples/Cex.java
inline-temp-v2-U-context/   1-separate-S-and-Upre/  2-diagnosis-one-statement-between/  3-mid/
                            4-case-split/  5-conditional-hole/  results/  goal-analysis/  counterexamples/
```

## Reproducing

Download `key-2.7-AE.jar` (see [`../1-published-proofs/README.md`](../1-published-proofs/README.md)), then, inside either package:

```bash
javac -cp key-2.7-AE.jar -d . tools/RunAER.java
```

```bash
java -Xmx6G -Djava.awt.headless=true -cp key-2.7-AE.jar:. RunAER 3-mid/M-main/M-main.aer out.zproof
```

`RunAER` prints `RESULT`, `NODES`, `OPEN GOALS` and `TIME`; the expected lines are in each model folder's `result.txt`. The models can be regenerated with `tools/gen_inline.py` (generation 1) and `tools/gen_inline2.py`, `tools/gen_inline2_mid.py` (generation 2). Check the files with `sha256sum -c SHA256SUMS`.
