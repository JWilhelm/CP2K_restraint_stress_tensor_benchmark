#!/bin/bash
# Runs every test case of case_list.txt (with and without restraint, 1 and 2 MPI ranks) with one CP2K binary.
# usage: run_debug_set.sh <cp2k.psmp> <CP2K data folder> [parallel cases, default 3] [list of cases, default case_list.txt]
# Run in a folder prepared by make_inputs.py; outputs rv_<case>[_norestraint]_n<ranks>.out next to the inputs.
bin=$1; export CP2K_DATA_DIR=$2; par=${3:-3}; cases=${4:-case_list.txt}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
top=$PWD
run_case() {
  cd $top/$1
  for v in "" _norestraint; do
    for n in 1 2; do
      nice -n 10 mpirun --bind-to none -n $n $bin -i rv_$2$v.inp -o rv_$2${v}_n$n.out > rv_$2${v}_n$n.stdout 2>&1 < /dev/null
    done
  done
  rm -f rv_$2*.restart* rv_$2*.wfn* rv_$2*-1.ener rv_$2*.xyz
}
# regression tests whose restart file is the start of a test case
while read folder input; do
  (cd $top/$folder && nice -n 10 mpirun --bind-to none -n 1 $bin -i $input -o prerequisite_${input%.inp}.out > /dev/null 2>&1 < /dev/null)
done < prerequisites.txt
while read set folder case rest; do
  run_case $folder $case &
  while [ $(jobs -r | wc -l) -ge $par ]; do sleep 1; done
done < $cases
wait
echo ALL_CASES_DONE
