#!/bin/bash
# Expected (Asimov, r = 1) fits of the VBF Run 3 combined cards with the top PDF fix (SR + DY/top CRs). Inputs and results on EOS.
#   fit.sh scan <binning>             uncertainty and significance of one binning
#   fit.sh prep <label> <maxunc>      best binning of the scan with bkg. MC uncertainty <= maxunc: scans and initial fit
#   fit.sh impact <label> <i> <n>     impact fits of the parameters i, i+n, i+2n, ...
#   fit.sh collect <label>            impacts.json and plot
source /afs/cern.ch/user/s/squinto/private/work/PlotsConfigurationRun3/HWW/VBF_DF/combine_fits/condor_fits/conf.sh
[ -n "$FITTEST" ] && FITNEW=$FITTEST
MODE=$1; LABEL=$2; TOP=$PWD; B=$C
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd $WORK/CMSSW_14_1_0_pre4/src && eval $(scram runtime -sh); cd $TOP; ulimit -s unlimited
OPT="-t -1 --setParameters r=1 -m 125 --redefineSignalPOIs r --cminDefaultMinimizerStrategy 0 --robustFit 1 --X-rtd MINIMIZER_analytic"
inputs() { local t; mkdir -p $TOP/inputs; for t in "$@"; do [ -d $TOP/inputs/$t ] || cp -r $FITNEW/cards/$t $TOP/inputs/ || return 1; done; }
results() { cat $FITNEW/results/result_*.txt > $TOP/results.txt; [ $(wc -l < $TOP/results.txt) = 21 ] || { echo "scan incomplete"; return 1; }; }
workspace() { # workspace <card folders>
  local a="" c; for c in "$@"; do a="$a $(basename $c)=$c/datacard.txt"; done; combineCards.py $a > fit.txt || return 1
  text2workspace.py -P HiggsAnalysis.CombinedLimit.PhysicsModel:multiSignalModel --PO verbose --PO 'map=.*/qqH_hww:r[1,-5,10]' fit.txt -m 125 -o ws.root > t2w.log 2>&1 || { tail t2w.log; return 1; }; }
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
  python3 - <<'P' > incomplete.txt
import ROOT
for p in open("all_params.txt").read().split():
    f = ROOT.TFile.Open(f"higgsCombine_paramFit_impacts_{p}.MultiDimFit.mH125.root"); t = f.Get("limit") if f and not f.IsZombie() else None
    n = t.GetEntries() if t else 0
    if n != 3: print(p, n)
P
  echo "incomplete impact fits:"; cat incomplete.txt
  # leave out the parameters without all the points: their impact would be wrong
  ok=$(awk 'FILENAME == "incomplete.txt" {bad[$1]; next} !($1 in bad)' incomplete.txt all_params.txt | paste -sd,)
  combineTool.py -M Impacts -d ws.root -m 125 --redefineSignalPOIs r -n impacts --named $ok -o impacts.json > impacts_json.log 2>&1 || { tail impacts_json.log; exit 1; }
  plotImpacts.py -i impacts.json -o impacts > plotImpacts.log 2>&1 || exit 1
  for f in impacts.json impacts.pdf impacts_json.log plotImpacts.log incomplete.txt; do vcp $f $D/$f || exit 1; done; exit 0;;
esac
