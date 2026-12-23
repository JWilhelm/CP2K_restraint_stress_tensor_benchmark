#!/usr/bin/env python3
"""Table of all test cases: restraint part of the stress tensor, numerical reference against the analytic value
of the current CP2K master and of the pull request.

usage: python3 make_table.py <folder with the runs of the current CP2K master> <folder with the runs of the pull request>
       (each folder as written by make_inputs.py and run_debug_set.sh)  ->  table_all_cases.md

For one test case and one build
  pv(numerical, restraint part) = pv_numerical(with restraint) - pv_numerical(restraint sections removed)
  pv(analytic,  restraint part) = pv_analytic(with restraint)  - pv_analytic(restraint sections removed)
pv is CP2K's virial in Hartree (stress tensor = -pv / volume). A case counts as
  "right"  if the largest element of |analytic - numerical| is below 0.2 % of the largest numerical element
           (CP2K's own limit in RUN_TYPE DEBUG) or below 2e-8 Hartree (noise of the numerical derivative),
  "wrong"  otherwise,
  "no stress" if the restraint part of the numerical stress is below 2e-8 Hartree (the restraint is at its
           target at the start geometry); such a case cannot show an error.
"""
import lzma, os, re, sys

master, fix = sys.argv[1], sys.argv[2]
HA_PER_BOHR3_IN_BAR = 2.9421015697e8
ANGSTROM3_IN_BOHR3 = 1.0 / 0.529177210903 ** 3
NOISE = 2.0e-8
REL = 2.0e-3
num = r"(-?\d+\.\d+)"


def output_text(path):
    """Text of a CP2K output; in this repository the outputs are compressed with xz (<name>.out.xz)."""
    if os.path.exists(path + ".xz"):
        return lzma.open(path + ".xz", "rt", errors="replace").read()
    return open(path, errors="replace").read()


def read(folder, sub, name):
    """numerical and analytic pv (9 numbers each), volume in bohr^3, or a reason why they are missing"""
    path = os.path.join(folder, sub, name)
    if not (os.path.exists(path) or os.path.exists(path + ".xz")):
        return None, "no output"
    t = output_text(path)
    m = re.search(r"Numerical pv_virial \[a.u.\]\s*\n((?:\s*DEBUG\|.*\n){3})\s*\n?\s*DEBUG\| Analytical pv_virial \[a.u.\]\s*\n((?:\s*DEBUG\|.*\n){3})", t)
    if not m:
        box = re.search(r"\*   ___ +\*\n(.*?)\n \*{20,}", t, re.S)
        reason = ""
        if box:
            words = " ".join(l[11:-1].strip() for l in box.group(1).split("\n")).split()
            reason = " ".join(w for w in words if "/" not in w or w.endswith(">"))[:230]
        return None, "stopped: " + (reason or "no stress tensor in the output")
    v = re.search(r"CELL\| Volume \[angstrom\^3\]:?\s+" + num, t)
    return ([float(x) for x in re.findall(num, m.group(1))], [float(x) for x in re.findall(num, m.group(2))],
            float(v.group(1)) * ANGSTROM3_IN_BOHR3 if v else None, m.group(2)), ""


def restraint_part(folder, sub, case, n):
    a, ra = read(folder, sub, "rv_%s_n%d.out" % (case, n))
    b, rb = read(folder, sub, "rv_%s_norestraint_n%d.out" % (case, n))
    if a is None or b is None:
        return None, ("with restraint " + ra if a is None else "without restraint " + rb), (b[3] if b else None)
    dn = [x - y for x, y in zip(a[0], b[0])]
    da = [x - y for x, y in zip(a[1], b[1])]
    return (dn, da, a[2]), "", b[3]


def verdict(dn, da):
    ref = max(abs(x) for x in dn)
    err = max(abs(x - y) for x, y in zip(da, dn))
    if ref < NOISE and err < NOISE:
        return "no stress", ref, err
    return ("right" if err <= max(REL * ref, NOISE) else "wrong"), ref, err


rows, count = [], {}
for line in open(os.path.join(fix, "case_list.txt")):
    head, kind = line.split("#", 1)
    cset, sub, case = head.split()
    text = open(os.path.join(fix, sub, "rv_%s.inp" % case), errors="replace").read()
    periodic = "no" if re.search(r"PERIODIC\s+NONE", text, re.I) else "yes"
    for n in (1, 2):
        pm, why_m, control_m = restraint_part(master, sub, case, n)
        pf, why_f, control_f = restraint_part(fix, sub, case, n)
        control = "-" if control_m is None or control_f is None else ("identical" if control_m == control_f else "DIFFERENT")
        if pm is None or pf is None:
            vm = vf = "not run"
            cells = ["-", "-", "-", "-", (why_m or why_f)]
        else:
            vm, ref, em = verdict(pm[0], pm[1])
            vf, _, ef = verdict(pf[0], pf[1])
            pressure = "-"
            if pm[2]:
                to_bar = HA_PER_BOHR3_IN_BAR / (3.0 * pm[2])
                pressure = "%.2f / %.2f / %.2f" % tuple(to_bar * sum(pv[k] for k in (0, 4, 8)) for pv in (pm[0], pm[1], pf[1]))
            cells = ["%.3e" % ref, "%.1e" % em, "%.1e" % ef, pressure, ""]
        key = (cset, periodic)
        count.setdefault(key, {"cases": 0, "master wrong": 0, "fix wrong": 0, "no stress": 0, "not run": 0})
        c = count[key]
        c["cases"] += 1
        c["master wrong"] += vm == "wrong"
        c["fix wrong"] += vf == "wrong"
        c["no stress"] += vm == "no stress"
        c["not run"] += vm == "not run"
        rows.append([cset, case, kind.strip(), periodic, str(n)] + cells[:4] + [vm, vf, control, cells[4]])

with open("table_all_cases.md", "w") as f:
    f.write("# Stress tensor of restraints: table of all test cases\n\n")
    f.write("Restraint part of CP2K's virial pv (stress tensor = -pv / volume), largest element in Hartree. "
            "Reference: numerical stress tensor of RUN_TYPE DEBUG (central difference of the energy, cell matrix elements "
            "changed by 0.001 bohr), run with restraint minus run with the restraint sections removed. "
            "Pressure = trace(pv) / (3 volume) of the restraint part. Each case was run with 1 and 2 MPI ranks.\n\n")
    f.write("## Counts\n\n| set | periodic cell | runs (case x ranks) | restraint gives no stress at the start geometry | not run | "
            "wrong with the current CP2K master | wrong with the pull request |\n|---|---|---|---|---|---|---|\n")
    for key in sorted(count):
        c = count[key]
        f.write("| %s | %s | %d | %d | %d | %d | %d |\n" % (key + (c["cases"], c["no stress"], c["not run"], c["master wrong"], c["fix wrong"])))
    f.write("\n## All test cases\n\n| set | case | restraint | periodic | MPI ranks | reference: largest element of pv [Ha] | "
            "largest error, current CP2K master [Ha] | largest error, pull request [Ha] | "
            "pressure of the restraint part: reference / current CP2K master / pull request [bar] | current CP2K master | pull request | "
            "analytic pv without restraint, both builds | remark |\n" + "|---" * 13 + "|\n")
    for r in rows:
        f.write("| " + " | ".join(r) + " |\n")
print(open("table_all_cases.md").read().split("## All test cases")[0])
for r in rows:
    if r[9] != "right" or r[10] != "right":
        print(" | ".join(r[:2] + r[3:]))
