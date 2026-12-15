"""Independent 90-digit one-step audit by matrix exponential and direct QE MGFs."""

from pathlib import Path
import csv
from mpmath import mp


def check(delta, h, state, q, t):
    k, x, rho = mp.mpf("1.5"), mp.mpf(".5"), mp.mpf("-.7")
    theta = delta * x * x / (4 * k)
    c = x * x * (-mp.expm1(-k * h)) / (4 * k)
    v = mp.mpf(".04") if state == "fixed" else h * mp.mpf(state)
    m = mp.exp(-k * h) * v + delta * c
    psi = (4 * m * c - 2 * delta * c * c) / m**2
    if psi <= mp.mpf("1.5"):
        b2 = 2 / psi - 1 + mp.sqrt((2 / psi) * (2 / psi - 1))
        a = m / (1 + b2)

        def mgf(z):
            return mp.exp(z * a * b2 / (1 - 2 * a * z)) / mp.sqrt(1 - 2 * a * z)

        ratio = a / c
        defect = (-4 * ratio**3 + 12 * ratio**2 - 12 * delta * ratio + 4 * delta) * c**3
    else:
        p = (psi - 1) / (psi + 1)

        def mgf(z):
            return p + (1 - p) ** 2 / (1 - p - m * z)

        defect = m**3 * (6 / (1 - p) ** 2 - 6 / (1 - p) + 2) - 24 * m * c * c + 16 * delta * c**3
    direct = mp.diff(lambda z: mp.log(mgf(z)), 0, 3) - 24 * m * c * c + 16 * delta * c**3
    d = x * x / 2
    a0 = rho / x * (1 + k * h / 2) - rho**2 * h / 4
    b = h * (1 - rho**2) * (q * q - q) / 4
    qe = mp.exp(v * b) * mgf(t + q * a0 + b) / mgf(a0) ** q
    M = mp.expm(h * mp.matrix([[rho * x * q - k, (q * q - q) / 2], [-d, 0]]))
    den = M[1, 0] * t + M[1, 1]
    exact = mp.exp(v * (M[0, 0] * t + M[0, 1]) / den) * den ** (-k * theta / d)

    def local(z, y):
        w = y + rho * z / x
        j = (k * rho / x - mp.mpf(".5")) * z + (1 - rho**2) * z**2 / 2
        mu = k * (theta - v)
        return j * (
            -k * mu + 2 * d * mu * w + 2 * d**2 * v * w**2 - d * j * v
        ) / 12 + defect * w**3 / (6 * h**3)

    predicted = mp.exp(t * v) * (local(q, t) - q * local(mp.mpf(1), 0))
    observed = (qe - exact) / h**3
    return (
        "quadratic" if psi <= 1.5 else "exponential",
        abs(direct - defect) / h**3,
        defect / h**3,
        predicted,
        observed,
        abs(observed - predicted),
    )


def run():
    with mp.workdps(90), Path("reports/asymptotics/local.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "delta",
                "h",
                "v_over_h_or_fixed",
                "q",
                "t",
                "branch",
                "k3_gap",
                "k3_scaled",
                "symbol_with_layer",
                "scaled_defect",
                "gap",
            ]
        )
        for delta in map(
            mp.mpf, ["0.1", "0.96", "0.99999", "1", "1.00001", "1.3333334", "2", "6.4"]
        ):
            for state in ("fixed", "0", "0.001", "0.05", "0.2", "5"):
                for q, t in [(0, -10), (3j, 0), (0.5 + 5j, -2 + 1j), (1, 0)]:
                    for power in (4, 9, 16):
                        h = mp.mpf(10) ** (-power)
                        out = check(delta, h, state, mp.mpc(q), mp.mpc(t))
                        writer.writerow(
                            [delta, h, state, q, t, out[0], *[mp.nstr(x, 23) for x in out[1:]]]
                        )


if __name__ == "__main__":
    run()
