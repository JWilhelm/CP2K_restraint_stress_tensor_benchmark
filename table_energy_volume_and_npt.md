# Energy-volume curve and constant-pressure molecular dynamics

## Pressure of the potential energy, 32 water molecules with a G3X3 restraint in every molecule

Reference: -dE/dV from seven single-point energies (cell and atoms scaled together). CP2K: one third of the trace of the analytic stress tensor. The control has the same G3X3 groups as constraints, so no restraint energy.

| run | -dE/dV [bar] | CP2K, the current master [bar] | CP2K, pull request [bar] |
|---|---|---|---|
| with restraint | -5296.71 (build of the current CP2K master), -5296.71 (build of the pull request) | 27176.00 | -5296.40 |
| control without restraint | 27175.69 (build of the current CP2K master), 27175.69 (build of the pull request) | 27176.00 | 27176.00 |

## NPT molecular dynamics, 256 water molecules, 300 K, 1 bar, 20 ps

The potential inside a molecule is K [(r_OH1 - a)^2 + (r_OH2 - a)^2 + (r_HH - c)^2], written once as a G3X3 restraint and once with force-field terms only (bond and Urey-Bradley). Both inputs give the same energy and forces (npt/*_forces_at_start.out); only the stress tensor of the restraint differs.

| run | CP2K | steps done | volume at the end [angstrom^3] | mean volume 10-20 ps [angstrom^3] | density 10-20 ps [g/cm^3] | remark |
|---|---|---|---|---|---|---|
| force-field terms only (reference) | the current master | 40000 | 7468 | 7483 | 1.0234 |  |
| force-field terms only (reference) | pull request | 40000 | 7468 | 7483 | 1.0234 |  |
| G3X3 restraint | the current master | 40000 | 1.387e+08 | 1.394e+08 | 0.0001 |  |
| G3X3 restraint | pull request | 40000 | 7491 | 7505 | 1.0204 |  |

Start geometry, the current master: energy -1.511460387258 Ha (restraint) and -1.511460387258 Ha (force field only); 1/3 trace of the analytic stress tensor 27011.5 bar (restraint) and 173401.9 bar (force field only).

Start geometry, pull request: energy -1.511460387258 Ha (restraint) and -1.511460387258 Ha (force field only); 1/3 trace of the analytic stress tensor 173401.9 bar (restraint) and 173401.9 bar (force field only).
