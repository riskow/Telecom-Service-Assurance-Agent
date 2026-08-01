"""Generate the Phase 1 Word deliverable and embedded workflow diagrams."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "README.md"
OUTPUT = ROOT / "Phase_01_Understand_the_Problem_and_Define_Success.docx"
ASSETS = ROOT / "assets"
NAVY = "10243E"
BLUE = "176B87"
GREEN = "21C47B"
LIGHT_BLUE = "E8F2F7"
LIGHT_GREY = "F2F4F7"
RED = "D64545"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def wrapped(draw: ImageDraw.ImageDraw, text: str, width: int, text_font) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=text_font)[2] <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def box(
    draw: ImageDraw.ImageDraw,
    bounds: tuple[int, int, int, int],
    title: str,
    subtitle: str = "",
    fill: str = NAVY,
    outline: str = BLUE,
) -> None:
    x1, y1, x2, y2 = bounds
    draw.rounded_rectangle(bounds, radius=22, fill=f"#{fill}", outline=f"#{outline}", width=4)
    title_font = font(31, True)
    subtitle_font = font(23)
    title_lines = wrapped(draw, title, x2 - x1 - 36, title_font)
    subtitle_lines = wrapped(draw, subtitle, x2 - x1 - 36, subtitle_font) if subtitle else []
    line_height = 38
    total_height = len(title_lines) * line_height + len(subtitle_lines) * 30
    y = y1 + ((y2 - y1) - total_height) // 2
    for line in title_lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        draw.text((x1 + (x2 - x1 - (bbox[2] - bbox[0])) / 2, y), line, fill="white", font=title_font)
        y += line_height
    for line in subtitle_lines:
        bbox = draw.textbbox((0, 0), line, font=subtitle_font)
        draw.text((x1 + (x2 - x1 - (bbox[2] - bbox[0])) / 2, y), line, fill="#D9EAF2", font=subtitle_font)
        y += 30


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color: str = GREEN) -> None:
    draw.line([start, end], fill=f"#{color}", width=9)
    x2, y2 = end
    x1, y1 = start
    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 > x1 else -1
        points = [(x2, y2), (x2 - 22 * direction, y2 - 14), (x2 - 22 * direction, y2 + 14)]
    else:
        direction = 1 if y2 > y1 else -1
        points = [(x2, y2), (x2 - 14, y2 - 22 * direction), (x2 + 14, y2 - 22 * direction)]
    draw.polygon(points, fill=f"#{color}")


def title_on_canvas(draw: ImageDraw.ImageDraw, title: str, subtitle: str) -> None:
    draw.text((80, 45), title, font=font(48, True), fill=f"#{NAVY}")
    draw.text((80, 110), subtitle, font=font(26), fill=f"#{BLUE}")


def create_current_workflow(path: Path) -> None:
    image = Image.new("RGB", (1900, 1060), "white")
    draw = ImageDraw.Draw(image)
    title_on_canvas(draw, "Current NOC Incident Investigation", "Manual workflow across fragmented operational systems")
    steps = [
        ("1. Detect degradation", "Monitoring dashboard"),
        ("2. Capture service ID", "Alarm or incident"),
        ("3. Check inventory", "Service status"),
        ("4. Review alarms", "Active events"),
        ("5. Inspect KPIs", "Latency and loss"),
        ("6. Trace topology", "Path and dependencies"),
        ("7. Search knowledge", "Runbooks and policy"),
        ("8. Review history", "Previous incidents"),
        ("9. Form RCA", "Manual correlation"),
        ("10. Escalate", "Responsible human team"),
    ]
    width, height, gap = 310, 230, 45
    top_y, bottom_y = 210, 650
    top_boxes = []
    bottom_boxes = []
    for index in range(5):
        x = 80 + index * (width + gap)
        top_boxes.append((x, top_y, x + width, top_y + height))
        bottom_boxes.append((x, bottom_y, x + width, bottom_y + height))
    for index, bounds in enumerate(top_boxes):
        box(draw, bounds, *steps[index])
        if index < 4:
            arrow(draw, (bounds[2] + 5, (bounds[1] + bounds[3]) // 2), (top_boxes[index + 1][0] - 8, (bounds[1] + bounds[3]) // 2))
    arrow(draw, ((top_boxes[-1][0] + top_boxes[-1][2]) // 2, top_boxes[-1][3] + 8), ((bottom_boxes[-1][0] + bottom_boxes[-1][2]) // 2, bottom_boxes[-1][1] - 8))
    for position, step_index in enumerate(range(9, 4, -1)):
        bounds = bottom_boxes[position]
        fill = RED if step_index == 9 else NAVY
        box(draw, bounds, *steps[step_index], fill=fill, outline=RED if step_index == 9 else BLUE)
        if position < 4:
            arrow(draw, (bottom_boxes[position + 1][0] - 8, (bounds[1] + bounds[3]) // 2), (bounds[2] + 5, (bounds[1] + bounds[3]) // 2))
    draw.text((80, 960), "Pain point: evidence gathering and correlation are repetitive, slow, and inconsistent.", font=font(29, True), fill=f"#{RED}")
    image.save(path, quality=95)


def create_agent_workflow(path: Path) -> None:
    image = Image.new("RGB", (1900, 1180), "white")
    draw = ImageDraw.Draw(image)
    title_on_canvas(draw, "Safety-First Multi-Agent Workflow", "Read-only evidence collection with human ownership of remediation")
    positions = {
        "request": (70, 245, 340, 440),
        "safety": (420, 245, 690, 440),
        "validate": (770, 245, 1040, 440),
        "rag": (1120, 185, 1460, 355),
        "tools": (1120, 410, 1460, 580),
        "rca": (1540, 295, 1830, 490),
        "response": (1200, 765, 1540, 965),
        "human": (730, 765, 1070, 965),
        "refusal": (330, 765, 650, 965),
    }
    box(draw, positions["request"], "NOC request", "Natural-language question")
    box(draw, positions["safety"], "Safety Agent", "Read-only gate", fill=BLUE)
    box(draw, positions["validate"], "Supervisor", "Validate ID and plan")
    box(draw, positions["rag"], "RAG Agent", "OpenAI embeddings")
    box(draw, positions["tools"], "Diagnostics Agent", "Five read-only tools")
    box(draw, positions["rca"], "RCA Agent", "Cause and confidence")
    box(draw, positions["response"], "Explainable response", "Evidence, trace, uncertainty", fill=GREEN, outline=GREEN)
    box(draw, positions["human"], "Human escalation", "NOC or specialist team", fill=RED, outline=RED)
    box(draw, positions["refusal"], "Refuse change request", "Approved human process", fill=RED, outline=RED)
    arrow(draw, (340, 342), (412, 342))
    arrow(draw, (690, 342), (762, 342))
    arrow(draw, (1040, 310), (1112, 270))
    arrow(draw, (1040, 375), (1112, 490))
    arrow(draw, (1460, 270), (1532, 355))
    arrow(draw, (1460, 490), (1532, 420))
    arrow(draw, (1685, 500), (1380, 755))
    arrow(draw, (1580, 500), (900, 755), color=RED)
    arrow(draw, (555, 450), (490, 755), color=RED)
    draw.text((370, 700), "Unsafe", font=font(25, True), fill=f"#{RED}")
    draw.multiline_text((720, 585), "Low confidence or\nmissing evidence", font=font(23, True), fill=f"#{RED}", spacing=5, align="center")
    draw.text((120, 1080), "Safety invariant: the agent can investigate and recommend, but it cannot modify the network.", font=font(31, True), fill=f"#{NAVY}")
    image.save(path, quality=95)


def shade_cell(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def set_cell_text(cell, text: str, bold: bool = False, color: str = "000000") -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(clean_markup(text))
    run.bold = bold
    run.font.name = "Aptos"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def clean_markup(text: str) -> str:
    return re.sub(r"[`*_]", "", text).strip()


def add_table(document: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    separator = rows[1] if len(rows) > 1 and all(re.fullmatch(r":?-{3,}:?", item.strip()) for item in rows[1]) else None
    data = [rows[0]] + rows[2:] if separator else rows
    table = document.add_table(rows=len(data), cols=len(data[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for row_index, row in enumerate(data):
        for column_index, value in enumerate(row):
            cell = table.cell(row_index, column_index)
            is_header = row_index == 0
            set_cell_text(cell, value, is_header, "FFFFFF" if is_header else "1F2937")
            shade_cell(cell, NAVY if is_header else (LIGHT_GREY if row_index % 2 == 0 else "FFFFFF"))
    document.add_paragraph()


def add_header_footer(document: Document) -> None:
    for section in document.sections:
        header = section.header.paragraphs[0]
        header.text = "TELECOM SERVICE ASSURANCE AGENT  |  CAPSTONE PHASE 1"
        header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        header.runs[0].font.size = Pt(8)
        header.runs[0].font.color.rgb = RGBColor.from_string(BLUE)
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.add_run("Phase 1 - Understand the Problem and Define Success  |  ")
        field = OxmlElement("w:fldSimple")
        field.set(qn("w:instr"), "PAGE")
        footer._p.append(field)


def configure_styles(document: Document) -> None:
    normal = document.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string("263238")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08
    for style_name, size, color in (
        ("Title", 28, NAVY),
        ("Heading 1", 18, NAVY),
        ("Heading 2", 14, BLUE),
        ("Heading 3", 11, NAVY),
    ):
        style = document.styles[style_name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)


def add_cover(document: Document) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.space_after = Pt(30)
    run = paragraph.add_run("TELECOM SERVICE\nASSURANCE AGENT")
    run.bold = True
    run.font.name = "Aptos Display"
    run.font.size = Pt(28)
    run.font.color.rgb = RGBColor.from_string(NAVY)
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("CAPSTONE PROJECT").bold = True
    subtitle.runs[0].font.size = Pt(14)
    subtitle.runs[0].font.color.rgb = RGBColor.from_string(GREEN)
    document.add_paragraph("\n")
    phase = document.add_paragraph()
    phase.alignment = WD_ALIGN_PARAGRAPH.CENTER
    phase_run = phase.add_run("PHASE 1")
    phase_run.bold = True
    phase_run.font.size = Pt(38)
    phase_run.font.color.rgb = RGBColor.from_string(BLUE)
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("Understand the Problem and Define Success")
    title_run.bold = True
    title_run.font.size = Pt(20)
    title_run.font.color.rgb = RGBColor.from_string(NAVY)
    document.add_paragraph("\n")
    details = document.add_paragraph()
    details.alignment = WD_ALIGN_PARAGRAPH.CENTER
    details.add_run(
        "Industry Scenario: Business Operations - AI Operations Copilot\n"
        "Primary User: NOC Service-Assurance Engineer\n"
        "Safety Boundary: Read-Only Decision Support"
    )
    document.add_page_break()


def parse_markdown(document: Document, current_diagram: Path, agent_diagram: Path) -> None:
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    index = 0
    in_code = False
    while index < len(lines):
        line = lines[index].rstrip()
        if line.startswith("# "):
            index += 1
            continue
        if line.startswith("```"):
            in_code = not in_code
            index += 1
            continue
        if in_code:
            index += 1
            continue
        if line.startswith("## "):
            document.add_heading(clean_markup(line[3:]), level=1)
        elif line.startswith("### "):
            heading = clean_markup(line[4:])
            document.add_heading(heading, level=2)
            if heading == "Current workflow":
                document.add_picture(str(current_diagram), width=Inches(6.6))
                caption = document.add_paragraph("Figure 1. Current manual NOC incident-investigation workflow")
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption.runs[0].italic = True
            elif heading == "Agent-assisted workflow":
                document.add_picture(str(agent_diagram), width=Inches(6.6))
                caption = document.add_paragraph("Figure 2. Safety-first multi-agent investigation and escalation workflow")
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption.runs[0].italic = True
        elif line.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                rows.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
                index += 1
            add_table(document, rows)
            continue
        elif re.match(r"^\d+\. ", line):
            document.add_paragraph(clean_markup(re.sub(r"^\d+\. ", "", line)), style="List Number")
        elif line.startswith("- "):
            document.add_paragraph(clean_markup(line[2:]), style="List Bullet")
        elif line.startswith("**") and line.endswith("**"):
            paragraph = document.add_paragraph()
            paragraph.add_run(clean_markup(line)).bold = True
        elif line.strip():
            document.add_paragraph(clean_markup(line))
        index += 1


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    current_diagram = ASSETS / "current_noc_workflow.png"
    agent_diagram = ASSETS / "multi_agent_workflow.png"
    create_current_workflow(current_diagram)
    create_agent_workflow(agent_diagram)

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    configure_styles(document)
    add_header_footer(document)
    add_cover(document)
    parse_markdown(document, current_diagram, agent_diagram)
    document.save(OUTPUT)
    print(f"Created {OUTPUT}")
    print(f"Created {current_diagram}")
    print(f"Created {agent_diagram}")


if __name__ == "__main__":
    main()
