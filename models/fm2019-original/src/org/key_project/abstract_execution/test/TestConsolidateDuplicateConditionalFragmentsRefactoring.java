package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;
import org.key_project.util.collection.ImmutableList;

import de.uka.ilkd.key.java.Services;
import de.uka.ilkd.key.logic.SequentFormula;
import de.uka.ilkd.key.pp.LogicPrinter;
import de.uka.ilkd.key.proof.Goal;
import de.uka.ilkd.key.proof.Proof;

public class TestConsolidateDuplicateConditionalFragmentsRefactoring
        extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/ConsolidateDuplicateConditionalFragments/";

    @Test
    public void correctConsolidateDuplicateConditionalFragmentsRefactoring() {
        final Proof proof = startProof(
                "Consolidate Duplicate Conditional Fragments (Postfix)",
                TEST_RESOURCES_DIR_PREFIX,
                "ExtractPostfix/consolidateDuplicateConditionalFragmentsPostfix.key",
                2000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctConsolidateDuplicateConditionalFragmentsRefactoringTryCatchFinallyVariant() {
        final Proof proof = startProof(
                "Consolidate Duplicate Conditional Fragments (Try Catch Postfix)",
                TEST_RESOURCES_DIR_PREFIX,
                "ExtractPostfixFromTryCatchCorrect/consolidateDuplicateConditionalFragments.key",
                3000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctConsolidateDuplicateConditionalFragmentsRefactoringTryCatchNoFinallyVariant() {
        final Proof proof = startProof(
                "Consolidate Duplicate Conditional Fragments (Try Catch Postfix, no finally)",
                TEST_RESOURCES_DIR_PREFIX,
                "ExtractPostfixFromTryCatchNoFinallyCorrect/consolidateDuplicateConditionalFragments.key",
                3000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctConsolidateDuplicateConditionalFragmentsRefactoringPrefixVariant() {
        final Proof proof = startProof(
                "Consolidate Duplicate Conditional Fragments (Prefix)",
                TEST_RESOURCES_DIR_PREFIX,
                "ExtractPrefixCorrect/consolidateDuplicateConditionalFragmentsPrefixCorrect.key",
                2000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctConsolidateDuplicateConditionalFragmentsAsSlideStatements() {
        final Proof proof = startProof(
                "Consolidate Duplicate Conditional Fragments (complex abstract expression)",
                TEST_RESOURCES_DIR_PREFIX,
                "ExtractPrefixAsSlideStatementsCorrect/consolidateDuplicateConditionalFragments.key",
                4000);

        assertTrue(proof.closed());
    }

    @Test
    public void incorrectConsolidateDuplicateConditionalFragmentsRefactoringPrefixVariantUnspecified() {
        final Proof proof = startProof(
                "Consolidate Duplicate Conditional Fragments (Prefix, incorrect)",
                TEST_RESOURCES_DIR_PREFIX,
                "ExtractPrefixIncorrect/consolidateDuplicateConditionalFragmentsPrefixIncorrect.key",
                2000);

        assertFalse(proof.closed());

        final Services services = proof.getServices();

        /*
         * All open goals contain an antecedent formula "b = TRUE" and a
         * succedent formula "{U_P(allLocs:=allLocs)}(b = TRUE)" or vice versa,
         * and can therefore be closed with a more precise specification of
         * accessible variables.
         */

        for (Goal g : proof.openGoals()) {
            final ImmutableList<SequentFormula> antecedentFormulas = //
                    g.sequent().antecedent().asList();
            final ImmutableList<SequentFormula> succedentFormulas = //
                    g.sequent().succedent().asList();

            final boolean antecContainsAtomWOUpd = antecedentFormulas.stream()
                    .map(SequentFormula::formula)
                    .map(t -> LogicPrinter.quickPrintTerm(t, services))
                    .map(String::trim).anyMatch(str -> str.equals("_b = TRUE"));
            // {b:=TRUE}{U_P(allLocs:=allLocs)<<AE("abstract_programP;")>>}(b=TRUE)
            final boolean succContainsAtomWUpd = succedentFormulas.stream()
                    .map(SequentFormula::formula)
                    .map(t -> LogicPrinter.quickPrintTerm(t, services))
                    .map(TestConsolidateDuplicateConditionalFragmentsRefactoring::formatTermString)
                    .anyMatch(str -> str.equals(
                            "{b:=TRUE}{U_P(allLocs:=allLocs)}(b=TRUE)"));
            final boolean succContainsAtomWOUpd = succedentFormulas.stream()
                    .map(SequentFormula::formula)
                    .map(t -> LogicPrinter.quickPrintTerm(t, services))
                    .map(String::trim).anyMatch(str -> str.equals("_b = TRUE"));
            final boolean antecContainsAtomWUpd = antecedentFormulas.stream()
                    .map(SequentFormula::formula)
                    .map(t -> LogicPrinter.quickPrintTerm(t, services))
                    .map(TestConsolidateDuplicateConditionalFragmentsRefactoring::formatTermString)
                    .anyMatch(str -> str.equals(
                            "{b:=FALSE}{U_P(allLocs:=allLocs)}(b=TRUE)"));

            assertTrue((antecContainsAtomWOUpd && succContainsAtomWUpd)
                    || (succContainsAtomWOUpd && antecContainsAtomWUpd));
        }
    }

    private static String formatTermString(String str) {
        return str //
                .replace("\n", "") //
                .replaceAll("<<[^>]+>>", "") //
                .replace(" ", "");
    }
}