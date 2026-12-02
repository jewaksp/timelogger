"""Publish the Markdown pages in docs/ to Confluence Cloud.

Publish (default): each page in the mkdocs.yml nav becomes one Confluence page.
The first H1 is the page title. A page with the same title is updated, otherwise it is created.

Review (--review N --base DIR): the pages of pull request N are published as review pages
under a page called "Review: PR #N". Text that differs from the pages in DIR is highlighted
in green.

Cleanup (--cleanup N): the review pages of pull request N are deleted.

Environment variables:
  CONFLUENCE_BASE_URL   for example https://example.atlassian.net
  CONFLUENCE_SPACE      the space key
  CONFLUENCE_EMAIL      the Atlassian account email
  CONFLUENCE_TOKEN      an Atlassian API token
  CONFLUENCE_PARENT_ID  optional: the ID of the parent page
  PR_TITLE, PR_URL      in review mode: shown on the review page
  GITHUB_OUTPUT         in review mode: the review page URL is written here as review_url
"""

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import markdown
import yaml
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(__file__))
from highlight import mark_changes, mark_with_span  # noqa: E402

REPO_URL = "https://github.com/jewaksp/timelogger"

parser = argparse.ArgumentParser()
parser.add_argument("--docs", default=str(Path(__file__).resolve().parent.parent / "docs"))
parser.add_argument("--review", type=int)
parser.add_argument("--base")
parser.add_argument("--cleanup", type=int)
args = parser.parse_args()

base_url = os.environ.get("CONFLUENCE_BASE_URL", "").rstrip("/")
space_key = os.environ.get("CONFLUENCE_SPACE", "")
email = os.environ.get("CONFLUENCE_EMAIL", "")
token = os.environ.get("CONFLUENCE_TOKEN", "")
parent_id = os.environ.get("CONFLUENCE_PARENT_ID", "")

if not all([base_url, space_key, email, token]):
    print("Confluence settings are missing. Skipping Confluence.")
    sys.exit(0)

auth = base64.b64encode(f"{email}:{token}".encode()).decode()


def api(method, path, body=None):
    request = urllib.request.Request(
        f"{base_url}/wiki/api/v2{path}",
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={
            "Authorization": f"Basic {auth}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request) as response:
            return json.loads(response.read() or "{}")
    except urllib.error.HTTPError as error:
        print(f"{method} {path} failed: {error.code} {error.read().decode()[:500]}")
        raise


def find_page(title):
    found = api(
        "GET",
        f"/pages?space-id={space_id}&title={urllib.parse.quote(title)}&body-format=storage",
    )["results"]
    return found[0] if found else None


def put_page(title, value, parent, message):
    """Create the page, or update it when a page with the title exists. Return the page."""
    page = find_page(title)
    if page is None:
        print(f"Created: {title}")
        return api(
            "POST",
            "/pages",
            {
                "spaceId": space_id,
                "status": "current",
                "title": title,
                "parentId": parent,
                "body": {"representation": "storage", "value": value},
            },
        )
    if page["body"]["storage"]["value"] == value:
        print(f"Unchanged: {title}")
        return page
    print(f"Updated: {title}")
    return api(
        "PUT",
        f"/pages/{page['id']}",
        {
            "id": page["id"],
            "status": "current",
            "title": title,
            "body": {"representation": "storage", "value": value},
            "version": {"number": page["version"]["number"] + 1, "message": message},
        },
    )


def nav_files(docs_dir):
    """The Markdown files in the order of the mkdocs.yml nav."""
    with open(Path(docs_dir).parent / "mkdocs.yml", encoding="utf-8") as config:
        nav = yaml.safe_load(config)["nav"]
    files = []
    for item in nav:
        files += [value for value in item.values()] if isinstance(item, dict) else [item]
    return files


def title_of(md):
    return re.search(r"^# (.+)$", md, re.MULTILINE).group(1).strip()


def to_html(md):
    body = re.sub(r"^# .+\n", "", md, count=1, flags=re.MULTILINE)
    return markdown.markdown(body, extensions=["admonition", "tables"])


# Markdown admonition types and the Confluence panel types they become.
# The label written in the Markdown ("Note!", "Hint!", "Caution!") is kept as the bold first line.
PANEL_TYPES = {"note": "note", "tip": "success", "hint": "success", "danger": "error",
               "warning": "warning", "caution": "warning", "info": "info", "example": "info"}


def to_panels(html):
    """Turn each admonition into a native Confluence Cloud panel."""
    if "admonition" not in html:
        return html
    soup = BeautifulSoup(html, "html.parser")
    for box in soup.select("div.admonition"):
        kind = next((c for c in box["class"] if c != "admonition"), "note")
        title = box.find("p", class_="admonition-title")
        label = title.decode_contents() if title else ""
        if title:
            title.extract()
        content = (f"<p><strong>{label}</strong></p>" if label else "") + box.decode_contents().strip()
        panel = (
            f'<ac:adf-extension><ac:adf-node type="panel">'
            f'<ac:adf-attribute key="panel-type">{PANEL_TYPES.get(kind, "note")}</ac:adf-attribute>'
            f"<ac:adf-content>{content}</ac:adf-content></ac:adf-node>"
            f"<ac:adf-fallback>{content}</ac:adf-fallback></ac:adf-extension>"
        )
        box.replace_with(BeautifulSoup(panel, "html.parser"))
    return str(soup)


def to_storage(html, titles, notice):
    html = to_panels(html)
    # Links between Markdown pages become links to the matching Confluence pages.
    for name, title in titles.items():
        link = (
            f'<ac:link><ri:page ri:content-title="{title}" />'
            r"<ac:plain-text-link-body><![CDATA[\1]]></ac:plain-text-link-body></ac:link>"
        )
        html = re.sub(rf'<a href="{re.escape(name)}">(.+?)</a>', link, html)
    html = html.replace("<table>", '<table data-layout="align-start">')
    return notice + html


space = api("GET", f"/spaces?keys={urllib.parse.quote(space_key)}")["results"][0]
space_id = space["id"]
parent_id = parent_id or space["homepageId"]

# Cleanup: delete the review pages of a pull request.
if args.cleanup:
    review = find_page(f"Review: PR #{args.cleanup}")
    if review is None:
        print("No review pages to delete.")
        sys.exit(0)
    children = api("GET", f"/pages/{review['id']}/descendants?limit=250")["results"]
    for child in sorted(children, key=lambda c: c.get("depth", 0), reverse=True):
        api("DELETE", f"/pages/{child['id']}")
        print(f"Deleted: {child['title']}")
    api("DELETE", f"/pages/{review['id']}")
    print(f"Deleted: {review['title']}")
    sys.exit(0)

docs = Path(args.docs)
names = nav_files(docs)
sources = {name: (docs / name).read_text(encoding="utf-8") for name in names}
titles = {name: title_of(md) for name, md in sources.items()}

# Publish: the live pages, without highlights.
if not args.review:
    notice = (
        f'<p><em>This page is published from the <a href="{REPO_URL}">Time logger repository</a>. '
        "Edit the source in the repository, not here.</em></p>"
    )
    parent = parent_id
    for name in names:
        page = put_page(titles[name], to_storage(to_html(sources[name]), titles, notice), parent, "Published from GitHub")
        if name == names[0]:
            parent = page["id"]  # The first page is the parent of the other pages.
    sys.exit(0)

# Review: the pages of a pull request, with changes highlighted.
pr = args.review
pr_title = os.environ.get("PR_TITLE", "")
pr_url = os.environ.get("PR_URL", f"{REPO_URL}/pull/{pr}")
review_titles = {name: f"{title} (PR #{pr})" for name, title in titles.items()}

intro = (
    f'<p>These pages show the documentation in pull request <a href="{pr_url}">#{pr} {pr_title}</a>, '
    "before it is merged. Added and changed text is highlighted in green.</p>"
    "<p>To review:</p><ol>"
    "<li><p>Read the highlighted text on each page.</p></li>"
    "<li><p>Select text and add an inline comment where you want a change.</p></li>"
    f'<li><p>When the text is ready, approve the <a href="{pr_url}">pull request</a>.</p></li></ol>'
    "<p>These pages are deleted when the pull request is merged or closed.</p>"
)
review_page = put_page(f"Review: PR #{pr}", intro, parent_id, "Review pages updated from GitHub")

notice = (
    f'<p><em>Review page for <a href="{pr_url}">pull request #{pr}</a>. '
    "Added and changed text is highlighted in green.</em></p>"
)
total = 0
parent = review_page["id"]
for name in names:
    old_html = ""
    base_file = Path(args.base) / name if args.base else None
    if base_file and base_file.exists():
        old_html = to_html(base_file.read_text(encoding="utf-8"))
    html, count = mark_changes(to_html(sources[name]), old_html, mark_with_span)
    total += count
    page = put_page(review_titles[name], to_storage(html, review_titles, notice), parent, "Review pages updated from GitHub")
    if name == names[0]:
        parent = page["id"]

url = f"{base_url}/wiki/spaces/{space_key}/pages/{review_page['id']}"
print(f"{total} changed blocks highlighted. Review pages: {url}")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        output.write(f"review_url={url}\n")
