#!/bin/bash
# Runs every model headless; one line of results per model in results.tsv
cd /tmp/claude-0/s/386389836444/scratchpad/work
EX=../dl/ex/abstract_execution
: > results.tsv
for f in $(cd $EX && find . -name '*.aer' | sort) ; do
  out=out/$(echo "$f" | sed 's#^\./##; s#/#__#g').zproof
  r=$(timeout 1200 java -Xmx6G -Djava.awt.headless=true -cp ../dl/key-2.7-AE.jar:driver RunAER "$EX/$f" "$out" 2>&1 | grep -E '^(RESULT|NODES)|^Exception in|SLTranslation' | head -3 | tr '\n' ' ')
  echo -e "bundled\t$f\t${r:-TIMEOUT/NO OUTPUT}" >> results.tsv
done
for f in rs/*/*.aer; do
  out=out/$(basename $f).zproof
  r=$(timeout 1800 java -Xmx6G -Djava.awt.headless=true -cp ../dl/key-2.7-AE.jar:driver RunAER "$f" "$out" 2>&1 | grep -E '^(RESULT|NODES)|^Exception in' | head -3 | tr '\n' ' ')
  echo -e "parallelization\t$f\t${r:-TIMEOUT/NO OUTPUT}" >> results.tsv
done
echo DONE >> results.tsv
