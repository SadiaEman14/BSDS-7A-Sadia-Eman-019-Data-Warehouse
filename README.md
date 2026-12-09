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
- [Week 3: Fact and dimension tables (PakFreight)](#week-3-fact-and-dimension-tables-pakfreight)
- [Week 4: Star vs snowflake and Power BI relationships (PakFreight)](#week-4-star-vs-snowflake-and-power-bi-relationships-pakfreight)
- [Week 5: The ETL process (PakFreight)](#week-5-the-etl-process-pakfreight)
- [Week 6: Query optimization and data quality (PakFreight)](#week-6-query-optimization-and-data-quality-pakfreight)
- [Week 7: Integration, history and OLAP (PakFreight)](#week-7-integration-history-and-olap-pakfreight)
- [Week 8: Agentic BI (PakFreight)](#week-8-agentic-bi-pakfreight)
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
| 5 | Hands-on: my first live connection (Power BI) | [`Task-05.ipynb`](Week-01/Task-05.ipynb) and the [`.pbix` report](Week-01/DWBI_W1_Su92-BSDSM-F23-019-Task-05.pbix) |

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
| 1 | The three tiers, and what a warehouse must be | [`Task01`](Week-02/Task-01.ipynb) |
| 2 | Inmon, Kimball and the lifecycle | [`Task02`](Week-02/Task-02.ipynb) |
| 3 | Data Detective | [`Task03`](Week-02/Task-03.ipynb) and the [activity workbook](Week-02/PakFreight_Activity_su92-bsdsm-f23-019.xlsx) |
| 4 | Hands-on: one pipeline in Power BI | [`Task04`](Week-02/Task-04.ipynb), and the [`.pbix` report](Week-02/DWBI_W2_su92-bsdsm-f23-019-Task-04.pbix) |
| 5 | Latency, drift, lineage and the people | [`Task05`](Week-02/Task-05.ipynb) |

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

## Week 3: Fact and dimension tables (PakFreight)

The **PakFreight** case continues from Week 2: the flat `Shipments_Unified` table (34 rows, 578,650 kg, PKR 4,808,000) is split into one fact table and five dimensions, and the totals do not move. Every task is a separate Jupyter notebook, and the brief's Excel workbook is included too.

| Task | Topic | File |
|---|---|---|
| 1 | Fact, dimension, degenerate or drop? | [`Task01`](Week-03/Task-01.ipynb) |
| 2 | Declare the grain | [`Task02`](Week-03/Task-02.ipynb) |
| 3 | Additivity audit | [`Task03`](Week-03/Task-03.ipynb) |
| 4 | Build `DimCity` | [`Task04`](Week-03/Task-04.ipynb) |
| 5 | The other four dimensions | [`Task05`](Week-03/Task-05.ipynb) |
| 6 | Build `FactShipment` | [`Task06`](Week-03/Task-06.ipynb) |
| 7 | Reconcile | [`Task07`](Week-03/Task-07.ipynb) |
| Lab | The same star, built in Python (as allowed by sir) | [`Lab-PowerBI-Python`](Week-03/Lab-PowerBI-Python.ipynb), tables saved in [`star/`](Week-03/star/) |
| Workbook | All seven tasks in the brief's workbook, T7 reads **13 / 13** | [`W3_Star_su92-bsdsm-f23-019.xlsx`](Week-03/W3_Star_su92-bsdsm-f23-019.xlsx) |

### Task 1: Fact, dimension, degenerate or drop?
- Classified the 12 requested columns: **3 facts** (`Days_Late`, `Container_Count`, `Fuel_Surcharge_PKR`), **5 dimension attributes**, **1 degenerate dimension** (`Invoice_Number`) and **3 not stored** (`Discount_Percent`, `Cost_Per_Tonne_KM`, `Row_Inserted_Timestamp`), with the table and a one-line reason for each.
- The four tricky ones: the two ratios look like measurements but are not safe to sum, `Truck_Registration_No` looks like a degenerate key but earns its own `DimTruck`, and the timestamp is ETL audit data.
- Proved the ratio trap on the real data: the average of a per-row ratio is **8.06**, the ratio of two sums is **8.31** (a gap of 3.08%).

### Task 2: Declare the grain
- Grain of `FactShipment`: **One row per shipment leg dispatched by PakFreight, from one origin location to one destination location.** No "and", and the 34 rows carry 34 distinct `ShipmentID` values.
- Four new processes: fuel purchases (transaction), driver duty hours (transaction), customer complaints (**accumulating snapshot** with a **bridge table**) and daily stock at Lahore Dry Port (**periodic snapshot**, semi-additive).
- Reproduced the analyst's mistake: duplicating one `RD-501` row gives 35 rows and 585,150 kg (+6,500). He should have used a bridge table, and T7 check 1 catches it first.

### Task 3: Additivity audit
- Classified ten measures: 4 additive, 2 semi-additive (not across time) and 4 non-additive. For the non-additive ones the numerator and denominator are stored instead, and `AverageWeightPerShipment` is deleted.
- The board slide gets **8.31** (what a kilogram of freight really cost). The 8.06 measures the typical leg, not the typical kilogram.
- Roll-up test: summing cost and weight by mode and dividing gives 8.309 exactly, while averaging the three mode ratios gives 8.15 (wrong).

### Task 4: Build DimCity
- Conformed the **23 raw location strings into 14 cities** and added the reserved `-1` Unknown row. Karachi (5 strings) is `CityKey` 1.
- **Gwadar is in Balochistan.** Mapped to Sindh, Sindh / Marine reads 206,500 kg instead of 169,000, and the national total still reconciles, so nothing warns you. **Islamabad is its own territory (ICT)**, not Punjab.
- Answered the three judgement questions (merging a facility into its city, a blank province, and a new unmapped spelling).

### Task 5: The other four dimensions
- **The trap:** Remove Duplicates on the raw Origin and Destination gives **30** pairs. Conform to city keys first, then remove duplicates, and it gives **20** routes.
- `DimRoute` (20 + `-1`), `DimMode` (3 + `-1`), `DimStatus` (3 + `-1`) and `DimDate` (**28 rows**, 12 days with shipments and 16 quiet days).
- The average daily tonnage is **20,666 kg** over the real 28-day calendar, not 48,221 kg over the 12 active days.

### Task 6: Build FactShipment
- Ten columns: six integer keys, `ShipmentID` as the degenerate key and three measures. The keys come from left joins to the dimensions, never typed, and no descriptive text crosses into the fact.
- **Validation:** 34 rows, 578,650 kg, PKR 4,808,000, 34 legs, no row on a `-1` key and no orphan key.

### Task 7: Reconcile
- All **13 checks pass**. I also broke the model on purpose (Gwadar in Karachi, raw-text dedupe, a duplicated row, an averaged ratio) to show that the right checks turn red.

| Check | Result |
|---|---|
| Fact rows | 34 |
| Total weight | 578,650 kg |
| Total freight | PKR 4,808,000 |
| `DimCity` / `DimRoute` / `DimDate` | 14 / 20 / 28 (plus Unknown) |
| Sindh / Marine | 169,000 kg |
| Punjab / Road | 44,100 kg |
| Sindh, all modes | 484,350 kg |
| Fact rows on an Unknown key | 0 |
| Cost per kg | PKR 8.31 |

- The Khyber Pakhtunkhwa row of the province x mode matrix is zero because it is built on the origin city. PakFreight moved **61,900 kg into** Peshawar and Abbottabad, so "KP is not part of our network" would be false. This is a role-playing dimension.
- **What no check catches:** swapping two cities of the same province (Sukkur and Hyderabad) still gives 13 / 13. Reconciliation proves arithmetic, never meaning.

### Lab: the star in Python
- Sir allowed the Power BI lab to be done in Python. The lab notebook builds the five dimensions and `FactShipment`, checks the six relationships (many-to-one, exactly one inactive), defines the five measures (`Cost per KG` is a `DIVIDE` of two sums), builds the matrix and runs the 13 checks. The tables are saved in `star/`.
- **Bonus (role-playing dimension):** the destination view gives Khyber Pakhtunkhwa 61,900 kg, with one `DimCity` used twice (Option A) and with a second physical role table (Option B). I choose Option A: one conforming map, at the cost of an extra measure.
- The lab was done in Python and not in Power BI Desktop, so there is no `.pbix` file for Week 3.

### Assumptions I made (Week 3)
- T4: `IsPortCity` is **Yes** only for the seaport cities (Karachi, Gwadar). A dry port is not a seaport.
- T4: `Region` uses four values (South, Central, North, West), and `CityKey` is minted in the order of first appearance in the conforming map.
- T5: `DistanceBand` is not in the source data. I assumed Short under 300 km, Medium 300 to 900 km and Long over 900 km (approximate road distance). 5 February (Kashmir Day) is the only holiday in `DimDate`.
- T2 and T3: the figures for the new processes (six cargo categories, the stock numbers) are assumed, only to show the behaviour.
- The notebooks and the workbook formulas were written with the assistant's help, and I ran them myself. The numbers above come from my runs.


## Week 4: Star vs snowflake and Power BI relationships (PakFreight)

The **PakFreight** star from Week 3 is now judged and wired: is a snowflake worth it, and how should the six tables be connected in Power BI? The totals never move (34 rows, 578,650 kg, PKR 4,808,000). Every task is a separate Jupyter notebook, the brief's Excel workbook is filled in, and the Power BI file is included. Details: [`Week-04/README.md`](Week-04/README.md).

| Task | Topic | File |
|---|---|---|
| 1 | Hop count audit (star vs snowflake joins) | [`Task-01`](Week-04/Task-01.ipynb) |
| 2 | Snowflake `DimCity`, then justify it | [`Task-02`](Week-04/Task-02.ipynb) |
| 3 | Storage arithmetic | [`Task-03`](Week-04/Task-03.ipynb) |
| 4 | The relationship register | [`Task-04`](Week-04/Task-04.ipynb) |
| 5 | Cross-filter direction | [`Task-05`](Week-04/Task-05.ipynb) |
| 6 | When to snowflake | [`Task-06`](Week-04/Task-06.ipynb) |
| 7 | Reconcile (13 checks) | [`Task-07`](Week-04/Task-07.ipynb) |
| Lab | The star wired up, in Python (9 steps) | [`Lab-PowerBI-Python`](Week-04/Lab-PowerBI-Python.ipynb) |
| Power BI | The built report and the exact clicks and DAX | [`.pbix`](Week-04/W4_Su92-BSDSM-F23-019.pbix) and [`W4_PowerBI_Steps.md`](Week-04/W4_PowerBI_Steps.md) |
| Workbook | All seven tasks, T7 reads **13 / 13** | [`W4_Schema_su92-bsdsm-f23-019.xlsx`](Week-04/W4_Schema_su92-bsdsm-f23-019.xlsx) |

### Task 1: Hop count audit
- Counted the joins of 8 business questions in both schemas: **11 in the star, 16 in the snowflake**. Only 4 questions change (Q3, Q4, Q5, Q8); the other 4 stay the same.
- A join count does not say which schema is faster: the 5 extra joins are between tiny tables (15, about 6 and 2 rows).

### Task 2: Snowflake DimCity, then justify it
- Built `DimProvince` (5 provinces + Unknown), `DimCountry` (**1 row** excluding Unknown) and a normalized `DimCity`. My tables match the given snowflake files exactly.
- Three of the five provinces contain cities from two regions, so rebuilding the flat table returns 15 of 15 provinces but only **11 of 15 regions**.
- **Verdict: Flatten**, with five reasons that use my own numbers.

### Task 3: Storage arithmetic
- At 15 rows the snowflake is **68 bytes bigger**, because `DimProvince` (232) and `DimCountry` (72) cost more than the 176-byte dictionary they replace. It breaks even at 32 rows.
- Once encoded, the saving is exactly **4 bytes per row**: -0.113% of the fact table at 15 rows and 0.1% at 50,000,000 rows. Storage pays for a join only for a huge dimension with wide, high-cardinality text.

### Task 4: The relationship register
- Six relationships, all `* : 1` (measured from the data), all Single, **five active and one inactive** (`DimCity[CityKey]` to `FactShipment[DestCityKey]`). No orphan keys.
- Part B: answer 1, `USERELATIONSHIP` per measure: one `DimCity`, origin by default, destination only in a measure that asks for it.

### Task 5: Cross-filter direction
- **Single** for situations 1, 2, 5 and 6, **measure-level** for 3 and 4, and **Both** for none. I counted filter paths instead of assuming: Both on two dimensions gives 2 paths between the same pair, which is ambiguous.
- A mistake I made in Power BI and fixed: a `CROSSFILTER ... Both` card read 6 origin provinces instead of 4. `COUNTROWS ( SUMMARIZE ( ... ) )` gives the correct 4.

### Task 6: When to snowflake
- Flatten 2, Snowflake 3, Bridge 1. Snowflake only for an outrigger, a huge dimension with wide text, or a sub-dimension owned elsewhere; a multi-valued attribute needs a bridge.
- My test, two conditions that must both hold: the reason is real and structural, and the measured gain is bigger than the cost of the extra join.

### Task 7: Reconcile
- All **13 checks pass**: 6 / 6 / 6 / 5 / 1 relationships, 34 rows, 578,650 kg, PKR 4,808,000, 0 blank rows, 4 origin provinces, Sindh 484,350, Punjab 44,100, Balochistan 44,100.
- Diagnostics shown: origin provinces reading 5 instead of 4, Punjab and Balochistan both 44,100 (a real coincidence), and blank rows when a city is deleted.

### Lab: the star in Power BI and Python
- `Lab-PowerBI-Python.ipynb` does the nine steps of the lab guide in Python with the same six CSVs. The Power BI file is also built: 6 relationships (5 active, 1 inactive, all Single), date table sorted by `MonthNumber`, 7 measures, hidden keys, and one report page (Mode slicer, Province by month matrix, 4 cards, table, text box with the T4 answer). Screenshots are in `Week-04/ScreenShot/`.
- **Cost per KG is 8.31** (`DIVIDE` of two sums), not 8.06 (average of ratios). The Road slicer changes the matrix total to 76,900 kg.

### Assumptions I made (Week 4)
- T1: a "join" is one extra table beyond the fact, counted once per question. The star has a flat `Country` column for Q4.
- T2: keys are minted in order of first appearance (Sindh = 1); every table has an Unknown row at -1.
- T3: the snowflake is charged for both tables it adds (`DimProvince` and `DimCountry`). Counting only `DimProvince` would give +4 bytes at 15 rows, so the sign depends on counting every added table.
- T4: I use answer 1, so checks 1 to 5 read 6 / 6 / 6 / 5 / 1 (answer 2 would give 7 / 6 / 0).

## Week 5: The ETL process (PakFreight)

Weeks 2 to 4 built the PakFreight star by hand. Week 5 builds the machine that rebuilds it without me, so that tomorrow night's files load with no edits. The deliverable is **seventeen steps, in the right order, each with a name**. The totals never move on night one (34 rows, 578,650 kg, PKR 4,808,000). Every task is a separate notebook, the brief's Excel workbook is filled in, and the lab is done in **Python (pandas)**. Details: [`Week-05/README.md`](Week-05/README.md).

| Task | Topic | File |
|---|---|---|
| 1 | Defect census (10 defects, loud or quiet) | [`Task-01`](Week-05/Task-01.ipynb) |
| 2 | Stage ownership (Extract, Transform, Load, Violation) | [`Task-02`](Week-05/Task-02.ipynb) |
| 3 | Order the seventeen steps, defend three constraints | [`Task-03`](Week-05/Task-03.ipynb) |
| 4 | Row arithmetic (37, 35, 34) and reading the gap | [`Task-04`](Week-05/Task-04.ipynb) |
| 5 | The locale trap (12 date strings, two locales) | [`Task-05`](Week-05/Task-05.ipynb) |
| 6 | Loud or quiet (6 failures) | [`Task-06`](Week-05/Task-06.ipynb) |
| 7 | Definition of done (8 checks and the refresh test) | [`Task-07`](Week-05/Task-07.ipynb) |
| Lab | The ETL pipeline in Python, with the written part | [`Lab-ETL-Python`](Week-05/Lab-ETL-Python.ipynb) |
| Script | The same pipeline as one file | [`W5_Su92-BSDSM-F23-019.py`](Week-05/W5_Su92-BSDSM-F23-019.py) |
| Workbook | All seven tasks, T7 reads **8 / 8** and the refresh test **6 / 6** | [`W5_ETL_Su92-BSDSM-F23-019.xlsx`](Week-05/W5_ETL_Su92-BSDSM-F23-019.xlsx) |

### Task 1: Defect census
- **1 loud, 7 quiet, 1 both, and 1 row that is not a defect.** The loud one is the two rail title rows. The "both" is the date locale.
- Defect 10 (no mode column) is not a defect: the pipeline adds `ModeKey` from the source file.
- Counted from the files: 8 of 35 status values have stray spaces, 17 spellings of 3 statuses, 23 aliases for 14 cities.

### Task 2: Stage ownership
- Extract 2, Transform 4, Load 2, **Violation 4** (activities 2, 5, 10 and 12).
- Staging is never user-facing because it still holds duplicates, the TOTAL footer and unmatched keys. In Power Query the setting is *Enable load*.

### Task 3: Order the seventeen steps
- 3 Extract, 10 Transform and 4 Load steps. **10 run per source and 7 run once.** The rule is: shape, then text, then type, then keys.
- The price of breaking each constraint:

| Constraint | If broken |
|---|---|
| Rename before append | 20 columns instead of 7 |
| Trim before dedup | 36 rows and 591,550 kg on night two |
| Convert tons before append | 283,695.25 kg |

### Task 4: Row arithmetic
- Ladder: **37 landed**, **35 appended** (584,750 kg), **34 loaded** (578,650 kg).
- Each wrong total names its missing step: 283,695.25 is tons not converted, 584,750 is the duplicate `RD-505` kept, 661,650 is the TOTAL footer loaded.

### Task 5: The locale trap
- Under US settings **10 rows land in the wrong month, 1 is right by luck and 1 errors** (`13/02/2026`). Only the marine file is exposed (12 of the 34 loaded rows).
- Both totals still pass, because a date never enters a sum. The fix is an explicit format (`%d/%m/%Y`), and check 4 catches it if I forget.

### Task 6: Loud or quiet
- 1 loud, 4 quiet, 1 both. A double run gives 68 rows and 1,157,300 kg with no error, so most of the engineering effort goes into turning quiet failures into loud ones.

### Task 7: Definition of done
- **All 8 checks pass** on night one, and the `-1` count is 0 (I checked all 23 spellings against the alias map).
- **Refresh test on night two: 6 of 6 pass** with no step edited. The new `RD-513` row (Chaman Border) has no alias, so it stays in the fact table on key `-1` and is counted, not deleted.

| Measure | Night one | Night two |
|---|---|---|
| Rows in `FactShipment` | 34 | 35 |
| `SUM(WeightKG)` | 578,650 | 584,950 |
| `SUM(FreightCostPKR)` | 4,808,000 | 4,860,000 |
| Rows on a `-1` key | 0 | 1 |

![Refresh test, before and after](Week-05/ScreenShot/Refresh_test.png)

### Lab: the pipeline in Python
- The four items the brief asks for in place of the applied-steps pane: a named `STEPS` list that keeps every frame, `format="%d/%m/%Y"`, `drop_duplicates(subset=["ShipmentID"])`, and `how="left"` then `fillna(-1)`.
- Step lists: marine 7, rail 8, road 9. The eight checks are assertions in the script, and the published `FactShipment` is identical to the Week 4 file.

### Assumptions I made (Week 5)
- Lab done in Python, not Power Query, so there is no `.pbix`. The script is submitted in its place.
- Defect 9 (duplicates) is classed as **Conform**, because it decides that one real shipment is one row.
- I worked alone, so the workbook carries my roll number where the brief says team number.
- `night2` was opened only after all eight checks passed on night one.

## Week 6: Query optimization and data quality (PakFreight)

March closed and the volume went up thirty-five times. The dashboard was slow, the board had been told PakFreight served 46 customers (it has 40), and some rows could not be fixed by any transform. Week 5's rule, that nothing is dropped silently, becomes arithmetic this week:

```
rows extracted  =  rows loaded  +  rows rejected  +  rows removed as duplicates
      1,284     =    1,200     +        24        +          60
```

Every task is a separate notebook, the brief's Excel workbook is filled in, and the lab is done in **Python (pandas)**. Details: [`Week-06/README.md`](Week-06/README.md).

| Task | Topic | File |
|---|---|---|
| 1 | Carry-forward audit (15 claims, 3 true) | [`Task-01`](Week-06/Task-01.ipynb) |
| 2 | Profile before you touch (105 rule failures) | [`Task-02`](Week-06/Task-02.ipynb) |
| 3 | The reject contract (24 / 21 / 60 / 3) and the RejectLog schema | [`Task-03`](Week-06/Task-03.ipynb) |
| 4 | The reconciliation identity and four wrong totals | [`Task-04`](Week-06/Task-04.ipynb) |
| 5 | Four definitions of duplicate, and 46 vs 40 customers | [`Task-05`](Week-06/Task-05.ipynb) |
| 6 | Selectivity, the index, its cost on write, the join path | [`Task-06`](Week-06/Task-06.ipynb) |
| 7 | Definition of done (ten checks) and the `-1` counts | [`Task-07`](Week-06/Task-07.ipynb) |
| Lab | The dual-route load in Python | [`Lab-ETL-Python`](Week-06/Lab-ETL-Python.ipynb) |
| Script | The same pipeline as one file | [`W6_Su92-BSDSM-F23-019.py`](Week-06/W6_Su92-BSDSM-F23-019.py) |
| Workbook | All seven tasks, T7 reads **10 / 10** | [`W6_Quality_Su92-BSDSM-F23-019.xlsx`](Week-06/W6_Quality_Su92-BSDSM-F23-019.xlsx) |
| Tables | Fact (1,200 rows), reject table (24 rows) | [`FactShipment_March.csv`](Week-06/FactShipment_March.csv), [`RejectLog.csv`](Week-06/RejectLog.csv) |
| One page | In my own words | [`W6_OnePage_Su92-BSDSM-F23-019.docx`](Week-06/W6_OnePage_Su92-BSDSM-F23-019.docx) |

### Task 1: Carry-forward audit
- Claims 1, 5 and 10 are true. The other 12 are false and each has a number beside it.
- The two I was slowest on: the negatives (5 negative weights are errors, 3 negative costs are credit notes) and the business key (it gives 1,198 rows, not 1,200).

### Task 2: Profile
- All eight contract columns profiled before any transform. The rule failures add up to **105**.
- `StatusRaw` overstates its problem most: 25 strings, 6 after trim and case, only 7 rows fail.

### Task 3: Reject contract
- **24** rejected, **21** routed to Unknown, **60** removed as duplicates, **3** loaded untouched (the credit notes).
- My `RejectLog` schema has 8 columns: RejectID, RunTimestamp, SourceFile, SourceLine, FailedColumn, FailedValue, Reason, RawRecord, so a row can be fixed at the source and put through again.

### Task 4: Reconciliation
- Ladder by row, kilogram and rupee, with the identity at exactly zero.
- The four wrong students are reproduced in code: dedup before trim (1,212), rail tonnes never multiplied (8,603,247.75 kg), text weights loaded (1,209 rows) and an inner join that deleted the unresolved cities (1,186).

### Task 5: Duplicates
- The four definitions leave 1,212, 1,212, 1,200 and 1,198 rows. Definition 4 destroys two real consignment pairs.
- Customers: 46 in the registry, 46 in the fact, **40** businesses, 41 rows in `DimCustomer`. The duplication is in the dimension, so the weight and cost totals do not move.

### Task 6: Index and join path
- **DateKey** is the index I would build. `ShipmentID` is perfectly selective but never filtered, and `ModeKey` is filtered but has only 3 values.
- Cost on write: 1,200 index entries per index per load.
- Join path: star 1,200 probes, snowflake 3,600.

### Task 7: Definition of done
- **All 10 checks pass.** The `-1` counts are written as numbers: **14** rows on the Unknown city (Keti Bandar Jetty, Kotri Junction, Wagah Border, Taftan Crossing, Torkham Gate, Chaman Border) and **7** on the Unknown status (Held at Customs, RTO, Hold).
- Deleting the 14 city rows would have hidden 195,150 kg and left the dashboard green at 1,186 rows.

| Measure | Result |
|---|---|
| Rows in `FactShipment_March` | 1,200 |
| `SUM(WeightKG)` | 17,542,050 kg |
| `SUM(FreightCostPKR)` | PKR 147,037,000 |
| `DimCustomer` (excluding Unknown) | 40 |
| `DimDate` | 90 (the shipped file had 28) |

### Lab: the dual route in Python
- One append, then a split: rejects go to `RejectLog` with a reason, the rest is trimmed, deduplicated, conformed and keyed. Every step is named in the script (`STEPS`) and the ten checks are assertions.
- `DimCustomer` and `DimDate` had to be built (the shipped `DimDate` was a stale February file). They are saved in `Week-06/star/`.

### Assumptions I made (Week 6)
- Lab done in Python, not Power BI, so there is no `.pbix`. The script is submitted in its place.
- The brief says student 3's cost is also exact. On my data the nine text-weight rows carry PKR 1,081,500, so check 6 would move too. The weight is exact either way.
- A value such as `1.2e4` in a weight column is treated as text, not as a number.
- The optional February refresh was not run, because the February files are not in the data folder.

## Week 7: Integration, History and OLAP (PakFreight)

April closed with three things at once: a fourth carrier (ShaheenEx) that files **JSON** in grams with an integer status code, six customers who changed during the month, and a March figure the board had already seen. Loading April is the easy half. The hard half is loading it without moving a number that was already true: Punjab in March must still read 7,566,850 kg.

```
rows extracted  =  rows loaded  +  rows rejected  +  rows removed as duplicates
     1,805      =    1,700      +        35        +       70  (55 same ID + 15 cross-carrier)
```

Every task is a separate notebook, the brief's Excel workbook is filled in, and the lab is done in **Python (pandas)**. Details: [`Week-07/README.md`](Week-07/README.md).

| Task | Topic | File |
|---|---|---|
| 1 | The warehouse end to end, a fourth source across the tiers | [`Task-01`](Week-07/Task-01.ipynb) |
| 2 | Profile four sources against one contract (74 failures) | [`Task-02`](Week-07/Task-02.ipynb) |
| 3 | Reject, route, remove (35 / 38 / 70) and the RejectLog schema | [`Task-03`](Week-07/Task-03.ipynb) |
| 4 | The identity across four sources and four wrong totals | [`Task-04`](Week-07/Task-04.ipynb) |
| 5 | Slowly changing dimensions and the 883,350 kg | [`Task-05`](Week-07/Task-05.ipynb) |
| 6 | OLAP: roll-up, drill-down, slice, dice, pivot | [`Task-06`](Week-07/Task-06.ipynb) |
| 7 | Selectivity, the index and the aggregate table | [`Task-07`](Week-07/Task-07.ipynb) |
| 8 | Definition of done (twelve checks) | [`Task-08`](Week-07/Task-08.ipynb) |
| Lab | The integrated load in pandas, with the second-refresh test | [`Lab-ETL-Python`](Week-07/Lab-ETL-Python.ipynb) |
| Script | The same pipeline as one file | [`W7_Su92-BSDSM-F23-019.py`](Week-07/W7_Su92-BSDSM-F23-019.py) |
| Workbook | All eight tasks, T8 reads **12 / 12** | [`W7_Integration_Su92-BSDSM-F23-019.xlsx`](Week-07/W7_Integration_Su92-BSDSM-F23-019.xlsx) |
| Tables | Fact (1,700 rows), reject table (35), `DimCustomer` (47), Feb to April fact (2,934) | [`FactShipment_April.csv`](Week-07/FactShipment_April.csv), [`RejectLog_April.csv`](Week-07/RejectLog_April.csv), [`DimCustomer.csv`](Week-07/DimCustomer.csv), [`FactShipment_FebToApril.csv`](Week-07/FactShipment_FebToApril.csv) |
| One page | In my own words | [`W7_OnePage_Su92-BSDSM-F23-019.pdf`](Week-07/W7_OnePage_Su92-BSDSM-F23-019.pdf) |

### Task 1: The warehouse end to end
- Ten items placed across the five tiers. The two easy mistakes are the alias map (a transform helper, so Staging) and the 8.82 per kg (a BI measure, never stored).
- Grams to kilograms is a transform step, because extract must land what arrived and a rejected row must be able to start again from the original grams.

### Task 2: Profile
- Nine contract columns mapped across four sources. The failure counts add up to **74**, and 74 = 35 rejected + 38 routed + 1 removed as a duplicate.

### Task 3: Reject, route, remove
- **35** rejected, **38** routed to Unknown (city 18, status 9, customer 11), **70** removed, **2** removed as structural (the road file's blank line and TOTAL footer).
- The duplicate rule is scoped to a Road + Courier pair. Unscoped it destroys 9 real consignments and leaves 1,691 rows.

### Task 4: Reconciliation
- Ladder by row, kilogram and rupee with the identity at exactly zero.
- Four wrong pipelines reproduced in code: 1,710 rows (text weights loaded), 1,691 rows (unscoped dedup), 1,682 rows (unresolved cities deleted) and 8,979,894.75 kg (rail tonnes not converted).

### Task 5: Slowly changing dimensions
- All six changes are Type 2, so `DimCustomer` has **47** rows (41 current, 6 expired). `SignedUp` is a Type 1 correction. The one I defend hardest is **CU-116**, which moves into Punjab and hides inside the net.
- **883,350 kg** of March freight would change province under an overwrite. The Difference column shows only 552,900 kg because one customer moves in while two move out.

### Task 6: OLAP
- Ten figures read off the integrated model, all pass. Courier is a new mode at 31.22 PKR per kg and lifts the blended cost per kg from 8.38 (March) to **8.82**. Without Courier, April reads 8.46.
- The province x month aggregate has 12 occupied cells, and a Type 2 change makes it stale for every period the customer ever shipped in.

### Task 7: Index
- **DateKey** is the index I would build. Cost on write: 1,700 index entries per load.
- A join on `CustomerID` instead of `CustomerKey` grows the fact from 2,934 to 3,326 rows and counts 4,906,150 kg twice. No index fixes that.

### Task 8: Definition of done
- **12 of 12 pass.** The `-1` counts are written as numbers, **18 / 9 / 11**, with 16 raw values behind them. Deleting those 38 rows would have hidden 383,600 kg.

| Measure | Result |
|---|---|
| Rows in `FactShipment_April` | 1,700 |
| `SUM(WeightKG)`, April | 17,915,700 kg |
| `SUM(FreightCostPKR)`, April | PKR 158,037,000 |
| `DimCustomer` | 47 |
| `FactShipment_FebToApril` | 2,934 rows, 36,036,400 kg |
| Punjab, March | 7,566,850 kg (unchanged) |

### Lab: the integrated load in Python
- One append of four sources, then a split: rejects go to `RejectLog_April` with a reason, the rest is trimmed, deduplicated, conformed and keyed. `CustomerKey` is found by `CustomerID` **and** `ShipDate`, so March keeps its old keys.
- Second-refresh test: running the load again gives 1,700 April rows (not 3,400) and 47 `DimCustomer` rows (not 53).

### Assumptions I made (Week 7)
- Lab done in Python, not Power BI, so there is no `.pbix`. The script is submitted in its place.
- New lanes: `Corridor` and `DistanceBand` are my own best-fit values. Courier's `DimMode` attributes come from the JSON file's own description. April `IsHoliday` is No.
- CU-140 (a rename) is versioned as Type 2, which gives the 47 rows in the brief.
- Status codes 7 and 9 are not guessed. They stay on `-1` until the carrier explains them.
- The brief says student 1's cost is exact. On my data the ten text-weight rows carry PKR 996,500, so check 6 would also move. The weight is exact either way.

---

## Week 8: Agentic BI (PakFreight)

It is the first Monday in April. The PakFreight report pack has been live since Week 7 — fourteen pages, forty users, filterable by mode, lane, status and customer, refreshed nightly, correct. In March it was opened twice, both times to screenshot a chart for somebody else's deck. Cost per kilogram moved from **8.3090 to 8.3820 (+0.0730, +0.88%)** and nobody said a word, because a dashboard answers questions somebody already thought to ask, and only when somebody looks. This week is **push, not pull**: a monitoring agent that watches a number, notices a breach, drills the dimensions to find the slice that caused it, writes the explanation, and then states what it could not establish.

Every task is a separate notebook, the brief's Excel workbook is filled in, and the lab is done in **Python (pandas)**. Details: [`Week-08/README.md`](Week-08/README.md).

| Task | Topic | File |
|---|---|---|
| 1 | The tool registry — four tools, read-only enforced | [`Task-01`](Week-08/Task-01.ipynb) |
| 2 | The scorecard — four KPIs, four states, two measures I wrote myself | [`Task-02`](Week-08/Task-02.ipynb) |
| 3 | The loop — observe, then decompose, turn two depending on turn one | [`Task-03`](Week-08/Task-03.ipynb) |
| 4 | Separate mix from rate, and make them reconcile to the move | [`Task-04`](Week-08/Task-04.ipynb) |
| 5 | The volume floor, and the claim it takes away from you | [`Task-05`](Week-08/Task-05.ipynb) |
| 6 | The honest report — and the kilograms I could not place | [`Task-06`](Week-08/Task-06.ipynb) |
| Lab | The monitoring agent, end to end | [`Lab-Agent-Python`](Week-08/Lab-Agent-Python.ipynb) |
| Agent | The tool registry, the loop and the stopping condition | [`agent.py`](Week-08/agent.py) |
| Contract | The semantic layer, all four measures | [`measures.yaml`](Week-08/measures.yaml) |
| Scorecard | Four KPIs, actual, target, variance, state | [`kpi_scorecard.csv`](Week-08/kpi_scorecard.csv) |
| Log | Every tool call in order, written as the loop ran | [`agent_log.md`](Week-08/agent_log.md) |
| Report | The breach, the cause, what could not be established | [`exception_report.md`](Week-08/exception_report.md) |
| Workbook | All six tasks, the scorecard and the twelve checks, T12 reads **12 / 12** | [`W8_Agent_Su92-BSDSM-F23-019.xlsx`](Week-08/W8_Agent_Su92-BSDSM-F23-019.xlsx) |
| Audit log | This audit, point by point against Sir's brief | [`AUDIT_LOG.md`](Week-08/AUDIT_LOG.md) |

### Task 1: The tool registry
- Four tools, and nothing else: `read_schema()`, `query_measure(metric, by, period)`, `run_sql(select_only, row_cap)` and `write_file(path, text)`. The agent has no `open()` on a fact file and no second definition of any measure — every number it reports comes through `query_measure()`, which reads `measures.yaml` on every call.
- **What an agent actually is (L15):** four parts — a model, tools, context and a stopping condition — and the model is not the agent. The star is the accuracy ceiling: the grain, the **surrogate keys** and the Unknown member at -1 decide whether the agent can answer at all (Task-01, section 2).
- `run_sql` refuses an UPDATE, a DELETE and a DROP by the function itself, before any database is touched. A SELECT runs and returns the three modes (240 Marine, 300 Rail, 660 Road rows).
- The dimension-file quirk: the headers list fewer columns than the data rows carry, so a plain `pd.read_csv` cannot be trusted with them. I read the dimensions with the csv module, by column position, and keep only the first columns. The keys check out: RouteKey 1 is the Karachi -> Lahore lane (checked by key only), ModeKey 1/2/3 are Marine/Rail/Road, and StatusKey 3 is Delayed.

### Task 2: The scorecard
- I wrote the two missing measures first. `unknown_key_rate` counts distinct rows with RouteKey -1 **or** StatusKey -1, over rows loaded, amber 1.10, red 1.50. `load_reject_rate` counts rejected rows over rows extracted (1,284), amber 2.50, red 4.00.
- **The unknown-count decision:** a row counts once. 14 rows have no lane, 7 have no recognised status, no row has both (overlap 0), so the distinct count is 21 and the rate is **1.7500%**.
- The scorecard reads **8.3820 AMBER, 10.4167% AMBER, 1.7500% RED, 1.8692% GREEN** — two AMBER, one RED, one GREEN, exactly as the brief's self-check says. The ladder still reconciles: 1,284 = 1,200 + 24 + 60.
- The four planted defects, reproduced in code: dropping the 3 credit notes takes cost/kg to 8.4142 (AMBER to RED); counting the 7 unknown-status rows as delayed takes the delayed rate to exactly 11.0000% (AMBER to RED); reporting only the route unknowns takes the unknown-key rate to 1.1667% (RED to AMBER); counting the 60 duplicates as rejects takes the reject rate to 6.5421% (GREEN to RED).

### Task 3: The loop
- Turn 1 observed the move: cost per kg 8.3090 in February, 8.3820 in March, **+0.0730 (+0.88%)**.
- Turn 2 decomposed it by mode only because turn 1 returned a move — Rail's rate rose **+0.6634** while Marine fell 0.3017 and Road fell 0.8014, yet the total still went up.
- The log has **12 entries, no duplicates**: schema, February, March, by-mode February, by-mode March, the three remaining scorecard KPIs (the March cost per kg is reused from turn 3), the scorecard write, the refused lane call, stop, and the report write. Every entry says why the next call was chosen.
- The stopping condition, stated in code before anything ran: stop when (a) the explanation reconciles, (b) the call cap of 12 is reached, or (c) the evidence does not support a claim. This run stopped on (a) and (c).

### Task 4: Separate mix from rate
- Rate effect **+0.1243**, mix effect **-0.0513**, and 0.1243 + (-0.0513) = **+0.0730** exactly, asserted in code. Rates drove the rise; freight moving onto cheaper Road partly masked it.
- Rail's rate contribution alone is +0.3385, more than four times the whole move — Rail is half the tonnage and its rate rose 0.6634.
- **The trap:** Road's `share x rate` contribution is **+0.6645** and the three contributions sum exactly to the move — but Road's rate **fell** by 0.8014 per kg. Road contributes only because its share of tonnage rose 10.9 points. `share x rate` fuses two separate causes into one column, so the column cannot say which one happened. That sentence is arithmetically perfect and still not an explanation.

### Task 5: The volume floor
- With no floor, the top riser reads **+3.2175 per kg — off one February shipment**. Thirteen of February's 20 lanes carry exactly one shipment. That ranking is shown as an un-floored diagnostic only, not a claim; it is not a finding and no lane from it appears in the exception report.
- The floor is 10, enforced **inside `query_measure()`**, so the lane call is refused for February and for March alike, before any number is computed.
- **Lanes clearing a 10-shipment floor in both months: 0.** Lane-level month-on-month attribution is not supportable on this data, and saying so is the deliverable. The log records the attempt, the floor, and the decision not to claim.

### Task 6: The honest report
- **The breach is the Unknown-key rate: 1.7500% against a target of 1.00% — RED.** Cost per kg also moved (+0.0730), which is AMBER — the move the agent was built to notice, not a breach of the red threshold.
- **The cause, with its arithmetic:** rate +0.1243, mix -0.0513, sum +0.0730. Rail's rate is the cause, because Rail is half the tonnage.
- **What could not be established:** whether any single lane drove the rise. No lane is named in the report or in the log — the last cell of Task-06 checks that at runtime, reading every lane name from `DimRoute`.
- **The kilograms I could not place: 195,150 kg on 14 rows, carrying PKR 1,649,500.** A further 7 rows could not be classified by status, and those rows have perfectly good lanes. The sentence "21 rows could not be attributed to a lane" is wrong: 14 rows could not be placed on a lane, and 7 rows could not be classified by status.

### Lab: the monitoring agent, end to end
- One call runs the whole loop and writes `kpi_scorecard.csv`, `agent_log.md` and `exception_report.md`.
- **The twelve workbook checks pass 12 / 12, and the full expected-results check passes 23 / 23** — the two months, the by-mode table, the decomposition, the ceiling (Unknown members, credit notes, the INNER JOIN test: 8.3820 to 8.3812, dropping 195,150 kg), the volume floor, the dimensions (DimMode 4, DimRoute 21, DimStatus 4, DimDate 90), and the 31 March days present in the fact table. The twelve are also written into the filled workbook.
- **Model use:** no language model chose the decomposition — it was chosen by the rate/mix formulas in `agent.py`. No API key was used. The +2 model bonus is not claimed.
- **The QuickCheck** is done on paper in class and is not submitted here; its six questions are answered in the notebooks — Q1 in Task-01, section 2; Q2 in Task-03 and Task-04; Q3 in Task-04, section 6 and the exception report; Q4 in the Lab, section 4; Q5 in Task-05; Q6 in Task-06, section 7.

### Assumptions I made (Week 8)
- The lab is done in Python, not Power BI, so there is no `.pbix`. `agent.py` is submitted in its place, as the brief asks for the loop in code.
- The two thresholds I chose myself are amber 1.10 / red 1.50 for the unknown-key rate and amber 2.50 / red 4.00 for the load reject rate, chosen with the defect magnitudes in hand (see Task-02).
- The mix effect uses March's rates, as the brief's formula requires. Using February's rates for the mix effect gives +0.0033 and does not reconcile, so that turn is wrong.
- The un-floored lane ranking in Task-05 is a diagnostic computed directly from the fact tables, not through `query_measure()`, and no lane from it is presented as a finding.
- The notebooks and `agent.py` were written with the assistant's help, and I ran them myself. The numbers above come from my runs.
- No language model chose the decomposition. The +2 model bonus is not claimed.
- `measures.yaml` is completed in both places (root hand-in copy and `data/` contract copy, identical); the other `data/` files are verbatim from Sir and the STUDENT workbook original in `data/` is untouched.

---
## Repository structure

```
Data-Warehouse/
├── README.md
├── .gitignore
├── Week-01/
│   ├── README.md
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── DWBI_W1_Su92-BSDSM-F23-019-Task-05.pbix
│   ├── data/
│   │   ├── DWBI_W1_Messy_Sales_Log.csv
│   │   └── DWBI_W1_Regional_Sales.xlsx
│   └── Images/
│       ├── Architecture_Diagram-Task-04.png
│       ├── Finished-Report.png
│       ├── Model-View.png
│       └── Region-Fix.png
├── Week-02/
│   ├── README.md
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── DWBI_W2_su92-bsdsm-f23-019-Task-04.pbix
│   ├── PakFreight_Activity_su92-bsdsm-f23-019.xlsx
│   ├── data/
│   │   ├── PakFreight_Activity_STUDENT.xlsx
│   │   ├── marine_shipments.csv
│   │   ├── rail_shipments.xlsx
│   │   └── road_shipments.csv
│   └── Images/
│       ├── dependent.drawio.png
│       ├── independent.drawio.png
│       ├── inmon_cif.drawio.png
│       ├── kimball_bus.drawio.png
│       ├── T4_column_profile.png
│       ├── T4_column_profile_2.png
│       ├── T4_marine_steps.png
│       ├── T4_rail_steps.png
│       ├── T4_road_steps.png
│       ├── T4_shipments_steps.png
│       └── T4_validation_cards.png
├── Week-03/
│   ├── README.md
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── Task-06.ipynb
│   ├── Task-07.ipynb
│   ├── Lab-PowerBI-Python.ipynb
│   ├── W3_Star_su92-bsdsm-f23-019.xlsx
│   ├── data/
│   │   ├── Shipments_Unified.csv
│   │   ├── raw_locations.csv
│   │   └── PakFreight_W3_StarBuilder_STUDENT.xlsx
│   └── star/
│       ├── FactShipment.csv
│       ├── DimDate.csv
│       ├── DimCity.csv
│       ├── DimRoute.csv
│       ├── DimMode.csv
│       ├── DimStatus.csv
│       └── CityMap_conformed.csv
├── Week-04/
│   ├── README.md
│   ├── W4_PowerBI_Steps.md
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── Task-06.ipynb
│   ├── Task-07.ipynb
│   ├── Lab-PowerBI-Python.ipynb
│   ├── W4_Schema_su92-bsdsm-f23-019.xlsx
│   ├── W4_Su92-BSDSM-F23-019.pbix
│   ├── ScreenShot/
│   │   ├── PBI_01_model_view.png
│   │   ├── PBI_02_measures.png
│   │   └── PBI_03_report_page.png
│   └── data/
│       ├── Shipments_Unified.csv
│       ├── PakFreight_W4_SchemaLab_STUDENT.xlsx
│       ├── star/
│       │   ├── FactShipment.csv
│       │   ├── DimCity.csv
│       │   ├── DimDate.csv
│       │   ├── DimRoute.csv
│       │   ├── DimMode.csv
│       │   └── DimStatus.csv
│       └── snowflake/
│           ├── DimCity_Snowflaked.csv
│           ├── DimProvince.csv
│           └── DimCountry.csv
├── Week-05/
│   ├── README.md
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── Task-06.ipynb
│   ├── Task-07.ipynb
│   ├── Lab-ETL-Python.ipynb
│   ├── W5_Su92-BSDSM-F23-019.py
│   ├── W5_ETL_Su92-BSDSM-F23-019.xlsx
│   ├── ScreenShot/
│   │   └── Refresh_test.png
│   └── data/
│       ├── PakFreight_W5_ETLLab_STUDENT.xlsx
│       ├── alias_lookup.csv
│       ├── dims/
│       │   ├── DimDate.csv
│       │   ├── DimCity.csv
│       │   ├── DimMode.csv
│       │   ├── DimStatus.csv
│       │   └── DimRoute.csv
│       └── source/
│           ├── marine_shipments.csv
│           ├── rail_shipments.xlsx
│           ├── road_shipments.csv
│           └── night2/   (the same three files)
├── Week-06/
│   ├── README.md
│   ├── Task-01.ipynb
│   ├── Task-02.ipynb
│   ├── Task-03.ipynb
│   ├── Task-04.ipynb
│   ├── Task-05.ipynb
│   ├── Task-06.ipynb
│   ├── Task-07.ipynb
│   ├── Lab-ETL-Python.ipynb
│   ├── W6_Su92-BSDSM-F23-019.py
│   ├── W6_Quality_Su92-BSDSM-F23-019.xlsx
│   ├── W6_OnePage_Su92-BSDSM-F23-019.docx
│   ├── FactShipment_March.csv
│   ├── RejectLog.csv
│   ├── star/
│   │   ├── DimCustomer.csv
│   │   └── DimDate.csv
│   └── data/
│       ├── PakFreight_W6_QualityLab_STUDENT.xlsx
│       ├── alias_lookup.csv
│       ├── customers_master.csv
│       ├── dims/   (DimCity, DimDate, DimMode, DimRoute, DimStatus)
│       └── march/
│           ├── marine_march.csv
│           ├── rail_march.xlsx
│           └── road_march.csv
├── Week-07/
    ├── README.md
    ├── Task-01.ipynb  ...  Task-08.ipynb
    ├── Lab-ETL-Python.ipynb
    ├── W7_Su92-BSDSM-F23-019.py
    ├── W7_Integration_Su92-BSDSM-F23-019.xlsx
    ├── W7_OnePage_Su92-BSDSM-F23-019.pdf
    ├── FactShipment_April.csv
    ├── FactShipment_FebToApril.csv
    ├── RejectLog_April.csv
    ├── DimCustomer.csv
    ├── star/
    │   ├── DimDate.csv
    │   ├── DimRoute.csv
    │   └── DimMode.csv
    └── data/
        ├── PakFreight_W7_IntegrationLab_STUDENT.xlsx
        ├── alias_lookup.csv
        ├── customers_master.csv
        ├── customer_changes.csv
        ├── dims/   (DimCity, DimDate, DimMode, DimRoute, DimStatus)
        ├── carryforward/   (FactShipment_Feb, FactShipment_March, DimCustomer)
        └── april/   (marine, rail, road, courier_april.json)
└── Week-08/
    ├── README.md
    ├── Task-01.ipynb  ...  Task-06.ipynb
    ├── Lab-Agent-Python.ipynb
    ├── agent.py
    ├── measures.yaml
    ├── kpi_scorecard.csv
    ├── agent_log.md
    ├── exception_report.md
    ├── W8_Agent_Su92-BSDSM-F23-019.xlsx
    ├── AUDIT_LOG.md
    └── data/
        ├── PakFreight_W8_AgentLab_STUDENT.xlsx
        ├── FactShipment_Feb.csv
        ├── FactShipment_March.csv
        ├── kpi_scorecard_TEMPLATE.csv
        ├── load_audit.csv
        ├── measures.yaml
        └── dims/   (DimCity, DimDate, DimMode, DimRoute, DimStatus, DimCustomer)
```

## How to run

1. Clone the repository and open the notebooks from inside their week folder (`Week-01` to `Week-08`), so the paths `data/`, `Images/` and `ScreenShot/` work.
2. Install the requirements: `pip install pandas openpyxl matplotlib jupyter`
3. Week 2, Task 3: close the activity workbook in Excel first. The notebook only reads it, it never overwrites it.
4. Week 1, Week 2 and Week 4: open the `.pbix` files with **Power BI Desktop** (Windows). If the data path breaks, go to Home, Transform data, Data source settings and point to the `data/` folder of that week (Week 4 reads `data/star/`). Week 3 needs no Power BI, everything runs in Python. In Week 4 the notebooks already show the Power BI screenshots, so Power BI is only needed to open the `.pbix`. Week 5 needs no Power BI either: run the notebooks in order, or run the whole pipeline with `python W5_Su92-BSDSM-F23-019.py` from inside `Week-05`. Week 6 also needs no Power BI: run `py W6_Su92-BSDSM-F23-019.py` from inside `Week-06` to print the ladder, assert the ten checks and write the CSVs. Week 7 is the same: run `py W7_Su92-BSDSM-F23-019.py` from inside `Week-07` to print the ladder, assert the twelve checks, run the second-refresh test and write the CSVs. Week 8 needs no Power BI: run `python agent.py` from inside `Week-08` to print the move, decomposition and scorecard and write the outputs, asserting 12/12 and 23/23.

## Tools used

- Python 3, pandas, matplotlib, openpyxl, Jupyter Notebook
- Excel (formulas for the Week 2 staging sheets)
- Power BI Desktop (Power Query, M code, Model view, DAX measures, Report view)
- pandas ETL pipeline with named steps and assertion checks (Week 5, Week 6 and Week 7)
- draw.io for the architecture diagrams
- Git and GitHub
