---
name: build-integration
metadata:
  version: "1.0"
description: "Build, develop, and publish GitBook integrations — apps that run inside GitBook to add custom blocks, react to events, connect external services via OAuth, and extend the editor. Use this skill whenever a task involves the GitBook integrations platform: scaffolding an integration with the GitBook CLI (`gitbook integration new`), writing or editing an integration's code (`createIntegration`, `createComponent`, ContentKit TSX), configuring `gitbook-manifest.yaml` (scopes, blocks, configurations, secrets), building custom editor blocks or link unfurlers, handling GitBook events like `space_content_updated`, setting up an integration's OAuth flow, running `gitbook integration dev`, or publishing an integration (private/unlisted/public, marketplace submission). Trigger this even if the user just says they want to 'build an app for GitBook', 'add a custom block', or 'connect <some tool> to GitBook' without saying the word 'integration'."
---

# Build a GitBook Integration

A skill for building integrations on GitBook's developer platform: apps that run inside GitBook itself. An integration can render custom blocks in the editor, show configuration UI, listen to events (content updated, Git sync completed, space viewed), authenticate against external services with OAuth, and talk to anything over HTTP.

This skill covers the integration lifecycle — scaffold, code, develop, publish. For creating or restructuring the docs *site* an integration might be installed into, defer to `configure-site`; for authoring page content, defer to `write-docs`.

## What an integration is (mental model)

An integration is a small TypeScript app executed by GitBook's runtime — not a script injected into pages, and not code running on the user's server. Three consequences shape everything else:

1. **Rendering happens on GitBook's backend.** Your component's `render` function runs server-side on every interaction and returns ContentKit markup (a JSX-like UI description). There is no client-side React tree you control, no DOM access, and UI updates flow through the action → new state → re-render loop.
2. **You cannot inject JavaScript into a site.** The `site:script:inject` and `site:script:cookies` scopes you'll see in GitBook-owned integrations are internal-only. If the user's plan amounts to "add a script tag to their docs", stop and say so early — the supported paths are custom blocks, webframes, and events.
3. **Local development opens a tunnel to the user's machine.** `gitbook integration dev` opens a public Cloudflare tunnel to a local dev server and routes the *installed* integration's events, with their real secrets and API tokens, through it. It's a networking change the user must agree to, so never start it without asking (see "Before running `gitbook integration dev`"). You never open the dev server's port in a browser; you interact with the integration inside app.gitbook.com.

## The project

`gitbook integration new` scaffolds this shape:

```
my-integration/
├── gitbook-manifest.yaml   # identity, scopes, blocks, configuration schema
├── package.json
└── src/
    └── index.tsx           # entry file — default-exports createIntegration()
```

The entry file (whatever `script:` in the manifest points to) default-exports `createIntegration({ fetch, components, events })`:

```tsx
import { createIntegration, createComponent } from '@gitbook/runtime';

const helloBlock = createComponent({
    componentId: 'hello-world',            // must match a block id in the manifest
    initialState: { message: 'Say hello!' },
    action: async (element, action, context) => {
        switch (action.action) {
            case 'say':
                return { state: { message: 'Hello world' } };
            default:
                return {};
        }
    },
    render: async (element, context) => (
        <block>
            <button label={element.state.message} onPress={{ action: 'say' }} />
        </block>
    ),
});

export default createIntegration({
    components: [helloBlock],
    events: {
        space_content_updated: async (event, context) => {
            // react to content changes
        },
    },
});
```

A custom block only appears in the editor's insert palette (⌘ + /) if it is declared in **both** places: `createComponent` in the code *and* a `blocks:` entry in the manifest whose `id` matches the `componentId`. Forgetting one half is the most common "my block doesn't show up" cause.

## The manifest, briefly

`gitbook-manifest.yaml` is the integration's identity and permission grant. Required: `name` (globally unique across all of GitBook — pick something namespaced like `acme-changelog`, not `test`), `title`, `description`, `organization` (org id or subdomain), `visibility`, `scopes`, and `script`. Request only the scopes the code actually uses — installers see them.

The manifest also declares `blocks`, installer-facing `configurations` (account-level and site-level property schemas rendered as a settings form), and `secrets` (e.g. `CLIENT_ID: ${{ env.CLIENT_ID }}`, loaded at publish time — use `dotenv-cli` so `gitbook integration publish` sees your `.env`).

Full field-by-field schema, scope list, and configuration property types: `references/manifest.md`. Read it whenever you're editing the manifest beyond the basics.

## The development loop

The loop has a non-obvious order — **publish comes before local development**:

1. **Prerequisites.** Node 18+, a personal access token from https://app.gitbook.com/account/developer, and the CLI: `npm install @gitbook/cli -g`, then authenticate with `gitbook auth --token <token>` (or `gitbook auth` to be prompted). Use a token, not `gitbook login`: browser (OAuth) sign-in can't publish or unpublish integrations and doesn't work in CI, SSH, or agent sandboxes. If you already ran `gitbook login`, run `gitbook logout` first. The CLI also reads a `GITBOOK_TOKEN` environment variable. If a token needs to be pasted into the conversation, export it to the environment and never echo it back or commit it.
2. **Scaffold.** `gitbook integration new [dir]` — prompts for name, title, organization, and scopes.
3. **Publish once.** `gitbook integration publish` in the project root. This registers the integration (private by default) and prints an install link.
4. **Install it** into at least one space or site via that link. Local dev doesn't work until it's installed somewhere.
5. **Develop**, once the user has agreed (next section). `gitbook integration dev` serves the installed integration from local code instead of the published version, rebuilding on every change. Interact with it in the GitBook editor, not at the server URL. UI changes need a browser refresh; disable browser caching for a smoother loop. Logs surface in the *browser* console or your terminal depending on where the code runs — check both before concluding logging is broken. Stop it with Ctrl+C when done.
6. **Re-publish** with `gitbook integration publish` whenever you want the hosted version updated. `gitbook integration unpublish` removes it. Before publishing, `gitbook integration check` validates the build, and `gitbook integration tail` prints the integration's execution logs.

Note the singular/plural split: `gitbook integration` (singular) is the authoring group; `gitbook integrations` (plural) is the raw API group for listing, inspecting and installing integrations already on GitBook.

CLI command reference (including `gitbook whoami` and `gitbook openapi publish`): `references/manifest.md`.

## Before running `gitbook integration dev`

`dev` is not a local-only command. After building, it:

- **Opens a Cloudflare quick tunnel**: a public `https://….trycloudflare.com` URL that reaches the user's machine. On first use it downloads `cloudflared` (pinned version, SHA-256 checked) to the user data folder.
- **Routes integration events to it.** By default, events from the installations in the user's organization; with `--all`, from *every* installation of the integration, including other organizations'. Those events run against the published integration's real environment: its secrets, the installation's API tokens, installer configuration and content.
- **Ends the session after a set time**: 15 minutes, 1 hour (the default) or no expiry, chosen at the prompt or with `--expiry <duration>` (`15m`, `1h`, anything from `1m` to `24h`, or `never`). When the time is up the CLI stops itself, and GitBook routes events back to the published integration even if the CLI was killed. With no expiry, the session lasts until the CLI ends it, so a killed CLI leaves events routed to the dead tunnel. Ctrl+C ends a session at once.

The traffic is encrypted end to end: each session registers a random 256-bit key with GitBook, and GitBook encrypts every request to the tunnel with it (AES-256-GCM, covering the event, the installation's secrets and the request headers). A proxy on `127.0.0.1` decrypts it, passes it to the dev server and encrypts the response, so Cloudflare (or your own tunnel provider) sees only ciphertext and can't read, alter or forge either direction. The proxy returns 401 for anything it can't decrypt with this session's key, a request whose timestamp is more than 5 minutes off, or a replay. The secrets are still decrypted on the machine, and the tunnel is still a public endpoint into it, and some organizations' security policies forbid it. To use the company's own tunnel instead, pass `--tunnel-url <https url>` (and `--port <port>` to fix the local port that tunnel must reach).

After building, the CLI prints:

```
gitbook integration dev will:
  • Open a public Cloudflare tunnel to this machine
  • Route integration events from your organization to it

GitBook encrypts every event with a key only this session holds, so Cloudflare can't read it.
The local dev server behind this tunnel rejects any request it can't decrypt.
```

With `--tunnel-url`, the first bullet reads "Route traffic from <url> to this machine" and "Cloudflare" becomes "your tunnel provider"; with `--all`, the second reads "Route integration events from all installations of <integration> to it". It then asks "End the session after" (15 minutes, 1 hour preselected, or No expiry; skipped with `--expiry`) and "Continue?" ("Continue for all installations?" with `--all`). `--yes` skips both questions, with a 1-hour session unless `--expiry` says otherwise; without it, a non-interactive run (no TTY, or `CI` set) is refused. An agent's shell is non-interactive, so:

- **Ask the user first, every time.** Explain in plain words what `dev` will open and which events and secrets will reach this machine, and get an explicit yes for this run. A request to "test it locally" or "start the dev server" is not that yes: explain, then ask.
- **Prefer that the user runs it themselves** in their own terminal, where they see the CLI's own prompt and keep the session in front of them.
- **Never pass `--yes` on the user's behalf.** Pass it only after the user has explicitly approved this run after hearing what it does. When you do, also pass `--expiry` explicitly (`1h`, or `15m` for a quick check) and tell the user when the session will end; never pass `--expiry never` unless the user asked for no expiry. Never pass `--all` unless the user asked for events from all installations, and approval for one run doesn't carry over to the next.
- **If the user declines, or their organization doesn't allow tunnels**, don't look for a way round it: offer `--tunnel-url` with a tunnel they control, or the publish → test loop (`gitbook integration publish` to a private integration, then `gitbook integration tail` for logs).

## Runtime: fetch, events, environment, OAuth

Details and full tables live in `references/runtime.md` — read it when writing event handlers, OAuth flows, or anything touching `context.environment`. The essentials:

- **`fetch`** handles incoming HTTP requests to the integration's public endpoint using standard Fetch API `Request`/`Response` objects. Outgoing HTTP is plain `fetch` too.
- **`events`** maps event names (`installation_setup`, `space_installation_setup`, `space_view`, `ui_render`, `space_content_updated`, `space_visibility_updated`, `space_gitsync_started`, `space_gitsync_completed`) to handlers. Some events require matching scopes.
- **`context.environment`** exposes `apiEndpoint`, `apiTokens`, installation info (space, status, per-installation `configuration` values entered by the installer), `secrets`, and public URLs (`environment.integration.urls.publicEndpoint`).
- **OAuth** against an external provider is a fixed pattern: a `button`-type configuration property whose `callback_url` routes to a `createOAuthHandler({...})` in your fetch handler, with client id/secret coming from `secrets`. Don't hand-roll the redirect/token exchange.
- **Calling the GitBook API from inside the integration**: use `context.api` (an authenticated `@gitbook/api` client) rather than constructing your own client from raw tokens.

## ContentKit: building the UI

ContentKit is the component vocabulary `render` can return: layout (`block`, `vstack`, `hstack`, `divider`), display (`box`, `card`, `text`, `image`, `markdown`), and interactive elements (`button`, `textinput`, `select`, `switch`, `checkbox`, `radio`, `codeblock`, `webframe`, `modal`). Interactivity model in one line: inputs bind their value to a `state` key; buttons dispatch actions; your `action` reducer returns new state; GitBook re-renders.

Read `references/contentkit.md` before writing any component beyond a trivial button — it has the full prop tables plus the patterns that are hard to guess: dynamic state binding for live previews, webframe `postMessage` communication, modals with `returnValue`, persisting props with `@editor.node.updateProps`, link unfurling via `@link.unfurl` + `urlUnfurl` manifest patterns, and markdown code-block serialization of blocks.

## Publishing and sharing

Visibility in the manifest controls reach:

- `private` (default) — installable only by members of the owning org. Right for internal tools; stay here during development.
- `unlisted` — installable by any org, but only via the shared install link. Right for sharing with specific customers or beta testers.
- `public` — installable by anyone; required before submitting to the integration marketplace (which is a separate review process — see GitBook's "submit your app for review" docs).

Re-run `gitbook integration publish` after changing visibility. Before suggesting `public`, sanity-check the manifest is presentable: `icon`, `summary` (Markdown, ≤2048 chars), `previewImages` (1600×800), `categories`, `externalLinks`.

## Working style

- **Scaffold with the CLI rather than by hand** when starting fresh — `gitbook integration new` wires up the manifest, TypeScript config, and `@gitbook/runtime` versions correctly.
- **Trace a block's id chain** (manifest `blocks[].id` ↔ `componentId`) whenever a component misbehaves.
- **Keep secrets out of the manifest file itself** — always the `${{ env.X }}` indirection, never literal values.
- **Never start `gitbook integration dev` unasked**, and never with `--yes` or `--all` unless the user approved exactly that. It opens a tunnel to their machine (see "Before running `gitbook integration dev`").
- **When the user's goal is content or site automation from *outside* GitBook** (scripts hitting the REST API, CI pipelines), an integration may be the wrong tool — the plain API with a personal token is simpler. Integrations earn their keep when code must run *inside* GitBook: blocks, config UI, event reactions, OAuth on behalf of installers.

## References

- `references/manifest.md` — every `gitbook-manifest.yaml` field, all scopes, configuration property types, secrets, CLI command reference, installation/configuration flow.
- `references/runtime.md` — `createIntegration` / `createComponent` / `createOAuthHandler` signatures, event catalog, `context.environment` shape, HTTP in and out.
- `references/contentkit.md` — full component reference with props, built-in actions, and interactivity recipes (dynamic binding, webframes, modals, unfurling, markdown serialization).
