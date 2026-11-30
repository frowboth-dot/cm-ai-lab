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

## Does Priority Speed Up Answers?

**The question.** Do High priority RFIs actually get answered faster than Medium and Low ones, or is the priority label just a label? And does the answer change depending on who the RFI is assigned to, especially the MEP Engineer?

**Why it matters.** Priority sets the due date (High = 3 days, Medium = 7, Low = 10). If a High label does not buy faster answers, the team gains nothing by marking RFIs High, and a flood of High RFIs may just crowd out the rest. If it does speed things up, it is worth using carefully.

*Method: calendar days, Void RFIs left out, Closed RFIs only (221). Script: `priority_analysis.py`. Tables: `outputs/days_to_answer_by_priority.csv`, `outputs/days_to_answer_by_assigned_to_and_priority.csv`, `outputs/mep_vs_others_by_priority.csv`.*

| Priority | RFIs | Average days | Median days | Answered by due date |
|---|---|---|---|---|
| High | 61 | 5.4 | 5 | 25% |
| Medium | 120 | 9.0 | 7 | 53% |
| Low | 40 | 11.1 | 9.5 | 60% |

![Average days to answer by priority](outputs/avg_days_by_priority.png)

**The answer.** **Yes, High priority RFIs are answered faster, but not fast enough to meet their own deadline.**

- High RFIs average 5.4 days versus 9.0 for Medium and 11.1 for Low. The medians (5, 7, 9.5) show the same order, so a few unusual RFIs are not driving it.
- The High deadline is only 3 days, so **only 25% of High RFIs were answered on time**, the worst rate of the three. Low RFIs, with a 10-day window, were on time 60% of the time. The label buys speed but also sets a much tighter bar.
- **The pattern holds for every assignee**, so it isn't an artifact of who gets the High RFIs. High is fastest for the Architect (4.7 vs 7.6 Medium), Structural Engineer (4.1 vs 5.2), and MEP Engineer (6.3 vs 11.2). The Civil Engineer's High and Medium times are equal (5.2 each) on very small counts.
- **The MEP Engineer is slower at every priority level**: High 6.3 days (others 4.8), Medium 11.2 (others 7.2), Low 12.8 (others 10.0). Their High RFIs are on time only 17% of the time, versus 29% for the others. The MEP Engineer's *High* RFIs are about as fast as other assignees' *Medium* ones.
- Owner RFIs are too few (8 in total) to draw conclusions from.

**Caution.** This shows that High goes with faster answers, not that the label alone causes it. High RFIs may be simpler, or more urgent questions may get a quicker look anyway. This is an average comparison, not a statistical test.

**How to check the High average by hand in Excel:** filter `priority` = High and `status` = Closed (61 rows), add a column `=I2-B2` (date_answered minus date_submitted), and average the visible cells. It should come out to **5.4**.
