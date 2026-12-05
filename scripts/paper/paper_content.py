# Content of the final HICSS paper. Markup: **bold**, *italic*.
TITLE = "From Organizing Vision to User Reality: A Text-Mining Comparison of Vendor and Practitioner Discourse on AI-Enabled CRM"

ABSTRACT = ("Vendors promote generative and agentic artificial intelligence (AI) as transformative for customer relationship "
"management (CRM), but little is known about how these claims compare with practitioners' experience. Drawing on "
"organizing-vision theory, this study compares vendor and practitioner discourse on Salesforce Agentforce, HubSpot Breeze, "
"and Microsoft Dynamics 365 Copilot in a corpus of 1,636 public documents (4,478 analysis units) from March 2023 to "
"October 2026. Combining word frequencies, tf-idf, BERTopic, Jensen-Shannon divergence, word embeddings, a four-dimension "
"dictionary, sentence-level sentiment, and large language model (LLM) coding, the analysis finds a substantial and persistent discourse "
"gap (JSD = 0.40). Vendors spread their attention across industries, ecosystems, and trust assurances; practitioners "
"concentrate on configuration, errors, and cost. Trust is the most contested dimension: 47% of practitioner trust "
"sentences are negative, compared with 11% for vendors. The gap peaked in the first quarter of 2025, after the agentic launches, "
"and then narrowed. LLM coding agreed best with the dictionary on cost (kappa = 0.56) and captured evaluative themes "
"that topic models missed. The study makes organizing-vision theory measurable for enterprise AI and gives CRM adopters "
"evidence on where vendor promises diverge from practice.")
KEYWORDS = "AI-enabled CRM, organizing vision, discourse gap, text mining, large language models"

B = []  # body blocks
def h1(t): B.append(("h1", t))
def h2(t): B.append(("h2", t))
def p(t): B.append(("p", t))
def fig(path, w, cap): B.append(("fig", path, w, cap))
def table(cap, widths, rows): B.append(("table", cap, widths, rows))

h1("1. Introduction")
p("Since 2023 the three largest CRM vendors have embedded generative and agentic AI directly into their platforms. Microsoft "
  "announced Dynamics 365 Copilot in March 2023, Salesforce launched Agentforce in September 2024 as a platform of autonomous "
  "AI agents, and HubSpot introduced its Breeze agents the same month (HubSpot, 2024; Microsoft, 2023; Salesforce, 2024a). "
  "Vendors have since released new versions, governance features, and consumption-based pricing at a rapid pace "
  "(HubSpot, 2025; Salesforce, 2024b, 2025a, 2025b). They present these features as a transformation of how sales, service, "
  "and marketing work is done. Yet research on AI in CRM remains fragmented across technical, organizational, and relational "
  "levels (Ledro et al., 2022; Bessas & Herbadji, 2025), and industry analysts expect many agentic AI projects to be abandoned "
  "because of rising costs and unclear value (Gartner, 2025). Organizations therefore find it difficult to judge whether claims "
  "about autonomy and productivity become useful, affordable, and trusted capabilities.")
p("The central problem is a gap between promotional vision and situated experience. Vendors legitimate a new product category "
  "through benefit claims and showcase customers, whereas the administrators, developers, and consultants who implement CRM "
  "encounter data preparation, permissions, integration, pricing, and error handling. Because managers make sense of CRM "
  "through a wider community of vendors, consultants, and users, this discourse shapes adoption decisions (Firth & Lawrence, 2006).")
p("**Purpose.** The purpose of this study is to compare how vendors and practitioners describe AI-enabled CRM across Salesforce "
  "Agentforce, HubSpot Breeze, and Microsoft Dynamics 365 Copilot, and to identify where their discourses align, diverge, and "
  "change over time. The analysis focuses on four evaluation dimensions: usefulness, effort, cost, and trust. The study follows "
  "all six phases of the CRISP-DM process model (Chapman et al., 2000): business understanding (Sections 1-4), data understanding "
  "and preparation (Sections 5.1-5.2), modeling (Section 5.3), evaluation (Section 6), and deployment through a public, "
  "reproducible repository and recommendations (Sections 7-8).")
p("**Contributions.** Theoretically, the study extends organizing-vision research into enterprise generative AI by treating "
  "promotion and reception as measurable, platform-specific, and dynamic. Substantively, it shows that trust, not cost, is the "
  "most contested evaluation dimension. Methodologically, it offers a reproducible design that combines topic modeling, "
  "divergence measures, dictionaries, sentiment analysis, and LLM coding, and it tests where these methods agree.")

h1("2. Literature review")
h2("2.1. AI in customer relationship management")
p("Reviews of AI-enabled CRM describe a fast-growing but fragmented field that links intelligent capabilities to value creation "
  "only when data, processes, and integration conditions are in place (Ledro et al., 2022; Bessas & Herbadji, 2025). Most studies "
  "examine capabilities or firm outcomes; few examine how the people who configure and use these systems talk about them after launch.")
h2("2.2. Organizing visions and IT discourse")
p("Swanson and Ramiller (1997) define an organizing vision as a collective idea through which a community interprets, "
  "legitimates, and mobilizes an information-systems innovation. Vendors build legitimacy through claims about benefits, "
  "appropriateness, and familiarity (Pawlowski et al., 2006), and multivocal discourse in social media can shape how an innovation "
  "diffuses (Miranda et al., 2015). Communities can also reshape or fragment a promoted vision over time (Davidson et al., 2015). "
  "AI-CRM is still being stabilized: vendors alternately describe products as copilots, assistants, agents, or digital workers, "
  "each implying a different level of autonomy. Vendor-practitioner divergence is therefore treated as evidence of contested "
  "sensemaking rather than failed communication.")
h2("2.3. How practitioners evaluate AI-enabled CRM")
p("In a study of organizational users, CRM quality and satisfaction significantly shaped attitudes and intentions to use "
  "AI-integrated CRM, while compatibility had a more limited effect (Chatterjee et al., 2023). Interviews with CRM consultants "
  "identify perceived value, ease of use, trust in generated output, financial resources, governance, and data quality as conditions "
  "for AI readiness (Oscarsson & Rynefelt, 2025). Together these findings support four evaluation dimensions: usefulness, effort, "
  "cost, and trust. Trust in AI depends on transparency, reliability, and performance (Li & Hahn, 2022), and visible errors reduce "
  "reliance depending on when they occur (Kim et al., 2023). Practitioner references to hallucinations, incorrect answers, or "
  "human review are therefore treated as evidence of trust negotiation.")
h2("2.4. Text mining and LLMs as research instruments")
p("Topic models reveal themes at scale, but their validity depends on theoretical grounding and human validation (Eickhoff & "
  "Neuss, 2017). Neural topic models such as BERTopic cluster document embeddings and describe each cluster with class-based "
  "tf-idf (Grootendorst, 2022). LLMs can now annotate text with accuracy that rivals crowd workers on some tasks (Gilardi et al., "
  "2023), but their reliability varies by construct, so they are best used alongside established methods (Ziems et al., 2024). "
  "The gap this study addresses is the absence of a systematic, longitudinal comparison of vendor and practitioner discourse on "
  "enterprise generative AI that also tests how far LLM coding agrees with traditional text-mining methods.")

h1("3. Theoretical and conceptual framework")
p("The study combines organizing-vision theory with the four evaluation dimensions (Figure 1). Vendor discourse articulates an "
  "organizing vision through promises, use cases, autonomy claims, and legitimacy cues. The distance between this vision and "
  "practitioner discourse is the *discourse gap*, measured as divergence in themes and semantic distance. Practitioner evaluations "
  "along usefulness, effort, cost, and trust relate to an adoption stance of embracing, experimenting, resisting, or abandoning. "
  "Platform and time act as boundary conditions. Divergence is treated as evidence of contested sensemaking, not proof that "
  "discourse causes adoption.")
fig("fig1_framework.png", 2.2, "Figure 1. Conceptual framework")
p("Two working propositions guide the analysis. *P1:* vendor discourse emphasizes usefulness, autonomy, and trust assurances, "
  "whereas practitioner discourse emphasizes effort and cost. *P2:* the gap changes after launches and pricing events as "
  "practitioners gain hands-on experience.")

h1("4. Research questions")
p("Five research questions, each with operationalized sub-questions, translate the framework into measurable analyses. Table 1 " "maps each question to its analytical techniques.")
p("**RQ1.** What themes dominate vendor and practitioner discourse, and how do their theme distributions differ? (RQ1.1 most "
  "frequent words and bigrams; RQ1.2 distinguishing terms by tf-idf; RQ1.3 latent topics.)")
p("**RQ2.** How large is the vendor-practitioner discourse gap for each platform, and which themes account for it? (RQ2.1 "
  "Jensen-Shannon divergence of topic distributions with bootstrap intervals; RQ2.2 cosine similarity of document embeddings.)")
p("**RQ3.** How do practitioners evaluate AI-CRM in terms of usefulness, effort, cost, and trust, and how does this vary by "
  "platform? (RQ3.1 dictionary prevalence; RQ3.2 sentence-level sentiment by dimension; RQ3.3 adoption stance.)")
p("**RQ4.** How do divergence and evaluations change over time and after launches and pricing or governance events? (RQ4.1 "
  "quarterly divergence; RQ4.2 90-day before-after event windows.)")
p("**RQ5.** How closely do LLM-generated themes and codes agree with dictionary and topic-model results? (RQ5.1 Cohen's kappa "
  "between LLM and dictionary codes; RQ5.2 correspondence of LLM themes with BERTopic topics.)")
table("Table 1. Research questions and analytical techniques", [576, 3744], [
  ["RQ", "Main techniques"],
  ["RQ1", "Word frequencies, bigrams, tf-idf; BERTopic"],
  ["RQ2", "Jensen-Shannon divergence, bootstrap; word embeddings"],
  ["RQ3", "Four-dimension dictionary; sentence-level VADER; LLM stance coding"],
  ["RQ4", "Quarterly series; event windows"],
  ["RQ5", "LLM codes and themes vs. dictionary and BERTopic; kappa"],
])
p("Together, the techniques combine inductive (word frequencies, tf-idf, topic models), deductive (dictionary and lexicon-based sentiment), "
  "and generative-AI (LLM coding) approaches, so that each main finding can be checked against at least one other method. The study also "
  "introduces a discourse-gap index that links topic modeling and embeddings to organizing-vision theory.")

h1("5. Methodology")
p("All analyses are scripted in Quarto documents that combine Python and R, so the paper and a reproducibility document with all code shown "
  "are rendered from one source. Code, configuration files, and derived tables are available in a public GitHub repository.")
h2("5.1. Data collection")
p("The AI-CRM Discourse Corpus (AICDC) has two sub-corpora covering March 2023 to October 2026. The *vendor corpus* (528 "
  "documents; 647,813 words) contains newsroom and blog articles collected from vendor RSS feeds, launch press releases and product "
  "pages, and six keynote transcripts from YouTube. The *practitioner corpus* (1,133 documents; 131,811 words; 744 anonymized "
  "contributors) contains posts and comments from six platform subreddits retrieved through the Arctic Shift archive (Heitmann, "
  "n.d.), Salesforce Stack Exchange and Stack Overflow questions and answers through the Stack Exchange API (Stack Exchange, n.d.), "
  "and Hacker News items. A keyword dictionary of product names identifies AI-related documents and assigns each to a platform; "
  "generic AI vocabulary counts only inside a platform's own forum. By platform, the corpus holds 833 Salesforce, 520 HubSpot, and "
  "304 Microsoft documents, plus four that compare platforms. Every raw response is cached as JSON, article text was extracted with "
  "trafilatura (Barbaresi, 2021), and all sources share one 18-variable record structure. Coverage is uneven: HubSpot has only "
  "five vendor documents and Microsoft 114 practitioner documents, so HubSpot vendor results are reported with caution. Only public "
  "data are used; usernames are replaced by one-way hashed codes, and usernames and e-mail addresses inside texts are masked.")
h2("5.2. Data preparation")
p("URLs, code blocks, and markup were stripped. Non-English texts (19), one spam listing, and five code-heavy posts were removed, "
  "leaving 1,636 documents. Because vendor documents are far longer (median 1,006 versus 80 words), vendor texts over 300 words "
  "were split into 200-word segments, producing 4,478 analysis units (3,369 vendor, 1,109 practitioner). Texts were lowercased "
  "and tokenized, multi-word product names were joined (e.g., prompt_builder), tokens were lemmatized with NLTK's WordNet "
  "lemmatizer, and standard and custom stop words were removed, reducing 771,870 raw tokens to 403,596 content tokens with a "
  "vocabulary of 15,436 terms.")
h2("5.3. Modeling and analysis")
p("*Topics (RQ1.3).* BERTopic (Grootendorst, 2022) was fitted to all analysis units. Because the computing environment could not "
  "download transformer models, document embeddings were built from spaCy's 300-dimension en_core_web_md word vectors, weighted "
  "by tf-idf with the common component removed (Arora et al., 2017), reduced with UMAP (McInnes et al., 2018), and clustered with "
  "k-means. The number of topics was chosen by mean normalized pointwise mutual information (NPMI) coherence of each topic's top "
  "ten words (Bouma, 2009): k = 20 scored highest (0.164) among 10, 15, 20, 25, and 30. A second model fitted to practitioner units "
  "only selected six topics (NPMI 0.154). Topic labels were assigned by the author from top words and example units.")
p("*Gap (RQ2).* Topic shares were aggregated by sub-corpus and platform, and the Jensen-Shannon divergence (Lin, 1991) was "
  "computed with base-2 logarithms, so 0 means identical and 1 means no overlap. Ninety-five percent intervals come from 1,000 "
  "bootstrap resamples of units, and a split-half baseline (random halves of the vendor corpus) shows the divergence expected "
  "from sampling noise alone. Each topic's contribution to the divergence identifies which themes drive the gap. Semantic "
  "similarity was measured as the cosine similarity of tf-idf-weighted embedding centroids and of 4,000 randomly paired units.")
p("*Evaluations (RQ3).* The four-dimension dictionary developed for this study (quanteda; 59 terms and phrases) was applied to "
  "lemmatized units and to each sentence of 4+ words. Each matching sentence received a VADER compound score (Hutto & Gilbert, "
  "2014), giving sentiment *within* each dimension rather than for whole posts. Vendor and practitioner sentiment was compared "
  "with Mann-Whitney tests.")
p("*LLM coding (RQ3.3, RQ5).* A stratified random sample of 300 practitioner units (120 Salesforce, 120 HubSpot, 60 Microsoft) "
  "was coded by an LLM (Claude Opus 5.5, Anthropic, accessed 3 December 2026) with a fixed codebook: for each of the four "
  "dimensions, whether the post substantively evaluates or discusses that aspect of the AI feature (1/0), and the author's "
  "adoption stance toward the AI feature (embracing, experimenting, resisting, abandoning, or no stance). The LLM also induced "
  "themes from the sample and from 40 random vendor units. Agreement with the dictionary was measured with Cohen's (1960) kappa "
  "and interpreted with Landis and Koch's (1977) bands. The full prompt, model, date, and outputs are logged in the repository.")
p("*Time (RQ4).* Divergence was computed by quarter (quarters with at least 30 units on each side). For six events (Agentforce "
  "and Breeze launches, Agentforce 2.0, HubSpot and Salesforce credit pricing, Agentforce 3, and the extension of HubSpot credits) "
  "practitioner units on the affected platforms were compared in 90-day windows before and after the event.")

h1("6. Findings")
h2("6.1. RQ1: Themes in vendor and practitioner discourse")
p("Both sub-corpora share core vocabulary (data, agent, time, sales), which confirms that they discuss the same products, but "
  "their most frequent bigrams differ. Vendor bigrams describe markets and value (customer service, real time, agentic enterprise, "
  "contact center), whereas practitioner bigrams describe configuration (prompt template, permission set, data library, apex "
  "class). The tf-idf comparison shows two registers: vendor language is executive and market-facing (satisfaction, Gartner, "
  "president, retailer), and practitioner language is technical and conversational (property, json, api, imo, kinda).")
p("The joint topic model makes this difference structural (Figure 2). Three topics hold 76% of practitioner units: "
  "conversational experience (34%), technical development and errors (24%), and content, email, and prompts (18%). Vendor units "
  "spread across 17 topics, and no single topic exceeds 9.3% (supply chain and ERP). Topics such as life sciences, commerce, "
  "partner ecosystems, and trust, security, and governance are almost absent from practitioner discourse.")
fig("fig2_topic_shares.png", 3.0, "Figure 2. Topic shares for the ten topics that contribute most to the divergence")
p("The practitioner-only model separates six themes (Table 2). Agent configuration (records, instructions, topics, permissions, "
  "actions) and technical errors together hold 31% of practitioner units, and a distinct cost and credits theme appears, 45% "
  "of which comes from HubSpot.")
table("Table 2. Practitioner topics (practitioner-only BERTopic, k = 6)", [1584, 1872, 864], [
  ["Topic", "Top terms", "Units (HS/MS/SF)"],
  ["Experience and opinion", "actually, time, real, work, email, feel", "285 (162/13/110)"],
  ["Sales and marketing tools", "sales, marketing, data, platform, tool, media", "242 (129/42/69)"],
  ["Technical errors", "org, file, metadata, error, api, apex", "177 (47/7/123)"],
  ["Agent configuration", "record, case, copilot, instruction, topic, permission", "168 (70/24/72)"],
  ["Cost and credits", "time, cost, company, month, credit, contact", "128 (57/15/56)"],
  ["Certification and learning", "exam, question, post, certification, prep", "109 (49/4/56)"],
])
h2("6.2. RQ2: Size and sources of the discourse gap")
p("The gap is large and well above noise (Figure 3a). Overall JSD is 0.40 (95% CI 0.38-0.44) against a split-half baseline of "
  "0.004. Microsoft shows the largest gap (0.45, CI 0.40-0.58) and Salesforce a similar one (0.40, CI 0.37-0.45). HubSpot's "
  "value (0.17) cannot be interpreted, because its 54 vendor units produce a baseline (0.21) higher than the estimate. Three "
  "practitioner-heavy topics account for 52% of the divergence; on the vendor side, supply chain and ERP (9%), workforce and "
  "public sector (6%), and trust, security, and governance (5%) contribute most.")
fig("fig3_gap.png", 3.0, "Figure 3. Discourse gap (JSD) by platform with 95% bootstrap intervals and by quarter (HubSpot, marked with an asterisk, has only 54 vendor units)")
p("Embeddings show that the gap is one of emphasis rather than vocabulary. Vendor and practitioner centroids are almost "
  "parallel (cosine 0.98), and randomly paired vendor-practitioner units (0.81) are about as similar as two practitioner units "
  "(0.77), though less similar than two vendor units (0.90). Salesforce pairs are the least similar (0.80) and HubSpot pairs the "
  "most similar (0.84). The two sides draw on the same semantic space but allocate attention very differently.")
h2("6.3. RQ3: Practitioner evaluations")
p("*Prevalence (RQ3.1).* Effort is the dimension practitioners mention most: 38% of Salesforce and 41% of HubSpot practitioner "
  "units contain effort terms. Platforms differ on the other dimensions: trust terms appear in 26% of Salesforce units but 12% of "
  "HubSpot units, while cost terms appear in 18% of HubSpot units but 9% of Salesforce units. Per 1,000 words, practitioners "
  "mention cost nearly twice as often as vendors (3.0 versus 1.7), and vendors use more than twice as much trust language (6.9 "
  "versus 3.0), consistent with P1.")
p("*Sentiment by dimension (RQ3.2).* Sentence-level scoring of 1,821 practitioner and 10,816 vendor dimension sentences reveals "
  "where the tone gap lies (Figure 4). Practitioners are more negative on every dimension (all p < .01), but the difference is "
  "largest for trust: 47% of practitioner trust sentences are negative (mean compound 0.01), against 11% of vendor trust "
  "sentences (mean 0.43). Salesforce practitioners are the most negative on trust (55% negative, mean -0.10) and effort (21% "
  "negative, versus 7% for HubSpot). Cost is the second most negative dimension for practitioners (18%).")
fig("fig4_dimension_sentiment.png", 3.0, "Figure 4. Share of negative sentences by evaluation dimension")
p("*Adoption stance (RQ3.3).* In the LLM-coded sample, 21% of posts embrace an AI feature, 32% describe experimenting with "
  "it, 16% resist it, and 1% report abandoning it; 30% take no stance (Figure 5). Stance differs by platform (chi-square(4) = "
  "25.6, p < .001, excluding no stance). HubSpot practitioners embrace most (33%), Salesforce practitioners mostly experiment "
  "(43%) and rarely embrace (9%), and Microsoft falls between. Stance is tied to dimensions: 92% of embracing posts discuss "
  "usefulness, 78% of experimenting posts discuss effort, and resisting posts most often dispute usefulness (62%) and raise cost "
  "(28%, versus 6% of embracing posts).")
fig("fig5_stance.png", 3.0, "Figure 5. Adoption stance by platform (LLM-coded sample, n = 300)")
h2("6.4. RQ4: Change over time and after events")
p("The gap moves with the launch cycle (Figure 3b). Quarterly JSD was 0.47 and 0.38 in the two quarters around the September "
  "2024 launches, rose to a peak of 0.81 in the first quarter of 2025, when practitioner discussion of hands-on configuration "
  "surged while vendor output was still low, and then settled between 0.45 and 0.65 through 2026 as vendor output grew and practitioner volume eased.")
table("Table 3. Practitioner discourse 90 days before and after events", [1512, 720, 1008, 1080], [
  ["Event (platform)", "Units (before / after)", "Mean sentiment", "Mentions"],
  ["Agentforce & Breeze launch (SF+HS)", "55 / 61", "0.69 → 0.56", "Cost 9→13%"],
  ["Agentforce 2.0 (SF)", "28 / 74", "0.48 → 0.30", "Trust 11→28%"],
  ["HubSpot credits (HS)", "54 / 94", "0.68 → 0.60", "Cost 17→22%"],
  ["Flex Credits (SF)", "52 / 38", "0.54 → 0.41", "Cost 8→11%"],
  ["Agentforce 3 (SF)", "43 / 47", "0.57 → 0.33", "Trust 28→21%"],
  ["Credits extended (HS)", "106 / 171", "0.63 → 0.63", "Trust 8→16%"],
])
p("Event windows point in a consistent direction but are not statistically significant (Table 3). Mean practitioner sentiment "
  "fell after all four Salesforce events, most sharply after Agentforce 3 (0.57 to 0.33, p = .07), and pricing events were "
  "followed by more cost talk on the affected platform. Across the whole period, the share of negative practitioner units rose from "
  "9% before the launches to 15% after, although mean sentiment did not change significantly (p = .61) and shows no monotonic "
  "trend. P2 is therefore partly supported: the gap changes with the launch cycle, but individual events have small, "
  "imprecisely estimated effects.")
h2("6.5. RQ5: Agreement between LLM coding and NLP methods")
p("LLM and dictionary codes agree on 63-90% of posts, but chance-corrected agreement varies by dimension (Table 4). Agreement is "
  "moderate for cost (kappa = 0.56), fair for trust (0.36) and usefulness (0.21), and slight for effort (0.20). Cost has a "
  "small, explicit vocabulary (price, license, credits); usefulness and effort are often implied, as when a technical question "
  "implies effort without using effort words, or when words like *value* and *integrate* appear in non-evaluative contexts.")
table("Table 4. Agreement between LLM and dictionary codes (n = 300)", [1008, 864, 936, 864, 648], [
  ["Dimension", "LLM coded", "Dictionary coded", "Agree", "Kappa"],
  ["Usefulness", "123", "96", "63%", "0.21"],
  ["Effort", "112", "105", "63%", "0.20"],
  ["Cost", "36", "45", "90%", "0.56"],
  ["Trust", "38", "47", "84%", "0.36"],
])
p("LLM codes also line up with the practitioner topics: 39% of posts in the cost and credits topic are LLM-coded as cost, "
  "against 4-15% in other topics, and 78% of posts in the technical-errors topic are coded as effort. Of the nine practitioner "
  "themes induced by the LLM (Table 5), five have a clear topic counterpart (agent configuration and troubleshooting; credits and pricing; "
  "third-party AI tools; careers and certification; and, partly, narrow productivity wins). Four do not: skepticism about value and hype, "
  "output accuracy and the need for human review, data quality as a prerequisite, and confusion over product naming. Of seven "
  "vendor themes, six match topics; only competitive migration (Salesforce to Dynamics 365) does not. Topic models capture "
  "*what* is discussed; the LLM additionally captures *how* it is judged, through evaluative frames that cut across topical vocabulary.")

table("Table 5. LLM-induced themes and their BERTopic counterparts", [1872, 1584, 864], [
  ["LLM theme", "Closest topic", "Match"],
  ["Practitioner: agent configuration and troubleshooting", "Technical errors; Agent configuration", "Yes"],
  ["Practitioner: credits, licensing, and pricing opacity", "Cost and credits", "Yes"],
  ["Practitioner: third-party AI tools as alternatives", "Sales and marketing tools", "Yes"],
  ["Practitioner: careers and certification", "Certification and learning", "Yes"],
  ["Practitioner: narrow productivity wins", "Sales and marketing tools; Experience", "Partly"],
  ["Practitioner: skepticism about value and hype", "(spread across topics)", "No"],
  ["Practitioner: output accuracy and human review", "(spread across topics)", "No"],
  ["Practitioner: data quality as a prerequisite", "(spread across topics)", "No"],
  ["Practitioner: product naming confusion", "(none)", "No"],
  ["Vendor: agentic transformation and future of work", "Future-of-work vision; Workforce", "Yes"],
  ["Vendor: customer proof and quantified outcomes", "Keynote showcase; Financial results", "Yes"],
  ["Vendor: trust and responsible AI assurances", "Trust, security & governance", "Yes"],
  ["Vendor: data unification, ecosystem, interoperability", "Data integration & MCP; Partner ecosystem", "Yes"],
  ["Vendor: industry solutions", "Commerce; Life sciences; Supply chain", "Yes"],
  ["Vendor: seller and service productivity features", "Copilot release waves; Conversational agents", "Yes"],
  ["Vendor: competitive migration to Dynamics 365", "(none)", "No"],
])

h1("7. Discussion and recommendations")
p("The findings support P1 with one important refinement. Vendors do emphasize usefulness and trust and practitioners effort and "
  "cost, but trust means different things on each side. Vendors frame trust as an institutional assurance, discussed in its own "
  "topic about governance, security, and responsible AI. Practitioners rarely discuss trust in the abstract; they meet it inside "
  "configuration threads, as planner errors, ignored instructions, nondeterministic agents, or the need for traceability and "
  "rollback, and they describe it more negatively than any other dimension. In organizing-vision terms, practitioners do not "
  "reject the vision; they reframe its central legitimacy claim from *trust us* to *verify it*. The rise and partial fall of "
  "the gap after the 2024 launches is consistent with a community catching up with a vision through hands-on sensemaking "
  "(Davidson et al., 2015; Swanson & Ramiller, 1997).")
p("Platforms differ in ways that matter for adopters. Salesforce discourse is engineering-heavy: practitioners mostly experiment, "
  "rarely embrace, and are most negative about trust and effort. HubSpot practitioners are the most positive, but cost is "
  "central, and much of it concerns the opacity of credit-based pricing. Microsoft shows the largest topical gap, and its "
  "practitioners also question the proliferation of Copilot brands. These patterns describe discourse, not product performance.")
p("**Recommendations for adopters.** Treat vendor trust claims as testable: pilot agents in sandboxes, log every agent action, "
  "and limit write permissions before production use. Forecast credit consumption before committing to consumption pricing, and "
  "budget for configuration effort, which dominates practitioner discussion. **Recommendations for vendors.** Publish "
  "transparent cost-per-action information, document where agent instructions and topics take effect, and provide observability "
  "and rollback tools; these are the concerns practitioners raise most. **Recommendations for researchers.** Combine methods: "
  "dictionaries work for explicit constructs such as cost, LLM coding is needed for implicit evaluations, and topic models "
  "are best suited to mapping attention.")

h1("8. Limitations and future research")
p("Vendor texts are strategic and practitioner posts self-selected, so findings describe discourse, not adoption or performance. "
  "HubSpot vendor and Microsoft practitioner coverage is thin. The embeddings use static word vectors rather than transformer "
  "models, and the LLM codes were not yet validated against human coders; kappa therefore measures LLM-dictionary agreement, not "
  "accuracy. Event windows are short and do not control for concurrent events.")
p("Future research should (1) validate the LLM codes on a human-coded subsample and compare several LLMs; (2) add earnings-call "
  "transcripts, the HubSpot Community, and Microsoft Dynamics Community forums to balance coverage; (3) re-estimate topics with "
  "transformer sentence embeddings and aspect-based sentiment models; (4) extend the series to support interrupted time-series "
  "designs; (5) link discourse to adoption outcomes through surveys or interviews with administrators and consultants; and "
  "(6) compare other enterprise AI categories, such as ERP and IT service management, to test whether the trust reframing generalizes.")

h1("9. Conclusion")
p("Vendors and practitioners talk about the same AI-CRM products in the same vocabulary but attend to different things. Vendors "
  "describe industries, ecosystems, and assurances; practitioners describe configuration, errors, and credits, and they are most "
  "critical where vendors are most confident: trust. Measuring this gap makes the organizing vision of enterprise AI observable, "
  "and it gives organizations a clearer picture of what adoption involves in practice.")

REFS = [
"Arora, S., Liang, Y., & Ma, T. (2017). A simple but tough-to-beat baseline for sentence embeddings. In *Proceedings of the 5th International Conference on Learning Representations*.",
"Barbaresi, A. (2021). Trafilatura: A web scraping library and command-line tool for text discovery and extraction. In *Proceedings of the 59th Annual Meeting of the Association for Computational Linguistics: System Demonstrations* (pp. 122-131).",
"Bessas, H., & Herbadji, A. (2025). Artificial intelligence and the reconfiguration of customer relationship management: An integrated theoretical framework of intelligent capabilities, value creation, and integration conditions. *Lex Localis - Journal of Local Self-Government, 23*(11), 1654-1661. https://doi.org/10.52152/2d5bmn67",
"Bouma, G. (2009). Normalized (pointwise) mutual information in collocation extraction. In *Proceedings of the Biennial GSCL Conference* (pp. 31-40).",
"Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.",
"Chatterjee, S., Rana, N. P., Khorana, S., Mikalef, P., & Sharma, A. (2023). Assessing organizational users' intentions and behavior to AI integrated CRM systems: A meta-UTAUT approach. *Information Systems Frontiers, 25*(4), 1299-1313. https://doi.org/10.1007/s10796-021-10181-1",
"Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37-46.",
"Davidson, E., Osterlund, C., & Flaherty, M. G. (2015). Drift and shift in the organizing vision career for personal health records: An investigation of innovation discourse dynamics. *Information and Organization, 25*(4). https://doi.org/10.1016/j.infoandorg.2015.08.001",
"Eickhoff, M., & Neuss, N. (2017). Topic modelling methodology: Its use in information systems and other managerial disciplines. In *Proceedings of the 25th European Conference on Information Systems* (pp. 1327-1347).",
"Firth, D., & Lawrence, C. (2006). An institutional perspective on customer relationship management. *Journal of Information Technology Theory and Application, 8*(1), Article 4.",
"Gartner. (2025, June 25). *Gartner predicts over 40% of agentic AI projects will be canceled by end of 2027* [Press release].",
"Gilardi, F., Alizadeh, M., & Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. *Proceedings of the National Academy of Sciences, 120*(30), e2305016120. https://doi.org/10.1073/pnas.2305016120",
"Grootendorst, M. (2022). *BERTopic: Neural topic modeling with a class-based TF-IDF procedure* (arXiv:2203.05794). arXiv. https://doi.org/10.48550/arXiv.2203.05794",
"Heitmann, A. (n.d.). *Arctic Shift* [Computer software]. GitHub. https://github.com/ArthurHeitmann/arctic_shift",
"HubSpot. (2024, September 18). *HubSpot launches new AI, Breeze, plus hundreds of product updates at INBOUND 2024* [Press release].",
"HubSpot. (2025, May 8). *Expanding access to Breeze Customer Agent with HubSpot Credits* [Press release].",
"Hutto, C., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment analysis of social media text. In *Proceedings of the International AAAI Conference on Web and Social Media, 8*(1), 216-225.",
"Kim, A., Yang, M., & Zhang, J. (2023). When algorithms err: Differential impact of early vs. late errors on users' reliance on algorithms. *ACM Transactions on Computer-Human Interaction, 30*(1), 1-36. https://doi.org/10.1145/3557889",
"Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159-174.",
"Ledro, C., Nosella, A., & Vinelli, A. (2022). Artificial intelligence in customer relationship management: Literature review and future research directions. *Journal of Business & Industrial Marketing*. https://doi.org/10.1108/JBIM-07-2021-0332",
"Li, Y., & Hahn, J. (2022). Review of research on human trust in artificial intelligence. In *Proceedings of the 43rd International Conference on Information Systems*.",
"Lin, J. (1991). Divergence measures based on the Shannon entropy. *IEEE Transactions on Information Theory, 37*(1), 145-151.",
"McInnes, L., Healy, J., & Melville, J. (2018). *UMAP: Uniform manifold approximation and projection for dimension reduction* (arXiv:1802.03426). arXiv.",
"Microsoft. (2023, March 6). *Introducing Microsoft Dynamics 365 Copilot, the world's first copilot in both CRM and ERP* [Blog post].",
"Miranda, S. M., Kim, I., & Summers, J. D. (2015). Jamming with social media: How cognitive structuring of organizing vision facets affects IT innovation diffusion. *MIS Quarterly, 39*(3), 591-614. https://doi.org/10.25300/MISQ/2015/39.3.04",
"Oscarsson, S., & Rynefelt, E. (2025). *Ready or not, here AI come: Exploring readiness for AI in CRM contexts* [Master's thesis, Uppsala University].",
"Pawlowski, S. D., Kaganer, E., & Wiley-Patton, S. (2006). Building legitimacy for IT innovations: Organizing visions and discursive strategies of legitimacy. *Academy of Management Proceedings, 2006*(1). https://doi.org/10.5465/ambpp.2006.27169069",
"Salesforce. (2024a, September 12). *Salesforce unveils Agentforce: What AI was meant to be* [Press release].",
"Salesforce. (2024b, December 17). *Introducing Agentforce 2.0: The digital labor platform for building a limitless workforce* [Press release].",
"Salesforce. (2025a, May 15). *Salesforce introduces new flexible Agentforce pricing to accelerate the digital labor revolution* [Press release].",
"Salesforce. (2025b, June 23). *Salesforce launches Agentforce 3 to solve the biggest blockers to scaling AI agents: Visibility and control* [Press release].",
"Stack Exchange. (n.d.). *Stack Exchange API v2.3*. https://api.stackexchange.com/docs",
"Swanson, E. B., & Ramiller, N. C. (1997). The organizing vision in information systems innovation. *Organization Science, 8*(5), 458-474. https://doi.org/10.1287/orsc.8.5.458",
"Ziems, C., Held, W., Shaikh, O., Chen, J., Zhang, Z., & Yang, D. (2024). Can large language models transform computational social science? *Computational Linguistics, 50*(1), 237-291. https://doi.org/10.1162/coli_a_00502",
]
