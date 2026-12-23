# Stress tensor of restraints: table of all test cases

Restraint part of CP2K's virial pv (stress tensor = -pv / volume), largest element in Hartree. Reference: numerical stress tensor of RUN_TYPE DEBUG (central difference of the energy, cell matrix elements changed by 0.001 bohr), run with restraint minus run with the restraint sections removed. Pressure = trace(pv) / (3 volume) of the restraint part. Each case was run with 1 and 2 MPI ranks.

## Counts

| set | periodic cell | runs (case x ranks) | restraint gives no stress at the start geometry | not run | wrong with the current CP2K master | wrong with the pull request |
|---|---|---|---|---|---|---|
| own | yes | 82 | 0 | 8 | 74 | 4 |
| regtest | no | 6 | 0 | 0 | 6 | 0 |
| regtest | yes | 56 | 28 | 0 | 28 | 6 |

## All test cases

| set | case | restraint | periodic | MPI ranks | reference: largest element of pv [Ha] | largest error, current CP2K master [Ha] | largest error, pull request [Ha] | pressure of the restraint part: reference / current CP2K master / pull request [bar] | current CP2K master | pull request | analytic pv without restraint, both builds | remark |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| regtest | c60_pl_pl_angl1_restr | COLLECTIVE | yes | 1 | 7.797e+00 | 7.8e+00 | 2.9e-08 | - | wrong | right | identical |  |
| regtest | c60_pl_pl_angl1_restr | COLLECTIVE | yes | 2 | 7.797e+00 | 7.8e+00 | 2.9e-08 | - | wrong | right | identical |  |
| regtest | c60_pl_pl_angl2_restr | COLLECTIVE | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | - | no stress | no stress | identical |  |
| regtest | c60_pl_pl_angl2_restr | COLLECTIVE | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | - | no stress | no stress | identical |  |
| regtest | H2O-fixd-rest-2 | FIXED_ATOMS | yes | 1 | 7.268e-01 | 7.3e-01 | 7.3e-01 | -937.41 / 0.00 / 0.00 | wrong | wrong | identical |  |
| regtest | H2O-fixd-rest-2 | FIXED_ATOMS | yes | 2 | 7.268e-01 | 7.3e-01 | 7.3e-01 | -937.41 / 0.00 / 0.00 | wrong | wrong | identical |  |
| regtest | H2O-fixd-rest | FIXED_ATOMS | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-fixd-rest | FIXED_ATOMS | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-restraint_1 | COLLECTIVE | yes | 1 | 4.800e-11 | 4.8e-11 | 4.8e-11 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-restraint_1 | COLLECTIVE | yes | 2 | 4.800e-11 | 4.8e-11 | 4.8e-11 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-restraint_1_ext | COLLECTIVE | yes | 1 | 4.800e-11 | 4.8e-11 | 4.8e-11 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-restraint_1_ext | COLLECTIVE | yes | 2 | 4.800e-11 | 4.8e-11 | 4.8e-11 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-restraint_2 | COLLECTIVE | yes | 1 | 4.971e-02 | 5.0e-02 | 1.0e-10 | -114.97 / 0.00 / -114.97 | wrong | right | identical |  |
| regtest | H2O-restraint_2 | COLLECTIVE | yes | 2 | 4.971e-02 | 5.0e-02 | 1.0e-10 | -114.97 / 0.00 / -114.97 | wrong | right | identical |  |
| regtest | nh3_r4x6_ext | G4X6 | yes | 1 | 2.342e-03 | 2.3e-03 | 2.4e-11 | - | wrong | right | identical |  |
| regtest | nh3_r4x6_ext | G4X6 | yes | 2 | 2.342e-03 | 2.3e-03 | 2.4e-11 | - | wrong | right | identical |  |
| regtest | voronoiipz | COLLECTIVE | no | 1 | 4.070e-03 | 4.1e-03 | 4.5e-10 | - | wrong | right | identical |  |
| regtest | voronoiipz | COLLECTIVE | no | 2 | 4.070e-03 | 4.1e-03 | 4.5e-10 | - | wrong | right | identical |  |
| regtest | water_3_dist_2_restr | COLLECTIVE | yes | 1 | 2.230e-10 | 2.2e-10 | 2.2e-10 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | water_3_dist_2_restr | COLLECTIVE | yes | 2 | 2.230e-10 | 2.2e-10 | 2.2e-10 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | water_3_rg3x3_ext | G3X3 | yes | 1 | 4.983e-03 | 5.0e-03 | 5.0e-12 | 7.87 / 0.00 / 7.87 | wrong | right | identical |  |
| regtest | water_3_rg3x3_ext | G3X3 | yes | 2 | 4.983e-03 | 5.0e-03 | 5.0e-12 | 7.87 / 0.00 / 7.87 | wrong | right | identical |  |
| regtest | H2O-32_SPME_fixed_clv | COLLECTIVE | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-32_SPME_fixed_clv | COLLECTIVE | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-32_SPME_fixed_cross_clv | COLLECTIVE | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-32_SPME_fixed_cross_clv | COLLECTIVE | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-meta-combine | COLLECTIVE | yes | 1 | 3.700e-11 | 3.7e-11 | 3.7e-11 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-meta-combine | COLLECTIVE | yes | 2 | 3.700e-11 | 3.7e-11 | 3.7e-11 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | H2O-restraint | COLLECTIVE | yes | 1 | 3.383e-04 | 3.4e-04 | 4.8e-11 | 0.52 / 0.00 / 0.52 | wrong | right | identical |  |
| regtest | H2O-restraint | COLLECTIVE | yes | 2 | 3.383e-04 | 3.4e-04 | 4.8e-11 | 0.52 / 0.00 / 0.52 | wrong | right | identical |  |
| regtest | H2O-restraint_2 | COLLECTIVE | yes | 1 | 6.213e-05 | 6.2e-05 | 1.5e-11 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| regtest | H2O-restraint_2 | COLLECTIVE | yes | 2 | 6.213e-05 | 6.2e-05 | 1.5e-11 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| regtest | H2O-restraint_2r | COLLECTIVE | yes | 1 | 6.081e-03 | 6.1e-03 | 1.2e-11 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| regtest | H2O-restraint_2r | COLLECTIVE | yes | 2 | 6.081e-03 | 6.1e-03 | 1.2e-11 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| regtest | H2O-restraint_3x3 | G3X3 | yes | 1 | 2.741e-02 | 2.7e-02 | 2.1e-11 | 43.27 / 0.00 / 43.27 | wrong | right | identical |  |
| regtest | H2O-restraint_3x3 | G3X3 | yes | 2 | 2.741e-02 | 2.7e-02 | 2.1e-11 | 43.27 / 0.00 / 43.27 | wrong | right | identical |  |
| regtest | ethene-ck-restraint | COLLECTIVE | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | ethene-ck-restraint | COLLECTIVE | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | ethene-restraint | COLLECTIVE | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | ethene-restraint | COLLECTIVE | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | ethene-restraint2 | COLLECTIVE | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | ethene-restraint2 | COLLECTIVE | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | nh3-restraint-fixd | FIXED_ATOMS | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | - | no stress | no stress | identical |  |
| regtest | nh3-restraint-fixd | FIXED_ATOMS | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | - | no stress | no stress | identical |  |
| regtest | nh3-restraint4x6 | G4X6 | yes | 1 | 2.342e-02 | 2.3e-02 | 2.5e-10 | - | wrong | right | identical |  |
| regtest | nh3-restraint4x6 | G4X6 | yes | 2 | 2.342e-02 | 2.3e-02 | 2.5e-10 | - | wrong | right | identical |  |
| regtest | nh3_wat-restraint-fixd-3 | FIXED_ATOMS | yes | 1 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | nh3_wat-restraint-fixd-3 | FIXED_ATOMS | yes | 2 | 0.000e+00 | 0.0e+00 | 0.0e+00 | 0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | nh3_wat-restraint-fixd-4 | FIXED_ATOMS | yes | 1 | 9.465e-03 | 9.5e-03 | 9.5e-03 | 52.81 / 0.00 / 0.00 | wrong | wrong | identical |  |
| regtest | nh3_wat-restraint-fixd-4 | FIXED_ATOMS | yes | 2 | 9.465e-03 | 9.5e-03 | 9.5e-03 | 52.81 / 0.00 / 0.00 | wrong | wrong | identical |  |
| regtest | water_tip4p_fixed_atom | G3X3 | yes | 1 | 3.590e-01 | 3.6e-01 | 9.1e-11 | - | wrong | right | identical |  |
| regtest | water_tip4p_fixed_atom | G3X3 | yes | 2 | 3.590e-01 | 3.6e-01 | 9.1e-11 | - | wrong | right | identical |  |
| regtest | NaCl_fe | COLLECTIVE | yes | 1 | 1.335e-09 | 1.3e-09 | 1.3e-09 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | NaCl_fe | COLLECTIVE | yes | 2 | 1.335e-09 | 1.3e-09 | 1.3e-09 | -0.00 / 0.00 / 0.00 | no stress | no stress | identical |  |
| regtest | 2gly_IT-NEB-CV-res | COLLECTIVE | yes | 1 | 6.244e-02 | 6.2e-02 | 5.0e-08 | - | wrong | right | identical |  |
| regtest | 2gly_IT-NEB-CV-res | COLLECTIVE | yes | 2 | 6.244e-02 | 6.2e-02 | 5.0e-08 | - | wrong | right | identical |  |
| regtest | 2gly_IT-NEB-CV | COLLECTIVE | yes | 1 | 1.877e-03 | 1.9e-03 | 1.5e-03 | - | wrong | wrong | identical |  |
| regtest | 2gly_IT-NEB-CV | COLLECTIVE | yes | 2 | 1.877e-03 | 1.9e-03 | 1.5e-03 | - | wrong | wrong | identical |  |
| regtest | N3-rp_colvar | COLLECTIVE | no | 1 | 6.381e+00 | 6.4e+00 | 2.1e-07 | - | wrong | right | identical |  |
| regtest | N3-rp_colvar | COLLECTIVE | no | 2 | 6.381e+00 | 6.4e+00 | 2.1e-07 | - | wrong | right | identical |  |
| regtest | h2po4 | COLLECTIVE+FIXED_ATOMS | no | 1 | 2.193e-02 | 2.2e-02 | 4.3e-10 | -207.74 / 0.00 / -207.74 | wrong | right | identical |  |
| regtest | h2po4 | COLLECTIVE+FIXED_ATOMS | no | 2 | 2.193e-02 | 2.2e-02 | 4.3e-10 | -207.74 / 0.00 / -207.74 | wrong | right | identical |  |
| own | g3x3_all_molecules_cubic | G3X3 in every molecule | yes | 1 | 7.672e-01 | 7.7e-01 | 4.5e-09 | -32472.40 / 0.00 / -32472.40 | wrong | right | identical |  |
| own | g3x3_all_molecules_cubic | G3X3 in every molecule | yes | 2 | 7.672e-01 | 7.7e-01 | 4.5e-09 | -32472.40 / 0.00 / -32472.40 | wrong | right | identical |  |
| own | g3x3_all_molecules_triclinic | G3X3 in every molecule | yes | 1 | 1.248e+00 | 1.2e+00 | 4.3e-09 | -46081.65 / 0.00 / -46081.65 | wrong | right | identical |  |
| own | g3x3_all_molecules_triclinic | G3X3 in every molecule | yes | 2 | 1.248e+00 | 1.2e+00 | 4.3e-09 | -46081.65 / 0.00 / -46081.65 | wrong | right | identical |  |
| own | g4x6_two_molecules_cubic | G4X6 between two molecules | yes | 1 | - | - | - | - | not run | not run | - | with restraint stopped: Error in constraints setup! A constrained has been defined for a molecule type, but the atoms specified in the constraint and the atoms defined for the molecule DO NOT match! This could be very probable due to a wrong connectivity |
| own | g4x6_two_molecules_cubic | G4X6 between two molecules | yes | 2 | - | - | - | - | not run | not run | - | with restraint stopped: Error in constraints setup! A constrained has been defined for a molecule type, but the atoms specified in the constraint and the atoms defined for the molecule DO NOT match! This could be very probable due to a wrong connectivity |
| own | g4x6_two_molecules_triclinic | G4X6 between two molecules | yes | 1 | - | - | - | - | not run | not run | - | with restraint stopped: Error in constraints setup! A constrained has been defined for a molecule type, but the atoms specified in the constraint and the atoms defined for the molecule DO NOT match! This could be very probable due to a wrong connectivity |
| own | g4x6_two_molecules_triclinic | G4X6 between two molecules | yes | 2 | - | - | - | - | not run | not run | - | with restraint stopped: Error in constraints setup! A constrained has been defined for a molecule type, but the atoms specified in the constraint and the atoms defined for the molecule DO NOT match! This could be very probable due to a wrong connectivity |
| own | distance_in_every_molecule_cubic | distance O-H in every molecule | yes | 1 | 2.013e-01 | 2.0e-01 | 6.3e-10 | -7798.27 / 0.00 / -7798.27 | wrong | right | identical |  |
| own | distance_in_every_molecule_cubic | distance O-H in every molecule | yes | 2 | 2.013e-01 | 2.0e-01 | 6.3e-10 | -7798.27 / 0.00 / -7798.27 | wrong | right | identical |  |
| own | distance_in_every_molecule_triclinic | distance O-H in every molecule | yes | 1 | 2.565e-01 | 2.6e-01 | 6.6e-10 | -8740.22 / 0.00 / -8740.22 | wrong | right | identical |  |
| own | distance_in_every_molecule_triclinic | distance O-H in every molecule | yes | 2 | 2.565e-01 | 2.6e-01 | 6.6e-10 | -8740.22 / 0.00 / -8740.22 | wrong | right | identical |  |
| own | distance_two_molecules_cubic | distance O-O of two molecules | yes | 1 | 1.792e-01 | 1.8e-01 | 1.9e-10 | 3708.65 / 0.00 / 3708.65 | wrong | right | identical |  |
| own | distance_two_molecules_cubic | distance O-O of two molecules | yes | 2 | 1.792e-01 | 1.8e-01 | 1.9e-10 | 3708.65 / 0.00 / 3708.65 | wrong | right | identical |  |
| own | distance_two_molecules_triclinic | distance O-O of two molecules | yes | 1 | 1.752e-01 | 1.8e-01 | 2.1e-10 | 3695.77 / 0.00 / 3695.77 | wrong | right | identical |  |
| own | distance_two_molecules_triclinic | distance O-O of two molecules | yes | 2 | 1.752e-01 | 1.8e-01 | 2.1e-10 | 3695.77 / 0.00 / 3695.77 | wrong | right | identical |  |
| own | distance_two_molecules_other_image_cubic | distance O-O of two molecules given in different periodic images | yes | 1 | 1.052e-01 | 1.1e-01 | 2.0e-10 | 3039.99 / 0.00 / 3039.99 | wrong | right | identical |  |
| own | distance_two_molecules_other_image_cubic | distance O-O of two molecules given in different periodic images | yes | 2 | 1.052e-01 | 1.1e-01 | 2.0e-10 | 3039.99 / 0.00 / 3039.99 | wrong | right | identical |  |
| own | distance_two_molecules_other_image_triclinic | distance O-O of two molecules given in different periodic images | yes | 1 | 1.055e-01 | 1.1e-01 | 2.0e-10 | 2820.19 / 0.00 / 2820.19 | wrong | right | identical |  |
| own | distance_two_molecules_other_image_triclinic | distance O-O of two molecules given in different periodic images | yes | 2 | 1.055e-01 | 1.1e-01 | 2.0e-10 | 2820.19 / 0.00 / 2820.19 | wrong | right | identical |  |
| own | distance_centres_two_molecules_cubic | distance between the centres of two molecules | yes | 1 | 1.625e-01 | 1.6e-01 | 2.2e-10 | 4564.38 / 0.00 / 4564.38 | wrong | right | identical |  |
| own | distance_centres_two_molecules_cubic | distance between the centres of two molecules | yes | 2 | 1.625e-01 | 1.6e-01 | 2.2e-10 | 4564.38 / 0.00 / 4564.38 | wrong | right | identical |  |
| own | distance_centres_two_molecules_triclinic | distance between the centres of two molecules | yes | 1 | 1.492e-01 | 1.5e-01 | 2.2e-10 | 4457.50 / 0.00 / 4457.50 | wrong | right | identical |  |
| own | distance_centres_two_molecules_triclinic | distance between the centres of two molecules | yes | 2 | 1.492e-01 | 1.5e-01 | 2.2e-10 | 4457.50 / 0.00 / 4457.50 | wrong | right | identical |  |
| own | distance_centres_two_molecules_other_image_cubic | distance between the centres of two molecules given in different periodic images | yes | 1 | 1.055e-01 | 1.1e-01 | 2.4e-10 | 3122.19 / 0.00 / 3122.19 | wrong | right | identical |  |
| own | distance_centres_two_molecules_other_image_cubic | distance between the centres of two molecules given in different periodic images | yes | 2 | 1.055e-01 | 1.1e-01 | 2.4e-10 | 3122.19 / 0.00 / 3122.19 | wrong | right | identical |  |
| own | distance_centres_two_molecules_other_image_triclinic | distance between the centres of two molecules given in different periodic images | yes | 1 | 9.933e-02 | 9.9e-02 | 2.4e-10 | 2745.11 / 0.00 / 2745.11 | wrong | right | identical |  |
| own | distance_centres_two_molecules_other_image_triclinic | distance between the centres of two molecules given in different periodic images | yes | 2 | 9.933e-02 | 9.9e-02 | 2.4e-10 | 2745.11 / 0.00 / 2745.11 | wrong | right | identical |  |
| own | angle_three_molecules_cubic | angle O-O-O of three molecules | yes | 1 | 3.609e-02 | 3.6e-02 | 4.6e-11 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| own | angle_three_molecules_cubic | angle O-O-O of three molecules | yes | 2 | 3.609e-02 | 3.6e-02 | 4.6e-11 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| own | angle_three_molecules_triclinic | angle O-O-O of three molecules | yes | 1 | 3.770e-02 | 3.8e-02 | 4.9e-11 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| own | angle_three_molecules_triclinic | angle O-O-O of three molecules | yes | 2 | 3.770e-02 | 3.8e-02 | 4.9e-11 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| own | angle_two_molecules_other_image_cubic | angle H-O-O of two molecules given in different periodic images | yes | 1 | 6.181e-03 | 6.2e-03 | 1.3e-11 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | angle_two_molecules_other_image_cubic | angle H-O-O of two molecules given in different periodic images | yes | 2 | 6.181e-03 | 6.2e-03 | 1.3e-11 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | angle_two_molecules_other_image_triclinic | angle H-O-O of two molecules given in different periodic images | yes | 1 | 6.167e-03 | 6.2e-03 | 1.0e-11 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | angle_two_molecules_other_image_triclinic | angle H-O-O of two molecules given in different periodic images | yes | 2 | 6.167e-03 | 6.2e-03 | 1.0e-11 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_cubic | torsion H-O-O-H of two molecules | yes | 1 | 9.713e-02 | 9.7e-02 | 1.4e-08 | -0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_cubic | torsion H-O-O-H of two molecules | yes | 2 | 9.713e-02 | 9.7e-02 | 1.4e-08 | -0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_triclinic | torsion H-O-O-H of two molecules | yes | 1 | 1.017e-01 | 1.0e-01 | 1.7e-08 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_triclinic | torsion H-O-O-H of two molecules | yes | 2 | 1.017e-01 | 1.0e-01 | 1.7e-08 | 0.00 / 0.00 / -0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_other_image_cubic | torsion H-O-O-H of two molecules given in different periodic images | yes | 1 | 9.214e-02 | 9.2e-02 | 1.1e-08 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_other_image_cubic | torsion H-O-O-H of two molecules given in different periodic images | yes | 2 | 9.214e-02 | 9.2e-02 | 1.1e-08 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_other_image_triclinic | torsion H-O-O-H of two molecules given in different periodic images | yes | 1 | 9.174e-02 | 9.2e-02 | 6.3e-09 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | torsion_two_molecules_other_image_triclinic | torsion H-O-O-H of two molecules given in different periodic images | yes | 2 | 9.174e-02 | 9.2e-02 | 6.3e-09 | 0.00 / 0.00 / 0.00 | wrong | right | identical |  |
| own | coordination_one_pair_cubic | coordination number of one O with the two H of a neighbour | yes | 1 | 1.301e-01 | 1.3e-01 | 8.2e-10 | -3335.45 / 0.00 / -3335.45 | wrong | right | identical |  |
| own | coordination_one_pair_cubic | coordination number of one O with the two H of a neighbour | yes | 2 | 1.301e-01 | 1.3e-01 | 8.2e-10 | -3335.45 / 0.00 / -3335.45 | wrong | right | identical |  |
| own | coordination_one_pair_triclinic | coordination number of one O with the two H of a neighbour | yes | 1 | 1.241e-01 | 1.2e-01 | 5.1e-10 | -3229.98 / 0.00 / -3229.98 | wrong | right | identical |  |
| own | coordination_one_pair_triclinic | coordination number of one O with the two H of a neighbour | yes | 2 | 1.241e-01 | 1.2e-01 | 5.1e-10 | -3229.98 / 0.00 / -3229.98 | wrong | right | identical |  |
| own | coordination_one_oxygen_all_hydrogens_cubic | coordination number of one O with all H (neighbours in other periodic images) | yes | 1 | 6.390e-02 | 6.4e-02 | 1.1e-09 | -2698.30 / 0.00 / -2698.30 | wrong | right | identical |  |
| own | coordination_one_oxygen_all_hydrogens_cubic | coordination number of one O with all H (neighbours in other periodic images) | yes | 2 | 6.390e-02 | 6.4e-02 | 1.1e-09 | -2698.30 / 0.00 / -2698.30 | wrong | right | identical |  |
| own | coordination_one_oxygen_all_hydrogens_triclinic | coordination number of one O with all H (neighbours in other periodic images) | yes | 1 | 6.928e-02 | 6.9e-02 | 1.2e-09 | -2749.38 / 0.00 / -2749.38 | wrong | right | identical |  |
| own | coordination_one_oxygen_all_hydrogens_triclinic | coordination number of one O with all H (neighbours in other periodic images) | yes | 2 | 6.928e-02 | 6.9e-02 | 1.2e-09 | -2749.38 / 0.00 / -2749.38 | wrong | right | identical |  |
| own | coordination_all_oxygens_all_hydrogens_cubic | coordination number of all O with all H (neighbours in other periodic images) | yes | 1 | 4.894e-01 | 4.9e-01 | 7.8e-09 | -20939.77 / 0.00 / -20939.77 | wrong | right | identical |  |
| own | coordination_all_oxygens_all_hydrogens_cubic | coordination number of all O with all H (neighbours in other periodic images) | yes | 2 | 4.894e-01 | 4.9e-01 | 7.8e-09 | -20939.77 / 0.00 / -20939.77 | wrong | right | identical |  |
| own | coordination_all_oxygens_all_hydrogens_triclinic | coordination number of all O with all H (neighbours in other periodic images) | yes | 1 | 5.640e-01 | 5.6e-01 | 8.0e-09 | -23197.28 / 0.00 / -23197.28 | wrong | right | identical |  |
| own | coordination_all_oxygens_all_hydrogens_triclinic | coordination number of all O with all H (neighbours in other periodic images) | yes | 2 | 5.640e-01 | 5.6e-01 | 8.0e-09 | -23197.28 / 0.00 / -23197.28 | wrong | right | identical |  |
| own | difference_of_two_distances_cubic | COMBINE_COLVAR, difference of the distances O-H and H-O (proton transfer) | yes | 1 | 3.947e-03 | 3.9e-03 | 9.0e-12 | -52.66 / 0.00 / -52.66 | wrong | right | identical |  |
| own | difference_of_two_distances_cubic | COMBINE_COLVAR, difference of the distances O-H and H-O (proton transfer) | yes | 2 | 3.947e-03 | 3.9e-03 | 8.0e-12 | -52.66 / 0.00 / -52.66 | wrong | right | identical |  |
| own | difference_of_two_distances_triclinic | COMBINE_COLVAR, difference of the distances O-H and H-O (proton transfer) | yes | 1 | 2.053e-03 | 2.1e-03 | 9.0e-12 | -26.20 / 0.00 / -26.20 | wrong | right | identical |  |
| own | difference_of_two_distances_triclinic | COMBINE_COLVAR, difference of the distances O-H and H-O (proton transfer) | yes | 2 | 2.053e-03 | 2.1e-03 | 9.0e-12 | -26.20 / 0.00 / -26.20 | wrong | right | identical |  |
| own | distance_two_molecules_one_atom_fixed_cubic | distance O-O of two molecules, one of the two atoms is a fixed atom | yes | 1 | 1.792e-01 | 1.8e-01 | 1.9e-10 | 3708.65 / 0.00 / 3708.65 | wrong | right | identical |  |
| own | distance_two_molecules_one_atom_fixed_cubic | distance O-O of two molecules, one of the two atoms is a fixed atom | yes | 2 | 1.792e-01 | 1.8e-01 | 1.9e-10 | 3708.65 / 0.00 / 3708.65 | wrong | right | identical |  |
| own | distance_two_molecules_one_atom_fixed_triclinic | distance O-O of two molecules, one of the two atoms is a fixed atom | yes | 1 | 1.752e-01 | 1.8e-01 | 2.1e-10 | 3695.77 / 0.00 / 3695.77 | wrong | right | identical |  |
| own | distance_two_molecules_one_atom_fixed_triclinic | distance O-O of two molecules, one of the two atoms is a fixed atom | yes | 2 | 1.752e-01 | 1.8e-01 | 2.1e-10 | 3695.77 / 0.00 / 3695.77 | wrong | right | identical |  |
| own | g3x3_all_molecules_one_atom_fixed_cubic | G3X3 in every molecule, one atom is a fixed atom | yes | 1 | 7.672e-01 | 7.7e-01 | 4.5e-09 | -32472.40 / 0.00 / -32472.40 | wrong | right | identical |  |
| own | g3x3_all_molecules_one_atom_fixed_cubic | G3X3 in every molecule, one atom is a fixed atom | yes | 2 | 7.672e-01 | 7.7e-01 | 4.5e-09 | -32472.40 / 0.00 / -32472.40 | wrong | right | identical |  |
| own | g3x3_all_molecules_one_atom_fixed_triclinic | G3X3 in every molecule, one atom is a fixed atom | yes | 1 | 1.248e+00 | 1.2e+00 | 4.3e-09 | -46081.65 / 0.00 / -46081.65 | wrong | right | identical |  |
| own | g3x3_all_molecules_one_atom_fixed_triclinic | G3X3 in every molecule, one atom is a fixed atom | yes | 2 | 1.248e+00 | 1.2e+00 | 4.3e-09 | -46081.65 / 0.00 / -46081.65 | wrong | right | identical |  |
| own | position_restraint_three_atoms_cubic | FIXED_ATOMS with RESTRAINT (position restraint), three atoms | yes | 1 | 4.284e-01 | 4.3e-01 | 4.3e-01 | -8832.94 / 0.00 / 0.00 | wrong | wrong | identical |  |
| own | position_restraint_three_atoms_cubic | FIXED_ATOMS with RESTRAINT (position restraint), three atoms | yes | 2 | 4.284e-01 | 4.3e-01 | 4.3e-01 | -8832.94 / 0.00 / 0.00 | wrong | wrong | identical |  |
| own | position_restraint_three_atoms_triclinic | FIXED_ATOMS with RESTRAINT (position restraint), three atoms | yes | 1 | 4.196e-01 | 4.2e-01 | 4.2e-01 | -7825.79 / 0.00 / 0.00 | wrong | wrong | identical |  |
| own | position_restraint_three_atoms_triclinic | FIXED_ATOMS with RESTRAINT (position restraint), three atoms | yes | 2 | 4.196e-01 | 4.2e-01 | 4.2e-01 | -7825.79 / 0.00 / 0.00 | wrong | wrong | identical |  |
| own | xtb_g3x3_and_distance_cubic | Quickstep GFN1-xTB: G3X3 in one molecule and distance O-O of two molecules | yes | 1 | - | - | - | - | not run | not run | - | with restraint stopped: Error in constraints setup! A constraint has been defined for a molecule type, but the atoms specified in the constraint and the atoms defined for the molecule DO NOT match! This could be very probable due to a wrong connectivity, |
| own | xtb_g3x3_and_distance_cubic | Quickstep GFN1-xTB: G3X3 in one molecule and distance O-O of two molecules | yes | 2 | - | - | - | - | not run | not run | - | with restraint stopped: Error in constraints setup! A constraint has been defined for a molecule type, but the atoms specified in the constraint and the atoms defined for the molecule DO NOT match! This could be very probable due to a wrong connectivity, |
| own | nh3_g4x6_triclinic | G4X6 in one NH3 molecule, triclinic cell | yes | 1 | 2.342e-02 | 2.3e-02 | 2.5e-10 | - | wrong | right | identical |  |
| own | nh3_g4x6_triclinic | G4X6 in one NH3 molecule, triclinic cell | yes | 2 | 2.342e-02 | 2.3e-02 | 2.5e-10 | - | wrong | right | identical |  |
| own | xtb_distance_and_angle_cubic | Quickstep GFN1-xTB: distance O-O of two molecules and angle O-O-O of three molecules | yes | 1 | 1.522e-01 | 1.5e-01 | 2.1e-10 | 3708.65 / 0.00 / 3708.65 | wrong | right | identical |  |
| own | xtb_distance_and_angle_cubic | Quickstep GFN1-xTB: distance O-O of two molecules and angle O-O-O of three molecules | yes | 2 | 1.522e-01 | 1.5e-01 | 2.1e-10 | 3708.65 / 0.00 / 3708.65 | wrong | right | identical |  |
| own | qparm_all_atoms | QPARM (Steinhardt order parameter, L = 6) of 108 argon atoms | yes | 1 | 2.601e-03 | 2.6e-03 | 1.3e-10 | - | wrong | right | identical |  |
| own | qparm_all_atoms | QPARM (Steinhardt order parameter, L = 6) of 108 argon atoms | yes | 2 | 2.601e-03 | 2.6e-03 | 1.3e-10 | - | wrong | right | identical |  |
| own | qparm_all_atoms_include_images | QPARM of 108 argon atoms with INCLUDE_IMAGES (neighbours in all periodic images) | yes | 1 | - | - | - | - | not run | not run | identical | with restraint stopped: CPASSERT failed colvar_methods.F:3205 |
| own | qparm_all_atoms_include_images | QPARM of 108 argon atoms with INCLUDE_IMAGES (neighbours in all periodic images) | yes | 2 | - | - | - | - | not run | not run | identical | with restraint stopped: CPASSERT failed colvar_methods.F:3205 |
