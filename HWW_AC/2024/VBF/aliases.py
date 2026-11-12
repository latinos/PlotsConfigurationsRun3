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

#### THU - Signal xs ####

configurations = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(configurations)))))

with open(''+configurations+'/PlotsConfigurationsRun3/HWW_AC/2024/THU/NormTHU.json', 'r') as f:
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
    'expr': 'mth > 60 && mth < 125 && mtw2 > 30 && bVeto && mll < 55' #DM Tune mll cut! 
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

"""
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
    'linesToAdd': [f'#include "{macros}dbnn_clf_no_mlj.cc"'],
    'class': 'dbnn_clf',
    'args': 'event, detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
            CleanJet_eta[0], CleanJet_eta[1], \
            CleanJet_pt[0], CleanJet_pt[1], \
            dphillmet, ptll, Ctot, \
            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
    'afterNuis': True
}
"""
#aliases['dbnn_clf_relsample_up'] = {
#    'linesToAdd': [f'#include "{macros}dbnn_clf_no_mlj_up.cc"'],
#    'class': 'dbnn_clf_up',
#    'args': 'detajj_jesRegroed_RelativeSample_2024up, dphill_jesRegroed_RelativeSample_2024up, drll_jesRegroed_RelativeSample_2024up, mjj_jesRegroed_RelativeSample_2024up, ht_jesRegroed_RelativeSample_2024up, mth_jesRegroed_RelativeSample_2024up, mll_jesRegroed_RelativeSample_2024up, PuppiMET_pt_jesRegroed_RelativeSample_2024up, \
#            CleanJet_eta_jesRegroed_RelativeSample_2024up[0], CleanJet_eta_jesRegroed_RelativeSample_2024up[1], \
#            CleanJet_pt_jesRegroed_RelativeSample_2024up[0], CleanJet_pt_jesRegroed_RelativeSample_2024up[1], \
#            dphillmet_jesRegroed_RelativeSample_2024up, ptll_jesRegroed_RelativeSample_2024up, \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}

"""
#aliases['dbnn_clf_python'] = {

#    'linesToAdd': [f'#include "{macros}evaluate_dbnn.cc"'],
#    'class': 'evaluate_dbnn',
#    'args': 'detajj, dphill, drll, mjj, ht, mth, mll, PuppiMET_pt, \
#            Alt(CleanJet_eta, 0, -99), Alt(CleanJet_eta, 1, -99), \
#            Alt(CleanJet_pt, 0, -99), Alt(CleanJet_pt, 1, -99), \
#            dphillmet, ptll, \
#            log((abs(2*Lepton_eta[0]-CleanJet_eta[0]-CleanJet_eta[1])+abs(2*Lepton_eta[1]-CleanJet_eta[0]-CleanJet_eta[1]))/detajj), \
#            m_lj[0], m_lj[1], m_lj[2], m_lj[3], \
#            Lepton_eta[0], Lepton_eta[1], Lepton_pt[0], Lepton_pt[1]',
#    'afterNuis': True
#}
"""
"""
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
"""

"""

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

###########################################
##      AC/EFT Analysis specific         ##
###########################################

## VBF AC sample normalisation from rewighting of SM

aliases['xsec']      = { 'expr': '0.09187'}

aliases['VBF_H0PM_N']      = { 'expr': ' xsec '}
aliases['VBF_H0PH_N']      = { 'expr': ' xsec*10.31 '} 
aliases['VBF_H0M_N']       = { 'expr': ' xsec*3.32 '} 
aliases['VBF_H0L1_N']      = { 'expr': ' xsec*1.08e-15 '} 
aliases['VBF_H0PHf05_N']   = { 'expr': ' xsec*3.30 '} 
aliases['VBF_H0Mf05_N']    = { 'expr': ' xsec*2.01 '} 
aliases['VBF_H0L1f05_N']   = { 'expr': ' xsec*2.05 '}
aliases['VBF_H0LZgf05_N']  = { 'expr': ' xsec*1.66 '} 
aliases['VBF_H0PHZgf05_N'] = { 'expr': ' xsec*1.97 '} 
aliases['VBF_H0MZgf05_N']  = { 'expr': ' xsec*2.02 '} 
aliases['VBF_H0PHggf05_N'] = { 'expr': ' xsec*1.96 '} 
aliases['VBF_H0Mggf05_N']  = { 'expr': ' xsec*1.96 '} 

## gen ME weight for each signal reweighting

aliases['MELALib'] = {
  'linesToAdd':[f'#include "'+configurations+'/mkShapesRDF/JHUGenMELA/MELA/interface/Mela.h"'],
  'linesToProcess':[f'ROOT.gSystem.Load("'+configurations+'/mkShapesRDF/JHUGenMELA/MELA/data/el9_amd64_gcc12/libJHUGenMELAMELA.so","", ROOT.kTRUE)']
}

aliases['ToolsLib'] = {
  'linesToAdd':[f'#include "'+configurations+'/PlotsConfigurationsRun3/HWW_AC/macros/GenTools.cc"'],
}

if len(reweight_VBF) > 0 : print("Reweight VBF for "+cvtype_VBF+" scenario")
for sig in reweight_VBF :
 hyp1 = ''.join(sig.split("VBF_")[1].split("to")[0])
 hyp2 = sig.split("to")[1]
 print(f"{hyp1}>{hyp2}, ", end="")

 aliases[''+hyp1+'to'+hyp2+'_W'] = {
   'linesToAdd':[f'#include "'+configurations+'/PlotsConfigurationsRun3/HWW_AC/macros/GenWeight_HVV.cc"'],
   'linesToProcess':[f'ROOT.gInterpreter.Declare("GENWEIGHT_HVV mWgt;")'],
   'expr' :   f'mWgt("vbf","'+hyp1+'","'+hyp2+'","'+cvtype_VBF+'", nLHEPart, nGenPart, LHEPart_pt, LHEPart_eta, LHEPart_phi, LHEPart_pdgId, LHEPart_status, GenPart_pt, GenPart_eta, GenPart_phi, GenPart_pdgId, GenPart_genPartIdxMother, Generator_x1, Generator_x2, Generator_id1, Generator_id2)',
   'samples': [''+sig+'']
 }
print() 

## Reco ME for H+2 jet discriminant

aliases['me_vbf'] = {
   'linesToAdd':[f'#include "'+configurations+'/PlotsConfigurationsRun3/HWW_AC/macros/RecoME_JJH.cc"'],
   'linesToProcess':[f'ROOT.gInterpreter.Declare("RECOME_JJH mVBF;")'],
   'expr' :   f'mVBF(TVar::JJVBF, nCleanJet, nLepton, PuppiMET_pt, PuppiMET_phi, Lepton_pt, Lepton_phi, Lepton_eta, CleanJet_pt, CleanJet_phi, CleanJet_eta)',
   'afterNuis': True
}

aliases['h_mass']   = { 'expr': 'me_vbf[0]', 'afterNuis': True }

aliases['me_qcd'] = {
   'linesToAdd':[f'#include "'+configurations+'/PlotsConfigurationsRun3/HWW_AC/macros/RecoME_JJH.cc"'], 
   'linesToProcess':[f'ROOT.gInterpreter.Declare("RECOME_JJH mQCD;")'],
   'expr' :   f'mQCD(TVar::JJQCD, nCleanJet, nLepton, PuppiMET_pt, PuppiMET_phi, Lepton_pt, Lepton_phi, Lepton_eta, CleanJet_pt, CleanJet_phi, CleanJet_eta)',
   'afterNuis': True
}

## VBF KDs

aliases['kd'] = {
   'linesToAdd':[f'#include "'+configurations+'/PlotsConfigurationsRun3/HWW_AC/macros/RecoKD_VBF.cc"'],
   'linesToProcess':[f'ROOT.gInterpreter.Declare("RECOKD_VBF mKD;")'],
   'expr' :   f'mKD(me_vbf, me_qcd)',
   'afterNuis': True
}

aliases['kd_vbf']     = { 'expr': 'kd[0]',  'afterNuis': True }
aliases['kd_hp']      = { 'expr': 'kd[1]',  'afterNuis': True }
aliases['kd_hm']      = { 'expr': 'kd[2]',  'afterNuis': True }
aliases['kd_hl']      = { 'expr': 'kd[3]',  'afterNuis': True }
aliases['kd_hpzg']    = { 'expr': 'kd[4]',  'afterNuis': True }
aliases['kd_hmzg']    = { 'expr': 'kd[5]',  'afterNuis': True }
aliases['kd_hpgg']    = { 'expr': 'kd[6]',  'afterNuis': True }
aliases['kd_hmgg']    = { 'expr': 'kd[7]',  'afterNuis': True }
aliases['kd_mixhp']   = { 'expr': 'kd[8]',  'afterNuis': True }
aliases['kd_mixhm']   = { 'expr': 'kd[9]',  'afterNuis': True }
aliases['kd_mixhl']   = { 'expr': 'kd[10]', 'afterNuis': True }
aliases['kd_mixhpzg'] = { 'expr': 'kd[11]', 'afterNuis': True }
aliases['kd_mixhmzg'] = { 'expr': 'kd[12]', 'afterNuis': True }
aliases['kd_mixhpgg'] = { 'expr': 'kd[13]', 'afterNuis': True }
aliases['kd_mixhmgg'] = { 'expr': 'kd[14]', 'afterNuis': True }

aliases['kd_smvbf']   = { 'expr': 'kd[15]',  'afterNuis': True }
aliases['kd_hpvbf']   = { 'expr': 'kd[16]',  'afterNuis': True }
aliases['kd_hmvbf']   = { 'expr': 'kd[17]',  'afterNuis': True } 
