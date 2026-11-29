# AgentPhone as a carrier for live operator coaching — feasibility

Checked 2026-11-19 against the installed skill (`~/.agents/skills/agentphone`, v0.7.0),
its `references/rest-api.md` and `references/mcp-tools.md`, and the published docs
(`docs.agentphone.ai/documentation/guides/calls.md`, `agents.md`, `sip-trunking.md`,
`llms.txt`).

Question: can an AI phone agent be coached live by an operator, in a channel only the
agent hears — text acceptable?

## Verdict

Text coaching: yes, and one variant works well today. Audio whispering: no, not on this
API.

There is no endpoint that pushes text into a live call. The entire call surface is
place / list / get / end / read transcript / stream transcript / read recording — every
one of them either creates a call or reads one. `GET /calls/{id}/transcript/stream` is
SSE out only; nothing accepts an inbound instruction.

What does exist is three ways to get an operator's text in front of the agent, and they
differ in *who decides the timing*:

| Mechanism | Timing | Who is the brain | Notes |
|---|---|---|---|
| `voiceMode: "webhook"` | your server replies to each caller turn | your code | Operator guidance folded into the next spoken reply. Deterministic; closest to the idea. |
| `voiceMode: "hosted"` + `customTools` | the agent's own tool call | built-in LLM | Coaching as a fetched resource. Agent-initiated, so timing is approximate. |
| `voiceMode: "hosted"` + `enableMessaging` | inbound SMS read mid-call | built-in LLM | Operator texts the agent's own number. Agent-initiated read; needs testing. |

## 1. Webhook mode — the workable path

`voiceMode: "webhook"` (the platform default) POSTs each transcribed caller utterance to
your endpoint as an `agent.message` / `channel: "voice"` event carrying `recentHistory`,
and **your response body is what the agent says next**. Streaming NDJSON means TTS starts
on the first chunk.

That makes coaching a prompt-composition problem rather than a telephony problem: the
operator writes guidance to a scratchpad, your handler reads the scratchpad when it
composes the turn, and the guidance shapes the words without being among them. The
caller hears one voice and never hears the coaching, because the coaching is never sent
to TTS.

Cost: you own the conversation logic. The built-in LLM is not used, so every turn's
latency, hallucination and tool-error handling is yours — including the documented
30-second webhook timeout (5–120s configurable) where a slow handler means the caller
hears silence. The docs' advice is to emit an interim chunk immediately and do the work
behind it.

Resolution is turn-granularity: guidance written mid-sentence lands on the next turn, not
into the current one. For an operator correcting a fact or redirecting the conversation
that is the right granularity; for "stop talking now" it is not — that is
`POST /v1/calls/{id}/end`, which kills the call rather than the sentence.

## 2. Hosted mode + custom tools — coaching by polling

A hosted agent can carry up to 20 `customTools` (name, description, an https URL,
GET/POST). The agent calls them mid-call and speaks from the result, with `executionMessage`
for the wait. A `read_coach` tool is a legitimate design: operator writes, agent fetches.

Two hard limits. The agent chooses when to call, so guidance arrives on the agent's
schedule; and a tool result is ordinary speech input unless the system prompt explicitly
tells the agent the result is private guidance it must not voice. Nothing in the API
enforces that separation — it is a prompt-level convention, which is exactly the kind of
thing that leaks on a long call.

## 3. Hosted mode + `enableMessaging` — worth one test

`enableMessaging` (default `true`) means a hosted agent "can send/read texts mid-call".
If an inbound SMS genuinely reaches the live conversation, then an operator texting the
agent's own number is a text whisper on the cheapest possible channel — no server, no
tool, no prompt convention, and the caller cannot hear an SMS.

Whether the read is prompt-driven (agent decides to check) or platform-driven (inbound
text is injected into live context) is not stated in the skill or the docs. That single
question decides whether this is a real coaching channel or just an agent that could ask
for one. It is resolvable with one live call.

## What is missing

- **No audio side channel.** "Operator speaks, only the agent hears" needs media the
  platform does not expose. The escape hatch named in the docs is SIP trunking — route
  the call to your own voice platform — but that is route-the-call-away, not a supervisor
  leg on an AgentPhone-hosted call, and it is out of the agent-facing reference.
- **A same-room audio whisper is actively fought by the platform.** `denoisingMode`
  includes `noise-and-background-speech-cancellation`, and `interruptionSensitivity`
  (default 0.8) treats a human voice on the input path as a barge-in that stops the agent
  mid-sentence. Both defaults assume the only voice in the room is the caller's.
- **No recordable/consent story for coaching text.** `disableRecording` handles the
  caller side; a coaching channel that ever becomes audio reopens the two-party-consent
  question the field exists to answer.

## Cheapest experiments, in order

1. One hosted call with `enableMessaging` on; text the agent's number mid-call and see
   whether the live conversation picks it up unprompted.
2. One webhook call whose handler reads a scratchpad file the operator edits by hand —
   proves the composition path and measures real turn latency.
3. Only if a true audio whisper is required: price and scope a SIP route, and treat it as
   a different project.

## Billing note

Nothing here is a new billable surface beyond voice minutes; number lookup ($0.009) and
verify ($0.05) are unrelated. Outbound calls need a payment method on file — a fresh
account returns `402` until funds are added.
