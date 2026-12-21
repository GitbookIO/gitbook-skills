# GitBook template patterns

These patterns are distilled from the official [GitBook templates repository](https://github.com/GitbookIO/gitbook-templates). They are design references, not mandatory structures or production-ready sample content. Numeric card counts, nesting limits, description requirements, icon matching and fallback choices in the skill are proposed defaults, not exact template constraints. Adapt to the product and editing surface.

## Contents

- [Evidence from the template audit](#evidence-from-the-template-audit)
- [Multi-section developer site](#1-multi-section-developer-site)
- [Homepage and section entry pages](#2-homepage-and-section-entry-pages)
- [Default page icons](#default-page-icons)
- [Article patterns](#3-article-patterns)
- [Specialized sections](#4-specialized-sections)
- [Implementation boundary](#5-implementation-boundary)

## Evidence from the template audit

Inspect the authored Markdown pages, excluding `SUMMARY.md`, repository README, and computed OpenAPI pages. The reviewed snapshot contains 32 authored pages across the four Markdown templates. Counts below describe the source files, not a live site.

| Template | Authored pages | Explicit page icons | Explicit descriptions |
| --- | ---: | ---: | ---: |
| Landing page | 1 | 1 | 1 |
| Product docs | 13 | 13 | 10 |
| Help Center | 13 | 13 | 12 |
| Changelog | 5 | 1 | 1 |
| Total | 32 | 28 | 24 |

All 28 non-release pages carry an explicit icon. The four individual release pages use release tags but no explicit icon or description. All four product-docs groups start with an overview document; Help Center groups contain articles directly. Use these distinctions rather than requiring identical layouts in every section. For the frontmatter matrix and visual presets, read [layout-presets.md](layout-presets.md).

## 1. Multi-section developer site

The default template contains Home, Documentation, API Reference, Changelog and Help Center. Use only the sections the product actually needs.

```text
Home                        (wide landing page)
Documentation               (section)
  Welcome                   (section entry page)
  Getting started           (page group)
    Getting started         (group overview with cards)
    Quickstart
    Your first project
  Core concepts             (page group)
    Core concepts           (group overview with cards)
    Workspaces and projects
    Permissions
  Guides                    (page group)
    Guides                  (group overview with cards)
    Custom domains
    Automations
  Reference                 (page group)
    Reference               (group overview with cards)
    Configuration
    Glossary
API reference               (native OpenAPI content, if a spec exists)
Changelog                   (updates landing page and archives)
Help Center                 (support landing page and article groups)
```

Source: [Product docs table of contents](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/SUMMARY.md). The group labels are not pages. The identically named first document in a group is intentional. The groups' articles are siblings rather than children nested under the overview.

## 2. Homepage and section entry pages

| Page | Template pattern | Adaptation |
| --- | --- | --- |
| [Landing page](https://github.com/GitbookIO/gitbook-templates/blob/main/landing-page/README.md) | Wide, outline/pagination/metadata hidden, Assistant actions, three illustrated cards, two-column quickstart with stepper and tabs | Make the first action and card destinations real; keep the secondary content only if valuable. |
| [Product docs Welcome](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/README.md) | Default-width introduction, Assistant actions, four large icon cards for groups, task-based resource cards | Match actual groups and audience roles; only show news if confirmed. |
| [Getting started](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/getting-started/getting-started.md) | Concise introduction, two large icon cards, prerequisites and related concept | Keep the group overview short, link to actual quickstart and tutorial. |
| [Core concepts](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/core-concepts/core-concepts.md) | Two cards and a short conceptual model | Link each card to its actual destination; the sample has empty target cells. |
| [Guides](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/guides/guides.md) | Icon cards for self-contained tasks | Omit unconfirmed future guides and sample links. |
| [Reference](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/reference/reference.md) | Configuration and glossary cards, cross-section API reference link | Link to the actual API reference if present. |

### Homepage recipe

A good developer landing page can use this sequence:

```text
[Product] documentation
One sentence: what readers can build or accomplish.
[Get started] [Ask a question, if enabled]

[Quickstart cover]   [Guides cover]       [API reference cover]
 Quickstart          Product guides      API reference
 First success       Common workflows    Endpoints and schemas

Popular tasks (optional, if justified)
  [Authenticate] [Configure a webhook] [Deploy a project]
```

The main standalone homepage uses the wide layout. The product documentation section's Welcome page and its group overviews can retain the default reading width.

### Group overview recipe

```text
Getting started
One sentence describing what a new reader will accomplish.

[rocket icon] Quickstart       [compass icon] Your first project
 Reach a first result.          Follow the full guided workflow.

Before you start (if relevant)
- Actual prerequisites
- Link to a concept or setup task if needed
```

Cards link to real document pages inside the same group. Avoid putting the full tutorial in the overview.

### Default page icons

All 28 non-release Markdown pages in the reviewed templates set page-level icons, including ordinary articles, landing pages and group overviews. The four individual release entries omit them. Follow this pattern for new ordinary authored pages, even if they are not linked from a card. Use native page icon metadata, not a decorative emoji in the title. Examples from the product docs and landing templates:

| Page | Icon |
| --- | --- |
| Home | `house` |
| Welcome | `hand-wave` |
| Getting started | `rocket-launch` |
| Quickstart | `bolt` |
| Core concepts | `book` |
| Your first project | `compass` |
| Workspaces and projects | `sitemap` |
| Permissions | `lock` |
| SSO configuration | `key` |
| Guides | `graduation-cap` |
| Custom domains | `globe` |
| Automations | `gear` |
| Configuration | `sliders` |
| Glossary | `bookmark` |
| API reference (section) | `terminal` |
| Billing FAQ | `circle-question` |
| Reference | `book-open` |
| Changelog | `clock-rotate-left` |
| Help Center | `life-ring` |

Use a consistent icon style and prefer matching icon-based navigation cards to their target pages (a proposed refinement, not a universal template convention). Use `file-lines` as the proposed fallback for a new page without an obvious semantic icon. Keep established customer conventions when working with existing docs.

## 3. Article patterns

- [Quickstart](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/getting-started/quickstart.md): brief outcome, time/prerequisites hint, stepper, tabs for alternative inputs, next-step content references. Do not repeat sample timings unless validated.
- [Custom domains](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/guides/custom-domains.md): prerequisites, stepper, configuration examples, troubleshooting expandables.
- [Permissions](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/core-concepts/permissions.md): concept, role overview, permission matrix, task guidance and warnings.
- [Integration troubleshooting](https://github.com/GitbookIO/gitbook-templates/blob/main/help-center/integrations/why-isnt-my-integration-syncing.md): a reader's question as title, ordered checks, warnings, escalation to support.

## 4. Specialized sections

- [API reference](https://github.com/GitbookIO/gitbook-templates/blob/main/api-reference/SUMMARY.md): native OpenAPI computed content with models and download link. Use a real spec, not the sample Petstore spec or fabricated endpoints.
- [Changelog](https://github.com/GitbookIO/gitbook-templates/blob/main/changelog/README.md): wide updates landing page, date and tags, optional images, links to detailed releases and expandable fixes. [Year groups](https://github.com/GitbookIO/gitbook-templates/blob/main/changelog/SUMMARY.md) make a large archive navigable. Sort actual dates newest first; omit placeholders and unconfirmed releases.
- [Help Center](https://github.com/GitbookIO/gitbook-templates/blob/main/help-center/README.md): wide page, focused search/Assistant entry, topic cards, support CTA, featured/popular/recent article columns. Use verified status information and real article links; do not copy the example operational status, sample analytics or sample URLs. The [Help Center table of contents](https://github.com/GitbookIO/gitbook-templates/blob/main/help-center/SUMMARY.md) groups articles directly without additional group homepages. Add group overviews only when helpful; ensure category cards resolve to real, useful destinations.

## 5. Implementation boundary

The [write-docs skill](https://github.com/GitbookIO/gitbook-skills/blob/main/skills/write-docs/SKILL.md) describes file-based GitBook authoring, layout frontmatter and block syntax. Use its relevant references when implementing through Git Sync. For native editing tools, use their documented syntax and capability set. The templates demonstrate the desired result, not a guarantee that every editing interface exposes all layout and asset settings.

## Required changelog feed pattern

The [official changelog Markdown](https://github.com/GitbookIO/gitbook-templates/blob/main/changelog/README.md) uses the native Updates block in full format. The following is a syntax illustration only; replace the example date, title and body with verified release information.

```markdown
{% updates format="full" %}
{% update date="2025-12-03" tags="feature,fix" %}
## Release title

Describe the actual changes and their impact.
{% endupdate %}
{% endupdates %}
```

Use one feed with dated entries, newest first. Add relevant tags and links to full release articles when available. Individual release articles can remain ordinary pages. The internal agent also documents Updates in [blocks.tsx](https://github.com/GitbookIO/gitbook-x/blob/main/packages/backend-ai/src/prompts/blocks.tsx); verify that the editing interface actually preserves the block and its supported attributes.
