_mergedCuts = []
for cut in list(cuts.keys()):
    __cutExpr = ''
    if type(cuts[cut]) == dict:
        __cutExpr = cuts[cut]['expr']
        for cat in list(cuts[cut]['categories'].keys()):
            _mergedCuts.append(cut + '_' + cat)
    elif type(cuts[cut]) == str:
        _mergedCuts.append(cut)

cuts2j = _mergedCuts

variables = {}

variables['events'] = {
    'name'  : '1',      
    'range' : (1,0,2),  
    'xaxis' : 'events', 
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware'] = {
    'name'  : 'inference_aware',
    'range' : (10, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_fine_binning'] = {
    'name'  : 'inference_aware',
    'range' : (100, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

# SNN multiclassifier, binning as in commit a4d4cb9
variables['classvbf_SNN'] = {
    'name'  : 'vbf_clf[0]',
    'range' : ([0.25, 0.517, 0.599, 0.67, 0.74, 0.795, 0.865, 0.908, 1.],),
    'xaxis' : 'SNN discriminant vbf',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['classtop_SNN'] = {
    'name'  : 'vbf_clf[2]',
    'range' : (15, 0.25, 1.),
    'xaxis' : 'SNN discriminant top',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['classww_SNN'] = {
    'name'  : 'vbf_clf[3]',
    'range' : (15, 0.25, 1.),
    'xaxis' : 'SNN discriminant ww',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['classggh_SNN'] = {
    'name'  : 'vbf_clf[1]',
    'range' : (15, 0.25, 1.),
    'xaxis' : 'SNN discriminant ggh',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}
