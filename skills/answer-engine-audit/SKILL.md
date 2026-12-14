---
name: answer-engine-audit
description: >
  Check that AI search engines and answer engines (ChatGPT, Claude, Perplexity,
  Gemini) can crawl, read, and cite a website, and fix the small problems found.
  Audits robots.txt rules for AI crawlers, llms.txt, whether key copy is in the
  raw HTML, titles and meta descriptions, heading structure, JSON-LD structured
  data, canonicals, sitemaps, and internal links. Use when the user asks "can AI
  crawlers read my site", "audit my site for answer engines", "check my
  llms.txt / robots.txt for AI bots", "GEO audit", or "technical AI SEO audit".
---

# Answer-Engine Audit

Check what AI crawlers actually receive from a site, fix small text and markup problems, and list the rest.

**Requires:** `curl`. BotSee is not required. **Related skills:** `ai-visibility-audit` (what AI engines say about the brand) and `search-console-harvest` (which pages to improve).

## Workflow

### 1. Choose Pages

Audit the homepage, the main product and pricing pages, and any pages the user names (or pages picked by `search-console-harvest` or `ai-visibility-audit`). Five to ten pages is enough for one pass.

### 2. Fetch What Crawlers See

Fetch raw HTML with `curl -sL <url>` (no JavaScript), not a rendered browser. Also fetch `/robots.txt`, `/llms.txt`, and `/sitemap.xml` (follow sitemap indexes to the files they point to, and confirm those files return 200).

### 3. Run the Checklist

Site-wide:

- [ ] `robots.txt` does not block `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`, `ClaudeBot`, `Claude-SearchBot`, `PerplexityBot`, or `Google-Extended`
- [ ] `/llms.txt` exists, describes the product in the site's own terminology, and agrees with the pages it links to
- [ ] `sitemap.xml` resolves, every sitemap it references returns 200, and it lists the audited pages

Per page:

- [ ] Key copy (headline, value proposition, features) is in the raw HTML, not only rendered by JavaScript
- [ ] One unique `<title>` and meta description that include the page's main query
- [ ] Exactly one `<h1>`
- [ ] JSON-LD: `Organization` on the homepage; `SoftwareApplication` or `Product` on product pages; `FAQPage` where the page has an FAQ; `Article` or `BlogPosting` on posts. Structured data must match the visible copy
- [ ] Canonical tag present and correct
- [ ] Linked from at least one other page with descriptive anchor text
- [ ] No contradictions with other pages or `llms.txt` (prices, limits, feature claims)

Present the results to the user as pass / fail per item, with the URL and the evidence for each failure.

### 4. Fix Small Problems

Fix items that are small text, markup, or config changes: a missing `llms.txt`, a blocked crawler, a duplicate h1, a missing JSON-LD block, a broken sitemap reference. Prefer one fix at the source (a layout, a shared component, a build step) over the same edit on many pages.

Never add a fact, feature, number, or claim the site does not already make. When two pages contradict each other, do not guess which is right: ask the user, or list it.

List anything larger (client-side rendering, new pages, redirects, content rewrites) instead of fixing it.

### 5. Verify & Ship as a Pull Request

1. Run the project's own checks (compile, tests, lint).
2. Create a branch named `ai-visibility/<YYYY-MM-DD>` in a new git worktree branched from the repo's up-to-date default branch (`git -C <repo> worktree add -b ai-visibility/<YYYY-MM-DD> <path> origin/<default>`), never in the user's existing checkout, which may hold uncommitted work. Commit there.
3. Push only that branch: `git push origin HEAD:refs/heads/ai-visibility/<YYYY-MM-DD>`.
4. Open a PR listing each change with its evidence, plus problems found but not fixed.

Never push to the default branch and never merge the PR. The user reviews and merges. If the `ai-visibility/<YYYY-MM-DD>` branch already exists from a related skill run today, add commits to it instead of opening a second PR.
