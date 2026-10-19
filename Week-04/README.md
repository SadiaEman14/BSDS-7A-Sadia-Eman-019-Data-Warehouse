# Data Warehouse & Business Intelligence: Week 4

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

Week 4 is about the **shape** of the PakFreight model: star or snowflake, and how the tables are connected in Power BI. The data is the same as Week 3 (34 rows, **578,650 kg**, **PKR 4,808,000**) and the totals never move. Every task is a separate notebook, and the brief's Excel workbook is filled in too.

| Task | Topic | File |
|---|---|---|
| 1 | Hop count audit (star vs snowflake joins) | [`Task-01`](Task-01.ipynb) |
| 2 | Snowflake `DimCity`, then justify it | [`Task-02`](Task-02.ipynb) |
| 3 | Storage arithmetic | [`Task-03`](Task-03.ipynb) |
| 4 | The relationship register | [`Task-04`](Task-04.ipynb) |
| 5 | Cross-filter direction | [`Task-05`](Task-05.ipynb) |
| 6 | When to snowflake | [`Task-06`](Task-06.ipynb) |
| 7 | Reconcile (13 checks) | [`Task-07`](Task-07.ipynb) |
| Lab | The star wired up, done in Python (9 steps) | [`Lab-PowerBI-Python`](Lab-PowerBI-Python.ipynb) |
| Power BI | Exact clicks and DAX for the `.pbix` | [`W4_PowerBI_Steps.md`](W4_PowerBI_Steps.md) |
| Workbook | All seven tasks, T7 reads **13 / 13** | [`W4_Schema_su92-bsdsm-f23-019.xlsx`](W4_Schema_su92-bsdsm-f23-019.xlsx) |

## Task 1: Hop count audit
- Counted the joins for 8 business questions in both schemas: **11 joins in the star, 16 in the snowflake**.
- Only **4 of the 8** questions get longer (Q3, Q4, Q5, Q8). The other 4 do not change, so a bigger number in every row would be a guess, not a count.
- A join count does **not** tell you which schema is faster. The extra joins are between tiny tables (15, about 6 and 2 rows).

## Task 2: Snowflake DimCity, then justify it
- Built `DimProvince` (5 provinces + Unknown), `DimCountry` (**1 row** excluding Unknown) and a normalized `DimCity` (same 15 rows, `ProvinceKey` instead of two text columns). My result matches the given snowflake files exactly.
- **Finding:** Sindh, Balochistan and Punjab each contain cities from two regions, so `Region` belongs to the city, not the province. Rebuilding the flat table gives back 15 of 15 provinces but only **11 of 15 regions**.
- **Verdict: Flatten**, with five reasons that use my own numbers (11 vs 16 joins, 5 rows and 1 row tables, one writer, 11 of 15 regions, load order).

## Task 3: Storage arithmetic
- Model: 2 bytes per character, 4 bytes per key. Computed flat raw, flat encoded and snowflaked for 15, 1,000, 100,000, 5,000,000 and 50,000,000 rows.
- **At 15 rows the snowflake is bigger** (by 68 bytes): `DimProvince` (232 bytes) and `DimCountry` (72 bytes) cost more than the 176-byte dictionary they replace. It breaks even at 32 rows.
- **Per-row saving once encoded: exactly 4 bytes** (two pointers become one key).
- Against a fact table (100 times the dimension, 40 bytes a row) the saving is **-0.113% at 15 rows and 0.1% at 50,000,000 rows**. Storage is worth a join only for a huge dimension with wide, high-cardinality text.

## Task 4: The relationship register
- Six relationships, all `* : 1` (measured from the data), all Single, **five active and one inactive** (`DimCity[CityKey]` to `FactShipment[DestCityKey]`). No orphan keys.
- Part B: I use **answer 1, `USERELATIONSHIP` per measure**: one `DimCity`, origin by default, destination only in a measure that asks for it. The DAX is in the notebook.

## Task 5: Cross-filter direction
- Single for situations 1, 2, 5 and 6, **measure-level** for 3 and 4, and **Both for none**.
- I counted filter paths instead of assuming: with Both on two dimensions there are **2 paths** between the same pair (ambiguous, so Power BI refuses), and a second fact table can reach the first through a shared dimension.

## Task 6: When to snowflake
- Flatten 2, Snowflake 3, Bridge 1: tidier diagram and repeated Province are **Flatten**; route opening month is an **outrigger** (case 1); a 50 million-row table with 400-character text is **case 2**; nightly vs monthly loads is **case 3**; several hazard classes per shipment is a **Bridge** (case 4).
- My test (two conditions, both must hold): the reason must be real and structural, and the measured gain must be bigger than the cost of the extra join.

## Task 7: Reconcile
- **All 13 checks pass:** 6 / 6 / 6 / 5 / 1 relationships, 34 rows, 578,650 kg, PKR 4,808,000, 0 blank rows, 4 origin provinces, Sindh 484,350, Punjab 44,100, Balochistan 44,100.
- Shown on purpose: origin provinces reading 5 instead of 4 (Khyber Pakhtunkhwa only receives), and 6 from a bare `CROSSFILTER` card (a mistake I made in Power BI and fixed with `COUNTROWS ( SUMMARIZE ( ... ) )`), Punjab and Balochistan both 44,100 (a real coincidence), and blank rows appearing when a city is deleted.

### Lab: the star in Python
- [`Lab-PowerBI-Python.ipynb`](Lab-PowerBI-Python.ipynb) does the nine steps of the lab guide with the same six CSVs: keys, six relationships (`validate="many_to_one"`), the two city roles, the date table, five measures (the `.pbix` has two more for T4 and T5), hidden keys, the matrix with a Mode slicer, and the 13 checks.
- **Cost per KG is 8.31** (`DIVIDE` of two sums), not 8.06 (average of ratios). The Road slicer changes the matrix total to 76,900 kg.
- The Power BI file `W4_Su92-BSDSM-F23-019.pbix` is built: 6 relationships (5 active, 1 inactive, all Single), date table sorted by `MonthNumber`, 7 measures (`Total Weight`, `Total Cost`, `Shipment Count`, `Cost per KG`, `Distinct Cities`, `Weight to Destination City`, `Origin Provinces`), keys hidden, and one report page (Mode slicer, Province by month matrix, 4 cards, table, text box with the T4 answer). Exact clicks and DAX: [`W4_PowerBI_Steps.md`](W4_PowerBI_Steps.md).

### Assumptions I made (Week 4)
- T1: a "join" is one extra table beyond the fact, counted once per question. The star has a flat `Country` column for Q4.
- T2: keys are minted in order of first appearance (Sindh = 1); every table has an Unknown row at `-1`.
- T3: the snowflake is charged for **both** tables it adds (`DimProvince` and `DimCountry`). If only `DimProvince` were counted, the 15-row result would be +4 bytes (almost break-even), so the sign depends on counting every added table.
- T3: raw bytes for other row counts use the average of the real 15 rows.
- T4: the workbook expects six relationships with one inactive, so I use answer 1 (answer 2 would change checks 1 to 5 to 7 / 6 / 0).

## Folder

```
Week-04/
├── README.md
├── W4_PowerBI_Steps.md
├── Task-01.ipynb
├── Task-02.ipynb
├── Task-03.ipynb
├── Task-04.ipynb
├── Task-05.ipynb
├── Task-06.ipynb
├── Task-07.ipynb
├── Lab-PowerBI-Python.ipynb
├── W4_Schema_su92-bsdsm-f23-019.xlsx
├── W4_Su92-BSDSM-F23-019.pbix
├── ScreenShot/
│   ├── PBI_01_model_view.png
│   ├── PBI_02_measures.png
│   └── PBI_03_report_page.png
└── data/
    ├── Shipments_Unified.csv
    ├── PakFreight_W4_SchemaLab_STUDENT.xlsx
    ├── star/
    │   ├── FactShipment.csv
    │   ├── DimCity.csv
    │   ├── DimDate.csv
    │   ├── DimRoute.csv
    │   ├── DimMode.csv
    │   └── DimStatus.csv
    └── snowflake/
        ├── DimCity_Snowflaked.csv
        ├── DimProvince.csv
        └── DimCountry.csv
```

## How to run
1. Open the notebooks from inside the `Week-04` folder, so the `data/` and `ScreenShot/` paths work (the Power BI screenshots are shown in `Task-04`, `Task-07` and the Lab).
2. `pip install pandas matplotlib openpyxl jupyter`
3. Run the notebooks in order. Nothing is written back to `data/`.
