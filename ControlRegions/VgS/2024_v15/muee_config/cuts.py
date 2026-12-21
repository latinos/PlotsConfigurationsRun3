cuts = {}

# Preselections - applied to all the cuts
preselections = 'Alt(Lepton_pt,0,0)>25 \
              && Alt(Lepton_pt,1,0)>10 \
              && Alt(Lepton_pt,2,0)>10 \
              && (nLepton>=3 && Alt(Lepton_pt,3,0)<10) \
              && PuppiMET_pt > 20 \
              && JpsiVeto \
              && bVeto \
              && noJetInHorn \
'
# && PuppiMET_pt > 20 \
# && abs(WH3l_chlll) == 1 \
### WgS CR

# m-ee
cuts['WgS_WtoMu_gStoEE'] = {
    'expr': '(abs(Lepton_pdgId[0]) == 13 && abs(Lepton_pdgId[1]) == 11 && abs(Lepton_pdgId[2]) == 11) && (Lepton_pdgId[1] * Lepton_pdgId[2] < 0)',
    'categories': {
        # 'mth_low': 'mth < 60',
        'mth_high': 'mth >= 60',
        # 'ml2l3_low': 'mll23 <= 10',
        # 'ml2l3_low_mth_low': 'mll23 <= 10 && mth < 60',
        # 'ml2l3_low_mth_high': 'mll23 <= 10 && mth >= 60',
        'inc' : '1',
    }
}

cuts['WgS_WtoMu_gStoEESS'] = {
    'expr': '(abs(Lepton_pdgId[0]) == 13 && abs(Lepton_pdgId[1]) == 11 && abs(Lepton_pdgId[2]) == 11) && (Lepton_pdgId[1] * Lepton_pdgId[2] > 0)',
    'categories': {
        # 'mth_low': 'mth < 60',
        'mth_high': 'mth >= 60',
        # 'ml2l3_low': 'mll23 <= 10',
        # 'ml2l3_low_mth_low': 'mll23 <= 10 && mth < 60',
        # 'ml2l3_low_mth_high': 'mll23 <= 10 && mth >= 60',
        'inc' : '1',
    }
}
