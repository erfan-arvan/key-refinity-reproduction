package org.key_project.abstract_execution.test.util;

import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.File;

import de.uka.ilkd.key.control.DefaultUserInterfaceControl;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.init.JavaProfile;
import de.uka.ilkd.key.proof.io.ProblemLoaderException;
import de.uka.ilkd.key.util.ProofStarter;

public class TestUtils {
    /**
     * Runs the automatic JavaDL strategy on the given proof.
     *
     * @param proof
     *            Proof to prove automatically.
     */
    public static void startAutomaticStrategy(final Proof proof) {
        ProofStarter starter = new ProofStarter(false);
        starter.init(proof);
        starter.start();
    }

    /**
     * Runs the automatic JavaDL strategy on the given proof.
     *
     * @param proof
     *            Proof to prove automatically.
     * @param maxRuleApps
     *            Maximal number of rule applications.
     */
    public static void startAutomaticStrategy(final Proof proof,
            final int maxRuleApps) {
        ProofStarter starter = new ProofStarter(false);
        starter.setMaxRuleApplications(maxRuleApps);
        starter.init(proof);
        starter.start();
    }

    /**
     * Loads the given proof file. Checks if the proof file exists and the proof
     * is not null, and fails if the proof could not be loaded.
     *
     * @param path
     *            The path to the proof file to load.
     *
     * @return The loaded proof.
     */
    public static KeYEnvironment<DefaultUserInterfaceControl> loadProof(
            String path) {
        try {
            return loadProof(path, true);
        } catch (ProblemLoaderException e) {
            /*
             * This is not possible, since the failInCaseOfError flag is set to
             * true, therefore the calling test will fail and the exception is
             * not thrown.
             */
            return null;
        }
    }

    /**
     * Loads the given proof file. Checks if the proof file exists and the proof
     * is not null, and fails if the proof could not be loaded.
     *
     * @param directory
     *            The test directory.
     * @param proofFileName
     *            The file name of the proof file to load.
     *
     * @return The loaded proof.
     */
    public static KeYEnvironment<DefaultUserInterfaceControl> loadProof(
            String directory, String proofFileName) {
        return loadProof(directory + proofFileName);
    }

    /**
     * Loads the given proof file. Checks if the proof file exists and the proof
     * is not null. Fails if the proof could not be loaded and failInCaseOfError
     * is true, otherwise, potential exceptions are forwarded.
     *
     * @param path
     *            The path to the proof file to load.
     *
     * @return The loaded proof.
     * @throws ProblemLoaderException
     *             if the proof could not be loaded and failInCaseOfError is
     *             false.
     */
    public static KeYEnvironment<DefaultUserInterfaceControl> loadProof(
            String path, boolean failInCaseOfError)
            throws ProblemLoaderException {
        File proofFile = new File(path);
        assertTrue(proofFile.exists());

        try {
            KeYEnvironment<DefaultUserInterfaceControl> environment = KeYEnvironment
                    .load(JavaProfile.getDefaultInstance(), proofFile, null,
                            null, null, true);
            assertNotNull(environment.getLoadedProof());

            return environment;
        } catch (ProblemLoaderException e) {
            if (failInCaseOfError) {
                e.printStackTrace();
                fail("Proof could not be loaded:\n" + e.getMessage());
                return null;
            } else {
                throw e;
            }
        }
    }

    /**
     * Loads the given proof file. Checks if the proof file exists and the proof
     * is not null. Fails if the proof could not be loaded and failInCaseOfError
     * is true, otherwise, potential exceptions are forwarded.
     *
     * @param directory
     *            The test directory.
     * @param proofFileName
     *            The file name of the proof file to load.
     *
     * @return The loaded proof.
     * @throws ProblemLoaderException
     *             if the proof could not be loaded and failInCaseOfError is
     *             false.
     */
    public static KeYEnvironment<DefaultUserInterfaceControl> loadProof(
            String directory, String proofFileName, boolean failInCaseOfError)
            throws ProblemLoaderException {
        return loadProof(directory + proofFileName, failInCaseOfError);
    }
}
