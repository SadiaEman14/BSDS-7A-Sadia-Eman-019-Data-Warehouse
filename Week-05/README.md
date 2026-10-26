# Data Warehouse & Business Intelligence: Week 5
## The ETL Process (PakFreight)

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

---

## Overview

Weeks 2 to 4 built the PakFreight star by hand. Week 5 builds the machine that does it again without me, so that tomorrow night's files load with no edits. The table is not the deliverable (Week 4 already made it). The deliverable is **seventeen steps, in the right order, each with a name**.

I did the lab in **Python (pandas)**, which the brief allows for the same marks. Every task is its own notebook, and the brief's Excel workbook is filled in as well.

### Result at a glance

| Measure | Night one | Night two (refresh test) |
|---|---|---|
| Rows loaded into `FactShipment` | **34** | **35** |
| `SUM(WeightKG)` | **578,650** | **584,950** |
| `SUM(FreightCostPKR)` | **PKR 4,808,000** | **PKR 4,860,000** |
| Distinct statuses | 3 | 3 |
| Rows on a `-1` city key | 0 | 1 (`RD-513`, Chaman Border) |
| Checks passing | 8 of 8 | 6 of 6 |

Night one: 37 rows land, 35 are appended and 34 are loaded. Night two ran with **no step edited**: only the source path changed.

---

## Files

| Part | Topic | File |
|---|---|---|
| Task 1 | Defect census (10 defects, loud or quiet) | [`Task-01.ipynb`](Task-01.ipynb) |
| Task 2 | Stage ownership (Extract, Transform, Load, Violation) | [`Task-02.ipynb`](Task-02.ipynb) |
| Task 3 | Order the seventeen steps, defend three constraints | [`Task-03.ipynb`](Task-03.ipynb) |
| Task 4 | Row arithmetic (37, 35, 34) and reading the gap | [`Task-04.ipynb`](Task-04.ipynb) |
| Task 5 | The locale trap (12 date strings, two locales) | [`Task-05.ipynb`](Task-05.ipynb) |
| Task 6 | Loud or quiet (6 failures) | [`Task-06.ipynb`](Task-06.ipynb) |
| Task 7 | Definition of done (8 checks and the refresh test) | [`Task-07.ipynb`](Task-07.ipynb) |
| Lab | The ETL pipeline in Python, with the written part | [`Lab-ETL-Python.ipynb`](Lab-ETL-Python.ipynb) |
| Script | The same pipeline as one file | [`W5_Su92-BSDSM-F23-019.py`](W5_Su92-BSDSM-F23-019.py) |
| Workbook | The brief's Excel file, all seven tasks filled in | [`W5_ETL_Su92-BSDSM-F23-019.xlsx`](W5_ETL_Su92-BSDSM-F23-019.xlsx) |
| Screenshot | Refresh test, before and after | [`ScreenShot/Refresh_test.png`](ScreenShot/Refresh_test.png) |

---

## The pipeline in one view

The seventeen steps follow one rule: **shape, then text, then type, then keys.**

| Stage | Steps | Runs |
|---|---|---|
| Extract | 3 (connect, land a faithful copy, log the row count) | per source |
| Transform | 10 (7 per source, then append, dedup and conform once) | 7 per source, 3 once |
| Load | 4 (independent dimensions, `DimRoute`, `FactShipment`, reconcile) | once |

In total **10 steps run per source and 7 run once**.

Named step lists in the script (every step keeps its own frame, so I can look at any step):

| Source | Steps | Order |
|---|---|---|
| Marine | 7 | RenamedToContract, TrimmedText, StatusProperCase, UppercasedIDs, ParsedDates, SetTypes, AddedModeKey |
| Rail | 8 | RenamedToContract, TrimmedText, StatusProperCase, PrefixedRailIDs, ParsedDates, ConvertedTonsToKG, SetTypes, AddedModeKey |
| Road | 9 | RemovedBlankRows, RemovedTotalRow, then the same as marine |

After the three lists: append (35 rows), remove duplicates on `ShipmentID` (34 rows), merge city keys.

---

## Task summaries

### Task 1: Defect census
- **1 loud, 7 quiet, 1 both, and 1 row that is not a defect.**
- Loud: the two rail title rows. Both: the date locale (one row errors, the others sit in the wrong month).
- Defect 10 (no mode column) is not a defect: the mode is known from the file, so the pipeline adds `ModeKey` itself.
- Counted from the files: 8 of 35 status values have stray spaces, 17 spellings of 3 statuses, 23 aliases for 14 cities.

### Task 2: Stage ownership
- Extract 2, Transform 4, Load 2, **Violation 4** (activities 2, 5, 10 and 12).
- Staging is never user-facing because it still holds duplicates, the TOTAL footer and unmatched keys. In Power Query the setting is *Enable load*. In pandas there is no such setting, so I mark the intermediate and published frames in the code.

### Task 3: Order the seventeen steps
Three constraints, each with its price when broken:

| Constraint | If broken |
|---|---|
| Rename before append | 20 columns instead of 7 |
| Trim before dedup | 36 rows and 591,550 kg on night two |
| Convert tons before append | 283,695.25 kg |

On night one both dedup orders give 34 rows, because the two `RD-505` rows are identical. Night one cannot prove the rule; night two does (Lab, section 11).

### Task 4: Row arithmetic
- Ladder: marine 12, rail 10, road 15, so **37 landed**, **35 appended** (584,750 kg), **34 loaded** (578,650 kg).
- Each wrong total names its missing step: 283,695.25 is tons not converted, 584,750 is the duplicate `RD-505` kept (+6,100), 661,650 is the TOTAL footer loaded (+83,000).
- Two symptoms that move no total: headers promoted before skipping the title rows, and the blank road row (35 rows, exact totals).

### Task 5: The locale trap
- Under US settings **10 rows land in the wrong month, 1 is right by luck (`02/02/2026`) and 1 errors (`13/02/2026`)**. The 11 readable rows spread over 11 months and August is empty.
- Only the marine file is exposed (12 of the 34 loaded rows). Both totals still pass, because a date never enters a sum. The fix is an explicit format, `%d/%m/%Y`, and check 4 catches it if I forget.

### Task 6: Loud or quiet
- 1 loud (a step naming a renamed column), 4 quiet, 1 both (the locale).
- Shown in the notebook: a double run gives 68 rows and 1,157,300 kg with no error, 17 untrimmed statuses leave the totals exact, a renamed column raises a `KeyError`.
- Almost all the engineering effort goes into turning quiet failures into loud ones.

### Task 7: Definition of done
- **All 8 checks pass on night one.** The `-1` count is 0, and I checked all 23 spellings against the alias map instead of assuming it.
- **Refresh test on night two: 6 of 6 pass** without editing a step. The new `RD-513` row from Chaman Border has no alias, so it stays in the fact table on key `-1` and is counted, not deleted.

---

## Lab: the Python track

The brief asks for four things in place of the Power Query applied-steps pane. All four are in the Lab notebook and the script:

| Required item | Where it is |
|---|---|
| A named step list that keeps every frame | `STEPS`, and the `frames` dictionary |
| An explicit date format | `pd.to_datetime(..., format="%d/%m/%Y")` for marine |
| Dedup on the key, never bare | `drop_duplicates(subset=["ShipmentID"])` |
| Left merge, then replace nulls | `how="left"`, then `fillna(-1)` |

Other points:
- The pipeline prints the row count after every step (a 30-row table in the Lab), so it works as my applied-steps pane.
- The eight checks are assertions in the script. Check 6 (the `-1` count) is printed, not asserted, because a new city spelling should be counted and shown, not stop the whole run.
- The published `FactShipment` is identical to the Week 4 file.
- Section 12 holds the written part: what makes two rows a duplicate, what happens to a city that cannot be resolved, and the `-1` count for both nights.

### Refresh test: before and after

![Refresh test, before and after](ScreenShot/Refresh_test.png)

Night one (before) against night two (after): rows 34 to 35, weight 578,650 to 584,950 kg, cost PKR 4,808,000 to PKR 4,860,000, statuses 3 and 3, Delayed 4 to 5, `-1` rows 0 to 1.

---

## Assumptions

- The lab is done in Python, not Power Query, so there is no `.pbix`. The script `W5_Su92-BSDSM-F23-019.py` is submitted in its place.
- Defect 9 (duplicates) is classed as **Conform**, because it decides that one real shipment is one row.
- I worked alone, so the workbook carries my roll number where the brief says team number.
- `night2` was opened only after all eight checks passed on night one.
- Rail dates are real Excel dates, marine dates are `dd/MM/yyyy` text and road dates are ISO text, so only marine needs a stated locale.

---

## Folder structure

```
Week-05/
├── README.md
├── Task-01.ipynb
├── Task-02.ipynb
├── Task-03.ipynb
├── Task-04.ipynb
├── Task-05.ipynb
├── Task-06.ipynb
├── Task-07.ipynb
├── Lab-ETL-Python.ipynb
├── W5_Su92-BSDSM-F23-019.py
├── W5_ETL_Su92-BSDSM-F23-019.xlsx
├── ScreenShot/
│   └── Refresh_test.png
└── data/
    ├── PakFreight_W5_ETLLab_STUDENT.xlsx
    ├── alias_lookup.csv
    ├── dims/      DimDate, DimCity, DimMode, DimStatus, DimRoute
    └── source/
        ├── marine_shipments.csv, rail_shipments.xlsx, road_shipments.csv
        └── night2/    marine_shipments.csv, rail_shipments.xlsx, road_shipments.csv
```

---

## How to run

1. Open the notebooks from inside the `Week-05` folder, so the `data/` paths work. The Lab notebook compares with `../Week-04/data/star/FactShipment.csv` when that folder is next to it.
2. Install the packages: `pip install pandas matplotlib openpyxl jupyter`
3. Run the notebooks in order, or run the whole pipeline with one command:

```
python W5_Su92-BSDSM-F23-019.py
```

The script runs night one, checks it, then points the same code at `night2` and runs the refresh checks. Nothing is written back to `data/`.
