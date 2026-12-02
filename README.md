# Time logger

Time logger is a mock product for showing how user documentation can follow code changes. A change to the product code starts an AI draft of the documentation change. A person reviews the draft in the pull request, and when the pull request is merged, the documentation is published to two places.

The repository holds both the product and its documentation, so a code change and its doc change are reviewed and merged together.

## Repository contents

| **Folder or file** | **Contents** |
|---|---|
| `app/` | The product: a single web page (`index.html`, `app.js`, `style.css`). Entries are saved in the browser, so the product needs no server. |
| `docs/` | The user documentation, written in Markdown. This is the only place where the documentation is written. |
| `mkdocs.yml` | The settings for building the HTML help from `docs/`: the site name and the page order. |
| `scripts/publish_confluence.py` | Converts the Markdown pages to Confluence format and creates or updates the matching pages in Confluence. It also publishes and deletes the review pages of a pull request. |
| `scripts/highlight.py` | Compares a page with the version on `main` and highlights added and changed text in green. |
| `scripts/mkdocs_hooks.py` | Adds the green highlights and a review banner to the HTML preview of a pull request. |
| `STYLE.md` | The writing rules that the styled AI draft follows. |
| `.github/workflows/doc-drafts.yml` | Drafts the doc change when a pull request changes `app/`. |
| `.github/workflows/review.yml` | Publishes review previews of the documentation in a pull request, and removes them when the pull request is closed. |
| `.github/workflows/publish.yml` | Publishes the product, the HTML help and Confluence when a change is merged to `main`. It also builds the HTML previews of open pull requests. |

## Process

1. A developer changes the product in `app/` and opens a pull request.
2. The **Doc drafts** workflow runs Claude twice on the code change:
    - The raw draft gets no writing rules. Claude posts it as a comment in the pull request, for comparison only.
    - The styled draft follows `STYLE.md`. The workflow commits it to the pull request.
3. The **Review previews** workflow publishes the documentation in the pull request for review, with added and changed text highlighted in green:
    - An HTML preview at `https://jewaksp.github.io/timelogger/preview/pr-<number>/docs/`. The product in the pull request is at `https://jewaksp.github.io/timelogger/preview/pr-<number>/`.
    - Confluence review pages under a page called **Review: PR #&lt;number&gt;**.

    A comment in the pull request links to both previews.
4. Reviewers comment:
    - On the HTML preview, they comment on the changed lines under **Files changed** in the pull request. Comments directly on the HTML page need a separate comment tool.
    - On the Confluence review pages, they add inline comments.
5. The writer updates the Markdown in the pull request. Each update refreshes both previews.
6. When the text is ready, the reviewers approve the pull request and it is merged to `main`.
7. The **Publish** workflow publishes the updated product and HTML help to GitHub Pages, and updates the pages in Confluence. The review pages and the HTML preview are removed.

The documentation is written once, in `docs/`. The HTML help and the Confluence pages are generated from it, so the two never differ. Do not edit the Confluence pages directly, because the next publish overwrites them.

## Showing the demo

Open these tabs in one browser:

| **Tab** | **Location** |
|---|---|
| Repository | https://github.com/jewaksp/timelogger |
| Product | https://jewaksp.github.io/timelogger/ |
| HTML help | https://jewaksp.github.io/timelogger/docs/ |
| Confluence | https://wallin.atlassian.net/wiki/spaces/TLD |
| Pull request | The pull request you open during the demo |

Choose a code change that needs new text in the documentation, such as a new field, a new setting or a new output. A change to an existing value, such as a limit, only changes a number in a sentence that is already there, so the raw and styled drafts look the same.

The drafts take one to two minutes after you open the pull request. Publishing takes about a minute after the merge. Reload the HTML help and Confluence tabs to show the result.

## Settings

The workflows use these settings, under **Settings** > **Secrets and variables** > **Actions**:

| **Name** | **Type** | **Description** |
|---|---|---|
| `ANTHROPIC_API_KEY` | Secret | The Claude API key for the doc drafts. |
| `CONFLUENCE_EMAIL` | Secret | The email of the Atlassian account that publishes the pages. |
| `CONFLUENCE_TOKEN` | Secret | An API token for that account. |
| `CONFLUENCE_BASE_URL` | Variable | The Confluence site, `https://wallin.atlassian.net`. |
| `CONFLUENCE_SPACE` | Variable | The space key, `TLD`. |
| `CONFLUENCE_PARENT_ID` | Variable | Optional. The ID of the page to publish under. Without it, the pages are published under the space home page. |

GitHub Pages is set to deploy from GitHub Actions.
