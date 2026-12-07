Auxiliary Files for FM Submission "Abstract Execution"
======================================================

This bundle provides the abstract Java models for the refactorings discussed
in the paper "Abstract Execution" together with the KeY version implementing
Abstract Execution and a test suite for automatically running the refactoring
proofs.

You find the abstract Java programs modeling the refactoring techniques in
their respective subfolders of the `resources` directory. Some refactorings
come with several versions, which occasionally are not discussed in the paper
(like incorrectly specified versions). For "Extract Method", we provide a 
version which uses the heap (a class field) and not local variables in the
extracted APS. Also, we modeled a "Loop Unrolling" technique discussed in the
paper, which is not mentioned as a refactoring since it is not part of 
Fowler's book.

For running KeY or the test suite, you need a **Java JDK with version >= 1.8**
and ant. The executables "javac", "java" and "ant" have to be in your path.

Running KeY
-----------

For opening KeY, run `./startKeY.sh` on a Linux system or execute
`java -jar ./lib/KeY/KeY.jar`. You can then load the "*.key" files in the
resources directory. If the problem comes with a proof script, the proof will
start automatically. Otherwise, press the green triangle in the upper left side
of the GUI ("Play" icon) to start the proof. All problem files in directories
having a "Correct" in its name should close automatically (eventually, a "proof
closed" window pops up), those with "Incorrect" in the name should not close
and show the problematic goals (choose a goal in the "Goals" pane on the left
side).

Running the Tests
-----------------

You can run the test suite either by executing `./runTests.sh` on a Linux system
or by running

    ant clean
    ant deploy
    cd dist/   # or however this works on your OS
    java -Xmx8g -jar abstract-execution-tests.jar
  
The heap flag might not be necessary, but can help to speed up bigger proofs 
like the one of the "Split Loop" refactoring.

The test suite should pass. It also checks that the "incorrect" models cannot
be proven.

ANT Options
-----------

The project comes with an ant `build.xml` file for building. By running
`ant -p`, you are presented the targets of the ant file, which are:

    clean    Deletes all generated files and folders.
    compile  Compile all source files into the build directory.
    copy     Copy all resources into the binary directory.
    deploy   Create a JAR archive in the destination directory.
    Default target: runTests

Executing `ant <target>` executes the given target; just running `ant` deploys 
the project and starts the test suite.