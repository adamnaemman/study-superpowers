"""Build the Study Pet stack-comparison draft deck with deckcraft-cli.

Output: deck.cmds (one command per line) consumed by:
  deckcraft-cli run --cmd-file deck.cmds --save <out>.deckcraft --export <out>.pdf
"""
import json

BG = "#FAF8F3"
INK = "#1F2430"
MUTED = "#5F6675"
FAINT = "#9AA1B1"
INDIGO = "#4F46E5"
CARD = "#FFFFFF"
EDGE = "#E4DFD4"
GREEN = "#16A34A"
AMBER = "#B45309"
RED = "#DC2626"

HEAD = "Poppins"
MONO = "Space Mono"

cmds = []


def add(cmd, params=None):
    line = cmd if params is None else cmd + "=" + json.dumps(params, ensure_ascii=False)
    cmds.append(line)


def rect(x, y, w, h, fill=None, line=None, radius=True, preset=None):
    add("shape.insert", {"preset": preset or ("roundRect" if radius else "rect"),
                         "rect": [x, y, w, h]})
    if fill:
        add("shape.fill", {"color": fill})
    else:
        add("shape.fill", {"none": True})
    if line:
        add("shape.line", {"color": line, "width": 1})
    else:
        add("shape.line", {"none": True})


def text(x, y, w, h, s, size, color=INK, bold=False, font=HEAD, align=None,
         para=None, italic=False):
    add("insert.textBox", {"rect": [x, y, w, h], "text": s})
    add("format.font", {"family": font})
    add("format.size", {"size": size})
    if bold:
        add("format.bold", {"on": True})
    if italic:
        add("format.italic", {"on": True})
    add("format.color", {"color": color})
    if align:
        add("format.align", {"align": align})
    if para:
        add("format.paragraph", para)


def chip(x, y, w, h, label, fg, bg, size=10.5):
    rect(x, y, w, h, fill=bg, line=None)
    text(x, y + 5, w, h - 6, label, size, fg, bold=True, font=MONO, align="center")


def kicker(s, n):
    text(56, 34, 700, 22, s, 11, INDIGO, bold=True, font=MONO)
    text(820, 34, 84, 22, n, 11, FAINT, bold=True, font=MONO, align="right")


def title(s, y=58, size=30):
    text(56, y, 848, 48, s, size, INK, bold=True)


def footer(s):
    text(56, 505, 848, 20, s, 9.5, FAINT, font=MONO)


# ------------------------------------------------------------------ deck ----
add("file.new", {"size": [960, 540], "blank": True})
add("file.properties", {"title": "Study Pet — stack comparison (final, task 1.5)",
                        "subject": "Sprint 1 · task 1.5 — comparison + decision",
                        "author": "Adam & collaborator",
                        "comments": "Decision: Flutter Windows (Skia renderer). Numbers from spikes 1.1-1.3."})

# slide 1 — title
add("slide.new", {"layout": "blank"})
rect(0, 0, 14, 540, fill=INDIGO, radius=False)
text(72, 118, 700, 24, "STUDY PET  ·  SPRINT 1  ·  TASK 1.5", 12, INDIGO, bold=True, font=MONO)
text(72, 150, 800, 150, "Pilih stack untuk\npet window", 56, INK, bold=True)
text(72, 318, 540, 30, "Perbandingan + keputusan: 3 calon → 1 pilihan", 20, MUTED)
text(72, 356, 800, 22, "KEPUTUSAN: Flutter Windows — Skia renderer", 12, GREEN, bold=True)
text(72, 478, 800, 20, "Adam & collaborator  ·  29 Dec 2026  ·  DeckCraft", 10, FAINT, font=MONO)
add("slide.notes", {"text": "Task 1.5 final: comparison with measured numbers from spikes 1.1-1.3 and the stack decision — Flutter Windows (Skia renderer).", "index": 0})

# right teaser cards
for i, (name, sub) in enumerate([("PySide6", "Qt 6 · Python"),
                                 ("Wails", "Go + WebView2"),
                                 ("Flutter Windows", "Dart")]):
    y = 128 + i * 84
    rect(636, y, 260, 68, fill=CARD, line=EDGE)
    text(652, y + 12, 230, 26, name, 18, INK, bold=True)
    text(652, y + 40, 230, 20, sub, 10, MUTED, font=MONO)

# slide 2 — what the pet window must do
add("slide.new", {"layout": "blank"})
kicker("KEPERLUAN", "02")
title("Apa yang pet window kena buat")
items = [
    ("01", "Frameless", "Tiada bingkai, tiada tajuk — keluar macam character kecil atas desktop."),
    ("02", "Transparent", "Desktop di belakang bubble kelihatan; sudut bubble kekal bersih."),
    ("03", "Selalu atas", "Duduk atas window lain ketika quiz — tanpa halang kerja lain."),
    ("04", "Tak curi fokus", "Taip dalam Notepad tak terganggu bila pet muncul (show without activating)."),
    ("05", "Sprite + bubble", "Soalan satu per satu, dengan 4 butang jawapan a–d."),
    ("06", "Drag + tray", "Boleh drag; hide / show / quit dari tray icon (Sprint 4)."),
]
for i, (num, head, body) in enumerate(items):
    col, row = i % 2, i // 2
    x = 56 + col * 438
    y = 130 + row * 108
    rect(x, y, 410, 92, fill=CARD, line=EDGE)
    text(x + 18, y + 12, 40, 22, num, 11, INDIGO, bold=True, font=MONO)
    text(x + 56, y + 10, 340, 26, head, 16, INK, bold=True)
    text(x + 18, y + 42, 374, 42, body, 11.5, MUTED, para={"spaceAfter": 0, "lineSpacing": 1.05})
footer("Sumber: design doc § Pet app · keperluan dari task 4.1–4.3")
add("slide.notes", {"text": "The pet window requirements come from the design doc (Pet app) and tasks 4.1–4.3.", "index": 1})

# slide 3 — three candidates
add("slide.new", {"layout": "blank"})
kicker("CALON", "03")
title("Tiga calon — satu window, tiga cara")
cands = [
    ("PySide6", "Qt 6 · Python",
     "pip install PySide6 — satu library\nWindows native — tiada webview\nFlags: frameless + on-top\nTray: QSystemTrayIcon",
     "✓ DIUKUR — 0.84 s · 238 MB", GREEN),
    ("Wails v2", "Go + WebView2",
     "UI dalam HTML/CSS (web)\nWebView2 sedia ada di Win 11\nGo + Wails CLI + build\nTray: API tray Go",
     "PARTIAL — 11.8 MB · transparent ✗", AMBER),
    ("Flutter Windows", "Dart",
     "Widget Flutter — familiar FYP\nPerlu Flutter SDK (besar)\nTransparency: window_manager\nTray: tray_manager",
     "✓ VALIDATED — 0.43 s · 27.6 MB", GREEN),
]
for i, (name, sub, bullets, status, stc) in enumerate(cands):
    x = 56 + i * 290
    rect(x, 126, 268, 330, fill=CARD, line=EDGE)
    text(x + 18, 142, 232, 30, name, 22, INK, bold=True)
    text(x + 18, 176, 232, 20, sub, 10.5, MUTED, font=MONO)
    text(x + 18, 208, 236, 130, bullets, 10.8, INK, para={"spaceAfter": 4, "lineSpacing": 1.12})
    add("format.bullets", {"on": True, "char": "•", "color": INDIGO, "size": 90})
    text(x + 18, 420, 232, 20, status, 9.5, stc, bold=True, font=MONO)
add("slide.notes", {"text": "PySide6 numbers are measured (spike 1.1: README + report). Wails/Flutter are expectations only — to be filled by their spikes.", "index": 2})

# slide 4 — existing projects (prior art)
add("slide.new", {"layout": "blank"})
kicker("CONTOH PROJEK", "04")
title("Contoh projek sedia ada")
text(56, 96, 848, 22, "Desktop pet yang dah wujud — apa yang mereka guna", 12.5, MUTED)
examples = [
    ("BongoCat", "Tauri · Rust + web", "github.com/ayangweb/BongoCat",
     "★ 25.4k · Apache-2.0\nLive2D cat ikut tetikus & kekunci\nWindows + macOS, jalan offline\nBawa model Live2D sendiri",
     "RELEVAN: webview (Tauri) cukup untuk pet Live2D"),
    ("KuroCat (qianyiai)", "Tauri v2 · Rust", "github.com/qianyiai/KuroCat",
     "★ 3.8k · MIT\n3D/2D typing cat + AI companion\nBubble atas kepala: progress agent\nMCP server + OBS overlay",
     "RELEVAN: bubble + panel agent = pattern Study Pet"),
    ("KuroCat (chanke17)", "Win32 C++17 · Swift · GTK3", "github.com/chanke17/KuroCat",
     "★ 1.2k · MIT\n448 KB – 2.1 MB, tiada Electron/Tauri\nOBS transparent overlay\n143+ skin · 11 plugin",
     "RELEVAN: native boleh ≤ 2 MB (Win32 C++)"),
]
for i, (name, sub, link, bullets, rel) in enumerate(examples):
    x = 56 + i * 290
    rect(x, 122, 268, 316, fill=CARD, line=EDGE)
    text(x + 18, 138, 232, 30, name, 19, INK, bold=True)
    text(x + 18, 170, 232, 20, sub, 10, MUTED, font=MONO)
    text(x + 18, 190, 232, 18, link, 8.4, FAINT, font=MONO)
    text(x + 18, 220, 236, 130, bullets, 10.8, INK, para={"spaceAfter": 4, "lineSpacing": 1.12})
    add("format.bullets", {"on": True, "char": "•", "color": INDIGO, "size": 90})
    text(x + 18, 386, 232, 36, rel, 9.5, INDIGO, bold=True, font=MONO)
text(56, 452, 848, 40,
     "Tauri = webview stack (keluarga Wails): BongoCat & KuroCat buktikan UI web boleh jadi pet. "
     "KuroCat native = bukti app natif boleh ≤ 2 MB.",
     11, MUTED)
footer("Contoh = bukti kualitatif, bukan ukuran spike kita · sumber: README GitHub (Dec 2026)")
add("slide.notes", {"text": "Prior art only: proves desktop pets are a solved shape with webview (Tauri ~ Wails) and native stacks. These are NOT candidates in the table; the decision still comes from the 1.1-1.3 spikes.", "index": 3})

# slide 5 — comparison table (final numbers)
add("slide.new", {"layout": "blank"})
kicker("PERBANDINGAN", "05")
title("Jadual perbandingan — angka sebenar")
rows = [
    ["Kriteria", "PySide6", "Wails", "Flutter"],
    ["Masa ke window pertama", "0.84 s", "0.36–0.44 s (UI)", "0.43 s"],
    ["Saiz", "238 MB venv", "11.8 MB exe", "27.6 MB"],
    ["Transparent + frameless", "✓ lulus", "✗ gagal (#0C0C0C)", "✓ Skia sahaja"],
    ["Selalu atas", "✓ diuji", "✓ (bit 0x8)", "✓ diuji"],
    ["Toolchain", "Python + pip", "Go + Wails CLI", "Flutter + VS + DevMode"],
    ["Pengalaman sedia ada", "asas Python", "tiada", "FYP: Flutter"],
    ["Risiko utama", "700 MB penuh", "transparency", "opt-out Impeller"],
    ["Lulus acceptance", "✓", "✗", "✓ bersyarat"],
]
add("insert.table", {"rows": len(rows), "cols": 4, "rect": [56, 122, 848, 352]})
for r, row in enumerate(rows):
    for c, txt in enumerate(row):
        add("text.set", {"text": txt, "cell": [r, c]})
add("table.style", {"style": "none"})
add("table.options", {"headerRow": False, "bandedRows": False})
add("table.cellAlign", {"anchor": "middle", "align": "left"})
add("table.borders", {"which": "all", "color": EDGE, "width": 0.75})
# column widths
add("table.columnWidth", {"col": 0, "width": 272})
for c in range(1, 4):
    add("table.columnWidth", {"col": c, "width": 192})
# all cells: font + size
add("table.selectCells", {"from": [0, 0], "to": [8, 3]})
add("format.font", {"family": HEAD})
add("format.size", {"size": 12})
# header: white bold on indigo
add("table.cellFill", {"color": INDIGO, "cells": [[0, 0], [0, 1], [0, 2], [0, 3]]})
add("table.selectCells", {"from": [0, 0], "to": [0, 3]})
add("format.color", {"color": "#FFFFFF"})
add("format.bold", {"on": True})
add("format.size", {"size": 12})
# winner column (Flutter) tinted; "Lulus acceptance" row bold
add("table.cellFill", {"color": "#E8F7EF",
                       "cells": [[1, 3], [2, 3], [3, 3], [4, 3], [5, 3], [6, 3], [7, 3], [8, 3]]})
add("table.selectCells", {"from": [8, 0], "to": [8, 3]})
add("format.bold", {"on": True})
footer("Sumber: spikes/*/README.md (1.1–1.3) · Wails: transparent gagal · Flutter: lulus dengan Skia (ImpellerSwitch::Disabled)")
add("slide.notes", {"text": "All numbers are measured in spikes 1.1-1.3. Flutter = lightest passing candidate; Wails fails transparency; PySide6 passes but 238 MB.", "index": 4})

# slide 5 — decision rule
add("slide.new", {"layout": "blank"})
kicker("PERATURAN KEPUTUSAN", "06")
title("Peraturan keputusan", y=58)
text(56, 122, 848, 110, "Pilih calon paling ringan yang lulus acceptance spike.", 30, INK, bold=True)
text(56, 218, 848, 24, "Lulus = ketiga-tiga ini:", 13, MUTED)
acc = ["1 · Transparent + frameless", "2 · Selalu atas", "3 · 4 butang boleh klik"]
for i, a in enumerate(acc):
    x = 56 + i * 290
    rect(x, 252, 268, 54, fill=CARD, line=EDGE)
    text(x + 10, 267, 248, 26, a, 12.5, INK, bold=True, align="center")
text(56, 340, 848, 24, "Kalau dua calon lulus → yang paling ringan menang. Kalau saiz seri → toolchain paling senang.", 13, INK)
text(56, 384, 848, 60, "Peraturan ditulis sebelum spike: keputusan ikut ukuran, bukan ikut selera.", 12, FAINT, italic=True)
footer("Rujuk: plan 2026-12-29-study-pet-plan.md · task 1.5")
add("slide.notes", {"text": "Decision rule from the plan task 1.5: the lightest candidate that passes the acceptance spike.", "index": 5})

# slide 7 — the decision
add("slide.new", {"layout": "blank"})
kicker("KEPUTUSAN", "07")
title("Keputusan: Flutter Windows — Skia renderer")
stats = [("27.6 MB", "release vs 238 MB PySide6"),
         ("0.43 s", "window pertama vs 0.84 s"),
         ("✓ Skia", "transparent — opt-out Impeller")]
for i, (big, small) in enumerate(stats):
    x = 56 + i * 290
    rect(x, 122, 268, 88, fill=CARD, line=EDGE)
    text(x + 18, 132, 232, 34, big, 26, INK, bold=True)
    text(x + 18, 172, 232, 20, small, 10.5, MUTED, font=MONO)
text(56, 232, 848, 22, "Kenapa:", 13, MUTED, bold=True)
reasons = ("• Lulus acceptance: transparent + selalu atas + 4 butang klik\n"
           "• Paling ringan yang lulus: 27.6 MB vs 238 MB (PySide6); Wails 11.8 MB tapi transparent gagal\n"
           "• Paling pantas: 0.43 s vs 0.84 s\n"
           "• Dah biasa: Flutter dari FYP — curve rendah")
text(56, 262, 848, 110, reasons, 12.5, INK, para={"spaceAfter": 4, "lineSpacing": 1.1})
text(56, 392, 848, 56, "Risiko: Flutter akan buang opt-out Impeller → pin Flutter 3.47.9, uji bila upgrade. Fallback: PySide6 (lulus, 238 MB).", 11.5, AMBER, bold=True)
footer("Rujuk: docs/superpowers/specs/2026-12-29-study-pet-stack-decision.md")
add("slide.notes", {"text": "Decision follows the rule written in the plan: the lightest candidate that passes the acceptance spike. Flutter passes with the Skia opt-out; risk tracked: pin Flutter 3.47.9, fallback PySide6.", "index": 6})

# slide 8 — sprint 1 status
add("slide.new", {"layout": "blank"})
kicker("STATUS SPRINT 1", "08")
title("Sprint 1 riset — semua siap")
steps = [
    ("1.1", "PySide6", "Lulus — 0.84 s · 238 MB venv", GREEN),
    ("1.2", "Wails", "PARTIAL — 11.8 MB · transparent gagal", AMBER),
    ("1.3", "Flutter", "VALIDATED — 0.43 s · 27.6 MB (Skia)", GREEN),
    ("1.4", "Bridge probe", "Hooks ✓ · inject = giliran input seterusnya", GREEN),
    ("1.5", "Keputusan", "Flutter Windows dipilih → stack-decision.md + design doc", INDIGO),
]
for i, (tid, name, note, col) in enumerate(steps):
    y = 130 + i * 68
    rect(56, y, 848, 56, fill=CARD, line=EDGE)
    text(72, y + 15, 46, 24, tid, 14, INDIGO, bold=True, font=MONO)
    text(124, y + 13, 200, 26, name, 15, INK, bold=True)
    text(330, y + 15, 560, 24, note, 12, col)
footer("Seterusnya: Sprint 2 — bridge skeleton (state module, HTTP server, wire into plugin)")
add("slide.notes", {"text": "Sprint 1 research complete: all four probe/spike tasks done and the stack decision written. Sprint 2 starts the bridge skeleton.", "index": 7})

out = "deck.cmds"
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(cmds) + "\n")
print(f"{out}: {len(cmds)} commands")
