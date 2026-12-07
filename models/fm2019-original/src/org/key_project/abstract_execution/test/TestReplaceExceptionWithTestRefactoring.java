package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import de.uka.ilkd.key.proof.Proof;

public class TestReplaceExceptionWithTestRefactoring
        extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/ReplaceExceptionWithTest/";

    @Test
    public void correctReplaceExceptionWithTestRollbackForSinglePVRefactoring() {
        final Proof proof = startProof("Replace Exception with Test (Single Variable Rollback)",
                TEST_RESOURCES_DIR_PREFIX,
                "CorrectRollbackForSinglePV/replaceExceptionWithTest.key", 5000);
        assertTrue(proof.closed());
    }

    @Test
    public void correctReplaceExceptionWithTestRollbackForSkolemLocsetRefactoring() {
        final Proof proof = startProof("Replace Exception with Test (Skolem Locset Rollback)",
                TEST_RESOURCES_DIR_PREFIX,
                "CorrectRollbackForSkolemLocset/replaceExceptionWithTest.key", 21000);
        assertTrue(proof.closed());
    }

    @Test
    public void incorrectReplaceExceptionWithTestRefactoringMissingRollback() {
        final Proof proof = startProof("Replace Exception with Test (incorrect, without rollback)",
                TEST_RESOURCES_DIR_PREFIX, "IncorrectMissingRollback/replaceExceptionWithTest.key", 21000);

        assertFalse(proof.closed());
        assertEquals(2, proof.openGoals().size());
    }

}
