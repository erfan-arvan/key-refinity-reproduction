import java.io.File;
import java.nio.file.*;
import de.uka.ilkd.key.abstractexecution.refinity.model.relational.AERelationalModel;
import de.uka.ilkd.key.abstractexecution.refinity.relational.RelationalProofBundleConverter;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.Goal;

/** Headless equivalent of REFINITY's "Play": model -> proof bundle -> KeY auto mode. */
public class RunAER {
  public static void main(String[] a) throws Exception {
    Path model = Paths.get(a[0]);
    File bundle = new File(a[1]);
    AERelationalModel m = AERelationalModel.fromPath(model);
    new RelationalProofBundleConverter(m).save(bundle);
    long t0 = System.currentTimeMillis();
    KeYEnvironment<?> env = KeYEnvironment.load(bundle);
    Proof p = env.getLoadedProof();
    String ms = System.getenv("MAXSTEPS");
    if (ms != null) p.getSettings().getStrategySettings().setMaxSteps(Integer.parseInt(ms));
    env.getProofControl().startAndWaitForAutoMode(p);
    long t = System.currentTimeMillis() - t0;
    System.out.println("MODEL   " + model.getFileName());
    System.out.println("RESULT  " + (p.closed() ? "CLOSED (proved)" : "OPEN"));
    System.out.println("NODES   " + p.countNodes() + "   OPEN GOALS " + p.openGoals().size() + "   TIME " + t/1000.0 + "s");
    if (a.length > 2 && !p.closed()) {
      int i = 0;
      for (Goal g : p.openGoals()) {
        if (i++ >= 2) break;
        System.out.println("---- open goal " + i + " ----");
        String s = de.uka.ilkd.key.pp.LogicPrinter.quickPrintSequent(g.sequent(), p.getServices());
        System.out.println(s.length() > 4000 ? s.substring(0, 4000) + " ..." : s);
      }
    }
    boolean closed = p.closed();
    env.dispose();
    System.exit(closed ? 0 : 1);
  }
}
