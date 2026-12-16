#!/usr/bin/env node
// Builds the "gitbook" skill for publishing into public-docs:
//   - dist/skill.md          a short router (<500 lines)
//   - dist/skill/<name>.md   one page per skill, mirrored verbatim from
//                            skills/<name>/SKILL.md
//   - dist/skill-manifest.json  {dir, title}[] used by update-summary.js
//
// Everything the router links to lives on the same origin (gitbook.com)
// as the router itself — no dependency on an agent being willing or able
// to fetch a second domain (github.com) to get full instructions.
//
// Per the Agent Skills spec (https://agentskills.io/specification):
//   - frontmatter `description` must be <= 1024 characters
//   - SKILL.md should stay under ~500 lines / ~5000 tokens; detailed
//     instructions belong in files loaded on demand, not inlined
// Each skills/<name>/SKILL.md is already independently under that limit,
// so mirroring them verbatim as their own pages keeps every page compliant
// on its own.
//
// Deep skills/*/references/** material (~25k lines total) stays linked
// back to GitHub — the one tier where asking for a domain hop is fine,
// since it's optional depth most agents won't need.

const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const SKILLS_DIR = path.join(ROOT, "skills");
const DIST_DIR = path.join(ROOT, "dist");
const SKILLS_OUT_DIR = path.join(DIST_DIR, "skill");
const REPO_URL = "https://github.com/GitbookIO/gitbook-skills";
const DOCS_BASE_URL = "https://gitbook.com/docs";
const MAX_DESCRIPTION_LENGTH = 1024;
const RECOMMENDED_MAX_LINES = 500;

// Order matches the README's "Available Skills" table.
const SKILLS = [
  { dir: "write-docs", title: "Write & Edit Docs" },
  { dir: "configure-site", title: "Configure a Site" },
  { dir: "write-openapi", title: "Write OpenAPI Reference Docs" },
  { dir: "cr-create", title: "Create & Manage Change Requests" },
  { dir: "cr-review", title: "Review Change Requests" },
  { dir: "build-integration", title: "Build an Integration" },
  { dir: "document-code-change", title: "Document a Code Change" },
  { dir: "check-ai-readiness", title: "Check AI Readiness" },
];

const NUMBER_WORDS = [
  "zero", "one", "two", "three", "four", "five", "six",
  "seven", "eight", "nine", "ten", "eleven", "twelve",
];
const SKILL_COUNT_WORD = NUMBER_WORDS[SKILLS.length] || String(SKILLS.length);

const UMBRELLA_DESCRIPTION =
  "Work with GitBook end-to-end: author and format GitBook-flavored Markdown pages and blocks " +
  "(hints, tabs, steppers); design, scaffold, and configure documentation sites via the GitBook " +
  "REST API and Git Sync; generate and troubleshoot OpenAPI/Swagger API reference docs; create, " +
  "push content to, and manage change requests and reviews through the GitBook MCP; build GitBook " +
  "integrations (custom blocks, ContentKit UI, events, OAuth); turn a ticket or pasted context into a reviewed " +
  "docs change with a site-wide sweep for other affected pages; and check whether AI assistants and " +
  "agents can find, read, and quote a GitBook docs site (llms.txt, Markdown output, MCP, Ask). " +
  "Use whenever a task involves " +
  "GitBook: writing or editing docs, SUMMARY.md/.gitbook.yaml, site structure, OpenAPI " +
  "references, change-request review flows, documenting a product change, building a GitBook " +
  "app/integration, or checking whether docs are AI-ready.";

function parseTopLevelYaml(text) {
  const lines = text.split("\n");
  const result = {};
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!/^\S/.test(line)) continue; // only top-level (unindented) keys
    const m = line.match(/^([A-Za-z0-9_]+):\s*(.*)$/);
    if (!m) continue;
    const key = m[1];
    let rest = m[2].trim();
    if (rest === ">-" || rest === ">" || rest === "|-" || rest === "|") {
      const collected = [];
      let j = i + 1;
      while (j < lines.length && (lines[j] === "" || /^\s+/.test(lines[j]))) {
        if (lines[j].trim() !== "") collected.push(lines[j].trim());
        j++;
      }
      result[key] = collected.join(" ").trim();
      i = j - 1;
    } else {
      if (
        (rest.startsWith('"') && rest.endsWith('"')) ||
        (rest.startsWith("'") && rest.endsWith("'"))
      ) {
        rest = rest.slice(1, -1);
      }
      result[key] = rest;
    }
  }
  return result;
}

function wrapFolded(text, indent = "  ", width = 100) {
  const words = text.split(/\s+/);
  const lines = [];
  let current = "";
  for (const word of words) {
    if ((current + " " + word).trim().length > width) {
      lines.push(current.trim());
      current = word;
    } else {
      current = (current + " " + word).trim();
    }
  }
  if (current) lines.push(current.trim());
  return lines.map((l) => indent + l).join("\n");
}

// GitBook Git Sync hides a page from the published table of contents when
// its frontmatter includes `hidden: true`. These pages are mirrors of the
// SKILL.md files (an agent-facing router, not end-user docs), so they're
// published hidden — reachable via direct link / MCP / llms-full.txt, but
// kept out of the public-docs nav. Injected here at publish time rather
// than in the source SKILL.md files, since `hidden` is a GitBook concern,
// not part of the Agent Skill spec those files also have to satisfy.
function withHiddenFrontmatter(raw) {
  return raw.replace(/^(---\r?\n)/, "$1hidden: true\n");
}

function parseSkillFile(dir) {
  const filePath = path.join(SKILLS_DIR, dir, "SKILL.md");
  const raw = fs.readFileSync(filePath, "utf8");
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/);
  if (!match) throw new Error(`No frontmatter found in ${filePath}`);
  const frontmatter = parseTopLevelYaml(match[1]);
  return {
    name: frontmatter.name || dir,
    description: frontmatter.description || "",
    raw,
  };
}

function main() {
  if (UMBRELLA_DESCRIPTION.length > MAX_DESCRIPTION_LENGTH) {
    throw new Error(
      `Combined description is ${UMBRELLA_DESCRIPTION.length} chars, over the ${MAX_DESCRIPTION_LENGTH}-char spec limit`
    );
  }

  const parsed = SKILLS.map((s) => ({ ...s, ...parseSkillFile(s.dir) }));

  fs.mkdirSync(SKILLS_OUT_DIR, { recursive: true });
  for (const s of parsed) {
    const outPath = path.join(SKILLS_OUT_DIR, `${s.dir}.md`);
    const published = withHiddenFrontmatter(s.raw);
    fs.writeFileSync(outPath, published);
    const lines = published.split("\n").length;
    if (lines > RECOMMENDED_MAX_LINES) {
      console.warn(
        `Warning: skills/${s.dir}/SKILL.md is ${lines} lines, over the spec's recommended ${RECOMMENDED_MAX_LINES}-line ceiling`
      );
    }
  }

  const entries = parsed
    .map((s) => {
      const pageUrl = `${DOCS_BASE_URL}/skill/${s.dir}.md`;
      return `### ${s.title}\n\n${s.description}\n\nFull instructions: [${pageUrl}](${pageUrl})`;
    })
    .join("\n\n");

  const routerOut = `---
hidden: true
name: gitbook
description: >-
${wrapFolded(UMBRELLA_DESCRIPTION)}
---

{% hint style="info" %}
This page is generated automatically from [GitbookIO/gitbook-skills](${REPO_URL}). Don't edit it directly — edit the source skills there instead.
{% endhint %}

# GitBook

GitBook's skill for AI coding agents, covering ${SKILL_COUNT_WORD} areas of GitBook work. Each section below is one of the ${SKILL_COUNT_WORD} skills in [gitbook-skills](${REPO_URL}) — read its description to see if it matches your task, then fetch its linked page for full instructions before acting. Each skill's instructions link out to further reference material (full block syntax, API payloads, troubleshooting) in [gitbook-skills](${REPO_URL}) under \`skills/<name>/references/\` when you need more depth than the top-level instructions.

${entries}
`;

  const routerLines = routerOut.split("\n").length;
  if (routerLines > RECOMMENDED_MAX_LINES) {
    console.warn(
      `Warning: generated skill.md is ${routerLines} lines, over the spec's recommended ${RECOMMENDED_MAX_LINES}-line ceiling`
    );
  }

  fs.writeFileSync(path.join(DIST_DIR, "skill.md"), routerOut);
  fs.writeFileSync(
    path.join(DIST_DIR, "skill-manifest.json"),
    JSON.stringify(
      parsed.map(({ dir, title }) => ({ dir, title })),
      null,
      2
    )
  );

  console.log(`Wrote dist/skill.md (${routerOut.length} bytes, ${routerLines} lines)`);
  console.log(`Wrote ${parsed.length} skill pages to dist/skill/`);
}

main();
