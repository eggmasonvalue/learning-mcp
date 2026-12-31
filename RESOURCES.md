# MCP Resources

## Knowledge

### Primary: the specification (local copy in `source-materials/modelcontextprotocol`)
- [MCP Specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28): local copy at `source-materials/modelcontextprotocol/docs/specification/2026-07-28/`
  The authoritative protocol definition. Use for: any claim about what the protocol does or requires.
  - `architecture/index.mdx`: host/client/server roles, design principles, capability negotiation.
  - `server/index.mdx`: the three primitives and who controls each (prompts = user, resources = application, tools = model).
  - `server/tools.mdx`: tool definition anatomy, structured content, outputSchema, stateful handles, two kinds of error.
  - `basic/patterns/mrtr.mdx`: Multi Round-Trip Requests (how a server asks for input when the protocol is stateless).
  - `changelog.mdx`: what changed vs 2025-11-25. Use for: "why is the old advice wrong now?"
  - `deprecated.mdx`: registry of deprecated features (Roots, Sampling, Logging, HTTP+SSE, DCR).
- [Blog: The 2026-07-28 Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/), by the lead maintainers
  Readable summary of the stateless core, MRTR, header routing, cacheable lists, extensions, auth hardening. Use for: overview before going into the spec.

### Code mode and tool discovery (the consumption side)
- [Anomaly: Code Mode](https://anoma.ly/notes/codemode/) (OpenCode team)
  Code mode as OpenCode's primary tool interface: one `execute` tool, built-in `search`, lazy-loaded catalog, pinning, BM25 search over namespaces, durability, automations triggered by MCP events. Use for: how a modern harness actually consumes your server.
- [Earendil: "You Said No MCP!"](https://earendil.com/posts/you-said-no-mcp/) (pi team)
  Why pi adopted MCP after code mode. Key claim: MCP should be "much closer to OpenAPI with intelligent tool discovery"; tools should return structured data and be discoverable by their docs. Use for: what a pi-friendly server looks like.
- [Cloudflare: Code Mode, an entire API in 1,000 tokens](https://blog.cloudflare.com/code-mode-mcp/)
  Server-side code mode: just two tools (`search`, `execute`) over 2,500 endpoints. Compares client-side code mode, CLIs and tool search. Use for: the "few generic tools" end of the design spectrum.
- [Anthropic: Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)
  Tools presented as a code API: progressive disclosure, filtering in the sandbox, privacy-preserving data flow, state and skills. Use for: why intermediate results should stay out of context.

- [Pi docs: MCP Servers](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/mcp.md) (pi repo, `packages/coding-agent/docs/mcp.md`)
  How the learner's own harness consumes servers: exposure modes (`codemode` default, `deferred`, `direct`, `hidden`), `mcp__<server>__<tool>` naming, server `description` drives tool-search ranking, scripts receive full `CallToolResult` incl. `structuredContent`, resources via generic `list_mcp_resources`/`read_mcp_resource` tools, prompts not mentioned in the doc (unverified whether supported), elicitation/sampling explicitly unsupported (tool calls asking for them fail). Use for: grounding every "how will pi see this?" claim.

- [Pi docs: Codemode](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/codemode.md)
  QuickJS sandbox (no fs/network/timers, 256 MB), `tools.*` calls resolve to full `CallToolResult`, `api()` returns TS signatures (names only above ~6,000 chars), BM25 `searchTools`, `store/load` for small cross-script state. Use for: how a pi script reads and composes a server.
- [Anthropic: Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) (Sep 2025) — **historical only**
  Written for direct-calling harnesses and models of that generation. Its empirical claims come from internal evals with almost no published numbers or model names (e.g. the "UUIDs → meaningful names significantly improves precision" claim). Don't cite it as authority for design rules. Use only to show which assumptions code mode removed (Lesson 2's consolidation history).

### Extensions (SEPs, all Final; local copies in `source-materials/modelcontextprotocol/seps/`)
- [SEP-2133 Extensions framework](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/2133-extensions.md): identifiers, official vs experimental, lifecycle.
- [SEP-2663 Tasks](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/2663-tasks-extension.md): `resultType: "task"`, `tasks/get|update|cancel`, server-directed.
- [SEP-3415 Events](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/3415-events-extension.md) (Oct 2026): typed event subscriptions, poll/push/webhook, cursors. Most relevant to agent-first products.
- [SEP-1865 MCP Apps](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/1865-mcp-apps-interactive-user-interfaces-for-mcp.md): `ui://` HTML in sandboxed iframes.
- [SEP-2640 Skills](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/2640-skills-extension.md): Agent Skills as `skill://` resources.
- [SEP-2127 Server Cards](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/2127-mcp-server-cards.md): pre-connection discovery for remote servers.

### Deployment
- Spec `basic/transports/*.mdx`, `basic/authorization/index.mdx`, `server/utilities/caching.mdx` (local). Use for: Lesson 6 claims.
- [Tailscale Serve docs](https://tailscale.com/docs/features/tailscale-serve): identity headers (`Tailscale-User-Login`), spoof stripping. Use for: tailnet identity without OAuth.

### OpenAPI → MCP
- [TrueFoundry: Converting OpenAPI specs into MCP servers](https://www.truefoundry.com/blog/openapi-to-mcp-server-conversion) (Oct 2026, vendor blog): mapping rules (operationId → name, 2xx → outputSchema) and lossy cases (pagination, multipart, streaming, webhooks). Use for: Q7 / Lesson 5 only; vendor-flavoured.

## Wisdom (Communities)
- Learner opted out of practitioner communities. Do not propose them.

## Gaps
- Authoritative tool-design guidance written for code-mode consumers (most published guidance assumes tools get dumped into context).
- Pi support status for Tasks / Events / Skills extensions (pi docs silent as of 2026-12; treated as unsupported).
