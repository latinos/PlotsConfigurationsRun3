# NN-training datasets: from ggH_DF/2023BPix/nuisances.py keep only the variations (JES, MET)
# whose varied branches are stored in the tree (their friend trees must be attached)
import re
# the analysis nuisances.py loops over the analysis cuts: evaluate it with those, then restore ours
_training_cuts = cuts
exec(compile(open('../../2023BPix/cuts.py').read(), '../../2023BPix/cuts.py', 'exec'))
exec(compile(open('../../2023BPix/nuisances.py').read(), '../../2023BPix/nuisances.py', 'exec'))
cuts = _training_cuts

_exprs = [e for _v in variables.values() for e in _v['tree'].values()]
nuisances = {k: n for k, n in nuisances.items()
             if n.get('kind') == 'suffix'
             and any('_' + n['mapUp'] in e or '_' + n['mapDown'] in e for e in _exprs)}
