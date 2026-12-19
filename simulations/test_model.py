"""Pytest verification suite for simulations/verify_model.py."""

import math
from pathlib import Path

import numpy as np
import pytest

from verify_model import (
    compute_self_sufficiency_table,
    compute_sensitivity_ranges,
    normalize_energy,
    normalize_food,
    normalize_freshwater,
    simulate_korea_debt_trajectory,
    simulate_nuclear_shock_scenarios,
)


def test_normalizers_bounded():
    for val in (-50, 0, 45, 150, 250):
        assert 0.0 <= normalize_food(val) <= 100.0
    for val in (-300, -100, -20, 0, 50, 100, 150):
        assert 0.0 <= normalize_energy(val) <= 100.0
    for val in (10, 70, 1253, 8487, 50000):
        assert 0.0 <= normalize_freshwater(val, 5.0) <= 100.0


def test_ssi_table_structure_and_ordering():
    df = compute_self_sufficiency_table()
    assert len(df) == 6
    assert set(df["code"]) == {"KOR", "CHN", "USA", "AUS", "GCC", "POL"}
    assert df["composite_ssi"].is_monotonic_decreasing
    assert df["composite_ssi"].between(0.0, 100.0).all()


def test_invalid_weights_raise():
    with pytest.raises(ValueError):
        compute_self_sufficiency_table({"food": 0.5, "energy": 0.5, "freshwater": 0.2, "minerals": 0.0, "compute": 0.0})


def test_sensitivity_regimes_present():
    sens = compute_sensitivity_ranges()
    assert set(sens.keys()) == {"equal", "survival", "tech_industrial"}
    assert sens["survival"]["AUS"] > sens["survival"]["KOR"]
    assert sens["tech_industrial"]["USA"] > sens["tech_industrial"]["AUS"]


def test_korea_debt_trajectory_anchors():
    df = simulate_korea_debt_trajectory()
    assert df.iloc[0]["year"] == 2025
    assert df.iloc[-1]["year"] == 2065
    row_2065 = df.iloc[-1]
    assert math.isclose(row_2065["baseline_moef_anchored"], 156.3, abs_tol=15.0)
    assert row_2065["pension_reform_fiscal_rule"] < row_2065["baseline_moef_anchored"]
    assert row_2065["energy_chokepoint_stress"] > row_2065["baseline_moef_anchored"]
    assert row_2065["acute_shock_stress"] > row_2065["energy_chokepoint_stress"]


def test_nuclear_shock_monotonic_decline():
    df = simulate_nuclear_shock_scenarios()
    pivot = df.pivot(index="scenario_id", columns="code", values="resilience_score")
    assert pivot.loc["extreme_150tg_shock", "KOR"] < pivot.loc["regional_5tg_shock", "KOR"]
    assert pivot.loc["extreme_150tg_shock", "AUS"] > pivot.loc["extreme_150tg_shock", "KOR"]
    assert pivot.loc["extreme_150tg_shock", "AUS"] > pivot.loc["extreme_150tg_shock", "GCC"]


def test_outputs_exist_after_run():
    base = Path(__file__).resolve().parent
    assert (base / "data" / "self_sufficiency_index.csv").exists()
    assert (base / "data" / "korea_debt_2025_2065.csv").exists()
    assert (base / "figures" / "fig1_korea_fiscal_2060.png").exists()
    assert (base / "figures" / "fig2_self_sufficiency_matrix.png").exists()
    assert (base / "figures" / "fig3_nuclear_shock_yield_curve.png").exists()
    assert (base / "figures" / "fig4_2060_scenarios_matrix.png").exists()
