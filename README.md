# Smk-37-pro-eclectic-evolving-firmware

Smk37pro eclectic evolving firmware based on feluuca — a JIANT port for
Ian's own SMK-37 Pro. Personal, unofficial, not an official Akai / M-VAVE /
JIANT release.

## Current build

**Build 1 — SMK-37 Pro, JIANT main ~V10.7.81 beta base, with A2DP streaming
and new generation hooks.**

- Main firmware (~V10.7.81 beta) plus all SMK controls. Builds, all tests
  pass, FM-1 byte-identical.
- **Not emulator-checked. Not on hardware.** Nothing has been flashed or
  installed.
- **A2DP streaming:** Classic Bluetooth audio out to headphones / speakers
  (not BLE-MIDI), real SBC encoder, pairing data in WARP-owned settings —
  not factory BTIF / calibration. Reported FM-1 headset latency ~150–300 ms:
  for listening, not timing-critical playing.
- **New generation hooks:** see `new-hooks/` on the `new-hooks-muse-cure`
  branch — Muse and Cure passages, five variants each, made from
  user-supplied full-song MIDIs.

## SMK-37 controls

K1 MASTER, K2 SELECT, K3 ALGORITHM, K4 PRESETS, K5–K8 KNOB 1–4. 16 pads
punch-in FX; KNOB BANK = FX LATCH; `<` / `>` group tabs; FADER BANK
A→B→C→D with soft takeover (A track levels 1–4, B engine 1–4, C
delay/reverb/glitch, D pad colours saved). Wheels: pitch bend (BEND RANGE
default ±2) and MOD WHEEL, self-calibrating. TRS jack = MIDI OUT. Pedal
unused. MENU > SYSTEM > KEYBOARD page. Storage: 2 songs in the stock VM
area only.

## What's in this repo

| File | What |
| --- | --- |
| `M-Flasher.exe` | Flasher for installing a `.fwsc` package |
| `WARP37_PERSONAL.md` | Personal notes on the earlier V10.7.17 prototype (A2DP focus) |
| `warp37-smk37.fwsc` | Packaged firmware |
| `new-hooks/` (branch `new-hooks-muse-cure`) | Muse + Cure generation hooks: seed data, core tables, script, README |

**No source tree in this repo.** The SMK port source is uncommitted in the
owner's WSL trees (`~/smk37-port`). It is not here yet.

## Safety — read this first

- **Nothing here is installed by anyone but the owner, and only after a
  verified full flash backup of that exact SMK-37 Pro** — bootloader, stock
  firmware, calibration and saved data — plus a known stock recovery
  procedure.
- Host tests do **not** prove hardware operation.
- **Protected flash ranges are never written:** `0x00000–0x03FFF`,
  `0xC0000–0xC1FFF`, `0xF4000–0xFDFFF`, `0xFF000–0xFFFFF`. Installers refuse
  to resume on another model and write nothing without the package's
  identity. Never bypass model or protected-range checks, and never use a
  force option.
- An FM-1 package never goes on an SMK, and vice versa — on every installer
  path, including resume.
- Before enabling Bluetooth on SMK, check where pairing data is written and
  prove it never touches BTIF / USRTRIM (`0xC0000–0xC1FFF`). Bluetooth can
  only be tested on the real keyboard.

## Building

From the SMK source tree in WSL (PowerShell/WSL):

```sh
build-latest.sh smk pro
```

That source is not in this repo, so this repo alone does not build.

## Generation hooks

`new-hooks/` holds six new songs (4 Muse, 2 Cure) as five-variant
prototypes each — SOURCE_LOCK, MAIN_MOTIF, FM1_CORE, DYNAMIC_BUILD,
SPARSE_BREAKDOWN — with `SEED-DATA.json` and a `*_core.h` per song, made by
`create_new_hooks.py` (adapted from the PERF-1 artist-seed prepare script).
Passages were chosen by melodic note density and have not been confirmed by
ear. The 30 variant `.mid` files are not in the repo (binary files are not
pushed through the connector used here).

**Rights:** the hook tables are user-supplied song-MIDI selections, copied
in recognisable form. Permission to process user-provided MIDI does not
establish copyright, distribution or firmware-embedding rights. Rights are
unverified. Check rights before distributing the hook data or a firmware
image containing it.

## Next steps

1. Taste-test the new hooks; re-cut any passage that feels wrong.
2. Bring the SMK source into the open (or keep it in WSL) and build
   Build 1 with A2DP and the new hooks.
3. Emulator-check the Pro build, then — only after a verified full flash
   backup — hardware test, owner-operated.
4. The longer-term port onto JIANT V10.8.74 (`codex/v66-clean`) is still
   open: Bluetooth off at first, then Bluetooth after the flash check.
