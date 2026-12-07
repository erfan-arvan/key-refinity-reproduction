package org.key_project.abstract_execution.test;

import static org.junit.Assert.assertTrue;

import org.junit.Test;

import de.uka.ilkd.key.proof.Proof;

public class TestMoveStatementsToCallersRefactoring
        extends AbstractRefactoringTest {
    private static final String TEST_RESOURCES_DIR_PREFIX = "resources/MoveStatementsToCallers/";

    @Test
    public void correctMoveStatementsToCallersRefactoring() {
        final Proof proof = startProof("Move Statements to Callers",
                TEST_RESOURCES_DIR_PREFIX, "Correct/moveStatementsToCallers.key", 3000);

        assertTrue(proof.closed());
    }

}
