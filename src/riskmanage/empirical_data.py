"""Local-only HistoricalData.net ZIP audit and SPXW panel construction.

No third-party dependencies. Raw data and quote-level outputs must remain private.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import median
import zipfile

TENORS = (1 / 12, .25, 1., 2., 5., 10., 30.)
TARGET_DAYS = (21, 35, 60, 90, 120, 180, 270, 365)
SCHEMA = ("contract", "underlying", "expiration", "type", "strike", "style",
          "quote_date", "bid", "bid_size", "ask", "ask_size", "quote_time",
          "volume", "open_interest", "open", "high", "low", "close", "trade_vwap",
          "transactions", "multileg_volume", "active_minutes", "last_trade_date",
          "underlying_close", "settlement_time", "iv_bid", "iv_ask", "iv", "iv_flag",
          "delta", "gamma", "theta", "vega", "rho")


def finite(s):
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def rate_proxy(curve, t):
    points = [(x, finite(y)) for x, y in zip(TENORS, curve)]
    points = [(x, y / 100) for x, y in points if y is not None]
    if not points or len(curve) != len(TENORS):
        raise ValueError("missing rate curve")
    if t <= points[0][0]:
        return points[0][1]
    for (a, r), (b, s) in zip(points, points[1:]):
        if t <= b:
            return r + (s-r)*(t-a)/(b-a)
    return points[-1][1]


def quote(row):
    k, b, a, spot = (finite(row[x]) for x in
                     ("strike", "bid", "ask", "underlying_close"))
    if None in (k, b, a, spot) or k <= 0 or spot <= 0 or b <= 0 or a < b:
        return None
    mid = (b+a)/2
    if a-b > .30*mid or mid < 1:
        return None
    for name in ("bid_size", "ask_size"):
        if row[name] and (finite(row[name]) is None or float(row[name]) <= 0):
            return None
    return {"strike": k, "bid": b, "ask": a, "mid": mid, "spot": spot,
            "kind": row["type"], "contract": row["contract"]}


def make_expiry(rows, d, expiry, curve, stats):
    days = (date.fromisoformat(expiry)-date.fromisoformat(d)).days
    t = days/365
    r = rate_proxy(curve, t)
    disc = math.exp(-r*t)
    by = defaultdict(dict)
    for q in rows:
        key = q["strike"]
        if q["kind"] in by[key]:
            stats["duplicate_strike_type"] += 1
            return None
        by[key][q["kind"]] = q
    spot = median([q["spot"] for q in rows])
    if any(abs(q["spot"]-spot) > .01 for q in rows):
        stats["inconsistent_spot_expiry"] += 1
        return None
    pairs = [(k, x["call"], x["put"]) for k, x in by.items()
             if "call" in x and "put" in x and abs(math.log(k/spot)) <= .08]
    pairs.sort(key=lambda p: (abs(math.log(p[0]/spot)), p[0]))
    pairs = pairs[:9]
    if len(pairs) < 5:
        stats["insufficient_parity_pairs"] += 1
        return None
    # Reference quotes are held out from model fitting AND scoring.
    fs = [k+(c["mid"]-p["mid"])/disc for k,c,p in pairs]
    f = median(fs)
    cover = sum(k+(c["bid"]-p["ask"])/disc <= f <=
                k+(c["ask"]-p["bid"])/disc for k,c,p in pairs)/len(pairs)
    if not .8*spot < f < 1.2*spot or cover < .55:
        stats["parity_rejected_expiry"] += 1
        return None
    reserved = {k for k,_,_ in pairs}
    eligible = []
    for k, kinds in by.items():
        if k in reserved:
            continue
        kind = "call" if k >= f else "put"
        q = kinds.get(kind)
        if not q or abs(math.log(k/f)) > .25:
            continue
        if q["ask"] > disc*(f if kind == "call" else k):
            stats["price_bound_rejected"] += 1
            continue
        eligible.append({**q, "k": math.log(k/f)})
    eligible.sort(key=lambda q:q["k"])
    if len(eligible) < 12:
        stats["insufficient_otm"] += 1
        return None
    # Fixed moneyness grid; nearest distinct observations, no price-based selection.
    targets = [-.24+i*.03 for i in range(17)]
    selected = {}
    for target in targets:
        q = min(eligible,key=lambda q:(abs(q["k"]-target),q["strike"]))
        if abs(q["k"]-target) <= .035:
            selected[q["strike"]] = q
    panel = sorted(selected.values(), key=lambda q:q["k"])
    if len(panel) < 9 or sum(q["k"] < 0 for q in panel) < 3 or sum(q["k"] >= 0 for q in panel) < 3:
        stats["insufficient_grid"] += 1
        return None
    # Alternating interior holdout; preserve both wings in train.
    for i,q in enumerate(panel):
        q["strike_holdout"] = (i % 4 == 2)
    calls = [q["mid"]+(disc*(f-q["strike"]) if q["kind"]=="put" else 0)
             for q in eligible]
    slopes = [(b-a)/(y["strike"]-x["strike"])
              for x,y,a,b in zip(eligible,eligible[1:],calls,calls[1:])]
    return {"expiry":expiry,"days":days,"t":t,"rate_proxy":r,
            "discount":disc,"forward":f,"spot":spot,"parity_coverage":cover,
            "parity_pairs":len(pairs),
            "parity_mad_bps":1e4*median(abs(x-f) for x in fs)/f,
            "mid_monotonicity_violations":sum(x>1e-10 or x < -disc-1e-10 for x in slopes),
            "mid_convexity_violations":sum(b<a-1e-10 for a,b in zip(slopes,slopes[1:])),
            "eligible_quotes":len(eligible),"quotes":panel}


def prepare_day(text, d, curve, stats):
    rows = defaultdict(list)
    seen = set()
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if tuple(reader.fieldnames or ()) != SCHEMA:
        raise ValueError("unexpected CSV schema")
    count = 0
    for row in reader:
        count += 1
        if None in row or None in row.values() or row["quote_date"] != d:
            raise ValueError("malformed row or date mismatch")
        stats["rows"] += 1
        stats["underlying_"+row["underlying"]] += 1
        if row["quote_time"]:
            stats["timestamp_present"] += 1
        if row["underlying"] != "SPXW" or row["style"] != "E" or row["settlement_time"] != "PM":
            continue
        stats["spxw_pm_european"] += 1
        days = (date.fromisoformat(row["expiration"])-date.fromisoformat(d)).days
        if not 14 <= days <= 365:
            stats["maturity_excluded"] += 1
            continue
        if row["type"] not in ("call","put"):
            raise ValueError("unexpected option type")
        if row["contract"] in seen:
            raise ValueError("duplicate contract in daily SPXW sample")
        seen.add(row["contract"])
        q = quote(row)
        if q is None:
            stats["quote_filter_excluded"] += 1
            continue
        stats["quote_filter_pass"] += 1
        rows[row["expiration"]].append(q)
    expiries = []
    for expiry, qs in sorted(rows.items()):
        e = make_expiry(qs,d,expiry,curve,stats)
        if e:
            expiries.append(e)
    selected = {}
    for target in TARGET_DAYS:
        if not expiries:
            break
        e = min(expiries,key=lambda e:(abs(e["days"]-target),e["days"]))
        if abs(e["days"]-target) <= max(10, .30*target):
            selected[e["expiry"]] = e
    chosen = sorted(selected.values(),key=lambda e:e["t"])
    if len(chosen) < 4:
        stats["days_rejected_coverage"] += 1
        return count,None
    held = len(chosen)//2
    for i,e in enumerate(chosen):
        e["maturity_holdout"] = (i == held)
    stats["days_eligible"] += 1
    stats["selected_expiries"] += len(chosen)
    stats["selected_quotes"] += sum(len(e["quotes"]) for e in chosen)
    return count,{"date":d,"expiries":chosen}


def prepare(path, out):
    out.mkdir(parents=True,exist_ok=True)
    stats = Counter()
    days = []
    with zipfile.ZipFile(path) as z:
        manifest = json.loads(z.read("day_by_date/manifest.json"))
        records = sorted(manifest["files"],key=lambda r:r["name"])
        expected = {"day_by_date/"+r["name"] for r in records}
        actual = {x for x in z.namelist() if x.endswith("_options.csv")}
        if (len(expected) != len(records) or expected != actual or
                len(actual) != manifest["trading_days_expected"] or
                len(z.namelist()) != len(set(z.namelist()))):
            raise ValueError("archive file set does not match complete manifest")
        for i,r in enumerate(records):
            d = r["name"][:10]
            raw = z.read("day_by_date/"+r["name"])
            if len(raw) != r["bytes"] or hashlib.sha256(raw).hexdigest()!=r["sha256"]:
                raise ValueError("manifest checksum mismatch: "+d)
            count, day = prepare_day(raw.decode("utf-8-sig"),d,manifest["rates"][d],stats)
            if count != r["rows"]:
                raise ValueError("manifest row count mismatch: "+d)
            stats["verified_files"] += 1
            if day:
                day["split"] = ("development" if i<76 else "validation" if i<101 else "test")
                day["curve_carried_forward"] = d in manifest.get("rates_carried_forward",{})
                days.append(day)
            if (i+1)%20 == 0:
                print("Verified/prepared",i+1,"of",len(records),flush=True)
        if stats["rows"] != manifest["rows_total"]:
            raise ValueError("archive total row mismatch")
        audit = {"source":"HistoricalData.net options_sample_2022H2",
                 "manifest_sha256":hashlib.sha256(z.read("day_by_date/manifest.json")).hexdigest(),
                 "archive_sha256":hash_file(path),"first_day":manifest["first_day"],
                 "last_day":manifest["last_day"],"counts":dict(stats),
                 "split_counts":dict(Counter(d["split"] for d in days)),
                 "rate_carried_forward_dates":len(manifest.get("rates_carried_forward",{})),
                 "timestamp_limit":"No same-instant NBBO claim; EOD archive.",
                 "rate_limit":"Interpolated Treasury par yield used as continuous zero-rate proxy, not a bootstrapped curve."}
    (out/"panels_PRIVATE.json").write_text(json.dumps(days,allow_nan=False))
    (out/"audit.json").write_text(json.dumps(audit,indent=2,allow_nan=False)+"\n")
    print(json.dumps(audit),flush=True)
    return audit


def hash_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    prepare(a.archive,a.out)


if __name__ == "__main__":
    main()
