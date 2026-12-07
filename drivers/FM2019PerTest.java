import org.junit.runner.*; import org.junit.runner.notification.*;
public class PerTest {
  public static void main(String[] a) throws Exception {
    JUnitCore c = new JUnitCore();
    c.addListener(new RunListener(){
      long t0; boolean failed;
      public void testStarted(Description d){ t0=System.currentTimeMillis(); failed=false; }
      public void testFailure(Failure f){ failed=true; String m=String.valueOf(f.getMessage()); System.out.println("FAILDETAIL\t"+f.getDescription().getDisplayName()+"\t"+f.getException().getClass().getName()+"\t"+m.replace('\n',' ').substring(0,Math.min(300,m.length()))); }
      public void testFinished(Description d){ System.out.println("TEST\t"+d.getClassName().replaceAll(".*\\.","")+"\t"+d.getMethodName()+"\t"+(failed?"FAIL":"PASS")+"\t"+(System.currentTimeMillis()-t0)/1000.0+"s"); System.out.flush(); }
    });
    Result r = c.run(Class.forName("org.key_project.abstract_execution.test.suite.RefactoringTestSuite"));
    System.out.println("SUMMARY run="+r.getRunCount()+" fail="+r.getFailureCount());
  }
}
