#!/usr/bin/env python3
"""
Build the NN-training dataframes of the ggH DF analysis: all Run 3 eras combined, one dataframe
per signal-region category, nominal and varied input variables in the same dataframe.

Input : trees produced by mkShapesRDF in HWW/ggH_DF/ggH_DF_Training/<era>_<jet bin>
        (merged files rootFiles/HWW/ggF/Dec26/RootFiles_for_NN_training/<era>_<jet bin>/mkShapes__*.root)
Output: one pickle (pandas, gzip) per category, e.g. NNinput_ggH_DF_0j_pt2ge20_Run3_Dec26.pkl.gz

Layout of each dataframe (as in VBF_DF/2024/createdf.py):
  - input variables: for the rows of a variation they hold the varied values (e.g. mll <- mll_absolute_up);
    variables without that variation keep the nominal value
  - variation flags: is_nom, is_<variation>_up, is_<variation>_down (exactly one is 1 in each row)
  - per-event weights/uncertainties stored in the tree (weight, QCD_scale_up, PS_FSR_u, ...): same in every block
  - process flags: is_ggH, is_qqH, is_top, is_WW (includes ggWW, as in the reference), is_ggWW, is_Fake
  - era: the Run 3 era of the event
A varied branch is recognised as <base>_<variation>_<up|down> where <base> is itself a branch of the tree.

usage: python3 make_nn_dataframes.py [--outdir DIR] [--categories 0j_pt2ge20 2j ...] [--eras 2022 2024 ...]
"""
import argparse
import os
import re

import numpy as np
import pandas as pd
import uproot

ROOTDIR = '/eos/home-s/squinto/rootFiles/HWW/ggF/Dec26/RootFiles_for_NN_training'
TAG = 'ggF_DF_{era}_{jb}_Dec26_NNtraining'
ERAS = ['2022', '2022EE', '2023', '2023BPix', '2024']
# category -> jet bin of the training dataset holding it
CATEGORIES = {
    '0j_pt2ge20': '0j',
    '0j_pt2lt20': '0j',
    '1j_pt2ge20': '1j',
    '1j_pt2lt20': '1j',
    '2j': '2j',
}
CUT = 'hww_sr'
# sample name in the tree -> process flag
PROCESSES = {
    'ggH_hww': 'is_ggH',
    'qqH_hww': 'is_qqH',
    'top': 'is_top',
    'WW': 'is_WW',
    'ggWW': 'is_ggWW',
    'Fake': 'is_Fake',
}
OUTDIR = '/eos/user/s/squinto/SWAN_projects/ML/Dec26_NN_training_dataframes/ggH_DF'
OUTNAME = 'NNinput_ggH_DF_{cat}_Run3_Dec26.pkl.gz'

VARRE = re.compile(r'^(?P<var>[A-Za-z0-9]+)_(?P<dir>up|down)$')


def split_branches(branches):
    """-> (base branches, {variation label: {base: varied branch}})"""
    bset = set(branches)
    variations, varied = {}, set()
    for b in branches:
        # longest base first, so that e.g. jetpt1_absolute_up -> base jetpt1
        for i in range(len(b) - 1, 0, -1):
            if b[i] != '_' or b[:i] not in bset:
                continue
            m = VARRE.match(b[i + 1:])
            if m:
                variations.setdefault(b[i + 1:], {})[b[:i]] = b
                varied.add(b)
            break
    base = [b for b in branches if b not in varied]
    return base, variations


def tree_to_blocks(tree, proc, era):
    branches = list(tree.keys())
    base, variations = split_branches(branches)
    data = tree.arrays(branches, library='np')
    n = tree.num_entries
    versions = ['nom'] + sorted(variations)
    blocks = []
    for version in versions:
        cols = {}
        for b in base:
            src = b if version == 'nom' else variations[version].get(b, b)
            a = data[src]
            cols[b] = a.astype(np.float32) if a.dtype.kind == 'f' else a
        df = pd.DataFrame(cols)
        df['variation'] = version
        df['process'] = proc
        df['era'] = era
        blocks.append(df)
    return blocks, versions, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', default=OUTDIR)
    ap.add_argument('--categories', nargs='*', default=list(CATEGORIES))
    ap.add_argument('--eras', nargs='*', default=ERAS)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    for cat in args.categories:
        jb = CATEGORIES[cat]
        dfs, all_versions = [], set()
        print(f'\n===== {cat}')
        for era in args.eras:
            tag = TAG.format(era=era, jb=jb)
            path = f'{ROOTDIR}/{era}_{jb}/mkShapes__{tag}.root'
            f = uproot.open(path)
            for proc in PROCESSES:
                key = f'trees/{CUT}_{cat}/{proc}/Events'
                if key not in f:
                    continue
                blocks, versions, n = tree_to_blocks(f[key], proc, era)
                all_versions.update(versions)
                dfs += blocks
                print(f'  {era:<9} {proc:<8} {n:>9} events x {len(versions)} versions')
        df = pd.concat(dfs, ignore_index=True)
        del dfs
        for c in ('variation', 'process', 'era'):
            df[c] = df[c].astype('category')

        # variation flags (exactly one is 1 per row), as in the reference script
        versions = ['nom'] + sorted(v for v in all_versions if v != 'nom')
        for v in versions:
            df[f'is_{v}'] = (df['variation'] == v).astype(np.int8)
        # process flags
        for proc, flag in PROCESSES.items():
            df[flag] = (df['process'] == proc).astype(np.int8)
        df['is_WW'] = (df['is_WW'] + df['is_ggWW']).astype(np.int8)  # as in the reference: WW includes ggWW
        if not (df['process'] == 'Fake').any():
            df = df.drop(columns=['is_Fake'])

        num = df.select_dtypes(include=[np.number]).columns
        bad = ~np.isfinite(df[num].to_numpy(dtype=np.float64)).all(axis=1)
        if bad.any():
            print(f'  dropping {bad.sum()} rows with NaN/inf')
            df = df[~bad].reset_index(drop=True)

        out = f'{args.outdir}/{OUTNAME.format(cat=cat)}'
        df.to_pickle(out)
        print(f'  shape {df.shape}; variations {versions}')
        print('  rows per process (nominal):', {p: int(((df["process"] == p) & (df["is_nom"] == 1)).sum()) for p in PROCESSES})
        print('  rows per era (nominal):', {e: int(((df["era"] == e) & (df["is_nom"] == 1)).sum()) for e in args.eras})
        print(f'  saved {out}')


if __name__ == '__main__':
    main()
