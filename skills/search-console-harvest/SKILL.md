---
name: search-console-harvest
description: >
  Pick pages worth improving from Google Search Console data and make surgical
  copy changes so each page plainly states the queries it already ranks for.
  Finds "striking distance" pages (average position 4-20 with real impressions)
  for one site or every site the user has in Search Console, and maps each page
  to the local repo that serves it. Use when the user asks "which pages should I
  improve for search", "harvest Search Console", "find striking distance
  keywords", "what should I fix for SEO this week", or wants a recurring
  Search Console pass that ships fixes as a pull request.
---

# Search Console Harvest

Find pages Google already ranks on page 1-2, see the queries they show up for, and edit the copy so the page says those things plainly.

**Requires:** `gcloud` and access to the site's Search Console property. BotSee is not required. **Related skills:** `ai-visibility-audit` (what AI engines say about the brand) and `answer-engine-audit` (can AI crawlers read the site).

## Workflow

### 1. Harvest

```
python3 ${CLAUDE_PLUGIN_ROOT}/skills/search-console-harvest/gsc_harvest.py sc-domain:<domain>
```

Use the property name exactly as it appears in Search Console (`sc-domain:example.com` for domain properties, `https://example.com/` for URL-prefix properties). Returns JSON keyed by property: up to 10 pages per property with average position 4-20 and at least 50 impressions over 28 days, each with its top queries. For low-traffic sites, lower the cutoff with `--min-impressions 10`.

If auth fails, show the user the one-time setup from the script's `--help`: the `gcloud auth application-default login` command, and `GSC_QUOTA_PROJECT` set to a Google Cloud project with the Search Console API enabled.

### 2. Several Sites (optional)

Use `--all` (every verified property the login can read) with `--site-map ~/.botsee/audit-sites.json`. The site map is a user-owned JSON file mapping URL prefixes to local repo paths:

```json
{
  "https://example.com/": "~/dev/example",
  "https://example.com/blog/": "~/dev/example-blog"
}
```

Each page then gets a `repo` field (longest prefix wins, `www.` ignored). Pages with `"repo": null` are not mapped: report them and skip them. Confirm a mapped repo really holds the page's source before editing; a path can be proxied to another repo (a blog on a separate static site is common). If so, tell the user and fix the site map.

If the file doesn't exist, run `--all` without `--site-map`, show the user the properties found, ask which local repo serves each one, and write the file from their answers.

### 3. Pick Edit Targets

For each page, fetch the live HTML and compare it with the page's top queries. Pick pages where:

- a high-impression query is not stated in the title, H1, or first paragraph
- the title or meta description is stale (old year, vague, cut off) while the page ranks in the top 10 with a low click-through rate
- several queries share an intent the page answers only in passing

Skip pages whose queries don't fit the product. Present the targets to the user:

| Page | Query | Impressions | Position | Gap |
|---|---|---|---|---|
| /pricing | "example pricing" | 1,200 | 8.1 | Not in title or H1 |

### 4. Make Surgical Copy Changes

Edit text only: title, meta description, H1 and H2s, intro paragraph, FAQ answers. No layout changes, no new pages, no URL or slug changes. Work the query into existing copy rather than rewriting sections. Never add a fact, feature, number, or claim the site does not already make; if a query asks for something the page can't truthfully answer, list it for the user instead.

In interactive runs, present the proposed changes before editing. In unattended runs, the pull request is the review.

### 5. Verify & Ship as a Pull Request

1. Run the project's own checks (compile, tests, lint).
2. Create a branch named `ai-visibility/<YYYY-MM-DD>` in a new git worktree branched from the repo's up-to-date default branch (`git -C <repo> worktree add -b ai-visibility/<YYYY-MM-DD> <path> origin/<default>`), never in the user's existing checkout, which may hold uncommitted work. Commit there.
3. Push only that branch: `git push origin HEAD:refs/heads/ai-visibility/<YYYY-MM-DD>`.
4. Open a PR listing each change with its evidence, plus problems found but not fixed.

Never push to the default branch and never merge the PR. The user reviews and merges. If the `ai-visibility/<YYYY-MM-DD>` branch already exists from a related skill run today, add commits to it instead of opening a second PR.

With a site map, open one PR per repo.

## Recurring Runs

Schedule weekly with `/loop` or a local cron on a machine where `gcloud` is logged in. Search Console data lags about 3 days and rankings take 2-4 weeks to respond, so compare each run against the previous one before re-editing a page changed in the last month.
