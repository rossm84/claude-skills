---
name: community-baseline
description: Use when Ross says "run community baseline", "monthly baseline", "update the baseline sheet", or the monthly calendar hold fires. Collects community.spotify.com Google Search (GSC) and GA4 numbers from Ross's Chrome and appends a row to each tab of the baseline sheet, then updates CPM-36.
---

# Community site monthly baseline

Sheet: https://docs.google.com/spreadsheets/d/1uSw-KC3r4GVbhl7hFtOB1agDRsVKMIoBsBYLAMjzYks/edit
Tabs: "Google search (GSC)", "Site traffic (GA4)", "Index coverage", "How to read this". First recorded 14 Dec 2026 (CPM-558).

## When
1st working day of each month (calendar hold "Community baseline: monthly re-measure"). If missed, run on the closest date; the windows below are date-based so late runs still compare like for like.

## Steps
1. Check Chrome bridge is up: `curl -s -H "Host: localhost" http://$(ip route | awk '/default/{print $3}'):9224/json/version`. If not, ask Ross to open Claude Chrome. If GSC/GA show a sign-in page, ask Ross to sign in (never type credentials).
2. Windows: previous full calendar month (e.g. run 1 Feb → 1–31 Jan) and the same month last year.
3. Collect (read-only):
   `cd ~/notes/site-audit && cp ~/.claude/skills/community-baseline/collect.mjs ./_cb_tmp.mjs && node _cb_tmp.mjs $(ip route | awk '/default/{print $3}') <start> <end> <ly_start> <ly_end>; rm -f _cb_tmp.mjs`
   GA4 saved reports default to last 28 days; if you need the calendar month, note that in the row's Notes.
4. Append rows with gsheets.update_spreadsheet (append: true), one per tab, matching the existing columns. Clicks per day = clicks / days. Add a "change vs last year" row on the GSC tab.
5. Comment on CPM-36 with the headline (clicks/day, YoY %, CTR, indexed, 404 count) and the sheet link. Flag anything that moved >10%.
6. Tell Ross the headline in 2–3 lines. Do not post to Slack unless he asks (draft only).

## Gotchas
- GA4 property CSAT | GA4 also holds support.spotify.com: always use the saved "Community –" reports (filtered Hostname = community.spotify.com), in the GA4 left menu under "Community site".
- Chrome viewport is 2752 CSS px at DPR 1.25; screenshots are 3440 px wide. Divide screenshot coords by 1.25 for mouse clicks.
- Direct traffic has ~10% engagement (bot-heavy); read Organic Search as the meaningful channel.
- GSC date params: `&start_date=YYYYMMDD&end_date=YYYYMMDD`. Data lags ~2 days.
