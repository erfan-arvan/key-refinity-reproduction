#!/bin/bash
# usage: run.sh dir [resultsfile] -- runs every .aer in dir with the Phase 3 driver (Java int semantics unless INTRULES)
# env: TMO (s), MAXSTEPS, INTRULES (java|ignoreOF|checkOF), POSTRULES (comma list of KeY taclets), POSTROUNDS, JOPTS
# KEY_JAR: path to key-2.7-AE.jar (default: ./key-2.7-AE.jar). The driver is compiled into driver/ next to this script.
KEY_JAR=$(realpath "${KEY_JAR:-key-2.7-AE.jar}"); HERE=$(cd "$(dirname "$0")" && pwd)
D=$(cd "$1" && pwd); R=${2:-$D/results.tsv}; mkdir -p $D/bundles $D/goals
for m in $D/*.aer; do
  n=$(basename $m .aer)
  o=$(cd $D && timeout ${TMO:-900} java -Xmx3G ${JOPTS:--Xss256m} -Djava.awt.headless=true -cp $KEY_JAR:$HERE/driver RunP3 $m $D/bundles/$n.zproof $D/goals/$n.txt 2>&1)
  line=$(echo "$o" | grep -E '^RESULT|^NODES|^INTRULES|^ARITH|^POSTRULES' | tr '\n' ' ')
  [ -z "$line" ] && line="CRASH/TIMEOUT: $(echo "$o" | grep -E 'Exception|Error' | grep -v 'Picked up' | head -2 | tr '\n' ' ' | cut -c1-300)"
  echo -e "$n\t$line\tTMO=${TMO:-900} MAXSTEPS=${MAXSTEPS:-default} INTRULES=${INTRULES:-java} POSTRULES=${POSTRULES:-none}" | tee -a $R
done
