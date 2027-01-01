#!/usr/bin/env python3
"""ggH version of the VBF summary.py (5 signal regions instead of 1).
   --one NAME DIR INPUTS : one line with the results of a fit
   --best MAXUNC FILE    : name of the binning with the smallest uncertainty, with bkg. MC uncertainty per bin <= MAXUNC
   --table FILE...       : final text file
   Columns: name, total bins in the SRs, largest bkg. MC uncertainty in a SR bin, r down/up, stat. down/up,
   significance, edges per SR ("cat:e0,e1,...|cat:...")"""
import sys, re, os, glob

SR = ["hww_sr_0j_pt2ge20", "hww_sr_0j_pt2lt20", "hww_sr_1j_pt2ge20", "hww_sr_1j_pt2lt20", "hww_sr_2j"]


def values(line):
    n, bins, unc, lo, hi, slo, shi, z = line.split()[:8]
    return n, int(bins), float(unc), float(lo), float(hi), float(slo), float(shi), float(z), line.split()[8]


def read(files):
    return [values(l) for f in files for l in open(f) if l.strip()]


def backgrounds(card):
    """names of the background processes (index > 0) of a datacard"""
    proc = [l.split()[1:] for l in open(card) if l.startswith("process")]
    names, idx = (proc[0], proc[1]) if not proc[0][0].lstrip("-").isdigit() else (proc[1], proc[0])
    return sorted({n for n, i in zip(names, idx) if int(i) > 0})


mean = lambda v: (v[3] + v[4]) / 2
mode = sys.argv[1]
if mode == "--one":
    import ROOT
    name, d, inputs = sys.argv[2:5]

    def interval(f):
        m = re.search(r"r :\s+\+?[-\d.]+\s+-([\d.]+)/\+([\d.]+)", open(f"{d}/{f}").read())
        # the printed values have three decimals: take the full ones from the tree
        rf = ROOT.TFile.Open(f"{d}/higgsCombine.{f[:-4]}.MultiDimFit.mH125.root")
        r = [e.r for e in rf.Get("limit")]
        assert m and len(r) == 3 and abs(r[0] - 1) < 0.01, (f, r)
        return r[0] - min(r), max(r) - r[0]

    z = float(re.search(r"Significance:\s+([\d.]+)", open(f"{d}/sig.log").read()).group(1))
    edges, unc, n = [], 0.0, 0
    for sr in SR:
        e = open(f"{inputs}/{sr}/binning.txt").read().split()
        edges.append(sr.replace("hww_sr_", "") + ":" + ",".join(e))
        n += len(e) - 1
        f = ROOT.TFile.Open(glob.glob(f"{inputs}/{sr}/shapes/*.root")[0])
        base = f.Get(sr) or f
        h = None
        for p in backgrounds(f"{inputs}/{sr}/datacard.txt"):
            x = base.Get(p) or base.Get("histo_" + p)
            if not x:
                continue
            if h is None:
                h = x.Clone()
            else:
                h.Add(x)
        unc = max(unc, max(h.GetBinError(i) / max(h.GetBinContent(i), 1e-9) for i in range(1, h.GetNbinsX() + 1)))
    print(name, n, "%.3f" % unc, *("%.4f" % x for x in interval("tot.log") + interval("stat.log")), "%.3f" % z, "|".join(edges))
elif mode == "--best":
    ok = [v for v in read(sys.argv[3:]) if v[2] <= float(sys.argv[2])]
    print(min(ok, key=mean)[0])
else:
    v = sorted(read(sys.argv[2:]), key=mean)
    robust = [x for x in v if x[2] <= 0.10]

    def show(t, x):
        print(f"{t}: {x[0]}  ({x[1]} bins in the 5 SRs, largest background MC uncertainty in a bin {100*x[2]:.0f}%)")
        print(f"   r = 1  -{x[3]:.3f} / +{x[4]:.3f}  (stat. only -{x[5]:.3f} / +{x[6]:.3f})")
        print(f"   expected significance = {x[7]:.2f} sigma")
        for s in x[8].split("|"):
            c, e = s.split(":")
            print(f"   edges {c:10s} ({len(e.split(','))-1:3d} bins): {e.replace(',', ' ')}")
        print()

    print("ggH H->WW, Run 3 combined cards (mkMergeDatacards.py), inference-aware discriminants in the 5 SRs")
    print("Fit: SRs + DY and top CRs (0/1/2j), no WW CR. Expected results on Asimov data with r = 1; r scales ggH_hww\n")
    show("BEST BINNING (smallest uncertainty on r)", v[0])
    if robust and robust[0] is not v[0]:
        show("Best with a background MC uncertainty <= 10% in every bin", robust[0])
    print("%-24s %5s %8s %8s %8s %8s %8s %8s" % ("binning", "bins", "max unc", "r down", "r up", "stat dn", "stat up", "signif"))
    for x in v:
        print("%-24s %5d %8.3f %8.4f %8.4f %8.4f %8.4f %8.3f" % x[:8])
