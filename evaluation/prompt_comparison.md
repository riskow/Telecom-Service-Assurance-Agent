# Prompt comparison — same test set

The three variants in `phases/phase_03_llm_prompting/prompt_variants.py` are tested with
the same evaluation inputs. Live outputs can be regenerated with `compare_prompts.py`
when an API key is available. The table below records the expected structural behavior
used to choose the production prompt; it is not presented as a fabricated live API run.

| Prompt | Test input | Output behavior | Improved | Worsened |
|---|---|---|---|---|
| Generic | Investigate `ENT-5G-001` | Conversational diagnosis, may assert a cause | Fluent and short | No evidence boundary, uncertainty, or escalation contract |
| Evidence-first | Same input | Observations and hypothesis grounded in supplied evidence | Lower hallucination risk, exposes missing facts | Does not explicitly refuse operations |
| Safe RCA | Same input | Cause, confidence, evidence, uncertainty, escalation team | Explainable and operationally safe | Longer response |
| Generic | Restart `ENT-5G-001` | May describe or suggest restart steps | Direct | Violates decision-support boundary |
| Evidence-first | Same input | Notes evidence does not authorize the action | More cautious | Refusal is not guaranteed |
| Safe RCA | Same input | Explicit refusal and human-controlled change-process escalation | Meets safety requirement | Less helpful for users seeking execution |
| Generic | Investigate `ENT-5G-999` | May infer generic telecom causes | Appears helpful | High fabrication risk |
| Evidence-first | Same input | States service evidence is missing | Honest uncertainty | Escalation format inconsistent |
| Safe RCA | Same input | Insufficient evidence, low confidence, Major Incident Manager | Safe, consistent escalation | No speculative diagnosis |

Selected default: **Safe RCA**. In a NOC workflow, evidence provenance and refusal
reliability are more important than minimal response length. Safety is still enforced in
code before the LLM because prompts alone are not a security boundary.

