# Study Pet — UI stack decision (task 1.5, Sprint 1)

**Date:** 29 Dec 2026 · **Owner:** Adam · **Status:** decided
**Rule (written before the spikes):** *pick the lightest candidate that passes
the spike acceptance — transparent + always-on-top + four clickable buttons*
(plan task 1.5; deck slide "Peraturan keputusan").

## Decision

**Flutter Windows desktop (Flutter 3.47.9 / Dart 3.13.7), Skia renderer.**

The pet app is a Flutter Windows app; the window is managed with
`window_manager` 0.6 (legacy API, `legacy.dart`) and made transparent with
`flutter_acrylic` 1.1.4 (`WindowEffect.transparent`). The runner disables
Impeller in `windows/runner/main.cpp`
(`project.set_impeller_switch(flutter::ImpellerSwitch::Disabled)`) — the
transparent window only works on Skia.

- **Passed the spike acceptance** (frameless, always-on-top, transparent,
  4 clickable buttons) — validated in `spikes/flutter/README.md` (task 1.3).
- **Lightest among those that passed**: 27.6 MB release vs 238 MB venv for
  PySide6 (27.6 MB < 238 MB); Wails is lighter still (11.8 MB) but **failed**
  transparency.
- **Fastest**: 426 ms to first window vs 840 ms for PySide6.
- **Existing experience**: Adam already builds with Flutter (FYP BagSense).

**Fallback if Flutter's Impeller opt-out is removed at an upgrade:** PySide6
(second, passing candidate — 238 MB, 0.84 s, transparent out of the box). Pin
Flutter 3.47.9 and re-test the transparent window on every Flutter upgrade.

## Comparison (all numbers measured in Sprint 1)

| Criterion | PySide6 (1.1) | Wails v2 (1.2) | Flutter Windows (1.3) |
|---|---|---|---|
| Time to first window | **0.84 s** (process start → first paint) | ~0.36–0.44 s (frontend "UI ready", not the OS window) | **0.43 s** (process start → visible window, external poll) |
| Size | 238 MB venv (`PySide6-Essentials`); 700 MB full | 11.8 MB exe | **27.6 MB** release (16 files) |
| Build time | — (pip install) | 57.6 s fresh / 8.8 s incremental | 44.6 s first / 120.9 s with plugin / ~15–25 s incremental |
| Transparent + frameless | ✓ lulus (flags verified) | ✗ gagal — opaque `#0C0C0C` | ✓ **Skia sahaja** (Impeller opt-out) |
| Always-on-top | ✓ (exstyle `0x80088`, TOPMOST) | ✓ (exstyle `0x250108`, bit `0x8`) | ✓ (exstyle `0x108`) |
| 4 buttons clickable | ✓ (`click letter=a correct=true`) | ✓ (a/b/d logged) | ✓ (`click letter=a correct=true`) |
| Toolchain to install | Python 3.12 + pip | Go 1.27.5 + Wails CLI v2.17.6 | Flutter SDK + VS "C++ CMake tools" + Developer Mode (2 admin steps) |
| Existing experience | basic Python | none | Flutter (FYP) |
| Main risk | 700 MB if full PySide6 (Essentials is 238 MB) | transparency unsolved | Impeller opt-out is temporary (Flutter says it will be removed); first click after `show(inactive)` swallowed |
| **Passes acceptance?** | ✓ | ✗ | ✓ (bersyarat — Skia) |

Sources: `spikes/pyside6/README.md`, `spikes/wails/README.md`,
`spikes/flutter/README.md`; full reports in
`docs/superpowers/reports/sprint-01/1.1…1.3-*.md`.

## Why Wails is not chosen

Wails set `WebviewIsTransparent: true`, `WindowIsTranslucent: true`,
`DisableFramelessWindowDecorations: true` and CSS `background-color: transparent`,
yet the window background stays solid `#0C0C0C` — the acceptance line
(transparent) is not met as measured. A workaround (Win32 `WS_EX_LAYERED` in
`startup`, Wails issue #1296) exists but is unverified; the rule says a
candidate must pass the spike.

## What was measured, and the limits

- **Time to first window** — three slightly different definitions, as noted in
  the table: PySide6 = process start → `showEvent`; Flutter = process start →
  visible window (external `EnumWindows` poll); Wails = process start →
  frontend calling `UptimeMS` (UI ready, not window visible). Single machine
  (Windows 11 26H2), one representative run each.
- **Size** — PySide6 = venv folder (238 MB with `PySide6-Essentials`; 700 MB
  with the full `PySide6` package); Wails = single exe (11.8 MB); Flutter =
  release folder (27.6 MB, `flutter_windows.dll` 21.3 MB).
- **Transparency** — judged from screenshots (pixel sampling) and Win32 window
  styles. Flutter only after switching to Skia; Wails opaque in all reads.
  Wails was not retried with the Win32 layered-window hack.
- **Not covered by these numbers**: tray icon (4.2), animation (7.1), installer
  size, Windows 10, other machines.

## Related evidence (task 1.4 probe)

The bridge probe (merged, `spikes/bridge-probe/README.md`) confirmed
`on_skill_lifecycle`, `pre_llm_call`, `transform_llm_output`, `post_llm_call`
fire with the payloads the design needs. `ctx.inject_message` call succeeds but
the CLI queues it as **the next input**, not spliced into the current turn —
Sprint 3 has to design the quiz round trip around that.

## Follow-ups (tracked)

- Pin Flutter 3.47.9 (the transparent window depends on the Impeller opt-out).
- Re-test transparency after any Flutter upgrade; fallback = PySide6.
- First click after `show(inactive: true)` is swallowed (window activation) —
  decide whether the pet window takes focus on click.
- Tray icon: `tray_manager` (task 4.2).
