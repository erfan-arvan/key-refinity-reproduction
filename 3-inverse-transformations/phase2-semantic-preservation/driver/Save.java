import java.io.File; import java.nio.file.*;
import de.uka.ilkd.key.abstractexecution.refinity.model.relational.AERelationalModel;
import de.uka.ilkd.key.abstractexecution.refinity.relational.RelationalProofBundleConverter;
public class Save { public static void main(String[] a) throws Exception {
  new RelationalProofBundleConverter(AERelationalModel.fromPath(Paths.get(a[0]))).save(new File(a[1])); } }
