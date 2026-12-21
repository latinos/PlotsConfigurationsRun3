# Grouped histograms shown in the stacked plots
groupPlot = {}

groupPlot['top'] = {
    'nameHR'   : 'top',
    'isSignal' : 0,
    'color'    : '#ffa90e',
    'samples'  : ['top']
}

groupPlot['Fake'] = {
    'nameHR'   : 'nonprompt',
    'isSignal' : 0,
    'color'    : '#94a4a2',
    'samples'  : ['Fake']
}

groupPlot['WW'] = {
    'nameHR'   : 'WW',
    'isSignal' : 0,
    'color'    : '#3f90da',
    'samples'  : ['WW', 'ggWW']
}

groupPlot['DY'] = {
    'nameHR'   : 'DY',
    'isSignal' : 0,
    'color'    : '#832db6',
    'samples'  : ['DY']
}

groupPlot['Others'] = {
    'nameHR'   : 'others',
    'isSignal' : 0,
    'color'    : '#92dadd',
    'samples'  : ['Others']
}

groupPlot['VVV'] = {
    'nameHR'   : 'VVV',
    'isSignal' : 0,
    'color'    : '#717581',
    'samples'  : ['VVV']
}

groupPlot['ggF'] = {
    'nameHR'   : 'ggF',
    'isSignal' : 1,
    'color'    : '#bd1f01',
    'samples'  : ['ggH_hww']
}

groupPlot['VBF'] = {
    'nameHR'   : 'VBF',
    'isSignal' : 1,
    'color'    : '#b9ac70',
    'samples'  : ['qqH_hww']
}


# Individual samples: keys must match keys in samples.py
plot = {}

# Backgrounds
plot['DY'] = {
    'nameHR'   : 'DY',
    'color'    : 418,
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['top'] = {
    'nameHR'   : 'top',
    'color'    : 400,
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['Fake'] = {
    'nameHR'   : 'nonprompt_m',
    'color'    : 921,
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['WW'] = {
    'nameHR'   : 'WW',
    'color'    : 851,
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['ggWW'] = {
    'nameHR'   : 'ggWW',
    'color'    : 921,
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['Others'] = {
    'nameHR'   : 'Others',
    'color'    : '#a96b59',
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['VVV'] = {
    'nameHR'   : 'VVV',
    'color'    : 617,
    'isSignal' : 0,
    'isData'   : 0,
    'scale'    : 1.0,
}

# Higgs
plot['ggH_hww'] = {
    'nameHR'   : 'ggF',
    'color'    : 632,
    'isSignal' : 1,
    'isData'   : 0,
    'scale'    : 1.0,
}

plot['qqH_hww'] = {
    'nameHR'   : 'VBF',
    'color'    : 632,
    'isSignal' : 1,
    'isData'   : 0,
    'scale'    : 1.0,
}

# Data
plot['DATA'] = {
    'nameHR'   : 'Data',
    'color'    : 1,
    'isSignal' : 0,
    'isData'   : 1,
    'isBlind'  : 0
}


# Legend definition
legend = {}
legend['lumi'] = 'L =  109.08 fb^{-1}'
legend['sqrt'] = '13.6 TeV'
