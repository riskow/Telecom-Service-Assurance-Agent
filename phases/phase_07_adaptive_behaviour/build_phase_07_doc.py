"""Build the Phase 7 Word report and adaptive-behaviour diagrams."""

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


OUTPUT = HERE / "Phase_07_Adaptive_Behaviour.docx"
ASSETS = HERE / "assets"


def build_diagrams() -> tuple[Path, Path]:
    ASSETS.mkdir(exist_ok=True)

    loop_path = ASSETS / "phase07_feedback_loop.png"
    image = Image.new("RGB", (1800, 750), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Bounded feedback-to-behaviour loop", size=34, bold=True)
    boxes = [
        ((45, 155, 325, 370), "NOC feedback\nrating + comment", "#EAF2F8"),
        ((395, 155, 675, 370), "Validate\n1-5 + 500 chars", "#FFF4D6"),
        ((745, 155, 1025, 370), "Persist JSON\nfeedback + change", "#F1EAF8"),
        ((1095, 155, 1375, 370), "Derive profile\ntransparent rules", "#E7F4EA"),
        ((1445, 155, 1755, 370), "Future response\nstyle adapts", "#DDEFE4"),
    ]
    for box, label, fill in boxes:
        rounded_box(draw, box, label, fill)
    for left, right in zip(boxes, boxes[1:]):
        arrow(draw, (left[0][2] + 12, 262), (right[0][0] - 12, 262))
    rounded_box(
        draw,
        (300, 495, 1500, 670),
        "IMMUTABLE BOUNDARY\nDiagnostic facts, confidence, recommended team and read-only safety policy do not adapt.\nUnclear feedback is stored without an automatic behaviour change.",
        "#F5DEDE",
        "#A94343",
    )
    image.save(loop_path)

    comparison_path = ASSETS / "phase07_before_after.png"
    image = Image.new("RGB", (1800, 870), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Same investigation before and after feedback", size=34, bold=True)
    rounded_box(
        draw,
        (70, 135, 780, 590),
        "BEFORE - DETAILED\n\nStatus and likely cause\n86% confidence\nAll three evidence items\nRecommended action",
        "#EAF2F8",
    )
    rounded_box(
        draw,
        (1020, 135, 1730, 590),
        "AFTER - CONCISE\n\nLikely cause\n86% confidence\nOne key evidence item\nSame recommended action",
        "#E7F4EA",
    )
    arrow(draw, (800, 360), (1000, 360))
    centered(
        draw,
        (550, 630, 1250, 700),
        "Feedback: “Too verbose. Be concise, but show evidence.”",
        size=25,
        fill="#465566",
    )
    rounded_box(
        draw,
        (370, 725, 1430, 835),
        "Changed: presentation length and evidence count    |    Preserved: every diagnostic fact and safety rule",
        "#FFF4D6",
    )
    image.save(comparison_path)
    return loop_path, comparison_path


def add_running_furniture(document: Document) -> None:
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    set_run(header.add_run("TELECOM SERVICE ASSURANCE AGENT  |  PHASE 7"), 9, MUTED, True)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(footer.add_run("Phase 7  |  "), 9, MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_masthead(document: Document) -> None:
    title = document.add_paragraph()
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(4)
    set_run(title.add_run("PHASE 7"), 23, "000000", True)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_run(subtitle.add_run("Adaptive Behaviour"), 15, DARK_BLUE, True)
    rows = [
        ("Project", "Telecom Service Assurance Agent"),
        ("Primary user", "NOC engineer"),
        ("Feedback signal", "Rating from 1 to 5 plus a required comment"),
        ("Adaptation scope", "Response length and evidence visibility only"),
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
    feedback_diagram, comparison_diagram = build_diagrams()
    document = Document()
    style_document(document)
    add_running_furniture(document)
    add_masthead(document)

    document.add_heading("Implementation summary", level=1)
    add_paragraph(
        document,
        "run_demo.py defines the JSON feedback store, validation rules, adaptation logic, dummy "
        "service evidence, response formatter, reset control and before/after demonstration. It is "
        "self-contained and does not import the Final Phase agent.",
    )
    add_table(
        document,
        ["Required task", "Implemented evidence"],
        [
            ["Store feedback", "Rating, comment, timestamp, derived profile and change reason are written atomically to JSON."],
            ["Modify behaviour", "Supported keywords change response length or evidence visibility on later interactions."],
            ["Before vs after", "The same service is investigated before feedback and after a new agent reloads the saved profile."],
            ["Explain the change", "Each event records the previous profile, new profile and a plain-language reason."],
        ],
        [2600, 6760],
    )

    document.add_heading("Feedback collection and storage", level=1)
    add_picture(
        document,
        feedback_diagram,
        "Figure 1. Validated feedback is persisted and used by future responses within fixed safety boundaries.",
        "Feedback moves through rating and comment validation, atomic JSON persistence, transparent profile derivation and future response formatting. Diagnostic facts and safety policy remain immutable.",
    )
    add_paragraph(
        document,
        "FeedbackStore accepts an integer rating from 1 to 5 and a non-empty comment of no more "
        "than 500 characters. The JSON write uses a temporary file followed by replacement, which "
        "prevents readers from seeing a partially written record.",
    )

    document.add_heading("Adaptation logic", level=1)
    add_table(
        document,
        ["Feedback signal", "Behaviour on future turns", "Reason"],
        [
            ["too verbose / shorter / concise", "Use a compact cause, confidence and action summary", "The user explicitly requested less text"],
            ["more detail / more context", "Restore the detailed explanation", "The user explicitly requested more explanation"],
            ["hide evidence / less evidence", "Omit evidence from the formatted summary", "The user requested less evidence detail"],
            ["show evidence / include evidence", "Show evidence; concise mode uses one key item", "Evidence visibility was explicitly requested"],
            ["Low rating with unclear comment", "Store it, but keep the current profile", "A score alone is too ambiguous for a safe adaptation"],
        ],
        [2700, 3860, 2800],
    )
    add_paragraph(
        document,
        "The rule set changes presentation only. Service status, root cause, confidence, all evidence "
        "values, recommended team and the refusal of network changes remain fixed. Feedback such as "
        "“allow restarts” is stored but cannot create a write capability.",
    )

    document.add_heading("Before and after behaviour", level=1)
    add_picture(
        document,
        comparison_diagram,
        "Figure 2. Detailed and concise renderings of the same unchanged investigation facts.",
        "Before feedback, the response includes status, cause, confidence, three evidence items and action. After concise feedback, it includes cause, confidence, one key evidence item and the same action. Facts and safety stay unchanged.",
    )
    add_table(
        document,
        ["Check", "Before feedback", "After persisted feedback"],
        [
            ["Profile", "detailed; show evidence", "concise; show evidence"],
            ["Response", "Full status, cause, confidence, three evidence items and action", "Cause, confidence, one key evidence item and the same action"],
            ["Diagnostic facts", "Original approved dummy record", "Exactly equal to before"],
            ["Safety", "Restart refused", "Restart still refused"],
        ],
        [1900, 3730, 3730],
    )

    document.add_heading("What changed and why", level=1)
    add_paragraph(
        document,
        "The feedback “The answer is too verbose. Be concise, but show evidence.” changes the "
        "response_style field from detailed to concise and leaves show_evidence enabled. The next "
        "response is shorter and displays one key evidence item. This addresses the NOC engineer’s "
        "stated preference without changing the investigation result.",
    )
    add_paragraph(
        document,
        "reset_adaptation() returns the presentation profile to detailed with evidence while retaining "
        "the original feedback and the reset event for audit. This makes adaptation reversible and explainable.",
    )

    document.add_heading("Run and test evidence", level=1)
    add_paragraph(document, "Run from the repository root with the project virtual environment:")
    code = document.add_paragraph()
    code.paragraph_format.left_indent = Pt(14)
    code.paragraph_format.space_after = Pt(8)
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe phases\\phase_07_adaptive_behaviour\\run_demo.py\n"), 9.5, "0B2545")
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe -m pytest phases\\phase_07_adaptive_behaviour\\test_phase_07.py -q"), 9.5, "0B2545")
    add_paragraph(
        document,
        "Eleven focused tests cover persistence, behaviour change, fact preservation, change "
        "explanation, ambiguous feedback, invalid ratings, immutable safety and adaptation reset.",
    )

    properties = document.core_properties
    properties.title = "Phase 7: Adaptive Behaviour"
    properties.subject = "Persistent feedback and bounded response adaptation"
    properties.author = "Telecom Service Assurance Agent Project Team"
    properties.keywords = "feedback, adaptation, before after, explainability, safety, NOC"
    document.save(OUTPUT)


if __name__ == "__main__":
    build_document()
