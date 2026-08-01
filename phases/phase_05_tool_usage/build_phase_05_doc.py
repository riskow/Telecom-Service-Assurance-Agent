"""Build the Phase 5 Word report and tool-routing diagrams."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


HERE = Path(__file__).resolve().parent
PHASE_04 = HERE.parent / "phase_04_knowledge_retrieval"
sys.path.insert(0, str(PHASE_04))

from build_phase_04_doc import (  # noqa: E402
    BLUE,
    DARK_BLUE,
    MUTED,
    add_paragraph,
    add_picture,
    add_table,
    arrow,
    centered,
    rounded_box,
    set_run,
    style_document,
)


OUTPUT = HERE / "Phase_05_Enable_Tool_Usage.docx"
ASSETS = HERE / "assets"


def build_diagrams() -> tuple[Path, Path]:
    ASSETS.mkdir(exist_ok=True)

    routing_path = ASSETS / "phase05_tool_routing.png"
    image = Image.new("RGB", (1800, 650), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 80), "Bounded tool selection and execution", size=34, bold=True)
    boxes = [
        ((45, 150, 325, 350), "NOC request", "#EAF2F8"),
        ((395, 150, 675, 350), "Input validation", "#F5DEDE"),
        ((745, 150, 1025, 350), "Keyword router\nsmallest useful plan", "#E7F4EA"),
        ((1095, 150, 1375, 350), "Schema + allow-list\nunique, max 3", "#FFF4D6"),
        ((1445, 150, 1755, 350), "Read-only tools\nevidence or error", "#F1EAF8"),
    ]
    for box, label, fill in boxes:
        rounded_box(draw, box, label, fill)
    for left, right in zip(boxes, boxes[1:]):
        arrow(draw, (left[0][2] + 12, 250), (right[0][0] - 12, 250))
    centered(
        draw,
        (150, 440, 1650, 590),
        "Targeted requests call only the relevant tools. A generic investigation may call all three, once each.\nThe Phase 5 file contains the tool definitions, schemas, routing, and execution logic.",
        size=25,
        fill="#465566",
    )
    image.save(routing_path)

    guardrail_path = ASSETS / "phase05_guardrails.png"
    image = Image.new("RGB", (1800, 790), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 80), "Guardrails and observable outcomes", size=34, bold=True)
    rounded_box(draw, (680, 115, 1120, 275), "Proposed tool call", "#EAF2F8")
    rounded_box(draw, (75, 440, 520, 650), "ALLOWED\nRead-only schema\nExecute once", "#DDEFE4", "#3A8056")
    rounded_box(draw, (675, 440, 1125, 650), "DUPLICATE / LIMIT\nDeduplicate or stop\nNo autonomous loop", "#FFF4D6", "#A66B00")
    rounded_box(draw, (1280, 440, 1725, 650), "UNKNOWN / WRITE\nReject with ToolError\nNo execution", "#F5DEDE", "#A94343")
    draw.line([(900, 275), (900, 360), (300, 360), (300, 420)], fill="#3A8056", width=6)
    draw.polygon([(300, 440), (289, 420), (311, 420)], fill="#3A8056")
    draw.line([(900, 275), (900, 420)], fill="#A66B00", width=6)
    draw.polygon([(900, 440), (889, 420), (911, 420)], fill="#A66B00")
    draw.line([(900, 360), (1500, 360), (1500, 420)], fill="#A94343", width=6)
    draw.polygon([(1500, 440), (1489, 420), (1511, 420)], fill="#A94343")
    centered(draw, (70, 690, 1730, 760), "All branches terminate with a result or explicit error; none can create an unbounded tool loop.", size=24, fill="#465566")
    image.save(guardrail_path)
    return routing_path, guardrail_path


def add_running_furniture(document: Document) -> None:
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    set_run(header.add_run("TELECOM SERVICE ASSURANCE AGENT  |  PHASE 5"), 9, MUTED, True)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(footer.add_run("Phase 5  |  "), 9, MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_masthead(document: Document) -> None:
    title = document.add_paragraph()
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(4)
    set_run(title.add_run("PHASE 5"), 23, "000000", True)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_run(subtitle.add_run("Enable Tool Usage"), 15, DARK_BLUE, True)
    rows = [
        ("Project", "Telecom Service Assurance Agent"),
        ("Primary user", "NOC engineer"),
        ("Implementation", "Self-contained routing to three defined read-only tools"),
        ("Guardrail", "Allow-list, input validation, deduplication and three-call maximum"),
        ("Status", "Implemented and tested"),
    ]
    for label, value in rows:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(2)
        set_run(paragraph.add_run(f"{label}: "), 10.5, "000000", True)
        set_run(paragraph.add_run(value), 10.5)
    rule = document.add_paragraph()
    rule.paragraph_format.space_before = Pt(8)
    rule.paragraph_format.space_after = Pt(10)
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "16")
    bottom.set(qn("w:color"), BLUE)
    borders.append(bottom)
    rule._p.get_or_add_pPr().append(borders)


def build_document() -> None:
    routing_diagram, guardrail_diagram = build_diagrams()
    document = Document()
    style_document(document)
    add_running_furniture(document)
    add_masthead(document)

    document.add_heading("Implementation summary", level=1)
    add_paragraph(
        document,
        "run_demo.py defines its own tools, schemas, dummy data, router, and executor. It does not "
        "import tool implementations from another project module. Selection is deterministic and only "
        "read-only functions with registered schemas can execute."
    )
    add_table(
        document,
        ["Requirement", "Implementation"],
        [
            ["At least two tools", "Three local functions cover service status, active alarms and KPI metrics."],
            ["Tool calling", "select_tools builds the plan; call_tool validates and invokes the selected function."],
            ["Correct selection", "Alarm and KPI requests select different two-tool plans."],
            ["Incorrect call", "restart_service is absent from the schema registry and returns Tool not allowed."],
            ["Loop safeguard", "Duplicate names are removed and no request can exceed three calls."],
        ],
        [2700, 6660],
    )

    document.add_heading("Tool schemas", level=1)
    add_paragraph(document, "Every tool accepts one required string input, service_id, and is marked read-only.")
    add_table(
        document,
        ["Tool", "What it reads", "Typical signal"],
        [
            ["get_service_status", "State, severity and region", "Included in every plan"],
            ["get_active_alarms", "Current service alarms", "alarm, alert"],
            ["get_kpi_metrics", "Latency, packet loss, availability", "KPI, latency, packet loss"],
        ],
        [3100, 3760, 2500],
    )

    document.add_heading("Routing and execution", level=1)
    add_picture(
        document,
        routing_diagram,
        "Figure 1. Request routing through validation, schema and execution controls.",
        "Flow from a NOC request through input validation, keyword routing, the schema allow-list and bounded read-only tool execution.",
    )
    add_paragraph(
        document,
        "A targeted request receives the smallest useful plan. Generic investigate, diagnose or "
        "analyse requests receive all three tools because the fault domain is not yet known. The "
        "plan is still finite and each name is executed at most once."
    )

    document.add_heading("Correct and incorrect usage", level=1)
    add_table(
        document,
        ["Case", "Selected or attempted", "Observed result"],
        [
            ["Show active alarms", "get_service_status + get_active_alarms", "Two successful results; no errors"],
            ["Check latency and packet loss", "get_service_status + get_kpi_metrics", "Status plus 85 ms latency and 4.2% packet loss"],
            ["Attempt restart_service", "restart_service", "Rejected: Tool not allowed; zero calls executed"],
            ["Repeat status 20 times", "get_service_status x20", "Deduplicated; exactly one call executed"],
        ],
        [2500, 3700, 3160],
    )

    document.add_heading("Safeguards and failure handling", level=1)
    add_picture(
        document,
        guardrail_diagram,
        "Figure 2. Guardrail outcomes for allowed, duplicate and forbidden calls.",
        "A proposed tool call branches to one allowed execution, duplicate or limit termination, or rejection of an unknown or write tool.",
    )
    add_paragraph(
        document,
        "Unknown tools, invalid service identifiers, and missing dummy records return explicit "
        "errors. They do not trigger retries. A restart request is rejected by the local allow-list "
        "because no write tool is defined."
    )

    document.add_heading("Run and test evidence", level=1)
    add_paragraph(document, "From the repository root:")
    code = document.add_paragraph()
    code.paragraph_format.left_indent = Pt(14)
    code.paragraph_format.space_after = Pt(8)
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe phases\\phase_05_tool_usage\\run_demo.py\n"), 9.5, "0B2545")
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe -m pytest phases\\phase_05_tool_usage\\test_phase_05.py -q"), 9.5, "0B2545")
    add_paragraph(
        document,
        "The demonstration records correct alarm and KPI routing, the rejected restart tool, and "
        "the duplicate-call safeguard. Automated tests cover schemas, selection, allow-listing, "
        "deduplication, the call limit, invalid identifiers, and missing services."
    )

    properties = document.core_properties
    properties.title = "Phase 5: Enable Tool Usage"
    properties.subject = "Telecom Service Assurance Agent tool routing and safeguards"
    properties.author = "Telecom Service Assurance Agent Project Team"
    properties.keywords = "tool calling, schemas, routing, guardrails, loop prevention, NOC"
    document.save(OUTPUT)


if __name__ == "__main__":
    build_document()
