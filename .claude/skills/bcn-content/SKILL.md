---
name: bcn-content
description: BCN's weekly content team run. Use when the weekly content scheduled task fires, or when Banks says "make this week's posts", "content batch", "/bcn-content", or names a source to post about. Picks one approved source, has the content-writer agent draft 6 pieces (mostly LinkedIn) and the content-checker agent check them, then saves the batch for Banks to approve. Never publishes.
---

# BCN weekly content run

The small content team the Roast Room approved on 2026-11-08: one source a week, 6 pieces, checked before Banks sees them, nothing published without her. Banks has about one hour a week for review, shared with outreach replies. Read `marketing/content/README.md` first.

## Steps

1. **Start from main:** if the repo isn't in your container, attach `BlackCatalystNetwork/BCN` with the `add_repo` tool (push access) and clone it. `git fetch origin main` and branch from `origin/main`.
2. **Pick the source:** if Banks named one in her message, use it. Otherwise the `NEXT:` line in `marketing/content/sources.md`, else the first source there not marked `(used ...)`. A member story only if `stories_consented.md` has an unused one with a yes.
3. **Write:** spawn the `content-writer` agent with the source and today's date. It writes `marketing/content/batches/<YYYY-MM-DD>.md`.
4. **Check:** spawn the `content-checker` agent on that file. In the first two weekly runs, and after any rule change, also ask it to run the planted test and report the score.
5. **Log:** append a row to `marketing/content/review_log.csv`: `week_of`, `source`, `pieces`, the script's `x/y` as `checker_script`, the planted score as `checker_planted` (blank if not run). Leave Banks's columns blank; she fills them after her review. Mark the source `(used <date>)` in `sources.md` and delete any `NEXT:` line you used.
6. **Save to main:** commit, open a pull request into `main`, merge it (CLAUDE.md: merge your own PRs). If you have no GitHub tools, push the branch and give Banks the branch name.
7. **Tell Banks** (short): the source, the link to the batch file on GitHub, any HOLD pieces and the "Questions for Banks", and the planted score if run. Remind her to note her review minutes in `review_log.csv` (or just tell the next session).

## Rules that stay fixed

- Drafts only: never post, schedule, reply to comments or send DMs, on any platform.
- 6 pieces a week until both are true: the checker caught 10/10 planted breaches in two weekly runs in a row, and Banks's review stayed under 60 minutes in both. Then Banks may raise it to 12 by editing the cap line in `README.md`. Only Banks raises the cap.
- If Banks's review minutes (content plus outreach) go over 60 two weeks in a row, stop the weekly run and tell her (the Roast Room's kill rule).
- Agents read only what `marketing/content/allowlist.md` allows.
