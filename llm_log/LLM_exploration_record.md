# LLM exploration record

This record documents every use of a large language model (LLM) in the analysis, for transparency and reproducibility: the prompt, the model, the date, and the output.

| Item | Value |
|---|---|
| Model | Claude Opus 5.5 (Anthropic), used through Claude (claude.ai) |
| Date | 3–4 December 2026 |
| Role | Coder (RQ3.3, RQ5.1) and theme inducer (RQ5.2); also assisted with code and drafting |
| Temperature / settings | Chat interface defaults (not user-adjustable) |

## 1. Coding the practitioner sample (RQ3.3, RQ5.1)

**Input.** `outputs/llm_sample.txt`: 300 practitioner units drawn by `scripts/03a_llm_sample.py` (stratified: 120 Salesforce, 120 HubSpot, 60 Microsoft; seed 724), each numbered `[i] (platform) text` and cut to 900 characters.

**Prompt (codebook).**

> You are coding posts from CRM practitioners (administrators, developers, consultants, users) about AI features in Salesforce (Agentforce, Einstein), HubSpot (Breeze, ChatSpot) and Microsoft Dynamics 365 (Copilot). For each numbered post, give five codes.
>
> Dimensions: write 1 if the post substantively evaluates or discusses that aspect of the AI or CRM feature, else 0, in this order:
> - **U, usefulness**: value, productivity, time saved, whether it helps or works for the task
> - **E, effort**: setting up, configuring, implementing, integrating, deploying or troubleshooting; how-to questions about building with the feature
> - **C, cost**: price, licences, credits, usage limits, budget, subscriptions
> - **T, trust**: accuracy, hallucination, errors in output, reliability, security, privacy, governance, control, human review
>
> Stance: the author's adoption stance toward the AI feature, one letter:
> - **E, embracing**: positive about using it, recommends it, reports benefits
> - **X, experimenting**: trying, building, piloting or asking how to make it work
> - **R, resisting**: skeptical, critical, reluctant, or prefers alternatives
> - **A, abandoning**: stopped using it or switched away
> - **N, no stance**: the post takes no position on the AI feature (for example, career advice, unrelated technical help, announcements)
>
> Output one line per post: `<number> <UECT as four digits> <stance letter>`, for example `17 0100 X`.

**Output.** `outputs/llm_codes_raw.txt` (300 lines), joined to the sample in `outputs/llm_coded_sample.csv` by `scripts/03_analysis.py`.

**Use and verification.** LLM codes were compared with dictionary codes (Cohen's kappa, `outputs/llm_dictionary_agreement.csv`) and cross-tabulated with practitioner topics (`outputs/llm_dims_by_practitioner_topic.csv`). They have **not yet** been validated against human coders, so kappa measures LLM–dictionary agreement, not accuracy (paper, Section 8). Suggested check: hand-code 50–100 rows of `outputs/llm_coded_sample.csv` blind to the LLM columns and report human–LLM kappa.

## 2. Inducing themes (RQ5.2)

**Prompt.**

> Read these posts and list the recurring themes, each with a short label and a one-line description. Do not use the topic-model output.

Applied to the 300 practitioner units above and to 40 random vendor units (`seg[seg.corpus=="vendor"].sample(40, random_state=724)`, first 420 characters each).

**Output: practitioner themes (9).**
1. Agent configuration and deployment troubleshooting (metadata, permissions, API, errors)
2. Skepticism about value and hype ("sales speech", "vaporware", "half-baked")
3. Credits, licensing and pricing opacity
4. Third-party AI tools as alternatives or complements to native AI
5. Output quality, accuracy and the need for human review or guardrails
6. Careers, certification and learning in an AI-shifting ecosystem
7. Productivity wins in narrow use cases (summaries, meeting prep, content remix)
8. Data quality and integration as prerequisites for AI
9. Branding and naming confusion (especially Copilot)

**Output: vendor themes (7).**
1. Agentic transformation and the future of work
2. Customer proof stories and quantified outcomes
3. Trust, responsible AI and governance assurances
4. Data unification, partner ecosystem and interoperability (MCP, A2A)
5. Industry solutions (retail, life sciences, public sector, supply chain)
6. Productivity features for sellers and service representatives
7. Competitive migration (Salesforce to Dynamics 365)

**Comparison.** The author mapped the themes to BERTopic topics (paper, Table 5): 5 of 9 practitioner themes and 6 of 7 vendor themes have a topic counterpart.

## 3. Assistance with code and writing

Claude helped write and debug the Python and R code in `scripts/` and the Quarto documents, produce the figures, and draft the paper and presentation from the author's research design, earlier drafts and results. All numbers in the paper come from the files in `outputs/`, which the code regenerates.
