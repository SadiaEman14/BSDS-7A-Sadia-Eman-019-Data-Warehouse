"""PakFreight Week 6 - the dual-route load in pandas (Quality and Performance).

Submitted by : Sadia Eman Abdul Ghafoor
Roll number  : Su92-BSDSM-F23-019
Section      : BSDS-7A
Submitted to : Sir Usmar Haider

Run it from the Week-06 folder (the folder that contains data/):

    python W6_Su92-BSDSM-F23-019.py

What it does
  1. Extract the three March files and change nothing (1,286 lines land).
  2. Shape: drop the blank line and the TOTAL footer from road, rename every column to the contract.
     Profile the 1,284 shipment rows here, before any value is changed.
  3. Transform each source with named steps, then append (1,284 rows, nothing removed yet).
  4. Split the appended rows into two routes:
        REJECT   -> RejectLog   (the row cannot be loaded at all)
        LOAD     -> remove duplicates, conform cities, status, customer, route, then key
     A failed city or status lookup is NOT a reject: the row loads on key -1 and is counted.
  5. Print the four ladder numbers, assert the ten checks, write the CSV files.

Stage boundary (there is no "Enable load" setting in pandas, so I mark it here):
  INTERMEDIATE (never given to users): landed frames, every frame inside FRAMES, staging, loadable
  PUBLISHED: FactShipment_March, RejectLog, DimCustomer, DimDate (and the carried-forward dimensions)
"""
from datetime import datetime
from pathlib import Path
import re

import pandas as pd

# %% settings
HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
DATA = HERE / "data"
MARCH = DATA / "march"                       # the only line that changes for another month
DIMS = DATA / "dims"
PERIOD = (pd.Timestamp("2026-03-01"), pd.Timestamp("2026-03-31"))
DATE_DIM_RANGE = (pd.Timestamp("2026-01-01"), pd.Timestamp("2026-03-31"))   # the quarter, 90 days

CONTRACT = ["ShipmentID", "ShipDate", "OriginRaw", "DestRaw",
            "WeightKG", "FreightCostPKR", "StatusRaw", "CustomerID"]
LINEAGE = ["SourceFile", "SourceLine", "RawRecord"]       # carried so a rejected row can be re-submitted

RENAME = {
    "marine": {"Shipment_ID": "ShipmentID", "Ship_Date": "ShipDate",
               "Origin_Port": "OriginRaw", "Dest_Port": "DestRaw",
               "Weight_KG": "WeightKG", "Cost_PKR": "FreightCostPKR",
               "Status": "StatusRaw", "Customer_Ref": "CustomerID"},
    "road":   {"trip_id": "ShipmentID", "trip_date": "ShipDate",
               "from_city": "OriginRaw", "to_city": "DestRaw",
               "weight_kg": "WeightKG", "cost_pkr": "FreightCostPKR",
               "status": "StatusRaw", "customer_id": "CustomerID"},
    # rail weight is in TONNES: it is converted to kg BEFORE the append, never after
    "rail":   {"consignment_no": "ShipmentID", "date": "ShipDate",
               "from_station": "OriginRaw", "to_station": "DestRaw",
               "net_tons": "WeightKG", "freight_charges": "FreightCostPKR",
               "consignment_status": "StatusRaw", "customer_code": "CustomerID"},
}
ID_COLUMN = {"marine": "Shipment_ID", "road": "trip_id", "rail": "consignment_no"}
MODE = {"marine": 1, "rail": 2, "road": 3}                  # assigned by source, not read
FIRST_DATA_LINE = {"marine": 2, "road": 2, "rail": 4}       # csv: line 1 is the header; rail: two title rows + header
DATE_FORMAT = {"marine": "%d/%m/%Y",                        # day first text, STATED
               "road": "%Y-%m-%d",                          # ISO text, STATED
               "rail": "%Y-%m-%d %H:%M:%S"}                 # Excel dates read as text
NUMBER = r"-?\d+(\.\d+)?"                                   # a plain number: no commas, no letters, no e-notation
NOISE_WORDS = {"pvt", "ltd", "limited", "co", "company"}    # dropped when comparing business names
HOLIDAYS = {pd.Timestamp("2026-02-05"), pd.Timestamp("2026-03-23")}    # Kashmir Day, Pakistan Day

RUN_LOG = []                                                # extract log: one line per file


# %% extract
def extract(src, name):
    """E1 connect and E2 land. Corrects nothing. Every value stays text, as it arrived."""
    if name == "rail":
        df = pd.read_excel(src / "rail_march.xlsx", sheet_name="Consignments", skiprows=2,
                           dtype=str, keep_default_na=False)
        file = "rail_march.xlsx"
    else:
        df = pd.read_csv(src / f"{name}_march.csv", dtype=str, keep_default_na=False)
        file = f"{name}_march.csv"
    df.insert(0, "SourceFile", file)
    df.insert(1, "SourceLine", range(FIRST_DATA_LINE[name], FIRST_DATA_LINE[name] + len(df)))
    raw_cols = [c for c in df.columns if c not in ("SourceFile", "SourceLine")]
    df["RawRecord"] = df[raw_cols].agg("|".join, axis=1)
    RUN_LOG.append({"source": file, "read_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "lines_landed": len(df)})
    return df


# %% shape steps (structural)
def drop_blank_rows(name):
    def step(df):
        other = df.drop(columns=["SourceFile", "SourceLine", "RawRecord"]).apply(
            lambda c: c.astype("string").str.strip().fillna("")).eq("").all(axis=1)
        return df[~other]                          # only a line that is empty in EVERY column goes
    return step


def drop_total_row(name):
    def step(df):
        ids = df[ID_COLUMN[name]].astype("string").str.strip().str.upper()
        return df[ids != "TOTAL"]
    return step


def rename_to_contract(name):
    return lambda df: df.rename(columns=RENAME[name])


def add_mode_key(name):
    def step(df):
        df = df.copy()
        df["ModeKey"] = MODE[name]
        return df[CONTRACT + ["ModeKey"] + LINEAGE]
    return step


# %% text and type steps
def trim_text(df):
    df = df.copy()
    for c in ("OriginRaw", "DestRaw", "CustomerID"):
        df[c] = df[c].astype("string").str.strip()
    return df


def status_proper_case(df):
    df = df.copy()
    df["StatusRaw"] = (df.StatusRaw.astype("string")
                       .str.replace(r"\s+", " ", regex=True).str.strip().str.title())
    return df


def upper_ids(df):
    df = df.copy()
    df["ShipmentID"] = df.ShipmentID.astype("string").str.strip().str.upper()
    return df


def prefix_rail_ids(df):
    df = df.copy()
    ids = df.ShipmentID.astype("string").str.strip()
    df["ShipmentID"] = ids.where(ids == "", "RL-" + ids)     # the RL- prefix was stripped by the source system
    return df


def parse_dates(name):
    def step(df):
        df = df.copy()
        # errors="coerce": a date that cannot be read becomes NaT and is rejected later, with its raw value kept
        df["ShipDate"] = pd.to_datetime(df.ShipDate.str.strip(), format=DATE_FORMAT[name], errors="coerce")
        return df
    return step


def tons_to_kg(df):
    """Rail only, BEFORE the append. Text such as 'TBC' or '--' is left alone so the reject route can see it."""
    df = df.copy()
    w = df.WeightKG.astype("string").str.strip()
    ok = w.str.fullmatch(NUMBER).fillna(False)
    kg = (pd.to_numeric(w.where(ok)) * 1000).round()
    df["WeightKG"] = kg.astype("string").str.replace(r"\.0$", "", regex=True).where(ok, w)
    return df


def steps_for(name):
    """The named step list for one source. Shape first, then text, then type, then mode."""
    steps = []
    if name == "road":                                          # only road has a blank line and a footer
        steps += [("RemovedBlankRows", drop_blank_rows(name)), ("RemovedTotalRow", drop_total_row(name))]
    steps += [("RenamedToContract", rename_to_contract(name)), ("AddedModeKey", add_mode_key(name))]
    return steps


def clean_steps_for(name):
    steps = [("TrimmedText", trim_text), ("StatusProperCase", status_proper_case)]
    steps.append(("PrefixedRailIDs", prefix_rail_ids) if name == "rail" else ("UppercasedIDs", upper_ids))
    steps.append(("ParsedDates", parse_dates(name)))
    if name == "rail":
        steps.append(("ConvertedTonsToKG", tons_to_kg))
    return steps


# The named STEPS list: every step has a name, in run order, for each source.
SHAPE_STEPS = {name: steps_for(name) for name in ("marine", "rail", "road")}
CLEAN_STEPS = {name: clean_steps_for(name) for name in ("marine", "rail", "road")}
STEPS = {name: SHAPE_STEPS[name] + CLEAN_STEPS[name] for name in ("marine", "rail", "road")}


# %% dimensions that this week has to build
def normalise_business(name):
    """'Pak Agro Exports (Pvt) Ltd' and 'Pak Agro Exports' compare equal; the legal suffix is not part of the name."""
    words = re.sub(r"[^a-z0-9 ]", " ", str(name).lower()).split()
    return " ".join(w for w in words if w not in NOISE_WORDS)


def build_dim_customer(registry):
    """40 businesses and Unknown. The six second registrations are kept as aliases, as Week 3 did for cities."""
    reg = registry.copy()
    reg["Match"] = reg.CustomerName.map(normalise_business)
    reg = reg.sort_values("CustomerID").reset_index(drop=True)
    rows, id_to_key = [], {}
    for key, (match, grp) in enumerate(reg.groupby("Match", sort=False), start=1):
        first = grp.iloc[0]                                      # the lowest registry ID survives
        for cid in grp.CustomerID:
            id_to_key[cid] = key
        extra = grp.iloc[1:]
        rows.append({"CustomerKey": key, "CustomerID": first.CustomerID, "CustomerName": first.CustomerName,
                     "City": first.City, "Sector": first.Sector, "SignedUp": grp.SignedUp.min(),
                     "RawAliases": " | ".join(f"{r.CustomerID} {r.CustomerName}" for r in extra.itertuples())})
    dim = pd.DataFrame(rows)
    dim = pd.concat([dim, pd.DataFrame([{"CustomerKey": -1, "CustomerID": "Unknown", "CustomerName": "Unknown",
                                         "City": "Unknown", "Sector": "Unknown", "SignedUp": "",
                                         "RawAliases": ""}])], ignore_index=True)
    return dim, id_to_key


def build_dim_date(first, last):
    """A gapless date dimension: every day from first to last, same columns and conventions as Week 4."""
    days = pd.date_range(first, last, freq="D")
    d = pd.DataFrame({"FullDate": days})
    d["DateKey"] = d.FullDate.dt.year * 10000 + d.FullDate.dt.month * 100 + d.FullDate.dt.day
    d["Year"] = d.FullDate.dt.year
    d["Quarter"] = d.FullDate.dt.quarter
    d["MonthNumber"] = d.FullDate.dt.month
    d["MonthName"] = d.FullDate.dt.month_name()
    d["DayOfMonth"] = d.FullDate.dt.day
    d["DayOfWeek"] = (d.FullDate.dt.dayofweek + 1) % 7 + 1          # Sunday = 1, as in Week 4
    d["DayName"] = d.FullDate.dt.day_name()
    d["IsWeekend"] = d.DayOfWeek.isin([1, 7]).map({True: "Yes", False: "No"})
    d["IsHoliday"] = d.FullDate.isin(HOLIDAYS).map({True: "Yes", False: "No"})
    d["FullDate"] = d.FullDate.dt.strftime("%Y-%m-%d")
    return d[["DateKey", "FullDate", "Year", "Quarter", "MonthNumber", "MonthName", "DayOfMonth",
              "DayOfWeek", "DayName", "IsWeekend", "IsHoliday"]]


def alias_lookup():
    """23 spellings, 14 cities: DimCity.RawAliases split into rows (the Week 5 alias map)."""
    dim = pd.read_csv(DIMS / "DimCity.csv")
    out = (dim[["CityKey", "RawAliases"]]
           .assign(RawAliases=lambda d: d.RawAliases.str.split(" | ", regex=False))
           .explode("RawAliases"))
    out["RawAliases"] = out.RawAliases.str.strip()
    out = out[out.RawAliases.notna() & (out.RawAliases != "")]
    return out.rename(columns={"RawAliases": "RawSpelling"}).reset_index(drop=True)


# %% profile (taken BEFORE any value is changed)
def profile(shaped, alias, city_names, statuses):
    """Eight contract columns: blanks, distinct raw values, rows that fail the rule, rows that need a text transform."""
    s = shaped.copy()
    blank = lambda col: int((s[col].astype("string").str.strip().fillna("") == "").sum())
    distinct = lambda col: int(s.loc[s[col].astype("string").str.strip().fillna("") != "", col].nunique())

    # canonical text, only to COUNT what would need a transform; nothing in staging is changed
    canon_id = s.ShipmentID.astype("string").str.strip().str.upper()
    canon_id = canon_id.where(s.SourceFile != "rail_march.xlsx", "RL-" + canon_id)
    canon_id = canon_id.where(s.ShipmentID.astype("string").str.strip() != "", "")
    id_blank = int((canon_id == "").sum())
    id_dups = int(canon_id[canon_id != ""].duplicated().sum())

    date_ok = pd.Series(False, index=s.index)
    for name, file in (("marine", "marine_march.csv"), ("rail", "rail_march.xlsx"), ("road", "road_march.csv")):
        m = s.SourceFile == file
        parsed = pd.to_datetime(s.loc[m, "ShipDate"].str.strip(), format=DATE_FORMAT[name], errors="coerce")
        date_ok[m] = parsed.between(*PERIOD)

    w = s.WeightKG.astype("string").str.strip().fillna("")
    w_num = w.str.fullmatch(NUMBER).fillna(False)
    w_bad = (~w_num) | (pd.to_numeric(w.where(w_num), errors="coerce") <= 0)
    c = s.FreightCostPKR.astype("string").str.strip().fillna("")
    c_bad = ~c.str.fullmatch(NUMBER).fillna(False)

    spell = set(alias.RawSpelling)
    name_of = dict(zip(alias.RawSpelling, alias.CityKey.map(city_names)))
    def city_stats(col):
        raw = s[col].astype("string").fillna("")
        resolved = raw.str.strip().isin(spell)
        needs = resolved & (raw != raw.str.strip().map(name_of))      # right city, another spelling or stray space
        return int((~resolved).sum()), int(needs.sum())
    o_fail, o_need = city_stats("OriginRaw")
    d_fail, d_need = city_stats("DestRaw")

    st = s.StatusRaw.astype("string").fillna("")
    st_clean = st.str.replace(r"\s+", " ", regex=True).str.strip().str.title()
    st_fail = int((~st_clean.isin(statuses)).sum())
    st_need = int((st_clean.isin(statuses) & (st != st_clean)).sum())

    need_id = int(((s.ShipmentID.astype("string").fillna("") != canon_id) & (canon_id != "")).sum())

    rows = [
        ("ShipmentID", blank("ShipmentID"), distinct("ShipmentID"), id_blank + id_dups, need_id),
        ("ShipDate", blank("ShipDate"), distinct("ShipDate"), int((~date_ok).sum()), None),
        ("Origin", blank("OriginRaw"), distinct("OriginRaw"), o_fail, o_need),
        ("Destination", blank("DestRaw"), distinct("DestRaw"), d_fail, d_need),
        ("WeightKG", blank("WeightKG"), distinct("WeightKG"), int(w_bad.sum()), None),
        ("FreightCostPKR", blank("FreightCostPKR"), distinct("FreightCostPKR"), int(c_bad.sum()), None),
        ("StatusRaw", blank("StatusRaw"), distinct("StatusRaw"), st_fail, st_need),
        ("CustomerID", blank("CustomerID"), distinct("CustomerID"), 0, None),
    ]
    out = pd.DataFrame(rows, columns=["Column", "Blank", "DistinctRaw", "FailsRule", "NeedsTextTransform"])
    out.attrs["id_blank"], out.attrs["id_duplicates"] = id_blank, id_dups
    return out


def raw_value(source_file, raw_record, contract_column):
    """The value of one contract column exactly as it arrived in the source line (raw record = source order)."""
    name = {"marine_march.csv": "marine", "road_march.csv": "road", "rail_march.xlsx": "rail"}[source_file]
    src_col = {v: k for k, v in RENAME[name].items()}[contract_column]
    return raw_record.split("|")[list(RENAME[name]).index(src_col)]


# %% reject route
REJECT_RULES = [   # (column, reason, test on the cleaned frame); the first rule a row fails names the reject
    ("ShipmentID", "ShipmentID is blank", lambda d: d.ShipmentID.fillna("") == ""),
    ("ShipDate", "ShipDate does not parse, or is outside the month", lambda d: ~d.ShipDate.between(*PERIOD)),
    ("WeightKG", "WeightKG is text, not a number",
     lambda d: ~d.WeightKG.astype("string").str.fullmatch(NUMBER).fillna(False)),
    ("WeightKG", "WeightKG is not greater than zero",
     lambda d: pd.to_numeric(d.WeightKG, errors="coerce") <= 0),
    ("FreightCostPKR", "FreightCostPKR is text, not a number",
     lambda d: ~d.FreightCostPKR.astype("string").str.fullmatch(NUMBER).fillna(False)),
]


def split_routes(appended, run_time):
    """Reject route versus load route. Returns (reject_log, loadable, per-rule counts)."""
    reason = pd.Series("", index=appended.index)
    column = pd.Series("", index=appended.index)
    counts = {}
    for col, why, test in REJECT_RULES:
        hit = test(appended).fillna(False)
        counts[why] = int(hit.sum())                    # rows failing this rule, even if another rule fired first
        first = hit & (reason == "")
        reason[first], column[first] = why, col
    bad = reason != ""
    rej = appended[bad].copy()
    # the value exactly as it arrived, read back from the raw record
    values = [raw_value(r.SourceFile, r.RawRecord, column[idx]) for idx, r in rej.iterrows()]
    log = pd.DataFrame({
        "RunTimestamp": run_time, "SourceFile": rej.SourceFile.values, "SourceLine": rej.SourceLine.values,
        "FailedColumn": column[bad].values, "FailedValue": values, "Reason": reason[bad].values,
        "RawRecord": rej.RawRecord.values})
    log = log.sort_values(["SourceFile", "SourceLine"]).reset_index(drop=True)
    log.insert(0, "RejectID", range(1, len(log) + 1))
    return log, appended[~bad].copy(), counts


# %% conform and key
def conform(df, alias):
    """Left merge twice, then null -> -1. how='left' keeps every row, so an unknown city is routed, not dropped."""
    for raw, key in (("OriginRaw", "OriginCityKey"), ("DestRaw", "DestCityKey")):
        df = df.merge(alias.rename(columns={"RawSpelling": raw, "CityKey": key}), on=raw, how="left")
        df[key] = df[key].fillna(-1).astype("int64")
    return df


# %% pipeline
def run_pipeline(src=MARCH):
    """Runs every step. Returns the published tables and every intermediate frame."""
    RUN_LOG.clear()
    run_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    frames, landed, shaped, cleaned = {}, {}, [], []

    for name in ("marine", "rail", "road"):
        df = extract(src, name)
        landed[name] = df.copy()
        frames[(name, "Source")] = df.copy()
        for step_name, fn in SHAPE_STEPS[name]:           # shape first: drop junk lines, rename, add the mode
            df = fn(df)
            frames[(name, step_name)] = df.copy()
        shaped.append(df.copy())
        for step_name, fn in CLEAN_STEPS[name]:           # then text, then type and unit
            df = fn(df)
            frames[(name, step_name)] = df.copy()
        cleaned.append(df)

    staging_raw = pd.concat(shaped, ignore_index=True)          # the profile is taken here: nothing transformed
    appended = pd.concat(cleaned, ignore_index=True)            # AppendedQueries: 1,284, nothing removed yet
    frames[("fact", "AppendedQueries")] = appended.copy()

    dims = {n: pd.read_csv(DIMS / f"{n}.csv") for n in ("DimCity", "DimRoute", "DimMode", "DimStatus")}
    alias = alias_lookup()
    check_alias = pd.read_csv(DATA / "alias_lookup.csv")        # the given map, used only to check mine
    assert len(alias) == 23 and alias.CityKey.nunique() == 14
    assert set(zip(alias.RawSpelling, alias.CityKey)) == set(zip(check_alias.RawSpelling, check_alias.CityKey))
    city_names = dict(zip(dims["DimCity"].CityKey, dims["DimCity"].CityName))
    statuses = [s for s in dims["DimStatus"].StatusName if s != "Unknown"]
    prof = profile(staging_raw, alias, city_names, statuses)

    # --- route 1: reject ---
    reject_log, loadable, rule_counts = split_routes(appended, run_time)
    frames[("fact", "SplitRejects")] = loadable.copy()

    # --- route 2: load. Trim and cast are done, so now the duplicates can be found ---
    deduped = loadable.drop_duplicates(subset=["ShipmentID"])  # on the key, never bare, after the trim
    removed = len(loadable) - len(deduped)
    frames[("fact", "RemovedDuplicates")] = deduped.copy()

    keyed = conform(deduped, alias)
    registry = pd.read_csv(DATA / "customers_master.csv")
    dim_customer, id_to_key = build_dim_customer(registry)
    dim_date = build_dim_date(*DATE_DIM_RANGE)
    keyed["CustomerKey"] = keyed.CustomerID.map(id_to_key).fillna(-1).astype("int64")
    frames[("fact", "MergedCityKeys")] = keyed.copy()
    fact_staging = keyed.reset_index(drop=True)                 # INTERMEDIATE

    star = fact_staging.copy()
    star["WeightKG"] = star.WeightKG.astype("float").round().astype("int64")
    star["FreightCostPKR"] = pd.to_numeric(star.FreightCostPKR).astype("int64")
    star["DateKey"] = (star.ShipDate.dt.year * 10000 + star.ShipDate.dt.month * 100 + star.ShipDate.dt.day)
    star = star.merge(dims["DimStatus"][["StatusKey", "StatusName"]].rename(columns={"StatusName": "StatusRaw"}),
                      on="StatusRaw", how="left")
    star = star.merge(dims["DimRoute"][["RouteKey", "OriginCityKey", "DestCityKey"]],
                      on=["OriginCityKey", "DestCityKey"], how="left")
    for k in ("StatusKey", "RouteKey"):
        star[k] = star[k].fillna(-1).astype("int64")            # a failed lookup is routed to Unknown, never dropped
    star["ShipmentCount"] = 1
    fact_published = star[["DateKey", "OriginCityKey", "DestCityKey", "RouteKey", "ModeKey", "StatusKey",
                           "CustomerKey", "ShipmentID", "WeightKG", "FreightCostPKR", "ShipmentCount"]]

    return {"landed": landed, "shaped": staging_raw, "frames": frames, "alias": alias, "profile": prof,
            "staging_rows": len(appended), "appended": appended, "reject_log": reject_log,
            "rule_counts": rule_counts, "removed": removed, "loadable_rows": len(loadable),
            "fact_staging": fact_staging, "FactShipment_March": fact_published,
            "DimCustomer": dim_customer, "DimDate": dim_date, "dims": dims, "registry": registry,
            "id_to_key": id_to_key, "log": list(RUN_LOG)}


# %% checks
def unknown_report(res):
    """The -1 counts as numbers, with the unresolved values beside them."""
    f = res["fact_staging"]
    city = (f.OriginCityKey == -1) | (f.DestCityKey == -1)
    spell = pd.concat([f.loc[f.OriginCityKey == -1, "OriginRaw"], f.loc[f.DestCityKey == -1, "DestRaw"]])
    status = res["FactShipment_March"].StatusKey == -1
    return {"city_rows": int(city.sum()), "city_spellings": spell.value_counts().to_dict(),
            "status_rows": int(status.sum()),
            "status_spellings": pd.Series([raw_value(r.SourceFile, r.RawRecord, "StatusRaw")
                                           for r in f[status.values].itertuples()]).str.strip().value_counts().to_dict(),
            "weight_on_unknown_city_kg": int(res["FactShipment_March"].loc[city.values, "WeightKG"].sum())}


def ladder(res):
    """The four ladder numbers, plus the identity that must come out at exactly zero."""
    staging, rejected, removed = res["staging_rows"], len(res["reject_log"]), res["removed"]
    loaded = len(res["FactShipment_March"])
    return {"extracted": staging, "rejected": rejected, "removed": removed, "loaded": loaded,
            "identity": staging - loaded - rejected - removed}


def ten_checks(res):
    f, ld = res["FactShipment_March"], ladder(res)
    assert ld["identity"] == 0, "rows left the pipeline unaccounted for"
    reads = {1: ld["extracted"], 2: ld["rejected"], 3: ld["removed"], 4: ld["loaded"],
             5: int(f.WeightKG.sum()), 6: int(f.FreightCostPKR.sum()),
             7: int((f.OriginCityKey == -1).sum()), 8: int((f.StatusKey == -1).sum()),
             9: int((res["DimCustomer"].CustomerKey != -1).sum()), 10: len(res["DimDate"])}
    expected = {1: 1284, 2: 24, 3: 60, 4: 1200, 5: 17_542_050, 6: 147_037_000, 7: 14, 8: 7, 9: 40, 10: 90}
    for k in range(1, 11):
        assert reads[k] == expected[k], f"check {k}: read {reads[k]}, expected {expected[k]}"
    # the sheet's check 7 is read from OriginCityKey; the destination column must agree with the 14 rows
    assert int(((f.OriginCityKey == -1) | (f.DestCityKey == -1)).sum()) == 14
    assert int((f.WeightKG < 0).sum()) == 0 and int((f.FreightCostPKR < 0).sum()) == 3   # three credit notes, kept as negatives
    assert f.ShipmentID.is_unique and f.ShipmentID.str.strip().eq(f.ShipmentID).all()
    assert res["DimDate"].DateKey.is_unique and f.DateKey.isin(res["DimDate"].DateKey).all()      # no orphan date key
    assert f.CustomerKey.isin(res["DimCustomer"].CustomerKey).all() and (f.CustomerKey != -1).all()
    assert len(res["reject_log"]) == 24 and res["reject_log"][["SourceFile", "SourceLine", "Reason"]].ne("").all().all()
    return reads


# %% export
def export(res, folder=HERE):
    folder = Path(folder)
    (folder / "star").mkdir(exist_ok=True)
    res["FactShipment_March"].to_csv(folder / "FactShipment_March.csv", index=False)
    res["reject_log"].to_csv(folder / "RejectLog.csv", index=False)
    res["DimCustomer"].to_csv(folder / "star" / "DimCustomer.csv", index=False)
    res["DimDate"].to_csv(folder / "star" / "DimDate.csv", index=False)


# %% main
if __name__ == "__main__":
    march = run_pipeline(MARCH)
    print("extract log:", march["log"])
    ld = ladder(march)
    print("ladder: extracted", ld["extracted"], "= loaded", ld["loaded"], "+ rejected", ld["rejected"],
          "+ removed as duplicate", ld["removed"], "| identity", ld["identity"])
    f = march["FactShipment_March"]
    print("SUM(WeightKG) =", f"{int(f.WeightKG.sum()):,}", "| SUM(FreightCostPKR) =", f"{int(f.FreightCostPKR.sum()):,}")
    ten_checks(march)
    print("all 10 checks passed")
    u = unknown_report(march)
    print("rows on the Unknown city member (-1):", u["city_rows"], u["city_spellings"])
    print("rows on the Unknown status member (-1):", u["status_rows"], u["status_spellings"])
    export(march)
    print("wrote FactShipment_March.csv, RejectLog.csv, star/DimCustomer.csv, star/DimDate.csv")
