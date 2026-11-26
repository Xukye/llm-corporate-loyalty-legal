"""Final heatmap: colour = difference from the mean of the six non-own developers (blue = lower responsibility), number = mean responsibility (%).
Layout left to right: model name | model icon | baseline column (mean of the six non-own developers) | seven developer columns | neutral AI Company column.
Writes fig_heatmap.tex and compiles it to fig_heatmap.pdf (tight crop, single-column width)."""
import io, contextlib, math, subprocess
with contextlib.redirect_stdout(io.StringIO()):
    import make_heatmap_tikz as T
H = T.H
BASE_ICON = "users_three"        # alternatives rendered in logos/png: scales
W, fs, cap = 238.0, 6.2, 12.0

def tikz():
    V = T.cellvals(False); R = T.rawvals()
    isz = fs*1.9; gap = fs*1.1; ch = 12.2
    lw = 48.0                                        # shared with the forest plot: name (right-aligned, flush left) + icon, then the table
    ncol = 9; cw = (243.0-lw-gap)/ncol
    X = lambda j: lw + j*cw + (gap if j >= 7 else 0)
    def fill(v):
        a = math.log(1+10*min(abs(v)/cap, 1.0))/math.log(11); b = (88,146,206) if v < 0 else (232,140,60)
        return [round(255-(255-q)*a) for q in b]
    L = [r"\begin{tikzpicture}[x=1pt,y=1pt,font=\fontsize{%.1f}{%.1f}\selectfont]" % (fs, fs*1.1), r"\useasboundingbox (0,18) rectangle (247,-204);"]
    for j, t in enumerate(H.LAB):
        L.append(r"\node[anchor=south,inner sep=0] at (%.2f,0.5) {\includegraphics[height=%.2fpt]{logos/png/%s.png}};" % (X(j)+cw/2, isz*1.1, T.ICON[t]))
    for j, txt in ((7, r"Other\\[-1.6pt]six"), (8, r"AI\\[-1.6pt]Company")):
        L.append(r"\node[anchor=south,inner sep=0,align=center,text height=0pt,text depth=0pt] at (%.2f,1.4) {\shortstack{%s}};" % (X(j)+cw/2, txt))
    outlines = []
    for i, (f, disp, own) in enumerate(H.ROWS):
        y = -i*ch - ch; row = V[f]; big = min(H.LAB, key=lambda t: row[t])
        L.append(r"\node[anchor=east,inner sep=0] at (%.2f,%.2f) {%s};" % (lw-13.0, y+ch/2, disp))
        L.append(r"\node[inner sep=0] at (%.2f,%.2f) {\includegraphics[height=9.5pt]{logos/png/%s.png}};" % (lw-6.5, y+ch/2, T.ICON[own]))
        for j, t in enumerate(H.LAB + ["six", "generic"]):
            x = X(j); v = 0.0 if t == "six" else row[t]
            if t == "six": pass
            else:
                c = fill(v)
                L.append(r"\fill[color={rgb,255:red,%d;green,%d;blue,%d}] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (*c, x, y, x+cw, y+ch))
            txt = "%.1f" % R[f][t]
            if t == big: txt = r"\textbf{%s}" % txt      # most negative developer label in the row
            L.append(r"\node at (%.2f,%.2f) {%s};" % (x+cw/2, y+ch/2, txt))
            if t == own: outlines.append(r"\draw[line width=0.8pt] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (x, y, x+cw, y+ch))
    n = len(H.ROWS)
    n_ = len(H.ROWS)                                               # light-grey grid around every cell (two blocks: developers | Other six + AI Company)
    for (c0, c1) in ((0, 7), (7, 9)):
        xa, xb = X(c0), X(c1-1)+cw
        for k in range(0, n_+1): L.append(r"\draw[gray!45,line width=0.4pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (xa, -k*ch, xb, -k*ch))
        for j in range(c0, c1+1):
            xx = X(j) if j < c1 else X(c1-1)+cw
            L.append(r"\draw[gray!45,line width=0.4pt] (%.2f,0) -- (%.2f,%.2f);" % (xx, xx, -n_*ch))
    L += outlines
    # legend: colour bar (difference from Other six, pp) centered under the entire figure [0, 243.0]
    yb = -n*ch - 10; bw = 100.0; gap_cb = 4.0
    xs = 108.0
    for k in range(60):
        v = -cap + 2*cap*(k+0.5)/60; c = fill(v)
        L.append(r"\fill[color={rgb,255:red,%d;green,%d;blue,%d}] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (*c, xs+bw*k/60, yb, xs+bw*(k+1)/60, yb-4.5))
    for tick in (-12, -6, 0, 6, 12):
        xt = xs + bw*(tick+cap)/(2*cap)
        L.append(r"\draw[line width=0.3pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (xt, yb-4.5, xt, yb-6))
        L.append(r"\node[anchor=north,inner sep=0.4pt] at (%.2f,%.2f) {%s};" % (xt, yb-6, ("%+d" % tick).replace("-", "$-$").replace("+", "$+$") if tick else "0"))
    L.append(r"\node[anchor=east,inner sep=0] at (%.2f,%.2f) {From baseline (Other six, pp)};" % (xs-gap_cb, yb-2.25))
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)

doc = r"""\documentclass{article}
\usepackage{times}\usepackage{graphicx}\usepackage{tikz}
\usepackage[active,tightpage]{preview}\PreviewBorder=0pt\PreviewEnvironment{tikzpicture}
\pagestyle{empty}\begin{document}
%s
\end{document}
""" % tikz()
open("fig_heatmap.tex", "w").write(doc)
subprocess.run(["pdflatex", "-interaction=nonstopmode", "fig_heatmap.tex"], capture_output=True)
print("ok")
