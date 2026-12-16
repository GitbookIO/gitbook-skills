---
name: check-ai-readiness
metadata:
  version: "1.0"
description: Check or fix GitBook documentation so AI assistants, coding agents, and other LLM retrieval systems can find it, read it, and quote it accurately. Use when someone asks whether docs are AI-ready or LLM-ready, how agents see a published docs site, why an assistant gives wrong answers from the docs, or to audit or fix pages, a folder, or a whole site for AI readability. Runs site checks on a published site (llms.txt, Markdown output, status codes, full-text export, MCP server, ask), page checks on source Markdown, and an answerability test, using two bundled scripts so counts are repeatable. Reports fails in order of agent traffic where analytics are available, and says which fixes belong to the writer and which to the platform. For docs published with GitBook. For docs on any other platform, use the platform-neutral ai-readiness skill in GitbookIO/docs-skills.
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
| A folder, space, or repository | Page checks with the [page checks script (`page_checks.py`)](https://github.com/GitbookIO/gitbook-skills/blob/main/skills/check-ai-readiness/scripts/page_checks.py). |
| A published site URL | Site checks with the [site checks script (`site_checks.py`)](https://github.com/GitbookIO/gitbook-skills/blob/main/skills/check-ai-readiness/scripts/site_checks.py), then the answerability test. |
| Source and a published URL | Everything. Start with the site checks: they find the largest problems. |
| "The assistant gives wrong answers about X" | The answerability test, starting from the questions. See "Diagnose wrong answers". |

Say what you could not run. With a URL and no source, skip the page checks and say so. With a folder and no URL, skip the site checks, say so, and ask for the URL.

Both scripts need Python 3.8 or later and nothing else. If Python is not available, run the same checks by hand from the tables below.

The commands in this skill run from the skill's folder, where the scripts sit in `scripts/`. If you installed the skill, they are already there. If you are reading this page on its own, download them first:

```bash
mkdir -p scripts
curl -fsSL -o scripts/page_checks.py https://raw.githubusercontent.com/GitbookIO/gitbook-skills/main/skills/check-ai-readiness/scripts/page_checks.py
curl -fsSL -o scripts/site_checks.py https://raw.githubusercontent.com/GitbookIO/gitbook-skills/main/skills/check-ai-readiness/scripts/site_checks.py
```

The source for both is in the [check-ai-readiness scripts folder on GitHub](https://github.com/GitbookIO/gitbook-skills/tree/main/skills/check-ai-readiness/scripts).

This skill is for docs published with GitBook. It builds on the page checks in the platform-neutral `ai-readiness` skill in [GitbookIO/docs-skills](https://github.com/GitbookIO/docs-skills), and adds what only a GitBook site has: the nested index, Markdown output, the MCP server, ask, and analytics. For docs on another platform, use that skill instead. See "Docs that are not on GitBook".

## Site checks

Run these when you have the URL of a published site:

```bash
python3 scripts/site_checks.py https://docs.example.com --ask "A question the docs should answer"
```

The script sends requests to that site, and to `robots.txt` at the root of the same host, without credentials, the way an outside agent would. It prints what each surface returned. Add `--page <path>` for each page you want fetched as Markdown; without it, the script takes the first few pages in the index.

| Check | What passes | What to look for |
|-------|-------------|------------------|
| Index | `llms.txt` exists and every page entry has a description. | The index can be nested: on GitBook, `llms.txt` links to one `llms.txt` per section. Count entries across all of them, once per page. |
| Markdown output | The Markdown served for a page keeps its content as text. | Raw HTML is a fail when it holds content: values inside tag attributes, or a data table. Layout HTML alone is a note. Check the pages that matter most, not only the first few in the index. |
| Missing pages | A missing page returns a 404 in every format. | The script tests the HTML address, the `.md` address, and the HTML address with `Accept: text/markdown`. A 200 with a "not found" body fails: an agent reads the status and believes the page exists. |
| Redirects | Moved pages redirect in every format. | Take old URLs from analytics or the redirect list. Request each as HTML and with `.md`. With neither source, report it as not tested. |
| Full-text export | Every part of `llms-full.txt` is under about 1 MB. | Larger parts exceed most context windows. |
| MCP server | The server responds and lists its tools. | On GitBook, the server is at `<site>/~gitbook/mcp`. |
| Ask responds | Each way of asking the site a question returns an answer. | The ask URL that `llms.txt` advertises and the MCP ask tool can fail separately. Test both, and test them before the answerability test. |
| Crawler rules | `robots.txt` matches the owner's intent. | Report the `Content-Signal` line and any blocked AI agents. Nothing here passes or fails: ask the owner. A docs site under a path can differ from the root domain. |

Notes on site checks:

- **Generated reference pages.** Index entries for pages generated from an OpenAPI specification often have no description. Report them apart from written pages, because no page edit fixes them.
- **Who fixes it.** Status codes, export size, Markdown rendering of blocks, and the ask surfaces belong to the platform. Descriptions, redirects for moved pages, and crawler rules belong to the docs owner. Say which in the report.
- **Signed-in results differ.** These checks run without credentials. A reader using the assistant on the site may get an answer when an outside agent gets an error, so say which one you tested. If someone cannot reproduce a fail, check whether they are testing while signed in.
- **Search output can differ from the page.** The text the MCP search tool returns for a page is not always the Markdown the page serves. Values held in card columns can be missing from search results even when they are in the `.md`. When an answer is wrong, compare the search result text with the source.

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
| Description | Frontmatter has a `description` that states what the page covers. It is not empty, not a placeholder, and not the title again with a few words added. | Agents see the description in `llms.txt` and in search results before they decide to fetch the page. |
| Opening | The Markdown an agent receives starts with a sentence that says what the page covers. GitBook prints the description under the title, so a page with a description passes. Without one, a page that opens with an image, a hint, or a heading fails. | The opening chunk is the one most often retrieved. |
| Body content | The page has body content. A page with only a title, or under about 30 words, fails unless it holds a code sample, a table, cards, an API reference block, or an include. | Stub pages appear in the index, and an agent that fetches one gets nothing. |
| Values as text | Technical values (field names, paths, limits, defaults) appear in prose or tables as literal text, not only in images. | Images are invisible to most retrieval. |
| Alt text | Every image has alt text that says what the image shows. Decorative images are the only exception. | Alt text is the only part of an image an agent can read. |
| Link text | Link text names the destination. "Here", "below", or "learn more" fails. So does a pointer with no link at all, such as "see our page about DNS". | An agent cannot follow "below", and link text is how it decides what to fetch next. |
| Empty sections | No heading is immediately followed by another heading of the same or a higher level. A heading followed by a code block is not empty. | Empty sections produce empty chunks. |
| Complete tables | Data tables have a header row and no empty cells; a cell that would be empty says "None". Layout tables such as GitBook cards are skipped. | Agents read tables row by row and drop rows with gaps. |
| Broken links | Relative links and image paths resolve to a file, and absolute links to the same site return the page without a redirect. | Agents follow links literally. A link to a retired path costs a redirect or a dead end. |
| Listed in navigation | Every page is listed in `SUMMARY.md`. N/A when there is no `SUMMARY.md`. | Unlisted pages are not published. |
| Searchable title | The page title names the feature or task with the words readers search for. "Overview" or "Configuration" alone fails. | Keyword search ranks title matches first, and agents often search with one or two words. |

"Values as text" is not scripted. To shortlist pages, start with the ones the script lists under "Alt text" as having images with no caption either, and with pages where a badge or icon image carries a fact, such as which plan a feature needs.

When reading a page:

- **Example content passes.** A page that documents tables or headings may show an empty cell or a bare heading on purpose.
- **Images with a caption.** An image with empty alt text and a real caption still fails "Alt text", but fix images with neither first.
- **GitBook mentions pass "Link text".** A page mention shows a slug in the source and the page title when published.
- **Hidden pages count.** A hidden page is still served to agents, so its fails are real fails.
- **The script counts pages, not findings.** Report the page counts from its table. The JSON file lists every finding.

### Notes

The script also lists these. Each is a prompt to read, not a fail. Report a count only after sampling it, and say that it is approximate.

| Note | When it is a real problem |
|------|---------------------------|
| Thin description | The description adds fewer than three words to the title. Read it: if an agent learns nothing beyond the title, it fails "Description". |
| Short or long description | Under 50 characters is fine when the description names what the page covers. Over 160 may be cut short in an index. |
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

Use the `ai-readiness` skill in [GitbookIO/docs-skills](https://github.com/GitbookIO/docs-skills) for the page checks. It applies to any Markdown docs.

Both scripts here detect the platform and print it on the first lines of their output. If you run them on a site that is not on GitBook, the checks that apply anywhere still run (index, missing pages, export size, crawler rules, and most page checks), and the GitBook-only ones are N/A, never a fail. Say in the report that the site is not on GitBook and list what was not checked. To override the detection, pass `--platform gitbook` or `--platform other`.

## Answerability test

Page checks show whether a page is well formed. This test shows whether an agent gets the right answer.

- Pick the pages that matter most: the top pages by agent traffic, or the pages the writer names.
- For each page, write two or three questions the page exists to answer. Use the words a reader would use, not the page's own headings.
- Ask each question through the site: the ask URL in `llms.txt`, or the MCP server's ask tool.
- Pass if the answer is correct and cites the page. Fail if the answer is wrong, hedged, or cites a different page.

If "Ask responds" failed, do not skip this test. Report the outage first, and say that it was tested without credentials. Then run a weaker version with the MCP search tool, which `tools/list` names (on GitBook, `searchDocumentation` with a `query`). Pass if the page, or a child page of it, is among the first three distinct pages returned. Say in the report that the answers themselves were not tested.

With no ask surface and no search tool, the test cannot run. Say so, and list the questions the source cannot answer as written.

Without analytics and without pages named by the writer, pick the pages for the main tasks the docs cover, and say that you chose them.

A fail here outranks every page check. Trace it to its cause: a missing fact, a fact stated only in an image, or two pages that disagree.

## Diagnose wrong answers

When the request is a symptom, such as wrong answers about plan limits, start from the questions, not from a page.

- Write five to ten questions on the topic in a reader's words, and ask each through the site.
- For each wrong or missing answer, find where the fact lives in the source. Search the source for the values and names involved, such as prices, limits, and plan names.
- Sort each fail into a cause: the fact is missing, the fact is only in an image or a tag attribute, two pages disagree, a hidden or outdated page is still served, or the fact is on a site the assistant does not read.
- For pages that disagree, quote both lines and ask which is right. Do not pick one.

Report only what bears on the topic. Skip the site-wide count tables.

## Order the work by agent traffic

If you can reach the site's analytics, use them before you report. On GitBook, the GitBook MCP server exposes them.

- **Pages agents read.** Markdown page requests and MCP page reads, by path.
- **What agents search for.** Search queries sent through MCP.
- **Questions that went unanswered.** Assistant questions that were not answered, or only partially.
- **Old URLs still requested.** Paths that get requests but no longer match a page. These are the URLs to test under "Redirects".

Report fails on the most-read pages first. Unanswered questions are content gaps: list them even when no existing page fails a check. Without analytics, say so. Rank pages by how many checks they fail, counting Description and Body content first.

## How to report

For one to ten pages, produce one table per page with the check name, pass or fail, and the offending line for each fail. If you also ran site checks, put them first.

For more than ten pages, lead with a summary:

- Anything that is broken for agents right now, such as an ask surface that returns an error.
- Site-check and answerability results, with who fixes each fail.
- One table with the number of pages failing each check, per space or folder. Keep notes in a separate table and mark them approximate.
- The ten pages that most need work, by agent traffic where known, with their fails.

Offer per-page tables for the rest on request. Say what you did not test.

List fixes in order of impact: site-check and answerability fails first; then Description, Body content, and Broken links; then Alt text, Values as text, and Link text; then the rest. If asked to fix, apply only the failing items and leave passing text alone.

Do not rewrite voice. Do not add marketing language. Do not invent facts to fill a description or alt text; derive them from the page body, and view the image before you describe it.
