# From Organizing Vision to User Reality

**A text-mining comparison of vendor and practitioner discourse on AI-enabled CRM**
Lilian Mkandla · ITEC 724 Advanced Text Analytics (Dr. Derrick Cogburn) · American University · Fall 2026

This project compares how Salesforce, HubSpot and Microsoft promote the AI in their CRM products (Agentforce, Breeze, Dynamics 365 Copilot) with how administrators, developers and consultants discuss those features, March 2023 to October 2026. It follows all six CRISP-DM steps.

## Key findings

- **A large, persistent gap.** The Jensen-Shannon divergence between vendor and practitioner topic distributions is 0.40 (95% CI 0.38–0.44). It is driven by emphasis rather than vocabulary: vendors spread across 17 topics, while 76% of practitioner units fall into 3.
- **Trust is the most contested dimension.** 47% of practitioner trust sentences are negative, against 11% for vendors (55% among Salesforce practitioners).
- **Platforms differ.** HubSpot practitioners embrace most (33%) but talk about cost; Salesforce practitioners mostly experiment (43%).
- **The gap peaked** in 2025 Q1 (JSD 0.81), after the agentic launches, and then narrowed.
- **LLM vs. dictionary.** Agreement is moderate for cost (κ = 0.56) and weak for implicit dimensions. The LLM found evaluative themes that topic models missed.

## Repository layout

```
aicdc_data_collection.qmd     CRISP-DM 2: builds the corpus from APIs and feeds (Arctic Shift, Stack Exchange, Algolia, RSS, YouTube)
aicdc_preparation.qmd         CRISP-DM 2-3: data preparation and exploratory analyses (R + Python)
aicdc_final.qmd               CRISP-DM 1-6: ONE source for the final paper and the reproducibility document
_quarto.yml, _quarto-*.yml    render profiles (paper | repro)
data/processed/aicdc_corpus.csv   the corpus: 1,661 documents, 18 variables, usernames hashed
data/config/                  vendor URL and keynote lists used by the collection notebook
scripts/
  01_prepare.py               cleaning, segmentation, lemmatization, frequencies, tf-idf, VADER
  02_topics.py                BERTopic (joint k=20; practitioner-only k=6), NPMI-based choice of k
  03a_llm_sample.py           stratified sample of 300 practitioner units for LLM coding
  03_analysis.py              JSD + bootstrap, embeddings, dimension sentiment, kappa, stance, event windows
  04_figures.py               paper figures (and larger slide versions: `python scripts/04_figures.py slides`)
  paper/                      builds the HICSS .docx and regenerates aicdc_final.qmd from the paper text
outputs/                      every table the paper reports (CSV/JSON), LLM sample and codes
figures/                      paper figures (600 dpi)
llm_log/LLM_exploration_record.md   prompts, model, dates and outputs of all LLM use
paper/                        final paper (.docx, HICSS format)
```

## Reproduce

```bash
conda activate itec724
pip install -r requirements.txt
python -m spacy download en_core_web_md

# Paper (code hidden) and reproducibility document (code shown) from one source:
quarto render aicdc_final.qmd --profile paper
quarto render aicdc_final.qmd --profile repro
```

Run from this folder (the one holding `aicdc_final.qmd`). The full pipeline takes about 10 minutes on a laptop. The topic model uses fixed seeds (UMAP and k-means `random_state=42`). The LLM codes are read from `outputs/llm_codes_raw.txt` and are not regenerated (see `llm_log/`). If Windows Application Control blocks a package, the `outputs/` tables already hold every result, so the paper text and figures can be rebuilt with `python scripts/04_figures.py` alone.

To rebuild the corpus from scratch, render `aicdc_data_collection.qmd`. Raw API responses are cached in `data/raw/`, which is git-ignored because of its size.

## Data ethics

Only public content is used. Usernames are replaced by one-way salted hashes, and usernames and e-mail addresses inside texts are masked as `[USER]` and `[EMAIL]`. Posts are paraphrased, not quoted, in the paper and presentation.

## Method notes

- Document embeddings are tf-idf-weighted spaCy `en_core_web_md` word vectors with the common component removed (SIF; Arora et al., 2017), clustered with UMAP + k-means inside BERTopic. Transformer models could not be downloaded in the analysis environment; rerunning with `sentence-transformers/all-MiniLM-L6-v2` is listed as future work.
- JSD uses base-2 logarithms (0 = identical, 1 = no overlap). A split-half baseline shows the divergence that sampling noise alone produces.
- Sentiment is scored per sentence inside each dictionary dimension with VADER, not per post.
