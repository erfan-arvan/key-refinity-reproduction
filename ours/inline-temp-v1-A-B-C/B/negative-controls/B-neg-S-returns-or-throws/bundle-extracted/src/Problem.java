public class Problem {
    public Object left(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameS) &&
          @   \disjoint(r, \dl_footprintS) &&
          @   \disjoint(x, \dl_frameS) &&
          @   \disjoint(x, \dl_footprintS) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameS, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintS) &&
          @   \disjoint(\dl_frameE, \dl_frameS) &&
          @   \mutex(\dl_throwsExcE(\value(\dl_footprintE)), \dl_throwsExcS(\value(\dl_footprintS)), \dl_returnsS(\value(\dl_footprintS)));
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e);
        
        /*@ assignable \dl_frameS;
          @ accessible \dl_footprintS;
          @ exceptional_behavior requires \dl_throwsExcS(\value(\dl_footprintS));
          @ return_behavior requires \dl_returnsS(\value(\dl_footprintS));
          @*/
        \abstract_statement S;
        
        r = x * 2;
        return null;
    }

    public Object right(int r,int x) {
        /*@ ae_constraint
          @   \disjoint(r, \dl_frameE) &&
          @   \disjoint(r, \dl_footprintE) &&
          @   \disjoint(r, \dl_frameS) &&
          @   \disjoint(r, \dl_footprintS) &&
          @   \disjoint(x, \dl_frameS) &&
          @   \disjoint(x, \dl_footprintS) &&
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(\dl_frameS, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintS) &&
          @   \disjoint(\dl_frameE, \dl_frameS) &&
          @   \mutex(\dl_throwsExcE(\value(\dl_footprintE)), \dl_throwsExcS(\value(\dl_footprintS)), \dl_returnsS(\value(\dl_footprintS)));
          @*/
        { ; }
        
        /*@ assignable \dl_frameS;
          @ accessible \dl_footprintS;
          @ exceptional_behavior requires \dl_throwsExcS(\value(\dl_footprintS));
          @ return_behavior requires \dl_returnsS(\value(\dl_footprintS));
          @*/
        \abstract_statement S;
        
        r = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e) * 2;
        return null;
    }
    
    
}