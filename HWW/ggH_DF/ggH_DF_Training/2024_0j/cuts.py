# NN-training datasets: signal region of ggH_DF/2024, categories ['0j_pt2ge20', '0j_pt2lt20']
exec(compile(open('../../2024/cuts.py').read(), '../../2024/cuts.py', 'exec'))

_cats = ['0j_pt2ge20', '0j_pt2lt20']
cuts = {'hww_sr': {
    'expr': cuts['hww_sr']['expr'],
    'categories': {c: cuts['hww_sr']['categories'][c] for c in _cats},
}}
