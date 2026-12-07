import java.io.*;
import java.nio.file.*;
import de.uka.ilkd.key.abstractexecution.refinity.model.relational.AERelationalModel;
import de.uka.ilkd.key.abstractexecution.refinity.relational.RelationalProofBundleConverter;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.*;
import de.uka.ilkd.key.pp.LogicPrinter;
/** Debug only: like RunAER, but writes every open goal in full to a file. */
public class DebugAER {
  public static void main(String[] a) throws Exception {
    AERelationalModel m = AERelationalModel.fromPath(Paths.get(a[0]));
    File bundle = new File(a[1]);
    new RelationalProofBundleConverter(m).save(bundle);
    KeYEnvironment<?> env = KeYEnvironment.load(bundle);
    Proof p = env.getLoadedProof();
    env.getProofControl().startAndWaitForAutoMode(p);
    try (PrintWriter w = new PrintWriter(new FileWriter(a[2]))) {
      int i = 0;
      for (Goal g : p.openGoals()) {
        w.println("==== goal " + (++i) + " (node " + g.node().serialNr() + ")");
        w.println(LogicPrinter.quickPrintSequent(g.sequent(), p.getServices()));
      }
    }
    System.out.println((p.closed() ? "CLOSED" : "OPEN") + " goals=" + p.openGoals().size());
    env.dispose();
  }
}
