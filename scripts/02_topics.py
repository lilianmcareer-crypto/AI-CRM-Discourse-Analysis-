# RQ1.3: BERTopic (custom embeddings + k-means clustering), number of topics chosen by NPMI coherence
import pandas as pd, numpy as np, spacy, itertools, json
from pathlib import Path
from umap import UMAP
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
OUT=Path("outputs")
import sys
SUB=sys.argv[1] if len(sys.argv)>1 else "all"
seg=pd.read_pickle(OUT/"seg.pkl").reset_index(drop=True)
if SUB=="practitioner": seg=seg[seg.corpus=="practitioner"].reset_index(drop=True)
TAG="" if SUB=="all" else "_"+SUB
seg["unit_id"]=seg.doc_id+"_"+seg.segment.astype(str)
docs=seg.tokens.map(" ".join).tolist()

# --- Embeddings: SIF-style weighted average of spaCy en_core_web_md vectors (Arora et al., 2017)
nlp=spacy.load("en_core_web_md",exclude=["parser","ner","tagger","lemmatizer","attribute_ruler","senter","tok2vec"])
tf=TfidfVectorizer(token_pattern=r"\S+",min_df=2,sublinear_tf=True); X=tf.fit_transform(docs)
vocab=tf.get_feature_names_out()
V=np.vstack([nlp.vocab[w].vector if nlp.vocab.has_vector(w) else np.zeros(300) for w in vocab]).astype("float32")
E=(X@V)/np.maximum(X.sum(1),1e-9)
E=np.asarray(E)
u=TruncatedSVD(1,random_state=42).fit(E).components_
E=E-E@u.T@u                                   # remove common component
E=E/np.maximum(np.linalg.norm(E,axis=1,keepdims=True),1e-9)
np.save(OUT/f"embeddings{TAG}.npy",E.astype("float32"))

# --- NPMI coherence of a topic's top words, from document co-occurrence
cv=CountVectorizer(token_pattern=r"\S+",min_df=5 if SUB=="all" else 3,binary=True); B=cv.fit_transform(docs).tocsc()
idx={w:i for i,w in enumerate(cv.get_feature_names_out())}; N=B.shape[0]
df_=np.asarray(B.sum(0)).ravel()
def npmi(words):
    ws=[idx[w] for w in words if w in idx]; s=[]
    for a,b in itertools.combinations(ws,2):
        co=B[:,a].multiply(B[:,b]).sum()
        if co==0: s.append(-1); continue
        p=co/N; s.append(np.log(p/((df_[a]/N)*(df_[b]/N)))/-np.log(p))
    return np.mean(s) if s else np.nan

red=UMAP(n_neighbors=15 if SUB=="all" else 10,n_components=5,min_dist=0.0,metric="cosine",random_state=42).fit_transform(E)
vec=CountVectorizer(token_pattern=r"\S+",min_df=1)
res={}
KS=[10,15,20,25,30] if SUB=="all" else [6,8,10,12,15]
for k in KS:
    lab=KMeans(k,n_init=10,random_state=42).fit_predict(red)
    tm=BERTopic(embedding_model=None,umap_model=type("Id",(),{"fit":lambda s,X,y=None:s,"transform":lambda s,X:X})(),
                hdbscan_model=KMeans(k,n_init=10,random_state=42),vectorizer_model=vec,
                ctfidf_model=ClassTfidfTransformer(reduce_frequent_words=True))
    t,_=tm.fit_transform(docs,embeddings=red)
    coh=np.nanmean([npmi([w for w,_ in tm.get_topic(i)[:10]]) for i in set(t)])
    res[k]=(coh,tm,t); print(k,"NPMI",round(coh,4))
best=max(res,key=lambda k:res[k][0]); coh,tm,t=res[best]
print("chosen k =",best)
seg["topic"]=t
info=tm.get_topic_info()
info["words"]=info.Topic.map(lambda i:", ".join(w for w,_ in tm.get_topic(i)[:10]))
info["npmi"]=info.Topic.map(lambda i:round(npmi([w for w,_ in tm.get_topic(i)[:10]]),3))
ct=pd.crosstab(seg.topic,seg.corpus if SUB=="all" else seg.platform); info=info.merge(ct,left_on="Topic",right_index=True,how="left")
info[["Topic","Count"]+list(ct.columns)+["npmi","words"]].to_csv(OUT/f"bertopic_info{TAG}.csv",index=False)
seg[["unit_id","doc_id","corpus","platform","month","topic"]].to_csv(OUT/f"unit_topics{TAG}.csv",index=False)
json.dump({str(k):round(float(v[0]),4) for k,v in res.items()}|{"chosen":best},open(OUT/f"topic_k_selection{TAG}.json","w"))
pd.set_option("display.width",250); pd.set_option("display.max_colwidth",110)
print(info[["Topic","Count"]+list(ct.columns)+["npmi","words"]].to_string(index=False))
