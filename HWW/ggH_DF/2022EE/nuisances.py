
mcProduction = 'Summer22EE_130x_nAODv12_Full2022v12' 
mcSteps = 'MCl2loose2022EEv12__MCCorr2022EEv12JetScaling__l2tight' 
dataReco = 'Run2022EE_Prompt_nAODv12_Full2022v12'
fakeSteps = 'DATAl2loose2022EEv12__l2loose'
dataSteps = 'DATAl2loose2022EEv12__l2loose'

treeBaseDir = '/eos/cms/store/group/phys_higgs/cmshww/amassiro/HWWNano'
limitFiles = -1

mc = [skey for skey in samples if skey not in ('Fake', 'DATA')]

redirector = ""

useXROOTD = False

def makeMCDirectory(var=''):
    _treeBaseDir = treeBaseDir + ''
    if useXROOTD:
        _treeBaseDir = redirector + treeBaseDir
    if var== '':
        return '/'.join([_treeBaseDir, mcProduction, mcSteps])
    else:
        return '/'.join([_treeBaseDir, mcProduction, mcSteps + '__' + var])



mcDirectory = makeMCDirectory()
#fakeDirectory = os.path.join(treeBaseDir, dataReco, fakeSteps)
#dataDirectory = os.path.join(treeBaseDir, dataReco, dataSteps)
print(treeBaseDir)

# merge cuts
cuts0j = []
cuts1j = []
cuts2j = []
#cuts=[]
for k in cuts:
  for cat in cuts[k]['categories']:
    if '0j' in cat: cuts0j.append(k+'_'+cat)
    elif '1j' in cat: cuts1j.append(k+'_'+cat)
    elif '2j' in cat: cuts2j.append(k+'_'+cat)
    else: print('WARNING: name of category does not contain either 0j,1j,2j')

hxs_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(configurations)))) + '/utils/data/lhc-hxswg-YR5/'
sys.path.append(hxs_path)
from HiggsXSection import HiggsXSection
HiggsXS = HiggsXSection()

nuisances = {}


################################ EXPERIMENTAL UNCERTAINTIES  #################################

nuisances['JER'] = {
    'name': 'CMS_res_j_2022EE',
    'skipCMS' : 1,
    'kind': 'suffix',
    'type': 'shape',
    'mapUp': 'jerup',
    'mapDown': 'jerdo',
    #'separator': '__',
    'samples': dict((skey, ['1', '1']) for skey in mc),
    'folderUp': makeMCDirectory('jerup_suffix'),
    'folderDown': makeMCDirectory('jerdo_suffix'),
    'AsLnN': '0'
}

jes_systs    = ["Absolute", "Absolute_2022EE", "FlavorQCD", "BBEC1", "EC2", "HF", "BBEC1_2022EE", "EC2_2022EE", "RelativeBal", "RelativeSample_2022EE", "HF_2022EE"] # Reduced set of 11 uncertainties
#jes_systs = ['jesTotal']

for js in jes_systs:
    
    nuisances[js] = {
        'name'      : 'CMS_scale_j_' + js,
        'skipCMS' : 1,
        'kind'      : 'suffix',
        'type'      : 'shape',
        'mapUp'     : 'jesRegrouped_' + js + 'up',
        'mapDown'   : 'jesRegrouped_' + js + 'do',
        'samples'   : dict((skey, ['1', '1']) for skey in mc),
        'folderUp'  : makeMCDirectory('jesRegrouped_' + js + 'up_suffix'),
        'folderDown': makeMCDirectory('jesRegrouped_' + js + 'do_suffix'),
        'AsLnN'     : '0'
    }

# Corrupted file in the central production: the jesRegrouped_RelativeSample_2022EEdo variation of
# nanoLatino_GluGlutoContintoWWtoMuNuENu__part3.root is truncated (51.1 MB of 54.5 MB), so every ggWW
# job reading it fails. That part holds 68% of the GluGlutoContintoWWtoMuNuENu sum of weights, so it is
# kept, and this JES source is not applied to ggWW (negligible effect). Remove once the file is reprocessed.
nuisances['RelativeSample_2022EE']['samples'].pop('ggWW', None)

nuisances['MET'] = {
    'name': 'CMS_scale_met_unclustered_energy_2022EE',
    'skipCMS' : 1,
    'kind': 'suffix',
    'type': 'shape',
    'mapUp': 'unclustEnup',
    'mapDown': 'unclustEndo',
    #'separator': '__',
    'samples': dict((skey, ['1', '1']) for skey in mc),
    'folderUp': makeMCDirectory('unclustEnup_suffix'),
    'folderDown': makeMCDirectory('unclustEndo_suffix'),
    'AsLnN': '0'
}

##### Electron scale
nuisances['elescale'] = {
    'name': 'CMS_scale_e_2022EE',
    'skipCMS' : 1,
    'kind': 'suffix',
    'type': 'shape',
    'mapUp': 'electronScaleup',
    'mapDown': 'electronScaledo',
    #'separator': '__',
    'samples': dict((skey, ['1', '1']) for skey in mc),
    'folderUp': makeMCDirectory('electronScaleup_suffix'),
    'folderDown': makeMCDirectory('electronScaledo_suffix'),
    'AsLnN': '0'
}
##### Electron resolution
nuisances['eleres'] = {
    'name': 'CMS_res_e_2022EE',
    'skipCMS' : 1,
    'kind': 'suffix',
    'type': 'shape',
    'mapUp': 'electronResolutionup',
    'mapDown': 'electronResolutiondo',
    #'separator': '__',
    'samples': dict((skey, ['1', '1']) for skey in mc),
    'folderUp': makeMCDirectory('electronResolutionup_suffix'),
    'folderDown': makeMCDirectory('electronResolutiondo_suffix'),
    'AsLnN': '0'
}

##### Muon scale
nuisances['muoscale'] = {
    'name': 'CMS_scale_m_2022EE',
    'skipCMS' : 1,
    'kind': 'suffix',
    'type': 'shape',
    'mapUp': 'muonScaleup',
    'mapDown': 'muonScaledo',
    #'separator': '__',
    'samples': dict((skey, ['1', '1']) for skey in mc),
    'folderUp': makeMCDirectory('muonScaleup_suffix'),
    'folderDown': makeMCDirectory('muonScaledo_suffix'),
    'AsLnN': '0'
}
##### Muon resolution
nuisances['muores'] = {
    'name': 'CMS_res_m_2022EE',
    'skipCMS' : 1,
    'kind': 'suffix',
    'type': 'shape',
    'mapUp': 'muonResolutionup',
    'mapDown': 'muonResolutiondo',
    #'separator': '__',
    'samples': dict((skey, ['1', '1']) for skey in mc),
    'folderUp': makeMCDirectory('muonResolutionup_suffix'),
    'folderDown': makeMCDirectory('muonResolutiondo_suffix'),
    'AsLnN': '0'
}

## B-tagger
#Fixed BTV SF variations
for flavour in ['bc', 'light']:
    for corr in ['uncorrelated', 'correlated']:
        btag_syst = [f'btagSF{flavour}_up_{corr}/btagSF{flavour}', f'btagSF{flavour}_down_{corr}/btagSF{flavour}']
        if corr == 'correlated':
            name = f'CMS_btag_fixedWP_{flavour}_{corr}'
        else:
            name = f'CMS_btag_fixedWP_{flavour}_uncorrelated_2022EE'
        nuisances[f'btagSF{flavour}{corr}'] = {
            'name': name,
            'skipCMS' : 1,
            'kind': 'weight',
            'type': 'shape',
            'samples': dict((skey, btag_syst) for skey in mc),
        }


##### Trigger Scale Factors                                                                                                                                                                                

trig_syst = ['TriggerSFWeight_2l_u/TriggerSFWeight_2l', 'TriggerSFWeight_2l_d/TriggerSFWeight_2l']

nuisances['trigg'] = {
    'name': 'CMS_eff_hwwtrigger_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': dict((skey, trig_syst) for skey in mc)
}

##### Electron Efficiency and energy scale

nuisances['eff_e'] = {
    'name': 'CMS_eff_e_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': dict((skey, ['SFweightEleUp', 'SFweightEleDown']) for skey in mc),
}

##### Muon Efficiency and energy scale

nuisances['eff_m'] = {
    'name': 'CMS_eff_m_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': dict((skey, ['SFweightMuUp', 'SFweightMuDown']) for skey in mc),
}


nuisances['PU'] = {
    'name'    : 'CMS_pileup_2022EE',
    'skipCMS'    : 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': dict((skey, ['puWeightUp/puWeight', 'puWeightDown/puWeight']) for skey in mc),
    'AsLnN'   : '0'
}

##### PS

nuisances['PS_ISR']  = {
    'name'    : 'ps_isr',
    'skipCMS' : 1,
    'kind'    : 'weight',
    'type'    : 'shape',
    'samples' : dict((skey, ['PSWeight[2]', 'PSWeight[0]']) for skey in mc if skey not in ['qqH_htt']),
    'AsLnN'   : '0',
}
nuisances['PS_FSR']  = {
    'name'    : 'ps_fsr',
    'skipCMS' : 1,
    'kind'    : 'weight',
    'type'    : 'shape',
    'samples' : dict((skey, ['PSWeight[3]', 'PSWeight[1]']) for skey in mc if skey not in ['qqH_htt']),
    'AsLnN'   : '0',
}

nuisances['UE_CP5']  = {
    'name'    : 'UEPS',
    'type'    : 'lnN',
    'samples' : dict((skey, '1.015') for skey in mc),
}


##### pdf uncertainties
pdf_variations = ["LHEPdfWeight[%d]" %i for i in range(1,103)] # Float_t LHE pdf variation weights (w_var / w_nominal) for LHA IDs  320901 - 321000
# the 2022 and 2023 single top (s, t channel) samples have only 101 PDF weights: use 1 for the missing ones
pdf_variations_top = ["(LHEPdfWeight.size() > %d ? LHEPdfWeight[%d] : 1.f)" % (i, i) for i in range(1,103)]
nuisances['pdf_WW']  = {
    'name'  : 'CMS_pdf_WW',
    'skipCMS' : 1,
    'kind'  : 'weight_rms',
    'type'  : 'shape',
    'AsLnN': '0',
    'samples'  : {
        'WW'   : pdf_variations,
    },
}

nuisances['pdf_top']  = {
    'name'  : 'CMS_pdf_top',
    'skipCMS' : 1,
    'kind'  : 'weight_rms',
    'type'  : 'shape',
    'AsLnN': '0',
    'samples'  : {
        'top'   : pdf_variations_top,
    },
}

valuesggh = HiggsXS.GetHiggsProdXSNP('ggH','125.38','pdf','sm')
valuesggzh = HiggsXS.GetHiggsProdXSNP('ggZH','125.38','pdf','sm')

nuisances['pdf_Higgs_ggH']  = {
    'name'  : 'pdf_Higgs_gg',
    'skipCMS' : 1,
    'type'  : 'lnN',
    'samples'  : {
        'ggH_hww' : valuesggh,
        'ggH_htt' : valuesggh,
        'ggZH_hww' : valuesggzh
    },
}

values = HiggsXS.GetHiggsProdXSNP('ttH','125.38','pdf','sm')

nuisances['pdf_Higgs_ttH']  = {
    'name'  : 'pdf_Higgs_ttH',
    'skipCMS' : 1,
    'type'  : 'lnN',
    'samples'  : {
        'ttH_hww' : valuesggh,
    },
}

valuesqqh = HiggsXS.GetHiggsProdXSNP('vbfH','125.38','pdf','sm')
valueswh = HiggsXS.GetHiggsProdXSNP('WH','125.38','pdf','sm')
valueszh = HiggsXS.GetHiggsProdXSNP('ZH','125.38','pdf','sm')

nuisances['pdf_Higgs_qqbar']  = {
    'name'  : 'pdf_Higgs_qqbar',
    'skipCMS' : 1,
    'type'  : 'lnN',
    'samples'  : {
        'qqH_hww' : valuesqqh,
        'qqH_htt' : valuesqqh,
        'WH_hww' : valueswh,
        'ZH_hww' : valueszh,
    },
}

nuisances['pdf_qqbar'] = {
    'name': 'pdf_qqbar',
    'type': 'lnN',
    'samples': {
        #'VZ': '1.04',
        #'Vg': '1.04',
        #'VgS': '1.04', # PDF: 0.0064 / 0.1427 = 0.0448493
        'Others' : '1.04',
    },
}

delta = 0.25
vgs_cond = "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)"

vgs_norm_up = f"(1.0 + {delta} * {vgs_cond})"
vgs_norm_down = f"(1.0 - {delta} * {vgs_cond})"

nuisances["vgs_norm"] = {
    "name": "CMS_hww_VgS_norm",
    "skipCMS": 1,
    "kind": "weight",
    "type": "shape",
    "samples": {
        "Others": [vgs_norm_up, vgs_norm_down],
    },
}


## This should work for samples with either 8 or 9 LHE scale weights (Length$(LHEScaleWeight) == 8 or 9)
variations = ['Alt(LHEScaleWeight,0,1)',
              'Alt(LHEScaleWeight,1,1)',
              'Alt(LHEScaleWeight,3,1)',
              'Alt(LHEScaleWeight,nLHEScaleWeight-4,1)',
              'Alt(LHEScaleWeight,nLHEScaleWeight-2,1)',
              'Alt(LHEScaleWeight,nLHEScaleWeight-1,1)']

nuisances['QCDscale_top']  = {
    'name'  : 'QCDscale_ttbar',
    'skipCMS' : 1,
    'kind'  : 'weight_envelope',
    'type'  : 'shape',
    'samples'  : {'top' : variations}
}

nuisances['QCDscale_DY'] = {
    'name': 'QCDscale_V',
    'skipCMS' : 1,
    'kind'  : 'weight_envelope',
    'type': 'shape',
    'samples': {'DY': variations}
}

nuisances['QCDscale_VV'] = {
    'name' : 'QCDscale_WW',
    'skipCMS' : 1,
    'kind' : 'weight_envelope',
    'type' : 'shape',
    'samples' : {'WW'  : variations}
}

nuisances['QCDscale_ggWW'] = {
    'name': 'QCDscale_ggWW',
    'type': 'lnN',
    'samples': {'ggWW': '1.15'},
}

variations_ggH = ['Alt(LHEScaleWeight,0,1)*NormTHU_ggH_hww_QCDscale_ggH_SPECIAL_NUIS_envelope0',
              'Alt(LHEScaleWeight,1,1)*NormTHU_ggH_hww_QCDscale_ggH_SPECIAL_NUIS_envelope1',
              'Alt(LHEScaleWeight,3,1)*NormTHU_ggH_hww_QCDscale_ggH_SPECIAL_NUIS_envelope2',
              'Alt(LHEScaleWeight,nLHEScaleWeight-4,1)*NormTHU_ggH_hww_QCDscale_ggH_SPECIAL_NUIS_envelope3',
              'Alt(LHEScaleWeight,nLHEScaleWeight-2,1)*NormTHU_ggH_hww_QCDscale_ggH_SPECIAL_NUIS_envelope4',
              'Alt(LHEScaleWeight,nLHEScaleWeight-1,1)*NormTHU_ggH_hww_QCDscale_ggH_SPECIAL_NUIS_envelope5']

nuisances['QCDscale_ggH_shape'] = {
    'name' : 'QCDscale_ggH_ACCEPT',
    'skipCMS' : 1,
    'kind' : 'weight_envelope',
    'type' : 'shape',
    'samples' : {'ggH_hww'  : variations_ggH}
}

values = HiggsXS.GetHiggsProdXSNP('ggH','125.38','scale','sm')

nuisances['QCDscale_ggH_norm'] = {
    'name': 'QCDscale_ggH', 
    'samples': {
        'ggH_hww': values,
        'ggH_htt': values
    },
    'type': 'lnN'
}

variations_qqH = ['Alt(LHEScaleWeight,0,1)*NormTHU_qqH_hww_QCDscale_qqH_SPECIAL_NUIS_envelope0',
              'Alt(LHEScaleWeight,1,1)*NormTHU_qqH_hww_QCDscale_qqH_SPECIAL_NUIS_envelope1',
              'Alt(LHEScaleWeight,3,1)*NormTHU_qqH_hww_QCDscale_qqH_SPECIAL_NUIS_envelope2',
              'Alt(LHEScaleWeight,nLHEScaleWeight-4,1)*NormTHU_qqH_hww_QCDscale_qqH_SPECIAL_NUIS_envelope3',
              'Alt(LHEScaleWeight,nLHEScaleWeight-2,1)*NormTHU_qqH_hww_QCDscale_qqH_SPECIAL_NUIS_envelope4',
              'Alt(LHEScaleWeight,nLHEScaleWeight-1,1)*NormTHU_qqH_hww_QCDscale_qqH_SPECIAL_NUIS_envelope5']

nuisances['QCDscale_qqH_shape'] = {
    'name': 'QCDscale_qqH_ACCEPT',
    'skipCMS': 1,
    'kind' : 'weight_envelope',
    'type' : 'shape',
    'samples' : {'qqH_hww'  : variations_qqH}
}

values = HiggsXS.GetHiggsProdXSNP('vbfH','125.38','scale','sm')

nuisances['QCDscale_qqH_norm'] = {
    'name': 'QCDscale_qqH', 
    'samples': {
        'qqH_hww': values,
        'qqH_htt': values
    },
    'type': 'lnN'
}

valueswh = HiggsXS.GetHiggsProdXSNP('WH','125.38','scale','sm')
valueszh = HiggsXS.GetHiggsProdXSNP('ZH','125.38','scale','sm')

nuisances['QCDscale_VH'] = {
    'name': 'QCDscale_VH', 
    'samples': {
        'WH_hww': valueswh,
        'ZH_hww': valueszh,
    },
    'type': 'lnN',
}

values = HiggsXS.GetHiggsProdXSNP('ggZH','125.38','scale','sm')

nuisances['QCDscale_ggZH'] = {
    'name': 'QCDscale_ggZH', 
    'samples': {
        'ggZH_hww': values
    },
    'type': 'lnN',
}

values = HiggsXS.GetHiggsProdXSNP('ttH','125.38','scale','sm')

nuisances['QCDscale_ttH'] = {
    'name': 'QCDscale_ttH',
    'samples': {
        'ttH_hww': values
    },
    'type': 'lnN',
}

thus = [
    # ('THU_ggH_Mu', 'ggH_mu'), # QCD uncertainty split into 4 independent sources: ggH_Mu: normalization, ggH_res: resummation, ggH_Mig01: 0-1 jet category migration, ggH_Mig12 1-2 jet category migration
    ('THU_ggH_Res', 'ggH_res'),
    # ('THU_ggH_Mig01', 'ggH_mig01'),
    # ('THU_ggH_Mig12', 'ggH_mig12'),
    # ('THU_ggH_VBF2j', 'ggH_VBF2j'), # VBF topology
    # ('THU_ggH_VBF3j', 'ggH_VBF3j'), # VBF topology
    # ('THU_ggH_PT60', 'ggH_pT60'), # Migration uncertainty around the 60 GeV boundary
    # ('THU_ggH_PT120', 'ggH_pT120'), # Migration uncertainty around the 120 GeV boundary
    ('THU_ggH_qmtop', 'ggH_qmtop') # Difference between finite top mass dependence @NLO vs @LO evaluated using Powheg NNLOPS taken as uncertainty on the treatment of top mass in ggF loop
]

for name, vname in thus:

    updown = [f'{vname}', f'(2. - {vname})']

    nuisances[name] = {
        'name': name,
        'skipCMS': 1,
        'kind': 'weight',
        'type': 'shape',
        'samples': dict((skey, updown) for skey in ['ggH_hww']),
    }


#  uncertainty sources
#  10 QCD-nuisances:  1 x yields uncertainty on the inclusive xsec, 9 x migration uncertainties (1 x 3rd jet veto, 6 x Mjj cuts, 1 x PTH cut, 1 x 01->2 jetBin)

thusQQH = [
#   ("THU_qqH_YIELD","qqH_YIELD"),
#   ("THU_qqH_PTH200","qqH_PTH200"),
#   ("THU_qqH_Mjj60","qqH_Mjj60"),
#   ("THU_qqH_Mjj120","qqH_Mjj120"),
#   ("THU_qqH_Mjj350","qqH_Mjj350"),
#   ("THU_qqH_Mjj700","qqH_Mjj700"),
#   ("THU_qqH_Mjj1000","qqH_Mjj1000"),
#   ("THU_qqH_Mjj1500","qqH_Mjj1500"),
#   ("THU_qqH_PTH25","qqH_PTH25"),
#   ("THU_qqH_JET01","qqH_JET01"),
  ("THU_qqH_EWK","qqH_EWK"), # Electroweak corrections
]

for name, vname in thusQQH:

    updown = [f'{vname}', f'(2. - {vname})']

    nuisances[name] = {
        'name': name,
        'skipCMS': 1,
        'kind': 'weight',
        'type': 'shape',
        'samples': dict((skey, updown) for skey in ['qqH_hww']),
        }

##### FAKES

nuisances['fake_syst'] = {
    'name': 'CMS_fake_syst',
    'skipCMS': 1,
    'type': 'lnN',
    'samples': {
        'Fake': '1.3'
    },
}

#nuisances['fake_syst_m'] = {
#    'name': 'CMS_fake_syst_m',
#    'skipCMS': 1,
#    'type': 'lnN',
#    'samples': {
#        'Fake_m': '1.3'
#    },
#}

nuisances['fake_ele'] = {
    'name': 'CMS_fake_e_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': {
        'Fake': ['fakeWEleUp', 'fakeWEleDown'],
    }
}

nuisances['fake_ele_stat'] = {
    'name': 'CMS_fake_stat_e_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': {
        'Fake': ['fakeWStatEleUp', 'fakeWStatEleDown']
    }
}

nuisances['fake_mu'] = {
    'name': 'CMS_fake_m_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': {
        'Fake': ['fakeWMuUp', 'fakeWMuDown'],
    }
}

nuisances['fake_mu_stat'] = {
    'name': 'CMS_fake_stat_m_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': {
        'Fake': ['fakeWStatMuUp', 'fakeWStatMuDown'],
    }
}

# Fake rate: variation of the EWK (DY + W+jets) subtraction in the fake-rate measurement
nuisances['fake_ele_ewk'] = {
    'name': 'CMS_fake_ewk_e_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': {
        'Fake': ['fakeWEWKEleUp', 'fakeWEWKEleDown'],
    }
}

nuisances['fake_mu_ewk'] = {
    'name': 'CMS_fake_ewk_m_2022EE',
    'skipCMS': 1,
    'kind': 'weight',
    'type': 'shape',
    'samples': {
        'Fake': ['fakeWEWKMuUp', 'fakeWEWKMuDown'],
    }
}

nuisances['lumi_13p6TeV_222324'] = {
        'name': 'lumi_13p6TeV_222324',
        'type': 'lnN',
        'samples': dict((skey, '1.0138') for skey in mc)
}


##rate parameters

nuisances['DYnorm0j']  = {
               'name'  : 'CMS_hww_DYnorm0j_2022EE',
               'samples'  : {
                   'DY' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts0j
              }

nuisances['DYnorm1j']  = {
               'name'  : 'CMS_hww_DYnorm1j_2022EE',
               'samples'  : {
                   'DY' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts1j
              }

nuisances['DYnorm2j']  = {
                 'name'  : 'CMS_hww_DYnorm2j_2022EE',
                 'samples'  : {
                   'DY' : '1.00',
                     },
                 'type'  : 'rateParam',
                 'cuts'  : cuts2j
                }


nuisances['WWnorm0j']  = {
               'name'  : 'CMS_hww_WWnorm0j_2022EE',
               'samples'  : {
                   'WW' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts0j
              }

nuisances['ggWWnorm0j']  = {
               'name'  : 'CMS_hww_WWnorm0j_2022EE',
               'samples'  : {
                   'ggWW' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts0j
              }

nuisances['WWnorm1j']  = {
               'name'  : 'CMS_hww_WWnorm1j_2022EE',
               'samples'  : {
                   'WW' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts1j
              }

nuisances['ggWWnorm1j']  = {
               'name'  : 'CMS_hww_WWnorm1j_2022EE',
               'samples'  : {
                   'ggWW' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts1j
              }

nuisances['WWnorm2j']  = {
               'name'  : 'CMS_hww_WWnorm2j_2022EE',
               'samples'  : {
                   'WW' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts2j
              }

nuisances['ggWWnorm2j']  = {
               'name'  : 'CMS_hww_WWnorm2j_2022EE',
               'samples'  : {
                   'ggWW' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts2j
              }

nuisances['Topnorm0j']  = {
               'name'  : 'CMS_hww_Topnorm0j_2022EE',
               'samples'  : {
                   'top' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts0j
              }

nuisances['Topnorm1j']  = {
               'name'  : 'CMS_hww_Topnorm1j_2022EE',
               'samples'  : {
                   'top' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts1j
              }

nuisances['Topnorm2j']  = {
               'name'  : 'CMS_hww_Topnorm2j_2022EE',
               'samples'  : {
                   'top' : '1.00',
                   },
               'type'  : 'rateParam',
               'cuts'  : cuts2j
              }

autoStats = True
if autoStats:
    ## Use the following if you want to apply the automatic combine MC stat nuisances.
    nuisances['stat'] = {
        'type': 'auto',
        'maxPoiss': '10',
        'includeSignal': '0',
        #  nuisance ['maxPoiss'] =  Number of threshold events for Poisson modelling
        #  nuisance ['includeSignal'] =  Include MC stat nuisances on signal processes (1=True, 0=False)
        'samples': {}
    }
