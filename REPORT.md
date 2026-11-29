# RFI Analysis: Canyon View Medical Office Building

*Synthetic teaching data. Data export date: **2026-10-30** (used for all "as of" math).*

**Method in brief:** durations are **calendar days**. **Void RFIs (12) are left out of every measure**, leaving 238 RFIs. Answer times use the 221 Closed RFIs. "Past due" means an **Open** RFI whose required date is **before** 2026-10-30. The script is `rfi_analysis.py`; the tables are in `outputs/`.

## 1. How long do RFIs take to get answered?

Across all 221 answered RFIs, the **average is 8.4 days** and the **median is 6 days** (half were answered in 6 days or less). The longest took 42 days.

![Average days to answer by discipline](outputs/avg_days_by_discipline.png)

- **Slowest disciplines:** Fire Protection (11.3 days) and Mechanical (10.7). **Fastest:** Structural (5.2) and Civil (6.6).
- **By who must answer** (`outputs/days_to_answer_by_assigned_to.csv`): the Owner is slowest at 17.2 days on average, but that is only 8 RFIs, so treat it cautiously. The MEP Engineer averages 10.2 days on 93 RFIs, the Architect 7.0, the Civil Engineer 6.6, and the Structural Engineer 5.0.
- The MEP Engineer answers the Fire Protection, Mechanical, Electrical and Plumbing RFIs, which are the four slowest disciplines on the chart.

## 2. Which open RFIs are past due?

Of 17 Open RFIs, **13 are past due** as of 2026-10-30 (`outputs/past_due_open_rfis.csv`).

- **12 of the 13 are assigned to the MEP Engineer.** The other is an Architect RFI (RFI-248, High priority, due 10/29).
- The oldest is **RFI-079** (light fixture type, Room 213), **211 days** past due. Eight others are 100 to 190 days past due, including RFI-124 (fire riser room clearance, 163 days).
- Two RFIs (RFI-243 and RFI-248) are only 1 day past due.

## 3. How many RFIs were submitted each month?

(`outputs/rfis_per_month.csv`, Void left out.)

| Month | RFIs | Month | RFIs |
|---|---|---|---|
| 2025-11 | 5 | 2026-06 | 24 |
| 2025-12 | 17 | 2026-07 | 19 |
| 2026-01 | 18 | 2026-08 | 25 |
| 2026-02 | 13 | 2026-09 | 18 |
| 2026-03 | 24 | 2026-10 | 19 |
| 2026-04 | 24 | | |
| 2026-05 | **32** (peak) | **Total** | **238** |

November 2025 is low because the project only started on Nov 3 (and RFIs began on Nov 14). May 2026 was the busiest month.

## Data checks

No problems found: no answers dated before submission, no Closed RFIs missing an answer date, and no Open RFIs with an answer date.

## How to check one number by hand in Excel

Open `rfi_log.csv`, filter `discipline` = Fire Protection and `status` = Closed (19 rows). In a new column, subtract `date_submitted` from `date_answered`, then take the `AVERAGE` of that column. It should give **11.3**.
