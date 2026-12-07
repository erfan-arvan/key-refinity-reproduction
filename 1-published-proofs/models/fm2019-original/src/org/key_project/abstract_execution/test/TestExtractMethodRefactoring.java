package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import org.junit.Test;

import de.uka.ilkd.key.proof.Goal;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.io.ProblemLoaderException;
import de.uka.ilkd.key.speclang.translation.SLTranslationException;

public class TestExtractMethodRefactoring extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/ExtractMethod/";

    @Test
    public void correctExtractMethodRefactoring() {
        final Proof proof = startProof("Extract Method",
                TEST_RESOURCES_DIR_PREFIX, "CorrectSpecified/extractMethodRefactoring.key", 8000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctExtractMethodRefactoringField() {
        final Proof proof = startProof("Extract Method (with field)",
                TEST_RESOURCES_DIR_PREFIX, "Heap/extractMethodRefactoring.key", 8000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctExtractMethodRefactoringReload() {
        final Proof proof = loadProof("Extract Method (Reload)",
                TEST_RESOURCES_DIR_PREFIX, "CorrectSpecified/extractMethodRefactoring.proof");

        assertTrue(proof.closed());
    }

    @Test
    public void incorrectExtractMethodRefactoringWithoutReturnSpec() {
        final Proof proof = startProof("Extract Method (Incorrect, missing return spec)",
                TEST_RESOURCES_DIR_PREFIX, "WithoutReturnSpec/extractMethodRefactoring.key", 8000);

        assertFalse(proof.closed());

        /* All open goals assume that Q returned: */

        for (Goal g : proof.openGoals()) {
            final String expectedAssumptionStr = "equals(returns_Q_0,TRUE)";
            final boolean antecContainsExpectedAssumption = g.sequent()
                    .antecedent().asList().stream()
                    .map(sf -> sf.formula().toString())
                    .anyMatch(str -> str.equals(expectedAssumptionStr));

            assertTrue(antecContainsExpectedAssumption);
        }
    }

    @Test
    public void incorrectExtractMethodRefactoringToPermissiveAssignable() {
        final Proof proof = startProof("Extract Method (incorrect, wrong assignable)",
                TEST_RESOURCES_DIR_PREFIX, "WrongAssignable/extractMethodRefactoring.key", 8000);

        assertFalse(proof.closed());

        /*
         * There are two open goals; those correspond to the "normal behavior"
         * branches.
         */

        assertEquals(2, proof.openGoals().size());
    }

    @Test
    public void incorrectExtractMethodRefactoringWrongAccessible() {
        try {
            @SuppressWarnings("unused")
            final Proof proof = loadProof("Extract Method (incorrect, wrong accessible)",
                    TEST_RESOURCES_DIR_PREFIX, "IncorrectAccessible/extractMethodRefactoring.key", false);
        } catch (ProblemLoaderException e) {
            assertEquals(SLTranslationException.class, e.getCause().getClass());
            assertEquals(
                    "The following locations are specified to be accessible by "
                            + "abstract program Q, but are not declared: localsP",
                    e.getMessage());
            return;
        }

        fail("Expected an exception");
    }

}
