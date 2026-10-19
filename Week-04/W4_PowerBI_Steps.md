# Week 4 Power BI lab: steps and DAX (PakFreight star)

Save as `W4_Su92-BSDSM-F23-019.pbix` and keep it in the `Week-04` folder with the other files. Fill the T4 register first, then follow these steps. Every number below was already checked in `Lab-PowerBI-Python.ipynb`.

## 1. Load the six tables (no relationships yet)
**Home > Get data > Text/CSV**, once for each file in `data/star/`: `FactShipment`, `DimCity`, `DimDate`, `DimRoute`, `DimMode`, `DimStatus`. Choose **Load** (do not combine them). Row counts: 34, 15, 28, 21, 4, 4.

## 2. Turn autodetect off
**File > Options and settings > Options > Current File > Data Load**: untick **Autodetect new relationships** and **Update or delete relationships when refreshing data**. If any relationship already exists in Model view, delete it. All six are built by hand.

## 3. Check the keys
In Model view, every `*Key` column must be **Whole Number** (change it in Power Query if not). In Power Query, `DimCity[CityKey]` must show 15 distinct, 15 unique, 0 empty.

## 4. Build the six relationships (Model view > Manage relationships > New)
Each one is **Many to one (*:1)** with **Cross-filter direction: Single**. The dimension is the left side.

| # | One side | Many side | Active |
|---|---|---|---|
| 1 | `DimDate[DateKey]` | `FactShipment[DateKey]` | Yes |
| 2 | `DimCity[CityKey]` | `FactShipment[OriginCityKey]` | Yes |
| 3 | `DimCity[CityKey]` | `FactShipment[DestCityKey]` | **No** (untick Make this relationship active) |
| 4 | `DimRoute[RouteKey]` | `FactShipment[RouteKey]` | Yes |
| 5 | `DimMode[ModeKey]` | `FactShipment[ModeKey]` | Yes |
| 6 | `DimStatus[StatusKey]` | `FactShipment[StatusKey]` | Yes |

Result: **five solid lines and one dashed line**, no relationship set to Both. Do not create anything from `DimRoute` to `DimCity`.

## 5. The two city roles (my T4 answer 1)
Leave relationship 3 inactive and use it only in this measure (after step 7):
```DAX
Weight to Destination City =
CALCULATE ( [Total Weight],
            USERELATIONSHIP ( FactShipment[DestCityKey], DimCity[CityKey] ) )
```
Add the justification as a **text box on the report page**: "One DimCity, origin by default, destination only through USERELATIONSHIP in a measure. Six relationships, five active, one inactive."

## 6. Date table
Select `DimDate` > **Table tools > Mark as date table** > column `FullDate`. Select `DimDate[MonthName]` > **Column tools > Sort by column > MonthNumber**.

## 7. Measures (Home > New measure, one at a time)
```DAX
Total Weight     = SUM ( FactShipment[WeightKG] )
Total Cost       = SUM ( FactShipment[FreightCostPKR] )
Shipment Count   = SUM ( FactShipment[ShipmentCount] )
Cost per KG      = DIVIDE ( [Total Cost], [Total Weight] )
Distinct Cities  = DISTINCTCOUNT ( FactShipment[OriginCityKey] )
```
Expected: 578,650, 4,808,000, 34, **8.31** and 8. Create each measure with its own **New measure** click (typing a second formula over the first one overwrites it). For T7 check 10 add one more measure:
```DAX
Origin Provinces = COUNTROWS ( SUMMARIZE ( FactShipment, DimCity[Province] ) )
```
It reads **4**. Do not use `CROSSFILTER ... Both` here: on a bare card the fact has no filter to pass on, so it counts all 6 provinces. (Or read it from the matrix: four province rows have a weight.)

## 8. Hide the keys
Right-click > **Hide in report view**: all six `*Key` columns on `FactShipment`, `CityKey`, `DateKey`, `RouteKey`, `ModeKey`, `StatusKey` on the dimensions, and `OriginCityKey` and `DestCityKey` on `DimRoute`. Leave `ShipmentID` visible.

## 9. Report page
- **Matrix:** rows `DimCity[Province]`, columns `DimDate[MonthName]`, values `Total Weight`.
- **Slicer:** `DimMode[ModeName]`.
- **Cards:** `Total Weight`, `Total Cost`, `Shipment Count` and `Origin Provinces` (set Display units to None so the numbers are not shown as 579K or 5M).
- **Table:** `ShipmentID`, `Total Weight`, `Cost per KG`.
- Click the slicer: every visual must respond, with no error. Road should give 76,900 kg.
- Optional second matrix with `Weight to Destination City` by `Province`: it must disagree with the first (four origin provinces, five destination provinces).

## 10. Read the 13 numbers for T7
| # | Check | Read it from | Expected |
|---|---|---|---|
| 1 to 5 | Relationships, `*:1`, Single, active, inactive | Model view | 6, 6, 6, 5, 1 |
| 6 | Rows in `FactShipment` | Card: `Shipment Count` (every row counts 1) | 34 |
| 7 | SUM of WeightKG | Card, no filters | 578,650 |
| 8 | SUM of FreightCostPKR | Card, no filters | 4,808,000 |
| 9 | Blank rows | Slicer on each dimension: no `(Blank)` | 0 |
| 10 | Distinct origin provinces | `Origin Provinces` card | 4 |
| 11 to 13 | Sindh, Punjab, Balochistan origin kg | Matrix rows | 484,350 / 44,100 / 44,100 |

## 11. Save and take the three screenshots
Save with Ctrl+S (the title bar shows the new "Last saved" time). Save these screenshots in the `ScreenShot` folder: `PBI_01_model_view` (Model view), `PBI_02_measures` (Data pane with the 7 measures) and `PBI_03_report_page` (the report page). `Task-04`, `Task-07` and the Lab notebook show them.

## If something is wrong (debug in this order: keys, relationships, measures, visuals)
| Symptom | Fix |
|---|---|
| Slicer does nothing | No relationship, or the line points the wrong way |
| `(Blank)` in a slicer | An unmatched fact key: route it to the Unknown member `-1` |
| A relationship became `*:*` | The dimension key is not unique: fix it in Power Query |
| Months sort April, August... | Sort `MonthName` by `MonthNumber` |
| `Origin Provinces` reads 6 | A `CROSSFILTER ... Both` measure on a bare card: use the `SUMMARIZE` version above |
| Cost per KG reads 8.06 | It averaged a ratio: use `DIVIDE([Total Cost], [Total Weight])` |