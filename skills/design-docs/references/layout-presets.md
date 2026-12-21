# GitBook layout and styling presets

Use these presets when making layout or customization decisions. Apply them through the current editing interface, not by copying Git Sync syntax into a native editing tool. Preserve the customer's existing conventions unless a redesign is requested.

## Page layouts: observed template frontmatter

The following values come from the Markdown in the official [GitBook templates repository](https://github.com/GitbookIO/gitbook-templates). "Default" means the template has no explicit override for that field, not that a specific effective value was verified in a rendered site.

| Property | Dedicated Home | Product docs Welcome and overviews | Help Center home | Changelog home |
| --- | --- | --- | --- | --- |
| Width | wide | Default | wide | wide |
| Title | Visible | Default | Hidden | Visible |
| Description | Visible | Default | Hidden | Visible |
| Table of contents | Hidden | Default | Hidden | Hidden |
| Outline | Hidden | Default | Hidden | Visible |
| Pagination | Hidden | Default | Hidden | Hidden |
| Metadata | Hidden | Default | Hidden | Hidden |
| Tags | Visible | Default | Visible | Visible |
| Actions | Visible | Default | Visible | Default |
| Anchors | Hidden | Default | Hidden | Default |

Sources: [Home](https://github.com/GitbookIO/gitbook-templates/blob/main/landing-page/README.md), [Documentation Welcome](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/README.md), [Getting started overview](https://github.com/GitbookIO/gitbook-templates/blob/main/product-docs/getting-started/getting-started.md), [Help Center](https://github.com/GitbookIO/gitbook-templates/blob/main/help-center/README.md), [Changelog](https://github.com/GitbookIO/gitbook-templates/blob/main/changelog/README.md).

Use the Home preset for a dedicated site-wide landing page, not every `README.md`. Use the default article layout for product documentation, tutorials, support articles and individual release pages unless content calls for another layout. For a Help Center with the normal title hidden, retain a visible, descriptive heading in the body and meaningful page metadata.

## Site styling: proposed fallback preset

When customer branding is not available, use this coherent starting point, adapted from the declared default site-template customization. This is a design reference, not a verified dump of effective live-site settings. Read the actual settings and supported options before changing them. Do not reset existing customer branding or apply unrelated settings to satisfy the preset.

| Setting | Starting preference |
| --- | --- |
| Theme | Clean |
| Primary accent | Customer brand; otherwise template blue `#4499FF` |
| Background | Plain |
| Depth | Flat |
| Corners | Circular |
| Links | Accent |
| Icons | Duotone |
| Sidebar background | Filled |
| Sidebar list | Default |
| Search | Prominent |
| Font | Customer font; otherwise Poppins |
| Monospace | Roboto Mono |
| Code themes | Default light and dark |
| Color mode | System with a light/dark toggle |
| Header | Default preset, meaningful links and relevant CTAs |
| Footer | Relevant links grouped by reader need |
| Pagination | Enabled globally; disable on designated landing pages |
| Page actions | Markdown, external AI and MCP when available and appropriate |
| Assistant | Surface on entry pages when enabled; use relevant suggested questions |

Template color references for information states: info `#4499FF`, success `#00C950`, warning `#FE9A00`, danger `#FB2C36`. Adapt to contrast requirements and the customer's design system. Do not substitute a warning or status color for decoration. Avoid changing analytics, cookies, feedback, trademark, privacy, access, billing, or publication settings as part of applying a visual preset.

## Validate actual capabilities

- Inspect the site and page settings that are readable through the current interface. Never assume a declaration in a template is applied to an existing or newly created site.
- Apply supported layout fields and verify the resulting settings. If width, outline, pagination, cover or card-image options cannot be set, use the closest supported native layout and explicitly report the missing capability.
- Use `write-docs` for file-based page syntax and `configure-site` or the supported site tools for structure and customization. Use the native agent's documented page syntax when editing directly.
- Inspect the rendered page, if possible, with particular attention to card links, page icons, hidden chrome, search and mobile/light/dark rendering. Do not conflate source-level checks with rendered verification.

## Dedicated Home acceptance criteria

Use the [requested visual reference](https://gitbook-template.gitbook.io/gitbook-template-docs) as the target when accessible. Apply actual page settings, not just a wide-looking card grid:

```yaml
layout:
  width: wide
  tableOfContents:
    visible: false
  outline:
    visible: false
  pagination:
    visible: false
  metadata:
    visible: false
  anchors:
    visible: false
```

Keep section tabs and header. Require a prominent native search experience on Home; site search style `Prominent` is a starting setting, not proof of a large in-page search bar. Use the native in-content Ask AI button with empty query and Large size described in [interactive buttons](interactive-buttons.md); verify full-width rendering. If no supported setting or block can achieve it, report that limitation rather than drawing a fake search field or claiming success. Do not hide the sidebar globally on ordinary documentation pages.
