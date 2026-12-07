public class Problem {
    public Object left(int x,int h) {
        /*@ ae_constraint
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(x, \dl_frameMid) &&
          @   \disjoint(x, \dl_footprintMid) &&
          @   \disjoint(x, \dl_frameUpost) &&
          @   \disjoint(x, \dl_footprintUpost) &&
          @   \disjoint(h, \dl_relevant) &&
          @   \disjoint(h, \dl_frameE) &&
          @   \disjoint(h, \dl_footprintE) &&
          @   \disjoint(h, \dl_frameMid) &&
          @   \disjoint(h, \dl_footprintMid) &&
          @   \disjoint(\dl_frameMid, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintMid) &&
          @   \disjoint(\dl_frameE, \dl_frameMid) &&
          @   ((\dl_eNeverThrows && \dl_midNormal) ||
          @    (\dl_eNeverThrows && \disjoint(\dl_frameE, \dl_relevant)) ||
          @    (\dl_midNormal && \disjoint(\dl_frameMid, \dl_relevant)));
          @*/
        { ; }
        
        x = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e);
        
        /*@ assignable \dl_frameMid;
          @ accessible \dl_footprintMid;
          @ exceptional_behavior requires \dl_throwsExcMid(\value(\dl_footprintMid));
          @ return_behavior requires \dl_returnsMid(\value(\dl_footprintMid));
          @*/
        \abstract_statement Mid;
        
        h = x;
        
        /*@ assignable \dl_frameUpost;
          @ accessible \dl_footprintUpost;
          @ exceptional_behavior requires \dl_throwsExcUpost(\value(\dl_footprintUpost));
          @ return_behavior requires \dl_returnsUpost(\value(\dl_footprintUpost));
          @*/
        \abstract_statement Upost;
        return null;
    }

    public Object right(int x,int h) {
        /*@ ae_constraint
          @   \disjoint(x, \dl_relevant) &&
          @   \disjoint(x, \dl_frameE) &&
          @   \disjoint(x, \dl_footprintE) &&
          @   \disjoint(x, \dl_frameMid) &&
          @   \disjoint(x, \dl_footprintMid) &&
          @   \disjoint(x, \dl_frameUpost) &&
          @   \disjoint(x, \dl_footprintUpost) &&
          @   \disjoint(h, \dl_relevant) &&
          @   \disjoint(h, \dl_frameE) &&
          @   \disjoint(h, \dl_footprintE) &&
          @   \disjoint(h, \dl_frameMid) &&
          @   \disjoint(h, \dl_footprintMid) &&
          @   \disjoint(\dl_frameMid, \dl_footprintE) &&
          @   \disjoint(\dl_frameE, \dl_footprintMid) &&
          @   \disjoint(\dl_frameE, \dl_frameMid) &&
          @   ((\dl_eNeverThrows && \dl_midNormal) ||
          @    (\dl_eNeverThrows && \disjoint(\dl_frameE, \dl_relevant)) ||
          @    (\dl_midNormal && \disjoint(\dl_frameMid, \dl_relevant)));
          @*/
        { ; }
        
        /*@ assignable \dl_frameMid;
          @ accessible \dl_footprintMid;
          @ exceptional_behavior requires \dl_throwsExcMid(\value(\dl_footprintMid));
          @ return_behavior requires \dl_returnsMid(\value(\dl_footprintMid));
          @*/
        \abstract_statement Mid;
        
        h = (/*@ assignable \dl_frameE;
            @ accessible \dl_footprintE;
            @ exceptional_behavior requires \dl_throwsExcE(\value(\dl_footprintE));
            @*/
           \abstract_expression int e);
        
        /*@ assignable \dl_frameUpost;
          @ accessible \dl_footprintUpost;
          @ exceptional_behavior requires \dl_throwsExcUpost(\value(\dl_footprintUpost));
          @ return_behavior requires \dl_returnsUpost(\value(\dl_footprintUpost));
          @*/
        \abstract_statement Upost;
        return null;
    }
    
    
}