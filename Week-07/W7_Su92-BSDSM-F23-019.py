"""PakFreight Week 7 - the integrated load in pandas (Integration, History and OLAP).

Submitted by : Sadia Eman Abdul Ghafoor
Roll number  : Su92-BSDSM-F23-019
Section      : BSDS-7A
Submitted to : Sir Usmar Haider

Run it from the Week-07 folder (the folder that contains data/):

    py W7_Su92-BSDSM-F23-019.py

What it does
  1. Extract the four April sources and change nothing (1,807 lines land: the road file has a blank line and a TOTAL footer).
  2. Shape: drop those two lines, flatten the JSON, rename every column to the contract.
     Profile the 1,805 shipment rows here, before any value is changed.
  3. Transform each source with named steps (text, then type and unit), then append (1,805 rows).
  4. Split the appended rows into two routes:
        REJECT  -> RejectLog_April   (the row cannot be loaded at all)
        LOAD    -> remove duplicates, conform cities, status, customer, route, then key
     A failed city, status or customer lookup is NOT a reject: the row loads on key -1 and is counted.
  5. Dimensions: DimCustomer becomes Type 2 (47 rows), DimDate grows to 120 days, DimRoute and DimMode get inserts.
  6. Integrate February, March and April (2,934 rows) WITHOUT touching a February or March row.
  7. Print the ladder, assert the twelve checks, run the second-refresh test, write the CSV files.

Stage boundary (there is no "Enable load" setting in pandas, so I mark it here):
  INTERMEDIATE (never given to users): landed frames, every frame inside FRAMES, staging, loadable
  PUBLISHED: FactShipment_April, RejectLog_April, DimCustomer, DimDate, DimRoute, DimMode, FactShipment_FebToApril
"""
from datetime import datetime
from pathlib import Path
import json
import re

import pandas as pd

# %% settings
HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
DATA = HERE / "data"
APRIL = DATA / "april"                         # the only line that changes for another month
DIMS = DATA / "dims"
CARRY = DATA / "carryforward"
PERIOD = (pd.Timestamp("2026-04-01"), pd.Timestamp("2026-04-30"))
NEW_DAYS = (pd.Timestamp("2026-04-01"), pd.Timestamp("2026-04-30"))     # DimDate grows by these days
FIRST_DAY = "2026-01-01"                        # the first day in DimDate: the first version of a customer is valid from here
OPEN_END = "9999-12-31"

CONTRACT = ["ShipmentID", "ShipDate", "OriginRaw", "DestRaw",
            "WeightKG", "FreightCostPKR", "StatusRaw", "CustomerID"]
LINEAGE = ["SourceFile", "Locator", "RawRecord"]       # carried so a rejected row can be found and re-submitted
SOURCES = ("marine", "rail", "road", "courier")
FILES = {"marine": "marine_april.csv", "rail": "rail_april.xlsx", "road": "road_april.csv",
         "courier": "courier_april.json"}
MODE_NAME = {"marine": "Marine", "rail": "Rail", "road": "Road", "courier": "Courier"}
# the heaviest single load each mode can carry (kg); the courier sub-contracts PakFreight's trucks
CAPACITY_KG = {"Marine": 25_000, "Rail": 35_000, "Road": 8_000, "Courier": 8_000}

RENAME = {
    "marine":  {"Shipment_ID": "ShipmentID", "Ship_Date": "ShipDate", "Origin_Port": "OriginRaw",
                "Dest_Port": "DestRaw", "Weight_KG": "WeightKG", "Cost_PKR": "FreightCostPKR",
                "Status": "StatusRaw", "Customer_Ref": "CustomerID"},
    "road":    {"trip_id": "ShipmentID", "trip_date": "ShipDate", "from_city": "OriginRaw",
                "to_city": "DestRaw", "weight_kg": "WeightKG", "cost_pkr": "FreightCostPKR",
                "status": "StatusRaw", "customer_id": "CustomerID"},
    # rail weight is in TONNES: it is converted to kg BEFORE the append, never after
    "rail":    {"consignment_no": "ShipmentID", "date": "ShipDate", "from_station": "OriginRaw",
                "to_station": "DestRaw", "net_tons": "WeightKG", "freight_charges": "FreightCostPKR",
                "consignment_status": "StatusRaw", "customer_code": "CustomerID"},
    # courier weight is in GRAMS, status is an integer code, and the customer sits inside the record
    "courier": {"consignment": "ShipmentID", "booked_at": "ShipDate", "pickup.city": "OriginRaw",
                "dropoff.city": "DestRaw", "weight_grams": "WeightKG", "charge.amount": "FreightCostPKR",
                "status_code": "StatusRaw", "customer.ref": "CustomerID"},
}
ID_COLUMN = {"marine": "Shipment_ID", "road": "trip_id", "rail": "consignment_no", "courier": "consignment"}
FIRST_DATA_LINE = {"marine": 2, "road": 2, "rail": 4}     # csv: line 1 is the header; rail: two title rows + header
DATE_FORMAT = {"marine": "%d/%m/%Y",                      # day first text, STATED
               "road": "%Y-%m-%d",                        # ISO text, STATED
               "rail": "%Y-%m-%d %H:%M:%S",               # Excel dates read as text
               "courier": "%Y-%m-%dT%H:%M:%S%z"}          # ISO timestamp with the +05:00 offset
NUMBER = r"-?\d+(\.\d+)?"                                 # a plain number: no commas, no letters, no e-notation
NOISE_WORDS = {"pvt", "ltd", "limited", "co", "company"}  # dropped when comparing business names

RUN_LOG = []                                              # extract log: one line per file


# %% extract
def extract(name):
    """E1 connect and E2 land. Corrects nothing. Every value stays text, as it arrived."""
    file = FILES[name]
    if name == "courier":
        doc = json.loads((APRIL / file).read_text(encoding="utf-8"))
        records = doc["consignments"]
        df = pd.json_normalize(records, sep=".")
        df = df.astype(object).where(df.notna(), "").astype(str)     # null becomes blank text; numbers stay as written
        df.insert(0, "SourceFile", file)
        df.insert(1, "Locator", [f"consignments[{i}]" for i in range(len(df))])
        df["RawRecord"] = [json.dumps(r, separators=(",", ":"), ensure_ascii=False) for r in records]
        status_codes = doc["status_codes"]
    else:
        if name == "rail":
            df = pd.read_excel(APRIL / file, sheet_name="Consignments", skiprows=2, dtype=str, keep_default_na=False)
        else:
            df = pd.read_csv(APRIL / file, dtype=str, keep_default_na=False)
        df.insert(0, "SourceFile", file)
        df.insert(1, "Locator", [f"line {n}" for n in range(FIRST_DATA_LINE[name], FIRST_DATA_LINE[name] + len(df))])
        raw_cols = [c for c in df.columns if c not in ("SourceFile", "Locator")]
        df["RawRecord"] = df[raw_cols].agg("|".join, axis=1)
        status_codes = None
    RUN_LOG.append({"source": file, "read_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "lines_landed": len(df)})
    df.attrs["status_codes"] = status_codes
    return df


# %% shape steps (structural)
def drop_blank_rows(name):
    def step(df):
        other = df.drop(columns=LINEAGE).apply(lambda c: c.astype("string").str.strip().fillna("")).eq("").all(axis=1)
        return df[~other]                          # only a line that is empty in EVERY column goes
    return step


def drop_total_row(name):
    def step(df):
        ids = df[ID_COLUMN[name]].astype("string").str.strip().str.upper()
        return df[ids != "TOTAL"]
    return step


def rename_to_contract(name):
    def step(df):
        df = df.rename(columns=RENAME[name])
        return df
    return step


def add_mode(name):
    def step(df):
        df = df.copy()
        df["SourceMode"] = MODE_NAME[name]
        return df[CONTRACT + ["SourceMode"] + LINEAGE]
    return step


# %% text and type steps
def trim_text(df):
    df = df.copy()
    for c in ("OriginRaw", "DestRaw", "CustomerID"):
        df[c] = df[c].astype("string").str.strip()
    return df


def status_proper_case(df):
    df = df.copy()
    df["StatusRaw"] = (df.StatusRaw.astype("string").str.replace(r"\s+", " ", regex=True).str.strip().str.title())
    return df


def map_status_codes(df, codes, known):
    """Courier only. A code whose name is a DimStatus member becomes that name. Codes 7 and 9 are left as the code:
    the warehouse was never told about them, so they are routed to Unknown and not guessed."""
    df = df.copy()
    name_of = {str(k): v for k, v in codes.items() if v in known}
    df["StatusRaw"] = df.StatusRaw.astype("string").str.strip().map(lambda c: name_of.get(c, c))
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
        raw = df.ShipDate.astype("string").str.strip()
        # errors="coerce": a date that cannot be read becomes NaT and is rejected later, with its raw value kept
        parsed = pd.to_datetime(raw, format=DATE_FORMAT[name], errors="coerce")
        if name == "courier":                                # keep the wall-clock day as written, then cut the time off
            parsed = parsed.apply(lambda t: t.tz_localize(None) if pd.notna(t) else t)
            parsed = pd.to_datetime(parsed).dt.normalize()
        df["ShipDate"] = parsed
        return df
    return step


def _numeric_kg(df, factor):
    df = df.copy()
    w = df.WeightKG.astype("string").str.strip()
    ok = w.str.fullmatch(NUMBER).fillna(False)
    kg = (pd.to_numeric(w.where(ok)) * factor).round(3)
    text = kg.astype("string").str.replace(r"\.0+$", "", regex=True)
    df["WeightKG"] = text.where(ok, w)                       # text such as 'TBC' is left alone so the reject route sees it
    return df


def tons_to_kg(df):
    """Rail only, BEFORE the append."""
    return _numeric_kg(df, 1000)


def grams_to_kg(df):
    """Courier only, BEFORE the append."""
    return _numeric_kg(df, 0.001)


def shape_steps_for(name):
    steps = []
    if name == "road":                                        # only road has a blank line and a footer
        steps += [("RemovedBlankRows", drop_blank_rows(name)), ("RemovedTotalRow", drop_total_row(name))]
    steps += [("RenamedToContract", rename_to_contract(name)), ("AddedSourceMode", add_mode(name))]
    return steps


def clean_steps_for(name, status_codes=None, known_statuses=()):
    steps = [("TrimmedText", trim_text)]
    if name == "courier":
        steps.append(("MappedStatusCodes", lambda df: map_status_codes(df, status_codes, known_statuses)))
    steps.append(("StatusProperCase", status_proper_case))
    steps.append(("PrefixedRailIDs", prefix_rail_ids) if name == "rail" else ("UppercasedIDs", upper_ids))
    steps.append(("ParsedDates", parse_dates(name)))
    if name == "rail":
        steps.append(("ConvertedTonsToKG", tons_to_kg))
    if name == "courier":
        steps.append(("ConvertedGramsToKG", grams_to_kg))
    return steps


# The named STEPS list: every step has a name, in run order, for each source.
SHAPE_STEPS = {n: shape_steps_for(n) for n in SOURCES}
STEPS = {n: SHAPE_STEPS[n] + clean_steps_for(n) for n in SOURCES}


# %% dimensions this week has to build or grow
def normalise_business(name):
    """'Pak Agro Exports (Pvt) Ltd' and 'Pak Agro Exports' compare equal; the legal suffix is not part of the name."""
    words = re.sub(r"[^a-z0-9 ]", " ", str(name).lower()).split()
    return " ".join(w for w in words if w not in NOISE_WORDS)


def business_map(registry):
    """CU-9xx second registrations map to the business ID of the first registration (46 IDs, 40 businesses)."""
    reg = registry.copy()
    reg["Match"] = reg.CustomerName.map(normalise_business)
    first = reg.sort_values("CustomerID").groupby("Match").CustomerID.first()
    return dict(zip(reg.CustomerID, reg.Match.map(first)))


def add_type2_columns(carry):
    """Step 1 of Type 2: the shipped dimension has no history columns. Every row becomes version one."""
    dim = carry.copy()
    dim["ValidFrom"], dim["ValidTo"], dim["RowIsCurrent"] = FIRST_DAY, OPEN_END, "Yes"
    return dim


def apply_changes(dim, changes, city_province):
    """Step 2: one new version per change. The old row is closed (ValidTo = the day before), never edited.
    Idempotent: a change whose version already exists is skipped, so a second refresh adds nothing."""
    dim = dim.copy()
    for ch in changes.sort_values("ChangeID").itertuples():
        eff = pd.Timestamp(ch.EffectiveDate)
        mine = dim[dim.CustomerID == ch.CustomerID]
        if (mine.ValidFrom == eff.strftime("%Y-%m-%d")).any():
            continue                                          # already applied on an earlier run
        old = mine[mine.RowIsCurrent == "Yes"].iloc[0]
        new = old.copy()
        if ch.Attribute == "City":
            new["HQCity"], new["HQProvince"] = ch.NewValue, city_province[ch.NewValue]
        elif ch.Attribute == "Sector":
            new["Sector"] = ch.NewValue
        elif ch.Attribute == "CustomerName":
            new["CustomerName"] = ch.NewValue
        else:
            raise ValueError(f"unknown attribute {ch.Attribute}")
        dim.loc[old.name, ["ValidTo", "RowIsCurrent"]] = [(eff - pd.Timedelta(days=1)).strftime("%Y-%m-%d"), "No"]
        new["CustomerKey"] = int(dim.CustomerKey.max()) + 1
        new["ValidFrom"], new["ValidTo"], new["RowIsCurrent"] = eff.strftime("%Y-%m-%d"), OPEN_END, "Yes"
        dim = pd.concat([dim, new.to_frame().T], ignore_index=True)
    dim["CustomerKey"] = dim.CustomerKey.astype("int64")
    unknown = dim[dim.CustomerKey == -1]
    return pd.concat([dim[dim.CustomerKey != -1].sort_values("CustomerKey"), unknown], ignore_index=True)


def customer_key_for(dim, business_id, ship_date):
    """The lookup is no longer CustomerID -> CustomerKey. It is CustomerID AND the shipment date -> CustomerKey."""
    versions = dim[dim.CustomerKey != -1][["CustomerKey", "CustomerID", "ValidFrom", "ValidTo"]].copy()
    versions["ValidFrom"], versions["ValidTo"] = pd.to_datetime(versions.ValidFrom), pd.to_datetime(versions.ValidTo)
    left = pd.DataFrame({"row": range(len(business_id)), "CustomerID": business_id.values, "ShipDate": ship_date.values})
    m = left.merge(versions, on="CustomerID", how="left")
    m = m[(m.ShipDate >= m.ValidFrom) & (m.ShipDate <= m.ValidTo)]
    key = pd.Series(-1, index=range(len(business_id)), dtype="int64")
    key.loc[m.row.values] = m.CustomerKey.values
    return key.values


def build_date_rows(first, last):
    """A gapless run of days with the same columns and conventions as the shipped DimDate."""
    days = pd.date_range(first, last, freq="D")
    d = pd.DataFrame({"FullDate": days})
    d["DateKey"] = d.FullDate.dt.year * 10000 + d.FullDate.dt.month * 100 + d.FullDate.dt.day
    d["Year"], d["Quarter"], d["MonthNumber"] = d.FullDate.dt.year, d.FullDate.dt.quarter, d.FullDate.dt.month
    d["MonthName"], d["DayOfMonth"] = d.FullDate.dt.month_name(), d.FullDate.dt.day
    d["DayOfWeek"] = (d.FullDate.dt.dayofweek + 1) % 7 + 1          # Sunday = 1, as in Week 4
    d["DayName"] = d.FullDate.dt.day_name()
    d["IsWeekend"] = d.DayOfWeek.isin([1, 7]).map({True: "Yes", False: "No"})
    d["IsHoliday"] = "No"                                            # no public holiday is given for April: assumption
    d["FullDate"] = d.FullDate.dt.strftime("%Y-%m-%d")
    return d[["DateKey", "FullDate", "Year", "Quarter", "MonthNumber", "MonthName", "DayOfMonth",
              "DayOfWeek", "DayName", "IsWeekend", "IsHoliday"]]


def grow_dim_date(shipped):
    """Inserts only: the 90 shipped rows are kept exactly as they are and April's 30 days are added."""
    return pd.concat([shipped, build_date_rows(*NEW_DAYS)], ignore_index=True)


def grow_dim_route(route, lanes, city_name, city_province):
    """A new lane is an INSERT. Existing RouteKeys never change, so no February or March row is touched."""
    have = set(zip(route.OriginCityKey, route.DestCityKey))
    new = sorted(l for l in set(lanes) if l not in have and -1 not in l)
    rows = []
    for i, (o, d) in enumerate(new, start=int(route[route.RouteKey != -1].RouteKey.max()) + 1):
        same = city_province[o] == city_province[d]
        rows.append({"RouteKey": i, "OriginCityKey": o, "DestCityKey": d,
                     "RouteName": f"{city_name[o]} -> {city_name[d]}",
                     "Corridor": f"{city_province[o]} Local" if same else "North-South Trunk",
                     "DistanceBand": "under 500 km" if same else "500-1,000 km"})
    known = route[route.RouteKey != -1]
    unknown = route[route.RouteKey == -1]
    return pd.concat([known, pd.DataFrame(rows), unknown], ignore_index=True)


def grow_dim_mode(mode):
    """Courier is an INSERT: ModeKey 4, before the Unknown row."""
    row = {"ModeKey": 4, "ModeName": "Courier", "Carrier": "ShaheenEx Courier Services",
           "TonnageClass": "Light (under 8 t)", "CostProfile": "High cost / fast", "IsContainerised": "No"}
    if (mode.ModeKey == 4).any():
        return mode
    return pd.concat([mode[mode.ModeKey != -1], pd.DataFrame([row]), mode[mode.ModeKey == -1]], ignore_index=True)


def alias_lookup():
    """23 spellings, 14 cities: DimCity.RawAliases split into rows (the Week 5 alias map)."""
    dim = pd.read_csv(DIMS / "DimCity.csv")
    out = (dim[["CityKey", "RawAliases"]]
           .assign(RawAliases=lambda d: d.RawAliases.str.split(" | ", regex=False)).explode("RawAliases"))
    out["RawAliases"] = out.RawAliases.str.strip()
    out = out[out.RawAliases.notna() & (out.RawAliases != "")]
    return out.rename(columns={"RawAliases": "RawSpelling"}).reset_index(drop=True)


# %% canonical values (used to COUNT and to REJECT; nothing in staging is changed by them)
def canonical_weight_kg(df):
    """The weight as a number of kilograms, or NaN when it is not a number. Rail is tonnes, courier is grams."""
    w = df.WeightKG.astype("string").str.strip().fillna("")
    ok = w.str.fullmatch(NUMBER).fillna(False)
    factor = df.SourceMode.map({"Marine": 1, "Rail": 1000, "Road": 1, "Courier": 0.001})
    return pd.to_numeric(w.where(ok)) * factor


def canonical_date(df):
    out = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for name in SOURCES:
        m = df.SourceMode == MODE_NAME[name]
        raw = df.loc[m, "ShipDate"].astype("string").str.strip()
        p = pd.to_datetime(raw, format=DATE_FORMAT[name], errors="coerce")
        if name == "courier":
            p = pd.to_datetime(p.apply(lambda t: t.tz_localize(None) if pd.notna(t) else t)).dt.normalize()
        out[m] = p
    return out


def canonical_status(df, codes, known):
    s = df.StatusRaw.astype("string").fillna("").str.strip()
    name_of = {str(k): v for k, v in codes.items() if v in known}
    s = s.where(df.SourceMode != "Courier", s.map(lambda c: name_of.get(c, c)))
    return s.str.replace(r"\s+", " ", regex=True).str.strip().str.title()


# %% profile (taken BEFORE any value is changed)
def profile(shaped, alias, city_names, statuses, codes, registry):
    """Eight contract columns: blanks, distinct raw values, rows that fail the rule, rows that need a text transform."""
    s = shaped.copy()
    txt = lambda col: s[col].astype("string").fillna("")
    blank = lambda col: int((txt(col).str.strip() == "").sum())
    distinct = lambda col: int(txt(col)[txt(col).str.strip() != ""].nunique())

    canon_id = txt("ShipmentID").str.strip().str.upper()
    canon_id = canon_id.where((s.SourceMode != "Rail") | (canon_id == ""), "RL-" + canon_id)
    need_id = int(((txt("ShipmentID") != canon_id) & (canon_id != "")).sum())

    date_ok = canonical_date(s).between(*PERIOD)
    kg = canonical_weight_kg(s)
    cap = s.SourceMode.map(CAPACITY_KG)
    w_bad = kg.isna() | (kg <= 0) | (kg > cap)
    c_bad = ~txt("FreightCostPKR").str.strip().str.fullmatch(NUMBER).fillna(False)

    spell = set(alias.RawSpelling)
    name_of = dict(zip(alias.RawSpelling, alias.CityKey.map(city_names)))

    def city_stats(col):
        raw = txt(col)
        resolved = raw.str.strip().isin(spell)
        needs = resolved & (raw != raw.str.strip().map(name_of))
        return int((~resolved).sum()), int(needs.sum())
    o_fail, o_need = city_stats("OriginRaw")
    d_fail, d_need = city_stats("DestRaw")

    st = canonical_status(s, codes, statuses)
    st_fail = int((~st.isin(statuses)).sum())
    st_need = int((st.isin(statuses) & (txt("StatusRaw") != st)).sum())

    biz = business_map(registry)
    cust = txt("CustomerID").str.strip()
    c_fail = int((~cust.isin(biz)).sum())
    c_need = int((cust.isin(biz) & ((txt("CustomerID") != cust) | (cust.map(biz) != cust))).sum())

    rows = [
        ("ShipmentID", blank("ShipmentID"), distinct("ShipmentID"), int((canon_id == "").sum()), need_id),
        ("ShipDate", blank("ShipDate"), distinct("ShipDate"), int((~date_ok).sum()), 0),
        ("OriginCity", blank("OriginRaw"), distinct("OriginRaw"), o_fail, o_need),
        ("DestCity", blank("DestRaw"), distinct("DestRaw"), d_fail, d_need),
        ("WeightKG", blank("WeightKG"), distinct("WeightKG"), int(w_bad.sum()), 0),
        ("FreightCostPKR", blank("FreightCostPKR"), distinct("FreightCostPKR"), int(c_bad.sum()), 0),
        ("Status", blank("StatusRaw"), distinct("StatusRaw"), st_fail, st_need),
        ("CustomerID", blank("CustomerID"), distinct("CustomerID"), c_fail, c_need),
    ]
    out = pd.DataFrame(rows, columns=["Column", "Blank", "DistinctRaw", "FailsRule", "NeedsTextTransform"])
    failing = (canon_id == "") | ~date_ok | w_bad | c_bad | ~st.isin(statuses) | ~cust.isin(biz)
    for col in ("OriginRaw", "DestRaw"):
        failing |= ~txt(col).str.strip().isin(spell)
    out.attrs["distinct_rows_failing"] = int(failing.sum())
    return out


def raw_value(source_file, raw_record, contract_column):
    """The value of one contract column exactly as it arrived in the source record."""
    name = {v: k for k, v in FILES.items()}[source_file]
    src_col = {v: k for k, v in RENAME[name].items()}[contract_column]
    if name == "courier":
        rec = json.loads(raw_record)
        for part in src_col.split("."):
            rec = rec.get(part) if isinstance(rec, dict) else None
        return "" if rec is None else str(rec)
    return raw_record.split("|")[list(RENAME[name]).index(src_col)]


# %% reject route
REJECT_RULES = [   # (column, reason, test on the cleaned frame); the first rule a row fails names the reject
    ("ShipmentID", "ShipmentID is blank", lambda d: d.ShipmentID.fillna("") == ""),
    ("ShipDate", "ShipDate does not parse, or is not in April 2026", lambda d: ~d.ShipDate.between(*PERIOD)),
    ("WeightKG", "WeightKG is text, not a number",
     lambda d: ~d.WeightKG.astype("string").str.fullmatch(NUMBER).fillna(False)),
    ("WeightKG", "WeightKG is not greater than zero", lambda d: pd.to_numeric(d.WeightKG, errors="coerce") <= 0),
    ("WeightKG", "WeightKG is heavier than the mode's heaviest vehicle",
     lambda d: pd.to_numeric(d.WeightKG, errors="coerce") > d.SourceMode.map(CAPACITY_KG)),
    ("FreightCostPKR", "FreightCostPKR is blank or text, not a number",
     lambda d: ~d.FreightCostPKR.astype("string").str.fullmatch(NUMBER).fillna(False)),
]


def split_routes(appended, run_time):
    """Reject route versus load route. Returns (reject_log, loadable, per-rule counts)."""
    reason = pd.Series("", index=appended.index)
    column = pd.Series("", index=appended.index)
    counts = {}
    for col, why, test in REJECT_RULES:
        hit = test(appended).fillna(False)
        counts[why] = int(hit.sum())
        first = hit & (reason == "")
        reason[first], column[first] = why, col
    bad = reason != ""
    rej = appended[bad].copy()
    values = [raw_value(r.SourceFile, r.RawRecord, column[idx]) for idx, r in rej.iterrows()]
    log = pd.DataFrame({
        "RunTimestamp": run_time, "SourceFile": rej.SourceFile.values, "Locator": rej.Locator.values,
        "FailedColumn": column[bad].values, "FailedValue": values, "Reason": reason[bad].values,
        "RawRecord": rej.RawRecord.values})
    log["_order"] = log.Locator.str.extract(r"(\d+)").astype(int)
    log = log.sort_values(["SourceFile", "_order"]).drop(columns="_order").reset_index(drop=True)
    log.insert(0, "RejectID", range(1, len(log) + 1))
    return log, appended[~bad].copy(), counts


# %% conform and key
def conform_cities(df, alias):
    """Left merge twice, then null -> -1. how='left' keeps every row, so an unknown city is routed, not dropped."""
    for raw, key in (("OriginRaw", "OriginCityKey"), ("DestRaw", "DestCityKey")):
        df = df.merge(alias.rename(columns={"RawSpelling": raw, "CityKey": key}), on=raw, how="left")
        df[key] = df[key].fillna(-1).astype("int64")
    return df


def remove_same_id(df):
    """Same ShipmentID, after the trim and upper case, anywhere in the load: the later copy goes."""
    return df.drop_duplicates(subset=["ShipmentID"], keep="first")


def remove_cross_carrier(df):
    """The business key (day, lane, weight, customer) is a claim about the data, so it is SCOPED.
    A group is one consignment filed twice only when one row is Road (PakFreight Trucking) and one is Courier (ShaheenEx).
    The Courier copy is removed. Two road trips, or two couriers, that share the key are different shipments and stay."""
    df = df.copy()
    df["_bk"] = (df.ShipDate.dt.strftime("%Y-%m-%d") + "|" + df.OriginCityKey.astype(str) + "|" + df.DestCityKey.astype(str)
                 + "|" + df.WeightKG.astype(str) + "|" + df.BusinessID.fillna("?" + df.CustomerID.astype(str)))
    modes = df.groupby("_bk").SourceMode.agg(set)
    both = modes[modes.map(lambda s: "Road" in s and "Courier" in s)].index
    drop = df._bk.isin(both) & (df.SourceMode == "Courier")
    return df[~drop].drop(columns="_bk"), int(drop.sum())


# %% pipeline
def run_pipeline(dim_customer_in=None):
    """Runs every step. Returns the published tables and every intermediate frame.
    dim_customer_in is the DimCustomer already in the warehouse (None on the very first load)."""
    RUN_LOG.clear()
    run_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dims = {n: pd.read_csv(DIMS / f"{n}.csv") for n in ("DimCity", "DimRoute", "DimMode", "DimStatus", "DimDate")}
    statuses = [s for s in dims["DimStatus"].StatusName if s != "Unknown"]
    codes = json.loads((APRIL / FILES["courier"]).read_text(encoding="utf-8"))["status_codes"]
    frames, landed, shaped, cleaned = {}, {}, [], []

    for name in SOURCES:
        df = extract(name)
        landed[name] = df.copy()
        frames[(name, "Source")] = df.copy()
        for step_name, fn in SHAPE_STEPS[name]:           # shape first: drop junk lines, rename, add the mode
            df = fn(df)
            frames[(name, step_name)] = df.copy()
        shaped.append(df.copy())
        for step_name, fn in clean_steps_for(name, codes, statuses):     # then text, then type and unit
            df = fn(df)
            frames[(name, step_name)] = df.copy()
        cleaned.append(df)

    staging_raw = pd.concat(shaped, ignore_index=True)          # the profile is taken here: nothing transformed
    appended = pd.concat(cleaned, ignore_index=True)            # AppendedQueries: 1,805, nothing removed yet
    frames[("fact", "AppendedQueries")] = appended.copy()

    alias = alias_lookup()
    check_alias = pd.read_csv(DATA / "alias_lookup.csv")        # the given map, used only to check mine
    assert len(alias) == 23 and alias.CityKey.nunique() == 14
    assert set(zip(alias.RawSpelling, alias.CityKey)) == set(zip(check_alias.RawSpelling, check_alias.CityKey))
    city_names = dict(zip(dims["DimCity"].CityKey, dims["DimCity"].CityName))
    city_province = dict(zip(dims["DimCity"].CityName, dims["DimCity"].Province))
    city_province_by_key = dict(zip(dims["DimCity"].CityKey, dims["DimCity"].Province))
    registry = pd.read_csv(DATA / "customers_master.csv")
    prof = profile(staging_raw, alias, city_names, statuses, codes, registry)

    # --- route 1: reject ---
    reject_log, loadable, rule_counts = split_routes(appended, run_time)
    frames[("fact", "SplitRejects")] = loadable.copy()

    # --- route 2: load. Trim and cast are done, so now the duplicates can be found ---
    deduped = remove_same_id(loadable)
    removed_same_id = len(loadable) - len(deduped)
    frames[("fact", "RemovedSameIDCopies")] = deduped.copy()

    keyed = conform_cities(deduped, alias)
    biz = business_map(registry)
    keyed["BusinessID"] = keyed.CustomerID.map(biz)               # NaN when blank or not in the registry
    frames[("fact", "MergedCityKeys")] = keyed.copy()

    keyed, removed_cross = remove_cross_carrier(keyed)
    frames[("fact", "RemovedCrossCarrierCopies")] = keyed.copy()
    removed = removed_same_id + removed_cross

    # --- dimensions: history is added, never overwritten ---
    carry_dim = pd.read_csv(CARRY / "DimCustomer.csv")
    base = dim_customer_in if dim_customer_in is not None else add_type2_columns(carry_dim)
    changes = pd.read_csv(DATA / "customer_changes.csv")
    dim_customer = apply_changes(base, changes, city_province)

    keyed = keyed.reset_index(drop=True)
    keyed["CustomerKey"] = customer_key_for(dim_customer, keyed.BusinessID, keyed.ShipDate)
    dim_date = grow_dim_date(dims["DimDate"])
    dim_mode = grow_dim_mode(dims["DimMode"])
    modes = dict(zip(dim_mode.ModeName, dim_mode.ModeKey))
    lanes = {(o, d) for o, d in zip(keyed.OriginCityKey, keyed.DestCityKey)}
    have_lane = set(zip(dims["DimRoute"].OriginCityKey, dims["DimRoute"].DestCityKey))
    both_known = (keyed.OriginCityKey != -1) & (keyed.DestCityKey != -1)
    routes_missing_before = int((both_known & ~pd.Series([l in have_lane for l in zip(keyed.OriginCityKey, keyed.DestCityKey)],
                                                         index=keyed.index)).sum())     # April rows with no RouteKey yet
    dim_route = grow_dim_route(dims["DimRoute"], lanes, city_names, city_province_by_key)
    fact_staging = keyed.copy()                                   # INTERMEDIATE

    star = keyed.copy()
    kg = pd.to_numeric(star.WeightKG)
    assert (kg == kg.round()).all(), "a fractional kilogram reached the fact"
    star["WeightKG"] = kg.round().astype("int64")
    star["FreightCostPKR"] = pd.to_numeric(star.FreightCostPKR).astype("int64")
    star["DateKey"] = star.ShipDate.dt.year * 10000 + star.ShipDate.dt.month * 100 + star.ShipDate.dt.day
    star["ModeKey"] = star.SourceMode.map(modes).astype("int64")
    star = star.merge(dims["DimStatus"][["StatusKey", "StatusName"]].rename(columns={"StatusName": "StatusRaw"}),
                      on="StatusRaw", how="left")
    star = star.merge(dim_route[["RouteKey", "OriginCityKey", "DestCityKey"]], on=["OriginCityKey", "DestCityKey"], how="left")
    for k in ("StatusKey", "RouteKey"):
        star[k] = star[k].fillna(-1).astype("int64")            # a failed lookup is routed to Unknown, never dropped
    mar = pd.read_csv(CARRY / "FactShipment_March.csv")
    star.insert(0, "ShipmentKey", range(int(mar.ShipmentKey.max()) + 1, int(mar.ShipmentKey.max()) + 1 + len(star)))
    cols = ["ShipmentKey", "DateKey", "OriginCityKey", "DestCityKey", "RouteKey", "ModeKey", "StatusKey",
            "CustomerKey", "ShipmentID", "WeightKG", "FreightCostPKR"]
    fact_april = star[cols].copy()
    fact_april["ShipmentID"] = fact_april.ShipmentID.astype(object)       # plain text, like the shipped February and March files

    feb = pd.read_csv(CARRY / "FactShipment_Feb.csv")
    integrated = pd.concat([feb, mar, fact_april], ignore_index=True)       # February and March are appended UNCHANGED

    return {"landed": landed, "shaped": staging_raw, "frames": frames, "alias": alias, "profile": prof,
            "staging_rows": len(appended), "appended": appended, "reject_log": reject_log,
            "rule_counts": rule_counts, "removed": removed, "removed_same_id": removed_same_id,
            "removed_cross": removed_cross, "loadable_rows": len(loadable),
            "fact_staging": fact_staging, "FactShipment_April": fact_april, "FactShipment_FebToApril": integrated,
            "FactShipment_Feb": feb, "FactShipment_March": mar,
            "DimCustomer": dim_customer, "DimDate": dim_date, "DimRoute": dim_route, "DimMode": dim_mode,
            "dims": dims, "registry": registry, "business": biz, "changes": changes, "carry_dim": carry_dim,
            "routes_missing_before": routes_missing_before, "codes": codes, "log": list(RUN_LOG)}


# %% reports
def unknown_report(res):
    """The three -1 counts as numbers, with the unresolved raw values beside them."""
    f, fa = res["fact_staging"], res["FactShipment_April"]
    city = (f.OriginCityKey == -1) | (f.DestCityKey == -1)
    spell = pd.concat([f.loc[f.OriginCityKey == -1, "OriginRaw"], f.loc[f.DestCityKey == -1, "DestRaw"]])
    status = fa.StatusKey.values == -1
    cust = fa.CustomerKey.values == -1
    first_raw = lambda mask, col: pd.Series([raw_value(r.SourceFile, r.RawRecord, col) for r in f[mask].itertuples()])
    st_raw = canonical_status(f[status].assign(StatusRaw=first_raw(status, "StatusRaw").values), res["codes"],
                              set(res["dims"]["DimStatus"].StatusName))
    return {"city_rows": int(city.sum()), "city_spellings": spell.value_counts().to_dict(),
            "city_kg": int(fa.WeightKG[city.values].sum()),
            "status_rows": int(status.sum()), "status_values": st_raw.value_counts().to_dict(),
            "status_kg": int(fa.WeightKG[status].sum()),
            "customer_rows": int(cust.sum()),
            "customer_values": f.loc[cust, "CustomerID"].replace("", "(blank)").value_counts().to_dict(),
            "customer_kg": int(fa.WeightKG[cust].sum()),
            "kg_if_deleted": int(fa.WeightKG[city.values | status | cust].sum()),
            "rows_if_deleted": int(len(fa) - (city.values | status | cust).sum())}


def ladder(res):
    """The ladder numbers, plus the identity that must come out at exactly zero."""
    staging, rejected, removed = res["staging_rows"], len(res["reject_log"]), res["removed"]
    loaded = len(res["FactShipment_April"])
    return {"extracted": staging, "rejected": rejected, "removed": removed, "loaded": loaded,
            "identity": staging - loaded - rejected - removed}


def punjab_march(res, dim=None):
    """Check 12: March freight whose customer's head office is in Punjab, read through the INTEGRATED model."""
    dim = res["DimCustomer"] if dim is None else dim
    f = res["FactShipment_FebToApril"]
    march = f[(f.DateKey >= 20260301) & (f.DateKey <= 20260331)]
    prov = march.CustomerKey.map(dict(zip(dim.CustomerKey, dim.HQProvince)))
    return int(march.WeightKG[prov == "Punjab"].sum())


def twelve_checks(res):
    fa, f, ld = res["FactShipment_April"], res["FactShipment_FebToApril"], ladder(res)
    assert ld["identity"] == 0, "rows left the pipeline unaccounted for"
    reads = {1: ld["extracted"], 2: ld["rejected"], 3: ld["removed"], 4: ld["loaded"],
             5: int(fa.WeightKG.sum()), 6: int(fa.FreightCostPKR.sum()),
             7: int(((fa.OriginCityKey == -1) | (fa.DestCityKey == -1)).sum()), 8: int((fa.StatusKey == -1).sum()),
             9: int((fa.CustomerKey == -1).sum()), 10: len(res["DimCustomer"]), 11: len(res["DimDate"]),
             12: punjab_march(res)}
    expected = {1: 1805, 2: 35, 3: 70, 4: 1700, 5: 17_915_700, 6: 158_037_000, 7: 18, 8: 9, 9: 11,
                10: 47, 11: 120, 12: 7_566_850}
    for k in range(1, 13):
        assert reads[k] == expected[k], f"check {k}: read {reads[k]}, expected {expected[k]}"
    dim = res["DimCustomer"]
    assert int((fa.OriginCityKey == -1).sum()) + int((fa.DestCityKey == -1).sum()) == 18     # 9 on origin + 9 on destination, none on both
    assert (dim.RowIsCurrent == "Yes").sum() == 41 and (dim.RowIsCurrent == "No").sum() == 6
    assert dim[dim.CustomerKey != -1].CustomerID.nunique() == 40
    assert (dim.ValidTo == OPEN_END).sum() == 41
    assert int((fa.FreightCostPKR < 0).sum()) == 3 and int((fa.WeightKG <= 0).sum()) == 0     # three credit notes, as negatives
    assert fa.ShipmentID.is_unique and fa.ShipmentID.str.strip().eq(fa.ShipmentID).all()
    assert len(f) == 2934 and int(f.WeightKG.sum()) == 36_036_400 and int(f.FreightCostPKR.sum()) == 309_882_000
    assert f.ShipmentKey.is_unique and f.ShipmentKey.min() == 1 and f.ShipmentKey.max() == 2934
    assert f.DateKey.isin(res["DimDate"].DateKey).all() and f.CustomerKey.isin(dim.CustomerKey).all()
    assert f.RouteKey.isin(res["DimRoute"].RouteKey).all() and f.ModeKey.isin(res["DimMode"].ModeKey).all()
    assert int((res["FactShipment_Feb"].CustomerKey == -1).sum()) == 34
    assert int((f.CustomerKey == -1).sum()) == 45                                            # 34 February + 11 April
    # leave history alone: the February and March rows inside the integrated table are byte-for-byte the shipped ones
    shipped = pd.concat([res["FactShipment_Feb"], res["FactShipment_March"]], ignore_index=True)
    assert f.iloc[:1234].reset_index(drop=True).astype(str).equals(shipped.astype(str))
    assert int((res["reject_log"].RawRecord == "").sum()) == 0
    assert res["reject_log"][["SourceFile", "Locator", "Reason"]].ne("").all().all() and len(res["reject_log"]) == 35
    assert res["routes_missing_before"] == 197 and int((fa.RouteKey == -1).sum()) == 18
    assert len(res["DimRoute"]) == 25 and len(res["DimMode"]) == 5
    return reads


def refresh_test(res):
    """The second refresh: run the whole load again WITHOUT deleting anything. 1,700 rows, not 3,400; 47 rows, not 53."""
    again = run_pipeline(dim_customer_in=res["DimCustomer"])
    assert len(again["FactShipment_April"]) == 1700 and len(again["DimCustomer"]) == 47
    assert again["FactShipment_April"].equals(res["FactShipment_April"])
    assert again["DimCustomer"].equals(res["DimCustomer"])
    return len(again["FactShipment_April"]), len(again["DimCustomer"])


# %% export
def export(res, folder=HERE):
    folder = Path(folder)
    (folder / "star").mkdir(exist_ok=True)
    res["FactShipment_April"].to_csv(folder / "FactShipment_April.csv", index=False)
    res["reject_log"].to_csv(folder / "RejectLog_April.csv", index=False)
    res["DimCustomer"].to_csv(folder / "DimCustomer.csv", index=False)
    res["FactShipment_FebToApril"].to_csv(folder / "FactShipment_FebToApril.csv", index=False)
    res["DimDate"].to_csv(folder / "star" / "DimDate.csv", index=False)
    res["DimRoute"].to_csv(folder / "star" / "DimRoute.csv", index=False)
    res["DimMode"].to_csv(folder / "star" / "DimMode.csv", index=False)


# %% main
if __name__ == "__main__":
    april = run_pipeline()
    print("extract log:", april["log"])
    ld = ladder(april)
    print("ladder: staging", ld["extracted"], "- loaded", ld["loaded"], "- rejected", ld["rejected"],
          "- removed as duplicate", ld["removed"], f"({april['removed_same_id']} same ID + {april['removed_cross']} cross-carrier)",
          "| identity", ld["identity"])
    fa = april["FactShipment_April"]
    print("April: SUM(WeightKG) =", f"{int(fa.WeightKG.sum()):,}", "| SUM(FreightCostPKR) =", f"{int(fa.FreightCostPKR.sum()):,}")
    twelve_checks(april)
    print("all 12 checks passed")
    u = unknown_report(april)
    print("rows on the Unknown city member (-1):", u["city_rows"], u["city_spellings"])
    print("rows on the Unknown status member (-1):", u["status_rows"], u["status_values"])
    print("rows on the Unknown customer member (-1):", u["customer_rows"], u["customer_values"])
    print("second refresh (nothing deleted): April rows, DimCustomer rows =", refresh_test(april))
    export(april)
    print("wrote FactShipment_April.csv, RejectLog_April.csv, DimCustomer.csv, FactShipment_FebToApril.csv, star/*.csv")
