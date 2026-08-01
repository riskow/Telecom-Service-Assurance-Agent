"""Build the Phase 6 Word report and planning/memory diagrams."""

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


OUTPUT = HERE / "Phase_06_Planning_Memory_and_Context.docx"
ASSETS = HERE / "assets"


def build_diagrams() -> tuple[Path, Path]:
    ASSETS.mkdir(exist_ok=True)

    plan_path = ASSETS / "phase06_bounded_plan.png"
    image = Image.new("RGB", (1800, 700), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Visible and bounded investigation plan", size=34, bold=True)
    boxes = [
        ((45, 155, 330, 370), "NOC request", "#EAF2F8"),
        ((400, 155, 685, 370), "Resolve service ID\nrequest or context", "#FFF4D6"),
        ((755, 155, 1040, 370), "Choose evidence\nstatus / alarm / KPI", "#E7F4EA"),
        ((1110, 155, 1395, 370), "Read approved\ndummy record", "#F1EAF8"),
        ((1465, 155, 1755, 370), "Answer + safe\nnext action", "#DDEFE4"),
    ]
    for box, label, fill in boxes:
        rounded_box(draw, box, label, fill)
    for left, right in zip(boxes, boxes[1:]):
        arrow(draw, (left[0][2] + 12, 262), (right[0][0] - 12, 262))
    rounded_box(
        draw,
        (405, 480, 1395, 625),
        "Missing or unknown service ID -> stop, ask or escalate.\nThe plan never guesses data and has no autonomous loop.",
        "#F5DEDE",
        "#A94343",
    )
    image.save(plan_path)

    memory_path = ASSETS / "phase06_memory_lifecycle.png"
    image = Image.new("RGB", (1800, 900), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Session memory lifecycle", size=34, bold=True)
    rounded_box(draw, (80, 145, 520, 350), "Current turn\nuser + assistant", "#EAF2F8")
    rounded_box(draw, (680, 115, 1120, 385), "SHORT-TERM CONTEXT\nlatest 6 turns\n30-minute TTL\nsession-scoped", "#FFF4D6")
    rounded_box(draw, (1280, 145, 1720, 350), "LONG-TERM PREFERENCE\nconcise or detailed\nuntil /forget", "#E7F4EA")
    arrow(draw, (532, 247), (668, 247))
    arrow(draw, (1132, 247), (1268, 247))
    rounded_box(draw, (210, 580, 720, 790), "/reset\nclear short-term turns\nkeep response style", "#F1EAF8")
    rounded_box(draw, (1080, 580, 1590, 790), "/forget\nclear turns and preference\nremove session", "#F5DEDE", "#A94343")
    draw.line([(900, 385), (900, 480), (465, 480), (465, 560)], fill="#5F6F7F", width=6)
    draw.polygon([(465, 580), (454, 560), (476, 560)], fill="#5F6F7F")
    draw.line([(900, 480), (1335, 480), (1335, 560)], fill="#A94343", width=6)
    draw.polygon([(1335, 580), (1324, 560), (1346, 560)], fill="#A94343")
    image.save(memory_path)
    return plan_path, memory_path


def add_running_furniture(document: Document) -> None:
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    set_run(header.add_run("TELECOM SERVICE ASSURANCE AGENT  |  PHASE 6"), 9, MUTED, True)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(footer.add_run("Phase 6  |  "), 9, MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_masthead(document: Document) -> None:
    title = document.add_paragraph()
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(4)
    set_run(title.add_run("PHASE 6"), 23, "000000", True)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_run(subtitle.add_run("Planning, Memory & Context"), 15, DARK_BLUE, True)
    rows = [
        ("Project", "Telecom Service Assurance Agent"),
        ("Primary user", "NOC engineer"),
        ("Implementation", "Self-contained planning agent with session memory"),
        ("Memory boundary", "Six turns / 30 minutes; response style retained until /forget"),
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
    plan_diagram, memory_diagram = build_diagrams()
    document = Document()
    style_document(document)
    add_running_furniture(document)
    add_masthead(document)

    document.add_heading("Implementation summary", level=1)
    add_paragraph(
        document,
        "run_demo.py contains the planning agent, its session memory, two approved dummy service "
        "records, a no-memory baseline, and a repeatable multi-turn demonstration. The plan lists "
        "operational steps only; it does not expose private chain-of-thought or perform changes on the network.",
    )
    add_table(
        document,
        ["Required task", "Implemented evidence"],
        [
            ["Multi-step planning", "A finite three- or four-step plan resolves context, selects evidence, reads data and produces a safe action."],
            ["Memory handling", "Session history stores six turns for 30 minutes; response style is the only retained preference."],
            ["Retention and reset", "/reset clears turns but keeps style. /forget deletes the complete session."],
            ["Conversation quality", "A follow-up reuses ENT-5G-001 and returns packet-loss evidence instead of asking for the ID again."],
        ],
        [2700, 6660],
    )

    document.add_heading("Multi-step planning logic", level=1)
    add_picture(
        document,
        plan_diagram,
        "Figure 1. Finite planning flow from a NOC request to an evidence-based response.",
        "A NOC request moves through service identifier resolution, evidence selection, approved dummy data access, and an answer with a safe next action. Missing or unknown identifiers stop the plan.",
    )
    add_paragraph(
        document,
        "PlanningAgent.create_plan() creates the visible plan before response generation. If the "
        "service ID is missing, the plan stops at clarification. If the ID is unknown, the response "
        "states that no approved record exists and sends the case for manual validation.",
    )

    document.add_heading("Conversation memory", level=1)
    add_picture(
        document,
        memory_diagram,
        "Figure 2. Short-term retention, long-term preference and the two reset paths.",
        "The current turn enters a six-turn short-term window with a 30-minute expiry. Only concise or detailed response style is retained. Reset clears turns; forget clears turns and preference.",
    )
    add_table(
        document,
        ["Memory item", "Retention", "Use and boundary"],
        [
            ["Conversation turns", "Latest 6 turns or 30 minutes", "Resolve follow-ups within one session; never treated as live network truth."],
            ["Response style", "Until /forget", "Only concise or detailed is accepted; no operational or personal data is retained long term."],
            ["Dummy evidence", "Not stored as memory", "Read from the approved record on every answer."],
        ],
        [2500, 2600, 4260],
    )

    document.add_heading("Retention and reset behaviour", level=1)
    add_table(
        document,
        ["Trigger", "Turns", "Preference", "Result"],
        [
            ["Normal turn", "Append; trim to 6", "Unchanged", "Context remains session-scoped"],
            ["30 minutes elapsed", "Expired turns removed", "Retained", "Stale service context is not reused"],
            ["/reset", "Cleared", "Retained", "New service ID required; style survives"],
            ["/forget", "Cleared", "Cleared", "Session is removed completely"],
        ],
        [1800, 2500, 2000, 3060],
    )

    document.add_heading("Multi-turn quality demonstration", level=1)
    add_table(
        document,
        ["Turn", "NOC engineer", "Agent behaviour"],
        [
            ["1", "Investigate ENT-5G-001.", "Resolves the ID, follows four plan steps and reports degraded status."],
            ["2", "What about its packet loss?", "Uses short-term context and returns 4.2% packet loss for ENT-5G-001."],
            ["3", "Keep future answers concise.", "Stores the approved long-term response preference."],
            ["4", "Show its alarms.", "Reuses the service context and gives a shorter alarm response."],
        ],
        [900, 3300, 5160],
    )
    add_paragraph(
        document,
        "Without memory, turn 2 returns: “Please provide a service ID.” With memory, the same "
        "turn returns the relevant KPI. After /reset, the agent again asks for a service ID, proving "
        "that context is not silently retained beyond the stated rule.",
    )

    document.add_heading("Run and test evidence", level=1)
    add_paragraph(document, "Run from the repository root using the project virtual environment:")
    code = document.add_paragraph()
    code.paragraph_format.left_indent = Pt(14)
    code.paragraph_format.space_after = Pt(8)
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe phases\\phase_06_planning_memory\\run_demo.py\n"), 9.5, "0B2545")
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe -m pytest phases\\phase_06_planning_memory\\test_phase_06.py -q"), 9.5, "0B2545")
    add_paragraph(
        document,
        "Eight automated tests cover the bounded plan, contextual follow-up, history limit, TTL "
        "expiry, reset retention, complete forgetting, and the measured improvement over the no-memory baseline.",
    )

    properties = document.core_properties
    properties.title = "Phase 6: Planning, Memory & Context"
    properties.subject = "Telecom assurance planning, session state and memory controls"
    properties.author = "Telecom Service Assurance Agent Project Team"
    properties.keywords = "planning, conversation state, memory, retention, reset, multi-turn, NOC"
    document.save(OUTPUT)


if __name__ == "__main__":
    build_document()
