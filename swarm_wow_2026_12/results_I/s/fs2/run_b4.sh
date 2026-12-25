cd /tmp/claude-0/s/703135925861/scratchpad/wow/fs2; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
rm -f dl.done
python dl2.py B4.txt > dl.log 2>&1 &
for p in 0 1 2 3; do nice -n 5 python srch.py B4.txt $p 4 > b$p.log 2>&1 & done
wait; date -u; wc -l out_*; cat dlfail.txt
