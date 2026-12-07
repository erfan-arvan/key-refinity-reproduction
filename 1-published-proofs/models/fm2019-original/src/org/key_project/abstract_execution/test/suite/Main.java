package org.key_project.abstract_execution.test.suite;

import org.junit.internal.TextListener;
import org.junit.runner.JUnitCore;
import org.junit.runner.Result;

public class Main {
    private static final Class<?>[] TEST_CLASSES = { //
            RefactoringTestSuite.class,//
    };

    public static void main(String[] args) {
        JUnitCore junit = new JUnitCore();
        junit.addListener(new TextListener(System.out));

        System.out.println("Running tests.");

        Result result = junit.run(TEST_CLASSES);

        if (result.wasSuccessful()) {
            System.out.println("All tests passed.");
        }
        else {
            System.err.println("Failure.");
        }
    }

}
