from __future__ import annotations

import argparse
import json
from pathlib import Path

from riskmanage.evidence import verify_evidence_bundle


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify the SHA-256 integrity of an evidence bundle."
    )
    parser.add_argument(
        "manifest",
        nargs="?",
        type=Path,
        default=Path("manifest.json"),
        help="path to manifest.json (default: ./manifest.json)",
    )
    args = parser.parse_args()
    result = verify_evidence_bundle(args.manifest)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
