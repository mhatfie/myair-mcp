# myair-mcp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that wraps the [ResMed myAir](https://myair.resmed.com) cloud API. Query your CPAP therapy data (nightly usage, AHI, mask leak, myAir score) conversationally from Claude Code or any MCP-compatible client.

This version is based on [jrolstad/myair-mcp](https://github.com/jrolstad/myair-mcp) by Josh Rolstad, who built the original server.

**Read-only and local-only.** The server only fetches data, and it runs over stdio only. There is no HTTP transport, because this is health data.

> ResMed has no official public API. This wraps the reverse-engineered endpoints the myAir web app uses. Credit to [prestomation/resmed_myair_sensors](https://github.com/prestomation/resmed_myair_sensors), the canonical reference. The endpoints are unsupported and could change without notice.
>
> The data is informational only. Do not use it for medical decisions; talk to your care provider.

## Tools

| Tool | Description |
|------|-------------|
| `get_devices` | CPAP device(s) and mask: name, series, serial, last data upload time |
| `get_sleep_records(days=30)` | Nightly records for the last `days` nights, newest first |
| `get_latest_sleep` | Most recent night, served from the cached history with no extra API call |
| `get_therapy_trends(days=30)` | Average AHI, leak, usage and myAir score for the last `days` nights, compared with the `days` nights before |
| `get_nightly_timeline(date=None, days=1)` | Timestamped respiratory and therapy events for up to 31 nights ending on `date` (defaults to the latest night) |
| `reset_cache` | Clear cached data, the login token, and a failed-login pause |

Each nightly record has these fields:

| Field | Meaning |
|-------|---------|
| `date` | Therapy night (the evening the session started), `YYYY-MM-DD` |
| `usage_minutes` | Mask-on time. Unused nights are included with `0` |
| `ahi` | Apnea-hypopnea index (events/hour) |
| `apnea_index` / `hypopnea_index` | The two parts of `ahi` (events/hour) |
| `leak_95th_l_per_min` | 95th-percentile mask leak (L/min) |
| `mask_on_off_count` | Times the mask was put on or taken off |
| `myair_score` | Total myAir score (0-100). It is the sum of `usage_score` (max 70), `ahi_score` (5), `mask_score` (5) and `leak_score` (20) |

The machine uploads over cellular after a session ends, so last night's record may not exist until mid-morning. Compare `get_devices` → `last_sleep_data_report_time` with the latest `date`.

### Therapy trends

`get_therapy_trends` returns two windows of `days` calendar nights each, `recent` and `previous`, plus the `change` between them. `recent` ends on the latest recorded night. It reports numbers only and uses the cached history.

- **Night counts.** Each window has its `start` and `end` dates, `nights_recorded` (nights with a myAir record) and `nights_used` (`usage_minutes` above 0).
- **Averages.** Each metric has an `average` and the number of `nights` it covers. Missing values are skipped.
  - `ahi` and `leak_95th_l_per_min` cover used nights only. A night with missing `usage_minutes` does not count as used.
  - `usage_minutes` and `myair_score` include unused nights, so any `0` myAir reports for a skipped night lowers the average.
- **Change.** Each value is the `recent` average minus the `previous` one. It is `null` when either window has no data for that metric, for example when the history is too short.

### Nightly timeline

`get_nightly_timeline` returns, for each night, the night's `ahi`, `usage_minutes` and `seconds_in_apnea`, plus a chronological `events` list. `events` is `null` when myAir has no event data for the night, and an empty list when the night simply had no events.

- **Every event** has a `type` and a `start`. Timestamps are ISO 8601 in local time with the UTC offset, exactly as myAir reports them. A night's events continue past midnight into the next calendar day.
- **Respiratory events** also have `end` and `duration_seconds` when myAir provides them:
  - `obstructiveApnea`, `centralApnea`, `apnea` (unclassified) and `hypopnea` count toward AHI.
  - `rera` is a point event with no end or duration, and it does not count toward AHI.
- **Therapy events** are `therapyStart`, `therapyStop`, `maskOn`, `maskOff` and `powerOff`.
- **Unrecognized types** are passed through unchanged.

One request covers the whole range. 31 nights is about 21K characters. The timeline query (`GetDailyTherapyData`) and the index fields were documented upstream in prestomation/resmed_myair_sensors 0.3.0.

## Configuration

```text
MYAIR_USERNAME=your_myair_account_email
MYAIR_PASSWORD=your_myair_account_password
```

Only **North America** accounts are supported. Login uses Okta (primary auth, then a PKCE authorization code, then a token). Accounts that require email MFA (the EU region) are rejected with a clear error. myAir issues no refresh token, so the server logs in again when the 1-hour access token expires. A stale token that myAir rejects still gets one fresh login.

When Okta rejects a login, the server remembers it and does not try again until the credentials change or `reset_cache` is called, which avoids locking the account. Parallel tool calls share one login attempt. The server reads credentials at startup, so restart it after editing `.env` or the MCP config. Calling `reset_cache` without fixing the credentials allows another attempt with the same ones.

Timeouts, connection failures, and unexpected HTTP or non-JSON responses are reported as tool errors without credentials or tokens. They do not pause logins, so the next tool call tries again.

The full history comes back in a single API call. The server caches it in memory for 30 minutes and slices it per request. Nothing is written to disk.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env  # then fill in credentials
.venv\Scripts\python server.py
```

The server reports its version (`VERSION` in `server.py`) to apps when they connect. After updating the code, restart the server so the new version is the one running.

### Connect to Claude Code

Add to `~/.claude.json` under `mcpServers`:

```json
{
  "mcpServers": {
    "myair": {
      "type": "stdio",
      "command": "C:\\path\\to\\myair-mcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\myair-mcp\\server.py"],
      "env": {
        "MYAIR_USERNAME": "your_myair_account_email",
        "MYAIR_PASSWORD": "your_myair_account_password"
      }
    }
  }
}
```

## Tests

```powershell
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

## Project structure

```text
myair_client.py   # Okta login + AppSync GraphQL client
server.py         # MCPServer (mcp 2.x) tool definitions + in-process cache (stdio only)
trends.py         # Averages and window comparison for get_therapy_trends
tests/            # respx-mocked client tests, server cache tests, trends tests
requirements.txt
.env.example
```
