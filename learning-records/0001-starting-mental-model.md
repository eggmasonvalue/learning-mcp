# Starting mental model: "MCP is to the harness what a CLI is to the shell"

The learner's starting model (session 1): MCP is how you wrap functionality so a harness can run it as a tool, the same way you'd wrap it in a CLI to run it from bash. It's a good foundation (MCP as a product interface for agents) but incomplete for code-mode harnesses. There the consumer is a *program the model writes*, so a server behaves more like a typed library/OpenAPI surface (schemas, structured output, searchable descriptions) than a command a human types.

**Evidence**: Stated directly. Hasn't read the spec. Has used MCP only as an end user (Swiggy/Zomato connectors in Gemini). External connectors in their own harness have so far been CLI + skill.

**Implications**: Lesson 1 should upgrade the CLI analogy, not replace it: keep "product interface for agents", add "typed, composable, discoverable". Builds on harness expertise: they already force-activate pi's codemode tool and wrap it (`pi-setup/extensions/tool-descriptions.ts`), and run deferred codemode tools via pi-bitter-memory. Don't teach what code mode *is* from scratch; teach what it implies for server design.
