package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertTrue;

import org.junit.Test;

import de.uka.ilkd.key.proof.Proof;

public class TestSlideStatementsRefactoring extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/SlideStatements/";

    @Test
    public void correctSlideStatementsRefactoring() {
        final Proof proof = startProof("Slide Statements",
                TEST_RESOURCES_DIR_PREFIX, "Correct/slideStatements.key", 8000);

        assertTrue(proof.closed());
    }

}
