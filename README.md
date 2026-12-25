# myair-mcp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that wraps the [ResMed myAir](https://myair.resmed.com) cloud API. Query your CPAP therapy data (nightly usage, AHI, mask leak, myAir score) conversationally from the Claude desktop app, Claude Code, or any other MCP client on your computer.

New to this? Start at [Before you start](#before-you-start). You don't need to know Python.

This version is based on [jrolstad/myair-mcp](https://github.com/jrolstad/myair-mcp) by Josh Rolstad, who built the original server.

**Read-only and local-only.** The server only fetches data, and it runs over stdio only. There is no HTTP transport, because this is health data.

> ResMed has no official public API. This wraps the reverse-engineered endpoints the myAir web app uses. Credit to [prestomation/resmed_myair_sensors](https://github.com/prestomation/resmed_myair_sensors), the canonical reference. The endpoints are unsupported and could change without notice.
>
> The data is informational only. Do not use it for medical decisions; talk to your care provider.

## Before you start

- **A computer with your Claude app on it.** The server runs on the same computer as the [Claude desktop app](https://claude.ai/download) or [Claude Code](https://code.claude.com/docs/en/quickstart). It can't be hosted on a separate machine and reached over the internet, and it doesn't work with Claude in a web browser or on a phone.
- **A North America myAir account.** Use the email and password you sign in to [myAir](https://myair.resmed.com) with. Accounts in the EU region don't work.
- **Python 3.11 or newer.** Step 1 covers it.

Your myAir password goes in your computer's password store, and the server sends it only to the myAir login. Read [Your data and privacy](#your-data-and-privacy) before you start, because your sleep data does leave your computer when you ask Claude about it.

## Install

You'll type a few commands into a terminal. On Windows that's PowerShell. On Mac and Linux it's the Terminal app. Paste one line at a time and press Enter after each.

### 1. Check Python

Windows:

```powershell
py --version
```

Mac or Linux:

```bash
python3 --version
```

If you see `Python 3.11` or a higher number, go to step 2. If you see an older version or an error:

- **Windows or Mac.** Install Python from [python.org/downloads](https://www.python.org/downloads/), then close the terminal, open a new one, and check again.
- **Ubuntu or Debian.** Run `sudo apt install python3 python3-venv`. Ubuntu 22.04 comes with Python 3.10, which is too old, so you need Ubuntu 24.04 or Debian 12 or newer, or a separately installed Python.

### 2. Download the project

1. [Download the ZIP file](https://github.com/mhatfie/myair-mcp/archive/refs/heads/main.zip) and unzip it.
2. Find the `myair-mcp-main` folder that has `server.py` directly inside it. Windows may put it inside another folder of the same name.
3. Move that folder somewhere it can stay, such as your home folder. Claude runs the server from there, so moving it later breaks the connection.

If you use git, `git clone https://github.com/mhatfie/myair-mcp.git` does the same job.

### 3. Open a terminal in that folder

- **Windows.** Open the folder in File Explorer, click the address bar, type `powershell`, and press Enter.
- **Mac or Linux.** Open Terminal, type `cd` and a space, drag the folder onto the Terminal window, and press Enter.

Run every command below in this window.

### 4. Install the server

Windows:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Mac or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The second command downloads what the server needs and can take a minute. A notice about a new pip release is fine to ignore.

### 5. Save your myAir login

On Windows:

```powershell
.venv\Scripts\python login.py
```

On Mac or Linux:

```bash
.venv/bin/python login.py
```

Type your myAir email, press Enter, then type your password and press Enter. Nothing shows while you type the password.

This saves both in your computer's password store: Keychain on Mac, Credential Manager on Windows, or the desktop keyring on Linux. That keeps the password out of files you might copy, sync or share. It does not protect against harmful software already running under your user account.

To change the login, run the same command again. To delete it, add `--remove` at the end.

**No password store?** This can happen on Linux without a desktop. Copy `.env.example` to `.env`, put your email and password in it, and put single quotes around a password that has a `#` or a space. The password is then plain text, so run `chmod 600 .env` and don't share the folder.

### 6. Connect it to Claude

Follow the part for the app you use. You can do both.

#### Claude desktop app

1. In the terminal from step 3, print your settings. This fills in the right folder paths for your computer.

   Windows:

   ```powershell
   .venv\Scripts\python -c "import json, os, sys; print(json.dumps({'mcpServers': {'myair': {'command': sys.executable, 'args': [os.path.abspath('server.py')]}}}, indent=2))"
   ```

   Mac or Linux:

   ```bash
   .venv/bin/python -c "import json, os, sys; print(json.dumps({'mcpServers': {'myair': {'command': sys.executable, 'args': [os.path.abspath('server.py')]}}}, indent=2))"
   ```

   On Windows the result looks like this, with your own paths. The double backslashes are correct.

   ```json
   {
     "mcpServers": {
       "myair": {
         "command": "C:\\Users\\you\\myair-mcp-main\\.venv\\Scripts\\python.exe",
         "args": [
           "C:\\Users\\you\\myair-mcp-main\\server.py"
         ]
       }
     }
   }
   ```

2. In the Claude desktop app, open **Settings** from the app's menu, choose **Developer**, and click **Edit Config**. This shows you a file called `claude_desktop_config.json`. Open it in a text editor.
3. If the file is empty or contains only `{}`, replace everything in it with what you printed. If it already has settings, keep them and add the `mcpServers` part next to them, with a comma between:

   ```text
   {
     "settingsAlreadyThere": { ... },
     "mcpServers": {
       "myair": { ... }
     }
   }
   ```

   If there's already an `mcpServers` section, add only the `"myair": { ... }` part inside it.
4. Save the file, quit Claude completely, and open it again. Closing the window may leave it running.
5. To check, click the **+** button by the message box, then **Connectors**, then **Manage connectors**. `myair` should be in the list.

#### Claude Code

In the terminal from step 3, run the line for your system. On Windows:

```powershell
claude mcp add --scope user myair -- "$PWD\.venv\Scripts\python.exe" "$PWD\server.py"
```

On Mac or Linux:

```bash
claude mcp add --scope user myair -- "$PWD/.venv/bin/python" "$PWD/server.py"
```

`--scope user` makes it available in every folder you use Claude Code in. To check, start `claude` and type `/mcp`. `myair` should show as connected.

### 7. Try it

Ask Claude something like:

- "How did I sleep last night, according to myAir?"
- "Compare my AHI and mask leak for the last 30 days with the 30 days before."

Claude may ask permission the first time it uses the server.

## If something goes wrong

- **`py` or `python3` isn't found.** Install Python as in step 1, then open a new terminal window.
- **`myair` is missing or fails to connect.** Run the server yourself from the project folder, with `.venv\Scripts\python server.py` on Windows or `.venv/bin/python server.py` on Mac or Linux. If it sits there and prints nothing, it works, so press Ctrl+C and recheck the paths from step 6. If it prints an error, the last line says what's wrong.
- **No myAir login is saved.** Run step 5.
- **Mac asks to let Python use your keychain.** Choose Always Allow.
- **Linux can't read the password store from Claude.** Use the `.env` file described in step 5.
- **You moved or renamed the folder.** Delete the `.venv` folder inside it and repeat step 4. Your saved login is kept. Then repeat step 6. In Claude Code, run `claude mcp remove myair --scope user` first.
- **myAir rejects the login.** Check that the same email and password work at [myair.resmed.com](https://myair.resmed.com), save it again as in step 5, and restart Claude. The server stops trying after one rejected login so it doesn't lock your account.
- **Last night is missing.** The machine uploads after you finish sleeping, and the data may not show up until mid-morning.

## Update

[Download the ZIP file](https://github.com/mhatfie/myair-mcp/archive/refs/heads/main.zip) again and copy its files over the ones in your folder. Your saved login is kept. With git, run `git pull` instead. Then run the `pip install` line from step 4 again and restart Claude.

## Your data and privacy

- **What stays local.** The server runs on your computer, only reads from myAir, and keeps sleep data in memory only. It writes none of it to disk.
- **What Claude gets.** Whatever a tool returns becomes part of your conversation and goes to Anthropic. The tools leave out your machine's serial number.
- **Training.** On Free, Pro and Max plans you choose whether your chats help train Anthropic's models. Check [your privacy settings](https://claude.ai/settings/data-privacy-controls).
- **Copies the Claude apps keep.** The apps can save what the tools return. Claude Code keeps session transcripts as plain text in `~/.claude/projects`, and the Claude desktop app writes [MCP logs](https://modelcontextprotocol.io/docs/tools/debugging) that can include messages from the server. Treat those like the sleep data itself.
- **Stop using it.** Run `login.py --remove` with the same Python as in step 5, remove `myair` from your Claude app's settings, and delete the folder.

## Tools

| Tool | Description |
|------|-------------|
| `get_devices` | CPAP device(s) and mask: name, series, last data upload time |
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

The server takes the login from `MYAIR_USERNAME` and `MYAIR_PASSWORD` when both are set, in `.env` in the project folder or in the MCP client's `env` block. The client's values win over `.env`. Otherwise it reads what `login.py` saved in the system password store.

Only **North America** accounts are supported. Login uses Okta (primary auth, then a PKCE authorization code, then a token). Accounts that require email MFA (the EU region) are rejected with a clear error. myAir issues no refresh token, so the server logs in again when the 1-hour access token expires. A stale token that myAir rejects still gets one fresh login.

When Okta rejects a login, the server remembers it and does not try again until the credentials change or `reset_cache` is called, which avoids locking the account. Parallel tool calls share one login attempt. It reads the password store again at each login. It reads `.env` and the MCP config at startup, so restart it after editing those. Calling `reset_cache` without fixing the credentials allows another attempt with the same ones.

Timeouts, connection failures, and unexpected HTTP or non-JSON responses are reported as tool errors without credentials or tokens. They do not pause logins, so the next tool call tries again.

The full history comes back in a single API call. The server caches it in memory for 30 minutes and slices it per request. Nothing is written to disk.

The server reports its version (`VERSION` in `server.py`) to apps when they connect. After updating the code, restart the server so the new version is the one running.

## Tests

Windows:

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

Mac or Linux:

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## Project structure

```text
myair_client.py   # Okta login + AppSync GraphQL client
server.py         # MCPServer (mcp 2.x) tool definitions + in-process cache (stdio only)
trends.py         # Averages and window comparison for get_therapy_trends
credentials.py    # Reads and saves the myAir login
login.py          # Command that saves the login in the system password store
tests/            # respx-mocked client tests, server cache tests, credential and trends tests
requirements.txt  # Exact versions and hashes, generated from requirements.in
.env.example
```
