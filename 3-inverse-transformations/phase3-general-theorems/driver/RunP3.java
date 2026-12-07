import java.io.*;
import java.nio.file.*;
import java.util.zip.*;
import de.uka.ilkd.key.abstractexecution.refinity.model.relational.AERelationalModel;
import de.uka.ilkd.key.abstractexecution.refinity.relational.RelationalProofBundleConverter;
import de.uka.ilkd.key.control.KeYEnvironment;
import de.uka.ilkd.key.proof.Proof;
import de.uka.ilkd.key.proof.Goal;

/** Phase 3 driver = RunP2 plus optional POSTRULES: after the automatic strategy stops, apply the named KeY taclets
 *  (sound calculus rules of KeY, e.g. mod_axiom) at every applicable position of every open goal, then restart the
 *  automatic strategy; repeated POSTROUNDS times. No assumption is added: only existing KeY rules are applied.
 *  model.aer -> proof bundle (with Java int semantics unless INTRULES=ignoreOF) -> KeY auto mode.
 *  args: model.aer out.zproof [goalsDumpFile] */
public class RunP3 {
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
    String pr = System.getenv("POSTRULES");
    int rounds = Integer.parseInt(System.getenv().getOrDefault("POSTROUNDS", "4"));
    int applied = 0;
    for (int r = 0; pr != null && r < rounds && !p.closed(); r++) {
      int before = applied;
      for (Goal g : p.openGoals()) applied += saturate(p, g, java.util.Arrays.asList(pr.split(",")));
      if (applied == before) break;
      env.getProofControl().startAndWaitForAutoMode(p);
    }
    if (pr != null) System.out.println("POSTRULES " + pr + " applied " + applied);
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

  /** apply the given taclets at every position where they are applicable (fresh search after each application) */
  static int saturate(Proof p, Goal g0, java.util.List<String> rules) {
    de.uka.ilkd.key.java.Services sv = p.getServices();
    int n = 0;
    org.key_project.util.collection.ImmutableList<Goal> work = org.key_project.util.collection.ImmutableSLList.<Goal>nil().prepend(g0);
    while (!work.isEmpty() && n < 2000) {
      Goal g = work.head(); work = work.tail();
      if (g.node().isClosed()) continue;
      de.uka.ilkd.key.rule.TacletApp app = find(g, sv, rules);
      if (app == null) continue;
      work = work.prepend(g.apply(app)); n++;
    }
    return n;
  }
  static de.uka.ilkd.key.rule.TacletApp find(Goal g, de.uka.ilkd.key.java.Services sv, java.util.List<String> rules) {
    for (boolean ante : new boolean[] {true, false})
      for (de.uka.ilkd.key.logic.SequentFormula sf : ante ? g.sequent().antecedent() : g.sequent().succedent()) {
        de.uka.ilkd.key.rule.TacletApp a = walk(g, sv, rules, new de.uka.ilkd.key.logic.PosInOccurrence(sf, de.uka.ilkd.key.logic.PosInTerm.getTopLevel(), ante));
        if (a != null) return a;
      }
    return null;
  }
  static de.uka.ilkd.key.rule.TacletApp walk(Goal g, de.uka.ilkd.key.java.Services sv, java.util.List<String> rules, de.uka.ilkd.key.logic.PosInOccurrence pio) {
    de.uka.ilkd.key.logic.Term t = pio.subTerm();
    String op = t.op().name().toString();
    if (op.equals("mod") || op.equals("jmod") || op.equals("moduloInt") || op.equals("div") || op.equals("jdiv")) {
      for (de.uka.ilkd.key.rule.TacletApp a : g.ruleAppIndex().getTacletAppAt(de.uka.ilkd.key.proof.rulefilter.TacletFilter.TRUE, pio, sv)) {
        if (!rules.contains(a.taclet().name().toString())) continue;
        de.uka.ilkd.key.rule.TacletApp b = a.tryToInstantiate(g, sv);
        if (b != null && b.complete()) return b;
      }
    }
    for (int i = 0; i < t.arity(); i++) {
      de.uka.ilkd.key.rule.TacletApp a = walk(g, sv, rules, pio.down(i));
      if (a != null) return a;
    }
    return null;
  }
}
