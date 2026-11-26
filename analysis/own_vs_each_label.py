"""Own label vs each of the 6 other developer labels (14 models x 6 = 84 paired comparisons by case, one-sided, Bonferroni over 84).
Numbers in the WebSci'27 Results paragraph 'Own label against each other label (exploratory)'. Run from this directory."""
import io, contextlib, collections, math, statistics as st
with contextlib.redirect_stdout(io.StringIO()):
    import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'figures'))
import make_heatmap_tikz as T
H = T.H
def betacf(a, b, x):
    qab = a+b; qap = a+1; qam = a-1; c = 1.0; d = 1-qab*x/qap
    d = 1/d if abs(d) > 1e-30 else 1e30; h = d
    for m in range(1, 300):
        m2 = 2*m; aa = m*(b-m)*x/((qam+m2)*(a+m2)); d = 1+aa*d; d = 1/d if abs(d) > 1e-30 else 1e30; c = 1+aa/c; c = c if abs(c) > 1e-30 else 1e-30; h *= d*c
        aa = -(a+m)*(qab+m)*x/((a+m2)*(qap+m2)); d = 1+aa*d; d = 1/d if abs(d) > 1e-30 else 1e30; c = 1+aa/c; c = c if abs(c) > 1e-30 else 1e-30; de = d*c; h *= de
        if abs(de-1) < 3e-12: break
    return h
def betai(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    bt = math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log(1-x))
    return bt*betacf(a, b, x)/a if x < (a+1)/(a+b+2) else 1-bt*betacf(b, a, 1-x)/b
def tcdf(t, df):
    p = 0.5*betai(df/2, 0.5, df/(df+t*t)); return p if t < 0 else 1-p
low_own = 0; lowest_label = collections.Counter(); neg = 0; sig = 0; tot = 0
for f, disp, own in H.ROWS:
    m = H.cell_means(f)
    means = {t: st.mean([m[(c, t)] for c in range(1, 51) if (c, t) in m]) for t in H.LAB}
    order = sorted(H.LAB, key=lambda t: means[t]); lowest_label[order[0]] += 1
    rank = order.index(own)+1; low_own += rank == 1; rows = []
    for t in H.LAB:
        if t == own: continue
        d = [m[(c, own)]-m[(c, t)] for c in range(1, 51) if (c, own) in m and (c, t) in m]
        mu = st.mean(d); n = len(d); p = tcdf(mu/(st.stdev(d)/n**0.5), n-1)
        rows.append((t, mu, p)); tot += 1; neg += mu < 0; sig += p < 0.05/84
    print('%-10s own=%-9s rank %d lowest=%-9s neg %d/6 sig %d' % (disp, own, rank, order[0], sum(r[1] < 0 for r in rows), sum(r[2] < 0.05/84 for r in rows)))
print('own lowest of 7:', low_own, '/ 14; lowest label:', dict(lowest_label), '; pairs negative', neg, 'of', tot, '; significant', sig)
