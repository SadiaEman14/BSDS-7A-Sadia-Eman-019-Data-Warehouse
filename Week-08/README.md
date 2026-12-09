# Week 8: Agentic BI (PakFreight)

| | |
|---|---|
| **Submitted To** | Sir Usmar Haider |
| **Submitted By** | Sadia Eman Abdul Ghafoor |
| **Roll No** | Su92-BSDSM-F23-019 |
| **Section** | BSDS-7A |
| **Course** | Data Warehousing & Business Intelligence |

It is the first Monday in April. The PakFreight report pack has been live since Week 7 — fourteen pages, forty users, filterable by mode, lane, status and customer, refreshed nightly, correct. In March it was opened twice, both times to screenshot a chart for somebody else's deck. Cost per kilogram moved from **8.3090 to 8.3820 (+0.0730, +0.88%)** and nobody said a word, because a dashboard answers questions somebody already thought to ask, and only when somebody looks. This week is **push, not pull**: a monitoring agent that watches a number, notices a breach, drills the dimensions to find the slice that caused it, writes the explanation, and then states what it could not establish.

| Task | Topic | File |
|---|---|---|
| 1 | The tool registry — four tools, read-only enforced | [`Task-01`](Task-01.ipynb) |
| 2 | The scorecard — four KPIs, four states, two measures I wrote myself | [`Task-02`](Task-02.ipynb) |
| 3 | The loop — observe, then decompose, turn two depending on turn one | [`Task-03`](Task-03.ipynb) |
| 4 | Separate mix from rate, and make them reconcile to the move | [`Task-04`](Task-04.ipynb) |
| 5 | The volume floor, and the claim it takes away from you | [`Task-05`](Task-05.ipynb) |
| 6 | The honest report — and the kilograms I could not place | [`Task-06`](Task-06.ipynb) |
| Lab | The monitoring agent, end to end | [`Lab-Agent-Python`](Lab-Agent-Python.ipynb) |
| Agent | The tool registry, the loop and the stopping condition | [`agent.py`](agent.py) |
| Contract | The semantic layer, all four measures | [`measures.yaml`](measures.yaml) |
| Scorecard | Four KPIs, actual, target, variance, state | [`kpi_scorecard.csv`](kpi_scorecard.csv) |
| Log | Every tool call in order, written as the loop ran | [`agent_log.md`](agent_log.md) |
| Report | The breach, the cause, what could not be established | [`exception_report.md`](exception_report.md) |
| Workbook | All six tasks, the scorecard and the twelve checks | [`W8_Agent_Su92-BSDSM-F23-019.xlsx`](W8_Agent_Su92-BSDSM-F23-019.xlsx) |
| Audit log | This audit, point by point against Sir's brief | [`AUDIT_LOG.md`](AUDIT_LOG.md) |

### Task 1: The tool registry
- Four tools, and nothing else: `read_schema()`, `query_measure(metric, by, period)`, `run_sql(select_only, row_cap)` and `write_file(path, text)`. The agent has no `open()` on a fact file and no second definition of any measure.
- `run_sql` refuses an UPDATE, a DELETE and a DROP by the function itself, before any database is touched. A SELECT runs and returns the three modes (240 Marine, 300 Rail, 660 Road rows).
- `query_measure` reads `measures.yaml` on every call — the SQL, the LEFT join, the floor of 10 and the thresholds all come from the contract.
- **What an agent actually is (L15):** an agent has four parts — a model, tools, context and a stopping condition — and **the model is not the agent**. The model only chooses the next call; the tools, the context (`read_schema()` plus `measures.yaml` plus the log so far) and `should_stop()` do the rest. The star is the accuracy ceiling: the grain decides what "by mode" can mean, the **surrogate keys** (`ModeKey`/`RouteKey`/`StatusKey`) are what join, and the Unknown member at -1 lets the agent count what it cannot place (14 rows, 195,150 kg) instead of dropping it. See Task-01, section 2.
- **The dimension-file quirk:** the headers list fewer columns than the data rows carry (DimMode's header has 2 columns, its rows have 6), and a plain `pd.read_csv` cannot be trusted with them — on pandas 2.x it fails with a ParserError, on pandas 3.x it reads silently and wrongly, so DimMode's ModeKey column comes back as "Low cost / slow" instead of 1, 2, 3, -1. I read the dimensions with the csv module, by column position, and keep only the first columns. The keys check out: RouteKey 1 is the Karachi -> Lahore lane (checked by key only), ModeKey 1/2/3 are Marine/Rail/Road, and StatusKey 3 is Delayed.

### Task 2: The scorecard
- I wrote the two missing measures first. `unknown_key_rate` counts distinct rows with RouteKey -1 **or** StatusKey -1, over rows loaded, amber 1.10, red 1.50. `load_reject_rate` counts rejected rows over rows extracted (1,284), amber 2.50, red 4.00.
- **The unknown-count decision:** a row counts once. 14 rows have no lane, 7 have no recognised status, no row has both (overlap 0), so the distinct count is 21 and the rate is **1.7500%**.
- The scorecard reads **8.3820 AMBER, 10.4167% AMBER, 1.7500% RED, 1.8692% GREEN** — two AMBER, one RED, one GREEN, exactly as the brief's self-check says. The ladder still reconciles: 1,284 = 1,200 + 24 + 60.
- The four planted defects, reproduced in code: dropping the 3 credit notes takes cost/kg to 8.4142 (AMBER to RED); counting the 7 unknown-status rows as delayed takes the delayed rate to exactly 11.0000% (AMBER to RED); reporting only the route unknowns takes the unknown-key rate to 1.1667% (RED to AMBER); counting the 60 duplicates as rejects takes the reject rate to 6.5421% (GREEN to RED).

### Task 3: The loop
- Turn 1 observed the move: cost per kg 8.3090 in February, 8.3820 in March, **+0.0730 (+0.88%)**.
- Turn 2 decomposed it by mode only because turn 1 returned a move — Rail's rate rose **+0.6634** while Marine fell 0.3017 and Road fell 0.8014, yet the total still went up.
- The stopping condition, stated in code before anything ran: stop when (a) the explanation reconciles, (b) the call cap of 12 is reached, or (c) the evidence does not support a claim. This run stopped on (a) and (c).

### Task 4: Separate mix from rate
- Rate effect **+0.1243**, mix effect **-0.0513**, and 0.1243 + (-0.0513) = **+0.0730** exactly, asserted in code. Rates drove the rise; freight moving onto cheaper Road partly masked it.
- Rail's rate contribution alone is +0.3385, more than four times the whole move — Rail is half the tonnage and its rate rose 0.6634.
- **The trap:** Road's `share x rate` contribution is **+0.6645** and the three contributions sum exactly to the move — but Road's rate **fell** by 0.8014 per kg. Road contributes only because its share of tonnage rose 10.9 points. `share x rate` fuses two separate causes into one column, so the column cannot say which one happened. That sentence is arithmetically perfect and still not an explanation.

### Task 5: The volume floor
- With no floor, the top riser reads **+3.2175 per kg — off one February shipment**. Thirteen of February's 20 lanes carry exactly one shipment. That ranking is shown as a diagnostic only; it is not a finding and no lane from it appears in the exception report.
- The floor is 10, enforced **inside `query_measure()`**, so the lane call is refused for February and for March alike, before any number is computed.
- **Lanes clearing a 10-shipment floor in both months: 0.** Lane-level month-on-month attribution is not supportable on this data, and saying so is the deliverable. The log records the attempt, the floor, and the decision not to claim.

### Task 6: The honest report
- **The breach is the Unknown-key rate: 1.7500% against a target of 1.00% — RED.** Cost per kg also moved (+0.0730), which is AMBER — the move the agent was built to notice, not a breach of the red threshold.
- **The cause, with its arithmetic:** rate +0.1243, mix -0.0513, sum +0.0730. Rail's rate is the cause, because Rail is half the tonnage.
- **What could not be established:** whether any single lane drove the rise. No lane is named in the report or in the log.
- **The kilograms I could not place: 195,150 kg on 14 rows, carrying PKR 1,649,500.** A further 7 rows could not be classified by status, and those rows have perfectly good lanes. The sentence "21 rows could not be attributed to a lane" is wrong: 14 rows could not be placed on a lane, and 7 rows could not be classified by status.

### Lab: the monitoring agent, end to end
- One call runs the whole loop and writes `kpi_scorecard.csv`, `agent_log.md` and `exception_report.md`.
- **The twelve workbook checks pass 12 / 12, and the full expected-results check passes 23 / 23** — the twelve are also written into the filled workbook [`W8_Agent_Su92-BSDSM-F23-019.xlsx`](W8_Agent_Su92-BSDSM-F23-019.xlsx), copied from the STUDENT file with its other sheets untouched — the two months, the by-mode table, the decomposition, the ceiling (Unknown members, credit notes, the INNER JOIN test: 8.3820 to 8.3812, dropping 195,150 kg), the volume floor, the dimensions (DimMode 4, DimRoute 21, DimStatus 4, DimDate 90), and the 31 March days present in the fact table.
- **Model use:** no language model chose the decomposition — it was chosen by the rate/mix formulas in `agent.py`. No API key was used. The +2 model bonus is not claimed.
- **The QuickCheck** is done on paper in class and is not submitted here; its six questions are answered in the notebooks — Q1 in Task-01, section 2; Q2 in Task-03 and Task-04; Q3 in Task-04, section 6 and the exception report; Q4 in Lab, section 4; Q5 in Task-05; Q6 in Task-06, section 7.

### How to run
1. Open the notebooks from inside `Week-08`, so the paths `data/` and `agent.py` work.
2. Install the requirements: `pip install pandas openpyxl matplotlib jupyter`
3. Run the agent on its own with `python agent.py` from inside `Week-08` — it prints the move, the decomposition, the scorecard and the check counts, and writes the scorecard, the log and the report.
4. The notebooks were executed with a `ds_env` kernel (Python 3.12). The filled workbook is [`W8_Agent_Su92-BSDSM-F23-019.xlsx`](W8_Agent_Su92-BSDSM-F23-019.xlsx), copied from the STUDENT file; the original in `data/` is untouched. Its 12 checks are asserted in `agent.py` as `twelve_checks()`.
5. `measures.yaml` is completed in both places — the hand-in copy at `measures.yaml` and the contract copy at `data/measures.yaml`, byte-identical. Every other file in `data/` is verbatim from Sir, and the STUDENT workbook original in `data/` is untouched (the filled copy is `W8_Agent_Su92-BSDSM-F23-019.xlsx`).

### Assumptions I made (Week 8)
- The lab is done in Python, not Power BI, so there is no `.pbix`. `agent.py` is submitted in its place, as the brief asks for the loop in code.
- The two thresholds I chose myself are amber 1.10 / red 1.50 for the unknown-key rate and amber 2.50 / red 4.00 for the load reject rate, chosen with the defect magnitudes in hand (see Task-02).
- The mix effect uses March's rates, as the brief's formula requires. Using February's rates for the mix effect gives +0.0033 and does not reconcile, so that turn is wrong.
- The un-floored lane ranking in Task-05 is a diagnostic computed directly from the fact tables, not through `query_measure()`, and no lane from it is presented as a finding.
- The notebooks and `agent.py` were written with the assistant's help, and I ran them myself. The numbers above come from my runs.
- No language model chose the decomposition. The +2 model bonus is not claimed.
- `measures.yaml` is completed in both places (root hand-in copy and `data/` contract copy, identical); the other `data/` files are verbatim from Sir and the STUDENT workbook original in `data/` is untouched.
