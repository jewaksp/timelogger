# Time logger

Time logger is a mock product for showing how user documentation can follow code changes. A change to the product code starts an AI draft of the documentation change. A person reviews the draft in the pull request, and when the pull request is merged, the documentation is published to two places.

The repository holds both the product and its documentation, so a code change and its doc change are reviewed and merged together.

## Repository contents

| **Folder or file** | **Contents** |
|---|---|
| `app/` | The product: a single web page (`index.html`, `app.js`, `style.css`). Entries are saved in the browser, so the product needs no server. |
| `docs/` | The user documentation, written in Markdown. This is the only place where the documentation is written. |
| `mkdocs.yml` | The settings for building the HTML help from `docs/`: the site name and the page order. |
| `scripts/publish_confluence.py` | Converts the Markdown pages to Confluence format and creates or updates the matching pages in Confluence. |
| `STYLE.md` | The writing rules that the styled AI draft follows. |
| `.github/workflows/doc-drafts.yml` | Drafts the doc change when a pull request changes `app/`. |
| `.github/workflows/publish.yml` | Publishes the product, the HTML help and Confluence when a change is merged to `main`. |

## Process

1. A developer changes the product in `app/` and opens a pull request.
2. The **Doc drafts** workflow runs Claude twice on the code change:
    - The raw draft gets no writing rules. Claude posts it as a comment in the pull request, for comparison only.
    - The styled draft follows `STYLE.md`. The workflow commits it to the pull request.
3. A writer reviews the styled draft in the pull request, comments on it or edits it, and approves it.
4. The pull request is merged to `main`.
5. The **Publish** workflow publishes the updated product and HTML help to GitHub Pages, and updates the pages in Confluence.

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
