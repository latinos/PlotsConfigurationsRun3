#!/bin/bash
# Expected (Asimov, r = 1) fits of the ggH Run 3 combined cards (SRs + DY/top CRs, no WW CR). Inputs and results on EOS.
#   fit.sh scan <binning>             uncertainty and significance of one binning
#   fit.sh prep <label> <maxunc>      best binning of the scan with bkg. MC uncertainty <= maxunc: scans and initial fit
#   fit.sh impact <label> <i> <n>     impact fits of the parameters i, i+n, i+2n, ...
#   fit.sh collect <label>            impacts.json and plot
#   fit.sh cat <group> <kind>         fit of a category with its own CRs; kind: best, best_unc10, mllVSmth, hybrid
source /afs/cern.ch/user/s/squinto/private/work/PlotsConfigurationRun3/HWW/ggH_DF/combine_fits/condor_fits/conf.sh
[ -n "$FITTEST" ] && FITNEW=$FITTEST
MODE=$1; LABEL=$2; TOP=$PWD; B=$C
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd $WORK/CMSSW_14_1_0_pre4/src && eval $(scram runtime -sh); cd $TOP; ulimit -s unlimited
OPT="-t -1 --setParameters r=1 -m 125 --redefineSignalPOIs r --cminDefaultMinimizerStrategy 0 --robustFit 1 --X-rtd MINIMIZER_analytic"
# inputs/<name>/<region>: SRs from cards/<name> (uniform10, mllVSmth: from COMB), DY and top CRs from COMB
inputs() { local t sr v c o
  declare -A V=([hww_sr_0j_pt2ge20]=0j_ge20 [hww_sr_0j_pt2lt20]=0j_lt20 [hww_sr_1j_pt2ge20]=1j_ge20 [hww_sr_1j_pt2lt20]=1j_lt20 [hww_sr_2j]=2j)
  declare -A M=([hww_sr_0j_pt2ge20]=mllVSmth01geq20 [hww_sr_0j_pt2lt20]=mllVSmth01leq20 [hww_sr_1j_pt2ge20]=mllVSmth01geq20 [hww_sr_1j_pt2lt20]=mllVSmth01leq20 [hww_sr_2j]=mllVSmth2)
  for t in "$@"; do o=$TOP/inputs/$t; [ -d $o ] && continue; mkdir -p $o
    for sr in "${!V[@]}"; do case $t in
      uniform10) cp -r $COMB/$sr/inference_aware_${V[$sr]} $o/$sr && echo "0 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1" > $o/$sr/binning.txt || return 1;;
      mllVSmth) cp -r $COMB/$sr/${M[$sr]} $o/$sr || return 1;;
      *) cp -r $FITNEW/cards/$t/$sr/inference_aware_${V[$sr]}_fine_binning $o/$sr || return 1;; esac; done
    for c in dyttcr_0j dyttcr_1j dyttcr_2j topcr_0j topcr_1j topcr_2j; do cp -r $COMB/$c/events $o/$c || return 1; done; done; }
results() { cat $FITNEW/results/result_*.txt > $TOP/results.txt; [ $(wc -l < $TOP/results.txt) = 21 ] || { echo "scan incomplete"; return 1; }; }
workspace() { # workspace <card folders>
  local a="" c; for c in "$@"; do a="$a $(basename $c)=$c/datacard.txt"; done; combineCards.py $a > fit.txt || return 1
  text2workspace.py -P HiggsAnalysis.CombinedLimit.PhysicsModel:multiSignalModel --PO verbose --PO 'map=.*/ggH_hww:r[1,-5,10]' fit.txt -m 125 -o ws.root > t2w.log 2>&1 || { tail t2w.log; return 1; }; }
basic() {
  combine -M MultiDimFit ws.root --algo singles $OPT -n .tot > tot.log 2>&1 || return 1
  combine -M MultiDimFit ws.root --algo singles $OPT -n .stat --freezeParameters allConstrainedNuisances > stat.log 2>&1 || return 1
  combine -M Significance ws.root -t -1 --expectSignal 1 -m 125 --cminDefaultMinimizerStrategy 0 --X-rtd MINIMIZER_analytic -n .sig > sig.log 2>&1; }
# rateParams have no limits in the cards: without a range robustFit fails and their impact comes out as 0
ranges() { echo "--setParameterRanges r=-1,3$(grep -o '^CMS_hww_[A-Za-z]*norm[^ ]*  *rateParam' fit.txt | awk '{print $1}' | sort -u | sed 's/.*/:&=0.2,3/' | tr -d '\n')"; }
save() { mkdir -p $1; local f; for f in $(ls -p | grep -v /); do vcp $f $1/$f || return 1; done; }
mkdir -p work && cd work
case $MODE in
scan) inputs $LABEL && workspace $TOP/inputs/$LABEL/* && basic || exit 1
  python3 $B/summary.py --one $LABEL . $TOP/inputs/$LABEL > $TOP/res.txt || exit 1; cat $TOP/res.txt
  save $FITNEW/fits/$LABEL && mkdir -p $FITNEW/results && vcp $TOP/res.txt $FITNEW/results/result_$LABEL.txt; exit $?;;
prep) results || exit 1
  python3 $B/summary.py --table $TOP/results.txt > $TOP/binning_scan.txt || exit 1
  if [ $LABEL = best ]; then vcp $TOP/binning_scan.txt $FITNEW/binning_scan.txt && vcp $TOP/results.txt $FITNEW/results.txt || exit 1; fi
  NAME=$(python3 $B/summary.py --best $3 $TOP/results.txt) || exit 1; echo "best binning ($LABEL): $NAME"; echo $NAME > binning_name.txt
  inputs $NAME || exit 1
  workspace $TOP/inputs/$NAME/* && basic || exit 1; R=$(ranges)
  combine -M MultiDimFit ws.root --algo grid --points 40 $OPT --setParameterRanges r=0,2 -n .scan > scan.log 2>&1 || exit 1
  combine -M MultiDimFit ws.root --algo none $OPT --saveWorkspace -n .bestfit > bestfit.log 2>&1 || exit 1
  combine -M MultiDimFit higgsCombine.bestfit.MultiDimFit.mH125.root --snapshotName MultiDimFit --algo grid --points 40 $OPT --setParameterRanges r=0,2 --freezeParameters allConstrainedNuisances -n .scanstat > scanstat.log 2>&1 || exit 1
  plot1DScan.py higgsCombine.scan.MultiDimFit.mH125.root --main-label "stat. + syst." --POI r --others 'higgsCombine.scanstat.MultiDimFit.mH125.root:stat.:2' --breakdown syst,stat --output likelihood_scan > plot1D.log 2>&1 || exit 1
  combineTool.py -M Impacts -d ws.root --doInitialFit $OPT $R -n impacts > impacts_init.log 2>&1 || exit 1
  combineTool.py -M Impacts -d ws.root --doFits $OPT $R -n impacts --dry-run 2>/dev/null | grep -oE ' -P [^ ]+' | awk '{print $2}' > all_params.txt
  [ $(wc -l < all_params.txt) -gt 100 ] || { echo "parameters not found"; exit 1; }
  save $FITNEW/fits/$LABEL && rm -rf $FITNEW/param_$LABEL && mkdir -p $FITNEW/param_$LABEL; exit $?;;
impact) D=$FITNEW/fits/$LABEL; for f in ws.root fit.txt all_params.txt higgsCombine_initialFit_impacts.MultiDimFit.mH125.root; do vcp $D/$f $f || exit 1; done
  R=$(ranges); points() { python3 -c "
import ROOT,sys
f=ROOT.TFile.Open(sys.argv[1]); t=f.Get('limit') if f and not f.IsZombie() else None; print(t.GetEntries() if t else 0)" $1 2>/dev/null; }
  for p in $(awk -v i=$3 -v n=$4 'NR % n == i % n' all_params.txt); do o=higgsCombine_paramFit_impacts_$p.MultiDimFit.mH125.root
    [ -s $FITNEW/param_$LABEL/$o ] && continue
    for s in 0 1; do rm -f $o; combineTool.py -M Impacts -d ws.root --doFits ${OPT/Strategy 0/Strategy $s} $R -n impacts --named $p > fit_$p.log 2>&1
      [ "$(points $o)" = 3 ] && break; echo "$p: strategy $s gives $(points $o) points"; done
    # an incomplete fit is kept too: collect reports it
    [ -s $o ] && { vcp $o $FITNEW/param_$LABEL/$o || exit 1; }; done; exit 0;;
collect) D=$FITNEW/fits/$LABEL; for f in ws.root all_params.txt higgsCombine_initialFit_impacts.MultiDimFit.mH125.root; do vcp $D/$f $f || exit 1; done
  cp $FITNEW/param_$LABEL/*.root . || exit 1
  # pdf_qqbar: combine loses the +1 sigma point (r = 1, absorbed by the free WWnorm), it is added as in the previous fits
  python3 - <<'P' > incomplete.txt
import ROOT
for p in open("all_params.txt").read().split():
    f = ROOT.TFile.Open(f"higgsCombine_paramFit_impacts_{p}.MultiDimFit.mH125.root"); t = f.Get("limit") if f and not f.IsZombie() else None
    n = t.GetEntries() if t else 0
    if n != 3: print(p, n)
P
  echo "incomplete impact fits:"; cat incomplete.txt
  if grep -q "^pdf_qqbar 2" incomplete.txt; then python3 $FITAFS/fits/add_qqbar_up.py higgsCombine_paramFit_impacts_pdf_qqbar.MultiDimFit.mH125.root; fi
  # leave out the parameters without all the points: their impact would be wrong
  ok=$(awk 'FILENAME == "incomplete.txt" {if ($1 != "pdf_qqbar" || $2 != 2) bad[$1]; next} !($1 in bad)' incomplete.txt all_params.txt | paste -sd,)
  combineTool.py -M Impacts -d ws.root -m 125 --redefineSignalPOIs r -n impacts --named $ok -o impacts.json > impacts_json.log 2>&1 || { tail impacts_json.log; exit 1; }
  plotImpacts.py -i impacts.json -o impacts > plotImpacts.log 2>&1 || exit 1
  for f in impacts.json impacts.pdf impacts_json.log plotImpacts.log incomplete.txt; do vcp $f $D/$f || exit 1; done; exit 0;;
cat) g=$2; k=$3; results || exit 1; best=$(python3 $B/summary.py --best 99 $TOP/results.txt)
  case $k in best) n=$best;; best_unc10) n=$(python3 $B/summary.py --best 0.1 $TOP/results.txt);; mllVSmth) n=mllVSmth;; hybrid) n=$best; inputs mllVSmth || exit 1;; esac; inputs $n || exit 1
  I=$TOP/inputs; j=${g%%_*}
  case $g in 0j|1j) l="$I/$n/hww_sr_${g}_pt2ge20 $I/$n/hww_sr_${g}_pt2lt20 $I/$n/dyttcr_$j $I/$n/topcr_$j";;
    all) l="$I/mllVSmth/hww_sr_0j_pt2ge20 $I/mllVSmth/hww_sr_1j_pt2ge20 $I/$n/hww_sr_0j_pt2lt20 $I/$n/hww_sr_1j_pt2lt20 $I/$n/hww_sr_2j $I/$n/*cr_*";;
    *) l="$I/$n/hww_sr_$g $I/$n/dyttcr_$j $I/$n/topcr_$j";; esac
  workspace $l && basic || exit 1
  python3 - $g $k <<'P' > $TOP/cat.txt || exit 1
import ROOT, re, sys
def iv(n):
    f = ROOT.TFile.Open(f"higgsCombine.{n}.MultiDimFit.mH125.root"); r = [e.r for e in f.Get("limit")]
    assert len(r) == 3 and abs(r[0] - 1) < 0.01, r
    return r[0] - min(r), max(r) - r[0]
z = float(re.search(r"Significance:\s+([\d.]+)", open("sig.log").read()).group(1))
print("%-12s %-11s" % tuple(sys.argv[1:]), *("%.4f" % x for x in iv("tot") + iv("stat")), "%.3f" % z)
P
  cat $TOP/cat.txt; mkdir -p $FITNEW/percat && vcp $TOP/cat.txt $FITNEW/percat/${g}_$k.txt; exit $?;;
esac
