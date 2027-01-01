# NN-training datasets: signal region of ggH_DF/2024, categories ['2j']
exec(compile(open('../../2024/cuts.py').read(), '../../2024/cuts.py', 'exec'))

_cats = ['2j']
cuts = {'hww_sr': {
    'expr': cuts['hww_sr']['expr'],
    'categories': {c: cuts['hww_sr']['categories'][c] for c in _cats},
}}
