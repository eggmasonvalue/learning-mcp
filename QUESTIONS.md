# Questions & Answers

Questions you've asked during the course (paraphrased and lightly edited) with full answers. Grouped by the lesson that prompted them; newest at the bottom of each group. Claims cite sources opened during the session; spec revision is `2026-07-28` unless stated.

---

## Lesson 1 · Your reader is a program

### Q1. Can't you chain CLI commands in bash just as well? Is the difference that you don't know the output types beforehand? Why isn't `--help` enough?

You can chain them, and models do it well: pipes, loops, `jq`, `xargs`. Pi's team credits exactly this "wiring stuff together with efficient bashisms" for why CLIs work so well for agents ([Earendil](https://earendil.com/posts/you-said-no-mcp/)). The lesson originally overstated this, saying a CLI is used "one command at a time". That line has been corrected.

Composition is equal. The difference is in these places:

| | CLI + bash | MCP in code mode |
|---|---|---|
| What flows between steps | Text streams. The model guesses the shape, then parses with grep/awk/jq | Typed values. The shape is published in advance (`outputSchema`) |
| How the shape is documented | `--help` prose, written for humans, no standard format | JSON Schema the harness can validate and search |
| Where it runs | A shell: broad attack surface, must be on the same machine or reached via ssh | A sandbox in the harness; the server can be local or remote |
| Auth, remote access, multiple users | Your problem to solve | Part of the protocol (OAuth over Streamable HTTP) |

So yes, "you don't know the types beforehand" is part of it. `--help` gets you most of the way, which is why CLI + skill has worked for you. What's missing is what a *product interface* wants: the output shape is a contract rather than prose, the harness can discover the tool without executing anything (search over names and descriptions), and remote auth comes as standard. A CLI with a `--json` flag narrows the gap a lot, and the two approaches are converging. Cloudflare compares them directly: CLIs give progressive disclosure but need a shell, "a much broader attack surface than a sandboxed isolate" ([Cloudflare](https://blog.cloudflare.com/code-mode-mcp/)).

**Covered in depth:** the "MCP vs CLI vs both" lesson (planned #5).

### Q2. Resources and prompts: does a harness like pi load them before turn 0, like skill frontmatter (or like older harnesses load all MCP tools)? Where is a resource or prompt stored, and how is it loaded?

**Where they live:** on the server. They don't need to exist as files.

- A **resource** is anything addressable by a URI: `file:///…`, `git://…`, or a custom scheme like `bench://captures/0193`. The server produces its contents on demand when it receives `resources/read`. *Resource templates* (`resources/templates/list`) describe whole families of URIs, e.g. `file:///{path}`, without listing every item ([spec: resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources)).
- A **prompt** is a server-defined template. On `prompts/get` the server fills in the arguments and returns ready-made chat messages (role + content), which can embed resources ([spec: prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts)).

**When they load:** the protocol only defines *list* and *fetch*: `resources/list` → `resources/read`, `prompts/list` → `prompts/get`. Whether anything is preloaded, shown in a picker, or offered to the model is the host's choice. The spec explicitly does not mandate an interaction model. "Loaded at turn 0 like skill frontmatter" is therefore something an individual harness may or may not do.

**What pi does** ([pi docs: MCP Servers](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/mcp.md)):

- **Resources:** nothing is preloaded. Pi adds generic tools (`list_mcp_resources`, `list_mcp_resource_templates`, `read_mcp_resource`) so the model can fetch resources on its own initiative. Text arrives as text, images as images, other binaries are saved to a temp file and the model gets the path. A `resource_link` in a tool result points at `read_mcp_resource` and the server. MCP Apps resources (`ui://`) are skipped because pi doesn't render them.
- **Prompts:** the doc doesn't mention them, so support is unverified. Elicitation and sampling are explicitly unsupported (tool calls that request them fail).

**Correction this caused:** Lesson 1 had said agents don't reach for resources on their own. That's host-dependent, and pi is a counterexample, so the lesson was updated. The design rule still holds: **put capabilities in tools, and use resources for large or addressable data that tools point at.** You can't assume every host surfaces resources the way pi does.

**Why this matters for the logic-analyser example:** `logic_capture` returns a small handle (`capture_id`) plus a resource link. The big capture is fetched only if a script actually asks for it, so it doesn't flood context and doesn't depend on a file path that only exists on the server's disk.

**Covered in depth:** Lessons 3–4 (results; state and handles; resource link vs embedded resource vs handle). Prompts get a short section: in agent-first design they're for humans steering agents.

---

## Lesson 2 · How many tools?

### Q3. The tool names are all flat, C-style (`story_publish`, `chapter_get`). Are there no nested namespaces?

**In the protocol: no.** A server's tools are one flat list. Each tool has a `name` unique *within that server*, and nothing in `tools/list` expresses a parent/child relationship ([spec: tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)).

What the spec does allow is **dots** in names: allowed characters are `A-Z a-z 0-9 _ - .`, and `admin.tools.list` is one of its own examples. The dots are just characters. The protocol attaches no meaning to them; `admin.tools.list` is a single opaque string, not "tool `list` in group `tools` in group `admin`".

Some history: [SEP-986](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/seps/986-specify-format-for-tool-names.md) (local: `source-materials/modelcontextprotocol/seps/986-…`) explicitly motivated the character set as allowing "hierarchical and namespaced tool names (e.g., using / and .)". The SEP listed `/` and a 64-char limit. The current spec text lists 128 chars and no `/`. So hierarchy-by-convention was intended, but it was never made structural.

**The one real namespace level is the server.** Every host needs to tell `search` on server A from `search` on server B, so hosts prefix tool names with a server identifier. The spec says clients SHOULD disambiguate this way, and that `serverInfo.name` must not be relied on for it.

**What pi does to your names** ([pi docs: MCP](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/mcp.md), [pi docs: codemode](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/codemode.md)):

- Tools become `mcp__<server>__<tool>`, with **every character other than letters, digits and `_` replaced by `_`**. Your `admin.tools.list` arrives as `mcp__site__admin_tools_list`, and in a script as `tools.mcp__site__admin_tools_list(...)`. The dots are flattened away.
- If two names collide after flattening (`story.get` and `story_get`), both get a hash suffix, which is ugly and unstable. Never ship names that differ only in punctuation.
- The server *is* a namespace in pi's codemode: it's listed as one line in the system prompt, and `api("site")` / `describeNamespace("mcp__site")` operate on it. Pi is lenient about spelling (`tools.MCP.Site.Story_get`-style variants resolve when there's exactly one match), but that's forgiveness, not hierarchy.

So in pi you get exactly **two levels: server → tool.**

**Design implications:**

1. **Group with a consistent prefix inside the flat list:** `stories_search`, `story_get`, `chapter_get`, `chapter_update`. Prefixes help BM25 search, keep `api()` listings readable when sorted, and survive any host's sanitising. Anthropic found the choice between prefix-based (`asana_projects_search`) and suffix-based naming has "non-trivial effects" on evals, varying by model ([Anthropic, Writing effective tools](https://www.anthropic.com/engineering/writing-tools-for-agents)). Pick one scheme and apply it everywhere.
2. **Don't encode meaning in dots.** Spec-valid, but pi flattens them to `_`, and other hosts may do something else.
3. **If you genuinely need a deeper level, split the server.** A second server gets its own namespace, its own one-line description in the system prompt, and its own `api()` listing (which also keeps each under pi's ~6,000-char signature threshold from Lesson 2). The cost is another endpoint or process, and possibly another auth flow. Whether "one server per product area" beats "one big server" is a deployment-architecture question for the deployment lesson.

Not unimportant, by the way. Names are half of the *found* moment from Lesson 1.

---

## Lesson 3 · Results a script can use

### Q4. Why were the course's sources questionable? (The "UUIDs improve precision" claim, leaning on a 2025 blog post, and never opening the `mcp-builder` skill in the workspace.)

All three challenges are one point: the sources were picked and weighted badly. Here's what changed.

**1. The UUID claim (removed).** What the source said: Anthropic's Sep 2025 post claims that replacing alphanumeric UUIDs with semantic names "or even a 0-indexed ID scheme" improved Claude's precision "in retrieval tasks by reducing hallucinations". It gives no numbers, no task definitions, no model versions, and no eval details. "Precision" there most plausibly means "picked the right item / didn't invent an id", measured on internal tasks with 2025 models.

It doesn't hold up. It's unverifiable (an internal result with no numbers). It's the wrong regime: the failure it describes is a model retyping a 36-character string between direct calls, while in code mode ids travel `variable → argument` and nothing is retyped. And it's dated: copying fidelity is a model weakness that scale erodes. The real rule, from mechanism: return a **stable id** for programs plus a **label** for the readable final answer. The id's format doesn't matter; its stability does. The lesson's example id is now deliberately opaque (`p_8f3k2`).

**2. The 2025 blog post (demoted to history).** Every design rule in Lessons 2–3 that rested on it now stands on the spec, pi's documented behaviour, or code-mode data flow. It survives only in Lesson 2 as history: why consolidation made sense under direct calling.

**3. The `mcp-builder` skill (looked at, given little weight).** It's a playbook for a coding agent wrapping an existing API in an MCP server: SDK setup, schemas, transports, an eval script. It isn't Claude Code–specific (the server it produces is standard MCP), apart from cosmetic tool names. But its eval script tests servers with a direct-calling loop on `claude-3-7-sonnet-20250219`, so its defaults (Markdown output by default, `outputSchema` only sometimes) are tuned for a model reading results, not a script. It adds little to an architecture course, and it isn't a course source. Lesson 3 does keep one point that stands on its own mechanism: meet size caps by returning fewer whole items, never by cutting text mid-item, so the cursor stays correct.

**The general takeaway:** when judging any MCP guidance, ask *which consumer did it assume, and what was measured on which models?* Advice is only as good as the harness it was tested against.

---

## Lesson 5 · MCP vs CLI vs both

### Q7. People say the best way to ship for agents is "an OpenAPI spec that's an MCP server and a CLI as well". What is an OpenAPI spec, and how much do I need to know about it?

**What it is:** a machine-readable description of an **HTTP API**, written as one YAML or JSON file. For each endpoint (a path plus a method, e.g. `GET /parcels/{id}`) it records an `operationId` (a function-like name), a `summary`/`description`, the parameters, the request body and the response bodies as JSON Schema, and the auth scheme. Think of it as a header file for a web service: the declarations, not the implementation. Tools generate client libraries, docs sites, mock servers, and now MCP servers and CLIs from it.

**Why people pair it with MCP and a CLI:** it's a *single source of truth* that already contains most of what an MCP tool needs. Generators map it almost mechanically: `operationId` → tool name, parameters + body → `inputSchema`, the 2xx response schema → `outputSchema`, error responses → tool errors ([TrueFoundry, OpenAPI → MCP conversion](https://www.truefoundry.com/blog/openapi-to-mcp-server-conversion), May 2026, updated Oct 2026). The same file can drive a CLI (one subcommand per operation). Cloudflare's server-side code mode literally hands the agent its OpenAPI spec as an object to search with code ([Cloudflare](https://blog.cloudflare.com/code-mode-mcp/)). And pi's team describes good MCP as "much closer to OpenAPI with intelligent tool discovery" ([Earendil](https://earendil.com/posts/you-said-no-mcp/)), meaning typed, documented operations returning structured data.

**How much you need, as an architect:** concept level only. You never need to write one by hand; an agent does that. What you need to know:

1. **It only exists if your product has an HTTP API.** Your parcel-tracker backend or story-site CMS might. A debug-probe station, a local log analyser or an on-device Android feature might not. There, the OpenAPI → MCP + CLI route doesn't apply, and the source of truth is a typed core library instead (Lesson 5).
2. **The idea underneath is what matters:** *define operations once, in a typed schema, and derive every surface from it.* OpenAPI is one possible format for that definition. The MCP tool definitions themselves, or a typed function library, are others.
3. **Generated is a draft, not a design.** One endpoint becomes one tool, which gives you Lesson 2's atomic (B) surface at best. It doesn't add your correctness boundary (workflow tools for ordered or dangerous sequences), it copies `summary` text written for human developers rather than facts for a model (Lesson 3), and it loses things like pagination semantics, file uploads, streaming, annotations, handles and MRTR (TrueFoundry lists these as the lossy cases). Treat the generator output as a starting point and apply Lessons 2–4 on top.

**Where it fits:** Lesson 5 covers it in one section, "One core, several adapters". Lesson 8 (briefing an agent) touches it again, because "generate from our OpenAPI spec, then apply this design" is a sensible brief when an HTTP API already exists.
