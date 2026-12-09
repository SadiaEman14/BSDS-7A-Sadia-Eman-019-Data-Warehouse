# Exception report — PakFreight, March 2026 (first Monday in April)

## 1. The breach

The breach is the **Unknown-key rate: 1.7500% against a target of 1.00% — RED**. Cost per kilogram also moved, from 8.3090 in February to 8.3820 in March (+0.0730, +0.88%), which is AMBER against its 8.31 target — the move the agent was built to notice, not a breach of the red threshold. Delayed rate is 10.4167% (AMBER) and the load reject rate is 1.8692% (GREEN).

| KPI | Actual | Target | Variance | State |
| --- | --- | --- | --- | --- |
| Cost per kg | 8.3820 | 8.3100 | 0.0720 | AMBER |
| Delayed rate | 10.4167 | 10.0000 | 0.4167 | AMBER |
| Unknown-key rate | 1.7500 | 1.0000 | 0.7500 | RED |
| Load reject rate | 1.8692 | 2.0000 | -0.1308 | GREEN |

## 2. The cause, with its arithmetic

Rate effect **+0.1243** per kg, mix effect **-0.0513** per kg, and 0.1243 + (-0.0513) = **+0.0730** per kg — exactly the observed move. Rates drove the rise, and Rail's rate is the cause, because Rail is half the tonnage: Rail rose +0.6634 per kg (8.7553 to 9.4187) while Marine fell 0.3017 and Road fell 0.8014. Freight moving onto cheaper Road partly masked it.

| period | ModeKey | Mode | kg | cost | share | rate |
| --- | --- | --- | --- | --- | --- | --- |
| Feb | 1 | Marine | 206,500 | 1,618,000 | 0.3569 | 7.8354 |
| Feb | 2 | Rail | 295,250 | 2,585,000 | 0.5102 | 8.7553 |
| Feb | 3 | Road | 76,900 | 605,000 | 0.1329 | 7.8674 |
| Mar | 1 | Marine | 4,349,000 | 32,764,000 | 0.2479 | 7.5337 |
| Mar | 2 | Rail | 8,947,750 | 84,276,000 | 0.5101 | 9.4187 |
| Mar | 3 | Road | 4,245,300 | 29,997,000 | 0.2420 | 7.0659 |

### What the decomposition does NOT say

Road's share x rate contribution is **+0.6645** per kg, and the three modes' contributions sum exactly to **+0.0730** per kg — the observed move. That is NOT an explanation. Road's rate **fell** by 0.8014 per kg (7.8674 to 7.0659); Road contributes only because its share of tonnage rose 10.9 points (13.29% to 24.20%). `share x rate` fuses two separate causes — a rate change and a mix change — into one column, so the column cannot say which one happened. An agent that reports "Road drove the rise" has done the arithmetic and stopped thinking.

## 3. What the agent could not establish

Whether any single lane drove the rise. The volume floor is 10 shipments, and **no lane clears it in both months** (February has 20 lanes and 13 of them carry exactly one shipment). The floor is enforced inside `query_measure()`, so the lane claim was refused by the tool and the stopping condition fired on it. Lane-level month-on-month attribution is **not supportable on this data**, and no lane is named in this report.

## 4. How many kilograms the agent could not place

**195,150 kg on 14 rows, carrying PKR 1,649,500, could not be placed on a lane** (RouteKey = -1). A further 7 rows could not be classified by status (StatusKey = -1), and those rows have perfectly good lanes. The two groups do not overlap, so the unattributed rows are 21 distinct rows in total — 14 that could not be placed on a lane and 7 that could not be classified by status. The sentence "21 rows could not be attributed to a lane" is wrong: it adds two different failures on two different axes and produces a number that describes neither.

Deleting those rows would have hidden the gap instead of reporting it. They stay in the fact table, on -1, and stay counted.

## Model use

No language model chose the decomposition — it was chosen by the rate/mix formulas in `agent.py`. No API key was used.
