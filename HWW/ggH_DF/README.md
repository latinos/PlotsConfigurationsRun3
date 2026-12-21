# HWW ggH, different-flavour (eμ) — Run 3

Configurations for the H→WW→eνμν analysis in the ggH-enriched different-flavour phase space (0, 1 and ≥2 jet categories), one folder per data-taking era:

| Folder     | Era                   |
|------------|-----------------------|
| `2022`     | 2022 CD               |
| `2022EE`   | 2022 EFG              |
| `2023`     | 2023 C                |
| `2023BPix` | 2023 D                |
| `2024`     | 2024 (NanoAOD v15)    |
| `MergeRun3`| merging of the eras   |

`samples.py` and `nuisances.py` are the reference for `../VBF_DF`, which uses the same files: if you change them here, copy the change to `VBF_DF` too.

## Content of an era folder

| File               | Content |
|--------------------|---------|
| `configuration.py` | tag, output folders, luminosity, list of files to compile |
| `samples.py`       | MC, data and fake samples with their weights |
| `aliases.py`       | lepton WP, fake weights, b-tagging, control/signal region definitions, scale factors, THU normalisations, inference-aware discriminants |
| `cuts.py`          | preselection, signal and control regions with their jet categories |
| `variables.py`     | histograms, including the inference-aware discriminants used for the fit |
| `nuisances.py`     | systematic uncertainties |
| `structure.py`     | which samples are signal/background/data in the datacards |
| `plot.py`          | colours, grouping and legend for `mkPlot` |
| `THU/`             | `NormTHU.json` with the theory-uncertainty normalisations (also read by `VBF_DF`) |
| `macros/`          | C++ code used by the aliases (see below) |

### Macros needed

| Macro | Used for |
|-------|----------|
| `fake_rate_reader_class.cc` | nonprompt-lepton weights (fake rates from `utils/data/FakeRate`) |
| `evaluate_btagSFbc.cc`, `evaluate_btagSFlight.cc` | b-tagging scale factors (efficiency maps from `utils/data/btag`) |
| `gghuncertainty.cc`, `qqhuncertainty.cc` | ggH and qqH theory uncertainties |
| `LeptonConePt_class.cc` | lepton cone pT |
| `inferno_{0j,1j}_{lt20,ge20}_3feat_fakes.cc` + `generated_code_inferno_{0j,1j}_pt2{lt20,ge20}_3feat_fakes.h` | inference-aware discriminants for 0 and 1 jet, split by trailing-lepton pT (< or ≥ 20 GeV), inputs `drll`, `mll`, `mth` |
| `inferno_2j_binned.cc` + `generated_code_inferno_2j_binned.h` | inference-aware discriminant for ≥2 jets |

Other files in `macros/` (`bce_*`, older `inferno_*` variants) are not used by the current configuration.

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
