/** Negative control for the RunJML driver: these contracts are FALSE under Java int semantics and must stay open. */
public class Sanity {
  /*@ public normal_behavior
    @ ensures \result;
    @*/
  public static boolean ltAlways(int x, int y) { return (x < y) == (x - y < 0); }
  /*@ public normal_behavior
    @ ensures \result > 0;
    @*/
  public static int incPositive(int x) { return x >= 0 ? x + 1 : 1; }
}
