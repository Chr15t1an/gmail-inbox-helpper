# Inbox cleanup rules

Two sections: **sender rules**, which are deterministic and free, and **category definitions**, which the
model applies to everything the sender rules did not catch.

This file is meant to be edited. The review mode proposes changes to it every week, and a rule added here
is a mistake that never happens again. If you are sharing this skill, `accounts.md` gets replaced wholesale
and this file is the starting point you grow from.

## Sender rules

Checked in order, top to bottom, before any classification. First match wins and is final. Match on the
From address unless a subject condition is given.

| Match | Category | Label | Archive? | Notes |
|---|---|---|---|---|
| `@facebookmail.com` | NOTIFICATION | `AI Assist` | Yes | Messenger and Facebook notifications |
| `noreply@github.com` | NOTIFICATION | `github` | Yes | Uses the existing `github` label, not `AI Assist` |
| `gitlab@mg.gitlab.com` | NOTIFICATION | `AI Assist` | Yes | |
| `no-reply@accounts.google.com` **and** subject contains `security alert` **and** neither the subject nor the snippet/body names this account's own address | NOTIFICATION | — | Yes | Google puts the affected address in the **body**, not the subject. If the body names this mailbox, the rule does not fire and the message is `NEEDS_ATTENTION`. When the body cannot be read, do not fire. |
| From contains `airbnb` | *(unchanged)* | `AirBnb` | *(unchanged)* | Labelling rule only — adds the label, then classification proceeds normally |
| `donotreply@upwork.com` **and** subject starts with `New job alert` | MARKETING | `AI Assist` | Yes | Job-board broadcast. Other Upwork mail (proposals, messages, account) still goes to classification |
| `jobs-noreply@linkedin.com` **and** subject contains `your application was sent to` | JOB_APP_NO_ACTION | `Job Application` | Yes | `job_apps: true` accounts only; elsewhere NOTIFICATION with no label |
| `hello@reach.jobs` | MARKETING | `AI Assist` | Yes | Auto-apply platform nudges; the user is not using it |
| `@trymanagertools.com`, `@managertools.xyz`, `@fireandpipeco.com` | NOTIFICATION | — | Yes | Christian's own products' test traffic (send_wave.py sends, intake autoreplies, Resend checks). The tools that generate these do not read the inbox |

Rules that add a label without deciding the archive question, like the Airbnb one, are marked
*(unchanged)* and fall through to classification.

Only add a sender here when the verdict is the same every single time. A sender that is sometimes a
receipt and sometimes something you need to read belongs in classification, not in this table.

## Category definitions

Assign exactly one category per message.

**MARKETING** — newsletters, promotions, advertisements, product and feature announcements, event
invitations, drip campaigns, "your monthly update", webinar registrations. Automated mail from a business
that is selling or broadcasting rather than transacting.

**COLD_OUTREACH** — unsolicited sales, partnership and agency pitches, recruiter spam from someone with no
existing relationship, "I noticed your company" emails. A stranger who wants something.

**RECEIPT** — order confirmations, payment receipts, invoices, shipping and delivery notifications,
subscription renewal confirmations. A record of a transaction that already happened.

**NOTIFICATION** — automated alerts from services the user already uses: social notifications, account
activity, service status, CI and monitoring output, report deliveries. Machine-generated and
informational.

**JOB_APP_NO_ACTION** *(only on accounts with `job_apps: true`)* — application received confirmations,
rejections, status updates, and automated "do not reply" mail from an employer or ATS. Job-related with
nothing to do.

**JOB_APP_FOLLOWUP** *(only on accounts with `job_apps: true`)* — interview invitations, scheduling
requests, assessments and coding tests, requests for more information, direct questions from a recruiter
or hiring manager. Job-related and the ball is in the user's court. **Never archived.**

**NEEDS_ATTENTION** — a real person the user knows or does business with, wanting a reply or an action.
Also: anything time-sensitive about the user's own money, accounts, security, legal standing, health, or
travel, even when machine-generated. A password reset, a fraud alert, a flight change, or a payment
failure is `NEEDS_ATTENTION`, never `NOTIFICATION`. **Never archived.**

`NEEDS_ATTENTION` means he still has something to do **now**. Not `NEEDS_ATTENTION` (use `DIGEST`, so the
roll-up ping still shows it):
- a reminder, deadline or appointment whose date has passed; a confirmation, change or cancellation of
  an appointment that is already settled;
- a one-time code, verification link or password-reset link (used or not, it expires);
- a routine "new sign-in / new device" alert. Still `NEEDS_ATTENTION`: password or recovery details
  changed, account locked, suspended, closed or about to be lost, MFA turned off;
- an older message about the same open issue as a newer one (an AWS past-due chain): only the newest
  stays in the inbox;
- government or insurer enrollment promos (HealthCare.gov "plans available") — only the final-deadline
  notice is `NEEDS_ATTENTION`, and only until the deadline.

**DIGEST** — real, non-junk mail he might want to know about but has nothing to do with: a human's "sounds
good, safe travels", a newsletter he actually reads, an update on something he is involved in that asks
nothing of him. Labelled `Digest`, **archived**, and listed in the sweep's roll-up ping so he still hears
about it. If there is any chance he has to reply or act, it is `NEEDS_ATTENTION`, not `DIGEST`.

There is no `OTHER` / `FYI` category any more (2026-12-15). Every message either reaches him
(`NEEDS_ATTENTION`, `JOB_APP_FOLLOWUP`) or is archived (everything else). Nothing is kept "just in case".

### Edge cases

- **Job alerts are `MARKETING`, not job mail.** "New job alert: …", "3 new jobs in remote", digests from a
  board — those are broadcasts to a list. `JOB_APP_*` is for correspondence about a specific application
  or role the user is actually in a process for.
- **A receipt with a problem is `NEEDS_ATTENTION`.** Failed payment, declined card, delivery exception,
  refund needing action — the transactional framing does not make it filable.
- **A notification about the user's own security is `NEEDS_ATTENTION`.** New device sign-in, password
  changed, MFA disabled, recovery email changed. When in doubt on anything security-shaped, keep it.
- **Personal mail from a real human is never `MARKETING`,** even when short, even when it reads like a
  template, even when the sender is a company address.
- **A thread the user has replied to is `NEEDS_ATTENTION`** unless it is unmistakably closed. The user
  having participated is strong evidence they care.
- **Vendor pricing, policy, terms and legal updates are `NOTIFICATION`** (archived, no label): "[Pricing
  Update] Changes to Google Workspace API usage limits", "[Legal Update] Updates to Google Cloud Service
  Specific Terms", "We're updating our Privacy Policy", "Changes to your plan's price". Broadcast notices of
  a change, sent to every customer. The exception is a notice that needs **him** to act on **his** account
  by a date (update a payment method, verify or lose access, a charge that will fail): that is
  `NEEDS_ATTENTION`. Product or model shutdown notices ("Arc is sunsetting", "GPT-5 will shut down") are
  not covered by this rule and are classified as before.
- **Unsubscribe footers are not proof of `MARKETING`.** Plenty of transactional and account mail carries
  one.

### The tiebreak

When two categories both fit, pick the one that keeps the message in the inbox. When no category clearly
fits: if he might have to act, `NEEDS_ATTENTION`; if it is real but needs nothing from him, `DIGEST`. An
inbox missing one real email is a broken one, but so is an inbox where everything kept needs reading to
find out it needs nothing.

## Change log

Append a line here whenever review mode changes this file, so the reasoning survives.

- *(2026-12-16)* Tightened `NEEDS_ATTENTION` (list under its definition). Why: after FYI was retired,
  campbell still held 162 `Needs Attention` emails, mostly past appointments, used codes, routine sign-in
  alerts and repeat billing notices. 134 of 144 threads were relabelled `Digest` and archived; 10 kept
  (AWS suspension, Amazon account closed/on hold, Audible payment, health-enrollment deadline + agent,
  Alicia's rental compliance, library bill, Sara Paine invite, Chris Campbell's micro-cap list).

- *(2026-12-15)* Christian retired `OTHER`/`FYI`: "it either needs to be reviewed or it doesn't … it either
  needs to be archived … or it needs to be something that I'm going to get." Replaced by `DIGEST`
  (archived, labelled `Digest`, rolled up into one phone ping per sweep). Why: kept-but-no-action mail never
  left the inbox; on 2026-12-15 the inboxes held 76 / 101 / 295 (conveyour / chri5tian / campbell), almost
  all reviewed keeps, 243 of campbell's unread. The FYI emails then in the inboxes were relabelled `Digest`
  and archived.

- *(2026-11-27)* Christian approved three label changes: `OTHER` keeps now get a visible `FYI` label;
  `AI/reviewed` is hidden in the message list (still searchable); vendor pricing/policy/terms/legal
  notices are `NOTIFICATION`. Why: of 106 kept, reviewed inbox emails over 14 days, 66 carried only
  `AI/reviewed`, so the inbox looked like "reviewed but still here, no reason". Google Cloud pricing and
  legal updates had been landing as `NEEDS_ATTENTION` and `OTHER`.
  Backfilled `FYI` on the 75 reviewed, unlabelled emails then in the inboxes (conveyour 1, chri5tian 30,
  campbell 44); nothing was archived by the backfill.

- *(2026-09-07)* Dry run on chri5tian (88 threads). **Fixed** the Google security-alert rule: it matched on the subject only and would have archived a "new sign-in" alert about this very mailbox (the Python watcher has the same defect, `src/rule_filters.py:35`). **Added** four sender rules covering 46 of the 88: Upwork job alerts, LinkedIn application receipts, Reach nudges, and own-product test domains — the last one on Christian's say-so.

- *(2026-09-07)* No rule changes. Audit noted the Gmail tools take label IDs, not names — `SKILL.md` now says to resolve them via `list_labels` first.
- *(2026-09-01)* Seeded from `src/rule_filters.py` and the three prompts in `src/classifier.py` of the
  Python watcher. No behavioural changes yet — the sender rules and taxonomy are as the Python ran them,
  with the marketing, job-app, and general passes unified into one category list.
