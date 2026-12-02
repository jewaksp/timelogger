"""MkDocs hook for review previews.

When HIGHLIGHT_BASE is set, each page is compared with the same page in that folder,
added and changed text gets a green background, and a review banner is added at the top.
Without HIGHLIGHT_BASE, the hook does nothing, so the published help has no highlights.
"""

import os
import sys

import markdown

sys.path.insert(0, os.path.dirname(__file__))
from highlight import mark_changes, mark_with_class  # noqa: E402

BASE = os.environ.get("HIGHLIGHT_BASE")
PR_NUMBER = os.environ.get("PREVIEW_PR", "")
PR_URL = os.environ.get("PREVIEW_PR_URL", "")

STYLE = "<style>.md-typeset .changed, .md-typeset tr.changed td { background-color: #d3f1a7; }</style>"


def on_page_content(html, page, config, files):
    if not BASE:
        return html
    old = ""
    base_file = os.path.join(BASE, page.file.src_path)
    if os.path.exists(base_file):
        renderer = markdown.Markdown(
            extensions=config["markdown_extensions"], extension_configs=config["mdx_configs"]
        )
        with open(base_file, encoding="utf-8") as source:
            old = renderer.convert(source.read())
    html, _ = mark_changes(html, old, mark_with_class)
    banner = (
        '<div class="admonition note"><p class="admonition-title">Review preview</p>'
        f"<p>This is a preview of the documentation in pull request #{PR_NUMBER}. "
        "Added and changed text is highlighted in green. "
        f'Add your comments to the changed lines in the <a href="{PR_URL}/files">pull request</a>.</p></div>'
    )
    return STYLE + banner + html
