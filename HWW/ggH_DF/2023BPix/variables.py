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


### INFERNO 0J 3FEAT ###

variables['inferno_0j_lt20_3feat'] = {
    'name'  : 'inferno_0j_lt20_3feat',            
    'range' : (10, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_0j_lt20_3feat_fine_binning'] = {
    'name'  : 'inferno_0j_lt20_3feat',            
    'range' : (100, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_0j_ge20_3feat'] = {
    'name'  : 'inferno_0j_ge20_3feat',            
    'range' : (10, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_0j_ge20_3feat_fine_binning'] = {
    'name'  : 'inferno_0j_ge20_3feat',            
    'range' : (100, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

### INFERNO 1J 3FEAT ###

variables['inferno_1j_lt20_3feat'] = {
    'name'  : 'inferno_1j_lt20_3feat',            
    'range' : (10, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_1j_lt20_3feat_fine_binning'] = {
    'name'  : 'inferno_1j_lt20_3feat',            
    'range' : (100, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_1j_ge20_3feat'] = {
    'name'  : 'inferno_1j_ge20_3feat',            
    'range' : (10, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_1j_ge20_3feat_fine_binning'] = {
    'name'  : 'inferno_1j_ge20_3feat',            
    'range' : (100, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

### INFERNO 2J ###

variables['inferno_2j'] = {
    'name'  : 'inferno_2j',            
    'range' : (10, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['inferno_2j_fine_binning'] = {
    'name'  : 'inferno_2j',            
    'range' : (100, 0.0, 1.0),          
    'xaxis' : 'Inference-aware discriminant', 
    'fold'  : 3,
    'blind' : dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

### MLL:MTH ###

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

variables['nvtx'] = {     
    'name'  : 'PV_npvsGood',      
    'range' : (100, 0, 100),  
    'xaxis' : 'number of vertices', 
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['mll'] = {
    'name': 'mll',    
    'range' : (20,0,200), 
    'xaxis' : r'$m_{ll}$ [GeV]',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['ptll']  = {  
    'name': 'ptll',     
    'range' : (40,0,200),   
    'xaxis' : r'$p_{T}^{ll}$ [GeV]',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['drll']  = {
    'name': 'drll',
    'range' : (50, 0,5),
    'xaxis' : r'$\Delta R_{ll}$',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['dphill']  = {
    'name': 'dphill',
    'range' : (50,0,5),
    'xaxis' : r'$\Delta \phi_{ll}$',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['pt1']  = { 
    'name': 'Lepton_pt[0]',     
    'range' : (40,0,200),
    'xaxis' : r'$p_{T}$ 1st lep',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])                        
}

variables['pt2']  = {
    'name': 'Lepton_pt[1]',     
    'range' : (40,0,160),   
    'xaxis' : r'$p_{T}$ 2nd lep',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])                         
}

variables['eta1']  = {
    'name': 'Lepton_eta[0]',     
    'range' : (50,-2.5,2.5),   
    'xaxis' : r'$\eta$ 1st lep',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])                         
}

variables['eta2']  = {
    'name': 'Lepton_eta[1]',     
    'range' : (50,-2.5,2.5),   
    'xaxis' : r'$\eta$ 2nd lep',
    'fold'  : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])                       
}


# MET
variables['trkMet']  = { 
    'name': 'TkMET_pt',
    'range' : (20,0,200),
    'xaxis' : 'trk met [GeV]',
    'fold' : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['puppimet']  = {
    'name': 'PuppiMET_pt',
    'range' : (20,0,200),
    'xaxis' : r'Puppi MET $p_{T}$ [GeV]',
    'fold' : 3,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

############# New Jet processing
variables['njet']  = {
    'name': 'Sum(CleanJet_pt>30)',
    'range' : (5,0,5),
    'xaxis' : 'Number of jets',
    'fold' : 2,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['jetpt1']  = {
    'name': 'Alt(CleanJet_pt, 0, -99) - 9999.9*(CleanJet_pt[0]<30)',
    'range' : (40,0,200),
    'xaxis' : r'$p_{T}$ 1st jet',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['jetpt2']  = {
    'name': 'Alt(CleanJet_pt, 1, -99)  - 9999.9*(CleanJet_pt[1]<30)',
    'range' : (40,0,200),
    'xaxis' : r'$p_{T}$ 2nd jet',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['jeteta1']  = {
    'name': 'Alt(CleanJet_eta, 0, -99) - 9999.9*(CleanJet_pt[0]<30)',
    'range' : (30,-4.7,4.7),
    'xaxis' : r'$\eta$ 1st jet',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['jeteta1_fine_binning']  = {
    'name': 'Alt(CleanJet_eta, 0, -99) - 9999.9*(CleanJet_pt[0]<30)',
    'range' : (94,-4.7,4.7),
    'xaxis' : r'$\eta$ 1st jet',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['jeteta2']  = {
    'name': 'Alt(CleanJet_eta, 1, -99) - 9999.9*(CleanJet_pt[1]<30)',
    'range' : (30,-4.7,4.7),
    'xaxis' : r'$\eta$ 2nd jet',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['jeteta2_fine_binning']  = {
    'name': 'Alt(CleanJet_eta, 1, -99) - 9999.9*(CleanJet_pt[1]<30)',
    'range' : (94,-4.7,4.7),
    'xaxis' : r'$\eta$ 2nd jet',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['mth']  = {  
    'name': 'mth',     
    'range' : (20, 0, 200),   
    'xaxis' : r'$m_{T}^{H}$ [GeV]',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}

variables['mth_high_mass']  = {  
    'name': 'mth',     
    'range' : (20, 200, 400),   
    'xaxis' : r'$m_{T}^{H}$ [GeV]',
    'fold' : 0,
    'blind'   :  dict([(cut, 'full') for cut in cuts2j if 'hww_sr' in cut])
}
