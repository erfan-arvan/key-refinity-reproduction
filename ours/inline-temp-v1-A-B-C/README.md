# Inline Temp: REFINITY / KeY formalization artifacts

These are the exact files from the proof run reported on 2026-12-06 (model files written 16:01:55, proofs run 16:02:02 to 16:03:12 container time). Nothing below was rewritten or regenerated: every code block is read from the files in this folder by `tools/build_readme.py`, and `SHA256SUMS` lists every file.

**Transformation (Fowler's Inline Temp):** replace a local variable `x` by its defining expression `e` at its single use site.

| Model | Shape | Result |
| --- | --- | --- |
| A `A-exact` | `x = e; r = x * 2;`  becomes  `r = (e) * 2;` | Proved |
| B `B-general` | `x = e; S; r = x * 2;`  becomes  `S; r = (e) * 2;` | Proved |
| C `C-conditional-unobservable-e` | `x = e; if (c) { r = x * 2; }`  becomes  `if (c) { r = (e) * 2; }` | Proved |
| 4 negative controls for B, 2 for C | B or C with one condition removed | All fail to prove; each has a concrete Java counterexample |

**Tool:** `key-2.7-AE.jar` (KeY 2.7 with Abstract Execution, REFINITY v0.9.7) from key-project.org, OpenJDK 21, KeY automatic mode with the settings embedded in each generated `.proof` file.

## How a result was produced

1. `tools/gen_inline.py` wrote the nine `.aer` models.
2. `tools/RunAER.java` loaded each model (`AERelationalModel.fromPath`), wrote the proof bundle (`RelationalProofBundleConverter.save`, the step behind REFINITY's Play button) to `<model>.zproof`, loaded that bundle into KeY and ran automatic mode.
3. The driver printed `RESULT`, `NODES`, `OPEN GOALS` and `TIME`; those lines are `result.txt` in each model folder and `inline-results.tsv` at the top.

Checked when this folder was assembled: for all nine models, the `left` and `right` methods in the bundle's `Problem.java` equal the model's `programOne` and `programTwo` after normalising whitespace and the two rewrites REFINITY itself applies (a `\dl_` prefix on declared symbols, and an inserted `{ ; }` block after `ae_constraint`).

## Limits of these artifacts

- **No saved proof trees.** `RunAER` proves the obligation in memory and prints the outcome; it does not save the closed proof. The `.zproof` bundles contain the proof obligation, not the proof. The proofs can be reproduced with `java -Xmx4G -Djava.awt.headless=true -cp key-2.7-AE.jar:tools RunAER <model>.aer out.zproof` after compiling `tools/RunAER.java`; KeY's automatic mode is deterministic for a given obligation and settings, but the trees from the reported run were not kept.
- **`r` instead of `return`.** KeY 2.7-AE throws a `TermCreationException` on any `return <expr>;` inside a model fragment, so the use-site value is stored in the relevant program variable `r`. The constraints `\disjoint(r, ...)` state that no fragment code reads or writes `r`, as for a method's return slot. Without them, model B left one goal that differed only by an identity update `heap:=heap`, which KeY's strategy does not remove when it is not the first element of a parallel update.
- **`x` is a free program variable**, not a local declaration, with `\disjoint(x, relevant)` stating that `x` is dead after the use. A local declared inside a fragment is still counted as observable memory by the generated obligation.
- **Counterexamples are hand-written.** `counterexamples/Cex.java` gives one concrete Java instance per negative control; they were not extracted from KeY's open goals. In `b2i` (after-version of `B-neg-S-reads-x`), `int x = 0;` stands in for the value `x` holds when it is no longer assigned by `e`, because Java would not compile a read of an unassigned local. The `B-neg-S-returns-or-throws` instance shows only the early-return case.
- **Superseded attempts are excluded.** Earlier model versions (with `return`, with `assignable \nothing` for a pure `e`, and with only a `\mutex` condition in B) are not part of these results.


---

# Model A: `A-exact`

Folder: `A/A-exact/`

## A.1 Proof result

Console output of `RunAER` in the reported run (`A/A-exact/result.txt`, verbatim):

```
A-exact	RESULT  CLOSED (proved) NODES   859   OPEN GOALS 0   TIME 3.125s 
```

## A.2 Input and output abstract program schemas

The `<programOne>` (input) and `<programTwo>` (output) elements of the `.aer`, XML-unescaped, verbatim:

*Input program (`programOne`):*

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
r = x * 2;
```

*Output program (`programTwo`):*

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE);
  @*/

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e) * 2;
```

## A.3 Declarations, conditions and constraints

Extracted programmatically from the `.aer` by `tools/build_readme.py`.

**Relational precondition** (`preCondition` attribute): empty string (no precondition)

**Relational postcondition** (`postCondition` attribute): `\result_1==\result_2`

**Abstract location sets** (`<locationSets>`; relevantOne/Two = position in `\result_i` after index 1, -1 = not a relevant location):

| Name | Sort | relevantOne | relevantTwo |
| --- | --- | --- | --- |
| `relevant` | `LocSet` | 0 | 0 |
| `frameE` | `LocSet` | -1 | -1 |
| `footprintE` | `LocSet` | -1 | -1 |

**Abstract predicates** (`<predicates>`):

- `throwsExcE(any)`

**Abstract functions** (`<functions>`): none

**Free program variables** (`<programVariables>`):

| Name | Type | relevantOne | relevantTwo |
| --- | --- | --- | --- |
| `r` | `int` | 1 | 1 |
| `x` | `int` | -1 | -1 |

**Method-level context** (`<methodLevelContext>`): empty

**`ae_constraint` (transformation preconditions)**, identical in input and output program: True

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE);
  @*/
```

**Abstract placeholders with their specifications** (verbatim, in order of appearance):

*Input (programOne):*

```java
/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e
```

*Output (programTwo):*

```java
/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e
```


**Assumptions REFINITY adds to the proof obligation** (antecedent of `\problem` in the generated `.proof`, verbatim):

```
!_objUnderTest = null
     & Problem::exactInstance(_objUnderTest)=TRUE
     & wellFormed(heap)
     & measuredByEmpty
     & _objUnderTest.<created>=TRUE
     & disjoint(singletonPV(PV(result)),relevant)
     & disjoint(singletonPV(PV(exc)),relevant)
     & disjoint(singletonPV(PV(result)),frameE)
     & disjoint(singletonPV(PV(exc)),frameE)
     & disjoint(singletonPV(PV(result)),footprintE)
     & disjoint(singletonPV(PV(exc)),footprintE)
     & (true)
```

## A.4 Complete REFINITY model: `A/A-exact/A-exact.aer`

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);
r = x * 2;</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE);
  @*/

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e) * 2;</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>
        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```

## A.5 Generated KeY proof obligation

From the bundle `A/A-exact/A-exact.zproof` that `RunAER` wrote and KeY loaded in the reported run.

*`src/Problem.java` (abstract programs as methods `left` and `right`):*

```java
public class Problem {
    public Object left(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE);
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e);
        r = x * 2;
        return null;
    }

    public Object right(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE);
          @*/
        { ; }
        
        r = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e) * 2;
        return null;
    }
    
    
}
```

*`inline-A-exact.proof` (KeY problem file: settings, declarations, Java DL proof goal):*

```
\profile "Java Profile";

\settings {
"#Proof-Settings-Config-File
#Sun Jan 06 18:11:24 CET 2019
[StrategyProperty]QUERYAXIOM_OPTIONS_KEY=QUERYAXIOM_ON
[Strategy]ActiveStrategy=JavaCardDLStrategy
[StrategyProperty]USER_TACLETS_OPTIONS_KEY1=USER_TACLETS_OFF
[StrategyProperty]QUANTIFIERS_OPTIONS_KEY=QUANTIFIERS_NON_SPLITTING_WITH_PROGS
[StrategyProperty]USER_TACLETS_OPTIONS_KEY2=USER_TACLETS_OFF
[Choice]DefaultChoices=initialisation-initialisation\\:disableStaticInitialisation , wdChecks-wdChecks\\:off , reach-reach\\:on , moreSeqRules-moreSeqRules\\:off , sequences-sequences\\:on , Strings-Strings\\:on , mergeGenerateIsWeakeningGoal-mergeGenerateIsWeakeningGoal\\:off , runtimeExceptions-runtimeExceptions\\:allow , wdOperator-wdOperator\\:L , JavaCard-JavaCard\\:off , integerSimplificationRules-integerSimplificationRules\\:full , permissions-permissions\\:off , modelFields-modelFields\\:treatAsAxiom , assertions-assertions\\:on , intRules-intRules\\:arithmeticSemanticsIgnoringOF , bigint-bigint\\:on , programRules-programRules\\:Java
[StrategyProperty]LOOP_OPTIONS_KEY=LOOP_SCOPE_INV_TACLET
[StrategyProperty]INF_FLOW_CHECK_PROPERTY=INF_FLOW_CHECK_FALSE
[StrategyProperty]NON_LIN_ARITH_OPTIONS_KEY=NON_LIN_ARITH_DEF_OPS
[StrategyProperty]DEP_OPTIONS_KEY=DEP_ON
[StrategyProperty]AUTO_INDUCTION_OPTIONS_KEY=AUTO_INDUCTION_OFF
[Strategy]MaximumNumberOfAutomaticApplications=30000
[StrategyProperty]STOPMODE_OPTIONS_KEY=STOPMODE_DEFAULT
[StrategyProperty]CLASS_AXIOM_OPTIONS_KEY=CLASS_AXIOM_FREE
[StrategyProperty]MPS_OPTIONS_KEY=MPS_MERGE
[StrategyProperty]SYMBOLIC_EXECUTION_NON_EXECUTION_BRANCH_HIDING_OPTIONS_KEY=SYMBOLIC_EXECUTION_NON_EXECUTION_BRANCH_HIDING_OFF
[Strategy]Timeout=-1
[StrategyProperty]SYMBOLIC_EXECUTION_ALIAS_CHECK_OPTIONS_KEY=SYMBOLIC_EXECUTION_ALIAS_CHECK_NEVER
[StrategyProperty]QUERY_NEW_OPTIONS_KEY=QUERY_OFF
[StrategyProperty]BLOCK_OPTIONS_KEY=BLOCK_CONTRACT_EXTERNAL
[StrategyProperty]METHOD_OPTIONS_KEY=METHOD_EXPAND
[StrategyProperty]USER_TACLETS_OPTIONS_KEY3=USER_TACLETS_OFF
[StrategyProperty]OSS_OPTIONS_KEY=OSS_OFF
[StrategyProperty]SPLITTING_OPTIONS_KEY=SPLITTING_DELAYED
[StrategyProperty]VBT_PHASE=VBT_SYM_EX
[Labels]UseOriginLabels=false
"
}

\javaSource "src";

\functions {
  LocSet relevant;
  LocSet frameE;
  LocSet footprintE;
  int _r;
  int _x;
}

\predicates {
   throwsExcE(any);
   _P(Seq);
   _Q(Seq);
}

\programVariables {
  Problem _objUnderTest;
  Object result;
  Throwable exc;
  Throwable t;
  int r;
  int x;
}

\problem {
       !_objUnderTest = null
     & Problem::exactInstance(_objUnderTest)=TRUE
     & wellFormed(heap)
     & measuredByEmpty
     & _objUnderTest.<created>=TRUE
     & disjoint(singletonPV(PV(result)),relevant)
     & disjoint(singletonPV(PV(exc)),relevant)
     & disjoint(singletonPV(PV(result)),frameE)
     & disjoint(singletonPV(PV(exc)),frameE)
     & disjoint(singletonPV(PV(result)),footprintE)
     & disjoint(singletonPV(PV(exc)),footprintE)
     & (true)
     & {result:=null||exc:=null}{r:=_r||x:=_x}
          !\<{ try { 
                result = _objUnderTest.left(r,x)@Problem;
              } catch (Throwable t) {
                exc = t;
              } }\> !_P(seqConcat(seqConcat(seqConcat(seqSingleton(value(singletonPV(result))),seqSingleton(value(singletonPV(exc)))),seqSingleton(value(relevant))),seqSingleton(value(singletonPV(r)))))
     & {result:=null||exc:=null}{r:=_r||x:=_x}
         !\<{ try { 
               result = _objUnderTest.right(r,x)@Problem;
             } catch (Throwable t) {
               exc = t;
             } }\> !_Q(seqConcat(seqConcat(seqConcat(seqSingleton(value(singletonPV(result))),seqSingleton(value(singletonPV(exc)))),seqSingleton(value(relevant))),seqSingleton(value(singletonPV(r)))))
     -> {r:=_r||x:=_x} (\exists Seq _res1;
           (\exists Seq _res2; (
              _P(_res1) & _Q(_res2) & (_res1 = _res2
))))
}
```


---

# Model B: `B-general`

Folder: `B/B-general/`

## B.1 Proof result

Console output of `RunAER` in the reported run (`B/B-general/result.txt`, verbatim):

```
B-general	RESULT  CLOSED (proved) NODES   1363   OPEN GOALS 0   TIME 5.461s 
```

## B.2 Input and output abstract program schemas

The `<programOne>` (input) and `<programTwo>` (output) elements of the `.aer`, XML-unescaped, verbatim:

*Input program (`programOne`):*

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(r, frameS) &&
  @   \disjoint(r, footprintS) &&
  @   \disjoint(x, frameS) &&
  @   \disjoint(x, footprintS) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(frameS, footprintE) &&
  @   \disjoint(frameE, footprintS) &&
  @   \disjoint(frameE, frameS);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = x * 2;
```

*Output program (`programTwo`):*

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(r, frameS) &&
  @   \disjoint(r, footprintS) &&
  @   \disjoint(x, frameS) &&
  @   \disjoint(x, footprintS) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(frameS, footprintE) &&
  @   \disjoint(frameE, footprintS) &&
  @   \disjoint(frameE, frameS);
  @*/

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;
```

## B.3 Declarations, conditions and constraints

Extracted programmatically from the `.aer` by `tools/build_readme.py`.

**Relational precondition** (`preCondition` attribute): empty string (no precondition)

**Relational postcondition** (`postCondition` attribute): `\result_1==\result_2`

**Abstract location sets** (`<locationSets>`; relevantOne/Two = position in `\result_i` after index 1, -1 = not a relevant location):

| Name | Sort | relevantOne | relevantTwo |
| --- | --- | --- | --- |
| `relevant` | `LocSet` | 0 | 0 |
| `frameE` | `LocSet` | -1 | -1 |
| `footprintE` | `LocSet` | -1 | -1 |
| `frameS` | `LocSet` | -1 | -1 |
| `footprintS` | `LocSet` | -1 | -1 |

**Abstract predicates** (`<predicates>`):

- none

**Abstract functions** (`<functions>`): none

**Free program variables** (`<programVariables>`):

| Name | Type | relevantOne | relevantTwo |
| --- | --- | --- | --- |
| `r` | `int` | 1 | 1 |
| `x` | `int` | -1 | -1 |

**Method-level context** (`<methodLevelContext>`): empty

**`ae_constraint` (transformation preconditions)**, identical in input and output program: True

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(r, frameS) &&
  @   \disjoint(r, footprintS) &&
  @   \disjoint(x, frameS) &&
  @   \disjoint(x, footprintS) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(frameS, footprintE) &&
  @   \disjoint(frameE, footprintS) &&
  @   \disjoint(frameE, frameS);
  @*/
```

**Abstract placeholders with their specifications** (verbatim, in order of appearance):

*Input (programOne):*

```java
/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S
```

*Output (programTwo):*

```java
/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S

/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e
```


**Assumptions REFINITY adds to the proof obligation** (antecedent of `\problem` in the generated `.proof`, verbatim):

```
!_objUnderTest = null
     & Problem::exactInstance(_objUnderTest)=TRUE
     & wellFormed(heap)
     & measuredByEmpty
     & _objUnderTest.<created>=TRUE
     & disjoint(singletonPV(PV(result)),relevant)
     & disjoint(singletonPV(PV(exc)),relevant)
     & disjoint(singletonPV(PV(result)),frameE)
     & disjoint(singletonPV(PV(exc)),frameE)
     & disjoint(singletonPV(PV(result)),footprintE)
     & disjoint(singletonPV(PV(exc)),footprintE)
     & disjoint(singletonPV(PV(result)),frameS)
     & disjoint(singletonPV(PV(exc)),frameS)
     & disjoint(singletonPV(PV(result)),footprintS)
     & disjoint(singletonPV(PV(exc)),footprintS)
     & (true)
```

## B.4 Complete REFINITY model: `B/B-general/B-general.aer`

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = x * 2;</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>

    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```

## B.5 Generated KeY proof obligation

From the bundle `B/B-general/B-general.zproof` that `RunAER` wrote and KeY loaded in the reported run.

*`src/Problem.java` (abstract programs as methods `left` and `right`):*

```java
public class Problem {
    public Object left(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameS) &&
          @   \disjoint(r, \dl_footprintS) &&
          @   \disjoint(x, \dl_frameS) &&
          @   \disjoint(x, \dl_footprintS) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameS, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintS) &&
          @   \disjoint(\dl_frameE, \dl_frameS);
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires false;
            @*/
           \abstract_expression int e);
        
        /*@ assignable \dl_frameS;
          @ accessible \dl_footprintS;
          @ exceptional_behavior requires false;
          @ return_behavior requires false;
          @*/
        \abstract_statement S;
        
        r = x * 2;
        return null;
    }

    public Object right(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameS) &&
          @   \disjoint(r, \dl_footprintS) &&
          @   \disjoint(x, \dl_frameS) &&
          @   \disjoint(x, \dl_footprintS) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameS, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintS) &&
          @   \disjoint(\dl_frameE, \dl_frameS);
          @*/
        { ; }
        
        /*@ assignable \dl_frameS;
          @ accessible \dl_footprintS;
          @ exceptional_behavior requires false;
          @ return_behavior requires false;
          @*/
        \abstract_statement S;
        
        r = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires false;
            @*/
           \abstract_expression int e) * 2;
        return null;
    }
    
    
}
```

*`inline-B-general.proof` (KeY problem file: settings, declarations, Java DL proof goal):*

```
\profile "Java Profile";

\settings {
"#Proof-Settings-Config-File
#Sun Jan 06 18:11:24 CET 2019
[StrategyProperty]QUERYAXIOM_OPTIONS_KEY=QUERYAXIOM_ON
[Strategy]ActiveStrategy=JavaCardDLStrategy
[StrategyProperty]USER_TACLETS_OPTIONS_KEY1=USER_TACLETS_OFF
[StrategyProperty]QUANTIFIERS_OPTIONS_KEY=QUANTIFIERS_NON_SPLITTING_WITH_PROGS
[StrategyProperty]USER_TACLETS_OPTIONS_KEY2=USER_TACLETS_OFF
[Choice]DefaultChoices=initialisation-initialisation\\:disableStaticInitialisation , wdChecks-wdChecks\\:off , reach-reach\\:on , moreSeqRules-moreSeqRules\\:off , sequences-sequences\\:on , Strings-Strings\\:on , mergeGenerateIsWeakeningGoal-mergeGenerateIsWeakeningGoal\\:off , runtimeExceptions-runtimeExceptions\\:allow , wdOperator-wdOperator\\:L , JavaCard-JavaCard\\:off , integerSimplificationRules-integerSimplificationRules\\:full , permissions-permissions\\:off , modelFields-modelFields\\:treatAsAxiom , assertions-assertions\\:on , intRules-intRules\\:arithmeticSemanticsIgnoringOF , bigint-bigint\\:on , programRules-programRules\\:Java
[StrategyProperty]LOOP_OPTIONS_KEY=LOOP_SCOPE_INV_TACLET
[StrategyProperty]INF_FLOW_CHECK_PROPERTY=INF_FLOW_CHECK_FALSE
[StrategyProperty]NON_LIN_ARITH_OPTIONS_KEY=NON_LIN_ARITH_DEF_OPS
[StrategyProperty]DEP_OPTIONS_KEY=DEP_ON
[StrategyProperty]AUTO_INDUCTION_OPTIONS_KEY=AUTO_INDUCTION_OFF
[Strategy]MaximumNumberOfAutomaticApplications=30000
[StrategyProperty]STOPMODE_OPTIONS_KEY=STOPMODE_DEFAULT
[StrategyProperty]CLASS_AXIOM_OPTIONS_KEY=CLASS_AXIOM_FREE
[StrategyProperty]MPS_OPTIONS_KEY=MPS_MERGE
[StrategyProperty]SYMBOLIC_EXECUTION_NON_EXECUTION_BRANCH_HIDING_OPTIONS_KEY=SYMBOLIC_EXECUTION_NON_EXECUTION_BRANCH_HIDING_OFF
[Strategy]Timeout=-1
[StrategyProperty]SYMBOLIC_EXECUTION_ALIAS_CHECK_OPTIONS_KEY=SYMBOLIC_EXECUTION_ALIAS_CHECK_NEVER
[StrategyProperty]QUERY_NEW_OPTIONS_KEY=QUERY_OFF
[StrategyProperty]BLOCK_OPTIONS_KEY=BLOCK_CONTRACT_EXTERNAL
[StrategyProperty]METHOD_OPTIONS_KEY=METHOD_EXPAND
[StrategyProperty]USER_TACLETS_OPTIONS_KEY3=USER_TACLETS_OFF
[StrategyProperty]OSS_OPTIONS_KEY=OSS_OFF
[StrategyProperty]SPLITTING_OPTIONS_KEY=SPLITTING_DELAYED
[StrategyProperty]VBT_PHASE=VBT_SYM_EX
[Labels]UseOriginLabels=false
"
}

\javaSource "src";

\functions {
  LocSet relevant;
  LocSet frameE;
  LocSet footprintE;
  LocSet frameS;
  LocSet footprintS;
  int _r;
  int _x;
}

\predicates {
   
   _P(Seq);
   _Q(Seq);
}

\programVariables {
  Problem _objUnderTest;
  Object result;
  Throwable exc;
  Throwable t;
  int r;
  int x;
}

\problem {
       !_objUnderTest = null
     & Problem::exactInstance(_objUnderTest)=TRUE
     & wellFormed(heap)
     & measuredByEmpty
     & _objUnderTest.<created>=TRUE
     & disjoint(singletonPV(PV(result)),relevant)
     & disjoint(singletonPV(PV(exc)),relevant)
     & disjoint(singletonPV(PV(result)),frameE)
     & disjoint(singletonPV(PV(exc)),frameE)
     & disjoint(singletonPV(PV(result)),footprintE)
     & disjoint(singletonPV(PV(exc)),footprintE)
     & disjoint(singletonPV(PV(result)),frameS)
     & disjoint(singletonPV(PV(exc)),frameS)
     & disjoint(singletonPV(PV(result)),footprintS)
     & disjoint(singletonPV(PV(exc)),footprintS)
     & (true)
     & {result:=null||exc:=null}{r:=_r||x:=_x}
          !\<{ try { 
                result = _objUnderTest.left(r,x)@Problem;
              } catch (Throwable t) {
                exc = t;
              } }\> !_P(seqConcat(seqConcat(seqConcat(seqSingleton(value(singletonPV(result))),seqSingleton(value(singletonPV(exc)))),seqSingleton(value(relevant))),seqSingleton(value(singletonPV(r)))))
     & {result:=null||exc:=null}{r:=_r||x:=_x}
         !\<{ try { 
               result = _objUnderTest.right(r,x)@Problem;
             } catch (Throwable t) {
               exc = t;
             } }\> !_Q(seqConcat(seqConcat(seqConcat(seqSingleton(value(singletonPV(result))),seqSingleton(value(singletonPV(exc)))),seqSingleton(value(relevant))),seqSingleton(value(singletonPV(r)))))
     -> {r:=_r||x:=_x} (\exists Seq _res1;
           (\exists Seq _res2; (
              _P(_res1) & _Q(_res2) & (_res1 = _res2
))))
}
```


## Negative control: `B-neg-S-reads-x`

Folder: `B/negative-controls/B-neg-S-reads-x/` (contains the `.aer`, the generated bundle and its extracted obligation).

*Proof result (`result.txt`, verbatim):*

```
B-neg-S-reads-x	RESULT  OPEN NODES   1435   OPEN GOALS 1   TIME 5.659s 
```

*Difference from the proved model B (unified diff of the two `.aer` files):*

```diff
--- B/B-general/B-general.aer
+++ B/negative-controls/B-neg-S-reads-x/B-neg-S-reads-x.aer
@@ -6,7 +6,6 @@
   @   \disjoint(r, frameS) &amp;&amp;
   @   \disjoint(r, footprintS) &amp;&amp;
   @   \disjoint(x, frameS) &amp;&amp;
-  @   \disjoint(x, footprintS) &amp;&amp;
   @   \disjoint(x, relevant) &amp;&amp;
   @   \disjoint(x, frameE) &amp;&amp;
   @   \disjoint(x, footprintE) &amp;&amp;
@@ -35,7 +34,6 @@
   @   \disjoint(r, frameS) &amp;&amp;
   @   \disjoint(r, footprintS) &amp;&amp;
   @   \disjoint(x, frameS) &amp;&amp;
-  @   \disjoint(x, footprintS) &amp;&amp;
   @   \disjoint(x, relevant) &amp;&amp;
   @   \disjoint(x, frameE) &amp;&amp;
   @   \disjoint(x, footprintE) &amp;&amp;
```

*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `b2` = before, `b2i` = after):*

```java
  // B-neg-S-reads-x: S reads x (a second use of x)
  static String b2() { reset(); int x = a + b; log = x; return (x * 2) + " log=" + log; }
  static String b2i() { reset(); int x = 0; log = x; return ((a + b) * 2) + " log=" + log; } // after inlining, S reads a stale/unassigned x
```

*Output (`counterexamples/Cex-output.txt`):*

```
B-neg-S-reads-x                before: 14 log=7           after: 14 log=0           DIFFERENT
```

*Complete model `B/negative-controls/B-neg-S-reads-x/B-neg-S-reads-x.aer`:*

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = x * 2;</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>

    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```


## Negative control: `B-neg-S-writes-e-fp`

Folder: `B/negative-controls/B-neg-S-writes-e-fp/` (contains the `.aer`, the generated bundle and its extracted obligation).

*Proof result (`result.txt`, verbatim):*

```
B-neg-S-writes-e-fp	RESULT  OPEN NODES   1344   OPEN GOALS 1   TIME 5.26s 
```

*Difference from the proved model B (unified diff of the two `.aer` files):*

```diff
--- B/B-general/B-general.aer
+++ B/negative-controls/B-neg-S-writes-e-fp/B-neg-S-writes-e-fp.aer
@@ -10,7 +10,6 @@
   @   \disjoint(x, relevant) &amp;&amp;
   @   \disjoint(x, frameE) &amp;&amp;
   @   \disjoint(x, footprintE) &amp;&amp;
-  @   \disjoint(frameS, footprintE) &amp;&amp;
   @   \disjoint(frameE, footprintS) &amp;&amp;
   @   \disjoint(frameE, frameS);
   @*/
@@ -39,7 +38,6 @@
   @   \disjoint(x, relevant) &amp;&amp;
   @   \disjoint(x, frameE) &amp;&amp;
   @   \disjoint(x, footprintE) &amp;&amp;
-  @   \disjoint(frameS, footprintE) &amp;&amp;
   @   \disjoint(frameE, footprintS) &amp;&amp;
   @   \disjoint(frameE, frameS);
   @*/
```

*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `b1` = before, `b1i` = after):*

```java
  // B-neg-S-writes-e-fp: S writes what e reads
  static String b1() { reset(); int x = a + b; a = 0; return (x * 2) + " a=" + a; }
  static String b1i() { reset(); a = 0; return ((a + b) * 2) + " a=" + a; }
```

*Output (`counterexamples/Cex-output.txt`):*

```
B-neg-S-writes-e-fp            before: 14 a=0             after: 8 a=0              DIFFERENT
```

*Complete model `B/negative-controls/B-neg-S-writes-e-fp/B-neg-S-writes-e-fp.aer`:*

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = x * 2;</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>

    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```


## Negative control: `B-neg-e-throws`

Folder: `B/negative-controls/B-neg-e-throws/` (contains the `.aer`, the generated bundle and its extracted obligation).

*Proof result (`result.txt`, verbatim):*

```
B-neg-e-throws	RESULT  OPEN NODES   1963   OPEN GOALS 1   TIME 5.927s 
```

*Difference from the proved model B (unified diff of the two `.aer` files):*

```diff
--- B/B-general/B-general.aer
+++ B/negative-controls/B-neg-e-throws/B-neg-e-throws.aer
@@ -17,7 +17,7 @@
 
 x = (/*@ assignable frameE;
     @ accessible footprintE;
-    @ exceptional_behavior requires false;
+    @ exceptional_behavior requires throwsExcE(\value(footprintE));
     @*/
    \abstract_expression int e);
 
@@ -53,7 +53,7 @@
 
 r = (/*@ assignable frameE;
     @ accessible footprintE;
-    @ exceptional_behavior requires false;
+    @ exceptional_behavior requires throwsExcE(\value(footprintE));
     @*/
    \abstract_expression int e) * 2;</programTwo>
     <methodLevelContext></methodLevelContext>
@@ -66,7 +66,7 @@
     </locationSets>
     <functions/>
     <predicates>
-
+        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
     </predicates>
     <programVariables>
         <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
```

*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `b3` = before, `b3i` = after):*

```java
  // B-neg-e-throws: e throws; S has already run in the refactored version
  static String b3() { reset(); a = 0; try { int x = div(); log = 1; return "" + (x * 2); } catch (ArithmeticException ex) { return "threw, log=" + log; } }
  static String b3i() { reset(); a = 0; try { log = 1; return "" + (div() * 2); } catch (ArithmeticException ex) { return "threw, log=" + log; } }
```

*Output (`counterexamples/Cex-output.txt`):*

```
B-neg-e-throws                 before: threw, log=0       after: threw, log=1       DIFFERENT
```

*Complete model `B/negative-controls/B-neg-e-throws/B-neg-e-throws.aer`:*

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = x * 2;</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS);
  @*/

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\abstract_statement S;

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e) * 2;</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>
        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```


## Negative control: `B-neg-S-returns-or-throws`

Folder: `B/negative-controls/B-neg-S-returns-or-throws/` (contains the `.aer`, the generated bundle and its extracted obligation).

*Proof result (`result.txt`, verbatim):*

```
B-neg-S-returns-or-throws	RESULT  OPEN NODES   3309   OPEN GOALS 3   TIME 8.832s 
```

*Difference from the proved model B (unified diff of the two `.aer` files):*

```diff
--- B/B-general/B-general.aer
+++ B/negative-controls/B-neg-S-returns-or-throws/B-neg-S-returns-or-throws.aer
@@ -12,19 +12,20 @@
   @   \disjoint(x, footprintE) &amp;&amp;
   @   \disjoint(frameS, footprintE) &amp;&amp;
   @   \disjoint(frameE, footprintS) &amp;&amp;
-  @   \disjoint(frameE, frameS);
+  @   \disjoint(frameE, frameS) &amp;&amp;
+  @   \mutex(throwsExcE(\value(footprintE)), throwsExcS(\value(footprintS)), returnsS(\value(footprintS)));
   @*/
 
 x = (/*@ assignable frameE;
     @ accessible footprintE;
-    @ exceptional_behavior requires false;
+    @ exceptional_behavior requires throwsExcE(\value(footprintE));
     @*/
    \abstract_expression int e);
 
 /*@ assignable frameS;
   @ accessible footprintS;
-  @ exceptional_behavior requires false;
-  @ return_behavior requires false;
+  @ exceptional_behavior requires throwsExcS(\value(footprintS));
+  @ return_behavior requires returnsS(\value(footprintS));
   @*/
 \abstract_statement S;
 
@@ -41,19 +42,20 @@
   @   \disjoint(x, footprintE) &amp;&amp;
   @   \disjoint(frameS, footprintE) &amp;&amp;
   @   \disjoint(frameE, footprintS) &amp;&amp;
-  @   \disjoint(frameE, frameS);
+  @   \disjoint(frameE, frameS) &amp;&amp;
+  @   \mutex(throwsExcE(\value(footprintE)), throwsExcS(\value(footprintS)), returnsS(\value(footprintS)));
   @*/
 
 /*@ assignable frameS;
   @ accessible footprintS;
-  @ exceptional_behavior requires false;
-  @ return_behavior requires false;
+  @ exceptional_behavior requires throwsExcS(\value(footprintS));
+  @ return_behavior requires returnsS(\value(footprintS));
   @*/
 \abstract_statement S;
 
 r = (/*@ assignable frameE;
     @ accessible footprintE;
-    @ exceptional_behavior requires false;
+    @ exceptional_behavior requires throwsExcE(\value(footprintE));
     @*/
    \abstract_expression int e) * 2;</programTwo>
     <methodLevelContext></methodLevelContext>
@@ -66,7 +68,9 @@
     </locationSets>
     <functions/>
     <predicates>
-
+        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
+        <predicate predName="throwsExcS"><argSort>any</argSort></predicate>
+        <predicate predName="returnsS"><argSort>any</argSort></predicate>
     </predicates>
     <programVariables>
         <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
```

*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `b4` = before, `b4i` = after):*

```java
  // B-neg-S-returns-or-throws: S returns early; e's side effect is lost after inlining
  static String b4() { reset(); int x = next(); if (true) return "early, counter=" + counter; return "" + x * 2; }
  static String b4i() { reset(); if (true) return "early, counter=" + counter; return "" + next() * 2; }
```

*Output (`counterexamples/Cex-output.txt`):*

```
B-neg-S-returns-or-throws      before: early, counter=1   after: early, counter=0   DIFFERENT
```

*Complete model `B/negative-controls/B-neg-S-returns-or-throws/B-neg-S-returns-or-throws.aer`:*

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS) &amp;&amp;
  @   \mutex(throwsExcE(\value(footprintE)), throwsExcS(\value(footprintS)), returnsS(\value(footprintS)));
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires throwsExcS(\value(footprintS));
  @ return_behavior requires returnsS(\value(footprintS));
  @*/
\abstract_statement S;

r = x * 2;</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameS) &amp;&amp;
  @   \disjoint(r, footprintS) &amp;&amp;
  @   \disjoint(x, frameS) &amp;&amp;
  @   \disjoint(x, footprintS) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameS, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintS) &amp;&amp;
  @   \disjoint(frameE, frameS) &amp;&amp;
  @   \mutex(throwsExcE(\value(footprintE)), throwsExcS(\value(footprintS)), returnsS(\value(footprintS)));
  @*/

/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires throwsExcS(\value(footprintS));
  @ return_behavior requires returnsS(\value(footprintS));
  @*/
\abstract_statement S;

r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e) * 2;</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintS"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>
        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
        <predicate predName="throwsExcS"><argSort>any</argSort></predicate>
        <predicate predName="returnsS"><argSort>any</argSort></predicate>
    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```


---

# Model C: `C-conditional-unobservable-e`

Folder: `C/C-conditional-unobservable-e/`

## C.1 Proof result

Console output of `RunAER` in the reported run (`C/C-conditional-unobservable-e/result.txt`, verbatim):

```
C-conditional-unobservable-e	RESULT  CLOSED (proved) NODES   1707   OPEN GOALS 0   TIME 5.122s 
```

## C.2 Input and output abstract program schemas

The `<programOne>` (input) and `<programTwo>` (output) elements of the `.aer`, XML-unescaped, verbatim:

*Input program (`programOne`):*

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(r, frameC) &&
  @   \disjoint(r, footprintC) &&
  @   \disjoint(x, frameC) &&
  @   \disjoint(x, footprintC) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(frameC, footprintE) &&
  @   \disjoint(frameE, footprintC) &&
  @   \disjoint(frameE, frameC) &&
  @   \disjoint(frameE, relevant);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = x * 2;
}
```

*Output program (`programTwo`):*

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(r, frameC) &&
  @   \disjoint(r, footprintC) &&
  @   \disjoint(x, frameC) &&
  @   \disjoint(x, footprintC) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(frameC, footprintE) &&
  @   \disjoint(frameE, footprintC) &&
  @   \disjoint(frameE, frameC) &&
  @   \disjoint(frameE, relevant);
  @*/

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;
}
```

## C.3 Declarations, conditions and constraints

Extracted programmatically from the `.aer` by `tools/build_readme.py`.

**Relational precondition** (`preCondition` attribute): empty string (no precondition)

**Relational postcondition** (`postCondition` attribute): `\result_1==\result_2`

**Abstract location sets** (`<locationSets>`; relevantOne/Two = position in `\result_i` after index 1, -1 = not a relevant location):

| Name | Sort | relevantOne | relevantTwo |
| --- | --- | --- | --- |
| `relevant` | `LocSet` | 0 | 0 |
| `frameE` | `LocSet` | -1 | -1 |
| `footprintE` | `LocSet` | -1 | -1 |
| `frameC` | `LocSet` | -1 | -1 |
| `footprintC` | `LocSet` | -1 | -1 |

**Abstract predicates** (`<predicates>`):

- `throwsExcC(any)`

**Abstract functions** (`<functions>`): none

**Free program variables** (`<programVariables>`):

| Name | Type | relevantOne | relevantTwo |
| --- | --- | --- | --- |
| `r` | `int` | 1 | 1 |
| `x` | `int` | -1 | -1 |

**Method-level context** (`<methodLevelContext>`): empty

**`ae_constraint` (transformation preconditions)**, identical in input and output program: True

```java
/*@ ae_constraint
  @   \disjoint(r, frameE) &&
  @   \disjoint(r, footprintE) &&
  @   \disjoint(r, frameC) &&
  @   \disjoint(r, footprintC) &&
  @   \disjoint(x, frameC) &&
  @   \disjoint(x, footprintC) &&
  @   \disjoint(x, relevant) &&
  @   \disjoint(x, frameE) &&
  @   \disjoint(x, footprintE) &&
  @   \disjoint(frameC, footprintE) &&
  @   \disjoint(frameE, footprintC) &&
  @   \disjoint(frameE, frameC) &&
  @   \disjoint(frameE, relevant);
  @*/
```

**Abstract placeholders with their specifications** (verbatim, in order of appearance):

*Input (programOne):*

```java
/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e

/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c
```

*Output (programTwo):*

```java
/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c

/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e
```


**Assumptions REFINITY adds to the proof obligation** (antecedent of `\problem` in the generated `.proof`, verbatim):

```
!_objUnderTest = null
     & Problem::exactInstance(_objUnderTest)=TRUE
     & wellFormed(heap)
     & measuredByEmpty
     & _objUnderTest.<created>=TRUE
     & disjoint(singletonPV(PV(result)),relevant)
     & disjoint(singletonPV(PV(exc)),relevant)
     & disjoint(singletonPV(PV(result)),frameE)
     & disjoint(singletonPV(PV(exc)),frameE)
     & disjoint(singletonPV(PV(result)),footprintE)
     & disjoint(singletonPV(PV(exc)),footprintE)
     & disjoint(singletonPV(PV(result)),frameC)
     & disjoint(singletonPV(PV(exc)),frameC)
     & disjoint(singletonPV(PV(result)),footprintC)
     & disjoint(singletonPV(PV(exc)),footprintC)
     & (true)
```

## C.4 Complete REFINITY model: `C/C-conditional-unobservable-e/C-conditional-unobservable-e.aer`

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameC) &amp;&amp;
  @   \disjoint(r, footprintC) &amp;&amp;
  @   \disjoint(x, frameC) &amp;&amp;
  @   \disjoint(x, footprintC) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintC) &amp;&amp;
  @   \disjoint(frameE, frameC) &amp;&amp;
  @   \disjoint(frameE, relevant);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = x * 2;
}</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameC) &amp;&amp;
  @   \disjoint(r, footprintC) &amp;&amp;
  @   \disjoint(x, frameC) &amp;&amp;
  @   \disjoint(x, footprintC) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintC) &amp;&amp;
  @   \disjoint(frameE, frameC) &amp;&amp;
  @   \disjoint(frameE, relevant);
  @*/

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;
}</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameC"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintC"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>
        <predicate predName="throwsExcC"><argSort>any</argSort></predicate>
    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```

## C.5 Generated KeY proof obligation

From the bundle `C/C-conditional-unobservable-e/C-conditional-unobservable-e.zproof` that `RunAER` wrote and KeY loaded in the reported run.

*`src/Problem.java` (abstract programs as methods `left` and `right`):*

```java
public class Problem {
    public Object left(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameC) &&
          @   \disjoint(r, \dl_footprintC) &&
          @   \disjoint(x, \dl_frameC) &&
          @   \disjoint(x, \dl_footprintC) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameC, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintC) &&
          @   \disjoint(\dl_frameE, \dl_frameC) &&
          @   \disjoint(\dl_frameE, \dl_relevant);
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires false;
            @*/
           \abstract_expression int e);
        
        if ((/*@ assignable \dl_frameC;
            @ accessible \dl_footprintC;
            @ exceptional_behavior requires \dl_throwsExcC(\value(\dl_footprintC));
            @*/
           \abstract_expression boolean c)) {
          r = x * 2;
        }
        return null;
    }

    public Object right(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameC) &&
          @   \disjoint(r, \dl_footprintC) &&
          @   \disjoint(x, \dl_frameC) &&
          @   \disjoint(x, \dl_footprintC) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameC, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintC) &&
          @   \disjoint(\dl_frameE, \dl_frameC) &&
          @   \disjoint(\dl_frameE, \dl_relevant);
          @*/
        { ; }
        
        if ((/*@ assignable \dl_frameC;
            @ accessible \dl_footprintC;
            @ exceptional_behavior requires \dl_throwsExcC(\value(\dl_footprintC));
            @*/
           \abstract_expression boolean c)) {
          r = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires false;
            @*/
           \abstract_expression int e) * 2;
        }
        return null;
    }
    
    
}
```

*`inline-C-conditional-unobservable-e.proof` (KeY problem file: settings, declarations, Java DL proof goal):*

```
\profile "Java Profile";

\settings {
"#Proof-Settings-Config-File
#Sun Jan 06 18:11:24 CET 2019
[StrategyProperty]QUERYAXIOM_OPTIONS_KEY=QUERYAXIOM_ON
[Strategy]ActiveStrategy=JavaCardDLStrategy
[StrategyProperty]USER_TACLETS_OPTIONS_KEY1=USER_TACLETS_OFF
[StrategyProperty]QUANTIFIERS_OPTIONS_KEY=QUANTIFIERS_NON_SPLITTING_WITH_PROGS
[StrategyProperty]USER_TACLETS_OPTIONS_KEY2=USER_TACLETS_OFF
[Choice]DefaultChoices=initialisation-initialisation\\:disableStaticInitialisation , wdChecks-wdChecks\\:off , reach-reach\\:on , moreSeqRules-moreSeqRules\\:off , sequences-sequences\\:on , Strings-Strings\\:on , mergeGenerateIsWeakeningGoal-mergeGenerateIsWeakeningGoal\\:off , runtimeExceptions-runtimeExceptions\\:allow , wdOperator-wdOperator\\:L , JavaCard-JavaCard\\:off , integerSimplificationRules-integerSimplificationRules\\:full , permissions-permissions\\:off , modelFields-modelFields\\:treatAsAxiom , assertions-assertions\\:on , intRules-intRules\\:arithmeticSemanticsIgnoringOF , bigint-bigint\\:on , programRules-programRules\\:Java
[StrategyProperty]LOOP_OPTIONS_KEY=LOOP_SCOPE_INV_TACLET
[StrategyProperty]INF_FLOW_CHECK_PROPERTY=INF_FLOW_CHECK_FALSE
[StrategyProperty]NON_LIN_ARITH_OPTIONS_KEY=NON_LIN_ARITH_DEF_OPS
[StrategyProperty]DEP_OPTIONS_KEY=DEP_ON
[StrategyProperty]AUTO_INDUCTION_OPTIONS_KEY=AUTO_INDUCTION_OFF
[Strategy]MaximumNumberOfAutomaticApplications=30000
[StrategyProperty]STOPMODE_OPTIONS_KEY=STOPMODE_DEFAULT
[StrategyProperty]CLASS_AXIOM_OPTIONS_KEY=CLASS_AXIOM_FREE
[StrategyProperty]MPS_OPTIONS_KEY=MPS_MERGE
[StrategyProperty]SYMBOLIC_EXECUTION_NON_EXECUTION_BRANCH_HIDING_OPTIONS_KEY=SYMBOLIC_EXECUTION_NON_EXECUTION_BRANCH_HIDING_OFF
[Strategy]Timeout=-1
[StrategyProperty]SYMBOLIC_EXECUTION_ALIAS_CHECK_OPTIONS_KEY=SYMBOLIC_EXECUTION_ALIAS_CHECK_NEVER
[StrategyProperty]QUERY_NEW_OPTIONS_KEY=QUERY_OFF
[StrategyProperty]BLOCK_OPTIONS_KEY=BLOCK_CONTRACT_EXTERNAL
[StrategyProperty]METHOD_OPTIONS_KEY=METHOD_EXPAND
[StrategyProperty]USER_TACLETS_OPTIONS_KEY3=USER_TACLETS_OFF
[StrategyProperty]OSS_OPTIONS_KEY=OSS_OFF
[StrategyProperty]SPLITTING_OPTIONS_KEY=SPLITTING_DELAYED
[StrategyProperty]VBT_PHASE=VBT_SYM_EX
[Labels]UseOriginLabels=false
"
}

\javaSource "src";

\functions {
  LocSet relevant;
  LocSet frameE;
  LocSet footprintE;
  LocSet frameC;
  LocSet footprintC;
  int _r;
  int _x;
}

\predicates {
   throwsExcC(any);
   _P(Seq);
   _Q(Seq);
}

\programVariables {
  Problem _objUnderTest;
  Object result;
  Throwable exc;
  Throwable t;
  int r;
  int x;
}

\problem {
       !_objUnderTest = null
     & Problem::exactInstance(_objUnderTest)=TRUE
     & wellFormed(heap)
     & measuredByEmpty
     & _objUnderTest.<created>=TRUE
     & disjoint(singletonPV(PV(result)),relevant)
     & disjoint(singletonPV(PV(exc)),relevant)
     & disjoint(singletonPV(PV(result)),frameE)
     & disjoint(singletonPV(PV(exc)),frameE)
     & disjoint(singletonPV(PV(result)),footprintE)
     & disjoint(singletonPV(PV(exc)),footprintE)
     & disjoint(singletonPV(PV(result)),frameC)
     & disjoint(singletonPV(PV(exc)),frameC)
     & disjoint(singletonPV(PV(result)),footprintC)
     & disjoint(singletonPV(PV(exc)),footprintC)
     & (true)
     & {result:=null||exc:=null}{r:=_r||x:=_x}
          !\<{ try { 
                result = _objUnderTest.left(r,x)@Problem;
              } catch (Throwable t) {
                exc = t;
              } }\> !_P(seqConcat(seqConcat(seqConcat(seqSingleton(value(singletonPV(result))),seqSingleton(value(singletonPV(exc)))),seqSingleton(value(relevant))),seqSingleton(value(singletonPV(r)))))
     & {result:=null||exc:=null}{r:=_r||x:=_x}
         !\<{ try { 
               result = _objUnderTest.right(r,x)@Problem;
             } catch (Throwable t) {
               exc = t;
             } }\> !_Q(seqConcat(seqConcat(seqConcat(seqSingleton(value(singletonPV(result))),seqSingleton(value(singletonPV(exc)))),seqSingleton(value(relevant))),seqSingleton(value(singletonPV(r)))))
     -> {r:=_r||x:=_x} (\exists Seq _res1;
           (\exists Seq _res2; (
              _P(_res1) & _Q(_res2) & (_res1 = _res2
))))
}
```


## Negative control: `C-neg-observable-side-effect`

Folder: `C/negative-controls/C-neg-observable-side-effect/` (contains the `.aer`, the generated bundle and its extracted obligation).

*Proof result (`result.txt`, verbatim):*

```
C-neg-observable-side-effect	RESULT  OPEN NODES   1685   OPEN GOALS 2   TIME 5.698s 
```

*Difference from the proved model C (unified diff of the two `.aer` files):*

```diff
--- C/C-conditional-unobservable-e/C-conditional-unobservable-e.aer
+++ C/negative-controls/C-neg-observable-side-effect/C-neg-observable-side-effect.aer
@@ -12,8 +12,7 @@
   @   \disjoint(x, footprintE) &amp;&amp;
   @   \disjoint(frameC, footprintE) &amp;&amp;
   @   \disjoint(frameE, footprintC) &amp;&amp;
-  @   \disjoint(frameE, frameC) &amp;&amp;
-  @   \disjoint(frameE, relevant);
+  @   \disjoint(frameE, frameC);
   @*/
 
 x = (/*@ assignable frameE;
@@ -41,8 +40,7 @@
   @   \disjoint(x, footprintE) &amp;&amp;
   @   \disjoint(frameC, footprintE) &amp;&amp;
   @   \disjoint(frameE, footprintC) &amp;&amp;
-  @   \disjoint(frameE, frameC) &amp;&amp;
-  @   \disjoint(frameE, relevant);
+  @   \disjoint(frameE, frameC);
   @*/
 
 if ((/*@ assignable frameC;
```

*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `c1` = before, `c1i` = after):*

```java
  // C-neg-observable-side-effect: use under a false condition, e has a side effect
  static String c1() { reset(); int x = next(); boolean c = false; if (c) return "" + x * 2; return "skipped, counter=" + counter; }
  static String c1i() { reset(); boolean c = false; if (c) return "" + next() * 2; return "skipped, counter=" + counter; }
```

*Output (`counterexamples/Cex-output.txt`):*

```
C-neg-observable-side-effect   before: skipped, counter=1 after: skipped, counter=0 DIFFERENT
```

*Complete model `C/negative-controls/C-neg-observable-side-effect/C-neg-observable-side-effect.aer`:*

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameC) &amp;&amp;
  @   \disjoint(r, footprintC) &amp;&amp;
  @   \disjoint(x, frameC) &amp;&amp;
  @   \disjoint(x, footprintC) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintC) &amp;&amp;
  @   \disjoint(frameE, frameC);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e);

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = x * 2;
}</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameC) &amp;&amp;
  @   \disjoint(r, footprintC) &amp;&amp;
  @   \disjoint(x, frameC) &amp;&amp;
  @   \disjoint(x, footprintC) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintC) &amp;&amp;
  @   \disjoint(frameE, frameC);
  @*/

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \abstract_expression int e) * 2;
}</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameC"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintC"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>
        <predicate predName="throwsExcC"><argSort>any</argSort></predicate>
    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```


## Negative control: `C-neg-e-throws`

Folder: `C/negative-controls/C-neg-e-throws/` (contains the `.aer`, the generated bundle and its extracted obligation).

*Proof result (`result.txt`, verbatim):*

```
C-neg-e-throws	RESULT  OPEN NODES   2651   OPEN GOALS 3   TIME 6.588s 
```

*Difference from the proved model C (unified diff of the two `.aer` files):*

```diff
--- C/C-conditional-unobservable-e/C-conditional-unobservable-e.aer
+++ C/negative-controls/C-neg-e-throws/C-neg-e-throws.aer
@@ -18,7 +18,7 @@
 
 x = (/*@ assignable frameE;
     @ accessible footprintE;
-    @ exceptional_behavior requires false;
+    @ exceptional_behavior requires throwsExcE(\value(footprintE));
     @*/
    \abstract_expression int e);
 
@@ -52,7 +52,7 @@
    \abstract_expression boolean c)) {
   r = (/*@ assignable frameE;
     @ accessible footprintE;
-    @ exceptional_behavior requires false;
+    @ exceptional_behavior requires throwsExcE(\value(footprintE));
     @*/
    \abstract_expression int e) * 2;
 }</programTwo>
@@ -66,6 +66,7 @@
     </locationSets>
     <functions/>
     <predicates>
+        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
         <predicate predName="throwsExcC"><argSort>any</argSort></predicate>
     </predicates>
     <programVariables>
```

*Concrete counterexample (methods from `counterexamples/Cex.java`, verbatim; `c2` = before, `c2i` = after):*

```java
  // C-neg-e-throws: use under a false condition, e throws
  static String c2() { reset(); a = 0; try { int x = div(); boolean c = false; if (c) return "" + x * 2; return "skipped"; } catch (ArithmeticException ex) { return "threw"; } }
  static String c2i() { reset(); a = 0; try { boolean c = false; if (c) return "" + div() * 2; return "skipped"; } catch (ArithmeticException ex) { return "threw"; } }
```

*Output (`counterexamples/Cex-output.txt`):*

```
C-neg-e-throws                 before: threw              after: skipped            DIFFERENT
```

*Complete model `C/negative-controls/C-neg-e-throws/C-neg-e-throws.aer`:*

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\result_1==\result_2">
    <programOne>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameC) &amp;&amp;
  @   \disjoint(r, footprintC) &amp;&amp;
  @   \disjoint(x, frameC) &amp;&amp;
  @   \disjoint(x, footprintC) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintC) &amp;&amp;
  @   \disjoint(frameE, frameC) &amp;&amp;
  @   \disjoint(frameE, relevant);
  @*/

x = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e);

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = x * 2;
}</programOne>
    <programTwo>/*@ ae_constraint
  @   \disjoint(r, frameE) &amp;&amp;
  @   \disjoint(r, footprintE) &amp;&amp;
  @   \disjoint(r, frameC) &amp;&amp;
  @   \disjoint(r, footprintC) &amp;&amp;
  @   \disjoint(x, frameC) &amp;&amp;
  @   \disjoint(x, footprintC) &amp;&amp;
  @   \disjoint(x, relevant) &amp;&amp;
  @   \disjoint(x, frameE) &amp;&amp;
  @   \disjoint(x, footprintE) &amp;&amp;
  @   \disjoint(frameC, footprintE) &amp;&amp;
  @   \disjoint(frameE, footprintC) &amp;&amp;
  @   \disjoint(frameE, frameC) &amp;&amp;
  @   \disjoint(frameE, relevant);
  @*/

if ((/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\value(footprintC));
    @*/
   \abstract_expression boolean c)) {
  r = (/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\value(footprintE));
    @*/
   \abstract_expression int e) * 2;
}</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
        <locationSet funcName="relevant"><relevantOne>0</relevantOne><relevantTwo>0</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintE"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="frameC"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
        <locationSet funcName="footprintC"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>
    </locationSets>
    <functions/>
    <predicates>
        <predicate predName="throwsExcE"><argSort>any</argSort></predicate>
        <predicate predName="throwsExcC"><argSort>any</argSort></predicate>
    </predicates>
    <programVariables>
        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>
        <programVariable typeName="int" varName="x"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>
    </programVariables>
</ns2:aeRelationalModel>
```


---

# Counterexample program

`counterexamples/Cex.java`, verbatim:

```java
/** Concrete counterexamples for each unproved Inline Temp variant: before vs after must differ. */
public class Cex {
  static int a, b, counter, log;
  static void reset() { a = 3; b = 4; counter = 0; log = 0; }
  static int next() { return ++counter; }               // e with an observable side effect
  static int div() { return 10 / a; }                   // e that can throw

  // B-neg-S-writes-e-fp: S writes what e reads
  static String b1() { reset(); int x = a + b; a = 0; return (x * 2) + " a=" + a; }
  static String b1i() { reset(); a = 0; return ((a + b) * 2) + " a=" + a; }
  // B-neg-S-reads-x: S reads x (a second use of x)
  static String b2() { reset(); int x = a + b; log = x; return (x * 2) + " log=" + log; }
  static String b2i() { reset(); int x = 0; log = x; return ((a + b) * 2) + " log=" + log; } // after inlining, S reads a stale/unassigned x
  // B-neg-e-throws: e throws; S has already run in the refactored version
  static String b3() { reset(); a = 0; try { int x = div(); log = 1; return "" + (x * 2); } catch (ArithmeticException ex) { return "threw, log=" + log; } }
  static String b3i() { reset(); a = 0; try { log = 1; return "" + (div() * 2); } catch (ArithmeticException ex) { return "threw, log=" + log; } }
  // B-neg-S-returns-or-throws: S returns early; e's side effect is lost after inlining
  static String b4() { reset(); int x = next(); if (true) return "early, counter=" + counter; return "" + x * 2; }
  static String b4i() { reset(); if (true) return "early, counter=" + counter; return "" + next() * 2; }
  // C-neg-observable-side-effect: use under a false condition, e has a side effect
  static String c1() { reset(); int x = next(); boolean c = false; if (c) return "" + x * 2; return "skipped, counter=" + counter; }
  static String c1i() { reset(); boolean c = false; if (c) return "" + next() * 2; return "skipped, counter=" + counter; }
  // C-neg-e-throws: use under a false condition, e throws
  static String c2() { reset(); a = 0; try { int x = div(); boolean c = false; if (c) return "" + x * 2; return "skipped"; } catch (ArithmeticException ex) { return "threw"; } }
  static String c2i() { reset(); a = 0; try { boolean c = false; if (c) return "" + div() * 2; return "skipped"; } catch (ArithmeticException ex) { return "threw"; } }

  public static void main(String[] args) {
    String[][] r = {
      {"B-neg-S-writes-e-fp", b1(), b1i()}, {"B-neg-S-reads-x", b2(), b2i()},
      {"B-neg-e-throws", b3(), b3i()}, {"B-neg-S-returns-or-throws", b4(), b4i()},
      {"C-neg-observable-side-effect", c1(), c1i()}, {"C-neg-e-throws", c2(), c2i()} };
    for (String[] x : r) System.out.printf("%-30s before: %-18s after: %-18s %s%n", x[0], x[1], x[2], x[1].equals(x[2]) ? "SAME" : "DIFFERENT");
  }
}
```

Full output:

```
B-neg-S-writes-e-fp            before: 14 a=0             after: 8 a=0              DIFFERENT
B-neg-S-reads-x                before: 14 log=7           after: 14 log=0           DIFFERENT
B-neg-e-throws                 before: threw, log=0       after: threw, log=1       DIFFERENT
B-neg-S-returns-or-throws      before: early, counter=1   after: early, counter=0   DIFFERENT
C-neg-observable-side-effect   before: skipped, counter=1 after: skipped, counter=0 DIFFERENT
C-neg-e-throws                 before: threw              after: skipped            DIFFERENT
```


# Tools used

`tools/RunAER.java` (headless driver, as compiled for the reported run):

```java
import java.io.File;
import java.nio.file.*;
import de.uka.ilkd.key.abstractexecution.refinity.model.relational.AERelationalModel;
import de.uka.ilkd.key.abstractexecution.refinity.relational.RelationalProofBundleConverter;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.Goal;

/** Headless equivalent of REFINITY's "Play": model -> proof bundle -> KeY auto mode. */
public class RunAER {
  public static void main(String[] a) throws Exception {
    Path model = Paths.get(a[0]);
    File bundle = new File(a[1]);
    AERelationalModel m = AERelationalModel.fromPath(model);
    new RelationalProofBundleConverter(m).save(bundle);
    long t0 = System.currentTimeMillis();
    KeYEnvironment<?> env = KeYEnvironment.load(bundle);
    Proof p = env.getLoadedProof();
    String ms = System.getenv("MAXSTEPS");
    if (ms != null) p.getSettings().getStrategySettings().setMaxSteps(Integer.parseInt(ms));
    env.getProofControl().startAndWaitForAutoMode(p);
    long t = System.currentTimeMillis() - t0;
    System.out.println("MODEL   " + model.getFileName());
    System.out.println("RESULT  " + (p.closed() ? "CLOSED (proved)" : "OPEN"));
    System.out.println("NODES   " + p.countNodes() + "   OPEN GOALS " + p.openGoals().size() + "   TIME " + t/1000.0 + "s");
    if (a.length > 2 && !p.closed()) {
      int i = 0;
      for (Goal g : p.openGoals()) {
        if (i++ >= 2) break;
        System.out.println("---- open goal " + i + " ----");
        String s = de.uka.ilkd.key.pp.LogicPrinter.quickPrintSequent(g.sequent(), p.getServices());
        System.out.println(s.length() > 4000 ? s.substring(0, 4000) + " ..." : s);
      }
    }
    boolean closed = p.closed();
    env.dispose();
    System.exit(closed ? 0 : 1);
  }
}
```

`tools/gen_inline.py` (the generator that wrote the nine `.aer` files, unchanged since):

```python
import sys, html, os
out = sys.argv[1]
def esc(s): return html.escape(s, quote=False)

E_IMPURE = """(/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires throwsExcE(\\value(footprintE));
    @*/
   \\abstract_expression int e)"""
E_PURE = """(/*@ assignable \\nothing;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \\abstract_expression int e)"""
S = """/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires throwsExcS(\\value(footprintS));
  @ return_behavior requires returnsS(\\value(footprintS));
  @*/
\\abstract_statement S;"""
C = """(/*@ assignable frameC;
    @ accessible footprintC;
    @ exceptional_behavior requires throwsExcC(\\value(footprintC));
    @*/
   \\abstract_expression boolean c)"""

def cons(parts):
    if not parts: return ""
    locs = [l for l in ["frameE","footprintE","frameS","footprintS","frameC","footprintC"] if any(l in q for q in parts) or l in ("frameE","footprintE")]
    parts = [f"\\disjoint(r, {l})" for l in locs] + parts
    return "/*@ ae_constraint\n  @   " + " &&\n  @   ".join(parts) + ";\n  @*/\n\n"

X_UNUSED_S = ["\\disjoint(x, frameS)", "\\disjoint(x, footprintS)"]
X_DEAD     = ["\\disjoint(x, relevant)", "\\disjoint(x, frameE)", "\\disjoint(x, footprintE)"]
NOINTERF   = ["\\disjoint(frameS, footprintE)", "\\disjoint(frameE, footprintS)", "\\disjoint(frameE, frameS)"]
MUTEX      = ["\\mutex(throwsExcE(\\value(footprintE)), throwsExcS(\\value(footprintS)), returnsS(\\value(footprintS)))"]

def model(name, p1, p2, locsets, preds, pvars):
    ls = "\n".join(f'        <locationSet funcName="{l}"><relevantOne>{0 if l=="relevant" else -1}</relevantOne><relevantTwo>{0 if l=="relevant" else -1}</relevantTwo><resultSortName>LocSet</resultSortName></locationSet>' for l in ["relevant"]+locsets)
    pr = "\n".join(f'        <predicate predName="{p}"><argSort>any</argSort></predicate>' for p in preds)
    pv = '        <programVariable typeName="int" varName="r"><relevantOne>1</relevantOne><relevantTwo>1</relevantTwo></programVariable>\n' + "\n".join(f'        <programVariable typeName="int" varName="{v}"><relevantOne>-1</relevantOne><relevantTwo>-1</relevantTwo></programVariable>' for v in pvars)
    xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<ns2:aeRelationalModel xmlns:ns2="http://www.key-project.org/abstractexecution" preCondition="" postCondition="\\result_1==\\result_2">
    <programOne>{esc(p1)}</programOne>
    <programTwo>{esc(p2)}</programTwo>
    <methodLevelContext></methodLevelContext>
    <locationSets>
{ls}
    </locationSets>
    <functions/>
    <predicates>
{pr}
    </predicates>
    <programVariables>
{pv}
    </programVariables>
</ns2:aeRelationalModel>
'''
    open(os.path.join(out, name + ".aer"), "w").write(xml)

# A: the user's exact shape, local declaration, nothing in between, NO constraints
model("A-exact",
      cons(X_DEAD) + f"x = {E_IMPURE};\nr = x * 2;",
      cons(X_DEAD) + f"r = {E_IMPURE} * 2;",
      ["frameE","footprintE"], ["throwsExcE"], ["x"])

E_NOTHROW = """(/*@ assignable frameE;
    @ accessible footprintE;
    @ exceptional_behavior requires false;
    @*/
   \\abstract_expression int e)"""
S_NORMAL = """/*@ assignable frameS;
  @ accessible footprintS;
  @ exceptional_behavior requires false;
  @ return_behavior requires false;
  @*/
\\abstract_statement S;"""

# B: general, statement S between definition and use
def B(name, cs, e, s, preds):
    k = cons(cs)
    model(name,
          k + f"x = {e};\n\n{s}\n\nr = x * 2;",
          k + f"{s}\n\nr = {e} * 2;",
          ["frameE","footprintE","frameS","footprintS"], preds, ["x"])
B("B-general",           X_UNUSED_S + X_DEAD + NOINTERF, E_NOTHROW, S_NORMAL, [])
B("B-neg-S-reads-x",     ["\\disjoint(x, frameS)"] + X_DEAD + NOINTERF, E_NOTHROW, S_NORMAL, [])
B("B-neg-S-writes-e-fp", X_UNUSED_S + X_DEAD + NOINTERF[1:], E_NOTHROW, S_NORMAL, [])
B("B-neg-e-throws",      X_UNUSED_S + X_DEAD + NOINTERF, E_IMPURE, S_NORMAL, ["throwsExcE"])
B("B-neg-S-returns-or-throws", X_UNUSED_S + X_DEAD + NOINTERF + MUTEX, E_NOTHROW.replace("exceptional_behavior requires false","exceptional_behavior requires throwsExcE(\\value(footprintE))"), S, ["throwsExcE","throwsExcS","returnsS"])

# C: use site under a condition
def Cm(name, e, cs, locs, preds):
    k = cons(cs)
    model(name,
          k + f"x = {e};\n\nif ({C}) {{\n  r = x * 2;\n}}",
          k + f"if ({C}) {{\n  r = {e} * 2;\n}}",
          locs, preds, ["x"])
CX = ["\\disjoint(x, frameC)", "\\disjoint(x, footprintC)", "\\disjoint(x, relevant)", "\\disjoint(x, frameE)", "\\disjoint(x, footprintE)",
      "\\disjoint(frameC, footprintE)", "\\disjoint(frameE, footprintC)", "\\disjoint(frameE, frameC)"]
Cm("C-conditional-unobservable-e", E_NOTHROW, CX + ["\\disjoint(frameE, relevant)"],
   ["frameE","footprintE","frameC","footprintC"], ["throwsExcC"])
Cm("C-neg-observable-side-effect", E_NOTHROW, CX,
   ["frameE","footprintE","frameC","footprintC"], ["throwsExcC"])
Cm("C-neg-e-throws", E_IMPURE, CX + ["\\disjoint(frameE, relevant)"],
   ["frameE","footprintE","frameC","footprintC"], ["throwsExcE","throwsExcC"])
print("ok")
```


# Checksums

`SHA256SUMS` (verify with `sha256sum -c SHA256SUMS` inside this folder):

```
1dbb64270f00f25d4eab29ddb77914fe63ae13e1e7917ed6336b567a608d9e20  A/A-exact/A-exact.aer
698f70e395a421e26526be728a07c95f74b84ec7c571152c36b171383e601349  A/A-exact/A-exact.zproof
d7526b1917523680144d60593bb72ddae70343121238f6d0a2cb3a96a08da73c  A/A-exact/bundle-extracted/inline-A-exact.proof
eae027f5824bcd315ca76bd7941e57c06692a64ff2a732745848e80ff77baf90  A/A-exact/bundle-extracted/src/Problem.java
85cd63d35596d751f346b61d198b63a9af525691138670be0d50c317f36d8b21  A/A-exact/result.txt
64643a515331b2271275dbe6cef40b7cda92bbd0ef50f60fd1707302812be41b  B/B-general/B-general.aer
333c2b351a6193d193306f3a6991cfaaa60a8f05ec8e220b631c13ae56c42a4c  B/B-general/B-general.zproof
010baf1acbf2ec3c5075c3ccc428568884f17d7f3be83dbb252b010d56894c95  B/B-general/bundle-extracted/inline-B-general.proof
113b777bcca38b440b53ce8e8c3c291f5b1416aff18227d7581b1d0b15c58cdb  B/B-general/bundle-extracted/src/Problem.java
b153ce0561dcdaa56cb1161297fb712fd1201fc3df16419d5c9ee7b99612ce8b  B/B-general/result.txt
bda8746509c842379d126906e78de330054d1e67728390195e520f2d4e037663  B/negative-controls/B-neg-S-reads-x/B-neg-S-reads-x.aer
e238c941a99557b9c4e67fb7f42773843cee138b70746f5d0092ebe54ba405e4  B/negative-controls/B-neg-S-reads-x/B-neg-S-reads-x.zproof
010baf1acbf2ec3c5075c3ccc428568884f17d7f3be83dbb252b010d56894c95  B/negative-controls/B-neg-S-reads-x/bundle-extracted/inline-B-neg-S-reads-x.proof
74b3a2049bbfa274639878ee5f97a8a1aa2855a6c48907e059ee60e3dd55051b  B/negative-controls/B-neg-S-reads-x/bundle-extracted/src/Problem.java
34f271cdf2b64404ff75570bf0cce321346efb273bb911b8df98fb55e1a25eeb  B/negative-controls/B-neg-S-reads-x/result.txt
8691e5d5a09eeabd70c1f93abed86bc013bcdee0239f331c1995510bf01cec1a  B/negative-controls/B-neg-S-returns-or-throws/B-neg-S-returns-or-throws.aer
84fa7a89b702dc9e7b8cc0782b50ae62d79831c1a52d783779258930b08f44d6  B/negative-controls/B-neg-S-returns-or-throws/B-neg-S-returns-or-throws.zproof
47da2c1818228e8ae11501bc1befa8ba694ada0c390bd8c30b235d47a76c1cc1  B/negative-controls/B-neg-S-returns-or-throws/bundle-extracted/inline-B-neg-S-returns-or-throws.proof
497c49aa9b16af86a601b309d2b1cc51ba9dc61bd6f68ea124481e103da64d80  B/negative-controls/B-neg-S-returns-or-throws/bundle-extracted/src/Problem.java
efa35f4240b0170c72b94ba206dba8bcf55a403511943d0685e6f9a039bc6313  B/negative-controls/B-neg-S-returns-or-throws/result.txt
89c7326ab23fc046a922edf75b3efe6bef338c321ed5d7e9005c46fe54d3f865  B/negative-controls/B-neg-S-writes-e-fp/B-neg-S-writes-e-fp.aer
22c69ff2a8e7b3d36e8b86464529d82569f40c045a62650f56952f47e965532e  B/negative-controls/B-neg-S-writes-e-fp/B-neg-S-writes-e-fp.zproof
010baf1acbf2ec3c5075c3ccc428568884f17d7f3be83dbb252b010d56894c95  B/negative-controls/B-neg-S-writes-e-fp/bundle-extracted/inline-B-neg-S-writes-e-fp.proof
7503d051ff317fa901c258ab5f75ca66bb4eed98189ab494e88707cfc05b0681  B/negative-controls/B-neg-S-writes-e-fp/bundle-extracted/src/Problem.java
30e9e13a1ee02769a77c7b0838e19b27e0608b69806d51e2a4a54dc95ccac952  B/negative-controls/B-neg-S-writes-e-fp/result.txt
f860f5577b5a29261ba3c5a937a1751ad37f15ab51fb0894c0da9f8458e68bbb  B/negative-controls/B-neg-e-throws/B-neg-e-throws.aer
44e90b4b99aa5f3e803fbe41a6a184701801ae18c5ead88d0ce6c8766511744d  B/negative-controls/B-neg-e-throws/B-neg-e-throws.zproof
0d0a35fbd7e5745155b13389025be1a053739755437c7efdcc0a76ccfbc8474f  B/negative-controls/B-neg-e-throws/bundle-extracted/inline-B-neg-e-throws.proof
1c9e2080c6f877d7a9c6e099aa6f2117dfec01664385fc1345677b2605c45f9b  B/negative-controls/B-neg-e-throws/bundle-extracted/src/Problem.java
1551be81c83880f4e6c953ed034c48290be843d4cf154b25c8b23146f8d6664d  B/negative-controls/B-neg-e-throws/result.txt
2fdb470e9d90d41689e4a531ec50a258939375107b417c64efe7b833cf7a1516  C/C-conditional-unobservable-e/C-conditional-unobservable-e.aer
f29059f8fe84efff5e253bc703a50bbf9f773c43c7ba4586c6440a01fdfbca75  C/C-conditional-unobservable-e/C-conditional-unobservable-e.zproof
bab3deb857c69b56c1882cb8ea4cda1da020ea92b697ed01da5a12a95ce73907  C/C-conditional-unobservable-e/bundle-extracted/inline-C-conditional-unobservable-e.proof
7eb34efd369c6a5008227dfb6ff46285f10adb219a8b60763d657721df09b732  C/C-conditional-unobservable-e/bundle-extracted/src/Problem.java
c969d3930658b741480f869f3de4c1cec01b47606e169030f6bc2209eaf6de6d  C/C-conditional-unobservable-e/result.txt
90e8cf1799aa0b6d21ca4e4a1ce647605dbb2d65868af9f69a677de84906849d  C/negative-controls/C-neg-e-throws/C-neg-e-throws.aer
229ee5c02fc87dcaf41a432492a844325b1a88738a1a91a4c5860b249fb134f8  C/negative-controls/C-neg-e-throws/C-neg-e-throws.zproof
747319ef156b7eb5ca7721f0f0b16543cb9e9e436b0fbe4ca3a2e10179f9170b  C/negative-controls/C-neg-e-throws/bundle-extracted/inline-C-neg-e-throws.proof
5b46a8c9cfd9c33c3546701dc7f6c7fdfa59319060b6b77262a3165f28979f10  C/negative-controls/C-neg-e-throws/bundle-extracted/src/Problem.java
4482c55ac2869dfae049c11ca73a7b39118171afd6a6227a56407652856108bb  C/negative-controls/C-neg-e-throws/result.txt
2f4d09792a649ab3c4b4983197aa7db6227f2e244780245d4cbfbd79d275b02f  C/negative-controls/C-neg-observable-side-effect/C-neg-observable-side-effect.aer
e26a399751965cba03e0cf7ab6e97619a13fe850eb07fd0d6f8df1568c978cb6  C/negative-controls/C-neg-observable-side-effect/C-neg-observable-side-effect.zproof
bab3deb857c69b56c1882cb8ea4cda1da020ea92b697ed01da5a12a95ce73907  C/negative-controls/C-neg-observable-side-effect/bundle-extracted/inline-C-neg-observable-side-effect.proof
94b2dcdb546256c75c661548fa5e546324f1dffbb909f63db8f38c6f19fbbec4  C/negative-controls/C-neg-observable-side-effect/bundle-extracted/src/Problem.java
4383cc6762886c916c75c5806b8701fa0c621a75034dd3c999167aebb89d0a5d  C/negative-controls/C-neg-observable-side-effect/result.txt
0e541aee8d06c0d40f9e99f634801bfbfa460b3b47bc3b6f2268348286d3948f  counterexamples/Cex-output.txt
44a762a1aea3c88ee3b4a2fcbd65b23c2932d74eb041e4689204f50e2aeb6bd0  counterexamples/Cex.java
92629fe326aaf3198abbcc75dd80336a4f93828289e101746719cff0edeff020  inline-results.tsv
df0e7bfcf51078dc89c5b332b065f51f0d999ae391ed435ad7ed15635d38e2c8  tools/RunAER.java
718094ea333ffa03012c85f529cedcba7e0001941a50973ab96a6c6273741abc  tools/build_readme.py
11a2bfc4908f0444dfe4fb71699b61e8f27fbf55fd3d357d9ee1d2b88092169c  tools/gen_inline.py
63f6c826924b3407d919ed057e9d4c7e759526734d3f7094b7d50dd89ae61920  tools/readme_head.md
7446653625d0f3c83e74f0ce3ff2051015bb9272b928f4a5fc71d806f5fc1d2f  tools/summ.py
```
