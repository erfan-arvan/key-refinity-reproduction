// This file is part of KeY - Integrated Deductive Software Design
//
// Copyright (C) 2001-2011 Universitaet Karlsruhe (TH), Germany
//                         Universitaet Koblenz-Landau, Germany
//                         Chalmers University of Technology, Sweden
// Copyright (C) 2011-2019 Karlsruhe Institute of Technology, Germany
//                         Technical University Darmstadt, Germany
//                         Chalmers University of Technology, Sweden
//
// The KeY system is protected by the GNU General
// Public License. See LICENSE.TXT for details.
//
package org.key_project.abstract_execution.test;

import java.io.IOException;

import org.key_project.abstract_execution.test.util.TestUtils;

import de.uka.ilkd.key.control.DefaultUserInterfaceControl;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.macros.scripts.ProofScriptEngine;
import de.uka.ilkd.key.macros.scripts.ScriptException;
import de.uka.ilkd.key.parser.Location;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.io.ProblemLoaderException;
import de.uka.ilkd.key.util.Pair;

/**
 * Contains utility methods for abstract execution-based refactoring proofs.
 *
 * @author Dominic Steinhoefel
 */
public class AbstractRefactoringTest {

    /**
     * Loads the proof specified by the given path and starts the automatic
     * strategy.
     *
     * @param proofName
     *            TODO
     * @param directory
     *            The path to the directory of the proof file (has to end with
     *            "/"!).
     * @param proofFileName
     *            The name of the proof file.
     * @param steps
     *            The number of proof steps to execute automatically (note: I'm
     *            not sure whether this has an effect if there's a setting in
     *            the .key/.proof file).
     *
     * @return The loaded proof.
     */
    protected Proof startProof(String proofName, String directory,
            String proofFileName, int steps) {
        return loadProof(proofName, directory, proofFileName, true, steps);
    }

    /**
     * Loads the proof specified by the given path. Does not start the automatic
     * strategy.
     *
     * @param proofName
     *            TODO
     * @param directory
     *            The path to the directory of the proof file (has to end with
     *            "/"!).
     * @param proofFileName
     *            The name of the proof file.
     *
     * @return The loaded proof.
     */
    protected Proof loadProof(String proofName, String directory,
            String proofFileName) {
        return loadProof(proofName, directory, proofFileName, false, -1);
    }

    /**
     * Loads the proof specified by the given path. Does not start the automatic
     * strategy.
     *
     * @param proofName
     *            TODO
     * @param directory
     *            The path to the directory of the proof file (has to end with
     *            "/"!).
     * @param proofFileName
     *            The name of the proof file.
     * @param failInCaseOfError
     *            Set to true if you want an exception to be thrown in case of
     *            an error.
     *
     * @return The loaded proof.
     * @throws ProblemLoaderException
     *             if the proof could not be loaded and failInCaseOfError is
     *             false.
     */
    protected Proof loadProof(String proofName, String directory,
            String proofFileName, boolean failInCaseOfError)
            throws ProblemLoaderException {
        return loadProof(proofName, directory, proofFileName, false, -1,
                failInCaseOfError);
    }

    /**
     * Starts the proof specified by the given path.
     *
     * @param proofName
     *            TODO
     * @param directory
     *            The path to the directory of the proof file (has to end with
     *            "/"!).
     * @param proofFileName
     *            The name of the proof file.
     * @param startStrategy
     *            Set to true if you want to start the automatic strategy after
     *            loading.
     * @param steps
     *            The number of proof steps to execute automatically (note: I'm
     *            not sure whether this has an effect if there's a setting in
     *            the .key/.proof file).
     *
     * @return The loaded proof.
     */
    protected Proof loadProof(String proofName, String directory,
            String proofFileName, boolean startStrategy, int steps) {
        return loadProof(proofName, directory + proofFileName, startStrategy,
                steps);
    }

    /**
     * Starts the proof specified by the given path.
     *
     * @param proofName
     *            TODO
     * @param directory
     *            The path to the directory of the proof file (has to end with
     *            "/"!).
     * @param proofFileName
     *            The name of the proof file.
     * @param startStrategy
     *            Set to true if you want to start the automatic strategy after
     *            loading.
     * @param steps
     *            The number of proof steps to execute automatically (note: I'm
     *            not sure whether this has an effect if there's a setting in
     *            the .key/.proof file).
     * @param failInCaseOfError
     *            Set to true if you want an exception to be thrown in case of
     *            an error.
     *
     * @return The loaded proof.
     * @throws ProblemLoaderException
     *             if the proof could not be loaded and failInCaseOfError is
     *             false.
     */
    protected Proof loadProof(String proofName, String directory,
            String proofFileName, boolean startStrategy, int steps,
            boolean failInCaseOfError) throws ProblemLoaderException {
        return loadProof(proofName, directory + proofFileName, startStrategy,
                steps, failInCaseOfError);
    }

    /**
     * Starts the proof specified by the given path.
     *
     * @param proofName
     *            TODO
     * @param path
     *            The path to the proof.
     * @param startStrategy
     *            Set to true if you want to start the automatic strategy after
     *            loading.
     * @param steps
     *            The number of proof steps to execute automatically (note: I'm
     *            not sure whether this has an effect if there's a setting in
     *            the .key/.proof file).
     *
     * @return The loaded proof.
     */
    protected Proof loadProof(String proofName, String path,
            boolean startStrategy, int steps) {
        return startAndPrintStatistics(proofName, TestUtils.loadProof(path),
                startStrategy, steps);
    }

    /**
     * Starts the proof specified by the given path.
     *
     * @param proofName
     *            TODO
     * @param path
     *            The path to the proof.
     * @param startStrategy
     *            Set to true if you want to start the automatic strategy after
     *            loading.
     * @param steps
     *            The number of proof steps to execute automatically (note: I'm
     *            not sure whether this has an effect if there's a setting in
     *            the .key/.proof file).
     * @param failInCaseOfError
     *            Set to true if you want an exception to be thrown in case of
     *            an error.
     *
     * @return The loaded proof.
     * @throws ProblemLoaderException
     *             if the proof could not be loaded and failInCaseOfError is
     *             false.
     */
    protected Proof loadProof(String proofName, String path,
            boolean startStrategy, int steps, boolean failInCaseOfError)
            throws ProblemLoaderException {
        final KeYEnvironment<DefaultUserInterfaceControl> proof = TestUtils
                .loadProof(path, failInCaseOfError);
        return startAndPrintStatistics(proofName, proof, startStrategy, steps);
    }

    /**
     * Starts the automatic strategy if startStrategy is true with the given
     * number of steps. Outputs adequate statistics to the console.
     *
     * @param proofName
     *            TODO
     * @param startStrategy
     *            Set to true to start the automatic strategies.
     * @param steps
     *            The number of proof steps to take (probably overridden by
     *            settings in .key/.proof files).
     * @param proof
     *            The {@link Proof} to start.
     *
     * @return The resulting proof (note that this method is <b>not</b> pure,
     *         the given proof is the same object and also change, we only
     *         return for convenience).
     */
    private Proof startAndPrintStatistics(final String proofName,
            final KeYEnvironment<DefaultUserInterfaceControl> env,
            final boolean startStrategy, final int steps) {
        final Proof proof = env.getLoadedProof();
        final Pair<String, Location> script = env.getProofScript();

        if (script == null && startStrategy) {
            // auto mode
            env.getProofControl().startAndWaitForAutoMode(proof);
        } else if (script != null && startStrategy) {
            // ... script
            final ProofScriptEngine pse = //
                    new ProofScriptEngine(script.first, script.second);
            try {
                pse.execute(env.getUi(), proof);
            } catch (IOException | InterruptedException | ScriptException e) {
                throw new RuntimeException("Error executing proof script", e);
            }
        }

        if (proof.closed() && startStrategy) {
            System.out.printf("Closed proof \"%s\".%n" + //
                    "Nodes:          % 5d%n" + //
                    "Auto mode time: % 5d ms%n", proofName,
                    proof.getStatistics().nodes,
                    proof.getStatistics().autoModeTimeInMillis);
        }

        if (proof.closed() && !startStrategy) {
            System.out.printf("Closed proof \"%s\".%n" + //
                    "Nodes:          % 5d%n", proofName,
                    proof.getStatistics().nodes);
        }

        return proof;
    }

}
