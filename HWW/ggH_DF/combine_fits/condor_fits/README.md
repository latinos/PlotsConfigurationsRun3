Expected (Asimov, r = 1) fits of the ggH Run 3 combined cards on condor. Paths in `conf.sh`.

- `python3 make_dag.py`, then `condor_submit_dag fits.dag`: scan of the binnings in `cards/`, best binnings, impacts split in many jobs. **The results are overwritten**: change `FITNEW` in `conf.sh` to keep them (the new folder needs `cards/`).
- `cards/` comes from `Combination/optimize_binning/Rebin_sensitivity.py <cards> <output>`; control regions, `uniform10` and mllVSmth are read from `COMB`.
- rateParams get a finite range for the impacts, otherwise their impact is 0. If r up = 9.0 the fit missed the crossing: repeat it with `--setParameterRanges r=0,3` or use a likelihood scan.
- `incomplete.txt` in the fit folder lists the impacts without all the points.
