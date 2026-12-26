"""
Deterministic National Self-Sufficiency Index and 2060 Scenario Stress-Test Model.

Paper:
  Strategic Futures of the 2060s: Fiscal Sustainability, Neurotechnology Factionalism,
  Nuclear-Shock Scenarios, National Self-Sufficiency, and Southern-Hemisphere Resilience

Author: Hyeon-Geun Oh (오현근), Department of Land Management, College of Humanities and Social Sciences, Cheongju University
ORCID:  https://orcid.org/0009-0007-6327-2520
License: MIT (code/scripts)
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUTPUT_DIR = Path(__file__).resolve().parent
FIG_DIR = OUTPUT_DIR / "figures"
DATA_DIR = OUTPUT_DIR / "data"


@dataclass(frozen=True)
class RegionIndicators:
    """Raw verified indicators and documented proxies for each benchmark region."""
    code: str
    name: str
    food_ssr_pct: float
    food_note: str
    energy_net_import_pct: float
    energy_note: str
    freshwater_m3_per_capita: float
    freshwater_stress_penalty: float
    freshwater_note: str
    minerals_materials_score: float
    minerals_note: str
    compute_industrial_score: float
    compute_note: str


REGIONS: List[RegionIndicators] = [
    RegionIndicators(
        code="KOR",
        name="South Korea",
        food_ssr_pct=45.0,
        food_note="Proxy: overall food SSR ~49% incl. rice; wheat ~1-8%, grain SSR ~20-25% (MAFRA 2023/2027 plan).",
        energy_net_import_pct=84.6,
        energy_note="World Bank / StatsPanda 2026 energy imports proxy (~84.6-92.8% range across years).",
        freshwater_m3_per_capita=1253.0,
        freshwater_stress_penalty=5.0,
        freshwater_note="World Bank WDI / AQUASTAT (2021): 1,253 m^3/person/yr; high monsoon seasonality.",
        minerals_materials_score=48.0,
        minerals_note="18% global semiconductor materials share (Evertiq 2025); high raw ore import reliance.",
        compute_industrial_score=74.0,
        compute_note="17% global wafer fab (Evertiq 2025), 12% foundry (TrendForce 2024), strong memory hub; EDA/IP reliance.",
    ),
    RegionIndicators(
        code="CHN",
        name="China",
        food_ssr_pct=66.0,
        food_note="ChinaPower/CSIS (2025): overall food SSR declined from 94% (2000) to 66% (2020); staple cereals >95%, soy ~25%.",
        energy_net_import_pct=19.8,
        energy_note="World Bank net energy imports ~19.8%; crude oil 11.1 mb/d (92% seaborne, EIA 2024).",
        freshwater_m3_per_capita=1992.0,
        freshwater_stress_penalty=8.0,
        freshwater_note="World Bank WDI (2021): 1,992 m^3/person/yr; severe North-South spatial imbalance.",
        minerals_materials_score=94.0,
        minerals_note="USGS MCS 2026 & IEA: ~87% silicon metal, ~69% REE ore, ~90% REE refining, leading refiner in 19/20 energy minerals.",
        compute_industrial_score=76.0,
        compute_note="24% wafer fab & 30% ATP (Evertiq 2025), 33% mature nodes (TrendForce 2024); 6% design, 3% EDA/IP.",
    ),
    RegionIndicators(
        code="USA",
        name="United States",
        food_ssr_pct=153.0,
        food_note="ChinaPower/USDA proxy (2025): ~153% of population needs met through domestic production & trade balance.",
        energy_net_import_pct=-9.0,
        energy_note="EIA (2024): net total energy exporter since 2019 (exports 30.92 quads exceeded imports by 9.26 quads).",
        freshwater_m3_per_capita=8487.0,
        freshwater_stress_penalty=4.0,
        freshwater_note="World Bank WDI (2021): 8,487 m^3/person/yr; Southwest aquifer depletion risk.",
        minerals_materials_score=62.0,
        minerals_note="USGS MCS 2026: domestic extraction base, >50% import reliance for silicon/select refined metals.",
        compute_industrial_score=88.0,
        compute_note="51% chip design, 68% EDA/IP, 47% equipment, 10% wafer fab (Evertiq 2025); 22% advanced fab forecast 2027.",
    ),
    RegionIndicators(
        code="AUS",
        name="Australia",
        food_ssr_pct=170.0,
        food_note="ABARES: typically exports ~70% of agricultural output; only ~11% household food spend imported.",
        energy_net_import_pct=-198.5,
        energy_note="World Bank / DCCEEW 2025: net energy exports ~67% of 19,230 PJ production; oil refining import gap.",
        freshwater_m3_per_capita=19155.0,
        freshwater_stress_penalty=7.0,
        freshwater_note="World Bank WDI (2021): 19,155 m^3/person/yr; extreme ENSO drought variability.",
        minerals_materials_score=78.0,
        minerals_note="Major raw ore exporter (iron, lithium, bauxite, uranium); limited midstream refining & 1% silicon metal (USGS 2026).",
        compute_industrial_score=34.0,
        compute_note="Proxy: strong digital/service economy & allied R&D access, minimal domestic wafer fabrication.",
    ),
    RegionIndicators(
        code="GCC",
        name="Middle East (GCC/Saudi Proxy)",
        food_ssr_pct=20.0,
        food_note="Saudi FoodTech / USDA FAS (2024): ~80% food imported; wheat ~25% SSR, rice ~0% SSR; 40% via Hormuz.",
        energy_net_import_pct=-287.1,
        energy_note="World Bank net energy import ratio for Saudi Arabia (-287.1%); high Hormuz export chokepoint exposure.",
        freshwater_m3_per_capita=70.0,
        freshwater_stress_penalty=15.0,
        freshwater_note="Arid proxy (~70 m^3/person/yr natural renewable flow); heavy desalination energy dependence.",
        minerals_materials_score=32.0,
        minerals_note="Proxy: expanding Vision 2030 mineral portfolio, low current semiconductor/REE refining share.",
        compute_industrial_score=38.0,
        compute_note="Proxy: rapid sovereign AI data-center investment, minimal domestic fab/equipment base.",
    ),
    RegionIndicators(
        code="POL",
        name="High-Island Proxy (Fiji/Samoa)",
        food_ssr_pct=38.0,
        food_note="Proxy: Samoa food ~25% of overall imports (FAO 2021); high cereal import dependence & cyclone/fishery exposure (IPCC AR6).",
        energy_net_import_pct=68.0,
        energy_note="Proxy: high imported petroleum fuel share for transport/power offset by partial hydro/solar in Fiji/Samoa.",
        freshwater_m3_per_capita=31052.0,
        freshwater_stress_penalty=20.0,
        freshwater_note="High-island proxy only (Fiji WDI 2022: 31,052 m^3/person/yr; -20 penalty). Low-lying atoll states (e.g., Tuvalu, Kiribati, Marshall Islands) would score dramatically lower on renewable freshwater.",
        minerals_materials_score=14.0,
        minerals_note="Proxy: negligible onshore refining; deep-sea mineral stewardship remains contested.",
        compute_industrial_score=18.0,
        compute_note="Proxy: low-bandwidth subsea-cable dependence; strong potential for lightweight edge/EEG-BCI health hubs.",
    ),
]


def normalize_food(ssr_pct: float) -> float:
    return float(np.clip((ssr_pct / 150.0) * 100.0, 0.0, 100.0))


def normalize_energy(net_import_pct: float) -> float:
    if net_import_pct <= -100.0:
        return 100.0
    if net_import_pct <= 0.0:
        return 65.0 + (-net_import_pct / 100.0) * 35.0
    return float(np.clip(65.0 - (net_import_pct / 100.0) * 60.0, 0.0, 100.0))


def normalize_freshwater(m3_per_capita: float, penalty: float) -> float:
    lo, hi = math.log10(50.0), math.log10(25000.0)
    val = (math.log10(max(m3_per_capita, 50.0)) - lo) / (hi - lo) * 100.0
    return float(np.clip(val - penalty, 0.0, 100.0))


def compute_self_sufficiency_table(weights: Dict[str, float] | None = None) -> pd.DataFrame:
    if weights is None:
        weights = {"food": 0.20, "energy": 0.20, "freshwater": 0.20, "minerals": 0.20, "compute": 0.20}
    total_w = sum(weights.values())
    if not math.isclose(total_w, 1.0, abs_tol=1e-6):
        raise ValueError(f"Weights must sum to 1.0, got {total_w}")

    rows = []
    for r in REGIONS:
        s_food = normalize_food(r.food_ssr_pct)
        s_energy = normalize_energy(r.energy_net_import_pct)
        s_water = normalize_freshwater(r.freshwater_m3_per_capita, r.freshwater_stress_penalty)
        s_minerals = float(np.clip(r.minerals_materials_score, 0.0, 100.0))
        s_compute = float(np.clip(r.compute_industrial_score, 0.0, 100.0))
        composite = (
            weights["food"] * s_food
            + weights["energy"] * s_energy
            + weights["freshwater"] * s_water
            + weights["minerals"] * s_minerals
            + weights["compute"] * s_compute
        )
        rows.append(
            {
                "code": r.code,
                "region": r.name,
                "food": round(s_food, 1),
                "energy": round(s_energy, 1),
                "freshwater": round(s_water, 1),
                "minerals": round(s_minerals, 1),
                "compute": round(s_compute, 1),
                "composite_ssi": round(composite, 1),
            }
        )
    return pd.DataFrame(rows).sort_values("composite_ssi", ascending=False).reset_index(drop=True)


def compute_sensitivity_ranges() -> Dict[str, Dict[str, float]]:
    regimes = {
        "equal": {"food": 0.20, "energy": 0.20, "freshwater": 0.20, "minerals": 0.20, "compute": 0.20},
        "survival": {"food": 0.35, "energy": 0.25, "freshwater": 0.25, "minerals": 0.075, "compute": 0.075},
        "tech_industrial": {"food": 0.10, "energy": 0.15, "freshwater": 0.10, "minerals": 0.30, "compute": 0.35},
    }
    return {
        label: {row["code"]: row["composite_ssi"] for _, row in compute_self_sufficiency_table(w).iterrows()}
        for label, w in regimes.items()
    }


def simulate_korea_debt_trajectory(years: np.ndarray | None = None) -> pd.DataFrame:
    if years is None:
        years = np.arange(2025, 2066)
    n = len(years)
    d0 = 49.1

    def run_path(r_minus_g: np.ndarray, primary_deficit_pct: np.ndarray) -> np.ndarray:
        d = np.zeros(n)
        d[0] = d0
        for t in range(1, n):
            d[t] = (1.0 + r_minus_g[t]) * d[t - 1] + primary_deficit_pct[t]
        return d

    t_norm = np.linspace(0.0, 1.0, n)
    rg_base = 0.008 + 0.006 * t_norm
    pb_base = 0.7 + 2.45 * (t_norm ** 1.15)
    d_base = run_path(rg_base, pb_base)

    rg_reform = 0.005 + 0.004 * t_norm
    pb_reform = 0.5 + 1.65 * (t_norm ** 1.15)
    d_reform = run_path(rg_reform, pb_reform)

    rg_stress = rg_base + np.where((years >= 2032) & (years <= 2038), 0.015, 0.004 * t_norm)
    pb_stress = pb_base + np.where((years >= 2032) & (years <= 2038), 1.4, 0.35 * t_norm)
    d_stress = run_path(rg_stress, pb_stress)

    rg_acute = rg_base + np.where((years >= 2035) & (years <= 2040), 0.025, 0.006 * t_norm)
    pb_acute = pb_base + np.where((years >= 2035) & (years <= 2040), 3.8, 0.55 * t_norm)
    d_acute = run_path(rg_acute, pb_acute)

    return pd.DataFrame(
        {
            "year": years,
            "baseline_moef_anchored": np.round(d_base, 1),
            "pension_reform_fiscal_rule": np.round(d_reform, 1),
            "energy_chokepoint_stress": np.round(d_stress, 1),
            "acute_shock_stress": np.round(d_acute, 1),
        }
    )


def simulate_nuclear_shock_scenarios() -> pd.DataFrame:
    survival_w = {"food": 0.35, "energy": 0.25, "freshwater": 0.25, "minerals": 0.075, "compute": 0.075}
    base_df = compute_self_sufficiency_table(survival_w).set_index("code")
    scenarios = [
        ("managed_multipolar", "Managed Multipolar Resilience", 0.0, 0.00),
        ("factional_escalation", "Factional Fragmentation & Escalation", 0.12, 0.25),
        ("regional_5tg_shock", "Regional Nuclear Shock (5 Tg Soot)", 0.07, 0.45),
        ("severe_47tg_shock", "Severe Nuclear-Climate Shock (47 Tg Soot)", 0.50, 0.70),
        ("extreme_150tg_shock", "Global Catastrophic Shock (150 Tg Soot)", 0.90, 0.85),
    ]
    records = []
    for s_id, s_name, crop_loss, energy_shock in scenarios:
        for code in ["AUS", "USA", "CHN", "KOR", "GCC", "POL"]:
            row = base_df.loc[code]
            food_post = row["food"] * (1.0 - crop_loss)
            # Illustrative stress-test multipliers (not empirically fitted elasticities)
            chokepoint_factor = 0.65 if code == "GCC" else (0.75 if code == "KOR" else (0.45 if code == "CHN" else 0.15))
            energy_post = row["energy"] * (1.0 - energy_shock * chokepoint_factor)
            water_post = row["freshwater"] * (1.0 - 0.15 * crop_loss)
            hemisphere_adj = 4.0 if code == "AUS" else (2.0 if code == "POL" else 0.0)
            resilience = np.clip(
                0.35 * food_post + 0.25 * energy_post + 0.25 * water_post
                + 0.075 * row["minerals"] + 0.075 * row["compute"]
                + hemisphere_adj * (1.0 if crop_loss > 0.0 else 0.0),
                0.0, 100.0,
            )
            records.append(
                {
                    "scenario_id": s_id,
                    "scenario": s_name,
                    "crop_loss_fraction": crop_loss,
                    "energy_shock_fraction": energy_shock,
                    "code": code,
                    "resilience_score": round(float(resilience), 1),
                }
            )
    return pd.DataFrame(records)


def generate_figures(ssi_df: pd.DataFrame, debt_df: pd.DataFrame, shock_df: pd.DataFrame) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )

    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    ax.plot(debt_df["year"], debt_df["pension_reform_fiscal_rule"], color="#1B7F5C", lw=2.3, label="2025 Pension Reform + Fiscal Rule")
    ax.plot(debt_df["year"], debt_df["baseline_moef_anchored"], color="#2B5B84", lw=2.3, ls="--", label="Baseline (MOEF 2025 Outlook Anchored)")
    ax.plot(debt_df["year"], debt_df["energy_chokepoint_stress"], color="#D97706", lw=2.1, ls="-.", label="Energy Chokepoint + Higher (r − g) Stress")
    ax.plot(debt_df["year"], debt_df["acute_shock_stress"], color="#B91C1C", lw=2.1, ls=":", label="Acute Nuclear-Climate Shock Stress")
    ax.axhline(100, color="#6B7280", lw=0.9, ls="--", alpha=0.6)
    ax.text(2025.5, 102.5, "100% of GDP reference", color="#4B5563", fontsize=8.5)
    ax.axvline(2065, color="#9CA3AF", lw=0.9, ls=":", alpha=0.7)
    baseline_2065 = float(debt_df.loc[debt_df["year"] == 2065, "baseline_moef_anchored"].iloc[0])
    ax.scatter([2065], [156.3], color="#2B5B84", marker="D", s=42, zorder=5, label="MOEF 2025 Outlook (156.3%)")
    ax.annotate(f"Baseline ramp\n({baseline_2065:.1f}%) & NABO\n2065 NPF depletion", xy=(2065, baseline_2065), xytext=(2049, 190),
                arrowprops=dict(arrowstyle="->", color="#4B5563", lw=0.9), fontsize=8.0, color="#374151")
    ax.set_title("South Korea Sovereign Debt-to-GDP Stress Scenarios (2025–2065)")
    ax.set_xlabel("Year")
    ax.set_ylabel("General / National Debt (% of GDP)")
    ax.set_xlim(2025, 2066)
    ax.set_ylim(40, 260)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper left", frameon=False, fontsize=8.8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_korea_fiscal_2060.png", dpi=220)
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.8), gridspec_kw={"width_ratios": [1.35, 1.0]})
    pillars = ["food", "energy", "freshwater", "minerals", "compute"]
    mat = ssi_df[pillars].values
    im = ax1.imshow(mat, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    ax1.set_xticks(range(len(pillars)))
    ax1.set_xticklabels(["Food", "Energy", "Water", "Minerals", "Compute"], rotation=15)
    ax1.set_yticks(range(len(ssi_df)))
    ax1.set_yticklabels(ssi_df["region"])
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            ax1.text(j, i, f"{val:.1f}", ha="center", va="center", color="white" if val > 62 else "#111827", fontsize=9, fontweight="bold")
    ax1.set_title("Normalized Pillar Scores (0–100)")
    cbar = fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(labelsize=8)

    sens = compute_sensitivity_ranges()
    codes = ssi_df["code"].tolist()
    y_pos = np.arange(len(codes))
    base_vals = ssi_df["composite_ssi"].values
    mins = [min(sens[k][c] for k in sens) for c in codes]
    maxs = [max(sens[k][c] for k in sens) for c in codes]
    colors = ["#1D4ED8" if c in ("USA", "AUS") else ("#0F766E" if c == "CHN" else ("#B45309" if c == "KOR" else "#64748B")) for c in codes]
    ax2.barh(y_pos, base_vals, color=colors, height=0.62, alpha=0.9)
    ax2.errorbar(base_vals, y_pos, xerr=[base_vals - np.array(mins), np.array(maxs) - base_vals], fmt="none", ecolor="#111827", elinewidth=1.4, capsize=4, label="Weighting range")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(codes)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Composite Self-Sufficiency Index (0–100)")
    ax2.set_title("Composite Score & Weight Sensitivity")
    ax2.grid(axis="x", alpha=0.25)
    ax2.legend(loc="lower right", frameon=False, fontsize=8.2)
    fig.suptitle("Comparative National Self-Sufficiency Index (Verified Proxies, Equal Baseline Weights)", fontsize=12.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_self_sufficiency_matrix.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.6))
    soot_tg = np.array([0, 5, 47, 150])
    crop_drop = np.array([0, 7, 50, 90])
    ax1.plot(soot_tg, crop_drop, marker="o", ms=7.5, lw=2.3, color="#991B1B")
    ax1.fill_between(soot_tg, 0, crop_drop, color="#FCA5A5", alpha=0.25)
    for x, y, lbl, (dx, dy) in zip(soot_tg, crop_drop, ["Baseline\n(0 Tg)", "Regional\n(5 Tg: −7%)", "Severe\n(47 Tg: −50%)", "Global\n(150 Tg: −90%)"], [(6, 5), (4, 8), (3, 7), (-38, -15)]):
        ax1.annotate(lbl, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=8.3, color="#1F2937")
    ax1.set_title("Global Crop Calorie Loss (Xia et al., 2022)")
    ax1.set_xlabel("Stratospheric Soot Injection (Tg)")
    ax1.set_ylabel("Mean Crop Calorie Decline (%)")
    ax1.set_xlim(-5, 165)
    ax1.set_ylim(-5, 105)
    ax1.grid(alpha=0.25)

    pivot = shock_df.pivot(index="scenario_id", columns="code", values="resilience_score")
    order = ["managed_multipolar", "factional_escalation", "regional_5tg_shock", "severe_47tg_shock", "extreme_150tg_shock"]
    palette = {"AUS": "#1B7F5C", "USA": "#1D4ED8", "CHN": "#0F766E", "KOR": "#D97706", "GCC": "#7C3AED", "POL": "#0284C7"}
    x_idx = np.arange(len(order))
    for code in ["AUS", "USA", "CHN", "KOR", "GCC", "POL"]:
        ax2.plot(x_idx, pivot.loc[order, code], marker="o", lw=2.0, color=palette[code], label=code)
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels(["Multipolar\nBaseline", "Factional\nEscalation", "5 Tg\nShock", "47 Tg\nShock", "150 Tg\nShock"], fontsize=8.5)
    ax2.set_ylim(0, 95)
    ax2.set_ylabel("Illustrative Resilience Score (0–100)")
    ax2.set_title("Post-Shock Regional Resilience Stress Test")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(ncol=3, loc="upper right", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_nuclear_shock_yield_curve.png", dpi=220)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.6, 5.8))
    ax.axvline(0.5, color="#374151", lw=1.2, ls="--")
    ax.axhline(0.5, color="#374151", lw=1.2, ls="--")
    quads = [
        (0.03, 0.53, 0.44, 0.44, "#FEF3C7", "II. Factional Fragmentation\n& Escalation",
         "• Affective/neurotech polarization\n• Deterrence erosion & brinkmanship\n• Weaponized supply chains"),
        (0.53, 0.53, 0.44, 0.44, "#DCFCE7", "I. Managed Multipolar\nResilience",
         "• Stable deterrence & neurorights treaty\n• Diversified mineral/food buffers\n• Pension & fiscal rule consolidation"),
        (0.03, 0.03, 0.44, 0.44, "#FEE2E2", "III. Acute Nuclear-Climate\nShock & Recovery",
         "• Regional chokepoint / soot shock\n• Severe import-dependent famine risk\n• Southern Hemisphere triage hub"),
        (0.53, 0.03, 0.44, 0.44, "#DBEAFE", "IV. Post-Crisis Global\nConfederation",
         "• Post-shock arms-control compact\n• Federated grain/energy reserves\n• Shared climate & Pacific adaptation"),
    ]
    for x, y, w, h, fc, title, body in quads:
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=fc, edgecolor="#9CA3AF", lw=1.0, alpha=0.85))
        ax.text(x + 0.025, y + h - 0.06, title, fontsize=10.5, fontweight="bold", va="top", color="#111827")
        ax.text(x + 0.025, y + 0.24, body, fontsize=8.6, va="top", color="#374151", linespacing=1.45)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([0.25, 0.75])
    ax.set_xticklabels(["Low Structural Self-Sufficiency\n/ High Chokepoint Fragility", "High Structural Self-Sufficiency\n/ Diversified Buffers"], fontsize=9.2)
    ax.set_yticks([0.25, 0.75])
    ax.set_yticklabels(["Post-Crisis\nReconstruction", "Pre-Crisis\nInstitutional Order"], rotation=90, va="center", fontsize=9.2)
    ax.set_title("2060s Integrated Futures Matrix (IR & Futures Studies Synthesis)", pad=12)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_2060_scenarios_matrix.png", dpi=220)
    plt.close(fig)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ssi_df = compute_self_sufficiency_table()
    sens = compute_sensitivity_ranges()
    debt_df = simulate_korea_debt_trajectory()
    shock_df = simulate_nuclear_shock_scenarios()

    ssi_df.to_csv(DATA_DIR / "self_sufficiency_index.csv", index=False)
    debt_df.to_csv(DATA_DIR / "korea_debt_2025_2065.csv", index=False)
    shock_df.to_csv(DATA_DIR / "nuclear_shock_resilience.csv", index=False)

    summary = {
        "ssi_ranking": ssi_df.to_dict(orient="records"),
        "sensitivity_ranges": sens,
        "korea_debt_2065": debt_df[debt_df["year"] == 2065].to_dict(orient="records")[0],
        "extreme_shock_resilience": shock_df[shock_df["scenario_id"] == "extreme_150tg_shock"][["code", "resilience_score"]].to_dict(orient="records"),
    }
    (DATA_DIR / "model_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    generate_figures(ssi_df, debt_df, shock_df)

    print("=== National Self-Sufficiency Index (Equal Weights, 0-100) ===")
    print(ssi_df.to_string(index=False))
    print("\n=== South Korea Debt-to-GDP 2065 Projection (% GDP) ===")
    print(debt_df[debt_df["year"] == 2065].to_string(index=False))


if __name__ == "__main__":
    main()
