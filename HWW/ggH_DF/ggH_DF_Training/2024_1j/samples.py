# NN-training datasets: samples of ggH_DF/2024, main processes only
exec(compile(open('../../2024/samples.py').read(), '../../2024/samples.py', 'exec'))

_keep = ['ggH_hww', 'qqH_hww', 'WW', 'ggWW', 'top', 'Fake']
samples = {k: v for k, v in samples.items() if k in _keep}
