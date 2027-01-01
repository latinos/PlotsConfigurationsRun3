# NN-training datasets: signal region of VBF_DF/2023BPix, categories ['2j']
exec(compile(open('../../2023BPix/cuts.py').read(), '../../2023BPix/cuts.py', 'exec'))

_cats = ['2j']
cuts = {'hww_sr': {
    'expr': cuts['hww_sr']['expr'],
    'categories': {c: cuts['hww_sr']['categories'][c] for c in _cats},
}}
