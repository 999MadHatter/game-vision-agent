# Security

## Secrets

- **Never commit** `.env`, API keys, or personal tokens.
- `.env` is listed in `.gitignore`. If you ever committed a key by mistake, **rotate it immediately** at the provider (OpenRouter / Google AI Studio) and remove it from git history.
- Session logs under `logs/` and recordings under `recordings/` may contain screenshots of your desktop — keep those private.

## Reporting issues

If you find a vulnerability in this project (e.g. accidental secret handling), open a private report via GitHub Security Advisories on this repository, or contact the maintainer through GitHub.

## Scope

This tool controls mouse and keyboard on the machine that runs it. Treat it like any automation software: only run code you trust, use dry-run first, and keep the emergency stop (F8) available.
