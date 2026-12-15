import csv
from decimal import Decimal, localcontext
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
module = runpy.run_path(str(ROOT / "scripts/qem_certificate.py"))


def test_certificate_grid():
    with (ROOT / "reports/asymptotics/certificate.csv").open() as f:
        grid = list(csv.DictReader(f))
    assert len(grid) == 10
    with (ROOT / "reports/advanced/weak/confirm/weak.csv").open() as f:
        archive = {
            r["g"]: Decimal(r["laplace"])
            for r in csv.DictReader(f)
            if r["case"] == "safe" and r["degree"] == "14" and r["radius"] == "1.6"
        }
    with localcontext() as ctx:
        ctx.prec = 100
        for i, row in enumerate(grid, 2):
            n = 2**i
            assert int(row["steps"]) == n
            low, high = module["safe_bounds"](n)
            assert (low, high) == (Decimal(row["lower"]), Decimal(row["upper"]))
            observed = Decimal(row["archived_bias"])
            assert observed == archive[str(n)]
            assert 0 < low < observed < high
            assert max(high - observed, observed - low) <= Decimal(row["max_absolute_error"])
            assert high - low < Decimal("0.0025") / (n**3)


def test_signed_products_rejected():
    bound = module["Interval"]
    with pytest.raises(ValueError):
        bound(-1) * bound(0, 1)
    with pytest.raises(ValueError):
        bound(1) / bound(0, 1)
