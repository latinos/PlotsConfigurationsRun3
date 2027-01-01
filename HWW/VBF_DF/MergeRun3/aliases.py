import os
import copy
import inspect
import ROOT
import json

ROOT.gSystem.Load("libGpad.so")
ROOT.gSystem.Load("libGraf.so")
ROOT.gSystem.Load("libc.so")

configurations = os.path.realpath(inspect.getfile(inspect.currentframe()))
macros = os.path.dirname(configurations) + '/macros/'
fakerates = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(configurations)))) + '/utils/data/FakeRate'
btagmaps = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(configurations)))) + '/utils/data/btag'
print(macros)
print(fakerates)
print(btagmaps)


aliases = {}
aliases = OrderedDict()

mc     = [skey for skey in samples if skey not in ('Fake', 'DATA')]
mc_emb = [skey for skey in samples if skey not in ('Fake', 'DATA')]

with open('/afs/cern.ch/user/s/squinto/private/work/PlotsConfigurationRun3/HWW/ggH_DF/2024/THU/NormTHU.json', 'r') as f:
    NormTHU = json.load(f)

for sample in NormTHU.keys():
    for varName, norm in NormTHU[sample].items():
        
        if isinstance(norm, (int, float)):
            val = norm
            if abs(val) > 10 or abs(val) < 0.1:
                val = 1.
                NormTHU[sample][varName] = 1.
                print(f"[WARNING] {varName} nuisance envelope variation is faulty, set to 1.0")
            
            alias_name = f'NormTHU_{sample}_{varName}'
            aliases[alias_name] = {
                'expr': str(val),
                'samples': sample
            }

        elif isinstance(norm, list) and len(norm) == 2:
            if abs(norm[0]) > 10 or abs(norm[0]) < 0.1:
                NormTHU[sample][varName][0] = 1.
                print(f"[WARNING] {varName} nuisance Up variation is faulty, set to 1.0")
            if abs(norm[1]) > 10 or abs(norm[1]) < 0.1:
                NormTHU[sample][varName][1] = 1.
                print(f"[WARNING] {varName} nuisance Down variation is faulty, set to 1.0")
                
            val_up = NormTHU[sample][varName][0]
            val_down = NormTHU[sample][varName][1]

            if 'pdf' not in varName:
                alias_up = f'NormTHU_{sample}_{varName}_Up'
                alias_down = f'NormTHU_{sample}_{varName}_Down'
                
                aliases[alias_up] = {
                    'expr': str(val_up),
                    'samples': sample
                }
                aliases[alias_down] = {
                    'expr': str(val_down),
                    'samples': sample
                }
                
                print(f"{alias_up} = {val_up}")
                print(f"{alias_down} = {val_down}")
            else:
                alias_name = f'NormTHU_{sample}_{varName}'
                aliases[alias_name] = {
                    'expr': str(val_up),
                    'samples': sample
                }

# LepSF2l__ele_cutBased_MediumID_tthMVA_Run3__mu_cut_TightID_pfIsoTight_HWW_tthmva_67
eleWP = 'cutBased_MediumID_tthMVA_Run3'
muWP  = 'cut_TightID_pfIsoTight_HWW_tthmva_67'

aliases['LepWPCut'] = {
    'expr': 'LepCut2l__ele_'+eleWP+'__mu_'+muWP,
    'samples': mc + ['DATA'],
}

aliases['LepWPSF'] = {
    'expr': 'LepSF2l__ele_'+eleWP+'__mu_'+muWP,
    'samples': mc
}

# gen-matching to prompt only (GenLepMatch2l matches to *any* gen lepton)
aliases['PromptGenLepMatch2l'] = {
    'expr': 'Alt(Lepton_promptgenmatched, 0, 0) * Alt(Lepton_promptgenmatched, 1, 0)',
    'samples': mc
}

aliases['PromptGenLepMatch1l'] = {
    'expr': '(Alt(Lepton_promptgenmatched, 0, 0) + Alt(Lepton_promptgenmatched, 1, 0)) >= 1',
    'samples': mc
}

# Conept
aliases['Lepton_conept'] = {
    'expr': 'LeptonConePt(Lepton_pt, Lepton_pdgId, Lepton_electronIdx, Lepton_muonIdx, Electron_jetRelIso, Muon_jetRelIso)',
    'linesToAdd': [f'#include "{macros}LeptonConePt_class.cc"'],
    'samples': mc + ['Fake', 'DATA', 'DATA_unprescaled']
}


# Fake leptons transfer factor
aliases['fakeW'] = {
    'linesToAdd'     : [f'#include "{macros}fake_rate_reader_class.cc"'],
    'linesToProcess' : [f"ROOT.gInterpreter.ProcessLine('fake_rate_reader fr_reader = fake_rate_reader(\"cutBased_MediumID_tthMVA_Run3\", \"{muWP}\", \"nominal\", 2, \"std\", \"{fakerates}\", \"2024_v15_pt\");')"],
    'expr'           : f'fr_reader(Lepton_pdgId, Lepton_pt, Lepton_eta, Lepton_isTightMuon_{muWP}, Lepton_isTightElectron_{eleWP}, Lepton_muonIdx, CleanJet_pt, nCleanJet)',
    'samples'        : ['Fake']
}

for stat in ['','Stat']:
    for lep in ['Ele','Mu']:
        for variation in ['Up','Down']:
            aliases['fakeW'+stat+lep+variation] = {
                'linesToAdd'     : [f'#include "{macros}fake_rate_reader_class.cc"'],
                'linesToProcess' : [f"ROOT.gInterpreter.ProcessLine('fake_rate_reader fr_reader{stat}{lep}{variation} = fake_rate_reader(\"cutBased_MediumID_tthMVA_Run3\", \"{muWP}\", \"{stat}{lep}{variation}\", 2, \"std\", \"{fakerates}\", \"2024_v15_pt\");')"],
                'expr'           : f'fr_reader{stat}{lep}{variation}(Lepton_pdgId, Lepton_pt, Lepton_eta, Lepton_isTightMuon_{muWP}, Lepton_isTightElectron_{eleWP}, Lepton_muonIdx, CleanJet_pt, nCleanJet)',
                'samples'        : ['Fake']
            }

aliases['gstarLow'] = {
    'expr': 'Gen_ZGstar_mass > 0 && Gen_ZGstar_mass < 4',
    'samples': ['WZ', 'VgS', 'Vg']
}
aliases['gstarHigh'] = {
    'expr': 'Gen_ZGstar_mass < 0 || Gen_ZGstar_mass > 4',
    'samples': ['WZ', 'VgS', 'Vg'],
}

aliases['Top_pTrw'] = {
    'expr': '(topGenPt * antitopGenPt > 0.) * (TMath::Sqrt((0.103*TMath::Exp(-0.0118*topGenPt) - 0.000134*topGenPt + 0.973) * (0.103*TMath::Exp(-0.0118*antitopGenPt) - 0.000134*antitopGenPt + 0.973))) + (topGenPt * antitopGenPt <= 0.)',
    'samples': ['top']
}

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

# Algo / WP / WP cut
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

# Number of hard (= gen-matched) jets                                                                                                                                                                      
aliases['nHardJets'] = {
    'expr'    :  'Sum(Take(Jet_genJetIdx,CleanJet_jetIdx) >= 0 && Take(GenJet_pt,Take(Jet_genJetIdx,CleanJet_jetIdx)) > 25)',
    'samples' : mc
}

# CR definition
aliases['topcr'] = {
    'expr': 'mtw2 > 30 && mll > 50 && ((zeroJet && !bVeto) || bReq)'
}
aliases['dycr'] = {
    'expr': 'mth < 60 && mll > 40 && mll < 80 && bVeto && mtw2 > 30'
}
aliases['wwcr'] = {
    'expr': 'mth > 60 && mtw2 > 30 && mll > 100 && bVeto'
}


# SR definition
aliases['sr'] = {
    'expr': 'mth > 60 && mth < 125 && mtw2 > 30 && bVeto'
}

# Data/MC scale factors and systematic uncertainties
aliases['SFweight'] = {
    'expr': ' * '.join(['SFweight2l', 'LepWPCut', 'LepWPSF', 'btagSFbc', ' btagSFlight']),
    'samples': mc
}

aliases['SFweightEleUp'] = {
    'expr': 'LepSF2l__ele_'+eleWP+'__Up',
    'samples': mc
}
aliases['SFweightEleDown'] = {
    'expr': 'LepSF2l__ele_'+eleWP+'__Down',
    'samples': mc
}
aliases['SFweightMuUp'] = {
    'expr': 'LepSF2l__mu_'+muWP+'__Up',
    'samples': mc
}
aliases['SFweightMuDown'] = {
    'expr': 'LepSF2l__mu_'+muWP+'__Down',
    'samples': mc
}

aliases['Ctot'] = {
    'expr': 'log((abs(2*Lepton_eta[0]-CleanJet_eta[0]-CleanJet_eta[1])+abs(2*Lepton_eta[1]-CleanJet_eta[0]-CleanJet_eta[1]))/detajj)',
    'afterNuis' : True
}

aliases['m_lj'] = {
  'linesToAdd': [f'#include "{macros}m_lj.cc"'],
  'class': 'm_lj',
  'args': 'CleanJet_pt, CleanJet_eta, CleanJet_phi, CleanJet_jetIdx, Jet_mass, Lepton_pt, Lepton_eta, Lepton_phi',
  'afterNuis': True,
  #'samples': mc
}

aliases['ht_nn'] = {
    'expr' : 'ht',
    'afterNuis' : True
}

aliases['dphillmet_nn'] = {
    'expr' : 'dphillmet',
    'afterNuis' : True
}

#aliases['inferno_relative'] = {
#    'linesToAdd': [f'#include "{macros}inferno_relative.cc"'],
#    'class': 'inferno_relative',
#    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
#            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
#            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
#            dphillmet, ptll, \
#            Ctot, \
#            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}
#
#aliases['inferno_no_np'] = {
#    'linesToAdd': [f'#include "{macros}inferno_no_np.cc"'],
#    'class': 'inferno_no_np',
#    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
#            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
#            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
#            dphillmet, ptll, \
#            Ctot, \
#            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}

aliases['inferno_clf'] = {
    'linesToAdd': [f'#include "{macros}inferno.cc"'],
    'class': 'inferno_clf',
    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
            dphillmet, ptll, \
            Ctot, \
            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
    'afterNuis': True
}

#aliases['bce_clf'] = {
#    'linesToAdd': [f'#include "{macros}baseline.cc"'],
#    'class': 'bce_clf',
#    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
#            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
#            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
#            dphillmet, ptll, \
#            Ctot, \
#            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}
#
#aliases['vbf_clf2'] = {
#    'linesToAdd': [f'#include "{macros}snn_clf_2nodes.cc"'],
#    'class': 'vbf_clf',
#    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
#            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
#            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
#            dphillmet, ptll, \
#            Ctot, \
#            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}
#
#aliases['dbnn_clf2'] = {
#    'linesToAdd': [f'#include "{macros}dbnn_clf_2nodes.cc"'],
#    'class': 'dbnn_clf',
#    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
#            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
#            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
#            dphillmet, ptll, \
#            Ctot, \
#            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}

"""
# check if mljs and ctot vary here
aliases['vbf_clf'] = {
    'linesToAdd': [f'#include "{macros}vbf_clf.cc"'],
    'class': 'vbf_clf',
    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
            dphillmet, ptll, \
            Ctot, \
            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
    'afterNuis': True
}

aliases['dbnn_clf'] = {
    'linesToAdd': [f'#include "{macros}dbnn_clf.cc"'],
    'class': 'dbnn_clf',
    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
            dphillmet, ptll, \
            Ctot, \
            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
    'afterNuis': True
}

aliases['vbflike_dbnn'] = { 
    'expr': '(dbnn_clf[0] > dbnn_clf[1]) && (dbnn_clf[0] > dbnn_clf[2]) && (dbnn_clf[0] > dbnn_clf[3])',
    'afterNuis': True
}

aliases['toplike_dbnn'] = { 
    'expr': '(dbnn_clf[2] > dbnn_clf[0]) && (dbnn_clf[2] > dbnn_clf[1]) && (dbnn_clf[2] > dbnn_clf[3])',
    'afterNuis': True
}

aliases['wwlike_dbnn'] = { 
    'expr': '(dbnn_clf[3] > dbnn_clf[0]) && (dbnn_clf[3] > dbnn_clf[1]) && (dbnn_clf[3] > dbnn_clf[2])',
    'afterNuis': True
}

aliases['gghlike_dbnn'] = { 
    'expr': '(dbnn_clf[1] > dbnn_clf[0]) && (dbnn_clf[1] > dbnn_clf[2]) && (dbnn_clf[1] > dbnn_clf[3])',
    'afterNuis': True
}


aliases['vbflike'] = { 
    'expr': '(vbf_clf[0] > vbf_clf[1]) && (vbf_clf[0] > vbf_clf[2]) && (vbf_clf[0] > vbf_clf[3])',
    'afterNuis': True
}

aliases['toplike'] = { 
    'expr': '(vbf_clf[2] > vbf_clf[0]) && (vbf_clf[2] > vbf_clf[1]) && (vbf_clf[2] > vbf_clf[3])',
    'afterNuis': True
}

aliases['wwlike'] = { 
    'expr': '(vbf_clf[3] > vbf_clf[0]) && (vbf_clf[3] > vbf_clf[1]) && (vbf_clf[3] > vbf_clf[2])',
    'afterNuis': True
}

aliases['gghlike'] = { 
    'expr': '(vbf_clf[1] > vbf_clf[0]) && (vbf_clf[1] > vbf_clf[2]) && (vbf_clf[1] > vbf_clf[3])',
    'afterNuis': True
}


aliases['mycleanjet'] = {
    'linesToAdd': [f'#include "{macros}mycleanjet.cc"'],
    'class': 'copy_cleanjet_pt',
    'args': 'CleanJet_pt',
    'afterNuis': True
}

aliases['mycleanjet_relsample_up'] = {
    'linesToAdd': [f'#include "{macros}mycleanjet.cc"'],
    'class': 'copy_cleanjet_pt',
    'args': 'CleanJet_pt_jesRegroed_RelativeSample_2024up',
    'afterNuis': True
}
"""

thus = [
    "ggH_res",
    "ggH_qmtop",
]

for thu in thus:
    aliases[thu] = {
        'linesToAdd': [f'#include "{macros}gghuncertainty.cc"'],
        'linesToProcess': [f"ROOT.gInterpreter.ProcessLine('GGHUncertainty gghUnc_{thu} = GGHUncertainty(\"{thu}\");')"],
        'expr': f'gghUnc_{thu}(HTXS_njets30, HTXS_Higgs_pt, HTXS_stage_1_pTjet30)',
        'samples': ['ggH_hww']
    }

aliases['qqH_EWK'] = {
    'linesToAdd': [f'#include "{macros}qqhuncertainty.cc"'],
    'linesToProcess': ["ROOT.gInterpreter.ProcessLine('QQHEWKUncertainty qqhUnc_THU_qqH_EWK = QQHEWKUncertainty(false);')"],
    'expr': 'qqhUnc_THU_qqH_EWK(HTXS_stage1_1_fine_cat_pTjet30GeV)',
    'samples': ['qqH_hww']
}