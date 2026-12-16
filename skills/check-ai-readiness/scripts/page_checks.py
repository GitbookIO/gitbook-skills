#!/usr/bin/env python3
"""Page checks for the check-ai-readiness skill.

Reads documentation source (Markdown, GitBook-flavored or plain) and reports,
per space, how many pages fail each scriptable check. Python 3.8+, standard
library only, no network access.

    python3 page_checks.py <docs-root> [--site-url URL] [--exclude GLOB]... [--json FILE]

A "space" is any directory that holds a SUMMARY.md. With no SUMMARY.md under
<docs-root>, the root is treated as one space and "Listed in navigation" is
skipped.

Checks are fails. Notes are things to read before you call them a problem.
"""
import argparse
import collections
import fnmatch
import json
import os
import re
import sys
import urllib.parse

SKIP_DIRS = {".git", ".gitbook", ".github", "node_modules", "includes"}
GENERIC_TITLES = {
    "settings", "configuration", "overview", "introduction", "general", "setup",
    "faq", "reference", "other", "details", "untitled", "page", "more",
}
# Headings that say nothing once cut from the page. Standard section names such
# as "FAQ", "Troubleshooting", "Prerequisites" and "Next steps" are left alone.
EMPTY_HEADINGS = {
    "overview", "introduction", "details", "more", "other", "general", "notes",
    "note", "summary", "basics", "misc", "information", "info",
}
VAGUE_LINK = re.compile(
    r"\[(here|this|click here|below|above|see below|link|this page|this link|read more|learn more|more)\]\(",
    re.I,
)
PRONOUN = re.compile(
    r"^(It|This|They|These|Those|That)\b(?!\s+(page|guide|section|setting|feature|article|"
    r"tutorial|document|option|block|integration|skill|reference|table|example|step|endpoint|"
    r"method|quickstart)\b)"
)
NON_PARAGRAPH = ("#", "<figure", "![", "<img", "<table", "<div", "{% hint", "{% embed", "> ", ":::", "import ", "<Tabs")
STOPWORDS = set("a an the and or of for to in on with your you our my how what is are from by at as it its this that into".split())
CHECKS = [
    "Description", "Opening", "Body content", "Alt text", "Link text", "Empty sections",
    "Complete tables", "Broken links", "Listed in navigation", "Searchable title",
]
NOTES = [
    "Thin description", "Short description", "Long description", "Generic headings", "Pronoun openers",
    "Long sections", "Same-site absolute links", "Hidden pages",
]


def split_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end > 0:
            return text[4:end], text[end + 4:].lstrip("\n")
    return "", text


def description_of(frontmatter):
    match = re.search(r"^description:[ \t]*(.*(?:\n(?:[ \t]+.*|[ \t]*$))*)", frontmatter, re.M)
    if not match:
        return None
    value = re.sub(r"^[>|][-+]?\s*", "", match.group(1).strip())
    return " ".join(value.split()).strip("'\"") or None


def extra_words(description, title):
    """Words the description adds beyond the title, ignoring filler words."""
    def tokens(text):
        return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]
    in_title = set(tokens(title))
    stems = {w.rstrip("s") for w in in_title}
    return [w for w in tokens(description) if w not in in_title and w.rstrip("s") not in stems]


def count_words(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\{%.*?%\}", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", text))


def find_spaces(root):
    spaces = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if "SUMMARY.md" in filenames:
            spaces.append(dirpath)
    return sorted(spaces) or [root]


def is_gitbook(root, spaces):
    """GitBook source has a SUMMARY.md, a .gitbook folder, or a GitBook config file."""
    if any(os.path.exists(os.path.join(space, "SUMMARY.md")) for space in spaces):
        return True
    for folder in [root] + spaces:
        for name in (".gitbook", ".gitbook.yaml", "gitbook-docs.yaml"):
            if os.path.exists(os.path.join(folder, name)):
                return True
    return False


def pages_in(space, spaces):
    nested = [s for s in spaces if s != space and s.startswith(space + os.sep)]
    for dirpath, dirnames, filenames in os.walk(space):
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and os.path.join(dirpath, d) not in nested
        ]
        for name in sorted(filenames):
            if name.endswith(".md") and name != "SUMMARY.md":
                yield os.path.join(dirpath, name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", help="docs repository or folder")
    parser.add_argument("--site-url", help="published site URL, used to spot absolute links to the same site")
    parser.add_argument("--exclude", action="append", default=[], metavar="GLOB",
                        help="path glob to skip, relative to the root (repeatable), e.g. 'changelog/*'")
    parser.add_argument("--json", metavar="FILE", help="write every finding to this file")
    parser.add_argument("--platform", choices=("auto", "gitbook", "other"), default="auto",
                        help="gitbook applies GitBook rules; auto (default) detects it from the source")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    site = args.site_url.rstrip("/") if args.site_url else None
    spaces = find_spaces(root)
    gitbook = args.platform == "gitbook" or (args.platform == "auto" and is_gitbook(root, spaces))
    findings = collections.defaultdict(list)          # check or note -> [(page, detail)]
    counts = collections.defaultdict(collections.Counter)  # space -> check -> pages
    same_site_links = set()
    excluded = [0]

    for space in spaces:
        label = os.path.relpath(space, root)
        label = "(root)" if label == "." else label
        summary_path = os.path.join(space, "SUMMARY.md")
        listed = None
        if os.path.exists(summary_path):
            summary = open(summary_path, encoding="utf-8").read()
            listed = {
                os.path.normpath(urllib.parse.unquote(p.split("#")[0]))
                for p in re.findall(r"\]\(<?([^)>\s]+\.md)", summary)
            }

        for path in pages_in(space, spaces):
            page = os.path.relpath(path, root)
            if any(fnmatch.fnmatch(page, glob) for glob in args.exclude):
                excluded[0] += 1
                continue
            counts[label]["(pages)"] += 1
            seen = set()

            def record(name, detail=""):
                findings[name].append((page, detail))
                if name not in seen:
                    seen.add(name)
                    counts[label][name] += 1

            text = open(path, encoding="utf-8", errors="replace").read()
            frontmatter, body = split_frontmatter(text)
            prose = re.sub(r"```.*?```", "\n⟦code⟧\n", body, flags=re.S)
            has_code = "⟦code⟧" in prose
            title_match = re.search(r"^# (.+)$", prose, re.M)
            title = title_match.group(1).strip() if title_match else ""
            if not title:
                fm_title = re.search(r"^title:[ \t]*(.+)$", frontmatter, re.M)
                title = fm_title.group(1).strip().strip("'\"") if fm_title else ""
            after_title = prose[title_match.end():] if title_match else prose

            if re.search(r"^hidden:\s*true", frontmatter, re.M):
                record("Hidden pages")

            # Description
            description = description_of(frontmatter)
            if not description:
                record("Description", "missing")
            elif description.lower().strip(". ") == title.lower().strip(". "):
                record("Description", "repeats the title")
            elif re.search(r"\b(mock page|lorem ipsum|todo|tbd|placeholder)\b", description, re.I):
                record("Description", "placeholder: " + description[:60])
            elif len(extra_words(description, title)) < 3:
                record("Thin description", description)
            elif len(description) < 50:
                record("Short description", description)
            elif len(description) > 160:
                record("Long description", "%d characters" % len(description))

            # Opening: what an agent reads first. On GitBook a description counts, because
            # GitBook prints it under the title in the Markdown it serves.
            first_lines = [line.strip() for line in after_title.split("\n") if line.strip()]
            printed = bool(description) and gitbook
            if not printed and first_lines and first_lines[0].startswith(NON_PARAGRAPH):
                record("Opening", first_lines[0][:60])

            # Body content
            words = count_words(re.sub(r"^#+ .*$", "", after_title, flags=re.M))
            generated = re.search(r'data-view="cards"|\{% (openapi|openapi-operation|content-ref|embed|include)\b', body)
            has_table = bool(re.search(r"^\|.*\|[ \t]*$", prose, re.M)) or "<table" in body
            if words < 30 and not generated and not has_code and not has_table:
                record("Body content", "%d words" % words)

            # Headings and sections
            headings = [
                (m.start(), m.end(), len(m.group(1)), m.group(2).strip())
                for m in re.finditer(r"^(#{2,6}) (.+)$", prose, re.M)
            ]
            for i, (start, end, level, heading) in enumerate(headings):
                clean = re.sub(r"<[^>]+>|[*_`]", "", heading).strip()
                section_end = headings[i + 1][0] if i + 1 < len(headings) else len(prose)
                section = prose[end:section_end]
                if clean.lower().rstrip(":?") in EMPTY_HEADINGS:
                    record("Generic headings", clean)
                if i + 1 < len(headings) and not section.strip() and headings[i + 1][2] <= level:
                    record("Empty sections", clean)
                section_words = count_words(re.sub(r"^\|.*$", "", section, flags=re.M))
                if section_words > 300:
                    record("Long sections", "%s (%d words)" % (clean, section_words))
                lines = [line.strip() for line in section.split("\n") if line.strip()]
                if lines and PRONOUN.match(lines[0]):
                    record("Pronoun openers", "%s: %s" % (clean, lines[0][:60]))

            # Complete tables. Card and other layout tables are skipped.
            for table in re.findall(r"((?:^\|.*\|[ \t]*$\n?){3,})", prose, re.M):
                rows = [r for r in table.strip().split("\n") if not re.match(r"^\|[\s:|-]+\|$", r)]
                if any(re.search(r"\|\s*\|", r) for r in rows[1:]):
                    record("Complete tables", rows[0][:60])
            for table in re.findall(r"<table(?![^>]*data-view=)[^>]*>.*?</table>", body, re.S):
                if re.search(r"<td[^>]*>\s*</td>", table):
                    record("Complete tables", "HTML table with an empty cell")

            # Link text
            for match in VAGUE_LINK.finditer(prose):
                record("Link text", match.group(0))

            # Alt text
            missing_alt = len(re.findall(r"!\[\]\(", prose))
            missing_alt += len(re.findall(r'<img(?![^>]*\balt="[^"]+")[^>]*>', prose))
            uncaptioned = len(re.findall(r"!\[\]\(", prose)) + len(re.findall(
                r'<figure>\s*<img(?![^>]*\balt="[^"]+")[^>]*>\s*(?:<figcaption>\s*(?:<p>\s*</p>)?\s*</figcaption>)?\s*</figure>', prose))
            if missing_alt:
                record("Alt text", "%d image(s) without alt text, %d of them with no caption either"
                       % (missing_alt, min(uncaptioned, missing_alt)))

            # Links
            linkable = re.sub(r"`[^`\n]*`", "", prose)  # paths in inline code are examples
            targets = re.findall(r"\]\(<?([^)>\s]+)", linkable) + re.findall(r'href="([^"]+)"', linkable)
            for target in targets:
                if site and (target == site or target.startswith(site + "/")):
                    if "/~" not in target:  # platform endpoints such as image resizing
                        same_site_links.add(target.split("#")[0].split("?")[0])
                    record("Same-site absolute links", target[:90])
                    continue
                bare = urllib.parse.unquote(target.split("#")[0].split("?")[0])
                if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|#|/|\{", target) or not bare:
                    continue
                if bare.endswith((".md", "/")) and not os.path.exists(
                    os.path.normpath(os.path.join(os.path.dirname(path), bare))
                ):
                    record("Broken links", target[:90])

            # Images that point at a file that is not there
            for image in re.findall(r"!\[[^\]]*\]\(<?([^)>\s]+)", linkable) + re.findall(r'<img[^>]*\bsrc="([^"]+)"', linkable):
                bare = urllib.parse.unquote(image.split("#")[0].split("?")[0])
                if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|/|\{", image) or not bare:
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), bare))):
                    record("Broken links", "missing image: " + image[:80])

            # Navigation
            if listed is not None and os.path.normpath(os.path.relpath(path, space)) not in listed:
                record("Listed in navigation")

            # Title
            if title and re.sub(r"[*_`]", "", title).strip().lower() in GENERIC_TITLES:
                record("Searchable title", title)

    labels = list(counts)
    total_pages = sum(counts[label]["(pages)"] for label in labels)
    if not total_pages:
        sys.exit("No Markdown pages found under %s" % root)
    width = max(26, max(len(label) for label in labels) + 2)

    def row(name):
        cells = "".join("%*d" % (width, counts[label][name]) for label in labels)
        total = sum(counts[label][name] for label in labels)
        print("%-26s%s%8d" % (name, cells, total))

    print("%d pages in %d space(s) under %s" % (total_pages, len(labels), root))
    if excluded[0]:
        print("Left out: %d page(s) matching %s" % (excluded[0], ", ".join(args.exclude)))
    print("Each number is a count of pages, not of findings. The JSON file lists every finding.")
    print("Source: %s\n" % ("GitBook" if gitbook else
          "not GitBook. A description does not count as the opening, and navigation is not checked."))
    print("%-26s%s%8s" % ("Pages failing", "".join("%*s" % (width, label[-(width - 2):]) for label in labels), "total"))
    row("(pages)")
    for name in CHECKS:
        if name == "Listed in navigation" and not any(
            os.path.exists(os.path.join(space, "SUMMARY.md")) for space in spaces
        ):
            print("%-26sN/A (no SUMMARY.md)" % name)
            continue
        row(name)
    print("\nNotes: read these before calling them problems")
    for name in NOTES:
        row(name)
    print("\nNot scripted: Values as text, and blocks that hide content. Read the pages.")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(
                {
                    "root": root,
                    "pages": total_pages,
                    "gitbook": gitbook,
                    "checks": {name: findings[name] for name in CHECKS},
                    "notes": {name: findings[name] for name in NOTES},
                    "same_site_links": sorted(same_site_links),
                },
                handle,
                indent=1,
            )
        print("Findings written to %s" % args.json)


if __name__ == "__main__":
    main()
