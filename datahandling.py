from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from scipy.stats import norm, ttest_rel



# CONFIG 

DATA_DIR = Path("data") 
OUT_DIR = Path("output2")

NUM_TRIALS_PER_BLOCK = 60   
BIN_TRIALS = 6              

# 1) Hitta filer 

def list_csv_files() -> List[Path]:
    if DATA_DIR.exists():
        files = sorted(DATA_DIR.glob("*.csv"))
        if files:
            return files
    return sorted(Path(".").glob("*.csv"))


def read_and_prepare_one_file(csv_path: Path) -> pd.DataFrame:
    """
    Läser en CSV och lägger till:
      - source_file
      - trial_order (1..)
      - bin_index (1..)
      - correct (om den saknas men present/resp_yes finns)
    """
    df = pd.read_csv(csv_path, sep=None, engine="python")
    df["source_file"] = csv_path.name
    df["_row_in_file"] = np.arange(len(df))  

   
    numeric_cols = ["participant", "trial_in_block", "correct", "rt", "present", "resp_yes", "instructed_prior"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    
    if "correct" not in df.columns and {"present", "resp_yes"}.issubset(df.columns):
        df["correct"] = (df["present"] == df["resp_yes"]).astype(int)


    if "participant" in df.columns:
        pid = pd.to_numeric(df["participant"], errors="coerce").astype("Int64")
        pid_str = pid.astype(str).replace({"<NA>": "NA"})
    else:
        pid_str = pd.Series(["NA"] * len(df))
    df["participant_uid"] = pid_str.astype(str) + "__" + df["source_file"].astype(str)

    if "trial_in_block" in df.columns:
        df["trial_order"] = df["trial_in_block"]
    else:
        df["trial_order"] = df.groupby(["participant_uid", "group_name", "block_name"]).cumcount() + 1

    df["bin_index"] = ((df["trial_order"] - 1) // BIN_TRIALS) + 1

    return df


def load_all_trials(files: List[Path]) -> pd.DataFrame:
    dfs = [read_and_prepare_one_file(f) for f in files]
    return pd.concat(dfs, ignore_index=True)


# 2) FEEDBACK: regression för "learning"

def logistic(x: np.ndarray) -> np.ndarray:
    """Sigmoid/logistic-funktion."""
    x = np.clip(x, -50, 50)  # numerisk stabilitet
    return 1.0 / (1.0 + np.exp(-x))


def fit_learning_logistic_regression(x: np.ndarray, y: np.ndarray,
                                     max_iter: int = 60, tol: float = 1e-7) -> Dict[str, float]:
    """
    Vi passar en logistisk regression:
        logit(P(correct)) = b0 + b1*x
    b0 = intercept (startnivå)
    b1 = slope (hur mycket prestationen ändras med tid)

    Där:
      - x = trial-nummer inom blocket (1..60)
      - y = correct (0/1)

    Iterationen sker i "for iteration in range(max_iter)" (IRLS/Newton).
    """
    # ---- Steg 1: gör om till numpy och rensa NaN ----
    x = np.asarray(x, dtype=float).reshape(-1)
    y = np.asarray(y, dtype=float).reshape(-1)

    keep = np.isfinite(x) & np.isfinite(y)
    x, y = x[keep], y[keep]

    # Om alla svar är 0 eller alla är 1 går lutningen inte att estimera stabilt
    if len(y) < 2 or np.nanmean(y) in (0.0, 1.0):
        return {"b0": np.nan, "b1": np.nan}

    # ---- Steg 2: bygg designmatris X = [1, x] ----
    X = np.column_stack([np.ones_like(x), x])  # kolumn 1 = intercept, kolumn 2 = trial-nummer

    # ---- Steg 3: initiera parametrar ----
    beta = np.zeros(2, dtype=float)  # Den innehåller just nuvarande gissning på: [b0, b1] 

    # ---- Steg 4: iterativ uppdatering (DETTA är processen) ----
    for iteration in range(max_iter):
        # 4a) nuvarande prediktion
        eta = X @ beta # eta = modellens linjära prediktor (log-odds): eta_i = b0 + b1*x_i
        p = logistic(eta)              # sannolikhet att trial är correct

        # 4b) vikter (hur "informativ" varje datapunkt är)
        W = p * (1.0 - p) # är hur mycket information trial i ger regressionen. Om p ≈ 0 eller 1, W är liten, datapunkten ger mindre info
        W = np.clip(W, 1e-9, None) # undvik noll-vikter som kan krascha matrisoperationer

        # 4c) Newton/IRLS-matriser
        # gradient g = X^T (y - p)
        g = X.T @ (y - p) #om modellen underskattar sannolikheten jämfört med y, justera beta uppåt

        # Hessian H = X^T W X
        XtW = X.T * W # Vikten W multipliceras med varje rad i X^T, vilket ger en viktad designmatris 
        H = XtW @ X # Det är en 2×2-matris som beskriver “kurvaturen” i problemet.

        # 4d) lös delta = H^{-1} g
        try:
            delta = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return {"b0": np.nan, "b1": np.nan}


        # 4e) uppdaterar b0 och b1 
        beta = beta + delta

        # Om uppdateringen är pytteliten betyder det att du “konvergerat”
        if np.max(np.abs(delta)) < tol: 
            break

    b0, b1 = float(beta[0]), float(beta[1])

    return {"b0": b0, "b1": b1}


def write_feedback_tables(feedback_trials: pd.DataFrame, out_tables: Path) -> None:
    """
    Skapar tre tabeller:
      1) participant_block_metrics.csv (accuracy, rt per person+block)
      2) bin_metrics.csv (accuracy per bin, för plots)
      3) learning_metrics.csv (logistic regression b0/b1 per person+block)
    + tests_summary.csv (H1/H2)
    """

    # Vi använder raden där trial_in_block == 1 för att hitta startpunkten för varje block.
    id_cols = ["participant_uid"]
    if "session" in feedback_trials.columns:
        id_cols.append("session")

    starts = (feedback_trials[feedback_trials["trial_in_block"] == 1]
              .groupby(id_cols + ["block_name"])["_row_in_file"]
              .min()
              .reset_index()
              .rename(columns={"_row_in_file": "block_start_row"}))

    # ranka block-start inom varje participant(+session+file): tidigaste = 1, nästa = 2
    starts["block_position"] = (starts.groupby(id_cols)["block_start_row"]
                                .rank(method="dense")
                                .astype(int))

    # lägg in block_position på varje trial
    feedback_trials = feedback_trials.merge(
        starts[id_cols + ["block_name", "block_position"]],
        on=id_cols + ["block_name"],
        how="left"
    )


    # 1) Nivå per deltagare+block
    pb = (feedback_trials.groupby(["participant_uid", "block_name", "block_position"])
        .agg(participant=("participant","first"),
            n_trials=("correct", "size"),
            accuracy=("correct", "mean"),
            rt_mean=("rt", "mean"))
        .reset_index())
    pb.to_csv(out_tables / "participant_block_metrics.csv", index=False)

    # 2) Bins för learning curve-plot
    bins = (feedback_trials.groupby(["participant_uid", "block_name", "block_position", "bin_index"])
            .agg(participant=("participant","first"),
                n_trials=("correct", "size"),
                accuracy=("correct", "mean"),
                rt_mean=("rt", "mean"))
            .reset_index())
    bins.to_csv(out_tables / "bin_metrics.csv", index=False)


    # 3) Learning via regression per deltagare+block (H1)
    rows = []
    for (puid, block), tdf in feedback_trials.groupby(["participant_uid", "block_name"]):
        tdf = tdf.sort_values("trial_order")

        y = pd.to_numeric(tdf["correct"], errors="coerce").values

        # x = trial-nummer 1..NUM_TRIALS_PER_BLOCK
        x = pd.to_numeric(tdf["trial_order"], errors="coerce").values.astype(float)
        x = np.clip(x, 1, NUM_TRIALS_PER_BLOCK)

        reg = fit_learning_logistic_regression(x, y)

        rows.append({
            "participant_uid": puid,
            "participant": int(pd.to_numeric(tdf["participant"].iloc[0], errors="coerce")) if "participant" in tdf.columns and pd.notna(pd.to_numeric(tdf["participant"].iloc[0], errors="coerce")) else np.nan,
            "block_name": block,
            "block_position": int(tdf["block_position"].iloc[0]),
            "logit_intercept_b0": reg["b0"],
            "logit_slope_b1": reg["b1"],
        })



    learn = pd.DataFrame(rows)
    learn.to_csv(out_tables / "learning_metrics.csv", index=False)

    # 4) Hypotes-tester (paired, inom deltagare)
    tests = []

    def paired_test_from_wide(wide: pd.DataFrame, col_a: str, col_b: str, label: str) -> None:
        if {col_a, col_b}.issubset(wide.columns) and len(wide.dropna()) >= 2:
            a = wide[col_a].astype(float)
            b = wide[col_b].astype(float)
            paired = pd.concat([a, b], axis=1).dropna()
            t, p = ttest_rel(paired[col_a], paired[col_b])
            tests.append({
                "test": label,
                "n": len(paired),
                "mean_diff": float((paired[col_a] - paired[col_b]).mean()),
                "t": float(t),
                "p": float(p),
            })

    wide_acc = pb.pivot_table(index="participant_uid", columns="block_name", values="accuracy", aggfunc="mean")
    paired_test_from_wide(wide_acc, "Feedback_ON", "Feedback_OFF", "H2: mean accuracy (ON - OFF)")

    wide_b1 = learn.pivot_table(index="participant_uid", columns="block_name", values="logit_slope_b1", aggfunc="mean")
    paired_test_from_wide(wide_b1, "Feedback_ON", "Feedback_OFF", "H1: learning slope b1 (ON - OFF)")

    wide_pos = learn.pivot_table(index="participant_uid", columns="block_position", values="logit_slope_b1", aggfunc="mean")

    if {1, 2}.issubset(wide_pos.columns) and len(wide_pos.dropna()) >= 2:
        paired = wide_pos[[1, 2]].dropna()
        t, p = ttest_rel(paired[2], paired[1])
        tests.append({
            "test": "Order effect: slope b1 (position2 - position1)",
            "n": len(paired),
            "mean_diff": float((paired[2] - paired[1]).mean()),
            "t": float(t),
            "p": float(p),
        })



    pd.DataFrame(tests).to_csv(out_tables / "tests_summary.csv", index=False)




# 3) DELAY: bara accuracy + RT 

def write_delay_tables(delay_trials: pd.DataFrame, out_tables: Path) -> None:
    pb = (delay_trials.groupby(["participant_uid", "block_name"])
          .agg(n_trials=("correct", "size"),
               accuracy=("correct", "mean"),
               rt_mean=("rt", "mean"))
          .reset_index())
    pb.to_csv(out_tables / "participant_block_metrics.csv", index=False)

    bins = (delay_trials.groupby(["participant_uid", "block_name", "bin_index"])
            .agg(n_trials=("correct", "size"),
                 accuracy=("correct", "mean"),
                 rt_mean=("rt", "mean"))
            .reset_index())
    bins.to_csv(out_tables / "bin_metrics.csv", index=False)



# 4) PRIORS: SDT (d' + criterion c) + yes-rate

def z_from_rate(p: float) -> float:
    return float(norm.ppf(np.clip(p, 1e-6, 1 - 1e-6)))


def sdt_dprime_and_c(hits: int, miss: int, fa: int, cr: int) -> Dict[str, float]:
    """
    Equal-variance SDT:
      d' = z(H) - z(FA)
      c  = -0.5 * ( z(H) + z(FA) )

    Loglinear correction (Hautus): (k+0.5)/(n+1)
    """
    signal_n = hits + miss
    noise_n = fa + cr
    if signal_n == 0 or noise_n == 0:
        return {"dprime": np.nan, "c": np.nan, "hit_rate": np.nan, "fa_rate": np.nan}

    hit_rate = (hits + 0.5) / (signal_n + 1.0)
    fa_rate = (fa + 0.5) / (noise_n + 1.0)

    dprime = z_from_rate(hit_rate) - z_from_rate(fa_rate)
    c = -0.5 * (z_from_rate(hit_rate) + z_from_rate(fa_rate))

    return {"dprime": float(dprime), "c": float(c), "hit_rate": float(hit_rate), "fa_rate": float(fa_rate)}


def write_priors_tables(prior_trials: pd.DataFrame, out_tables: Path) -> None:
    rows = []

    for (puid, block), bdf in prior_trials.groupby(["participant_uid", "block_name"]):
        yes_rate = float(pd.to_numeric(bdf["resp_yes"], errors="coerce").mean()) if "resp_yes" in bdf.columns else np.nan
        instructed_prior = float(pd.to_numeric(bdf["instructed_prior"], errors="coerce").mean()) if "instructed_prior" in bdf.columns else np.nan

        dp = np.nan
        c = np.nan
        hit_rate = np.nan
        fa_rate = np.nan

        if {"present", "resp_yes"}.issubset(bdf.columns):
            hits = int(((bdf.present == 1) & (bdf.resp_yes == 1)).sum())
            miss = int(((bdf.present == 1) & (bdf.resp_yes == 0)).sum())
            fa = int(((bdf.present == 0) & (bdf.resp_yes == 1)).sum())
            cr = int(((bdf.present == 0) & (bdf.resp_yes == 0)).sum())

            sdt = sdt_dprime_and_c(hits, miss, fa, cr)
            dp, c, hit_rate, fa_rate = sdt["dprime"], sdt["c"], sdt["hit_rate"], sdt["fa_rate"]

        rows.append({
            "participant_uid": puid,
            "participant": int(pd.to_numeric(bdf["participant"].iloc[0], errors="coerce")) if "participant" in bdf.columns and pd.notna(pd.to_numeric(bdf["participant"].iloc[0], errors="coerce")) else np.nan,
            "block_name": block,
            "n_trials": int(len(bdf)),
            "instructed_prior": instructed_prior,
            "yes_rate": yes_rate,
            "dprime": dp,
            "c": c,
            "hit_rate": hit_rate,
            "fa_rate": fa_rate,
        })

    pb = pd.DataFrame(rows)
    pb.to_csv(out_tables / "participant_block_metrics.csv", index=False)

    # Bin metrics (för plots): yes-rate + c över tid
    bin_rows = []
    for (puid, block, bin_idx), bdf in prior_trials.groupby(["participant_uid", "block_name", "bin_index"]):
        yes_rate = float(pd.to_numeric(bdf["resp_yes"], errors="coerce").mean()) if "resp_yes" in bdf.columns else np.nan

        c = np.nan
        if {"present", "resp_yes"}.issubset(bdf.columns):
            hits = int(((bdf.present == 1) & (bdf.resp_yes == 1)).sum())
            miss = int(((bdf.present == 1) & (bdf.resp_yes == 0)).sum())
            fa = int(((bdf.present == 0) & (bdf.resp_yes == 1)).sum())
            cr = int(((bdf.present == 0) & (bdf.resp_yes == 0)).sum())
            c = sdt_dprime_and_c(hits, miss, fa, cr)["c"]

        bin_rows.append({
            "participant_uid": puid,
            "participant": int(pd.to_numeric(bdf["participant"].iloc[0], errors="coerce")) if "participant" in bdf.columns and pd.notna(pd.to_numeric(bdf["participant"].iloc[0], errors="coerce")) else np.nan,
            "block_name": block,
            "bin_index": int(bin_idx),
            "n_trials": int(len(bdf)),
            "yes_rate": yes_rate,
            "c": c,
        })

    pd.DataFrame(bin_rows).to_csv(out_tables / "bin_metrics.csv", index=False)



def main():
    files = list_csv_files()
    if not files:
        raise FileNotFoundError(f"Inga CSV-filer hittades i {DATA_DIR.resolve()} eller current folder.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    trials = load_all_trials(files)
    trials.to_csv(OUT_DIR / "all_trials_clean.csv", index=False)

    for group_name, gdf in trials.groupby("group_name"):
        group_dir = OUT_DIR / str(group_name)
        tables_dir = group_dir / "tables"
        tables_dir.mkdir(parents=True, exist_ok=True)

        if group_name == "feedback":
            write_feedback_tables(gdf, tables_dir)
        elif group_name == "delay":
            write_delay_tables(gdf, tables_dir)
        elif group_name == "priors":
            write_priors_tables(gdf, tables_dir)

        print(f"[OK] {group_name}: wrote -> {tables_dir}")

    print("Done. Run visual.py next.")


if __name__ == "__main__":
    main()
