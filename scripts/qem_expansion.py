"""Leading signed QE-M bias by forced affine flow. Run from the repository root."""

import csv
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre

from riskmanage.heston_study import contract


def symbol(p, q, t, v):
    """Interior defect divided by the exponential test, QE-M minus Heston."""
    k, theta, x, rho = p.mean_reversion, p.long_run_variance, p.vol_of_variance, p.correlation
    d, c = x * x / 2, rho / x

    def raw(z, w):
        j = (k * c - 0.5) * z + (1 - rho * rho) * z * z / 2
        f = -k * w + d * w * w
        fp = -k + 2 * d * w
        return (
            j * ((k * theta + v * fp) * fp - 2 * d * v * f - d * v * j) / 12
            + x**6 * (1 - 4 * k * theta / x**2) * w**3 / 48
        )

    return raw(q, t + c * q) - q * raw(1, c)


def coefficient(p, T, q, t=0, tol=2e-12):
    """Initial log return zero. q,t are vectors of price and variance exponents."""
    k, theta, x, rho = p.mean_reversion, p.long_run_variance, p.vol_of_variance, p.correlation
    b = p.risk_free_rate - p.dividend_yield
    q, t = np.broadcast_arrays(np.atleast_1d(q).astype(complex), t)
    if q.ndim != 1 or np.any((q.real < 0) | (q.real > 1) | (t.real > 0)):
        raise ValueError("expected vectors on the pricing strip with Re(t)<=0")

    def rhs(_, y):
        D, C, U, W = y.reshape(4, -1)
        a = symbol(p, q, D, 0)
        g = symbol(p, q, D, 1) - a
        return np.concatenate(
            (
                (rho * x * q - k) * D + x * x * D * D / 2 + (q * q - q) / 2,
                q * b + k * theta * D,
                (rho * x * q - k + x * x * D) * U + g,
                k * theta * U + a,
            )
        )

    initial = np.zeros((4, len(q)), complex)
    initial[0] = t
    out = solve_ivp(rhs, (0, T), initial.ravel(), method="DOP853", rtol=tol, atol=tol * 0.01)
    if not out.success:
        raise ArithmeticError(out.message)
    D, C, U, W = out.y[:, -1].reshape(4, -1)
    return np.exp(C + D * p.variance0) * (W + U * p.variance0)


def values(p, T, n, upper):
    z, w = roots_legendre(n)
    u = (z + 1) * upper / 2
    c = coefficient(p, T, np.r_[0, 3j, 0.5 + 1j * u], np.r_[-10, np.zeros(n + 1)])
    result = dict(laplace=c[0].real, cos=c[1].real, sin=c[1].imag)
    for strike in (90, 100, 110):
        q = 0.5 + 1j * u
        common = (
            np.exp(-p.risk_free_rate * T + q * np.log(p.spot / strike))
            * c[2:]
            * w
            * upper
            / (2 * np.pi)
        )
        result[f"call{strike}"] = np.sum((strike * common / (q * (q - 1))).real)
        result[f"digital{strike}"] = np.sum((common / q).real)
    return result


def split_laplace(p, T, n):
    """Alfonsi/Ninomiya-Victoir CIR half drift, Gaussian flow, half drift."""
    k, theta, x = p.mean_reversion, p.long_run_variance, p.vol_of_variance
    if 4 * k * theta < x * x:
        raise ValueError("unrestricted Gaussian flow would start below zero")
    h = T / n
    m = np.exp(-k * h / 2)
    a = (theta - x * x / (4 * k)) * (-np.expm1(-k * h / 2))
    z, constant = -10.0, 0.0
    for _ in range(n):
        constant += z * a
        z *= m
        constant -= np.log1p(-z * x * x * h / 2) / 2
        z /= 1 - z * x * x * h / 2
        constant += z * a
        z *= m
    s = x * x * (-np.expm1(-k * T)) / (2 * k)
    exact = -10 * p.variance0 * np.exp(-k * T) / (1 + 10 * s) - 2 * k * theta / x**2 * np.log1p(
        10 * s
    )
    return np.exp(exact) * np.expm1(constant + z * p.variance0 - exact)


def run():
    from advanced_weak import row

    dest = Path("reports/asymptotics")
    with open("reports/advanced/weak/confirm/weak.csv") as f:
        records = [r for r in csv.DictReader(f) if float(r["radius"]) == 1.6]
    results = []
    for case in ("safe", "breach"):
        p, _, T = contract(case)
        start = perf_counter()
        fine = values(p, T, 320, 480)
        print(case, "coefficient seconds", perf_counter() - start, fine, flush=True)
        other = values(p, T, 192, 320)
        last = {}
        for r in [r for r in records if r["case"] == case] + [
            row(case, g, 14, 1.6, 240) for g in (128, 256, 512)
        ]:
            n = int(r["g"])
            for test, c in fine.items():
                if not r[test] or (n >= 128 and int(r["F"]) and test in ("cos", "sin", "laplace")):
                    continue
                bias = float(r[test])
                h = T / n
                results.append(
                    dict(
                        case=case,
                        test=test,
                        n=n,
                        coefficient=c,
                        panel_change=abs(other[test] - c),
                        bias=bias,
                        scaled=bias / h**2,
                        corrected=bias - h * h * c,
                        richardson=(4 * bias - last[test, n // 2]) / 3
                        if (test, n // 2) in last
                        else "",
                        split=split_laplace(p, T, n)
                        if test == "laplace" and case == "safe"
                        else "",
                    )
                )
                last[test, n] = bias
    with (dest / "bias.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    run()
