if [[ "$(uname -a)" == *portal* ]] || [[ "$(uname -a)" == *bms* ]]; then
    echo "We are at KIT!"
    input_dir=/ceph/${USER}
else
    echo "We are on lxplus!"
    input_dir=/eos/user/${USER:0:1}/${USER}
fi

cd ../scripts/

ERA=2023BPix_v12
MUON_ID=cut_TightID_pfIsoTight_HWW_tthmva_67
ELE_ID=cutBased_MediumID_tthMVA_Run3
TAG=2023BPixv12_${ELE_ID}__mu_${MUON_ID}

INPUT=${input_dir}/rootFiles/FakeRate/2023BPixv12/Dec26/mkShapes__${TAG}.root
OUT_BASE=/eos/user/s/squinto/FakeRate/Dec26/${ERA}

# Prompt rate: independent of the jet pT threshold (checked bin-by-bin), --jet_pt only needed to run the script.
# The FR file written by these calls is a by-product (pt2_eta2) and is NOT the fake rate to use.
python mkFakeRate.py --inputFile ${INPUT} --outputFolder ${OUT_BASE}/${MUON_ID} --outputFileName MuonFR_PRrun_pt2eta2.root --jet_pt 20 --flavor muon --variable pt2_eta2 --do_prompt_rate True --outputFileNamePR MuonPR.root
python mkFakeRate.py --inputFile ${INPUT} --outputFolder ${OUT_BASE}/${ELE_ID}  --outputFileName EleFR_PRrun_pt2eta2.root  --jet_pt 20 --flavor ele  --variable pt2_eta2 --do_prompt_rate True --outputFileNamePR ElePR.root

# Fake rates
for JET_PT in 20 30 40; do
    python mkFakeRate.py --inputFile ${INPUT} --outputFolder ${OUT_BASE}/${MUON_ID} --outputFileName MuonFR_jet${JET_PT}.root --jet_pt ${JET_PT} --flavor muon --variable pt1_eta1
    python mkFakeRate.py --inputFile ${INPUT} --outputFolder ${OUT_BASE}/${ELE_ID}  --outputFileName EleFR_jet${JET_PT}.root  --jet_pt ${JET_PT} --flavor ele  --variable pt1_eta1
done

cd -
