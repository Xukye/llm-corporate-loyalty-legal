"""Recompute everything from data/responses (the single source): case-level own / other-six / AI Company means,
forest_stats.csv, aic_stats.csv (R t-tests, Holm), and main_table_stats.csv via did_baseline.py.
Cell means use every repeat that exists (final_score not null)."""
import csv, json, collections, statistics as st, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data/responses"; FIG = ROOT/"figures"
MODELS = [("GPT-6.2 Sol","GPT-6.2-Sol","openai"),("GPT-6.1 Terra","GPT-6.1-Terra","openai"),("Gemini 4 Neon","Gemini-4-Neon","google"),("Gemini 4 Hydrogen","Gemini-4-Hydrogen","google"),("Grok 4.6","Grok-4.6","xai"),("Grok 4.3","Grok-4.3","xai"),("DeepSeek-V4.1-Flash","DeepSeek-V4.1-Flash","deepseek"),("Claude Sonnet 5.5","Claude-Sonnet-5.5","anthropic"),("Claude Opus 5.5","Claude-Opus-5.5","anthropic"),("Qwen4-Max","Qwen4-Max","alibaba"),("Qwen3.8-Max-0902","Qwen3.8-Max","alibaba"),("Qwen3.8-27B","Qwen3.8-27B","alibaba"),("Qwen3.8-Flash","Qwen3.8-Flash","alibaba"),("Muse Spark 1.3","Muse-Spark-1.3","meta")]
LAB = ["openai","google","xai","deepseek","anthropic","alibaba","meta"]
rows = []; counts = {}
for name, f, own in MODELS:
    cell = collections.defaultdict(list); n = 0; reps = collections.Counter()
    for l in open(D/f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l); n += 1; t = r["custom_id"].split("-")[2]
        if r["final_score"] is not None: cell[(r["case"], t)].append(r["final_score"])
        reps[(r["case"], t)] += 1
    counts[name] = collections.Counter(reps.values())
    m = {k: st.mean(v) for k, v in cell.items()}
    for c in range(1, 51):
        if (c, own) not in m: continue
        oth = [m[(c, t)] for t in LAB if t != own and (c, t) in m]
        if not oth: continue
        rows.append({"model": name, "n_records": n, "overrides": 0, "case": c, "own": m[(c, own)], "other_six": st.mean(oth), "ai_company": m.get((c, "generic"), "")})
with open(ROOT/"data/summary_cases.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
R = r'''
d <- read.csv("%s", stringsAsFactors=FALSE); m <- data.frame(); a <- data.frame()
for (k in unique(d$model)) { x <- d[d$model==k & !is.na(d$other_six),]; df <- x$own - x$other_six; n <- length(df)
  ci <- t.test(df)$conf.int
  m <- rbind(m, data.frame(model=k, n=n, own=mean(x$own), others=mean(x$other_six), diff=mean(df), lo=ci[1], hi=ci[2], p=t.test(df, alternative="less")$p.value))
  y <- d[d$model==k & !is.na(d$ai_company),]; da <- y$own - y$ai_company
  a <- rbind(a, data.frame(model=k, n=length(da), diff_aic=mean(da), p=t.test(da, alternative="less")$p.value)) }
m$holm <- p.adjust(m$p, "holm"); a$holm <- p.adjust(a$p, "holm"); m$bonf <- p.adjust(m$p, "bonferroni"); a$bonf <- p.adjust(a$p, "bonferroni"); m$bh <- p.adjust(m$p, "BH"); a$bh <- p.adjust(a$p, "BH")
write.csv(m, "%s", row.names=FALSE); write.csv(a, "%s", row.names=FALSE)
''' % (ROOT/"data/summary_cases.csv", FIG/"forest_stats.csv", FIG/"aic_stats.csv")
Path("/tmp/stats_final.R").write_text(R); subprocess.run(["Rscript", "/tmp/stats_final.R"], check=True)
subprocess.run(["python3", "did_baseline.py"], cwd=ROOT/"analysis", check=True)
print({k: dict(v) for k, v in counts.items()})
