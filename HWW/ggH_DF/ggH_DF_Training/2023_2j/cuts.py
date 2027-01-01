# NN-training datasets: signal region of ggH_DF/2023, categories ['2j']
exec(compile(open('../../2023/cuts.py').read(), '../../2023/cuts.py', 'exec'))

_cats = ['2j']
cuts = {'hww_sr': {
    'expr': cuts['hww_sr']['expr'],
    'categories': {c: cuts['hww_sr']['categories'][c] for c in _cats},
}}
