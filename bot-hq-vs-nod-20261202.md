# Bot HQ vs n8n Nod: a team on subscriptions vs one safer personal agent

Two open-source personal-agent projects, opposite shapes. Bot HQ is
team-first: up to four Hermes agents you chat with, each with its own
screen on one always-on Orgo cloud computer, reusing model
subscriptions you already pay for, with real xAI voice. Nod is
single-agent-first: one dependable, safer, local-first personal agent
with its own computer and browser, Telegram / WhatsApp access, and a
server-side safety model — but no voice yet, and it stops when the
host laptop sleeps. This note records the Dec 2, 2026 comparison,
plus the Bot HQ browser / isolation mechanics Tom then asked about,
and the Orgo / Cua context that followed. No feature below has been
selected or approved for Yellowstone implementation yet.

- Bot HQ video: Nick Vasilescu, "I Stole the Best Part of Every AI
  Agent... With One Prompt (Open Source)", Nov 11, 2026 —
  https://www.youtube.com/watch?v=ceU0tS6sXbU
- Bot HQ repo: https://github.com/nickvasilescu/bot-hq — MIT.
  Built, per the video, by giving Claude Fable 5.2 one prompt in T3
  Code; ~3 hours later it had built an agent platform taking the
  best parts of Grok Bot (texting interface, multiple bots, voice, X
  search), Muse (social connections, editable soul / memory files),
  Dots (agent computer, thinking indicator, multi-session
  management), Hermes Agent as the open-source harness, plus Instinct
  (iMessage) and Duet (Claude models).
- Nod video: ByteGrad, "Nod by n8n Has EVERYTHING (OPEN-SOURCE &
  FREE) - Replace Muse / GrokBot / Dots / Duet" —
  https://www.youtube.com/watch?v=4v7k8h983TI
- Nod repo: https://github.com/n8n-io/nod — Apache-2.0, from n8n
  Labs, launched Nov 10, 2026 as a research preview.
- Comparison: run Dec 2, 2026, by a comparison agent in the "Find
  YouTube video about agentic system" chat, at Tom's direction.
- Retrieved / re-checked: 2026-12-03. Repo figures below are the
  Dec 3 re-check; comparison judgements are Dec 2.

## 1. At a glance

|  | **Bot HQ** | **n8n Nod** |
|---|---|---|
| What it is | A team of Hermes agents you chat with, each with its own screen on one Orgo computer | One open-source personal agent with its own computer, not a team |
| Origin | Single person: Nick Vasilescu, co-founder of Orgo. Built in ~3 hours by Claude Fable 5.2 from one prompt | n8n Labs, the experimental team inside n8n. Launched Nov 10, 2026 as a research preview |
| Repo | https://github.com/nickvasilescu/bot-hq | https://github.com/n8n-io/nod |
| Maturity | Very early. Dec 3 re-check: 17 commits, 388 stars, 162 forks, **0 releases**, labelled experimental, created 2026-11-11 | Much more mature, still preview. Dec 3 re-check: 1,967 commits, 6,434 stars, 936 forks, 32 releases, created 2026-09-25 |
| License | MIT | Apache-2.0 |
| Price | Free app; you pay for Orgo, xAI, Composio, and your model subscriptions | Free app; you pay your model provider directly |

## 2. Key differences

**One vs many:** Bot HQ is team-first — up to 4 bots that can
message each other, each with its own memory and screen. Nod is
single-agent-first, one conversation across app / Telegram /
WhatsApp, no bot roster or delegation.

**Models:** Bot HQ's strongest card is reusing subscriptions you
already pay for — each bot is a Hermes agent running on Claude,
ChatGPT, Grok, etc. Nod takes a very broad range of API models —
OpenAI, Anthropic, Gemini, OpenRouter, local Ollama, or ChatGPT
Plus / Pro — but not a Claude Code / Codex / Grok CLI subscription
itself.

**Computer:** Bot HQ lives on one shared Orgo cloud computer,
always-on, one visible desktop screen per bot you can watch or take
over. Nod runs on your machine / server as one Node process plus
Docker containers — a Linux workspace sandbox, a Chromium browser
container, and Postgres — local-first, but it stops when your laptop
sleeps.

**Remote / voice:** Nod has Telegram and WhatsApp, no voice yet
(roadmap). Bot HQ is web on a public Orgo URL, and has real xAI
realtime voice today, plus iMessage was demoed in the video.

**Memory / schedules:** Nod's memory is more transparent — every
note visible, editable, with the message it came from — plus
scheduled briefs and page-watches that only speak up when something
changes. Bot HQ has per-bot Hermes memory, editable soul / memory
files, routines, and a Library.

**Safety — the biggest gap.** Nod is architected for it —
server-side trust check, Vault for passwords / cards so secrets
never reach the model, keys kept out of the sandbox, usage / cost
limits, and its own evals (98% tasks finished, 0 unsafe actions in
678 runs in its simulated tests; 93.2% memory recall on
LongMemEval-S, 0 of 216 false memories; WhisperBench attacks 0 of
216 — vendor numbers, GPT-6.1 Sol, Oct 2026, simulated accounts and
websites). Bot HQ gates Composio app actions, but browser / shell
actions aren't gated, and all bots share one computer and run as
root and can reach each other's files.

## 3. How Bot HQ actually does browser automation and isolation

Tom asked this directly on Dec 2, because the video's "own
computer" framing suggested containerisation. The corrected record,
from the Bot HQ README and Orgo's docs:

**The agents are not containerised.** All bots live on a single
Orgo Linux computer. The first bot is the Hermes agent already
running on that computer. Every other bot gets its own Hermes home
and gateway, started by the Bot HQ server (Node / Hono / SQLite).
Isolation is Hermes home + Orgo screen only — the README states
bots share one computer, run as root, and can reach each other's
files. The cap is 4 bots because Orgo allows 4 screens per computer.

**The browser is not a containerised browser.** It is a real Chrome
(`google-chrome-stable`) on the Orgo desktop, one per screen, with
a per-screen `--user-data-dir`.

**Browser automation does use CDP — corrected Dec 2.** The first
framing ("computer-use, not CDP") was wrong as a blanket statement,
and Tom's pushback corrected it. Hermes has two distinct systems:

- **Browser automation: CDP.** Hermes connects to Chrome / Brave
  via CDP; its `browser_exec` tool runs model-written Python
  against the browser over CDP, with a raw `browser_cdp` tool for
  direct CDP commands. It gets the accessibility tree and DOM.
- **Computer use: separate.** Accessibility tree + screenshot
  analysis (via cua-driver) for desktop apps — a strategy that can
  run over CDP as a transport, not a different transport.

Bot HQ's install uses `PRIMARY_CDP_URL=http://127.0.0.1:9333` for a
main agent with its own Chrome. A visible moving mouse pointer
proves nothing about the transport: CDP `Input.dispatchMouseEvent`,
Playwright / Puppeteer over CDP, a rendered overlay cursor, and
OS-level computer use all look the same to a watcher.

**By contrast, Nod does containerise:** one Node process plus
Docker containers for a Linux workspace sandbox, a separate
Chromium browser container, and Postgres. Its server (Pi runtime,
trust check, Vault, memory, schedules) is the policy layer — the
trust check, Vault, payments, and spending limits run in the server,
not in the prompt; app, web, and browser results reach the model
marked as data, not instructions; provider keys never enter the
workspace or the browser.

## 4. Orgo, Cua, and Bops — context that came out of the same thread

- **Orgo** is the infrastructure underneath Bot HQ (and Bops): cloud
  computers for AI agents — on-demand, isolated desktop VMs (Ubuntu
  24, Windows in private beta), full desktop / browser / terminal /
  persistent disk, computer-use API (screenshot / click / type /
  scroll / key / bash / Python as HTTP calls), Python / TS SDKs,
  CLI, MCP server, live VNC view, billed per second. By Organic
  Intelligence, Inc.; Nick Vasilescu is co-founder.
- **Orgo is not open source** — hosted, proprietary; source not
  published, no self-host documented. Some Orgo client SDKs / CLI
  are MIT, but that is client only. Projects built on Orgo are open
  separately: Bot HQ (MIT), Orgo Teammates (MIT), Bops (FSL-1.1).
- **Orgo is not built on Cua** (checked Dec 2): no public evidence
  of a dependency; Orgo's own Orgo-vs-Cua page (Nov 5, 2026) frames
  them as alternatives — Orgo hosts / rents the computer, Cua turns
  computers you already own into shared desktops — and suggests
  using both together.
- **Cua** (trycua/cua) is open-source infrastructure for
  computer-use agents (MIT core; Spaces FSL-1.1-MIT, cua-som
  AGPL-3.0) where the user brings their own computers, with gVisor
  container / VM isolation. For Yellowstone's feature-copy research,
  **Cua was identified as the more directly copyable of the two** —
  the open-source route to a per-lane isolated desktop plus
  background computer-use.
- **Bops** (OrgoAI/bops) is Nick Vasilescu's finished business-ops
  bot-team product on Orgo, fair-source under FSL-1.1-ALv2,
  OpenAI-only for now: a main bot (Boppy by default) runs the team
  and hands work to specialists (Penny for finance, Otto for
  outbound, Iris for the inbox, etc.).

## 5. Verdict, and what Yellowstone could borrow

**Want a team on subscriptions you already pay for? Bot HQ** —
with eyes open. It's the only one that's team-shaped, always-on,
with per-bot screens and voice. But treat it as a personal
experiment, not a trusted operator yet: experimental, 4-bot cap,
shared-root isolation flaw, ungated browser / shell, no releases,
Orgo as a dependency.

**Want one dependable, safer personal agent for daily errands?
Nod.** Far more mature and tested, local-first data, Telegram /
WhatsApp access, and a real safety model. Costs are: one agent not
a team, no voice yet, no always-on mode on a sleeping laptop, and
you pay API / ChatGPT rather than reusing a Claude Code or Grok
subscription.

Borrow candidates for Yellowstone (candidates, not decisions):

- From Bot HQ: a live per-lane screen you can watch or take over;
  editable soul / memory files per lane; per-lane model /
  subscription choice; routines + a Library of saved outputs.
- From Nod: a server-side trust check that gates app and website
  actions against the request and rules (policy in the server, not
  the prompt); a Vault so secrets never reach the model; memory
  notes that are visible, editable, and linked to the message they
  came from; scheduled briefs and page-watches that only speak up
  when something changes; containerised workspace + browser
  (or, per §4, Cua as the open-source route to the same thing);
  usage / cost limits per task.
- From neither, as-is: Bot HQ's shared-root, ungated browser /
  shell model is the anti-pattern — do not copy the isolation, only
  the interface.

## 6. What this does and does not support

- **Comparison, not a measurement.** No side-by-side benchmark was
  run; Nod's 98% / 0-unsafe-actions figures are its own simulated
  evals (226 errands, 3 runs each, GPT-6.1 Sol, Oct 2026), not an
  independent result. Bot HQ has no comparable eval published.
- **Maturity figures move fast.** Bot HQ went 387 → 388 stars and
  Nod 6,193 → 6,434 stars, 1,948 → 1,967 commits, 31 → 32 releases
  between the Dec 2 comparison and the Dec 3 re-check. Re-check
  before quoting any of them.
- **No action taken.** This note records the comparison and its
  candidates. No mode file, prompt, lane launch, or model pin was
  changed.

## 7. Sources

- Bot HQ video: https://www.youtube.com/watch?v=ceU0tS6sXbU
- Bot HQ repo: https://github.com/nickvasilescu/bot-hq
- Nod video: https://www.youtube.com/watch?v=4v7k8h983TI
- Nod repo: https://github.com/n8n-io/nod
- Nod docs: https://nod.n8n.io/
- Comparison agent, Dec 2, 2026, in the "Find YouTube video about
  agentic system" chat (chat_id 7d5759a1-0597-4ad1-a962-27cb3ba7e66a)
- Companion note: `openrig-vs-yellowstone-20261202.md`
