# RESULTS holds cards/ (input, one folder per binning) and receives fits/, results/ and the tables
WORK=/afs/cern.ch/user/s/squinto/private/work
C=/afs/cern.ch/user/s/squinto/private/work/PlotsConfigurationRun3/HWW/ggH_DF/combine_fits/condor_fits
FITNEW=/eos/user/s/squinto/combine/ggF_DF/Run3/Dec26_fits_binning
FITAFS=/eos/user/s/squinto/combine/ggF_DF/Run3/Dec26_fits_binning
vcp() { local i; for i in 1 2 3 4; do cp "$1" "$2" && cmp -s "$1" "$2" && return 0; sleep 60; done; echo "copy of $1 failed"; return 1; }
COMB=/afs/cern.ch/user/s/squinto/private/work/PlotsConfigurationRun3/HWW/ggH_DF/MergeRun3/datacards_comb/Dec26_fits   # cards before the rebinning: control regions, uniform10, mllVSmth
