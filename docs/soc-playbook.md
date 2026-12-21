# CyberShield SOC Alert Triage & Incident Response Playbook

## 1. Alert Severity Matrix

| Severity | Target SLA | Initial Triage Steps |
|---|---|---|
| `CRITICAL` | 15 minutes | Verify source IP against Threat Intel (`/api/v1/intelligence/correlate/`), acknowledge alert, escalate to `P1` Incident, and isolate affected asset if confirmed. |
| `HIGH` | 1 hour | Inspect flow features via Explainable AI (SHAP/LIME), check UBA records for associated accounts, and open `P2` Incident if corroborated. |
| `MEDIUM` | 4 hours | Correlate with asset vulnerability CVSS posture and monitor for escalation. |
| `LOW` / `INFO` | 24 hours | Review during daily shift handoff and close with documented resolution note. |

## 2. Incident Lifecycle

1. **OPEN** -> Initial creation from correlated alerts or analyst discovery.
2. **INVESTIGATING** -> Assigned to Incident Manager / Tier-2 Analyst; investigation notes appended with timestamps.
3. **CONTAINED** -> Source subnet blocked, compromised sessions revoked via `/api/v1/auth/sessions/<id>/revoke/`, or asset quarantined.
4. **RESOLVED / CLOSED** -> Root cause and remediation documented in `resolution_report` and exported in weekly/monthly executive reports.
