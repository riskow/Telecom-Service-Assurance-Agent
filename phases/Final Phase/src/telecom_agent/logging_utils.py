import json,re
from pathlib import Path
from datetime import datetime,timezone
PATH=Path("logs/agent.jsonl");PATH.parent.mkdir(exist_ok=True)
PATTERNS=[re.compile(r"(?i)(api[_ -]?key|password|token|secret)\s*[:=]\s*\S+"),re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),re.compile(r"\b(?:\+?91[- ]?)?[6-9]\d{9}\b")]
def sanitize(s):
    for p in PATTERNS:s=p.sub("[REDACTED]",s)
    return s
def log_event(event):
    event["timestamp"]=datetime.now(timezone.utc).isoformat()
    clean=json.loads(sanitize(json.dumps(event,default=str)))
    with PATH.open("a",encoding="utf-8") as f:f.write(json.dumps(clean)+"\n")
