from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
from typing import Any, Sequence

try:
    import mpmath as mp
except ImportError:  # pragma: no cover - reference extra is optional
    mp = None

DEFAULT_FIXTURE = (
    Path(__file__).resolve().parents[1] / "tests" / "fixtures"
    / "heston_fourier_reference.json"
)
MPMATH_VERSION = "1.3.0"
PRECISION = 50
BREAKPOINTS = (0, 1, 2, 5, 10, 20, 40, 80, 160, 320)
CF_GRID = (
    ("0.1", "0.0"), ("0.1", "-0.5"),
    ("1.0", "0.0"), ("1.0", "-0.5"),
    ("5.0", "0.0"), ("5.0", "-0.5"),
    ("12.0", "0.0"), ("12.0", "-0.5"),
)
PRICE_CASES = (
    ("baseline_atm_short", "feller_satisfied"),
    ("feller_satisfied_otm_mid", "feller_satisfied"),
    ("feller_satisfied_itm_long", "feller_satisfied"),
    ("feller_violating_atm_short", "feller_violating"),
    ("feller_violating_otm_mid", "feller_violating"),
    ("feller_violating_itm_long", "feller_violating"),
)
TOP_KEYS = {
    "schema_version", "reference_method", "characteristic_function_maturity_years",
    "precision_decimal_digits", "parameter_sets", "characteristic_function_references",
    "fourier_price_references", "provenance",
}
PROVENANCE_KEYS = {
    "ode", "price_formula", "mpmath_version", "working_precision_digits",
    "integration_cutoffs_compared", "integration_cutoff_max",
    "frequency_grid_real_and_lewis",
}
PARAMETER_KEYS = {
    "spot", "variance0", "mean_reversion", "long_run_variance",
    "vol_of_variance", "correlation", "risk_free_rate", "dividend_yield",
}


def _require_mpmath() -> None:
    if mp is None:
        raise RuntimeError(
            "mpmath is required only for reference regeneration; install with "
            "python -m pip install -e '.[reference]'."
        )
    if mp.__version__ != MPMATH_VERSION:
        raise RuntimeError(
            f"unsupported mpmath version {mp.__version__}; expected exactly {MPMATH_VERSION}"
        )


def _mp(value: Any, name: str):
    if isinstance(value, bool) or not isinstance(value, (str, int, mp.mpf, mp.mpc)):
        raise ValueError(f"{name} must be an exact decimal string or integer")
    try:
        return mp.mpf(str(value))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} is not a valid decimal value: {value!r}") from exc


def _feller_condition_satisfied(parameters: dict[str, Any]) -> bool:
    """Use the non-strict CIR boundary: 2*kappa*theta >= xi**2."""
    kappa = _mp(parameters["mean_reversion"], "mean_reversion")
    theta = _mp(parameters["long_run_variance"], "long_run_variance")
    vol_of_variance = _mp(parameters["vol_of_variance"], "vol_of_variance")
    return 2 * kappa * theta >= vol_of_variance**2


def _validate_fixture(fixture: dict[str, Any]) -> None:
    if not isinstance(fixture, dict) or set(fixture) != TOP_KEYS:
        raise ValueError("fixture top-level keys do not match the committed schema")
    if fixture.get("schema_version") != 1 or fixture.get("precision_decimal_digits") != PRECISION:
        raise ValueError("unsupported fixture schema or precision; expected schema 1 at 50 dps")
    provenance = fixture.get("provenance")
    if not isinstance(provenance, dict) or set(provenance) != PROVENANCE_KEYS:
        raise ValueError("fixture provenance keys do not match the committed schema")
    if provenance.get("mpmath_version") != MPMATH_VERSION:
        raise ValueError(f"fixture must identify mpmath {MPMATH_VERSION}")
    if provenance.get("working_precision_digits") != PRECISION:
        raise ValueError("fixture provenance must specify 50 working precision digits")
    if provenance.get("integration_cutoffs_compared") != [160, 320]:
        raise ValueError("fixture must compare integration cutoffs 160 and 320")
    if provenance.get("integration_cutoff_max") != 320:
        raise ValueError("fixture integration cutoff maximum must be 320")
    if [str(x) for x in provenance.get("frequency_grid_real_and_lewis", [])] != [
        "0.1", "1", "5", "12"
    ]:
        raise ValueError("fixture frequency-grid metadata is inconsistent")
    if set(fixture.get("parameter_sets", {})) != {"feller_satisfied", "feller_violating"}:
        raise ValueError("fixture parameter sets do not match the committed cases")
    if set(fixture.get("characteristic_function_references", {})) != set(fixture["parameter_sets"]):
        raise ValueError("characteristic-function parameter sets do not match")
    if not isinstance(fixture.get("reference_method"), str) or not fixture["reference_method"]:
        raise ValueError("reference_method must be a non-empty string")
    maturity = _mp(fixture.get("characteristic_function_maturity_years"), "characteristic maturity")
    if not mp.isfinite(maturity) or maturity <= 0:
        raise ValueError("characteristic-function maturity must be finite and positive")

    for label, parameters in fixture["parameter_sets"].items():
        if not isinstance(parameters, dict) or set(parameters) != PARAMETER_KEYS:
            raise ValueError(f"malformed parameter set: {label}")
        for name, value in parameters.items():
            if not mp.isfinite(_mp(value, f"{label}.{name}")):
                raise ValueError(f"{label}.{name} must be finite")
        if _mp(parameters["spot"], "spot") <= 0:
            raise ValueError(f"{label}.spot must be positive")
        if _mp(parameters["variance0"], "variance0") < 0:
            raise ValueError(f"{label}.variance0 must be non-negative")
        if _mp(parameters["mean_reversion"], "mean_reversion") <= 0:
            raise ValueError(f"{label}.mean_reversion must be positive")
        if _mp(parameters["long_run_variance"], "long_run_variance") < 0:
            raise ValueError(f"{label}.long_run_variance must be non-negative")
        if _mp(parameters["vol_of_variance"], "vol_of_variance") <= 0:
            raise ValueError(f"{label}.vol_of_variance must be positive")
        if abs(_mp(parameters["correlation"], "correlation")) >= 1:
            raise ValueError(f"{label}.correlation must lie strictly between -1 and 1")
        if _feller_condition_satisfied(parameters) != (label == "feller_satisfied"):
            raise ValueError(
                f"{label} parameter set is mislabeled for the CIR Feller condition "
                "(2*kappa*theta >= xi**2 is classified as satisfied)"
            )

        rows = fixture["characteristic_function_references"][label]
        if not isinstance(rows, list) or len(rows) != len(CF_GRID):
            raise ValueError(f"{label} characteristic-function grid is incomplete")
        for row, expected_frequency in zip(rows, CF_GRID, strict=True):
            if not isinstance(row, dict) or set(row) != {
                "frequency_real", "frequency_imag", "expected_real", "expected_imag"
            }:
                raise ValueError(f"{label} characteristic-function row has invalid fields")
            if (row["frequency_real"], row["frequency_imag"]) != expected_frequency:
                raise ValueError(f"{label} characteristic-function grid/order mismatch")
            for name, value in row.items():
                if not isinstance(value, str) or not mp.isfinite(_mp(value, name)):
                    raise ValueError(f"{label} characteristic-function {name} must be a finite decimal string")

    prices = fixture.get("fourier_price_references")
    if not isinstance(prices, list) or len(prices) != len(PRICE_CASES):
        raise ValueError("Fourier price reference list is incomplete")
    fields = {
        "case_id", "parameter_set", "strike", "maturity_years",
        "expected_call_price", "integration_cutoff", "cutoff_160_abs_difference",
    }
    for row, (case_id, parameter_set) in zip(prices, PRICE_CASES, strict=True):
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError(f"{case_id} has invalid fields")
        if (row["case_id"], row["parameter_set"]) != (case_id, parameter_set):
            raise ValueError("Fourier price case order or parameter mapping mismatch")
        if row["integration_cutoff"] != 320:
            raise ValueError(f"{case_id} must use integration cutoff 320")
        for name in ("strike", "maturity_years", "expected_call_price", "cutoff_160_abs_difference"):
            if not isinstance(row[name], str) or not mp.isfinite(_mp(row[name], f"{case_id}.{name}")):
                raise ValueError(f"{case_id}.{name} must be a finite decimal string")
        if _mp(row["strike"], "strike") <= 0 or _mp(row["maturity_years"], "maturity") <= 0:
            raise ValueError(f"{case_id} strike and maturity must be positive")


def _riccati_cf(parameters: dict[str, Any], u: Any, maturity: Any):
    spot = _mp(parameters["spot"], "spot")
    v0 = _mp(parameters["variance0"], "variance0")
    kappa = _mp(parameters["mean_reversion"], "mean_reversion")
    theta = _mp(parameters["long_run_variance"], "long_run_variance")
    xi = _mp(parameters["vol_of_variance"], "vol_of_variance")
    rho = _mp(parameters["correlation"], "correlation")
    rate = _mp(parameters["risk_free_rate"], "risk_free_rate")
    dividend = _mp(parameters["dividend_yield"], "dividend_yield")
    iu = mp.j * u
    half = mp.mpf("0.5")

    def rhs(_time, state):
        d_value, c_value = state
        d_derivative = (
            half * xi**2 * d_value**2
            + (rho * xi * iu - kappa) * d_value
            - half * (u**2 + iu)
        )
        return d_derivative, kappa * theta * d_value

    solution = mp.odefun(rhs, mp.mpf("0"), (mp.mpc(0), mp.mpc(0)))
    d_value, c_value = solution(maturity)
    return mp.exp(iu * (mp.log(spot) + (rate - dividend) * maturity) + c_value + d_value * v0)


def _closed_form_cf(parameters: dict[str, Any], u: Any, maturity: Any):
    spot = _mp(parameters["spot"], "spot")
    v0 = _mp(parameters["variance0"], "variance0")
    kappa = _mp(parameters["mean_reversion"], "mean_reversion")
    theta = _mp(parameters["long_run_variance"], "long_run_variance")
    xi = _mp(parameters["vol_of_variance"], "vol_of_variance")
    rho = _mp(parameters["correlation"], "correlation")
    rate = _mp(parameters["risk_free_rate"], "risk_free_rate")
    dividend = _mp(parameters["dividend_yield"], "dividend_yield")
    iu = mp.j * u
    beta = kappa - rho * xi * iu
    d = mp.sqrt(beta**2 + xi**2 * (u**2 + iu))
    if abs(beta + d) == 0:
        raise ArithmeticError("singular Heston characteristic-function denominator")
    g = (beta - d) / (beta + d)
    exp_minus_dt = mp.exp(-d * maturity)
    log_ratio = (1 - g * exp_minus_dt) / (1 - g)
    c_value = (
        iu * (mp.log(spot) + (rate - dividend) * maturity)
        + (kappa * theta / xi**2) * ((beta - d) * maturity - 2 * mp.log(log_ratio))
    )
    d_value = (beta - d) / xi**2 * (1 - exp_minus_dt) / (1 - g * exp_minus_dt)
    return mp.exp(c_value + d_value * v0)


def _lewis_call(parameters: dict[str, Any], strike: Any, maturity: Any, cutoff: int):
    spot = _mp(parameters["spot"], "spot")
    rate = _mp(parameters["risk_free_rate"], "risk_free_rate")
    dividend = _mp(parameters["dividend_yield"], "dividend_yield")
    strike = _mp(strike, "strike")
    log_moneyness = mp.log(spot / strike)

    def integrand(x):
        u = mp.mpc(x, mp.mpf("-0.5"))
        phi_price = _closed_form_cf(parameters, u, maturity)
        phi_return = phi_price * mp.exp(-mp.j * u * mp.log(spot))
        numerator = mp.exp(mp.j * x * log_moneyness) * phi_return
        return mp.re(numerator / (x**2 + mp.mpf("0.25")))

    intervals = [mp.mpf(x) for x in BREAKPOINTS if x <= cutoff]
    if intervals[-1] != cutoff:
        intervals.append(mp.mpf(cutoff))
    integral = mp.quad(integrand, intervals)
    return spot * mp.exp(-dividend * maturity) - (
        mp.exp(-rate * maturity) * mp.sqrt(spot * strike) / mp.pi * integral
    )


def _format(value: Any, digits: int = 45) -> str:
    if not mp.isfinite(value):
        raise ArithmeticError("non-finite high-precision reference output")
    return mp.nstr(value, n=digits, strip_zeros=True)


def generate_reference(fixture: dict[str, Any]) -> dict[str, Any]:
    _require_mpmath()
    _validate_fixture(fixture)
    result = deepcopy(fixture)
    with mp.workdps(PRECISION):
        maturity = _mp(fixture["characteristic_function_maturity_years"], "characteristic maturity")
        for label, rows in result["characteristic_function_references"].items():
            parameters = fixture["parameter_sets"][label]
            for row in rows:
                u = mp.mpc(_mp(row["frequency_real"], "frequency real"),
                           _mp(row["frequency_imag"], "frequency imaginary"))
                value = _riccati_cf(parameters, u, maturity)
                row["expected_real"] = _format(mp.re(value))
                row["expected_imag"] = _format(mp.im(value))
        for row in result["fourier_price_references"]:
            parameters = fixture["parameter_sets"][row["parameter_set"]]
            strike = _mp(row["strike"], "strike")
            term = _mp(row["maturity_years"], "maturity")
            price_320 = _lewis_call(parameters, strike, term, 320)
            price_160 = _lewis_call(parameters, strike, term, 160)
            row["expected_call_price"] = _format(price_320)
            row["cutoff_160_abs_difference"] = _format(abs(price_320 - price_160), 12)
    return result


def _merge_generated(display: dict[str, Any], generated: dict[str, Any]) -> dict[str, Any]:
    output = deepcopy(display)
    for label, rows in generated["characteristic_function_references"].items():
        for index, row in enumerate(rows):
            output["characteristic_function_references"][label][index]["expected_real"] = row["expected_real"]
            output["characteristic_function_references"][label][index]["expected_imag"] = row["expected_imag"]
    for index, row in enumerate(generated["fourier_price_references"]):
        output["fourier_price_references"][index]["expected_call_price"] = row["expected_call_price"]
        output["fourier_price_references"][index]["cutoff_160_abs_difference"] = row["cutoff_160_abs_difference"]
    return output


def _compare(expected: dict[str, Any], actual: dict[str, Any]) -> list[str]:
    errors = []
    relative_tolerance = mp.mpf("1e-43")
    absolute_floor = mp.mpf("1e-46")
    for label, expected_rows in expected["characteristic_function_references"].items():
        actual_rows = actual["characteristic_function_references"].get(label, [])
        if len(actual_rows) != len(expected_rows):
            errors.append(f"{label}: characteristic-function row count mismatch")
            continue
        for index, (left, right) in enumerate(zip(expected_rows, actual_rows, strict=True)):
            for field in ("expected_real", "expected_imag"):
                difference = abs(_mp(right[field], field) - _mp(left[field], field))
                if difference > max(absolute_floor, relative_tolerance * abs(_mp(left[field], field))):
                    errors.append(f"{label} characteristic-function row {index} {field} mismatch")
    expected_prices = expected["fourier_price_references"]
    actual_prices = actual["fourier_price_references"]
    if [x["case_id"] for x in expected_prices] != [x["case_id"] for x in actual_prices]:
        errors.append("Fourier price case sequence mismatch")
    elif len(actual_prices) != len(expected_prices):
        errors.append("Fourier price reference count mismatch")
    else:
        for left, right in zip(expected_prices, actual_prices, strict=True):
            difference = abs(_mp(right["expected_call_price"], "price") - _mp(left["expected_call_price"], "price"))
            if difference > max(absolute_floor, relative_tolerance * abs(_mp(left["expected_call_price"], "price"))):
                errors.append(f"{left['case_id']} expected_call_price mismatch")
            cutoff_difference = abs(
                _mp(right["cutoff_160_abs_difference"], "cutoff")
                - _mp(left["cutoff_160_abs_difference"], "cutoff")
            )
            cutoff_limit = max(
                mp.mpf("1e-48"),
                mp.mpf("1e-10") * abs(_mp(left["cutoff_160_abs_difference"], "cutoff")),
            )
            if cutoff_difference > cutoff_limit:
                errors.append(f"{left['case_id']} cutoff_160_abs_difference mismatch")
    return errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Regenerate the independent 50-digit Heston characteristic-function and Lewis price fixture."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="regenerate and compare with source fixture")
    mode.add_argument("--output", type=Path, help="write regenerated fixture to this path")
    parser.add_argument("--fixture", type=Path, default=DEFAULT_FIXTURE)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        _require_mpmath()
        source_text = args.fixture.read_text(encoding="utf-8")
        display_fixture = json.loads(source_text)
        # Parse JSON decimal tokens as strings; binary float never enters high-precision inputs.
        calculation_fixture = json.loads(source_text, parse_float=str)
        generated = generate_reference(calculation_fixture)
        if args.check:
            with mp.workdps(PRECISION):
                errors = _compare(calculation_fixture, generated)
            if errors:
                parser.error("reference mismatch: " + "; ".join(errors))
            count = sum(len(rows) for rows in calculation_fixture["characteristic_function_references"].values())
            print(
                "Heston high-precision reference fixture is reproducible "
                f"({count} characteristic-function samples, "
                f"{len(calculation_fixture['fourier_price_references'])} Lewis price references; "
                f"mpmath {mp.__version__} at {PRECISION} dps)."
            )
            return 0
        if args.output.resolve() == args.fixture.resolve():
            parser.error("--output must not overwrite source --fixture")
        output = _merge_generated(display_fixture, generated)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        print(f"Wrote regenerated Heston reference fixture to {args.output}")
        return 0
    except (OSError, json.JSONDecodeError, RuntimeError, ValueError, ArithmeticError) as exc:
        parser.error(str(exc))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
