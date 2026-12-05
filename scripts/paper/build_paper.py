# Rebuilds the paper from paper_content.py, reusing the HICSS styles, title block and 2-column layout of an existing copy
import copy, re, sys
from pathlib import Path
from docx import Document
from docx.shared import Inches
from docx.oxml.ns import qn
sys.path.insert(0, str(Path(__file__).parent))
import paper_content as C

SRC = "paper/Mkandla_Final_Paper.docx"; FIG = Path("figures")
OUTP = Path(sys.argv[1] if len(sys.argv) > 1 else "paper/Mkandla_Final_Paper_rebuilt.docx")
d = Document(SRC); body = d.element.body; P = d.paragraphs
W = qn

# --- template elements from the existing paper (styles and layout)
def find(pred): return next(p for p in P if pred(p))
T_title = P[0]
T_abs_head = find(lambda p: p.text.strip() == "Abstract")
T_abs = P[P.index(T_abs_head) + 1] if False else find(lambda p: p.text.startswith("Vendors promote"))
T_kw = find(lambda p: p.text.startswith("Keywords"))
T_h1 = find(lambda p: p.style.name == "Heading 1")
T_h2 = find(lambda p: p.style.name == "Heading 2")
T_body = find(lambda p: p.text.startswith("Since 2023"))
T_figp = next(p for p in P if p._p.find(".//" + W("w:drawing")) is not None)
T_cap = find(lambda p: p.text.startswith("Figure 1."))
T_tcap = find(lambda p: p.text.startswith("Table 1."))
T_ref = find(lambda p: p.text.startswith("Barbaresi"))
T_tbl = d.tables[1]._tbl
tmpl = {k: copy.deepcopy(v._p) for k, v in dict(h1=T_h1, h2=T_h2, body=T_body, figp=T_figp, cap=T_cap, tcap=T_tcap, ref=T_ref,
                                               abs_head=T_abs_head, abs=T_abs, kw=T_kw).items()}
tbl_tmpl = copy.deepcopy(T_tbl)

# title
for r in T_title.runs[1:]: r._r.getparent().remove(r._r)
T_title.runs[0].text = C.TITLE

# remove everything after the section-break paragraph (keep final sectPr)
children = list(body)
brk = next(i for i, el in enumerate(children) if el.tag == W("w:p") and el.find(".//" + W("w:sectPr")) is not None)
for el in children[brk + 1:]:
    if el.tag != W("w:sectPr"): body.remove(el)
final_sectPr = body.find(W("w:sectPr"))

def runs_of(p): return p.findall(W("w:r"))
def base_rpr(p):
    rs = [r for r in runs_of(p) if r.find(W("w:t")) is not None]
    rp = rs[-1].find(W("w:rPr")) if rs else None
    return copy.deepcopy(rp) if rp is not None else None

def make_par(key, text):
    p = copy.deepcopy(tmpl[key]); rpr = base_rpr(p)
    for r in list(p):
        if r.tag in (W("w:r"), W("w:hyperlink"), W("w:bookmarkStart"), W("w:bookmarkEnd"), W("w:proofErr")): p.remove(r)
    for seg in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not seg: continue
        bold, ital = seg.startswith("**"), (seg.startswith("*") and not seg.startswith("**"))
        t = seg.strip("*") if (bold or ital) else seg
        r = d.element.makeelement(W("w:r"), {})
        rp = copy.deepcopy(rpr) if rpr is not None else d.element.makeelement(W("w:rPr"), {})
        for tag in ("w:b", "w:bCs", "w:i", "w:iCs"):
            for e in rp.findall(W(tag)): rp.remove(e)
        if bold: rp.insert(0, d.element.makeelement(W("w:b"), {}))
        if ital or key == "abs": rp.insert(0, d.element.makeelement(W("w:i"), {}))
        r.append(rp)
        te = d.element.makeelement(W("w:t"), {qn("xml:space"): "preserve"}); te.text = t; r.append(te); p.append(r)
    final_sectPr.addprevious(p); return p

def make_fig(path, width):
    p = copy.deepcopy(tmpl["figp"])
    for r in list(p):
        if r.tag == W("w:r"): p.remove(r)
    final_sectPr.addprevious(p)
    from docx.text.paragraph import Paragraph
    Paragraph(p, d._body).add_run().add_picture(str(path), width=Inches(width))

def make_table(widths, rows):
    t = copy.deepcopy(tbl_tmpl)
    grid = t.find(W("w:tblGrid"))
    for g in list(grid): grid.remove(g)
    for w in widths: grid.append(d.element.makeelement(W("w:gridCol"), {W("w:w"): str(w)}))
    trs = t.findall(W("w:tr")); head_tr, body_tr = trs[0], trs[1]
    for tr in trs: t.remove(tr)
    def build(tr_t, cells, bold=False):
        tr = copy.deepcopy(tr_t); tcs = tr.findall(W("w:tc")); tc_t = tcs[1] if len(tcs) > 1 else tcs[0]
        for tc in tcs: tr.remove(tc)
        for j, (txt, w) in enumerate(zip(cells, widths)):
            tc = copy.deepcopy(tc_t)
            tc.find(W("w:tcPr")).find(W("w:tcW")).set(W("w:w"), str(w))
            ps = tc.findall(W("w:p"))
            for extra in ps[1:]: tc.remove(extra)
            p = ps[0]; rpr = base_rpr(p)
            for r in list(p):
                if r.tag == W("w:r"): p.remove(r)
            r = d.element.makeelement(W("w:r"), {}); rp = copy.deepcopy(rpr) if rpr is not None else d.element.makeelement(W("w:rPr"), {})
            for e in rp.findall(W("w:b")): rp.remove(e)
            if bold or (j == 0 and False): rp.insert(0, d.element.makeelement(W("w:b"), {}))
            r.append(rp); te = d.element.makeelement(W("w:t"), {qn("xml:space"): "preserve"}); te.text = txt; r.append(te); p.append(r)
            tr.append(tc)
        t.append(tr)
    build(head_tr, rows[0], bold=True)
    for row in rows[1:]: build(body_tr, row)
    trs_all = t.findall(W("w:tr"))
    for k, tr in enumerate(trs_all):
        trPr = tr.find(W("w:trPr"))
        if trPr is None:
            trPr = d.element.makeelement(W("w:trPr"), {}); tr.insert(0, trPr)
        trPr.append(d.element.makeelement(W("w:cantSplit"), {}))
        if k < len(trs_all) - 1:
            for pp in tr.iter(W("w:p")):
                pPr = pp.find(W("w:pPr"))
                if pPr is None:
                    pPr = d.element.makeelement(W("w:pPr"), {}); pp.insert(0, pPr)
                pPr.insert(0, d.element.makeelement(W("w:keepNext"), {}))
    tp = t.find(W("w:tblPr")); kids = list(tp)
    for e in kids: tp.remove(e)
    order = ["w:tblStyle","w:tblW","w:jc","w:tblBorders","w:tblLayout","w:tblCellMar","w:tblLook"]
    for tag in order:
        found = [e for e in kids if e.tag == W(tag)]
        if found: tp.append(found[-1])
    tp.find(W("w:tblW")).set(W("w:w"), str(sum(widths))); tp.find(W("w:tblW")).set(W("w:type"), "dxa")
    final_sectPr.addprevious(t)
    # small spacer paragraph after the table
    sp = copy.deepcopy(tmpl["body"])
    for r in list(sp):
        if r.tag == W("w:r"): sp.remove(r)
    final_sectPr.addprevious(sp)

# abstract and keywords
make_par("abs_head", "**Abstract**")
make_par("abs", C.ABSTRACT)
make_par("kw", "**Keywords:** " + C.KEYWORDS)
for b in C.B:
    k = b[0]
    if k in ("h1", "h2"): make_par(k, b[1])
    elif k == "p": make_par("body", b[1])
    elif k == "fig": make_fig(FIG / b[1], b[2]); make_par("cap", "**" + b[3] + "**")
    elif k == "table":
        cp = make_par("tcap", "**" + b[1] + "**"); pPr = cp.find(W("w:pPr"))
        if pPr is not None and pPr.find(W("w:keepNext")) is None: pPr.insert(0, d.element.makeelement(W("w:keepNext"), {}))
        make_table(b[2], b[3])
make_par("h1", "10. References")
for r in C.REFS: make_par("ref", r)
for pm in body.iter(W("w:pgMar")):
    if pm.get(W("w:gutter")) is None: pm.set(W("w:gutter"), "0")
d.core_properties.title = C.TITLE; d.core_properties.author = "Lilian Mkandla"
d.save(OUTP); print("saved", OUTP)
