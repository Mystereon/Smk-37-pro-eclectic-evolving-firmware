# New hooks for generation — Muse + Cure

Six new full-song MIDIs (4 Muse, 2 Cure) run through the same five-variant
treatment as the existing PERF-1 artist prototypes, using
`create_new_hooks.py` (adapted from `prepare_artist_midi_seeds.py`).

## Banks and passages

Candidate passages chosen by melodic note density (best 8-bar window).
They have **not** been confirmed by ear — if a passage feels wrong, change
the bar in `create_new_hooks.py` and re-run it.

| Bank | Song | Bars | Source notes |
| --- | --- | --- | --- |
| MUSE | ASSASSIN | 42–49 | 8,658 |
| MUSE | SUPERMASSIVE_BLACK_HOLE | 10–17 | 2,245 |
| MUSE | SUPREMACY | 88–95 | 3,529 |
| MUSE | UPRISING | 93–100 | 7,182 |
| CURE | CLOSE_TO_ME | 99–106 | 4,189 |
| CURE | FRIDAY_IM_IN_LOVE | 49–56 | 6,410 |

Supremacy bars 88–95 are 4/4 (the file is 12/8 at bar 1, 4/4 from bar 85,
2/4 from bar 98).

## Variants per song

- `01_SOURCE_LOCK` — exact excerpt: pitches, onsets, velocities, gates.
- `02_MAIN_MOTIF` — main-motif track only.
- `03_FM1_CORE` — core tracks only (lead + bass, plus strings on Supremacy).
- `04_DYNAMIC_BUILD` — same notes, velocities ramp quieter to stronger.
- `05_SPARSE_BREAKDOWN` — main/bass thinned by whole onset groups,
  kick/snare kept where supplied.

Each song folder has `SEED-DATA.json` (source hash, tempos, track roles,
variant summaries and the full event lists) and a `*_core.h` (the FM1_CORE
events as a C table: tick, gate, note, velocity, role, lane).
`MIDI-ANALYSIS.json` is the summary across all six songs.

All note/gate round-trip comparisons passed on creation (2026-11-30).

## Status

MIDI/event prototypes only. Not a current PERF-1 import format, not
installable firmware, not proven realtime playback. Firmware integration
and build/flash validation are separate steps.

## Provenance and rights

These are user-supplied song-MIDI selections, copied in recognisable form,
not newly composed replacements or official artist files. Permission to
process user-provided MIDI does **not** establish copyright, distribution,
redistribution or firmware-embedding rights. Rights are unverified; no
licence is granted to the underlying songs by this conversion. Check rights
before distributing these files or a firmware image containing these tables.

The 30 variant `.mid` files are **not** in this push — the GitHub connector
used here only accepts text files. They live in the `new-hooks-muse-cure.zip`
pack alongside this tree.
