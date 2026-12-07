/** Concrete counterexamples for each unproved Inline Temp variant: before vs after must differ. */
public class Cex {
  static int a, b, counter, log;
  static void reset() { a = 3; b = 4; counter = 0; log = 0; }
  static int next() { return ++counter; }               // e with an observable side effect
  static int div() { return 10 / a; }                   // e that can throw

  // B-neg-S-writes-e-fp: S writes what e reads
  static String b1() { reset(); int x = a + b; a = 0; return (x * 2) + " a=" + a; }
  static String b1i() { reset(); a = 0; return ((a + b) * 2) + " a=" + a; }
  // B-neg-S-reads-x: S reads x (a second use of x)
  static String b2() { reset(); int x = a + b; log = x; return (x * 2) + " log=" + log; }
  static String b2i() { reset(); int x = 0; log = x; return ((a + b) * 2) + " log=" + log; } // after inlining, S reads a stale/unassigned x
  // B-neg-e-throws: e throws; S has already run in the refactored version
  static String b3() { reset(); a = 0; try { int x = div(); log = 1; return "" + (x * 2); } catch (ArithmeticException ex) { return "threw, log=" + log; } }
  static String b3i() { reset(); a = 0; try { log = 1; return "" + (div() * 2); } catch (ArithmeticException ex) { return "threw, log=" + log; } }
  // B-neg-S-returns-or-throws: S returns early; e's side effect is lost after inlining
  static String b4() { reset(); int x = next(); if (true) return "early, counter=" + counter; return "" + x * 2; }
  static String b4i() { reset(); if (true) return "early, counter=" + counter; return "" + next() * 2; }
  // C-neg-observable-side-effect: use under a false condition, e has a side effect
  static String c1() { reset(); int x = next(); boolean c = false; if (c) return "" + x * 2; return "skipped, counter=" + counter; }
  static String c1i() { reset(); boolean c = false; if (c) return "" + next() * 2; return "skipped, counter=" + counter; }
  // C-neg-e-throws: use under a false condition, e throws
  static String c2() { reset(); a = 0; try { int x = div(); boolean c = false; if (c) return "" + x * 2; return "skipped"; } catch (ArithmeticException ex) { return "threw"; } }
  static String c2i() { reset(); a = 0; try { boolean c = false; if (c) return "" + div() * 2; return "skipped"; } catch (ArithmeticException ex) { return "threw"; } }

  public static void main(String[] args) {
    String[][] r = {
      {"B-neg-S-writes-e-fp", b1(), b1i()}, {"B-neg-S-reads-x", b2(), b2i()},
      {"B-neg-e-throws", b3(), b3i()}, {"B-neg-S-returns-or-throws", b4(), b4i()},
      {"C-neg-observable-side-effect", c1(), c1i()}, {"C-neg-e-throws", c2(), c2i()} };
    for (String[] x : r) System.out.printf("%-30s before: %-18s after: %-18s %s%n", x[0], x[1], x[2], x[1].equals(x[2]) ? "SAME" : "DIFFERENT");
  }
}
