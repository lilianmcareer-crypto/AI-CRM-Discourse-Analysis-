# Stratified random sample of practitioner units for LLM coding (run once; seed fixed)
import pandas as pd
seg = pd.read_pickle("outputs/seg.pkl"); seg["unit_id"] = seg.doc_id + "_" + seg.segment.astype(str)
p = seg[(seg.corpus == "practitioner") & (seg.platform != "multi")]
n = {"salesforce": 120, "hubspot": 120, "microsoft": 60}
s = pd.concat([p[p.platform == k].sample(v, random_state=724) for k, v in n.items()]).reset_index(drop=True)
s["text"] = s.apply(lambda r: ((str(r.title) + " | ") if isinstance(r.title, str) and r.title and r.title != "nan" else "") + r.clean, axis=1).str[:900]
s[["unit_id", "platform", "source", "source_type", "text"]].to_csv("outputs/llm_sample.csv", index=False)
with open("outputs/llm_sample.txt", "w") as f:            # numbered text given to the LLM
    for i, r in s.iterrows(): f.write(f"[{i}] ({r.platform}) {r.text}\n")
print(len(s), "units sampled")
