# NN-training datasets: aliases of VBF_DF/2023BPix, with qqH_EWK defined for all MC samples.
# The tree stores THU_qqH_EWK (= qqH_EWK) for every sample; the analysis defines it only for qqH_hww.
# For events outside the qqH STXS bins (200-224), e.g. HTXS = 0 (no Higgs) or 1xx (ggH),
# qqhuncertainty.cc returns exactly 1.
exec(compile(open('../../2023BPix/aliases.py').read(), '../../2023BPix/aliases.py', 'exec'))

aliases['qqH_EWK']['samples'] = [s for s in samples if s not in ('Fake', 'DATA')]
