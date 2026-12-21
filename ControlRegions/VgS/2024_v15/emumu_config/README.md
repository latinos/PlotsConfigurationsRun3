# eμμ control region · 2024 v15

The [event selection](cuts.py) uses the second and third leptons to define the charge regions. The leading e can have either charge.

## Lepton selection

| Position | Flavour | pT (GeV) | Working point |
| --- | --- | --- | --- |
| Leading | e | > 32 | `cutBased_MediumID_tthMVA_Run3` |
| Second and third | μ | > 8 each | `cut_Tight_HWW` |

The single-lepton trigger is `HLT_Ele30_WPTight_Gsf`. The corresponding simulation scale factor is `TriggerSFWeight_sngEl` (see [aliases.py](aliases.py)).

## Preselection

- Require at least three leptons. If a fourth lepton is present, its pT must be below 10 GeV.
- Require `PuppiMET_pt > 20` GeV.
- Apply the J/ψ veto (`abs(reco_ZGstar_mass - 3.1) > 0.1`), `bVeto` and `noJetInHorn`.

## Charge regions

| Region | Charge of leptons 2 and 3 |
| --- | --- |
| `WgS_WtoE_gStoMuMu` | Opposite |
| `WgS_WtoE_gStoMuMuSS` | Same |

Both regions have two overlapping categories. `inc` includes every event in the region. `mth_high` selects the subset with `mth >= 60` GeV.
