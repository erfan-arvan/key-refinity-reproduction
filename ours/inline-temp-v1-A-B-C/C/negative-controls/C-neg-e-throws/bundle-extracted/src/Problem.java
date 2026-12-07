public class Problem {
    public Object left(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameC) &&
          @   \disjoint(r, \dl_footprintC) &&
          @   \disjoint(x, \dl_frameC) &&
          @   \disjoint(x, \dl_footprintC) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameC, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintC) &&
          @   \disjoint(\dl_frameE, \dl_frameC) &&
          @   \disjoint(\dl_frameE, \dl_relevant);
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e);
        
        if ((/*@ assignable \dl_frameC;
            @ accessible \dl_footprintC;
            @ exceptional_behavior requires \dl_throwsExcC(\value(\dl_footprintC));
            @*/
           \abstract_expression boolean c)) {
          r = x * 2;
        }
        return null;
    }

    public Object right(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameC) &&
          @   \disjoint(r, \dl_footprintC) &&
          @   \disjoint(x, \dl_frameC) &&
          @   \disjoint(x, \dl_footprintC) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameC, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintC) &&
          @   \disjoint(\dl_frameE, \dl_frameC) &&
          @   \disjoint(\dl_frameE, \dl_relevant);
          @*/
        { ; }
        
        if ((/*@ assignable \dl_frameC;
            @ accessible \dl_footprintC;
            @ exceptional_behavior requires \dl_throwsExcC(\value(\dl_footprintC));
            @*/
           \abstract_expression boolean c)) {
          r = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e) * 2;
        }
        return null;
    }
    
    
}