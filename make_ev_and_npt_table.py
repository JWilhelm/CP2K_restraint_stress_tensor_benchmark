#!/usr/bin/env python3
"""Tables of the energy-volume curve and of the constant-pressure molecular dynamics.

usage: python3 make_ev_and_npt_table.py <run folder of the current CP2K master> <run folder of the pull request>

Writes table_energy_volume_and_npt.md into the current folder.

Energy-volume curve (ev_curve/): 32 water molecules with a G3X3 restraint in every molecule, cell and atom
positions scaled together by 1 + 0.0005 n, n = -3 ... 3. The pressure of the potential energy is -dE/dV
(five-point central difference at n = 0) and is compared with one third of the trace of the analytic stress
tensor that CP2K prints at n = 0. The control has the same G3X3 groups as constraints (no restraint energy).

Molecular dynamics (npt/): 256 water molecules, NPT_I, 300 K, 1 bar, 20 ps. Average volume and density over
the second half of the run (10 ps to 20 ps).
"""
import lzma
import os
import re
import sys

HARTREE_PER_ANGSTROM3_IN_BAR = 4.3597447222e-18 / 1.0e-30 / 1.0e5
WATER_MASS_G_PER_MOL = 18.01528
AVOGADRO = 6.02214076e23
N_WATER_NPT = 256


def output_text(path):
    """Text of a CP2K output; in this repository the outputs are compressed with xz (<name>.out.xz)."""
    if os.path.exists(path + ".xz"):
        return lzma.open(path + ".xz", "rt", errors="replace").read()
    return open(path, errors="replace").read()


def last_float(pattern, text):
    found = re.findall(pattern + r"\s+([-+0-9.Ee]+)\s*$", text, re.M)
    return float(found[-1]) if found else None


def ev_curve(folder, label):
    """-dE/dV at scale 1 [bar] and the analytic 1/3 trace at scale 1 [bar]."""
    energy, volume, trace = {}, {}, None
    for step in range(-3, 4):
        name = os.path.join(folder, "ev_curve", "ev_%s_scale_%.4f.out" % (label, 1.0 + 0.0005 * step))
        if not (os.path.isfile(name) or os.path.isfile(name + ".xz")):
            return None
        text = output_text(name)
        energy[step] = last_float(r"ENERGY\| Total FORCE_EVAL \( FIST \) energy \[hartree\]", text)
        volume[step] = last_float(r"CELL\| Volume \[angstrom\^3\]:", text)
        if step == 0:
            trace = last_float(r"STRESS\| 1/3 Trace", text)
        if energy[step] is None or volume[step] is None:
            return None
    # five-point central difference of E(V); the volume steps are equal to first order, use dE/dn and dV/dn
    d_energy = (energy[-2] - 8.0 * energy[-1] + 8.0 * energy[1] - energy[2]) / 12.0
    d_volume = (volume[-2] - 8.0 * volume[-1] + 8.0 * volume[1] - volume[2]) / 12.0
    return -d_energy / d_volume * HARTREE_PER_ANGSTROM3_IN_BAR, trace


def npt(folder, name):
    """Number of steps, volume at the end, mean volume and density of the second half."""
    cell = os.path.join(folder, "npt", name + "-1.cell")
    if not os.path.isfile(cell):
        return None
    rows = [line.split() for line in open(cell) if not line.startswith("#")]
    rows = [(int(r[0]), float(r[1]), float(r[-1])) for r in rows if len(r) > 11]
    if not rows:
        return None
    last_step, last_time, last_volume = rows[-1]
    second_half = [v for step, time, v in rows if time >= 10000.0]
    out = output_text(os.path.join(folder, "npt", name + ".out"))
    aborted = "ABORT" in out
    mean = sum(second_half) / len(second_half) if second_half else None
    density = N_WATER_NPT * WATER_MASS_G_PER_MOL / AVOGADRO / (mean * 1.0e-24) if mean else None
    return last_step, last_time, last_volume, mean, density, aborted


master, fix = sys.argv[1], sys.argv[2]
lines = ["# Energy-volume curve and constant-pressure molecular dynamics", ""]
lines += ["## Pressure of the potential energy, 32 water molecules with a G3X3 restraint in every molecule", "",
          "Reference: -dE/dV from seven single-point energies (cell and atoms scaled together). CP2K: one third of the trace "
          "of the analytic stress tensor. The control has the same G3X3 groups as constraints, so no restraint energy.", "",
          "| run | -dE/dV [bar] | CP2K, the current master [bar] | CP2K, pull request [bar] |", "|---|---|---|---|"]
for label, text in (("restraint", "with restraint"), ("norestraint", "control without restraint")):
    m, f = ev_curve(master, label), ev_curve(fix, label)
    if m is None or f is None:
        lines.append("| %s | not run | not run | not run |" % text)
        continue
    lines.append("| %s | %.2f (build of the current CP2K master), %.2f (build of the pull request) | %.2f | %.2f |" % (text, m[0], f[0], m[1], f[1]))
lines += ["", "## NPT molecular dynamics, 256 water molecules, 300 K, 1 bar, 20 ps", "",
          "The potential inside a molecule is K [(r_OH1 - a)^2 + (r_OH2 - a)^2 + (r_HH - c)^2], written once as a "
          "G3X3 restraint and once with force-field terms only (bond and Urey-Bradley). Both inputs give the same "
          "energy and forces (npt/*_forces_at_start.out); only the stress tensor of the restraint differs.", "",
          "| run | CP2K | steps done | volume at the end [angstrom^3] | mean volume 10-20 ps [angstrom^3] | density 10-20 ps [g/cm^3] | remark |",
          "|---|---|---|---|---|---|---|"]
for name, text in (("npt_force_field_only", "force-field terms only (reference)"), ("npt_restraint", "G3X3 restraint")):
    for folder, build in ((master, "the current master"), (fix, "pull request")):
        r = npt(folder, name)
        if r is None:
            lines.append("| %s | %s | not run | - | - | - | |" % (text, build))
            continue
        step, time, volume, mean, density, aborted = r
        lines.append("| %s | %s | %d | %.4g | %s | %s | %s |" % (
            text, build, step, volume, "%.4g" % mean if mean else "-", "%.4f" % density if density else "-",
            "run aborted" if aborted else ""))
for tag, folder in (("the current master", master), ("pull request", fix)):
    energies = []
    for name in ("npt_restraint_forces_at_start", "npt_force_field_only_forces_at_start"):
        path = os.path.join(folder, "npt", name + ".out")
        if os.path.isfile(path) or os.path.isfile(path + ".xz"):
            text = output_text(path)
            energies.append((name, last_float(r"ENERGY\| Total FORCE_EVAL \( FIST \) energy \[hartree\]", text), last_float(r"STRESS\| 1/3 Trace", text)))
    if len(energies) == 2:
        lines += ["", "Start geometry, %s: energy %.12f Ha (restraint) and %.12f Ha (force field only); 1/3 trace of the "
                  "analytic stress tensor %.1f bar (restraint) and %.1f bar (force field only)." % (
                      tag, energies[0][1], energies[1][1], energies[0][2], energies[1][2])]
open("table_energy_volume_and_npt.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
