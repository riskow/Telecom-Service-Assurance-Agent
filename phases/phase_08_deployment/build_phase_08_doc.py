"""Build the concise Phase 8 deployment-readiness Word report."""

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


OUTPUT = HERE / "Phase_08_Deployment_Readiness.docx"
ASSETS = HERE / "assets"


def build_diagrams() -> tuple[Path, Path]:
    ASSETS.mkdir(exist_ok=True)

    deployment_path = ASSETS / "phase08_local_deployment.png"
    image = Image.new("RGB", (1800, 720), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Local and container deployment", size=34, bold=True)
    boxes = [
        ((65, 155, 380, 385), "NOC client\nHTTP JSON", "#EAF2F8"),
        ((480, 155, 795, 385), "Threaded HTTP server\n/health\n/investigate", "#FFF4D6"),
        ((895, 155, 1210, 385), "Telecom service\nvalidate + diagnose\nfallback", "#E7F4EA"),
        ((1310, 155, 1735, 385), "Structured JSONL\ntrace + latency + error\nredacted values", "#F1EAF8"),
    ]
    for box, label, fill in boxes:
        rounded_box(draw, box, label, fill)
    for left, right in zip(boxes, boxes[1:]):
        arrow(draw, (left[0][2] + 14, 270), (right[0][0] - 14, 270))
    rounded_box(draw, (180, 500, 760, 650), "LOCAL\nPython 3.11+ and repository .venv\nloopback:8508", "#DDEFE4")
    rounded_box(draw, (1040, 500, 1620, 650), "CONTAINER\npython:3.12-slim\nport 8508", "#DDEFE4")
    image.save(deployment_path)

    failure_path = ASSETS / "phase08_failure_paths.png"
    image = Image.new("RGB", (1800, 860), "white")
    draw = ImageDraw.Draw(image)
    centered(draw, (40, 15, 1760, 85), "Finite runtime outcomes", size=34, bold=True)
    rounded_box(draw, (650, 120, 1150, 290), "Investigation request", "#EAF2F8")
    outcomes = [
        ((40, 510, 410, 735), "200 SUCCESS\nrecord returned\ntrace completed", "#DDEFE4", "#3A8056"),
        ((490, 510, 860, 735), "400 / 404\ninvalid or missing data\nclear corrective message", "#FFF4D6", "#A66B00"),
        ((940, 510, 1310, 735), "503 DEPENDENCY\ndegraded response\nmanual escalation", "#F5DEDE", "#A94343"),
        ((1390, 510, 1760, 735), "500 INTERNAL\nsafe generic response\nno detail leakage", "#F1EAF8", "#6C4B8B"),
    ]
    for box, label, fill, outline in outcomes:
        rounded_box(draw, box, label, fill, outline)
        target_x = (box[0] + box[2]) // 2
        draw.line([(900, 290), (900, 400), (target_x, 400), (target_x, 490)], fill=outline, width=6)
        draw.polygon([(target_x, 510), (target_x - 11, 490), (target_x + 11, 490)], fill=outline)
    centered(
        draw,
        (100, 770, 1700, 835),
        "Every investigation outcome records trace ID, HTTP status, latency, error type and finite trace steps.",
        size=24,
        fill="#465566",
    )
    image.save(failure_path)
    return deployment_path, failure_path


def add_running_furniture(document: Document) -> None:
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    set_run(header.add_run("TELECOM SERVICE ASSURANCE AGENT  |  PHASE 8"), 9, MUTED, True)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(footer.add_run("Phase 8  |  "), 9, MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def add_masthead(document: Document) -> None:
    title = document.add_paragraph()
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(4)
    set_run(title.add_run("PHASE 8"), 23, "000000", True)
    subtitle = document.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_run(subtitle.add_run("Deployment Readiness"), 15, DARK_BLUE, True)
    rows = [
        ("Project", "Telecom Service Assurance Agent"),
        ("Deployment", "Local HTTP service and Docker image"),
        ("Runtime", "Python 3.11+; no third-party runtime dependency"),
        ("Observability", "Structured JSONL latency, error and trace events"),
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


def add_labelled_paragraph(document: Document, label: str, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    set_run(paragraph.add_run(f"{label}: "), 10.5, "000000", True)
    set_run(paragraph.add_run(text), 10.5)


def build_document() -> None:
    deployment_diagram, failure_diagram = build_diagrams()
    document = Document()
    style_document(document)
    add_running_furniture(document)
    add_masthead(document)

    document.add_heading("Implementation summary", level=1)
    add_paragraph(
        document,
        "Phase 8 provides an independently deployable HTTP service with health and investigation "
        "endpoints. The package includes local startup, container configuration, environment defaults, "
        "structured logging, trace IDs and controlled failure responses.",
    )
    add_table(
        document,
        ["Required task", "Implemented evidence"],
        [
            ["Deploy locally or cloud", "A live local server is exercised on an available port; Dockerfile packages the same service."],
            ["Latency and error logs", "Every investigation writes latency_ms, error_type, HTTP status and trace steps to JSONL."],
            ["Graceful failures", "Invalid input, missing data, dependency failure and unexpected failure have finite safe responses."],
            ["Assumptions and limits", "Runtime, security, integration, scaling and observability boundaries are stated explicitly."],
        ],
        [2600, 6760],
    )

    document.add_heading("Deployment package", level=1)
    add_picture(
        document,
        deployment_diagram,
        "Figure 1. The same packaged service runs locally or in a Python container.",
        "A NOC client sends HTTP JSON to health or investigation endpoints. The threaded server calls the telecom service, which writes redacted JSONL trace, latency and error events. Local and container runtime options are shown.",
    )
    add_paragraph(
        document,
        "run_local.py starts the service at 127.0.0.1:8508 by default. pyproject.toml defines the "
        "installable package and command entry point. Dockerfile uses Python 3.12 slim and exposes port 8508.",
    )

    document.add_heading("Logging and tracing", level=1)
    add_table(
        document,
        ["Field", "Purpose", "Example"],
        [
            ["trace_id", "Correlates response and log event", "UUID"],
            ["latency_ms", "Measures end-to-end service handling", "0.030"],
            ["outcome / http_status", "Makes success and fallback observable", "dependency_failure / 503"],
            ["error_type", "Records the failure class without returning internals", "ConnectionError"],
            ["trace", "Shows finite processing stages", "received, validated, failed, fallback"],
        ],
        [1900, 4460, 3000],
    )
    add_paragraph(
        document,
        "Logs are one JSON object per line. Common API key, token, password, secret, email and Indian "
        "mobile-number patterns are replaced with [REDACTED] before writing.",
    )

    document.add_heading("Graceful failure handling", level=1)
    add_picture(
        document,
        failure_diagram,
        "Figure 2. Successful, validation, dependency and internal outcomes terminate with a logged response.",
        "An investigation request reaches one of four finite outcomes: success, invalid or missing data, dependency failure with manual escalation, or internal failure with a generic safe response. Every branch is logged.",
    )
    add_table(
        document,
        ["Condition", "HTTP", "Client behaviour"],
        [
            ["Valid approved service", "200", "Return deterministic diagnosis and action"],
            ["Missing ID or invalid body", "400", "Explain the correction; no retry loop"],
            ["Unknown service", "404", "Request manual source-system validation"],
            ["Provider timeout or connection failure", "503", "Return degraded mode and manual escalation"],
            ["Unexpected internal error", "500", "Return a generic safe message without technical leakage"],
        ],
        [3200, 900, 5260],
    )

    document.add_heading("Deployment assumptions and limitations", level=1)
    add_labelled_paragraph(document, "Runtime", "Python 3.11 or newer is available; local commands use the repository .venv.")
    add_labelled_paragraph(document, "Security", "Loopback is the default. Authentication, authorization and TLS are required before external exposure.")
    add_labelled_paragraph(document, "Integrations", "Dummy records replace live OSS, KPI, alarm, ticketing, FAISS and OpenAI services.")
    add_labelled_paragraph(document, "Logging", "JSONL supports this single-process demonstration; production needs centralized retention and access controls.")
    add_labelled_paragraph(document, "Operations", "No autoscaling, durable queue, rate limiting, orchestration manifest or distributed tracing backend is included.")
    add_labelled_paragraph(document, "Evidence", "Failure injection demonstrates fallback logic; it is not a resilience, security or load test.")

    document.add_heading("Run and test evidence", level=1)
    add_paragraph(document, "Run from the repository root with the project virtual environment:")
    code = document.add_paragraph()
    code.paragraph_format.left_indent = Pt(14)
    code.paragraph_format.space_after = Pt(8)
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe phases\\phase_08_deployment\\run_demo.py\n"), 9.5, "0B2545")
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe phases\\phase_08_deployment\\run_local.py\n"), 9.5, "0B2545")
    set_run(code.add_run(".\\.venv\\Scripts\\python.exe -m pytest phases\\phase_08_deployment\\test_phase_08.py -q"), 9.5, "0B2545")
    add_paragraph(
        document,
        "Eight tests cover live health and investigation endpoints, latency and trace fields, "
        "dependency fallback, missing and unknown services, redaction, invalid JSON and package artefacts.",
    )

    properties = document.core_properties
    properties.title = "Phase 8: Deployment Readiness"
    properties.subject = "Local packaging, structured observability and graceful runtime failure handling"
    properties.author = "Telecom Service Assurance Agent Project Team"
    properties.keywords = "deployment, packaging, logging, tracing, latency, failure handling, Docker"
    document.save(OUTPUT)


if __name__ == "__main__":
    build_document()
