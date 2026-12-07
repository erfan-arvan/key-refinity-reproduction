import java.io.File;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.Proof;
/** Loads a saved proof (.proof/.zproof), which replays every recorded step, and reports whether it is closed. */
public class Replay {
  public static void main(String[] a) throws Exception {
    long t0 = System.currentTimeMillis();
    KeYEnvironment<?> env = KeYEnvironment.load(new File(a[0]));
    Proof p = env.getLoadedProof();
    boolean closed = p.closed();
    System.out.println("REPLAY  " + (closed ? "CLOSED (proved)" : "OPEN") + "   NODES " + p.countNodes()
        + "   OPEN GOALS " + p.openGoals().size() + "   TIME " + (System.currentTimeMillis() - t0) / 1000.0 + "s");
    env.dispose();
    System.exit(closed ? 0 : 1);
  }
}
