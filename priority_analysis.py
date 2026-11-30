"""Does priority speed up answers? Compare days to answer for High / Medium / Low.

Calendar days; Void RFIs left out; only Closed RFIs with an answer date are measured.
rfi_log.csv is only read, never changed.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # draw to a file, no screen needed
import matplotlib.pyplot as plt

# Step 1: load the log with real dates, then leave Void RFIs out.
df = pd.read_csv("rfi_log.csv", parse_dates=["date_submitted", "date_required", "date_answered"])
df = df[df["status"] != "Void"].copy()

# Step 2: calendar days to answer, and whether the answer came by the due date.
df["days_to_answer"] = (df["date_answered"] - df["date_submitted"]).dt.days
df["on_time"] = df["date_answered"] <= df["date_required"]
# Only answered (Closed, with a date) RFIs can be measured.
a = df[(df["status"] == "Closed") & df["date_answered"].notna() & (df["days_to_answer"] >= 0)].copy()
print(f"RFIs measured: {len(a)}\n")

order = ["High", "Medium", "Low"]
a["priority"] = pd.Categorical(a["priority"], categories=order, ordered=True)

def summary(grouped):
    """Count, average, median, longest days and % answered by the due date."""
    t = grouped.agg(rfis=("days_to_answer", "count"),
                    average_days=("days_to_answer", "mean"),
                    median_days=("days_to_answer", "median"),
                    longest_days=("days_to_answer", "max"),
                    pct_on_time=("on_time", "mean"))
    t["average_days"] = t["average_days"].round(1)
    t["pct_on_time"] = (t["pct_on_time"] * 100).round(0)
    return t

# Step 3: the main table, by priority.
by_priority = summary(a.groupby("priority", observed=True))
print("By priority:\n", by_priority.to_string(), "\n")
by_priority.to_csv("outputs/days_to_answer_by_priority.csv")

# Step 4: priority split by who the RFI is assigned to (is the pattern the same for everyone?).
by_both = summary(a.groupby(["assigned_to", "priority"], observed=True))
print("By assigned_to and priority:\n", by_both.to_string(), "\n")
by_both.to_csv("outputs/days_to_answer_by_assigned_to_and_priority.csv")

# Step 5: does the assignee matter regardless of priority? Also MEP vs everyone else.
by_assignee = summary(a.groupby("assigned_to"))
a["mep"] = a["assigned_to"].map(lambda x: "MEP Engineer" if x == "MEP Engineer" else "All others")
mep_vs_rest = summary(a.groupby(["mep", "priority"], observed=True))
print("MEP Engineer vs all others, by priority:\n", mep_vs_rest.to_string(), "\n")
mep_vs_rest.to_csv("outputs/mep_vs_others_by_priority.csv")

# Step 6: how are priorities spread across assignees? (If High RFIs go to slower
# assignees, that can hide a real priority effect.)
mix = pd.crosstab(a["assigned_to"], a["priority"])[order]
print("RFI counts, assignee x priority:\n", mix.to_string(), "\n")

# Step 7: bar chart of average days by priority (one color, values on the bars).
fig, ax = plt.subplots(figsize=(6.5, 4.5))
bars = ax.bar(by_priority.index.astype(str), by_priority["average_days"], color="#2a6fb0", width=0.55)
ax.bar_label(bars, fmt="%.1f", padding=3)
for b, n in zip(bars, by_priority["rfis"]):
    ax.text(b.get_x() + b.get_width() / 2, 0.3, f"n = {n}", ha="center", color="white", fontsize=10)
ax.set_ylabel("Average calendar days to answer")
ax.set_ylim(0, by_priority["average_days"].max() * 1.18)
ax.set_title("Average days to answer an RFI, by priority\n(Closed RFIs only; Void excluded)", loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(True, color="#dddddd"); ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("outputs/avg_days_by_priority.png", dpi=150)
