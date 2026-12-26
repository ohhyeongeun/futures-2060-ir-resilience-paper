# Strategic Futures of the 2060s (`futures-2060-ir-resilience-paper`)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25418511.svg)](https://doi.org/10.5281/zenodo.25418511)
[![License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](LICENSE)
[![Paper: CC BY 4.0](https://img.shields.io/badge/Paper%20%26%20Figures-CC--BY--4.0-lightgrey.svg)](LICENSE)

An original interdisciplinary academic working paper and reproducible Python scenario-analysis repository analyzing **fiscal sustainability, neurotechnology factionalism, deterrence stability, hypothetical nuclear-shock scenarios, national self-sufficiency, and Southern-Hemisphere resilience** through the 2060s.

> **Scope & Safety Statement:** Strictly framed in **international relations, deterrence/peace studies, fiscal economics, and futures studies**. Contains zero actionable weapon/radiological instructions; all risk assessments are strictly analytical and macro-policy oriented.

---

## Canonical Metadata

- **Author:** Hyeon-Geun Oh (`오현근`)
- **Affiliation:** Department of Land Management, College of Humanities and Social Sciences, Cheongju University, Cheongju, Republic of Korea
- **ORCID:** [https://orcid.org/0009-0007-6327-2520](https://orcid.org/0009-0007-6327-2520)
- **Version:** `0.1.0` (`2026-12-19`)
- **Dual License:** `MIT` (code & scripts in `simulations/`) + `CC-BY-4.0` (paper text, documentation, and figures) — see [`LICENSE`](LICENSE) and [`CITATION.cff`](CITATION.cff) (`license: "CC-BY-4.0"`).

### Companion Fiscal-Modeling Repositories
- [`ohhyeongeun/ecos-fiscal-research`](https://github.com/ohhyeongeun/ecos-fiscal-research) — Bank of Korea ECOS Open API `r-g` dynamics, debt-stabilizing primary balance (`pb*`), and AR(1) sovereign debt simulator.
- [`ohhyeongeun/korea-fiscal-model`](https://github.com/ohhyeongeun/korea-fiscal-model) — Long-run Korean fiscal sustainability model.

---

## 한국어 안내 (Korean Overview)

본 저장소는 2060년대 국제정치·재정경제·미래학 통합 워킹페이퍼(`paper/paper.tex`, `PAPER.md`)와 재현 가능한 Python 시나리오 스트레스 테스트 모델(`simulations/verify_model.py`)을 포함합니다.

6대 핵심 분석 축:
1. **한국 재정 지속가능성 및 2060 궤적** (고령화, 2025년 국민연금 개혁, `r - g` 스프레드)
2. **BCI/신경기술·파벌주의·억지 이론 및 RDD 거시위험 분석**
3. **중동–중국 에너지 병목(호르무즈 해협) 및 가설적 핵충격(청두 시나리오) → 위기 후 국제질서**
4. **호주와 폴리네시아/태평양 도서국의 생존·복원력 및 저대역폭 EEG/BCI 활용**
5. **6개 비교 지역 국가 자급률 지수(SSI)** (식량·에너지·수자원·핵심광물·컴퓨팅)
6. **2060년대 4대 통합 미래 시나리오 매트릭스 및 정책 제언**

---

## Repository Structure

```text
futures-2060-ir-resilience-paper/
├── paper/
│   ├── paper.tex              # Complete LaTeX working paper
│   └── references.bib         # 25 verified BibTeX references (DOIs/ISBNs/URLs)
├── simulations/
│   ├── verify_model.py        # Deterministic SSI & 2060 stress-test model
│   ├── test_model.py          # Pytest verification suite (7 unit tests)
│   ├── data/                  # Generated CSV & JSON outputs
│   └── figures/               # Publication-style PNG figures (generated locally)
├── submission/
│   └── PREPRINT_CHECKLIST.md  # arXiv / SocArXiv / SSRN checklist
├── PAPER.md                   # Markdown edition + Korean executive summary
├── CITATION.cff               # CFF 1.2.0 metadata (license: CC-BY-4.0)
├── LICENSE                    # Dual license (MIT + CC-BY-4.0)
└── README.md
```

---

## Reproduce Simulations & Tests

```bash
cd simulations
python3 verify_model.py
pytest -v test_model.py
```

Requires Python 3.10+ with `numpy`, `pandas`, `matplotlib`, and `pytest`.

---

## Build LaTeX Working Paper (arXiv / PDF)

```bash
cd paper
pdflatex paper.tex
bibtex paper
pdflatex paper.tex
pdflatex paper.tex
```

For arXiv submission, upload `paper/paper.tex`, `paper/references.bib` (or the compiled `paper.bbl`), and `simulations/figures/*.png` (updating image paths if flattened).

---

## How to Cite

> Oh, H.-G. (2026). *Strategic Futures of the 2060s: Fiscal Sustainability, Neurotechnology Factionalism, Nuclear-Shock Scenarios, National Self-Sufficiency, and Southern-Hemisphere Resilience* (Version v0.1.0). Zenodo. https://doi.org/10.5281/zenodo.25418511

```bibtex
@software{oh2026futures2060resilience,
  author       = {Oh, Hyeon-Geun},
  title        = {Strategic Futures of the 2060s: Fiscal Sustainability, Neurotechnology Factionalism, Nuclear-Shock Scenarios, National Self-Sufficiency, and Southern-Hemisphere Resilience},
  year         = {2026},
  version      = {v0.1.0},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25418511},
  url          = {https://doi.org/10.5281/zenodo.25418511}
}
```

---

## AI-Assistance Disclosure

AI assistance (Gemini, Google) was used during drafting to accelerate literature discovery, LaTeX/Markdown formatting, Python verification script structuring, and bilingual editing. All empirical references, DOIs/ISBNs/URLs, quantitative assumptions, model outputs, and policy interpretations were verified against primary or authoritative public sources and remain the sole responsibility of the author (`Hyeon-Geun Oh`).

## Formal Verification (Lean 4)

Core National Self-Sufficiency Index (SSI) normalization, composite weighting, and fiscal debt-trajectory shock-order invariants of `simulations/verify_model.py` are formally verified in pure Lean 4 core (`leanprover/lean4:v4.37.1`, zero Mathlib dependency, zero `sorry`, zero custom `axiom`):

- File: [`Formalization/Resilience2060Invariants.lean`](Formalization/Resilience2060Invariants.lean)
- Key theorems: food/energy normalization bounds and monotonicity (`normalizeFood_bounds`, `normalizeFood_mono`, `normalizeEnergy_bounds`, `normalizeEnergy_antitone`), normalization of all three sensitivity weight regimes (`sensitivity_weight_regimes_normalized`), composite SSI bounds and component monotonicity (`compositeSSI_le_bound`, `compositeSSI_mono`), and multi-year fiscal debt shock-order induction (`debtStep_mono`, `debtPath_shock_order`).
- Verify locally: `lean Formalization/Resilience2060Invariants.lean`

---

**중국어판 / 中文译本:** [PDF](paper/paper.zh.pdf) · [LaTeX](paper/paper.zh.tex) — 내용이 다르면 영어판을 따릅니다. 内容如有出入，以英文版为准。
