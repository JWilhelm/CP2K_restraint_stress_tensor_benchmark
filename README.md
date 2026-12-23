# Stress tensor of restraints in CP2K: benchmark

## What is wrong

In CP2K a section `&G3X3`, `&G4X6` or `&COLLECTIVE` of `MOTION%CONSTRAINT` becomes a restraint if it has a
subsection `&RESTRAINT`: the energy K (value - requested value)^2 and its forces are added. With the current CP2K
master the restraints add nothing to the stress tensor. The pressure that CP2K prints, a cell optimisation and a
constant-pressure molecular dynamics run therefore use a stress tensor without the restraints. `RUN_TYPE DEBUG` shows
it: the numerical stress tensor (central differences of the total energy, which contains the restraint energy)
differs from the analytic one.

The pull request adds the restraints to the analytic stress tensor:

- `&G3X3`, `&G4X6`: the force between each pair of atoms of the group, times their distance vector.
- `&COLLECTIVE`: the derivative of the collective variable with respect to a strain of cell and atoms, taken from
  central differences (strain 1e-4). The collective variables of CP2K return only their derivative with respect to
  the atom positions, which does not give the stress when atoms are neighbours through a periodic image.
- Not changed: position restraints of `&FIXED_ATOMS`. Their stress depends on whether the fixed points move with
  the cell, which is a decision about the model and not part of this fix.
- A restraint on `QPARM` with `INCLUDE_IMAGES` stops with the message "QPARM with INCLUDE_IMAGES needs an
  orthorhombic cell. The stress tensor of a restraint on it needs sheared cells and is not implemented." if the
  stress tensor is requested (folder `qparm_include_images_error_message/`): this variable finds its periodic
  images only in an orthorhombic cell. With the current CP2K master such a run goes on with a stress tensor
  without the restraint.

A second commit of the pull request corrects a typo: CP2K takes the force-field bonds inside a `&G3X3` group out of
the energy, but the bond between the second and the third atom of the group stayed in (folder
`g3x3_bond_second_third_atom/`).

## Versions

- Current CP2K master: commit a959cb8435 (22 Dec 2026), run folder `runs_current_master/`.
- Pull request: the same commit plus the two commits of the pull request, run folder `runs_pull_request/`.
- Both built with GCC 14.3, OpenMPI, release build (`psmp`), run with 1 OpenMP thread.

## Test set

The set is written by `make_inputs.py` and was fixed before the runs. Cases were only added later (marked in
`make_inputs.py`), none was removed. 72 test cases, each run with 1 and 2 MPI ranks (144 runs):

- Set "regtest", 31 cases: every input of the CP2K regression tests with a `&RESTRAINT` section inside
  `MOTION%CONSTRAINT` (found with `grep -rl "&RESTRAINT" tests/`; `skipped_inputs.txt` lists the four inputs in which
  the word belongs to another section). Changed: `RUN_TYPE DEBUG`, `STRESS_TENSOR ANALYTICAL`.
- Set "own", 41 cases: 32 flexible water molecules in a cubic and in a triclinic cell with one kind of restraint
  in each case (G3X3, G4X6, distances inside a molecule and between molecules, also through a periodic image, distance
  between centres of molecules, angle, torsion, coordination numbers, difference of two distances, restraints
  with one fixed atom, position restraints), two of them with Quickstep (GFN1-xTB); one NH3 molecule with G4X6; 108
  argon atoms with a restraint on `QPARM`.

Every test case is a pair of `RUN_TYPE DEBUG` inputs: `rv_<case>.inp` with the restraints and
`rv_<case>_norestraint.inp` with the `&RESTRAINT` sections removed. The reference for the restraint part of the
stress is the numerical stress with restraint minus the numerical stress without. A run is "right" if the analytic
restraint part agrees with this reference within 0.2 % of its largest element (the limit of `RUN_TYPE DEBUG`).

Changes of the set after the first runs: the two `QPARM` cases were added (`cases_added_after_review.txt` in the run
folders). In the five cases that start from a restart file (`H2O-restraint_2`, `H2O-restraint_2r`,
`2gly_IT-NEB-CV-res`, `H2O-fixd-rest-2`, `nh3_wat-restraint-fixd-4`) the run without restraint first read the
restraints back from the restart file; its input now has `RESTART_CONSTRAINT F`. All runs of this folder were made
after these changes.

## Result

`table_all_cases.md` lists all 144 runs.

| | runs |
|---|---|
| restraint gives stress at the start geometry | 108 |
| of these right with the current CP2K master | 0 |
| of these right with the pull request | 98 |
| restraint gives no stress at the start geometry (cannot show the error) | 28 |
| not run | 8 |

Not right with the pull request (10 runs, 5 cases):

- `position_restraint_three_atoms_cubic`, `position_restraint_three_atoms_triclinic`, `H2O-fixd-rest-2`,
  `nh3_wat-restraint-fixd-4`: position restraints of `&FIXED_ATOMS`, not changed by the pull request (see above).
- `2gly_IT-NEB-CV`: a torsion that is exactly 180 degrees away from its requested value. The restraint energy has a
  kink there (periodic difference of the torsion), so neither the numerical derivative of `RUN_TYPE DEBUG` nor the
  central difference of the pull request is defined at this geometry.

Not run (8 runs, 4 cases):

- `g4x6_two_molecules_cubic`, `g4x6_two_molecules_triclinic`, `xtb_g3x3_and_distance_cubic`: CP2K stops in the setup
  of a G3X3 or G4X6 group with `INTERMOLECULAR` ("Error in constraints setup"), with both builds. This is another
  error (CP2K pull request 7288).
- `qparm_all_atoms_include_images`: `QPARM` with `INCLUDE_IMAGES` works only in an orthorhombic cell, so the
  numerical stress of `RUN_TYPE DEBUG`, which changes single elements of the cell matrix, stops with both builds
  (see the error message above).

`table_energy_volume_and_npt.md` has two more tests:

- Energy-volume curve of 32 water molecules with a G3X3 restraint in every molecule (`ev_curve/`): the pressure
  -dE/dV from seven energies against the analytic pressure.
- NPT molecular dynamics of 256 water molecules at 300 K and 1 bar for 20 ps (`npt/`). The potential inside a
  molecule is written once as a G3X3 restraint and once with force-field terms only (bond and Urey-Bradley); both
  inputs give the same energy and forces at the start.

| | reference | the current CP2K master | pull request |
|---|---|---|---|
| pressure of 32 water molecules with G3X3 restraints [bar] | -5296.71 (-dE/dV) | 27176.00 | -5296.40 |
| density from NPT, mean of 10-20 ps [g/cm^3] | 1.0234 (force-field terms only) | 0.0001 (the cell expands without limit) | 1.0204 |

## Files

- `make_inputs.py <CP2K source tree>`: writes all inputs into the current (empty) folder.
- `run_debug_set.sh <cp2k.psmp> <CP2K data folder>`: runs the 144 DEBUG runs and their controls.
- `run_ev_curve_and_npt.sh <cp2k.psmp> <CP2K data folder>`: energy-volume curve and NPT.
- `make_table.py <runs of the current master> <runs of the pull request>`: writes `table_all_cases.md`.
- `make_ev_and_npt_table.py <runs of the current master> <runs of the pull request>`: writes
  `table_energy_volume_and_npt.md`.
- `runs_current_master/`, `runs_pull_request/`: `case_list.txt`, the generated inputs and all outputs. Every CP2K
  output is compressed with xz (`<name>.out.xz`; the two table scripts read these files directly); the `.ener` and
  `.cell` files of the NPT runs are plain text. Restart files are not included.
- `regtest_inputs_of_the_pull_request/`: the two regression tests that the pull request adds, each run twice with
  both builds.
- `g3x3_bond_second_third_atom/`: one water molecule with force-field bonds O-H, O-H and H-H, with and without a
  `&G3X3` group, both builds (number of bonds and energy in the outputs).
- `qparm_include_images_error_message/`: a restraint on `QPARM` with `INCLUDE_IMAGES` in an energy and force run
  with the analytic stress tensor, both builds.
- `neutral_paths.py`: was run once over this folder; it replaced the account name and the scratch path of the
  cluster, which CP2K prints in every output, by `user` and `/scratch/...`.

## How to run it again

```
mkdir runs && cd runs
python3 ../make_inputs.py <CP2K source tree of the current master>
../run_debug_set.sh <path>/cp2k.psmp <CP2K source tree>/data
../run_ev_curve_and_npt.sh <path>/cp2k.psmp <CP2K source tree>/data
cd .. && python3 make_table.py <runs with the current master> <runs with the pull request>
```

The DEBUG runs take about one second each, the NPT runs about 15 minutes each on one core.
