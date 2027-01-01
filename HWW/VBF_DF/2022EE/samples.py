from mkShapesRDF.lib.search_files import SearchFiles
import os
import inspect
import sys

configurations = os.path.realpath(inspect.getfile(inspect.currentframe()))

searchFiles = SearchFiles()

redirector = ""
useXROOTD = False


mcProduction = 'Summer22EE_130x_nAODv12_Full2022v12' 
mcSteps = 'MCl2loose2022EEv12__MCCorr2022EEv12JetScaling__l2tight' 
dataReco = 'Run2022EE_Prompt_nAODv12_Full2022v12'
fakeSteps = 'DATAl2loose2022EEv12__l2loose'
dataSteps = 'DATAl2loose2022EEv12__l2loose'

##############################################
###### Tree base directory for the site ######
##############################################
treeBaseDir = '/eos/cms/store/group/phys_higgs/cmshww/amassiro/HWWNano'
limitFiles = -1

def makeMCDirectory(var=""):
    _treeBaseDir = treeBaseDir + ""
    if redirector != "":
        _treeBaseDir = redirector + treeBaseDir
    if var == "":
        return "/".join([_treeBaseDir, mcProduction, mcSteps])
    else:
        return "/".join([_treeBaseDir, mcProduction, mcSteps + "__" + var])


mcDirectory   = makeMCDirectory()
fakeDirectory = os.path.join(treeBaseDir, dataReco, fakeSteps)
dataDirectory = os.path.join(treeBaseDir, dataReco, dataSteps)

samples = {}


def nanoGetSampleFiles(path, name):
    _files = searchFiles.searchFiles(path, name, redirector=redirector)
    if limitFiles != -1 and len(_files) > limitFiles:
        return [(name, _files[:limitFiles])]
    else:
        return [(name, _files)]


def CombineBaseW(samples, proc, samplelist):
    _filtFiles = list(filter(lambda k: k[0] in samplelist, samples[proc]["name"]))
    _files = list(map(lambda k: k[1], _filtFiles))
    _l = list(map(lambda k: len(k), _files))
    leastFiles = _files[_l.index(min(_l))]
    dfSmall = ROOT.RDataFrame("Runs", leastFiles)
    s = dfSmall.Sum("genEventSumw").GetValue()
    f = ROOT.TFile(leastFiles[0])
    t = f.Get("Events")
    t.GetEntry(1)
    xs = t.baseW * s

    __files = []
    for f in _files:
        __files += f
    df = ROOT.RDataFrame("Runs", __files)
    s = df.Sum("genEventSumw").GetValue()
    newbaseW = str(xs / s)
    weight = newbaseW + "/baseW"

    for iSample in samplelist:
        addSampleWeight(samples, proc, iSample, weight)


def addSampleWeight(samples, sampleName, sampleNameType, weight):
    obj = list(filter(lambda k: k[0] == sampleNameType, samples[sampleName]["name"]))[0]
    samples[sampleName]["name"] = list(
        filter(lambda k: k[0] != sampleNameType, samples[sampleName]["name"])
    )
    if len(obj) > 2:
        samples[sampleName]["name"].append(
            (obj[0], obj[1], obj[2] + "*(" + weight + ")")
        )
    else:
        samples[sampleName]["name"].append((obj[0], obj[1], "(" + weight + ")"))

hxs_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(configurations)))) + '/utils/data/lhc-hxswg-YR5/'
sys.path.append(hxs_path)
from HiggsXSection import HiggsXSection
HiggsXS = HiggsXSection()

################################################
############ DATA DECLARATION ##################
################################################

DataRun = [
    ['E','Run2022E-Prompt-v1'],
    ['F','Run2022F-Prompt-v1'],
    ['G','Run2022G-Prompt-v1'],
]

DataSets = ['MuonEG','Muon','EGamma']

DataTrig = {
    'MuonEG'         : ' Trigger_ElMu' ,
    'Muon'           : '!Trigger_ElMu && (Trigger_sngMu || Trigger_dblMu)',
    'EGamma'         : '!Trigger_ElMu && !Trigger_sngMu && !Trigger_dblMu && (Trigger_sngEl || Trigger_dblEl)'
}

#########################################
############ MC COMMON ##################
#########################################

mcCommonWeightNoMatch  = 'XSWeight*METFilter_Common*PromptGenLepMatch1l*SFweight'
mcCommonWeight         = 'XSWeight*METFilter_Common*PromptGenLepMatch2l*SFweight'


###########################################
#############  BACKGROUNDS  ###############
###########################################

# DY
files = nanoGetSampleFiles(mcDirectory, 'DYto2Tau-2Jets_MLL-50_0J') + \
        nanoGetSampleFiles(mcDirectory, 'DYto2Tau-2Jets_MLL-50_1J') + \
        nanoGetSampleFiles(mcDirectory, 'DYto2Tau-2Jets_MLL-50_2J')

samples['DY'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 10,
    }

# top
files = nanoGetSampleFiles(mcDirectory, 'TTTo2L2Nu') + \
        nanoGetSampleFiles(mcDirectory, 'TbarWplusto2L2Nu') + \
        nanoGetSampleFiles(mcDirectory, 'TWminusto2L2Nu') + \
        nanoGetSampleFiles(mcDirectory, 'ST_t-channel_top') + \
        nanoGetSampleFiles(mcDirectory, 'ST_t-channel_antitop') + \
        nanoGetSampleFiles(mcDirectory, 'ST_s-channel_plus') + \
        nanoGetSampleFiles(mcDirectory, 'ST_s-channel_minus')


samples['top'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 15,
}

addSampleWeight(samples,'top','TTTo2L2Nu','Top_pTrw')

# WW and ggWW
files = nanoGetSampleFiles(mcDirectory, 'WWTo2L2Nu')

samples['WW'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 20,
}

files = nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoENuENu') + \
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoENuMuNu') + \
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoENuTauNu') +	\
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoMuNuENu') +	\
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoMuNuMuNu') +	\
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoMuNuTauNu') +	\
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoTauNuENu') +	\
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoTauNuMuNu') +	\
    nanoGetSampleFiles(mcDirectory, 'GluGlutoContintoWWtoTauNuTauNu')

samples['ggWW'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 15,
}

"""
# VZ
files = nanoGetSampleFiles(mcDirectory, 'WZTo3LNu') + \
        nanoGetSampleFiles(mcDirectory, 'ZZ')

samples['VZ'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 30,
}

addSampleWeight(samples, 'VZ', "WZTo3LNu", "Gen_ZGstar_mass >= 50")

# Vg/Vgstar

# Vg
files = nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-10to100') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-100to200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-10to100') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-100to200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-200to400') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-400to600') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-600') + \
        nanoGetSampleFiles(mcDirectory, 'WGtoLNuG-1J')


samples['Vg'] = {
    'name': files,
    'weight': mcCommonWeightNoMatch + '*(Gen_ZGstar_mass <= 0)',
    'FilesPerJob': 50,
}

# Vg*
files = nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-10to100') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-100to200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-10to100') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-100to200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-200to400') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-400to600') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-600') + \
        nanoGetSampleFiles(mcDirectory, 'WGtoLNuG-1J') + \
        nanoGetSampleFiles(mcDirectory, "WZTo3LNu") 
        
samples['VgS'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 50,
}

addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-4to50_PTG-10to100", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-4to50_PTG-100to200", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-4to50_PTG-200", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-50_PTG-10to100", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-50_PTG-100to200", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-50_PTG-200to400", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-50_PTG-400to600", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "DYGto2LG-1Jets_MLL-50_PTG-600", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "WGtoLNuG-1J", "(Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4)")
addSampleWeight(samples, 'VgS', "WZTo3LNu", "(Gen_ZGstar_mass >= 4 && Gen_ZGstar_mass < 50)")
"""

# Others (VZ, Vg, VgS)

othersBaseWeight = 'XSWeight*METFilter_Common*SFweight'

files = nanoGetSampleFiles(mcDirectory, 'WZTo3LNu') + \
        nanoGetSampleFiles(mcDirectory, 'ZZ') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-10to100') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-100to200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-4to50_PTG-200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-10to100') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-100to200') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-200to400') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-400to600') + \
        nanoGetSampleFiles(mcDirectory, 'DYGto2LG-1Jets_MLL-50_PTG-600') + \
        nanoGetSampleFiles(mcDirectory, 'WGtoLNuG-1J') 

samples['Others'] = {
    'name': files,
    'weight': othersBaseWeight,
    'FilesPerJob': 50,
}

addSampleWeight(samples, 'Others', "WZTo3LNu", "PromptGenLepMatch2l * (Gen_ZGstar_mass >= 4)")
addSampleWeight(samples, 'Others', "ZZ", "PromptGenLepMatch2l")

vg_vgs_weight = "(Gen_ZGstar_mass <= 0) * PromptGenLepMatch1l + (Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4) * PromptGenLepMatch2l"
# WgS normalisation scale factor 1.52 on the W gamma* component (0 < m(gamma*) <= 4 GeV) of the WGtoLNuG sample
wg_wgs_weight = "(Gen_ZGstar_mass <= 0) * PromptGenLepMatch1l + (Gen_ZGstar_mass > 0 && Gen_ZGstar_mass <= 4) * PromptGenLepMatch2l * 1.52"

for dyg_wg_samp in [
    "DYGto2LG-1Jets_MLL-4to50_PTG-10to100",
    "DYGto2LG-1Jets_MLL-4to50_PTG-100to200",
    "DYGto2LG-1Jets_MLL-4to50_PTG-200",
    "DYGto2LG-1Jets_MLL-50_PTG-10to100",
    "DYGto2LG-1Jets_MLL-50_PTG-100to200",
    "DYGto2LG-1Jets_MLL-50_PTG-200to400",
    "DYGto2LG-1Jets_MLL-50_PTG-400to600",
    "DYGto2LG-1Jets_MLL-50_PTG-600"
]:
    addSampleWeight(samples, 'Others', dyg_wg_samp, vg_vgs_weight)

addSampleWeight(samples, 'Others', "WGtoLNuG-1J", wg_wgs_weight)

# Multiboson
files = nanoGetSampleFiles(mcDirectory, 'WWW') + \
        nanoGetSampleFiles(mcDirectory, 'WWZ') + \
        nanoGetSampleFiles(mcDirectory, 'WZZ') + \
        nanoGetSampleFiles(mcDirectory, 'ZZZ')  

samples['VVV'] = {
    'name': files,
    'weight': mcCommonWeight,
    'FilesPerJob': 5,
}

### ggH -> WW
files = nanoGetSampleFiles(mcDirectory, 'GluGluHToWWTo2L2Nu_M125')

samples['ggH_hww'] = {
    'name': files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('ggH', '125.38')} / 51.960",
    'FilesPerJob': 10,
}

### VBF H->WW
files = nanoGetSampleFiles(mcDirectory, 'VBFHToWWTo2L2Nu_M125')

samples['qqH_hww'] = {
    'name': files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('vbfH', '125.38')} / 4.067",
    'FilesPerJob': 10,
}

### ZH H->WW
files = nanoGetSampleFiles(mcDirectory, 'ZH_Hto2Wto2L2Nu_M125') 

samples['ZH_hww'] = {
    'name':   files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('ZH', '125.38')} / 0.8014",
    'FilesPerJob': 10,
}

files = nanoGetSampleFiles(mcDirectory, 'GluGluZH_Hto2Wto2L2Nu_M125')

samples['ggZH_hww'] = {
    'name':   files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('ggZH', '125.38')} / 0.1347",
    'FilesPerJob': 10,
}

### WH H->WW
files = nanoGetSampleFiles(mcDirectory, 'HWplusJ_HToWWTo2L2Nu_WToLNu_M125') + \
        nanoGetSampleFiles(mcDirectory, 'HWplusJ_HToWWTo2L2Nu_WTo2Q_M125')  + \
        nanoGetSampleFiles(mcDirectory, 'HWminusJ_HToWWTo2L2Nu_WToLNu_M125') + \
        nanoGetSampleFiles(mcDirectory, 'HWminusJ_HToWWTo2L2Nu_WTo2Q_M125')       

samples['WH_hww'] = {
    'name':   files,
    'weight': mcCommonWeight,
    'FilesPerJob': 10,
}

addSampleWeight(samples, 'WH_hww', "HWplusJ_HToWWTo2L2Nu_WToLNu_M125", f"{HiggsXS.GetHiggsProdXS('HWplus', '125.38')} / 0.8801")
addSampleWeight(samples, 'WH_hww', "HWplusJ_HToWWTo2L2Nu_WTo2Q_M125", f"{HiggsXS.GetHiggsProdXS('HWplus', '125.38')} / 0.8801")
addSampleWeight(samples, 'WH_hww', "HWminusJ_HToWWTo2L2Nu_WToLNu_M125", f"{HiggsXS.GetHiggsProdXS('HWminus', '125.38')} / 0.5620")
addSampleWeight(samples, 'WH_hww', "HWminusJ_HToWWTo2L2Nu_WTo2Q_M125", f"{HiggsXS.GetHiggsProdXS('HWminus', '125.38')} / 0.5620")

### ttH -> WW
files = nanoGetSampleFiles(mcDirectory, 'ttHToNonbb_M125')

samples['ttH_hww'] = {
    'name':   files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('ttH', '125.38')} / 0.564",
    'FilesPerJob': 10,
}

### H->TauTau
files = nanoGetSampleFiles(mcDirectory, 'GluGluHToTauTau_M125_Powheg')

samples['ggH_htt'] = {
    'name':   files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('ggH', '125.38')} / 51.960",
    'FilesPerJob': 10,
}

files = nanoGetSampleFiles(mcDirectory, 'VBFHToTauTau_M125')

samples['qqH_htt'] = {
    'name':   files,
    'weight': f"{mcCommonWeight} * {HiggsXS.GetHiggsProdXS('vbfH', '125.38')} / 4.067",
    'FilesPerJob': 10,
}

###########################################
################## DATA ###################
###########################################

samples['DATA'] = { 
    'name': [],  
    'weight': 'LepWPCut*METFilter_DATA',     
    'weights': [], 
    'isData': ['all'], 
    'FilesPerJob': 15 
} 

for _, sd in DataRun:
  for pd in DataSets:
    datatag = pd + '_' + sd

    files = nanoGetSampleFiles(dataDirectory, datatag)
    
    print(datatag)

    samples['DATA']['name'].extend(files)
    addSampleWeight(samples, 'DATA', datatag, DataTrig[pd])

###########################################
################## FAKE ###################
###########################################

samples['Fake'] = {
    'name': [],
    'weight': 'METFilter_DATA*fakeW',
    'weights': [],
    'isData': ['all'],
    'FilesPerJob': 15
}


for _, sd in DataRun:
  for pd in DataSets:
    datatag = pd + '_' + sd

    files = nanoGetSampleFiles(fakeDirectory, datatag)
    samples['Fake']['name'].extend(files)
    addSampleWeight(samples, 'Fake', datatag, DataTrig[pd])

#samples['Fake']['subsamples'] = {
#  'e': 'abs(Lepton_pdgId[1]) == 11',
#  'm': 'abs(Lepton_pdgId[1]) == 13'
#}


# ----------------------------------------------------------------------------------------------------
# Corrupted (truncated) files in the central production: every job reading one of them fails.
# The affected parts are dropped from all samples (nominal and all variations, which are read together),
# and the remaining files of the same dataset are rescaled by
#     sum(genEventSumw, all parts) / sum(genEventSumw, remaining parts)
# so that the normalization is unchanged (baseW in the trees is computed on the full dataset; cross
# sections are untouched). Remove this block once the files are reprocessed.
_brokenParts = {
    # part14: electronScaledo, jesRegrouped_Absolutedo, jesRegrouped_Absolute_2022EEdo, jesRegrouped_EC2up truncated; part110: jesRegrouped_BBEC1_2022EEup truncated; removed fraction of sum(genEventSumw) 1.45%
    'TTTo2L2Nu': ([14, 110], 1.0147113364838878),
    # part320: muonScaledo truncated; part608, part712, part781, part793: nominal truncated (their sumw estimated from the number of events); removed fraction 0.62%
    'DYGto2LG-1Jets_MLL-50_PTG-10to100': ([320, 608, 712, 781, 793], 1.006271130873237),
}
for _s in samples.values():
    _names = []
    for _x in _s['name']:
        if _x[0] in _brokenParts:
            _parts, _factor = _brokenParts[_x[0]]
            _bad = tuple('/nanoLatino_' + _x[0] + '__part' + str(_p) + '.root' for _p in _parts)
            _x = (_x[0], [_f for _f in _x[1] if not _f.endswith(_bad)],
                  (_x[2] + '*' if len(_x) > 2 else '') + '(' + repr(_factor) + ')')
        _names.append(_x)
    _s['name'] = _names
