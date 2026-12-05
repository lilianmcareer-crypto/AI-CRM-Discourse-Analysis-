# Generates aicdc_final.qmd: the paper's text + the analysis code, one source for two renders
import re, sys
sys.path.insert(0, "scripts/paper"); import paper_content as C
def md(t): return t  # paper markup (**bold**, *italic*) is already Markdown
def chunk(label, code, lang="python", opts=""):
    return f"```{{{lang}}}\n#| label: {label}\n{opts}{code.strip()}\n```\n\n"
def script_chunks(path, prefix):
    s = open(path).read()
    parts = re.split(r"^# (?:-{3,}|=+) ?(.*?) ?-*$", s, flags=re.M)
    out = chunk(f"{prefix}-0", parts[0])
    for i in range(1, len(parts), 2):
        out += chunk(f"{prefix}-{(i+1)//2}", f"# {parts[i]}\n" + parts[i+1])
    return out
prep = open("scripts/01_prepare.py").read().replace('DATA = Path("data")', 'DATA = Path("data/processed")')
prep_chunks = "".join(chunk(f"prep-{m[0].replace('#| label: ','').strip()}", m[1]) for m in
                      re.findall(r"(#\| label: [^\n]+)\n(.*?)(?=\n#\| label: |\Z)", prep, re.S))
Y = '''---
title: "{title}"
author:
  - name: Lilian Mkandla
    affiliation: American University, Kogod School of Business
    email: lilianm.career@gmail.com
date: 2026-12-04
abstract: |
  {abstract}
keywords: [{kw}]
engine: knitr
bibliography-free: true
---

```{{r}}
#| label: setup
#| include: false
# One source, two documents (see _quarto.yml):
#   quarto render aicdc_final.qmd --profile paper   -> polished paper, code and console output hidden
#   quarto render aicdc_final.qmd --profile repro   -> reproducibility document, all code and output shown
repro <- identical(Sys.getenv("QUARTO_PROFILE"), "repro")
knitr::opts_chunk$set(echo = repro, results = if (repro) "markup" else "hide",
                      warning = FALSE, message = FALSE, cache = TRUE)
library(reticulate)
if (nzchar(Sys.getenv("AICDC_PYTHON"))) use_python(Sys.getenv("AICDC_PYTHON"), required = TRUE) else use_condaenv("itec724", required = TRUE)
```

'''.format(title=C.TITLE, abstract=C.ABSTRACT, kw=", ".join(C.KEYWORDS.split(", ")))
body = []
tables_md = lambda rows: "| " + " | ".join(rows[0]) + " |\n|" + "---|"*len(rows[0]) + "\n" + "".join("| " + " | ".join(r) + " |\n" for r in rows[1:]) + "\n"
inserted = set()
for b in C.B:
    k = b[0]
    if k == "h1": body.append("# " + re.sub(r"^\d+\.\s*", "", b[1]) + "\n\n")
    elif k == "h2": body.append("## " + re.sub(r"^\d+\.\d+\.\s*", "", b[1]) + "\n\n")
    elif k == "p": body.append(md(b[1]) + "\n\n")
    elif k == "fig": body.append(f"![{b[3].split('. ',1)[1]}](figures/{b[1]}){{#fig-{b[1].split('_')[0]} width=80%}}\n\n")
    elif k == "table": body.append(f": {b[1].split('. ',1)[1]}\n\n" + tables_md(b[3]))
    # insert the code after the methods subsections it describes
    if k == "p" and b[1].startswith("URLs, code blocks") and "prep" not in inserted:
        body.append("::: {.content-visible when-profile=\"repro\"}\n### Code: data preparation (CRISP-DM 3)\n:::\n\n" + prep_chunks
                    + "```{python}\n#| label: prep-save\nseg.to_pickle(OUT/'seg.pkl'); df.to_pickle(OUT/'df.pkl')\n```\n\n"); inserted.add("prep")
    if k == "p" and b[1].startswith("*Time (RQ4).*") and "model" not in inserted:
        body.append("::: {.content-visible when-profile=\"repro\"}\n### Code: modeling (CRISP-DM 4)\n:::\n\n"
            + chunk("topics-joint", 'import sys\nsys.argv = ["02_topics.py"]\nexec(open("scripts/02_topics.py").read())')
            + chunk("topics-practitioner", 'sys.argv = ["02_topics.py", "practitioner"]\nexec(open("scripts/02_topics.py").read())')
            + chunk("llm-sample", 'exec(open("scripts/03a_llm_sample.py").read())')
            + "::: {.content-visible when-profile=\"repro\"}\n### Code: evaluation (CRISP-DM 5)\n"
              "The LLM codes are read from `outputs/llm_codes_raw.txt`, recorded as described in `llm_log/LLM_exploration_record.md`; "
              "they are not regenerated on render.\n:::\n\n"
            + script_chunks("scripts/03_analysis.py", "eval")
            + chunk("figures", 'exec(open("scripts/04_figures.py").read())')); inserted.add("model")
body.append("# References\n\n" + "".join(r + "\n\n" for r in C.REFS))
open("aicdc_final.qmd", "w").write(Y + "".join(body))
print("chunks:", (Y + "".join(body)).count("```{"))
