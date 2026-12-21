# Interactive buttons: homepage Ask AI input

Temporary technical reference until the shared block instructions cover these capabilities. Source: [official landing page Markdown](https://github.com/GitbookIO/gitbook-templates/blob/main/landing-page/README.md) and editor feedback.

## Required homepage configuration

Create a native button in the page body immediately after the title and description. Set action to Ask AI, leave the question value empty, use the GitBook Assistant icon, label it `Ask a question...`, and select Large size in the editor. Put it alone in a paragraph; verify that it renders as a full-width input, not a compact CTA. The editor disables variant selection for actions without a value. Do not confuse this with the site header search setting.

Exact markup from the template (keep the query absent):

```html
<button type="button" class="button primary" data-action="ask" data-icon="gitbook-assistant">Ask a question...</button>
```

For suggested questions, use secondary buttons with a nonempty query:

```html
<button type="button" class="button secondary" data-action="ask" data-query="How do I get started?" data-icon="rocket-launch">Get started</button>
```

Adapt questions to actual product content. If AI is unavailable, configure the native Open search action with an empty query instead. Other editor actions include Open URL and Select content; do not assume they use the same serialization.

The template markup above does not explicitly serialize Large size or full width. Use supported editor/tool settings for these properties; do not invent HTML attributes. Read back the saved block and inspect the rendered page when possible. If the editing interface cannot set the action, size or layout, report the exact blocker; do not silently substitute a URL button or fake input. The internal button prompt currently documents URL buttons and icons but omits these interactive actions; this reference fills that knowledge gap, not any missing tool capability.
