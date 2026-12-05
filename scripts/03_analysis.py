# RQ2 discourse gap, RQ3 evaluations, RQ4 events, RQ5 LLM vs NLP agreement
import pandas as pd, numpy as np, re, json
from pathlib import Path
from scipy.spatial.distance import jensenshannon
from scipy.stats import mannwhitneyu, chi2_contingency
from sklearn.metrics import cohen_kappa_score
from nltk.tokenize import sent_tokenize
from nltk.stem import WordNetLemmatizer
from nltk.sentiment import SentimentIntensityAnalyzer
OUT=Path("outputs"); rng=np.random.default_rng(724); R={}
seg=pd.read_pickle(OUT/"seg.pkl").reset_index(drop=True)
seg["unit_id"]=seg.doc_id+"_"+seg.segment.astype(str)
ut=pd.read_csv(OUT/"unit_topics.csv"); seg=seg.merge(ut[["unit_id","topic"]],on="unit_id")
seg["date"]=pd.to_datetime(seg.date,errors="coerce")
K=int(seg.topic.max())+1
EPS=1e-6

# ---------- RQ2.1 Jensen-Shannon divergence of topic distributions ----------
def dist(t): return (np.bincount(t,minlength=K)+EPS)/ (len(t)+K*EPS)
def jsd(a,b): return jensenshannon(dist(a),dist(b),base=2)**2   # divergence in [0,1]
def boot(a,b,n=1000):
    return np.percentile([jsd(rng.choice(a,len(a)),rng.choice(b,len(b))) for _ in range(n)],[2.5,97.5])
rows=[]
for p in ["all","salesforce","hubspot","microsoft"]:
    s=seg if p=="all" else seg[seg.platform==p]
    v=s[s.corpus=="vendor"].topic.values; q=s[s.corpus=="practitioner"].topic.values
    lo,hi=boot(v,q)
    # within-corpus baseline: random split-half JSD of vendor units (expected noise level)
    base=np.mean([jsd(*np.array_split(rng.permutation(v),2)) for _ in range(200)])
    rows.append([p,len(v),len(q),round(jsd(v,q),3),round(lo,3),round(hi,3),round(base,3)])
gap=pd.DataFrame(rows,columns=["platform","vendor_units","practitioner_units","jsd","ci_low","ci_high","split_half_baseline"])
gap.to_csv(OUT/"jsd_platform.csv",index=False); R["jsd"]=gap.to_dict("records"); print(gap)

# topic shares and contribution of each topic to the overall divergence
P=pd.crosstab(seg.topic,seg.corpus,normalize="columns")
m=(P.vendor+P.practitioner)/2
contrib=0.5*(P.vendor*np.log2((P.vendor+EPS)/(m+EPS))+P.practitioner*np.log2((P.practitioner+EPS)/(m+EPS)))
P["contribution"]=contrib; P["share_of_jsd"]=contrib/contrib.sum()
P.round(4).to_csv(OUT/"topic_shares.csv"); print(P.sort_values("contribution",ascending=False).head(6).round(3))

# ---------- RQ2.2 semantic similarity of embeddings ----------
# TF-IDF-weighted mean of spaCy en_core_web_md vectors, L2-normalised (no common-component removal,
# which is used only for clustering because it centres the space and distorts centroid comparisons)
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
nlp=spacy.load("en_core_web_md",exclude=["parser","ner","tagger","lemmatizer","attribute_ruler","senter","tok2vec"])
tfv=TfidfVectorizer(token_pattern=r"\S+",min_df=2,sublinear_tf=True); Xw=tfv.fit_transform(seg.tokens.map(" ".join))
Vw=np.vstack([nlp.vocab[w].vector if nlp.vocab.has_vector(w) else np.zeros(300) for w in tfv.get_feature_names_out()]).astype("float32")
E=np.asarray((Xw@Vw)/np.maximum(Xw.sum(1),1e-9)); E=E/np.maximum(np.linalg.norm(E,axis=1,keepdims=True),1e-9)
def cos(a,b): return float(a@b/np.linalg.norm(a)/np.linalg.norm(b))
srows=[]
for p in ["all","salesforce","hubspot","microsoft"]:
    s=seg if p=="all" else seg[seg.platform==p]
    iv=s.index[s.corpus=="vendor"]; ip=s.index[s.corpus=="practitioner"]
    cv,cp=E[iv].mean(0),E[ip].mean(0)
    # mean cross-corpus vs within-corpus pairwise cosine (sampled pairs)
    def pair(a,b,n=4000): i=rng.choice(a,n); j=rng.choice(b,n); return float(np.mean(np.sum(E[i]*E[j],1)))
    srows.append([p,round(cos(cv,cp),3),round(pair(iv,ip),3),round(pair(iv,iv),3),round(pair(ip,ip),3)])
sim=pd.DataFrame(srows,columns=["platform","centroid_cosine","cross_pair_cosine","within_vendor","within_practitioner"])
sim.to_csv(OUT/"embedding_similarity.csv",index=False); R["sim"]=sim.to_dict("records"); print(sim)

# ---------- RQ3 dictionary (same terms as quanteda dictionary in aicdc_preparation.qmd) ----------
DICT={
 "usefulness":["useful","helpful","productivity","productive","efficient","efficiency","save time","time saving","automate*","automation","value","valuable","benefit*","roi","faster","outcome*","game changer"],
 "effort":["setup","set up","configur*","implement*","complex*","complicated","difficult*","learning curve","integrat*","documentation","deploy*","customiz*","troubleshoot*"],
 "cost":["price","pricing","priced","cost*","expensive","cheap*","licen*","credit*","per conversation","budget*","subscription*","fee","pay for","paid"],
 "trust":["trust*","hallucinat*","accurate","accuracy","wrong","error*","reliab*","secur*","privacy","governance","compliance","guardrail*","risk*","bias*","transparen*"]}
def pat(term):
    w=[re.escape(x).replace(r"\*",r"\w*") for x in term.split()]
    return r"\b"+r"\s+".join(w)+(r"\b" if not term.endswith("*") else "")
PATS={d:re.compile("|".join(pat(t) for t in ts)) for d,ts in DICT.items()}
DIMS=list(DICT)
seg["lemma_text"]=seg.lemmas_all.map(" ".join)
for d in DIMS: seg["d_"+d]=seg.lemma_text.str.contains(PATS[d]).astype(int)
# share of units mentioning each dimension
prev=seg[seg.platform!="multi"].groupby(["corpus","platform"])[["d_"+d for d in DIMS]].mean().round(3)
prev.to_csv(OUT/"dimension_prevalence.csv"); print(prev)

# RQ3.2 sentence-level sentiment by dimension
sia=SentimentIntensityAnalyzer(); lem=WordNetLemmatizer()
KEEP={"sales","media","analytics","news","business","series","always"}
def lemmatize(t): return " ".join(w if w in KEEP else lem.lemmatize(w) for w in re.findall(r"[a-z][a-z0-9_']*",t.lower()))
srow=[]
for _,r in seg[seg.platform!="multi"].iterrows():
    for snt in sent_tokenize(r.clean):
        if len(snt.split())<4: continue
        L=lemmatize(snt); hit=[d for d in DIMS if PATS[d].search(L)]
        if hit:
            c=sia.polarity_scores(snt)["compound"]
            for d in hit: srow.append([r.unit_id,r.corpus,r.platform,r.date,d,c])
S=pd.DataFrame(srow,columns=["unit_id","corpus","platform","date","dimension","compound"])
S.to_pickle(OUT/"dimension_sentences.pkl")
dsent=S.groupby(["corpus","dimension"]).compound.agg(sentences="size",mean="mean",neg=lambda x:(x<=-0.05).mean()).round(3)
dsent_p=S[S.corpus=="practitioner"].groupby(["platform","dimension"]).compound.agg(sentences="size",mean="mean",neg=lambda x:(x<=-0.05).mean()).round(3)
dsent.to_csv(OUT/"dimension_sentiment_corpus.csv"); dsent_p.to_csv(OUT/"dimension_sentiment_practitioner.csv")
print(dsent); print(dsent_p)
# significance: vendor vs practitioner per dimension
R["dim_sent_tests"]={d:float(mannwhitneyu(S[(S.corpus=="vendor")&(S.dimension==d)].compound,S[(S.corpus=="practitioner")&(S.dimension==d)].compound).pvalue) for d in DIMS}

# ---------- RQ3.3 & RQ5: LLM codes vs dictionary ----------
smp=pd.read_csv(OUT/"llm_sample.csv")
codes=pd.read_csv(OUT/"llm_codes_raw.txt",sep=" ",header=None,names=["i","dims","stance"],dtype=str)
smp["llm_stance"]=codes.stance.map({"E":"embracing","X":"experimenting","R":"resisting","A":"abandoning","N":"no stance"}).values
for k,d in enumerate(DIMS): smp["llm_"+d]=codes.dims.str[k].astype(int).values
smp=smp.merge(seg[["unit_id"]+["d_"+d for d in DIMS]],on="unit_id",how="left")
ag=[]
for d in DIMS:
    a,b=smp["llm_"+d],smp["d_"+d]
    ag.append([d,int(a.sum()),int(b.sum()),round((a==b).mean(),3),round(cohen_kappa_score(a,b),3),
               round(((a==1)&(b==1)).sum()/max(b.sum(),1),3),round(((a==1)&(b==1)).sum()/max(a.sum(),1),3)])
agree=pd.DataFrame(ag,columns=["dimension","llm_positive","dict_positive","pct_agree","kappa","dict_precision","dict_recall"])
agree.to_csv(OUT/"llm_dictionary_agreement.csv",index=False); R["agree"]=agree.to_dict("records"); print(agree)
stance=pd.crosstab(smp.platform,smp.llm_stance,margins=True); stance_pct=pd.crosstab(smp.platform,smp.llm_stance,normalize="index").round(3)
stance.to_csv(OUT/"stance_counts.csv"); stance_pct.to_csv(OUT/"stance_share.csv"); print(stance); 
ev=smp[smp.llm_stance!="no stance"]
chi=chi2_contingency(pd.crosstab(ev.platform,ev.llm_stance.replace({"abandoning":"resisting"})))
R["stance_chi2"]={"chi2":round(chi[0],2),"df":int(chi[2]),"p":float(chi[1])}
# stance by dimension (which evaluations go with resisting)
sd=pd.DataFrame({d:ev.groupby("llm_stance")["llm_"+d].mean() for d in DIMS}).round(3); sd.to_csv(OUT/"stance_by_dimension.csv"); print(sd)
smp.to_csv(OUT/"llm_coded_sample.csv",index=False)

# LLM codes vs practitioner topic model: where do LLM-coded dimensions fall?
pt=pd.read_csv(OUT/"unit_topics_practitioner.csv")[["unit_id","topic"]].rename(columns={"topic":"ptopic"})
smp=smp.merge(pt,on="unit_id",how="left")
lt=pd.DataFrame({d:smp.groupby("ptopic")["llm_"+d].mean() for d in DIMS}); lt["n"]=smp.groupby("ptopic").size()
lt.round(3).to_csv(OUT/"llm_dims_by_practitioner_topic.csv"); print(lt.round(2))

# ---------- RQ4 monthly trends and event windows ----------
pr=seg[(seg.corpus=="practitioner")&seg.date.notna()].copy()
pr["words"]=pr.lemmas_all.str.len()
EVENTS=[("Agentforce & Breeze launch","2024-09-12",["salesforce","hubspot"]),
        ("Agentforce 2.0","2024-12-17",["salesforce"]),
        ("HubSpot credits for Customer Agent","2025-05-08",["hubspot"]),
        ("Agentforce Flex Credits","2025-05-15",["salesforce"]),
        ("Agentforce 3 (observability, governance)","2025-06-23",["salesforce"]),
        ("HubSpot credits extended to agents","2025-09-03",["hubspot"])]
erow=[]
for name,d,plats in EVENTS:
    d=pd.Timestamp(d); s=pr[pr.platform.isin(plats)]
    b=s[(s.date>=d-pd.Timedelta(days=90))&(s.date<d)]; a=s[(s.date>=d)&(s.date<d+pd.Timedelta(days=90))]
    def rate(x,dim): return round(1000*x["d_"+dim].sum()/max(len(x),1),1)
    vb,va=b.compound,a.compound
    row=[name,str(d.date()),"+".join(plats),len(b),len(a)]+[round(x.mean(),3) if len(x) else np.nan for x in (vb,va)]
    row+=[float(mannwhitneyu(vb,va).pvalue) if len(vb)>4 and len(va)>4 else np.nan]
    for dim in DIMS: row+=[round(b["d_"+dim].mean(),3),round(a["d_"+dim].mean(),3)]
    # vendor-practitioner JSD before vs after (pooled platforms of the event)
    sv=seg[(seg.corpus=="vendor")&seg.platform.isin(plats)]
    sv=sv[pd.to_datetime(sv.date,errors="coerce").notna()]
    vbt=sv[(sv.date>=d-pd.Timedelta(days=180))&(sv.date<d)].topic.values; vat=sv[(sv.date>=d)&(sv.date<d+pd.Timedelta(days=180))].topic.values
    row+=[round(jsd(vbt,b.topic.values),3) if len(vbt)>20 and len(b)>20 else np.nan, round(jsd(vat,a.topic.values),3) if len(vat)>20 and len(a)>20 else np.nan]
    erow.append(row)
cols=["event","date","platforms","n_before","n_after","sent_before","sent_after","mw_p"]+[f"{d}_{w}" for d in DIMS for w in ("before","after")]+["jsd_before","jsd_after"]
ew=pd.DataFrame(erow,columns=cols); ew.to_csv(OUT/"event_windows.csv",index=False); R["events"]=ew.to_dict("records")
pd.set_option("display.width",250); print(ew.T)

# monthly practitioner series (3-month rolling) for figure; quarterly JSD
pr["q"]=pr.date.dt.to_period("Q")
mon=pr.groupby(pr.date.dt.to_period("M")).agg(n=("unit_id","size"),sent=("compound","mean"),**{d:("d_"+d,"mean") for d in DIMS})
mon.index=mon.index.astype(str); mon.to_csv(OUT/"practitioner_monthly.csv")
seg["q"]=seg.date.dt.to_period("Q")
qrows=[]
for q,g in seg[seg.date.notna()].groupby("q"):
    v=g[g.corpus=="vendor"].topic.values; p_=g[g.corpus=="practitioner"].topic.values
    if len(v)>=30 and len(p_)>=30: qrows.append([str(q),len(v),len(p_),round(jsd(v,p_),3)])
qj=pd.DataFrame(qrows,columns=["quarter","vendor","practitioner","jsd"]); qj.to_csv(OUT/"jsd_quarterly.csv",index=False); print(qj)
from scipy.stats import spearmanr
tr={}
for p_ in ["salesforce","hubspot","microsoft"]:
    g=pr[pr.platform==p_]; rho,pv=spearmanr(g.date.map(pd.Timestamp.toordinal),g.compound); tr[p_]={"rho":round(rho,3),"p":float(pv),"n":len(g)}
R["sentiment_trend"]=tr; print(tr)
pre=pr[pr.date<"2024-09-12"]; post=pr[pr.date>="2024-09-12"]
R["pre_post_launch"]={"n_pre":len(pre),"n_post":len(post),"sent_pre":round(pre.compound.mean(),3),"sent_post":round(post.compound.mean(),3),
  "neg_pre":round((pre.compound<=-0.05).mean(),3),"neg_post":round((post.compound<=-0.05).mean(),3),"p":float(mannwhitneyu(pre.compound,post.compound).pvalue)}
print(R["pre_post_launch"])
R["n_dim_sentences"]=int(len(S))
json.dump(R,open(OUT/"results.json","w"),indent=1,default=str)
