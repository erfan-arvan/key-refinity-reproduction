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
