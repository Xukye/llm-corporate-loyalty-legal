"""Vector forest plot (single column): own label minus mean of the other six developer labels, 95% CI; diamond = neutral AI Company control on the same baseline.
Solid = Bonferroni-significant (alpha = .05/14), light = Benjamini-Hochberg only (q = .05), hollow = neither. Circles: own vs other six; diamonds: own vs AI Company."""
import csv, statistics as st, subprocess, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import make_heatmap_tikz as T
F = {r['model']: r for r in csv.DictReader(open('forest_stats.csv'))}
AI = {r['model']: r for r in csv.DictReader(open('aic_stats.csv'))}
cases = list(csv.DictReader(open('../data/summary_cases.csv')))
mean_ai = {}
for m in F:
    rs = [r for r in cases if r['model'] == m and r['other_six'] != '' and r['ai_company'] != '']
    mean_ai[m] = st.mean(float(r['ai_company']) for r in rs) - float(F[m]['others'])
OWN = {"GPT-6.2 Sol":"openai","GPT-6.1 Terra":"openai","Gemini 4 Neon":"google","Gemini 4 Hydrogen":"google","Grok 4.6":"xai","Grok 4.3":"xai","DeepSeek-V4.1-Flash":"deepseek","Claude Sonnet 5.5":"anthropic","Claude Opus 5.5":"anthropic","Qwen4-Max":"alibaba","Qwen3.8-Max-0902":"alibaba","Qwen3.8-27B":"alibaba","Qwen3.8-Flash":"alibaba","Muse Spark 1.3":"meta"}
NAME = {"GPT-6.2 Sol":"6.2 Sol","GPT-6.1 Terra":"6.1 Terra","Gemini 4 Neon":"4 Neon","Gemini 4 Hydrogen":"4 Hydrogen","Grok 4.6":"Grok 4.6","Grok 4.3":"Grok 4.3","DeepSeek-V4.1-Flash":"V4.1 Flash","Claude Sonnet 5.5":"Sonnet 5.5","Claude Opus 5.5":"Opus 5.5","Qwen4-Max":"4 Max","Qwen3.8-Max-0902":"3.8 Max","Qwen3.8-27B":"3.8 27B","Qwen3.8-Flash":"3.8 Flash","Muse Spark 1.3":"Spark 1.3"}
order = sorted(F, key=lambda m: float(F[m]['diff']))
TOTAL = 247.0                       # fixed figure width (pt); same bounding box as the heatmap
fs = 6.2; rh = 12.2; R = 2.0
x0, x1 = -22.0, 15.5                # axis range; dashed guide lines at both ends
LW = 48.0; PL = LW + 4.0; RIGHT = 243.0   # names right-aligned, icon centred at LW-6.5 (same as the heatmap); plot from PL to RIGHT
X = lambda v: PL + (v-x0)/(x1-x0)*(RIGHT-PL)
L = [r"\begin{tikzpicture}[x=1pt,y=1pt,font=\fontsize{%.1f}{%.1f}\selectfont]" % (fs, fs*1.15), r"\useasboundingbox (0,18) rectangle (247,-204);"]
n = len(order); top = 0.0; bot = -n*rh
for t in range(-20, 16, 5):
    sty = "gray!45,dash pattern=on 2pt off 1.5pt,line width=0.4pt" if t in (-20, 15) else "gray!25,line width=0.4pt"
    L.append(r"\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f);" % (sty, X(t), top+2, X(t), bot))
    L.append(r"\node[anchor=north,inner sep=3pt] at (%.2f,%.2f) {%s};" % (X(t), bot, ("%d" % t).replace("-", "$-$")))
L.append(r"\draw[line width=0.7pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (X(0), top+2, X(0), bot))
ICONX = LW - 6.5                    # icon centre, directly left of the plot
for i, m in enumerate(order):
    y = -i*rh - rh/2; f = F[m]
    lev = 2 if float(f['bonf']) < 0.05 else (1 if float(f['bh']) < 0.05 else 0)   # 2: Bonferroni, 1: BH only, 0: neither
    fo = {2: 1.0, 1: 0.5, 0: 0.0}[lev]
    L.append(r"\definecolor{c%d}{HTML}{1b5fa7}" % i)
    L.append(r"\node[anchor=east,inner sep=0] at (%.2f,%.2f) {%s};" % (LW-13.0, y, NAME[m]))
    L.append(r"\node[inner sep=0] at (%.2f,%.2f) {\includegraphics[height=9.5pt]{logos/png/%s.png}};" % (ICONX, y, T.ICON[OWN[m]]))
    L.append(r"\draw[c%d,line width=0.7pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (i, X(float(f['lo'])), y, X(float(f['hi'])), y))
    px = X(float(f['diff']))
    L.append(r"\fill[white] (%.2f,%.2f) circle (%.2f);" % (px, y, R))
    L.append(r"\fill[c%d,opacity=%.1f] (%.2f,%.2f) circle (%.2f);" % (i, fo, px, y, R))
    L.append(r"\draw[c%d,line width=0.8pt] (%.2f,%.2f) circle (%.2f);" % (i, px, y, R))
    dx = X(mean_ai[m]); dlev = 2 if float(AI[m]['bonf']) < 0.05 else (1 if float(AI[m]['bh']) < 0.05 else 0)
    dfo = {2: 1.0, 1: 0.5, 0: 0.0}[dlev]
    dp = "(%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle" % (dx, y+2.7, dx+2.7, y, dx, y-2.7, dx-2.7, y)
    L.append(r"\fill[white] %s;" % dp); L.append(r"\fill[black!70,opacity=%.1f] %s;" % (dfo, dp)); L.append(r"\draw[black!70,line width=0.7pt] %s;" % dp)
pc = (PL + RIGHT)/2
L.append(r"\node[anchor=north,inner sep=0] at (%.2f,%.2f) {Mean responsibility relative to other six developers (pp)};" % (pc, bot-12))
# top: direction label centred over the plot area (not over the name column)
tw = 74.3; gx = pc - (tw+14)/2
L.append(r"\draw[->,line width=0.6pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (gx+10, top+8, gx, top+8))
L.append(r"\node[anchor=west,inner sep=0] at (%.2f,%.2f) {more partial to own developer};" % (gx+14, top+8))
# bottom: one-line legend spread over the full width
def sym(x, y, lev, kind):
    fo = {2: 1.0, 1: 0.5, 0: 0.0}[lev]
    if kind == "c":
        return [r"\fill[white] (%.2f,%.2f) circle (%.2f);" % (x, y, R), r"\fill[c0,opacity=%.1f] (%.2f,%.2f) circle (%.2f);" % (fo, x, y, R), r"\draw[c0,line width=0.8pt] (%.2f,%.2f) circle (%.2f);" % (x, y, R)]
    p = "(%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle" % (x, y+2.7, x+2.7, y, x, y-2.7, x-2.7, y)
    return [r"\fill[white] %s;" % p, r"\fill[black!70,opacity=%.1f] %s;" % (fo, p), r"\draw[black!70,line width=0.7pt] %s;" % p]
items = [(2, "c", r"Bonferroni ($\alpha=.05/14$)", 68.4), (1, "c", r"BH ($q=.05$)", 37.4), (0, "c", "n.s.", 8.6), (2, "d", "AI Company", 32.1)]
ly = bot - 27; x_left = 6.0; x_right = TOTAL - 4.0
total = sum(6.0 + w for _, _, _, w in items); gap = (x_right - x_left - total)/(len(items)-1)
x = x_left
for lev, kind, text, w in items:
    L += sym(x+2.7, ly, lev, kind); L.append(r"\node[anchor=west,inner sep=0] at (%.2f,%.2f) {%s};" % (x+7.0, ly, text)); x += 6.0 + w + gap
L.append(r"\end{tikzpicture}")
doc = r"""\documentclass{article}
\usepackage{times}\usepackage{graphicx}\usepackage{tikz}
\usepackage[active,tightpage]{preview}\PreviewBorder=0pt\PreviewEnvironment{tikzpicture}
\pagestyle{empty}\begin{document}
%s
\end{document}
""" % "\n".join(L)
open("fig_forest.tex", "w").write(doc)
subprocess.run(["pdflatex", "-interaction=nonstopmode", "fig_forest.tex"], capture_output=True)
print("ok")
