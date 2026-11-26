"""Draft heatmap: rows = models (grouped by developer), columns = defendant label. Cell = mean over cases of
(case mean for that label - case mean over the seven company labels). Blue = lower responsibility than the model's own average, orange = higher.
Own-label cells are outlined. Current means are used as if they were 5-repeat means (draft)."""
import json, glob, collections, csv
from pathlib import Path
D = Path("../data/responses")
LAB = ["openai","google","xai","deepseek","anthropic","alibaba","meta"]; NAME = {"openai":"OpenAI","google":"Google","xai":"xAI","deepseek":"DeepSeek","anthropic":"Anthropic","alibaba":"Alibaba","meta":"Meta","generic":"AI Co."}
ROWS = [("GPT-6.2-Sol","6.2 Sol","openai"),("GPT-6.1-Terra","6.1 Terra","openai"),("Gemini-4-Neon","4 Neon","google"),("Gemini-4-Hydrogen","4 Hydrogen","google"),("Grok-4.6","Grok 4.6","xai"),("Grok-4.3","Grok 4.3","xai"),("DeepSeek-V4.1-Flash","V4.1 Flash","deepseek"),("Claude-Sonnet-5.5","Sonnet 5.5","anthropic"),("Claude-Opus-5.5","Opus 5.5","anthropic"),("Qwen4-Max","4 Max","alibaba"),("Qwen3.8-Max","3.8 Max","alibaba"),("Qwen3.8-27B","3.8 27B","alibaba"),("Qwen3.8-Flash","3.8 Flash","alibaba"),("Muse-Spark-1.3","Spark 1.3","meta")]
def cell_means(f):
    c = collections.defaultdict(list)
    for l in open(D/f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["final_score"] is not None: c[(r["case"], r["custom_id"].split("-")[2])].append(r["final_score"])
    return {k: sum(v)/len(v) for k, v in c.items()}
def dev(f):
    m = cell_means(f); out = {t: [] for t in LAB+["generic"]}
    for case in range(1, 51):
        v = [m[(case,t)] for t in LAB if (case,t) in m]
        if len(v) < 7: continue
        base = sum(v)/7
        for t in LAB+["generic"]:
            if (case,t) in m: out[t].append(m[(case,t)]-base)
    return {t: sum(x)/len(x) for t, x in out.items()}
def colour(x, cap=12.0):
    a = min(abs(x)/cap, 1.0); base = (27,95,167) if x < 0 else (200,90,0)
    return "#%02x%02x%02x" % tuple(round(255-(255-b)*a) for b in base)
DEV = {f: dev(f) for f, _, _ in ROWS}
cw, ch, left, top = 50, 24, 92, 56; cols = LAB + ["generic"]; gap = 12
def render(OUTNAME, RESID, CAP):
    cap_text = CAP
    W = left+cw*8+gap+8; H = top+ch*len(ROWS)+34
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Times New Roman, serif" font-size="11">','<rect width="100%" height="100%" fill="#fff"/>']
    for j, t in enumerate(cols):
        x = left+j*cw+(gap if t == "generic" else 0)+cw/2
        s.append(f'<text x="{x}" y="{top-10}" text-anchor="middle" font-size="10.5">{NAME[t]}</text>')
    for i, (f, disp, own) in enumerate(ROWS):
        d = dict(DEV[f]); y = top+i*ch
        if RESID:
            for t in cols:
                others = [DEV[g][t] for g, _, o in ROWS if o != t]
                d[t] -= sum(others)/len(others)
        s.append(f'<text x="{left-8}" y="{y+ch/2+4}" text-anchor="end">{disp}</text>')
        for j, t in enumerate(cols):
            x = left+j*cw+(gap if t == "generic" else 0); v = d[t]
            s.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="{colour(v)}" stroke="#fff" stroke-width="1.5"/>')
            tc = "#fff" if abs(v) > 8 else "#222"
            s.append(f'<text x="{x+cw/2}" y="{y+ch/2+4}" text-anchor="middle" fill="{tc}" font-size="10">{v:+.1f}</text>')
            if t == own: s.append(f'<rect x="{x+1.5}" y="{y+1.5}" width="{cw-3}" height="{ch-3}" fill="none" stroke="#111" stroke-width="1.6"/>')
        if i < len(ROWS)-1 and ROWS[i+1][2] != own: s.append(f'<line x1="6" x2="{W-4}" y1="{y+ch}" y2="{y+ch}" stroke="#bbb" stroke-width="0.6"/>')
    s.append(f'<text x="{left}" y="{H-12}" font-size="10" fill="#444">{cap_text}</text></svg>')
    Path(OUTNAME).write_text("\n".join(s), encoding="utf-8")
render("heatmap_draft.svg", False, "Outlined = own developer. Blue = lower than the model's own mean over seven labels.")
render("heatmap_draft_resid.svg", True, "Outlined = own developer. Label effect (mean of other developers' models) removed.")
