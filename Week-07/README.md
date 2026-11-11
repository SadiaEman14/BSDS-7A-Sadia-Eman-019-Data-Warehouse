# Data Warehouse & Business Intelligence: Week 7
## Integration, History & OLAP (PakFreight, April)

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

---

## Overview

April closed with three things at once: a fourth carrier (ShaheenEx) that files **JSON** in grams with an integer status code, six customers who changed during the month, and a March figure the board had already seen. Loading April correctly is the easy half. The hard half is loading it **without moving a number that was already true**: Punjab in March must still read 7,566,850 kg.

```
rows extracted  =  rows loaded  +  rows rejected  +  rows removed as duplicates
     1,805      =    1,700      +        35        +       70  (55 same ID + 15 cross-carrier)
```

I did the lab in **Python (pandas)** (`pip install pandas openpyxl`). Every task is its own notebook, the brief's Excel workbook is filled in, and the pipeline is one `.py` file that prints the ladder and asserts the twelve checks.

### Result at a glance

| Measure | Result |
|---|---|
| Rows extracted into staging (four sources) | **1,805** |
| Rows in `RejectLog_April` | **35** |
| Rows removed as duplicates | **70** (55 + 15) |
| Rows in `FactShipment_April` | **1,700** |
| Identity (extracted - loaded - rejected - removed) | **0** |
| `SUM(WeightKG)`, April | **17,915,700 kg** |
| `SUM(FreightCostPKR)`, April | **PKR 158,037,000** (3 credit notes, as negatives) |
| April rows on Unknown city / status / customer (`-1`) | **18 / 9 / 11** |
| Rows in `DimCustomer` (Type 2) | **47** (41 current, 6 expired, 40 businesses) |
| Rows in `DimDate` | **120** (gapless, Q1 + April) |
| Rows in `FactShipment_FebToApril` | **2,934**, 36,036,400 kg, PKR 309,882,000 |
| Punjab, March, read off the integrated model | **7,566,850 kg** (unchanged) |
| Checks passing (T8) | **12 of 12** |

---

## Files

| Part | Topic | File |
|---|---|---|
| Task 1 | The warehouse end to end, a fourth source across the tiers | [`Task-01.ipynb`](Task-01.ipynb) |
| Task 2 | Profile four sources against one contract (74 failures) | [`Task-02.ipynb`](Task-02.ipynb) |
| Task 3 | Reject, route, remove (35 / 38 / 70) and the RejectLog schema | [`Task-03.ipynb`](Task-03.ipynb) |
| Task 4 | The identity across four sources and four wrong totals | [`Task-04.ipynb`](Task-04.ipynb) |
| Task 5 | Slowly changing dimensions and the 883,350 kg | [`Task-05.ipynb`](Task-05.ipynb) |
| Task 6 | OLAP: roll-up, drill-down, slice, dice, pivot | [`Task-06.ipynb`](Task-06.ipynb) |
| Task 7 | Selectivity, the index and the aggregate table | [`Task-07.ipynb`](Task-07.ipynb) |
| Task 8 | Definition of done, twelve checks | [`Task-08.ipynb`](Task-08.ipynb) |
| Lab | The integrated load in pandas, with the second-refresh test | [`Lab-ETL-Python.ipynb`](Lab-ETL-Python.ipynb) |
| Script | The same pipeline as one file | [`W7_Su92-BSDSM-F23-019.py`](W7_Su92-BSDSM-F23-019.py) |
| Workbook | The brief's Excel file, all eight tasks, T8 reads 12 / 12 | [`W7_Integration_Su92-BSDSM-F23-019.xlsx`](W7_Integration_Su92-BSDSM-F23-019.xlsx) |
| Fact tables | 1,700 and 2,934 rows | [`FactShipment_April.csv`](FactShipment_April.csv), [`FactShipment_FebToApril.csv`](FactShipment_FebToApril.csv) |
| Reject table | 35 rows | [`RejectLog_April.csv`](RejectLog_April.csv) |
| Dimensions | `DimCustomer` (47), `DimDate` (120), `DimRoute` (24 + Unknown), `DimMode` (4 + Unknown) | [`DimCustomer.csv`](DimCustomer.csv), [`star/`](star/) |
| One page | In my own words | [`W7_OnePage_Su92-BSDSM-F23-019.docx`](W7_OnePage_Su92-BSDSM-F23-019.docx) (+ PDF) |

The source files sit in [`data/`](data/).

### Hand-in checklist (against the brief)

| What the brief asks for | Where it is | Done |
|---|---|---|
| `W7_Integration_<roll>.xlsx`, all eight tasks, T8 at 12 / 12 | `W7_Integration_Su92-BSDSM-F23-019.xlsx` | Yes |
| `W7_<roll>.py` (pandas): four sources in, five tables out, every step named, ladder printed, twelve checks asserted | `W7_Su92-BSDSM-F23-019.py` | Yes |
| `FactShipment_April.csv` (1,700 rows) | `FactShipment_April.csv` | Yes |
| `RejectLog_April.csv` (35 rows) | `RejectLog_April.csv` | Yes |
| `DimCustomer.csv` (47 rows) | `DimCustomer.csv` | Yes |
| `FactShipment_FebToApril.csv` (2,934 rows) | `FactShipment_FebToApril.csv` | Yes |
| One page in my own words (six change types and the one I defend hardest, the 883,350 kg, the three `-1` counts and 16 raw values, the board sentence, the index and its cost) | `W7_OnePage_Su92-BSDSM-F23-019.docx` | Yes |
| Paper quick check | done in class, not submitted | n/a |

Lab definition of done, point by point:

- Identity 1,805 = 1,700 + 35 + 70, and April at exactly 17,915,700 kg and PKR 158,037,000: **yes**.
- February to April at 36,036,400 kg and PKR 309,882,000: **yes**.
- Three credit notes as negatives: **yes** (MR-3046, RD-6427, RD-6072).
- `RejectLog_April` has 35 rows, each with a source file, a locator and a reason: **yes**.
- `DimCustomer` 47 rows, 41 current, and `FactShipment_March` still on the **old** keys: **yes** (the integrated table's first 1,234 rows are identical to the shipped February and March files).
- 45 rows carry the Unknown customer: **34 from February** (February had no customer column) **+ 11 from April** (CU-951 to CU-954 and two blanks).
- Punjab, March, 7,566,850 kg: **yes**.
- Every transform step named: **yes** (`STEPS`).
- *Staging queries connection-only; the reject table loads.* pandas has no "Enable load" setting, so the same boundary is stated in the script: landed frames, staging and the loadable frame are intermediate, and only the five tables are written out.

---

## How the integrated load works

| Step | What happens | Rows |
|---|---|---|
| Extract | Each file lands as text with its file, a locator (`line n`, or `consignments[i]` for the JSON) and the raw record. Nothing is corrected | 256 + 318 + 741 + 492 lines |
| Shape | Road's blank line and `TOTAL` footer dropped, JSON flattened, columns renamed to the contract, mode added | 1,805 |
| **Profile** | Taken on the shaped table before any value changes | 74 failures |
| Text and type | Trim, case, courier status codes to names, dates parsed with a stated format (courier cut to the day), rail tonnes x 1,000 and courier grams / 1,000 **before** the append | 1,805 |
| **Reject route** | ID blank, date not parseable, weight text / not above zero / over the mode's capacity, cost blank or text | **35** to `RejectLog_April` |
| Remove copies | Same ID in the same file (55), then the same consignment filed by Road and Courier (15) | **70** removed |
| Conform and key | City, status and customer lookups. A failed lookup becomes `-1` and is counted. `CustomerKey` is found by `CustomerID` **and** `ShipDate` | **1,700** loaded |
| Dimensions | `DimCustomer` becomes Type 2, `DimDate` grows to 120, `DimRoute` and `DimMode` get inserts | 47 / 120 / 25 / 5 |
| Integrate | February and March appended **unchanged**, then April | **2,934** |

Inserts (a new mode, new lanes, April dates) are not changes and need no version row. A Type 2 change does.

---

## Task summaries

### Task 1: The warehouse end to end
- Ten items placed across the five tiers. The two easy mistakes are the alias map (a transform helper, so Staging) and the 8.82 per kg (a BI measure, never stored).
- Grams to kilograms is a transform step, because extract must land what arrived and a re-run or a re-submitted reject must be able to start from the original grams.

### Task 2: Profile
- Mapping of nine contract columns across four sources. The eight failure counts add up to **74**, and 74 = 35 rejected + 38 routed + 1 removed as a duplicate.
- `ShipDate` overstates its problem most (547 distinct values, 30 days, 7 failures).

### Task 3: Reject, route, remove
- **35** rejected, **38** routed, **70** removed, **2** removed as structural. 3 classes load untouched (credit notes, the 9 genuine pairs, clean rows).
- RejectLog schema: RejectID, RunTimestamp, SourceFile, Locator, FailedColumn, FailedValue, Reason, RawRecord.
- The duplicate rule is scoped to a Road + Courier pair. Unscoped it destroys 9 real consignments (1,691 rows).

### Task 4: Reconciliation
- Ladder by row, kilogram and rupee with the identity at exactly zero.
- Four wrong pipelines reproduced in code: 1,710 rows (text weights loaded), 1,691 rows (unscoped dedup), 1,682 rows (unresolved cities deleted) and 8,979,894.75 kg (rail tonnes not converted).
- Note: the brief says the first pipeline's cost is exact. On my data the ten text-weight rows carry PKR 996,500, so check 6 would also move (159,033,500). The weight is exact either way.

### Task 5: Slowly changing dimensions
- All six changes are Type 2 (47 rows). SignedUp is a Type 1 correction. The one I would defend hardest is CU-116, which moves into Punjab and hides inside the net.
- 883,350 kg of March freight would change province under an overwrite. The Difference column shows only 552,900 kg because one customer moves in while two move out. Both columns total 17,542,050 kg.

### Task 6: OLAP
- Ten figures read off the integrated model, all pass. Courier (a new mode in April, 31.22 PKR per kg) lifts the blended cost per kg from 8.38 to 8.82. Without it April reads 8.46.
- The province x month aggregate has 12 occupied cells against 2,934 fact rows. A Type 2 change makes it stale for every period the changed customer ever shipped in (back to February).

### Task 7: Index
- DateKey (73 values, 40 rows each) is the index. Cost on write: 1,700 entries per index per load.
- A join on `CustomerID` instead of `CustomerKey` would grow the fact from 2,934 to 3,326 rows and count 4,906,150 kg twice. No index fixes that.

### Task 8: Definition of done
- 12 of 12 pass. The `-1` counts are 18, 9 and 11, with 16 raw values behind them. Deleting those 38 rows would have hidden 383,600 kg.

---

## Assumptions I made (the brief does not say)

- **New lanes:** `Corridor` and `DistanceBand` for the lanes added to `DimRoute` are my own best-fit values.
- **Courier in `DimMode`:** carrier, tonnage class and cost profile are filled in from the JSON file's own description.
- **April holiday flag:** `IsHoliday` is "No" for every April date.
- **ValidFrom of a first version** is 2026-01-01, the first day in `DimDate`.
- **CU-140 (the rename)** is versioned as Type 2, which is what gives the 47 rows in the brief. A pure spelling fix would be Type 1.
- **Status codes 7 and 9** are not guessed. They stay on `-1` until the carrier explains them.

---

## How to run

```bash
pip install pandas openpyxl matplotlib
py W7_Su92-BSDSM-F23-019.py          # prints the ladder, asserts the twelve checks, runs the second refresh, writes the CSVs
```

The notebooks run the same script and then explain each result. The "if you finish early" test is in the Lab notebook and at the end of the script: a **second refresh** on top of the first gives 1,700 April rows (not 3,400) and 47 `DimCustomer` rows (not 53).
