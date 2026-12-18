# Security Policy

## Scope & Defensive Use Only

CyberShield is designed strictly for authorized cybersecurity monitoring, defensive threat detection, and security operations management.

- Do not automatically visit or detonate untrusted URLs.
- Do not execute unknown binaries or generate offensive payloads.
- Only analyze authorized network logs, public benchmark datasets, or synthetic validation events.

## Reporting a Vulnerability

If you discover a security vulnerability in CyberShield, please report it responsibly via GitHub Security Advisories or by contacting the repository maintainers directly. Do not open public issues with active exploit details.

## Implemented Controls

- PBKDF2 / Argon2-compatible Django password hashing
- Role-Based Access Control (RBAC) across all API endpoints
- JWT authentication with token rotation and session tracking
- Input validation, parameterized ORM queries, and upload size/type restrictions
- Sensitive field redaction in logs and audit trails
