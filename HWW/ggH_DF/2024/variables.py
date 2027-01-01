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
    'range' : (1,0,1),  
    'xaxis' : 'events', 
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_0j_lt20'] = {
    'name'  : 'inference_aware_0j_lt20',
    'range' : (10, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_0j_lt20_fine_binning'] = {
    'name'  : 'inference_aware_0j_lt20',
    'range' : (100, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_0j_ge20'] = {
    'name'  : 'inference_aware_0j_ge20',
    'range' : (10, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_0j_ge20_fine_binning'] = {
    'name'  : 'inference_aware_0j_ge20',
    'range' : (100, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_1j_lt20'] = {
    'name'  : 'inference_aware_1j_lt20',
    'range' : (10, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_1j_lt20_fine_binning'] = {
    'name'  : 'inference_aware_1j_lt20',
    'range' : (100, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_1j_ge20'] = {
    'name'  : 'inference_aware_1j_ge20',
    'range' : (10, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_1j_ge20_fine_binning'] = {
    'name'  : 'inference_aware_1j_ge20',
    'range' : (100, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_2j'] = {
    'name'  : 'inference_aware_2j',
    'range' : (10, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inference_aware_2j_fine_binning'] = {
    'name'  : 'inference_aware_2j',
    'range' : (100, 0.0, 1.0),
    'xaxis' : 'Inference-aware discriminant',
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['mllVSmth01leq20'] = {
    'name'  : 'mll:mth',
    'range' : ([12, 25, 40, 50, 70, 90, 210],[60, 80, 90, 110, 130, 150, 200],),
    'xaxis' : r'$m_{ll} : m_{T}^{H}$',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['mllVSmth01geq20'] = {
    'name'  : 'mll:mth',
    'range' : ([12, 25, 35, 40, 45, 50, 55, 70, 90, 210],[60, 80, 90, 100, 110, 120, 130, 150, 200],),
    'xaxis' : r'$m_{ll} : m_{T}^{H}$',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['mllVSmth2'] = {
    'name'  : 'mll:mth',
    'range' : ([12, 25, 40, 50, 70, 90, 210],[60, 80, 90, 110, 130, 150, 200],),
    'xaxis' : r'$m_{ll} : m_{T}^{H}$',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}
