# Semrush capture attempt — 2026-12-26 — BLOCKED

Purpose: US keyword evidence for the 2026-12-26 daily cycle (Keyword Magic Tool for four candidate seeds + Keyword Gap against the three verified B2B competitors).
Mode: read-only; no exports, no settings changes, no login attempted.

## Result

**0 rows captured.** The gateway session token is expired and both entry points land on the login page. The capture stopped at the first auth wall, per the standing rule.

## Access trail

| Step | URL | State |
|---|---|---|
| 1 | `https://dash.3ue.co/en-US/#/page/m/home` | redirected to `https://dash.3ue.co/en/#/page/m/home` — title "Tools Share", blank shell |
| 2 | existing signed-in tab on `https://dash.3ue.co/en/#/page/m/home` | cached UI only: "Saladin", `salah.eddine@cnyomin.com`, "SEO Tools (1)", node `Node 15 Multiplier X 1 GURU`, OPEN button |
| 3 | OPEN button (SEO Tools) | landed on `https://dash.3ue.co/en/#/login` — `Token 无效或过期 请重新登录 code 1` |
| 4 | `https://sem.3ue.co/` directly | bounced to `https://dash.3ue.co/en/#/login` — `semrush 授权信息无效, 请重新登陆` |

Seeds requested and not attempted (blocked before the tool opened): `current transformer 1a 5a`, `emergency lighting maintained non-maintained`, `busbar`, `energy meter`. Keyword Gap (yominelectric.com vs comperepower.com / acrelenergy.com / elmeasure.com) not attempted.

## Consequence for the cycle

No keyword metric was measured, so none is reported: no volume, KD, CPC, intent or competitive-density figure appears anywhere in this run. Topic selection was made by corpus-gap and catalogue analysis (see `reports/indexing/2026-12-26.md` §5) and is labelled as such. Google Trends was not queried either — the shared research session ended at the same auth wall, and the two previous cycles returned the host guard `-3016` for the Trends helper.

The gateway needs a human re-login on `dash.3ue.co` before the next research attempt.
