# Mission: Architecting MCP servers for an agent-first world

## Why
Every piece of software I build (or have agents build for me) should treat agents as first-class users, with the same capabilities as a human user or more. MCP is the product interface that makes that possible. I want enough deep, intuitive understanding of MCP to architect servers that code-mode harnesses like pi can discover, compose and trust, without needing to read or write the SDK code myself.

## Success looks like
- Given any app or system (an embedded device on my tailnet, an Android app, a website, a third-party service), I can design its MCP surface: which tools, how they're shaped and named, what they return, and how they're described so the harness can find them.
- I can predict how a given server design will behave in a code-mode harness with deferred loading (pi, OpenCode, Codex, Claude Code), and redesign it when it would compose poorly.
- I can decide between MCP, CLI and both for a given capability, and defend the choice.
- I can reason about where a server runs (same machine, across a tailnet, public remote) and what changes with each: transport, auth, state, scaling.
- I know which spec features are current (2026-07-28 and the extensions) and which are deprecated, so my designs don't build on dead ends.
- I can brief an agent precisely enough that it implements my server design correctly, without me reading the code.

## Constraints
- Conceptual and architectural only. No SDK tutorials and no hand-written server code.
- Grounded in the current spec (2026-07-28) and current harness practice (code mode, tool search, deferred loading). Older material only for "why it changed".
- Lessons draw examples from rotating domains (embedded, mobile, web, third-party APIs) and don't anchor on one project.

## Out of scope
- Building MCP clients or harnesses (the harness makers own that). The client side is covered only as far as needed to understand how servers get consumed.
- C programming, SDK APIs, framework specifics.
- Practitioner communities (learner opted out).
