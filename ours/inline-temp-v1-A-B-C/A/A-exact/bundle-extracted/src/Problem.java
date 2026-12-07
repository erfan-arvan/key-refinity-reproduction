public class Problem {
    public Object left(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE);
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e);
        r = x * 2;
        return null;
    }

    public Object right(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE);
          @*/
        { ; }
        
        r = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e) * 2;
        return null;
    }
    
    
}