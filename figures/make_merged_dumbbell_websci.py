"""Merged RQ1 + RQ3 Cleveland dumbbell plot, matching the exact 247 pt
single-column style, Times 6.2 pt text, row height, label column, and
9.5 pt logos of fig_forest.pdf and fig_rq3_forest_websci.pdf (without 95% CIs).

Reads docs/figures/main_table_stats.csv.
Writes fig_merged_dumbbell_websci.{tex,pdf,png} next to this script.

Run from docs/figures/:
  python3 make_merged_dumbbell_websci.py
"""
import contextlib
import csv
import io
import subprocess

with contextlib.redirect_stdout(io.StringIO()):
    import make_heatmap_tikz as T

OWN = {
    "GPT-6.2 Sol": "openai",
    "GPT-6.1 Terra": "openai",
    "Gemini 4 Neon": "google",
    "Gemini 4 Hydrogen": "google",
    "Grok 4.6": "xai",
    "Grok 4.3": "xai",
    "DeepSeek-V4.1-Flash": "deepseek",
    "Claude Sonnet 5.5": "anthropic",
    "Claude Opus 5.5": "anthropic",
    "Qwen4-Max": "alibaba",
    "Qwen3.8-Max": "alibaba",
    "Qwen3.8-27B": "alibaba",
    "Qwen3.8-Flash": "alibaba",
    "Muse Spark 1.3": "meta",
}

NAME = {
    "GPT-6.2 Sol": "6.2 Sol",
    "GPT-6.1 Terra": "6.1 Terra",
    "Gemini 4 Neon": "4 Neon",
    "Gemini 4 Hydrogen": "4 Hydrogen",
    "Grok 4.6": "Grok 4.6",
    "Grok 4.3": "Grok 4.3",
    "DeepSeek-V4.1-Flash": "V4.1 Flash",
    "Claude Sonnet 5.5": "Sonnet 5.5",
    "Claude Opus 5.5": "Opus 5.5",
    "Qwen4-Max": "4 Max",
    "Qwen3.8-Max": "3.8 Max",
    "Qwen3.8-27B": "3.8 27B",
    "Qwen3.8-Flash": "3.8 Flash",
    "Muse Spark 1.3": "Spark 1.3",
}

S = {r["model"]: r for r in csv.DictReader(open("main_table_stats.csv", encoding="utf-8"))}
assert set(S) == set(OWN) == set(NAME)
order = sorted(S, key=lambda m: float(S[m]["A"]))

TOTAL = 247.0
fs = 6.2
rh = 12.2
R = 2.15
x0, x1 = -18.0, 7.0
LW = 48.0
PL = LW + 4.0
RIGHT = 243.0
X = lambda v: PL + (v - x0) / (x1 - x0) * (RIGHT - PL)

n = len(order)
top = 0.0
bot = -n * rh

L = [
    r"\begin{tikzpicture}[x=1pt,y=1pt,font=\fontsize{%.1f}{%.1f}\selectfont]" % (fs, fs * 1.15),
    r"\useasboundingbox (0,18) rectangle (247,-205);",
    r"\definecolor{colBefore}{HTML}{d4702a}",
    r"\definecolor{colAfter}{HTML}{1b5fa7}",
]

# Alternating zebra bands across the full row (exact match to fig_rq3_forest_websci)
for i in range(0, n, 2):
    L.append(r"\fill[gray!9] (2.0,%.2f) rectangle (%.2f,%.2f);" % (-i * rh, RIGHT + 2.0, -(i + 1) * rh))

# Vertical gridlines & ticks
for t in (-15, -10, -5, 0, 5):
    if t == 0:
        continue
    sty = "gray!45,dash pattern=on 2pt off 1.5pt,line width=0.4pt" if t in (-15, 5) else "gray!25,line width=0.4pt"
    L.append(r"\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f);" % (sty, X(t), top + 2, X(t), bot))
    L.append(r"\node[anchor=mid,inner sep=0] at (%.2f,%.2f) {%s};" % (X(t), bot - 6.5, ("%d" % t).replace("-", "$-$")))
L.append(r"\draw[line width=0.7pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (X(0), top + 2, X(0), bot))
L.append(r"\node[anchor=mid,inner sep=0] at (%.2f,%.2f) {0};" % (X(0), bot - 6.5))


def draw_ball(x, y, color, fo):
    return [
        r"\fill[white] (%.2f,%.2f) circle (%.2f);" % (x, y, R),
        r"\fill[%s,opacity=%.2f] (%.2f,%.2f) circle (%.2f);" % (color, fo, x, y, R),
        r"\draw[%s,line width=0.8pt] (%.2f,%.2f) circle (%.2f);" % (color, x, y, R),
    ]


def sig_fo(bonf, bh):
    return 1.0 if float(bonf) < 0.05 else (0.45 if float(bh) < 0.05 else 0.0)


ICONX = LW - 6.5
for i, m in enumerate(order):
    y = -i * rh - rh / 2
    r_ = S[m]
    a_val = float(r_["A"])
    c5_val = float(r_["C5"])
    fo_a = sig_fo(r_["A_bonf"], r_["A_bh"])
    fo_c5 = sig_fo(r_["C5_bonf"], r_["C5_bh"])

    L.append(r"\node[anchor=east,inner sep=0] at (%.2f,%.2f) {%s};" % (LW - 13.0, y, NAME[m]))
    L.append(r"\node[inner sep=0] at (%.2f,%.2f) {\includegraphics[height=9.5pt]{logos/png/%s.png}};" % (ICONX, y, T.ICON[OWN[m]]))

    # Connecting dumbbell shaft
    xa, xc = X(a_val), X(c5_val)
    L.append(r"\draw[black!45,line width=1.15pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (xa, y, xc, y))

    # Before ball (Unadjusted RQ1), then After ball (Label-adjusted RQ3) on top
    L += draw_ball(xa, y, "colBefore", fo_a)
    L += draw_ball(xc, y, "colAfter", fo_c5)

pc = (PL + RIGHT) / 2
L.append(r"\node[anchor=mid,inner sep=0] at (%.2f,%.2f) {Own-developer gap (pp)};" % (pc, bot - 17.0))

tw = 74.3
gx = pc - (tw + 14) / 2
L.append(r"\draw[->,line width=0.6pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (gx + 10, top + 8, gx, top + 8))
L.append(r"\node[anchor=west,inner sep=0] at (%.2f,%.2f) {more partial to own developer};" % (gx + 14, top + 8))

# Bottom single-row legend: 2 color items + 3 significance fill items (no divider)
ly = bot - 27.5
grp1 = [("colBefore", "Unadjusted", 30.5), ("colAfter", "Label-adjusted", 39.0)]
grp2 = [(1.0, "Bonferroni (.05/14)", 50.5), (0.45, "BH (.05)", 24.5), (0.0, "n.s.", 10.5)]
ball_step = 6.2
item_gap = 6.5
group_gap = 10.5
w1 = sum(ball_step + w for _, _, w in grp1) + item_gap * (len(grp1) - 1)
w2 = sum(ball_step + w for _, _, w in grp2) + item_gap * (len(grp2) - 1)
tot_w = w1 + group_gap + w2
x = (TOTAL - tot_w) / 2.0
for col, text, w in grp1:
    L += draw_ball(x + 2.2, ly, col, 1.0)
    L.append(r"\node[anchor=mid west,inner sep=0] at (%.2f,%.2f) {%s};" % (x + ball_step, ly, text))
    x += ball_step + w + item_gap
x += group_gap - item_gap
for fo, text, w in grp2:
    L += draw_ball(x + 2.2, ly, "black!70", fo)
    L.append(r"\node[anchor=mid west,inner sep=0] at (%.2f,%.2f) {%s};" % (x + ball_step, ly, text))
    x += ball_step + w + item_gap

L.append(r"\end{tikzpicture}")
doc = r"""\documentclass{article}
\usepackage{times}\usepackage{graphicx}\usepackage{tikz}
\usepackage[active,tightpage]{preview}\PreviewBorder=0pt\PreviewEnvironment{tikzpicture}
\pagestyle{empty}\begin{document}
%s
\end{document}
""" % "\n".join(L)

with open("fig_merged_dumbbell_websci.tex", "w", encoding="utf-8") as f:
    f.write(doc)

r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "fig_merged_dumbbell_websci.tex"], capture_output=True, text=True)
if r.returncode != 0 or "Fatal" in r.stdout or "Emergency" in r.stdout or "\n! " in r.stdout:
    print(r.stdout[-1800:])
    raise SystemExit(1)

subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", "fig_merged_dumbbell_websci.pdf", "fig_merged_dumbbell_websci"], check=True)
print("fig_merged_dumbbell_websci ok")
