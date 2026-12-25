cd /tmp/claude-0/s/703135925861/scratchpad/wow/fs2; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
rm -f dl.done
(for L in A.txt C.txt B.txt; do python dl2.py $L; done > dl.log 2>&1) &
for p in 0 1; do (for L in A.txt C.txt B.txt; do nice -n 5 python srch.py $L $p 2; done > s$p.log 2>&1) & done
wait; date -u; wc -l out_*
