#!/usr/bin/env python3
"""Site checks for the check-ai-readiness skill.

Requests the agent-facing surfaces of one published docs site and prints what
each returned. Python 3.8+, standard library only. It sends requests to the
site you name, plus robots.txt at the root of the same host, and nowhere else.
It sends no credentials, the way an outside agent would.

    python3 site_checks.py <site-url> [--links FILE] [--ask QUESTION] [--page PATH]... [--samples N]

--links takes the JSON written by page_checks.py --json and requests every
same-site absolute link found in the source.
"""
import argparse
import collections
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

USER_AGENT = "ai-readiness-check/1.0"
AI_AGENTS = (
    "gptbot", "chatgpt-user", "oai-searchbot", "claudebot", "claude-user", "claude-searchbot",
    "anthropic-ai", "perplexitybot", "perplexity-user", "google-extended", "ccbot", "bytespider",
    "applebot-extended", "meta-externalagent", "amazonbot", "cohere-ai",
)
ENTRY = re.compile(r"^\s*[-*] \[([^\]]*)\]\(([^)\s]+)\)(.*)$", re.M)
NOT_FOUND = re.compile(r"^\s*(>.*\n\s*)*# (page )?not found", re.I)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def fetch(url, data=None, headers=None, timeout=60):
    """Return (status, headers, body). Redirects are reported, not followed."""
    request = urllib.request.Request(url, data=data, headers={"User-Agent": USER_AGENT, **(headers or {})})
    try:
        with OPENER.open(request, timeout=timeout) as response:
            return response.status, response.headers, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read().decode("utf-8", "replace")
    except Exception as error:  # DNS, TLS, timeout
        return 0, {}, str(error)


def same_site(url, site):
    return url == site or url.startswith(site + "/")


def check_index(site):
    print("\n== Index")
    status, _, body = fetch(site + "/llms.txt")
    if status != 200:
        print("FAIL  %s/llms.txt returned %s" % (site, status))
        parts = urllib.parse.urlsplit(site)
        if parts.path.strip("/"):
            root = "%s://%s/llms.txt" % (parts.scheme, parts.netloc)
            print("      %s returned %s" % (root, fetch(root)[0]))
        return []
    files = {site + "/llms.txt": body}
    queue = [body]
    while queue:
        for _, url, _ in ENTRY.findall(queue.pop()):
            if url.endswith("/llms.txt") and same_site(url, site) and url not in files and len(files) < 200:
                sub_status, _, sub_body = fetch(url)
                files[url] = sub_body if sub_status == 200 else ""
                if sub_status == 200:
                    queue.append(sub_body)
                else:
                    print("FAIL  nested index %s returned %s" % (url, sub_status))
    pages = {}
    for source, text in files.items():
        for title, url, rest in ENTRY.findall(text):
            if url.endswith("/llms.txt") or not same_site(url, site):
                continue
            described = bool(rest.strip().lstrip(":").strip())
            previous = pages.get(url)
            pages[url] = (title, described or bool(previous and previous[1]))
    bare = [url for url, (_, described) in pages.items() if not described]
    by_section = collections.Counter(url[len(site):].strip("/").split("/")[0] for url in bare)
    print("%d index file(s), %d page entries, %d without a description" % (len(files), len(pages), len(bare)))
    for section, count in by_section.most_common():
        print("  %5d  /%s" % (count, section))
    print(("FAIL" if bare else "PASS") + "  every page entry has a description")
    if bare:
        print("      Report generated reference pages (API operations) apart from written pages.")
    return list(pages)


def check_markdown(site, pages, samples, named):
    print("\n== Markdown output")
    named = [site + "/" + path.strip("/") + ("" if path.endswith(".md") else ".md") for path in named]
    picked = named or [url for url in pages if url.endswith(".md")][:samples]
    if not picked:
        print("N/A   no .md page URLs in the index. If the site serves Markdown another way, fetch pages by hand.")
        return
    for url in picked:
        status, headers, body = fetch(url)
        if "html" in (headers.get("Content-Type") or "").lower() or body.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
            print("%s  %s  returned HTML, not Markdown" % (status, url[len(site):]))
            continue
        tags = collections.Counter(
            tag.lower() for tag in re.findall(r"<(table|button|select|option|div|span|iframe|i|details|picture)\b", body)
        )
        detail = ", ".join("%s x%d" % item for item in tags.most_common()) or "no raw HTML"
        hidden_values = len(re.findall(r"<option[^>]*\blabel=", body))
        if hidden_values:
            detail += "  (%d value(s) only inside <option> attributes)" % hidden_values
        print("%s  %s  %s" % (status, url[len(site):], detail))
    if not named:
        print("      These are the first pages in the index. Pass --page for the pages that matter most.")
    print("      Raw HTML is a fail when it holds content: values in attributes, or a data table. Layout alone is a note.")


def check_missing(site):
    print("\n== Missing pages")
    path = "/ai-readiness-check-%s" % uuid.uuid4().hex[:10]
    html_status, _, _ = fetch(site + path)
    md_status, _, md_body = fetch(site + path + ".md")
    soft = md_status == 200 and bool(NOT_FOUND.match(md_body))
    accept_status, _, _ = fetch(site + path, headers={"Accept": "text/markdown"})
    print("%s  HTML  %s" % (html_status, path))
    print("%s  HTML address with Accept: text/markdown" % accept_status)
    print("%s  .md   %s%s" % (md_status, path + ".md", "  (200 with a not-found body)" if soft else ""))
    print(("PASS" if html_status == md_status == accept_status == 404 else "FAIL") + "  a missing page returns 404 in every format")


def check_export(site):
    print("\n== Full-text export")
    url, sizes = site + "/llms-full.txt", []
    while url and len(sizes) < 100:
        status, _, body = fetch(url, timeout=120)
        if status != 200:
            if not sizes:
                print("N/A   %s returned %s" % (url, status))
                return
            break
        sizes.append(len(body.encode("utf-8")))
        match = re.search(r"\[Next Page\]\(([^)\s]+)\)|^> Next part: (\S+)", body, re.M)
        url = (match.group(1) or match.group(2)) if match else None
    big = [size for size in sizes if size > 1_000_000]
    print("%d part(s): %s" % (len(sizes), ", ".join("%.2f MB" % (size / 1e6) for size in sizes)))
    print(("FAIL" if big else "PASS") + "  every part is under about 1 MB (%d over)" % len(big))


def mcp_call(site, method, params=None, request_id=1):
    payload = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        payload["params"] = params
    status, _, body = fetch(
        site + "/~gitbook/mcp",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
        timeout=120,
    )
    match = re.search(r"^data: (.*)$", body, re.M)
    try:
        return status, json.loads(match.group(1) if match else body)
    except ValueError:
        return status, {"error": {"message": body[:200]}}


def detect_gitbook(site):
    """A GitBook site says so in llms.txt, or answers at GitBook's MCP address."""
    status, _, index = fetch(site + "/llms.txt")
    if status == 200 and "published with GitBook" in index:
        return True
    mcp_status, reply = mcp_call(site, "initialize", {
        "protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "ai-readiness-check", "version": "1.0"},
    })
    return mcp_status == 200 and "result" in reply


def check_mcp(site, gitbook):
    print("\n== MCP server")
    if not gitbook:
        print("N/A   not a GitBook site, so there is no known MCP address to test.")
        print("      If the site has an MCP server, send it an initialize request by hand.")
        return []
    status, reply = mcp_call(site, "initialize", {
        "protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "ai-readiness-check", "version": "1.0"},
    })
    if status != 200 or "result" not in reply:
        print("N/A   no MCP server answered at %s/~gitbook/mcp (status %s)" % (site, status))
        return []
    info = reply["result"].get("serverInfo", {})
    _, listing = mcp_call(site, "tools/list", request_id=2)
    tools = [tool["name"] for tool in listing.get("result", {}).get("tools", [])]
    print("PASS  %s %s, tools: %s" % (info.get("name", "server"), info.get("version", ""), ", ".join(tools) or "none"))
    return tools


def check_ask(site, tools, question, gitbook):
    print("\n== Ask responds")
    if not gitbook:
        print("N/A   not a GitBook site. If the site has an assistant that agents can call, test it by hand.")
        return
    print("Question: %s" % question)
    _, _, index = fetch(site + "/llms.txt")
    if "?ask=" not in index:
        print("N/A   llms.txt does not advertise an ask URL")
    else:
        url = site + "/index.md?" + urllib.parse.urlencode({"ask": question})
        status, _, body = fetch(url, timeout=120)
        ok_url = status == 200 and len(body.strip()) > 80 and not NOT_FOUND.match(body)
        print("%s  ask URL  %s" % ("PASS" if ok_url else "FAIL", "answered, %d characters" % len(body) if ok_url
                                 else "status %s: %s" % (status, " ".join(body.split())[:120])))
    ask_tool = next((tool for tool in tools if "ask" in tool.lower()), None)
    if not ask_tool:
        print("N/A   no ask tool on the MCP server")
        return
    _, reply = mcp_call(site, "tools/call", {"name": ask_tool, "arguments": {"question": question}}, request_id=3)
    result = reply.get("result", {})
    text = " ".join(part.get("text", "") for part in result.get("content", []) if isinstance(part, dict))
    failed = bool(result.get("isError")) or "error" in reply or not text.strip()
    message = text or reply.get("error", {}).get("message", "no content")
    print("%s  MCP %s  %s" % ("FAIL" if failed else "PASS", ask_tool,
                             " ".join(message.split())[:120] if failed else "answered, %d characters" % len(text)))


def check_robots(site):
    print("\n== Crawler rules")
    parts = urllib.parse.urlsplit(site)
    urls = [site + "/robots.txt"]
    if parts.path.strip("/"):
        urls.append("%s://%s/robots.txt" % (parts.scheme, parts.netloc))
    for url in urls:
        status, headers, body = fetch(url)
        if status in (301, 302, 307, 308) and headers.get("Location"):
            target = urllib.parse.urljoin(url, headers["Location"])
            if urllib.parse.urlsplit(target).netloc != parts.netloc:
                print("%s  %s redirects to another host (%s). Not followed." % (status, url, target))
                continue
            url = target
            status, _, body = fetch(url)
        if status != 200:
            print("%s  %s" % (status, url))
            continue
        signals = re.findall(r"^Content-Signal:\s*(.+)$", body, re.M | re.I)
        blocked, agent = [], None
        for line in body.splitlines():
            key, _, value = line.partition(":")
            if key.strip().lower() == "user-agent":
                agent = value.strip().lower()
            elif key.strip().lower() == "disallow" and value.strip() == "/" and agent in AI_AGENTS:
                blocked.append(agent)
        print("%s  %s" % (status, url))
        print("      Content-Signal: %s" % ("; ".join(signals) or "none"))
        print("      AI agents blocked: %s" % (", ".join(sorted(set(blocked))) or "none"))
    print("      Nothing here passes or fails. Ask the owner whether the values are intended.")


def check_links(site, path):
    print("\n== Same-site absolute links in the source")
    with open(path, encoding="utf-8") as handle:
        links = [link for link in json.load(handle).get("same_site_links", []) if same_site(link, site)]
    bad = 0
    for link in links:
        status, headers, body = fetch(link)
        if status in (301, 302, 303, 307, 308):
            bad += 1
            print("%s  %s -> %s" % (status, link[len(site):], headers.get("Location", "?")))
        elif status != 200 or NOT_FOUND.match(body):
            bad += 1
            print("%s  %s%s" % (status, link[len(site):], "  (not-found body)" if status == 200 else ""))
    print("%d link(s) requested, %d redirect or miss" % (len(links), bad))
    print(("FAIL" if bad else "PASS") + "  links in the source point at live URLs")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site", help="published site URL, e.g. https://docs.example.com")
    parser.add_argument("--links", metavar="FILE", help="JSON from page_checks.py --json")
    parser.add_argument("--ask", metavar="QUESTION", default="What is this documentation about?",
                        help="question for the ask check")
    parser.add_argument("--page", action="append", default=[], metavar="PATH",
                        help="page path to fetch as Markdown (repeatable), e.g. publish/custom-domain")
    parser.add_argument("--samples", type=int, default=5, help="pages to fetch as Markdown (default 5)")
    parser.add_argument("--platform", choices=("auto", "gitbook", "other"), default="auto",
                        help="auto (default) detects a GitBook site; other marks GitBook-only surfaces N/A")
    args = parser.parse_args()
    site = args.site.rstrip("/")
    if not re.match(r"https?://", site):
        sys.exit("Give the full site URL, starting with https://")

    # A site that moved (for example to www) redirects every path. Follow that once, up front.
    for _ in range(3):
        status, headers, _ = fetch(site + "/llms.txt")
        target = urllib.parse.urljoin(site + "/llms.txt", headers.get("Location") or "") if status in (301, 302, 307, 308) else ""
        if not target.endswith("/llms.txt") or target == site + "/llms.txt":
            break
        print("Note: %s redirects to %s. Checking that address." % (site, target[:-len("/llms.txt")]))
        site = target[:-len("/llms.txt")]

    print("Site checks for %s (requests sent as %s, no credentials)" % (site, USER_AGENT))
    if args.platform == "auto":
        gitbook = detect_gitbook(site)
    else:
        gitbook = args.platform == "gitbook"
    print("Platform: %s" % ("GitBook" if gitbook else
          "not GitBook. Checks for GitBook-only surfaces are N/A, not fails."))
    pages = check_index(site)
    check_markdown(site, pages, args.samples, args.page)
    check_missing(site)
    check_export(site)
    tools = check_mcp(site, gitbook)
    check_ask(site, tools, args.ask, gitbook)
    check_robots(site)
    if args.links:
        check_links(site, args.links)
    print("\nNot scripted: redirects for old URLs. Take old paths from analytics or the redirect list.")


if __name__ == "__main__":
    main()
