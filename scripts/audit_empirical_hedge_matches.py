"""Independently verify next-session contract matching and zero-quote cases."""
from __future__ import annotations
import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
import zipfile

import numpy as np


def audit(panels, archive):
    days=json.loads(panels.read_text())
    counters={}
    with zipfile.ZipFile(archive) as z:
        for prev,nxt in zip(days,days[1:]):
            c=counters.setdefault(nxt["split"],Counter())
            wanted={q["contract"]:(e,q) for e in prev["expiries"] for q in e["quotes"]
                    if e["maturity_holdout"] or q["strike_holdout"]}
            c["initiated"]+=len(wanted)
            seen=set()
            with z.open("day_by_date/"+nxt["date"]+"_options.csv") as f:
                for row in csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline="")):
                    k=row["contract"]
                    if k not in wanted:
                        continue
                    if k in seen:
                        raise ValueError("duplicate target contract")
                    seen.add(k)
                    e,q=wanted[k]
                    if (row["quote_date"]!=nxt["date"] or row["expiration"]!=e["expiry"]
                        or row["type"]!=q["kind"] or float(row["strike"])!=q["strike"]
                        or (row["underlying"],row["style"],row["settlement_time"])!=("SPXW","E","PM")):
                        raise ValueError("contract fields do not match initiation")
                    c["matched_metadata"]+=1
                    b,a,s=map(float,[row["bid"],row["ask"],row["underlying_close"]])
                    if not np.isfinite([b,a,s]).all() or b<0 or a<b or s<=0:
                        c["invalid_quote"]+=1
                    if a==0:
                        c["zero_ask"]+=1
                    if b==0:
                        c["zero_bid"]+=1
                    target_spot=np.median([x["spot"] for x in nxt["expiries"]])
                    if abs(s-target_spot)>.01:
                        c["spot_disagreement"]+=1
    return {k:dict(v) for k,v in counters.items()}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--panels",type=Path,required=True)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=audit(a.panels,a.archive)
    a.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)


if __name__=="__main__":
    main()
