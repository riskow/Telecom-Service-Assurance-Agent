"""Build the concise Phase 4 Word report and its workflow diagrams."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "Phase_04_Add_Knowledge_and_Retrieval_FAISS.docx"
ASSETS = HERE / "assets"
BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "0B2545"
MUTED = "5B6573"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
GREEN = "DDEFE4"
GOLD = "F6E9BE"
RED = "F5DEDE"
TABLE_WIDTH = 9360
TABLE_INDENT = 120


def font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def centered(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, *, size=24, bold=False, fill="#0B2545") -> None:
    fnt = font(size, bold)
    lines = text.split("\n")
    line_boxes = [draw.textbbox((0, 0), line, font=fnt) for line in lines]
    total_height = sum(box_[3] - box_[1] for box_ in line_boxes) + 8 * (len(lines) - 1)
    y = box[1] + (box[3] - box[1] - total_height) / 2
    for line, measured in zip(lines, line_boxes):
        width = measured[2] - measured[0]
        draw.text((box[0] + (box[2] - box[0] - width) / 2, y), line, font=fnt, fill=fill)
        y += measured[3] - measured[1] + 8


def rounded_box(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str, fill: str, outline: str = "#2E74B5") -> None:
    draw.rounded_rectangle(box, radius=18, fill=fill, outline=outline, width=3)
    centered(draw, box, label, size=23, bold=True)


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color="#50759B") -> None:
    draw.line([start, end], fill=color, width=6)
    x, y = end
    draw.polygon([(x, y), (x - 18, y - 11), (x - 18, y + 11)], fill=color)


def build_diagrams() -> tuple[Path, Path]:
    ASSETS.mkdir(exist_ok=True)

    ingest_path = ASSETS / "phase04_ingestion_pipeline.png"
    image = Image.new("RGB", (1800, 630), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 80), "Knowledge ingestion and index refresh", size=34, bold=True)
    boxes = [
        ((45, 150, 335, 350), "Markdown + ingested\ntext files", "#EAF2F8"),
        ((405, 150, 695, 350), "Filter retired files\nand split passages", "#F2F4F7"),
        ((765, 150, 1055, 350), "Dummy hash vectors\n384 dimensions", "#E7F4EA"),
        ((1125, 150, 1415, 350), "FAISS database\nIndexFlatIP", "#FFF4D6"),
        ((1485, 150, 1755, 350), "JSON metadata +\nfingerprint", "#F1EAF8"),
    ]
    for box, label, fill in boxes:
        rounded_box(draw, box, label, fill)
    for left, right in zip(boxes, boxes[1:]):
        arrow(draw, (left[0][2] + 12, 250), (right[0][0] - 12, 250))
    centered(
        draw,
        (120, 430, 1680, 575),
        "ingest.py copies new .txt knowledge and rebuilds the FAISS database.\nEach stored chunk keeps its source path and chunk number.",
        size=25,
        fill="#465566",
    )
    image.save(ingest_path)

    query_path = ASSETS / "phase04_query_retrieval_flow.png"
    image = Image.new("RGB", (1800, 780), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 80), "Query-time retrieval and safe fallback", size=34, bold=True)
    upper = [
        ((55, 135, 330, 315), "NOC question", "#EAF2F8"),
        ((405, 135, 700, 315), "Embed query", "#E7F4EA"),
        ((775, 135, 1070, 315), "FAISS search\ninner product + threshold", "#F2F4F7"),
        ((1145, 135, 1440, 315), "Relevant passages?", "#FFF4D6"),
    ]
    for box, label, fill in upper:
        rounded_box(draw, box, label, fill)
    for left, right in zip(upper, upper[1:]):
        arrow(draw, (left[0][2] + 12, 225), (right[0][0] - 12, 225))
    draw.line([(1440, 225), (1575, 225), (1575, 420)], fill="#50759B", width=6)
    draw.polygon([(1575, 420), (1564, 402), (1586, 402)], fill="#50759B")
    rounded_box(draw, (1390, 440, 1760, 650), "YES\nEvidence with source,\nchunk and score", "#DDEFE4", "#3A8056")
    draw.line([(1290, 315), (1290, 540), (1055, 540)], fill="#A66B00", width=6)
    draw.polygon([(1055, 540), (1073, 529), (1073, 551)], fill="#A66B00")
    rounded_box(draw, (590, 440, 1035, 650), "NO\nNo evidence returned\nUncertainty + escalation", "#F5DEDE", "#A94343")
    centered(draw, (1435, 360, 1715, 420), "score >= threshold", size=20, fill="#3A8056")
    centered(draw, (1055, 350, 1380, 415), "score below threshold", size=20, fill="#8C5B00")
    centered(draw, (80, 675, 1720, 750), "The RAG agent passes only retrieved evidence to the supervisor; it does not invent a missing policy.", size=24, fill="#465566")
    image.save(query_path)
    return ingest_path, query_path


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        element = tc_mar.find(qn(f"w:{tag}"))
        if element is None:
            element = OxmlElement(f"w:{tag}")
            tc_mar.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def set_table_geometry(table, widths: list[int]) -> None:
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(TABLE_INDENT))
    tbl_ind.set(qn("w:type"), "dxa")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width / 1440)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)


def set_run(run, size=11, color="000000", bold=False, italic=False) -> None:
    run.font.name = "Calibri"
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Calibri")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Calibri")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    run.bold = bold
    run.italic = italic


def style_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.right_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 14, 7),
        ("Heading 3", 12, DARK_BLUE, 10, 5),
    ):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def add_running_furniture(doc: Document) -> None:
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    set_run(header.add_run("TELECOM SERVICE ASSURANCE AGENT  |  PHASE 4"), 9, MUTED, True)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(footer.add_run("Phase 4  |  "), 9, MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_masthead(doc: Document) -> None:
    title = doc.add_paragraph()
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(4)
    set_run(title.add_run("PHASE 4"), 23, "000000", True)
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_run(subtitle.add_run("Add Knowledge & Retrieval"), 15, DARK_BLUE, True)

    metadata = [
        ("Project", "Telecom Service Assurance Agent"),
        ("Primary user", "NOC engineer"),
        ("Implementation", "Dummy embeddings + FAISS IndexFlatIP"),
        ("Embedding", "dummy-hash-embedding-v1, 384 dimensions"),
        ("Status", "Implemented and tested"),
    ]
    for label, value in metadata:
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(2)
        set_run(paragraph.add_run(f"{label}: "), 10.5, "000000", True)
        set_run(paragraph.add_run(value), 10.5, "000000")
    rule = doc.add_paragraph()
    rule.paragraph_format.space_before = Pt(8)
    rule.paragraph_format.space_after = Pt(10)
    p_pr = rule._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "16")
    bottom.set(qn("w:color"), BLUE)
    borders.append(bottom)
    p_pr.append(borders)


def add_paragraph(doc: Document, text: str, *, bold_lead: str | None = None) -> None:
    paragraph = doc.add_paragraph()
    if bold_lead and text.startswith(bold_lead):
        set_run(paragraph.add_run(bold_lead), bold=True)
        set_run(paragraph.add_run(text[len(bold_lead):]))
    else:
        set_run(paragraph.add_run(text))


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[int]):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths)
    set_repeat_table_header(table.rows[0])
    for cell, label in zip(table.rows[0].cells, headers):
        set_cell_shading(cell, LIGHT_BLUE)
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(0)
        set_run(paragraph.add_run(label), 10, INK, True)
    for row_values in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row_values):
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            set_run(paragraph.add_run(value), 9.5)
    set_table_geometry(table, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_picture(doc: Document, path: Path, caption: str, alt_text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run()
    inline = run.add_picture(str(path), width=Inches(6.35))
    doc_pr = inline._inline.docPr
    doc_pr.set("descr", alt_text)
    caption_p = doc.add_paragraph()
    caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_p.paragraph_format.space_after = Pt(8)
    set_run(caption_p.add_run(caption), 9, MUTED, italic=True)


def build_document() -> None:
    ingest_diagram, query_diagram = build_diagrams()
    doc = Document()
    style_document(doc)
    add_running_furniture(doc)
    add_masthead(doc)

    doc.add_heading("Implementation summary", level=1)
    add_paragraph(
        doc,
        "The agent now searches its own approved telecom material before forming an answer. "
        "It uses deterministic dummy embeddings for stored passages and the incoming query. "
        "Normalized vectors are searched with FAISS IndexFlatIP, so inner-product scores act as "
        "cosine similarity. TF-IDF and LSA are not part of this phase."
    )
    add_table(
        doc,
        ["Requirement", "Implementation"],
        [
            ["Documents prepared", "Current Markdown files plus UTF-8 text files copied by ingest.py; retired content is filtered."],
            ["Semantic search", "Deterministic 384-dimensional hash vectors, L2 normalization, top-k selection and a minimum score."],
            ["Vector store", "FAISS IndexFlatIP persisted as faiss.index, with a JSON metadata sidecar and content fingerprint."],
            ["Agent connection", "RAGAgent converts results into Evidence objects; Supervisor includes them in the investigation trace."],
            ["Missing knowledge", "No passage is returned below the threshold. The response records uncertainty and routes to human review."],
        ],
        [2700, 6660],
    )

    doc.add_heading("Knowledge preparation", level=1)
    add_paragraph(
        doc,
        "Current Markdown and text documents are split at paragraph and sentence boundaries. Every chunk "
        "keeps its source path and chunk number. A file containing Status: Retired is excluded "
        "before vector creation, which prevents obsolete guidance from entering the index."
    )
    add_picture(
        doc,
        ingest_diagram,
        "Figure 1. Knowledge ingestion and automatic index refresh.",
        "Flow from Markdown and ingested text files through retirement filtering, chunking, dummy hash embeddings, a FAISS IndexFlatIP database, and JSON metadata fingerprinting.",
    )
    add_paragraph(
        doc,
        "scripts/ingest.py accepts one or more UTF-8 text files, copies them into the managed "
        "knowledge base, and rebuilds faiss.index and faiss_metadata.json. With no path, it uses "
        "the included dummy_knowledge.txt sample. Empty or non-text input is rejected."
    )

    doc.add_heading("Retrieval connected to the agent", level=1)
    add_paragraph(
        doc,
        "At query time, the same dummy embedding function converts the NOC question into a vector. "
        "FAISS ranks indexed chunks, keeps the top results above RAG_MIN_SCORE, and returns "
        "source, chunk number, similarity score, text and embedding model."
    )
    add_picture(
        doc,
        query_diagram,
        "Figure 2. Query-time retrieval, evidence hand-off and safe fallback.",
        "Flow from a NOC question to dummy query embedding, FAISS inner-product search and a relevance decision, branching to sourced evidence or no evidence with uncertainty and escalation.",
    )
    add_paragraph(
        doc,
        "RAGAgent turns each passage into an Evidence record. Supervisor combines that evidence with "
        "diagnostic results. If retrieval fails or returns nothing, the deterministic investigation "
        "still runs, but the uncertainty is visible and human validation is required."
    )

    doc.add_heading("With and without retrieval", level=1)
    add_table(
        doc,
        ["NOC question", "Without retrieval", "With retrieval"],
        [
            [
                "Analyse packet loss and latency for ENT-5G-001.",
                "Generic instruction to check status, alarms and KPIs. Root cause remains unknown; confidence is 0.20.",
                "Returns the current 5G degradation runbook. It supplies the 2% packet-loss and 60 ms latency indicators plus the Transport NOC route.",
            ],
            [
                "Check a satellite invoice tax dispute for ENT-5G-001.",
                "Still gives the same telecom operations checklist because it cannot judge relevance.",
                "No result above the threshold. Status is no_relevant_knowledge; the agent does not invent a billing policy.",
            ],
        ],
        [2400, 3300, 3660],
    )
    add_paragraph(
        doc,
        "The improvement is not a claim that retrieval always answers correctly. It is the shift from "
        "a fixed generic template to a traceable, current source when evidence exists, with an explicit "
        "gap when it does not."
    )

    doc.add_heading("Retrieval-quality checks", level=1)
    add_table(
        doc,
        ["Check", "Expected evidence", "Result"],
        [
            ["Relevant query", "5G transport-degradation wording retrieves 5g_degradation_runbook.md.", "Automated test"],
            ["Retired content", "legacy_retired.md never appears in results.", "Automated test"],
            ["Traceability", "Each result includes source, chunk_id, score, embedding_model and vector_store.", "Automated test"],
            ["Missing knowledge", "A strict threshold returns an empty list for an unrelated billing query.", "Automated test"],
            ["Index freshness", "Schema, model and content fingerprint are checked before reuse.", "Code path"],
            ["Provider failure", "Supervisor records retrieval unavailable and escalates rather than dropping the investigation.", "Code path"],
        ],
        [2300, 5060, 2000],
    )

    doc.add_heading("Run and evidence", level=1)
    add_paragraph(doc, "Build the FAISS database, add another text file, compare results, and run the focused tests:")
    code = doc.add_paragraph()
    code.paragraph_format.left_indent = Inches(0.2)
    code.paragraph_format.space_before = Pt(4)
    code.paragraph_format.space_after = Pt(8)
    set_run(code.add_run("..\\..\\.venv\\Scripts\\python.exe scripts\\ingest.py\n"), 9.5, INK)
    set_run(code.add_run("..\\..\\.venv\\Scripts\\python.exe scripts\\ingest.py C:\\path\\to\\more_dummy_data.txt\n"), 9.5, INK)
    set_run(code.add_run("..\\..\\.venv\\Scripts\\python.exe ..\\phase_04_knowledge_retrieval\\compare_retrieval.py\n"), 9.5, INK)
    set_run(code.add_run("..\\..\\.venv\\Scripts\\python.exe -m pytest tests\\test_rag.py ..\\phase_04_knowledge_retrieval\\test_retrieval_comparison.py -q"), 9.5, INK)
    add_paragraph(
        doc,
        "Dummy embeddings make the demonstration repeatable and require no embedding API. Their "
        "limitation is semantic quality: a trained production embedding model would handle "
        "paraphrases and domain language more reliably."
    )

    core = doc.core_properties
    core.title = "Phase 4: Add Knowledge & Retrieval"
    core.subject = "Telecom Service Assurance Agent capstone implementation"
    core.author = "Telecom Service Assurance Agent Project Team"
    core.keywords = "RAG, FAISS, dummy embeddings, semantic search, telecom, NOC"
    doc.save(OUTPUT)


if __name__ == "__main__":
    build_document()
