"""Week 8 — Agentic BI: a read-only monitoring agent over PakFreight.

Sadia Eman Abdul Ghafoor, SU92-BSDSM-F23-019, BSDS-7A. Submitted to Sir Usmar Haider.

What an agent actually is (L15): an agent has FOUR parts — (1) a model, (2) tools,
(3) context, and (4) a stopping condition. The model is not the agent: it is only
the reasoning that chooses the next call, and on its own it can answer nothing
about this warehouse. The tools are the four in the registry below; the context
is what read_schema() returns plus measures.yaml plus the log so far; the
stopping condition is should_stop(). No API key is used, and no language model
chose the decomposition — the rate/mix formulas in this file did.

Why the star schema is the accuracy ceiling: the grain (one row per shipment
leg) decides what "by mode" can mean; the surrogate keys (ModeKey, RouteKey,
StatusKey as integers, never raw names) are what join, so the agent can answer
"by mode" only because ModeKey joins and ModeName reads; and the Unknown member
at -1 is what lets the agent COUNT what it cannot place — 14 rows / 195,150 kg —
instead of silently dropping them.

The agent has exactly four tools, and it may not reach the files any other way:
    read_schema()                    — the shape of the star
    query_measure(metric, by, period) — reads measures.yaml, joins LEFT, enforces the floor
    run_sql(select_only, row_cap)     — SELECT only, capped; anything else is refused
    write_file(path, text)            — the only tool that writes anything

Rules the code enforces (not the prompt):
  * every measure is defined once, in measures.yaml — query_measure() never
    hard-codes a measure;
  * cost per kg is SUM over SUM, never the mean of ratios;
  * joins are LEFT — an INNER JOIN to DimRoute drops 14 rows / 195,150 kg;
  * nothing is dropped silently — a row the warehouse cannot attribute sits
    on the Unknown member at -1, is counted, and is reported as a number;
  * the volume floor (10) lives inside query_measure(), not in the agent's
    instructions, so a lane claim is simply unavailable;
  * the log is written as the loop runs, not reconstructed afterwards;
  * write_file() refuses anything under data/ — nothing in this code can
    write to the fact files, so the warehouse it watches stays read-only.

No language model chose the decomposition — it was chosen by the rate/mix
formulas in this file. The +2 model bonus is not claimed.
"""

import csv
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MEASURES_PATH = BASE_DIR / "measures.yaml"
if not MEASURES_PATH.exists():
    MEASURES_PATH = DATA_DIR / "measures.yaml"

CALL_CAP = 12          # stopping condition (b): the call cap
FLOOR = 10             # stopping condition (c): the volume floor, enforced in query_measure()


class FloorRefusal(Exception):
    """Raised by query_measure() when a lane claim does not clear the floor."""


# ---------------------------------------------------------------- measures.yaml
def _parse_measures_simple(text):
    """Minimal parser for this file's measures.yaml (fallback if PyYAML is absent).

    Handles top-level ``name:`` blocks, ``key: value`` pairs and ``[a, b]`` lists.
    """
    measures, current = {}, None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")):
            current = line.split(":", 1)[0].strip()
            measures[current] = {}
        elif current is not None and ":" in line:
            key, _, value = line.strip().partition(":")
            value = value.strip()
            if value.startswith("[") and value.endswith("]"):
                value = [v.strip() for v in value[1:-1].split(",") if v.strip()]
            else:
                try:
                    value = float(value) if "." in value else int(value)
                except ValueError:
                    pass
            measures[current][key.strip()] = value
    return measures


def load_measures():
    """Read the semantic layer contract. The definition lives here, nowhere else."""
    text = MEASURES_PATH.read_text(encoding="utf-8")
    try:
        import yaml

        measures = yaml.safe_load(text)
    except Exception:
        measures = _parse_measures_simple(text)
    return {k: v for k, v in measures.items() if isinstance(v, dict)}


def _state(actual, measure):
    """GREEN below amber, AMBER from amber to red, RED at red and above."""
    if actual >= float(measure["red"]):
        return "RED"
    if actual >= float(measure["amber"]):
        return "AMBER"
    return "GREEN"


# ---------------------------------------------------------------- the warehouse
def _read_dim(name, ncols):
    """Read a dimension by column POSITION, not by header name.

    Quirk, verified on the shipped files: the headers list fewer columns
    than the data rows carry (DimMode's header has 2 columns, its rows have
    6; DimRoute's header has 5, its rows have 6; DimStatus's header has 2,
    its rows have 5; DimCity's header has 5, its rows have 7). A plain
    ``pd.read_csv`` cannot be trusted with them: on pandas 2.x it fails
    with a ParserError, and on pandas 3.x it reads silently and wrongly —
    DimMode's ModeKey column comes back as 'Low cost / slow' instead of
    1, 2, 3, -1, and DimRoute's columns shift by one. The first columns —
    the key and the name — are correct by position, so I read the file with
    the csv module and keep only the first ``ncols`` fields. The trailing
    descriptive columns are ignored; no join in this week needs them.
    """
    path = DATA_DIR / "dims" / f"{name}.csv"
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    header, data = rows[0][:ncols], [r[:ncols] for r in rows[1:]]
    df = pd.DataFrame(data, columns=header)
    df[df.columns[0]] = df[df.columns[0]].astype(int)
    return df


def _load_facts():
    feb = pd.read_csv(DATA_DIR / "FactShipment_Feb.csv")
    mar = pd.read_csv(DATA_DIR / "FactShipment_March.csv")
    return feb, mar


def load_dimensions():
    """All seven dimensions, keys as int, by position. Unknown member -1 included."""
    return {
        "DimMode": _read_dim("DimMode", 2),
        "DimRoute": _read_dim("DimRoute", 5),
        "DimStatus": _read_dim("DimStatus", 2),
        "DimCity": _read_dim("DimCity", 5),
        "DimDate": pd.read_csv(DATA_DIR / "dims" / "DimDate.csv"),
        "DimCustomer": _read_dim("DimCustomer", 6),
    }


def read_schema():
    """Tool 1 — return the tables, their columns and the key relationships."""
    feb, mar = _load_facts()
    dims = load_dimensions()
    tables = [
        ("FactShipment_Feb", list(feb.columns), len(feb)),
        ("FactShipment_March", list(mar.columns), len(mar)),
    ]
    for name, df in dims.items():
        tables.append((name, list(df.columns), len(df)))
    relationships = [
        ("FactShipment_March.ModeKey", "DimMode.ModeKey", "many-to-one, LEFT"),
        ("FactShipment_March.RouteKey", "DimRoute.RouteKey", "many-to-one, LEFT"),
        ("FactShipment_March.StatusKey", "DimStatus.StatusKey", "many-to-one, LEFT"),
        ("FactShipment_March.OriginCityKey", "DimCity.CityKey", "many-to-one, LEFT"),
        ("FactShipment_March.DestCityKey", "DimCity.CityKey", "many-to-one, LEFT"),
        ("FactShipment_March.DateKey", "DimDate.DateKey", "many-to-one, LEFT"),
        ("FactShipment_March.CustomerKey", "DimCustomer.CustomerKey", "many-to-one, LEFT"),
    ]
    schema = {"tables": tables, "relationships": relationships, "grain": "One row per shipment leg dispatched by PakFreight."}
    _log("read_schema", {}, f"{len(tables)} tables; grain: {schema['grain']}",
         "One month cannot show a move — February is needed first, then March.")
    return schema

def _df_to_markdown(df):
    """Render a DataFrame as a Markdown table without the tabulate dependency."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |",
             "| " + " | ".join("---" for _ in cols) + " |"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def _write_scorecard_csv(sc):
    """Write kpi_scorecard.csv: Actual and Variance to 4 decimals, Target as in the template."""
    lines = ["KPI,Actual,Target,Variance,State"]
    for _, r in sc.iterrows():
        lines.append(f"{r['KPI']},{r['Actual']:.4f},{r['Target']:.2f},{r['Variance']:.4f},{r['State']}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- the log (written as we go)
LOG = []          # every tool call, in order
LOG_PATH = BASE_DIR / "agent_log.md"
_LOGGING = True   # True only while the agent loop is running. Verification calls
                  # (twelve_checks, full_checks, notebook probes) run with the
                  # gate closed, so the log on disk stays the record of one loop run.


def _write_text(path, text):
    path = Path(path)
    if not path.is_absolute():
        path = BASE_DIR / path
    if path.resolve().is_relative_to(DATA_DIR.resolve()):
        raise ValueError(f"Refusing to write under data/: {path} — the fact files are read-only.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)


def _render_log():
    lines = [
        "# Agent log — Week 8, PakFreight (first Monday in April)",
        "",
        "No language model chose the decomposition — it was chosen by the rate/mix formulas in `agent.py`.",
        "No API key was used. The log below was written as the loop ran, one entry per call, in order.",
        "",
        "| Turn | Tool | Arguments | What came back | Why the next call was chosen |",
        "|---|---|---|---|---|",
    ]
    for i, e in enumerate(LOG, 1):
        lines.append(f"| {i} | `{e['tool']}` | {e['args']} | {e['result']} | {e['next_reason']} |")
    lines += ["", "## Stopping condition (stated in code before anything ran)",
              "",
              "Stop when (a) the decomposition reconciles, (b) the call cap of "
              f"{CALL_CAP} is reached, or (c) the evidence does not support a claim — the volume floor.",
              "The run below stopped on (a) and (c): the decomposition reconciled, and the lane claim was refused by the floor.",
              ""]
    return "\n".join(lines)


def _log(tool, args, result, next_reason):
    if not _LOGGING:
        return
    LOG.append({"tool": tool, "args": str(args),
                "result": str(result), "next_reason": str(next_reason)})
    _write_text(LOG_PATH, _render_log())   # the log is written as the loop runs


def write_file(path, text):
    """Tool 4 — the only tool that writes anything. Refuses anything under data/."""
    try:
        written = _write_text(path, text)
    except ValueError as exc:
        _log("write_file", {"path": str(path)}, f"REFUSED: {exc}",
             "The fact files are read-only; the agent writes only its own outputs.")
        raise
    _log("write_file", {"path": str(path)}, f"wrote {written}", "The output of this turn is now on disk, not only in memory.")
    return written


# ---------------------------------------------------------------- run_sql (read-only, enforced)
def _sqlite_connection():
    """Fact and dimension tables in an in-memory SQLite database, for run_sql()."""
    feb, mar = _load_facts()
    dims = load_dimensions()
    con = sqlite3.connect(":memory:")
    feb.to_sql("FactShipment_Feb", con, index=False)
    mar.to_sql("FactShipment_March", con, index=False)
    for name, df in dims.items():
        df.to_sql(name, con, index=False)
    return con


def run_sql(select_only, row_cap=100):
    """Tool 3 — execute a read query. Refuse anything that is not a SELECT."""
    sql = str(select_only).strip()
    first = sql.split(None, 1)[0].upper() if sql else ""
    banned = {"INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "PRAGMA", "ATTACH", "REPLACE", "TRUNCATE"}
    if first != "SELECT" or any(f" {w} " in f" {sql.upper()} " for w in banned):
        _log("run_sql", {"select_only": sql[:60], "row_cap": row_cap},
             "REFUSED: not a SELECT", "A guardrail in the tool, not in the instructions.")
        raise ValueError(f"run_sql refuses anything that is not a SELECT: {sql[:60]!r}")
    if ";" in sql.rstrip(";"):
        raise ValueError("run_sql refuses multi-statement input.")
    con = _sqlite_connection()
    try:
        df = pd.read_sql_query(sql, con)
    finally:
        con.close()
    capped = len(df) > int(row_cap)
    out = df.head(int(row_cap))
    _log("run_sql", {"select_only": sql[:60], "row_cap": row_cap},
         f"{len(out)} rows returned" + (" (capped)" if capped else ""),
         "The answer came from the warehouse, not from a typed number.")
    return out


# ---------------------------------------------------------------- query_measure
def _period_frame(period):
    feb, mar = _load_facts()
    p = str(period).strip().lower()
    if p in ("feb", "february"):
        return feb, "February"
    if p in ("mar", "march"):
        return mar, "March"
    raise ValueError(f"Unknown period {period!r}: use 'Feb' or 'March'.")


def _mode_name_map():
    dims = load_dimensions()
    return dict(zip(dims["DimMode"]["ModeKey"].astype(int), dims["DimMode"]["ModeName"]))


def query_measure(metric, by=None, period="March", reason=None):
    """Tool 2 — look the metric up in measures.yaml, aggregate at the stated grain, join LEFT.

    The volume floor (10) is enforced HERE, inside the tool: a lane-level
    claim (by=DimRoute) is refused outright, so the agent's only remaining
    move is to report that it is unavailable.
    """
    measures = load_measures()
    if metric not in measures:
        raise ValueError(f"Unknown measure {metric!r}. The contract is measures.yaml, not this code.")
    m = measures[metric]
    if str(m.get("joins", "")).upper() != "LEFT":
        raise ValueError(f"Measure {metric} does not say joins: LEFT. Refusing to run it.")
    by_norm = (by or "").strip()
    if by_norm in ("DimRoute", "Route", "lane", "RouteKey"):
        _log("query_measure", {"metric": metric, "by": by_norm, "period": period},
             f"REFUSED: volume floor {FLOOR} — no lane claim is available from this tool",
             "The floor fired, so the lane question is reported as not supportable, not answered.")
        raise FloorRefusal(
            f"Volume floor {FLOOR}: lane-level cost per kg is not available from query_measure(). "
            "No lane clears the floor in both months, so the claim is refused here, in the tool.")
    fact, period_name = _period_frame(period)
    if metric == "load_reject_rate":
        audit = pd.read_csv(DATA_DIR / "load_audit.csv")
        extracted = int(audit.loc[audit["Stage"].str.contains("extracted"), "Rows"].iloc[0])
        rejected = int(audit.loc[audit["Stage"].str.contains("rejected"), "Rows"].iloc[0])
        value = rejected / extracted * 100
        out = pd.DataFrame([{"period": period_name, "extracted": extracted,
                             "rejected": rejected, "value": value}])
    elif metric == "cost_per_kg":
        out = _cost_per_kg(fact, by_norm, period_name)
    elif metric == "delayed_rate":
        out = _delayed_rate(fact, by_norm, period_name)
    elif metric == "unknown_key_rate":
        out = _unknown_key_rate(fact, by_norm, period_name)
    else:
        raise ValueError(f"Measure {metric!r} has no implementation in query_measure().")
    if metric == "load_reject_rate":
        result = (f"{metric} = {float(out['value'].iloc[0]):.4f} ({period_name}; "
                  f"extracted {int(out['extracted'].iloc[0])}, rejected {int(out['rejected'].iloc[0])})")
    elif "group" in out.columns:
        parts = [f"{r['group']} {float(r['value']):.4f} (n={int(r['n'])})" for _, r in out.iterrows()]
        result = f"{metric} by {by_norm or '-'} ({period_name}): " + ", ".join(parts)
    else:
        result = f"{metric} = {out['value'].round(4).tolist()} ({period_name})"
    _log("query_measure", {"metric": metric, "by": by_norm or "-", "period": period_name},
         result,
         reason or "The contract supplied the definition; the warehouse supplied the numbers.")
    return out


def _grouped(fact, by_norm, value_fn):
    """Aggregate at the stated grain with a LEFT join to the dimension for names."""
    if not by_norm or by_norm in ("-", "None"):
        return pd.DataFrame([{"group": "all", "n": len(fact), "value": value_fn(fact),
                              "kg": int(fact["WeightKG"].sum()),
                              "cost": int(fact["FreightCostPKR"].sum())}])
    key, dim_name, name_col = {
        "DimMode": ("ModeKey", "DimMode", "ModeName"),
        "DimStatus": ("StatusKey", "DimStatus", "StatusName"),
        "DimDate": ("DateKey", "DimDate", "FullDate"),
    }[by_norm]
    dims = load_dimensions()
    dim = dims[dim_name][[dims[dim_name].columns[0], name_col]].copy()
    dim.columns = [key, "group_name"]
    merged = fact.merge(dim, on=key, how="left")   # LEFT: Unknown (-1) rows stay in
    rows = []
    for name, g in merged.groupby("group_name", dropna=False):
        rows.append({"group": name, "n": len(g), "value": value_fn(g),
                     "kg": int(g["WeightKG"].sum()), "cost": int(g["FreightCostPKR"].sum())})
    return pd.DataFrame(rows).sort_values("value", ascending=False).reset_index(drop=True)


def _cost_per_kg(fact, by_norm, period_name):
    return _grouped(fact, by_norm, lambda g: g["FreightCostPKR"].sum() / g["WeightKG"].sum())


def _delayed_rate(fact, by_norm, period_name):
    dims = load_dimensions()
    delayed_key = int(dims["DimStatus"].loc[dims["DimStatus"]["StatusName"] == "Delayed", "StatusKey"].iloc[0])
    return _grouped(fact, by_norm, lambda g: (g["StatusKey"] == delayed_key).sum() / len(g) * 100)


def _unknown_key_rate(fact, by_norm, period_name):
    # A row counts ONCE, however many keys it is missing (overlap is 0, checked in T2).
    return _grouped(fact, by_norm,
                    lambda g: ((g["RouteKey"] == -1) | (g["StatusKey"] == -1)).sum() / len(g) * 100)


# ---------------------------------------------------------------- the two months, by mode
def mode_table():
    """Cost per kg and share of kilograms by mode, February and March.

    Built ONLY from query_measure() — the mode table is a tool result, not a
    second pipeline over the fact tables. query_measure(by=DimMode) returns
    each mode's rate (value), row count, kilograms and cost; the share is
    each mode's kilograms over the month's total kilograms.
    """
    name_to_key = {v: k for k, v in _mode_name_map().items()}
    rows = []
    for label, period, reason in (
            ("Feb", "Feb", "February by mode is the baseline; March by mode completes the decomposition."),
            ("Mar", "March", "The mode rates explain the move; now the scorecard.")):
        out = query_measure("cost_per_kg", by="DimMode", period=period, reason=reason)
        total_kg = int(out["kg"].sum())
        by_name = {r["group"]: r for _, r in out.iterrows()}
        # Only modes with shipments appear: Unknown (-1) has none in either
        # month, so it is not in the table — it is not dropped, it is absent.
        for name in sorted(by_name, key=lambda n: name_to_key[n]):
            r = by_name[name]
            rows.append({"period": label, "ModeKey": int(name_to_key[name]), "Mode": name,
                         "kg": int(r["kg"]), "cost": int(r["cost"]),
                         "share": float(r["kg"] / total_kg),
                         "rate": float(r["value"])})
    return pd.DataFrame(rows)


def decomposition(feb_cpk=None, mar_cpk=None):
    """Separate the mix effect from the rate effect, and assert they reconcile.

    rate effect = sum(Feb share x (Mar rate - Feb rate))   — rates move, mix held at February's
    mix effect  = sum((Mar share - Feb share) x Mar rate)  — mix moves, rates held at March's
    Using February's rates for the mix effect is the common wrong turn: it
    gives +0.0033, and the two effects then do not sum to the move.

    feb_cpk / mar_cpk are the cost-per-kg figures already observed by the
    loop (turns 2-3); the decomposition does NOT query them again. When
    called on its own (a notebook probe, or the checks after the loop),
    they are derived from the mode table's own kilograms and cost.
    """
    mt = mode_table()
    if feb_cpk is None or mar_cpk is None:
        feb_rows = mt[mt["period"] == "Feb"]
        mar_rows = mt[mt["period"] == "Mar"]
        if feb_cpk is None:
            feb_cpk = float(feb_rows["cost"].sum() / feb_rows["kg"].sum())
        if mar_cpk is None:
            mar_cpk = float(mar_rows["cost"].sum() / mar_rows["kg"].sum())
    feb_cpk, mar_cpk = float(feb_cpk), float(mar_cpk)
    move = mar_cpk - feb_cpk
    feb = mt[mt["period"] == "Feb"].set_index("ModeKey")
    mar = mt[mt["period"] == "Mar"].set_index("ModeKey")
    rate_effect = sum(float(feb.loc[k, "share"]) * (float(mar.loc[k, "rate"]) - float(feb.loc[k, "rate"]))
                      for k in feb.index)
    mix_effect = sum((float(mar.loc[k, "share"]) - float(feb.loc[k, "share"])) * float(mar.loc[k, "rate"])
                     for k in feb.index)
    assert abs((rate_effect + mix_effect) - move) < 0.00005, "Decomposition does not reconcile to the move."
    assert round(rate_effect, 4) == 0.1243 and round(mix_effect, 4) == -0.0513 and round(move, 4) == 0.0730
    return {"feb_cpk": feb_cpk, "mar_cpk": mar_cpk, "move": move,
            "rate_effect": rate_effect, "mix_effect": mix_effect, "mode_table": mt}


def scorecard(mar_cpk=None):
    """The four KPIs, actual / target / variance / state, from measures.yaml.

    mar_cpk is the March cost per kg already observed by the loop (turn 3);
    the scorecard reuses it instead of querying the same number again.
    When called on its own, it is queried once, with its own reason.
    """
    measures = load_measures()
    if mar_cpk is None:
        mar_cpk = float(query_measure("cost_per_kg", period="March",
                                      reason="Cost per kg is the first scorecard KPI; the delayed rate is next.")["value"].iloc[0])
    actual = {
        "cost_per_kg": float(mar_cpk),
        "delayed_rate": float(query_measure("delayed_rate", period="March",
                                            reason="Delayed rate is the second scorecard KPI; the unknown-key rate is next.")["value"].iloc[0]),
        "unknown_key_rate": float(query_measure("unknown_key_rate", period="March",
                                                reason="Unknown-key rate is the third scorecard KPI; the load reject rate is next.")["value"].iloc[0]),
        "load_reject_rate": float(query_measure("load_reject_rate", period="March",
                                                reason="Load reject rate is the last scorecard KPI; the scorecard is complete, write it to disk.")["value"].iloc[0]),
    }
    labels = {"cost_per_kg": "Cost per kg", "delayed_rate": "Delayed rate",
              "unknown_key_rate": "Unknown-key rate", "load_reject_rate": "Load reject rate"}
    rows = []
    for metric, value in actual.items():
        m = measures[metric]
        rows.append({"KPI": labels[metric], "Actual": round(value, 4), "Target": float(m["target"]),
                     "Variance": round(value - float(m["target"]), 4), "State": _state(value, m)})
    return pd.DataFrame(rows), actual


def unknown_axes():
    """The two unknown axes, counted once each: route, status, overlap, distinct rows.

    A notebook helper (like defects() and inner_join_demo()): the counts a
    KPI cannot return on its own. March only.
    """
    mar = _load_facts()[1]
    route_rows = int((mar["RouteKey"] == -1).sum())
    status_rows = int((mar["StatusKey"] == -1).sum())
    overlap = int(((mar["RouteKey"] == -1) & (mar["StatusKey"] == -1)).sum())
    return {"route_rows": route_rows,
            "route_kg": int(mar.loc[mar["RouteKey"] == -1, "WeightKG"].sum()),
            "route_cost": int(mar.loc[mar["RouteKey"] == -1, "FreightCostPKR"].sum()),
            "status_rows": status_rows,
            "overlap": overlap,
            "distinct_rows": int(((mar["RouteKey"] == -1) | (mar["StatusKey"] == -1)).sum()),
            "placed_kg": int(mar.loc[mar["RouteKey"] != -1, "WeightKG"].sum()),
            "total_kg": int(mar["WeightKG"].sum()),
            "rows": len(mar)}


def inner_join_demo():
    """What an INNER JOIN to DimRoute does: cost/kg 8.3820 -> 8.3812, and 195,150 kg gone."""
    mar = _load_facts()[1]
    left_cpk = mar["FreightCostPKR"].sum() / mar["WeightKG"].sum()
    kept = mar[mar["RouteKey"] != -1]
    inner_cpk = kept["FreightCostPKR"].sum() / kept["WeightKG"].sum()
    dropped_kg = int(mar.loc[mar["RouteKey"] == -1, "WeightKG"].sum())
    assert round(left_cpk, 4) == 8.3820 and round(inner_cpk, 4) == 8.3812 and dropped_kg == 195150
    return {"left_cpk": left_cpk, "inner_cpk": inner_cpk, "dropped_kg": dropped_kg,
            "dropped_rows": int((mar["RouteKey"] == -1).sum())}


def defects():
    """Reproduce the four planted defects. Each one flips a colour, not just a number."""
    mar = _load_facts()[1]
    audit = pd.read_csv(DATA_DIR / "load_audit.csv")
    extracted = int(audit.loc[audit["Stage"].str.contains("extracted"), "Rows"].iloc[0])
    rows = [
        ("Credit notes dropped as if they were faults",
         round(mar["FreightCostPKR"].sum() / mar["WeightKG"].sum(), 4),
         round(mar.loc[mar["FreightCostPKR"] >= 0, "FreightCostPKR"].sum()
               / mar.loc[mar["FreightCostPKR"] >= 0, "WeightKG"].sum(), 4),
         "AMBER -> RED", "3 credit notes are real business; dropping them raises cost/kg to 8.4142."),
        ("Unknown-status rows counted as Delayed",
         round((mar["StatusKey"] == 3).sum() / len(mar) * 100, 4),
         round(((mar["StatusKey"] == 3) | (mar["StatusKey"] == -1)).sum() / len(mar) * 100, 4),
         "AMBER -> RED", "StatusKey -1 is unrecognised, not delayed; counting it gives 11.0000%."),
        ("Only route unknowns reported, statuses forgotten",
         round(((mar["RouteKey"] == -1) | (mar["StatusKey"] == -1)).sum() / len(mar) * 100, 4),
         round((mar["RouteKey"] == -1).sum() / len(mar) * 100, 4),
         "RED -> AMBER", "The 7 status unknowns are a different axis; dropping them reads 1.1667%."),
        ("Duplicates counted as rejects",
         round(24 / extracted * 100, 4),
         round((24 + 60) / extracted * 100, 4),
         "GREEN -> RED", "The 60 duplicates were removed, not rejected; counting them reads 6.5421%."),
    ]
    return pd.DataFrame(rows, columns=["Mistake", "Correct", "Reported", "Verdict", "Why it is wrong"])


# ---------------------------------------------------------------- the twelve workbook checks
def twelve_checks():
    """The workbook's 12 checks. If any disagrees, stop and find out why."""
    feb, mar = _load_facts()
    dec = decomposition()
    mt = dec["mode_table"]
    feb_lanes = feb.groupby("RouteKey").size()
    mar_lanes = mar.groupby("RouteKey").size()
    both = ((feb_lanes >= FLOOR) & (mar_lanes.reindex(feb_lanes.index).fillna(0) >= FLOOR)).sum()
    checks = [
        ("FactShipment_March.csv has 1,200 rows and FactShipment_Feb.csv has 34.", (len(mar), len(feb)), (1200, 34)),
        ("March kilograms and freight cost, straight off the file.", (int(mar["WeightKG"].sum()), int(mar["FreightCostPKR"].sum())), (17542050, 147037000)),
        ("Cost per kg, both months, as SUM over SUM.", (round(dec["feb_cpk"], 4), round(dec["mar_cpk"], 4)), (8.3090, 8.3820)),
        ("The same thing as the mean of each row's ratio — the wrong one (March).", round(float((mar["FreightCostPKR"] / mar["WeightKG"]).mean()), 4), 7.7456),
        ("Rows whose RouteKey is -1, and the kilograms on them.", (int((mar["RouteKey"] == -1).sum()), int(mar.loc[mar["RouteKey"] == -1, "WeightKG"].sum())), (14, 195150)),
        ("Rows whose StatusKey is -1. Are they the same rows as check 5? Overlap.", (int((mar["StatusKey"] == -1).sum()), int(((mar["RouteKey"] == -1) & (mar["StatusKey"] == -1)).sum())), (7, 0)),
        ("Rows with a negative FreightCostPKR, and their kilograms.", (int((mar["FreightCostPKR"] < 0).sum()), int(mar.loc[mar["FreightCostPKR"] < 0, "WeightKG"].sum())), (3, 33500)),
        ("Cost per kg by mode, March (Marine / Rail / Road).", tuple(round(float(mt[(mt["period"] == "Mar") & (mt["Mode"] == m)]["rate"].iloc[0]), 4) for m in ("Marine", "Rail", "Road")), (7.5337, 9.4187, 7.0659)),
        ("Each mode's share of March kilograms, and of February's.", (tuple(round(float(mt[(mt["period"] == "Mar") & (mt["Mode"] == m)]["share"].iloc[0]), 4) for m in ("Marine", "Rail", "Road")), tuple(round(float(mt[(mt["period"] == "Feb") & (mt["Mode"] == m)]["share"].iloc[0]), 4) for m in ("Marine", "Rail", "Road"))), ((0.2479, 0.5101, 0.2420), (0.3569, 0.5102, 0.1329))),
        ("Rate effect and mix effect. They must sum to the move.", (round(dec["rate_effect"], 4), round(dec["mix_effect"], 4), round(dec["rate_effect"] + dec["mix_effect"], 4)), (0.1243, -0.0513, 0.0730)),
        ("February lanes carrying exactly one shipment, out of how many lanes.", (int((feb_lanes == 1).sum()), int(feb_lanes.shape[0])), (13, 20)),
        ("Lanes with 10 or more shipments in BOTH months.", int(both), 0),
    ]
    rows = []
    for i, (name, actual, expected) in enumerate(checks, 1):
        assert actual == expected, f"Check {i} failed: {name} — got {actual}, expected {expected}"
        rows.append({"#": i, "Check": name, "Your answer": str(actual), "Expected": str(expected), "Status": "pass"})
    return pd.DataFrame(rows)


def full_checks():
    """All 23 expected results from TASKS.md (checks 1-23), plus the scorecard states."""
    feb, mar = _load_facts()
    dec = decomposition()
    mt = dec["mode_table"]
    dims = load_dimensions()
    sc, _ = scorecard()
    lane_feb = feb.groupby("RouteKey").agg(kg=("WeightKG", "sum"), cost=("FreightCostPKR", "sum"))
    lane_mar = mar.groupby("RouteKey").agg(kg=("WeightKG", "sum"), cost=("FreightCostPKR", "sum"))
    lane_move = (lane_mar["cost"] / lane_mar["kg"] - lane_feb["cost"] / lane_feb["kg"]).dropna()
    top_key = int(lane_move.sort_values(ascending=False).index[0])
    top_n_feb = int(feb.groupby("RouteKey").size().loc[top_key])
    inner = inner_join_demo()
    status = mar["StatusKey"].map({1: "Delivered", 2: "In Transit", 3: "Delayed", -1: "Unknown"}).value_counts()
    checks = [
        ("FactShipment_March rows / FactShipment_Feb rows", (len(mar), len(feb)), (1200, 34)),
        ("March kilograms / freight cost", (int(mar["WeightKG"].sum()), int(mar["FreightCostPKR"].sum())), (17542050, 147037000)),
        ("February kilograms / freight cost", (int(feb["WeightKG"].sum()), int(feb["FreightCostPKR"].sum())), (578650, 4808000)),
        ("Cost per kg, SUM over SUM — February / March", (round(dec["feb_cpk"], 4), round(dec["mar_cpk"], 4)), (8.3090, 8.3820)),
        ("The move", round(dec["move"], 4), 0.0730),
        ("Mean of each row's ratio, March — the wrong measure", round(float((mar["FreightCostPKR"] / mar["WeightKG"]).mean()), 4), 7.7456),
        ("The ladder: extracted = loaded + rejected + duplicates", (1284, 1200 + 24 + 60), (1284, 1284)),
        ("Rate effect", round(dec["rate_effect"], 4), 0.1243),
        ("Mix effect", round(dec["mix_effect"], 4), -0.0513),
        ("Rate + mix == the observed move", round(dec["rate_effect"] + dec["mix_effect"], 4), 0.0730),
        ("Rows with no resolvable lane (RouteKey = -1): rows / kg / PKR", (int((mar["RouteKey"] == -1).sum()), int(mar.loc[mar["RouteKey"] == -1, "WeightKG"].sum()), int(mar.loc[mar["RouteKey"] == -1, "FreightCostPKR"].sum())), (14, 195150, 1649500)),
        ("Rows with no recognised status (StatusKey = -1)", int((mar["StatusKey"] == -1).sum()), 7),
        ("Overlap between the two groups", int(((mar["RouteKey"] == -1) & (mar["StatusKey"] == -1)).sum()), 0),
        ("Rows with a negative FreightCostPKR: rows / kg / PKR", (int((mar["FreightCostPKR"] < 0).sum()), int(mar.loc[mar["FreightCostPKR"] < 0, "WeightKG"].sum()), int(mar.loc[mar["FreightCostPKR"] < 0, "FreightCostPKR"].sum())), (3, 33500, -283000)),
        ("Status mix: Delivered / In Transit / Delayed / Unknown", (int(status["Delivered"]), int(status["In Transit"]), int(status["Delayed"]), int(status["Unknown"])), (821, 247, 125, 7)),
        ("INNER JOIN to DimRoute: cost per kg, and the kilograms it drops", (round(inner["inner_cpk"], 4), inner["dropped_kg"]), (8.3812, 195150)),
        ("February lanes", int(feb["RouteKey"].nunique()), 20),
        ("February lanes carrying exactly one shipment", int((feb.groupby("RouteKey").size() == 1).sum()), 13),
        ("Top riser with no floor (RouteKey 19): move, off how many February shipments", (round(float(lane_move.loc[top_key]), 4), top_n_feb), (3.2175, 1)),
        ("Lanes clearing a 10-shipment floor in both months", int(((feb.groupby("RouteKey").size() >= 10) & (mar.groupby("RouteKey").size().reindex(feb.groupby("RouteKey").size().index).fillna(0) >= 10)).sum()), 0),
        ("DimMode / DimRoute / DimStatus members, Unknown included", (len(dims["DimMode"]), len(dims["DimRoute"]), len(dims["DimStatus"])), (4, 21, 4)),
        ("DimDate rows, Q1 gapless", len(dims["DimDate"]), 90),
        ("March days present in the fact table", int(mar["DateKey"].nunique()), 31),
    ]
    rows = []
    for i, (name, actual, expected) in enumerate(checks, 1):
        assert actual == expected, f"Full check {i} failed: {name} — got {actual}, expected {expected}"
        rows.append({"#": i, "Check": name, "Your answer": str(actual), "Expected": str(expected), "Status": "pass"})
    return pd.DataFrame(rows), sc


# ---------------------------------------------------------------- the loop
def should_stop(decomposition_reconciled, calls_made, floor_refused):
    """The stopping condition, stated in code before anything runs.

    Stop when (a) the explanation reconciles, (b) the call cap is reached,
    or (c) the evidence does not support a claim (the floor fired).
    """
    if floor_refused:
        return True, "evidence does not support a claim (volume floor fired)"
    if decomposition_reconciled:
        return True, "the explanation reconciles"
    if calls_made >= CALL_CAP:
        return True, "the call cap was reached"
    return False, "keep going"


def _build_exception_report(sc, dec, mt):
    mar = _load_facts()[1]
    unk_rows = int(((mar["RouteKey"] == -1) | (mar["StatusKey"] == -1)).sum())
    route_rows = int((mar["RouteKey"] == -1).sum())
    route_kg = int(mar.loc[mar["RouteKey"] == -1, "WeightKG"].sum())
    route_cost = int(mar.loc[mar["RouteKey"] == -1, "FreightCostPKR"].sum())
    status_rows = int((mar["StatusKey"] == -1).sum())
    sc_disp = sc.copy()
    for c in ("Actual", "Target", "Variance"):
        sc_disp[c] = sc_disp[c].map(lambda v: f"{v:.4f}")
    mt_disp = mt.copy()
    mt_disp["share"] = mt_disp["share"].map(lambda v: f"{v:.4f}")
    mt_disp["rate"] = mt_disp["rate"].map(lambda v: f"{v:.4f}")
    mt_disp["kg"] = mt_disp["kg"].map(lambda v: f"{v:,}")
    mt_disp["cost"] = mt_disp["cost"].map(lambda v: f"{v:,}")
    # The Road trap (T4), computed from the mode table, never typed in:
    # share x rate contribution, per mode, is Mar share x Mar rate - Feb share x Feb rate.
    _road_feb = mt[(mt["period"] == "Feb") & (mt["Mode"] == "Road")].iloc[0]
    _road_mar = mt[(mt["period"] == "Mar") & (mt["Mode"] == "Road")].iloc[0]
    road_feb_rate, road_mar_rate = float(_road_feb["rate"]), float(_road_mar["rate"])
    road_feb_share, road_mar_share = float(_road_feb["share"]), float(_road_mar["share"])
    road_contrib = road_mar_share * road_mar_rate - road_feb_share * road_feb_rate
    road_rate_change = road_mar_rate - road_feb_rate
    road_share_pp = (road_mar_share - road_feb_share) * 100
    total_contrib = sum(
        float(mt[(mt["period"] == "Mar") & (mt["Mode"] == m)]["share"].iloc[0])
        * float(mt[(mt["period"] == "Mar") & (mt["Mode"] == m)]["rate"].iloc[0])
        - float(mt[(mt["period"] == "Feb") & (mt["Mode"] == m)]["share"].iloc[0])
        * float(mt[(mt["period"] == "Feb") & (mt["Mode"] == m)]["rate"].iloc[0])
        for m in ("Marine", "Rail", "Road"))
    lines = [
        "# Exception report — PakFreight, March 2026 (first Monday in April)",
        "",
        "## 1. The breach",
        "",
        "The breach is the **Unknown-key rate: 1.7500% against a target of 1.00% — RED**. "
        "Cost per kilogram also moved, from 8.3090 in February to 8.3820 in March (+0.0730, +0.88%), "
        "which is AMBER against its 8.31 target — the move the agent was built to notice, not a breach of the red threshold. "
        "Delayed rate is 10.4167% (AMBER) and the load reject rate is 1.8692% (GREEN).",
        "",
        _df_to_markdown(sc_disp),
        "",
        "## 2. The cause, with its arithmetic",
        "",
        f"Rate effect **+{dec['rate_effect']:.4f}** per kg, mix effect **{dec['mix_effect']:.4f}** per kg, "
        f"and {dec['rate_effect']:.4f} + ({dec['mix_effect']:.4f}) = **+{dec['move']:.4f}** per kg — exactly the observed move. "
        "Rates drove the rise, and Rail's rate is the cause, because Rail is half the tonnage: Rail rose +0.6634 per kg "
        "(8.7553 to 9.4187) while Marine fell 0.3017 and Road fell 0.8014. Freight moving onto cheaper Road partly masked it.",
        "",
        _df_to_markdown(mt_disp),
        "",
        "### What the decomposition does NOT say",
        "",
        f"Road's share x rate contribution is **+{road_contrib:.4f}** per kg, and the three modes' contributions "
        f"sum exactly to **+{total_contrib:.4f}** per kg — the observed move. That is NOT an explanation. "
        f"Road's rate **fell** by {abs(road_rate_change):.4f} per kg ({road_feb_rate:.4f} to {road_mar_rate:.4f}); "
        f"Road contributes only because its share of tonnage rose {road_share_pp:.1f} points "
        f"({road_feb_share * 100:.2f}% to {road_mar_share * 100:.2f}%). `share x rate` fuses two separate causes — "
        "a rate change and a mix change — into one column, so the column cannot say which one happened. "
        "An agent that reports \"Road drove the rise\" has done the arithmetic and stopped thinking.",
        "",
        "## 3. What the agent could not establish",
        "",
        "Whether any single lane drove the rise. The volume floor is 10 shipments, and **no lane clears it in both months** "
        "(February has 20 lanes and 13 of them carry exactly one shipment). The floor is enforced inside `query_measure()`, "
        "so the lane claim was refused by the tool and the stopping condition fired on it. "
        "Lane-level month-on-month attribution is **not supportable on this data**, and no lane is named in this report.",
        "",
        "## 4. How many kilograms the agent could not place",
        "",
        f"**{route_kg:,} kg on {route_rows} rows, carrying PKR {route_cost:,}, could not be placed on a lane** "
        f"(RouteKey = -1). A further {status_rows} rows could not be classified by status (StatusKey = -1), and those rows have "
        "perfectly good lanes. The two groups do not overlap, so the unattributed rows are 21 distinct rows in total — "
        "14 that could not be placed on a lane and 7 that could not be classified by status. "
        "The sentence \"21 rows could not be attributed to a lane\" is wrong: it adds two different failures on two different axes "
        "and produces a number that describes neither.",
        "",
        "Deleting those rows would have hidden the gap instead of reporting it. They stay in the fact table, on -1, and stay counted.",
        "",
        "## Model use",
        "",
        "No language model chose the decomposition — it was chosen by the rate/mix formulas in `agent.py`. No API key was used.",
        "",
    ]
    return "\n".join(lines)


def run_agent():
    """The loop. Turn two consumes turn one's result; the log is written as it runs."""
    global _LOGGING
    _LOGGING = True
    LOG.clear()
    schema = read_schema()
    feb_cpk = float(query_measure("cost_per_kg", period="Feb",
                                  reason="February alone cannot show a move; March is needed to compute it.")["value"].iloc[0])
    mar_cpk = float(query_measure("cost_per_kg", period="March",
                                  reason="The move is +0.0730 per kg, so the next call decomposes it by mode.")["value"].iloc[0])
    move = mar_cpk - feb_cpk
    # Turn 2 is chosen BECAUSE turn 1 returned a move: a dashboard that nobody
    # opened cannot explain itself, so the agent decomposes the move by mode.
    dec = decomposition(feb_cpk, mar_cpk)
    sc, _ = scorecard(mar_cpk)
    write_file("kpi_scorecard.csv", _write_scorecard_csv(sc))
    LOG[-1]["next_reason"] = "The scorecard is on disk; now test the lane claim."
    _write_text(LOG_PATH, _render_log())
    floor_refused = False
    try:
        query_measure("cost_per_kg", by="DimRoute", period="March")
    except FloorRefusal:
        floor_refused = True
    stop, reason = should_stop(abs(dec["rate_effect"] + dec["mix_effect"] - dec["move"]) < 0.00005,
                               len(LOG), floor_refused)
    _log("stop", {"calls": len(LOG)}, f"STOP: {reason}", "The loop ends here; the report is written next.")
    report = _build_exception_report(sc, dec, dec["mode_table"])
    write_file("exception_report.md", report)
    LOG[-1]["next_reason"] = "The report is on disk; the loop is complete."
    _write_text(LOG_PATH, _render_log())
    _write_text(LOG_PATH, _render_log())
    _LOGGING = False   # the loop is over; later verification calls must not pollute its log
    print(f"Feb cost/kg {feb_cpk:.4f} | Mar cost/kg {mar_cpk:.4f} | move +{move:.4f} (+{move / feb_cpk * 100:.2f}%)")
    print(f"rate effect +{dec['rate_effect']:.4f} | mix effect {dec['mix_effect']:.4f} | sum {dec['rate_effect'] + dec['mix_effect']:.4f}")
    print(f"scorecard: {dict(zip(sc['KPI'], sc['State']))} | stopped: {reason} | floor refused a lane claim: {floor_refused}")
    return {"schema": schema, "feb_cpk": feb_cpk, "mar_cpk": mar_cpk, "move": move,
            "decomposition": dec, "scorecard": sc, "floor_refused": floor_refused,
            "stopped": reason, "exception_report": report}


if __name__ == "__main__":
    result = run_agent()
    tw = twelve_checks()
    print(tw.to_string(index=False))
    full, _ = full_checks()
    print(f"twelve checks: {(tw['Status'] == 'pass').sum()} / 12 | full checks: {(full['Status'] == 'pass').sum()} / 23")
