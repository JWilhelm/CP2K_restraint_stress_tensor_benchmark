#!/bin/bash
# Runs the energy-volume curve and the constant-pressure molecular dynamics with one CP2K binary (1 MPI rank each).
# usage: run_ev_curve_and_npt.sh <cp2k.psmp> <CP2K data folder>      (in a folder prepared by make_inputs.py)
bin=$1; export CP2K_DATA_DIR=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
top=$PWD
cd $top/npt
for f in npt_restraint npt_force_field_only; do
  nice -n 10 mpirun --bind-to none -n 1 $bin -i $f.inp -o $f.out > $f.stdout 2>&1 < /dev/null &
done
for f in npt_restraint_forces_at_start npt_force_field_only_forces_at_start; do
  nice -n 10 mpirun --bind-to none -n 1 $bin -i $f.inp -o $f.out > $f.stdout 2>&1 < /dev/null
done
cd $top/ev_curve
for f in ev_*.inp; do
  nice -n 10 mpirun --bind-to none -n 1 $bin -i $f -o ${f%.inp}.out > ${f%.inp}.stdout 2>&1 < /dev/null
done
wait
echo EV_AND_NPT_DONE
