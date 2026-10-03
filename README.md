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

## Repository structure

```
Data-Warehouse/
├── README.md
├── .gitignore
└── Week-01/
    ├── Task-01.ipynb
    ├── Task-02.ipynb
    ├── Task-03.ipynb
    ├── Task-04.ipynb
    ├── Task-05.ipynb
    ├── DWBI_W1_Su92-BSDSM-F23-019.pbix
    ├── data/
    │   ├── DWBI_W1_Messy_Sales_Log.csv
    │   └── DWBI_W1_Regional_Sales.xlsx
    └── Images/
        ├── Architecture_Diagram-Task-04.png
        ├── Finished-Report.png
        ├── Model-View.png
        └── Region-Fix.png
```

## How to run

1. Clone the repository and open the notebooks from inside the `Week-01` folder, so the paths `data/` and `Images/` work.
2. Install the requirements: `pip install pandas openpyxl jupyter`
3. Open the `.pbix` file with **Power BI Desktop** (Windows).

## Tools used

- Python 3, pandas, openpyxl, Jupyter Notebook
- Power BI Desktop (Power Query, Model view, Report view)
- draw.io for the architecture diagram
- Git and GitHub
