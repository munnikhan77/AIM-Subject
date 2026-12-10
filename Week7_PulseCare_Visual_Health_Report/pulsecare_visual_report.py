"""
PulseCare Health Systems - Visual Health Report
===============================================
Lesson 7 Individual Assignment
Course : AIM 401 Python Programming for Data Science
Student: Munni Khan

What this script does
---------------------
Step 0  Load the 60,000 wearable-sensor records and run the same quality
        checks as Lesson 6 (missing values, duplicate patients).
Task 1  Risk distributions: histograms with a KDE curve for heart rate,
        SpO2, body temperature and systolic blood pressure, each with its
        clinical cut-off drawn as a dashed line.
Task 2  Disease-specific patterns: patients per Predicted Disease
        (count plot) and the ABNORMAL rate of every device alert in each
        disease group (heat map).
Task 3  Variance across diseases: box plot of systolic blood pressure by
        Predicted Disease, with the points beyond the whiskers found with
        the 1.5 x IQR rule and highlighted in a second colour.
Task 4  Alert-encoded scatter plot of systolic vs diastolic pressure
        (hue = Blood Pressure Alert) and a grouped bar plot of the
        average heart rate per disease (hue = Heart Rate Alert).

Every chart is saved as a PNG in the outputs/ folder.

Run it from the project folder:
    python pulsecare_visual_report.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw straight to files, no window is needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------------------
# Configuration
# Paths, column names, thresholds and colours live in one place, so a change
# (for example a new blood pressure cut-off) is a one-line edit.
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "Synthetic_patient-HealthCare-Monitoring_dataset.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

COL_PATIENT = "Patient Number"
COL_HEART_RATE = "Heart Rate (bpm)"
COL_SPO2 = "SpO2 Level (%)"
COL_SYSTOLIC = "Systolic Blood Pressure (mmHg)"
COL_DIASTOLIC = "Diastolic Blood Pressure (mmHg)"
COL_TEMP = "Body Temperature (°C)"
COL_DISEASE = "Predicted Disease"
COL_HR_ALERT = "Heart Rate Alert"
COL_SPO2_ALERT = "SpO2 Level Alert"
COL_BP_ALERT = "Blood Pressure Alert"
COL_TEMP_ALERT = "Temperature Alert"

# Clinical cut-offs drawn on the charts
HR_HIGH = 100          # resting heart rate above 100 bpm = tachycardia
SPO2_LOW = 90          # oxygen saturation below 90 % is dangerously low
FEVER = 37.5           # body temperature above 37.5 °C = fever
SYSTOLIC_HIGH = 140    # stage 2 hypertension starts at 140 mmHg
DIASTOLIC_HIGH = 90    # stage 2 hypertension starts at 90 mmHg

# The same order is used on every chart, so a disease never moves around
DISEASE_ORDER = ["Healthy", "Asthma", "Diabetes Mellitus", "Hypertension", "Heart Disease"]
ALERT_ORDER = ["NORMAL", "ABNORMAL"]

# Colour-blind-safe pair: blue = NORMAL, orange = ABNORMAL / outlier
BLUE = "#257de0"
ORANGE = "#f47230"
ALERT_PALETTE = {"NORMAL": BLUE, "ABNORMAL": ORANGE}
TEXT_GREY = "#666666"


def print_header(title):
    """Print a section banner so the console output is easy to follow."""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def set_style():
    """One shared look for every chart: white grid, readable fonts."""
    sns.set_theme(style="whitegrid", context="notebook", font_scale=1.0)
    plt.rcParams.update({
        "axes.titleweight": "bold",
        "axes.edgecolor": "#bbbbbb",
        "grid.color": "#e6e6e6",
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
    })


def save(fig, name, output_dir=OUTPUT_DIR):
    """Save a figure into outputs/ and close it to free memory."""
    output_dir.mkdir(exist_ok=True)
    path = output_dir / name
    fig.savefig(path)
    plt.close(fig)
    print(f"Chart saved: {path.relative_to(BASE_DIR)}")


# ---------------------------------------------------------------------------
# Step 0: load and check the data
# ---------------------------------------------------------------------------
def load_data(path=DATA_PATH):
    """Read the CSV, stopping with a clear message if it is missing."""
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return pd.read_csv(path)


def check_quality(df):
    """Confirm the cleaning work from Lesson 6 still holds before plotting."""
    print_header("STEP 0: DATA CHECK")
    cleaned = df.replace(r"^\s*$", np.nan, regex=True)  # blank text -> NaN
    print(f"Rows x columns           : {df.shape[0]:,} x {df.shape[1]}")
    print(f"Missing or blank cells   : {int(cleaned.isnull().sum().sum())}")
    print(f"Duplicate patient numbers: {int(df[COL_PATIENT].duplicated().sum())}")
    vitals = [COL_HEART_RATE, COL_SPO2, COL_SYSTOLIC, COL_DIASTOLIC, COL_TEMP]
    print("\nSummary statistics of the vital signs:")
    print(df[vitals].describe().round(2).T.to_string())


# ---------------------------------------------------------------------------
# Task 1: risk distributions
# ---------------------------------------------------------------------------
def plot_risk_distributions(df):
    """Histogram + KDE for four vitals, each with its clinical cut-off line."""
    print_header("TASK 1: RISK DISTRIBUTIONS")
    panels = [
        (COL_HEART_RATE, HR_HIGH, "above", f"> {HR_HIGH} bpm"),
        (COL_SPO2, SPO2_LOW, "below", f"< {SPO2_LOW} %"),
        (COL_TEMP, FEVER, "above", f"> {FEVER} °C"),
        (COL_SYSTOLIC, SYSTOLIC_HIGH, "above", f">= {SYSTOLIC_HIGH} mmHg"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, (col, cut, side, label) in zip(axes.flat, panels):
        sns.histplot(data=df, x=col, bins=30, kde=True, color=BLUE,
                     edgecolor="white", linewidth=0.5, ax=ax)
        ax.axvline(cut, color=ORANGE, linestyle="--", linewidth=2)
        if side == "below":
            share = (df[col] < cut).mean()
        elif col == COL_SYSTOLIC:
            share = (df[col] >= cut).mean()
        else:
            share = (df[col] > cut).mean()
        ax.text(0.98, 0.95, f"{label}: {share:.1%}", transform=ax.transAxes,
                ha="right", va="top", fontsize=10,
                bbox=dict(boxstyle="round", facecolor="white", edgecolor="#cccccc"))
        ax.set_title(col)
        ax.set_ylabel("Patients")
        print(f"{col:<32} mean {df[col].mean():7.2f}  skew {df[col].skew():5.2f}  "
              f"share past cut-off {share:.1%}")
    fig.suptitle("Distribution of four vital signs (dashed line = clinical cut-off)",
                 fontsize=14, fontweight="bold")
    fig.tight_layout()
    save(fig, "task1_risk_distributions.png")


# ---------------------------------------------------------------------------
# Task 2: disease-specific patterns
# ---------------------------------------------------------------------------
def abnormal_rates(df):
    """Percentage of ABNORMAL readings for each alert column in each disease."""
    alerts = [COL_HR_ALERT, COL_SPO2_ALERT, COL_BP_ALERT, COL_TEMP_ALERT]
    rates = (df[alerts].eq("ABNORMAL")
             .groupby(df[COL_DISEASE]).mean()
             .mul(100).round(1)
             .reindex(DISEASE_ORDER))
    rates.columns = [c.replace(" Alert", "") for c in rates.columns]
    return rates


def plot_disease_patterns(df):
    """Count plot of patients per disease and a heat map of ABNORMAL rates."""
    print_header("TASK 2: DISEASE-SPECIFIC PATTERNS")
    rates = abnormal_rates(df)
    print("Patients per disease:")
    print(df[COL_DISEASE].value_counts().reindex(DISEASE_ORDER).to_string())
    print("\nABNORMAL alert rate (%) per disease:")
    print(rates.to_string())

    fig, axes = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={"width_ratios": [1, 1.25]})
    sns.countplot(data=df, y=COL_DISEASE, order=DISEASE_ORDER, color=BLUE, ax=axes[0])
    for bar in axes[0].patches:
        axes[0].text(bar.get_width() + 150, bar.get_y() + bar.get_height() / 2,
                     f"{int(bar.get_width()):,}", va="center", fontsize=10)
    axes[0].set_xlim(0, 14500)
    axes[0].set_title("Patients per Predicted Disease")
    axes[0].set_xlabel("Patients")
    axes[0].set_ylabel("")

    sns.heatmap(rates, annot=True, fmt=".1f", cmap="Blues", vmin=0, vmax=100,
                linewidths=2, linecolor="white",
                cbar_kws={"label": "% of patients flagged ABNORMAL"}, ax=axes[1])
    axes[1].set_title("ABNORMAL alert rate (%) by disease")
    axes[1].set_ylabel("")
    axes[1].set_xlabel("Device alert")
    fig.tight_layout()
    save(fig, "task2_disease_patterns.png")
    return rates


# ---------------------------------------------------------------------------
# Task 3: variance across diseases (box plot + outliers)
# ---------------------------------------------------------------------------
def find_outliers(df, value_col=COL_SYSTOLIC, group_col=COL_DISEASE):
    """
    Apply the 1.5 x IQR rule inside each disease group.
    Returns the whisker limits per group and the outlier rows.
    These are the same limits seaborn uses to draw the whiskers.
    """
    q = df.groupby(group_col)[value_col].quantile([0.25, 0.75]).unstack()
    q.columns = ["Q1", "Q3"]
    q["IQR"] = q["Q3"] - q["Q1"]
    q["Lower fence"] = q["Q1"] - 1.5 * q["IQR"]
    q["Upper fence"] = q["Q3"] + 1.5 * q["IQR"]

    limits = df[[group_col]].join(q[["Lower fence", "Upper fence"]], on=group_col)
    is_outlier = (df[value_col] < limits["Lower fence"]) | (df[value_col] > limits["Upper fence"])
    outliers = df[is_outlier]
    q["Outliers"] = outliers[group_col].value_counts().reindex(q.index, fill_value=0)
    return q.reindex(DISEASE_ORDER), outliers


def plot_systolic_boxplot(df):
    """sns.boxplot of systolic pressure by disease, outliers highlighted."""
    print_header("TASK 3: SYSTOLIC BLOOD PRESSURE BY DISEASE")
    fences, outliers = find_outliers(df)
    print(fences.to_string())
    print(f"\nTotal outliers beyond the whiskers: {len(outliers):,}")
    print("Device Blood Pressure Alert for the outliers:")
    print(outliers[COL_BP_ALERT].value_counts().to_string())

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.boxplot(data=df, x=COL_DISEASE, y=COL_SYSTOLIC, order=DISEASE_ORDER,
                color="#cfe2f8", linecolor="#1b4f8a", linewidth=1.3, width=0.55,
                showfliers=False, ax=ax)   # fliers are re-drawn below in orange
    sns.stripplot(data=outliers, x=COL_DISEASE, y=COL_SYSTOLIC, order=DISEASE_ORDER,
                  color=ORANGE, edgecolor="white", linewidth=0.6, size=7,
                  jitter=0.12, ax=ax, label="Outlier (beyond 1.5 x IQR)")
    ax.axhline(SYSTOLIC_HIGH, color=TEXT_GREY, linestyle="--", linewidth=1.2)
    ax.text(-0.45, SYSTOLIC_HIGH + 2, f"{SYSTOLIC_HIGH} mmHg", ha="left",
            color=TEXT_GREY, fontsize=9)
    for i, disease in enumerate(DISEASE_ORDER):
        n = int(fences.loc[disease, "Outliers"])
        ax.text(i, 207, f"{n} outlier{'s' if n != 1 else ''}", ha="center", fontsize=10)
    ax.set_ylim(80, 215)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[:1], labels[:1], loc="lower right")
    ax.set_title("Systolic blood pressure by Predicted Disease")
    ax.set_xlabel("")
    save(fig, "task3_systolic_boxplot.png")
    return fences, outliers


# ---------------------------------------------------------------------------
# Task 4: alert-encoded scatter plot and grouped bar plot
# ---------------------------------------------------------------------------
def plot_bp_scatter(df):
    """Systolic vs diastolic pressure, coloured by Blood Pressure Alert."""
    print_header("TASK 4A: SYSTOLIC VS DIASTOLIC, COLOURED BY ALERT")
    print(df.groupby(COL_BP_ALERT)[[COL_SYSTOLIC, COL_DIASTOLIC]]
            .agg(["min", "max", "mean"]).round(1).to_string())
    r = df[COL_SYSTOLIC].corr(df[COL_DIASTOLIC])
    pairs = len(df[[COL_SYSTOLIC, COL_DIASTOLIC]].drop_duplicates())
    print(f"\nPearson r (systolic, diastolic): {r:.3f}")
    print(f"Distinct (systolic, diastolic) pairs: {pairs:,} out of {len(df):,} rows")

    fig, ax = plt.subplots(figsize=(10, 7))
    sns.scatterplot(data=df, x=COL_SYSTOLIC, y=COL_DIASTOLIC, hue=COL_BP_ALERT,
                    hue_order=ALERT_ORDER, palette=ALERT_PALETTE,
                    alpha=0.35, s=18, edgecolor="none", ax=ax)
    ax.axvline(SYSTOLIC_HIGH, color=TEXT_GREY, linestyle="--", linewidth=1.2)
    ax.axhline(DIASTOLIC_HIGH, color=TEXT_GREY, linestyle="--", linewidth=1.2)
    label_box = dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none")
    ax.text(SYSTOLIC_HIGH + 1, 46, f"{SYSTOLIC_HIGH} mmHg", color=TEXT_GREY,
            fontsize=9, bbox=label_box)
    ax.text(201, DIASTOLIC_HIGH + 1, f"{DIASTOLIC_HIGH} mmHg", color=TEXT_GREY,
            fontsize=9, ha="right", va="bottom", bbox=label_box)
    ax.set_title(f"Systolic vs diastolic blood pressure (r = {r:.2f})")
    leg = ax.legend(title=COL_BP_ALERT, loc="upper left", markerscale=1.8)
    for handle in leg.legend_handles:
        handle.set_alpha(1)
    save(fig, "task4a_bp_scatter.png")


def plot_heart_rate_bars(df):
    """sns.barplot: mean heart rate per disease, split by Heart Rate Alert."""
    print_header("TASK 4B: AVERAGE HEART RATE BY DISEASE AND ALERT")
    table = (df.groupby([COL_DISEASE, COL_HR_ALERT])[COL_HEART_RATE]
               .agg(["mean", "count"]).round(2)
               .reindex(DISEASE_ORDER, level=0))
    print(table.to_string())

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(data=df, x=COL_DISEASE, y=COL_HEART_RATE, hue=COL_HR_ALERT,
                order=DISEASE_ORDER, hue_order=ALERT_ORDER, palette=ALERT_PALETTE,
                errorbar=("ci", 95), capsize=0.08, err_kws={"linewidth": 1.2},
                edgecolor="white", linewidth=2, ax=ax)
    ax.axhline(HR_HIGH, color=TEXT_GREY, linestyle="--", linewidth=1.2, zorder=0)
    for container in ax.containers:   # value written inside the top of each bar
        ax.bar_label(container, fmt="%.1f", label_type="edge", padding=-18,
                     color="white", fontsize=10, fontweight="bold")
    ax.text(-0.45, HR_HIGH + 1.5, f"{HR_HIGH} bpm", color=TEXT_GREY, fontsize=9)
    ax.text(0.2, 4, "no ABNORMAL readings", ha="center", va="bottom",
            rotation=90, color=TEXT_GREY, fontsize=9)

    # The Hypertension ABNORMAL bar mixes slow and fast hearts, so split it
    hyper = df[(df[COL_DISEASE] == "Hypertension") & (df[COL_HR_ALERT] == "ABNORMAL")]
    slow = hyper[hyper[COL_HEART_RATE] < 60][COL_HEART_RATE]
    fast = hyper[hyper[COL_HEART_RATE] > HR_HIGH][COL_HEART_RATE]
    print(f"\nHypertension ABNORMAL: {len(slow):,} below 60 bpm (mean {slow.mean():.1f}), "
          f"{len(fast):,} above {HR_HIGH} bpm (mean {fast.mean():.1f})")
    ax.set_ylim(0, 140)
    ax.set_ylabel("Average Heart Rate (bpm)")
    ax.set_xlabel("")
    ax.set_title("Average heart rate by Predicted Disease and Heart Rate Alert")
    ax.legend(title=COL_HR_ALERT, loc="upper left")
    save(fig, "task4b_heart_rate_barplot.png")
    return table


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
def main():
    """Run every step in order."""
    set_style()
    df = load_data()
    check_quality(df)              # Step 0
    plot_risk_distributions(df)    # Task 1
    plot_disease_patterns(df)      # Task 2
    plot_systolic_boxplot(df)      # Task 3
    plot_bp_scatter(df)            # Task 4a
    plot_heart_rate_bars(df)       # Task 4b
    print("\nVisual health report finished. All charts are in outputs/.")


if __name__ == "__main__":
    main()
