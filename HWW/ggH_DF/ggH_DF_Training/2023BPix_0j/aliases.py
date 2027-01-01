# NN-training datasets: aliases of ggH_DF/2023BPix, plus neutral inputs for Fake.
# The tree stores per-event uncertainties that exist only in MC (LHEScaleWeight, PSWeight,
# electron SF variations, b/c-tagging SF ratios, STXS category). Fake is data and has none of
# these columns: define them for Fake only, with values giving a ratio of 1.
#  - jets of Fake get flavour 0, for which evaluate_btagSFbc.cc returns exactly 1
#  - STXS category 0 for Fake -> not ggH
exec(compile(open('../../2023BPix/aliases.py').read(), '../../2023BPix/aliases.py', 'exec'))
aliases = {k: v for k, v in aliases.items() if not k.startswith('inference_aware')}  # not needed here

_fake = {
    'Jet_hadronFlavour': 'ROOT::RVecI(nJet, 0)',
    'LHEScaleWeight': 'ROOT::RVecF(9, 1.f)',
    'nLHEScaleWeight': '9',
    'PSWeight': 'ROOT::RVecF(4, 1.f)',
    'puWeight': '1.0',
    'puWeightUp': '1.0',
    'puWeightDown': '1.0',
    'HTXS_stage1_1_fine_cat_pTjet30GeV': '0',
    'LepSF2l__ele_' + eleWP + '__Up': '1.0',
    'LepSF2l__ele_' + eleWP + '__Down': '1.0',
}
# MET-varied variables (unclustEn friend trees exist only for MC): nominal for Fake
_fake.update({f'{x}_unclustEn{s}': f'({x})' for x in ['drll', 'mth', 'mll'] for s in ['up', 'do']})
aliases = {**{k: {'expr': v, 'samples': ['Fake']} for k, v in _fake.items()}, **aliases}
for _k in [k for k in aliases if k in ('btagSFbc', 'SFweightEleUp', 'SFweightEleDown') or k.startswith('btagSFbc_')]:
    aliases[_k]['samples'] = list(aliases[_k]['samples']) + ['Fake']

# QCD scale: LHEScaleWeight[0] / [nLHEScaleWeight-1]; ggWW (scalar LHEScaleWeight, nLHEScaleWeight = 0) -> 1.15 / (1/1.15)
for _v in ['up', 'down']:
    aliases['QCDscale_training_' + _v] = {
        'linesToAdd': ['#include "/afs/cern.ch/user/s/squinto/private/work/PlotsConfigurationRun3/HWW/ggH_DF/ggH_DF_Training/qcd_scale_training.cc"'],
        'expr': 'qcdScaleTraining(LHEScaleWeight, nLHEScaleWeight, ' + ('true' if _v == 'up' else 'false') + ')',
    }
