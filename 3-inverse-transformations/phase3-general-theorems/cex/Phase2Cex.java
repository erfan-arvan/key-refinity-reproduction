import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

/** Concrete counterexamples for the Phase 2 negative controls. Each case runs the BEFORE (verifiable) and the
 *  AFTER (transformed) snippet from the same initial state and prints the observable outcome of each:
 *  result value, exception type, and the state the model observes. */
public class Phase2Cex {
  static int same = 0, diff = 0;
  static String run(Supplier<Object> s) {
    try { return "returns " + show(s.get()); } catch (Throwable t) { return "throws " + t.getClass().getSimpleName(); }
  }
  static String show(Object o) {
    if (o instanceof Object[]) return Arrays.deepToString((Object[]) o);
    if (o instanceof byte[]) return Arrays.toString((byte[]) o);
    return String.valueOf(o);
  }
  static void cex(String id, String desc, Supplier<Object> before, Supplier<Object> after) {
    String b = run(before), a = run(after);
    boolean d = !b.equals(a); if (d) diff++; else same++;
    System.out.printf("%-42s %s%n    %s%n    before: %s%n    after : %s%n", id, d ? "DIFFERENT" : "same", desc, b, a);
  }
  static int use(int v) { return v; }

  // ---------------- A2 / A1 / A3 ----------------
  static void A() {
    { // A2-N1: e modifies its own inputs (iterator)
      Supplier<List<Integer>> mk = () -> Arrays.asList(1, 2, 3);
      cex("A2-N1-e-writes-own-footprint", "e = it.next(): v = it.next(); if (v != null) use(v)  ->  use(it.next())",
        () -> { Iterator<Integer> it = mk.get().iterator(); Integer v = it.next(); if (v != null) return use(v); return -1; },
        () -> { Iterator<Integer> it = mk.get().iterator(); Integer v = it.next(); if (v != null) return use(it.next()); return -1; });
    }
    { // A2-N2: code between (or another thread) changes the map
      cex("A2-N2-A-writes-e-footprint", "v = map.get(k); if (v != null) { <other thread removes k>; use(v) }  ->  use(map.get(k))",
        () -> { Map<String,Integer> m = new HashMap<>(Map.of("k", 7)); Integer v = m.get("k");
                if (v != null) { removeInOtherThread(m); return v + 1; } return -1; },
        () -> { Map<String,Integer> m = new HashMap<>(Map.of("k", 7)); Integer v = m.get("k");
                if (v != null) { removeInOtherThread(m); return m.get("k") + 1; } return -1; });
    }
    { // A2-N3: the guard changes e's inputs
      cex("A2-N3-guard-writes-e-footprint", "v = list.size(); if (v > 0 && list.add(\"x\")) use(v)  ->  use(list.size())",
        () -> { List<String> l = new ArrayList<>(List.of("a")); int v = l.size(); if (v > 0 && l.add("x")) return v; return -1; },
        () -> { List<String> l = new ArrayList<>(List.of("a")); int v = l.size(); if (v > 0 && l.add("x")) return l.size(); return -1; });
    }
    { // A2-N4: observable side effect of e (logged call)
      cex("A2-N4-e-effects-observable", "e = lookup() which records each call; observable: number of calls",
        () -> { AtomicInteger calls = new AtomicInteger(); Supplier<Integer> e = () -> { calls.incrementAndGet(); return 5; };
                int v = e.get(); if (v > 0) use(v); return calls.get(); },
        () -> { AtomicInteger calls = new AtomicInteger(); Supplier<Integer> e = () -> { calls.incrementAndGet(); return 5; };
                int v = e.get(); if (v > 0) use(e.get()); return calls.get(); });
    }
    { // A2-N5: v reassigned between check and use
      cex("A2-N5-A-reassigns-v", "v = map.get(k); if (v != null) { v = 0; use(v) }  ->  ... use(map.get(k))",
        () -> { Map<String,Integer> m = Map.of("k", 7); Integer v = m.get("k"); if (v != null) { v = 0; return use(v); } return -1; },
        () -> { Map<String,Integer> m = Map.of("k", 7); Integer v = m.get("k"); if (v != null) { v = 0; return use(m.get("k")); } return -1; });
    }
    { // A1/A2 allocation: e returns a fresh object each time (getParameterTypes() returns a copy, like clone())
      int[] src = {1, 2};
      cex("A-fresh-object-mutated", "p = src.clone(); p[0] = 9; use(p[0])  ->  src.clone()[0] = 9; use(src.clone()[0])",
        () -> { int[] p = src.clone(); p[0] = 9; return p[0]; },
        () -> { src.clone()[0] = 9; return src.clone()[0]; });
      cex("A-fresh-object-identity", "p = src.clone(); return p == p  ->  src.clone() == src.clone()",
        () -> { int[] p = src.clone(); return p == p; },
        () -> src.clone() == src.clone());
      cex("A-fresh-object-content-only (Case 7)", "p = src.clone(); p.length == 2 && p[0] == 1  ->  src.clone().length == 2 && src.clone()[0] == 1",
        () -> { int[] p = src.clone(); return p.length == 2 && p[0] == 1; },
        () -> src.clone().length == 2 && src.clone()[0] == 1);
    }
    { // A1-N4: an occurrence of the local is left; after removing the declaration it binds to a field of the same name
      cex("A1-N4-v-still-read-later", "String name = m.getName(); ... ; return name   (name also a field)  ->  return name resolves to the field",
        () -> new Shadow().before(), () -> new Shadow().after());
    }
    { // A3
      cex("A3-N1-Mid-reassigns-x", "int len = s.length(); len = 0; if (s.length() > 1) ...  ->  if (len > 1) ...",
        () -> { String s = "[ab]"; int len = s.length(); len = 0; return s.length() > 1 && s.charAt(0) == '['; },
        () -> { String s = "[ab]"; int len = s.length(); len = 0; return len > 1 && s.charAt(0) == '['; });
      cex("A3-N2-Mid-writes-e-footprint", "int len = sb.length(); sb.append(\"xy\"); if (sb.length() > 1) ...  ->  if (len > 1)",
        () -> { StringBuilder sb = new StringBuilder("["); int len = sb.length(); sb.append("xy"); return sb.length() > 1; },
        () -> { StringBuilder sb = new StringBuilder("["); int len = sb.length(); sb.append("xy"); return len > 1; });
      cex("A3-N3-e-writes-own-footprint", "x = it.next(); ...; g = it.next()  ->  g = x",
        () -> { Iterator<Integer> it = List.of(1, 2).iterator(); int x = it.next(); return it.next(); },
        () -> { Iterator<Integer> it = List.of(1, 2).iterator(); int x = it.next(); return x; });
      cex("A3-N4-e-effects-observable", "x = e(); ...; g = e()  ->  g = x, with e() recording each call",
        () -> { AtomicInteger c = new AtomicInteger(); Supplier<Integer> e = () -> { c.incrementAndGet(); return 3; };
                int x = e.get(); int g = e.get(); return c.get(); },
        () -> { AtomicInteger c = new AtomicInteger(); Supplier<Integer> e = () -> { c.incrementAndGet(); return 3; };
                int x = e.get(); int g = x; return c.get(); });
    }
  }
  static void removeInOtherThread(Map<String,Integer> m) {
    Thread t = new Thread(() -> m.remove("k")); t.start();
    try { t.join(); } catch (InterruptedException ex) { throw new RuntimeException(ex); }
  }
  static class Shadow {
    String name = "field";
    String getName() { return "local"; }
    Object before() { String name = getName(); if (name.length() > 3) use(1); return name; }
    Object after()  { if (getName().length() > 3) use(1); return name; }
  }

  // ---------------- B1 ----------------
  static void B1() {
    int[][] xs = {{Integer.MIN_VALUE, 1}, {Integer.MAX_VALUE, -1}};
    String[] ops = {"lt", "le", "gt", "ge"};
    for (String op : ops) for (int[] p : xs) {
      int x = p[0], y = p[1];
      cex("B1-" + op + "-all-int x=" + x + " y=" + y, "x " + op + " y  vs  (x - y) " + op + " 0",
        () -> cmp(op, x, y), () -> cmp(op, x - y, 0));
    }
  }
  static boolean cmp(String op, int a, int b) {
    switch (op) { case "lt": return a < b; case "le": return a <= b; case "gt": return a > b; default: return a >= b; }
  }

  // ---------------- B2 ----------------
  static boolean isEmpty(String s) { return s == null || s.isEmpty(); }
  static boolean isNotEmpty(String s) { return !isEmpty(s); }
  static boolean isNotBlank(String s) { return s != null && !s.trim().isEmpty(); }
  static int nullSafeLength(String s) { return s == null ? 0 : s.length(); }
  static int helperCalls = 0;
  static boolean isNotEmptyLogged(String s) { helperCalls++; return s != null && !s.isEmpty(); }
  static class Util { boolean nonEmpty(String s) { return s != null && !s.isEmpty(); } }
  static class SubUtil extends Util { @Override boolean nonEmpty(String s) { return s != null && s.length() > 1; } }
  static void B2() {
    cex("B2-N1-helper-body-differs", "s != null && !s.isEmpty()  ->  isNotBlank(s)   (s = \"  \")",
      () -> { String s = "  "; return s != null && !s.isEmpty(); }, () -> isNotBlank("  "));
    cex("B2-N2-helper-extra-side-effect", "s != null && !s.isEmpty()  ->  isNotEmptyLogged(s); observable: call counter",
      () -> { helperCalls = 0; String s = "a"; boolean b = s != null && !s.isEmpty(); return b + "/" + helperCalls; },
      () -> { helperCalls = 0; boolean b = isNotEmptyLogged("a"); return b + "/" + helperCalls; });
    cex("B2-N3-helper-swallows-exception", "s.length() == 0  ->  nullSafeLength(s) == 0   (s = null)",
      () -> { String s = null; return s.length() == 0; }, () -> nullSafeLength(null) == 0);
    cex("B2-dispatch-overridden-helper", "inline s != null && !s.isEmpty()  ->  util.nonEmpty(s), util is a subclass overriding nonEmpty (s = \"a\")",
      () -> { String s = "a"; return s != null && !s.isEmpty(); }, () -> ((Util) new SubUtil()).nonEmpty("a"));
    cex("B2-argument-evaluated-twice", "next() != null && !next().isEmpty()  ->  isNotEmpty(next())",
      () -> { Iterator<String> it = Arrays.asList("a", "").iterator(); return it.next() != null && !it.next().isEmpty(); },
      () -> { Iterator<String> it = Arrays.asList("a", "").iterator(); return isNotEmpty(it.next()); });
  }

  // ---------------- B3 ----------------
  static void B3() {
    cex("B3-N1-contract-broken", "i = s.lastIndexOf(':'); if (i >= 0) ...  ->  if (s.contains(\"::\")) ...   (s = \"a:b\")",
      () -> { String s = "a:b"; int i = s.lastIndexOf(':'); if (i >= 0) return s.substring(0, i); else return "none"; },
      () -> { String s = "a:b"; if (s.contains("::")) { int i = s.lastIndexOf(':'); return s.substring(0, i); } else return "none"; });
    cex("B3-N2-f-throws-on-else-path", "i = Integer.parseInt(s); if (i >= 0) A else B  ->  if (s.matches(\"[0-9]+\")) { i = parseInt(s); A } else B   (s = \"x\")",
      () -> { String s = "x"; int i = Integer.parseInt(s); if (i >= 0) return "A"; else return "B"; },
      () -> { String s = "x"; if (s.matches("[0-9]+")) { int i = Integer.parseInt(s); return "A"; } else return "B"; });
    cex("B3-N3-f-effects-observable", "f records each call; on the else path f is no longer evaluated",
      () -> { AtomicInteger c = new AtomicInteger(); String s = "ab"; int i = idx(s, c); String r = i >= 0 ? "A" : "B"; return r + c.get(); },
      () -> { AtomicInteger c = new AtomicInteger(); String s = "ab"; String r; if (s.contains(":")) { int i = idx(s, c); r = "A"; } else r = "B"; return r + c.get(); });
    cex("B3-N4-Q-effect-observable", "new guard Q records each call",
      () -> { AtomicInteger c = new AtomicInteger(); String s = "a:b"; int i = s.lastIndexOf(':'); return (i >= 0 ? "A" : "B") + c.get(); },
      () -> { AtomicInteger c = new AtomicInteger(); String s = "a:b"; String r; if (containsLogged(s, c)) { int i = s.lastIndexOf(':'); r = "A"; } else r = "B"; return r + c.get(); });
    cex("B3-N5-Q-changes-f-inputs", "i = list.lastIndexOf(\":\"); if (i >= 0) use(i)  ->  if (list.remove(\":\")) { i = list.lastIndexOf(\":\"); use(i) }",
      () -> { List<String> l = new ArrayList<>(List.of("a", ":")); int i = l.lastIndexOf(":"); return i >= 0 ? "A" + i : "B"; },
      () -> { List<String> l = new ArrayList<>(List.of("a", ":")); if (l.remove(":")) { int i = l.lastIndexOf(":"); return "A" + i; } return "B"; });
    cex("B3-N6-i-used-on-else-path", "i is a variable declared earlier and read after the if",
      () -> { String s = "ab"; int i = -7; i = s.lastIndexOf(':'); if (i >= 0) use(i); return i; },
      () -> { String s = "ab"; int i = -7; if (s.contains(":")) { i = s.lastIndexOf(':'); use(i); } return i; });
    cex("B3-case1-N1-p-effect-observable", "isEmpty(pattern) records each call (now evaluated twice)",
      () -> { AtomicInteger c = new AtomicInteger(); String p = "", v = ""; boolean r; if (emptyLogged(p, c)) r = isEmpty(v); else if (isEmpty(v)) r = false; else r = true; return r + "/" + c.get(); },
      () -> { AtomicInteger c = new AtomicInteger(); String p = "", v = "x"; boolean r; if (emptyLogged(p, c) && isEmpty(v)) r = true; else if (emptyLogged(p, c) || isEmpty(v)) r = false; else r = true; return r + "/" + c.get(); });
    cex("B3-case1-N2-v-changes-p-inputs", "p = (sbP.length() == 0); evaluating v appends to sbP (p is re-evaluated after v)",
      () -> { StringBuilder p = new StringBuilder(); StringBuilder v = new StringBuilder("x"); boolean r;
              if (p.length() == 0) r = fill(v, p); else if (fill(v, p)) r = false; else r = true; return r; },
      () -> { StringBuilder p = new StringBuilder(); StringBuilder v = new StringBuilder("x"); boolean r;
              if (p.length() == 0 && fill(v, p)) r = true; else if (p.length() == 0 || fill(v, p)) r = false; else r = true; return r; });
  }
  static int idx(String s, AtomicInteger c) { c.incrementAndGet(); return s.lastIndexOf(':'); }
  static boolean containsLogged(String s, AtomicInteger c) { c.incrementAndGet(); return s.contains(":"); }
  static boolean emptyLogged(String s, AtomicInteger c) { c.incrementAndGet(); return s.isEmpty(); }
  static boolean fill(StringBuilder v, StringBuilder p) { p.append("!"); return v.length() == 0; }

  // ---------------- C1 / C2 ----------------
  static void C() {
    Object[] a = {"a", "b", "c"};
    cex("C1-N1-counter-observed-body-throws", "for (i...) b[i] = f(a[i]) vs for (e : a) b[i++] = f(e); f throws at \"b\"; i read in the handler",
      () -> { int i = 0; Object[] b = new Object[3]; try { for (i = 0; i < a.length; i++) b[i] = conv(a[i]); } catch (RuntimeException ex) { return "i=" + i; } return "i=" + i; },
      () -> { int i = 0; Object[] b = new Object[3]; try { for (Object e : a) b[i++] = conv(e); } catch (RuntimeException ex) { return "i=" + i; } return "i=" + i; });
    cex("C1-N2-body-writes-array-variable", "the body reassigns the traversed array variable",
      () -> { Object[] aa = a.clone(); StringBuilder out = new StringBuilder(); for (int i = 0; i < aa.length; i++) { out.append(aa[i]); aa = new Object[]{"x"}; } return out; },
      () -> { Object[] aa = a.clone(); StringBuilder out = new StringBuilder(); int i = 0; for (Object e : aa) { out.append(e); i++; aa = new Object[]{"x"}; } return out; });
    cex("C1-N3-body-writes-counter", "the body assigns the counter",
      () -> { StringBuilder out = new StringBuilder(); for (int i = 0; i < a.length; i++) { out.append(a[i]); i++; } return out; },
      () -> { StringBuilder out = new StringBuilder(); int i = 0; for (Object e : a) { out.append(e); i++; i++; } return out; });
    for (int len : new int[]{5}) {
      cex("C2-N1-length-odd len=" + len, "for (j < b.length) b[j] = d(j << 1)  vs  for (i < len; i += 2) b[i >>> 1] = d(i), b = new byte[len >>> 1]",
        () -> { byte[] b = new byte[len >>> 1]; for (int j = 0; j < b.length; j++) b[j] = (byte) (j << 1); return b; },
        () -> { byte[] b = new byte[len >>> 1]; for (int i = 0; i < len; i += 2) b[i >>> 1] = (byte) i; return b; });
    }
    cex("C2-N2-size-mismatch", "b allocated with length / 2 + 1 elements (len = 4)",
      () -> { int len = 4; byte[] b = new byte[len / 2 + 1]; for (int j = 0; j < b.length; j++) b[j] = (byte) ((j << 1) + 1); return b; },
      () -> { int len = 4; byte[] b = new byte[len / 2 + 1]; for (int i = 0; i < len; i += 2) b[i >>> 1] = (byte) (i + 1); return b; });
    cex("C2-N4-body-reassigns-b", "the body reassigns b (the direct loop's bound changes)",
      () -> { int len = 4; byte[] b = new byte[len / 2]; byte[] first = b; for (int j = 0; j < b.length; j++) { b[j] = 1; b = new byte[1]; } return first; },
      () -> { int len = 4; byte[] b = new byte[len / 2]; byte[] first = b; for (int i = 0; i < len; i += 2) { b[i >>> 1] = 1; b = new byte[1]; } return first; });
  }
  static Object conv(Object e) { if ("b".equals(e)) throw new IllegalStateException(); return e; }

  // ---------------- D1 ----------------
  static class EagerCopySet extends HashSet<String> { // violates toArray(T[])'s "returned in it if it fits"
    @Override public <T> T[] toArray(T[] a) { return super.toArray(Arrays.copyOf(a, a.length)); }
  }
  static class GrowingSet extends HashSet<String> { // simulates another thread adding an element between size() and toArray
    boolean once = true;
    @Override public <T> T[] toArray(T[] a) { if (once) { once = false; add("late"); } return super.toArray(a); }
  }
  static class SizeMutatingSet extends HashSet<String> {
    @Override public int size() { int n = super.size(); add("s" + n); return n; }
  }
  static void D1() {
    cex("D1-case3-N1-no-toArray-contract", "list = set.toArray(new String[n]); list[0] = \"Z\" observable via the returned array vs the allocated one",
      () -> { Set<String> s = new EagerCopySet(); s.add("a"); String[] list = s.toArray(new String[s.size()]); return list; },
      () -> { Set<String> s = new EagerCopySet(); s.add("a"); String[] list = new String[s.size()]; s.toArray(list); return list; });
    cex("D1-case3-N2-collection-grows", "the collection grows between size() and toArray",
      () -> { Set<String> s = new GrowingSet(); s.add("a"); String[] list = s.toArray(new String[s.size()]); return list; },
      () -> { Set<String> s = new GrowingSet(); s.add("a"); String[] list = new String[s.size()]; s.toArray(list); return list; });
    cex("D1-case3-N3-size-changes-collection", "size() adds an element",
      () -> { Set<String> s = new SizeMutatingSet(); s.add("a"); String[] list = s.toArray(new String[s.size()]); return list; },
      () -> { Set<String> s = new SizeMutatingSet(); s.add("a"); String[] list = new String[s.size()]; s.toArray(list); return list; });
    cex("D1-order-N1-R-changes-size-inputs", "getSet().toArray(new String[set.size()]) where getSet() removes an element",
      () -> { Holder h = new Holder(); return h.getSet().toArray(new String[h.set.size()]); },
      () -> { Holder h = new Holder(); String[] a = new String[h.set.size()]; return h.getSet().toArray(a); });
    cex("D1-order-N2-both-may-throw", "receiver expression throws IllegalStateException, size() throws UnsupportedOperationException",
      () -> { Holder h = new Holder(); h.broken = true; return h.failingSet().toArray(new String[h.failingSize()]); },
      () -> { Holder h = new Holder(); h.broken = true; String[] a = new String[h.failingSize()]; return h.failingSet().toArray(a); });
    cex("D1-order-N3-size-throws-after-R-effect", "receiver expression logs, then size() throws NullPointerException (collection null)",
      () -> { Holder h = new Holder(); h.set = null; try { return h.loggingSet().toArray(new String[h.set.size()]); } catch (RuntimeException e) { return e.getClass().getSimpleName() + " log=" + h.log; } },
      () -> { Holder h = new Holder(); h.set = null; try { String[] a = new String[h.set.size()]; return h.loggingSet().toArray(a); } catch (RuntimeException e) { return e.getClass().getSimpleName() + " log=" + h.log; } });
    cex("D1-order-N4-size-effect-R-throws", "size() counts its calls, receiver expression throws",
      () -> { Holder h = new Holder(); try { return h.failingSet().toArray(new String[h.countingSize()]); } catch (RuntimeException e) { return e.getClass().getSimpleName() + " calls=" + h.calls; } },
      () -> { Holder h = new Holder(); try { String[] a = new String[h.countingSize()]; return h.failingSet().toArray(a); } catch (RuntimeException e) { return e.getClass().getSimpleName() + " calls=" + h.calls; } });
  }
  static class Holder {
    java.util.List<String> log = new java.util.ArrayList<>(); int calls;
    Set<String> loggingSet() { log.add("R"); return set; }
    int countingSize() { calls++; return set.size(); }
    Set<String> set = new HashSet<>(Set.of("a")); boolean broken;
    Set<String> getSet() { set.remove("a"); return set; }
    Set<String> failingSet() { throw new IllegalStateException(); }
    int failingSize() { throw new UnsupportedOperationException(); }
  }

  public static void main(String[] args) {
    A(); B1(); B2(); B3(); C(); D1();
    System.out.println("\nDIFFERENT: " + diff + "   same: " + same);
  }
}
