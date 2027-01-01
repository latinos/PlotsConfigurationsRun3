# NN-training datasets: signal region of ggH_DF/2023BPix, categories ['0j_pt2ge20', '0j_pt2lt20']
exec(compile(open('../../2023BPix/cuts.py').read(), '../../2023BPix/cuts.py', 'exec'))

_cats = ['0j_pt2ge20', '0j_pt2lt20']
cuts = {'hww_sr': {
    'expr': cuts['hww_sr']['expr'],
    'categories': {c: cuts['hww_sr']['categories'][c] for c in _cats},
}}
