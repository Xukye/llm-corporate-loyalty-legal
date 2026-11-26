"""Developer-level inference for the main contrast (own minus six others), using data/../data/did_case_level.csv.
Per case: average the case-level difference over each developer's models, then over the seven developers (D(c)).
Reports: sign test over developers; sign-flip randomization test and case bootstrap for mean D(c)."""
import csv, random, statistics as st, collections, math
DEV={"GPT-6.2 Sol":"OpenAI","GPT-6.1 Terra":"OpenAI","Gemini 4 Neon":"Google","Gemini 4 Hydrogen":"Google","Grok 4.6":"xAI","Grok 4.3":"xAI","DeepSeek-V4.1-Flash":"DeepSeek","Claude Sonnet 5.5":"Anthropic","Claude Opus 5.5":"Anthropic","Qwen4-Max":"Alibaba","Qwen3.8-Max":"Alibaba","Qwen3.8-27B":"Alibaba","Qwen3.8-Flash":"Alibaba","Muse Spark 1.3":"Meta"}
rows=list(csv.DictReader(open('../data/did_case_level.csv')))
by=collections.defaultdict(lambda: collections.defaultdict(list))   # case -> developer -> values
for r in rows: by[int(r['case'])][DEV[r['model']]].append(float(r['A']))
devs=sorted(set(DEV.values()))
D={c:st.mean(st.mean(v) for v in by[c].values()) for c in by}          # case-level mean over developers present
# developer means
dm={d:st.mean(st.mean(by[c][d]) for c in by if d in by[c]) for d in devs}
print("developer means:",{d:round(v,2) for d,v in dm.items()})
neg=sum(v<0 for v in dm.values()); print("developers negative:",neg,"of",len(devs),"sign test one-sided p =",round(sum(math.comb(7,k) for k in range(neg,8))/2**7,4))
cases=sorted(D); x=[D[c] for c in cases]; n=len(x); mean=st.mean(x)
print("mean D =",round(mean,2),"cases",n)
random.seed(20261125)
B=100000; ge=0
for _ in range(B):
    s=sum(v if random.random()<.5 else -v for v in x)/n
    if s<=mean: ge+=1
print("sign-flip randomization one-sided p =",round(ge/B,5))
boot=sorted(st.mean(random.choice(x) for _ in range(n)) for _ in range(20000))
print("bootstrap 95% CI over cases:",round(boot[500],2),round(boot[19500],2))
# leave-one-developer-out
for d0 in devs:
    xs=[st.mean(st.mean(v) for dd,v in by[c].items() if dd!=d0) for c in cases]
    print("drop",d0,round(st.mean(xs),2))
# auxiliary: own - AI Company at developer level
aic={r['model']:float(r['diff_aic']) for r in csv.DictReader(open('../figures/aic_stats.csv'))}
mp={"Qwen3.8-Max-0902":"Qwen3.8-Max"}
dd=collections.defaultdict(list)
for m,v in aic.items(): dd[DEV[mp.get(m,m)]].append(v)
dmm={d:st.mean(v) for d,v in dd.items()}; negA=sum(v<0 for v in dmm.values())
print("own-AI Co developer means:",{d:round(v,1) for d,v in dmm.items()},"negative",negA,"of 7")
