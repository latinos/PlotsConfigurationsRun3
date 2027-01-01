# NN-training datasets: samples of VBF_DF/2023, main processes only
exec(compile(open('../../2023/samples.py').read(), '../../2023/samples.py', 'exec'))

_keep = ['ggH_hww', 'qqH_hww', 'WW', 'ggWW', 'top']
samples = {k: v for k, v in samples.items() if k in _keep}
