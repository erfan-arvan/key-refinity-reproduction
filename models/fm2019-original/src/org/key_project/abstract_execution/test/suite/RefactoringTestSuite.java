package org.key_project.abstract_execution.test.suite;

import org.junit.runner.RunWith;
import org.junit.runners.Suite;
import org.key_project.abstract_execution.test.TestConsolidateDuplicateConditionalFragmentsRefactoring;
import org.key_project.abstract_execution.test.TestDecomposeConditionalRefactoring;
import org.key_project.abstract_execution.test.TestExtractMethodRefactoring;
import org.key_project.abstract_execution.test.TestMoveStatementsToCallersRefactoring;
import org.key_project.abstract_execution.test.TestRemoveControlFlagRefactoring;
import org.key_project.abstract_execution.test.TestReplaceExceptionWithTestRefactoring;
import org.key_project.abstract_execution.test.TestSlideStatementsRefactoring;
import org.key_project.abstract_execution.test.TestSplitLoopRefactoring;

@RunWith(Suite.class)
@Suite.SuiteClasses({ //
        TestConsolidateDuplicateConditionalFragmentsRefactoring.class, //
        TestExtractMethodRefactoring.class, //
        TestDecomposeConditionalRefactoring.class, //
        TestReplaceExceptionWithTestRefactoring.class, //
        TestSlideStatementsRefactoring.class, //
        TestMoveStatementsToCallersRefactoring.class, //
        TestRemoveControlFlagRefactoring.class, //
        TestSplitLoopRefactoring.class, //
})

public class RefactoringTestSuite {

}
