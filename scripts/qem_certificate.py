"""Independent interval enclosure for the safe QE variance Laplace bias."""

import csv
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN
from pathlib import Path

LO = Context(prec=60, rounding=ROUND_FLOOR)
HI = Context(prec=60, rounding=ROUND_CEILING)
NEAR = Context(prec=60, rounding=ROUND_HALF_EVEN)


class Interval:
    """Directed decimal endpoints. Products and quotients here are nonnegative."""

    def __init__(self, x, y=None):
        self.lo, self.hi = Decimal(x), Decimal(x if y is None else y)
        if self.lo > self.hi:
            raise ValueError("empty interval")

    def __add__(self, other):
        return Interval(LO.add(self.lo, other.lo), HI.add(self.hi, other.hi))

    def __sub__(self, other):
        return Interval(LO.subtract(self.lo, other.hi), HI.subtract(self.hi, other.lo))

    def __mul__(self, other):
        if min(self.lo, other.lo) < 0:
            raise ValueError("product requires nonnegative operands")
        return Interval(LO.multiply(self.lo, other.lo), HI.multiply(self.hi, other.hi))

    def __truediv__(self, other):
        if self.lo < 0 or other.lo <= 0:
            raise ValueError("invalid operands for nonnegative quotient")
        return Interval(LO.divide(self.lo, other.hi), HI.divide(self.hi, other.lo))

    def exp(self):
        return Interval(NEAR.next_minus(NEAR.exp(self.lo)), NEAR.next_plus(NEAR.exp(self.hi)))

    def log(self):
        if self.lo <= 0:
            raise ValueError("positive lower endpoint required")
        return Interval(NEAR.next_minus(NEAR.ln(self.lo)), NEAR.next_plus(NEAR.ln(self.hi)))


def safe_bounds(n):
    """T=1/2, k=2, theta=1/20, xi=1/4, v0=1/25, test exp(-10 V)."""
    if not isinstance(n, int) or n < 4:
        raise ValueError("use at least four steps")
    zero, one, delta = Interval(0), Interval(1), Interval("6.4")
    d = Interval(-1).exp()
    z = one + Interval(20) * (one - d) / Interval(128)
    u0 = (zero - (Interval("0.4") * d / z + Interval("3.2") * z.log())).exp()
    d = (zero - one / Interval(n)).exp()
    c = (one - d) / Interval(128)
    m0 = Interval("0.04") * d + delta * c
    # i counts remaining steps after the current one, j = n-1-i.
    discount = one
    for _ in range(n - 1):
        discount = discount * d
    t = Interval(10)
    leading = lower = penalty = zero
    for _ in range(n):
        ct = c * t
        cube = ct * ct * ct
        b = Interval(4) * (delta - one) * cube / Interval(3)
        leading = leading + b
        lower = lower + b * (one - Interval(8) * ct)
        penalty = penalty + delta * (Interval(3) * delta - Interval(2)) * c * cube / (
            Interval(3) * discount * m0
        )
        t = d * t / (one + Interval(2) * ct)
        discount = discount / d
    return (u0 * lower - penalty).lo, (u0 * (leading.exp() - one)).hi


def export(root):
    with (root / "reports/advanced/weak/confirm/weak.csv").open() as f:
        grid = {
            int(r["g"]): Decimal(r["laplace"])
            for r in csv.DictReader(f)
            if r["case"] == "safe" and r["radius"] == "1.6" and r["degree"] == "14"
        }
    if set(grid) != {2**i for i in range(2, 12)}:
        raise ValueError("missing archived grid")
    with (root / "reports/asymptotics/certificate.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["steps", "lower", "upper", "archived_bias", "max_absolute_error"])
        for n, value in sorted(grid.items()):
            low, high = safe_bounds(n)
            error = max(HI.subtract(value, low), HI.subtract(high, value))
            writer.writerow([n, low, high, value, error])


if __name__ == "__main__":
    export(Path(__file__).resolve().parents[1])
