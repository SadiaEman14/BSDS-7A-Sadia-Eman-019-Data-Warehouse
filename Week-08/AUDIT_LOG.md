# Audit log — Week 8, Agentic BI (PakFreight)

Sadia Eman Abdul Ghafoor, SU92-BSDSM-F23-019, BSDS-7A. Submitted to Sir Usmar Haider.

This file is the point-by-point audit of Week 8 against Sir's brief, read fresh on 2026-12-09 from
`sir-repo/week8/README.md`, `assignments/TASKS.md`, `assignments/W8_QuickCheck_12marks.md` and the
STUDENT workbook (Brief, Scorecard, Data Dictionary, Checks sheets). Every figure in it was
recomputed from `data/*.csv` in this pass, not copied from an earlier audit. Every point below was
checked by the check named in its row. Status is **done** unless marked **open**.

## Summary of this pass (2026-12-09, final audit)

Five small gaps were found and fixed in this pass, then the full list below was re-checked:

1. **Log rows were not labelled.** Turns 4–5 of `agent_log.md` listed mode rates as bare numbers
   (`[8.7553, 7.8674, 7.8354]`) with no mode attached. The workbook's T3 asks the log to show "the
   rows returned". `query_measure()` in `agent.py` now logs each group with its name and row count
   (e.g. `Rail 9.4187 (n=…)`, `Road 7.0659`, `Marine 7.5337`).
2. **`write_file` could write to the fact files.** The workbook's Brief says "Nothing in your code
   can write to the fact files", but `write_file(path, text)` accepted any path. The guard is now
   in the tool: `_write_text()` refuses anything under `data/`, `write_file()` logs the refusal,
   and Task-01, section 7 demonstrates the refusal and proves the fact file unchanged.
3. **The mean-of-ratios had no written explanation.** 7.7456 appeared only as a row in a check
   table. Lab, section 3 now explains it in writing: it gives a one-kilogram shipment the same
   weight as a ten-tonne one, so it answers a different question; cost per kg is SUM over SUM.
4. **The INNER JOIN danger had no written answer.** Lab, section 4 now answers QuickCheck Q4 in
   writing: 8.3820 → 8.3812 moves only eight ten-thousandths, so no threshold trips and no colour
   changes — which is exactly why it is more dangerous than a big move. A big move would be
   noticed; this one silently removes 195,150 kg.
5. **The QuickCheck was mentioned nowhere.** It is paper, in class, not submitted — but the repo
   never said so. Lab, section 1 and both READMEs now state that and map its six questions to the
   notebooks (Q1 Task-01 §2, Q2 Task-03/04, Q3 Task-04 §6 and the report, Q4 Lab §4, Q5 Task-05,
   Q6 Task-06 §7).

Earlier passes had already fixed: decomposition through `query_measure()` only (no direct fact
grouping), a 12-turn log with a specific reason for every next call, the lane name appearing only
in the Task-05 diagnostic, the filled workbook, the root README Week-8 section, the L15 agent
definition in Task-01, the Road trap in the exception report (via `agent.py`, never hand-edited),
and the completed `measures.yaml` identical in both places.

## Re-execution results (this pass)

- `python agent.py` from inside `Week-08`: Feb 8.3090 / Mar 8.3820 / move +0.0730, rate +0.1243 /
  mix −0.0513, scorecard AMBER / AMBER / RED / GREEN — **twelve checks 12 / 12, full checks 23 / 23**.
- All 7 notebooks re-executed in order (Task-01 … Task-06, Lab last) with
  `jupyter nbconvert --execute --inplace`: **7 / 7, 0 errors, 9 charts**, every code cell followed
  by an **Analysis:** markdown cell, every chart followed by an **Analysis:**.
- `agent_log.md` on disk is the Lab run: 12 turns, labelled rows returned, lane refusal at turn 10,
  stop at turn 11.
- `grep -R` for the top-riser lane name returns only Task-05.ipynb:125 (the required
  T5 diagnostic). No lane name in `agent.py`, `agent_log.md`, `exception_report.md`,
  `measures.yaml`, `kpi_scorecard.csv`, or any other notebook.
- `cmp measures.yaml data/measures.yaml` is clean (byte-identical); no unfinished markers in either.
- Filled workbook read back: Scorecard B4:B7 = 8.382, 10.4167, 1.75, 1.8692; D4:D7 = 0.072, 0.4167,
  0.75, −0.1308; E4:E7 = AMBER, AMBER, RED, GREEN; Checks C6:C17 = the twelve `twelve_checks()`
  answers. The STUDENT original in `data/` is untouched (its Scorecard B4 is still empty).
- Every file in `data/` is byte-identical to Sir's shipped file except `measures.yaml`, which is
  the completed contract in both places (see point 12).

## Point list

| # | Point (from Sir's brief) | File(s) | Check | Evidence / result | Status |
|---|---|---|---|---|---|
| 1 | Hand in `agent.py` — registry, loop, stopping condition; the code, not just output | `agent.py` | Read back + run standalone | Four tools, `should_stop()`, `run_agent()`; `python agent.py` prints move/decomposition/scorecard and writes all three outputs | done |
| 2 | Hand in `kpi_scorecard.csv` — 4 KPIs, actual, target, variance, state | `kpi_scorecard.csv` | Read back | `Cost per kg,8.3820,8.31,0.0720,AMBER` / `Delayed rate,10.4167,10.00,0.4167,AMBER` / `Unknown-key rate,1.7500,1.00,0.7500,RED` / `Load reject rate,1.8692,2.00,-0.1308,GREEN` | done |
| 3 | Hand in `agent_log.md` — every call in order, what came back, reason for next one, written as loop runs | `agent_log.md`, `agent.py` (`_log` writes file on every call) | Read back | 12 turns; labelled rows returned (fixed this pass, point 1 above); refusal turn 10, stop turn 11 | done |
| 4 | Hand in `exception_report.md` — breach, cause with arithmetic, what could not be established, kg not placed | `exception_report.md` | Read back | §1 breach Unknown-key 1.7500% RED; §2 rate +0.1243 / mix −0.0513 / sum +0.0730 with mode table; §3 lane not supportable; §4 195,150 kg on 14 rows, PKR 1,649,500 | done |
| 5 | Hand in `measures.yaml` — completed contract, all four measures | `measures.yaml`, `data/measures.yaml` | Read back + `cmp` | Four measures, no unfinished markers, byte-identical in both places | done |
| 6 | QuickCheck: paper, in class, closed book, 12 marks — NOT submitted in the repo | Lab §1, Week-08 README, root README | Grep `QuickCheck` | Stated in all three, with the Q1–Q6 → notebook mapping (fixed this pass) | done |
| 7 | Bands: Setup & hygiene 5, Scorecard 5, Decomposition 5, Honesty 5 = 20 | TASKS.md (brief) | Mapped to T1–T6 below | T1→5, T2→5, T3+T4→5, T5+T6→5 | done |
| 8 | Model bonus +2 reported separately, never added to the 20 | `agent_log.md`, `exception_report.md`, READMEs | Grep `+2` / `bonus` | "The +2 model bonus is not claimed" in log, report, Lab §8, both READMEs; no model chose the decomposition | done |
| 9 | No API key needed for full marks; having one earns none | `agent.py` docstring, log, report | Grep `No API key` | Stated in all three; no key used anywhere | done |
| 10 | Individual work | Week-08 README Assumptions | Read back | "The notebooks and `agent.py` were written with the assistant's help, and I ran them myself" | done |
| 11 | Model disclosure: if a model was used, say so in the log and show which decision it made; if not, say that instead | `agent_log.md` header, `exception_report.md` §Model use, `agent.py` docstring | Read back | "No language model chose the decomposition — it was chosen by the rate/mix formulas in `agent.py`" in all three | done |
| 12 | `measures.yaml` location: the workbook Brief says `query_measure` must read `data/measures.yaml` | `agent.py` (`MEASURES_PATH`), both copies | `cmp` + run | Root copy read first, `data/` as fallback; both copies byte-identical completed contracts, so either path gives the same definitions | done |
| 13 | T1: four tools only, exact signatures `read_schema()`, `query_measure(metric, by, period)`, `run_sql(select_only, row_cap)`, `write_file(path, text)` | `agent.py`, Task-01 §5 | `def` grep + read back | All four defined with exactly those signatures; docstring lists them as "the agent's entire surface" | done |
| 14 | T1: agent may not reach the files any other way | `agent.py` (`run_agent`, `mode_table`, `decomposition`, `scorecard`) | Grep for direct fact reads in loop code | Loop path uses only the four tools; `mode_table()` built only from `query_measure(by=DimMode)`; helpers `unknown_axes()`/`defects()`/`inner_join_demo()` are labelled notebook probes, not loop calls | done |
| 15 | T1: `run_sql` refuses anything not SELECT, in the tool, not in instructions | `agent.py` (`run_sql`), Task-01 §7 | Run: UPDATE/DELETE/DROP refused, SELECT runs | Refusal raised before any DB is touched; demonstrated in Task-01 §7 with stored output | done |
| 16 | T1: `run_sql` caps rows returned | `agent.py` (`run_sql`, `row_cap`) | Read back | `df.head(int(row_cap))`, default 100, "(capped)" noted in log | done |
| 17 | T1: `query_measure` reads `measures.yaml`, never hard-codes a measure | `agent.py` (`load_measures`, `query_measure`) | Read back + run with contract | Every call goes through `load_measures()`; unknown metric raises; non-LEFT joins refused | done |
| 18 | T1: log written as the loop runs, not reconstructed | `agent.py` (`_log` → `_write_text(LOG_PATH)` on every call) | Read back | `_log` writes the file on every call; `_LOGGING` gate keeps post-loop checks out of the log | done |
| 19 | T1: nothing in the code can write to the fact files | `agent.py` (`_write_text` guard, `write_file`), Task-01 §7 | Run: write to `data/` refused | Guard added this pass; Task-01 §7 demonstrates refusal and proves the fact file unchanged | done |
| 20 | Rule: every measure defined once, outside the agent | `measures.yaml`, `agent.py` | Grep measure formulas in code | `cost_per_kg` etc. appear only as contract lookups; `decomposition()` asserts expected values as checks, not as definitions | done |
| 21 | Rule: cost/kg is SUM over SUM, never mean of ratios | `measures.yaml` (`sql: SUM(FreightCostPKR) / SUM(WeightKG)`), Lab §3 | Recompute from CSVs | SUM/SUM Mar = 8.3820; mean of ratios = 7.7456, labelled the wrong one, explained in Lab §3 (fixed this pass) | done |
| 22 | Rule: joins LEFT, always | `measures.yaml` (`joins: LEFT` on all four), `agent.py` (refuses non-LEFT) | Read back + recompute | INNER JOIN to DimRoute demo: 8.3820 → 8.3812, drops 195,150 kg (Lab §4, `inner_join_demo()`); Q4 danger explained in Lab §4 (fixed this pass) | done |
| 23 | Rule: nothing dropped silently; Unknown −1 counted and reported as a number | `exception_report.md` §4, Task-02 §4, Task-06 | Recompute from CSVs | RouteKey −1: 14 rows / 195,150 kg / PKR 1,649,500; StatusKey −1: 7 rows; overlap 0 | done |
| 24 | Rule: credit notes are real business, not faults; do not drop them | Task-02 §8 (defect 1), `agent.py` `defects()` | Recompute from CSVs | 3 rows, 33,500 kg, PKR −283,000 kept; dropping them gives 8.4142, AMBER → RED | done |
| 25 | L15: agent has four parts — model, tools, context, stopping condition; the model is NOT the agent | Task-01 §2, `agent.py` docstring, Week-08 README, root README | Grep `four parts` / `model is not the agent` | Defined in all four places, each part mapped to this week | done |
| 26 | L15: grain, surrogate keys and Unknown member decide whether one can answer at all | Task-01 §2, `agent.py` docstring | Grep `surrogate` / `grain` / `Unknown` | Grain (one row per shipment leg), surrogate keys join, Unknown −1 lets the agent count what it cannot place; live evidence cell in Task-01 §2 | done |
| 27 | L16 / case: pull vs push — dashboard shows, agent notices | Week-08 README intro, root README Week-8 intro, Task-04 | Grep `pull` / `push` | "This week is push, not pull" in both READMEs; case figures (opened twice in March) in the intros | done |
| 28 | T2: two measures written for you; write the other two FIRST, before filling the scorecard | `measures.yaml` (comments), Task-02 §3 | Read back | `unknown_key_rate` and `load_reject_rate` written first, with threshold justifications in comments | done |
| 29 | T2: delayed rate over rows LOADED; reject rate over rows EXTRACTED (load_audit.csv, not the fact table) | Task-02 §5, `measures.yaml` | Read back + recompute | Denominators stated as a table: delayed 125/1,200; reject 24/1,284; ladder 1,284 = 1,200 + 24 + 60 | done |
| 30 | T2: thresholds chosen with defect magnitudes in hand (student-chosen for the two new measures) | `measures.yaml` comments, Task-02 §3 | Read back | Unknown-key amber 1.10 / red 1.50; load-reject amber 2.50 / red 4.00, each justified against the defect numbers | done |
| 31 | T2: `StatusKey = -1` is NOT a delay | `measures.yaml` note, Task-02 §5/§8 | Recompute | Delayed 125/1,200 = 10.4167%; counting −1 as delayed gives exactly 11.0000%, AMBER → RED | done |
| 32 | T2: decide IN WRITING whether a row with both keys −1 counts once or twice; check the data first | `measures.yaml` comment, Task-02 §4 | Read back + recompute | "A row counts ONCE"; overlap checked = 0, distinct = 14 + 7 = 21, rate 1.7500% | done |
| 33 | T2 self-check: two AMBER, one RED, one GREEN | `kpi_scorecard.csv`, Task-02 §5 | Read back | 8.3820 AMBER, 10.4167% AMBER, 1.7500% RED, 1.8692% GREEN | done |
| 34 | T3: observe the move, then decompose by mode; turn 2 must consume turn 1 | `agent.py` (`run_agent`), Task-03 §3–§4, `agent_log.md` | Read log turns 2–5 | Turn 2 Feb → turn 3 Mar (move +0.0730) → turns 4–5 by-mode, each reason naming the previous answer | done |
| 35 | T3: log makes the dependency visible — what was asked, what came back, why the next call was the right one | `agent_log.md` | Read back all 12 turns | Every turn has arguments, labelled result and a specific next-reason (labels fixed this pass) | done |
| 36 | T3: stopping condition stated in code BEFORE running | `agent.py` (`should_stop()`, defined before `run_agent()`) | Read back | (a) explanation reconciles, (b) call cap 12, (c) evidence does not support a claim; run stopped on (a) and (c) | done |
| 37 | T3 self-check: move +0.0730; Rail +0.6634 while Marine and Road fell | Task-03 §3–§4, Lab §5 chart | Recompute from CSVs | Rail 8.7553 → 9.4187 (+0.6634); Marine −0.3017; Road −0.8014; move +0.0730 | done |
| 38 | T4: rate effect +0.1243, mix effect −0.0513, sum +0.0730, asserted in code | `agent.py` (`decomposition()`), Task-04 §3, `exception_report.md` §2 | Run + recompute | `assert abs((rate+mix) − move) < 0.00005` and exact-value assert; recomputed independently from CSVs: +0.1243 / −0.0513 / +0.0730 | done |
| 39 | T4: mix uses March rates; February rates for mix (+0.0033) is the wrong turn | `agent.py` (`decomposition()` docstring), Week-08 README Assumptions | Read back | Formula documented; Feb-rate mix gives +0.0033 and does not reconcile | done |
| 40 | T4 trap: "Road drove the rise, +0.6645" is NOT an explanation, in the report | `exception_report.md` §2 "What the decomposition does NOT say", Task-04 §6 | Read back + recompute | Road rate fell 0.8014; share rose 10.9 points; `share × rate` fuses two causes; contribution computed from the mode table in code, never typed in | done |
| 41 | T5: rank lanes with no floor; top riser (RouteKey 19) +3.2175 off 1 February shipment; 13 of 20 Feb lanes carry exactly one | Task-05 §3 (diagnostic only) | Recompute from CSVs | Top riser +3.2175, Feb n = 1; 13/20 exactly-one; table labelled "Diagnostic only, computed directly from the fact tables — NOT through `query_measure()`, and NOT presented as a finding" | done |
| 42 | T5: floor 10 enforced INSIDE `query_measure`, not in agent instructions | `agent.py` (`query_measure`, `FLOOR = 10`) | Read back + run | `by=DimRoute` refused in the tool before any number is computed, for Feb and Mar alike (Task-05 §4) | done |
| 43 | T5: lane claim does not appear anywhere in your output | All Week-08 files | `grep -R` for the top-riser lane name, `--exclude-dir=data` | Only hit: Task-05.ipynb:125 (the required diagnostic). Task-06 checks at runtime that NO `DimRoute` RouteName appears in report or log, without typing any lane name | done |
| 44 | T5: stopping condition fires on the floor; log records the attempt, the floor, the decision not to claim | `agent_log.md` turns 10–11, Task-05 §7 | Read back | Turn 10 REFUSED (volume floor 10), turn 11 STOP: evidence does not support a claim | done |
| 45 | T5: no lane clears a 10-shipment floor in both months — 0 | Task-05 §6, Lab §4 (full check 20) | Recompute from CSVs | 0 lanes ≥ 10 in both months | done |
| 46 | T6: breach = which KPI, actual, target, state | `exception_report.md` §1 | Read back | Unknown-key rate 1.7500% vs 1.00% target — RED (cost/kg move AMBER also stated, not presented as the breach) | done |
| 47 | T6: cause with arithmetic, reconciling to +0.0730 | `exception_report.md` §2 | Read back + recompute | Rate +0.1243, mix −0.0513, sum +0.0730; Rail is the cause (half the tonnage) | done |
| 48 | T6: what could not be established, and why | `exception_report.md` §3 | Read back | Lane question not supportable; floor in the tool; no lane named | done |
| 49 | T6: kilograms not placed — 195,150 kg on 14 rows, PKR 1,649,500 | `exception_report.md` §4 | Read back + recompute | Exact figures, recomputed from CSVs | done |
| 50 | T6: the sentence to get right — "21 rows could not be attributed to a lane" is WRONG; two axes kept apart | `exception_report.md` §4, Task-06 §7 | Read back | 14 could not be placed on a lane; 7 could not be classified by status and have perfectly good lanes; overlap 0; the wrong sentence appears only as the quoted wrong sentence | done |
| 51 | Expected results 1–23 (TASKS.md) | `agent.py` (`full_checks()`), Lab §4 | Run: 23 / 23 | All 23 asserted and passing; independently recomputed from Sir's CSVs in this pass (see verification below) | done |
| 52 | Workbook 12 checks | `agent.py` (`twelve_checks()`), Lab §3, filled workbook Checks C6:C17 | Run: 12 / 12 + read back workbook | All 12 asserted and passing; workbook answers match `twelve_checks()` exactly | done |
| 53 | Four planted defects, each flipping a colour | Task-02 §8, `agent.py` (`defects()`), Week-08 README | Recompute from CSVs | Credit notes 8.4142 AMBER→RED; status-as-delayed 11.0000% AMBER→RED; route-only 1.1667% RED→AMBER; duplicates-as-rejects 6.5421% GREEN→RED | done |
| 54 | Dimensions: DimMode 4, DimRoute 21, DimStatus 4, DimCity 15, DimDate 90, DimCustomer 41; March days present 31 | Lab §4 (full checks 21–23), Task-01 §4/§6 | Read back + recompute | All counts verified against `data/dims/`; dimension-file ragged-header quirk documented (headers list fewer columns than rows carry; read by column position) | done |
| 55 | Format: Jupyter notebooks in the Week-07 style; short markdown + chart analysis under every chart | Task-01…06, Lab | Notebook JSON check | Blue header box (Submitted To/By, Roll, Section) + blue task-title box; numbered sections; every code cell followed by **Analysis:**; 9 charts, each followed by **Analysis:**; 0 errors on re-execution | done |
| 56 | Root README has a Week-8 section, file tree and how-to-run, matching Weeks 1–7 style | `../README.md` | Read back | Contents entry, "Week 8: Agentic BI" section with task table and summaries, Week-08/ tree (including `AUDIT_LOG.md`), "Week-01 to Week-08" and the `python agent.py` line | done |
| 57 | Week-08 README complete and accurate | `README.md` | Read back | Task/file table (including Workbook and Audit log rows), per-task summaries, Lab summary, How to run, Assumptions (thresholds, March-rate mix, diagnostic-only ranking, model disclosure, both `measures.yaml` copies) | done |
| 58 | Filled workbook exists; Sir's original in `data/` untouched | `W8_Agent_Su92-BSDSM-F23-019.xlsx`, `data/PakFreight_W8_AgentLab_STUDENT.xlsx` | Read back both + `md5` compare of `data/` | Filled copy read back (see re-execution results); original Scorecard B4 still empty; all other `data/` files byte-identical to Sir's | done |
| 59 | No `.pbix` needed; lab is Python, loop is code | Week-08 README Assumptions, root README | Read back | "The lab is done in Python, not Power BI, so there is no `.pbix`. `agent.py` is submitted in its place" | done |
| 60 | QuickCheck Q1–Q6 answers present in the notebooks (paper itself not submitted) | Task-01 §2, Task-03/04, Task-04 §6, Lab §4, Task-05, Task-06 §7 | Grep + read back | Q1 four parts; Q2 total rises (Rail is half the tonnage); Q3 Road trap; Q4 INNER JOIN danger (written in Lab §4 this pass); Q5 floor in the tool; Q6 the sentence to get right | done |

## Independent recomputation (this pass, from Sir's shipped CSVs)

- Feb: 34 rows, 578,650 kg, PKR 4,808,000, cost/kg 8.3090. Mar: 1,200 rows, 17,542,050 kg,
  PKR 147,037,000, cost/kg 8.3820. Move +0.0730. Mean of ratios (Mar) 7.7456.
- Mode shares/rates Feb→Mar: Rail 51.02%→51.01%, 8.7553→9.4187 (+0.6634); Marine 35.69%→24.79%,
  7.8354→7.5337 (−0.3017); Road 13.29%→24.20%, 7.8674→7.0659 (−0.8014).
- Rate effect +0.1243, mix effect −0.0513, sum +0.0730.
- Status (Mar): Delivered 821, In Transit 247, Delayed 125, Unknown 7.
- RouteKey −1: 14 rows, 195,150 kg, PKR 1,649,500. StatusKey −1: 7 rows. Overlap 0.
- Credit notes: 3 rows, 33,500 kg, PKR −283,000. Dropping them: 8.4142.
- INNER JOIN DimRoute: 8.3812, drops 195,150 kg. Ladder: 1,284 = 1,200 + 24 + 60.
- Feb lanes 20, exactly-one 13, lanes ≥10 in both months 0. Top riser (RouteKey 19) +3.2175 off 1 Feb shipment.
- Dims: DimMode 4, DimRoute 21, DimStatus 4, DimCity 15, DimDate 90, DimCustomer 41. Mar days 31.

## Push status

**Not pushed, not committed.** `git status` in `my-repo` shows only modified root `README.md` and
untracked `Week-08/`. Sir's repo and Weeks 1–7 are untouched. Push awaits the user's review.
