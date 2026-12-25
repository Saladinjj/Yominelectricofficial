# Semrush capture attempt — 2026-12-25 — BLOCKED

Purpose: US keyword evidence for the 2026-12-25 daily cycle (Keyword Gap + Keyword Magic Tool).
Mode: read-only; no exports, no settings changes.

## Result

**0 rows captured.** The report returned an application error and the gateway session then expired.

## Access trail

| Step | URL | State |
|---|---|---|
| 1 | `https://dash.3ue.co/en/#/page/m/home` | signed in, Saladin / salah.eddine@cnyomin.com; subscription "SEO Tools (1)", expiry 2027-01-09 17:07; node `Node 15 Multiplier X 1 GURU` |
| 2 | `https://sem.3ue.co/home/?__gmitm=…` | gateway home rendered |
| 3 | `https://sem.3ue.co/analytics/keywordgap/?db=us` | setup form rendered: You `yominelectric.com`; competitors `comperepower.com`, `acrelenergy.com`, `elmeasure.com`; database `US` |
| 4 | Keyword Gap report | header `Database: n/a · Device: n/a · Date: n/a · Currency: USD`; body: "Something went wrong — Don't worry though, we are aware of the issue and are working to fix it. Please try again later." Retried once, re-entered once — same status, no rows |
| 5 | `https://sem.3ue.co/analytics/keywordmagic/?q=…&db=us` | tab redirected to `https://dash.3ue.co/en/#/login` — "Logout Token 无效或过期" |

## Consequence for the cycle

No keyword metric was measured, so none is reported. Topic selection for 2026-12-25 was made by corpus-gap analysis (see `reports/indexing/2026-12-25.md` §5) and is labelled as such. The gateway needs re-authentication before the next research attempt.
