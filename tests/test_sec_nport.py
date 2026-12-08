from __future__ import annotations

import csv
from pathlib import Path
import zipfile

import pytest

from riskmanage.sec_nport import parse_nport_dataset, write_nport_snapshot


ACCESSION = "0002071691-26-019760"
ACCESSION_COMPACT = "000207169126019760"


def _write_table(path: Path, headers: list[str], rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


@pytest.fixture
def nport_dataset(tmp_path: Path) -> Path:
    _write_table(
        tmp_path / "SUBMISSION.tsv",
        ["ACCESSION_NUMBER", "FILING_DATE", "REPORT_DATE", "SUB_TYPE"],
        [[ACCESSION_COMPACT, "2026-08-25", "2026-06-30", "NPORT-P"]],
    )
    _write_table(
        tmp_path / "REGISTRANT.tsv",
        ["ACCESSION_NUMBER", "CIK", "REGISTRANT_NAME"],
        [[ACCESSION_COMPACT, "0001100663", "iShares Trust"]],
    )
    _write_table(
        tmp_path / "FUND_REPORTED_INFO.tsv",
        ["ACCESSION_NUMBER", "SERIES_ID", "SERIES_NAME", "NET_ASSETS"],
        [[ACCESSION_COMPACT, "S000004310", "iShares Core S&P 500 ETF", "888128937468.17"]],
    )
    holding_headers = [
        "ACCESSION_NUMBER", "HOLDING_ID", "ISSUER_NAME", "ISSUER_TITLE",
        "ISSUER_CUSIP", "BALANCE", "UNIT", "OTHER_UNIT_DESC", "CURRENCY_CODE",
        "CURRENCY_VALUE", "EXCHANGE_RATE", "PERCENTAGE", "PAYOFF_PROFILE",
        "ASSET_CAT", "DERIVATIVE_CAT", "INVESTMENT_COUNTRY",
        "IS_RESTRICTED_SECURITY", "FAIR_VALUE_LEVEL",
    ]
    holding_rows = [
        [
            ACCESSION_COMPACT, "fixture-h1", "CBRE Group, Inc.",
            "CBRE Group, Inc., Class A", "12504L109", "4027521.00000000",
            "NS", "", "USD", "542466803.49000000", "1.00000000",
            "0.061079735228", "Long", "EC", "", "US", "N", "1",
        ],
        [
            ACCESSION_COMPACT, "fixture-h2", "Brown & Brown, Inc.",
            "Brown & Brown, Inc.", "115236101", "4009031.00000000",
            "NS", "", "USD", "257179338.65000000", "1.00000000",
            "0.028957432620", "Long", "EC", "", "US", "N", "1",
        ],
        [
            ACCESSION_COMPACT, "fixture-h3", "Oracle Corp.", "Oracle Corp.",
            "68389X105", "23340523.00000000", "NS", "", "USD",
            "3420553645.65000000", "1.00000000", "0.385141560120",
            "Long", "EC", "", "US", "N", "1",
        ],
    ]
    _write_table(tmp_path / "FUND_REPORTED_HOLDING.tsv", holding_headers, holding_rows)
    _write_table(
        tmp_path / "IDENTIFIERS.tsv",
        ["HOLDING_ID", "IDENTIFIERS_ID", "IDENTIFIER_ISIN", "IDENTIFIER_TICKER",
         "OTHER_IDENTIFIER", "OTHER_IDENTIFIER_DESC"],
        [
            ["fixture-h1", "1", "US12504L1098", "CBRE", "", ""],
            ["fixture-h2", "2", "US1152361010", "BRO", "", ""],
            ["fixture-h3", "3", "US68389X1054", "ORCL", "", ""],
            ["other", "4", "US0000000000", "OTHER", "", ""],
        ],
    )
    return tmp_path


def test_parse_official_sec_nport_filing_subset_without_rescaling_percentage(
    nport_dataset: Path,
):
    positions, manifest = parse_nport_dataset(nport_dataset, ACCESSION)
    assert len(positions) == 3
    assert manifest["registrant_name"] == "iShares Trust"
    assert manifest["series_name"] == "iShares Core S&P 500 ETF"
    assert manifest["report_date"] == "2026-06-30"
    assert manifest["submission_type"] == "NPORT-P"
    assert manifest["amendment_status"] == "original"
    assert manifest["acceptance_datetime"] is None
    assert manifest["public_availability_timestamp"] is None

    first = positions[0]
    assert first["cusip"] == "12504L109"
    assert first["isins"] == "US12504L1098"
    assert first["tickers"] == "CBRE"
    assert first["balance"] == "4027521.00000000"
    assert first["currency_value"] == "542466803.49000000"
    assert first["percentage_of_nav_pct"] == "0.061079735228"
    assert first["signed_currency_value"] == "542466803.49000000"
    assert first["position_direction"] == "long"


def test_nport_parser_requires_explicit_series_if_filing_has_multiple(
    nport_dataset: Path,
):
    _write_table(
        nport_dataset / "FUND_REPORTED_INFO.tsv",
        ["ACCESSION_NUMBER", "SERIES_ID", "SERIES_NAME", "NET_ASSETS"],
        [
            [ACCESSION_COMPACT, "S000004310", "iShares Core S&P 500 ETF", "888128937468.17"],
            [ACCESSION_COMPACT, "S000099999", "Second series", "1000.00"],
        ],
    )
    with pytest.raises(ValueError, match="supply --series-id"):
        parse_nport_dataset(nport_dataset, ACCESSION)
    with pytest.raises(ValueError, match="no SERIES_ID field"):
        parse_nport_dataset(nport_dataset, ACCESSION, series_id="S000004310")

    holding_path = nport_dataset / "FUND_REPORTED_HOLDING.tsv"
    with holding_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    rows[0].append("SERIES_ID")
    for row in rows[1:]:
        row.append("S000004310")
    with holding_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerows(rows)
    positions, manifest = parse_nport_dataset(
        nport_dataset, ACCESSION, series_id="S000004310"
    )
    assert len(positions) == 3
    assert manifest["series_id"] == "S000004310"


def test_nport_unknown_payoff_direction_does_not_receive_signed_value(
    nport_dataset: Path,
):
    holding_path = nport_dataset / "FUND_REPORTED_HOLDING.tsv"
    content = holding_path.read_text(encoding="utf-8")
    content = content.replace("\tLong\tEC\t", "\tUnspecified\tEC\t", 1)
    holding_path.write_text(content, encoding="utf-8")
    positions, _ = parse_nport_dataset(nport_dataset, ACCESSION)
    assert positions[0]["position_direction"] == "unknown"
    assert positions[0]["signed_currency_value"] is None


def test_nport_snapshot_writes_hash_linked_manifest(nport_dataset: Path, tmp_path: Path):
    positions, manifest = parse_nport_dataset(nport_dataset, ACCESSION)
    output = tmp_path / "output"
    csv_path, manifest_path = write_nport_snapshot(positions, manifest, output)
    saved = manifest_path.read_text(encoding="utf-8")
    assert csv_path.exists()
    assert manifest_path.exists()
    assert '"positions_sha256"' in saved
    assert '"publicly_disclosed_fund_holdings_snapshot"' in saved


def test_nport_rejects_wrong_accession(nport_dataset: Path):
    with pytest.raises(ValueError, match="expected exactly one SUBMISSION"):
        parse_nport_dataset(nport_dataset, "000000000000000001")


def test_nport_short_payoff_is_signed_negative(nport_dataset: Path):
    holding_path = nport_dataset / "FUND_REPORTED_HOLDING.tsv"
    content = holding_path.read_text(encoding="utf-8")
    content = content.replace("\tLong\tEC\t", "\tShort\tEC\t", 1)
    holding_path.write_text(content, encoding="utf-8")
    positions, _ = parse_nport_dataset(nport_dataset, ACCESSION)
    assert positions[0]["position_direction"] == "short"
    assert positions[0]["signed_currency_value"] == "-542466803.49000000"


def test_nport_manifest_hashes_original_archive_and_preserves_publication_metadata(
    nport_dataset: Path, tmp_path: Path
):
    import hashlib

    archive = tmp_path / "nport_2026q3.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
        for table in sorted(nport_dataset.glob("*.tsv")):
            zipped.write(table, arcname=table.name)
    positions, manifest = parse_nport_dataset(
        nport_dataset,
        ACCESSION,
        source_archive=archive,
        source_url="https://www.sec.gov/files/dera/data/form-n-port-data-sets/2026q3_nport.zip",
        dataset_release="2026q3",
    )

    assert len(positions) == 3
    assert manifest["source_archive"]["filename"] == archive.name
    assert manifest["source_archive"]["sha256"] == hashlib.sha256(archive.read_bytes()).hexdigest()
    assert manifest["source_archive"]["dataset_release"] == "2026q3"
    assert manifest["source_archive"]["verified_table_members"]["submission"]["member"] == "SUBMISSION.tsv"
    assert manifest["source_archive"]["verified_table_members"]["submission"]["sha256"] == hashlib.sha256(
        (nport_dataset / "SUBMISSION.tsv").read_bytes()
    ).hexdigest()
    assert manifest["source_archive"]["dataset_published_at"] is None
    assert manifest["filing_date"] == "2026-08-25"
    assert manifest["report_date"] == "2026-06-30"
    assert manifest["acceptance_datetime"] is None
    assert "not included" in manifest["availability_metadata_note"].lower()


def test_nport_manifest_identifies_amendment_without_overwriting_original(
    nport_dataset: Path,
):
    submission = nport_dataset / "SUBMISSION.tsv"
    content = submission.read_text(encoding="utf-8")
    submission.write_text(content.replace("NPORT-P", "NPORT-P/A"), encoding="utf-8")

    _, manifest = parse_nport_dataset(nport_dataset, ACCESSION)

    assert manifest["submission_type"] == "NPORT-P/A"
    assert manifest["amendment_status"] == "amendment"
    assert manifest["accession_digits"] == ACCESSION_COMPACT


def test_nport_archive_path_must_exist(nport_dataset: Path, tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        parse_nport_dataset(
            nport_dataset,
            ACCESSION,
            source_archive=tmp_path / "missing.zip",
        )


def test_nport_rejects_extracted_table_not_matching_source_archive(
    nport_dataset: Path, tmp_path: Path
):
    archive = tmp_path / "mismatched_nport.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
        for table in sorted(nport_dataset.glob("*.tsv")):
            payload = table.read_bytes()
            if table.name == "SUBMISSION.tsv":
                payload = payload.replace(b"2026-08-25", b"2026-08-26")
            zipped.writestr(table.name, payload)

    with pytest.raises(ValueError, match="does not match source archive member"):
        parse_nport_dataset(nport_dataset, ACCESSION, source_archive=archive)


def test_nport_rejects_invalid_source_archive(nport_dataset: Path, tmp_path: Path):
    archive = tmp_path / "not_a_zip.zip"
    archive.write_bytes(b"not a zip archive")

    with pytest.raises(ValueError, match="not a valid ZIP"):
        parse_nport_dataset(nport_dataset, ACCESSION, source_archive=archive)



def test_nport_publication_timestamp_requires_source_and_is_normalized_to_utc(
    nport_dataset: Path,
):
    with pytest.raises(ValueError, match="source is required"):
        parse_nport_dataset(
            nport_dataset,
            ACCESSION,
            dataset_published_at="2026-08-25T15:30:00-04:00",
        )

    _, manifest = parse_nport_dataset(
        nport_dataset,
        ACCESSION,
        dataset_published_at="2026-08-25T15:30:00-04:00",
        dataset_published_at_source="https://www.sec.gov/example-release-page",
        dataset_published_at_retrieved_at="2026-12-08T12:00:00-03:00",
    )

    assert manifest["public_availability_timestamp"] == "2026-08-25T19:30:00Z"
    assert manifest["source_archive"]["dataset_published_at"] == "2026-08-25T19:30:00Z"
    assert manifest["source_archive"]["dataset_published_at_source"] == (
        "https://www.sec.gov/example-release-page"
    )
    assert manifest["source_archive"]["dataset_published_at_retrieved_at"] == (
        "2026-12-08T15:00:00Z"
    )


@pytest.mark.parametrize(
    "timestamp",
    ["2026-08-25T19:30:00", "not-a-date", ""],
)
def test_nport_rejects_publication_timestamps_without_timezone_or_valid_iso_format(
    nport_dataset: Path,
    timestamp: str,
):
    with pytest.raises(ValueError, match="ISO-8601"):
        parse_nport_dataset(
            nport_dataset,
            ACCESSION,
            dataset_published_at=timestamp,
            dataset_published_at_source="https://www.sec.gov/example-release-page",
        )


def test_nport_rejects_http_source_url(nport_dataset: Path):
    with pytest.raises(ValueError, match="HTTPS"):
        parse_nport_dataset(
            nport_dataset,
            ACCESSION,
            source_url="http://www.sec.gov/example.zip",
        )


def test_nport_rejects_duplicate_normalized_tsv_column_names(nport_dataset: Path):
    submission = nport_dataset / "SUBMISSION.tsv"
    submission.write_text(
        "ACCESSION_NUMBER\tFILING_DATE\tREPORT_DATE\tSUB_TYPE\t sub_type \n"
        f"{ACCESSION_COMPACT}\t2026-08-25\t2026-06-30\tNPORT-P\tNPORT-P\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="duplicate TSV column names"):
        parse_nport_dataset(nport_dataset, ACCESSION)


def test_nport_rejects_table_symlink(nport_dataset: Path, tmp_path: Path):
    table = nport_dataset / "SUBMISSION.tsv"
    original = tmp_path / "SUBMISSION-original.tsv"
    table.rename(original)
    table.symlink_to(original)

    with pytest.raises(ValueError, match="must not be a symlink"):
        parse_nport_dataset(nport_dataset, ACCESSION)


def test_nport_rejects_tsv_rows_wider_than_header(nport_dataset: Path):
    table = nport_dataset / "SUBMISSION.tsv"
    table.write_text(
        "ACCESSION_NUMBER\tFILING_DATE\tREPORT_DATE\tSUB_TYPE\n"
        f"{ACCESSION_COMPACT}\t2026-08-25\t2026-06-30\tNPORT-P\textra\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="header width"):
        parse_nport_dataset(nport_dataset, ACCESSION)



def test_nport_publication_timestamp_requires_retrieval_timestamp(
    nport_dataset: Path,
):
    with pytest.raises(ValueError, match="retrieved_at is required"):
        parse_nport_dataset(
            nport_dataset,
            ACCESSION,
            dataset_published_at="2026-08-25T19:30:00Z",
            dataset_published_at_source="https://www.sec.gov/example-release-page",
        )
