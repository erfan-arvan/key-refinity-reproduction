package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertTrue;

import org.junit.Test;

import de.uka.ilkd.key.proof.Proof;

public class TestDecomposeConditionalRefactoring
        extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/DecomposeConditional/";

    @Test
    public void correctDecomposeConditionalRefactoring() {
        final Proof proof = startProof("Decompose Conditional",
                TEST_RESOURCES_DIR_PREFIX, "Correct/decomposeConditional.key", 8000);

        assertTrue(proof.closed());
    }

}
