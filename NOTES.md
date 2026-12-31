# Teaching Notes

## Learner profile (stated, session 1 — 2026-12-30)
- Embedded C developer by day; writes Python automation.
- Builds personal software through agents *without reading the code*, including in unfamiliar domains (Android apps, story-telling websites).
- Develops and customises agent harnesses.
- Strongly "bitter lesson pilled": future software should be composable and agent-first; agents should be first-class citizens with capabilities equal to or exceeding humans. MCP (or CLI) as the *product interface*, alongside or instead of GUI.

## Preferences
- **Calibration: lean somewhat further than consensus toward bitter-lesson design (directional, not absolute).** Models improve fast, and pre-2026 guidance mostly compensates for weak models. Don't teach anything that weighs a capable model down. Test every rule: *does it enforce a real invariant or supply a fact the model can't know (keep, ages well), or does it compensate for model weakness (cut, decays)?* Prefer primitives + facts over coaching, scaffolding, and accommodating legacy hosts. The server still owns correctness, so it isn't bare search/execute. Treat anything from 2025 or earlier as suspect by default. The learner explicitly doesn't want this recorded in QUESTIONS.md.
- **No appeals to vendor authority, especially dated guidance.** (Learner was rightly angry at L3 citing Anthropic's 2025 "UUIDs significantly improve precision" claim.) Justify every design rule from mechanisms: the spec, how current harnesses (pi, OpenCode) actually behave, data flow in code mode. If an empirical claim is used, state its date, the models it was measured on, and what was actually measured, or drop it. Treat 2025-era guidance as history. Be extra suspicious of Anthropic sources, since I'm prone to over-indexing on them.
- **Pointing at a source isn't endorsing it.** When the learner points at something (e.g. `.agents/skills/mcp-builder`), look at it and weigh it purely on merit. It may deserve no weight at all. (mcp-builder was judged low value for architecture: direct-calling, Markdown-default, and not in RESOURCES.) Weigh every source by mechanism, recency and measured consumer, never by author.
- **Group related follow-up questions into ONE QUESTIONS.md entry.** Consecutive questions on the same point get merged (e.g. Q4 covers all the source-quality challenges). Don't bloat the file.
- **Q&A goes to `QUESTIONS.md`, not chat.** When the learner asks a question, paraphrase it, write the full answer (with citations) into `QUESTIONS.md` under the heading for the relevant lesson, and reply in chat with only a short pointer. Lessons are not append-only: fix them in place when a question exposes an error, and note the correction in the answer.
- NOT interested in SDK usage or writing server code. NOT a C tutorial.
- Wants a deep, intuitive, conceptual understanding of MCP in order to **architect** MCP servers.
- Wants current (post-training-cutoff) material: code mode, deferred tool loading / tool search, latest spec revisions. Never rely on parametric knowledge — search and cite.

## Answers to intake questions (session 1)
- No single anchor project: rotate example domains (embedded/tailnet devices, Android apps, websites, third-party wrappers) so scope doesn't narrow.
- Server side only. Harness makers own the client; learner uses pi (daily driver), is evaluating pi roam, and uses Antigravity CLI without MCP (no codemode/deferred loading there).
- Pi customisations: `D:\Misc2\06_backups\pi-stuff\pi-setup` (read access granted). Relevant: forces pi's codemode tool active and adds a required `description` field (`extensions/tool-descriptions.ts`); `pi-bitter-memory` exposes `deferred` codemode tools (`sessions` namespace). So the learner already understands codemode from the harness side.
- Wants MCP vs CLI trade-offs covered explicitly.
- Deployment: same machine and tailnet multi-machine are the immediate cases. Remote/public at a conceptual depth ("know how to do it"), not doordash-scale ops. Teacher decides the depth.
- Format: HTML lessons with design exercises are fine. NO communities.
- Git: the repo was reset fresh (old history was a "wrong lens" false start). Never look at or reference prior history or the mcp-for-beginners material.

## Open threads raised by learner (session 1, after Lesson 1)
- (Both now recorded as Q1/Q2 in `QUESTIONS.md`.) "Why can't bash chain CLIs? Isn't --help enough?" Answered (composition is equal; difference is typed values vs text streams, schema vs prose, sandbox vs shell, auth/remote). Full treatment = MCP vs CLI lesson. Learner pushes on overclaims: keep claims precise.
- "When/how do resources and prompts load? Where do they live?" Answered in chat from spec + pi docs. Lesson 1 line about CLI and resources table row were corrected after this question.

## Lesson log
- L1 (0001): reader is a program; 3 primitives; 4 moments. Bench exercise still unanswered.
- Learner does the exercises on their own without pasting them. Don't nag for submissions. Offer critique only if they share.
- L2 (0002): granularity. Rule "server owns correctness, script owns composition"; A/B/C surfaces; pi api() ~6k-char threshold; server-side search/execute downsides in code-mode hosts (code-in-code, blind permission gates, duplicate discovery). Story-site exercise done on paper. Contains spaced warm-up from L1, so continue that pattern.
- L3 (0003): single-tool contract as pi reads it (BM25 / first sentence / 120-char param notes / 2-level outputs); output principles; error channels + pi asymmetry (isError resolves, protocol errors throw); "an error must never look like a success"; annotations are hints. Domain: Android parcel tracker. Flagged as design judgement (not spec): keep error details in content and leave structuredContent out on isError. Next: L4 state (handles, cursors, MRTR).
- L4 (0004): stateless protocol ≠ stateless server; 3 carriers (handle / cursor / requestState); handle concerns (auth=name not capability, opacity, lifetime, expiry) + leases for physical resources; ambient-state anti-pattern; cursors encode their filter; MRTR flow + requestState security; pi has no elicitation, so "model is the default asker", and elicitation only when the answer must come from a human (consent/secrets, URL mode); idempotency keys for lost responses. Domain: tailnet debug-probe/flashing station. Next: L5 MCP vs CLI vs both.
- 2026-12-31: learner had a month-end token crunch and asked for L5–L8 written back to back; will do them later and come back with questions. Q7 (OpenAPI) answered in QUESTIONS.md under L5.
- L5 (0005): composition isn't the differentiator; boundary rule (machine/trust/typing); one core + adapters; CLI↔MCP parity table; OpenAPI as one possible source of truth; skills vs descriptions. Exercise: notes vault.
- L6 (0006): transport = binding; stdio vs Streamable HTTP; 3 settings (same machine → stdio or local HTTP for exclusive devices; tailnet → reachability + Serve identity headers; public → OAuth resource server, scopes, audience-bound tokens); scaling = where state lives; Mcp-Name routing; ttlMs/cacheScope; split servers by boundary. Exercise: parcel tracker ×3.
- L7 (0007): extensions framework; every extension needs a core fallback; Tasks / Events / Apps / Skills / Server Cards (all Final SEPs); pi supports none of Tasks/Events/Apps/Skills per its docs. Exercise: overnight regression.
- L8 (0008): brief = design artefact; 10 sections; default-override table (evidence-based only); contract checks + agent evals in the consumer you designed for; re-run on model change (failures that vanish = model limitation). Capstone with no model answer.
- Core course complete. Next interactions: answer questions into QUESTIONS.md, review exercise answers or capstone briefs if shared, and fix lessons in place when questions expose errors.

## Context the learner pointed to
- Code mode is a hot area (Cloudflare, pi.dev, Claude Code, Codex, OpenCode). Reference: https://anoma.ly/notes/codemode/

## Working notes
- Latest spec as of today: 2026-07-28 (stateless core, no initialize/sessions, MRTR, Mcp-Method/Mcp-Name headers, cacheable lists, extensions framework incl. Tasks + MCP Apps; Roots/Sampling/Logging deprecated). Source: https://blog.modelcontextprotocol.io/posts/2026-07-28/
- Spec is vendored as a shallow submodule at `source-materials/modelcontextprotocol` (fresh repo, re-added 2026-12-30).
- Planned arc (adjust to evidence): 1) MCP as product interface, the 3 primitives and who controls them → 2) tool-surface design for code mode (granularity: atomic vs `search`/`execute`) → 3) results: structuredContent/outputSchema, errors the model can recover from → 4) state without sessions (handles), MRTR → 5) MCP vs CLI vs both → 6) deployment: stdio vs Streamable HTTP, tailnet, auth basics → 7) extensions (Tasks, MCP Apps) → 8) briefing an agent to implement a server design.
