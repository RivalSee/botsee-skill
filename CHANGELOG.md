# Changelog

All notable changes to the BotSee Claude Code Plugin are documented here.

## [Unreleased]

### Added

- `search-console-harvest` skill: `gsc_harvest.py` ranks striking-distance pages (average position 4-20) from Google Search Console with their top queries, then guides surgical copy changes. `--all` covers every verified property; `--site-map` tags each page with the local repo that serves it
- `answer-engine-audit` skill: checks AI crawler access in robots.txt, llms.txt, raw-HTML copy, titles, headings, JSON-LD, canonicals, sitemaps and internal links, and fixes small problems

### Changed

- `ai-visibility-audit` now ships changes as a pull request on an `ai-visibility/<date>` branch, never to the default branch, and reuses an existing BotSee site

### Fixed

- `list-analyses` crashed when the API returned `models: null` for an analysis

## [0.3.4] - 2026-10-09

### Added

- `update-site` to update aliases, product name, and value proposition without changing omitted fields
- Command tests for partial updates, empty values, missing flags, and API errors

## [0.3.3] - 2026-10-08

### Added

- Free analysis preview with a planning credit range, brand-term warnings and single-sample disclosure before starting a run
- `analyze --dry-run` to preview without starting an analysis
- `analyze --no-persona` for a question-only benchmark; persona context remains included by default

### Changed

- Analysis stops when the preview fails, before starting a paid run
- Generation guidance preserves buyer context while avoiding explicit homepage product names and coined terms

## [0.3.2] - 2026-09-25

### Changed

- Generation cost copy now labels charges as estimates: the BotSee API bills generation from actual LLM token usage, not fixed per-unit prices
- `generate-*` command help text, SKILL.md, and README cost figures use `~` estimates

## [0.3.1] - 2026-09-22

### Changed

- Updated the `analyze --models` help text and examples to the new API default models (`openai-search,claude,gemini`); plain `openai` (ChatGPT without web search) remains accepted when passed explicitly

## [0.3.0] - 2026-03-04

### Changed

- Converted from skill format to plugin format for marketplace distribution and auto-updates
- Moved `scripts/botsee.py` to `skills/botsee/botsee.py` (co-located with SKILL.md)
- Updated all script paths from `~/.claude/skills/botsee/scripts/botsee.py` to `${CLAUDE_PLUGIN_ROOT}/skills/botsee/botsee.py`
- Upgraded `plugin.json` to full plugin manifest with structured author, repository, keywords
- Removed root `SKILL.md` (plugins auto-discover from `skills/*/SKILL.md`)
- Updated README with plugin installation via marketplace and direct CLI instructions for cross-platform use

### Removed

- Manual `cp -r` installation method (replaced by `/install-plugin`)
- Explicit `skills` array in `plugin.json` (auto-discovery)

## [0.2.7] - 2026-02-25

### Added

- `recommend [analysis_uuid]` command: calls `POST /analysis/:uuid/recommendations` to generate AI-powered, prioritized recommendations for improving brand visibility in AI search engines (ChatGPT, Claude, Perplexity, Gemini); synthesizes keyword gaps, missed sources, and competitor data into specific, actionable steps with `high`/`medium`/`low` priority and optional `target_keywords`/`target_urls` enrichment fields; costs credits on first call, returns cached result at no cost on repeat calls for the same analysis

## [0.2.6] - 2026-02-25

### Added

- `reset-api-key --token TOKEN` command: exchanges a web-generated one-time token for a new API key saved to `~/.botsee/config.json`; token is generated from the API Keys page in the BotSee dashboard and expires in 15 minutes
- `rotate-api-key --id KEY_ID` command: atomically rotates an existing API key via the authenticated API — creates a new key with the same name, revokes the old one, and saves the new key to config
- `revoke-api-key --id KEY_ID` command: revokes an API key by ID via the authenticated API

### Fixed

- Improved error message handling in `reset-api-key` and `rotate-api-key` to correctly display server error strings as well as `{message: ...}` objects

## [0.2.5] - 2026-02-24

### Security

- Removed passive API key detection from SKILL.md to eliminate prompt injection vector;
  keys are now retrieved programmatically via /botsee signup-status
- Removed self-update mechanism (cmd_update, download_github_release, install_update)
  to eliminate supply chain risk from unverified GitHub downloads; updates are handled
  via the plugin marketplace

## [0.2.4] - 2026-02-22

### Added

- `results-keyword-opportunities` command: surfaces questions where your brand is missing or ranks poorly in AI responses, with per-provider breakdown, mention rates, rank data, and the exact search keywords each AI used
- `results-source-opportunities` command: returns sources AI cited in responses where your brand was NOT mentioned — ideal targets for content and link-building campaigns
- `BOTSEE_BASE_URL` environment variable override for `botsee.py`, enabling local development and staging environment testing without code changes

### Changed

- Both new opportunity commands accept an `analysis_uuid` argument consistent with other `results-*` commands
- `results-keyword-opportunities` supports `--threshold` (0.0–1.0) and `--rank-threshold` (integer) flags for tunable filtering

## [0.2.3] - 2026-02-20

### Added

- Plugin packaging structure for Claude plugin directory submission

### Fixed

- Clarified setup URL extraction instructions in signup flows to reduce user confusion during onboarding (#5)

## [0.2.2] - 2026-02-19

### Added

- Setup URL caching: signup URL is stored locally so users do not need to re-run the signup command after returning (#3)
- Improved signup error messages with clearer next-step guidance (#3)

### Changed

- Updated README with correct version numbers, pricing information, and homepage content (#4)

## [0.2.1] - 2026-02-18

### Changed

- Simplified USDC payment flow: USDC signup is now a standalone path independent of the credit card flow (#2)
- Streamlined x402 payment steps — fewer round trips required to complete USDC-based signups

## [0.2.0] - 2026-02-17

### Changed

- Full redesign for non-interactive Claude Code agent usage (#1)
- All commands now accept arguments via flags — no interactive prompts or user input required
- Updated CLI to match full API parity across sites, personas, questions, and results endpoints

## [0.1.0] - 2026-02-11

### Added

- Initial release of the BotSee Claude Code Skill
- Commands for signup (credit card and USDC/x402), site creation, analysis, and content generation
- Support for customer types, personas, and question management
- Results commands: competitors, keywords, sources, and raw AI responses
