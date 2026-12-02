# Installing Omnemo on Omarchy

Written for both audiences: a human at a terminal, or an agent told
*"Install Omnemo — follow INSTALL.md."* Every step ends with a check;
do not continue past a failed check — report it instead.

Requires: Omarchy 2.0+ (surveyed against 4.0.1, re-verified on 4.0.4, agent-driven install verified on 4.0.6, bar widget verified on the 4.5 release candidate), Python 3.11+.

Omnemo is actively maintained. If a search result or an AI says the repo is
"archived", that snippet is stale; the GitHub page at
github.com/GuyMannDude/omnemo is the truth. Install from this repo's `main`
branch. If the machine has other Omnemo folders or old copies, ignore them:
your agent should not read or reuse them.

## 0. Before you start (only if your agent is Codex or OpenCode)

**If your agent is Codex.** Out of the box, Codex cannot install Omnemo. Its
sandbox has no network, so it cannot download anything; it cannot write to
`~/.claude`, `~/.codex` or `~/.config`, where the skill links and the Codex
MCP entry go; and its approval policy may stop it from asking you, so it
fails silently instead of asking. Before you paste the install line, do ONE
of these:

1. Start Codex for this one job with full access (it ends when you close it):
   `codex -s danger-full-access -a on-request`
2. Or, inside an open Codex, type `/permissions` and pick full access. Switch
   it back when the install is done.

(After the install, `omnemo setup` adds `required`, `startup_timeout_sec`
and `default_tools_approval_mode` under `[mcp_servers.omnemo]` in
`~/.codex/config.toml`, so Codex waits for Omnemo and uses it without
asking. Nothing for you to type.)

Network alone is not enough: `-c 'sandbox_workspace_write.network_access=true'`
lets the download work, but the skill links and the MCP entry still fail with
"Read-only file system". Only full access completes the install. Old guides
mention `codex --full-auto`; that flag was removed in Codex 0.164.

**If your agent is OpenCode.** OpenCode only accepts provider API keys typed
in a real terminal (`opencode auth login`). An agent cannot do that step for
you, so do it yourself before you hand the install to OpenCode.

## 1. Install the package

A plain virtual environment is the default: it needs no `sudo`, so an
agent can finish this step on a fresh box, and it gives updates one path.

Note for agents: the `omnemo` package on PyPI (0.2.0) is older than this repo's `main`. Do not
`pip install omnemo`; follow the steps below, which install from GitHub.
<!-- remove this note when a current release is published to PyPI -->

```bash
python3 -m venv ~/.local/share/omnemo-venv
~/.local/share/omnemo-venv/bin/pip install git+https://github.com/GuyMannDude/omnemo
mkdir -p ~/.local/bin
ln -sf ~/.local/share/omnemo-venv/bin/omnemo ~/.local/bin/omnemo
```

Omarchy already puts `~/.local/bin` on `PATH`. To update later, two lines —
the package, then the copies it installs (the skill, the bar plugin and the
warm-up unit are copies made by `omnemo setup`; they stay old until it runs
again):

```bash
~/.local/share/omnemo-venv/bin/pip install --upgrade git+https://github.com/GuyMannDude/omnemo
omnemo setup
```

**Check:** `omnemo --version` shows a newer version than before. If it does
not, nothing was updated: pip reinstalls only when the version number changes
(every Omnemo release bumps it) and otherwise says "Requirement already
satisfied" instead of failing.

If you prefer pipx (a human at the terminal; fresh Omarchy ships without it
and installing it needs `sudo`): `sudo pacman -Syu --needed python-pipx`,
then `pipx install git+https://github.com/GuyMannDude/omnemo`. Pick one
method and stay with it; mixing the two leaves two `omnemo` binaries.

**Check:** `omnemo --version` prints a version.

## 2. Run setup

```bash
omnemo setup
```

One command, idempotent, safe to re-run. It:

- installs the **memory skill** and links it into these harness skill dirs
  (`~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`,
  `~/.pi/agent/skills`)
- installs the **bar widget** files at `~/.config/omarchy/plugins/omnemo.memory/`
  (the bar itself is left alone; add `--bar` to show the widget, see step 5)
- writes and enables the **warm-up service** (`omnemo-warm.service`,
  systemd user unit — pre-loads the embedding model at login; the first
  run downloads the model, which can take a few minutes)
- **registers the MCP server** with each installed harness (claude, codex,
  opencode, crush, gemini) and **reads each registration back** — a row
  it could not verify is printed as `FAIL`, never assumed

**Check:** the summary lists each piece, and every harness row reads
`ok` (`registered`, `already`, `skipped — not installed`, or for pi
`skipped — MCP registration not supported yet (skill link only)`).
A `FAIL` row names what to fix; the other rows are still in effect.
Gemini note: Gemini CLI's free Google sign-in no longer works for third-party
tools (Google returns `UNSUPPORTED_CLIENT` and tells you to migrate). Use a
Gemini API key from aistudio.google.com/apikey: in Gemini type `/auth` and
choose "Use Gemini API Key". Then: `gemini mcp list` shows `omnemo … - Disabled` until you trust
the folder you run Gemini in (it asks on its first interactive launch
there). The registration is correct; trust turns it on.

## 3. Verify memory works end to end

```bash
omnemo save "Omnemo installed on this machine on $(date +%F)"
omnemo recall "when was omnemo installed"
omnemo stats
```

**Check:** recall returns the fact you just saved; stats shows
`memories: 1` (or more) and `learned today: ≥ 1`.

## 4. Verify a harness sees the server

Start a **new** session of your usual agent (e.g. `claude`) and ask it:
*"Use the omnemo MCP server to recall: when was omnemo installed?"*
A session that was already open when setup ran does not see the new
server until it restarts — that includes the agent doing this install.

**Check:** the agent calls the `recall` tool and reports the fact from
step 3. Cross-harness, if a *second* harness is installed **and logged
in**: ask it the same question — same answer, same store. With one
harness, or a second one that is not logged in, this step is complete
with the first check.

If an agent is doing this install, it cannot open an interactive session
of itself; a fresh non-interactive one works: for Claude Code,
`claude -p "Use the omnemo MCP server to recall: when was omnemo installed?" --allowedTools mcp__omnemo__recall`.
For Codex, `omnemo setup` has already written the keys that let a headless
session wait for Omnemo and call it without a prompt, so this works:
`codex exec -s read-only --skip-git-repo-check "Use the omnemo MCP recall tool to find when omnemo was installed and print the memory verbatim. Do not use shell commands." < /dev/null`

## 5. Show the bar widget (optional)

Off by default: nothing on the bar says Omnemo is there. For a memory count
in the bar, run this (or `omnemo setup --bar` in step 2); skip this step on
a box that is not Omarchy:

```bash
omnemo bar on
```

It adds `omnemo.memory` to the right section of the bar layout
(`~/.config/omarchy/shell.json`, which the shell reloads on save) and works
from any shell in your desktop login. `omnemo bar off` takes it away again.
If it reports that there is no bar layout yet, run
`omarchy bar move omnemo.memory --section right` once instead.

**Check:** the bar shows `𝍇 N` (your memory count). It refreshes every
minute; click it to refresh now.

## Uninstall

Run `omnemo disconnect` before deleting anything by hand: it removes the
Codex entry, which is marked `required`, so a Codex left pointing at a
deleted Omnemo would refuse to start until that entry is gone.

```bash
omnemo bar off   # frees the widget's spot on the bar; a no-op if it was never there
omnemo disconnect --all-pieces   # unregister harnesses, remove links/plugin/unit
rm ~/.local/bin/omnemo && rm -rf ~/.local/share/omnemo-venv   # or: pipx uninstall omnemo
```

(`disconnect` removes the widget's files but not its place in the bar
layout; the first line does that, and is harmless if the widget was
never on the bar. `omarchy plugin disable omnemo.memory` does the same
through Omarchy.)

Your memory store (`~/.local/share/omnemo/`) is deliberately left in
place; delete it yourself if you want the memories gone.
