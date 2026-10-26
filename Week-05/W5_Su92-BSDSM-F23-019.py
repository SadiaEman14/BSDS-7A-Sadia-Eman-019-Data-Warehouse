"""PakFreight Week 5 - the ETL pipeline in pandas (Python track).

Submitted by : Sadia Eman Abdul Ghafoor
Roll number  : Su92-BSDSM-F23-019
Section      : BSDS-7A
Submitted to : Sir Usmar Haider

Run it from the Week-05 folder (the folder that contains data/):

    python W5_Su92-BSDSM-F23-019.py

Stage boundary (there is no "Enable load" setting in pandas, so I mark it here):
  INTERMEDIATE (staging, never given to users):
      raw landed frames, every frame inside FRAMES, alias, fact_staging
  PUBLISHED (the star): DimDate, DimCity, DimMode, DimStatus, DimRoute, FactShipment
"""
from datetime import datetime
from pathlib import Path

import pandas as pd

# %% settings
HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
SOURCE = HERE / "data" / "source"      # the only line that changes for the refresh test
DIMS = HERE / "data" / "dims"

CONTRACT = ["ShipmentID", "ShipDate", "OriginRaw", "DestRaw",
            "WeightKG", "FreightCostPKR", "StatusRaw"]

RENAME = {
    "marine": {"Shipment_ID": "ShipmentID", "Ship_Date": "ShipDate",
               "Origin_Port": "OriginRaw", "Dest_Port": "DestRaw",
               "Weight_KG": "WeightKG", "Cost_PKR": "FreightCostPKR",
               "Status": "StatusRaw"},
    "road":   {"trip_id": "ShipmentID", "trip_date": "ShipDate",
               "from_city": "OriginRaw", "to_city": "DestRaw",
               "weight_kg": "WeightKG", "cost_pkr": "FreightCostPKR",
               "status": "StatusRaw"},
    # rail weight is in TONS, so it must NOT be called WeightKG yet
    "rail":   {"Consignment No": "ShipmentID", "Dispatch Date": "ShipDate",
               "From Station": "OriginRaw", "To Station": "DestRaw",
               "Weight (Tons)": "WeightTons",
               "Freight Charges (PKR)": "FreightCostPKR", "Status": "StatusRaw"},
}
ID_COLUMN = {"marine": "Shipment_ID", "road": "trip_id", "rail": "Consignment No"}
MODE = {"marine": 1, "rail": 2, "road": 3}                  # assigned by source, not read
# marine dates are text, day first: format="%d/%m/%Y" (stated in parse_dates)
# road dates are text, ISO: format="%Y-%m-%d" (stated in parse_dates)
# rail dates are real Excel dates, so there is no text format to state

RUN_LOG = []                                                # E3: one line per file


# %% extract
def extract(src, name):
    """E1 connect and E2 land. Corrects nothing: 37 rows in, 37 rows out."""
    if name == "rail":
        df = pd.read_excel(src / "rail_shipments.xlsx", sheet_name="Rail", skiprows=2)
        file = "rail_shipments.xlsx"
    else:
        df = pd.read_csv(src / f"{name}_shipments.csv", dtype=str, keep_default_na=False)
        file = f"{name}_shipments.csv"
    RUN_LOG.append({"source": file, "read_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "rows_landed": len(df)})                # E3
    return df


# %% transform steps (each one takes a frame and returns a frame)
def drop_blank_rows(name):
    def step(df):
        ids = df[ID_COLUMN[name]].astype("string").str.strip()
        return df[ids.notna() & (ids != "")]
    return step


def drop_total_row(name):
    def step(df):
        ids = df[ID_COLUMN[name]].astype("string").str.strip().str.upper()
        return df[ids != "TOTAL"]
    return step


def rename_to_contract(name):
    return lambda df: df.rename(columns=RENAME[name])


def trim_text(df):
    df = df.copy()
    for c in ("OriginRaw", "DestRaw"):
        df[c] = df[c].astype("string").str.strip()
    return df


def status_proper_case(df):
    df = df.copy()
    df["StatusRaw"] = (df.StatusRaw.astype("string")
                       .str.replace(r"\s+", " ", regex=True)    # tabs, double spaces
                       .str.strip().str.title())
    return df


def upper_ids(df):
    df = df.copy()
    df["ShipmentID"] = df.ShipmentID.astype("string").str.strip().str.upper()
    return df


def prefix_rail_ids(df):
    df = df.copy()
    df["ShipmentID"] = "RL-" + df.ShipmentID.astype(int).astype(str)
    return df


def parse_dates(name):
    def step(df):
        df = df.copy()
        if name == "rail":
            df["ShipDate"] = pd.to_datetime(df.ShipDate)        # already real dates
        elif name == "marine":
            df["ShipDate"] = pd.to_datetime(df.ShipDate, format="%d/%m/%Y")   # day first, STATED
        else:
            df["ShipDate"] = pd.to_datetime(df.ShipDate, format="%Y-%m-%d")   # ISO, STATED
        return df
    return step


def tons_to_kg(df):
    df = df.copy()
    df["WeightKG"] = (df.WeightTons * 1000).round()
    return df.drop(columns=["WeightTons"])


def set_types(df):
    df = df.copy()
    df["WeightKG"] = pd.to_numeric(df.WeightKG).astype("int64")
    df["FreightCostPKR"] = pd.to_numeric(df.FreightCostPKR).astype("int64")
    return df


def add_mode_key(name):
    def step(df):
        df = df.copy()
        df["ModeKey"] = MODE[name]
        return df[CONTRACT + ["ModeKey"]]
    return step


def steps_for(name):
    """The named step list for one source. Marine is shortest, rail is longest."""
    steps = []
    if name == "road":                                          # only road has junk rows
        steps += [("RemovedBlankRows", drop_blank_rows(name)),
                  ("RemovedTotalRow", drop_total_row(name))]
    steps.append(("RenamedToContract", rename_to_contract(name)))
    steps += [("TrimmedText", trim_text), ("StatusProperCase", status_proper_case)]
    if name == "rail":
        steps.append(("PrefixedRailIDs", prefix_rail_ids))
    else:
        steps.append(("UppercasedIDs", upper_ids))
    steps.append(("ParsedDates", parse_dates(name)))
    if name == "rail":
        steps.append(("ConvertedTonsToKG", tons_to_kg))
    steps += [("SetTypes", set_types), ("AddedModeKey", add_mode_key(name))]
    return steps


# The named STEPS list: every step has a name, in run order, for each source.
# run_pipeline keeps the frame after every step in FRAMES, so any step can be inspected.
STEPS = {name: steps_for(name) for name in ("marine", "rail", "road")}


# %% combined steps (run once, after the append)
def alias_lookup():
    """23 spellings, 14 cities: DimCity.RawAliases split into rows."""
    dim = pd.read_csv(DIMS / "DimCity.csv")
    out = (dim[["CityKey", "RawAliases"]]
           .assign(RawAliases=lambda d: d.RawAliases.str.split(" | ", regex=False))
           .explode("RawAliases"))
    out["RawAliases"] = out.RawAliases.str.strip()
    out = out[out.RawAliases.notna() & (out.RawAliases != "")]          # drop the blank
    return out.rename(columns={"RawAliases": "RawSpelling"}).reset_index(drop=True)


def conform(fact, alias):
    """Left merge twice, then null -> -1. how='left' keeps every row."""
    for raw, key in (("OriginRaw", "OriginCityKey"), ("DestRaw", "DestCityKey")):
        fact = fact.merge(alias.rename(columns={"RawSpelling": raw, "CityKey": key}),
                          on=raw, how="left")
        fact[key] = fact[key].fillna(-1).astype("int64")
    return fact


# %% pipeline
def run_pipeline(src=SOURCE):
    """Runs all the steps. Returns the published star and every intermediate frame."""
    RUN_LOG.clear()
    frames = {}                                  # FRAMES: every intermediate, by step name
    landed = {}
    cleaned = []
    for name in ("marine", "rail", "road"):
        df = extract(src, name)
        landed[name] = df.copy()
        frames[(name, "Source")] = df.copy()
        for step_name, fn in STEPS[name]:        # STEPS: named, in order
            df = fn(df)
            frames[(name, step_name)] = df.copy()
        cleaned.append(df)

    appended = pd.concat(cleaned, ignore_index=True)               # T8: after rename
    frames[("fact", "AppendedQueries")] = appended.copy()

    deduped = appended.drop_duplicates(subset=["ShipmentID"])      # T9: on the key, never bare
    frames[("fact", "RemovedDuplicates")] = deduped.copy()

    alias = alias_lookup()                                         # T10
    keyed = conform(deduped, alias)
    frames[("fact", "MergedCityKeys")] = keyed.copy()

    fact_staging = keyed.reset_index(drop=True)                    # INTERMEDIATE

    dims = {n: pd.read_csv(DIMS / f"{n}.csv")
            for n in ("DimDate", "DimCity", "DimMode", "DimStatus", "DimRoute")}

    star = fact_staging.copy()
    star["DateKey"] = (star.ShipDate.dt.year * 10000 + star.ShipDate.dt.month * 100
                       + star.ShipDate.dt.day)
    star = star.merge(dims["DimStatus"][["StatusKey", "StatusName"]]
                      .rename(columns={"StatusName": "StatusRaw"}), on="StatusRaw", how="left")
    star = star.merge(dims["DimRoute"][["RouteKey", "OriginCityKey", "DestCityKey"]],
                      on=["OriginCityKey", "DestCityKey"], how="left")
    for k in ("StatusKey", "RouteKey"):
        star[k] = star[k].fillna(-1).astype("int64")
    star["ShipmentCount"] = 1
    fact_published = star[["DateKey", "OriginCityKey", "DestCityKey", "RouteKey", "ModeKey",
                           "StatusKey", "ShipmentID", "WeightKG", "FreightCostPKR",
                           "ShipmentCount"]]                       # PUBLISHED

    return {"landed": landed, "frames": frames, "alias": alias,
            "appended_rows": len(appended), "fact_staging": fact_staging,
            "FactShipment": fact_published, "dims": dims, "log": list(RUN_LOG)}


# %% checks
def minus_one_rows(fact):
    """Rows that took a -1 city key. Counted and reported, never asserted."""
    mask = (fact.OriginCityKey == -1) | (fact.DestCityKey == -1)
    cities = sorted(set(fact.loc[fact.OriginCityKey == -1, "OriginRaw"])
                    | set(fact.loc[fact.DestCityKey == -1, "DestRaw"]))
    return int(mask.sum()), cities


def eight_checks(res):
    fact = res["fact_staging"]
    for name in ("marine", "rail", "road"):                        # check 1, per query
        assert list(res["frames"][(name, "AddedModeKey")].columns[:7]) == CONTRACT, name
    assert res["frames"][("rail", "AddedModeKey")].WeightKG.sum() == 295_250   # 2 before the append
    assert fact[fact.ModeKey == 2].WeightKG.sum() == 295_250       # 2 and after it
    assert len(res["alias"]) == 23 and res["alias"].CityKey.nunique() == 14   # alias map, not 24
    assert fact.StatusRaw.nunique() == 3                           # 3 not 17
    assert set(fact.ShipDate.dt.month) == {2}                      # 4 the locale (months)
    assert fact.ShipDate.dt.day.max() == 13                        # 4 the range
    assert len(fact) == 34                                         # 5 rows
    assert fact.WeightKG.sum() == 578_650                          # 7
    assert fact.FreightCostPKR.sum() == 4_808_000                  # 8
    return minus_one_rows(fact)                                    # 6 reported, not asserted


def refresh_checks(res):
    fact = res["fact_staging"]
    assert len(fact) == 35
    assert fact.WeightKG.sum() == 584_950
    assert fact.FreightCostPKR.sum() == 4_860_000
    assert fact.StatusRaw.nunique() == 3
    assert int((fact.StatusRaw == "Delayed").sum()) == 5
    return minus_one_rows(fact)


# %% main
if __name__ == "__main__":
    night1 = run_pipeline(SOURCE)
    print("extract log:", night1["log"])
    print("rows: raw", sum(len(v) for v in night1["landed"].values()),
          "| appended", night1["appended_rows"], "| loaded", len(night1["fact_staging"]))
    n, cities = eight_checks(night1)
    print("all 8 checks passed (check 6 is reported):")
    print("rows routed to Unknown (-1) on night one:", n, cities)

    # the refresh test: one changed path, nothing else
    night2 = run_pipeline(SOURCE / "night2")
    n2, cities2 = refresh_checks(night2)
    print("refresh test passed on night2: 35 rows, 584,950 kg, PKR 4,860,000")
    print("rows routed to Unknown (-1) on night2:", n2, cities2)
