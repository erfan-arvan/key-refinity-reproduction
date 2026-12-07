import java.io.File;
import java.util.*;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.java.abstraction.KeYJavaType;
import de.uka.ilkd.key.logic.op.IObserverFunction;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.init.ProofInputException;
import de.uka.ilkd.key.settings.ChoiceSettings;
import de.uka.ilkd.key.settings.ProofSettings;
import de.uka.ilkd.key.speclang.Contract;

/** Proves every JML contract of the classes in a directory with KeY's automatic strategy, Java int semantics
 *  (INTRULES=java default). args: dir  (prints one RESULT line per contract) */
public class RunJML {
  public static void main(String[] a) throws Exception {
    String ir = System.getenv().getOrDefault("INTRULES", "java");
    String target = ir.equals("java") ? "intRules:javaSemantics" : ir.equals("checkOF") ? "intRules:arithmeticSemanticsCheckingOF" : "intRules:arithmeticSemanticsIgnoringOF";
    ChoiceSettings cs = ProofSettings.DEFAULT_SETTINGS.getChoiceSettings();
    HashMap<String, String> m = new HashMap<>(cs.getDefaultChoices()); m.put("intRules", target); cs.setDefaultChoices(m);
    KeYEnvironment<?> env = KeYEnvironment.load(new File(a[0]), null, null, null);
    boolean all = true;
    for (KeYJavaType t : env.getJavaInfo().getAllKeYJavaTypes()) {
      if (!(t.getJavaType() instanceof de.uka.ilkd.key.java.declaration.ClassDeclaration)) continue;
      if (((de.uka.ilkd.key.java.declaration.ClassDeclaration) t.getJavaType()).isLibraryClass()) continue;
      for (IObserverFunction f : env.getSpecificationRepository().getContractTargets(t)) {
        for (Contract c : env.getSpecificationRepository().getContracts(t, f)) {
          Proof p = env.createProof(c.createProofObl(env.getInitConfig(), c));
          String ms = System.getenv("MAXSTEPS");
          if (ms != null) p.getSettings().getStrategySettings().setMaxSteps(Integer.parseInt(ms));
          long t0 = System.currentTimeMillis();
          env.getProofControl().startAndWaitForAutoMode(p);
          String chosen = p.getSettings().getChoiceSettings().getDefaultChoices().get("intRules");
          System.out.println("CONTRACT " + c.getName().replace('\n', ' ') + "\tINTRULES " + chosen + "\tRESULT " + (p.closed() ? "CLOSED (proved)" : "OPEN") + "\tNODES " + p.countNodes() + "\tOPEN GOALS " + p.openGoals().size() + "\tTIME " + (System.currentTimeMillis() - t0) / 1000.0 + "s");
          all &= p.closed();
          p.dispose();
        }
      }
    }
    env.dispose();
    System.exit(all ? 0 : 1);
  }
}
