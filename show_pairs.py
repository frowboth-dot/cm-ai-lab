"""Print each possible-duplicate pair side by side, full rows, marking fields that differ."""
import pandas as pd

# Load the full log (as text) and the pairs found earlier.
log = pd.read_csv("rfi_log.csv", dtype=str).fillna("")
pairs = pd.read_csv("outputs/possible_duplicate_questions.csv")
log = log.set_index("rfi_id")

lines = []
for n, p in enumerate(pairs.itertuples(), 1):
    a, b = log.loc[p.rfi_a], log.loc[p.rfi_b]
    lines.append(f"PAIR {n}: {p.rfi_a} vs {p.rfi_b}  ({p.days_apart} days apart)")
    lines.append(f"{'field':<22}{p.rfi_a:<36}{p.rfi_b:<36}")
    for col in log.columns:
        # '*' marks a field where the two RFIs differ.
        flag = "*" if a[col] != b[col] else " "
        lines.append(f"{flag} {col:<20}{a[col][:34]:<36}{b[col][:34]:<36}")
    lines.append("")

text = "\n".join(lines)
print(text)
open("outputs/duplicate_pairs_side_by_side.txt", "w").write(text)
