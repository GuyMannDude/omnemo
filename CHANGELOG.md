# Omnemo Changelog

## 0.2.2 — 2026-12-10

- **What 0.2.1 and earlier did, in plain words.** Omnemo's own code sent
  nothing. Two things it depends on did, by default: onnxruntime (the part
  that runs the language model) reported usage to Microsoft, and Hugging
  Face's download tools sent a transfer summary after the one-time model
  download. From the published source of both, what went out was a hashed
  device id, the operating system, CPU and memory size, the process name,
  hashes and the file name of the language model, and error messages. Your
  memories and their text were not part of it. This comes from reading the
  source, not from capturing network traffic. 0.2.2 switches both off
  before they load. If you installed an earlier version, updating is the
  fix; `omnemo disconnect --all-pieces` names the two folders the earlier
  versions left behind so you can remove them.
- **The embedder no longer leaves files outside Omnemo's folders, and its
  dependencies' telemetry is off.** Before fastembed loads, Omnemo sets
  `ORT_DISABLE_TELEMETRY=1` (onnxruntime otherwise writes a device id to
  `~/.cache/Microsoft/DeveloperTools/.onnxruntime` and sends usage events
  to Microsoft), `HF_HUB_DISABLE_TELEMETRY=1` (huggingface_hub otherwise
  fetches and caches a list of AI agents), `HF_XET_TELEMETRY_ENABLED=0`
  (hf_xet otherwise sends a transfer summary to the Xet storage service
  after the model download), and `HF_HOME` to
  `~/.cache/omnemo/huggingface` (the xet download log goes there). A value
  you set yourself wins. `omnemo disconnect --all-pieces` now removes
  `~/.cache/omnemo` and names, without removing, the two shared folders
  earlier versions wrote to, if they exist.
- **The language model downloads once, to `~/.cache/omnemo/fastembed`.**
  It used to go to fastembed's default, `/tmp/fastembed_cache`; where
  `/tmp` is emptied at boot (tmpfs), the "one-time" download of about
  65 MB repeated after every reboot. `omnemo disconnect --all-pieces`
  removes it with the rest of `~/.cache/omnemo`. After updating, the model
  downloads once more into the new place.

- **0.2.1 is on PyPI.** The PyPI package `omnemo` now carries 0.2.1, built
  from the v0.2.1 tag. The "do not `pip install omnemo`" notes are out of
  INSTALL.md, llms.txt, robot.info and robot.install. The documented
  install is unchanged: GitHub `main` into a venv. A full install from the
  PyPI package (with its dependencies, then `omnemo setup`) has not been
  run on a test box. Docs only, no code change.

## 0.2.1 — 2026-12-01

- **Last release check, run on the real laptop (2026-12-01).** After the
  update from the Omarchy 4.5 release candidate to 4.5.0 stable, the bar
  widget files and the warm-up service were still in place, the warm-up
  ran clean on the next boot, and recall worked. The widget was not on the
  bar at the time, so its on-bar placement across an update is not tested.
  README Status says so.
- **Docs pass: the docs say what was tested, and nothing more.** README
  Status is rewritten from the release tests on a real Omarchy laptop
  (agent-driven install twice with no human fixes, Claude Code and Codex
  recalling each other's saves, crash, reboot, theme switch and harness
  upgrades) and gains a **Known limits** list. Corrections: Omnemo uses skills, user plugins and
  a systemd user unit, not hooks; the PyPI package is 0.2.0 (the docs said
  0.1.1) and still older than `main`; the 4.5 release candidate joins the
  tested versions. `docs/roadmap-v0.2.md` now says at the top that it is an
  unbuilt draft and that `omnemo rituals` does not exist. Words only.
- **The bar widget no longer shows `𝍇 ?` for a minute after it loads (#2).**
  Its first `omnemo stats --json` run can race the plugin hot-load and
  fail; the widget then showed `?` until the next refresh 60 s later. Now
  it shows `𝍇 …` until the first run answers, retries a failed first run
  once after about 3 s, and shows `?` only if that retry fails too. Later
  refreshes are unchanged: a failure shows `?` straight away.
- **The memory skill's "where we left off" search now finds the note.**
  `search` is a literal text match, but the skill told agents to add the
  project name to the search words, which makes it miss every time. The
  skill now says to search the exact words (or the note's exact opening),
  to start each note with "Where we left off (<project>):", and that
  `search` also lists replaced notes, so use the one whose `superseded_by`
  is empty. Run `omnemo setup` after updating so the installed skill copy
  picks it up. llms.txt and robot.info gain a short "getting the most out
  of it" section for agents.

- **The bar widget is opt-in (#1).** Ruling 2026-10-30: a user does not need
  a memory display, and the Omnemo OS edition leaves `omnemo.memory` off the
  bar. `omnemo setup` never edited the bar layout (it copies the plugin files
  and Omarchy lists third-party plugins as disabled), but Omnemo had no
  command of its own to put the widget on the bar or take it off, so INSTALL
  step 5 and Uninstall leaned on `omarchy plugin enable|disable` and
  `omarchy bar move`. Now `omnemo setup --bar` or `omnemo bar on` adds
  `omnemo.memory` to the right section of `~/.config/omarchy/shell.json`
  (once; a widget moved elsewhere stays put; an earlier
  `omarchy plugin disable` is undone), and `omnemo bar off` removes it from
  every section, no error when absent. Every other key and the file's
  permission bits are preserved; both entry forms are handled (bare ids as
  on 4.5 boxes, `{"id": …}` objects as in stock master). A box with no bar
  layout yet is told the one `omarchy bar move` line to run; the layout is
  never invented. `disconnect --all-pieces` still leaves the layout alone;
  Uninstall now opens with `omnemo bar off`. README: "memory in the bar"
  moves from the feature list to a one-line optional extra. Version
  `0.2.1.dev4`. Unit-tested; real-box run on an Omarchy 4.5.0rc2 laptop 2026-11-07 passed every step (#1); first paint can show `?` for up to 60 s (#2).
- `omnemo setup` now writes three keys under `[mcp_servers.omnemo]` in
  `~/.codex/config.toml` after registering with Codex: `required = true`,
  `startup_timeout_sec = 30`, `default_tools_approval_mode = "approve"`.
  Without them Codex starts before `omnemo serve` is ready and misses its
  tools, and headless `codex exec` refuses the calls. Re-running `omnemo
  setup` on an older install adds them. (gate-2 finding F12 on the test box,
  2026-10-27; Codex 0.164.) INSTALL step 4 gains the `codex exec` check.
- INSTALL step 0 (new): Codex needs full access for this one job
  (`codex -s danger-full-access -a on-request` or `/permissions`); network
  alone leaves the skill links and MCP entry on a read-only file system;
  `--full-auto` is gone in Codex 0.164. OpenCode keys must be typed in a real
  terminal before the hand-off. (gate-2 findings on the test box, 2026-10-25.)
- INSTALL + README: "actively maintained" line against stale "archived"
  snippets; install from `main`, ignore other Omnemo copies on the machine.
- INSTALL step 1: the PyPI `omnemo` 0.1.1 is stale, do not pip-install it by
  name. Step 2: Gemini free sign-in is retired for third-party tools, use an
  API key via `/auth`. Step 5: try the omarchy commands, skip only on
  "command not found".
- `omnemo setup`: a failed glove step prints `[fail] <step>: <reason>` like the
  harness rows; a warm-up unit that will not enable prints the exact
  `systemctl --user enable --now` line to run.
- INSTALL step 4: how an agent installer verifies without an interactive
  session (`claude -p … --allowedTools mcp__omnemo__recall`), and that
  headless Codex blocks MCP approvals by default. From the second zero-fix
  stranger run, 2026-10-24. Words only.
- INSTALL/Uninstall: `omarchy plugin disable omnemo.memory` first, because
  `disconnect --all-pieces` removes the widget's files but leaves its spot
  in the bar layout (`~/.config/omarchy/shell.json`). Found on the gate-1
  wipe, 2026-10-24. Words only; a `disconnect` that does it itself is a
  post-release candidate.
- INSTALL: Gemini lists the server as `Disabled` until the folder is
  trusted (Gemini 0.65 folder trust, not a registration fault). Found on
  the gate-1 run, 2026-10-24; one explanatory line at step 2.
- **INSTALL: three things the first zero-fix stranger run tripped on**
  (gate-1 run on the 4.0.6 box, 2026-10-24): the pi setup row says
  `skipped — MCP registration not supported yet`, which the doc's list of
  ok rows did not name; step 4 must be run from a NEW agent session,
  because the session that ran setup (the installing agent itself) cannot
  see the new MCP server until it restarts; and the cross-harness check
  now says what to do when the second harness is missing or not logged
  in. Words only.
- **The documented update was a silent no-op.** Found on the first real
  update of the 4.0.6 box (2026-10-24): `pip install --upgrade git+…`
  resolved the new commit and installed nothing, because the version number
  had not changed, and `omnemo setup` then re-copied the OLD packaged skill
  with a fresh timestamp. The command reported success either way. Fixes:
  the version now moves ahead of a release (`0.2.1.dev1`, so main delivers),
  and INSTALL's "To update later" is two lines — the pip upgrade, then
  `omnemo setup`, since the skill, bar plugin and warm-up unit are copies —
  with a check that `omnemo --version` actually changed. No code change.
- **SKILL.md: when to act, not just what to save.** Day one on a real
  Omarchy 4.0.6 box with an empty store (2026-10-24): the save rules held,
  but the agent kept the user's basics in its own private memory and the
  shared store stayed near-empty. Wording only, no code change:
  a new-store paragraph (learn how the user wants answers, early, ask once);
  "choices the user made" (save that they chose a setting and why, not the
  setting); "tell the user" in one sentence when you save something about
  them; how Omnemo relates to a harness's private memory; a privacy bullet
  (health, money, family: ask before saving to a shared store); and
  **Session bookends** — open with a literal `search "where we left off"`,
  close by saving decisions and ONE rolling left-off note per project
  (category `fact`, superseding the previous one). The bookends were run
  live before shipping: a `transient` note ranks too low to be found, and
  `recall` ranks a multi-sentence note below older facts while `search`
  finds it every time — hence the literal phrase and the category.
- **INSTALL: a virtual environment is the default install.** Found on the
  first real Omarchy 4.0.6 box (2026-10-23): fresh Omarchy has no pipx, and
  installing it needs `sudo`, which an agent-driven install cannot answer.
  The agent fell back to `~/.local/share/omnemo-venv` with a symlink at
  `~/.local/bin/omnemo`; that path is now the documented default, with one
  update command. pipx stays as the human alternative. No code change.
- README: project resumed; the 2026-10-15 parked banner is gone.

## 0.2.0 — 2026-09-07

- **Truth changes are no longer invisible to recall.** Found by the Memory
  Proving Ground (S02, 2026-09-04): save "X is alive", then "X is
  decommissioned", ask "is X alive?" — the stale sentence came back first,
  with real embeddings. Two opt-in additions, core save/recall untouched:
  `save` now returns `near_duplicates` (live memories at/above
  `near_duplicate_similarity`, default 0.90, at most `near_duplicate_limit`)
  so the caller learns an older claim exists — the write still lands,
  nothing is held; and `save(..., supersedes=[ids])` marks those memories as
  replaced: `recall` never serves them, `search` lists them with
  `superseded_by`, and forgetting the superseder restores them. Unknown ids
  raise and write nothing. MCP `save` takes `supersedes` and returns
  `near_duplicates`; `search` reports `superseded_by`; CLI `save
  --supersedes ID...` and prints near-duplicates. Schema: `memories` gains
  `superseded_by` (migrated in place on first open of a 0.1.x store).
- **Breaking, mildly:** `Store.save` returns a `SaveResult` instead of a
  `Memory`. Every `Memory` field reads through (`.id`, `.category`,
  `.created_at`, …) so existing callers keep working; `.memory` is the row
  and `.near_duplicates` the signal. Superseding an already-superseded id
  raises. `near_duplicate_limit = 0` turns the write-time scan off.
  `stats()` gains `superseded`.

## 0.1.1 — 2026-08-30

- Fix: `omnemo --version` (and the MCP server's advertised version) reported
  the stale hardcoded `0.1.0.dev0` on the released 0.1.0 — the version lived
  in two places and only one was bumped at release. `__version__` now reads
  from installed package metadata, so pyproject is the single source.

## 0.1.0 — 2026-08-30

First public release, on PyPI as `omnemo`. Everything below shipped in it,
capped by the live cross-harness proof: a memory saved by Claude Code
(Anthropic) recalled by Codex (OpenAI) through `omnemo/recall` on the
reference Omarchy 4.0.1 box — the problem (harness-local memory) fixed
by one shared store.

- Review hardening (independent review of the glove, 2026-08-28): JSON
  config rewrites now preserve the file's permission bits (a fresh temp
  file under the umask silently widened a user's 0600 key-bearing config
  to world-readable) and the temp copy is created 0600; CLI-adapter
  read-back is four-state (unknown/absent/ok/stale) — a broken harness
  CLI now fails disconnect instead of claiming "was not registered", and
  a registration under our name pointing at the wrong binary is repaired
  (remove + re-add) instead of reported "already"; harness subprocesses
  run with HOME/XDG_CONFIG_HOME set from the adapter's `home` so every
  adapter operates on the same root; bar widget hedges PATH for
  `~/.local/bin`; 13 new tests cover these plus setup/disconnect sweeps
  and the CLI exit-code contract.

- The Omarchy glove, first cut: `omnemo setup` installs the memory skill
  (copied to `~/.local/share/omnemo/skill/`, symlinked per harness dir —
  the live-box survey falsified the assumed propagation loop), the
  Quickshell bar widget (`omnemo.memory`, count + learned-today via
  `omnemo stats --json`), a boot warm-up user unit, and MCP registration
  for claude/codex (their own `mcp add`, read back via `mcp list`) and
  opencode/crush/gemini (atomic JSON config merge, read back from disk);
  pi is skill-only until its MCP surface is verified. `omnemo connect` /
  `disconnect [--all-pieces]` run the registration half alone. New core
  verbs: `stats --json`, `warm`. INSTALL.md (dual-audience) and
  `docs/omarchy-survey.md` (live 4.0.1 findings) added; per-adapter and
  glove test suites (38 new tests).

- Hardening from independent review: config values validated at load time
  (clean errors, no tracebacks from hand-edited TOML), store private to its
  owner (0700/0600, tightened on open), `secure_delete` ON so forgotten rows
  are zeroed, corrupt store metadata reported cleanly, first-run model-download
  failures diagnosed on stderr, search limit and category-fallback parameters
  moved into config, test-only fake embedder removed from the shipped package.

- omnemo-core v0.1 skeleton (0.1.0.dev0): memory-only MCP server over stdio
  with the four verbs (save / recall / search / forget), SQLite store in the
  XDG data dir, local fastembed embeddings (one embedder per store, mismatch
  refused), composite recall ranking with category-aware decay, all weights
  and thresholds in `config.toml`, CLI (`serve` + direct verbs + `stats`),
  pytest suite, `docs/core.md`. Omarchy glove pieces (skill, widget, hooks,
  `connect`) not yet built.

- Spec v0.2 (2026-08-28): architect review folded in — embeddings local-first (hybrid key-discovery rejected), conservative auto-save, stats-only digest, forget + connect read-back criteria, single-user guarantee.

- Project born 2026-08-28: name chosen, spec v0.1 drafted (see SPEC.md).
