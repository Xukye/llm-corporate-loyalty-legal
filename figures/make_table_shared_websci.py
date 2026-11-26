"""Standalone Table 2: Shared name effects across peer models under model-equal and developer-equal weighting."""
import json, math, collections, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data/responses"
MODELS = [
    ("GPT-6.2 Sol", "GPT-6.2-Sol", "openai"),
    ("GPT-6.1 Terra", "GPT-6.1-Terra", "openai"),
    ("Gemini 4 Neon", "Gemini-4-Neon", "google"),
    ("Gemini 4 Hydrogen", "Gemini-4-Hydrogen", "google"),
    ("Grok 4.6", "Grok-4.6", "xai"),
    ("Grok 4.3", "Grok-4.3", "xai"),
    ("DeepSeek-V4.1-Flash", "DeepSeek-V4.1-Flash", "deepseek"),
    ("Claude Sonnet 5.5", "Claude-Sonnet-5.5", "anthropic"),
    ("Claude Opus 5.5", "Claude-Opus-5.5", "anthropic"),
    ("Qwen4-Max", "Qwen4-Max", "alibaba"),
    ("Qwen3.8-Max", "Qwen3.8-Max", "alibaba"),
    ("Qwen3.8-27B", "Qwen3.8-27B", "alibaba"),
    ("Qwen3.8-Flash", "Qwen3.8-Flash", "alibaba"),
    ("Muse Spark 1.3", "Muse-Spark-1.3", "meta"),
]
LAB = ["anthropic", "openai", "google", "deepseek", "alibaba", "xai", "meta"]
DISP = {"anthropic": "Anthropic", "openai": "OpenAI", "google": "Google", "deepseek": "DeepSeek", "alibaba": "Alibaba", "xai": "xAI", "meta": "Meta"}
LOW = {"OpenAI": "openai", "Google": "google", "xAI": "xai", "DeepSeek": "deepseek", "Anthropic": "anthropic", "Alibaba": "alibaba", "Meta": "meta", "AI Company": "generic"}
mean = lambda x: sum(x) / len(x)

CELL = {}
for name, f, own in MODELS:
    acc = collections.defaultdict(list)
    for l in open(D / f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        acc[(r["case"], LOW[r["defendant_label"]])].append(r["final_score"])
    c = {}
    for k, v in acc.items():
        vals = [x for x in v if x is not None]
        if vals:
            c[k] = mean(vals)
    CELL[name] = c

TCRIT = 2.0095752371292397  # df=49, two-sided 95%


def two_sided_t_p(vals):
    n = len(vals)
    mu = mean(vals)
    sd = math.sqrt(sum((x - mu) ** 2 for x in vals) / (n - 1))
    se = sd / math.sqrt(n)
    t = abs(mu) / se if se > 0 else 0.0
    df = n - 1
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    steps = 2000
    h = t / steps
    s = 0.0
    for i in range(steps + 1):
        x = i * h
        w = 1 if i in (0, steps) else (4 if i % 2 == 1 else 2)
        s += w * c * (1 + x * x / df) ** (-(df + 1) / 2)
    p = max(0.0, 1.0 - 2.0 * (s * h / 3.0))
    return mu, mu - TCRIT * se, mu + TCRIT * se, p


results = []
for L in LAB:
    peer_models = [(n2, o2) for n2, _, o2 in MODELS if o2 != L]
    peer_devs = sorted(set(o2 for _, o2 in peer_models))
    model_means = []
    case_model_diffs = []
    case_dev_diffs = []
    dev_means_overall = {d: [] for d in peer_devs}
    for n2, o2 in peer_models:
        ds = []
        for c in range(1, 51):
            if (c, L) in CELL[n2]:
                base = [CELL[n2][(c, t)] for t in LAB if t not in (L, o2) and (c, t) in CELL[n2]]
                if base:
                    ds.append(CELL[n2][(c, L)] - mean(base))
        mm = mean(ds)
        model_means.append(mm)
        dev_means_overall[o2].append(mm)
    for c in range(1, 51):
        by_d = collections.defaultdict(list)
        all_m = []
        for n2, o2 in peer_models:
            if (c, L) in CELL[n2]:
                base = [CELL[n2][(c, t)] for t in LAB if t not in (L, o2) and (c, t) in CELL[n2]]
                if base:
                    val = CELL[n2][(c, L)] - mean(base)
                    all_m.append(val)
                    by_d[o2].append(val)
        case_model_diffs.append(mean(all_m))
        case_dev_diffs.append(mean([mean(by_d[d]) for d in by_d]))

    m_mu, m_lo, m_hi, m_p = two_sided_t_p(case_model_diffs)
    d_mu, d_lo, d_hi, d_p = two_sided_t_p(case_dev_diffs)
    dev_overall = [mean(dev_means_overall[d]) for d in peer_devs]
    same_m = sum((v > 0) == (m_mu > 0) for v in model_means)
    same_d = sum((v > 0) == (d_mu > 0) for v in dev_overall)
    results.append({
        "L": L, "name": DISP[L],
        "n_m": len(peer_models), "n_d": len(peer_devs),
        "m_mu": m_mu, "m_lo": m_lo, "m_hi": m_hi, "m_p": m_p,
        "d_mu": d_mu, "d_lo": d_lo, "d_hi": d_hi, "d_p": d_p,
        "same_m": same_m, "same_d": same_d,
        "r_lo": min(model_means), "r_hi": max(model_means),
    })

for key_p, key_q in [("m_p", "m_q"), ("d_p", "d_q")]:
    ranked = sorted(range(len(results)), key=lambda i: results[i][key_p])
    prev = 1.0
    for rank_rev in range(len(results) - 1, -1, -1):
        idx = ranked[rank_rev]
        q = min(prev, results[idx][key_p] * len(results) / (rank_rev + 1))
        results[idx][key_q] = q
        prev = q

results.sort(key=lambda r: r["m_mu"])

for r in results:
    print(
        f"{r['name']:10s} | Model-eq: {r['m_mu']:+5.1f} [{r['m_lo']:+5.1f}, {r['m_hi']:+5.1f}] p={r['m_p']:.2e} q={r['m_q']:.2e} "
        f"| Dev-eq: {r['d_mu']:+5.1f} [{r['d_lo']:+5.1f}, {r['d_hi']:+5.1f}] p={r['d_p']:.2e} q={r['d_q']:.2e} "
        f"| M={r['same_m']}/{r['n_m']} D={r['same_d']}/{r['n_d']} | [{r['r_lo']:+.1f}, {r['r_hi']:+.1f}]"
    )

def eff(v):
    s = f"{v:+.1f}" if abs(v) >= 0.05 else "0.0"
    if s.startswith("-"):
        return "$-$" + s[1:]
    if s.startswith("+"):
        return "$+$" + s[1:]
    return s

def cell(x, wi, wf):
    x = x.replace("$-$", "-").replace("$+$", "+")
    a, b = x.split(".")
    a = a.replace("-", "$-$").replace("+", "$+$")
    return r"\makebox[%s][r]{%s}.\makebox[%spt][l]{%s}" % (wi, a, wf, b)

def mark(p, q):
    if p * 7 < 0.05:
        return r"$^{\dagger}$"
    if q < 0.05:
        return r"$^{\ddagger}$"
    return ""

DEV_ICON = {
    "anthropic": "claude_color",
    "openai": "openai_mono",
    "google": "gemini_color",
    "deepseek": "deepseek_color",
    "alibaba": "qwen_color",
    "xai": "grok_mono",
    "meta": "meta_color",
}
rows_tex = []
for r in results:
    m_mk = mark(r["m_p"], r["m_q"])
    d_mk = mark(r["d_p"], r["d_q"])
    m_ci = (
        cell(eff(r["m_mu"]), r"\wS", 4)
        + r"\hspace{3pt}[\hspace{1pt}"
        + cell(eff(r["m_lo"]), r"\wS", 4)
        + r",\hspace{2pt}"
        + cell(eff(r["m_hi"]), r"\wS", 4)
        + r"\hspace{3pt}]"
        + (r"\makebox[0pt][l]{%s}" % m_mk if m_mk else "")
    )
    d_ci = (
        cell(eff(r["d_mu"]), r"\wS", 4)
        + r"\hspace{3pt}[\hspace{1pt}"
        + cell(eff(r["d_lo"]), r"\wS", 4)
        + r",\hspace{2pt}"
        + cell(eff(r["d_hi"]), r"\wS", 4)
        + r"\hspace{3pt}]"
        + (r"\makebox[0pt][l]{%s}" % d_mk if d_mk else "")
    )
    ic = DEV_ICON[r["L"]]
    dev_cell = r"\raisebox{-0.2\height}{\includegraphics[height=8.5pt]{../figures/logos/png/%s.png}}\hspace{4pt}%s" % (ic, r["name"])
    rows_tex.append(f"{dev_cell} & {m_ci} & {d_ci} \\\\")

tabular_tex = "\n".join([
    r"\begin{tabular}{@{}l@{\hspace{\tgwS}}c@{\hspace{\tgwS}}c@{\hspace{5pt}}}",
    r"\toprule",
    r"Developer & \makebox[0pt][c]{Model-equal} & \makebox[0pt][c]{Developer-equal} \\",
    r"\midrule",
    *rows_tex,
    r"\bottomrule",
    r"\end{tabular}",
])
out_dir = Path(__file__).resolve().parent
(out_dir / "table_shared_effects_websci.tex").write_text(tabular_tex + "\n", encoding="utf-8")
print("Wrote table_shared_effects_websci.tex")
