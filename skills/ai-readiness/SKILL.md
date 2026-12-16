---
name: ai-readiness
metadata:
  version: "1.0"
description: Check or fix GitBook documentation so AI assistants, coding agents, and other LLM retrieval systems can find it, read it, and quote it accurately. Use when someone asks whether docs are AI-ready or LLM-ready, how agents see a published docs site, why an assistant gives wrong answers from the docs, or to audit or fix pages, a folder, or a whole site for AI readability. Runs site checks on a published site (llms.txt, Markdown output, status codes, full-text export, MCP server, ask), page checks on source Markdown, and an answerability test, using two bundled scripts so counts are repeatable. Reports fails in order of agent traffic where analytics are available, and says which fixes belong to the writer and which to the platform. Built for docs published with GitBook. On other platforms it runs the checks that apply anywhere and marks the rest N/A.
---

# AI readiness check

AI assistants answer questions from documentation by retrieving chunks of a page, not the whole page. Agents also skip navigation: they pick pages from an index such as `llms.txt`, a search result, or a URL they remember.

Documentation is AI-ready when three things hold:

- The published site serves agents a complete index, clean Markdown, correct status codes, and a working way to ask.
- Every page can be chosen from its title and description alone.
- The facts an agent needs are plain, quotable text, not locked in an image or an unlabeled link.

## Choose the scope

| Request | Run |
|---------|-----|
| One page or a few pages | Page checks, by reading. |
| A folder, space, or repository | Page checks with `scripts/page_checks.py`. |
| A published site URL | Site checks with `scripts/site_checks.py`, then the answerability test. |
| Source and a published URL | Everything. Start with the site checks: they find the largest problems. |

Both scripts need Python 3.8 or later and nothing else. If Python is not available, run the same checks by hand from the tables below.

This skill is built for docs published with GitBook. Both scripts detect GitBook and say which platform they found on the first lines of their output. For anything else, see "Docs that are not on GitBook".

## Site checks

Run these when you have the URL of a published site:

```bash
python3 scripts/site_checks.py https://docs.example.com --ask "A question the docs should answer"
```

The script sends requests to that site only, without credentials, the way an outside agent would. It prints what each surface returned.

| Check | What passes | What to look for |
|-------|-------------|------------------|
| Index | `llms.txt` exists and every page entry has a description. | The index can be nested: on GitBook, `llms.txt` links to one `llms.txt` per section. Count entries across all of them, once per page. |
| Markdown output | The Markdown served for a page is clean. | Raw HTML such as `<table>`, `<select>`, or `<button>`, and blocks that lose their content. Check the most-read pages, not only the first few in the index. |
| Missing pages | A missing page returns a 404 in every format. | A 200 with a "not found" body fails: an agent reads the status and believes the page exists. |
| Redirects | Moved pages redirect in every format. | Take old URLs from analytics or the redirect list. Request each as HTML and with `.md`. |
| Full-text export | Every part of `llms-full.txt` is under about 1 MB. | Larger parts exceed most context windows. |
| MCP server | The server responds and lists its tools. | On GitBook, the server is at `<site>/~gitbook/mcp`. |
| Ask responds | Each way of asking the site a question returns an answer. | The ask URL that `llms.txt` advertises and the MCP ask tool can fail separately. Test both, and test them before the answerability test. |
| Crawler rules | `robots.txt` matches the owner's intent. | Report the `Content-Signal` line and any blocked AI agents. Nothing here passes or fails: ask the owner. A docs site under a path can differ from the root domain. |

Notes on site checks:

- **Generated reference pages.** Index entries for pages generated from an OpenAPI specification often have no description. Report them apart from written pages, because no page edit fixes them.
- **Who fixes it.** Status codes, export size, Markdown rendering of blocks, and the ask surfaces belong to the platform. Descriptions, redirects for moved pages, and crawler rules belong to the docs owner. Say which in the report.
- **Signed-in results differ.** If someone cannot reproduce a fail, check whether they are testing while signed in.

## Page checks

Run these against the source Markdown:

```bash
python3 scripts/page_checks.py <docs-root> --site-url https://docs.example.com --json findings.json
```

The script treats every folder that holds a `SUMMARY.md` as a space and prints one column per space. Use `--exclude 'changelog/*'` to skip a folder. To also test the absolute links it finds, pass the file to the site script: `python3 scripts/site_checks.py <site> --links findings.json`.

### Checks

A fail on one of these costs an agent an answer.

| Check | What passes | Why it matters |
|-------|-------------|----------------|
| Description | Frontmatter has a `description` that states what the page covers. It is not empty, not a placeholder, and not a repeat of the title. | Agents see the description in `llms.txt` and in search results before they decide to fetch the page. |
| Opening | The Markdown an agent receives starts with a sentence that says what the page covers. GitBook prints the description under the title, so a page with a description passes. Without one, a page that opens with an image, a hint, or a heading fails. | The opening chunk is the one most often retrieved. |
| Body content | The page has body content. A page with only a title, or under about 30 words, fails unless it holds cards, an API reference block, or an include. | Stub pages appear in the index, and an agent that fetches one gets nothing. |
| Values as text | Technical values (field names, paths, limits, defaults) appear in prose or tables as literal text, not only in images. | Images are invisible to most retrieval. |
| Alt text | Every image has alt text that says what the image shows. Decorative images are the only exception. | Alt text is the only part of an image an agent can read. |
| Link text | Link text names the destination. "Here", "below", or "learn more" fails. | An agent cannot follow "below", and link text is how it decides what to fetch next. |
| Empty sections | No heading is immediately followed by another heading of the same or a higher level. | Empty sections produce empty chunks. |
| Complete tables | Data tables have a header row and no empty cells; a cell that would be empty says "None". Layout tables such as GitBook cards are skipped. | Agents read tables row by row and drop rows with gaps. |
| Broken links | Relative links resolve to a file, and absolute links to the same site return the page without a redirect. | Agents follow links literally. A link to a retired path costs a redirect or a dead end. |
| Listed in navigation | Every page is listed in `SUMMARY.md`. N/A when there is no `SUMMARY.md`. | Unlisted pages are not published. |
| Searchable title | The page title names the feature or task with the words readers search for. "Overview" or "Configuration" alone fails. | Keyword search ranks title matches first, and agents often search with one or two words. |

"Values as text" is not scripted. Read the pages that have images and no nearby table or list.

### Notes

The script also lists these. Each is a prompt to read, not a fail. Report a count only after sampling it, and say that it is approximate.

| Note | When it is a real problem |
|------|---------------------------|
| Short or long description | Under 50 characters is fine when the description is specific. Over 160 may be cut short in an index. |
| Generic headings | "Overview" or "Details" as a heading says nothing once cut from the page. Standard section names such as "FAQ", "Troubleshooting", and "Prerequisites" are fine, and search tools that return the page title with each section make this matter less. |
| Pronoun openers | A section whose first sentence opens with "It" or "This" and whose noun is in an earlier section. Most matches are false positives. |
| Long sections | Over about 300 words of prose under one heading is more likely to be split mid-thought. |
| Same-site absolute links | Absolute links are right for pages that agents read outside the site, such as published skill files. They are a problem only when the URL redirects or is missing, which the "Broken links" check covers. |
| Hidden pages | On GitBook, `hidden: true` removes a page from navigation only. Hidden pages are still served as Markdown, in `llms-full.txt`, and through the MCP server. Flag any that should not be readable by agents. |

Also read for blocks that hide content. Each tab, step, and expandable should make sense without the others, and tab titles should name the variant. Content inside a conditional block is invisible to an agent that carries no visitor claims, so flag facts that exist only there.

### What to leave out

- Translated copies of a space. Audit the source language.
- Changelogs and release notes. They are historical, and rewriting them changes the record.
- Generated API reference pages. Fix the specification, not the page.
- Asset folders, includes, and pages that are intentionally internal.

## Docs that are not on GitBook

The checks that apply to any docs site still run. The ones that depend on GitBook are N/A, never a fail. Say in the report that the site is not on GitBook and list what was not checked.

| Check | On other platforms |
|-------|--------------------|
| Index, Missing pages, Full-text export, Crawler rules | Run as written. |
| Markdown output | Runs when the index links to `.md` pages. Otherwise find out how the site serves Markdown and fetch pages by hand. |
| MCP server, Ask responds | N/A in the script, which knows only GitBook's addresses. If the site has its own MCP server or assistant, test it by hand. |
| Opening | A description does not count, because other platforms do not print it under the title. The first block of the page must be a paragraph. |
| Listed in navigation | N/A. The script reads `SUMMARY.md` only. |
| Hidden pages, blocks that hide content | Apply the idea, not the GitBook syntax. |
| Every other page check | Run as written. |

To override the detection, pass `--platform gitbook` or `--platform other` to either script.

## Answerability test

Page checks show whether a page is well formed. This test shows whether an agent gets the right answer.

- Pick the pages that matter most: the top pages by agent traffic, or the pages the writer names.
- For each page, write two or three questions the page exists to answer. Use the words a reader would use, not the page's own headings.
- Ask each question through the site: the ask URL in `llms.txt`, or the MCP server's ask tool.
- Pass if the answer is correct and cites the page. Fail if the answer is wrong, hedged, or cites a different page.

If "Ask responds" failed, do not skip this test. Report the outage first, because it outranks everything else in the report. Then run a weaker version with the MCP search tool: pass if the page is in the top three results for the question. Say in the report that the answers themselves were not tested.

A fail here outranks every page check. Trace it to its cause: a missing fact, a fact stated only in an image, or two pages that disagree.

## Order the work by agent traffic

If you can reach the site's analytics, use them before you report. On GitBook, the GitBook MCP server exposes them.

- **Pages agents read.** Markdown page requests and MCP page reads, by path.
- **What agents search for.** Search queries sent through MCP.
- **Questions that went unanswered.** Assistant questions that were not answered, or only partially.
- **Old URLs still requested.** Paths that get requests but no longer match a page. These are the URLs to test under "Redirects".

Report fails on the most-read pages first. Unanswered questions are content gaps: list them even when no existing page fails a check. Without analytics, say so and use the order under "How to report".

## How to report

For one to ten pages, produce one table per page with the check name, pass or fail, and the offending line for each fail.

For more than ten pages, lead with a summary:

- Anything that is broken for agents right now, such as an ask surface that returns an error.
- Site-check and answerability results, with who fixes each fail.
- One table with the number of pages failing each check, per space or folder. Keep notes in a separate table and mark them approximate.
- The ten pages that most need work, by agent traffic where known, with their fails.

Offer per-page tables for the rest on request. Say what you did not test.

List fixes in order of impact: site-check and answerability fails first; then Description, Body content, and Broken links; then Alt text, Values as text, and Link text; then the rest. If asked to fix, apply only the failing items and leave passing text alone.

Do not rewrite voice. Do not add marketing language. Do not invent facts to fill a description or alt text; derive them from the page body, and view the image before you describe it.
