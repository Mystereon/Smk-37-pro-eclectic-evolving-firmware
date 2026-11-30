# WARP37 — MysterEon personal SMK-37 Pro prototype

This is an unofficial personal derivative of JIANT V10.7.17, source pin `545a27523906ed423736b9deb6ea78856ff01005`. It is intended for MysterEon's own SMK-37 Pro and equipment setup. It is not an official Akai Professional, M-VAVE or JIANT release. The original project's licence and contributor notices remain applicable.

## Status and safety

Local development only. Host regression results are recorded separately from target link/fit and hardware qualification. Passing syntax, host tests or cross-build checks does **not** prove operation on the keyboard. Nothing has been flashed, installed, pushed or published. Treat any supplied target package as a private, unqualified prototype until the accompanying build receipt and remaining blockers have been reviewed.

Before any first installation, obtain and verify a complete backup of **this exact SMK-37 Pro**, including its bootloader, stock firmware, calibration and saved data, and establish its stock recovery procedure. Do not use an FM-1 package or another SMK model's image. Installation must remain owner-operated. Never bypass model/protected-range checks or use a force option to make an incompatible package install.

The SMK build has an explicit foreign-data transition. On an untagged/incompatible data area it erases the 62 mapped WARP data sectors, verifies them and commits its owner marker **before** reading settings/projects/banks. This destroys incompatible saved settings and songs. It does not touch the boot area, factory calibration, key/stock marker, staging or the 32 KiB future sample reserve. A full backup is mandatory; restoring stock firmware alone is not equivalent to restoring all saved data.

## Controls

Pads are numbered top row 1–8, then bottom row 9–16. They use JIANT's existing FX LATCH setting rather than a new latch preference. Press/release ownership is captured so a bank or target change cannot reinterpret a held pad.

| Control | Assignment |
| --- | --- |
| KNOB BANK | Switch the two FX pad banks |
| Pad bank A | REPEAT 1/8, 1/16, 1/32; LPF; HPF; OCT DOWN; OCT UP; HALF SPEED; DECAY SHORT; DECAY LONG; STUTTER 1/8, 1/16; ATTACK; ARP; RANDOM; GLITCH |
| Pad bank B | LOOP 3, LOOP 5, LOOP 7, FX TARGET, MUTE T1–T6, six unused pads |
| FADER BANK | Cycle the three soft-takeover banks |
| Faders A | T1–T4 levels |
| Faders B | T5/T6 levels, delay return, reverb return |
| Faders C | FILTER, CRUSH, THROW, DEPTH |
| K1–K4 | MASTER, SELECT, ALGORITHM, PRESETS |
| K5–K8 | Four contextual parameter controls |
| Pitch/mod wheels | ±2-semitone bend / vibrato |
| Keys | All 37 musical keys, retaining applicable JIANT modes |
| Extra navigation buttons | Previous/next page |
| Pedal | No assigned action in this prototype |

The native 240×240 GUI uses an original MysterEon identity, graphite/off-white/deep-red styling, pad/FX latch and bank states, mixer pickup indicators, compact editing and genre-based hook titles. It replaces heavy decorative rendering; it is not a browser mockup or a second framebuffer. Its target renderer replays into one 240×16 RGB565 strip, synchronizing LCD DMA before reuse. Original-board rendering remains behind the default-off board switch.

## Generation and supplied music

Newly generated melodic sequence notes are finalized one octave below the source generator, with signed note bounds checked. Drum keys, rests/ties, live keyboard notes, imported fixed patterns and existing saved notes are not transposed. Industrial/goth mode, rhythm and sound choices add low body, dissonant accents and metallic bite rather than simply closing every filter.

The private hook bank contains 36 bounded two-bar monophonic motifs from the 30 supplied MIDI prototypes and six additional MIDI files. Genre-descriptor labels are used on the instrument; artist/source attribution is separate. The converter reduces parts/voices, quantizes unrepresentable timing and remaps source pitch intervals to the generated mode. These are transformed motifs, **not exact studio stems or full-song scores**. Originals were not edited. See `firmware/src/gen_smk37_sources.md` and `gen_smk37_hook_provenance.json` for selected tracks/bars, hashes and every recorded reduction.

The owner's `Richard_DX9.syx` is a separately supplied sound-bank reference, compatible with the existing editor parser in the earlier bank test. It is not an authenticated artist-origin claim or automatically imported into the hardware by this source archive.

**The underlying music and bank data are not made GPL-cleared compositions by the firmware's code licence. Do not publicly distribute the private hook data or binaries containing it without the necessary rights.**

## Wireless output

The SMK branch prioritizes a real Classic Bluetooth A2DP **source** to headphones/speakers, not a sink, BLE-MIDI or proximity sensing. It reuses the open stack pinned by Amenity/FM1 Open and a real SBC encoder. The native Bluetooth menu provides enable, discovery/selection, reconnection and wired fallback, with truthful unavailable/error/connection states. Pairing data is inside WARP-owned A/B CRC-protected settings, not factory BTIF/calibration.

Reported FM-1 headset latency is approximately 150–300 ms and can be worse during stalls; Bluetooth is for listening, not timing-critical playing. Negotiation accepts the implemented 44.1 kHz stereo SBC modes and refuses incompatible modes rather than encoding them incorrectly. USB audio is tapped before any local-DAC mute. Actual SMK scanning, pairing, streaming, CPU deadlines, power and RF/LCD coexistence still require physical qualification.

See `firmware/bt/br/PROVENANCE.md` and its retained licence/notice files.

## Build

Use the verified JieLi pi32v2 toolchain and exact AC79 SDK files described in `BUILDING.md` and `tools/build.py`. On this sandbox the x86 compiler runs through a validated QEMU wrapper; that wrapper is environment tooling, not a firmware change.

```bash
JIELI_DOCKER=0 JIELI_TOOLCHAIN=/path/to/toolchain AC79_SDK=/path/to/sdk \
  python3 tools/build.py --board smk37 --model pro --out build/warp-smk37-target
```

Do not use `FELUCCA_REPIN` for SMK. Required BTAPP generation/song code and dictionary data must reside in the allowed application image; an SMK package must never carry the FM-1 type-200 extension. Independent flash-driver, loader and packager bounds remain enforced.

The additional `elite` and `mke` package identities are supported by the tooling's boundary/model tests, but a successful Pro build does not qualify those other physical models.

Upstream CI/workflows and web editor files were retained as source history/tooling; they are not a configured public WARP37 release pipeline. Do not upload this private tree wholesale expecting upstream workflows to publish the SMK build. No connector or repository permission is required to use the local source archive.