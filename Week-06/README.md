# Data Warehouse & Business Intelligence: Week 6
## Query Optimization & Data Quality (PakFreight, March)

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

---

## Overview

March closed and the volume went up thirty-five times. Three things were wrong at once: the dashboard was slow, the board had been told PakFreight served 46 customers (it has 40), and some rows cannot be fixed by any transform. Week 5's rule, that nothing is dropped silently, becomes arithmetic this week:

```
rows extracted  =  rows loaded  +  rows rejected  +  rows removed as duplicates
      1,284     =    1,200     +        24        +          60
```

I did the lab in **Python (pandas)**, which the brief allows for full marks (`pip install pandas openpyxl`). Every task is its own notebook, the brief's Excel workbook is filled in, and the pipeline is one `.py` file that prints the ladder and asserts the ten checks.

### Result at a glance

| Measure | Result |
|---|---|
| Rows extracted into staging | **1,284** |
| Rows loaded into `FactShipment_March` | **1,200** |
| Rows in `RejectLog` | **24** |
| Rows removed as duplicates | **60** |
| Identity (extracted - loaded - rejected - removed) | **0** |
| `SUM(WeightKG)` | **17,542,050 kg** |
| `SUM(FreightCostPKR)` | **PKR 147,037,000** |
| Rows on the Unknown city member (`-1`) | **14** |
| Rows on the Unknown status member (`-1`) | **7** |
| Rows in `DimCustomer`, excluding Unknown | **40** (registry had 46) |
| Rows in `DimDate` | **90** (the shipped file had 28) |
| Checks passing (T7) | **10 of 10** |

---

## Files

| Part | Topic | File |
|---|---|---|
| Task 1 | Carry-forward audit (15 claims, 3 true) | [`Task-01.ipynb`](Task-01.ipynb) |
| Task 2 | Profile before you touch (105 rule failures) | [`Task-02.ipynb`](Task-02.ipynb) |
| Task 3 | The reject contract (24 / 21 / 60 / 3) and the RejectLog schema | [`Task-03.ipynb`](Task-03.ipynb) |
| Task 4 | The reconciliation identity and four wrong totals | [`Task-04.ipynb`](Task-04.ipynb) |
| Task 5 | Four definitions of duplicate, and 46 vs 40 customers | [`Task-05.ipynb`](Task-05.ipynb) |
| Task 6 | Selectivity, the index, its cost on write, the join path | [`Task-06.ipynb`](Task-06.ipynb) |
| Task 7 | Definition of done (ten checks) and the `-1` counts | [`Task-07.ipynb`](Task-07.ipynb) |
| Lab | The dual-route load in pandas | [`Lab-ETL-Python.ipynb`](Lab-ETL-Python.ipynb) |
| Script | The same pipeline as one file | [`W6_Su92-BSDSM-F23-019.py`](W6_Su92-BSDSM-F23-019.py) |
| Workbook | The brief's Excel file, all seven tasks, T7 reads 10 / 10 | [`W6_Quality_Su92-BSDSM-F23-019.xlsx`](W6_Quality_Su92-BSDSM-F23-019.xlsx) |
| Fact table | 1,200 rows | [`FactShipment_March.csv`](FactShipment_March.csv) |
| Reject table | 24 rows | [`RejectLog.csv`](RejectLog.csv) |
| Dimensions | 40 businesses + Unknown, and 90 dates | [`star/DimCustomer.csv`](star/DimCustomer.csv), [`star/DimDate.csv`](star/DimDate.csv) |
| One page | In my own words | [`W6_OnePage_Su92-BSDSM-F23-019.docx`](W6_OnePage_Su92-BSDSM-F23-019.docx) |

The source files sit in [`data/`](data/).

### Hand-in checklist (against the brief)

| What the brief asks for | Where it is | Done |
|---|---|---|
| `W6_Quality_<roll>.xlsx`, all seven tasks, T7 at 10 / 10 | `W6_Quality_Su92-BSDSM-F23-019.xlsx` | Yes |
| `W6_<roll>.py` (pandas): named steps, four ladder numbers printed, ten checks asserted | `W6_Su92-BSDSM-F23-019.py` | Yes |
| `FactShipment_March.csv` (1,200 rows) | `FactShipment_March.csv` | Yes |
| `RejectLog.csv` (24 rows) | `RejectLog.csv` | Yes |
| One page in my own words | `W6_OnePage_Su92-BSDSM-F23-019.docx` | Yes |

Lab definition of done: `DimCustomer` (40 + Unknown) and `DimDate` (90 rows, gapless) are in [`star/`](star/).

---

## How the dual route works

One append, then a split. Rows that cannot be loaded go left, everything else goes right.

| Step | What happens | Rows |
|---|---|---|
| Extract | Each file lands as text, with its file, line and raw record. Nothing is corrected | 261 + 315 + 710 lines |
| Shape | Blank line and `TOTAL` footer dropped (road), columns renamed to the contract, mode key added | 1,284 |
| Text and type | Trim, case, dates parsed with an explicit format, rail tonnes to kg **before** the append | 1,284 |
| **Profile** | Taken on the shaped table, before any value changes | 105 failures |
| **Reject route** | ID blank, date not parseable, weight text, weight not above zero | **24** to `RejectLog` |
| Remove copies | `ShipmentID` after trim and upper case | **60** removed |
| Conform and key | City and status lookups, customer key. A failed lookup becomes `-1` and is counted | **1,200** loaded |

Every step has a name in the script (`STEPS`), and the order follows the Week 5 rule: shape, text, type, keys.

---

## Task summaries

### Task 1: Carry-forward audit
- Claims 1, 5 and 10 are true (60 copies, one row per consignment, many-to-one to `DimCity`). The other 12 are false and each has a number beside it.
- The two I was slowest on: the negatives (5 negative weights are errors, 3 negative costs are credit notes) and the business key (it gives 1,198 rows, not 1,200).

### Task 2: Profile
- Blank, distinct, fails the rule and needs a text transform for all eight columns. The failures add up to **105**.
- `FreightCostPKR` is in the best shape. `StatusRaw` overstates its problem most: 25 strings, 6 after trim and case (3 real statuses and 3 new ones), only 7 rows fail.

### Task 3: Reject contract
- **24** rejected, **21** routed, **60** removed, **3** loaded untouched (the credit notes).
- My `RejectLog` schema has 8 columns: RejectID, RunTimestamp, SourceFile, SourceLine, FailedColumn, FailedValue, Reason, RawRecord.

### Task 4: Reconciliation
- Ladder by row, kilogram and rupee, with the identity at exactly zero.
- The four wrong students are reproduced in code: dedup before trim (1,212), rail tonnes never multiplied (8,603,247.75 kg), text weights loaded (1,209 rows) and an inner join that deleted the unresolved cities (1,186).
- Note: the brief says student 3's cost is also exact. On my data the nine text-weight rows carry PKR 1,081,500 in cost, so check 6 would move too. The weight is exact either way.

### Task 5: Duplicates
- 1,212, 1,212, 1,200 and 1,198 rows for the four definitions. Definition 4 destroys two real consignment pairs (RD-5216 and RD-5337, RD-5409 and RD-5332).
- Customers: 46 in the registry, 46 in the fact, **40** businesses, 41 rows in `DimCustomer`. The duplication is in the dimension, so the weight and cost totals do not move.

### Task 6: Index and join path
- DateKey (31 values, 38.7 rows each) is the index. ShipmentID is perfectly selective but never filtered, and ModeKey is filtered but has 3 values (660 rows on road).
- Cost on write: 1,200 index entries per index per load (2,400 for two).
- Join path: star 1,200 probes, snowflake 3,600.

### Task 7: Definition of done
- Ten of ten pass. The `-1` counts are written as numbers with their spellings:
  - City, 14 rows: Keti Bandar Jetty 3, Kotri Junction 3, Wagah Border 2, Taftan Crossing 2, Torkham Gate 2, Chaman Border 2.
  - Status, 7 rows: Held at Customs 4, RTO 2, Hold 1.
- Deleting the 14 city rows would have hidden 195,150 kg and left the dashboard at 1,186 rows.

---

## How to run

```bash
pip install pandas openpyxl
py W6_Su92-BSDSM-F23-019.py          # prints the ladder, asserts the ten checks, writes the CSVs
```

The notebooks run the same script and then explain each result. The optional February refresh from the brief was not run, because the February files are not in this folder.
