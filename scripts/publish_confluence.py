"""Publish the Markdown pages in docs/ to Confluence Cloud.

Each Markdown file becomes one page under a parent page. The first H1 is the page title.
A page with the same title in the space is updated; otherwise a new page is created.

Environment variables:
  CONFLUENCE_BASE_URL   for example https://example.atlassian.net
  CONFLUENCE_SPACE      the space key
  CONFLUENCE_EMAIL      the Atlassian account email
  CONFLUENCE_TOKEN      an Atlassian API token
  CONFLUENCE_PARENT_ID  optional: the ID of the parent page
"""

import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parent.parent / "docs"
ORDER = ["index.md", "log-time.md", "entries.md"]
REPO_URL = "https://github.com/jewaksp/timelogger"

base = os.environ.get("CONFLUENCE_BASE_URL", "").rstrip("/")
space_key = os.environ.get("CONFLUENCE_SPACE", "")
email = os.environ.get("CONFLUENCE_EMAIL", "")
token = os.environ.get("CONFLUENCE_TOKEN", "")
parent_id = os.environ.get("CONFLUENCE_PARENT_ID", "")

if not all([base, space_key, email, token]):
    print("Confluence settings are missing. Skipping the Confluence publish.")
    sys.exit(0)

auth = base64.b64encode(f"{email}:{token}".encode()).decode()


def api(method, path, body=None):
    request = urllib.request.Request(
        f"{base}/wiki/api/v2{path}",
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={
            "Authorization": f"Basic {auth}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read() or "{}")


def title_of(md):
    match = re.search(r"^# (.+)$", md, re.MULTILINE)
    return match.group(1).strip()


def to_storage(md, titles):
    body = re.sub(r"^# .+\n", "", md, count=1, flags=re.MULTILINE)
    html = markdown.markdown(body, extensions=["tables"])
    # Links between Markdown pages become links to the matching Confluence pages.
    for name, title in titles.items():
        link = f'<ac:link><ri:page ri:content-title="{title}" /><ac:plain-text-link-body><![CDATA[\\1]]></ac:plain-text-link-body></ac:link>'
        html = re.sub(rf'<a href="{re.escape(name)}">(.+?)</a>', link, html)
    # Left-aligned tables.
    html = html.replace("<table>", '<table data-layout="align-start">')
    notice = (
        f'<p><em>This page is published from the <a href="{REPO_URL}">Time logger repository</a>. '
        "Edit the source in the repository, not here.</em></p>"
    )
    return notice + html


space = api("GET", f"/spaces?keys={urllib.parse.quote(space_key)}")["results"][0]
space_id = space["id"]
if not parent_id:
    parent_id = space["homepageId"]

files = [DOCS / name for name in ORDER]
sources = {f.name: f.read_text(encoding="utf-8") for f in files}
titles = {name: title_of(md) for name, md in sources.items()}

for name in ORDER:
    title = titles[name]
    value = to_storage(sources[name], titles)
    found = api(
        "GET",
        f"/pages?space-id={space_id}&title={urllib.parse.quote(title)}&body-format=storage",
    )["results"]
    if found:
        page = found[0]
        if page["body"]["storage"]["value"] == value:
            print(f"Unchanged: {title}")
            continue
        api(
            "PUT",
            f"/pages/{page['id']}",
            {
                "id": page["id"],
                "status": "current",
                "title": title,
                "body": {"representation": "storage", "value": value},
                "version": {"number": page["version"]["number"] + 1, "message": "Published from GitHub"},
            },
        )
        print(f"Updated: {title}")
    else:
        page = api(
            "POST",
            "/pages",
            {
                "spaceId": space_id,
                "status": "current",
                "title": title,
                "parentId": parent_id,
                "body": {"representation": "storage", "value": value},
            },
        )
        print(f"Created: {title}")
    # The overview page is the parent of the other pages.
    if name == "index.md":
        parent_id = page["id"]
