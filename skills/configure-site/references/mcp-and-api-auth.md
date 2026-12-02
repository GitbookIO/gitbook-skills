# Connecting to the GitBook API and MCP servers

How agents reach the GitBook workspace MCP server and the REST API. Verified against the live docs (gitbook.com/docs) and the workspace MCP in Nov 2026.

## Workspace MCP (read/write)

- URL: `https://mcp.gitbook.com/mcp`. Streamable HTTP only (not stdio or SSE).
- Sign-in is OAuth: the client handles it, so don't add a bearer header.
- Claude Code: `claude mcp add --transport http gitbook-mcp https://mcp.gitbook.com/mcp`, then `/mcp` to sign in.
- Codex: `codex mcp add gitbook-mcp --url https://mcp.gitbook.com/mcp`.
- It exposes a small set of curated tools (for example `list_sites`, `get_site_structure`, `get_page`, `create_change_request`, `submit_or_merge_change_request`, `get_usage_guide`) plus `search`, `describe_operation` and `invoke_operation`. Anything else in the REST API is reached by finding its operation id with `search`, inspecting it with `describe_operation`, and running it with `invoke_operation`. Operations can be public or irreversible (publishing a site, merging a change request), so confirm first.
- `get_usage_guide` with topic `onboarding` is a cheap read-only call to confirm the connection works.

## REST API

- Base URL: `https://api.gitbook.com/v1`. The same operations as the MCP server, and a few it doesn't expose.
- It requires a GitBook personal access token, created at https://app.gitbook.com/account/developer. See https://gitbook.com/docs/developers/gitbook-api/authentication.
- **Never** write a token to a file, echo it back, or commit it.

## Published-docs MCP (read-only)

Every published GitBook site serves its own read-only MCP at `{site-url}/~gitbook/mcp` (for example `https://gitbook.com/docs/~gitbook/mcp`). It only exposes already-published content and is a different server from the workspace MCP.
