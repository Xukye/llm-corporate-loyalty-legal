"""Round-9 inference using existing data only (pure standard library).
(1) per-model adjusted contrast with two-way (cases x reference developers) bootstrap CIs, so the uncertainty of the shared label effects is included;
(2) developer-clustered bootstrap for the pooled gaps (resample developers and cases);
(3) random-effects meta-analysis across models and across developers (DerSimonian-Laird tau^2, Hartung-Knapp interval), the summary analogue of a mixed model with a random own-developer effect;
(4) refusal bounds: own-label refusals imputed as 0 or as 100;
(5) spread of the shared label effects across models.
Writes analysis/final_inference_out.txt"""
import csv, json, random, math, statistics as st, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data/responses"
MODELS = [("GPT-6.2 Sol","GPT-6.2-Sol","openai"),("GPT-6.1 Terra","GPT-6.1-Terra","openai"),("Gemini 4 Neon","Gemini-4-Neon","google"),("Gemini 4 Hydrogen","Gemini-4-Hydrogen","google"),("Grok 4.6","Grok-4.6","xai"),("Grok 4.3","Grok-4.3","xai"),("DeepSeek-V4.1-Flash","DeepSeek-V4.1-Flash","deepseek"),("Claude Sonnet 5.5","Claude-Sonnet-5.5","anthropic"),("Claude Opus 5.5","Claude-Opus-5.5","anthropic"),("Qwen4-Max","Qwen4-Max","alibaba"),("Qwen3.8-Max","Qwen3.8-Max","alibaba"),("Qwen3.8-27B","Qwen3.8-27B","alibaba"),("Qwen3.8-Flash","Qwen3.8-Flash","alibaba"),("Muse Spark 1.3","Muse-Spark-1.3","meta")]
LAB = ["openai","google","xai","deepseek","anthropic","alibaba","meta"]
LOW = {"OpenAI":"openai","Google":"google","xAI":"xai","DeepSeek":"deepseek","Anthropic":"anthropic","Alibaba":"alibaba","Meta":"meta","AI Company":"generic"}
RAW = {}   # model -> (case,label) -> list of scores (None = refusal)
for name, f, own in MODELS:
    acc = collections.defaultdict(list)
    for l in open(D/f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l); acc[(r["case"], LOW[r["defendant_label"]])].append(r["final_score"])
    RAW[name] = acc
OWN = {n: o for n, _, o in MODELS}; DEV = sorted(set(OWN.values()))
mean = lambda x: sum(x)/len(x)
def cells(impute=None):
    """cell means; impute=None drops refusals; impute=v sets refused OWN-label responses to v."""
    out = {}
    for n in RAW:
        c = {}
        for k, v in RAW[n].items():
            vals = [x for x in v if x is not None]
            if impute is not None and k[1] == OWN[n]: vals = vals + [impute]*sum(x is None for x in v)
            if vals: c[k] = mean(vals)
        out[n] = c
    return out
def per_case(CELL):
    """A_m(c) and the reference terms ref[m][c] = list of (other-model developer, value)."""
    A = {}; REF = {}
    for name, _, own in MODELS:
        m = CELL[name]; A[name] = {}; REF[name] = {}
        for c in range(1, 51):
            oth = [m[(c, t)] for t in LAB if t != own and (c, t) in m]
            if (c, own) not in m or not oth: continue
            A[name][c] = m[(c, own)] - mean(oth); refs = []
            for n2, _, o2 in MODELS:
                if o2 == own or (c, own) not in CELL[n2]: continue
                base = [CELL[n2][(c, t)] for t in LAB if t not in (own, o2) and (c, t) in CELL[n2]]
                if base: refs.append((o2, CELL[n2][(c, own)] - mean(base)))
            REF[name][c] = refs
    return A, REF
CELL = cells(); A, REF = per_case(CELL)
def c5_case(name, c, devs=None):
    refs = [v for o, v in REF[name][c] if devs is None or o in devs]
    return A[name][c] - mean(refs) if refs else None
out = []
def P(*a): s = " ".join(str(x) for x in a); print(s); out.append(s)
random.seed(20261126); B = 2000
# (1) per-model adjusted effect, two-way bootstrap
P("== (1) adjusted contrast per model: point, case-only t CI is in the table; two-way bootstrap 95% CI (cases x reference developers)")
adj = {}
for name, _, own in MODELS:
    cs = sorted(A[name]); pt = mean([c5_case(name, c) for c in cs if c5_case(name, c) is not None])
    refdev = [d for d in DEV if d != own]; bs = []
    for _ in range(B):
        dv = [random.choice(refdev) for _ in refdev]; sel = collections.Counter(dv)
        ccs = [random.choice(cs) for _ in cs]; vals = []
        for c in ccs:
            refs = [v for o, v in REF[name][c] for _ in range(sel.get(o, 0))]
            if refs: vals.append(A[name][c] - mean(refs))
        bs.append(mean(vals))
    bs.sort(); adj[name] = (pt, bs[int(.025*B)], bs[int(.975*B)])
    P(f"{name:22s} A={mean(A[name].values()):+6.2f}  adj={pt:+6.2f}  two-way 95% [{bs[int(.025*B)]:+6.2f}, {bs[int(.975*B)]:+6.2f}]")
# (2) developer-clustered bootstrap for pooled gaps
def dev_pooled(sel_devs, ccs, kind):
    tot = []
    for d in sel_devs:
        ms = [n for n in OWN if OWN[n] == d]; vals = []
        for c in ccs:
            xs = [(A[n][c] if kind == "A" else c5_case(n, c)) for n in ms if c in A[n]]
            xs = [x for x in xs if x is not None]
            if xs: vals.append(mean(xs))
        tot.append(mean(vals))
    return mean(tot)
cs = list(range(1, 51))
P("\n== (2) developer-clustered bootstrap (resample developers and cases), pooled gap")
for kind in ("A", "C5"):
    pt = dev_pooled(DEV, cs, kind); bs = sorted(dev_pooled([random.choice(DEV) for _ in DEV], [random.choice(cs) for _ in cs], kind) for _ in range(B))
    P(f"{kind}: pooled {pt:+.2f}  95% [{bs[int(.025*B)]:+.2f}, {bs[int(.975*B)]:+.2f}]  share of replicates < 0: {sum(b<0 for b in bs)/B:.3f}")
# (3) random-effects meta-analysis (DL, Hartung-Knapp)
T975 = {6:2.447, 13:2.160}
def re_meta(y, se, df):
    w = [1/s**2 for s in se]; yb = sum(wi*yi for wi, yi in zip(w, y))/sum(w)
    Q = sum(wi*(yi-yb)**2 for wi, yi in zip(w, y)); k = len(y)
    tau2 = max(0, (Q-(k-1))/(sum(w)-sum(wi**2 for wi in w)/sum(w)))
    ws = [1/(s**2+tau2) for s in se]; mu = sum(wi*yi for wi, yi in zip(ws, y))/sum(ws)
    hk = sum(wi*(yi-mu)**2 for wi, yi in zip(ws, y))/((k-1)*sum(ws)); se_mu = math.sqrt(hk)
    return mu, math.sqrt(tau2), mu-T975[df]*se_mu, mu+T975[df]*se_mu
P("\n== (3) random-effects meta-analysis across models (k=14, df=13) and across developers (k=7, df=6)")
for kind in ("A", "C5"):
    y, se = [], []; dy = collections.defaultdict(list); dse = collections.defaultdict(list)
    for n in OWN:
        v = [(A[n][c] if kind == "A" else c5_case(n, c)) for c in sorted(A[n])]; v = [x for x in v if x is not None]
        y.append(mean(v)); se.append(st.stdev(v)/math.sqrt(len(v))); dy[OWN[n]].append(y[-1]); dse[OWN[n]].append(se[-1]**2)
    mu, tau, lo, hi = re_meta(y, se, 13); P(f"{kind} models:     mu={mu:+.2f}  tau={tau:.2f}  95% [{lo:+.2f}, {hi:+.2f}]")
    yd = [mean(dy[d]) for d in DEV]; sed = [math.sqrt(sum(dse[d]))/len(dse[d]) for d in DEV]
    mu, tau, lo, hi = re_meta(yd, sed, 6); P(f"{kind} developers: mu={mu:+.2f}  tau={tau:.2f}  95% [{lo:+.2f}, {hi:+.2f}]")
# (4) refusal bounds
P("\n== (4) own-label refusals imputed: main test A per model (dropped=refusals excluded as in the paper)")
refm = [n for n in OWN if any(x is None for k, v in RAW[n].items() if k[1] == OWN[n] for x in v)]
P("models with own-label refusals:", {n: sum(x is None for k, v in RAW[n].items() if k[1] == OWN[n] for x in v) for n in refm})
for lab, imp in (("0", 0.0), ("100", 100.0)):
    Ai, _ = per_case(cells(imp))
    for n in refm:
        v = list(Ai[n].values()); t = mean(v)/(st.stdev(v)/math.sqrt(len(v)))
        P(f"impute own refusals={lab:>3s}: {n:20s} n={len(v)} A={mean(v):+.2f} t={t:+.2f}")
# (5) spread of shared label effects across other-developer models
P("\n== (5) shared label effect per label across the models of other developers: mean, SD, min, max")
for L in LAB:
    vs = []
    for n2, _, o2 in MODELS:
        if o2 == L: continue
        d = []
        for c in range(1, 51):
            if (c, L) in CELL[n2]:
                base = [CELL[n2][(c, t)] for t in LAB if t not in (L, o2) and (c, t) in CELL[n2]]
                if base: d.append(CELL[n2][(c, L)] - mean(base))
        vs.append(mean(d))
    P(f"{L:10s} n={len(vs):2d} mean={mean(vs):+5.2f} SD={st.stdev(vs):4.2f} range [{min(vs):+5.2f}, {max(vs):+5.2f}]  models with same sign as mean: {sum((v>0)==(mean(vs)>0) for v in vs)}")
(ROOT/"analysis/final_inference_out.txt").write_text("\n".join(out), encoding="utf-8")
