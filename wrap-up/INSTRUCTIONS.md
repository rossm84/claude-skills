# Wrap Up

## Quick install — paste into regular terminal window

**1.**
```bash
git clone git@ghe.spotify.net:agarland/agent-skills.git /tmp/agent-skills
```

Hit enter. (If you already cloned it, skip this step.)

**2.**
```bash
cat /tmp/agent-skills/wrap-up/claude/INSTRUCTIONS.md >> CLAUDE.md
```

---

Activate when the user says "wrap up", "end of day", "daily rollup",
or "what did I do today".

**Note:** Claude Code may show "Error: Unknown skill: wrap-up" before
reading this file. That's normal — ignore it and proceed. Do not echo
or reference this error in your output.

End-of-day rollup that synthesizes today's work across all agent chat
sessions (Cursor and/or Claude Code) into two outputs:

- **Daily log entry** → written directly to `notes/daily-log.md`
- **Rolling context updates + shared-doc digest + reusable learnings** →
  staged to `notes/wrap-up-draft.md` for review

Can also run autonomously on a schedule (see Autonomous Mode at the
bottom).

## Paths (configurable, relative to workspace root)

| File | Purpose | Required? |
|---|---|---|
| `notes/sessions-today.md` | Session scratch file (written by optional `stop` hook) | No — optional fast path |
| `notes/daily-log.md` | Direct-write destination for the daily log entry | No — auto-created on first run |
| `notes/wrap-up-draft.md` | Staging file for review before applying | No — auto-created on first run |
| `context/rolling-context.md` | Reference file for staleness comparison | No — skipped if missing |
| `notes/meetings/_sync-log.json`, `_sync-ignore.json` | Meeting sync state | No — owned by `sync-meeting-notes` skill if installed |

**First-run bootstrap:** if `notes/daily-log.md` or
`notes/wrap-up-draft.md` don't exist, create them with a minimal header
(`# Daily Log` / `# Wrap-Up Draft`). If `context/rolling-context.md`
doesn't exist, skip the rolling-context comparison and log it in the
final report.

**Override paths** by setting env vars before running: `DAILY_LOG_PATH`,
`ROLLING_CONTEXT_PATH`, `WRAP_UP_DRAFT_PATH`. If unset, the defaults
above apply.

## Output discipline

The wrap-up stages most output to `notes/wrap-up-draft.md` for user
review. Do NOT write directly to `context/rolling-context.md` or other
destination files without explicit user approval.

### Recovery Rule (if you get off-track)

**If at any point you find yourself doing ANY of these, you are off-track:**
- Saving a Google Drive meeting transcript to a local markdown file
  (Drive is the source of truth — extract insights, don't duplicate)
- Listing Google Drive `fileId`s in your response text
- Skipping Step 0 and fetching transcripts before deciding Path A/B/C
- Appending to `notes/wrap-up-draft.md` without a timestamped section
  header (`## <YYYY-MM-DD HH:MM> — wrap-up`)
- Merging today's entry into yesterday's daily-log section instead of
  creating a new dated entry
- Writing to `context/rolling-context.md` directly (stage the diff to
  `notes/wrap-up-draft.md` for review)

**STOP. Reset.** Re-read Step 0; pick a path; stage writes to
`notes/wrap-up-draft.md` under a timestamped header; wait for user review.

## Step 0: Extract Meeting Notes

> **Always scan call notes (Ross, 11 Nov 2026).** Every SunUp and SunDown run must read every "Notes by Gemini"
> email (from:gemini-notes@google.com) and Drive notes doc since the last run that isn't in Scanned Docs, plus
> Melody's shared notes doc after mod calls. Never skip this step or leave notes "not scanned yet". Pull out
> Ross's actions, decisions and follow-ups owed to him, then add each note's ID to Scanned Docs.

Before reading transcripts, check Google Drive for new "Notes by Gemini"
meeting notes and recently shared documents.

**This step integrates with the companion `sync-meeting-notes` skill if
installed.** Detect installation by checking for
`~/.claude/skills/sync-meeting-notes/INSTRUCTIONS.md` (or the Cursor
equivalent under `.cursor/skills/sync-meeting-notes/`).

Pick one of three paths for meeting-note extraction. Do not prompt the
user — choose silently based on installation + staleness:

### Path A — sync installed, fresh (last run < 12h)

Read the mtime of `notes/meetings/_sync-log.json`. If it was updated in
the last 12 hours (12h = half the daily cycle — fresh within the same
calendar day, stale the next morning; prevents re-fetching the same
Drive docs twice in one wrap-up loop), `sync-meeting-notes` has already
fetched today's notes. **Do not fetch again.** Read the most recent
`## <YYYY-MM-DD HH:MM> — sync-meeting-notes` section from
`notes/wrap-up-draft.md` and reuse its extracted insights in Step 3 and
Step 4.

### Path B — sync installed, stale (≥ 12h old or `_sync-log.json` missing)

**Auto-invoke `sync-meeting-notes` as a pre-step.** Run Steps 1–8 of its
INSTRUCTIONS.md before continuing with wrap-up. Do NOT prompt the user.
When sync finishes, it will have appended its output to
`notes/wrap-up-draft.md` under its own timestamped section header —
read that section and reuse its insights for the rest of wrap-up.

### Path C — sync not installed

Run the inline Drive scan in Step 0a below using the rules inlined in
this skill. Wrap-up is standalone and does not require
`sync-meeting-notes` to function.

### 0a. Inline Drive scan (Path C, or headless fallback)

**Critical rules (apply to all three paths):** `fileId` is an opaque
token passed only to MCP tools (never to `Read`, never displayed).
Fetch each document with one `execute_tool` call on `user-gws-mcp`:
name `gdocs.get_document`, args `document_id`. If that fails,
`gdrive.read_file` with `file_id`. Process one document at a time
(fetch → extract → sync log → next).

1. Read `notes/meetings/_sync-log.json` and
   `notes/meetings/_sync-ignore.json` if they exist. Merge all `"id"`
   values into a single **skip-set**. (If neither file exists, treat the
   skip-set as empty — first run.)
2. Call `execute_tool` name `gdrive.search_files` on `user-gws-mcp`
   with `{ "query": "Notes by Gemini", "file_type": "document", "max_results": 100 }`.
3. Filter (also search `"[Notes Only]"` and accept titles `[Notes Only] <meeting> - YYYY/MM/DD HH:MM TZ`, skipping `[Transcript Only]`; Gemini's new format since Oct 2026): `name` ends with `- Notes by Gemini`, matches regex
   `/.+ - \d{4}\/\d{2}\/\d{2} .+ - Notes by Gemini$/`, `id` NOT in
   skip-set. Sort by date descending, cap at 5.
4. For each new meeting document: fetch with `gdocs.get_document`,
   extract a one-sentence summary + any decisions/action items/status
   changes, update `notes/meetings/_sync-log.json` immediately after
   each document (create the file with
   `{ "synced": [], "shared_docs": [] }` if it doesn't exist).
5. Hold extracted meeting insights in memory for Step 3 (daily log) and
   Step 4 (staging).

If 0 new meeting notes found: log "No new meeting notes" and continue.

### 0b. Scan recently shared documents (all paths)

Regardless of which path above ran, also check for Google Docs or
Sheets recently shared with or modified by others today.

1. Call `execute_tool` name `gdrive.search_files` on `user-gws-mcp`
   with `{ "query": "", "modified_after": "<today>", "max_results": 20 }`.
2. Filter: type is document or spreadsheet; `name` does NOT end with
   `- Notes by Gemini`; `id` NOT in the skip-set or the `"shared_docs"`
   array in `_sync-log.json`.
3. Cap at 5, sort by modified time descending.
4. For each: `gdrive.get_file` (`file_id`) for owner, then
   `gdocs.get_document` for Docs or `gdrive.read_file` for Sheets.
   Extract: title, owner, 1-2 sentence summary, and whether it requires
   action from the user (action items assigned, questions directed at
   the user, review requests, deadlines, @ mentions).
5. Append each to the `"shared_docs"` array in `_sync-log.json`:
   `{ "id": "...", "title": "...", "owner": "...", "processed": "<YYYY-MM-DD>" }`.
6. Hold for Step 4 staging under `## Shared Documents Received`.

If 0 new documents pass filters: log "No new shared documents" and
continue.

## Step 1: Find Today's Sessions

Determine today's date.

**First, check the scratch file.** Read `notes/sessions-today.md`. If
it exists and its header matches today's date, use these session
summaries as the primary source — each line is a timestamped summary
captured by an agent `stop` hook (Cursor or Claude Code) if one is
configured. Skip the transcript parsing below and go straight to
Step 2.

**Otherwise, detect the transcripts directory** using this shell
snippet — it handles both Cursor and Claude Code path conventions:

```bash
CWD=$(pwd)
CURSOR_SLUG=$(echo "$CWD" | sed 's|^/||; s|[/ ]|-|g')
CURSOR_DIR="$HOME/.cursor/projects/$CURSOR_SLUG/agent-transcripts"
CLAUDE_SLUG=$(echo "$CWD" | sed 's|[/ ]|-|g')
CLAUDE_DIR="$HOME/.claude/projects/$CLAUDE_SLUG"

if   [ -d "$CURSOR_DIR" ]; then TRANSCRIPTS="$CURSOR_DIR"
elif [ -d "$CLAUDE_DIR" ]; then TRANSCRIPTS="$CLAUDE_DIR"
elif [ -n "$TRANSCRIPTS_DIR" ] && [ -d "$TRANSCRIPTS_DIR" ]; then TRANSCRIPTS="$TRANSCRIPTS_DIR"
else echo "No agent transcripts found for $(pwd). Tried both Cursor and Claude Code paths. Set TRANSCRIPTS_DIR env var to override." && exit 1
fi
```

(macOS/Linux only in v1; Windows deferred.)

Each subdirectory under `$TRANSCRIPTS` is a chat session (UUID). Collect
the list of UUIDs modified today.

**If the detection snippet exits** with `No agent transcripts found`,
do NOT silently fall back to manual entry. Tell the user, verbatim:

> No agent transcripts directory exists for this workspace. Tried
> `~/.cursor/projects/<slug>/agent-transcripts/` and
> `~/.claude/projects/<slug>/`. Set the `TRANSCRIPTS_DIR` env var in
> your shell profile (or `CLAUDE.md`) to override, then re-run.

Then stop.

**If the directory exists but has no transcripts from today**, tell the
user and ask if they want to do a manual entry. Stop otherwise.

## Step 2: Read and Extract

### If using the scratch file:
Session summaries are already extracted — use them directly. For each
line, identify the key outcome, tag it, and note files/people
mentioned.

### If using transcripts:
For each transcript from today, read the `.jsonl` file inside the UUID
directory. The filename matches the directory name (e.g.,
`abc123/abc123.jsonl`).

**Context management:** Transcripts can be large. Read the first 500
and last 500 lines of each file. This captures opening context and
final outcomes.

**Extract from each session:**
- User queries: look for `<user_query>` tags in user messages
- Key outcomes: what got built, decided, shipped, drafted, or learned
- Files created or modified
- People mentioned (stakeholders, reviewers, eng)
- Tags: short bracketed labels that describe workstreams or categories
  relevant to the user. Reuse whatever tag vocabulary is already
  established in `notes/daily-log.md` — consistency matters more than
  naming. If the log is empty, propose 3–5 candidate tags based on
  today's sessions and let the user approve on first run.

Skip: system metadata, image base64 data, tool call JSON internals,
linter output, test suite output. Focus on what the user asked and
what changed.

**Include the current conversation** (the one where "wrap up" was
triggered) in the synthesis.

### Slack: received messages and all notifications

Run SunUp's Step 2 Slack sources for **today** (00:00 Europe/London to now), including item 5, the
full notifications sweep: every DM and group DM received, @mentions and group mentions, replies in threads Ross is
in, app/bot DMs, then open each notification's source thread or channel and read the context. Classify each as
needs Ross / FYI / already answered, and carry "needs Ross" items into the open items and reminder candidates.

### Sent-message sweep

Before listing open items or reminders, read all of Ross's sent Slack messages for the day (paginate every `cursor` page, as in Preflight Step 2), so that anything he has already answered is dropped and any promises he made ("I'll publish once it's back") become open items or reminder candidates.

### No-op check
Before continuing, **skip entirely** if all three are true:
- No transcripts from today (or only trivial activity — a single quick
  question, config tweak, etc.)
- No new meeting notes from Step 0a
- No new shared documents from Step 0b

Tell the user: "Nothing substantive to log today — skipping." Do NOT
write placeholders, empty entries, or "quiet day" notes.

## Step 3: Synthesize Daily Log Entry

Read the 2 most recent entries in `notes/daily-log.md` for format
reference. If the file doesn't exist, bootstrap with a
`# Daily Log\n\n---\n` header.

Follow the exact daily-log conventions already present in the file. If
no conventions exist yet, use this default template:

```markdown
## [Month] [Day], [Year]

**What moved forward:**

- **[Bold lead sentence].** Details with context. `[Tag]` `[Tag]`

**Who benefited:**
- [Name/group]: [how they benefited]

**Value demonstrated:**
- [Competency name] — [specific evidence]. `[Tag]`
```

Rules:
- Each bullet in "What moved forward" starts with a bold action
  sentence
- Tags: reuse the vocabulary established in `notes/daily-log.md` (see
  Step 2 for tag guidance)
- "Who benefited" names specific people or groups
- "Value demonstrated" maps to whatever competency language the user's
  organization uses, or plain English (e.g., "risk mitigation",
  "cross-team alignment", "technical judgment") if none

**Direct write:** insert the new entry into `notes/daily-log.md` as the
first `## [Date]` section after the header/separator.

## Step 4: Stage wrap-up-draft.md

Append all non-daily-log output to `notes/wrap-up-draft.md` under a
**timestamped section header**:

```markdown
## <YYYY-MM-DD HH:MM> — wrap-up
```

**Append, do not overwrite.** `wrap-up-draft.md` is a shared staging
area — the `sync-meeting-notes` skill may have written to it earlier
in the day, and the user reviews everything together before applying.
Each skill's writes live under its own timestamped section header so
the user can tell them apart.

Under your timestamped header, include the sub-sections below. Omit
any sub-section that has no content:

### Rolling Context Updates (for review)

Skip this sub-section entirely if `context/rolling-context.md` doesn't
exist.

Compare today's outcomes against the file. Flag:
- Completed milestones (move from upcoming to done)
- Status changes (phase shifts, blockers resolved/created)
- New or invalidated assumptions
- New deadlines or milestones
- New decisions that change direction

Format each proposed change as:
```
- [ ] [Section]: [proposed change] (source: [session/meeting])
```

### Shared Documents Received (for review)

One sub-block per document from Step 0b:
```
### [Document title]
- **From:** [owner email]
- **Summary:** [1-2 sentences]
- **Action needed:** [Yes/No — if yes, what specifically]
- [Drive link]
```

### Captured Learnings (for review)

Scan today's sessions for patterns worth promoting into persistent
rules or context. This catches learnings the user didn't explicitly
capture mid-session.

**What to look for:**

| Signal | Example | Likely destination |
|---|---|---|
| **User corrected agent output** | "No, do it this way" / "That's wrong, it should be..." | Agent behavior rule |
| **Same mistake/pattern repeated** | Agent made the same error twice, or user asked for the same thing twice | Rule file |
| **New tool behavior discovered** | API quirk, MCP parameter requirement, auth gotcha | Rule file or project context |
| **Stakeholder preference revealed** | "X always wants...", "Y prefers..." | Stakeholder notes |
| **Process convention established** | "From now on, do X before Y" | Existing rule file or new rule |
| **Bug fix with broader lesson** | Fixed something that could recur in another context | Relevant skill's INSTRUCTIONS.md or a rule |

Ignore: one-off facts (those go in rolling context), event-specific
decisions, and things already captured in existing rules.

Format each candidate:
```markdown
### [Short description]
- **Learning:** [The pattern or rule, written as an instruction]
- **Source:** [Which session it came from]
- **Proposed destination:** [File path]
- **Type:** new rule file / append to existing rule / stakeholder notes / skill fix
```

Cap at 5 candidates per day. Quality over quantity. If none found,
omit the sub-section.

## Extra checks (Ross, 22 Oct 2026: "do that entire list")

Run these alongside the Slack/Gmail/calendar steps (in parallel where possible). Each feeds the open items and
reminder candidates. Keep each to a few lines in the output; skip a section with nothing in it. If a source can't be
reached (e.g. headless runs without that connector), say "not checked" for it, never guess.

1. **Setlist health** (`~/community-tools`; gcloud as rossmiller@spotify.com, project spotify-community):
   - Live version: `curl -s https://spotify-community.web.app/nsacm/changelog.json` (top release).
   - Errors and slow requests since the last run: `gcloud logging read` on `resource.type="gae_app"`,
     `module_id="community-export"` request_log; report 5xx count and the p90 of user-facing `/api/nsacm/*`
     routes (exclude cron: tick, poll, spam/live, premod/attack, health-check). Flag any route with p90 > 5 s.
   - Overnight (SunUp) or today (SunDown): Missed posts, the coverage check result, and any spam attack
     (Firestore `nsacm_meta/spam_attack` `active`, or the coverage email in Gmail).
   - SunDown also: posts closed today and anything still waiting past its reply target, if the Reports API or
     the coverage email shows it.
2. **PRs, reviews and agents:** `gh pr list --repo community-platform/community-tools --state open` (and
   `--author @me`); for each, the latest Xirp verdict (issues waiting on Ross, or clean and ready to merge).
   Honk sessions: `list_honk_sessions` / `get_honk_session` for sessions that finished or failed since the last run.
   Failed deploys or CI checks on master.
3. **Jira and Groove:** Jira issues assigned to Ross or updated since the last run (Atlassian MCP
   `searchJiraIssuesUsingJql`, e.g. `assignee = currentUser() AND updated >= -1d`), plus S4D/DoD health updates due
   this week in Groove and any blockers.
   **Jira notifications (Ross, 18 Dec 2026):** what other people did on Ross's tickets since the last run, the
   things Jira would notify him about. Query `(assignee = currentUser() OR reporter = currentUser() OR watcher =
   currentUser() OR comment ~ currentUser()) AND updated >= "<last run>"` with `fields: ["comment", "changelog"]`,
   then keep only entries whose author is not Ross: new comments (one-line gist), @mentions of Ross (flag these
   first), status changes, assignments to Ross, and due-date or sprint changes. Group by ticket, newest first,
   and say which need a reply. Skip bot/automation noise unless it changes status or assignee. If the Atlassian
   MCP isn't available (scheduled runs), write "Jira notifications: not checked".
4. **Community site:** HLV and community.spotify.com up (curl the homepage and an API path, status 200), certificate
   expiry (`echo | openssl s_client -connect community.spotify.com:443 2>/dev/null | openssl x509 -noout -enddate`;
   flag under 30 days), and Ongoing Issues that changed (HLV API, category Ongoing Issues).
5. **People:** who on the Community team and close collaborators is off today or tomorrow (calendar OOO events,
   Slack status), and birthdays or work anniversaries if Bandmanager exposes them.
6. **Meeting prep (SunDown for tomorrow, SunUp for today):** for each meeting, the last notes with those people
   (Drive "Notes by Gemini" / `notes/meetings/`) and any open actions Ross owns from them, one line each.
7. **Costs (weekly, Mondays, or when asked):** open Cloud Billing reports for project spotify-community in Ross's
   Chrome (billing account 01EB05-B1778F-D20612, read-only) and report month-to-date, forecast and any jump over 25%.
8. **Follow-ups owed to Ross:** things others promised him (Slack/Gmail/meeting notes: "I'll send…", "by Friday")
   that are now overdue, with who and where.
9. **Google Docs/Sheets/Slides notifications:** Gmail `from:comments-noreply@docs.google.com newer_than:14d` (and
   `"mentioned you" OR "assigned you an action item"`, which also arrive "via community@"). For each, open the doc's
   comments (Drive `list_comments`) and list every UNRESOLVED comment that @-mentions Ross or is assigned to him, with
   doc link, who, what's asked and any due date (in the comment or the linked meeting notes). Skip resolved ones and
   ones Ross already replied to. Put anything with a date in the next 7 days, or overdue, under "Due / missed" at the
   top; offer a calendar hold for dated asks. (Ross, 17 Dec 2026: the Pulse and Bi-annual tags were missed.)

## Step 4b: Reminder candidates (calendar)

Scan the Slack, Gmail and meeting-note items already gathered for
**dated commitments**: someone gives a deadline ("by Nov 3rd"), Ross
agrees to deliver something later ("I'll pull it once it's back up"),
or a follow-up date is set ("after wellness week", "until Oct 30").

For each, propose a reminder: title (`Reminder: <verb> <thing> for <person>`),
date/time (a 30-min slot before the stated deadline, working hours, Europe/London,
avoiding existing meetings), and a description with the source link.
Skip anything already on the calendar (check with `gcal.list_events`
across the date) or already done.

Render as a numbered `## Step 4b: Reminders to add` list. **Never create
without approval.** When Ross says "add N" / "add all", create each with
`gcal.create_event` on his primary calendar, no attendees, a popup
reminder, then confirm with the event link. Record created reminders
in the state file so they're not proposed again.

## Step 5: Report & Apply After Review

Tell the user:
- What was written to the daily log (summary line)
- How many rolling context updates were proposed
- How many shared documents were flagged
- How many learnings were captured (if any)
- Any files that were skipped because they don't exist (e.g., "skipped
  rolling-context comparison — file not configured")
- **Ross (22 Oct 2026): don't ask.** Apply the rolling context updates, learnings and memory changes
  straight away (they only touch local notes and memory), then list what changed. Still ask before
  creating calendar reminders, sending anything, or editing a repo that needs a PR.

If the user confirms, read the timestamped section you just wrote in
`notes/wrap-up-draft.md` and apply the changes to the real files. If
they decline or want to edit first, stop.

---

## Autonomous Mode (optional)

This skill can also run autonomously via Claude Code on a schedule
(e.g., 5PM weekdays) using `launchd` (macOS) or `cron` (Linux).

**Required scaffolding (not included in this skill):**

- `scripts/wrap-up.sh` — wrapper that invokes `claude` in headless mode
  with a prompt that triggers this skill, writing `stdout`/`stderr` to
  a log file
- `scripts/wrap-up-prompt.md` — the prompt passed to `claude` (for
  Claude Code runs, the MCP rules from Step 0 should be inlined
  verbatim because skill files aren't loaded in headless mode)
- A launch agent plist (macOS) or cron entry (Linux) pointing at
  `wrap-up.sh`

See the sibling `sync-meeting-notes` skill for a parallel autonomous
pattern, and the Preflight companion skill for an example launch agent
layout.

**Behavior:** If the machine is asleep at the scheduled time, `launchd`
runs the job when it wakes. If no substantive transcripts exist for
the day, the agent exits without writing.

---

## Extend this skill

Wrap-up writes to `notes/wrap-up-draft.md` under a timestamped
`## <YYYY-MM-DD HH:MM> — wrap-up` header, and to `notes/daily-log.md`
directly. You can hook your own end-of-day skill into this pipeline:

1. Write a skill that appends to `notes/wrap-up-draft.md` under its
   own timestamped header (`## <timestamp> — <your-skill>`). Never
   overwrite prior sections — the user reviews everything together.
2. Trigger it from wrap-up by adding a Step (e.g., Step 2.5) that
   detects your skill's installation and auto-invokes it, mirroring
   the Step 0 integration pattern with `sync-meeting-notes`.
3. Your skill's output will be reviewed alongside wrap-up's when
   Step 5 asks "apply now?".

**Example use case:** a role-specific impact-log extension that scans
the freshly written daily-log entry and produces framework-aligned
impact entries for promo evidence.
