/** Exhaustive check of the Java-int facts used to relate C2's index expressions to mathematical arithmetic.
 *  The coupling of the step lemma is: 0 <= j < b.length, i == 2*j, len == 2*b.length, len an int.
 *  Hence b.length <= Integer.MAX_VALUE / 2 = 1073741823 and 0 <= j <= 1073741822. For every such j we check, in
 *  Java int arithmetic, that the expressions of both loops compute their mathematical values:
 *    (j << 1) == 2j,   i = 2j:  (i >>> 1) == j == i / 2,   j + 1 and i + 2 do not overflow (as ints),
 *  i.e. replacing << 1 by * 2 and >>> 1 by / 2 and evaluating with mathematical integers is faithful on every
 *  reachable iteration. */
public class C2ArithLemma {
  public static void main(String[] args) {
    long checked = 0, bad = 0;
    for (int j = 0; j <= 1073741822; j++) {
      int i = j << 1;
      long mi = 2L * j;
      if (i != mi) bad++;
      if ((i >>> 1) != j || i / 2 != j) bad++;
      if ((long) (j + 1) != (long) j + 1) bad++;
      if ((long) (i + 2) != mi + 2) bad++;
      checked++;
    }
    System.out.println("C2ArithLemma: j in [0, 1073741822], checked " + checked + " values, violations " + bad);
    if (bad != 0) System.exit(1);
  }
}
