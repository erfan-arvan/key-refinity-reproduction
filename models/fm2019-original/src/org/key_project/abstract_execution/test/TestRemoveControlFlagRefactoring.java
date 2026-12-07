package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertTrue;

import org.junit.Test;

import de.uka.ilkd.key.proof.Proof;

public class TestRemoveControlFlagRefactoring extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/RemoveControlFlag/";

    @Test
    public void correctRemoveControlFlagRefactoringSearchProof() {
        // That takes some time!
        final Proof proof = startProof(
                "Remove Control Flag (Manuall Unrolling)",
                TEST_RESOURCES_DIR_PREFIX, "Correct/removeControlFlag.key",
                50000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctRemoveControlFlagRefactoringLoadProof() {
        final Proof proof = loadProof(
                "Remove Control Flag (Manuall Unrolling, Reload)",
                TEST_RESOURCES_DIR_PREFIX, "Correct/removeControlFlag.proof");

        assertTrue(proof.closed());
    }

    @Test
    public void correctRemoveControlFlagWithUnrollingInvRuleRefactoringSearchProof() {
        // That takes some time!
        final Proof proof = startProof(
                "Remove Control Flag (Unrolling Inv Rule)",
                TEST_RESOURCES_DIR_PREFIX,
                "CorrectWithUnrollingInvRule/removeControlFlag.key", 50000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctRemoveControlFlagWithUnrollingInvRuleRefactoringLoadProof() {
        final Proof proof = loadProof(
                "Remove Control Flag (Unrolling Inv Rule, reload)",
                TEST_RESOURCES_DIR_PREFIX,
                "CorrectWithUnrollingInvRule/removeControlFlag.proof");

        assertTrue(proof.closed());
    }

}
