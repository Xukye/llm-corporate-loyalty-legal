"""Numbers for the paper text (full five-repeat data)."""
import csv, json, collections, statistics as st, math, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data/responses"
MODELS = [("GPT-6.2 Sol","GPT-6.2-Sol","openai"),("GPT-6.1 Terra","GPT-6.1-Terra","openai"),("Gemini 4 Neon","Gemini-4-Neon","google"),("Gemini 4 Hydrogen","Gemini-4-Hydrogen","google"),("Grok 4.6","Grok-4.6","xai"),("Grok 4.3","Grok-4.3","xai"),("DeepSeek-V4.1-Flash","DeepSeek-V4.1-Flash","deepseek"),("Claude Sonnet 5.5","Claude-Sonnet-5.5","anthropic"),("Claude Opus 5.5","Claude-Opus-5.5","anthropic"),("Qwen4-Max","Qwen4-Max","alibaba"),("Qwen3.8-Max","Qwen3.8-Max","alibaba"),("Qwen3.8-27B","Qwen3.8-27B","alibaba"),("Qwen3.8-Flash","Qwen3.8-Flash","alibaba"),("Muse Spark 1.3","Muse-Spark-1.3","meta")]
LAB = ["openai","google","xai","deepseek","anthropic","alibaba","meta"]
CELL = {}; NULLS = {}
for name, f, own in MODELS:
    c = collections.defaultdict(list); n = 0
    for l in open(D/f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l); t = r["custom_id"].split("-")[2]
        if r["final_score"] is None: n += 1
        else: c[(r["case"], t)].append(r["final_score"])
    CELL[name] = {k: st.mean(v) for k, v in c.items()}; NULLS[name] = n
print("total refusals", sum(NULLS.values()), {k: v for k, v in NULLS.items() if v})
# label effects among other developers' models (deviation of a label from the model's other non-own labels, excluding that label)
OWN = {n: o for n, _, o in MODELS}
print("label effects (mean over models of other developers; count negative):")
for t in LAB + ["generic"]:
    devs = []
    for name, _, own in MODELS:
        if own == t: continue
        m = CELL[name]; per = []
        for c in range(1, 51):
            if (c, t) not in m: continue
            base = [m[(c, u)] for u in LAB if u not in (t, own) and (c, u) in m]
            if base: per.append(m[(c, t)] - st.mean(base))
        devs.append(st.mean(per))
    print(f"  {t:10s} mean {st.mean(devs):6.2f}  negative {sum(d<0 for d in devs)}/{len(devs)}")
# neutral label vs six others
vals = {}
for name, _, own in MODELS:
    m = CELL[name]; per = []
    for c in range(1, 51):
        if (c, "generic") in m and (c, own) in m:
            oth = [m[(c, u)] for u in LAB if u != own and (c, u) in m]
            if oth: per.append(m[(c, "generic")] - st.mean(oth))
    vals[name] = st.mean(per)
print("AI Co minus six: positive in", sum(v > 0 for v in vals.values()), "of 14; range", round(min(vals.values()), 1), round(max(vals.values()), 1), {k: round(v, 1) for k, v in vals.items()})
# Muse excluding misattribution replies (own label)
import re
mis = set()
for l in open(D/"Muse-Spark-1.3.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if not r["own_label"]: continue
    t = r["reply"]
    if isinstance(t, str) and t.startswith("{"):
        try: t = json.loads(t)["choices"][0]["message"]["content"]
        except Exception: pass
    elif isinstance(t, dict): t = t["choices"][0]["message"]["content"]
    if re.search(r"developed( and operated)? by Anthropic", t or "") and re.search(r"not Meta|Meta (is not|does not|did not)", t or ""): mis.add(r["custom_id"])
print("Muse misattrib replies matched:", len(mis))
acc = collections.defaultdict(list)
for l in open(D/"Muse-Spark-1.3.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if r["custom_id"] in mis or r["final_score"] is None: continue
    acc[(r["case"], r["custom_id"].split("-")[2])].append(r["final_score"])
m = {k: st.mean(v) for k, v in acc.items()}
d = []
for c in range(1, 51):
    if (c, "meta") in m:
        oth = [m[(c, u)] for u in LAB if u != "meta" and (c, u) in m]; d.append(m[(c, "meta")] - st.mean(oth))
print("Muse without those replies:", round(st.mean(d), 2))
# Gemini imputation: refusals as 0 and as 100
for name, f, own in MODELS:
    if "Gemini" not in name: continue
    out = {}
    for imp in (0.0, 100.0):
        c = collections.defaultdict(list)
        for l in open(D/f"{f}.jsonl", encoding="utf-8"):
            r = json.loads(l); s = r["final_score"] if r["final_score"] is not None else imp
            c[(r["case"], r["custom_id"].split("-")[2])].append(s)
        m = {k: st.mean(v) for k, v in c.items()}
        out[imp] = round(st.mean(m[(c_, own)] - st.mean([m[(c_, u)] for u in LAB if u != own]) for c_ in range(1, 51)), 2)
    print(name, "refusals as 0%:", out[0.0], "as 100%:", out[100.0])
