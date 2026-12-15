# Leafy Insurance: explicit prompts (backup)

Backup only. Don't show these unless the natural prompts in [prompts.md](prompts.md) fail. These are
the same prompts with the Atlas project, cluster and database named in front, because Copilot can
pick the wrong Atlas project if you have more than one. Replace `<your-project>` and `<your-cluster>`
with your own values before you use them. Follow-up prompts in the same chat need no prefix.

To save your Atlas settings in a private copy, use `prompts-explicit.local.md`. Git ignores that file.

Each prompt has an **Expected response** block, the same as in [prompts.md](prompts.md). Copy it next to
Copilot's answer to compare them. Check the facts, not the wording.

---

# Main run

## Prompt 1: the claim and the team

Sources: Atlas and the team's notes.

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Pull up claim CLM-2026-10482 and check my team’s notes. Give me the claim status and reserve in one sentence. Then use a few short bullets to compare the contractor’s estimate with the field adjuster’s repair breakdown. Show the gap in dollars and percent, and flag anything the team noted about the paperwork or the family’s situation.
```

**Expected response:**

```text
Daniel and Rachel Brennan's Plano claim (CLM-2026-10482) is under review, with a $41,850 estimate from DryPeak Restoration and a $35,500 reserve.

What doesn't add up:
- Jordan Reyes (field adjuster) priced the repair at $32,500 at our pricing guide: $16,300 burst damage, $6,800 mold, and $9,400 subfloor damage from a slow leak that is months old.
- DryPeak's estimate is $9,350, or 28.8%, above that.
- The Brennans signed an assignment of benefits with DryPeak the night of the loss, before they called us.
- Maya Chen escalated it: over her $25,000 authority, two kids under five, no working kitchen since Oct 18.
```

If Copilot does not find the team's notes, use this version. It names the OneDrive channel export:

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Pull up claim CLM-2026-10482. Then read the "DFW Property Claims channel export" document in my OneDrive for what my team has said about it. Give me the claim status and reserve in one sentence. Then use a few short bullets to compare the contractor’s estimate with the field adjuster’s repair breakdown. Show the gap in dollars and percent, and flag anything the team noted about the paperwork or the family’s situation.
```

## Prompt 2: the discovery

Sources: Atlas aggregation.

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Look at our water damage claims since August 1, 2026 that used a contractor. Is anything unusual about the contractors? Compare them on number of claims, average percent above our pricing guide estimate, assignments of benefits, and how much we've already paid. Show a small table sorted by average above guide, highest first, and one sentence on what stands out.
```

**Expected response:**

```text
| Contractor                    | Claims | Avg % above guide | Assignments of benefits | Already paid |
|-------------------------------|--------|-------------------|-------------------------|--------------|
| DryPeak Restoration LLC       | 7      | +36.7%            | 7                       | $97,950      |
| Lone Star Restoration         | 2      | +7.5%             | 0                       | $0           |
| Metroplex Mitigation Services | 8      | +6.7%             | 0                       | $18,100      |
| Trinity Dry-Out Co.           | 3      | +4.8%             | 0                       | $17,700      |
| Bluebonnet Water Mitigation   | 7      | -1.6%             | 1                       | $52,000      |
| Prairie Home Restoration      | 2      | -2.2%             | 0                       | $43,800      |

What stands out: DryPeak averages 36.7% above the pricing guide, about five times the next contractor, has an assignment of benefits on all 7 claims, and we have already paid it $97,950 on its three closed claims.
```

## Prompt 3: same story, different words

Sources: Atlas vector search.

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Find other claims whose descriptions are most similar in meaning to the Brennan claim: homeowner away, water coming through a ceiling under an upstairs bathroom, and a restoration company on site right away recommending a full tear-out. Rank them by similarity. List only the close matches: claim number, city, contractor and similarity score, then one sentence on what they have in common.
```

**Expected response:**

```text
| Claim          | City     | Contractor              | Score |
|----------------|----------|-------------------------|-------|
| CLM-2026-10308 | McKinney | DryPeak Restoration LLC | 0.874 |
| CLM-2026-10524 | Plano    | DryPeak Restoration LLC | 0.860 |
| CLM-2026-10288 | Frisco   | DryPeak Restoration LLC | 0.851 |
| CLM-2026-10333 | Plano    | DryPeak Restoration LLC | 0.842 |
| CLM-2026-10323 | Allen    | DryPeak Restoration LLC | 0.837 |
| CLM-2026-10343 | Frisco   | DryPeak Restoration LLC | 0.827 |

What they have in common: the homeowner was away, water came through a ceiling under an upstairs bathroom, and DryPeak was on site right away recommending a full tear-out.
```

## Prompt 4a: before the live claim

Sources: Atlas, live.

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Have any new DryPeak Restoration claims come in today?
```

**Expected response:**

```text
No. No new DryPeak Restoration claims came in today. The most recent DryPeak claim is CLM-2026-10524 (Henry and Joanne Pruitt, Plano), with a loss date of October 25, 2026.
```

Then, in a terminal at the project root. Wait for it to print "vector search sees it":

```bash
.venv/bin/python demos/leafy-insurance/scripts/live_insert.py
```

## Prompt 4b: after the live claim

Same chat.

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Check again. Have any new DryPeak Restoration claims come in today?
```

**Expected response:**

```text
Yes. CLM-2026-10531, Ryan and Katie Holloway, McKinney, reported minutes ago. DryPeak's estimate is $42,600 against a pricing guide estimate of $30,900, which is 37.9% above the guide. Assignment of benefits signed on the date of loss. The description: water dripping through the ceiling fan in the game room, right under the kids' bathroom, and a DryPeak crew pulled up within the hour.
```

## Prompt 5: the decision

Sources: Atlas, the team's notes and OneDrive.

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: What should we pay on the Brennan claim today, and what should we deny? Show the math, reasons, and sources in one table. Leave out living expenses. Then say in two short lines whether to refer it for fraud review and who approves payment.
```

**Expected response:**

```text
| Item                          | Amount  | Decision      | Source                     |
|-------------------------------|---------|---------------|----------------------------|
| Burst damage                  | $16,300 | Pay           | Team notes; policy         |
| Mold                          | $6,800  | Pay $5,000    | Team notes; policy         |
| Floor damage from a slow leak | $9,400  | Deny          | Team notes; policy         |
| Deductible                    | -$2,500 |               | Claim record               |
| Pay now                       | $18,800 |               |                            |

Mold is capped at the policy's $5,000 limit. The floor damage is denied because leaks lasting 14 or more days are excluded.

Fraud investigation: yes, refer it to the special investigations unit (SIU). Several red flags apply and any two make it mandatory: DryPeak is on the vendor watch list, the estimate is 28.8% over the guide, it is one of 8 DryPeak claims with the same story (counting the live one), and the assignment of benefits was signed the night of the loss.
Approver: the Team Lead. $18,800 is within Maya's $25,000 authority, but any payment on a claim referred to SIU needs Team Lead approval. Pay the undisputed amount now without waiting for the investigation.
```

## Optional closer

Only if the clock shows under 8:30. It needs no Atlas query, so it has no prefix.

**Prompt:**

```text
Draft my Teams reply to Maya approving the undisputed amount and listing what she needs to do for the Brennan family this week.
```

**Expected response:**

```text
A short Teams message to Maya. Wording varies. It should cover:
- Approve the undisputed $18,800 and pay it now.
- Deny the $9,400 subfloor (long-term leak exclusion) and cap mold at $5,000, and explain both to the Brennans.
- Refer the claim to SIU (Dana Brooks) and send her the assignment of benefits.
- Lower the reserve now that the field scope is written.
- Call the Brennans this week.
```

---

# Q&A prompts

## Analytics, not just lookups

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: For the October hailstorm, CAT-2026-17, break down the number of claims, the total money set aside for open claims, and the total paid by city. Show a small table sorted by claims, highest first.
```

**Expected response:**

```text
110 claims in total.
| City     | Claims | Set aside for open claims | Paid    |
|----------|--------|---------------------------|---------|
| Irving   | 24     | $297,500                  | $8,500  |
| Frisco   | 19     | $122,500                  | $8,400  |
| Garland  | 17     | $203,500                  | $83,200 |
| Dallas   | 15     | $179,500                  | $39,050 |
| Plano    | 14     | $76,000                   | $36,050 |
| McKinney | 11     | $151,000                  | $0      |
| Allen    | 10     | $94,500                   | $0      |
```

## Joins across data and documents

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Priya has two sewer backup claims on Shady Elm Ct in Irving. Check each policy's endorsements and our water backup endorsement document. Is each one covered, and for how much? Keep it under 80 words.
```

**Expected response:**

```text
- Grace Thompson, CLM-2026-10407: her policy has no water backup endorsement, so sewer backup is excluded. Deny.
- Kevin and Lauren Park, CLM-2026-10408: their policy has HO-WB-10, so they are covered up to $10,000.
```

## Revenue angle

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: How many sewer backup claims have we denied in 2026 because the policy had no water backup endorsement, and how much was claimed? What would the endorsement have cost? Keep it under 60 words.
```

**Expected response:**

```text
8 sewer backup claims were denied for lacking the endorsement, with $103,850 claimed in total. The endorsement costs $45 to $140 a year ($45 to $70 for HO-WB-10, $90 to $140 for HO-WB-25).
```

## Open-ended (riskiest)

**Prompt:**

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: What needs my attention this morning?
```

**Expected response:**

```text
Answers vary between runs. A good answer leads with the Brennan escalation. It may also mention the Shady Elm sewer backups, the hail inspections or the open DryPeak claims. Treat it as a bonus.
```

---

# Fallbacks

**Prompt 2 is vague.** Use this version, which names the exact comparison:

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: For water damage claims since August 1, 2026 that have a contractor, compare the contractors: number of claims, average estimate, average percent above our pricing guide estimate, how many had an assignment of benefits, and how much we have already paid.
```

**Prompt 3 runs keyword searches.** Use this semantic search version:

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Using semantic search on the claim descriptions, find other claims that tell the same story as the Brennan claim: homeowner away, water coming through a ceiling under an upstairs bathroom, and a restoration company on site right away recommending a full tear-out. List only the close matches: claim number, city, contractor and similarity score, then one sentence on what they have in common.
```

If it still does a text match, name the index (same chat):

```text
Use the claims_semantic vector search index on loss_description.
```

To see which search ran (same chat), ask this and look for `claims_semantic`:

```text
Which query did you run? Show the exact query.
```

**Prompt 4b repeats "none".** Ask this in the same chat:

```text
Query the claims system again right now.
```

If the new claim is still missing:

```text
In the Atlas project "<your-project>", cluster <your-cluster>, database leafy_insurance: Show me claim CLM-2026-10531.
```

**After the demo**, remove the live claim:

```bash
.venv/bin/python demos/leafy-insurance/scripts/live_insert.py --undo
```
