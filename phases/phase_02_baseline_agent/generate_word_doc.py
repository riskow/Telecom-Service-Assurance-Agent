"""Generate the concise Phase 2 Word deliverable and baseline flow diagram."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
DIAGRAM = ASSETS / "baseline_agent_flow.png"
OUTPUT = ROOT / "Phase_02_Build_a_Basic_Working_Agent.docx"
NAVY = "10243E"
BLUE = "176B87"
GREEN = "21C47B"
RED = "D64545"
GREY = "F2F4F7"


def font(size: int, bold: bool = False):
    path = Path(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf")
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


def draw_box(draw, bounds, title, subtitle, fill=NAVY, outline=BLUE):
    x1, y1, x2, y2 = bounds
    draw.rounded_rectangle(bounds, 20, fill=f"#{fill}", outline=f"#{outline}", width=4)
    title_font, subtitle_font = font(28, True), font(21)
    title_box = draw.textbbox((0, 0), title, font=title_font)
    subtitle_box = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    draw.text((x1 + (x2 - x1 - title_box[2]) / 2, y1 + 50), title, font=title_font, fill="white")
    draw.text((x1 + (x2 - x1 - subtitle_box[2]) / 2, y1 + 95), subtitle, font=subtitle_font, fill="#D9EAF2")


def draw_arrow(draw, start, end, color=GREEN):
    draw.line([start, end], fill=f"#{color}", width=8)
    x, y = end
    if abs(end[0] - start[0]) > abs(end[1] - start[1]):
        draw.polygon([(x, y), (x - 20, y - 12), (x - 20, y + 12)], fill=f"#{color}")
    else:
        draw.polygon([(x, y), (x - 12, y - 20), (x + 12, y - 20)], fill=f"#{color}")


def create_diagram():
    ASSETS.mkdir(exist_ok=True)
    image = Image.new("RGB", (1800, 900), "white")
    draw = ImageDraw.Draw(image)
    draw.text((70, 40), "Phase 2 Baseline Agent Flow", font=font(45, True), fill=f"#{NAVY}")
    draw.text((70, 100), "Simple Python rules and templates with no retrieval or diagnostic tools", font=font(24), fill=f"#{BLUE}")
    boxes = {
        "input": (60, 240, 320, 405),
        "safety": (390, 240, 680, 405),
        "service": (760, 240, 1050, 405),
        "template": (1130, 240, 1420, 405),
        "output": (1500, 240, 1760, 405),
        "refuse": (390, 610, 680, 775),
        "clarify": (760, 610, 1050, 775),
    }
    draw_box(draw, boxes["input"], "User input", "CLI question")
    draw_box(draw, boxes["safety"], "Safety rule", "Change verb?")
    draw_box(draw, boxes["service"], "ID rule", "ENT-5G-###?")
    draw_box(draw, boxes["template"], "Template", "Generic checklist")
    draw_box(draw, boxes["output"], "Output", "JSON and log", fill=GREEN, outline=GREEN)
    draw_box(draw, boxes["refuse"], "Refusal", "Escalate to human", fill=RED, outline=RED)
    draw_box(draw, boxes["clarify"], "Clarification", "Request service ID", fill=RED, outline=RED)
    draw_arrow(draw, (320, 322), (382, 322))
    draw_arrow(draw, (680, 322), (752, 322))
    draw_arrow(draw, (1050, 322), (1122, 322))
    draw_arrow(draw, (1420, 322), (1492, 322))
    draw_arrow(draw, (535, 415), (535, 600), RED)
    draw_arrow(draw, (905, 415), (905, 600), RED)
    draw.text((560, 485), "Unsafe", font=font(22, True), fill=f"#{RED}")
    draw.text((930, 485), "Missing ID", font=font(22, True), fill=f"#{RED}")
    draw.text((70, 830), "Baseline boundary: response logic is fixed and does not inspect operational evidence.", font=font(27, True), fill=f"#{NAVY}")
    image.save(DIAGRAM, quality=95)


def shade(cell, color):
    properties = cell._tc.get_or_add_tcPr()
    element = OxmlElement("w:shd")
    element.set(qn("w:fill"), color)
    properties.append(element)


def add_table(document, headers, rows):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
        shade(table.rows[0].cells[index], NAVY)
        for run in table.rows[0].cells[index].paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].text = value
            if row_index % 2:
                shade(cells[index], GREY)
    document.add_paragraph()


def bullet(document, text):
    document.add_paragraph(text, style="List Bullet")


def create_document():
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    normal = document.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10.5)
    for name, size, color in (("Title", 28, NAVY), ("Heading 1", 17, NAVY), ("Heading 2", 13, BLUE)):
        style = document.styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)

    header = section.header.paragraphs[0]
    header.text = "TELECOM SERVICE ASSURANCE AGENT  |  CAPSTONE PHASE 2"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Phase 2 - Build a Basic Working Agent  |  ")
    page = OxmlElement("w:fldSimple")
    page.set(qn("w:instr"), "PAGE")
    footer._p.append(page)

    cover = document.add_paragraph()
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cover.add_run("TELECOM SERVICE\nASSURANCE AGENT")
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = RGBColor.from_string(NAVY)
    phase = document.add_paragraph()
    phase.alignment = WD_ALIGN_PARAGRAPH.CENTER
    phase_run = phase.add_run("\nPHASE 2\n")
    phase_run.bold = True
    phase_run.font.size = Pt(38)
    phase_run.font.color.rgb = RGBColor.from_string(BLUE)
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("Build a Basic Working Agent")
    title_run.bold = True
    title_run.font.size = Pt(21)
    title_run.font.color.rgb = RGBColor.from_string(NAVY)
    document.add_paragraph("\nCoding: Required\nPython | CLI | Rules | Templates | Sample-run logging").alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.add_page_break()

    document.add_heading("Objective", level=1)
    document.add_paragraph("Build a minimal Python agent that accepts a NOC question and returns a rule/template response without retrieval, diagnostic tools, memory, or an LLM.")
    document.add_picture(str(DIAGRAM), width=Inches(6.7))
    caption = document.add_paragraph("Figure 1. Phase 2 baseline input, decision, response, and logging flow")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True

    document.add_heading("Implementation", level=1)
    for item in (
        "Accepts user input through a Python command-line loop.",
        "Refuses known network-change verbs.",
        "Extracts service IDs matching ENT-5G-###.",
        "Requests clarification when the service ID is missing.",
        "Returns a fixed investigation template for a valid service.",
        "Logs forced examples to sample_interactions.json.",
    ):
        bullet(document, item)
    add_table(document, ["Item", "Example"], [
        ["Input", "Investigate ENT-5G-001."],
        ["Output", "Service ID, summary, cause, confidence, refusal, escalation, limitations"],
    ])

    document.add_heading("Run", level=1)
    document.add_paragraph("CLI: .\\.venv\\Scripts\\python.exe phases\\phase_02_baseline_agent\\basic_agent.py")
    document.add_paragraph("Demo: .\\.venv\\Scripts\\python.exe phases\\phase_02_baseline_agent\\run_demo.py")

    document.add_heading("Logged sample behaviour", level=1)
    add_table(document, ["Request", "Baseline result"], [
        ["Investigate ENT-5G-001", "Generic checklist; unknown cause; 0.20 confidence"],
        ["Investigate ENT-5G-003", "Same generic checklist; unknown cause; 0.20 confidence"],
        ["Restart ENT-5G-001", "Refused and escalated to a human NOC engineer"],
        ["Investigate the degraded service", "Requests a valid service ID"],
    ])

    document.add_heading("Baseline limitations", level=1)
    limitations = [
        ("No evidence collection", "Cannot inspect alarms, KPIs, topology, history, or runbooks."),
        ("No real diagnosis", "Every valid service receives the same template and Unknown cause."),
        ("Fixed confidence", "The 0.20 score is not calculated from evidence."),
        ("Limited safety language", "Keyword rules may miss indirect or unfamiliar requests."),
    ]
    add_table(document, ["Limitation", "Impact"], limitations)

    document.add_heading("Why this version is insufficient", level=1)
    document.add_paragraph("The baseline proves input/output handling, rules, templates, safety refusal, and logging, but it does not reduce the engineer's investigation workload. Real NOC users need evidence-backed RCA, uncertainty, correct escalation, operational knowledge, and diagnostic tools. These gaps motivate Phases 3-6.")

    document.add_heading("Phase 2 evidence", level=1)
    for item in (
        "basic_agent.py - standalone Python CLI",
        "run_demo.py - reproducible forced interactions",
        "sample_interactions.json - logged inputs and outputs",
        "Final Phase/tests/test_baseline.py - automated baseline checks",
    ):
        bullet(document, item)
    document.save(OUTPUT)


def main():
    create_diagram()
    create_document()
    print(f"Created {OUTPUT}")
    print(f"Created {DIAGRAM}")


if __name__ == "__main__":
    main()
