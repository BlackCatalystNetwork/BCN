# BCN product guide

Who the career app and the website are for, what they're trying to do for those people, and the principles behind every screen. For any person or AI agent deciding what to build or how a page should read. The rules and exact wording live in `CLAUDE.md` (this repo) and `BlackCatalystNetwork/BCN-website`'s `CLAUDE.md`; when this file disagrees with them, they win. The look is in `DESIGN.md`; security is in `SECURITY.md`.

## What BCN is for

Mission: "Black Catalyst Network helps Black professionals and skilled newcomers land meaningful work in Canada faster, and helps employers hire them."

Goal: "1 million Black professionals and skilled newcomers working in their chosen field by 2050." It's a target, never a result.

The problem is underemployment, not a lack of skill. Many members hold professional backgrounds and years of experience but work in jobs well below them, because Canadian employers don't read their titles, credentials or resumes the way they were meant.

## Who it's for

**1. Job seekers (the main audience today).** Black professionals and skilled newcomers in Canada, or planning to move. BCN is a community of 3,000+, mostly Nigerian immigrants. Most are mid-career, newer to Canada and underemployed. Of the newer members we surveyed, 82% have 3+ years of experience, and most live in Ontario (52%) or Alberta (26%). What they need:

- to know which Canadian roles their experience fits, and what's missing;
- a resume that Canadian hiring software and managers will read;
- Canadian job titles for what they already do;
- people and routes into work: events, webinars, interview prep, guides, community referrals.

What they're short on: money (most can't pay for a program yet), time (many work shifts), trust (they've seen paid "career help" that didn't deliver) and often a fast connection or a big screen. Many read English as a second or third language.

**2. Employers (paused).** Small and mid-sized Canadian businesses, starting in Alberta, with hard-to-fill roles. BCN Talent will place pre-screened members with them. The For employers page is hidden until the business plan is final, so the site and the app speak to job seekers for now. Don't bring employer content back without Banks.

**3. Banks and the people who help her.** Banks runs BCN alone, so anything that needs her has to be quick: a clear admin screen, a short report, a draft she approves in one pass. If a feature adds a weekly chore for her, it needs a strong reason.

**4. The next agent.** Most of the code and copy is written and checked by AI agents. Decisions go in `CLAUDE.md` or project memory, code stays small and tested, so the next session doesn't have to guess.

## The products

- **Career app** (careers.blackcatalystnetwork.ca): a member uploads a resume or lists skills and gets honest matches to Canadian roles, with gaps and next steps. Free tools work without an account: resume check, job titles, skills by role, work while you qualify, before you arrive. Members can opt in to the BCN Talent Pool.
- **Website** (blackcatalystnetwork.ca): what BCN is, the free tools, guides grouped by topic, webinars, member stories, Our story and Contact.
- **BCN Talent:** the recruitment business. Employers pay only on hire; candidates never pay. Use the locked wording in `CLAUDE.md`.

## Principles

1. **Free for job seekers.** Candidates never pay. The paid offers (Employment Accelerator, Pre-Arrival track, Mentor Conversations) are parked; don't bring them back or build toward them.
2. **Honest over flattering.** Scores are strict (a skill counts only when the member's own words cover it; missing certifications cap a score). Never promise interviews, jobs or outcomes, and never invent a figure, a story or a result.
3. **Referrals are one route among several.** Never suggest someone can't get a job without one. "Community referrals, no vouching, no guarantees."
4. **Privacy is part of the product.** The resume never leaves our server, there are no third-party trackers, and the member decides what an employer sees. See `SECURITY.md`.
5. **Clear screens.** One job per screen. No taglines, helper text or secondary labels: if a screen needs explaining, fix the layout. Sentence case everywhere.
6. **Plain Canadian English.** Short sentences, everyday words, Canadian terms only (no "at-will", no 401k). Write for someone reading on a phone, in their second language, between shifts. Editorial standards are in `CLAUDE.md`.
7. **Works on a cheap phone and a slow connection.** Small pages, self-hosted fonts, no heavy scripts, readable dark mode, visible focus rings, no text under 12px.
8. **Stay in our lane.** No immigration or visa advice (send people to canada.ca), no skilled trades, no licensed roles we can't place (engineers, architects, healthcare), no salaries.
9. **Improve UX, DX and AX together.** Pick the option that's better for the member, the developer and the next agent, and never break anything: run the tests before every merge.
10. **Banks decides.** Raise a concern once, then follow her call.

## What it is not

- Not an immigration service, a job board for everyone, or a guarantee of work.
- Not a charity: BCN is a business, so no "donate" and no tax receipts.
- Not a diversity-hiring pitch: say what BCN is, never what hiring through BCN does for an employer's targets.

## How to tell if a change is good

- A newcomer on a phone can finish the task without help.
- Nothing on the page is untrue, unconfirmed or outside the locked wording.
- It doesn't add work for Banks, or it removes some.
- The tests pass and any new rule has a test.
