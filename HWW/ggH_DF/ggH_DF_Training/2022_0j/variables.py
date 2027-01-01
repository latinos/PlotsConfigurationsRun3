# NN-training datasets: tree stored by mkShapesRDF in trees/<cut>/<sample>/Events
# Branches as in HWW/ggH_DF/2024/variables_df_0j.py, with per-process values:
#  - ggH_norm, pdf_ggH: ggH values for ggH_hww (STXS category 100-199), 1.0 for the other processes
#  - QCD_scale: LHEScaleWeight[0] / [nLHEScaleWeight-1]; ggWW has no LHE weights -> lnN 1.15 (1.15 / 1/1.15), see aliases.py
#  - fake_syst: 1.3 / 0.7 for Fake (data, run > 1), 1.0 for the other processes
#  - pu, PS_ISR, PS_FSR: pileup and parton-shower weights relative to the nominal, as in ggH_DF/<era>/nuisances.py
#  - MC-only weights (LHE, PS, pileup, electron SF, b-tag SF) are exactly 1.0 for Fake (see aliases.py)
#  - *_met_up/down: unclustered-energy MET variations (MC); nominal values for Fake

variables = {}

variables['tree'] = {
    'tree' : {
        'drll'                  : 'drll',
        'drll_met_up'           : 'drll_unclustEnup',
        'drll_met_down'         : 'drll_unclustEndo',
        'mth'                   : 'mth',
        'mth_met_up'            : 'mth_unclustEnup',
        'mth_met_down'          : 'mth_unclustEndo',
        'mll'                   : 'mll',
        'mll_met_up'            : 'mll_unclustEnup',
        'mll_met_down'          : 'mll_unclustEndo',
        'ggH_norm_down'         : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 0.954 : 1.0)',
        'ggH_norm_up'           : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 1.016 : 1.0)',
        'QCD_scale_up'          : '(QCDscale_training_up)',
        'QCD_scale_down'        : '(QCDscale_training_down)',
        'pdf_ggH_up'            : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 1.025 : 1.0)',
        'pdf_ggH_down'          : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 0.975 : 1.0)',
        'eff_e_up'              : 'SFweightEleUp',
        'eff_e_down'            : 'SFweightEleDown',
        'btag_bc_corr_up'       : 'btagSFbc_up_correlated/btagSFbc',
        'btag_bc_corr_down'     : 'btagSFbc_down_correlated/btagSFbc',
        'PS_FSR_d'              : 'PSWeight[3]',
        'PS_FSR_u'              : 'PSWeight[1]',
        'pu_up'                 : '(puWeight != 0 ? puWeightUp/puWeight : 1.0)',
        'pu_down'               : '(puWeight != 0 ? puWeightDown/puWeight : 1.0)',
        'PS_ISR_d'              : 'PSWeight[2]',
        'PS_ISR_u'              : 'PSWeight[0]',
        'fake_syst_up'          : '((run > 1) ? 1.3 : 1.0)',
        'fakes_syst_down'       : '((run > 1) ? 0.7 : 1.0)',
    },
    'cuts' : ['hww_sr'],
}
