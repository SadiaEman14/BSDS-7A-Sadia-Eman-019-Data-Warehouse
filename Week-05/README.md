# Data Warehouse & Business Intelligence: Week 5

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

Week 5 is about **the ETL process**: building the machine that loads the PakFreight star, so that tomorrow night's files load without me. The deliverable is not the table (Week 2 already made it) but the **seventeen steps, in order, with their names on them**. The totals never move: **34 rows, 578,650 kg, PKR 4,808,000**. I did the lab in **Python (pandas)**, which the brief allows for the same marks. Every task is a separate notebook, and the brief's Excel workbook is filled in too.

| Task | Topic | File |
|---|---|---|
| 1 | Defect census (10 defects, loud or quiet) | [`Task-01`](Task-01.ipynb) |
| 2 | Stage ownership (Extract, Transform, Load, Violation) | [`Task-02`](Task-02.ipynb) |
| 3 | Order the seventeen steps, defend the three constraints | [`Task-03`](Task-03.ipynb) |
| 4 | Row arithmetic (37 -> 35 -> 34, read the gap) | [`Task-04`](Task-04.ipynb) |
| 5 | The locale trap (12 date strings, two locales) | [`Task-05`](Task-05.ipynb) |
| 6 | Loud or quiet (6 failures) | [`Task-06`](Task-06.ipynb) |
| 7 | Definition of done (8 checks + refresh test) | [`Task-07`](Task-07.ipynb) |
| Lab | The ETL pipeline in Python, with the written part | [`Lab-ETL-Python`](Lab-ETL-Python.ipynb) |
| Script | The pipeline as one file: named `STEPS`, 8 checks as assertions, `-1` count printed | [`W5_Su92-BSDSM-F23-019.py`](W5_Su92-BSDSM-F23-019.py) |
| Workbook | All seven tasks, T7 reads **8 / 8** and the refresh test **6 / 6** | [`W5_ETL_Su92-BSDSM-F23-019.xlsx`](W5_ETL_Su92-BSDSM-F23-019.xlsx) |

## Task 1: Defect census
- **1 loud, 7 quiet, 1 both, and 1 row that is not a defect.** The loud one is the two rail title rows. The "both" is the date locale (1 row errors, the rest sit in the wrong month).
- Defect 10 (no mode column) is not a defect: the mode is known from the file, so the pipeline adds `ModeKey` itself.
- Counted from the files: 8 of 35 status values have stray spaces, 17 spellings of 3 statuses, 23 aliases for 14 cities.

## Task 2: Stage ownership
- Extract 2, Transform 4, Load 2, **Violation 4** (activities 2, 5, 10 and 12).
- Staging is never user-facing because it still holds duplicates, the TOTAL footer and unmatched keys. In Power Query the setting is *Enable load* off; in pandas I mark intermediate and published frames myself.

## Task 3: Order the seventeen steps
- 3 Extract + 10 Transform + 4 Load, **10 run per source and 7 run once**. Order: shape, then text, then type, then keys.
- The three constraints with their price: rename before append (**20 columns**), trim before dedup (**36 rows / 591,550 kg** on night2), convert before append (**283,695.25 kg**).
- On night one both dedup orders give 34 rows because the two `RD-505` rows are identical, so night one cannot prove the rule. Night2 can (Lab, section 11).

## Task 4: Row arithmetic
- Ladder: marine 12, rail 10, road 15 -> **37 landed** -> **35 appended** (584,750 kg) -> **34 loaded** (578,650 kg).
- Gaps: **283,695.25** is tons not converted (T6), **584,750** is the duplicate `RD-505` (+6,100, T9), **661,650** is the TOTAL footer (+83,000, T1).
- `Column1, Column2` headers: promoted before skipping the title rows. 35 rows with exact totals: the blank road row.

## Task 5: The locale trap
- Under US settings **10 rows land in the wrong month, 1 is right by luck (`02/02/2026`) and 1 errors (`13/02/2026`)**; the readable rows spread over 11 months and August is empty.
- Only the marine file is exposed (12 of the 34 loaded rows). Both totals still pass, because a date never enters a sum. The fix is an explicit format (`%d/%m/%Y`), and check 4 catches it if I forget.

## Task 6: Loud or quiet
- Only the renamed-column failure is loud. Never firing, firing twice and a half-written file are quiet, and the locale is both.
- Shown in the notebook: a double run gives 68 rows and 1,157,300 kg with no error, 17 untrimmed statuses leave the totals exact, a renamed column raises a `KeyError`.

## Task 7: Definition of done
- **All 8 checks pass** on night one, and the `-1` count is **0** (I checked all 23 spellings against the alias map, I did not assume it).
- **Refresh test on night2: 6 of 6 pass** without editing a step: 35 rows, 584,950 kg, PKR 4,860,000, 3 statuses, 5 Delayed, and **1 row on key -1** (`RD-513`, `Chaman Border`).

### Lab: the pipeline in Python
- [`Lab-ETL-Python.ipynb`](Lab-ETL-Python.ipynb) shows the code, the named steps per source (marine 7, rail 8, road 9), the row count after every step, the eight checks as assertions and the published star. My `FactShipment` is identical to the Week 4 file.
- The four items the brief asks for in place of the applied-steps pane: a named `STEPS` list that keeps every frame, `format="%d/%m/%Y"`, `drop_duplicates(subset=["ShipmentID"])`, and `how="left"` then `fillna(-1)`.
- Section 12 holds the written part: what makes two rows a duplicate and why that cannot run before the trim, what happens to an unresolvable city (kept at `-1` and counted, not deleted), the `-1` counts for both nights, and the before and after table of the refresh test.

### Assumptions I made (Week 5)
- Lab done in Python, not Power Query, so there is no `.pbix`; the script `W5_Su92-BSDSM-F23-019.py` is submitted in its place.
- Defect 9 (duplicates) is classed as **Conform**, because it decides that one real shipment is one row.
- I worked alone, so the workbook carries my roll number where the brief says team number.
- `night2` was opened only after all eight checks passed on night one.
- The "before and after screenshot" is the table and figure that the Lab notebook produces itself (section 10).

## Folder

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
└── data/
    ├── PakFreight_W5_ETLLab_STUDENT.xlsx
    ├── alias_lookup.csv
    ├── dims/      DimDate, DimCity, DimMode, DimStatus, DimRoute
    └── source/
        ├── marine_shipments.csv, rail_shipments.xlsx, road_shipments.csv
        └── night2/    marine_shipments.csv, rail_shipments.xlsx, road_shipments.csv
```

## How to run
1. Open the notebooks from inside the `Week-05` folder, so the `data/` paths work. The Lab notebook compares with `../Week-04/data/star/FactShipment.csv` when that folder is next to it.
2. `pip install pandas matplotlib openpyxl jupyter`
3. Run the notebooks in order, or run the script: `python W5_Su92-BSDSM-F23-019.py`. Nothing is written back to `data/`.
