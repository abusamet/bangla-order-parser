# Security Policy

## Supported versions

Only the latest release on the `main` branch receives security fixes.

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's
private vulnerability reporting on this repository
(Security tab -> Report a vulnerability) with a description and, if
possible, a minimal reproduction using fictional data only.

## Data handling note

This library parses text locally and makes no network calls. Order messages
contain personal data (names, phone numbers, addresses) — treat inputs and
outputs accordingly in your own systems, and never commit real customer
messages to a repository.
