/** Counterexamples for the conditional-hole negatives N12 and N13 (hole under a false guard g inside U). */
public class Cex3 {
  static int a, counter, log, res;
  static void reset() { a = 3; counter = 0; log = 0; res = 0; }
  static int next() { return ++counter; }       // e writes counter (not itself observed)
  static int div() { return 10 / a; }           // e throws when a == 0
  static String st() { return "res=" + res + " log=" + log; }   // counter not observed (e's frame unobservable)

  // N12: rest of U (Upost) reads e's side effect; guard false
  static String n12()  { reset(); int x = next(); boolean g = false; if (g) res = x * 2; log = counter; return st(); }
  static String n12i() { reset();                 boolean g = false; if (g) res = next() * 2; log = counter; return st(); }
  // N13: e may throw; guard false
  static String n13()  { reset(); a = 0; try { int x = div(); boolean g = false; if (g) res = x * 2; } catch (ArithmeticException ex) { return "threw, " + st(); } return st(); }
  static String n13i() { reset(); a = 0; try {                boolean g = false; if (g) res = div() * 2; } catch (ArithmeticException ex) { return "threw, " + st(); } return st(); }

  public static void main(String[] args) {
    String[][] r = { {"N12-cond-Upost-reads-e-effects", n12(), n12i()}, {"N13-cond-e-may-throw", n13(), n13i()} };
    for (String[] q : r)
      System.out.printf("%-30s %s%n%-30s   before: %s%n%-30s   after:  %s%n", q[0], q[1].equals(q[2]) ? "SAME" : "DIFFERENT", "", q[1], "", q[2]);
  }
}
