# NN-training datasets: tree stored by mkShapesRDF in trees/<cut>/<sample>/Events
# Branches as in HWW/ggH_DF/2024/variables_df_1j.py, with per-process values:
#  - ggH_norm, pdf_ggH: ggH values for ggH_hww (STXS category 100-199), 1.0 for the other processes
#  - QCD_scale: LHEScaleWeight[0] / [nLHEScaleWeight-1]; ggWW has no LHE weights -> lnN 1.15 (1.15 / 1/1.15), see aliases.py
#  - fake_syst: 1.3 / 0.7 for Fake (data, run > 1), 1.0 for the other processes
#  - pu, PS_ISR, PS_FSR: pileup and parton-shower weights relative to the nominal, as in ggH_DF/<era>/nuisances.py
#  - MC-only weights (LHE, PS, pileup, electron SF, b-tag SF) are exactly 1.0 for Fake (see aliases.py)
#  - btag_bc_2024 (2024-specific b-tag variation): not present for this era -> nominal (1.0)

variables = {}

variables['tree'] = {
    'tree' : {
        'drll'                  : 'drll',
        'mth'                   : 'mth',
        'mll'                   : 'mll',
        'ggH_norm_down'         : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 0.954 : 1.0)',
        'ggH_norm_up'           : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 1.016 : 1.0)',
        'QCD_scale_up'          : '(QCDscale_training_up)',
        'QCD_scale_down'        : '(QCDscale_training_down)',
        'pdf_ggH_up'            : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 1.025 : 1.0)',
        'pdf_ggH_down'          : '((HTXS_stage1_1_fine_cat_pTjet30GeV >= 100 && HTXS_stage1_1_fine_cat_pTjet30GeV < 200) ? 0.975 : 1.0)',
        'btag_bc_corr_up'       : 'btagSFbc_up_correlated/btagSFbc',
        'btag_bc_corr_down'     : 'btagSFbc_down_correlated/btagSFbc',
        'btag_bc_2024_up'       : '1.0',
        'btag_bc_2024_down'     : '1.0',
        'pu_up'                 : '(puWeight != 0 ? puWeightUp/puWeight : 1.0)',
        'pu_down'               : '(puWeight != 0 ? puWeightDown/puWeight : 1.0)',
        'PS_ISR_d'              : 'PSWeight[2]',
        'PS_ISR_u'              : 'PSWeight[0]',
        'PS_FSR_d'              : 'PSWeight[3]',
        'PS_FSR_u'              : 'PSWeight[1]',
        'fake_syst_up'          : '((run > 1) ? 1.3 : 1.0)',
        'fakes_syst_down'       : '((run > 1) ? 0.7 : 1.0)',
    },
    'cuts' : ['hww_sr'],
}
