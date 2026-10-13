# Data Warehouse & Business Intelligence: Week 3

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

Week 2 ended with one flat table, `Shipments_Unified` (34 rows, 578,650 kg, PKR 4,808,000). This week the **PakFreight** case splits it into **one fact table and five dimensions**, and the totals must not move by a single kilogram. Every task is a separate Jupyter notebook with my own tables, charts and explanations, and the brief's Excel workbook is included too.

| Task | Topic | File |
|---|---|---|
| 1 | Fact, dimension, degenerate or drop? | [`Task-01`](Task-01.ipynb) |
| 2 | Declare the grain | [`Task-02`](Task-02.ipynb) |
| 3 | Additivity audit | [`Task-03`](Task-03.ipynb) |
| 4 | Build `DimCity` | [`Task-04`](Task-04.ipynb) |
| 5 | The other four dimensions | [`Task-05`](Task-05.ipynb) |
| 6 | Build `FactShipment` | [`Task-06`](Task-06.ipynb) |
| 7 | Reconcile | [`Task-07`](Task-07.ipynb) |
| Lab | The same star, built in Python (as allowed by sir) | [`Lab-PowerBI-Python`](Lab-PowerBI-Python.ipynb), tables saved in [`star/`](star/) |
| Workbook | All seven tasks in the brief's workbook, T7 reads **13 / 13** | [`W3_Star_su92-bsdsm-f23-019.xlsx`](W3_Star_su92-bsdsm-f23-019.xlsx) |

### Task 1: Fact, dimension, degenerate or drop?
- Classified the 12 requested columns: **3 facts** (`Days_Late`, `Container_Count`, `Fuel_Surcharge_PKR`), **5 dimension attributes**, **1 degenerate dimension** (`Invoice_Number`) and **3 not stored** (`Discount_Percent`, `Cost_Per_Tonne_KM`, `Row_Inserted_Timestamp`), with the table and a one-line reason for each.
- The four tricky ones: the two ratios look like measurements but are not safe to sum, `Truck_Registration_No` looks like a degenerate key but earns its own `DimTruck`, and the timestamp is ETL audit data.
- Proved the ratio trap on the real data: the average of a per-row ratio is **8.06**, the ratio of two sums is **8.31** (a gap of 3.08%). Drew where every column lands in the star, and answered the three defence questions.

### Task 2: Declare the grain
- Grain of `FactShipment`: **One row per shipment leg dispatched by PakFreight, from one origin location to one destination location.** No "and", and the 34 rows carry 34 distinct `ShipmentID` values.
- Four new processes: fuel purchases (transaction), driver duty hours (transaction, the 14-day window belongs in the measure), customer complaints (**accumulating snapshot**, with a **bridge table** to shipments) and daily stock at Lahore Dry Port (**periodic snapshot**, semi-additive).
- Reproduced the analyst's mistake: duplicating one `RD-501` row gives 35 rows and 585,150 kg (+6,500). He broke the grain rule and should have used a bridge table. T7 check 1 catches it first.

### Task 3: Additivity audit
- Classified ten measures: 4 additive, 2 semi-additive (not across time) and 4 non-additive. For each non-additive one I stored the numerator and denominator instead, and `AverageWeightPerShipment` is deleted.
- The board slide gets **8.31** (what a kilogram of freight really cost). The 8.06 measures the typical leg, not the typical kilogram.
- Roll-up test: summing cost and weight by mode and dividing gives 8.309 exactly, while averaging the three mode ratios gives 8.15 (wrong).

### Task 4: Build DimCity
- Conformed the **23 raw location strings into 14 cities** (Karachi has 5 strings, five other cities have 2) and added the reserved `-1` Unknown row. Karachi is `CityKey` 1.
- **Gwadar is in Balochistan.** Mapped to Sindh, Sindh / Marine reads 206,500 kg instead of 169,000, and the national total still reconciles, so nothing warns you. **Islamabad is its own territory (ICT)**, not Punjab.
- Answered the three judgement questions: merging Pipri Marshalling Yard means the business plans by city, not by facility; a blank province drops 37,500 kg out of every province view; and a new spelling such as `KHI Port Trust` lands on `-1` until one row is added to the conforming map.

### Task 5: The other four dimensions
- **The trap:** Remove Duplicates on the raw Origin and Destination gives **30** pairs. Conform to city keys first and then remove duplicates and it gives **20** routes.
- `DimRoute` (20 + `-1`), `DimMode` (3 + `-1`), `DimStatus` (3 + `-1`) and `DimDate` (**28 rows**, 12 days with shipments and 16 quiet days).
- The average daily tonnage is **20,666 kg** over the real 28-day calendar, not 48,221 kg over the 12 active days. Mode stays its own dimension (putting it in `DimRoute` would grow 20 routes to 26 rows).

### Task 6: Build FactShipment
- Ten columns: six integer keys, `ShipmentID` as the degenerate key and three measures. The keys come from left joins to the dimensions, never typed, and no descriptive text crosses into the fact.
- **Validation:** 34 rows, 578,650 kg, PKR 4,808,000, 34 legs, no row on a `-1` key and no orphan key. The result is identical to the lab's `FactShipment.csv`.
- `IFERROR(..., -1)` keeps an unmapped row (one bad spelling would otherwise silently remove 18,000 kg) but hides the problem unless somebody watches the Unknown count.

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

| Origin province | Marine | Rail | Road | Total |
|---|---|---|---|---|
| Sindh | 169,000 | 295,250 | 20,100 | 484,350 |
| Punjab | 0 | 0 | 44,100 | 44,100 |
| Balochistan | 37,500 | 0 | 6,600 | 44,100 |
| Khyber Pakhtunkhwa | 0 | 0 | 0 | 0 |
| Islamabad ICT | 0 | 0 | 6,100 | 6,100 |
| **Total** | **206,500** | **295,250** | **76,900** | **578,650** |

- The Khyber Pakhtunkhwa row is zero because the matrix is built on the origin city. PakFreight moved **61,900 kg into** Peshawar and Abbottabad, so the number is correct but "KP is not part of our network" is a false conclusion. This is a role-playing dimension.
- **What no check catches:** swapping two cities of the same province (Sukkur and Hyderabad) still gives 13 / 13, because reconciliation proves arithmetic, never meaning.

### Lab: the star in Python
- Sir allowed the Power BI lab to be done in Python. [`Lab-PowerBI-Python.ipynb`](Lab-PowerBI-Python.ipynb) builds the five dimensions and `FactShipment`, checks the six relationships (all many-to-one, exactly one inactive), defines the five measures (`Cost per KG` is a `DIVIDE` of two sums), builds the Province x Mode matrix and runs the 13 checks. The tables are saved in [`star/`](star/).
- **Bonus (role-playing dimension):** the destination view gives Khyber Pakhtunkhwa 61,900 kg, the same with a `USERELATIONSHIP`-style join (Option A) and with a second physical role table (Option B). I choose Option A: one copy of `DimCity`, one conforming map, at the cost of an extra measure.
- The Power BI version (optional) is in [`W3_PowerQuery_M.txt`](W3_PowerQuery_M.txt) and [`W3_PowerBI_Steps.md`](W3_PowerBI_Steps.md). It is not required, because sir allowed Python.

### Assumptions I made (Week 3)
- T4: `IsPortCity` is **Yes** only for the seaport cities (Karachi, Gwadar). A dry port is not a seaport.
- T4: `Region` uses four values (South, Central, North, West), the same as Week 1.
- T4: `CityKey` is minted in the order of first appearance in the conforming map, so Karachi is 1.
- T5: `DistanceBand` is not in the source data. I assumed Short under 300 km, Medium 300 to 900 km and Long over 900 km (approximate road distance).
- T5: `Corridor` is built from the origin and destination regions, for example `South to Central`. 5 February (Kashmir Day) is flagged as the only holiday in `DimDate`.
- T2 and T3: the figures for the new processes (six cargo categories, the stock numbers) are assumed, only to show the behaviour.
- The notebooks and the workbook formulas were written with the assistant's help, and I ran them myself. The numbers above come from my runs.

## Folder structure

```
Week-03/
├── README.md
├── Task-01.ipynb
├── Task-02.ipynb
├── Task-03.ipynb
├── Task-04.ipynb
├── Task-05.ipynb
├── Task-06.ipynb
├── Task-07.ipynb
├── Lab-PowerBI-Python.ipynb
├── W3_Star_su92-bsdsm-f23-019.xlsx
├── W3_PowerQuery_M.txt
├── W3_PowerBI_Steps.md
├── data/
│   ├── Shipments_Unified.csv
│   ├── raw_locations.csv
│   └── PakFreight_W3_StarBuilder_STUDENT.xlsx
└── star/
    ├── FactShipment.csv
    ├── DimDate.csv
    ├── DimCity.csv
    ├── DimRoute.csv
    ├── DimMode.csv
    ├── DimStatus.csv
    └── CityMap_conformed.csv
```

## How to run

1. Clone the repository and open the notebooks from inside the `Week-03` folder, so the paths `data/` and `star/` work.
2. Install the requirements: `pip install pandas matplotlib jupyter`
3. Run `Task-01` to `Task-07` and the lab notebook from top to bottom. The lab notebook writes the star tables to `star/`.
4. Open the workbook in Excel. Type only in the cream cells; T7 marks itself.
5. The optional Power BI version: turn off "Autodetect new relationships" before drawing the six relationships by hand (see `W3_PowerBI_Steps.md`).

## Tools used

- Python 3, pandas, matplotlib, Jupyter Notebook
- Excel (`INDEX`/`MATCH`, `COUNTIF`, `SUMIFS`, `SUMPRODUCT`)
- Power Query M and DAX (optional, Power BI Desktop)
- Git and GitHub
