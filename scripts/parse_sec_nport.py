from __future__ import annotations

import argparse
import json
from pathlib import Path

from riskmanage.sec_nport import parse_nport_dataset, write_nport_snapshot


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Parse one explicitly selected filing from an extracted SEC N-PORT "
            "quarterly data set into an auditable disclosed fund-holdings snapshot."
        )
    )
    parser.add_argument("--dataset-dir", required=True, type=Path)
    parser.add_argument("--accession", required=True)
    parser.add_argument("--series-id", default=None)
    parser.add_argument("--source-archive", type=Path, default=None,
                        help="original quarterly SEC ZIP archive; its bytes are SHA-256 hashed")
    parser.add_argument("--source-url", default=None)
    parser.add_argument("--dataset-release", default=None,
                        help="SEC quarterly release identifier, e.g. 2026q2")
    parser.add_argument("--dataset-published-at", default=None,
                        help="independently sourced ISO-8601 publication timestamp for the bulk dataset")
    parser.add_argument("--dataset-published-at-source", default=None,
                        help="URL or citation identifying the source of the publication timestamp")
    parser.add_argument("--dataset-published-at-retrieved-at", default=None,
                        help="ISO-8601 timestamp with timezone when the publication evidence was retrieved")
    parser.add_argument("--output-dir", default="data/processed/sec_nport")
    args = parser.parse_args()

    positions, manifest = parse_nport_dataset(
        args.dataset_dir,
        accession=args.accession,
        series_id=args.series_id,
        source_archive=args.source_archive,
        source_url=args.source_url,
        dataset_release=args.dataset_release,
        dataset_published_at=args.dataset_published_at,
        dataset_published_at_source=args.dataset_published_at_source,
        dataset_published_at_retrieved_at=args.dataset_published_at_retrieved_at,
    )
    positions_path, manifest_path = write_nport_snapshot(
        positions, manifest, args.output_dir
    )
    print(
        json.dumps(
            {
                "positions": len(positions),
                "report_date": manifest["report_date"],
                "filing_date": manifest["filing_date"],
                "registrant": manifest["registrant_name"],
                "series": manifest["series_name"],
                "series_id": manifest["series_id"],
                "positions_csv": str(positions_path),
                "manifest": str(manifest_path),
                "classification": manifest["classification"],
                "regulatory_status": "not_assessed",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
