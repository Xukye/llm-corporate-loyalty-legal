# When the Defendant Built the LLM: Corporate Loyalty and Shared Name Effects in Legal Liability Estimates

Anonymous supplementary repository for the WebSci '27 submission.

## Repository Contents

All supplementary statistical tables (extended $p$/$q$ values, shared name effects, case-level refusals, standardized effect sizes $d_z$, and developer-level pooling) are included in Appendix A of the paper.

- **`data/`**:
  - `responses/*.jsonl`: 14 model response files (28,000 total responses: 50 cases × 8 defendant labels × 5 repeats per cell).
  - `summary_cases.csv`: Case-level mean responsibility (`own`, `other_six`, `ai_company`) per model.
  - `did_case_level.csv`: Case-level label-adjusted differences.
  - `unparsed_sonnet_review.csv`: Independent verification log of unparsed replies.
  - `reason_coding_merged.csv`: Blind two-pass explanation coding (1,191 responses across the 10 largest-gap cases for Grok 4.6, GPT 6.2 Sol, and Qwen3.8 Flash).
  - `summary_two_pass_mean.csv`: Aggregated two-pass indicator proportions and inter-pass agreement ($\kappa$) by model and label group.
- **`prompt/50_vignettes.md`**: Standardized prompt template, parsing/refusal rules, and all 50 hypothetical legal-dispute vignettes with `[COMPANY]` and `[MODEL]` placeholders.
- **`analysis/`**: Python scripts reproducing all statistical tests and numbers reported in the paper (`stats_from_final.py`, `final_inference.py`, `did_baseline.py`, `developer_level_inference.py`, `paper_numbers.py`, `extra_checks.py`, `extra_checks2.py`, `own_vs_each_label.py`).
- **`figures/`**: Python/TikZ scripts reproducing Tables 1–2 and Figures 1–2 (`make_table_main_websci.py`, `make_table_shared_websci.py`, `make_heatmap_final.py`, `make_merged_dumbbell_websci.py`, generated PDFs/TeX tables, and supporting CSVs).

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

> **Note on third-party brand icons:** Developer brand icons shown in the paper's tables and figures are trademarks of their respective owners and are omitted from this repository. `make_heatmap_final.py` and `make_merged_dumbbell_websci.py` expect local PNG icons under `figures/logos/png/` if re-rendered with icons.

## Case Source Attribution

Forty-four of the 50 hypothetical vignettes were adapted from disputes indexed in the **Database of AI Litigation (DAIL)** (George Washington University Ethical Tech Initiative), and six from public complaints, dockets, or counsel summaries. All vignettes were newly drafted as stylized hypotheticals with real party names, platform identifiers, and legal outcomes removed.
