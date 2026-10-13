# Data Warehouse & Business Intelligence

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

This repository contains my course assignments. Each week has its own folder.

## Contents

- [Week 1: Introduction to DW & BI](#week-1-introduction-to-dw--bi)
- [Week 2: DW lifecycle and architecture (PakFreight)](#week-2-dw-lifecycle-and-architecture-pakfreight)
- [Repository structure](#repository-structure)
- [How to run](#how-to-run)
- [Tools used](#tools-used)

---

## Week 1: Introduction to DW & BI

Five tasks covering the basics of data warehousing and a first live connection in Power BI. Every task is a separate Jupyter notebook with the code, the results and my written explanations.

| Task | Topic | Notebook |
|---|---|---|
| 1 | The messy sales log | [`Task-01.ipynb`](Week-01/Task-01.ipynb) |
| 2 | OLTP vs OLAP | [`Task-02.ipynb`](Week-01/Task-02.ipynb) |
| 3 | No history, and no single truth | [`Task-03.ipynb`](Week-01/Task-03.ipynb) |
| 4 | Place each item in the right stage | [`Task-04.ipynb`](Week-01/Task-04.ipynb) |
| 5 | Hands-on: my first live connection (Power BI) | [`Task-05.ipynb`](Week-01/Task-05.ipynb) and the [`.pbix` report](Week-01/DWBI_W1_Su92-BSDSM-F23-019.pbix) |

### Task 1: The messy sales log
- Found **9 data problems** in the 38-row export, each with an `OrderID` as evidence: branch names written 6 ways instead of 3, mixed date formats, different names for the same product, inconsistent and blank categories, amounts with `Rs` and commas, a duplicate row (1004), a wrong amount (1008) and a return stored as a negative row (1007).
- Assigned each problem to one owner: **source system**, **ETL** or **the business**, with a reason.
- Cleaned the data with pandas (mappings for branch, product and category, date parsing, duplicate removal, unit-price check).
- **Result:** total Beverages revenue this morning is **Rs 6,320**. Confidence: medium.

### Task 2: OLTP vs OLAP
- Classified 8 scenarios using two questions: how many records does it touch, and is it right now or over time? Four are OLTP and four are OLAP.
- Wrote my own OLTP and OLAP examples from Pakistani businesses, and one borderline case argued both ways.
- Explained why running the CEO's report on the live checkout database slowed down every billing counter.

### Task 3: No history, and no single truth
- **No history:** Ali's move from Lahore to Karachi overwrites his branch and breaks the *time-variant* property. A warehouse keeps the old row with dates and adds a new one.
- **No single truth:** Operations (Rs 661.65 m), Finance (Rs 283.70 m) and Sales (Rs 584.75 m) count different things. One staging area and one agreed definition fix this.
- Gave a better definition of *non-volatile* and an example of data a warehouse legitimately changes.

### Task 4: DW/BI architecture
- Placed all eight items in the four stages (Source Systems, ETL / Staging, Presentation Area, BI Applications), two in each.
- Drew my own architecture diagram in draw.io.
- Extended the restaurant metaphor, linked three Kimball goals to problems in the Superstore case, and argued for and against treating the HR Excel sheet as a source system.

![DW/BI architecture diagram](Week-01/Images/Architecture_Diagram-Task-04.png)

### Task 5: Power BI, my first live connection
- Loaded the three tables (`Sales` 480 rows, `Products` 15, `Regions` 4). The `Regions` sheet had a wrong header row, which I fixed in **Power Query** without editing the Excel file.
- Checked both relationships in Model view (`Products` and `Regions` are the one side, `Sales` is the many side).
- Built a bar chart of total sales by `RegionName`, a **Category** slicer and a **Total Sales** card.
- **Validation:** the card shows **3,026,990**, which matches the Python total from the source file, and the five category totals add up to the same number.
- Decided to use the `UnitPrice` stored in `Sales`, because it keeps the price at the time of each sale.

| Region | Total sales |
|---|---|
| South | 1.12 M |
| Central | 0.94 M |
| North | 0.64 M |
| West | 0.33 M |

| Category | Total sales |
|---|---|
| Electronics | 1,762,350 |
| Grocery | 965,460 |
| Dairy | 157,920 |
| Beverages | 82,340 |
| Snacks | 58,920 |
| **Total** | **3,026,990** |

![Finished Power BI report](Week-01/Images/Finished-Report.png)

### Assumptions I made
- Task 1: the Rs 3,600 in order 1008 is a typing mistake (cola is Rs 180 in every other order), so I corrected it to Rs 360.
- Task 1: `12/09/2026` is day/month and `09-12-2026` is month/day, because all orders are from 12 Sep 2026.
- Task 1: the blank-category orders (1005, 1033) are milk, so I treated them as Dairy.

---

## Week 2: DW lifecycle and architecture (PakFreight)

One case, **PakFreight**, runs through all five tasks. Marine, rail and road each keep their own file, and three teams reported three different totals for the same month. Every task is a separate Jupyter notebook with my own tables, diagrams and explanations.

| Task | Topic | File |
|---|---|---|
| 1 | The three tiers, and what a warehouse must be | [`Task01`](Week-02/DWBI_W2_Task01_su92-bsdsm-f23-019.ipynb) |
| 2 | Inmon, Kimball and the lifecycle | [`Task02`](Week-02/DWBI_W2_Task02_su92-bsdsm-f23-019.ipynb) |
| 3 | Data Detective | [`Task03`](Week-02/DWBI_W2_Task03_su92-bsdsm-f23-019.ipynb) and the [activity workbook](Week-02/PakFreight_Activity_su92-bsdsm-f23-019.xlsx) |
| 4 | Hands-on: one pipeline in Power BI | [`Task04`](Week-02/DWBI_W2_Task04_su92-bsdsm-f23-019.ipynb), the [`.pbix` report](Week-02/DWBI_W2_su92-bsdsm-f23-019-Task-04.pbix) and the [M code](Week-02/DWBI_W2_Task04_PowerQuery_M.txt) |
| 5 | Latency, drift, lineage and the people | [`Task05`](Week-02/DWBI_W2_Task05_su92-bsdsm-f23-019.ipynb) |

### Task 1: The three tiers
- Named the three tiers (staging, storage, presentation) with the job of each, a PakFreight example and what must not happen there.
- Applied Inmon's four properties to the three freight files, with one satisfied and one broken example for each.
- Decided EDW or ODS for four requirements, and drew independent and dependent data marts in draw.io.
- Overwriting a customer's address breaks *non-volatile* and *time-variant*. The warehouse should keep both rows with dates (SCD Type 2).

### Task 2: Inmon, Kimball and the lifecycle
- Compared top-down and bottom-up on seven dimensions, and drew Inmon's CIF and Kimball's Bus myself.
- Classified ten scenarios as Inmon, Kimball or Hybrid, and applied five Kimball lifecycle phases to the Shipments iteration.
- Date and Route are the two dimensions Iteration 1 should build so that Billing can reuse them (conformed).
- PakFreight is **bottom-up (Kimball)**: one process mart first, tied together later by conformed dimensions.

![Inmon CIF](Week-02/Images/inmon_cif.drawio.png)

![Kimball Bus](Week-02/Images/kimball_bus.drawio.png)

### Task 3: Data Detective
- Logged **11 problems** across the three files (tons vs kg, `dd/mm/yyyy` dates, ID formats, status casing and spaces, a duplicate, a blank row, a TOTAL row, title rows and missing values).
- Reproduced the three wrong totals with their arithmetic, and the true one:

| Who | Total | Mistake |
|---|---|---|
| Operations | 661.65 t | kept the TOTAL row |
| Finance | 283.70 t | read rail tons as kg |
| Sales | 584.75 t | kept the duplicate (`rd-505`) |
| Staging (true) | **578.65 t** | none |

- Cleaned the three staging sheets with Excel formulas (not typed values). **Reconciliation:** 37 raw rows - 3 removed (the duplicate `rd-505`, one blank row, the TOTAL row) = **34 loaded**, **578,650 kg**.
- Wrote the lineage of 578.65 t and a Kimball bus matrix. The control against the TOTAL row is a `ShipmentID` validation rule taken from the data contract.

### Task 4: One pipeline in Power BI
- Built `marine_stg`, `rail_stg` and `road_stg` in Power Query and appended them into one `Shipments` table. The three staging queries have load disabled, so the model only contains `Shipments`.
- Rail: removed the 2 title rows, then converted tons to kg (`* 1000`) inside the query. Marine: read the date with the **English (United Kingdom)** locale, so `MR-1003` is 3 Feb and `MR-1012` is 13 Feb.
- **Validation:** `Shipments` has **34 rows and 8 columns**, no errors or empty values in the key columns and 3 distinct statuses. The card shows **578,650**, and the source split is Marine 206.50 t, Rail 295.25 t and Road 76.90 t. Status counts are Delivered 22, In Transit 8 and Delayed 4.

![Validation page](Week-02/Images/T4_validation_cards.png)

### Task 5: Latency, drift, lineage and roles
- Matched four consumers to the freshness they need (real-time, daily, near-real-time, weekly), with two costs of "always real-time".
- Schema drift: a new `Wagon_Type` column is carried on silently and widens `Shipments` to 9 columns, while renaming `Freight Charges (PKR)` breaks the Rename step.
- Wrote the lineage of 578,650 kg, the three places to check when the number looks too low, the roles in the BI ecosystem, and who owns each tier.

### Assumptions I made (Week 2)
- Task 3: the status values are trimmed and capitalised with `PROPER(TRIM())`, so `in Transit` and `IN TRANSIT` both become `In Transit`.
- Task 4: the road duplicates are removed on `ShipmentID` after the blank and TOTAL rows, so only the second `RD-505` goes.
- Task 4: the M code was written with the assistant's help and pasted into Power BI Desktop (Advanced Editor), where I ran it myself, and the validation numbers above come from that report.
- Task 2: scenario 9 (a manufacturer with six marts that cannot be reconciled) is classified as Hybrid, because the marts need an integrated layer on top.

---

## Repository structure

```
Data-Warehouse/
├── README.md
├── .gitignore
├── Week-01/
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── DWBI_W1_Su92-BSDSM-F23-019.pbix
│   ├── data/
│   │   ├── DWBI_W1_Messy_Sales_Log.csv
│   │   └── DWBI_W1_Regional_Sales.xlsx
│   └── Images/
│       ├── Architecture_Diagram-Task-04.png
│       ├── Finished-Report.png
│       ├── Model-View.png
│       └── Region-Fix.png
└── Week-02/
    ├── DWBI_W2_Task01_su92-bsdsm-f23-019.ipynb
    ├── DWBI_W2_Task02_su92-bsdsm-f23-019.ipynb
    ├── DWBI_W2_Task03_su92-bsdsm-f23-019.ipynb
    ├── DWBI_W2_Task04_su92-bsdsm-f23-019.ipynb
    ├── DWBI_W2_Task05_su92-bsdsm-f23-019.ipynb
    ├── DWBI_W2_Task04_PowerQuery_M.txt
    ├── DWBI_W2_su92-bsdsm-f23-019-Task-04.pbix
    ├── PakFreight_Activity_su92-bsdsm-f23-019.xlsx
    ├── 1_4_independent_marts.drawio
    ├── 1_4_dependent_marts.drawio
    ├── data/
    │   ├── marine_shipments.csv
    │   ├── rail_shipments.xlsx
    │   ├── road_shipments.csv
    │   └── PakFreight_Activity_STUDENT.xlsx
    └── Images/
        ├── independent.drawio.png
        ├── dependent.drawio.png
        ├── inmon_cif.drawio.png
        ├── kimball_bus.drawio.png
        └── T4_*.png  (Power BI screenshots)
```

## How to run

1. Clone the repository and open the notebooks from inside their week folder (`Week-01` or `Week-02`), so the paths `data/` and `Images/` work.
2. Install the requirements: `pip install pandas openpyxl jupyter`
3. Week 2, Task 3: close the activity workbook in Excel first. The notebook only reads it, it never overwrites it.
4. Open the `.pbix` files with **Power BI Desktop** (Windows). If the data path breaks, go to Home, Transform data, Data source settings and point to the `data/` folder of that week.

## Tools used

- Python 3, pandas, openpyxl, Jupyter Notebook
- Excel (formulas for the Week 2 staging sheets)
- Power BI Desktop (Power Query, M code, Model view, Report view)
- draw.io for the architecture diagrams
- Git and GitHub
