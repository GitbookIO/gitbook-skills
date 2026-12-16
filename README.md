<p align="center">
  <img src="assets/gitbook_icon_dark.svg" alt="GitBook" width="48" />
</p>

<h1 align="center">GitBook Skills</h1>

<p align="center">A collection of skills for AI coding agents following the <a href="https://agentskills.io">Agent Skills</a> format. Available as a plugin for Claude Code, Cursor, OpenAI Codex, and Grok.</p>

## Install

```
npx skills add GitbookIO/gitbook-skills
```

Then select the ones you wish to install.

Running non-interactively (e.g. an AI agent installing on your behalf)? Use the `-y` flags to skip the interactive picker and install all skills — without them the installer hangs waiting for input:

```
npx -y skills add GitbookIO/gitbook-skills -y
```

### Claude Code plugin

In Claude Code 2.1.275 or later, install the plugin in one step. It adds the skills and the GitBook MCP server:

```
/plugin install gitbook --marketplace GitbookIO/gitbook-skills
```

## Available Skills

| Skill | Description |
|-------|-------------|
| [`write-docs`](skills/write-docs) | Author and edit GitBook-flavored Markdown pages |
| [`configure-site`](skills/configure-site) | Create and configure GitBook sites end-to-end via the GitBook MCP or REST API |
| [`write-openapi`](skills/write-openapi) | Author and publish OpenAPI reference docs in GitBook |
| [`cr-create`](skills/cr-create) | Drive a GitBook docs review flow via the GitBook MCP — create a change request, push content, request review, fix comments |
| [`cr-review`](skills/cr-review) | Review GitBook change requests via the GitBook MCP — discover CRs, summarize changes, comment, approve or request changes |
| [`build-integration`](skills/build-integration) | Build, develop, and publish GitBook integrations — custom blocks, ContentKit UI, events, OAuth |
| [`document-code-change`](skills/document-code-change) | Automatically document a change in your product's code. Point it at a ticket, pull request, or notes, and it finds every other page that has to change with it, proposes the edits in your style guide, and opens one change request or pull request |
| [`check-ai-readiness`](skills/check-ai-readiness) | Check or fix GitBook docs so AI assistants and agents can find, read, and quote them — site checks on a published site (llms.txt, Markdown output, status codes, MCP, ask), page checks on source Markdown, and an answerability test |

## Example prompts

Once installed, just ask your agent in natural language. Here are a few things you can build:

<details>
<summary><strong>Spin up a new documentation site from scratch</strong></summary>

<br />

```
Create a new GitBook site for my product. Design the structure with a "Getting Started" section, a "Guides" section, and an "API Reference" section, scaffold the Git repo in monorepo layout, create the site and spaces via the API, and give me the Git Sync steps.
```

Uses [`configure-site`](skills/configure-site) to design the structure, create the site/sections/spaces via the GitBook MCP or REST API, and hand off the one manual Git Sync step.

</details>

<details>
<summary><strong>Write and format your first pages</strong></summary>

<br />

```
Write a "Getting Started" page for my docs with a quickstart stepper, a hint block calling out the prerequisites, and tabs showing install commands for npm, yarn, and pnpm.
```

Uses [`write-docs`](skills/write-docs) to author GitBook-flavored Markdown with blocks like steppers, hints, and tabs — no GitBook UI required.

</details>

<details>
<summary><strong>Add an interactive API reference</strong></summary>

<br />

```
Add an OpenAPI reference section to my site from this spec URL, wire up the interactive "Test it" runner, and add icons and code samples to the main operations.
```

Uses [`write-openapi`](skills/write-openapi) to generate API reference pages, configure the "Test it" runner, and customize operations with GitBook `x-*` extensions.

</details>

<details>
<summary><strong>Find everything a change affects, then update it</strong></summary>

<br />

```
Write the docs for ENG-482 (or: for the change described below). Update the obvious pages, then check the rest of the site for anything else this change makes out of date, and open one draft for review.
```

Uses [`document-code-change`](skills/document-code-change) to read the ticket or pasted context, sweep every page, reusable block, variable, and screenshot for what the change affects, draft a single pull request or change request, and file follow-up tickets for the rest.

</details>

<details>
<summary><strong>Check whether your docs are ready for AI agents</strong></summary>

<br />

```
Is our docs site AI-ready? It's published at https://docs.example.com and the source is in docs/. Run the site and page checks, test a few questions through the site, and tell me the ten pages that most need work.
```

Uses [`check-ai-readiness`](skills/check-ai-readiness) to request the surfaces agents use (`llms.txt`, Markdown pages, the MCP server, ask), script the page checks on the source, and report fails in order of impact, with which ones are yours to fix and which are the platform's.

</details>

<details>
<summary><strong>Update the docs after you merge a pull request</strong></summary>

<br />

```
I merged PR #812. Read the PR description and the diff, update any docs this change makes out of date, and open one GitBook change request for review. Do not merge it.
```

Uses [`document-code-change`](skills/document-code-change) to read the merged pull request (description and diff) and the existing docs site, skip it when nothing is user-facing, and open one change request through the GitBook MCP server. That change request can update existing pages, add a section or page for something the site does not document yet, and add a changelog entry when the site needs one. It falls back to a docs pull request when the docs live in the same repository as the code, or when you do not want a change request. `write-docs` covers page syntax, `cr-create` covers the change request, and `configure-site` covers site or space structure when a new page needs a place.

</details>

## Plugins

This repo serves as a plugin for multiple platforms:

- **Claude Code** — `.claude-plugin/`
- **Cursor** — `.cursor-plugin/`
- **OpenAI Codex** — `.codex-plugin/`
- **Grok** — `.grok-plugin/`

## License

MIT
