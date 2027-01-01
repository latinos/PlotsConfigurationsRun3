# NN-training datasets: samples of ggH_DF/2022, main processes only
exec(compile(open('../../2022/samples.py').read(), '../../2022/samples.py', 'exec'))

_keep = ['ggH_hww', 'qqH_hww', 'WW', 'ggWW', 'top', 'Fake']
samples = {k: v for k, v in samples.items() if k in _keep}
