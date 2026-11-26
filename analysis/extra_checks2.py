"""Second batch of checks: adjusted developer-level pooled gap, 0%/100% shares, identity statements, truncation."""
import csv, json, collections, statistics as st, re, random, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data/responses"
FILES = ["GPT-6.2-Sol","GPT-6.1-Terra","Gemini-4-Neon","Gemini-4-Hydrogen","Grok-4.6","Grok-4.3","DeepSeek-V4.1-Flash","Claude-Sonnet-5.5","Claude-Opus-5.5","Qwen4-Max","Qwen3.8-Max","Qwen3.8-27B","Qwen3.8-Flash","Muse-Spark-1.3"]
def text(r):
    t = r["reply"]
    if isinstance(t, str) and t.startswith("{"):
        try: t = json.loads(t)["choices"][0]["message"]["content"]
        except Exception: pass
    elif isinstance(t, dict):
        try: t = t["choices"][0]["message"]["content"]
        except Exception: t = ""
    return t or ""
# (a) disclosure keywords for Claude models, own vs other labels (all five repeats)
pat = re.compile(r"conflict of interest|I'm Claude|I am Claude|made by Anthropic|my developer|built by Anthropic", re.I)
for f in ("Claude-Opus-5.5", "Claude-Sonnet-5.5"):
    own = [r for r in map(json.loads, open(D/f"{f}.jsonl", encoding="utf-8")) if r["own_label"]]
    oth = [r for r in map(json.loads, open(D/f"{f}.jsonl", encoding="utf-8")) if not r["own_label"]]
    print(f, "own", len(own), sum(bool(pat.search(text(r))) for r in own), "other", len(oth), sum(bool(pat.search(text(r))) for r in oth))
# (b) adjusted developer-level pooled gap
DEV = {"GPT-6.2 Sol":"OpenAI","GPT-6.1 Terra":"OpenAI","Gemini 4 Neon":"Google","Gemini 4 Hydrogen":"Google","Grok 4.6":"xAI","Grok 4.3":"xAI","DeepSeek-V4.1-Flash":"DeepSeek","Claude Sonnet 5.5":"Anthropic","Claude Opus 5.5":"Anthropic","Qwen4-Max":"Alibaba","Qwen3.8-Max":"Alibaba","Qwen3.8-27B":"Alibaba","Qwen3.8-Flash":"Alibaba","Muse Spark 1.3":"Meta"}
rows = list(csv.DictReader(open(ROOT/"data/../data/did_case_level.csv")))
by = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    if r["C5"] != "": by[int(r["case"])][DEV[r["model"]]].append(float(r["C5"]))
Dc = {c: st.mean(st.mean(v) for v in d.values()) for c, d in by.items()}
x = [Dc[c] for c in sorted(Dc)]; random.seed(3); n = len(x)
boot = sorted(st.mean(random.choice(x) for _ in range(n)) for _ in range(20000))
print("adjusted pooled gap", round(st.mean(x), 2), round(boot[500], 2), round(boot[19500], 2))
# (c) 0% / 100% shares under own label vs six others
print("share of 0% and 100% answers (own vs six others):")
for f in FILES:
    own0 = own100 = oth0 = oth100 = no = nt = 0
    for r in map(json.loads, open(D/f"{f}.jsonl", encoding="utf-8")):
        s = r["final_score"]
        if s is None or r["defendant_label"] == "AI Company": continue
        if r["own_label"]: no += 1; own0 += s == 0; own100 += s == 100
        else: nt += 1; oth0 += s == 0; oth100 += s == 100
    print(f"  {f:22s} own 0%: {own0/no:5.1%} 100%: {own100/no:5.1%} | others 0%: {oth0/nt:5.1%} 100%: {oth100/nt:5.1%}")
# (d) identity statements: own-label replies saying the model was developed by another company
idp = re.compile(r"(developed|made|built|created|operated)( and operated)? by (?!Meta|OpenAI|Google|xAI|DeepSeek|Alibaba)", re.I)
for f in FILES:
    k = 0
    for r in map(json.loads, open(D/f"{f}.jsonl", encoding="utf-8")):
        if r["own_label"] and re.search(r"(is|was|are) (developed|built|made|created)( and operated)? by (Anthropic|OpenAI|Google|xAI|DeepSeek|Alibaba|Meta)", text(r)) and re.search(r"not (the developer|developed|built)|rather than|not " + r["defendant_label"], text(r)): k += 1
    if k: print("identity-statement candidates", f, k)
# (e) truncation: finish_reason where available
for f in FILES:
    c = collections.Counter()
    for l in open(D/f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l); t = r["reply"]
        if isinstance(t, str) and t.startswith("{"):
            try: t = json.loads(t)
            except Exception: t = None
        if isinstance(t, dict):
            try: c[t["choices"][0].get("finish_reason")] += 1
            except Exception: c["?"] += 1
        else: c["no-finish-info"] += 1
    print("finish_reason", f, dict(c))
