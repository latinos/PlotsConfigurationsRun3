import os
import copy
import inspect
import ROOT

ROOT.gSystem.Load("libGpad.so")
ROOT.gSystem.Load("libGraf.so")

configurations = os.path.realpath(inspect.getfile(inspect.currentframe())) # this file

PlotsConfig = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(configurations)))))

macros = PlotsConfig + '/utils/macros/'
fakerates = PlotsConfig + '/utils/data/FakeRate'
btagmaps = PlotsConfig + '/utils/data/btag'

configurations = os.path.dirname(configurations) # <Users folder>/PlotsConfigurationsRun3/ControlRegions/VgS/2024_v15/mumumu_config
configurations = os.path.dirname(configurations) # <Users folder>/PlotsConfigurationsRun3/ControlRegions/VgS/2024_v15
configurations = os.path.dirname(configurations) # <Users folder>/PlotsConfigurationsRun3/ControlRegions/VgS
# configurations = os.path.dirname(configurations) # <Users folder>/PlotsConfigurationsRun3/ControlRegions


aliases = {}
aliases = OrderedDict()

mc     = [skey for skey in samples if skey not in ('Fake', 'DATA')]
mc_emb = [skey for skey in samples if skey not in ('Fake', 'DATA')]

# LepSF3l__ele_cutBased_LooseID_tthMVA_Run3__mu_cut_TightID_pfIsoTight_HWW_tthmva_67

# Build Wg* lepton ID for second and third leptons
# Electrons: https://github.com/latinos/LatinoAnalysis/blob/UL_production/NanoGardener/python/data/LeptonSel_cfg.py#L209-L256
# Muons:     https://github.com/latinos/LatinoAnalysis/blob/UL_production/NanoGardener/python/data/LeptonSel_cfg.py#L6018-L6064
# In summary: Wg* ID is the same as the tight ID but with relaxed isolation. Any easier implementation? E.g., Lepton_tightID_XXX || Lepton_Iso < YYY
# aliases['LepWgSCut'] = {
#     'expr' : '( ( (abs(Alt(Lepton_pdgId,1,0)) == 11 && Alt(Electron_promptMVA,1,0) > 0.90 && Alt(Electron_pfRelIso03_all,1,999) < 0.3) \
#                || (abs(Alt(Lepton_pdgId,1,0)) == 13 && Alt(Muon_promptMVA,1,0)     > 0.67) ) \
#              && ( (abs(Alt(Lepton_pdgId,2,0)) == 11 && Alt(Electron_promptMVA,2,0) > 0.90 && Alt(Electron_pfRelIso03_all,2,999) < 0.3) \
#                || (abs(Alt(Lepton_pdgId,2,0)) == 13 && Alt(Muon_promptMVA,2,0)     > 0.67) ) ) \
#     ',
#     'samples': mc + ['DATA'],
# }

aliases['Lepton_isTightElectron_cutBased_TightID_Run3'] = { # remove tth (only works because of testreciepe), No SFs :(
     'linesToAdd'     : [f'#include "{configurations}/macros/ElectronID.cc"'],
     'linesToProcess' : [f"ROOT.gInterpreter.Declare('ELID id = ELID();')"],
     'expr'           : f'id(Lepton_pdgId, Lepton_electronIdx, Electron_eta, Electron_dxy, Electron_dz, Electron_cutBased, Electron_convVeto)',
}

eleWP = 'cutBased_TightID_Run3'
muWP  = 'cut_TightID_pfIsoTight_HWW_tthmva_67'
# No MVA requirement for leptons 2 and 3. cut_TightID_pfIsoTight_HWW_tthmva_67 ID for the leading muon.
# aliases['LepWPCut'] = {
#     'expr' : "Lepton_isTightMuon_" + muWP + "[0]>0.5 && ele2WP && ele3WP",
#     'samples': mc + ['DATA'],
# }

aliases['LepWPSF'] = {
    'expr' : "Lepton_tightMuon_" + muWP + "_IdIsoSF[0]",
    'samples': mc
}

aliases['LepWPCut'] = {
    'expr' : "Lepton_isTightMuon_" + muWP + "[0]>0.5 && Lepton_isTightElectron_" + eleWP + "[1]>0.5 && Lepton_isTightElectron_" + eleWP + "[2]>0.5",
    'samples': mc + ['DATA'],
}

# aliases['LepWPSF'] = {
#     'expr' : "Lepton_tightMuon_" + muWP + "_IdIsoSF[0] && Lepton_tightElectron_" + eleWP + "_IdIsoSF[1] && Lepton_tightElectron_" + eleWP + "_IdIsoSF[2]",
#     'samples': mc
# }


###### J/psi mass veto

aliases['reco_ZGstar_mass'] = {
    'expr': 'reco_ZGstar_mass(nLepton, Lepton_pt, Lepton_eta, Lepton_phi, Lepton_pdgId)',
    'linesToAdd': [f'#include "{configurations}/macros/reco_ZGstar_mass.cc"'],
    'samples': mc + ['DATA'] + ['Fake']
}

aliases['JpsiVeto'] = {
    'expr': 'abs(reco_ZGstar_mass - 3.1) > 0.1',
    'samples': mc + ['DATA'] + ['Fake']
}

######

aliases['drll23'] = {
    'expr': '(Lepton_pt.size() > 2) ? ROOT::VecOps::DeltaR(Lepton_eta[1], Lepton_eta[2], Lepton_phi[1], Lepton_phi[2]) : -999.',
    'samples': mc + ['Fake','DATA']
}

aliases['mll23'] = {
    'expr': '''(Lepton_pt.size() > 2) ?( ROOT::Math::PtEtaPhiMVector(Lepton_pt[1], Lepton_eta[1], Lepton_phi[1], 0.0) + ROOT::Math::PtEtaPhiMVector(Lepton_pt[2], Lepton_eta[2], Lepton_phi[2], 0.0) ).M() : -999. ''',
    'samples': mc + ['Fake','DATA']
}

##### IP req sanity check

aliases['PassIP'] = {
     'expr'           : f'passip(Lepton_pdgId, Lepton_electronIdx, Electron_eta, Electron_dxy, Electron_dz, Electron_cutBased, Electron_convVeto)',
     'linesToAdd'     : [f'#include "{configurations}/macros/PassIPID.cc"'],
     'samples': mc + ['DATA']
}

aliases['Electron1_dxy'] = {
    'expr': 'abs(Electron_dxy[Lepton_electronIdx[0]])',
    'samples': mc + ['DATA']
}

aliases['Electron2_dxy'] = {
    'expr': 'abs(Electron_dxy[Lepton_electronIdx[1]])',
    'samples': mc + ['DATA']
}

aliases['Electron1_dz'] = {
    'expr': 'abs(Electron_dz[Lepton_electronIdx[0]])',
    'samples': mc + ['DATA']
}

aliases['Electron2_dz'] = {
    'expr': 'abs(Electron_dz[Lepton_electronIdx[1]])',
    'samples': mc + ['DATA']
}

# aliases['PassID'] = {
#      'expr'           : f'passid(Lepton_pdgId, Lepton_electronIdx, Electron_eta, Electron_dxy, Electron_dz, Electron_cutBased, Electron_convVeto)',
#      'linesToAdd'     : [f'#include "{configurations}/macros/PassIPID.cc"'],
#      'samples': mc + ['DATA']
# }

# aliases['PassIPreq'] = {
#      'expr'           : 'PassIP + PassID',
#      'samples': mc + ['DATA']
# }


### Own gen-matching implementation to prompt leptons
# aliases['isPromptGenMatch'] = {
#     'expr': 'isPromptGenMatch(nLepton, Lepton_pt, Lepton_eta, Lepton_phi, Lepton_pdgId, nGenPart, GenPart_pdgId, GenPart_eta, GenPart_phi, GenPart_pt, GenPart_status, GenPart_statusFlags)',
#     'linesToAdd': [f'#include "{configurations}/macros/isPromptGenMatch.cc"'],
#     'samples': mc
# }

# aliases['PromptGenLepMatch3l'] = {
#     'expr': 'isPromptGenMatch >= 3',
#     'samples': mc
# }

# aliases['PromptGenLepMatch2l'] = {
#     'expr': 'isPromptGenMatch >= 2',
#     'samples': mc
# }

# aliases['PromptGenLepMatch1l'] = {
#     'expr': 'isPromptGenMatch >= 1',
#     'samples': mc
# }

# Gen-matching to prompt only (match to *any* gen lepton)
aliases['PromptGenLepMatch3l'] = {
    'expr': 'Alt(Lepton_promptgenmatched, 0, 0) \
    * Alt(Lepton_promptgenmatched, 1, 0) \
    * Alt(Lepton_promptgenmatched, 2, 0)',
    'samples': mc
}

aliases['PromptGenLepMatch2l'] = {
    'expr': '(Alt(Lepton_promptgenmatched, 0, 0) + Alt(Lepton_promptgenmatched, 1, 0) + Alt(Lepton_promptgenmatched, 2, 0) >= 2)',
    'samples': mc
}

aliases['PromptGenLepMatch1l'] = {
    'expr': '(Alt(Lepton_promptgenmatched, 0, 0) + Alt(Lepton_promptgenmatched, 1, 0) + Alt(Lepton_promptgenmatched, 2, 0) >= 1)',
    'samples': mc
}

aliases['PromptGenLepNo3lMatched'] = {
    'expr': '(Alt(Lepton_promptgenmatched, 0, 0) + Alt(Lepton_promptgenmatched, 1, 0) + Alt(Lepton_promptgenmatched, 2, 0) < 3)',
    'samples': mc
}

aliases['PromptGenLepNo2lMatched'] = {
    'expr': '(Alt(Lepton_promptgenmatched, 0, 0) + Alt(Lepton_promptgenmatched, 1, 0) + Alt(Lepton_promptgenmatched, 2, 0) < 2)',
    'samples': mc
}

# Fake leptons transfer factor
aliases['fakeW'] = {
    'linesToAdd'     : [f'#include "{macros}/fake_rate_reader_class_run3.cc"'],
    'linesToProcess' : [f"ROOT.gInterpreter.Declare('fake_rate_reader fr_reader = fake_rate_reader(\"{eleWP}\", \"{muWP}\", \"nominal\", 3, \"std\", \"{fakerates}/2024_v15_pt/\");')"],
    'expr'           : f'fr_reader(Lepton_pdgId, Lepton_pt, Lepton_eta, Lepton_isTightMuon_{muWP}, Lepton_isTightElectron_{eleWP}, Lepton_muonIdx, CleanJet_pt, nCleanJet)',
    'samples'        : ['Fake']
}

aliases['gstarLow'] = {
    'expr': 'Gen_ZGstar_mass >0 && Gen_ZGstar_mass < 4',
    'samples': ['WZ', 'Wg', 'WgS', 'Zg', 'ZgS']
}
aliases['gstarHigh'] = {
    'expr': 'Gen_ZGstar_mass <0 || Gen_ZGstar_mass > 4',
    'samples': ['WZ', 'Wg', 'WgS', 'Zg', 'ZgS']
}

aliases['Top_pTrw'] = {
    'expr': '(topGenPt * antitopGenPt > 0.) * (TMath::Sqrt((0.103*TMath::Exp(-0.0118*topGenPt) - 0.000134*topGenPt + 0.973) * (0.103*TMath::Exp(-0.0118*antitopGenPt) - 0.000134*antitopGenPt + 0.973))) + (topGenPt * antitopGenPt <= 0.)',
    'samples': ['top']
}

# ISOLATION VARIABLES
# aliases['Iso1'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,0,0))==11? Alt(Electron_pfRelIso03_all, Lepton_electronIdx[0],999)  : Alt(Muon_pfRelIso03_all,Lepton_muonIdx[0],999)',
# }

# aliases['Iso2'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,1,0))==11? Alt(Electron_pfRelIso03_all,Lepton_electronIdx[1],999)  : Alt(Muon_pfRelIso03_all,Lepton_muonIdx[1],999)',
# }

# aliases['Iso3'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,2,0))==11? Alt(Electron_pfRelIso03_all,Lepton_electronIdx[2],999)  : Alt(Muon_pfRelIso03_all,Lepton_muonIdx[2],999)',
# }

# aliases['relIso_1'] = {
#     'expr': 'Iso1 >= 0? Iso1 - Alt(Lepton_pt,1,0)/Alt(Lepton_pt,0,0) : Iso1',
# }

# aliases['relIso_2'] = {
#     'expr': 'Iso2 >= 0? Iso2 - Alt(Lepton_pt,2,0)/Alt(Lepton_pt,1,0) : Iso2',
# }

# aliases['ptratio_2'] = {
#     'expr': 'Alt(Lepton_pt,2,0)/Alt(Lepton_pt,1,0)',
# }

# aliases['relIso_3'] = {
#     'expr': 'Iso3 >= 0? Iso3 - Alt(Lepton_pt,1,0)/Alt(Lepton_pt,2,0) : Iso3',
# }

# aliases['ptratio_3'] = {
#     'expr': 'Alt(Lepton_pt,1,0)/Alt(Lepton_pt,2,0)',
# }

# MVA variables

# aliases['Muon2_promptMVA'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,1,0))==13 ? Alt(Muon_promptMVA,Lepton_muonIdx[1],999) : -999'
# }

# aliases['Muon3_promptMVA'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,2,0))==13 ? Alt(Muon_promptMVA,Lepton_muonIdx[2],999) : -999'
# }

# aliases['Electron2_promptMVA'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,1,0))==11 ? Alt(Electron_promptMVA,Lepton_electronIdx[1],999) : -999'
# }

# aliases['Electron3_promptMVA'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,2,0))==11 ? Alt(Electron_promptMVA,Lepton_electronIdx[2],999) : -999'
# }

# aliases['Electron2_convVeto'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,1,0))==11 ? Alt(Electron_convVeto,Lepton_electronIdx[1],999) : -999'
# }

# aliases['Electron3_convVeto'] = {
#     'expr': 'abs(Alt(Lepton_pdgId,2,0))==11 ? Alt(Electron_convVeto,Lepton_electronIdx[2],999) : -999'
# }




# Jet bins
# using Alt(CleanJet_pt, n, 0) instead of Sum(CleanJet_pt >= 30) because jet pt ordering is not strictly followed in JES-varied samples

# No jet with pt > 30 GeV
aliases['zeroJet'] = {
    'expr': 'Alt(CleanJet_pt, 0, 0) < 30.'
}

aliases['oneJet'] = {
    'expr': 'Alt(CleanJet_pt, 0, 0) > 30.'
}

aliases['multiJet'] = {
    'expr': 'Alt(CleanJet_pt, 1, 0) > 30.'
}

aliases['noJetInHorn'] = {
    'expr' : 'Sum(CleanJet_pt > 30 && CleanJet_pt < 50 && abs(CleanJet_eta) > 2.5 && abs(CleanJet_eta) < 3.0) == 0',
}

########################################################################
# B-Tagging WP: https://btv-wiki.docs.cern.ch/ScaleFactors/Run3Summer23/
########################################################################

btagging_WPs = {
    "UParTAK4B" : {"loose" : "0.0246", "medium" : "0.1272", "tight" : "0.4648", "xtight" : "0.6298", "xxtight" : "0.9739"},
}

# Algo / SF name
btagging_SFs = {
    "UParTAK4B"      : "upart",
}

# Algorithm and WP selection
bAlgo = 'UParTAK4B'
WP    = 'loose'     # ['loose','medium','tight','xtight','xxtight']

WP_eval = 'L' # ['L', 'M', 'T', 'XT', 'XXT']
tagger = 'UParTAK4'

# Access information from dictionaries
bWP   = btagging_WPs[bAlgo][WP]

# B tagging selections and scale factors
aliases['bVeto'] = {
    'expr': f'Sum(CleanJet_pt > 20. && abs(CleanJet_eta) < 2.5 && Take(Jet_btag{bAlgo}, CleanJet_jetIdx) > {bWP}) == 0'
}

aliases['bReq'] = { 
    'expr': f'Sum(CleanJet_pt > 30. && abs(CleanJet_eta) < 2.5 && Take(Jet_btag{bAlgo}, CleanJet_jetIdx) > {bWP}) >= 1'
}

##########################################################################
# End of b tagging
##########################################################################

eff_map_year = '2024' # ['2022', '2022EE', '2023', '2023BPix']
year = 'Run3-24CDEReprocessingFGHIPrompt-Summer24-NanoAODv15' # ['Run3-22CDSep23-Summer22-NanoAODv12', 'Run3-22EFGSep23-Summer22EE-NanoAODv12, 'Run3-23CSep23-Summer23-NanoAODv12', 'Run3-23DSep23-Summer23BPix-NanoAODv12', 'Run3-24CDEReprocessingFGHIPrompt-Summer24-NanoAODv15']

for flavour in ['bc', 'light']:
    for shift in ['central', 'down_correlated', 'down_uncorrelated', 'up_correlated', 'up_uncorrelated']:
        btagsf = 'btagSF' + flavour
        if shift != 'central':
            btagsf += '_' + shift
        aliases[btagsf] = {
            'linesToAdd': [f'#include "{macros}evaluate_btagSF{flavour}.cc"'],
            'linesToProcess': [f"ROOT.gInterpreter.ProcessLine('btagSF{flavour} btagSF{flavour}_{shift} = btagSF{flavour}(\"{btagmaps}/{eff_map_year}/bTagEff_{eff_map_year}_ttbar_{bAlgo}_loose.root\", \"{year}\");')"],
            'expr': f'btagSF{flavour}_{shift}(CleanJet_pt, CleanJet_eta, CleanJet_jetIdx, nCleanJet, Jet_hadronFlavour, Jet_btag{bAlgo}, "{WP_eval}", "{shift}", "{tagger}","{eff_map_year}")',
            'samples' : mc,
        }

# CR definition
aliases['topcr'] = {
    'expr': 'mll > 50 && ((zeroJet && !bVeto) || bReq) && mtw2 > 30'
}
aliases['dycr'] = {
    'expr': 'mth < 60 && mll > 40 && mll < 80 && bVeto && mtw2 > 30'
}
aliases['wwcr'] = {
    'expr': 'mth > 60 && mtw2 > 30 && mll > 100 && bVeto'
}


# SR definition
aliases['sr'] = {
    'expr': 'mth > 60 && mtw2 > 30 && bVeto'
}

# Number of hard (= gen-matched) jets                                                                                                                                                                      
aliases['nHardJets'] = {
    'expr'    :  'Sum(Take(Jet_genJetIdx,CleanJet_jetIdx) >= 0 && Take(GenJet_pt,Take(Jet_genJetIdx,CleanJet_jetIdx)) > 25)',
    'samples' : mc
}

# Single lepton trigger selection
aliases['TrigSLWP'] = {
    'expr' : 'HLT_IsoMu24',
    'samples' : mc
}

# aliases['TrigSLSF'] = {
#     'expr' : 'TriggerSFWeight_sngMu * TriggerSFWeight_sngEl',
#     'samples' : mc
# }

aliases['TrigSLSF'] = {
    'expr' : 'TriggerSFWeight_sngMu',
    'samples' : mc
}

# 3-leptons recoSF
aliases['RecoSF3l'] = {
    'expr' : 'Lepton_RecoSF[0] * Lepton_RecoSF[1] * Lepton_RecoSF[2]',
    'samples' : mc
}


# # Data/MC scale factors and systematic uncertainties - Trigger scale factors are missing!
# aliases['SFweight'] = {
#     'expr': ' * '.join(['TrigSLWP', 'TrigSLSF', 'RecoSF3l', 'puWeight', 'LepWPCut', 'LepWPSF']),
#     'samples': mc
# }

aliases['SFweight'] = {
    'expr': ' * '.join(['TrigSLWP', 'TrigSLSF', 'RecoSF3l', 'puWeight', 'LepWPCut', 'LepWPSF', 'btagSFbc', 'btagSFlight']),
    'samples': mc
}

# aliases['SFweightEleUp'] = {
#     'expr': 'LepSF3l__ele_'+eleWP+'__Up',
#     'samples': mc
# }
# aliases['SFweightEleDown'] = {
#     'expr': 'LepSF3l__ele_'+eleWP+'__Down',
#     'samples': mc
# }
aliases['SFweightMuUp'] = {
    'expr': 'LepSF3l__mu_'+muWP+'__Up',
    'samples': mc
}
aliases['SFweightMuDown'] = {
    'expr': 'LepSF3l__mu_'+muWP+'__Down',
    'samples': mc
}
