import java.io.*;
import java.nio.file.*;
import java.util.zip.*;
import de.uka.ilkd.key.abstractexecution.refinity.model.relational.AERelationalModel;
import de.uka.ilkd.key.abstractexecution.refinity.relational.RelationalProofBundleConverter;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.Goal;

/** model.aer -> proof bundle (with Java int semantics unless INTRULES=ignoreOF) -> KeY auto mode.
 *  args: model.aer out.zproof [goalsDumpFile] */
public class RunP2 {
  public static void main(String[] a) throws Exception {
    Path model = Paths.get(a[0]);
    File bundle = new File(a[1]);
    File rawDir = java.nio.file.Files.createTempDirectory(Paths.get(System.getProperty("user.dir")), "raw").toFile();
    File raw = new File(rawDir, bundle.getName());
    new RelationalProofBundleConverter(AERelationalModel.fromPath(model)).save(raw);
    String ir = System.getenv().getOrDefault("INTRULES", "java");
    String target = ir.equals("java") ? "intRules-intRules\\\\:javaSemantics" : ir.equals("checkOF") ? "intRules-intRules\\\\:arithmeticSemanticsCheckingOF" : "intRules-intRules\\\\:arithmeticSemanticsIgnoringOF";
    int replaced = 0;
    try (ZipInputStream in = new ZipInputStream(new FileInputStream(raw));
         ZipOutputStream out = new ZipOutputStream(new FileOutputStream(bundle))) {
      ZipEntry e;
      while ((e = in.getNextEntry()) != null) {
        byte[] b = in.readAllBytes();
        if (e.getName().endsWith(".proof")) {
          String s = new String(b, "UTF-8");
          String s2 = s.replace("intRules-intRules\\\\:arithmeticSemanticsIgnoringOF", target);
          if (!s2.equals(s) || s.contains(target)) replaced++;
          b = s2.getBytes("UTF-8");
        }
        out.putNextEntry(new ZipEntry(e.getName())); out.write(b); out.closeEntry();
      }
    }
    raw.delete(); rawDir.delete();
    if (replaced != 1) throw new RuntimeException("intRules setting not found/replaced");
    long t0 = System.currentTimeMillis();
    KeYEnvironment<?> env = KeYEnvironment.load(bundle);
    Proof p = env.getLoadedProof();
    String chosen = p.getSettings().getChoiceSettings().getDefaultChoices().get("intRules");
    String ms = System.getenv("MAXSTEPS");
    if (ms != null) p.getSettings().getStrategySettings().setMaxSteps(Integer.parseInt(ms));
    String ar = System.getenv("ARITH");
    if (ar != null) {
      de.uka.ilkd.key.strategy.StrategyProperties sp = p.getSettings().getStrategySettings().getActiveStrategyProperties();
      sp.setProperty(de.uka.ilkd.key.strategy.StrategyProperties.NON_LIN_ARITH_OPTIONS_KEY,
          ar.equals("defops") ? de.uka.ilkd.key.strategy.StrategyProperties.NON_LIN_ARITH_DEF_OPS
                              : de.uka.ilkd.key.strategy.StrategyProperties.NON_LIN_ARITH_COMPLETION);
      p.getSettings().getStrategySettings().setActiveStrategyProperties(sp);
      p.setActiveStrategy(p.getServices().getProfile().getDefaultStrategyFactory().create(p, sp));
      System.out.println("ARITH   " + ar);
    }
    env.getProofControl().startAndWaitForAutoMode(p);
    long t = System.currentTimeMillis() - t0;
    boolean closed = p.closed();
    System.out.println("MODEL   " + model.getFileName());
    System.out.println("INTRULES " + chosen);
    System.out.println("RESULT  " + (closed ? "CLOSED (proved)" : "OPEN"));
    System.out.println("NODES   " + p.countNodes() + "   OPEN GOALS " + p.openGoals().size() + "   TIME " + t/1000.0 + "s");
    if (a.length > 2 && !closed) {
      try (PrintWriter w = new PrintWriter(a[2])) {
        int i = 0;
        for (Goal g : p.openGoals()) {
          if (i++ >= 6) break;
          w.println("---- open goal " + i + " ----");
          w.println(de.uka.ilkd.key.pp.LogicPrinter.quickPrintSequent(g.sequent(), p.getServices()));
        }
      }
    }
    env.dispose();
    System.exit(closed ? 0 : 1);
  }
}
