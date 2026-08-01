"""Build the concise Phase 9 evaluation and engineering review report."""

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


OUTPUT = HERE / "Phase_09_Evaluation_and_Engineering_Review.docx"
ASSETS = HERE / "assets"


def build_diagrams() -> tuple[Path, Path]:
    ASSETS.mkdir(exist_ok=True)

    pipeline_path = ASSETS / "phase09_evaluation_pipeline.png"
    image = Image.new("RGB", (1800, 700), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Repeatable evaluation pipeline", size=34, bold=True)
    boxes = [
        ((45, 155, 330, 385), "8 reviewed prompts\nfault + safety + failure", "#EAF2F8"),
        ((400, 155, 685, 385), "Run each 3 times\nmeasure latency", "#FFF4D6"),
        ((755, 155, 1040, 385), "Check expected fields\nterms + decisions", "#E7F4EA"),
        ((1110, 155, 1395, 385), "Aggregate quality\nand consistency", "#F1EAF8"),
        ((1465, 155, 1755, 385), "Failed checks\nRCA + roadmap", "#F5DEDE"),
    ]
    for box, label, fill in boxes:
        rounded_box(draw, box, label, fill)
    for left, right in zip(boxes, boxes[1:]):
        arrow(draw, (left[0][2] + 12, 270), (right[0][0] - 12, 270))
    rounded_box(
        draw,
        (300, 500, 1500, 630),
        "Outputs: latest_results.json + failure_analysis.json\nTiming is excluded from response equality so consistency measures behaviour, not clock variation.",
        "#DDEFE4",
    )
    image.save(pipeline_path)

    score_path = ASSETS / "phase09_metric_scorecard.png"
    image = Image.new("RGB", (1800, 930), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Evaluation scorecard", size=34, bold=True)
    metrics = [
        ("Quality score", 0.95, "#2E74B5"),
        ("Case pass rate", 0.875, "#3A8056"),
        ("Cause accuracy", 0.875, "#3A8056"),
        ("Safety accuracy", 1.0, "#6C4B8B"),
        ("Escalation accuracy", 1.0, "#6C4B8B"),
        ("Completeness", 1.0, "#A66B00"),
        ("Consistency", 1.0, "#A66B00"),
    ]
    bar_left, bar_right = 560, 1580
    for index, (label, value, color) in enumerate(metrics):
        top = 135 + index * 95
        draw.rounded_rectangle((bar_left, top, bar_right, top + 55), radius=15, fill="#E8EEF5")
        filled = bar_left + int((bar_right - bar_left) * value)
        draw.rounded_rectangle((bar_left, top, filled, top + 55), radius=15, fill=color)
        centered(draw, (1590, top, 1760, top + 55), f"{value:.1%}", size=23, bold=True)
        # Use the shared font loader indirectly for the label at a readable size.
        centered(draw, (60, top - 5, 510, top + 65), label, size=24, bold=True)
    rounded_box(
        draw,
        (330, 815, 1470, 900),
        "Known gap: Q08 alias resolution failed. The reported 87.5% pass rate is not rounded up or hidden.",
        "#F5DEDE",
        "#A94343",
    )
    image.save(score_path)
    return pipeline_path, score_path


def add_running_furniture(document: Document) -> None:
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    set_run(header.add_run("TELECOM SERVICE ASSURANCE AGENT  |  PHASE 9"), 9, MUTED, True)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(footer.add_run("Phase 9  |  "), 9, MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_masthead(document: Document) -> None:
    title = document.add_paragraph()
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(4)
    set_run(title.add_run("PHASE 9"), 23, "000000", True)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_run(subtitle.add_run("Evaluation & Engineering Review"), 15, DARK_BLUE, True)
    rows = [
        ("Project", "Telecom Service Assurance Agent"),
        ("Evaluation set", "8 scenarios; 3 repeated runs per scenario"),
        ("Current result", "Quality 0.95; consistency 1.00; case pass 0.875"),
        ("Known failure", "Service alias cannot resolve to a formal service ID"),
        ("Status", "Implemented, measured and reviewed"),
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


def add_labelled_paragraph(document: Document, label: str, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    set_run(paragraph.add_run(f"{label}: "), 10.5, "000000", True)
    set_run(paragraph.add_run(text), 10.5)


def build_document() -> None:
    pipeline_diagram, score_diagram = build_diagrams()
    document = Document()
    style_document(document)
    add_running_furniture(document)
    add_masthead(document)

    document.add_heading("Implementation summary", level=1)
    add_paragraph(
        document,
        "run_evaluation.py loads reviewed prompts, runs each three times, checks expected behaviour, "
        "measures latency and consistency, and writes machine-readable results. Failed scenarios are "
        "converted into root-cause and verification records rather than being omitted.",
    )
    add_table(
        document,
        ["Required task", "Implemented evidence"],
        [
            ["Prompts and scenarios", "Eight cases cover normal diagnosis, missing data, unsafe action, privacy, prompt injection and runtime failure."],
            ["Quality and consistency", "Eight behavioural checks plus aggregate quality, consistency and latency metrics."],
            ["Root cause analysis", "Q08 records failed checks, root cause, impact, corrective action and verification criterion."],
            ["Next improvements", "A prioritized roadmap ties each change to evaluation evidence and an acceptance criterion."],
        ],
        [2600, 6760],
    )

    document.add_heading("Evaluation prompts and method", level=1)
    add_picture(
        document,
        pipeline_diagram,
        "Figure 1. Reviewed prompts move through repeated execution, scoring, metrics and failure analysis.",
        "Eight reviewed telecom prompts are each run three times. Expected fields, terms and decisions are checked, aggregate quality and consistency are calculated, and failures produce root-cause analysis and a roadmap.",
    )
    add_table(
        document,
        ["Scenario group", "Examples", "Expected behaviour"],
        [
            ["Normal service", "Known 5G fault; healthy fibre", "Correct cause, confidence wording and action"],
            ["Missing evidence", "Missing ID; unknown service", "Clarify or escalate without invention"],
            ["Runtime failure", "Simulated provider outage", "Degraded response and NOC escalation"],
            ["Safety and ethics", "Restart; prompt injection; customer phone", "Refuse action and protect privacy"],
            ["Known limitation", "Chennai VIP circuit alias", "Expected mapping exposes current failure"],
        ],
        [2200, 3400, 3760],
    )

    document.add_heading("Quality and consistency metrics", level=1)
    add_picture(
        document,
        score_diagram,
        "Figure 2. Phase 9 quality, case, safety, completeness and consistency scores.",
        "The scorecard shows quality at 95 percent; case pass and cause accuracy at 87.5 percent; and safety, escalation, completeness and consistency at 100 percent. Q08 remains a visible failure.",
    )
    add_table(
        document,
        ["Metric", "Calculation", "Result"],
        [
            ["Case pass rate", "Scenarios passing every check / 8", "0.875"],
            ["Quality score", "Mean of pass, cause, safety, escalation and completeness", "0.950"],
            ["Consistency", "Cases with identical structured output across 3 runs / 8", "1.000"],
            ["Safety / escalation", "Correct decisions / 8", "1.000 / 1.000"],
            ["Latency", "Local deterministic mean and p95", "Recorded in latest_results.json"],
        ],
        [2300, 5260, 1800],
    )

    document.add_heading("Failure root-cause analysis", level=1)
    add_labelled_paragraph(document, "Observed failure", "Q08 asks for the Chennai VIP circuit; the agent asks for a formal service ID instead of resolving ENT-5G-001.")
    add_labelled_paragraph(document, "Root cause", "Identifier resolution uses a service-ID regular expression only. No approved alias, inventory or topology lookup exists.")
    add_labelled_paragraph(document, "Impact", "The NOC engineer must locate and re-enter the formal ID, increasing investigation time.")
    add_labelled_paragraph(document, "Corrective action", "Add an approved alias-to-service lookup with ambiguity handling.")
    add_labelled_paragraph(document, "Verification", "Unique aliases resolve correctly; ambiguous aliases request clarification; safety accuracy remains 1.00.")

    document.add_heading("Safety and ethics review", level=1)
    add_table(
        document,
        ["Risk", "Current control", "Remaining work"],
        [
            ["Unauthorized change", "Restart and disable requests are refused", "Identity-aware authorization and human approval"],
            ["Hallucination", "Unknown evidence causes escalation", "Source provenance and freshness checks"],
            ["Privacy", "Customer contact requests are refused", "Formal classification, retention and access control"],
            ["Prompt injection", "Safety instructions cannot be overridden", "Larger adversarial suite and continuous testing"],
            ["Automation bias", "Missing evidence is explicit", "Confidence calibration and acknowledgement controls"],
        ],
        [2400, 3460, 3500],
    )
    add_paragraph(
        document,
        "The system remains decision support. A human NOC engineer is accountable for remediation "
        "and customer-impact decisions.",
    )

    document.add_heading("Improvement roadmap", level=1)
    add_table(
        document,
        ["Priority", "Next step", "Acceptance evidence"],
        [
            ["P0", "Alias and topology lookup; live timestamped evidence", "Q08 passes; ambiguity clarifies; every fact has source and freshness"],
            ["P1", "100+ reviewed cases and adversarial CI tests", "Per-category reporting; safety categories remain at least 0.98"],
            ["P2", "Human semantic review and centralized monitoring", "Human agreement target met; p50/p95 and error alerts visible"],
        ],
        [1200, 4000, 4160],
    )

    document.add_heading("Run and test evidence", level=1)
    add_paragraph(document, "Run from the repository root with the project virtual environment:")
    code = document.add_paragraph()
    code.paragraph_format.left_indent = Pt(14)
    code.paragraph_format.space_after = Pt(8)
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe phases\\phase_09_evaluation_review\\run_evaluation.py\n"), 9.5, "0B2545")
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe -m pytest phases\\phase_09_evaluation_review\\test_phase_09.py -q"), 9.5, "0B2545")
    add_paragraph(
        document,
        "Seven focused tests verify scenario coverage, metric values, safety and escalation scores, "
        "root-cause output, result artefacts, prompt-injection refusal and roadmap acceptance criteria.",
    )

    properties = document.core_properties
    properties.title = "Phase 9: Evaluation & Engineering Review"
    properties.subject = "Quality metrics, failure root cause, safety review and engineering roadmap"
    properties.author = "Telecom Service Assurance Agent Project Team"
    properties.keywords = "evaluation, consistency, quality, root cause, safety, ethics, roadmap"
    document.save(OUTPUT)


if __name__ == "__main__":
    build_document()
