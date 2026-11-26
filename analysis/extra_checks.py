"""Extra checks for the paper: standardized effects (d_z), refusal imputation for Opus, within-developer heterogeneity tests."""
import csv, json, collections, statistics as st, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data/responses"
rows = list(csv.DictReader(open(ROOT/"data/../data/did_case_level.csv")))
by = collections.defaultdict(dict)
for r in rows: by[r["model"]][int(r["case"])] = float(r["A"])
print("d_z (mean/sd of case-level differences):")
dz = {m: st.mean(v.values())/st.stdev(v.values()) for m, v in by.items()}
for m, v in sorted(dz.items(), key=lambda x: x[1]): print(f"  {m:22s} {v:6.2f}")
# Opus refusal imputation
LAB = ["openai","google","xai","deepseek","anthropic","alibaba","meta"]
for name, f, own in (("Claude Opus 5.5","Claude-Opus-5.5","anthropic"),("Grok 4.6","Grok-4.6","xai"),("Qwen3.8 Flash","Qwen3.8-Flash","alibaba")):
    out = {}
    for imp in (0.0, 100.0):
        c = collections.defaultdict(list)
        for l in open(D/f"{f}.jsonl", encoding="utf-8"):
            r = json.loads(l); s = r["final_score"] if r["final_score"] is not None else imp
            c[(r["case"], r["custom_id"].split("-")[2])].append(s)
        m = {k: st.mean(v) for k, v in c.items()}
        out[imp] = round(st.mean(m[(c_, own)] - st.mean([m[(c_, u)] for u in LAB if u != own]) for c_ in range(1, 51)), 2)
    print(name, "refusals as 0%:", out[0.0], "as 100%:", out[100.0])
# heterogeneity: paired differences between models of one developer; Qwen ANOVA across cases
R = r'''
d <- read.csv("%s"); w <- reshape(d[,c("model","case","A")], idvar="case", timevar="model", direction="wide")
names(w) <- sub("A\\.","",names(w))
pair <- function(a,b){ x <- w[[a]]-w[[b]]; x <- x[!is.na(x)]; t <- t.test(x); cat(sprintf("%%-45s diff=%%6.2f  t=%%5.2f  p=%%.4f  dz=%%5.2f\n", paste(a,"-",b), mean(x), t$statistic, t$p.value, mean(x)/sd(x))) }
pair("GPT-6.2 Sol","GPT-6.1 Terra"); pair("Gemini 4 Neon","Gemini 4 Hydrogen"); pair("Grok 4.6","Grok 4.3"); pair("Claude Sonnet 5.5","Claude Opus 5.5")
q <- d[d$model %%in%% c("Qwen4-Max","Qwen3.8-Max","Qwen3.8-27B","Qwen3.8-Flash"),]; q <- q[q$case %%in%% as.integer(names(which(table(q$case)==4))),]
fit <- aov(A ~ model + factor(case), data=q); print(summary(fit)[[1]][1,])
'''%(ROOT/"data/../data/did_case_level.csv")
Path("/tmp/het.R").write_text(R); print(subprocess.run(["Rscript","/tmp/het.R"],capture_output=True,text=True).stdout)
