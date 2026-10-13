# Data Warehouse & Business Intelligence: Week 2

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

One case, **PakFreight**, runs through all five tasks. Marine, rail and road each keep their own file, and three teams reported three different totals for the same month. Every task is a separate Jupyter notebook with my own tables, diagrams and explanations.

| Task | Topic | File |
|---|---|---|
| 1 | The three tiers, and what a warehouse must be | [`Task01`](Task-01.ipynb) |
| 2 | Inmon, Kimball and the lifecycle | [`Task02`](Task-02.ipynb) |
| 3 | Data Detective | [`Task03`](Task-03.ipynb) and the [activity workbook](PakFreight_Activity_su92-bsdsm-f23-019.xlsx) |
| 4 | Hands-on: one pipeline in Power BI | [`Task04`](Task-04.ipynb), and the [`.pbix` report](DWBI_W2_su92-bsdsm-f23-019-Task-04.pbix) |
| 5 | Latency, drift, lineage and the people | [`Task05`](Task-05.ipynb) |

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

![Inmon CIF](Images/inmon_cif.drawio.png)

![Kimball Bus](Images/kimball_bus.drawio.png)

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

![Validation page](Images/T4_validation_cards.png)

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

## Folder structure

```
Week-02/
├── README.md
├── Task-01.ipynb
├── Task-02.ipynb
├── Task-03.ipynb
├── Task-04.ipynb
├── Task-05.ipynb
├── DWBI_W2_su92-bsdsm-f23-019-Task-04.pbix
├── PakFreight_Activity_su92-bsdsm-f23-019.xlsx
├── data/
│   ├── marine_shipments.csv
│   ├── rail_shipments.xlsx
│   └── road_shipments.csv
└── Images/
    ├── dependent.drawio.png
    ├── independent.drawio.png
    ├── inmon_cif.drawio.png
    ├── kimball_bus.drawio.png
    ├── T4_column_profile.png
    ├── T4_column_profile_2.png
    ├── T4_marine_steps.png
    ├── T4_rail_steps.png
    ├── T4_road_steps.png
    ├── T4_shipments_steps.png
    └── T4_validation_cards.png
```

## How to run

1. Open the notebooks from inside this folder, so the paths `data/` and `Images/` work.
2. Install the requirements: `pip install pandas openpyxl jupyter`
3. Task 3: close the activity workbook in Excel first. The notebook only reads it, it never overwrites it.
4. Open the `.pbix` with **Power BI Desktop** (Windows). If the data path breaks, go to Home, Transform data, Data source settings and point to the `data/` folder.

## Tools used

- Python 3, pandas, openpyxl, Jupyter Notebook
- Excel (formulas for the staging sheets)
- Power BI Desktop (Power Query, M code, Report view)
- draw.io for the diagrams
