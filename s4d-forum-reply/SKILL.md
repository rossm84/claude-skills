---
name: s4d-forum-reply
description: Use when Ross shares a community.spotify.com thread link (Spotify for Developers / S4D or other forum boards) or pastes a developer's question and wants a reply drafted, typed into the thread in his Chrome, or the thread tidied (split comments into own threads, move replies, delete duplicates). Triggers - a forum thread link, "draft a reply", "follow on response", "split them off", "put it in my browser".
---

# S4D forum reply

Ross posts as ThePodFather. You draft, place the text and tidy threads. **Ross always clicks Post himself.**

## 1. Read first
- A thread link from Ross usually means a follow-up: read every comment before drafting (API: `GET /comments?discussionID=<id>&expand=insertUser`, token `$VANILLA_TOKEN_FORUM` from ~/.bashrc, header `User-Agent: curl/8.5.0`).
- Terms and Policy copies: `~/notes/s4d-terms/` (policy.txt, terms.txt). Quote the section that decides it.
- Research every answer so it's right (Ross, 14 Dec). Always check the docs first: the local Terms/Policy copies plus the public developer docs (developer.spotify.com documentation, quota modes, blog/announcements). Then ask Ross whether to dig deeper (Slack, AiKA, internal teams) before doing it. Never draft from memory or guesses; if something can't be verified, say so to Ross.

## 2. Draft (Ross's rules)
- Short and direct, but not cold. Answer the deciding point, then stop. Don't list what the docs don't cover, and don't invite back-and-forth.
- Pre-approval questions: "We can't pre-approve apps through the community, but based on what you've described…"
- On a no: "I understand this may not be the answer you were hoping for…". Close with "Thanks again for reaching out." Never "good luck".
- Never write "you can". Ask the user to take the action, not Ross.
- Never signal approval ("sounds fine", "is a Non-Streaming SDA so it can be sold"). State the rule that decides it and leave the user to apply it. (Ross, 11 Dec)
- If the comment was split out of another thread, open by saying it was moved so it gets a proper answer.
- Follow-ons (Ross, 14 Dec): if the thread already has a reply from ThePodFather, treat the request as a follow-on. Answer only the new question. Don't repeat "we can't pre-approve" or anything else already said, and don't add the Terms/Policy/Web API doc links again.
- Wrap-ups (Ross, 22 Dec): if the user only confirms or closes out ("that worked", "I'll just remove the quotes"), no reply is needed. Mention it to Ross instead of typing one.
- Feature requests (Ross, 14 Dec): say we'll record it as feedback on something they'd like to see introduced, e.g. "We'll record this as feedback on something you'd like to see introduced." Don't say it's been passed to a team, and don't promise changes or timelines.
- Partnership requests (Ross, 14 Dec): "We aren't able to comment on or arrange partnerships with third parties through the community. Partner access on Spotify for Developers is by invitation only:" then the link https://developer.spotify.com/partner on its own line. Never quote "partners do not apply but are invited" (Ross, 22 Dec). Then quote the Policy section that decides the use case. Hardware makers: Partner docs say "Apply for Commercial Hardware access and follow the onboarding steps" (https://developer.spotify.com/partner/documentation) — mention only for hardware. Products in a business's own app: Business tier application. Never link spotifyforpartners.com (owner/consent unconfirmed; it's telco/reseller deals), never give contacts, forms, Newsroom lines; old Hubo Google Form link is dead. DJ apps (djay, Serato, rekordbox) are invited agreements (Newsroom 24 Sep 2025).
- Show the draft in chat (code block) first.
- To redo a reply already typed: clear the editor fully first (repeat Ctrl+End, Ctrl+Shift+Home, Backspace until innerText is empty). A single Ctrl+A only selects one paragraph in HLV's editor.

## 3. Place it in Ross's Chrome (when asked, or offer)
```bash
NEW_WINDOW=1 SHOT=/path/shot.png node ~/.claude/skills/s4d-forum-reply/scripts/type-reply.mjs <thread-url> <body.txt> <username>   # NEW_WINDOW: own window (several replies at once)
```
- body.txt holds the body without the greeting. The script types "Hi @username," as a **real mention** using the picker. Plain "@name" text does not notify.
- Links must be clickable (Ross, 11 Dec): put each URL on its own line in body.txt. The script types URL lines with a trailing space so HLV autolinks them as link cards, and clears the box before typing. Check the `links:` count it prints.
- It never clicks Post Comment and never saves a draft. Read the screenshot to check.
- `NO_EDITOR` means Ross is signed out. Open https://spotify.okta.com/app/spotify_buildkitespotifycommunity_1/exk1dz8ydvg2wCYKD1t8/sso/saml?fromHome=true in his Chrome and **ask Ross to sign in**. Never type credentials.
- Chrome bridge details: memory `chrome-debug-bridge.md`.

## 4. Tidy a thread (live changes: list them and get Ross's yes first)
```bash
S=~/.claude/skills/s4d-forum-reply/scripts/hlv.sh
$S split <commentID> "<clear title>"      # own S4D thread, poster becomes author (Setlist method)
$S move <commentID> <targetDiscussionID>   # e.g. a reply that belongs with a split comment
$S delete <commentID>                      # duplicates only
```
- S4D (category 246) only accepts `help-question`. Splits leave HLV's placeholder as the opening post, with the comment as the first reply.
- Nobody is notified when a comment moves: tag them in the reply.
- Never resend the rendered body from a plain GET as rich2. That breaks the post. `move` uses `/edit` and checks for this.
- Afterwards, offer: a Slack draft splitting the new threads between Ross and Albin (DM D0BS589D2DU; Business tier/KYB → Albin, policy/use case → Ross), and a short reply in the original thread listing what changed.
