# NN-training datasets: samples of ggH_DF/2023BPix, main processes only
exec(compile(open('../../2023BPix/samples.py').read(), '../../2023BPix/samples.py', 'exec'))

_keep = ['ggH_hww', 'qqH_hww', 'WW', 'ggWW', 'top', 'Fake']
samples = {k: v for k, v in samples.items() if k in _keep}
