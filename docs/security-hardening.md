# CyberShield Security Hardening Checklist & Threat Model

## Implemented Defensive Controls

- **Authentication & Passwords**: Minimum 10-character password policy + `CyberShieldPasswordValidator` (uppercase, lowercase, digit, special character), PBKDF2 hashing, JWT refresh token rotation & blacklisting, and 5-attempt lockout.
- **Role-Based Access Control (RBAC)**: Strict enforcement across 5 roles (`SUPER_ADMIN`, `SECURITY_ADMIN`, `SECURITY_ANALYST`, `INCIDENT_MANAGER`, `VIEWER`). Public self-registration is pinned to `VIEWER`.
- **Input & Upload Validation**: 25 MB upload limit, strict `.csv`/`.json` file extension allowlisting, IPv4/IPv6 + port range validation (`monitoring/validators.py`), and ORM parameterized queries.
- **Export & Header Hardening**: `SecurityHeadersMiddleware` injects `X-Request-ID`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Permissions-Policy`. CSV exports neutralize formula prefixes (`=`, `+`, `-`, `@`, `\t`, `\r`).
- **Offline-Safe Threat Analyzers**: Phishing analyzer performs lexical/structural feature scoring strictly offline (no DNS lookups or HTTP fetches). Malware classifier operates only on pre-extracted numeric/metadata fields.
- **Audit Redaction & Retention**: `AuditLog` recursively redacts keys matching `password`, `token`, `secret`, `access`, `refresh`, `api_key`, and `authorization`. Retention purge is enforced via `purge_expired_data`.
