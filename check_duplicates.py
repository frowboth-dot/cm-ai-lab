"""Check rfi_log.csv for three kinds of duplicates. Read-only: never edits the CSV."""
import pandas as pd

# Step 1: load the log. dtype=str keeps every value as plain text so nothing gets altered.
df = pd.read_csv("rfi_log.csv", dtype=str)
print(f"Rows loaded: {len(df)}\n")

# Step 2 (check 1): RFI numbers that appear more than once.
# keep=False marks ALL rows that share a number, not just the later ones.
dup_ids = df[df.duplicated(subset="rfi_id", keep=False)].sort_values("rfi_id")
print(f"CHECK 1 - repeated RFI numbers: {dup_ids['rfi_id'].nunique()} numbers, {len(dup_ids)} rows")
print(dup_ids.to_string(index=False), "\n")
dup_ids.to_csv("outputs/duplicate_rfi_numbers.csv", index=False)

# Step 3 (check 2): rows identical in every column.
exact = df[df.duplicated(keep=False)].sort_values("rfi_id")
print(f"CHECK 2 - exact copy rows: {len(exact)} rows")
print(exact.to_string(index=False), "\n")
exact.to_csv("outputs/exact_duplicate_rows.csv", index=False)

# Step 4 (check 3): same subject within 14 calendar days.
# Make a cleaned subject (lowercase, trimmed, single spaces) so tiny typing differences don't hide a match.
work = df.copy()
work["date_submitted"] = pd.to_datetime(work["date_submitted"])
work["subject_clean"] = work["subject"].str.lower().str.strip().str.replace(r"\s+", " ", regex=True)
# Drop exact-copy rows first so check 2 findings aren't counted again as "similar questions".
work = work.drop_duplicates().sort_values(["subject_clean", "date_submitted"])

pairs = []
for subj, grp in work.groupby("subject_clean"):
    rows = grp.to_dict("records")
    # Compare every pair of RFIs that share this subject.
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            gap = (rows[j]["date_submitted"] - rows[i]["date_submitted"]).days
            if gap <= 14:
                pairs.append({
                    "subject": rows[i]["subject"], "days_apart": gap,
                    "rfi_a": rows[i]["rfi_id"], "date_a": rows[i]["date_submitted"].date(),
                    "by_a": rows[i]["submitted_by"], "status_a": rows[i]["status"],
                    "rfi_b": rows[j]["rfi_id"], "date_b": rows[j]["date_submitted"].date(),
                    "by_b": rows[j]["submitted_by"], "status_b": rows[j]["status"],
                })
res = pd.DataFrame(pairs)
print(f"CHECK 3 - same subject within 14 days: {len(res)} pairs")
if len(res):
    print(res.to_string(index=False))
    res.to_csv("outputs/possible_duplicate_questions.csv", index=False)
