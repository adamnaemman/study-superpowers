# Study Pet — Desktop Companion for study-superpowers

Date: 2026-12-29
Status: Draft — waiting for approval

## Intent and why

Today study-superpowers is nine markdown skills an agent follows in chat: it
teaches, quizzes one question at a time, keeps an error log. The experience is
text only — no presence, nothing on screen that shows how a study session is
going. The user wants a **desktop pet companion**: a small character that lives
on the Windows desktop, wakes when a study session starts, quizzes the user
(one question at a time, four options a–d, clicked), shows its mood after a
right or wrong answer, and sleeps when the user has not studied for several
days.

The why: studying with the agent feels lonely and abstract. A pet gives the
session a face — something that follows progress and is there to come back to.

## Timeline and method

- **14 weeks = 14 sprints of 1 week each**, agile. Each sprint ends with
  something that runs and can be shown.
- The **first big milestone (M1)** is the quiz loop plus the pet's basic life
  (wake, mood, sleep), reached by end of week 14, with the release (launch) in
  sprint 14.
- Solo developer (Adam). Sprint size assumes part-time work around coursework.

## Constraints

- Windows 10/11 first (the user's machine). No macOS/Linux in M1.
- Stays a Hermes plugin: `hermes plugins install adamnaemman/study-superpowers`
  remains the install path; skills stay plain markdown in `skills/`.
- **Fail open.** If the pet app is not running, crashes, or the bridge is down,
  a study session in chat works exactly as today.
- Local only: no telemetry, no network calls beyond 127.0.0.1.
- The pet never steals keyboard focus while the user is typing; no nagging
  popups.
- Quiz text and pet speech follow the user's language (Malay + English
  technical terms), like the skills do.

## Goals (M1)

1. **Wake** — when a study session starts (a study-superpowers skill such as
   `active-recall` is invoked in a Hermes session), the pet wakes and appears
   on the desktop.
2. **Quiz** — the pet shows ONE question at a time with four options a–d; the
   user clicks an answer in the pet UI.
3. **Answer returns** — the clicked letter is delivered back to the Hermes
   session as a user message, so the agent marks it per `active-recall` and
   gives the next question.
4. **Mood** — correct answers make the pet happy, wrong answers sad; the mood
   is visible in how the pet looks.
5. **Sleep and presence** — the pet lives on the desktop all the time (a
   resident window with a tray icon). With no study session for 3 days it is
   visibly asleep on screen; a new study session wakes it.
6. **Launch** — by the end of sprint 14: a tagged release, README install
   steps verified on a clean install, and a short demo.

## Non-goals (M1)

- No standalone pet that works without Hermes running (see Approach A).
- No mobile, web dashboard, macOS, or Linux.
- No multi-pet, accounts, cloud sync, leaderboards.
- No new study skills and no new question-generation engine: the agent (LLM)
  writes the questions; the pet is the presentation and input surface.
- No gamification beyond mood/streak/sleep (no coins, shops, levels).

## Anti-goals (would be a failure even if it technically works)

- The pet blocks or breaks a study session (mandatory fail-open below).
- The pet becomes annoying: focus stealing, nagging, always on top of every
  window.
- Picking a UI stack for its own sake before the sprint 1 research has run.

## Approaches considered

### A. How the pet connects to Hermes — decided

Options: (a) a study session in Hermes wakes the pet through plugin hooks;
(b) the pet has its own "Study" button that starts the session; (c) the pet is
always visible and detects study activity.

Chosen: **(a)** — keeps it a plugin and is the least work. The plugin hooks
that make it possible (verified in Hermes 1.1.1):

- `on_skill_lifecycle` — a skill was loaded (detects a study session)
- `post_llm_call` / `transform_llm_output` — read or rewrite the assistant's
  reply (the quiz block)
- `pre_llm_call` — inject context into the turn (tell the agent the pet is
  listening)
- `ctx.inject_message()` — put a message back into the session (the clicked
  answer)

Probe result (task 1.4, `spikes/bridge-probe/README.md`): all four hooks fire
with the payloads above; `ctx.inject_message()` is accepted but the CLI queues
it as the **next input** (AutomaticPrompt), not spliced into the current turn —
Sprint 3 designs the quiz round trip around that.

### B. Where the pet UI runs — decided: Flutter Windows (Skia) — task 1.5

**Decided (task 1.5, 29 Dec 2026): Flutter Windows desktop (Flutter 3.47.9,
Skia renderer)** — `window_manager` + `flutter_acrylic` for the transparent
frameless window, Impeller disabled in `windows/runner/main.cpp`
(`ImpellerSwitch::Disabled`). Chosen by the rule written before the spikes
(*the lightest candidate that passes the spike acceptance*): Flutter passed
(27.6 MB, 0.43 s, transparent on Skia) and is lighter than the other passing
candidate, PySide6 (238 MB, 0.84 s). Wails failed transparency. Numbers, risks,
fallback (PySide6) and limits:
`docs/superpowers/specs/2026-12-29-study-pet-stack-decision.md`.

Candidates considered in the Sprint 1 research (size figures are estimates;
the spikes measured the top three):

1. **Python + PySide6 (Qt)**, plugin runs a small localhost HTTP bridge. Same
   language as the plugin; frameless, transparent, always-on-top window works
   on Windows; GIF / PNG-frame animation. Cost: the wheels alone are 82 MB
   (PySide6-Essentials) + 40 MB (PySide6-Addons) to download — ~300 MB
   installed.
2. **Go + Wails** — HTML/CSS UI in the system WebView2 (already on Windows
   11); single .exe around 10–15 MB; frameless/transparent window supported;
   Go is quick to learn. Cost: Go toolchain and some JS/CSS for the UI.
3. **Rust + Tauri** — the same WebView2 idea, smallest binary (~5–10 MB); but
   Rust is a steep learning curve for a 14-week solo part-time build.
4. **C# + WPF on .NET** — Windows-native; transparency, always-on-top and
   tray icon are all standard; self-contained publish ~60–70 MB, or a few MB
   if the .NET runtime is installed.
5. **Flutter Windows desktop** — the user already builds with Flutter (FYP);
   ~20–40 MB build; transparency/always-on-top needs a window-manager plugin
   and some fiddling.
6. **Electron** — HTML/CSS UI, easiest visuals; ~150–250 MB per app, the same
   size league as PySide6.
7. **No new app** — a page served by the Hermes dashboard, opened in a small
   browser window. Least work; but no true transparency or always-on-top —
   weakest "desktop companion" feel.

**Sprint 1 is the research sprint**: a small spike of the top candidates (at
most 3, chosen for the user's existing skills and the size constraint) — a
transparent always-on-top window with a sprite and a speech bubble showing a
question with four buttons, measuring time-to-first-window, build size and
install steps; plus a test of the Hermes bridge half (question → pet → answer
→ agent), and a short comparison with a decision. **Default if the research
is inconclusive: the lightest candidate that passes the spike.**
**Result (task 1.5):** PySide6 and Flutter passed (Flutter lighter and
faster), Wails failed transparency → **Flutter** chosen; see
`2026-12-29-study-pet-stack-decision.md`.

### C. How a question reaches the pet — decided (shape)

The agent, following `active-recall`, writes the question and its four
options into a machine-readable quiz block in its reply (exact format is the
builder's). When the pet is connected, the plugin extracts the block, sends it
to the pet and keeps it out of the chat text; the pet shows it, the user
clicks; the plugin calls `inject_message` with the chosen letter; the agent
marks it per `active-recall` and asks the next question. When the pet is not
connected, the skill works in chat exactly as today.

Chat stays the source of truth for marking, explanation and the error log;
the pet is the presentation and input surface.

## Design (M1)

### Components

1. **Pet app** (Flutter Windows — see `2026-12-29-study-pet-stack-decision.md`)
   - Always-on-top, transparent, frameless window, draggable, does not steal
     focus on show.
   - **Resident**: runs the whole time the desktop is on, with a tray icon
     (show/hide, quit); starts with Windows.
   - States: asleep (shown on screen), waking, idle, happy, sad (thinking/quiz
     is the speech bubble state). One simple sprite / animation per state.
   - Speech bubble: question text + four buttons (a–d); a way to dismiss.
   - Talks to the bridge: reads current state/quiz, posts clicks.
2. **Bridge in the plugin** (`.hermes-plugin/`, Python)
   - Local HTTP server on `127.0.0.1` (default port 8765, overridable by env).
   - Hooks: wake on `on_skill_lifecycle`; quiz block out on `post_llm_call`
     (or `transform_llm_output` to strip it); pet context in on
     `pre_llm_call`; answer in via `ctx.inject_message`.
   - The plugin starts the pet app if it is not running (start/stop detail the
     builder's).
   - State file (JSON): last study date, streak, mood, sleep status.
     - **Sleep rule**: no study session for 3 days → asleep next time seen.
       Configurable.
     - **Mood**: correct → happy, wrong → sad; returns to neutral at the
       start of the next study session.
3. **Skill change** (`skills/active-recall/SKILL.md`)
   - When the plugin tells the agent the pet is listening, `active-recall`
     emits the quiz block alongside its normal marking flow, and **every
     question becomes a 4-option MCQ** — the agent writes the question, the
     four options (a–d) and three plausible distractors itself. Without that
     note, nothing changes: questions stay open-ended as today.
4. **Docs**: README section for the pet, install and run steps.

### Behaviour the draft left open (builder's calls — check these)

- **No stuck session.** If the pet is not connected, the bubble is dismissed,
  the pet crashes, or the user simply types an answer in chat, the question is
  (re)delivered as plain chat text. Dismiss = hide the bubble, the question
  goes back to chat. A chat-typed answer always counts — fail-open holds.
- **One pet, one owner session.** The pet belongs to the most recent study
  session. A newer study session takes over; a pending question from the old
  one falls back to chat. Other sessions ignore the pet.
- **What counts as a study session:** loading any study-superpowers skill
  (`on_skill_lifecycle`). A study day = at least one such load. The streak is
  stored in the state file but not displayed anywhere in M1.
- **Mood source:** on a pet click, mood follows the answer key in the quiz
  block (immediate reaction); on a chat-typed answer, the plugin updates mood
  from the agent's marking.

### Milestone sketch across sprints (task-level plan comes later)

| Sprint | Theme |
|---|---|
| 1 | Research: stack spikes, bridge feasibility test, decision |
| 2–3 | Bridge skeleton: local server, quiz block parse, inject round trip |
| 4–6 | Pet window: transparent always-on-top, states, quiz bubble UI |
| 7–8 | End-to-end loop: agent question → pet click → agent mark → mood |
| 9–10 | Life state: wake on study session, sleep after 3 days, streak |
| 11 | Polish: animation, drag positions, settings |
| 12–13 | Docs, install on clean profile, review and fixes |
| 14 | Launch: tagged release, README verified, demo |

### What is left to the builder

- The exact quiz block format (JSON schema: question, options, answer,
  source page) and the `active-recall` wording that asks for it.
- Exact HTTP endpoints, port, polling interval, and the pet's startup/shutdown
  handling from the plugin.
- State file schema and location; the env var names.
- Pet art/animation pipeline (asset format, who draws it).
- What "launch" concretely includes beyond the tagged release.

## Risks

- Hermes hooks — probed in 1.4: hooks fire; `inject_message` is queued as the
  next CLI input (not same-turn). Remaining: interactive display per surface,
  same-turn injection if the round trip needs it — Sprint 3.
- Flutter transparent window depends on the Skia renderer (Impeller opt-out,
  which Flutter says it will remove) — pin Flutter 3.47.9, re-test on upgrade,
  fallback PySide6 (see stack decision).
- 14 weeks part-time, solo: scope of M1 is deliberately narrow.
