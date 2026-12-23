#!/usr/bin/env python3
"""Test set for the stress tensor of restraints in CP2K. The set is fixed by this script before any run.

usage:  python3 make_inputs.py <CP2K source tree>        (run in an empty folder)

It writes
  tests/...             copy of tests/Fist, tests/SE, tests/NEB of the CP2K tree, with the generated inputs
                        next to the regression-test inputs they come from (prefix rv_) and the own cases in
                        tests/Fist/restraint_virial_own/
  case_list.txt         one line per test case: set, folder, case name, kind of restraint
  prerequisites.txt     regression tests that have to be run first because a test case starts from their restart file
  skipped_inputs.txt    regression-test inputs with "&RESTRAINT" that are no test case, with the reason
  ev_curve/             energy as a function of the volume for one case
  npt/                  constant-pressure molecular dynamics of 256 water molecules

Every test case consists of two RUN_TYPE DEBUG inputs that compare the analytic stress tensor with the
numerical one (central difference of the energy, 18 energy evaluations):
  rv_<case>.inp               with the restraints
  rv_<case>_norestraint.inp   the same input with every RESTRAINT section removed from MOTION%CONSTRAINT
                              (the restraints become constraints, which do not act in a DEBUG run); an input
                              that starts from a restart file gets RESTART_CONSTRAINT F, because the restart
                              file holds the constraint sections with their restraints
The difference of the numerical stress of the two runs is the reference for the restraint part.

Set "regtest": every input of the CP2K regression tests that contains "&RESTRAINT" inside "&CONSTRAINT"
(found with grep -rl "&RESTRAINT" tests/). Changed: RUN_TYPE DEBUG, STRESS_TENSOR ANALYTICAL, DEBUG section.
Set "own": 32 flexible water molecules (coordinates of tests/Fist/H2O-32_NPT.inp), cubic cell and a
triclinic cell (cell and coordinates strained together), with one kind of restraint per case; one NH3
molecule with G4X6; 108 argon atoms with a restraint on the QPARM variable.
"""
import os, re, shutil, subprocess, sys

tree = os.path.abspath(sys.argv[1])
ANG = 1.0 / 0.529177210903  # bohr per angstrom

DEBUG_SECTION = """&DEBUG
  DEBUG_FORCES F
  DEBUG_STRESS_TENSOR T
  STOP_ON_MISMATCH F
&END DEBUG
"""

# ----------------------------------------------------------------------------------------------------------
# set "regtest"
# ----------------------------------------------------------------------------------------------------------
def to_debug_stress(text, project, drop_restraints):
    """RUN_TYPE DEBUG, STRESS_TENSOR ANALYTICAL in every FORCE_EVAL, own DEBUG section; optionally without
    the RESTRAINT sections of MOTION%CONSTRAINT. Returns the new text and the number of restraint sections."""
    out, stack, skip_depth, n_restraint = [], [], None, 0
    seen_run_type = seen_project = False
    for line in text.split("\n"):
        words = line.strip().upper().split()
        first = words[0] if words else ""
        if first.startswith("&END"):
            name = stack.pop() if stack else ""
            if skip_depth is not None:
                if len(stack) < skip_depth:
                    skip_depth = None
                continue
            if name == "GLOBAL":
                if not seen_run_type: out.append("  RUN_TYPE DEBUG")
                if not seen_project: out.append("  PROJECT " + project)
            out.append(line)
            continue
        if first.startswith("&"):
            name = first[1:]
            stack.append(name)
            if skip_depth is not None:
                continue
            if name == "DEBUG" and len(stack) == 1:
                skip_depth = len(stack); continue
            if name == "RESTRAINT" and "CONSTRAINT" in stack:
                n_restraint += 1
                if drop_restraints:
                    skip_depth = len(stack); continue
            out.append(line)
            if name == "FORCE_EVAL" and len(stack) == 1:
                out.append("  STRESS_TENSOR ANALYTICAL")
            if name == "EXT_RESTART" and len(stack) == 1 and drop_restraints:
                # the restart file holds the constraint sections with their restraints: use the ones of this input
                out.append("  RESTART_CONSTRAINT F")
            continue
        if skip_depth is not None:
            continue
        if stack == ["GLOBAL"] and re.match(r"RUN[_-]TYPE\b", first):
            out.append("  RUN_TYPE DEBUG"); seen_run_type = True; continue
        if stack == ["GLOBAL"] and re.match(r"PROJECT(_NAME)?\b", first):
            out.append("  PROJECT " + project); seen_project = True; continue
        if stack == ["FORCE_EVAL"] and first == "STRESS_TENSOR":
            continue
        out.append(line)
    return "\n".join(out).rstrip("\n") + "\n\n" + DEBUG_SECTION, n_restraint


def restraint_kinds(text):
    """Names of the sections of MOTION%CONSTRAINT that hold a RESTRAINT section."""
    kinds, stack = [], []
    for line in text.split("\n"):
        w = line.strip().upper().split()
        if not w: continue
        if w[0].startswith("&END"):
            if stack: stack.pop()
        elif w[0].startswith("&"):
            stack.append(w[0][1:])
            if w[0] == "&RESTRAINT" and "CONSTRAINT" in stack and len(stack) > 1:
                kinds.append(stack[-2])
    return sorted(set(kinds))


for d in ("Fist", "SE", "NEB"):
    shutil.copytree(os.path.join(tree, "tests", d), os.path.join("tests", d))
found = subprocess.run(["grep", "-rl", "&RESTRAINT", "tests/"], cwd=tree, capture_output=True, text=True).stdout.split()
cases, skipped, prerequisites = [], [], []
for path in sorted(found):
    text = open(os.path.join(tree, path), errors="replace").read()
    kinds = restraint_kinds(text)
    if not kinds:
        skipped.append("%s  no RESTRAINT section inside MOTION%%CONSTRAINT (the word is in a comment or belongs to another section: RESP charges, MIXED)" % path)
        continue
    folder, name = os.path.split(path)
    case = name[:-4]
    for suffix, drop in (("", False), ("_norestraint", True)):
        new, _ = to_debug_stress(text, "rv_" + case + suffix, drop)
        open(os.path.join(folder, "rv_%s%s.inp" % (case, suffix)), "w").write(new)
    cases.append(("regtest", folder, case, "+".join(kinds)))
    # an input that starts from the restart file of another regression test needs that test to be run first
    m = re.search(r"RESTART_FILE_NAME\s+(\S+)-1\.restart", text)
    if m:
        for other_input in sorted(os.listdir(os.path.join(tree, folder))):
            if other_input.endswith(".inp") and other_input != name:
                other_text = open(os.path.join(tree, folder, other_input), errors="replace").read()
                if re.search(r"^\s*PROJECT(_NAME)?\s+%s\s*$" % re.escape(m.group(1)), other_text, re.M | re.I):
                    if (folder, other_input) not in prerequisites: prerequisites.append((folder, other_input))
                    break

# ----------------------------------------------------------------------------------------------------------
# set "own": 32 flexible water molecules
# ----------------------------------------------------------------------------------------------------------
L = 9.865  # angstrom, cubic cell of tests/Fist/H2O-32_NPT.inp
water = []
for line in open(os.path.join(tree, "tests/Fist/H2O-32_NPT.inp")):
    w = line.split()
    if len(w) == 5 and w[0] in ("O", "H") and w[4] == "H2O":
        water.append((w[0], [float(x) for x in w[1:4]]))
assert len(water) == 96 and all(water[3 * i][0] == "O" for i in range(32))

# homogeneous strain that turns the cubic cell into a triclinic one (applied to cell vectors and atoms)
STRAIN = {"cubic": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
          "triclinic": [[1.03, 0.06, 0.04], [0.0, 0.98, 0.05], [0.0, 0.0, 1.04]]}


def strained(r, s):
    return [sum(s[i][j] * r[j] for j in range(3)) for i in range(3)]


def image_shift(i, j):
    """Number of cell vectors between the given positions of atoms i and j (1-based) and their nearest images."""
    return [round((water[i - 1][1][k] - water[j - 1][1][k]) / L) for k in range(3)]


def distance(i, j, nearest_image=True):
    d = [water[i - 1][1][k] - water[j - 1][1][k] for k in range(3)]
    if nearest_image:
        d = [x - L * round(x / L) for x in d]
    return sum(x * x for x in d) ** 0.5


oxygens = [3 * m + 1 for m in range(32)]
# first pair of neighbouring molecules (O-O below 3 angstrom) given in the same periodic image, and first pair
# whose atoms are neighbours only through the periodic boundary
same = next((i, j) for i in oxygens for j in oxygens if i < j and distance(i, j) < 3.0 and image_shift(i, j) == [0, 0, 0])
other = next((i, j) for i in oxygens for j in oxygens if i < j and distance(i, j) < 3.0 and image_shift(i, j) != [0, 0, 0])
# third molecule next to the first one of the pair "same", in the same image
third = next(k for k in oxygens if k not in same and distance(same[0], k) < 3.2 and image_shift(same[0], k) == [0, 0, 0])

FORCE_FIELD = """    &FORCEFIELD
      &BEND
        ATOMS H O H
        K [rad^-2kcalmol] 37.95
        THETA0 [deg] 113.24
      &END BEND
      &BOND
        ATOMS O H
        K [angstrom^-2kcalmol] {k_bond}
        R0 [angstrom] {r_bond}
      &END BOND{urey_bradley}
      &CHARGE
        ATOM O
        CHARGE -0.82
      &END CHARGE
      &CHARGE
        ATOM H
        CHARGE 0.41
      &END CHARGE
      &NONBONDED
        &LENNARD-JONES
          ATOMS O O
          EPSILON [kcalmol] 0.1554253
          RCUT [angstrom] {rcut}
          SIGMA [angstrom] 3.165492
        &END LENNARD-JONES
        &LENNARD-JONES
          ATOMS O H
          EPSILON 0.0
          RCUT [angstrom] {rcut}
          SIGMA [angstrom] 3.0
        &END LENNARD-JONES
        &LENNARD-JONES
          ATOMS H H
          EPSILON 0.0
          RCUT [angstrom] {rcut}
          SIGMA [angstrom] 3.0
        &END LENNARD-JONES
      &END NONBONDED
    &END FORCEFIELD
    &POISSON
      &EWALD
        ALPHA .44
        EWALD_TYPE spme
        GMAX {gmax}
        O_SPLINE 6
      &END EWALD
    &END POISSON
    &PRINT
      &FF_INFO OFF
      &END FF_INFO
    &END PRINT"""


def subsys(cell, colvars="", scale=1.0, multiple=""):
    s = STRAIN[cell]
    lines = ["  &SUBSYS", "    &CELL"]
    for name, k in (("A", 0), ("B", 1), ("C", 2)):
        lines.append("      %s [angstrom] %.8f %.8f %.8f" % ((name,) + tuple(scale * L * s[i][k] for i in range(3))))
    if multiple: lines.append("      MULTIPLE_UNIT_CELL " + multiple)
    lines.append("    &END CELL")
    if colvars: lines.append(colvars.rstrip("\n"))
    lines.append("    &COORD")
    for el, r in water:
        lines.append("      %s %14.8f %14.8f %14.8f  H2O" % ((el,) + tuple(scale * x for x in strained(r, s))))
    lines.append("    &END COORD")
    if multiple: lines += ["    &TOPOLOGY", "      MULTIPLE_UNIT_CELL " + multiple, "    &END TOPOLOGY"]
    lines.append("  &END SUBSYS")
    return "\n".join(lines)


def fist_input(project, run_type, constraint, cell, colvars="", k_bond=529.581, r_bond=1.012, urey_bradley="",
               rcut=4.0, gmax=24, motion_extra="", scale=1.0, multiple="", global_extra="", debug=True):
    text = "&GLOBAL\n  PROJECT %s\n  RUN_TYPE %s\n%s&END GLOBAL\n\n" % (project, run_type, global_extra)
    text += "&MOTION\n"
    if constraint: text += "  &CONSTRAINT\n" + constraint.rstrip("\n") + "\n  &END CONSTRAINT\n"
    text += motion_extra + "&END MOTION\n\n"
    text += "&FORCE_EVAL\n  METHOD FIST\n  STRESS_TENSOR ANALYTICAL\n  &MM\n"
    text += FORCE_FIELD.format(k_bond=k_bond, r_bond=r_bond, urey_bradley=urey_bradley, rcut=rcut, gmax=gmax)
    text += "\n  &END MM\n" + subsys(cell, colvars, scale, multiple) + "\n"
    if run_type == "ENERGY_FORCE":
        text += "  &PRINT\n    &STRESS_TENSOR\n    &END STRESS_TENSOR\n  &END PRINT\n"
    text += "&END FORCE_EVAL\n"
    if debug: text += "\n" + DEBUG_SECTION
    return text


def colvar(body):
    return "    &COLVAR\n" + body.rstrip("\n") + "\n    &END COLVAR\n"


def collective(n, target, k, where="INTERMOLECULAR"):
    return ("    &COLLECTIVE\n      COLVAR %d\n      %s\n      TARGET %s\n      &RESTRAINT\n        K %s\n"
            "      &END RESTRAINT\n    &END COLLECTIVE\n" % (n, where, target, k))


def points(groups):
    return "".join("        &POINT\n          ATOMS %s\n          TYPE GEO_CENTER\n        &END POINT\n"
                   % " ".join(str(a) for a in g) for g in groups)


K_DIST = "[kcalmol*angstrom^-2] 50.0"
K_ANGLE = "[kcalmol] 20.0"
G3X3 = ("    &G3X3\n      ATOMS 1 2 3\n      DISTANCES [angstrom] 0.9572 0.9572 1.5139\n      MOLNAME H2O\n"
        "      &RESTRAINT\n        K [kcalmol*angstrom^-2] 100.0\n      &END RESTRAINT\n    &END G3X3\n")
i, j = same
io, jo = other
own = {}  # name -> (kind of restraint, CONSTRAINT body, COLVAR sections)
own["g3x3_all_molecules"] = ("G3X3 in every molecule", G3X3, "")
own["g4x6_two_molecules"] = ("G4X6 between two molecules",
    "    &G4X6\n      ATOMS %d %d %d %d\n      DISTANCES [angstrom] 0.95 0.95 3.0 1.55 2.2 3.4\n      INTERMOLECULAR\n"
    "      &RESTRAINT\n        K [kcalmol*angstrom^-2] 50.0\n      &END RESTRAINT\n    &END G4X6\n" % (i, i + 1, i + 2, j), "")
own["distance_in_every_molecule"] = ("distance O-H in every molecule",
    collective(1, "[angstrom] 0.90", K_DIST, "MOLNAME H2O"), colvar("      &DISTANCE\n        ATOMS 1 2\n      &END DISTANCE"))
own["distance_two_molecules"] = ("distance O-O of two molecules",
    collective(1, "[angstrom] 3.2", K_DIST), colvar("      &DISTANCE\n        ATOMS %d %d\n      &END DISTANCE" % (i, j)))
own["distance_two_molecules_other_image"] = ("distance O-O of two molecules given in different periodic images",
    collective(1, "[angstrom] 3.2", K_DIST), colvar("      &DISTANCE\n        ATOMS %d %d\n      &END DISTANCE" % (io, jo)))
own["distance_centres_two_molecules"] = ("distance between the centres of two molecules",
    collective(1, "[angstrom] 3.3", K_DIST),
    colvar("      &DISTANCE\n        ATOMS 1 2\n" + points([(i, i + 1, i + 2), (j, j + 1, j + 2)]) + "      &END DISTANCE"))
own["distance_centres_two_molecules_other_image"] = ("distance between the centres of two molecules given in different periodic images",
    collective(1, "[angstrom] 3.3", K_DIST),
    colvar("      &DISTANCE\n        ATOMS 1 2\n" + points([(io, io + 1, io + 2), (jo, jo + 1, jo + 2)]) + "      &END DISTANCE"))
own["angle_three_molecules"] = ("angle O-O-O of three molecules",
    collective(1, "[deg] 120.0", K_ANGLE), colvar("      &ANGLE\n        ATOMS %d %d %d\n      &END ANGLE" % (j, i, third)))
own["angle_two_molecules_other_image"] = ("angle H-O-O of two molecules given in different periodic images",
    collective(1, "[deg] 120.0", K_ANGLE), colvar("      &ANGLE\n        ATOMS %d %d %d\n      &END ANGLE" % (io + 1, io, jo)))
own["torsion_two_molecules"] = ("torsion H-O-O-H of two molecules",
    collective(1, "[deg] 60.0", K_ANGLE), colvar("      &TORSION\n        ATOMS %d %d %d %d\n      &END TORSION" % (i + 1, i, j, j + 1)))
own["torsion_two_molecules_other_image"] = ("torsion H-O-O-H of two molecules given in different periodic images",
    collective(1, "[deg] 60.0", K_ANGLE), colvar("      &TORSION\n        ATOMS %d %d %d %d\n      &END TORSION" % (io + 1, io, jo, jo + 1)))
own["coordination_one_pair"] = ("coordination number of one O with the two H of a neighbour",
    collective(1, "1.5", "0.05"),
    colvar("      &COORDINATION\n        ATOMS_FROM %d\n        ATOMS_TO %d %d\n        R0 [angstrom] 2.5\n        NN 6\n        ND 12\n      &END COORDINATION" % (i, j + 1, j + 2)))
own["coordination_one_oxygen_all_hydrogens"] = ("coordination number of one O with all H (neighbours in other periodic images)",
    collective(1, "3.0", "0.05"),
    colvar("      &COORDINATION\n        ATOMS_FROM 1\n        KINDS_TO H\n        R0 [angstrom] 1.6\n        NN 6\n        ND 12\n      &END COORDINATION"))
own["coordination_all_oxygens_all_hydrogens"] = ("coordination number of all O with all H (neighbours in other periodic images)",
    collective(1, "3.0", "0.5"),
    colvar("      &COORDINATION\n        KINDS_FROM O\n        KINDS_TO H\n        R0 [angstrom] 1.6\n        NN 6\n        ND 12\n      &END COORDINATION"))
own["difference_of_two_distances"] = ("COMBINE_COLVAR, difference of the distances O-H and H-O (proton transfer)",
    collective(1, "[angstrom] -0.5", K_DIST),
    colvar("      &COMBINE_COLVAR\n        FUNCTION D1-D2\n        VARIABLES D1 D2\n"
           "        &COLVAR\n          &DISTANCE\n            ATOMS %d %d\n          &END DISTANCE\n        &END COLVAR\n"
           "        &COLVAR\n          &DISTANCE\n            ATOMS %d %d\n          &END DISTANCE\n        &END COLVAR\n"
           "      &END COMBINE_COLVAR" % (i, i + 1, i + 1, j)))
own["distance_two_molecules_one_atom_fixed"] = ("distance O-O of two molecules, one of the two atoms is a fixed atom",
    collective(1, "[angstrom] 3.2", K_DIST) + "    &FIXED_ATOMS\n      LIST %d\n    &END FIXED_ATOMS\n" % i,
    colvar("      &DISTANCE\n        ATOMS %d %d\n      &END DISTANCE" % (i, j)))
own["g3x3_all_molecules_one_atom_fixed"] = ("G3X3 in every molecule, one atom is a fixed atom",
    G3X3 + "    &FIXED_ATOMS\n      LIST 1\n    &END FIXED_ATOMS\n", "")
# position restraint: the reference positions are the start positions moved by (0.2, -0.1, 0.15) angstrom
reference = "".join("      %.8f %.8f %.8f\n" % tuple(ANG * (x + dx) for x, dx in zip(water[a][1], (0.2, -0.1, 0.15))) for a in range(3))
own["position_restraint_three_atoms"] = ("FIXED_ATOMS with RESTRAINT (position restraint), three atoms",
    "    &FIXED_ATOMS\n      LIST 1 2 3\n      &RESTRAINT\n        K [kcalmol*angstrom^-2] 50.0\n      &END RESTRAINT\n    &END FIXED_ATOMS\n"
    "    &FIX_ATOM_RESTART\n" + reference + "    &END FIX_ATOM_RESTART\n", "")

folder = "tests/Fist/restraint_virial_own"
os.makedirs(folder)
for name, (kind, constraint, colvars) in own.items():
    for cell in ("cubic", "triclinic"):
        case = "%s_%s" % (name, cell)
        text = fist_input("rv_" + case, "DEBUG", constraint, cell, colvars)
        if name == "position_restraint_three_atoms" and cell == "triclinic":
            # the reference positions are strained with the atoms
            ref = "".join("      %.8f %.8f %.8f\n" % tuple(ANG * x for x in strained([y + dy for y, dy in zip(water[a][1], (0.2, -0.1, 0.15))], STRAIN[cell])) for a in range(3))
            text = text.replace(reference, ref)
        open(os.path.join(folder, "rv_%s.inp" % case), "w").write(text)
        open(os.path.join(folder, "rv_%s_norestraint.inp" % case), "w").write(to_debug_stress(text, "rv_%s_norestraint" % case, True)[0])
        cases.append(("own", folder, case, kind))

# Quickstep with GFN1-xTB: the same 32 molecules, G3X3 restraint in the first molecule and a distance restraint
xtb = fist_input("rv_xtb_g3x3_and_distance_cubic", "DEBUG",
                 G3X3.replace("MOLNAME H2O", "INTERMOLECULAR") + collective(1, "[angstrom] 3.2", K_DIST), "cubic",
                 colvar("      &DISTANCE\n        ATOMS %d %d\n      &END DISTANCE" % (i, j)))
head, rest = xtb.split("  METHOD FIST\n  STRESS_TENSOR ANALYTICAL\n  &MM\n")
rest = rest[rest.index("  &END MM\n") + len("  &END MM\n"):].replace("  H2O\n", "\n")
xtb = head + """  METHOD QUICKSTEP
  STRESS_TENSOR ANALYTICAL
  &DFT
    &QS
      METHOD XTB
      &XTB
        DO_EWALD T
        GFN_TYPE 1
      &END XTB
    &END QS
    &SCF
      EPS_SCF 1.0E-8
      MAX_SCF 100
      SCF_GUESS MOPAC
      &MIXING
        ALPHA 0.2
        METHOD DIRECT_P_MIXING
      &END MIXING
    &END SCF
  &END DFT
""" + rest
case = "xtb_g3x3_and_distance_cubic"
open(os.path.join(folder, "rv_%s.inp" % case), "w").write(xtb)
open(os.path.join(folder, "rv_%s_norestraint.inp" % case), "w").write(to_debug_stress(xtb, "rv_%s_norestraint" % case, True)[0])
cases.append(("own", folder, case, "Quickstep GFN1-xTB: G3X3 in one molecule and distance O-O of two molecules"))

# G4X6 in a triclinic cell: the regression test nh3-restraint4x6 (one NH3 molecule) with a triclinic cell
text = open(os.path.join(tree, "tests/Fist/regtest-4/nh3-restraint4x6.inp")).read()
assert "      ABC 13.858 13.858 13.858\n" in text
text = text.replace("      ABC 13.858 13.858 13.858\n", "      ABC 13.858 14.5 15.2\n      ALPHA_BETA_GAMMA 80.0 95.0 105.0\n")
case = "nh3_g4x6_triclinic"
for suffix, drop in (("", False), ("_norestraint", True)):
    open("tests/Fist/regtest-4/rv_%s%s.inp" % (case, suffix), "w").write(to_debug_stress(text, "rv_" + case + suffix, drop)[0])
cases.append(("own", "tests/Fist/regtest-4", case, "G4X6 in one NH3 molecule, triclinic cell"))

# Quickstep with GFN1-xTB, restraints on collective variables only: distance O-O and angle O-O-O
xtb2 = xtb.replace("rv_xtb_g3x3_and_distance_cubic", "rv_xtb_distance_and_angle_cubic")
start, end = xtb2.index("    &G3X3\n"), xtb2.index("    &END G3X3\n") + len("    &END G3X3\n")
xtb2 = xtb2[:start] + xtb2[end:]
xtb2 = xtb2.replace("    &END COLLECTIVE\n", "    &END COLLECTIVE\n" + collective(2, "[deg] 120.0", K_ANGLE), 1)
xtb2 = xtb2.replace("    &COORD\n", colvar("      &ANGLE\n        ATOMS %d %d %d\n      &END ANGLE" % (j, i, third)) + "    &COORD\n", 1)
case = "xtb_distance_and_angle_cubic"
open(os.path.join(folder, "rv_%s.inp" % case), "w").write(xtb2)
open(os.path.join(folder, "rv_%s_norestraint.inp" % case), "w").write(to_debug_stress(xtb2, "rv_%s_norestraint" % case, True)[0])
cases.append(("own", folder, case, "Quickstep GFN1-xTB: distance O-O of two molecules and angle O-O-O of three molecules"))

# added after the review of the fix (nothing removed): restraint on the QPARM variable (Steinhardt order parameter) of 108
# argon atoms, input tests/Fist/regtest-5/argon_GENPOT_fcc-ql.inp with a restraint in place of the metadynamics. The atoms
# are moved off the fcc sites (in the perfect crystal the restraint gives no stress); with INCLUDE_IMAGES the cutoff is larger.
import math

argon = open(os.path.join(tree, "tests/Fist/regtest-5/argon_GENPOT_fcc-ql.inp")).read()
motion_start, motion_end = argon.index("&MOTION"), argon.index("&END MOTION") + len("&END MOTION")
argon = argon[:motion_start] + """&MOTION
  &CONSTRAINT
    &COLLECTIVE
      COLVAR 1
      INTERMOLECULAR
      TARGET 0.3
      &RESTRAINT
        K 0.1
      &END RESTRAINT
    &END COLLECTIVE
  &END CONSTRAINT
&END MOTION""" + argon[motion_end:]
lines, n_ar = [], 0
for line in argon.split("\n"):
    w = line.split()
    if len(w) == 4 and w[0] == "Ar":
        n_ar += 1
        r = [float(w[k + 1]) + 0.3 * math.sin((7 + 4 * k) * n_ar + k) for k in range(3)]
        line = "      Ar  %16.10f %16.10f %16.10f" % tuple(r)
    lines.append(line)
assert n_ar == 108
argon = "\n".join(lines)
for case, old, new, kind in (
        ("qparm_all_atoms", "        L 6\n", "        L 6\n", "QPARM (Steinhardt order parameter, L = 6) of 108 argon atoms"),
        ("qparm_all_atoms_include_images", "        L 6\n        RCUT 4.4\n        RSTART 4.3\n",
         "        INCLUDE_IMAGES\n        L 6\n        RCUT 7.8\n        RSTART 7.7\n",
         "QPARM of 108 argon atoms with INCLUDE_IMAGES (neighbours in all periodic images)")):
    assert argon.count(old) == 1
    for suffix, drop in (("", False), ("_norestraint", True)):
        open("tests/Fist/regtest-5/rv_%s%s.inp" % (case, suffix), "w").write(
            to_debug_stress(argon.replace(old, new), "rv_" + case + suffix, drop)[0])
    cases.append(("own", "tests/Fist/regtest-5", case, kind))

open("prerequisites.txt", "w").write("".join("%s %s\n" % x for x in prerequisites))
open("case_list.txt", "w").write("".join("%s %s %s  # %s\n" % c for c in cases))
open("skipped_inputs.txt", "w").write("\n".join(skipped) + "\n")

# ----------------------------------------------------------------------------------------------------------
# energy as a function of the volume: case g3x3_all_molecules_cubic, cell and atoms scaled together
# ----------------------------------------------------------------------------------------------------------
os.makedirs("ev_curve")
for step in range(-3, 4):
    scale = 1.0 + 0.0005 * step
    # without the RESTRAINT section the G3X3 is a constraint: same force field, no restraint energy
    g3x3_constraint = re.sub(r" *&RESTRAINT\n.*&END RESTRAINT\n", "", G3X3, flags=re.S)
    assert "RESTRAINT" not in g3x3_constraint
    for label, constraint in (("restraint", G3X3), ("norestraint", g3x3_constraint)):
        name = "ev_%s_scale_%.4f" % (label, scale)
        open("ev_curve/%s.inp" % name, "w").write(fist_input(name, "ENERGY_FORCE", constraint, "cubic", scale=scale, debug=False))

# ----------------------------------------------------------------------------------------------------------
# constant-pressure molecular dynamics, 256 molecules, 20 ps at 300 K and 1 bar. The same potential energy
# is written in two ways:
#   npt_restraint            G3X3 restraint in every molecule, K [(r_OH1 - a)^2 + (r_OH2 - a)^2 + (r_HH - c)^2].
#                            CP2K removes the bond and bend terms of the force field inside a G3X3 group, so
#                            the restraint is the whole potential inside a molecule.
#   npt_force_field_only     bond O-H K (r - a)^2, bend with force constant zero and a Urey-Bradley term
#                            K (r_HH - c)^2; no restraint
# The second input is the reference: the stress tensor of force-field terms is complete.
# ----------------------------------------------------------------------------------------------------------
os.makedirs("npt")
K_NPT, A_OH, C_HH = 529.581, 1.012, 1.690
MD = """  &MD
    ENSEMBLE NPT_I
    STEPS {steps}
    TEMPERATURE 300.0
    TIMESTEP 0.5
    &BAROSTAT
      PRESSURE 1.0
      TIMECON 500
    &END BAROSTAT
    &PRINT
      &ENERGY
        &EACH
          MD 20
        &END EACH
      &END ENERGY
      &PROGRAM_RUN_INFO
        &EACH
          MD 2000
        &END EACH
      &END PROGRAM_RUN_INFO
    &END PRINT
    &THERMOSTAT
      TYPE CSVR
      &CSVR
        TIMECON 100
      &END CSVR
    &END THERMOSTAT
  &END MD
  &PRINT
    &CELL
      &EACH
        MD 20
      &END EACH
    &END CELL
    &RESTART OFF
    &END RESTART
    &RESTART_HISTORY OFF
    &END RESTART_HISTORY
    &TRAJECTORY OFF
    &END TRAJECTORY
    &VELOCITIES OFF
    &END VELOCITIES
  &END PRINT
"""
restraint = ("    &G3X3\n      ATOMS 1 2 3\n      DISTANCES [angstrom] %.4f %.4f %.4f\n      MOLNAME H2O\n"
             "      &RESTRAINT\n        K [kcalmol*angstrom^-2] %.3f\n      &END RESTRAINT\n    &END G3X3\n" % (A_OH, A_OH, C_HH, K_NPT))
ub = "\n      &BEND\n        ATOMS H O H\n        K [rad^-2kcalmol] 0.0\n        THETA0 [deg] 113.24\n        &UB\n          K [angstrom^-2kcalmol] %.3f\n          R0 [angstrom] %.4f\n        &END UB\n      &END BEND" % (K_NPT, C_HH)
for steps, run_type, tag in ((40000, "MD", ""), (0, "ENERGY_FORCE", "_forces_at_start")):
    kw = dict(rcut=9.0, gmax=36, multiple="2 2 2", debug=False, global_extra="  SEED 2026\n",
              motion_extra=MD.format(steps=steps) if run_type == "MD" else "")
    a = fist_input("npt_restraint" + tag, run_type, restraint, "cubic", **kw)
    b = fist_input("npt_force_field_only" + tag, run_type, "", "cubic", k_bond=K_NPT, r_bond=A_OH, **kw)
    # the Urey-Bradley term belongs to the bend: replace the bend section by one with UB
    bend = "      &BEND\n        ATOMS H O H\n        K [rad^-2kcalmol] 37.95\n        THETA0 [deg] 113.24\n      &END BEND"
    assert bend in b
    b = b.replace(bend, ub.lstrip("\n"))
    if run_type != "MD":
        a = a.replace("&END FORCE_EVAL", "  &PRINT\n    &FORCES\n    &END FORCES\n  &END PRINT\n&END FORCE_EVAL").replace("  &PRINT\n    &STRESS_TENSOR\n    &END STRESS_TENSOR\n  &END PRINT\n  &PRINT\n    &FORCES", "  &PRINT\n    &STRESS_TENSOR\n    &END STRESS_TENSOR\n    &FORCES")
        b = b.replace("&END FORCE_EVAL", "  &PRINT\n    &FORCES\n    &END FORCES\n  &END PRINT\n&END FORCE_EVAL").replace("  &PRINT\n    &STRESS_TENSOR\n    &END STRESS_TENSOR\n  &END PRINT\n  &PRINT\n    &FORCES", "  &PRINT\n    &STRESS_TENSOR\n    &END STRESS_TENSOR\n    &FORCES")
    open("npt/npt_restraint%s.inp" % tag, "w").write(a)
    open("npt/npt_force_field_only%s.inp" % tag, "w").write(b)

print("%d test cases (%d regtest, %d own), %d inputs skipped" % (len(cases), sum(c[0] == "regtest" for c in cases), sum(c[0] == "own" for c in cases), len(skipped)))
print("pair in the same image: atoms %d %d (%.3f angstrom); pair in different images: atoms %d %d (%.3f angstrom, %.3f as given); third: %d"
      % (i, j, distance(i, j), io, jo, distance(io, jo), distance(io, jo, False), third))
