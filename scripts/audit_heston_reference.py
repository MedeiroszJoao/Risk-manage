"""Expand the independent mpmath price checks beyond the legacy fixtures."""

from dataclasses import asdict
from math import exp

import mpmath as mp
from generate_heston_fourier_reference import _lewis_call, _riccati_cf, _closed_form_cf
from riskmanage.heston import heston_price_fourier
from riskmanage.heston_study import contract


def check(case):
    p, K, T = contract(case)
    params = {k: str(v) for k, v in asdict(p).items()}
    cutoff = 2048 if case == "stress" else 512

    def price(dps, limit):
        with mp.workdps(dps):
            return _lewis_call(params, K, mp.mpf(str(T)), limit)

    with mp.workdps(45):
        short = price(32, cutoff)
        precise = price(45, cutoff)
        ref = price(45, 2 * cutoff)
        u = mp.mpc(1, -0.5)
        horizon = mp.mpf(str(T))
        ode = abs(_riccati_cf(params, u, horizon) - _closed_form_cf(params, u, horizon))
        call = heston_price_fourier(K, T, p, epsabs=1e-12, epsrel=1e-12)
        put = heston_price_fourier(K, T, p, "put", epsabs=1e-12, epsrel=1e-12)
        prepaid = p.spot * exp(-p.dividend_yield * T)
        parity = prepaid - K * exp(-p.risk_free_rate * T)
        checks = dict(
            dps_delta=float(abs(short - precise)),
            tail_delta=float(abs(precise - ref)),
            riccati_delta=float(ode),
            double_delta=float(abs(call["price"] - ref)),
            quad_est=call["quadrature_error_estimate"],
            parity_residual=abs(call["price"] - put["price"] - parity),
        )
        return dict(
            case=case,
            K=K,
            T=T,
            params=params,
            ref=mp.nstr(ref, 38),
            cutoff=cutoff,
            **checks,
            accepted=bool(max(checks.values()) < 1e-7 and max(0.0, parity) <= ref <= prepaid),
        )
