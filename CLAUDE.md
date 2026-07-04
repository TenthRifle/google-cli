# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Context

This is the `Google CLI` subproject within the WAT framework (Workflows, Agents, Tools). The parent-level CLAUDE.md at `../CLAUDE.md` defines the full operating model — read it first.

This project uses the `gws` CLI (Google Workspace CLI) to interact with Google services, supplemented by MCP Gmail tools and a Puppeteer screenshot tool.

## WAT Structure

```
tools/
  screenshot.js     # Puppeteer screenshots via system Edge
workflows/          # Markdown SOPs for each capability
.tmp/screenshots/   # Screenshot output (disposable)
```

## Available Capabilities

### `gws` CLI (globally installed, v0.22.5)
Authenticated as `saadally038@gmail.com` with full scopes. Config lives at `C:\Users\Sa'adAlly\.config\gws\`.

```bash
gws slides presentations create --body '{"title":"My Deck"}'
gws slides presentations get --presentation-id <id>
gws slides presentations batchUpdate --presentation-id <id> --body '<json>'
gws sheets spreadsheets create ...
gws gmail users-messages list --user-id me
gws drive files list
gws calendar events list --calendar-id primary
```

Check all available commands: `gws <service> --help`

### MCP Gmail Tools
Direct API access without CLI — prefer these for reading/labeling email in agent workflows:
- `mcp__claude_ai_Gmail__search_threads` — search by query
- `mcp__claude_ai_Gmail__get_thread` — read full thread
- `mcp__claude_ai_Gmail__create_draft` — draft an email
- `mcp__claude_ai_Gmail__label_thread` / `unlabel_thread` — manage labels
- `mcp__claude_ai_Gmail__list_labels` / `create_label`

### Screenshots (`tools/screenshot.js`)
Uses system Microsoft Edge — do NOT attempt to install Chrome (`npx puppeteer browsers install chrome` is blocked).

```bash
node tools/screenshot.js <url> [filename.png]          # viewport 1440×900
node tools/screenshot.js <url> [filename.png] --full   # full-page
node tools/screenshot.js <url> [filename.png] --mobile # iPhone 14
```
Output goes to `.tmp/screenshots/`.

## Google Authentication

`gws` credentials are stored encrypted at `C:\Users\Sa'adAlly\.config\gws\credentials.enc`. Check status with `gws auth status`. If token expires, re-run `gws auth login`.

## Key Constraints

- **Paid API calls**: Confirm with the user before re-running scripts that consume API quota.
- **Deliverables go to cloud**: Final outputs land in Google Drive/Sheets/Gmail — not local files.
- **`.tmp/` is disposable**: Never treat anything in `.tmp/` as permanent.
