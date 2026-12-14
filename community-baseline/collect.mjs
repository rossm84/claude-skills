// Read-only: collects Community baseline numbers from GSC + GA4 in Ross's Chrome (CDP 9224).
// Usage (from ~/notes/site-audit so playwright resolves):
//   cp ~/.claude/skills/community-baseline/collect.mjs ./_cb_tmp.mjs && node _cb_tmp.mjs <gateway> <yyyymmdd_start> <yyyymmdd_end> <yyyymmdd_ly_start> <yyyymmdd_ly_end>; rm _cb_tmp.mjs
import { chromium } from 'playwright';
const [gw, a, z, la, lz] = process.argv.slice(2);
const v = await (await fetch(`http://${gw}:9224/json/version`,{headers:{Host:'localhost'}})).json();
const b = await chromium.connectOverCDP(v.webSocketDebuggerUrl.replace(/ws:\/\/[^/]+/, `ws://${gw}:9224`), {headers:{Host:'localhost'}});
const p = await b.contexts()[0].newPage();
const rid = encodeURIComponent('https://community.spotify.com/');
const flat = t => t.replace(/\s+/g,' ');
// GSC performance
for (const [s,e] of [[a,z],[la,lz]]) {
  await p.goto(`https://search.google.com/search-console/performance/search-analytics?resource_id=${rid}&start_date=${s}&end_date=${e}`); await p.waitForTimeout(12000);
  const t = await p.innerText('body'); const i = t.indexOf('Total clicks'); console.log('GSC', s, e, flat(t.slice(i, i+160)));
}
// GSC index coverage
await p.goto(`https://search.google.com/search-console/index?resource_id=${rid}`); await p.waitForTimeout(12000);
const t2 = await p.innerText('body'); const j = t2.indexOf('Not indexed'); console.log('INDEX', flat(t2.slice(j, j+60)));
console.log((await p.$$eval('tr', trs=>trs.map(r=>r.innerText.replace(/\s+/g,' ').trim()).filter(Boolean))).join('\n'));
// GA4 saved community reports (already filtered to community.spotify.com). Default range = last 28 days.
for (const [name,id] of [['Traffic by channel','16548813828'],['Events','16548795560']]) {
  await p.goto(`https://analytics.google.com/analytics/web/#/a139303598p356140795/reports/explorer?r=${id}`); await p.waitForTimeout(14000);
  const t = await p.innerText('body'); const i = t.indexOf('Last 28 days'); console.log('GA4', name); console.log(t.slice(i, i+3000).replace(/\n\s*\n/g,'\n'));
}
await p.close(); await b.close();
