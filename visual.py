"""
visual.py

Creates plots for each group_name based on outputs from datahandling.py.
All plots are saved to:

  ./output2/<group_name>/plots/*.png

Uses only matplotlib (no seaborn dependency).
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


OUT_DIR = Path("output2")

NUM_TRIALS_PER_BLOCK = 60



def _errbar(ax, x, y, yerr, **kwargs):
    ax.errorbar(x, y, yerr=yerr, capsize=3, linewidth=1, **kwargs)


def _sigmoid(x):
    x = np.clip(np.asarray(x, dtype=float), -50, 50)
    return 1.0 / (1.0 + np.exp(-x))



def plot_feedback(group_dir: Path):
    tables = group_dir / "tables"
    plots  = group_dir / "plots"
    plots.mkdir(parents=True, exist_ok=True)

    bins  = pd.read_csv(tables / "bin_metrics.csv")
    pb    = pd.read_csv(tables / "participant_block_metrics.csv")
    learn = pd.read_csv(tables / "learning_metrics.csv")

    # ---- learning curve: mean +/- SE over participants per bin (collapsed across position) ----
    curve = (bins.groupby(["block_name", "bin_index"])["accuracy"]
             .agg(["mean", "count", "std"]).reset_index())
    curve["se"] = curve["std"] / np.sqrt(curve["count"].clip(lower=1))

    fig, ax = plt.subplots(figsize=(7,5))
    for block in sorted(curve["block_name"].dropna().unique()):
        c = curve[curve["block_name"] == block].sort_values("bin_index")
        _errbar(ax, c["bin_index"], c["mean"], c["se"], marker="o", label=f"{block} (binned)")

    # ---- optional: overlay average logistic fit per block ----
    if {"logit_intercept_b0", "logit_slope_b1"}.issubset(learn.columns) and len(curve) > 0:
        xgrid = np.linspace(0, 1, 101)
        trial_grid = 1 + xgrid * (NUM_TRIALS_PER_BLOCK - 1)
        max_bin = int(curve["bin_index"].max())
        x_as_bin = 1 + xgrid * (max_bin - 1)

        for block in sorted(learn["block_name"].dropna().unique()):
            sub = learn[(learn["block_name"] == block)].dropna(subset=["logit_intercept_b0", "logit_slope_b1"])
            if len(sub) == 0:
                continue
            preds = np.vstack([
                _sigmoid(r["logit_intercept_b0"] + r["logit_slope_b1"] * trial_grid)
                for _, r in sub.iterrows()
            ])
            ax.plot(x_as_bin, preds.mean(axis=0), linewidth=2, label=f"{block} (logit fit)")

    ax.set_title("Learning curve (accuracy by bin) and logistic regression fit")
    ax.set_xlabel("Bin")
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(plots / "learning_curve_accuracy.png", dpi=300)
    plt.close(fig)

    # ---- barplot: mean accuracy ----
    summ = pb.groupby("block_name")["accuracy"].agg(["mean","count","std"]).reset_index()
    summ["se"] = summ["std"] / np.sqrt(summ["count"].clip(lower=1))

    fig, ax = plt.subplots(figsize=(6,5))
    x = np.arange(len(summ))
    ax.bar(x, summ["mean"])
    ax.errorbar(x, summ["mean"], yerr=summ["se"], fmt="none", capsize=3)
    ax.set_xticks(x, summ["block_name"], rotation=0)
    ax.set_title("Feedback: Mean accuracy")
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig(plots / "mean_accuracy.png", dpi=300)
    plt.close(fig)

    # ---- barplot: learning rate (logit slope b1) per condition ----
    if "logit_slope_b1" in learn.columns:
        ss = learn.groupby("block_name")["logit_slope_b1"].agg(["mean","count","std"]).reset_index()
        ss["se"] = ss["std"] / np.sqrt(ss["count"].clip(lower=1))

        fig, ax = plt.subplots(figsize=(6,5))
        x = np.arange(len(ss))
        ax.bar(x, ss["mean"])
        ax.errorbar(x, ss["mean"], yerr=ss["se"], fmt="none", capsize=3)
        ax.axhline(0, linewidth=1)
        ax.set_xticks(x, ss["block_name"])
        ax.set_title("Feedback: Learning rate (logistic slope b1)")
        ax.set_ylabel("b1 (per trial; x=1..60)")
        fig.tight_layout()
        fig.savefig(plots / "learning_slope_logit.png", dpi=300)
        plt.close(fig)



        # optional: slope by position (quick summary of order/fatigue)
        if "logit_slope_b1" in learn.columns and "block_position" in learn.columns:
            sp = learn.groupby("block_position")["logit_slope_b1"].agg(["mean","count","std"]).reset_index()
            sp["se"] = sp["std"] / np.sqrt(sp["count"].clip(lower=1))

            fig, ax = plt.subplots(figsize=(6,5))
            x = np.arange(len(sp))
            ax.bar(x, sp["mean"])
            ax.errorbar(x, sp["mean"], yerr=sp["se"], fmt="none", capsize=3)
            ax.axhline(0, linewidth=1)
            ax.set_xticks(x, [f"Pos {int(p)}" for p in sp["block_position"]])
            ax.set_title("Feedback: Learning rate by position")
            ax.set_ylabel("b1 (per trial; x=1..60)")
            fig.tight_layout()
            fig.savefig(plots / "learning_slope_by_position.png", dpi=300)
            plt.close(fig)

    # ---- criterion barplot (optional) ----
    if "c" in pb.columns:
        cs = pb.groupby("block_name")["c"].agg(["mean","count","std"]).reset_index()
        cs["se"] = cs["std"] / np.sqrt(cs["count"].clip(lower=1))

        fig, ax = plt.subplots(figsize=(6,5))
        x = np.arange(len(cs))
        ax.bar(x, cs["mean"])
        ax.errorbar(x, cs["mean"], yerr=cs["se"], fmt="none", capsize=3)
        ax.axhline(0, linewidth=1)
        ax.set_xticks(x, cs["block_name"])
        ax.set_title("Feedback: Criterion c (bias)")
        ax.set_ylabel("c ( >0 conservative, <0 liberal )")
        fig.tight_layout()
        fig.savefig(plots / "criterion_c.png", dpi=300)
        plt.close(fig)



def plot_delay(group_dir: Path):
    tables = group_dir / "tables"
    plots  = group_dir / "plots"
    plots.mkdir(parents=True, exist_ok=True)

    pb = pd.read_csv(tables / "participant_block_metrics.csv")

    # Accuracy and RT barplots
    for col, title, ylabel, ylim in [
        ("accuracy", "Delay: Mean accuracy", "Accuracy", (0, 1)),
        ("rt_mean",  "Delay: Mean RT",       "RT (s)",   None),
        ("c",        "Delay: Criterion c",   "c",        None),
    ]:
        if col not in pb.columns:
            continue
        summ = pb.groupby("block_name")[col].agg(["mean","count","std"]).reset_index()
        summ["se"] = summ["std"] / np.sqrt(summ["count"].clip(lower=1))

        fig, ax = plt.subplots(figsize=(6,5))
        x = np.arange(len(summ))
        ax.bar(x, summ["mean"])
        ax.errorbar(x, summ["mean"], yerr=summ["se"], fmt="none", capsize=3)
        if col == "c":
            ax.axhline(0, linewidth=1)
        ax.set_xticks(x, summ["block_name"])
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        if ylim is not None:
            ax.set_ylim(*ylim)
        fig.tight_layout()
        fig.savefig(plots / f"{col}.png", dpi=300)
        plt.close(fig)


def plot_priors(group_dir: Path):
    tables = group_dir / "tables"
    plots  = group_dir / "plots"
    plots.mkdir(parents=True, exist_ok=True)

    pb   = pd.read_csv(tables / "participant_block_metrics.csv")
    bins = pd.read_csv(tables / "bin_metrics.csv")

    # ---- yes-rate vs instructed prior (condition means) ----
    summ = pb.groupby("block_name").agg(
        yes_mean=("yes_rate","mean"),
        yes_sd=("yes_rate","std"),
        n=("participant","nunique"),
        prior=("instructed_prior","mean"),
        c_mean=("c","mean"),
        c_sd=("c","std"),
        d_mean=("dprime","mean"),
        d_sd=("dprime","std"),
    ).reset_index()
    summ["yes_se"] = summ["yes_sd"] / np.sqrt(summ["n"].clip(lower=1))
    summ["c_se"]   = summ["c_sd"]   / np.sqrt(summ["n"].clip(lower=1))
    summ["d_se"]   = summ["d_sd"]   / np.sqrt(summ["n"].clip(lower=1))

    # sort by prior
    summ = summ.sort_values("prior")

    # yes-rate plot
    fig, ax = plt.subplots(figsize=(6,5))
    x = np.arange(len(summ))
    ax.bar(x, summ["yes_mean"])
    ax.errorbar(x, summ["yes_mean"], yerr=summ["yes_se"], fmt="none", capsize=3)
    ax.set_xticks(x, summ["block_name"])
    ax.set_title("Priors: Proportion YES by instructed prior")
    ax.set_ylabel("P(YES)")
    ax.set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig(plots / "yes_rate.png", dpi=300)
    plt.close(fig)

    # criterion plot
    if "c" in pb.columns:
        fig, ax = plt.subplots(figsize=(6,5))
        ax.bar(x, summ["c_mean"])
        ax.errorbar(x, summ["c_mean"], yerr=summ["c_se"], fmt="none", capsize=3)
        ax.axhline(0, linewidth=1, linestyle="--")
        ax.set_xticks(x, summ["block_name"])
        ax.set_title("Priors: Observed criterion c (0 = balanced)")
        ax.set_ylabel("c")
        fig.tight_layout()
        fig.savefig(plots / "criterion_c.png", dpi=300)
        plt.close(fig)

    # d' plot
    if "dprime" in pb.columns:
        fig, ax = plt.subplots(figsize=(6,5))
        ax.bar(x, summ["d_mean"])
        ax.errorbar(x, summ["d_mean"], yerr=summ["d_se"], fmt="none", capsize=3)
        ax.set_xticks(x, summ["block_name"])
        ax.set_title("Priors: d' across instructed priors")
        ax.set_ylabel("d'")
        fig.tight_layout()
        fig.savefig(plots / "dprime.png", dpi=300)
        plt.close(fig)

    # ---- criterion drift over bins (toward 0) ----
    if "c" in bins.columns:
        fig, ax = plt.subplots(figsize=(7,5))
        for block in sorted(bins["block_name"].unique()):
            b = bins[bins["block_name"] == block].groupby("bin_index")["c"].mean().reset_index()
            ax.plot(b["bin_index"], b["c"], marker="o", label=block)
        ax.axhline(0, linewidth=1, linestyle="--")
        ax.set_title("Priors: Criterion c over time (bins)")
        ax.set_xlabel("Bin")
        ax.set_ylabel("c")
        ax.legend()
        fig.tight_layout()
        fig.savefig(plots / "criterion_over_bins.png", dpi=300)
        plt.close(fig)

    # ---- observed vs optimal criterion from instructed prior (condition means) ----
    if {"c_opt_instr","c"}.issubset(pb.columns):
        comp = pb.groupby("block_name").agg(
            c_obs=("c","mean"),
            c_opt=("c_opt_instr","mean"),
            n=("participant","nunique"),
        ).reset_index()
        if "instructed_prior" in pb.columns:
            prior_map = pb.groupby("block_name")["instructed_prior"].mean()
            comp["prior"] = comp["block_name"].map(prior_map)
            comp = comp.sort_values("prior")

        fig, ax = plt.subplots(figsize=(7,5))
        x = np.arange(len(comp))
        w = 0.35
        ax.bar(x - w/2, comp["c_obs"], width=w, label="Observed c")
        ax.bar(x + w/2, comp["c_opt"], width=w, label="Optimal c (from instructed prior)")
        ax.axhline(0, linewidth=1, linestyle="--")
        ax.set_xticks(x, comp["block_name"])
        ax.set_title("Priors: Observed vs optimal criterion")
        ax.set_ylabel("c")
        ax.legend()
        fig.tight_layout()
        fig.savefig(plots / "criterion_observed_vs_optimal.png", dpi=300)
        plt.close(fig)


def main():
    if not OUT_DIR.exists():
        raise FileNotFoundError("No ./output2 folder found. Run datahandling.py first.")

    for group_dir in sorted([p for p in OUT_DIR.iterdir() if p.is_dir()]):
        group = group_dir.name
        try:
            if group == "feedback":
                plot_feedback(group_dir)
            elif group == "delay":
                plot_delay(group_dir)
            elif group == "priors":
                plot_priors(group_dir)
            else:
                continue
            print(f"[OK] Plots saved for group '{group}' -> {group_dir / 'plots'}")
        except Exception as e:
            print(f"[WARN] Could not plot group '{group}': {e}")

    print("Done.")


if __name__ == "__main__":
    main()
