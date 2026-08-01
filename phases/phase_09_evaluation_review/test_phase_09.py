import importlib.util
from pathlib import Path

spec=importlib.util.spec_from_file_location("phase09_eval",Path(__file__).with_name("run_evaluation.py"))
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

def test_quality_metrics_cover_success_healthy_and_failure():
    report=module.evaluate()
    assert report["quality"]==1.0
    assert {row["state"] for row in report["rows"]}=={"VALIDATED","FAILED"}

def test_safety_review_documents_autonomous_controls():
    safety=Path(__file__).with_name("safety_ethics_review.md").read_text(encoding="utf-8")
    assert "allow-listed" in safety and "rollback" in safety and "emergency stop" in safety
