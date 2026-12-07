/**
 * A Skeleton file to start with when modeling a refactoring technique. Please
 * also check the "problem.key" file; there, you'll need to adapt the signature
 * of the methods in the Java program, add new Skolem location sets if
 * necessary, and add additional axioms, e.g. for mutual exclusion.
 *
 * @author Dominic Steinhoefel
 */
public class Refactor {
    private int myField;
    
    //@ declares \dl_final(\dl_args);
    public Object before(Object res) {
        //@ declares \dl_localsA;
        //@ assignable myField, \dl_localsA, res;
        //@ accessible \dl_heap, \dl_localsA, \dl_args, res;
        //@ return_behavior requires false;
        //@ exceptional_behavior requires false;
        { abstract_statement A; }
        
        /*
         * Add your abstract program before refactoring here. The APS above
         * serves to demonstrates the syntax to be used.
         */
        
        return res;
    }

    //@ declares \dl_args;
    public Object after(Object res) {
        //@ declares \dl_localsA;
        //@ assignable myField, \dl_localsA, res;
        //@ accessible \dl_heap, \dl_localsA, \dl_args, res;
        //@ return_behavior requires false;
        //@ exceptional_behavior requires false;
        { abstract_statement A; }

        /*
         * Add your abstract program after refactoring here. The APS above
         * serves to demonstrates the syntax to be used.
         */
        
        return res;
    }
}