import importlib.util
from pathlib import Path

spec=importlib.util.spec_from_file_location("phase07_demo",Path(__file__).with_name("run_demo.py"))
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
PlanRanking=module.PlanRanking

def test_validation_feedback_changes_approved_plan_ranking():
    ranking=PlanRanking(); approved=["protected-route","capacity-scale"]
    before=ranking.choose(approved); ranking.record(before,False); ranking.record("capacity-scale",True)
    assert ranking.choose(approved)=="capacity-scale"
