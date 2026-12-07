/** B1, value level, Java int semantics: for EVERY pair of int values x, y the rewritten comparison
 *  (x - y) OP 0 agrees with x OP y  if and only if  x - y does not overflow (ordering operators),
 *  and always (== and !=). The "if and only if" shows that the no-overflow condition is necessary and
 *  sufficient pointwise, so no weaker condition on the operand values exists. */
public class B1Exact {
  /*@ public normal_behavior
    @ ensures \result <==> \dl_inInt((\bigint)x - (\bigint)y);
    @*/
  public static boolean lt(int x, int y) { return (x < y) == (x - y < 0); }
  /*@ public normal_behavior
    @ ensures \result <==> \dl_inInt((\bigint)x - (\bigint)y);
    @*/
  public static boolean le(int x, int y) { return (x <= y) == (x - y <= 0); }
  /*@ public normal_behavior
    @ ensures \result <==> \dl_inInt((\bigint)x - (\bigint)y);
    @*/
  public static boolean gt(int x, int y) { return (x > y) == (x - y > 0); }
  /*@ public normal_behavior
    @ ensures \result <==> \dl_inInt((\bigint)x - (\bigint)y);
    @*/
  public static boolean ge(int x, int y) { return (x >= y) == (x - y >= 0); }
  /*@ public normal_behavior
    @ ensures \result;
    @*/
  public static boolean eq(int x, int y) { return (x == y) == (x - y == 0); }
  /*@ public normal_behavior
    @ ensures \result;
    @*/
  public static boolean ne(int x, int y) { return (x != y) == (x - y != 0); }
}
