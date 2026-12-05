#| label: python-libraries
import json, re
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
import nltk
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer, TfidfVectorizer

DATA = Path("data/processed")
OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
FIGS = Path("figures"); FIGS.mkdir(exist_ok=True)

# NLTK resources used below (downloaded once; quiet if already present)
for name in ["wordnet", "omw-1.4", "vader_lexicon"]:
    _ = nltk.download(name, quiet=True)

#| label: clean-filter
df = pd.read_csv(DATA / "aicdc_corpus.csv", dtype=str)
stats = {"docs_in": len(df)}

def strip(t):
    t = re.sub(r"https?://\S+|www\.\S+", " ", t)
    t = re.sub(r"`{3}.*?`{3}", " ", t, flags=re.S)
    t = re.sub(r"`[^`]*`", " ", t)
    t = re.sub(r"[#*>_~|]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()
df["clean"] = df.text.map(strip)

def is_english(t):
    w = re.findall(r"[a-z']+", t.lower())
    return len(w) < 5 or sum(x in ENGLISH_STOP_WORDS for x in w) / len(w) >= 0.15

english = df.clean.map(is_english)
spam = df.clean.str.count(r"\d+ points? by \S+") >= 3
alpha_share = df.clean.map(lambda t: sum(w.isalpha() for w in t.split()) / max(1, len(t.split())))
code_heavy = alpha_share < 0.5
stats["non_english"] = int((~english).sum())
stats["spam_removed"] = int((english & spam).sum())
stats["code_heavy_removed"] = int((english & ~spam & code_heavy).sum())
df = df[english & ~spam & ~code_heavy].copy()
stats["docs_kept"] = len(df)
print({k: stats[k] for k in ["docs_in", "non_english", "spam_removed", "code_heavy_removed", "docs_kept"]})

#| label: segment
rows = []
for _, r in df.iterrows():
    words = r.clean.split()
    if r.corpus == "vendor" and len(words) > 300:
        for k in range(0, len(words), 200):
            chunk = words[k:k + 200]
            if len(chunk) >= 50:
                rows.append({**r.to_dict(), "segment": k // 200, "clean": " ".join(chunk)})
    else:
        rows.append({**r.to_dict(), "segment": 0})
seg = pd.DataFrame(rows)
stats["segments"] = len(seg)
print(seg.corpus.value_counts())

#| label: tokenize-lemmatize
from nltk.stem import WordNetLemmatizer
lem = WordNetLemmatizer()

COMPOUNDS = {"prompt builder": "prompt_builder", "agent builder": "agent_builder", "copilot studio": "copilot_studio",
             "data cloud": "data_cloud", "einstein copilot": "einstein_copilot", "trust layer": "trust_layer",
             "dynamics 365": "dynamics_365", "copilot for sales": "copilot_for_sales", "sales cloud": "sales_cloud",
             "service cloud": "service_cloud", "ai agents": "ai_agent", "ai agent": "ai_agent"}
CUSTOM_STOP = {"just", "like", "use", "using", "used", "get", "got", "know", "think", "want", "need", "make", "really",
               "thanks", "thank", "hi", "hello", "yes", "does", "did", "doing", "going", "way", "thing", "lot", "new",
               "also", "one", "help", "dont", "doesnt", "didnt", "isnt", "cant", "wont", "youre", "thats", "theres",
               "ive", "im", "salesforce", "hubspot", "microsoft", "com", "www", "https", "http", "amp", "nbsp", "etc",
               "said", "say"}
STOP = set(ENGLISH_STOP_WORDS) | CUSTOM_STOP

def lemmas(t):
    t = t.lower()
    for a, b in COMPOUNDS.items():
        t = t.replace(a, b)
    words = [w.replace("'", "") for w in re.findall(r"[a-z][a-z0-9_']*", t)]
    return [w if w in KEEP else lem.lemmatize(w) for w in words if w]

# Words whose lemma would change their meaning in this domain (e.g., "sales" -> "sale", "media" -> "medium")
KEEP = {"sales", "media", "analytics", "news", "business", "series", "always"}

seg["lemmas_all"] = seg.clean.map(lemmas)
seg["tokens"] = seg.lemmas_all.map(lambda ws: [w for w in ws if w not in STOP and len(w) > 2])
stats["raw_tokens"] = int(seg.clean.str.split().str.len().sum())
stats["clean_tokens"] = int(seg.tokens.str.len().sum())
stats["vocab"] = int(len(set(w for ts in seg.tokens for w in ts)))
print({k: stats[k] for k in ["segments", "raw_tokens", "clean_tokens", "vocab"]})

# Prepared documents for the R analyses
(seg.assign(lemma_text=seg.lemmas_all.map(" ".join), unit_id=seg.doc_id + "_" + seg.segment.astype(str))
    [["unit_id", "doc_id", "corpus", "platform", "month", "lemma_text"]]
    .to_csv(OUT / "prepared_units.csv", index=False))
df.groupby(["month", "corpus"]).size().unstack(fill_value=0).to_csv(OUT / "monthly.csv")

#| label: frequencies
freq = {}
for c, g in seg.groupby("corpus"):
    cnt = Counter(w for ts in g.tokens for w in ts); tot = sum(cnt.values())
    freq[c] = [(w, round(n / tot * 1000, 2)) for w, n in cnt.most_common(15)]
    bg = Counter(" ".join(b) for ts in g.tokens for b in zip(ts, ts[1:])); btot = sum(bg.values())
    freq[c + "_bigrams"] = [(b, round(n / btot * 1000, 2)) for b, n in bg.most_common(10)]
stats["freq"] = freq
for c in ["vendor", "practitioner"]:
    print(c, "words:", [w for w, _ in freq[c][:10]])
    print(c, "bigrams:", [b for b, _ in freq[c + "_bigrams"][:8]])

#| label: tfidf
grp = (seg[seg.platform != "multi"].groupby(["corpus", "platform"]).tokens
       .apply(lambda s: " ".join(" ".join(t) for t in s)).drop(index=("vendor", "hubspot")))
cv5 = CountVectorizer(token_pattern=r"\S+", min_df=5).fit(seg.tokens.map(" ".join))
tv = TfidfVectorizer(token_pattern=r"\S+", sublinear_tf=True, vocabulary=cv5.vocabulary_)
X = tv.fit_transform(grp.values)
tf = pd.DataFrame(X.toarray(), index=grp.index, columns=tv.get_feature_names_out())
diff = tf.loc["vendor"].mean() - tf.loc["practitioner"].mean()
top = pd.concat([
    pd.DataFrame({"corpus": "vendor", "term": diff.nlargest(10).index, "tfidf_diff": diff.nlargest(10).values}),
    pd.DataFrame({"corpus": "practitioner", "term": diff.nsmallest(10).index, "tfidf_diff": -diff.nsmallest(10).values}),
])
top.to_csv(OUT / "tfidf_top.csv", index=False)
print(top.to_string(index=False))

#| label: vader
from nltk.sentiment import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()
seg["compound"] = seg.clean.map(lambda t: sia.polarity_scores(t)["compound"])
vader = (seg[seg.platform != "multi"].groupby(["corpus", "platform"])
         .agg(units=("compound", "size"), mean_compound=("compound", "mean"),
              share_negative=("compound", lambda s: (s <= -0.05).mean()),
              share_positive=("compound", lambda s: (s >= 0.05).mean()))
         .round(3).reset_index())
vader.to_csv(OUT / "vader.csv", index=False)
print(vader.to_string(index=False))

seg.to_pickle(OUT/'seg.pkl'); df.to_pickle(OUT/'df.pkl')
