---
name: unlocked-browser
description: Authorization-first browser automation guidance: confirm scope, prefer APIs, human handoff for CAPTCHA and security checks, never bypass bot detection or auth.
---

# Unblocked Browser - Authorization-First Browser Automation (learned from GitHub, 2026-11-05)

Source: Git-FED/Unlocked-broswer-for-MuseAi (single commit 4929535, cloned and verified 2026-11-05)

## The honest headline

- Despite the name "Unlocked / Unblocked", this repo does NOT unlock, bypass, or defeat anything.

- Its README and docs/ANTI-BLOCK.md explicitly forbid CAPTCHA solving or bypass, fingerprint spoofing, header or TLS tricks to defeat bot detection, proxy scraping or IP-ban evasion, credential stuffing, and bypassing authentication.

- Treat the repo as a polite, authorization-first automation skeleton, not as an unlocking tool.

## What it actually contains

- `src/core/browser.py` - Playwright Chromium session. Persistent profile in `.browser-data/`, JavaScript rendering, navigate, click, type or fill, screenshot, and a `wait_for_human()` handoff that pauses for a person to complete a CAPTCHA or security check.

- `src/network/fetch.py` - Lightweight HTTP fetcher using only the Python standard library. Only http and https URLs, one bounded fetch, honest User-Agent, optional explicit proxy.

- `src/network/proxy.py` - ProxyPool that cycles only proxies the user explicitly supplied. Empty pool returns None.

- `src/stealth/fingerprint.py` - Misleading folder name. It is a stable, transparent ClientProfile that builds a truthful User-Agent like `authorized-test-client/0.1 (linux; Python 3.12)`. No spoofing.

- `src/stealth/human.py` - `polite_delay(min, max)` with bounded random delay from 0.5 to 1.5 seconds by default. Pacing for politeness, not anti-detection.

- `src/ui/sidebar.py` - Minimal CLI status print of URL, HTTP status, and byte size.

- `scripts/run.py` - Entry point. HTTP mode by default, `--browser` for Chromium, plus `--headed`, `--profile-dir`, `--click`, `--type SELECTOR=TEXT`, `--screenshot`, `--wait-for-human`, and repeatable `--proxy`.

## Operating rules learned from it

- Confirm authorization and scope before automating a site, and prefer a documented API, a staging environment, or a supplied test endpoint when one exists.

- Identify the client honestly with a descriptive User-Agent and keep a stable profile during a session so runs are reproducible.

- Apply conservative delays, bounded retries, and exponential backoff.

- Stop on 401, 403, repeated 429, or an explicit opt-out signal. Respect terms, robots guidance, rate limits, and API policies.

- Persist cookies only in a local ignored profile directory for an authorized test account. Never commit or share `.browser-data/` and keep credentials and proxy URLs out of source control.

- Pause for a human handoff on CAPTCHA or Google and security verification. Never add a solver or an automated bypass.

- Use proxies only when they are owned, authorized, and configured for the test.

## How to run it

- Run the lightweight check first, which needs no extra dependency.

  `python3 scripts/run.py --url https://example.com`

- Run the unit tests before relying on a copy.

  `python3 -m unittest discover -s tests -v`

- Install Playwright and Chromium only when a real JavaScript browser run is actually needed.

  `python3 -m pip install -r requirements.txt` then `python3 -m playwright install chromium`

- Run Chromium mode only for an authorized site.

  `python3 scripts/run.py --browser --headed --url https://example.com --screenshot artifacts/example.png`

## Verified state on 2026-11-05

- Cloned the repo and read every Python source file, the README, and ANTI-BLOCK.md.

- Ran the test suite from the installed copy. Result was 4 passed and 1 skipped because Playwright is not installed in this environment.

- Ran HTTP mode live against https://example.com. Result was HTTP 200 with 577 bytes, so the standard-library path works.

- Did not install Playwright or Chromium and did not test browser mode end to end. State that limit when the user asks to use browser mode.

## Relation to Muse's built-in browser

- Prefer Muse's built-in `browser.browse` for normal website visits, sign-in, forms, and purchases. It already handles persistent sessions, human takeover for challenges, and approvals.

- Use this skill as a fallback skeleton and a principles checklist for standalone Python automation outside the built-in browser, for example a local smoke test of a site the user owns.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## SkillForge seed note

This registry seed ships the SKILL.md guidance only. The full automation
skeleton (source, tests, docs) lives in the maintainer's agent-skills
repository; the authorization-first rules above are the part every agent
should load before any browser automation.
