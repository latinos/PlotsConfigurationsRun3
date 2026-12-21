cuts = {}

# Preselections - applied to all the cuts
preselections = 'Alt(Lepton_pt,0,0)>25 \
              && Alt(Lepton_pt,1,0)>8 \
              && Alt(Lepton_pt,2,0)>8 \
              && (nLepton>=3 && Alt(Lepton_pt,3,0)<10) \
              && PuppiMET_pt > 20 \
              && ((mll >= 10 && mll <= 80) || mll > 100) \
              && JpsiVeto \
              && bVeto \
              && noJetInHorn \
'


# l-ll
cuts['WgS_WtoMu_gStoMuMu'] = {
    'expr': '(abs(Lepton_pdgId[0]) == 13 && abs(Lepton_pdgId[1]) == 13 && abs(Lepton_pdgId[2]) == 13) && (Lepton_pdgId[1] * Lepton_pdgId[2] < 0)',
    'categories': {
        # 'mth_low': 'mth < 60',
        'mth_high': 'mth >= 60',
        # 'ml2l3_low': 'mll23 <= 10',
        # 'ml2l3_low_mth_low': 'mll23 <= 10 && mth < 60',
        # 'ml2l3_low_mth_high': 'mll23 <= 10 && mth >= 60',
        'inc' : '1',
    }
}

cuts['WgS_WtoMu_gStoSSMuMu'] = {
    'expr': '(abs(Lepton_pdgId[0]) == 13 && abs(Lepton_pdgId[1]) == 13 && abs(Lepton_pdgId[2]) == 13) && (Lepton_pdgId[1] * Lepton_pdgId[2] > 0)',
    'categories': {
        # 'mth_low': 'mth < 60',
        'mth_high': 'mth >= 60',
        # 'ml2l3_low': 'mll23 <= 10',
        # 'ml2l3_low_mth_low': 'mll23 <= 10 && mth < 60',
        # 'ml2l3_low_mth_high': 'mll23 <= 10 && mth >= 60',
        'inc' : '1',
    }
}


