# Learning MCP: architecting servers for an agent-first world

A self-paced course on designing Model Context Protocol servers (spec `2026-07-28`) for code-mode harnesses such as pi. Open [the course contents](index.html) locally, or visit the [published course](https://eggmasonvalue.github.io/learning-mcp/) once GitHub Pages is enabled. The Q&A opens on GitHub.

## Publishing

The Pages workflow validates links and quiz data, then publishes only `index.html`, `lessons/`, `reference/`, and `assets/`. In repository settings, choose **Pages → Build and deployment → Source → GitHub Actions**, then push to `main` or run the **Publish course** workflow. The site does not require the spec submodule. Run the same offline checks locally with `python scripts/check_site.py`.

Files excluded from the site are still visible in the public GitHub repository.

## Setup

Clone with the spec source (a git submodule):

```bash
git clone --recurse-submodules <this-repo>
# or, in an existing clone:
git submodule update --init --depth 1
```

### Optional: project-local skills

The course was built with two third-party agent skills. They aren't bundled because they change upstream. Install them into this project if you want your agent to continue the course or reproduce it:

```bash
npx skills add mattpocock/skills --skill teach
npx skills add anthropics/skills --skill mcp-builder
```

Both install to `.agents/skills/` (project scope is the default; add `-a <agent>` to target a specific agent, e.g. `-a pi`). Both paths and `skills-lock.json` are gitignored.

- `teach` ([mattpocock/skills](https://github.com/mattpocock/skills), `skills/productivity/teach`) drives the guided-learning workflow: MISSION, RESOURCES, learning records, lessons.
- `mcp-builder` ([anthropics/skills](https://github.com/anthropics/skills), `skills/mcp-builder`) is an implementation playbook for building MCP servers. It isn't a course source; see `QUESTIONS.md` Q4 for why.

## Layout

| Path | Contents |
|---|---|
| `index.html` | Course contents and starting point |
| `lessons/` | The eight lessons |
| `reference/glossary.html` | Course vocabulary |
| `QUESTIONS.md` | Questions asked during the course, with answers |
| `MISSION.md`, `RESOURCES.md`, `NOTES.md`, `learning-records/` | Teaching state used by the `teach` skill |
| `source-materials/modelcontextprotocol/` | Spec submodule (local copy of the protocol docs and SEPs) |
