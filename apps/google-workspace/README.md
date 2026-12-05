# apps/google-workspace/

Home-agent-native home for the Google Workspace toolchain: auth flow, email,
calendar, Drive, Sheets, Docs. Pinned from the running Hermes venv (versions in
`requirements.txt`). `gws` is treated as an **external** runtime dependency — it
is not installed in this repo's venv and there is no local install path, so its
presence is documented as a prerequisite rather than blocked behind here.

## Layout

```
apps/google-workspace/
  skills/SKILL.md                    # The google-workspace skill doc (verbatim from Hermes)
  scripts/
    setup.py        OAuth2 authorize | --check | --revoke | --install-deps
    google_api.py   Compatibility CLI. Prefers `gws` when present, else Python fallback.
    gws_bridge.py   Bridges Hermes OAuth token -> `gws`, injecting GOOGLE_WORKSPACE_CLI_TOKEN
    _hermes_home.py Internal: resolves HERMES_HOME (stdlib fallback). Not for direct use.
    _secure_storage.py Internal: atomically writes owner-only JSON (mode 0600). Not for direct use.
  requirements.txt  Pinned deps from the Hermes runtime venv (read as source of truth).
  README.md         This file.
```

Note: The upstream SKILL.md references `references/gmail-search-syntax.md` and
`references/daily-brief.md`, but those files are NOT shipped with the skill's own
directory on disk. Rather than fabricate them, they are referenced in
SKILL.md as-is — recreate or point at the real source before relying on those two
procedures. Everything else above is a faithful copy of what actually exists.

## Auth (do not commit the token)

- Token file: `~/.hermes/google_token.json` (refreshed automatically).
- The Python fallback and setup.py authenticate directly against that token — no
  `gws auth login` needed if `gws` is already configured with it.
- `.gitignore` already ignores secrets/`.env`, so the token never enters git. Never
  commit a real token in clear text.

## Auth check

```bash
cd apps/google-workspace/scripts
# From any Hermes venv python:
python setup.py --check      # -> "AUTHENTICATED" if set up
```

Auth works whether or not `gws` is installed; the bridge only forwards the token
to the CLI when it is present.

## Usage

Run commands through `scripts/google_api.py` (set `GAPI`) — see SKILL.md for the
full Gmail/Calendar/Drive/Sheets/Docs command reference and JSON output contract.
