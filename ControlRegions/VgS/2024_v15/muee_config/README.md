# μee control region · 2024 v15

The [event selection](cuts.py) uses the second and third leptons to define the charge regions. The leading μ can have either charge.

## Lepton selection

| Position | Flavour | pT (GeV) | Working point |
| --- | --- | --- | --- |
| Leading | μ | > 25 | `cut_TightID_pfIsoTight_HWW_tthmva_67` |
| Second and third | e | > 10 each | `cutBased_TightID_Run3` |

The single-lepton trigger is `HLT_IsoMu24`. The corresponding simulation scale factor is `TriggerSFWeight_sngMu` (see [aliases.py](aliases.py)).

The electron ID uses a custom alias. Only the leading muon contributes an ID and isolation scale factor in simulation.

## Preselection

- Require at least three leptons. If a fourth lepton is present, its pT must be below 10 GeV.
- Require `PuppiMET_pt > 20` GeV.
- Apply the J/ψ veto (`abs(reco_ZGstar_mass - 3.1) > 0.1`), `bVeto` and `noJetInHorn`.

## Charge regions

| Region | Charge of leptons 2 and 3 |
| --- | --- |
| `WgS_WtoMu_gStoEE` | Opposite |
| `WgS_WtoMu_gStoEESS` | Same |

Both regions have two overlapping categories. `inc` includes every event in the region. `mth_high` selects the subset with `mth >= 60` GeV.
