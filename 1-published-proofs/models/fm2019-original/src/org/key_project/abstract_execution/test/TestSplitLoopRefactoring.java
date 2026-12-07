package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertTrue;

import org.junit.Test;

import de.uka.ilkd.key.proof.Proof;

public class TestSplitLoopRefactoring extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/SplitLoop/";

    @Test
    public void correctSplitLoopRefactoringSearchProof() {
        // That takes some time!
        final Proof proof = startProof("Split Loop",
                TEST_RESOURCES_DIR_PREFIX, "Correct/splitLoopRefactoring.key", 50000);

        assertTrue(proof.closed());
    }

    @Test
    public void correctSplitLoopRefactoringLoadProof() {
        final Proof proof = loadProof("Split Loop (Reload)",
                TEST_RESOURCES_DIR_PREFIX, "Correct/splitLoopRefactoring.proof.gz");

        assertTrue(proof.closed());
    }

}
