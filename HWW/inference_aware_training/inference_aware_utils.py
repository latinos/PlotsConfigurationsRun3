"""Shared code for the inference-aware discriminant notebooks (ggH and VBF).

The notebooks only hold the configuration of each category and the explanation of
the method; everything that is identical between categories lives here:

    data        build_datasets (selection, train/validation/test split, tensors)
    model       Classifier
    statistics  compute_templates, inference_aware_loss, stat_only_sigma, evaluate
    training    train_inference_aware, train_bce
    tuning      optimize_hyperparameters, best_settings, optimization_figures
    plots       plot_loss, plot_discriminant, plot_features, plot_comparison
    output      create_run_dir, save_run, load_model, export_cpp_header, export_scores
"""

import json
import math
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import auc, roc_curve
from torch.utils.checkpoint import checkpoint

SIG_COLOR = "#bd1f01"
BKG_COLOR = "#3f90da"
PALETTE = ["#3f90da", "#ffa90e", "#bd1f01", "#94a4a2", "#832db6", "#a96b59",
           "#e76300", "#b9ac70", "#717581", "#92dadd", "#000000",
           "#1b9e77", "#e377c2", "#7f3c8d", "#7a5230"]


# =============================================================================
# Data
# =============================================================================
def set_seed(seed):
    torch.manual_seed(seed)
    np.random.seed(seed)


def build_datasets(df, features, signal, backgrounds, weight_systematics, shape_systematics,
                   fractions, seed, device):
    """Select the events, split them and convert them into tensors.

    df                  one row per event and per variation, with the columns `weight`,
                        `process`, `is_nom` and one `is_<process>` flag per process
    signal              flag of the signal, e.g. "ggH" for `is_ggH`
    backgrounds         flags of the backgrounds, e.g. ["qqH", "top", "WW"]
    weight_systematics  {name: (up_column, down_column)} or
                        {name: (up_column, down_column, process)} or
                        {name: (up_column, down_column, process, (k_up, k_down))}; the columns
                        hold factors relative to the nominal weight. With the third element only
                        the events with that value of `process` are varied; with the fourth their
                        up and down factors are also multiplied by k_up and k_down
    shape_systematics   {name: flag}; the varied events are the rows with
                        `<flag>_up == 1` and `<flag>_down == 1`
    fractions           {"train": 0.6, "validation": 0.2, "test": 0.2}

    The split is random, done separately for each process. An event and all its variations
    are always in the same part. In each part the weights are scaled up so that the yield of
    every process, nominal and for each variation, is the one before the split.

    Returns {part: dataset}. `df` is not modified.
    """
    flags = ["is_nom", f"is_{signal}"] + [f"is_{p}" for p in backgrounds]
    flags += [f"{flag}_{d}" for flag in shape_systematics.values() for d in ("up", "down")]
    needed = list(features) + ["weight", "process"] + flags
    needed += [c for spec in weight_systematics.values() for c in spec[:2]]
    missing = sorted(set(needed) - set(df.columns))
    if missing:
        raise KeyError(f"Columns missing from the input dataframe: {missing}")
    unused = [c for c in df.columns if c not in needed and c not in ("variation", "era")
              and not (c.startswith("is_") and not c.endswith(("_up", "_down")))]
    print(f"Columns of the input dataframe that are not used: {', '.join(unused) or 'none'}\n")
    if abs(sum(fractions.values()) - 1) > 1e-6:
        raise ValueError(f"The fractions must add up to 1: {fractions}")

    is_nominal = (df["is_nom"] == 1).to_numpy()
    is_type = {
        "sig": (df[f"is_{signal}"] == 1).to_numpy(),
        "bkg": (df[[f"is_{p}" for p in backgrounds]] == 1).any(axis=1).to_numpy(),
    }
    unused = is_nominal & ~is_type["sig"] & ~is_type["bkg"]
    if unused.any():
        yields = df.loc[unused].groupby("process", observed=True)["weight"].sum()
        print(f"WARNING: nominal events that are neither signal nor background are not used: {dict(yields.round(1))}\n")

    process_names = [str(name) for name in df["process"].astype("category").cat.categories]
    process = df["process"].astype("category").cat.codes.to_numpy()
    weight = df["weight"].to_numpy(dtype=np.float64)
    X = df[features].to_numpy(dtype=np.float32)
    rng = np.random.default_rng(seed)
    datasets = {part: {"features": list(features), "signal": signal, "backgrounds": list(backgrounds),
                       "yields": {}, "systematics": []} for part in fractions}
    varied_X = {part: {} for part in fractions}
    weight_rows = {part: {} for part in fractions}

    for t in ("sig", "bkg"):
        rows = np.flatnonzero(is_nominal & is_type[t])
        codes = process[rows]

        # Weights of all the variations: nominal, then up and down of each systematic
        weights = {"nominal": weight[rows]}
        for name, (up, down, *only) in weight_systematics.items():
            if only and only[0] not in process_names:
                raise ValueError(f"{name}: there is no process called {only[0]}, only {process_names}")
            affected = codes == process_names.index(only[0]) if only else True
            k_up, k_down = only[1] if len(only) > 1 else (1.0, 1.0)
            for d, column, k in (("up", up, k_up), ("dn", down, k_down)):
                factor = np.where(affected, df[column].to_numpy()[rows] * k, 1.0)
                weights[name, d] = weight[rows] * factor
        varied_rows = {}
        for name, flag in shape_systematics.items():
            for d, suffix in (("up", "up"), ("dn", "down")):
                r = np.flatnonzero((df[f"{flag}_{suffix}"] == 1).to_numpy() & is_type[t])
                if len(r) != len(rows) or (process[r] != codes).any():
                    raise ValueError(f"The events of {flag}_{suffix} are not in the same order as the nominal ones")
                varied_rows[name, d] = r
                weights[name, d] = weight[r]

        # Random split, process by process
        parts = {part: [] for part in fractions}
        edges = np.cumsum(list(fractions.values()))[:-1]
        for code in np.unique(codes):
            events = rng.permutation(np.flatnonzero(codes == code))
            for part, chosen in zip(fractions, np.split(events, np.round(edges * len(events)).astype(int))):
                parts[part].append(chosen)

        for part, chosen in parts.items():
            index = np.sort(np.concatenate(chosen))
            part_codes = codes[index]
            scaled = {}
            for key, w in weights.items():
                # One scale factor per process: yield before the split / yield in this part
                total = np.bincount(codes, weights=w, minlength=len(process_names))
                selected = np.bincount(part_codes, weights=w[index], minlength=len(process_names))
                for code in np.unique(codes):
                    if not total[code] * selected[code] > 0:
                        raise ValueError(f"{part}: cannot scale {process_names[code]} ({key}) "
                                         f"from yield {selected[code]:.3g} to {total[code]:.3g}")
                scale = np.divide(total, selected, out=np.zeros_like(total), where=selected != 0)
                scaled[key] = w[index] * scale[part_codes]
                if key == "nominal":
                    after = np.bincount(part_codes, weights=scaled[key], minlength=len(process_names))
                    events = np.bincount(part_codes, minlength=len(process_names))
                    for code in np.unique(codes):
                        datasets[part]["yields"][process_names[code]] = (int(events[code]), after[code], total[code])
            data = datasets[part]
            data[f"X_{t}"] = torch.tensor(X[rows[index]], device=device)
            order = ["nominal"] + [(name, d) for name in weight_systematics for d in ("up", "dn")]
            # One row per variation, so that all of them are histogrammed in a single product
            data[f"W_{t}"] = torch.tensor(np.stack([scaled[k] for k in order]), dtype=torch.float32, device=device)
            data[f"w_{t}"] = data[f"W_{t}"][0]
            weight_rows[part][t] = {k: data[f"W_{t}"][i] for i, k in enumerate(order)}
            for key, r in varied_rows.items():
                varied_X[part][t, key] = (torch.tensor(X[r[index]], device=device),
                                          torch.tensor(scaled[key], dtype=torch.float32, device=device))

    for part, data in datasets.items():
        for name in weight_systematics:
            data["systematics"].append({"name": name, "type": "weight", **{
                f"w_{t}_{d}": weight_rows[part][t][name, d] for t in ("sig", "bkg") for d in ("up", "dn")}})
        for name in shape_systematics:
            syst = {"name": name, "type": "shape"}
            for t in ("sig", "bkg"):
                for d in ("up", "dn"):
                    syst[f"X_{t}_{d}"], syst[f"w_{t}_{d}"] = varied_X[part][t, (name, d)]
            data["systematics"].append(syst)
    return datasets


def summarize_datasets(datasets):
    """Events and yields of each part, then the size of the systematics on the full yields."""
    print("Events in each part, and yield after scaling the weights")
    print(f"{'Process':<12}{'full yield':>12}" + "".join(f"{part + ' events':>20}{'yield':>11}" for part in datasets))
    first = next(iter(datasets.values()))
    for name, (_, _, total) in first["yields"].items():
        print(f"{name:<12}{total:>12.2f}" + "".join(
            f"{d['yields'][name][0]:>20}{d['yields'][name][1]:>11.2f}" for d in datasets.values()))

    print(f"\nSignal: {first['signal']}   Background: {' + '.join(first['backgrounds'])}")
    print(f"Features ({len(first['features'])}): {', '.join(first['features'])}")
    print(f"\n{'Systematic':<18}{'type':<8}{'S up':>9}{'S down':>9}{'B up':>9}{'B down':>9}   (yield / nominal)")
    for s in first["systematics"]:
        ratios = [(s[f"w_{t}_{d}"].double().sum() / first[f"w_{t}"].double().sum()).item()
                  for t in ("sig", "bkg") for d in ("up", "dn")]
        print(f"{s['name']:<18}{s['type']:<8}" + "".join(f"{r:>9.3f}" for r in ratios))


# =============================================================================
# Model
# =============================================================================
class Classifier(nn.Module):
    """Fully connected network with input standardization built in.

    Mean and standard deviation are buffers: they are saved with the weights, so the
    model always takes the raw features as input.
    """

    def __init__(self, input_dim, mean, std, hidden=(64, 64)):
        super().__init__()
        self.register_buffer("mean", torch.as_tensor(mean, dtype=torch.float32))
        self.register_buffer("std", torch.as_tensor(std, dtype=torch.float32))
        self.hidden = tuple(hidden)

        layers, width = [], input_dim
        for n in self.hidden:
            layers += [nn.Linear(width, n), nn.ReLU()]
            width = n
        layers += [nn.Linear(width, 1), nn.Sigmoid()]
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net((x - self.mean) / (self.std + 1e-8))


def build_model(data, hidden, device):
    """Classifier standardized with the (unweighted) nominal signal + background events of `data`.

    Each feature is limited to its central 99.8% before computing mean and standard deviation: a
    few simulated events have unphysical values (mth up to 1e26), and a single one of them would
    make the standard deviation so large that the network does not see that feature any more.
    """
    X = torch.cat([data["X_sig"], data["X_bkg"]]).cpu().numpy().astype(np.float64)
    X = np.clip(X, *np.quantile(X, [0.001, 0.999], axis=0))
    return Classifier(X.shape[1], X.mean(axis=0), X.std(axis=0), hidden).to(device)


# =============================================================================
# Statistics
# =============================================================================
def soft_assignment(values, centers, width=0.05):
    """Differentiable binning: fraction of each event in each bin, from a Gaussian kernel."""
    kernel = torch.exp(-0.5 * ((values.view(-1, 1) - centers.view(1, -1)) / width) ** 2)
    return kernel / (kernel.sum(dim=1, keepdim=True) + 1e-8)


def score_bins(n_bins, device):
    """Centers of `n_bins` equal bins between 0 and 1."""
    return torch.linspace(0.5 / n_bins, 1 - 0.5 / n_bins, n_bins, device=device)


CHUNK_SIZE = 500_000  # events processed at once: lower it if the GPU runs out of memory


def binned_yields(score, X, W, centers, width):
    """Yields per bin of the events X, for every row of weights in W. Shape (rows, bins).

    Large samples are processed in chunks, whose intermediate results are recomputed in the
    backward pass instead of being stored: same gradients, much less memory.
    """
    def chunk(x, w):
        return w @ soft_assignment(score(x), centers, width)

    pieces = list(zip(X.split(CHUNK_SIZE), W.split(CHUNK_SIZE, dim=1)))
    if len(pieces) > 1 and torch.is_grad_enabled():
        return sum(checkpoint(chunk, x, w, use_reentrant=False) for x, w in pieces)
    return sum(chunk(x, w) for x, w in pieces)


def compute_templates(score, data, centers, width=0.05):
    """Binned signal and background yields, nominal and for each +-1 sigma variation.

    `score` is any function mapping a feature tensor to one value per event.
    """
    templates = {}
    for t in ("sig", "bkg"):
        # Nominal and weight systematics share the same scores: one row of W for each of them
        yields = binned_yields(score, data[f"X_{t}"], data[f"W_{t}"], centers, width)
        templates[t] = yields[0]
        for offset, d in ((1, "up"), (2, "dn")):
            varied = list(yields[offset::2])
            for s in data["systematics"]:
                if s["type"] == "shape":  # different features: the scores must be recomputed
                    varied.append(binned_yields(score, s[f"X_{t}_{d}"], s[f"w_{t}_{d}"].view(1, -1), centers, width)[0])
            templates[f"{t}_{d}"] = varied
    return templates


def total_yield(templates):
    """Expected events per bin. Negative yields, possible in almost empty bins because of the
    negative weights, are set to 0: they would make the variance of mu meaningless."""
    return templates["sig"].clamp(min=0) + templates["bkg"].clamp(min=0) + 1e-6


def inference_aware_loss(templates):
    """Expected variance of the signal strength, Var(mu) = (F^-1)_00.

    F is the Fisher information of a binned Poisson likelihood in (mu, theta_1..theta_K)
    with a unit Gaussian constraint on each nuisance parameter theta_k.
    """
    eps = 1e-6
    s = templates["sig"]
    inv_lambda = 1.0 / total_yield(templates)

    F_mumu = (inv_lambda * s ** 2).sum()
    K = len(templates["sig_up"])
    if K == 0:
        return 1.0 / (F_mumu + eps)

    # d(lambda)/d(theta_k), symmetrized: (up - down) / 2. Shape (K, n_bins)
    d_theta = torch.stack([
        ((s_up + b_up) - (s_dn + b_dn)) / 2.0
        for s_up, b_up, s_dn, b_dn in zip(templates["sig_up"], templates["bkg_up"],
                                          templates["sig_dn"], templates["bkg_dn"])
    ])
    F_mutheta = (inv_lambda * s * d_theta).sum(dim=1, keepdim=True)
    F_thetatheta = (d_theta * inv_lambda) @ d_theta.T + torch.eye(K, device=s.device, dtype=s.dtype)

    # Schur complement: information on mu left after profiling the nuisances
    profiled = F_mumu - (F_mutheta * torch.linalg.solve(F_thetatheta, F_mutheta)).sum()
    return 1.0 / (profiled + eps)


def stat_only_sigma(templates):
    """Expected sigma_mu without systematic uncertainties."""
    return 1.0 / math.sqrt((templates["sig"] ** 2 / total_yield(templates)).sum().item())


def signal_like_roc(sig_scores, bkg_scores, w_sig, w_bkg):
    """Weighted ROC curve, computed in the direction in which the score is signal-like.

    The inference-aware loss does not change if score -> 1 - score, so the training may
    place the signal near 0 just as well as near 1. When that happens the ROC curve is
    computed on 1 - score. Negative weights are set to 0 to keep the curve monotonic.

    Returns (fpr, tpr, auc, inverted).
    """
    y = np.concatenate([np.ones(len(sig_scores)), np.zeros(len(bkg_scores))])
    scores = np.concatenate([sig_scores, bkg_scores]).astype(np.float64)
    weights = np.clip(np.concatenate([w_sig, w_bkg]).astype(np.float64), 0, None)

    fpr, tpr, _ = roc_curve(y, scores, sample_weight=weights)
    area = auc(fpr, tpr)
    inverted = bool(area < 0.5)
    if inverted:
        fpr, tpr, _ = roc_curve(y, 1.0 - scores, sample_weight=weights)
        area = auc(fpr, tpr)
    return fpr, tpr, float(area), inverted


@torch.no_grad()
def evaluate(score, data, n_bins):
    """Scores, templates and figures of merit of a discriminant."""
    if isinstance(score, nn.Module):
        score.eval()
    templates = compute_templates(score, data, score_bins(n_bins, data["w_sig"].device))
    y_sig, y_bkg = (score(data[f"X_{p}"]).cpu().numpy().ravel() for p in ("sig", "bkg"))
    w_sig, w_bkg = (data[f"w_{p}"].cpu().numpy() for p in ("sig", "bkg"))
    fpr, tpr, area, inverted = signal_like_roc(y_sig, y_bkg, w_sig, w_bkg)

    sigma_full = math.sqrt(inference_aware_loss(templates).item())
    sigma_stat = stat_only_sigma(templates)
    return {
        "metrics": {
            "sigma_full": sigma_full,
            "sigma_stat": sigma_stat,
            "sigma_syst": math.sqrt(max(0.0, sigma_full ** 2 - sigma_stat ** 2)),
            "roc_auc": area,
            "signal_at_low_score": inverted,
        },
        "templates": {k: ([t.cpu().numpy() for t in v] if isinstance(v, list) else v.cpu().numpy())
                      for k, v in templates.items()},
        "y_sig": y_sig, "y_bkg": y_bkg, "w_sig": w_sig, "w_bkg": w_bkg,
        "roc": (fpr, tpr),
    }


@torch.no_grad()
def single_feature_sigmas(data, n_bins):
    """Expected sigma_mu obtained by fitting each input feature on its own."""
    sigmas = {}
    for i, name in enumerate(data["features"]):
        x_sig, x_bkg = data["X_sig"][:, i], data["X_bkg"][:, i]
        # Central range; the few events outside are counted in the first and last bin
        low, high = np.quantile(torch.cat([x_sig, x_bkg]).cpu().numpy(), [0.001, 0.999]).tolist()
        centers = torch.linspace(low, high, n_bins, device=x_sig.device)
        width = (high - low) / (n_bins * 1.5)
        templates = compute_templates(lambda X: X[:, i].clamp(low, high), data, centers, width)
        sigmas[name] = math.sqrt(inference_aware_loss(templates).item())
    return sigmas


def results_by_part(models, datasets, n_bins):
    """Print and return the figures of merit of each model on the train, validation and test events."""
    metrics = {}
    print(f"{'Discriminant':<20}{'events':<12}{'ROC AUC':>10}{'sigma_stat':>12}{'sigma_syst':>12}{'sigma_full':>12}")
    for name, model in models.items():
        metrics[name] = {}
        for part, data in datasets.items():
            m = metrics[name][part] = evaluate(model, data, n_bins)["metrics"]
            print(f"{name:<20}{part:<12}{m['roc_auc']:>10.4f}{m['sigma_stat']:>12.4f}"
                  f"{m['sigma_syst']:>12.4f}{m['sigma_full']:>12.4f}")
    return metrics


def print_comparison(results):
    """Table of the figures of merit; the first entry of `results` is the reference."""
    print(f"{'Discriminant':<20}{'ROC AUC':>10}{'sigma_stat':>12}{'sigma_syst':>12}{'sigma_full':>12}{'vs first':>10}")
    print("-" * 76)
    reference = next(iter(results.values()))["metrics"]["sigma_full"]
    for name, r in results.items():
        m = r["metrics"]
        change = (m["sigma_full"] / reference - 1) * 100
        print(f"{name:<20}{m['roc_auc']:>10.4f}{m['sigma_stat']:>12.4f}{m['sigma_syst']:>12.4f}"
              f"{m['sigma_full']:>12.4f}{change:>+9.1f}%")
    flipped = [name for name, r in results.items() if r["metrics"]["signal_at_low_score"]]
    if flipped:
        print(f"\nSignal sits at low score for: {', '.join(flipped)} (ROC computed on 1 - score)")


# =============================================================================
# Training
# =============================================================================
def train_inference_aware(model, train, validation, n_bins, epochs, learning_rate, weight_decay=0.0,
                          soft_width=0.05, patience=None, min_improvement=1e-3, check_every=10,
                          log_every=50, on_check=None):
    """Minimize Var(mu) on the training events with full-batch Adam.

    Every `check_every` epochs sigma_mu is computed on the validation events. At the end the
    model goes back to the weights that gave the smallest validation sigma_mu.

    epochs           maximum number of epochs
    soft_width       width of the Gaussian kernel of the soft histogram used in the loss
    patience         early stopping: stop when the validation sigma_mu has not improved for this
                     number of epochs (None: always run all the epochs)
    min_improvement  smallest relative decrease of sigma_mu that counts as an improvement for
                     the early stopping; the best epoch is the lowest sigma_mu in any case
    log_every        print the progress every N epochs (None: silent)
    on_check         optional function called after every check as
                     on_check(epoch, sigma, validation_templates, is_best)

    Returns the history: training loss at every epoch, validation sigma_mu at every check.
    """
    centers = score_bins(n_bins, train["w_sig"].device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    history = {"training_var_mu": [], "validation_epoch": [], "validation_sigma": [], "best_epoch": None}
    best_sigma, best_state = math.inf, None
    reference_sigma, reference_epoch = math.inf, 0  # last improvement seen by the early stopping

    if log_every:
        print(f"Inference-aware training with {len(train['systematics'])} systematics")
    model.train()
    for epoch in range(1, epochs + 1):
        optimizer.zero_grad()
        loss = inference_aware_loss(compute_templates(model, train, centers, soft_width))
        loss.backward()
        # Protects against the large gradients that shape variations can produce
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        history["training_var_mu"].append(loss.item())
        if not math.isfinite(loss.item()):
            raise FloatingPointError(f"Loss is {loss.item()} at epoch {epoch}: check the inputs for NaN/inf")

        if epoch % check_every == 0 or epoch in (1, epochs):
            with torch.no_grad():
                templates = compute_templates(model, validation, centers)
                sigma = math.sqrt(inference_aware_loss(templates).item())
            history["validation_epoch"].append(epoch)
            history["validation_sigma"].append(sigma)
            is_best = sigma < best_sigma
            if is_best:
                best_sigma, history["best_epoch"] = sigma, epoch
                best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            if log_every and (epoch in (1, epochs) or epoch % log_every == 0):
                print(f"Epoch {epoch:04d}/{epochs} | sigma_mu: training {math.sqrt(loss.item()):.4f}, validation {sigma:.4f}")
            if on_check:
                on_check(epoch, sigma, templates, is_best)
            if sigma < reference_sigma * (1 - min_improvement):
                reference_sigma, reference_epoch = sigma, epoch
            elif patience and epoch - reference_epoch >= patience:
                if log_every:
                    print(f"Early stopping at epoch {epoch}: no improvement since epoch {reference_epoch}")
                break

    model.load_state_dict(best_state)
    if log_every:
        print(f"Kept the network of epoch {history['best_epoch']}, validation sigma_mu = {best_sigma:.4f}")
    return history


def train_bce(model, data, epochs, learning_rate=1e-3):
    """Standard classifier: weighted binary cross-entropy, S and B normalized to equal weight."""
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    bce = nn.BCELoss(reduction="none")
    w_sig = data["w_sig"] / data["w_sig"].sum()
    w_bkg = data["w_bkg"] / data["w_bkg"].sum()
    history = []

    model.train()
    for _ in range(epochs):
        optimizer.zero_grad()
        p_sig, p_bkg = model(data["X_sig"]).view(-1), model(data["X_bkg"]).view(-1)
        loss = 0.5 * ((bce(p_sig, torch.ones_like(p_sig)) * w_sig).sum()
                      + (bce(p_bkg, torch.zeros_like(p_bkg)) * w_bkg).sum())
        loss.backward()
        optimizer.step()
        history.append(loss.item())
    print(f"BCE training: {epochs} epochs, final loss {history[-1]:.4f}")
    return history


# =============================================================================
# Hyperparameter optimization (inference-aware network only)
# =============================================================================
def optimize_hyperparameters(train, validation, optimize, search_space, defaults, n_bins, n_trials,
                             max_epochs, patience=None, min_improvement=1e-3, seed=42):
    """Search the hyperparameters giving the smallest sigma_mu on validation events.

    optimize       names of the hyperparameters to vary, among the keys of `search_space`
    search_space   {name: ("log" | "float" | "int", low, high) or ("choice", [values])}
    defaults       value of every hyperparameter; used for those that are not varied and,
                   for all of them, in the first trial
    patience, min_improvement   early stopping of each trial, see `train_inference_aware`

    sigma_mu is always computed with the same binning and kernel, whatever the values under
    test, so that the trials can be compared. Interrupting the kernel stops the search and
    keeps the completed trials. Returns the optuna study.
    """
    import optuna  # only needed here

    unknown = [name for name in optimize if name not in search_space or name not in defaults]
    if unknown or not optimize:
        raise ValueError(f"Choose the hyperparameters among {sorted(search_space)}; not valid: {unknown}")

    space = {name: search_space[name] for name in optimize}
    first = {}
    for name, (kind, *limits) in space.items():
        if kind == "choice":
            if defaults[name] not in limits[0]:
                space[name] = ("choice", sorted([*limits[0], defaults[name]]))
            first[name] = defaults[name]
        else:
            first[name] = min(max(defaults[name], limits[0]), limits[1])

    device = train["w_sig"].device
    centers = score_bins(n_bins, device)

    def suggest(trial, name):
        kind, *limits = space[name]
        if kind == "choice":
            return trial.suggest_categorical(name, limits[0])
        if kind == "int":
            return trial.suggest_int(name, *limits)
        return trial.suggest_float(name, *limits, log=kind == "log")

    def objective(trial):
        hp = {**defaults, **{name: suggest(trial, name) for name in space}}
        set_seed(seed)
        model = build_model(train, (hp["n_units"],) * hp["n_layers"], device)
        best = {}

        def report(epoch, sigma, templates, is_best):
            if is_best:
                stat = stat_only_sigma(templates)
                with torch.no_grad():
                    on_training = inference_aware_loss(compute_templates(model, train, centers)).item()
                best.update(sigma=sigma, epoch=epoch)
                for name, value in {
                    "best_epoch": epoch,
                    "sigma_stat": stat,
                    "sigma_syst": math.sqrt(max(0.0, sigma ** 2 - stat ** 2)),
                    "sigma_training": math.sqrt(on_training),
                    "n_parameters": sum(w.numel() for w in model.parameters()),
                }.items():
                    trial.set_user_attr(name, value)
            trial.report(best["sigma"], epoch)
            if trial.should_prune():
                raise optuna.TrialPruned()

        try:
            train_inference_aware(model, train, validation, n_bins, max_epochs, hp["learning_rate"],
                                  hp["weight_decay"], hp["soft_width"], patience, min_improvement, log_every=None, on_check=report)
        except FloatingPointError:
            raise optuna.TrialPruned()  # diverged
        return best["sigma"]

    def log(study, trial):
        values = ", ".join(f"{k}={v:.3g}" if isinstance(v, float) else f"{k}={v}" for k, v in trial.params.items())
        if trial.state == optuna.trial.TrialState.COMPLETE:
            outcome = f"sigma_mu = {trial.value:.4f} at epoch {trial.user_attrs['best_epoch']:>4}"
        else:
            outcome = "interrupted".ljust(31)
        star = "  <- best" if trial.state == optuna.trial.TrialState.COMPLETE and study.best_trial == trial else ""
        print(f"Trial {trial.number + 1:>3}/{n_trials} | {outcome} | {values}{star}")

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(
        direction="minimize",
        sampler=optuna.samplers.TPESampler(seed=seed),
        # With early stopping few trials reach the last epochs: compare only where there are enough
        pruner=optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=min(max_epochs // 5, 500), n_min_trials=5),
    )
    study.enqueue_trial(first)
    print(f"Optimizing {', '.join(space)}; trial 1 uses the default values")
    try:
        study.optimize(objective, n_trials=n_trials, callbacks=[log])
    except KeyboardInterrupt:
        print("Search interrupted: the completed trials are kept")
    return study


def best_settings(study, defaults):
    """Hyperparameters of the best trial (`defaults` for those not varied) and its best epoch."""
    settings = {**defaults, **study.best_params, "epochs": study.best_trial.user_attrs["best_epoch"]}
    default_sigma = study.trials[0].value
    print(f"Best trial: {study.best_trial.number + 1}, validation sigma_mu = {study.best_value:.4f}"
          + (f" (default values: {default_sigma:.4f})" if default_sigma else ""))
    for name, value in settings.items():
        print(f"  {name:<14} {value:.4g}" if isinstance(value, float) else f"  {name:<14} {value}")
    return settings


def _completed(study):
    return [t for t in study.trials if t.state.name == "COMPLETE"]


def _param_axis(distribution, values):
    """Numeric coordinates of the values of a hyperparameter, tick labels, and log scale or not."""
    if hasattr(distribution, "choices"):
        choices = list(distribution.choices)
        return [choices.index(v) for v in values], choices, False
    return list(values), None, distribution.log


def pareto_front(x, y):
    """Indices of the points for which no other point is better in both x and y (lower is better)."""
    front, lowest = [], math.inf
    for i in np.lexsort((y, x)):
        if y[i] < lowest:
            front.append(i)
            lowest = y[i]
    return front


def plot_optimization_history(study):
    """sigma_mu of the completed trials in order of execution, and the best value so far."""
    trials = _completed(study)
    number, sigma = [t.number + 1 for t in trials], [t.value for t in trials]
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.plot(number, sigma, "o", color=BKG_COLOR, label="Completed trials")
    ax.step(number, np.minimum.accumulate(sigma), where="post", color=SIG_COLOR, lw=2, label="Best so far")
    ax.set_xlabel("Trial")
    ax.set_ylabel(r"Validation $\sigma_{\mu}$")
    ax.legend(fontsize="x-small")
    fig.tight_layout()
    return fig


def plot_optimization_parameters(study):
    """sigma_mu versus each optimized hyperparameter."""
    trials, names = _completed(study), list(study.best_params)
    ncols = min(3, len(names))
    nrows = math.ceil(len(names) / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(9 * ncols, 7 * nrows), squeeze=False)
    axes = axes.ravel()
    for ax, name in zip(axes, names):
        x, choices, log = _param_axis(study.best_trial.distributions[name], [t.params[name] for t in trials])
        if choices:
            ax.set_xticks(range(len(choices)), [str(c) for c in choices])
            ax.set_xlim(-0.5, len(choices) - 0.5)
        if log:
            ax.set_xscale("log")
        elif isinstance(x[0], int) and not choices:
            ax.set_xticks(range(min(x), max(x) + 1))
        ax.plot(x, [t.value for t in trials], "o", color=BKG_COLOR)
        ax.plot(x[trials.index(study.best_trial)], study.best_value, "*", color=SIG_COLOR, ms=22, label="Best trial")
        ax.set_xlabel(name)
        ax.set_ylabel(r"Validation $\sigma_{\mu}$")
        ax.legend(fontsize="x-small")
    for unused in axes[len(names):]:
        unused.axis("off")
    fig.tight_layout()
    return fig


def plot_optimization_pareto(study):
    """Pareto fronts: statistical vs systematic uncertainty, and sigma_mu vs size of the network."""
    trials = _completed(study)
    get = lambda name: np.array([t.user_attrs[name] for t in trials])
    stat, syst, size = get("sigma_stat"), get("sigma_syst"), get("n_parameters")
    sigma = np.array([t.value for t in trials])
    best = trials.index(study.best_trial)
    panels = [(stat, syst, r"Validation $\sigma_{stat}$", r"Validation $\sigma_{syst}$")]
    if len(set(size)) > 1:
        panels.append((size, sigma, "Number of network parameters", r"Validation $\sigma_{\mu}$"))

    fig, axes = plt.subplots(1, len(panels), figsize=(11 * len(panels), 8), squeeze=False)
    for ax, (x, y, xlabel, ylabel) in zip(axes[0], panels):
        front = pareto_front(x, y)
        ax.plot(x, y, "o", color="#94a4a2", label="Completed trials")
        ax.plot(x[front], y[front], "o-", color=BKG_COLOR, lw=2, label="Pareto front")
        ax.plot(x[best], y[best], "*", color=SIG_COLOR, ms=22, label=r"Smallest $\sigma_{\mu}$")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.margins(0.1)
    axes[0][0].set(xlim=axes[0][0].get_xlim(), ylim=axes[0][0].get_ylim())  # keep them with the lines below
    # Lines of constant total uncertainty, sigma_mu^2 = sigma_stat^2 + sigma_syst^2
    angle = np.linspace(0, np.pi / 2, 400)
    for k, value in enumerate(np.linspace(sigma.min(), sigma.max(), 4) if len(trials) > 1 else sigma):
        axes[0][0].plot(value * np.cos(angle), value * np.sin(angle), color="gray", ls=":", lw=1.2, zorder=0,
                        label=r"Constant $\sigma_{\mu}$" if k == 0 else None)
    if len(panels) > 1:
        axes[0][1].set_xscale("log")
        axes[0][1].xaxis.set_minor_formatter(plt.NullFormatter())
    for ax in axes[0]:
        ax.legend(fontsize="xx-small")
    fig.tight_layout()
    return fig


def plot_optimization_learning_curves(study):
    """Best validation sigma_mu reached by each trial as a function of the epoch."""
    fig, ax = plt.subplots(figsize=(10, 8))
    styles = {"COMPLETE": (BKG_COLOR, "Completed"), "PRUNED": ("#94a4a2", "Interrupted")}
    labelled = set()
    for t in study.trials:
        if t.state.name not in styles or not t.intermediate_values:
            continue
        color, label = styles[t.state.name]
        ax.plot(*zip(*sorted(t.intermediate_values.items())), color=color, lw=1, alpha=0.7,
                label=None if label in labelled else label)
        labelled.add(label)
    ax.plot(*zip(*sorted(study.best_trial.intermediate_values.items())), color=SIG_COLOR, lw=3, label="Best trial")
    ax.set_yscale("log")
    ax.set_xlabel("Epoch")
    ax.set_ylabel(r"Best validation $\sigma_{\mu}$ so far")
    ax.legend(fontsize="x-small")
    fig.tight_layout()
    return fig


def plot_optimization_overtraining(study):
    """sigma_mu on validation versus training events; far above the diagonal means overfitting."""
    trials = _completed(study)
    x = np.array([t.user_attrs["sigma_training"] for t in trials])
    y = np.array([t.value for t in trials])
    best = trials.index(study.best_trial)
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.plot(x, y, "o", color=BKG_COLOR, label="Completed trials")
    ax.plot(x[best], y[best], "*", color=SIG_COLOR, ms=22, label="Best trial")
    limits = [min(x.min(), y.min()) * 0.98, max(x.max(), y.max()) * 1.02]
    ax.plot(limits, limits, color="gray", ls=":", label="Training = validation")
    ax.set_xlabel(r"Training $\sigma_{\mu}$")
    ax.set_ylabel(r"Validation $\sigma_{\mu}$")
    ax.legend(fontsize="x-small")
    fig.tight_layout()
    return fig


def plot_optimization_parallel(study):
    """One line per completed trial across all the hyperparameters, coloured by sigma_mu."""
    trials, names = _completed(study), list(study.best_params)
    trials = sorted(trials, key=lambda t: -t.value)  # best ones drawn on top
    sigma = np.array([t.value for t in trials])
    fig, ax = plt.subplots(figsize=(5 * len(names) + 3, 8))
    columns = []
    for k, name in enumerate(names):
        distribution = study.best_trial.distributions[name]
        x, choices, log = _param_axis(distribution, [t.params[name] for t in trials])
        low, high = (0, len(choices) - 1) if choices else (distribution.low, distribution.high)
        scale = (lambda v: np.log10(v)) if log else (lambda v: np.asarray(v, dtype=float))
        # Values outside the range can only come from the choices, never from the numbers
        columns.append((scale(x) - scale(low)) / (scale(high) - scale(low) or 1))
        ticks = ([(i, c) for i, c in enumerate(choices)] if choices else
                 [(v, v) for v in range(low, high + 1)] if isinstance(low, int) and high - low < 10 else
                 [(v, f"{v:.2g}") for v in (np.geomspace(low, high, 3) if log else np.linspace(low, high, 3))])
        for value, text in ticks:
            y = (scale(value) - scale(low)) / (scale(high) - scale(low) or 1)
            ax.annotate(str(text), (k, y), xytext=(6, 0), textcoords="offset points", fontsize="xx-small",
                        va="center", bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 1})
        ax.axvline(k, color="black", lw=1)
    norm = plt.Normalize(sigma.min(), sigma.max())
    for t, line in zip(trials, np.column_stack(columns)):
        ax.plot(range(len(names)), line, color=plt.cm.viridis(norm(t.value)), lw=2, alpha=0.8)
    ax.plot(range(len(names)), np.column_stack(columns)[-1], color=SIG_COLOR, lw=4, label="Best trial")
    ax.set_xticks(range(len(names)), names, fontsize="x-small")
    ax.set_yticks([])
    ax.minorticks_off()
    ax.set_xlim(-0.2, len(names) - 0.6)
    ax.legend(fontsize="x-small", loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.colorbar(plt.cm.ScalarMappable(norm, "viridis"), ax=ax, label=r"Validation $\sigma_{\mu}$")
    fig.tight_layout()
    return fig


def plot_optimization_importance(study, seed=42):
    """Fraction of the spread of sigma_mu among the trials explained by each hyperparameter (fANOVA)."""
    from optuna.importance import FanovaImportanceEvaluator, get_param_importances

    importance = get_param_importances(study, evaluator=FanovaImportanceEvaluator(seed=seed))
    fig, ax = plt.subplots(figsize=(10, 2 + len(importance)))
    bars = ax.barh(list(importance), list(importance.values()), color=BKG_COLOR)
    ax.bar_label(bars, fmt="%.2f", fontsize="x-small", padding=4)
    ax.invert_yaxis()
    ax.minorticks_off()
    ax.set_xlim(0, 1.1)
    ax.tick_params(axis="y", labelsize="x-small")
    ax.set_xlabel("Importance")
    fig.tight_layout()
    return fig


def optimization_figures(study):
    """All the plots of the hyperparameter optimization, as {file name: figure}."""
    trials = _completed(study)
    if not trials:
        raise RuntimeError("No trial was completed: nothing to plot")
    figures = {
        "optimization_history": plot_optimization_history(study),
        "optimization_parameters": plot_optimization_parameters(study),
        "optimization_pareto": plot_optimization_pareto(study),
        "optimization_learning_curves": plot_optimization_learning_curves(study),
        "optimization_overtraining": plot_optimization_overtraining(study),
    }
    if len(study.best_params) > 1:
        figures["optimization_parallel"] = plot_optimization_parallel(study)
        if len({t.value for t in trials}) > 3:  # not meaningful with fewer trials
            figures["optimization_importance"] = plot_optimization_importance(study)
    return figures


# =============================================================================
# Plots (each function returns the figure, so that save_run can store it)
# =============================================================================
def plot_loss(history):
    """sigma_mu versus epoch on the training and validation events."""
    fig, ax = plt.subplots(figsize=(10, 8))
    training = np.sqrt(history["training_var_mu"])
    ax.plot(np.arange(1, len(training) + 1), training, color=BKG_COLOR, lw=2, label="Training")
    ax.plot(history["validation_epoch"], history["validation_sigma"], color=SIG_COLOR, lw=2, label="Validation")
    ax.axvline(history["best_epoch"], color="gray", ls=":", label=f"Selected epoch ({history['best_epoch']})")
    ax.set_yscale("log")
    ax.set_xlabel("Epoch")
    ax.set_ylabel(r"Expected uncertainty $\sigma_{\mu}$")
    ax.legend(fontsize="small")
    fig.tight_layout()
    return fig


def plot_discriminant(result, data, title):
    """Left: nominal shapes. Right: relative change of S+B in each bin for every systematic."""
    fig, (ax, ax_syst) = plt.subplots(1, 2, figsize=(24, 8))
    n_bins = len(result["templates"]["sig"])
    edges = np.linspace(0, 1, n_bins + 1)

    for key, label, color in (("bkg", "Background", BKG_COLOR), ("sig", f"Signal ({data['signal']})", SIG_COLOR)):
        ax.hist(result[f"y_{key}"], bins=edges, weights=result[f"w_{key}"], histtype="stepfilled",
                alpha=0.3, edgecolor=color, facecolor=color, linewidth=2, label=label)
    ax.set_yscale("log")
    ax.set_xlabel(title)
    ax.set_ylabel("Events")
    ax.legend()

    t = result["templates"]
    nominal = np.clip(t["sig"], 0, None) + np.clip(t["bkg"], 0, None) + 1e-6
    for k, syst in enumerate(data["systematics"]):
        color = PALETTE[k % len(PALETTE)]
        for d, style in (("up", "-"), ("dn", "--")):
            varied = t[f"sig_{d}"][k] + t[f"bkg_{d}"][k]
            ax_syst.stairs((varied - t["sig"] - t["bkg"]) / nominal, edges, color=color, ls=style, lw=2,
                           label=syst["name"] if d == "up" else None)
    ax_syst.axhline(0, color="gray", lw=1)
    ax_syst.set_xlabel(title)
    ax_syst.set_ylabel("(varied - nominal) / nominal, S+B")
    ax_syst.legend(title="solid: up, dashed: down", title_fontsize="xx-small", fontsize="xx-small",
                   loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout()
    return fig


def plot_features(data, feature_sigmas, model_sigma, show_systematics=True):
    """Input distributions, plus a bar chart of the sigma_mu of each feature and of the network."""
    names = data["features"]
    ncols = 4
    nrows = math.ceil((len(names) + 1) / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(7 * ncols, 6 * nrows), squeeze=False)
    axes = axes.ravel()
    arrays = {k: data[k].cpu().numpy() for k in ("X_sig", "X_bkg", "w_sig", "w_bkg")}
    systematics = [{k: (v.cpu().numpy() if torch.is_tensor(v) else v) for k, v in s.items()}
                   for s in data["systematics"]]

    for i, (ax, name) in enumerate(zip(axes, names)):
        values = {p: arrays[f"X_{p}"][:, i] for p in ("sig", "bkg")}
        # Central range; overflow and underflow are added to the last and first bin
        low, high = np.quantile(np.concatenate(list(values.values())), [0.001, 0.999])
        edges = np.linspace(low, high, 25)
        for p, label, color in (("bkg", "Background", BKG_COLOR), ("sig", "Signal", SIG_COLOR)):
            ax.hist(np.clip(values[p], low, high), bins=edges, weights=arrays[f"w_{p}"], alpha=0.35, color=color, label=label)
        if show_systematics:
            for k, s in enumerate(systematics):
                for p in ("sig", "bkg"):
                    for d, style in (("up", "-"), ("dn", "--")):
                        x = s[f"X_{p}_{d}"][:, i] if s["type"] == "shape" else values[p]
                        ax.hist(np.clip(x, low, high), bins=edges, weights=s[f"w_{p}_{d}"], histtype="step", lw=1.2, ls=style,
                                color=PALETTE[k % len(PALETTE)],
                                label=s["name"] if (p, d) == ("sig", "up") else None)
        ax.set_yscale("log")
        ax.set_xlabel(name)
        ax.set_title(rf"$\sigma_\mu$ = {feature_sigmas[name]:.3f}", fontsize="small")

    ax = axes[len(names)]
    labels = names + ["inference-aware"]
    values = [feature_sigmas[n] for n in names] + [model_sigma]
    ax.barh(labels, values, color=["#94a4a2"] * len(names) + [SIG_COLOR])
    ax.invert_yaxis()
    ax.tick_params(axis="y", labelsize="xx-small")
    ax.set_xlabel(r"Expected $\sigma_\mu$")
    for unused in axes[len(names) + 1:]:
        unused.axis("off")
    fig.tight_layout()
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0), ncol=7, fontsize="x-small")
    return fig


def plot_results_by_part(metrics):
    """sigma_stat and sigma_full of each model on the train, validation and test events."""
    fig, axes = plt.subplots(1, len(metrics), figsize=(10 * len(metrics), 8), sharey=True, squeeze=False)
    for ax, (name, parts) in zip(axes[0], metrics.items()):
        x = np.arange(len(parts))
        for shift, key, label, color in ((-0.2, "sigma_stat", "Stat. only", BKG_COLOR),
                                         (0.2, "sigma_full", "Stat. + syst.", SIG_COLOR)):
            bars = ax.bar(x + shift, [m[key] for m in parts.values()], 0.4, color=color, label=label)
            ax.bar_label(bars, fmt="%.4f", fontsize="xx-small", padding=3)
        ax.set_xticks(x, [part.capitalize() for part in parts])
        ax.xaxis.set_minor_locator(plt.NullLocator())
        ax.set_title(name, fontsize="medium")
        ax.margins(y=0.25)
        ax.legend(fontsize="x-small")
    axes[0][0].set_ylabel(r"Expected uncertainty $\sigma_{\mu}$")
    fig.tight_layout()
    return fig


def plot_comparison(results):
    """ROC curves and sigma_stat / sigma_full of all the discriminants in `results`."""
    fig, (ax_roc, ax_bar) = plt.subplots(1, 2, figsize=(20, 8))
    colors = dict(zip(results, [BKG_COLOR, SIG_COLOR, "#ffa90e", "#832db6"]))

    for name, r in results.items():
        ax_roc.plot(*r["roc"], color=colors[name], lw=2, label=f"{name} (AUC = {r['metrics']['roc_auc']:.3f})")
    ax_roc.plot([0, 1], [0, 1], color="gray", ls=":")
    ax_roc.set_xlabel("Background efficiency")
    ax_roc.set_ylabel("Signal efficiency")
    ax_roc.legend(loc="lower right", fontsize="x-small")

    width = 0.8 / len(results)
    x = np.arange(2)
    for k, (name, r) in enumerate(results.items()):
        values = [r["metrics"]["sigma_stat"], r["metrics"]["sigma_full"]]
        bars = ax_bar.bar(x + (k - (len(results) - 1) / 2) * width, values, width, color=colors[name], label=name)
        ax_bar.bar_label(bars, fmt="%.4f", fontsize="xx-small", padding=3)
    ax_bar.set_xticks(x, ["Stat. only", "Stat. + syst."])
    ax_bar.set_ylabel(r"Expected uncertainty $\sigma_{\mu}$")
    ax_bar.margins(y=0.25)
    ax_bar.legend(fontsize="x-small")
    fig.tight_layout()
    return fig


# =============================================================================
# Output
# =============================================================================
def create_run_dir(output_dir, category, n_features, n_systematics, epochs, tag="", optimized=False):
    """Create <output_dir>/<category>/<N>feat_<K>syst_<E>ep[_tag][_optimized]/ without ever overwriting.

    If the directory exists already, _v2, _v3, ... is appended.
    """
    name = f"{n_features}feat_{n_systematics}syst_{epochs}ep" + (f"_{tag}" if tag else "") + ("_optimized" if optimized else "")
    version = 1
    while True:
        path = Path(output_dir) / category / (name if version == 1 else f"{name}_v{version}")
        try:
            path.mkdir(parents=True)
            return path
        except FileExistsError:
            version += 1


def save_run(run_dir, category, models, results, config, history, figures, tag="",
             optimized=False, study=None):
    """Store everything needed to reuse or reproduce a training.

    models    {"inference_aware": model, "bce": model}
    results   {"inference_aware": evaluate(...), "bce": evaluate(...)}
    config    settings of the notebook, written to config.json with the metrics
    figures   {file name without extension: figure}
    tag       optional label added to the names of the models and of the C++ functions
    optimized True if the inference-aware network uses optimized hyperparameters: its name
              then ends with _optimized
    study     optuna study, if the optimization was run: its trials are saved too
    """
    features = config["features"]
    record = {
        "best_epoch": history["best_epoch"],
        "category": category,
        "tag": tag,
        "optimized": optimized,
        "created": datetime.now().isoformat(timespec="seconds"),
        **config,
        "metrics": {name: r["metrics"] for name, r in results.items()},
        "cpp_functions": {},
    }
    for kind, model in models.items():
        name = f"{kind}_{category}_{len(features)}feat" + (f"_{tag}" if tag else "")
        if optimized and kind == "inference_aware":
            name += "_optimized"
        torch.save({"state_dict": model.state_dict(), "hidden": list(model.hidden), "features": features},
                   run_dir / f"{name}.pt")
        export_cpp_header(model, run_dir / f"{name}.h", name, features)
        record["cpp_functions"][kind] = name

    (run_dir / "config.json").write_text(json.dumps(record, indent=2) + "\n")
    training = np.sqrt(history["training_var_mu"])
    validation = dict(zip(history["validation_epoch"], history["validation_sigma"]))
    lines = [f"{e},{v:.8g},{f'{validation[e]:.8g}' if e in validation else ''}" for e, v in enumerate(training, 1)]
    (run_dir / "loss_history.csv").write_text("\n".join(["epoch,sigma_mu_training,sigma_mu_validation", *lines]) + "\n")
    if study is not None:
        study.trials_dataframe().to_csv(run_dir / "optimization_trials.csv", index=False)
    (run_dir / "plots").mkdir(exist_ok=True)
    for name, fig in figures.items():
        fig.savefig(run_dir / "plots" / f"{name}.png", bbox_inches="tight")

    print(f"Saved in {run_dir}:")
    for f in sorted(run_dir.rglob("*")):
        if f.is_file():
            print(f"  {f.relative_to(run_dir)}")


def load_model(path, device="cpu"):
    """Rebuild a model saved by save_run. Returns (model, ordered list of input features)."""
    checkpoint = torch.load(path, map_location=device, weights_only=True)
    state = checkpoint["state_dict"]
    model = Classifier(len(checkpoint["features"]), state["mean"], state["std"], checkpoint["hidden"])
    model.load_state_dict(state)
    return model.to(device).eval(), checkpoint["features"]


def export_cpp_header(model, path, function_name, features):
    """Write the network as a standalone C++ function `float <function_name>(const float *x)`.

    The include guard and the namespace of the weights derive from the function name, so
    the headers of several categories can be included in the same macro.
    """
    def array(values):
        return "{" + ", ".join(f"{v:.9g}" for v in values) + "}"

    linear = [m for m in model.net if isinstance(m, nn.Linear)]
    guard = f"{function_name.upper()}_H"
    ns = f"{function_name}_weights"
    out = [
        "// Generated by inference_aware_utils.export_cpp_header, do not edit.",
        "// Input: raw features (standardization is applied inside), in this order:",
        *[f"//   x[{i}] = {name}" for i, name in enumerate(features)],
        f"#ifndef {guard}", f"#define {guard}", "", "#include <cmath>", "",
        f"namespace {ns} {{",
        f"  const float mean[{len(features)}] = {array(model.mean.tolist())};",
        f"  const float sigma[{len(features)}] = {array(model.std.tolist())};",
    ]
    for n, layer in enumerate(linear):
        rows = ",\n    ".join(array(row) for row in layer.weight.tolist())
        out += [f"  const float w{n}[{layer.out_features}][{layer.in_features}] = {{\n    {rows}}};",
                f"  const float b{n}[{layer.out_features}] = {array(layer.bias.tolist())};"]
    out += ["}", "",
            "// out_idx is unused (single output); kept so that calls with two arguments still work",
            f"inline float {function_name}(const float *x, int /*out_idx*/ = 0)", "{",
            f"  float h_in[{len(features)}];",
            f"  for (int i = 0; i < {len(features)}; ++i)",
            f"    h_in[i] = (x[i] - {ns}::mean[i]) / ({ns}::sigma[i] + 1e-8f);"]
    source = "h_in"
    for n, layer in enumerate(linear):
        value = "z > 0.f ? z : 0.f" if n < len(linear) - 1 else "1.f / (1.f + std::exp(-z))"
        out += [f"  float h{n}[{layer.out_features}];",
                f"  for (int j = 0; j < {layer.out_features}; ++j) {{",
                f"    float z = {ns}::b{n}[j];",
                f"    for (int i = 0; i < {layer.in_features}; ++i) z += {ns}::w{n}[j][i] * {source}[i];",
                f"    h{n}[j] = {value};",
                "  }"]
        source = f"h{n}"
    out += [f"  return {source}[0];", "}", "", f"#endif // {guard}", ""]
    Path(path).write_text("\n".join(out))


@torch.no_grad()
def export_scores(path, models, data):
    """Per-event scores and weights, nominal and varied, e.g. to build Combine templates.

    Keys: <model>_y_<sig|bkg>_nom, w_<sig|bkg>_nom, <model>_y_<sig|bkg>_<up|dn>_<syst>
    (shape systematics only) and w_<sig|bkg>_<up|dn>_<syst>.
    """
    arrays = {f"w_{p}_nom": data[f"w_{p}"].cpu().numpy() for p in ("sig", "bkg")}
    for p in ("sig", "bkg"):
        for name, model in models.items():
            arrays[f"{name}_y_{p}_nom"] = model(data[f"X_{p}"]).cpu().numpy().ravel()
        for s in data["systematics"]:
            for d in ("up", "dn"):
                arrays[f"w_{p}_{d}_{s['name']}"] = s[f"w_{p}_{d}"].cpu().numpy()
                if s["type"] == "shape":
                    for name, model in models.items():
                        arrays[f"{name}_y_{p}_{d}_{s['name']}"] = model(s[f"X_{p}_{d}"]).cpu().numpy().ravel()
    np.savez_compressed(path, **arrays)
    print(f"Saved per-event scores in {path}")
