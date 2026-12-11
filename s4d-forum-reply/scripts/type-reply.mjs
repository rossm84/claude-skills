// Types a reply into an HLV thread's comment box in Ross's Chrome (CDP bridge). Never posts or saves a draft.
// Usage: node type-reply.mjs <thread-url> <text-file> [mention-username]
// The text file holds the body without the greeting; with a mention, "Hi @user," goes first as a real mention.
import { createRequire } from 'module';
import { execSync } from 'child_process';
import fs from 'fs';
const require = createRequire('/home/rossmiller/notes/site-audit/');
const { chromium } = require('playwright');
const [url, file, mention] = process.argv.slice(2);
const gw = execSync("ip route | awk '/default/{print $3}'").toString().trim();
const v = await (await fetch(`http://${gw}:9224/json/version`, { headers: { Host: 'localhost' } })).json();
const b = await chromium.connectOverCDP(v.webSocketDebuggerUrl.replace(/ws:\/\/[^/]+/, `ws://${gw}:9224`), { headers: { Host: 'localhost' } });
let p;
if (process.env.NEW_WINDOW) {   // own window so Ross can see several replies side by side
  const s = await b.newBrowserCDPSession();
  await s.send('Target.createTarget', { url, newWindow: true });
  for (let t = 0; t < 20 && !p; t++) { await new Promise(r => setTimeout(r, 500)); p = b.contexts()[0].pages().find(x => x.url().includes(url.split('/discussion/')[1].split('/')[0])); }
  await p.waitForLoadState('domcontentloaded'); await p.waitForTimeout(4000);
} else { p = await b.contexts()[0].newPage(); await p.goto(url, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(4000); }
const ed = p.locator('[contenteditable="true"]').last();
if (!(await ed.count())) { console.log('NO_EDITOR: probably signed out'); await b.close(); process.exit(2); }
await ed.scrollIntoViewIfNeeded(); await ed.click(); await p.waitForTimeout(400);
// Clear anything already in the box (one Ctrl+A only selects a paragraph in Slate).
for (let t = 0; t < 15 && ((await ed.innerText()).trim() || await ed.locator('a').count()); t++) {
  await p.keyboard.press('Control+End'); await p.keyboard.press('Control+Shift+Home'); await p.keyboard.press('Backspace'); await p.waitForTimeout(150);
}
if (mention) {
  await p.keyboard.type('Hi @' + mention.slice(0, Math.max(4, mention.length - 3)), { delay: 120 });
  await p.waitForTimeout(2500);
  const opts = await p.locator('[role="option"]').allInnerTexts();
  const i = opts.findIndex(o => o.trim().toLowerCase() === mention.toLowerCase());
  if (i < 0) { console.log('MENTION_NOT_FOUND', JSON.stringify(opts.slice(0, 5))); }
  else { for (let k = 0; k < i; k++) await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await p.waitForTimeout(400); await p.keyboard.type(','); }
  await p.keyboard.press('Enter');
}
const lines = fs.readFileSync(file, 'utf8').replace(/\s+$/, '').split('\n').filter(l => l.trim()); // each Enter is already a spaced paragraph; blank lines would double the gap
// URL lines are typed with a trailing space so the editor autolinks them (insertText leaves plain text).
for (let i = 0; i < lines.length; i++) {
  if (/https?:\/\//.test(lines[i])) { await p.keyboard.type(lines[i] + ' ', { delay: 20 }); await p.waitForTimeout(300); }
  else if (lines[i]) await p.keyboard.insertText(lines[i]);
  if (i < lines.length - 1) await p.keyboard.press('Enter');
}
await p.waitForTimeout(800);
const shot = process.env.SHOT || '/tmp/s4d-reply.png';
await p.screenshot({ path: shot });
console.log('TYPED. mention link:', await ed.locator('a.atMention').count(), 'links:', await ed.locator('a[href^="http"]:not(.atMention)').count(), 'screenshot:', shot);
await b.close();
