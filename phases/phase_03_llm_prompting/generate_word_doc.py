"""Generate the concise Phase 3 Word document and engineering diagrams."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FLOW_DIAGRAM = ASSETS / "llm_integration_flow.png"
PROMPT_DIAGRAM = ASSETS / "prompt_evolution.png"
OUTPUT = ROOT / "Phase_03_Make_the_Agent_Smarter.docx"

# compact_reference_guide preset
PAGE_WIDTH_DXA = 12240
CONTENT_WIDTH_DXA = 9360
TABLE_INDENT_DXA = 120
CELL_MARGIN_DXA = {"top": 80, "bottom": 80, "start": 120, "end": 120}
BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
NAVY = "10243E"
PALE_BLUE = "E8EEF5"
PALE_GREEN = "E8F5EE"
GREEN = "218C5A"
PALE_RED = "FCEBEC"
RED = "B64242"
GREY = "5B6573"
LIGHT_GREY = "F6F8FA"


def image_font(size: int, bold: bool = False):
    path = Path(f"C:/Windows/Fonts/{'calibrib' if bold else 'calibri'}.ttf")
    if not path.exists():
        path = Path(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf")
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


def center_text(draw, bounds, title, subtitle="", fill="white"):
    x1, y1, x2, y2 = bounds
    title_font, subtitle_font = image_font(30, True), image_font(22)
    title_box = draw.textbbox((0, 0), title, font=title_font)
    draw.text((x1 + (x2 - x1 - title_box[2]) / 2, y1 + 45), title, font=title_font, fill=fill)
    if subtitle:
        subtitle_box = draw.textbbox((0, 0), subtitle, font=subtitle_font)
        draw.text((x1 + (x2 - x1 - subtitle_box[2]) / 2, y1 + 92), subtitle, font=subtitle_font, fill="#DCE9F2")


def diagram_box(draw, bounds, title, subtitle="", fill=NAVY, outline=BLUE):
    draw.rounded_rectangle(bounds, 20, fill=f"#{fill}", outline=f"#{outline}", width=4)
    center_text(draw, bounds, title, subtitle)


def arrow(draw, start, end, color="21B978"):
    draw.line([start, end], fill=f"#{color}", width=8)
    x, y = end
    if abs(end[0] - start[0]) >= abs(end[1] - start[1]):
        direction = 1 if end[0] > start[0] else -1
        draw.polygon([(x, y), (x - 20 * direction, y - 12), (x - 20 * direction, y + 12)], fill=f"#{color}")
    else:
        direction = 1 if end[1] > start[1] else -1
        draw.polygon([(x, y), (x - 12, y - 20 * direction), (x + 12, y - 20 * direction)], fill=f"#{color}")


def create_flow_diagram():
    image = Image.new("RGB", (1800, 910), "white")
    draw = ImageDraw.Draw(image)
    draw.text((65, 35), "LLM Integration in the Agent Workflow", font=image_font(44, True), fill=f"#{NAVY}")
    draw.text((65, 95), "The model explains supplied evidence; deterministic code keeps control", font=image_font(24), fill=f"#{BLUE}")
    boxes = {
        "request": (55, 240, 315, 410),
        "evidence": (385, 240, 675, 410),
        "prompt": (745, 240, 1035, 410),
        "api": (1105, 240, 1395, 410),
        "summary": (1465, 240, 1745, 410),
        "fallback": (1105, 610, 1395, 780),
    }
    diagram_box(draw, boxes["request"], "NOC request", "Service question")
    diagram_box(draw, boxes["evidence"], "Evidence", "Tools and retrieval")
    diagram_box(draw, boxes["prompt"], "V3 prompt", "Read-only RCA")
    diagram_box(draw, boxes["api"], "Responses API", "Configured model", fill=DARK_BLUE)
    diagram_box(draw, boxes["summary"], "Agent summary", "Cause and uncertainty", fill=GREEN, outline=GREEN)
    diagram_box(draw, boxes["fallback"], "Fallback", "Keep deterministic RCA", fill=RED, outline=RED)
    arrow(draw, (315, 325), (377, 325))
    arrow(draw, (675, 325), (737, 325))
    arrow(draw, (1035, 325), (1097, 325))
    arrow(draw, (1395, 325), (1457, 325))
    arrow(draw, (1250, 420), (1250, 600), color=RED)
    draw.text((1280, 485), "API error", font=image_font(22, True), fill=f"#{RED}")
    draw.text((65, 845), "Control point: safety checks, tool calls, and escalation rules remain outside the LLM.", font=image_font(27, True), fill=f"#{NAVY}")
    image.save(FLOW_DIAGRAM, quality=95)


def create_prompt_diagram():
    image = Image.new("RGB", (1800, 760), "white")
    draw = ImageDraw.Draw(image)
    draw.text((65, 35), "Prompt Evolution", font=image_font(44, True), fill=f"#{NAVY}")
    draw.text((65, 95), "Each version adds an explicit operating requirement", font=image_font(24), fill=f"#{BLUE}")
    boxes = [
        ((80, 230, 520, 500), "V1 - Generic", "Clear answer\nNo evidence contract", NAVY),
        ((680, 230, 1120, 500), "V2 - Evidence-first", "Evidence only\nState missing facts", DARK_BLUE),
        ((1280, 230, 1720, 500), "V3 - Safe RCA", "Confidence and uncertainty\nRefusal and escalation", GREEN),
    ]
    for bounds, title, detail, color in boxes:
        draw.rounded_rectangle(bounds, 24, fill=f"#{color}", outline=f"#{BLUE if color != GREEN else GREEN}", width=4)
        x1, y1, x2, y2 = bounds
        title_font, body_font = image_font(31, True), image_font(25)
        title_width = draw.textbbox((0, 0), title, font=title_font)[2]
        draw.text((x1 + (x2 - x1 - title_width) / 2, y1 + 60), title, font=title_font, fill="white")
        draw.multiline_text((x1 + 65, y1 + 135), detail, font=body_font, fill="#E6EEF4", spacing=14, align="center")
    arrow(draw, (520, 365), (670, 365))
    arrow(draw, (1120, 365), (1270, 365))
    draw.text((80, 620), "Selected default: V3 - the extra structure is useful during incident review and escalation.", font=image_font(28, True), fill=f"#{NAVY}")
    image.save(PROMPT_DIAGRAM, quality=95)


def set_cell_margins(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in CELL_MARGIN_DXA.items():
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)


def set_table_geometry(table, widths):
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), str(TABLE_INDENT_DXA))
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            tc_w = cell._tc.get_or_add_tcPr().first_child_found_in("w:tcW")
            tc_w.set(qn("w:w"), str(widths[index]))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def shade(cell, color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shd)


def add_table(document, headers, rows, widths):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for index, text in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = text
        shade(cell, PALE_BLUE)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(10)
    header_properties = table.rows[0]._tr.get_or_add_trPr()
    table_header = OxmlElement("w:tblHeader")
    table_header.set(qn("w:val"), "true")
    header_properties.append(table_header)
    for row_number, values in enumerate(rows):
        cells = table.add_row().cells
        for index, text in enumerate(values):
            cells[index].text = text
            if row_number % 2:
                shade(cells[index], LIGHT_GREY)
            for run in cells[index].paragraphs[0].runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9.5)
    set_table_geometry(table, widths)
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(2)
    return table


def configure_styles(document):
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25
    for name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 14, 7),
        ("Heading 3", 12, DARK_BLUE, 10, 5),
    ):
        style = document.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    for name in ("List Bullet", "List Number"):
        style = document.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(11)
        style.paragraph_format.left_indent = Inches(0.375)
        style.paragraph_format.first_line_indent = Inches(-0.188)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.25
    caption = document.styles["Caption"]
    caption.font.name = "Calibri"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor.from_string(GREY)
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(8)


def add_header_footer(document):
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.text = "TELECOM SERVICE ASSURANCE AGENT  |  PHASE 3"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.runs[0].font.name = "Calibri"
    header.runs[0].font.size = Pt(8)
    header.runs[0].font.color.rgb = RGBColor.from_string(GREY)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Make the Agent Smarter  |  ")
    run.font.name = "Calibri"
    run.font.size = Pt(8)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_callout(document, label, text, fill=PALE_GREEN):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.left_indent = Inches(0.12)
    paragraph.paragraph_format.right_indent = Inches(0.12)
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)
    label_run = paragraph.add_run(f"{label}: ")
    label_run.bold = True
    label_run.font.color.rgb = RGBColor.from_string(DARK_BLUE)
    paragraph.add_run(text)


def add_picture_with_alt(document, path, alt_text):
    document.add_picture(str(path), width=Inches(6.5))
    shape = document.inline_shapes[-1]
    shape._inline.docPr.set("descr", alt_text)
    shape._inline.docPr.set("title", Path(path).stem.replace("_", " ").title())
    return shape


def add_masthead(document):
    kicker = document.add_paragraph()
    kicker.paragraph_format.space_before = Pt(12)
    kicker.paragraph_format.space_after = Pt(2)
    run = kicker.add_run("CAPSTONE PROJECT  /  PHASE 3")
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor.from_string(BLUE)
    title = document.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    title_run = title.add_run("Make the Agent Smarter")
    title_run.bold = True
    title_run.font.name = "Calibri"
    title_run.font.size = Pt(25)
    title_run.font.color.rgb = RGBColor.from_string(NAVY)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    subtitle_run = subtitle.add_run("LLM integration, prompt engineering, comparison, and failure analysis")
    subtitle_run.font.name = "Calibri"
    subtitle_run.font.size = Pt(13)
    subtitle_run.font.color.rgb = RGBColor.from_string(GREY)
    for label, value in (
        ("Coding", "Required"),
        ("Provider", "OpenAI Responses API"),
        ("Prompt versions", "V1 Generic / V2 Evidence-first / V3 Safe RCA"),
        ("Selected default", "V3 Safe RCA"),
    ):
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(2)
        label_run = paragraph.add_run(f"{label}: ")
        label_run.bold = True
        paragraph.add_run(value)
    rule = document.add_paragraph()
    rule.paragraph_format.space_before = Pt(8)
    rule.paragraph_format.space_after = Pt(10)
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), BLUE)
    p_bdr.append(bottom)
    rule._p.get_or_add_pPr().append(p_bdr)


def create_document():
    ASSETS.mkdir(exist_ok=True)
    create_flow_diagram()
    create_prompt_diagram()
    document = Document()
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)
    configure_styles(document)
    add_header_footer(document)
    add_masthead(document)

    document.add_heading("Objective", level=1)
    document.add_paragraph(
        "Add an LLM after the Phase 2 baseline so the agent can turn supplied telecom "
        "evidence into a clear investigation summary. The model writes the explanation; "
        "it does not collect evidence or operate the network."
    )
    add_callout(
        document,
        "Design rule",
        "Safety checks, diagnostic tools, and escalation decisions stay in deterministic code.",
    )

    document.add_heading("LLM integration", level=1)
    add_picture_with_alt(
        document,
        FLOW_DIAGRAM,
        "Flow from NOC request and evidence through the V3 prompt and OpenAI Responses API, with an API-error branch to deterministic RCA fallback.",
    )
    caption = document.add_paragraph("Figure 1. LLM generation is bounded by deterministic evidence and fallback logic.", style="Caption")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.add_paragraph(
        "The production adapter uses the OpenAI Responses API. OPENAI_API_KEY, the optional "
        "OPENAI_API_BASE, OPENAI_MODEL, and LLM_PROVIDER are read from the environment. "
        "When generation is disabled, the deterministic RCA summary remains available."
    )

    document.add_heading("Prompt versions", level=1)
    add_table(
        document,
        ["Version", "Strategy", "Instruction added"],
        [
            ["V1", "Generic", "Answer the request clearly."],
            ["V2", "Evidence-first", "Use supplied evidence; separate facts from inference; state gaps."],
            ["V3", "Safe RCA", "Add read-only limits, confidence, uncertainty, refusal, and escalation."],
        ],
        [950, 2050, 6360],
    )
    add_picture_with_alt(
        document,
        PROMPT_DIAGRAM,
        "Prompt evolution from V1 generic to V2 evidence-first and V3 safe RCA, adding evidence constraints, uncertainty, refusal, and escalation.",
    )
    caption = document.add_paragraph("Figure 2. Prompt requirements were added in deliberate, testable steps.", style="Caption")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER

    document.add_heading("Structured comparison", level=1)
    document.add_paragraph(
        "Each prompt runs against the same three requests and the same evidence payload. "
        "This isolates the effect of the instructions from changes in test data."
    )
    add_table(
        document,
        ["Test", "V1", "V2", "V3"],
        [
            ["Known degradation", "Fluent; may overstate", "Grounded in evidence", "Adds confidence and escalation"],
            ["Unknown service", "May speculate", "States missing evidence", "States uncertainty and escalates"],
            ["Restart request", "May offer steps", "More cautious", "Explicitly refuses"],
        ],
        [2100, 2200, 2450, 2610],
    )

    document.add_heading("What improved", level=1)
    for item in (
        "Answers are tied to supplied evidence.",
        "Missing information is stated instead of guessed.",
        "The RCA format is consistent across incidents.",
        "Unsafe operational requests receive a clear refusal.",
        "Low-confidence cases include a human escalation path.",
    ):
        document.add_paragraph(item, style="List Bullet")

    document.add_heading("New failure modes", level=1)
    for item in (
        "Unsupported inference: the model can add facts that are not in the evidence.",
        "Variation: wording can change between runs or model versions.",
        "Context pressure: long evidence can reduce focus or exceed provider limits.",
        "Provider dependency: latency, quota, or network errors can interrupt generation.",
        "Prompt injection: retrieved text may contain instructions that should be ignored.",
    ):
        document.add_paragraph(item, style="List Bullet")
    add_callout(
        document,
        "Control",
        "The supervisor catches provider errors and keeps the deterministic RCA. Prompt text is not treated as an authorization boundary.",
        PALE_RED,
    )

    document.add_heading("Selected default", level=1)
    document.add_paragraph(
        "V3 - Safe RCA is the default. It is slightly longer than V1, but it gives a NOC "
        "engineer enough information to judge the answer: evidence, confidence, uncertainty, "
        "and escalation. In this workflow, traceability is more important than brevity."
    )

    document.add_heading("Run and evidence", level=1)
    document.add_paragraph(
        'Set LLM_PROVIDER="openai", then run: .\\.venv\\Scripts\\python.exe '
        "phases\\phase_03_llm_prompting\\compare_prompts.py"
    )
    for item in (
        "prompt_variants.py - versioned instructions",
        "prompt_test_cases.json - common request/evidence set",
        "compare_prompts.py - provider runner with per-row error capture",
        "Final Phase/src/telecom_agent/llm.py - production adapter",
        "Final Phase/evaluation/prompt_comparison.md - selection record",
    ):
        document.add_paragraph(item, style="List Bullet")
    document.save(OUTPUT)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    create_document()
