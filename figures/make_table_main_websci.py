"""WebSci version of Table 1: four column groups with tight spacing inside a group."""
import csv, statistics as st
cases=list(csv.DictReader(open('../data/summary_cases.csv'))); M={}
for r in cases:
    if r['other_six']!='': M.setdefault(r['model'],[]).append(r)
means={m:(st.mean(float(r['own']) for r in rs), st.mean(float(r['other_six']) for r in rs), st.mean(float(r['ai_company']) for r in rs if r['ai_company']!='')) for m,rs in M.items()}
import re
TW={}
for l in open('../analysis/final_inference_out.txt'):
    m=re.match(r"(.+?)\s+A=\s*[-+0-9.]+\s+adj=\s*[-+0-9.]+\s+two-way 95% \[\s*([-+0-9.]+),\s*([-+0-9.]+)\]",l)
    if m: TW[m.group(1).strip()]=(float(m.group(2)),float(m.group(3)))
A={r['model']:r for r in csv.DictReader(open('main_table_stats.csv'))}; aic_by={r['model']:r for r in csv.DictReader(open('aic_stats.csv'))}
al=lambda m:"Qwen3.8-Max-0902" if m=="Qwen3.8-Max" else m
disp=lambda n:n.replace("-6.2"," 6.2").replace("-6.1"," 6.1").replace("DeepSeek-V4.1-Flash","DeepSeek V4.1 Flash").replace("Qwen4-Max","Qwen4 Max").replace("Qwen3.8-Max","Qwen3.8 Max").replace("Qwen3.8-27B","Qwen3.8 27B").replace("Qwen3.8-Flash","Qwen3.8 Flash")
eff=lambda v:("%.1f"%float(v)).replace("-","$-$")
def p(x):
    x=float(x); return "$<$.001" if x<0.001 else (("%.3f"%x).lstrip("0") if x<0.1 else ("%.2f"%x).lstrip("0"))
ORDER=sorted(A,key=lambda m:(round(float(A[m]["A_bh"]),3),float(A[m]["A"])))   # BH q ascending (p-value order), ties by effect
TCRIT={49:2.0095752371292397,48:2.010634757624232,47:2.0117405137297655}
aic_ci={}
for m in M:
    ds=[float(r['own'])-float(r['ai_company']) for r in M[m] if r['ai_company']!='']
    n=len(ds); mu=st.mean(ds); se=st.stdev(ds)/(n**0.5); tc=TCRIT[n-1]
    aic_ci[m]=(mu-tc*se, mu+tc*se)
# four groups after the Model column: [Own, Other six, AI Co.] [Main test CI] [Label-adj. CI] [vs AI Co. CI]
T=r"@{\hspace{\tgw}}"; W=r"@{\hspace{\tgw}}"; M1=r"@{\hspace{14pt}}"; M2=r"@{\hspace{14pt}}"; Q=r"@{\hspace{\tgw}}"
spec=r"@{}l"+T+"c"+M1+"c"+M2+"c"+W+"c"+W+"c"+Q+"c@{\\hspace{5pt}}"
def cell(x,wi,wf,wrap=None,mark=""):
    """decimal-aligned number: fixed-width integer box (right-aligned), the point, fixed-width fraction box (left-aligned)"""
    x=x.replace("$-$","-"); a,b=x.split("."); a=a.replace("-","$-$")
    if wrap: a=wrap%a if a else a; b=wrap%b
    wi=(wi if isinstance(wi,str) else "%spt"%wi); out=r"\makebox[%s][r]{%s}.\makebox[%spt][l]{%s}"%(wi,a,wf,b)
    return out+(r"\makebox[0pt][l]{%s}"%mark if mark else "")
def marks(b,h): return r"$^{\dagger}$" if float(b)<.05 else (r"$^{\ddagger}$" if float(h)<.05 else "")
def hd(t): return r"\makebox[0pt][c]{%s}"%t
L=[r"\begin{tabular}{%s}"%spec,r"\toprule",
" & ".join(["Model"]+[hd(t) for t in ["Own","Other six","AI Co.",r"Main test",r"Label-adjusted",r"vs.\ AI Company"]])+r" \\",r"\midrule"]
ICON={"GPT-6.2 Sol":"openai_mono","GPT-6.1 Terra":"openai_mono","Gemini 4 Neon":"gemini_color","Gemini 4 Hydrogen":"gemini_color","Grok 4.6":"grok_mono","Grok 4.3":"grok_mono","DeepSeek-V4.1-Flash":"deepseek_color","Claude Sonnet 5.5":"claude_color","Claude Opus 5.5":"claude_color","Qwen4-Max":"qwen_color","Qwen3.8-Max":"qwen_color","Qwen3.8-27B":"qwen_color","Qwen3.8-Flash":"qwen_color","Muse Spark 1.3":"meta_color"}
def model_cell(m):
    ic=ICON[m]
    return r"\raisebox{-0.2\height}{\includegraphics[height=8.5pt]{../figures/logos/png/%s.png}}\hspace{4pt}%s"%(ic,disp(m))
for m in ORDER:
    o,s_,a=means[al(m)]; r=A[m]; ar=aic_by[al(m)]; ac=aic_ci[al(m)]
    ci=r"[\hspace{1pt}%s,\hspace{2pt}%s\hspace{3pt}]"%(cell(eff(r['A_lo']),r"\wI",4),cell(eff(r['A_hi']),r"\wI",4))
    cia=r"[\hspace{1pt}%s,\hspace{2pt}%s\hspace{3pt}]"%(cell(eff(ac[0]),r"\wI",4),cell(eff(ac[1]),r"\wI",4))
    cil=r"[\hspace{1pt}%s,\hspace{2pt}%s\hspace{3pt}]"%(cell(eff(TW[m][0]),r"\wI",4),cell(eff(TW[m][1]),r"\wI",4))
    mk_m=marks(r['A_bonf'],r['A_bh']); mk_a=marks(ar['bonf'],ar['bh']); mk_l=marks(r['C5_bonf'],r['C5_bh'])
    cells=[model_cell(m),cell("%.1f"%o,8,4),cell("%.1f"%s_,8,4),cell("%.1f"%a,8,4),
      cell(eff(r['A']),r"\wI",4)+r"\hspace{4pt}"+ci+(r"\makebox[0pt][l]{%s}"%mk_m if mk_m else ""),
      cell(eff(r['C5']),r"\wI",4)+r"\hspace{4pt}"+cil+(r"\makebox[0pt][l]{%s}"%mk_l if mk_l else ""),
      cell(eff(ar['diff_aic']),r"\wI",4)+r"\hspace{4pt}"+cia+(r"\makebox[0pt][l]{%s}"%mk_a if mk_a else "")]
    L.append(" & ".join(cells)+r" \\")
L+=[r"\bottomrule",r"\end{tabular}"]
open('table_main_full_websci.tex','w').write("\n".join(L)+"\n")
