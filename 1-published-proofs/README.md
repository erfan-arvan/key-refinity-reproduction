# Investigation 1: Reproducing the published KeY/REFINITY transformation proofs

This folder goes with the catalogue document "Proved Program Transformations in KeY (Abstract Execution / REFINITY)" ([`catalogue.docx`](catalogue.docx), [`catalogue.pdf`](catalogue.pdf)). It holds everything needed to check and re-run the results in that document:

- the model files;
- the proof obligations we generated;
- the proof logs;
- the authors' saved proofs;
- our drivers.

Our own Inline Temp models, which the catalogue also describes, are in [`../2-inline-temp/`](../2-inline-temp/).

The runs were made on 2026-12-06 in a 4-core Linux container with OpenJDK 21.

No jar files are included. Download them from:

| What | URL |
|---|---|
| KeY 2.7-AE (KeY 2.7 + Abstract Execution + REFINITY v0.9.7) | https://www.key-project.org/material/AbstractExecution/key-2.7-AE.jar |
| FM 2019 archive (models, tests, the authors' KeY build in `lib/`) | https://www.key-project.org/material/AbstractExecution/AbstractExecution.zip |
| ISoLA 2020 restructuring models | https://www.key-project.org/material/SaferParallelization/REFINITY-RestructuringModels.zip |
| REFINITY documentation | https://www.key-project.org/material/REFINITYDoc/ |

## Semantics used by every proof

Every proof obligation and saved proof in this package uses the KeY option `intRules:arithmeticSemanticsIgnoringOF`. Integers are mathematical integers, so Java `int` overflow is **not** modeled. We checked this option in:

- all 35 generated obligations;
- all of the authors' saved proofs;
- the FM 2019 `.key` files;
- all Inline Temp obligations ([`../2-inline-temp/`](../2-inline-temp/)).

The equivalence claim is `\result_1==\result_2`. Here `\result[0]` is the returned value, `\result[1]` the thrown exception, and `\result[2..]` the declared relevant locations (APLAS 2020, Sect. 3).

## Result categories

| Category | Meaning |
|---|---|
| Proved automatically | KeY auto mode closed the proof (0 open goals) within 30,000 steps |
| Saved proof also replays | In addition, the authors' saved proof was replayed and closed |
| Proved by replaying authors' saved proof | Only the replay closed. The automatic run stayed open, which is expected because the authors proved these interactively |
| Open although marked correct | The model is meant to be correct, but auto mode left open goals (also at 500,000 steps) |
| Not proved, as intended | A deliberately incorrect model; auto mode left open goals |
| Could not load | KeY 2.7-AE rejected the file before proving |

An open goal only means that proof search stopped. **It is not a counterexample.** All counterexamples in this package are hand-written Java programs (`../2-inline-temp/*/counterexamples/`).

Totals for the 34 catalogue rows:

| Category | Rows |
|---|---|
| Proved automatically | 23 (3 of them with a saved proof that also replays) |
| Proved by replaying the authors' saved proof only | 2 |
| Open although marked correct | 1 |
| Not proved, as intended | 6 |
| Could not load | 2 |

## Layout

```
catalogue.docx, catalogue.pdf     the catalogue document (the PDF is a conversion of the .docx)
models/
  key-2.7-AE-bundled/            abstract_execution/ folder from examples.zip inside key-2.7-AE.jar
                                 (.aer, .key, .aei, Java sources, authors' saved .zproof proofs)
  isola2020-restructuring/       REFINITY-RestructuringModels.zip, without its key-2.7-exe.jar
  fm2019-original/               AbstractExecution.zip, without lib/ and META-INF
  aplas2020-fig3-transcription/  our transcription of APLAS 2020 Fig. 3 (REwT-paper.aer)
                                 plus two control models (REwT-noRollback, REwT-noDisjoint)
obligations/                     .zproof proof obligations generated from each .aer
  key-2.7-AE-bundled/  (29)      (RelationalProofBundleConverter, i.e. REFINITY's Play button).
  isola2020-restructuring/ (3)   These contain the obligation only, NOT proof steps.
  aplas2020-fig3-transcription/ (3)
logs/
  catalogue-auto-30000steps.tsv      automatic runs of all .aer models (bundled and ISoLA)
  catalogue-auto-500000steps.tsv     reruns at 500,000 steps of the models that stayed open
  saved-proof-replays.tsv            replays of the authors' saved proofs
  bundled-key-files-in-2.7-AE.tsv    the two bundled .key files: load failures in KeY 2.7-AE
  fm2019-original-test-suite.log     full console log of the authors' JUnit suite, own KeY build
  fm2019-original-test-suite.tsv     one line per test (24 run, 0 failed)
  fm2019-loopUnrolling.tsv           LoopUnrolling .key with its script, FM 2019 build
  aplas2020-fig3.tsv                 Fig. 3 transcription and controls
drivers/
  RunAER.java          .aer -> obligation -> KeY auto mode; prints RESULT/NODES/OPEN GOALS/TIME.
                       Optional 3rd argument: print the first two open goals. Env MAXSTEPS sets
                       the step limit (default 30000).
  Replay.java          loads a saved .zproof and replays it
  RunKey.java          loads a .key problem and runs its embedded proof script (or auto mode)
  FM2019PerTest.java   runs the FM 2019 JUnit suite and prints one line per test
  runall-original.sh   the batch script we used; set WORK to a working directory laid out as described in its header
  aer2md.py            renders an .aer as the side-by-side text used in Appendix A of the document
```

The new automatic runs keep proof obligations and logs, not proof trees. The only proof trees are the authors' saved proofs in `models/`.

`logs/fm2019-original-test-suite.log` is kept exactly as recorded. It mentions the container paths where the archive was unpacked.

## Reproducing

Set up the tool and compile the drivers:

```bash
unzip key-2.7-AE.jar examples.zip && unzip examples.zip 'abstract_execution/*'
javac -cp key-2.7-AE.jar drivers/RunAER.java drivers/Replay.java drivers/RunKey.java -d drivers
```

Run one model automatically. The exit code is 0 only if the model is proved.

```bash
java -Xmx6G -Djava.awt.headless=true -cp key-2.7-AE.jar:drivers RunAER abstract_execution/SlideStatements/Correct/slideStatements.aer /tmp/out.zproof
```

Rerun a model with a higher step limit:

```bash
MAXSTEPS=500000 java -Xmx6G -Djava.awt.headless=true -cp key-2.7-AE.jar:drivers RunAER model.aer /tmp/out.zproof
```

Replay one of the authors' saved proofs:

```bash
java -Xmx6G -Djava.awt.headless=true -cp key-2.7-AE.jar:drivers Replay models/isola2020-restructuring/LoopSplitting/LoopSplitting.aer.zproof
```

For the FM 2019 originals, unzip `AbstractExecution.zip` and run from its root directory, with the classpath set to its `lib/` jars plus JUnit 4. Run the authors' suite with `FM2019PerTest`. Run one `.key` problem with `RunKey` compiled against `lib/KeY/KeY.jar`, for example on `resources/LoopUnrolling/Correct/loopUnrolling.key`.

Expected results, from the logs:

- Automatic runs: 23 proved, the 6 incorrect models not proved, and `SplitLoop-Simple` open with 8 goals.
- Loop Splitting automatic run: open with 73 goals at 30,000 steps.
- Geometric Decomposition automatic run: open with 335 goals at 30,000 steps.
- Saved-proof replays:

  | Model | Nodes |
  |---|---|
  | CU Elimination | 994 |
  | Loop Splitting | 15,599 |
  | Geometric Decomposition | 84,209 |
  | CDCF ExtractPrefix | 7,501 |
  | Extract Method CorrectSpecified | 2,967 |

Node counts and times can differ slightly between machines and JDKs.

## Checksums

`SHA256SUMS` covers every file in this folder except itself. To check them:

```bash
sha256sum -c SHA256SUMS
```

## References

1. D. Steinhöfel, R. Hähnle. Abstract Execution. FM 2019, LNCS 11800, pp. 319–336. https://doi.org/10.1007/978-3-030-30942-8_20
2. D. Steinhöfel. REFINITY to Model and Prove Program Transformation Rules. APLAS 2020, LNCS 12470, pp. 311–319. https://doi.org/10.1007/978-3-030-64437-6_16
3. R. Hähnle, A. Heydari Tabar, A. Mazaheri, M. Norouzi, D. Steinhöfel, F. Wolf. Safer Parallelization. ISoLA 2020, LNCS 12477, pp. 117–137. https://doi.org/10.1007/978-3-030-61470-6_8
4. D. Steinhöfel. Abstract Execution: Automatically Proving Infinitely Many Programs. PhD thesis, TU Darmstadt, 2020. http://tuprints.ulb.tu-darmstadt.de/8540/
