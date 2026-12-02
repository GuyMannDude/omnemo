# Omnemo v0.2 — Rituals (draft roadmap)

> **Not built. A design draft from 2026-08-31, kept for the record.** There
> is no `omnemo rituals` command; none of the commands below exist. What
> shipped instead: v0.2.0 added `supersedes`, and the open and close habits
> live as "Session bookends" in the memory skill
> (`omnemo/omarchy/assets/skill/SKILL.md`). For what Omnemo does today, read
> the README and INSTALL.md.

*Direction set 2026-08-31. Everything here is **opt-in** — offered, never
burnt in. A user who wants bare save/recall keeps exactly that. Max options,
zero ceremony imposed.*

## The idea

v0.1 gave agents a memory. v0.2 gives them **work habits** — the rituals
that turn "an agent with recall" into "a colleague who shows up prepared."
Each ritual is a small module the user enables (or doesn't) at install or
any time after:

```
omnemo rituals enable boot
omnemo rituals enable close
omnemo rituals enable watch
omnemo rituals disable <any>
```

## 1. Boot ritual (`boot`)

The agent starts every session knowing where things stand: what happened
last session, open threads, anything a watch routine flagged overnight.
Delivered as a skill so every harness runs it the same way — the agent's
first act is a recall of the standing kickstart note plus recent
high-signal memories.

## 2. Close ritual (`close`)

The mirror of boot: at session end the agent writes tomorrow's kickstart —
what was decided, what's unfinished, what tomorrow-me needs first. Saved as
a dedicated memory kind (`kickstart`) that boot recall surfaces first and
that each new close replaces rather than stacks.

Boot + close pair into a loop: every session begins where the last one
actually ended, in any harness (the kickstart written by Claude Code greets
Codex just the same — one memory, shared habits).

## 3. Watch routines (`watch`)

The generalizable primitive behind our own security watcher: **a scheduled
job that writes findings into memory**, so the agent wakes up informed
without the user relaying news. Ships as a systemd user timer writing
`watch`-kind memories that the boot ritual surfaces.

First watchers, each individually opt-in:
- **updates** — harness/package versions drifted, `omarchy update`
  available.
- **crashes** — recurrence summary built on the v0.1 crash-memory hook
  ("this binary crashed 3× this week").
- **security** — advisories touching installed harnesses/runtimes
  (scope carefully; start with version-lag, not CVE feeds).

## Found by the proving ground (2026-09-04) — candidate for v0.2

**Truth changes are invisible to recall.** The Memory Proving Ground's
S02 scenario saves "X is alive", then "X is decommissioned", and asks
"is X alive?". omnemo serves the STALE sentence as the top hit — with
real nomic embeddings, not just the test fake. Three reasons, all
structural: no supersede (a new memory cannot demote an old one), no
write-time near-duplicate signal (the second save lands silently), and
recency at day granularity cannot separate two saves minutes apart.
Cheapest honest fix, in order of weight: (1) `save` returns
`near_duplicates` when a stored memory is above a cosine gate — the
caller learns there is an older claim; (2) optional `supersedes=[id]` on
`save` that marks the old one so recall never serves it first. Both are
opt-in and leave core save/recall untouched. Numbers + fixture:
`memory-proving-ground/results/s02_truth_changes__omnemo__none.json`.

**Shipped in 0.2.0 (2026-09-07):** both. Re-run on the same fixture with
real nomic embeddings: S02 went 0/3 → 2/3 — `memory-current` and
`memory-not-stale` pass via `supersedes`. **Still failing: `ranker-current`**,
the naive case (agent saves the new truth without knowing the old id; no
supersede). The stale sentence literally contains the query word
("clogged"), and 30 days of recency at the default weights
(`weight_recency` 0.25, `fact` half-life 120 d → recency gap ≈ 0.04)
cannot outvote the similarity gap. That is a ranking-weights question, to
be tuned on real data with an ablation — not by nudging defaults blind.
`near_duplicates` gives the *caller* the signal to supersede; it does not
change ranking on its own, and that is deliberate.

## Found by the proving ground (2026-09-07) — carry, candidate for v0.3

S04 "offline carry" moves memory host → host on removable media with no
network, hash-verified, and refuses a torn medium. omnemo reports
UNSUPPORTED: `store.db` holds truth and vectors in one file and there is no
export / verify / import. Copying the file by hand is untested and carries
embedder-specific geometry — a second machine on a different embedder gets
vectors it cannot use. The shape that would pass: export truth rows (text,
category, timestamps, supersede links) as JSONL with a manifest of hashes,
import re-embeds locally. Result:
`memory-proving-ground/results/s04_offline_carry__omnemo__none.json`.

## Found by the proving ground (2026-09-07) — recall cost, candidate for v0.3

S05 "laptop latency" fills one lane with 401 memories and times 40
recalls on a CPU-only laptop (i7-11800H, powersave governor, no network);
every platform searches the same 401 rows. omnemo, in-process: p50 72 ms,
p95 76 ms, cold 71 ms. The shared nomic-embed-text-v1.5 embed alone costs
~15 ms of that, so ~57 ms is the store. `Store.recall` selects every
non-superseded row joined to its vector and runs a pure-Python cosine per
row (768 dims × 401 rows), so the cost is linear in store size — at 4,000
memories it would be ~0.6 s per turn. Same rows, same embedder, Mnemo
through a full HTTP round trip: p50 20 ms, p95 21 ms. The shape that
would fix it without changing behaviour: batch the cosine (numpy over a
preloaded matrix, refreshed on write) or move the similarity into
sqlite-vec; ranking stays identical, only the scan gets cheap. Result:
`memory-proving-ground/results/s05_laptop_latency__omnemo__none.json`.

## Explicitly NOT in v0.2

- **Agent-to-agent messaging (a bus)** — needs a multi-agent household to
  be worth its weight; demand-gated on real users asking for handoff.
  Design principle already fixed (2026-08-31): the bus core is LOCAL-FIRST
  (on-box store + HTTP, works offline); chat services (Discord etc.) are
  optional *mirrors* for human visibility, never the transport. Omarchy
  itself ships no Discord integration — its Discord is a support community
  only (verified in source).
- **Task board / lanes / supervision** — same gate.

## Design rules

1. **Opt-in forever.** No ritual ever becomes required for core
   save/recall. Uninstalling a ritual leaves memories intact.
2. **Glove rules apply** — rituals use only public extension points
   (skills, systemd user units, hooks); everything survives
   `omarchy update`.
3. **One memory, shared habits** — rituals are harness-agnostic skills;
   no per-harness behavior forks.
