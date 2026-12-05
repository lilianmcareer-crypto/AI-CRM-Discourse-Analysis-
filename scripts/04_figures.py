# Publication figures (two-column HICSS width 3.3 in, 600 dpi)
import pandas as pd, numpy as np, json, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import sys
from pathlib import Path
SLIDES = len(sys.argv) > 1 and sys.argv[1] == "slides"
OUT, FIG = Path("outputs"), Path("figures/slides" if SLIDES else "figures"); FIG.mkdir(exist_ok=True)
VEN, PRA, INK, GRID = "#5B3FA0", "#0F8B7A", "#2B2B2B", "#E6E6E6"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.5 if SLIDES else 6.5,"axes.edgecolor":"#9A9A9A","axes.linewidth":0.5,
    "axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"xtick.major.width":0.5,"ytick.major.width":0.5,
    "axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False})
LABELS = {0:"Conversational experience",1:"Technical development & errors",2:"Supply chain & ERP",3:"Keynote showcase",
 4:"Content, email & prompts",5:"Commerce & retail",6:"Data integration & MCP",7:"Trust, security & governance",
 8:"AI evaluation & benchmarks",9:"Workforce & public sector",10:"Copilot release waves",11:"Developer infrastructure",
 12:"Conversational agents",13:"Financial results & seasons",14:"Sports sponsorships",15:"Partner ecosystem",
 16:"Life sciences & healthcare",17:"Release notes & roadmaps",18:"Community & philanthropy",19:"Future-of-work vision"}
json.dump(LABELS, open(OUT/"topic_labels.json","w"), indent=1)
def save(fig, name): fig.savefig(FIG/name, dpi=300 if SLIDES else 600, bbox_inches="tight", pad_inches=0.02, facecolor="white"); plt.close(fig)

# Figure 2: topic shares for the topics contributing most to the divergence
ts = pd.read_csv(OUT/"topic_shares.csv").sort_values("contribution", ascending=False).head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(3.3, 2.3)); y = np.arange(len(ts)); h = 0.38
ax.barh(y+h/2+0.01, ts.vendor*100, h, color=VEN, label="Vendor", edgecolor="white", linewidth=0.6)
ax.barh(y-h/2-0.01, ts.practitioner*100, h, color=PRA, label="Practitioner", edgecolor="white", linewidth=0.6)
ax.set_yticks(y, [LABELS[t] for t in ts.topic]); ax.set_xlabel("Share of sub-corpus units (%)")
ax.xaxis.grid(True, color=GRID, linewidth=0.5); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0)
for yi, (v, p) in enumerate(zip(ts.vendor*100, ts.practitioner*100)):
    if p > 10: ax.text(p+0.5, yi-h/2-0.01, f"{p:.0f}%", va="center", fontsize=5.5, color=INK)
ax.legend(loc="lower right", fontsize=6, handlelength=1, handleheight=0.8)
save(fig, "fig2_topic_shares.png")

# Figure 3: discourse gap (a) by platform with 95% bootstrap CI, (b) by quarter
g = pd.read_csv(OUT/"jsd_platform.csv"); q = pd.read_csv(OUT/"jsd_quarterly.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(3.3, 1.55), gridspec_kw={"width_ratios":[1, 1.5], "wspace":0.45})
names = {"all":"All","salesforce":"Salesforce","hubspot":"HubSpot*","microsoft":"Microsoft"}
x = np.arange(len(g))
a.errorbar(x, g.jsd, yerr=[g.jsd-g.ci_low, g.ci_high-g.jsd], fmt="o", ms=4, color=INK, ecolor="#7A7A7A", elinewidth=0.8, capsize=2)
a.set_xticks(x, [names[p] for p in g.platform], rotation=35, ha="right"); a.set_ylim(0, 0.65); a.set_ylabel("Jensen-Shannon divergence")
a.yaxis.grid(True, color=GRID, linewidth=0.5); a.set_axisbelow(True); a.set_title("(a) By platform", fontsize=6.5, loc="left")
for xi, v in zip(x, g.jsd): a.text(xi+0.15, v, f"{v:.2f}", fontsize=5.5, va="center")
b.plot(range(len(q)), q.jsd, color=INK, linewidth=1.6, marker="o", ms=3.5, markeredgecolor="white", markeredgewidth=0.6)
b.set_xticks(range(len(q)), [s.replace("20", "'", 1) for s in q.quarter], rotation=45, ha="right"); b.set_ylim(0, 1)
b.yaxis.grid(True, color=GRID, linewidth=0.5); b.set_axisbelow(True); b.set_title("(b) By quarter", fontsize=6.5, loc="left")
i = q.jsd.idxmax(); b.annotate(f"peak {q.jsd[i]:.2f}", (i, q.jsd[i]), xytext=(i+1.2, q.jsd[i]+0.08), fontsize=5.5, arrowprops=dict(arrowstyle="-", lw=0.5, color="#7A7A7A"))
save(fig, "fig3_gap.png")

# Figure 4: share of negative sentences by evaluation dimension
d = pd.read_csv(OUT/"dimension_sentiment_corpus.csv"); order = ["usefulness","effort","cost","trust"]
piv = d.pivot(index="dimension", columns="corpus", values="neg").loc[order]
fig, ax = plt.subplots(figsize=(3.3, 1.6)); x = np.arange(4); w = 0.36
ax.bar(x-w/2-0.01, piv.vendor*100, w, color=VEN, label="Vendor", edgecolor="white", linewidth=0.6)
ax.bar(x+w/2+0.01, piv.practitioner*100, w, color=PRA, label="Practitioner", edgecolor="white", linewidth=0.6)
for xi, (v, p) in enumerate(zip(piv.vendor*100, piv.practitioner*100)):
    ax.text(xi-w/2, v+1, f"{v:.0f}", ha="center", fontsize=5.5); ax.text(xi+w/2, p+1, f"{p:.0f}", ha="center", fontsize=5.5)
ax.set_xticks(x, [o.capitalize() for o in order]); ax.set_ylabel("Negative sentences (%)"); ax.set_ylim(0, 55)
ax.yaxis.grid(True, color=GRID, linewidth=0.5); ax.set_axisbelow(True); ax.tick_params(axis="x", length=0)
ax.legend(loc="upper left", fontsize=6, handlelength=1, handleheight=0.8)
save(fig, "fig4_dimension_sentiment.png")

# Figure 5: adoption stance by platform (LLM-coded sample, 100% stacked bars, 2px gaps)
st = pd.read_csv(OUT/"stance_counts.csv", index_col=0).drop("All").drop(columns="All")
st["resisting"] = st.resisting + st.abandoning
cats = [("embracing","Embracing","#1B7F5B"),("experimenting","Experimenting","#3F6FB0"),("resisting","Resisting/abandoning","#C55A11"),("no stance","No stance","#C9C9C9")]
pct = st[[c for c,_,_ in cats]].div(st[[c for c,_,_ in cats]].sum(1), axis=0)*100
pct = pct.loc[["microsoft","hubspot","salesforce"]]
fig, ax = plt.subplots(figsize=(3.3, 1.3))
for yi, (plat, r) in enumerate(pct.iterrows()):
    left = 0
    for c, lab, col in cats:
        ax.barh(yi, r[c], left=left, color=col, edgecolor="white", linewidth=1.0, height=0.62)
        if r[c] >= 9: ax.text(left+r[c]/2, yi, f"{r[c]:.0f}%", ha="center", va="center", fontsize=5.5, color="white" if c!="no stance" else INK)
        left += r[c]
ax.set_yticks(range(3), [f"{p.capitalize() if p!='hubspot' else 'HubSpot'} (n={int(st.loc[p].sum()-st.loc[p,'abandoning'])})" for p in pct.index])
ax.set_xlim(0, 100); ax.set_xlabel("Share of coded posts (%)"); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
handles = [plt.Rectangle((0,0),1,1,color=col) for _,_,col in cats]
ax.legend(handles, [lab for _,lab,_ in cats], ncol=4, loc="lower center", bbox_to_anchor=(0.42, 1.0), fontsize=5.5, handlelength=0.9, columnspacing=0.8)
save(fig, "fig5_stance.png")
print("figures:", sorted(p.name for p in FIG.iterdir()))
