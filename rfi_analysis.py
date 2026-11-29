"""RFI analysis for the Canyon View Medical Office Building (synthetic data).

Answers three questions from rfi_log.csv:
  1. How many calendar days do RFIs take to get answered (by discipline, by assigned_to)?
  2. Which Open RFIs are past due as of the export date?
  3. How many RFIs were submitted each month?

Choices: calendar days; Void RFIs are left out of every measure;
"past due" = status Open AND date_required is BEFORE the export date.
rfi_log.csv is only read, never changed.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # draw charts to files, no screen needed
import matplotlib.pyplot as plt

# The data export date from README.md. We use this, NOT today's date, for "as of" math.
AS_OF = pd.Timestamp("2026-10-30")

# ---- Step 1: load the log. Date columns become real dates so we can subtract them. ----
raw = pd.read_csv("rfi_log.csv", parse_dates=["date_submitted", "date_required", "date_answered"])
print(f"Rows in log: {len(raw)}")

# ---- Step 2: leave Void RFIs out of everything (withdrawn or duplicate). ----
df = raw[raw["status"] != "Void"].copy()
print(f"Void RFIs left out: {len(raw) - len(df)}  -> {len(df)} RFIs used\n")

# ---- Step 3: sanity checks. We only REPORT problems; we do not fix the data. ----
df["days_to_answer"] = (df["date_answered"] - df["date_submitted"]).dt.days  # calendar days
problems = {
    "Answered before submitted": df[df["days_to_answer"] < 0],
    "Closed but no answer date": df[(df["status"] == "Closed") & df["date_answered"].isna()],
    "Open but has an answer date": df[(df["status"] == "Open") & df["date_answered"].notna()],
}
for name, rows in problems.items():
    print(f"Check - {name}: {len(rows)}")
    if len(rows):
        print(rows[["rfi_id", "status", "date_submitted", "date_answered"]].to_string(index=False))
print()

# Only RFIs that are Closed, have an answer date, and a non-negative duration are measured.
answered = df[(df["status"] == "Closed") & df["date_answered"].notna() & (df["days_to_answer"] >= 0)]
print(f"RFIs used for answer-time measures: {len(answered)}\n")

# ---- Question 1: days to answer, by discipline and by assigned_to ----
def summarize(group_col):
    """Count, average, median and longest days to answer for each group."""
    t = answered.groupby(group_col)["days_to_answer"].agg(
        rfis="count", average_days="mean", median_days="median", longest_days="max")
    t["average_days"] = t["average_days"].round(1)
    return t.sort_values("average_days", ascending=False)

by_discipline = summarize("discipline")
by_assigned = summarize("assigned_to")
overall = answered["days_to_answer"]
print(f"Q1 overall: average {overall.mean():.1f} days, median {overall.median():.1f}, longest {overall.max()}")
print("\nQ1 by discipline:\n", by_discipline.to_string())
print("\nQ1 by assigned_to:\n", by_assigned.to_string())
by_discipline.to_csv("outputs/days_to_answer_by_discipline.csv")
by_assigned.to_csv("outputs/days_to_answer_by_assigned_to.csv")

# Bar chart of average days by discipline (one color, value labels on the bars).
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.bar(by_discipline.index, by_discipline["average_days"], color="#2a6fb0", width=0.6)
ax.bar_label(bars, fmt="%.1f", padding=3)
ax.set_ylabel("Average calendar days to answer")
ax.set_title("Average days to answer an RFI, by discipline\n(Closed RFIs only; Void excluded)", loc="left")
ax.spines[["top", "right"]].set_visible(False)  # quieter frame
ax.yaxis.grid(True, color="#dddddd"); ax.set_axisbelow(True)
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
fig.tight_layout()
fig.savefig("outputs/avg_days_by_discipline.png", dpi=150)
plt.close(fig)

# ---- Question 2: Open RFIs past due as of the export date ----
# Past due = still Open and the due date is strictly before the export date.
open_rfis = df[df["status"] == "Open"]
past_due = open_rfis[open_rfis["date_required"] < AS_OF].copy()
past_due["days_past_due"] = (AS_OF - past_due["date_required"]).dt.days
past_due = past_due.sort_values("days_past_due", ascending=False)
cols = ["rfi_id", "subject", "discipline", "assigned_to", "priority", "date_submitted",
        "date_required", "days_past_due"]
print(f"\nQ2: {len(open_rfis)} Open RFIs; {len(past_due)} are past due as of {AS_OF.date()}")
print(past_due[cols].to_string(index=False))
print("\nQ2 past-due count by assigned_to:\n", past_due["assigned_to"].value_counts().to_string())
past_due[cols].to_csv("outputs/past_due_open_rfis.csv", index=False)

# ---- Question 3: RFIs submitted per month (Void left out) ----
monthly = df.groupby(df["date_submitted"].dt.to_period("M")).size()
full = pd.period_range(monthly.index.min(), monthly.index.max(), freq="M")
monthly = monthly.reindex(full, fill_value=0)  # show months with zero RFIs too
monthly.index = monthly.index.astype(str)
monthly = monthly.rename("rfis_submitted").rename_axis("month")
print("\nQ3 RFIs submitted per month:\n", monthly.to_string())
print(f"Total: {monthly.sum()}")
monthly.to_csv("outputs/rfis_per_month.csv")
