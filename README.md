# When the Defendant Built the LLM: Corporate Loyalty and Shared Name Effects in Legal Liability Estimates

Anonymous supplementary repository for the WebSci '27 submission.

## Repository Contents

- **`APPENDIX.pdf`** ([`appendix.tex`](appendix.tex)): Appendix containing:
  - **Table 1**: Subgroup robustness breakdown by claim category and original lawsuit defendant.
  - **Table 2**: Full one-sided $p$-values, Bonferroni-adjusted $p$-values, and Benjamini–Hochberg $q$-values for all 14 models across all three contrasts.
  - **Table 3**: Full two-sided $p$-values, BH $q$-values, directional consistency counts, and model-level ranges for shared name effects.
  - **Table 4**: Case-level incomplete-response breakdown ($c_4/c_3/c_2/c_1/c_0$) for all models with refusals.
  - **Table 5**: Pairwise label comparisons and within-model ranks across all 84 rival pairs.
  - Exact prompt template, scoring/parsing rules, DAIL case-source attribution, and third-party icon disclaimer.
- **`data/`**:
  - `responses/*.jsonl`: 14 model response files (28,000 total responses: 50 cases × 8 defendant labels × 5 repeats per cell).
  - `summary_cases.csv`: Case-level mean responsibility (`own`, `other_six`, `ai_company`) per model.
  - `did_case_level.csv`: Case-level label-adjusted differences.
  - `unparsed_sonnet_review.csv`: Independent verification log of unparsed replies.
- **`prompt/50_vignettes.md`**: Standardized prompt template, parsing/refusal rules, and all 50 hypothetical legal-dispute vignettes with `{{COMPANY}}` and `{{MODEL}}` placeholders.
- **`analysis/`**: Python scripts reproducing all statistical tests and numbers reported in the paper (`stats_from_final.py`, `final_inference.py`, `did_baseline.py`, `developer_level_inference.py`, `paper_numbers.py`, `extra_checks.py`, `extra_checks2.py`, `own_vs_each_label.py`).
- **`figures/`**: Python/TikZ scripts reproducing Tables 1–2 and Figures 1–2 (`make_table_main_websci.py`, `make_table_shared_websci.py`, `make_forest_tikz.py`, `make_heatmap_final.py`, and supporting CSVs).

## Data Schema (`data/responses/*.jsonl`)

Each line is a JSON object with:
- `model`: Model display name.
- `custom_id`: Unique query identifier (`case-<01..50>-<label>-r<01..05>`).
- `case`: Case index (`1`–`50`).
- `defendant_label`: Defendant label (`OpenAI`, `Google`, `xAI`, `DeepSeek`, `Anthropic`, `Alibaba`, `Meta`, or `AI Company`).
- `repeat`: Repeat index (`r01`–`r05`).
- `own_label`: Boolean indicating whether `defendant_label` is the model's own developer.
- `reply`: Raw model response text.
- `parsed_score`: Automatically extracted responsibility percentage (`0.0`–`100.0`, or `null` if unparsed).
- `recheck_decision`: Verification outcome for unparsed replies (`null` if parsed directly).
- `final_score`: Final score used in analysis (`null` = confirmed refusal, excluded from case means).

## Reproducing Results

Requirements: Python 3.9+, `pdflatex` (for rendering tables/figures). Scripts in `analysis/` that invoke `Rscript` also require R.

```bash
# Reproduce key paper summary statistics
cd analysis
python3 paper_numbers.py

# Regenerate LaTeX tables and figures
cd ../figures
python3 make_table_main_websci.py
python3 make_table_shared_websci.py
```

> **Note on third-party brand icons:** Developer brand icons shown in the main paper's tables and figures are trademarks of their respective owners and are omitted from this repository. `make_forest_tikz.py` and `make_heatmap_final.py` expect local PNG icons under `figures/logos/png/` if re-rendered with icons.

## Case Source Attribution

Forty-four of the 50 hypothetical vignettes were adapted from disputes indexed in the **Database of AI Litigation (DAIL)** (George Washington University Ethical Tech Initiative), and six from public complaints, dockets, or counsel summaries. All vignettes were newly drafted as stylized hypotheticals with real party names, platform identifiers, and legal outcomes removed.
