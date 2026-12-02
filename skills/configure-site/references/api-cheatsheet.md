# GitBook API cheatsheet

Each step below is a GitBook API operation, shown as its operation ID, its method and path under `https://api.gitbook.com/v1`, and its JSON body. Over the GitBook MCP server, run it with `invoke_operation` and the operation ID (`describe_operation` shows its inputs). Over the REST API, send the same method, path and body; every request requires a GitBook personal access token (see `SKILL.md`). The few operations marked **REST only** are not exposed by the MCP server.

This cheatsheet is scoped to what the `configure-site` skill actually needs. The full API surface is much larger — for less common operations, use the MCP server's `search` or the GitBook API docs.

## Discovery

- `listOrganizationsForAuthenticatedUser` — `GET /orgs` — the organizations the user belongs to.

When the user has multiple orgs, **show the list with org titles and ask them to confirm by name**, even if there's only one — site creation in the wrong org is a real and visible mistake. Save the chosen `organizationId` for the rest of the session.

## Sites

### Create a site

`createSite` — `POST /orgs/{organizationId}/sites`

```json
{
  "title": "My Product Docs",
  "type": "ultimate",
  "visibility": "public"
}
```

Request body fields:

- `title` (required, 2–128 chars)
- `type` — `basic | premium | ultimate | sponsored`. Default to `ultimate` unless the user opts into the free tier (`basic`).
- `visibility` — `public | unlisted | share-link | visitor-auth`. Defaults to `public`.
- `spaces` — optional array of existing space IDs to link immediately. Omit when creating a fresh site without pre-existing spaces.

Response is the full `Site` object. Save `id` for subsequent calls; the `urls.app` is the dashboard URL the user can open. The response also carries `urls.preview` (a rendered preview of the site's draft/in-progress content) and, once published, `urls.published` — worth surfacing alongside `urls.app` when the user asks "what will this look like." This is also the field that makes change-request preview links possible; see the `cr-create` skill's "Surfacing the preview link" for the full space→site resolution when you only have a space ID.

### List sites in an org

`listSites` — `GET /orgs/{organizationId}/sites` (the MCP server also has a named `list_sites` tool).

### Get / update a site

- `getSiteById` — `GET /orgs/{organizationId}/sites/{siteId}`
- `updateSiteById` — `PATCH /orgs/{organizationId}/sites/{siteId}`, body such as `{"title": "New Title"}`

## Spaces

### Create a space (in an org)

`createSpace` — `POST /orgs/{organizationId}/spaces`

```json
{
  "title": "Guides",
  "emoji": "📚",
  "visibility": "in-collection"
}
```

Notes:

- `title` is required (max 50 chars)
- `emoji` is optional but useful for nav
- `visibility` for site spaces is typically `in-collection` (visibility is then controlled by the site)
- The created space starts empty; you'll connect it to git or import content separately

### Get a space / list a space's tree

- `getSpaceById` — `GET /spaces/{spaceId}`
- `getCurrentRevision` — `GET /spaces/{spaceId}/content` — the content tree (pages and groups)

### Get the Git Sync state of a space

`getSpaceGitInfo` — `GET /spaces/{spaceId}/git/info`

Returns `{repoName, installationProvider: "github" | "gitlab", integration, url, updatedAt}` when sync is set up; 404 when not. Use this to verify the user finished the UI handoff. There's no equivalent site-level status endpoint yet — verify a site-wide setup by checking each of its spaces this way.

**There is effectively no API to *set up* Git Sync yet.** This is the load-bearing constraint of this whole workflow. There is an operation, `installGitSyncProviderOnTarget`, that accepts either a site or a space as its target — but connecting the GitHub/GitLab account still requires OAuth in the GitBook app, and as of this writing the operation isn't exposed through the GitBook MCP server (`search` for it returns nothing). GitBook is exploring a reusable "connection" that could be set up once and driven by API afterward, but that isn't available yet. Don't design a flow around it — always route Git Sync setup through the UI handoff (`references/git-sync-handoff.md`), and re-check `search`/`describe_operation` occasionally if you want to confirm whether this has changed.

## Tags (categories, subcategories, nested tags)

Spaces have a tag library with a hierarchy: **categories** (organize only, can't be applied to pages), and standard tags that sit under a category. Page tags live in page frontmatter `tags:`; the library lives in `.gitbook/tags.yaml` when Git Sync is on (syntax in `write-docs/references/blocks.md`).

- `listTags` — `GET /spaces/{spaceId}/content/tags` — every tag and category of the published revision, parents before children, each with `parent` and `pageCount` (distinct visible pages tagged with it or any descendant).
- `listPages` — `GET /spaces/{spaceId}/content/pages?tag=feature&tag=beta` — narrows the page tree to pages carrying any of these tag/category slugs (OR; includes descendants).

- `RevisionTag` fields: `slug` (immutable), `label`, `color`, `kind` (`"category"` or omitted), `parent` (slug, omitted at root), `emoji` or `icon`.
- `listPages` and `listPagesInChangeRequest` accept `tag` (repeatable). Hidden pages are excluded and unknown slugs match nothing.
- **Edit tags** through a change request: `updateChangeRequestContent` (`POST /spaces/{spaceId}/change-requests/{crId}/content`) with `insert_tags`, `update_tag`, `delete_tag` changes (field details in the `cr-create` skill).
- Over MCP there are no named tag tools: use `search` → `describe_operation` → `invoke_operation` with `listTags` / `listPages`.
- GitBook docs (change request #1432) also describe `GET /spaces/{spaceId}/content/tags/{tagSlug}/page-count` and `GET /spaces/{spaceId}/content/tags/{tagSlug}/pages`. These are **not in `openapi.json` yet** — confirm with `search`/`describe_operation` before relying on them; `listTags` + `listPages?tag=` already cover the use cases.

## Site sections, section groups, and site-spaces

A site's navigation is structured as one of three shapes:

1. A flat list of site-spaces (no sections), or
2. A list of sections, each containing one or more site-spaces, or
3. A list of section groups and/or sections, with section groups containing nested sections (used to bucket related sections in the top nav)

A **section** is a unit of top-nav navigation; a **section group** wraps related sections; a **site-space** is the binding between a section and a space.

### Sections vs. site-spaces — pick the right one

This is the most common API confusion. The TL;DR:

- If the spaces are **semantically distinct** (the common case — "Guides", "API Reference", "Changelog" are different bodies of content) → **use sections**. Each section gets its own top-nav tab and URL slug.
- If the spaces are **variants of the same content** → use site-spaces directly. The canonical use case is auto-translation (one English space, plus auto-translated French/German/Japanese variants — all at the same URL with a language switcher). It's a niche feature.

Defaulting to sections is almost always correct. If you find yourself reaching for `addSpaceToSite` (`POST /site-spaces`) for unrelated content, you probably want `addSectionToSite` (`POST /sections`) instead.

### Add a section to a site

The pattern is **create + update** because the create call silently drops some fields:

1. `addSectionToSite` — `POST /orgs/{organizationId}/sites/{siteId}/sections` creates the section with title, icon, and the linked space, and returns it with its `id`:

   ```json
   {
     "spaceId": "<existing-space-id>",
     "title": "Developers",
     "icon": "code"
   }
   ```

2. `updateSiteSectionById` — `PATCH /orgs/{organizationId}/sites/{siteId}/sections/{siteSectionId}` sets the description (the create call silently drops it):

   ```json
   {
     "description": "API reference, SDKs, and webhooks."
   }
   ```

Required on create: `spaceId` (existing space). Strongly recommended: `title` (2–128 chars), `icon` (Font Awesome name like `code`, `house`, `id-card`, `clock-rotate-left`).

**`description` must be set with an update after creation** — sending it on create is accepted by the API but the value is dropped from the created section. Same applies to `localizedTitle` and `localizedDescription` (language→string maps).

The created section also gets `path` (URL slug derived from title), `default`, `draft`, and a `siteSpaces` array.

### The auto-created wrapper section gotcha

When you create a site and then add spaces with `addSpaceToSite` (instead of `addSectionToSite`), GitBook auto-creates a wrapper section named after the site itself to contain them. If you later want to convert to a proper sections-based layout, you have to:

1. Create the new sections you actually want.
2. Delete the auto-created wrapper section.

Conversely, if you start with sections from the beginning, this never appears. **Default to creating sections explicitly from the start** to avoid the cleanup later.

### Add an existing space to a site as a site-space (translation variants)

For the auto-translation variant case only:

`addSpaceToSite` — `POST /orgs/{organizationId}/sites/{siteId}/site-spaces`

```json
{
  "spaceId": "<existing-space-id>",
  "sectionId": "<optional-section-id>"
}
```

If `sectionId` is omitted, the space is added at the root level (or in the default section). For unrelated content, **use sections instead** — see above.

### Section groups

When a site has 3+ closely related sections, they can be wrapped in a **section group** (e.g. "Products" wrapping Payments / Identity / Connect). The structure response shows these as objects with `"object": "site-section-group"` containing a `sections` array. Section groups are typically created and reordered through the GitBook UI today; the API documentation should be checked for current support before assuming a specific endpoint shape.

### Get the full site structure

`getSiteStructure` — `GET /orgs/{organizationId}/sites/{siteId}/structure` (the MCP server also has a named `get_site_structure` tool).

Returns `{type: "sections" | "siteSpaces", structure: [...]}`. Each entry in `structure` has an `object` field — `site-space`, `site-section`, or `site-section-group` — and is recursive (groups can contain more groups).

For each `site-section`, the `siteSpaces` array contains one entry per language. Only the language that originated from Git has a populated `gitSync` field on its space; the rest are auto-translated and live entirely in GitBook. See `references/example-site/structure.json` for a complete real-world example.

## Customization (branding)

The customization operations are the meat of the branding workflow. The schema is large — there are recipe examples in `customization-recipes.md`; this section just shows the mechanics.

### Get current customization

- `getSiteCustomizationById` — `GET /orgs/{organizationId}/sites/{siteId}/customization` — site-wide (the default that applies to all spaces).
- `getSiteSpaceCustomizationById` — `GET /orgs/{organizationId}/sites/{siteId}/site-spaces/{siteSpaceId}/customization` — per-site-space override.

### Update customization

`updateSiteCustomizationById` — `PUT /orgs/{organizationId}/sites/{siteId}/customization` — expects a *full* `SiteCustomizationSettings` payload. The safe pattern is read-modify-write:

1. Get the current settings with `getSiteCustomizationById`.
2. Change only the fields you need in that object, for example `styling.primaryColor` to `{"light": "#0E5BFF", "dark": "#5B8CFF"}` and `styling.theme` to `"clean"`.
3. Send the whole object back with `updateSiteCustomizationById`.

A per-site-space override is set with `overrideSiteSpaceCustomizationById` (`PATCH …/site-spaces/{siteSpaceId}/customization`).

### Reset a per-site-space override

**REST only:** `DELETE /orgs/{organizationId}/sites/{siteId}/site-spaces/{siteSpaceId}/customization`

This drops the override; the site-space falls back to the site-wide settings.

## Imports (alternative to Git Sync)

When the user wants to ingest existing external content quickly:

**REST only:** `POST /org/{organizationId}/imports`

```json
{
  "source": {
    "type": "website",
    "url": "https://docs.example.com"
  },
  "target": {
    "space": "<spaceId>"
  },
  "enhance": true
}
```

Source can also be `{"type": "file", "files": [...]}` for a file-based import. The `enhance: true` flag has GitBook's AI clean up the imported content. Returns a `ContentImportRun` with an `id` you can poll with `getImportRun` (`GET /org/{organizationId}/imports/{importRunId}`).

## Apply a space template

`applyTemplateToSpace` — `POST /spaces/{spaceId}/content/template`, body `{"id": "<template-id>"}`

Templates are a quick way to seed an empty space with reasonable starter content. The template ID must be one the org has access to.

## OpenAPI specs

API reference spaces should auto-generate their endpoint pages from an OpenAPI spec rather than have them hand-authored. The spec is registered at the org level and referenced from a space's `SUMMARY.md` via `type: builtin:openapi`.

### Register a spec from a URL

The simplest path — the spec lives somewhere reachable (GitHub Pages, raw file in a repo, your own CDN), and GitBook fetches it on a schedule.

`createOpenAPISpec` — `POST /orgs/{organizationId}/openapi`

```json
{
  "slug": "lyra-feedback-v1",
  "source": {
    "url": "https://lyra-app.github.io/api/v1/openapi.yaml"
  }
}
```

Response includes the spec object with `id`, `slug`, `processingState`. The slug is what goes into the space's SUMMARY.md.

### Register a spec from its text

Use this when the spec isn't hosted publicly, or when the source-of-truth should live in GitBook rather than a separate repo. There is no multipart file upload: send the file's content as `source.text`.

```json
{
  "slug": "lyra-feedback-v1",
  "source": {
    "text": "<contents of openapi.yaml>"
  }
}
```

### List, get, update, delete

- `listOpenAPISpecs` — `GET /orgs/{organizationId}/openapi` — specs in an org.
- `getOpenAPISpecBySlug` — `GET /orgs/{organizationId}/openapi/{specSlug}` — one spec.
- `createOrUpdateOpenAPISpecBySlug` — `PUT /orgs/{organizationId}/openapi/{specSlug}` — replace a spec's source, body `{"source": {"url": …}}` or `{"source": {"text": …}}`. Don't use `PATCH` for this: it only changes the spec's visibility.
- **REST only:** `DELETE /orgs/{organizationId}/openapi/{specSlug}` — delete a spec.

### Two upload strategies — when to pick which

| Strategy | Best when | Cons |
|---|---|---|
| URL-based (GitBook fetches from your URL) | Spec is auto-generated by CI in your repo, has its own review process, or needs to live alongside other developer assets | GitBook only refreshes on a schedule or manual trigger; broken/unreachable URL means no docs |
| Direct upload (file goes into GitBook) | Spec is hand-authored, doesn't change often, or you want GitBook to own the canonical copy | No automatic refresh from upstream; updates require a re-upload |

**Ask the user which they prefer.** Both are valid; assuming one is wrong roughly half the time.

### Reference the spec from SUMMARY.md

Once the spec is registered, link to it from the space's `SUMMARY.md`. The pattern uses a fenced YAML block as the bullet content rather than a regular link:

````markdown
## Feedback API

* [Overview](feedback-api/README.md)
* ```yaml
  type: builtin:openapi
  props:
    models: false
    downloadLink: true
  dependencies:
    spec:
      ref:
        kind: openapi
        spec: lyra-feedback-v1
  ```
````

`spec: lyra-feedback-v1` matches the slug from the registration step. `models: true` includes a separate "Models" page; `downloadLink: true` adds a "Download spec" button to the rendered pages.

GitBook expands this entry at render time into one nav item per operation in the spec, grouped by tag. The hand-authored `Overview` page above stays as prose context (base URL, version policy, what this resource is for), with the auto-generated operation pages alongside it.

## Error handling notes

- **401 Unauthorized** — not signed in, or a bad token. Surface this clearly; don't retry silently.
- **403 Forbidden** — usually a permission issue (the user has no access to the org/site, or the feature requires a higher site plan).
- **404 Not Found** — wrong ID, or the resource was deleted. For sites/spaces this is permanent after 7 days.
- **409 Conflict** — usually means the requested operation would not change state (e.g. transferring a space to its current org).
- **412 Precondition Failed** — operation can't be done in the current state.
- **400 Bad Request** — schema problem; the response body usually says which field.

When a customization update fails with 400, log the offending field and check `customization-recipes.md` for the right shape — it's almost always a missing required nested field or a wrong color format.
