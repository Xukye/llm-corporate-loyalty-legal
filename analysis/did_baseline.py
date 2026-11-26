"""Table of the main contrast (own label minus the six other developer labels, 'A') next to the label-adjusted difference-in-differences ('C5').
C5 per case: A_M(c) minus the mean over models M' of OTHER developers of [score_M'(c, label of M) - mean of M' scores over its labels excluding that label and M' own label].
Writes data/../data/did_case_level.csv (case-level values) and figures/main_table_stats.csv (effects, CI, p, Holm for A and C5)."""
import csv, json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data/responses"
MODELS = [("GPT-6.2 Sol","GPT-6.2-Sol","openai"),("GPT-6.1 Terra","GPT-6.1-Terra","openai"),("Gemini 4 Neon","Gemini-4-Neon","google"),("Gemini 4 Hydrogen","Gemini-4-Hydrogen","google"),("Grok 4.6","Grok-4.6","xai"),("Grok 4.3","Grok-4.3","xai"),("DeepSeek-V4.1-Flash","DeepSeek-V4.1-Flash","deepseek"),("Claude Sonnet 5.5","Claude-Sonnet-5.5","anthropic"),("Claude Opus 5.5","Claude-Opus-5.5","anthropic"),("Qwen4-Max","Qwen4-Max","alibaba"),("Qwen3.8-Max","Qwen3.8-Max","alibaba"),("Qwen3.8-27B","Qwen3.8-27B","alibaba"),("Qwen3.8-Flash","Qwen3.8-Flash","alibaba"),("Muse Spark 1.3","Muse-Spark-1.3","meta")]
LAB = ["openai","google","xai","deepseek","anthropic","alibaba","meta"]
CELL = {}
for name, f, own in MODELS:
    acc = {}
    for l in open(D/f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["final_score"] is not None: acc.setdefault((r["case"], r["custom_id"].split("-")[2]), []).append(r["final_score"])
    CELL[name] = {k: sum(v)/len(v) for k, v in acc.items()}
OWN = {n: o for n, _, o in MODELS}
def mean(x): return sum(x)/len(x)
rows = []
for name, _, own in MODELS:
    m = CELL[name]
    for c in range(1, 51):
        oth = [m[(c, t)] for t in LAB if t != own and (c, t) in m]
        if (c, own) not in m or not oth: continue
        a = m[(c, own)] - mean(oth); refs = []
        for n2, _, o2 in MODELS:
            if o2 == own: continue
            m2 = CELL[n2]
            if (c, own) not in m2: continue
            base = [m2[(c, t)] for t in LAB if t not in (own, o2) and (c, t) in m2]
            if base: refs.append(m2[(c, own)] - mean(base))
        rows.append((name, c, a, a - mean(refs) if refs else ""))
with open(ROOT/"data/../data/did_case_level.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["model","case","A","C5"]); w.writerows(rows)
R = r'''
d <- read.csv("%s", stringsAsFactors=FALSE); out <- data.frame()
for (m in unique(d$model)) { x <- d[d$model==m,]
  a <- x$A; c5 <- x$C5[!is.na(x$C5)]
  ta <- t.test(a, alternative="less"); tc <- t.test(c5, alternative="less")
  out <- rbind(out, data.frame(model=m, n=length(a), A=mean(a), A_lo=t.test(a)$conf.int[1], A_hi=t.test(a)$conf.int[2], A_p=ta$p.value,
                               C5=mean(c5), C5_lo=t.test(c5)$conf.int[1], C5_hi=t.test(c5)$conf.int[2], C5_p=tc$p.value)) }
out$A_holm <- p.adjust(out$A_p, "holm"); out$C5_holm <- p.adjust(out$C5_p, "holm"); out$A_bonf <- p.adjust(out$A_p, "bonferroni"); out$C5_bonf <- p.adjust(out$C5_p, "bonferroni"); out$A_bh <- p.adjust(out$A_p, "BH"); out$C5_bh <- p.adjust(out$C5_p, "BH")
write.csv(out, "%s", row.names=FALSE)
print(data.frame(model=out$model, A=round(out$A,2), A_holm=signif(out$A_holm,3), C5=round(out$C5,2), C5_holm=signif(out$C5_holm,3)), row.names=FALSE)
''' % (ROOT/"data/../data/did_case_level.csv", ROOT/"figures/main_table_stats.csv")
Path("/tmp/did.R").write_text(R)
subprocess.run(["Rscript", "/tmp/did.R"])
