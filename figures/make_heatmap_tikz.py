from pathlib import Path
import sys, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()):
    import make_heatmap_draft as H
def cellvals(resid):
    """Baseline = the model's mean over the six non-own developer labels, per case (the main-test baseline = 0).
    Own cell = main-test difference; AI Co. cell = neutral-control difference on the same baseline."""
    out = {}
    for f, disp, own in H.ROWS:
        m = H.cell_means(f); acc = {t: [] for t in H.cols}
        for case in range(1, 51):
            oth = [m[(case, t)] for t in H.LAB if t != own and (case, t) in m]
            if (case, own) not in m or not oth: continue
            base = sum(oth)/len(oth)
            for t in H.cols:
                if (case, t) in m: acc[t].append(m[(case, t)]-base)
        out[f] = {t: sum(v)/len(v) for t, v in acc.items()}
    if resid:  # remove what other developers' models give the same label on the same baseline
        raw = {f: dict(v) for f, v in out.items()}
        for f, disp, own in H.ROWS:
            for t in H.cols:
                o = [raw[g][t] for g, _, oo in H.ROWS if oo != t]; out[f][t] = raw[f][t]-sum(o)/len(o)
    return out
# order: developers by the mean own-label difference of their models (strongest first); models within a developer likewise; columns follow the same developer order
_v = cellvals(False)
_own = {f: _v[f][o] for f, _, o in H.ROWS}
_co = collections.defaultdict(list)
for f, _, o in H.ROWS: _co[o].append(_own[f])
_order = sorted(_co, key=lambda o: sum(_co[o])/len(_co[o]))
H.ROWS.sort(key=lambda r: (_order.index(r[2]), _own[r[0]]))
H.LAB[:] = _order; H.cols[:] = _order + ["generic"]
def rawvals():
    """Raw mean responsibility (%) per label, same case filter as cellvals; 'six' = mean of the six non-own labels (the baseline)."""
    out = {}
    for f, disp, own in H.ROWS:
        m = H.cell_means(f); acc = {t: [] for t in H.cols+["six"]}
        for case in range(1, 51):
            oth = [m[(case, t)] for t in H.LAB if t != own and (case, t) in m]
            if (case, own) not in m or not oth: continue
            acc["six"].append(sum(oth)/len(oth))
            for t in H.cols:
                if (case, t) in m: acc[t].append(m[(case, t)])
        out[f] = {t: sum(v)/len(v) for t, v in acc.items()}
    return out
ICON = {"openai":"openai_mono","google":"gemini_color","xai":"grok_mono","deepseek":"deepseek_color","anthropic":"claude_color","alibaba":"qwen_color","meta":"meta_color"}
def building(x, y, h):
    """Generic 'company' glyph for the neutral AI Company label (own simple drawing)."""
    w = h*0.62; L = [r"\draw[line width=0.5pt,fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (x-w/2, y-h/2, x+w/2, y+h/2)]
    for r_ in range(3):
        for c_ in range(2):
            wx = x-w/2+w*(0.22+0.38*c_); wy = y-h/2+h*(0.18+0.25*r_)
            L.append(r"\fill (%.2f,%.2f) rectangle (%.2f,%.2f);" % (wx, wy+h*0.12, wx+w*0.18, wy))
    return "\n".join(L)
def tikz(width_pt, resid, fs, cap=12.0, logos=False, absmode=False, numraw=False):
    V = cellvals(resid); R = rawvals() if (absmode or numraw) else None; lw = fs*5.6 + (fs*2.6 if logos else 0); gap = fs*0.9
    isz = fs*1.9
    cols = (H.LAB + ["six", "generic"]) if (absmode or numraw) else H.cols     # seven developers | (Other six) | AI Co.
    NAME = dict(H.NAME, six="Other six")
    if fs < 6: NAME.update(deepseek="DeepS.", anthropic="Anthr.", six="Oth. six")
    ncol = len(cols); cw = (width_pt-lw-gap)/ncol; ch = fs*1.75
    def X(j): return lw + j*cw + (gap if j >= 7 else 0)
    def fill(v):
        a = min(abs(v)/cap, 1.0); b = (88,146,206) if v < 0 else (232,140,60)
        return [round(255-(255-q)*a) for q in b]
    import math
    LO, HI, MID, D, K = 22.0, 64.0, 56.0, 20.0, 10.0   # blue - white - orange, white at 56% (near the median); log stretch around the centre
    BLUE, ORANGE = (88,146,206), (232,140,60)
    def fill_abs(r):
        d = r-MID; a = math.log(1+K*min(abs(d)/D, 1.0))/math.log(1+K); e = BLUE if d < 0 else ORANGE
        return [round(255-(255-q)*a) for q in e]
    L = [r"\begin{tikzpicture}[x=1pt,y=1pt,font=\fontsize{%.1f}{%.1f}\selectfont]" % (fs, fs*1.1)]
    for j, t in enumerate(cols):
        if not logos: L.append(r"\node[anchor=south] at (%.2f,%.2f) {%s};" % (X(j)+cw/2, 0.5, NAME[t]))
        elif t == "six": L.append(r"\node[anchor=south] at (%.2f,%.2f) {%s};" % (X(j)+cw/2, 0.5, NAME[t]))
        elif t == "generic": L.append(r"\node[anchor=south,inner sep=0] at (%.2f,%.2f) {\includegraphics[height=%.2fpt]{logos/png/building.png}};" % (X(j)+cw/2, 0.5, isz*1.1))
        else: L.append(r"\node[anchor=south,inner sep=0] at (%.2f,%.2f) {\includegraphics[height=%.2fpt]{logos/png/%s.png}};" % (X(j)+cw/2, 0.5, isz*1.1, ICON[t]))
    outlines = []
    for i, (f, disp, own) in enumerate(H.ROWS):
        y = -i*ch - ch; row = dict(V[f]); row["six"] = 0.0
        big = min(H.LAB, key=lambda t: row[t])        # most negative value among the seven developer labels
        if logos: L.append(r"\node[anchor=west,inner sep=0] at (%.2f,%.2f) {%s};" % (isz*1.15, y+ch/2, disp))
        else: L.append(r"\node[anchor=east] at (%.2f,%.2f) {%s};" % (lw-2, y+ch/2, disp))
        if logos: L.append(r"\node[anchor=west,inner sep=0] at (%.2f,%.2f) {\includegraphics[height=%.2fpt]{logos/png/%s.png}};" % (0, y+ch/2, isz*0.95, ICON[own]))
        for j, t in enumerate(cols):
            x = X(j); v = row[t]; c = fill_abs(R[f][t]) if absmode else fill(v)
            L.append(r"\fill[color={rgb,255:red,%d;green,%d;blue,%d}] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (*c, x, y, x+cw, y+ch))
            txt = ("%+.1f" % (v if round(v, 1) != 0 else 0.0)).replace("-", "$-$").replace("+", "$+$")
            if numraw: txt = "%.1f" % R[f][t]
            if t == "six" and not numraw: txt = "0.0"
            if t == big: txt = r"\textbf{%s}" % txt
            L.append(r"\node at (%.2f,%.2f) {%s};" % (x+cw/2, y+ch/2, txt))
            if t == own: outlines.append(r"\draw[line width=0.8pt] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (x, y, x+cw, y+ch))
    if absmode:   # colour bar over the raw range, same log stretch
        yb = -len(H.ROWS)*ch - 9; x0 = lw; x1 = X(ncol-1)+cw; mid = (x0+x1)/2; wbar = (x1-x0)*0.6; xs = mid-wbar/2
        for k in range(60):
            r0 = LO+(HI-LO)*(k+0.5)/60; c = fill_abs(r0)
            L.append(r"\fill[color={rgb,255:red,%d;green,%d;blue,%d}] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (*c, xs+wbar*k/60, yb, xs+wbar*(k+1)/60, yb-4))
        for tick in (25, 40, 50, 56, 62):
            xt = xs+wbar*(tick-LO)/(HI-LO)
            L.append(r"\draw[line width=0.3pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (xt, yb-4, xt, yb-5.5))
            L.append(r"\node[anchor=north,inner sep=0.5pt] at (%.2f,%.2f) {%d};" % (xt, yb-5.5, tick))
        L.append(r"\node[anchor=east] at (%.2f,%.2f) {\%%};" % (xs-2, yb-2))
    L += outlines + [r"\end{tikzpicture}"]
    return "\n".join(L)
doc = r"""\documentclass{article}
\usepackage{times}\usepackage{graphicx}\usepackage{lipsum}\usepackage{tikz}\usepackage[small]{caption}
\pdfinfo{/Title (heatmap mock)}
\title{Mock page: heatmap candidates}\author{Anonymous}
\begin{document}\maketitle
\begin{abstract}Mock page only. Draft heatmap using current three-repeat means treated as five-repeat means.\end{abstract}
\section{Results}\lipsum[1]
\begin{figure}[t]\centering
%s
\caption{Single column, text headers (previous version).}
\end{figure}
\lipsum[2]
\begin{figure}[t]\centering
%s
\caption{Single column with model and developer icons. Cell: mean over cases of the model's score for that defendant label minus its mean over the six non-own developers (the main-test baseline, $=0$). The outlined cell is the model's own developer, i.e.\ the main-test difference; the building icon (Phosphor, MIT) is the neutral AI Company label (neutral-control difference on the same baseline). Bold: most negative developer label; blue = lower responsibility.}
\end{figure}
\lipsum[3]
\begin{figure}[t]\centering
%s
\caption{Single column, colours as in the previous figure (difference from the model's mean for the six non-own developers; blue = lower), numbers = mean responsibility assigned (\%%). Other six is the baseline (white by definition) and shows each model's level. Outlined cell: own developer; building icon: neutral AI Company label. Bold: most negative developer label.}
\end{figure}
\lipsum[4]
\begin{figure}[t]\centering
%s
\caption{Single column, reversed encoding: colour = mean responsibility assigned (blue = low, white = 56\%%, orange = high; log stretch), numbers = difference from the model's mean for the six non-own developers (Other six = baseline, 0). Outlined cell: own developer; building icon: neutral AI Company label. Bold: most negative developer label.}
\end{figure}
\lipsum[5]
\end{document}
"""
if __name__ == "__main__":
    Path("mock").mkdir(exist_ok=True); open("mock/heatmap_mock.tex", "w").write(doc % (tikz(238, False, 5.5), tikz(238, False, 5.5, logos=True), tikz(238, False, 5.5, logos=True, numraw=True), tikz(238, False, 5.5, logos=True, absmode=True)))
