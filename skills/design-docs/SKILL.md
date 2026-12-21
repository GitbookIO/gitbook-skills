---
name: design-docs
description: "Design polished, navigable GitBook documentation sites using opinionated defaults derived from GitBook's official templates. Use when creating a site or section, onboarding a new documentation project, planning or restructuring information architecture, designing a landing page or group overview, improving page navigation or visual hierarchy, or reviewing an existing site for design quality. Covers site sections, page groups, homepages, nesting, titles, cards, icons, images, layouts, and appropriate use of native GitBook blocks. Use with write-docs or the available GitBook editing tools for implementation; do not invoke for isolated prose edits or minor content fixes."
---

# Design GitBook docs

Create documentation that feels deliberately designed for its readers, not like a collection of Markdown files. Use the official GitBook templates as the design baseline, not as content to copy.

Apply the defaults below to newly created pages and sites and to the scope of an explicitly requested redesign. Follow the user's requirements, customer style guide and established site conventions first. Preserve existing structure, URLs and content during imports or small edits; do not treat these design preferences as violations in an existing site. Use judgment when a default would make the reader experience worse, and report important exceptions or unsupported settings.

## 1. Design the reader journey first

- Inspect the existing site structure, source documentation, product information and brand assets before designing. Identify the main audiences, their first successful task and the information they need later.
- Choose the smallest structure that serves those journeys. Do not reproduce the entire default template if the product does not need it.
- Plan the sections, page groups, entry pages and destinations before writing individual pages. Create destinations before linking cards to them, or resolve links once destinations exist. Use the existing approval workflow for the proposed structure and edits.
- Prefer native GitBook layouts, blocks and navigation over custom HTML/CSS or decorative workarounds. Follow the editing environment's syntax and capabilities; use `write-docs` for Git-synced Markdown when available.
- Keep existing content intact during onboarding or imports. Propose substantial structural changes before applying them when the workflow requires approval.

## 2. Organize the site around reader intent

Use site sections for distinct documentation experiences, not every feature. For a substantial developer product, start with this model and remove or rename what is unnecessary:

| Site section | Reader intent |
| --- | --- |
| Home | Discover the product and choose a path |
| Documentation | Learn concepts, get started and complete tasks |
| API reference | Look up and try API operations, schemas and parameters |
| Changelog | Discover changes over time |
| Help Center | Find answers, troubleshoot and contact support |

Use a dedicated Home section for a substantial multi-section site; for a small site, use the first document as the main entry point. Do not add a separate section solely for a one-page topic unless it serves a distinct reader journey (for example Home). Set a semantic icon on each newly created site section when supported: `house` for Home, `book-blank` for Documentation, `terminal` for API reference, `clock-rotate-left` for Changelog and `life-ring` for Help Center. Add section groups only when many related sections genuinely need another level of navigation. Keep an existing product/version structure when it serves users.

Within a documentation section:

- Use page groups for related topics, normally **Getting started**, **Core concepts**, **Guides**, and **Reference**, adapted to the product. Use additional groups for substantial features or workflows only when warranted by content.
- Put an overview document first in each substantial product-documentation group. Give it the same topic name as the group when appropriate. Keep related articles as siblings, not nested under the overview. A page group is a navigation label, not a document with a body. For Help Center categories and chronological release archives, link to useful articles directly if a central hub already provides navigation; do not generate redundant overview pages.
- Prefer a shallow hierarchy: typically a group and its pages, with one additional subpage level if useful. Avoid single-child branches, redundant categories and deep nesting.
- Order onboarding pages by the sequence a new reader needs: quickstart before advanced configuration; conceptual prerequisites before dependent tasks. Order reference material by lookup needs, not learning sequence.
- Do not create empty groups, duplicate introductions, or placeholder pages to fill the navigation. Add structure as useful content becomes available.

## 3. Give the site a real homepage

Make the main landing page a navigation hub, not a long introductory article.

- For a dedicated site landing page, use the **wide page layout** (`wide` where supported). Show the title and description; hide the table of contents, outline, pagination, anchors and metadata. Retain useful page actions and tags. **Hide the left navigation sidebar on the dedicated Home page** (page-level `layout.tableOfContents.visible: false` in Git Sync). Keep the site header and section tabs. Wide width alone is not sufficient. For an ordinary single-section Welcome page with a sidebar, keep the standard reading width unless there is a clear reason to use wide.
- Read [layout presets](references/layout-presets.md) before creating the homepage. Make native search a prominent, large entry point near the top of the landing page, not merely a small header search control. Require a native in-content button configured as Ask AI with an empty query, the GitBook Assistant icon, label `Ask a question...`, and Large size where supported. Place it alone on its own line so it can occupy the full content width. Read [interactive buttons](references/interactive-buttons.md) for the exact template markup and editor settings. If AI is unavailable, use a native Open search action with an empty query. Never simulate search with a nonfunctional input or count header search as satisfying this requirement. Verify the actual rendered result.
- Lead with the product or documentation name and one short, concrete description of what readers can accomplish.
- Provide a prominent **Get started** or equivalent action linking to the first successful task. Below the Ask AI input, include 3-4 relevant suggested-question buttons with predefined queries when useful and supported.
- Place a grid of 3-6 clickable cards near the top, linking to the main reader journeys (for example Quickstart, Guides and API reference). Use fewer cards when there are fewer real destinations. Prioritize a small, coherent first grid over an exhaustive directory.
- Prefer consistent, product-relevant cover images or illustrations on primary homepage cards when suitable assets are available. Otherwise, use a consistent icon-based grid.
- Add a second block of popular tasks, featured resources or next steps only if it provides distinct value. Use two columns for parallel content when useful (for example onboarding explanation beside a short quickstart).
- Keep the most important actions visible early. Avoid a wall of prose, a wall of buttons, excessive whitespace or long rows of unrelated cards.

## 4. Design section and group entry pages

Give each substantial reader-facing section its own entry page; native computed API reference pages can serve as the entry point when appropriate. For substantial product-docs groups, use the first document as an overview of that group. Use these template-derived page layout presets (see [references/layout-presets.md](references/layout-presets.md) for all settings):

| Entry page | Width | Navigation and layout |
| --- | --- | --- |
| Dedicated site Home | Wide | Show title/description; hide table of contents, outline, pagination, metadata and anchors. |
| Product docs Welcome and group overviews | Default | Keep ordinary page layout and sidebar; use large icon cards. |
| Help Center home | Wide | Hide default title/description and article chrome when using a custom centered hero; use category cards. |
| Changelog home | Wide | Keep title, description and outline; hide table of contents, pagination and metadata. |
| Ordinary articles | Default | Keep normal article navigation and useful outline; avoid gratuitous layout overrides. |

- Start with a clear title and a one-sentence description of the section's purpose.
- Use large, clickable cards with a relevant icon, concise title and one-sentence outcome to link to the most important pages. Show a manageable number of destinations; use content references or ordinary links for the rest.
- Add prerequisites, a recommended learning order or a concise conceptual model when they help readers choose their next action.
- Use the standard reading width for ordinary group overviews and articles. Use wide layouts for true landing pages, support portals or wide reference content where they improve usability.
- Avoid repetitive headings such as "Overview of Getting started"; use the group/topic name when the overview is the natural entry point. Do not duplicate the articles themselves.

## 5. Make visual navigation consistent

- Make every navigation card clickable, with a valid internal or external destination. Prefer native content references for internal destinations so links survive restructuring. Use card target fields rather than a bare URL in the description.
- Use short card titles (usually 2-5 words) and one sentence describing the reader's outcome. Keep card sizes, hierarchy and copy length consistent within a grid.
- **Set a semantic page icon by default on every newly created document page**, including the homepage, section and group overview pages, and individual articles. Set the actual page icon metadata, not just an icon in a heading or card. Choose a meaningful, supported Font Awesome icon; use `file-lines` as a neutral fallback when no specific icon fits. Preserve established customer conventions. Generated API pages and compact chronological release archives may be exceptions; do not force icons onto objects that do not support them. See the [template icon vocabulary](references/template-patterns.md#default-page-icons).
- Use illustrations or covers for prominent landing-page cards and icons for group overviews or secondary navigation. Use one coherent icon style and meaningful metaphors (`house` for Home, `rocket-launch` for Getting started, `bolt` for Quickstart, `key` for Authentication, `terminal` for API reference, `life-ring` for support). Prefer the same icon on a page and the navigation card that links to it when both use icons. Do not combine a page icon and emoji unless the editing surface explicitly supports it; prefer the native icon.
- Reuse real product illustrations, logos or screenshots when authorized. Keep image aspect ratios and visual treatment consistent; provide meaningful alternative text where supported and use dark-mode variants when necessary. Use screenshots only when they clarify real interactions.
- Never invent image URLs, screenshots, logos, links or product behavior. If assets are unavailable, omit covers rather than using unrelated stock imagery or placeholders. If the editor cannot create image cards, use native icon cards or content references.

## 6. Style the site as a coherent product experience

When creating a site or explicitly customizing its look:

- Match the product's actual logo, favicon, primary color, typography and theme. Prefer the template's clean, plain, flat look, circular corners, accent links, duotone icons, filled sidebar and prominent search as a starting point if the customer has no established visual system. Use Poppins and Roboto Mono as optional neutral font defaults, not mandatory brand choices.
- Keep system theme mode with light/dark switching where supported. Verify contrast and image readability in both themes. Use the same visual language throughout the site rather than unrelated section themes.
- Keep global pagination available for articles; suppress it on navigation-only landing pages. Keep useful page actions (Markdown, external AI, MCP) and Assistant entry points when enabled and appropriate for the site's audience and permissions.
- Add only relevant header and footer links to real destinations (product, support, company, sign in, sign up). Omit unavailable CTAs rather than copying the template's URLs or inventing a logo, brand or status.
- Treat the values in [references/layout-presets.md](references/layout-presets.md) as a starting preset, not a claim about what the current onboarding operation persists. Do not modify existing branding, visibility, tracking, feature availability, access or publication settings merely to match the template.

## 7. Name pages and groups for readers

Use short, descriptive sentence-case titles, with product names and acronyms capitalized correctly. Give ordinary authored pages a concise page description that explains their purpose or outcome, rather than repeating the title. Prefer consistent, readable slugs for new pages. Preserve URLs or redirects when renaming existing pages. Use meaningful dates or versions in individual release titles rather than generic repeated names.

| Page type | Prefer | Avoid |
| --- | --- | --- |
| Entry page | Getting started | Introduction to getting started |
| Task | Create a project | Guide for creating a new project |
| Concept | Workspaces and projects | Understanding the workspace and project concepts |
| Reference | Configuration | All about configuration settings |
| Support | Why isn't my integration syncing? | Integration issues |

Use verbs for tasks, nouns for concepts and reference pages, and natural questions when they reflect how support users search. Avoid repeating a group name in every child title. Name each page so it remains understandable in search results.

## 8. Choose the right page pattern and block

Default to the standard page width and a scannable article layout. Use a short description, useful headings and the fewest blocks that make the content easier to understand. Use native GitBook blocks purposefully, not as decoration.

| Need | Preferred pattern |
| --- | --- |
| Homepage or overview | Cards, buttons and content references; columns only for parallel content |
| Quickstart or tutorial | Goal, prerequisites, stepper, runnable examples, expected result and next steps |
| Concept | Definition, mental model, example or diagram, links to related tasks |
| How-to guide | Goal, prerequisites, steps, verification and relevant troubleshooting |
| Alternatives (SDKs, languages, platforms) | Tabs containing equivalent options |
| Warnings, tips or prerequisites | Hints with a severity matching the information |
| Optional explanations or troubleshooting details | Expandables; keep essential steps visible |
| Parameters, options and comparisons | Tables when readers need to compare or look up values |
| API reference | Native OpenAPI reference generated from a real specification; do not invent endpoints |
| Changelog | **Native GitBook Updates block**, full format, dated entries with relevant feature/improvement/fix tags, most recent first; group archives by year when useful |
| Help Center | Search or Assistant entry, category cards, real popular articles and support links; task/question-based articles |

For a new Changelog or Release notes landing page, require a native Updates block (`{% updates format="full" %}` with individual `{% update date="YYYY-MM-DD" %}` entries in GitBook Markdown). Do not substitute ordinary headings, lists, cards or a table of release links for the feed. Read the example in [template patterns](references/template-patterns.md). Use actual release dates and content; if none are available, do not invent entries. If the editor cannot create the native block, explicitly report the blocker.

Use language-labeled code blocks and distinguish commands from expected output. Do not claim popularity, dates, status, timings or feature availability without evidence. Avoid repeating the same content across entry pages and articles.

## 9. Implement and verify

Use the available GitBook editing tools or `write-docs` for native block syntax, page metadata, file layout and links. Keep design defaults independent of the editing transport. Do not copy Git Sync frontmatter or link conventions into an incompatible internal editing tool. If a desired layout option, asset or block is unavailable, choose the closest supported alternative and report the gap; never claim an unsupported change was applied.

Before finishing new site design or a substantial restructure, verify:

- [ ] Dedicated Home has wide layout, no left sidebar, no right outline or pagination, and a large, full-width in-content Ask AI (or native search) input with an empty query; confirm the actual settings and rendered result, or report each unsupported/unverified item.
- [ ] Changelog landing page contains a native Updates block in full format with real dated entries when available; verify the parsed block, not just Markdown headings.
- [ ] The homepage has a clear purpose, a primary starting action and working navigation cards.
- [ ] Page layouts match their role: dedicated landing and support pages are wide, changelog retains an outline, product docs entry pages and articles use default reading width.
- [ ] Sections and groups match actual reader journeys; substantial product-docs groups have useful overview pages; support and archive groups are not padded with redundant overviews.
- [ ] Navigation is shallow, ordered, consistently named and free of empty or redundant branches.
- [ ] Card targets, content references and cross-section links resolve to the intended destinations.
- [ ] New sections and ordinary authored pages have semantic icons (or a justified exception); new article descriptions explain the page purpose; related card icons match where appropriate.
- [ ] Card grids, icons, images and branding are consistent and readable; no invented assets or placeholder copy remain.
- [ ] Native blocks serve the content type; tasks have usable instructions and appropriate next steps.
- [ ] Existing documentation, links and customer conventions are preserved unless changes were requested.
- [ ] Inspect the rendered site or preview when available, including mobile layout and light/dark mode. If preview or link verification is unavailable, explicitly distinguish source-level checks from rendered verification.

For worked examples and the source of each design pattern, read [references/template-patterns.md](references/template-patterns.md). For exact observed page layout settings and proposed fallback site styling, read [references/layout-presets.md](references/layout-presets.md). Use examples as design references, not as customer content to copy.
