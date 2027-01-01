#!/usr/bin/env python3
"""writes fits.dag: scan of all the binnings in cards/, then best and best_unc10 with split impacts"""
import os, re
here = os.path.dirname(os.path.abspath(__file__))
cards = re.search(r"^FITNEW=(.*)$", open(here + "/conf.sh").read(), re.M).group(1) + "/cards"
names = sorted(n for n in os.listdir(cards) if n.startswith("TH")) + ["uniform10"]
N, out = 50, []

def job(name, args):
    out.extend([f"JOB {name} fits.sub", f'VARS {name} args="{args}" name="{name}"', f"RETRY {name} 2"])
    return name

scans = [job("scan_" + n.replace(".", "p"), "scan " + n) for n in names]
for label, unc in (("best", 99), ("best_unc10", 0.10)):
    p = job("prep_" + label, f"prep {label} {unc}")
    imp = [job(f"imp_{label}_{i}", f"impact {label} {i} {N}") for i in range(N)]
    q = job("collect_" + label, "collect " + label)
    out += ["PARENT " + " ".join(scans) + " CHILD " + p, f"PARENT {p} CHILD " + " ".join(imp), "PARENT " + " ".join(imp) + " CHILD " + q]
open(here + "/fits.dag", "w").write("\n".join(out) + "\n")
print(len(names), "binnings,", sum(o.startswith("JOB") for o in out), "jobs")
