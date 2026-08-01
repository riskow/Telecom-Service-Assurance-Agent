import json
from basic_agent import generate_response

SAMPLES = [
    {"service_id": "ENT-5G-001", "packet_loss_pct": 8.4, "cpu_pct": 54},
    {"service_id": "ENT-5G-002", "packet_loss_pct": 0.2, "cpu_pct": 42},
    {"service_id": "ENT-5G-003", "packet_loss_pct": 1.1, "cpu_pct": 94},
    "Why is my network slow?",
]

if __name__ == "__main__":
    print(json.dumps([generate_response(item) for item in SAMPLES], indent=2))
