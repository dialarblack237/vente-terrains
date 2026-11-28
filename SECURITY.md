# Security Policy

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Use GitHub's
private reporting instead: **Security → Report a vulnerability** on this repository.

## Handling secrets

- Secrets (Django secret key, database password, email credentials) live in a
  local `.env` file that is ignored by Git. See `.env.example`.
- If a secret is ever committed by mistake, treat it as compromised: rotate it
  immediately; deleting the file in a later commit is not enough.
- Run with `DJANGO_DEBUG=False` and a proper `DJANGO_ALLOWED_HOSTS` in production.
