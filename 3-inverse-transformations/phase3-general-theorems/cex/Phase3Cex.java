import java.util.*;

/** Phase 3 counterexamples and witnesses (plain Java, JDK only). Each check prints SAME or DIFFERENT. A DIFFERENT
 *  line is a concrete execution in which the two versions behave differently (a counterexample to the transformation
 *  under the named condition). A SAME line is a witness for one input, NOT a proof. */
public class Phase3Cex {
  static int diff = 0, same = 0;
  static void report(String id, Object before, Object after) {
    boolean eq = Objects.equals(before, after);
    if (eq) same++; else diff++;
    System.out.println((eq ? "SAME      " : "DIFFERENT ") + id + "\n    before: " + before + "\n    after : " + after);
  }
  interface Body { void run(int k, int m); }

  // ---- C2: the two loops of the schema, with b.length abstracted as n (the loops read only b.length) ----
  static String c2Before(int n, long cap, Body body) {
    StringBuilder t = new StringBuilder(); long it = 0;
    try { for (int j = 0; j < n; j++) { if (++it > cap) return t + " ...(more than " + cap + " iterations)"; body.run(j, j << 1); } }
    catch (RuntimeException e) { return t + " threw " + e; }
    return t + " iterations=" + it;
  }
  static String c2After(int len, long cap, Body body) {
    StringBuilder t = new StringBuilder(); long it = 0;
    try { for (int i = 0; i < len; i += 2) { if (++it > cap) return t + " ...(more than " + cap + " iterations)"; body.run(i >>> 1, i); } }
    catch (RuntimeException e) { return t + " threw " + e; }
    return t + " iterations=" + it;
  }
  static String trace(int n, int len, boolean after) {
    List<String> calls = new ArrayList<>();
    Body b = (k, m) -> { if (calls.size() < 1000000) calls.add(k + ":" + m); };
    String r = after ? c2After(len, 3L << 30, b) : c2Before(n, 3L << 30, b);
    // compare the full call sequence by hash and size, and show the last call
    return r + " calls=" + calls.size() + " hash=" + calls.hashCode() + " last=" + (calls.isEmpty() ? "-" : calls.get(calls.size() - 1));
  }
  static String lastCall(int n, int len, boolean after) {
    long[] cnt = {0}; int[] last = {-1, -1};
    Body b = (k, m) -> { cnt[0]++; last[0] = k; last[1] = m; };
    String r = after ? c2After(len, 3L << 30, b) : c2Before(n, 3L << 30, b);
    return r + " calls=" + cnt[0] + " last=(" + last[0] + "," + last[1] + ")";
  }

  public static void main(String[] args) {
    // C2, weakest condition: len == 2n (document) and len == 2n - 1 (odd, not in the document) both preserve behaviour
    report("C2-even-len (len = 2n = 10)", trace(5, 10, false), trace(5, 10, true));
    report("C2-odd-len-2n-1 (len = 2n - 1 = 9): outside the document's condition, still equivalent", trace(5, 9, false), trace(5, 9, true));
    report("C2-negative-len (len = -4, n = 0)", trace(0, -4, false), trace(0, -4, true));
    // violations
    report("C2-N-floor-odd (len = 2n + 1 = 11, b = new byte[len / 2]): extra iteration", trace(5, 11, false), trace(5, 11, true));
    report("C2-N-mismatch (len = 2n + 2 = 12)", trace(5, 12, false), trace(5, 12, true));
    report("C2-N-max-odd (len = Integer.MAX_VALUE = 2n - 1, n = 2^30): i += 2 wraps around",
           lastCall(1 << 30, Integer.MAX_VALUE, false), lastCall(1 << 30, Integer.MAX_VALUE, true));

    // C1: destination capacity is NOT needed (both versions throw the same exception at the same iteration)
    {
      Object[] a = {"x", "y", "z"};
      String before, after;
      Object[] b1 = new Object[2]; try { for (int i = 0; i < a.length; i++) b1[i] = a[i]; before = Arrays.toString(b1); } catch (RuntimeException e) { before = Arrays.toString(b1) + " threw " + e; }
      Object[] b2 = new Object[2]; int i = 0; try { for (Object e : a) b2[i++] = e; after = Arrays.toString(b2); } catch (RuntimeException e) { after = Arrays.toString(b2) + " threw " + e; }
      report("C1-small-destination (b.length < a.length): same exception, same partial result", before, after);
    }
    // C1: the body may write LATER elements of the source array (for-each over an array reads the live array)
    {
      int[] a1 = {1, 2, 3, 4}; List<Integer> o1 = new ArrayList<>();
      for (int i = 0; i < a1.length; i++) { int x = a1[i]; o1.add(x * 10 + i); if (i + 1 < a1.length) a1[i + 1] += 100; }
      int[] a2 = {1, 2, 3, 4}; List<Integer> o2 = new ArrayList<>(); int i = 0;
      for (int e : a2) { int j = i++; o2.add(e * 10 + j); if (j + 1 < a2.length) a2[j + 1] += 100; }
      report("C1-body-writes-later-elements: equivalent", o1 + " " + Arrays.toString(a1), o2 + " " + Arrays.toString(a2));
    }
    // C1: schema boundary: the original body re-reads a[i] AFTER writing it (the for-each version keeps the old e)
    {
      int[] a1 = {1, 2, 3}; List<Integer> o1 = new ArrayList<>();
      for (int i = 0; i < a1.length; i++) { a1[i] = 0; o1.add(a1[i]); }
      int[] a2 = {1, 2, 3}; List<Integer> o2 = new ArrayList<>(); int i = 0;
      for (int e : a2) { a2[i] = 0; o2.add(e); i++; }
      report("C1-N-reread-after-write (body writes a[i], then reads a[i] again; e is a copy)", o1.toString(), o2.toString());
    }
    // C1: the counter is observable after an exception (i++ executes before the body's exception in the after version)
    {
      Object[] a = {"x", null}; String before, after;
      int i1 = 0; try { for (i1 = 0; i1 < a.length; i1++) { int j = i1; a[j].hashCode(); } before = "i=" + i1; } catch (RuntimeException e) { before = "i=" + i1 + " threw " + e.getClass().getSimpleName(); }
      int i2 = 0; try { for (Object e : a) { int j = i2++; e.hashCode(); } after = "i=" + i2; } catch (RuntimeException e) { after = "i=" + i2 + " threw " + e.getClass().getSimpleName(); }
      report("C1-N-counter-observed-after-exception", before, after);
    }
    System.out.println("Phase3Cex: DIFFERENT " + diff + ", SAME " + same);
  }
}
