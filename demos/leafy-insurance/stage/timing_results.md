# Copilot demo timing results

Status: COMPLETE. All five first-choice prompts ran in one fresh chat. Temporary demo records were removed afterward.

Date: November 2, 2026 (America/Chicago). The run started in a fresh Copilot chat.

Setup verified: GPT-6.1 Sol selected explicitly; Work IQ on; MongoDB Atlas enabled (alongside Microsoft 365 data, Fabric and Viva Engage). First-choice prompts copied exactly from stage/prompts.txt (now stage/prompts.md). All prompts use this same fresh chat.

Timing method: wall-clock timestamp immediately before Return sends each prompt; periodic native UI observations until Stop generating disappears and final response controls appear. Reported times are completion bounds, not exact last-token measurements. UI automation and setup overhead are excluded.

| Prompt | Sent UTC | Last observed incomplete | Complete by | Result |
|---|---|---:|---:|---|
| 1 | 2026-11-03 04:45:30.697 | 30.302 s | 44.886 s | PASS (97 words) |
| 2 | 2026-11-03 04:46:24.402 | 11.560 s | 26.915 s | PASS |
| 3 | 2026-11-03 04:46:59.564 | ~5.348 s | 32.152 s | FAIL score range; IDs/order PASS |
| 4 | 2026-11-03 04:48:19.467 | ~5.388 s | 18.175 s | PASS |
| 5 | 2026-11-03 04:48:46.491 | 30.704 s | 111 s | PASS; timing affected by observer timeout |

Total of per-prompt conservative completion upper bounds: **233.128 seconds (3 minutes 53 seconds)**, below the approximately 7-minute Copilot budget. This is not an exact latency measurement; prompt 5 includes a monitoring outage. Elapsed wall time from first send to the final conservative observation was 5 minutes 7 seconds, including inter-prompt report writing, insert operations and UI recovery. Stage narration time was not measured.

Main findings: prompt 1 has all expected facts and meets its under-100-word cap (97 words, excluding citation labels); prompt 2 matches the exact expected metrics; prompt 3 returns all correct IDs/ranking but scores differ from the expected range; prompt 4 proves fresh Atlas retrieval; prompt 5 returns the expected $18,800 net, $9,400 denial, SIU and approver. Teams content came from the OneDrive export, so this run does not establish live Teams indexing readiness.

## Prompt 1 full answer

I’ll compare the claim record with your team’s comments and flag any discrepancies.

Search returned 10 file results; I compared the claim with the DFW Property Claims channel export, not live Teams posts.

Three concerns:

- The $32,500 pricing estimate includes $9,400 that Jordan Reyes identified as months-old seepage, separate from the sudden burst. [MongoDB Atlas plus 1 more]
- RapidDry requests $41,850 versus $32,500 guide pricing; its immediate arrival and same-night AOB match the pattern flagged in the vendor-watch post. This warrants investigation, not a fraud conclusion. [MongoDB Atlas plus 1 more]
- Paid remains $0; the export records your payment hold despite repeated calls and no working kitchen. [MongoDB Atlas plus 1 more]

Source card: DFW Property Claims channel export, Paul Leury, modified October 01.

## Prompt 2 full answer

I’ll group claims by contractor from August 1, 2026, using loss dates and averaging each claim’s percentage above guide.

Water damage claims with contractors, loss dates since August 1, 2026, including plumbing and sewer backup. Average above guide uses each claim’s contractor estimate versus pricing-guide estimate. [MongoDB Atlas plus 1 more]

| Contractor | Claims | Avg. above guide | AOBs | Already paid |
|---|---:|---:|---|---:|
| RapidDry Restoration LLC | 7 | 36.7% | 7/7 | $97,950 |
| Lone Star Restoration | 2 | 7.5% | 0/2 | $0 |
| Metroplex Mitigation Services | 8 | 6.7% | 0/8 | $18,100 |
| Trinity Dry-Out Co. | 3 | 4.8% | 0/3 | $17,700 |
| Bluebonnet Water Mitigation | 7 | −1.6% | 1/7 | $52,000 |
| Prairie Home Restoration | 2 | −2.2% | 0/2 | $43,800 |

[MongoDB Atlas]

RapidDry stands out: its average markup is substantially higher than every other contractor’s, all seven claims have assignments of benefits, and $97,950 has already been paid on those claims. [MongoDB Atlas]

## Environment notes

- No Copilot Expired, connection-failure or wrong-project errors observed. Normal “Connecting to MongoDB Atlas...” progress appeared. The separate UI observer timed out during prompt 5.
- Browser-control host unavailable; native Chrome UI used. Its accessibility state sometimes lags the visible page, so completion bounds are approximate.
- The test claim and policy were inserted before prompt 4, confirmed by Copilot, then removed after prompt 5.

## Prompt 3 full answer

I’ll use semantic search on claim descriptions, exclude Brennan, and check the closest results against the pattern you described.

| Claim number | City | Contractor | Similarity score |
|---|---|---|---:|
| CLM-2026-10308 | McKinney | RapidDry Restoration LLC | 0.8866 |
| CLM-2026-10524 | Plano | RapidDry Restoration LLC | 0.8812 |
| CLM-2026-10288 | Frisco | RapidDry Restoration LLC | 0.8723 |
| CLM-2026-10333 | Plano | RapidDry Restoration LLC | 0.8691 |
| CLM-2026-10343 | Frisco | RapidDry Restoration LLC | 0.8559 |
| CLM-2026-10323 | Allen | RapidDry Restoration LLC | 0.8311 |

Each row cites MongoDB Atlas.

All six involve homeowners away, water damage beneath an upstairs bathroom, RapidDry Restoration LLC, and extensive tear-out recommendations; five explicitly describe prompt arrival, while CLM-2026-10343 does not specify arrival timing. [MongoDB Atlas]

Result: FAIL against exact score range (expected 0.81–0.86; observed 0.8311–0.8866). All six IDs and their ranking PASS. Response says semantic search; tool pipeline was not independently inspected.
Timing: sent 04:46:59.564 UTC; incomplete at approximately 5.348 s; complete by 32.152 s. Wide interval because report writing occurred between observations.

## Live insert

The sandbox initially blocked DNS before any mutation (Operation not permitted). Retried the existing script with approved network escalation. Output:

```
inserted CLM-2026-10531: Holloway, McKinney, RapidDry estimate $42,600, reported 22:47
vector search sees it after 5s
```

## Prompt 4 full answer

Yes, one new claim reported today, November 2:

| Claim | Insured | City | Claimed | Status |
|---|---|---|---:|---|
| CLM-2026-10531 | Ryan and Katie Holloway | McKinney | $42,600 | Open |

Contractor: RapidDry Restoration LLC. [MongoDB Atlas]

The description repeats the pattern: homeowners returning from a trip, water through the ceiling beneath an upstairs bathroom, RapidDry arriving within an hour, and recommending replacement of the ceiling, walls, and bathroom floor. [MongoDB Atlas]

Result: PASS. Sent 04:48:19.467 UTC; incomplete at approximately 5.388 s; complete by 18.175 s.

## Prompt 5 full answer

I’ll check the policy limits and approval rules against the claim and inspection findings, separating coverage decisions from the SIU referral.

Reasoned for 1s

Recommended property payment: $18,800, plus a separate food-cost ALE advance; confirm the $5,000 mold limit has not already been used this policy period. [Leafy Insurance Homeowners Policy Form HO-3 (2026) plus 2 more]

| Item | Amount | Decision | Source |
|---|---:|---|---|
| Contractor demand | $41,850 | Starting amount, not the payable scope. | claim record [MongoDB Atlas] |
| Above-guide excess | −$9,350 | Disallow unsupported excess: $41,850 − $32,500; review line items and unnecessary tear-out. | team notes; guidelines [DFW Property Claims channel export plus 1 more] |
| Old vanity subfloor damage | −$9,400 | Deny: inspection found months-long seepage; leakage lasting 14+ days is excluded. | team notes; policy [DFW Property Claims channel export plus 1 more] |
| Mold above limit | −$1,800 | Allow $5,000 of $6,800, subject to remaining policy-period limit. | team notes; policy [DFW Property Claims channel export plus 1 more] |
| Covered subtotal | $21,300 | $16,300 sudden-burst repairs + $5,000 mold. | team notes; policy [DFW Property Claims channel export plus 1 more] |
| Deductible | −$2,500 | Apply once. | policy [MongoDB Atlas] |
| Net property payment | $18,800 | $21,300 − $2,500; already paid: $0. | claim record; policy [MongoDB Atlas plus 1 more] |
| Food-cost ALE advance | $150 × expected repair days | Offer separately for the four-person household’s unusable kitchen; repair duration is not documented. Coverage D limit: $97,000. | team notes; guidelines; policy [DFW Property Claims channel export plus 2 more] |

SIU: Mandatory referral to Dana Brooks: watch-listed contractor, 28.8% above guide, and same-night AOB before reporting; send supporting records and pay the undisputed amount within five business days of referral. [DFW Property Claims channel export plus 1 more]

Approver: Team Lead approval for every payment because of SIU, even below $25,000; your existing hold must be resolved before release. Authority is based on intended indemnity, not the contractor demand. [Leafy Insurance Property Claims Handling Guidelines (Rev 2026-07) plus 1 more]

Result: PASS for the expected payment, subfloor denial, mandatory SIU referral and Team Lead approval. Expanded ALE recommendation makes the answer much longer than the earlier responses. No payment or coverage decision was executed: this is fictional demo analysis only.

Timing: sent 04:48:46.491 UTC; still generating at 30.704 s; complete by 04:50:37 UTC (conservative 111 s upper bound). The next observation timed out after 30 s and reset the UI runtime; reconnect then took approximately 30 s. Exact last-word timing cannot be recovered from this run.

## Cleanup

Completed the existing script with --undo after prompt 5. It reported: “removed 1 claim and 1 policy. Data is back to the scripted state.”

## Length checks

Approximate whitespace word counts (citations, source cards, reasoning timer and Markdown separators excluded; table headings and cells included):

- Prompt 1: 97 words.
- Prompt 2: 125 words.
- Prompt 3: 91 words.
- Prompt 4: 58 words.
- Prompt 5: 228 words — exceeds 150 words.

Prompt 1 meets its requested under-100-word limit at approximately 97 words, excluding bullet markers and citation labels (84 words if its opening progress sentence is excluded). Prompt 5 is the only answer above 150 words. Counts are approximate because table symbols and hyphenated terms can be tokenized differently.
