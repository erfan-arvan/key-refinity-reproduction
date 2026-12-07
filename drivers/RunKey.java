import java.io.File;
import de.uka.ilkd.key.control.*;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.macros.scripts.ProofScriptEngine;
import de.uka.ilkd.key.util.Pair;
import de.uka.ilkd.key.parser.Location;
/** Loads a KeY .key or .proof file; runs its embedded proof script if present, else auto mode (unless arg2 = "noauto"). */
public class RunKey {
  public static void main(String[] a) throws Exception {
    long t0 = System.currentTimeMillis();
    KeYEnvironment<DefaultUserInterfaceControl> env;
    try { env = KeYEnvironment.load(new File(a[0])); }
    catch (Throwable e) { System.out.println("RESULT  LOAD-FAILED  " + e.getClass().getName() + ": " + String.valueOf(e.getMessage()).replace('\n',' ')); Throwable c=e.getCause(); while(c!=null){System.out.println("CAUSE   "+c.getClass().getName()+": "+String.valueOf(c.getMessage()).replace('\n',' '));c=c.getCause();} System.exit(2); return; }
    Proof p = env.getLoadedProof();
    Pair<String, Location> s = env.getProofScript();
    String mode;
    if (a.length > 1 && a[1].equals("noauto")) mode = "replay-only";
    else if (s != null) { mode = "script"; new ProofScriptEngine(s.first, s.second).execute(env.getUi(), p); }
    else { mode = "auto"; env.getProofControl().startAndWaitForAutoMode(p); }
    System.out.println("MODE    " + mode);
    System.out.println("RESULT  " + (p.closed() ? "CLOSED (proved)" : "OPEN"));
    System.out.println("NODES   " + p.countNodes() + "   OPEN GOALS " + p.openGoals().size() + "   TIME " + (System.currentTimeMillis()-t0)/1000.0 + "s");
    env.dispose(); System.exit(p.closed() ? 0 : 1);
  }
}
