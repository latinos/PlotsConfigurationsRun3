# HWW VBF, different-flavour (eμ) — Run 3

Configurations for the H→WW→eνμν analysis in the VBF-enriched (≥2 jets) different-flavour phase space, one folder per data-taking era:

| Folder     | Era                   |
|------------|-----------------------|
| `2022`     | 2022 CD               |
| `2022EE`   | 2022 EFG              |
| `2023`     | 2023 C                |
| `2023BPix` | 2023 D                |
| `2024`     | 2024 (NanoAOD v15)    |
| `MergeRun3`| merging of the eras   |

Samples and nuisances are kept identical to the ones in `../ggH_DF`, and all eras use the same `variables.py`.
If you change `samples.py` or `nuisances.py` in `ggH_DF`, copy the change here too.

## Content of an era folder

| File               | Content |
|--------------------|---------|
| `configuration.py` | tag, output folders, luminosity, list of files to compile |
| `samples.py`       | MC, data and fake samples with their weights |
| `aliases.py`       | lepton WP, fake weights, b-tagging, control/signal region definitions, scale factors, THU normalisations, inference-aware discriminant |
| `cuts.py`          | preselection and regions: `hww_sr`, `dycr`, `topcr` (`2j` category); `hww_sr` is also split in `2j_{vbf,ggh,top,ww}like` by the SNN |
| `variables.py`     | histograms, including the inference-aware discriminant (`inference_aware`) and the SNN outputs, used for the fits (signal region is blinded) |
| `nuisances.py`     | systematic uncertainties |
| `structure.py`     | which samples are signal/background/data in the datacards |
| `plot.py`          | colours, grouping and legend for `mkPlot` |
| `macros/`          | C++ code used by the aliases (see below) |

### Preselection

eμ pair with opposite charge, `mll > 12`, leading/trailing lepton pT > 25/13 GeV, no third lepton above 10 GeV, `ptll > 30`, PuppiMET > 20 GeV,
at least two jets with pT > 30 GeV, `mjj > 120`, and no 30–50 GeV jet in the 2.5 < |η| < 3.0 "horn" region.

### Macros needed

| Macro | Used for |
|-------|----------|
| `fake_rate_reader_class.cc` | nonprompt-lepton weights (fake rates from `utils/data/FakeRate`) |
| `evaluate_btagSFbc.cc`, `evaluate_btagSFlight.cc` | b-tagging scale factors (efficiency maps from `utils/data/btag`) |
| `gghuncertainty.cc`, `qqhuncertainty.cc` | ggH and qqH theory uncertainties |
| `m_lj.cc` | lepton–jet invariant masses (inputs to the inference-aware discriminant) |
| `../inference_aware_Dec26/inference_aware.cc` + generated header | inference-aware discriminant (Dec26 training, 23 inputs), shared by all eras |
| `vbf_clf.cc` + `generated_code_snn_vbf_test.h` | SNN multiclassifier (VBF, ggH, top, WW): `class*_SNN` variables and `2j_*like` categories |

### External inputs

* THU normalisations are read from `../ggH_DF/<era>/THU/NormTHU.json`, so the `ggH_DF` folder must be present.
* Fake rates and b-tagging maps come from `PlotsConfigurationRun3/utils/data/`.

## Running

Load the mkShapesRDF environment (assuming `mkShapesRDF` and `PlotsConfigurationRun3` are installed next to each other):

    cd ../../../mkShapesRDF/ && source start.sh && cd -

Then, from inside an era folder (e.g. `cd 2024`):

    # compile the configuration (redo it after every change)
    mkShapesRDF -c 1

    # produce histograms on condor
    mkShapesRDF -c 1 -o 0 -f . -b 1

    # check jobs / resubmit failed ones
    mkShapesRDF -o 1 -f .
    mkShapesRDF -o 1 -f . -r 1

    # merge the output
    mkShapesRDF -o 2 -f .

    # plots
    mkPlot --onlyPlot cratio --showIntegralLegend 1 --fileFormats png

    # datacards
    mkDatacards

Before producing new histograms, update `tag` in `configuration.py`: it sets the names of the output folder, the ROOT file and the plots folder.
