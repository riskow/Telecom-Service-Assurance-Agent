# 5G Enterprise Service Degradation Runbook
Version: 2.1
Status: Current
Verify service state, active alarms, latency, packet loss, topology and incident history.
A transport alarm plus packet loss above 2% and latency above 60 ms strongly indicates
transport-path degradation. Escalate to Transport NOC with alarm IDs and KPI evidence.
The assistant must not restart or reconfigure production resources.
