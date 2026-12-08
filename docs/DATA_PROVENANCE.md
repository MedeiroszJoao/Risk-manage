# Data provenance

## Public source pipeline

The downloader uses Federal Reserve Bank of St. Louis FRED public CSV graph endpoints:

| Field | FRED series | Description |
|---|---|---|
| sp500 | SP500 | S&P 500 index |
| vix | VIXCLS | CBOE Volatility Index |
| eurusd | DEXUSEU | U.S. dollars to one euro |
| usdjpy | DEXJPUS | Japanese yen to one U.S. dollar |
| ust2y | DGS2 | 2-year Treasury constant maturity yield |
| ust10y | DGS10 | 10-year Treasury constant maturity yield |

The ingestion script stores each run in a unique timestamped raw-snapshot directory, retaining the exact CSV bytes and a SHA-256 digest per series. Its manifest records the first and last dates with actual numeric observations (not merely the requested or first calendar date), the total source rows, missing-value count, source URL and coverage warnings when a series starts later than requested. FRED public graph CSV does not require an API key. Short calendar gaps are aligned onto business dates with a maximum four-business-day forward fill; remaining missing values are rejected. The series do not all share the same historical start: the combined panel begins at the first date on which every required factor is valid.

**Important SP500 limitation:** FRED states that its current SP500 series includes only 10 years of daily history. A request starting in 2007 therefore does not produce a 2007 daily S&P 500 series from this FRED feed. The final common market panel begins at the first date on which every factor is available; the downloader records this actual date and emits a coverage warning. FRED's SP500 series notes identify S&P Dow Jones Indices LLC as the source and mark the data as copyrighted; check licensing/permission before sharing SP500 observations or derived material. The repository excludes the local raw files, market panel and generated reports from Git by default.

## EIA daily petroleum spot prices

The integrated scripts/download_market_data.py pipeline uses this EIA snapshot as the canonical source for both crude-oil risk factors. It deliberately excludes the FRED WTI column from the main request, so WTI and Brent come from the same source and definition. FRED contributes S&P 500, VIX, FX and Treasury rates; the EIA daily spot series contribute WTI and Brent.

The EIA collector downloads the public Petroleum bulk archive PET.zip from https://www.eia.gov/opendata/bulk/PET.zip. This bulk download does not require an API key. It parses the archive's PET.txt member as line-delimited JSON and selects exactly:

| Project field | EIA bulk series ID | Frequency | Interpretation |
|---|---|---|---|
| wti_cushing_spot | PET.RWTC.D | Daily | WTI Cushing spot benchmark |
| brent_europe_spot | PET.RBRTE.D | Daily | Europe Brent spot benchmark |

Each timestamped run preserves the exact ZIP archive and its SHA-256 digest, HTTP retrieval metadata, parsed series metadata, source coverage, null counts, normalized CSV digest and a sanitized manifest. Parsing is performed line by line from the ZIP member; the much larger uncompressed text file is not extracted to disk or loaded into memory. No forward fill or interpolation is performed. Null source values are counted and omitted; finite zero and negative spot prices are preserved.

These are spot-price benchmarks, not exchange-traded futures settlements, executable bid/ask quotes or a futures forward curve. They are not sufficient to value a listed futures book without contract-month settlements, expiry and roll rules, and an explicit spot/futures basis or curve methodology.

The archive hash identifies the retrieved snapshot. It does not recreate historical EIA publication vintages or the information set available at every historical date. Strict point-in-time backtests need publication/vintage information separately.

See EIA_DATA_INGESTION.md for the source format and collector details. The standalone EIA bulk collector and commodity diagnostic were live-validated in GitHub Actions on 2026-11-26 (run 45897080993), including the raw archive hash and 10,034 normalized observations. The integrated `python scripts/download_market_data.py --start 2007-01-01` FRED/EIA panel and `scripts/run_case.py` four-desk runner were live-validated in GitHub Actions run 45897867676: 2,607 observations from 2016-11-28 through 2026-11-24, four desks, seven source-coverage warnings, no full 2007 stress history, and RFET `evidence_review_required`. The combined panel and derived multi-desk outputs were ephemeral and are not committed or redistributed; the FRED S&P 500 source has licensing restrictions. Run locally and inspect the combined source manifest before relying on any local result. The separate `python scripts/run_commodity_spot_case.py` runner consumes the standalone EIA normalized CSV using common actual WTI/Brent dates only, so the commodity desk can retain its longer source history without pretending the full multi-desk panel has the same coverage.

## Reference run

The reference outputs linked from the README are generated from the deterministic synthetic fixture (seed 20261124), not downloaded market observations. The reference history has 1,800 business-day rows from 2016-01-04 through 2022-11-25.

The public FRED ingestion pipeline is implemented. A successfully downloaded public-data run must retain its source manifest alongside generated reports before any values are described as public empirical results.

## RFET distinction

Public daily closes do not prove qualifying transaction or committed-quote evidence. The RFET module refuses to certify modellability from close-only inputs. An independently checked evidence ledger is required.

## Licensing

Observe the FRED / source-provider terms for redistribution and derivative use. This repository does not claim ownership of underlying market observations.


## SEC Form N-PORT disclosed fund holdings

The parser consumes SEC quarterly flat-file data sets. The official SEC README specifies that releases are quarterly, consist of as-filed XML extracts and include amendments; the files may contain redundancies, inconsistencies and discrepancies. The selected filing is identified by exact accession, and the selected series is required where the filing contains more than one FUND_REPORTED_INFO row. The parser fails closed rather than mixing series when holdings cannot be linked unambiguously.

The parser records:
- exact accession and SUB_TYPE, classifying the selected submission as original, amendment or unknown without automatically replacing one accession with another;
- REPORT_DATE (holdings as-of date) and FILING_DATE (filing date) as distinct fields;
- registrant, series, position count, table filenames and per-table SHA-256 hashes;
- optional original quarterly ZIP filename, byte size and SHA-256, plus source URL and SEC dataset release identifier;
- optional `public_availability_timestamp` only when an independently sourced ISO-8601 timestamp, its source reference and retrieval timestamp are supplied; the time is normalized to UTC and copied into the top-level point-in-time field;
- when the ZIP is supplied, proof that each selected extracted TSV matches exactly one member inside that ZIP byte-for-byte, with member path and digest recorded;
- normalized positions CSV hash and a detached checksum for the snapshot manifest.

Run it with the original quarterly archive where available:

~~~bash
python scripts/parse_sec_nport.py \
  --dataset-dir path/to/extracted_nport_quarter \
  --source-archive 2026q3_nport.zip \
  --source-url https://www.sec.gov/files/dera/data/form-n-port-data-sets/2026q3_nport.zip \
  --dataset-release 2026q3 \
  --accession 0002071691-26-019760 \
  --series-id S000004310 \
  --output-dir data/processed/sec_nport/ivv_2026-06-30
~~~

If `--source-archive` is omitted, the parser records `source_archive.status = not_provided`; table hashes alone do not prove provenance to the original quarterly archive. When supplied, each selected extracted table must match its unique ZIP member; the manifest records that member path and hash. The SEC page's “Last Reviewed or Updated” date is not treated as a dataset publication timestamp. The parser never infers public availability from `REPORT_DATE` or `FILING_DATE`.

**Point-in-time limitation:** the SEC flat-file SUBMISSION schema exposes filing and report dates, but not the EDGAR acceptance timestamp or the quarterly dataset publication timestamp. `acceptance_datetime` remains null because the parser does not retrieve EDGAR acceptance metadata. `public_availability_timestamp` remains null unless the caller supplies an independently sourced `--dataset-published-at` together with `--dataset-published-at-source` and `--dataset-published-at-retrieved-at`. The timestamp must include a timezone and is normalized to UTC. Never treat `REPORT_DATE` or `FILING_DATE` as the bulk release's public availability time.

**Interpretation boundary:** these data are snapshots of positions disclosed by registered funds. They are not bank desk positions, transaction-level histories, daily positions, actual P&L (APL), qualifying RFET evidence or regulatory FRTB IMA validation. The test fixture includes three positions only; it is not a complete ETF portfolio. Reconcile material outputs to the original filing XML, especially for amendments, multi-series filers, derivative schedules, currencies and identifiers.

Official sources:
- SEC Form N-PORT Data Sets: https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
- SEC flat-file schema and field definitions: https://www.sec.gov/files/nport_readme.pdf
- SEC EDGAR filing XML technical specifications: https://www.sec.gov/info/edgar/specifications/form-n-port-xml-tech-specs-1.4.htm
