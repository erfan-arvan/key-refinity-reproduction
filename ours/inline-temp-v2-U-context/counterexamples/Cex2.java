/**
 * Concrete counterexamples for the negative controls of the U-context Inline Temp experiment.
 * Shape:  before: x = e; Mid; U[x]      after: Mid; U[e]
 * Each pair instantiates e, Mid (= S; Upre) and the context U with concrete code
 * that violates exactly the dropped assumption. "x" is a field so that the after-version
 * compiles when an extra occurrence of x is left behind (its value is then stale).
 */
public class Cex2 {
  static int a, b, x, counter, log, res;
  static void reset() { a = 3; b = 4; x = 0; counter = 0; log = 0; res = 0; }
  static int next() { return ++counter; }       // e with a side effect on counter
  static int div() { return 10 / a; }           // e that throws when a == 0
  static String st() { return "res=" + res + " log=" + log + " counter=" + counter + " a=" + a; }  // x excluded: dead, not observable

  // N1: x is live after U (read after the context)
  static String n1()  { reset(); x = a + b; res = x * 2; log = x; return st(); }
  static String n1i() { reset();            res = (a + b) * 2; log = x; return st(); }
  // N2: Upost reads x (second occurrence after the hole): U[.] = res = [.] + x
  static String n2()  { reset(); x = a + b; res = x + x; return st(); }
  static String n2i() { reset();            res = (a + b) + x; return st(); }
  // N3: Mid writes x before the hole
  static String n3()  { reset(); x = a + b; x = 100; res = x * 2; return st(); }
  static String n3i() { reset();            x = 100; res = (a + b) * 2; return st(); }
  // N4: Mid reads x (an occurrence before the hole)
  static String n4()  { reset(); x = a + b; log = x; res = x * 2; return st(); }
  static String n4i() { reset();            log = x; res = (a + b) * 2; return st(); }
  // N5: Mid writes e's footprint
  static String n5()  { reset(); x = a + b; a = 0; res = x * 2; return st(); }
  static String n5i() { reset();            a = 0; res = (a + b) * 2; return st(); }
  // N6: e writes Mid's footprint
  static String n6()  { reset(); x = next(); log = counter; res = x * 2; return st(); }
  static String n6i() { reset();             log = counter; res = next() * 2; return st(); }
  // N7: e and Mid write the same location
  static String n7()  { reset(); x = next(); counter = 10; res = x * 2; return st(); }
  static String n7i() { reset();             counter = 10; res = next() * 2; return st(); }
  // N8: e may throw (Mid has a visible effect)
  static String n8()  { reset(); a = 0; try { x = div(); log = 1; res = x * 2; } catch (ArithmeticException ex) { return "threw, " + st(); } return st(); }
  static String n8i() { reset(); a = 0; try {            log = 1; res = div() * 2; } catch (ArithmeticException ex) { return "threw, " + st(); } return st(); }
  // N9: Mid may complete abruptly (early return), e has a side effect
  static String n9()  { reset(); x = next(); if (true) return "returned, " + st(); res = x * 2; return st(); }
  static String n9i() { reset();             if (true) return "returned, " + st(); res = next() * 2; return st(); }
  // N10: hole under a guard in U, e has an observable side effect, guard false
  static String n10()  { reset(); x = next(); boolean g = false; if (g) res = x * 2; return st(); }
  static String n10i() { reset();             boolean g = false; if (g) res = next() * 2; return st(); }
  // N11: e may throw AND Mid may return early (no case split)
  static String n11()  { reset(); a = 0; try { x = div(); if (true) return "returned, " + st(); res = x * 2; } catch (ArithmeticException ex) { return "threw, " + st(); } return st(); }
  static String n11i() { reset(); a = 0; try {            if (true) return "returned, " + st(); res = div() * 2; } catch (ArithmeticException ex) { return "threw, " + st(); } return st(); }

  public static void main(String[] args) {
    String[][] r = {
      {"N1-x-live-after-U", n1(), n1i()}, {"N2-Upost-reads-x", n2(), n2i()},
      {"N3-Mid-writes-x", n3(), n3i()}, {"N4-Mid-reads-x", n4(), n4i()},
      {"N5-Mid-writes-e-footprint", n5(), n5i()}, {"N6-e-writes-Mid-footprint", n6(), n6i()},
      {"N7-e-Mid-write-write", n7(), n7i()}, {"N8-e-may-throw", n8(), n8i()},
      {"N9-Mid-may-complete-abruptly", n9(), n9i()}, {"N10-cond-observable-e", n10(), n10i()},
      {"N11-weak-without-case-split", n11(), n11i()} };
    for (String[] q : r)
      System.out.printf("%-30s %s%n%-30s   before: %s%n%-30s   after:  %s%n", q[0], q[1].equals(q[2]) ? "SAME" : "DIFFERENT", "", q[1], "", q[2]);
  }
}
