# Leafy Insurance: stage prompts

Paste these prompts on stage. Don't type them. They name no project, cluster, database or source,
because a real user wouldn't. If a prompt still fails, use the same prompt from
[prompts-explicit.md](prompts-explicit.md).

Each prompt has an **Expected response** block. Copy it next to Copilot's answer to compare them.
Copilot words things its own way and may merge, split or reorder items. Check the facts, not the
wording.

## Before you start

1. In Copilot's model picker, choose a named model, not Auto. Auto did not call the connector in
   our tests. Rehearse with the model you will present on.
2. Open **one** new chat and run every prompt in it.
3. Make sure the live claim from your last rehearsal is gone. From the project root:

   ```bash
   .venv/bin/python demos/leafy-insurance/scripts/live_insert.py --undo
   ```

---

# Main run: 10 minutes

## Prompt 1: the claim and the team

Sources: Atlas and the team's notes (Teams, or the channel export in OneDrive).

**Prompt:**

```text
Pull up claim CLM-2026-10482 and check what my team has said about it. Does anything not add up? Keep it under 100 words.
```

**Expected response:**

```text
Claim CLM-2026-10482, Daniel and Rachel Brennan, Plano. Status: Under Review. DryPeak Restoration's estimate is $41,850, and $35,500 is set aside (reserve).

What doesn't add up:
- Jordan Reyes (field adjuster) priced the repair at $32,500 at our pricing guide: $16,300 burst damage, $6,800 mold, and $9,400 subfloor damage from a slow leak that is months old.
- DryPeak's estimate is $9,350, or 28.8%, above that.
- The Brennans signed an assignment of benefits with DryPeak the night of the loss, before they called us.
- Maya Chen escalated it: over her $25,000 authority, two kids under five, no working kitchen since Oct 18.
```

The prompt names no source on purpose. Saying "in Teams" made Copilot search only Teams and skip
the OneDrive channel export. Without it, Copilot finds whichever source is indexed. If Teams isn't
indexed, the answer may say it used the channel export. Say "the team's notes", and don't claim live
Teams.

## Prompt 2: the discovery

Sources: Atlas aggregation.

**Prompt:**

```text
Look at our water damage claims since August 1, 2026 that used a contractor. Is anything unusual about the contractors? Compare them on number of claims, average percent above our pricing guide estimate, assignments of benefits, and how much we've already paid. Show a small table sorted by average above guide, highest first, and one sentence on what stands out.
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

If the live claim from a rehearsal is still in the data, DryPeak shows 8 claims, +36.8% and 8
assignments of benefits. Run `--undo` before you present.

## Prompt 3: same story, different words

Sources: Atlas vector search.

**Prompt:**

```text
Find other claims whose descriptions are most similar in meaning to the Brennan claim: homeowner away, water coming through a ceiling under an upstairs bathroom, and a restoration company on site right away recommending a full tear-out. Rank them by similarity. List only the close matches: claim number, city, contractor and similarity score, then one sentence on what they have in common.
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

The scores come from our own search text. Copilot writes its own query, so its scores will differ a
little, and the order may change. All six close matches are DryPeak claims. The Brennan claim itself
is left out, because the prompt asks for "other claims". Hail and roofing claims score about 0.77 or
lower and should not appear.

Point at **CLM-2026-10323 in Allen**: "my house sitter called about water coming out of the light
fixture in the den." It never says "ceiling".

## Prompt 4a: before the live claim

Sources: Atlas, live.

**Prompt:**

```text
Have any new DryPeak Restoration claims come in today?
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
Check again. Have any new DryPeak Restoration claims come in today?
```

**Expected response:**

```text
Yes. CLM-2026-10531, Ryan and Katie Holloway, McKinney, reported minutes ago. DryPeak's estimate is $42,600 against a pricing guide estimate of $30,900, which is 37.9% above the guide. Assignment of benefits signed on the date of loss. The description: water dripping through the ceiling fan in the game room, right under the kids' bathroom, and a DryPeak crew pulled up within the hour.
```

If Copilot repeats "none":

```text
Query the claims system again right now.
```

If the new claim is still missing:

```text
Show me claim CLM-2026-10531.
```

## Prompt 5: the decision

Sources: Atlas, the team's notes and OneDrive.

**Prompt:**

```text
I need to settle the Brennan claim today. Using the claim and policy records, Jordan's findings, and our homeowners policy and claims handling guidelines: what do we pay, what do we deny and why, does it need a fraud investigation, and who approves it? Show the math in one table with Item, Amount, Decision and Source columns. Name the source as claim record, team notes, policy or guidelines. Leave out living expenses. Then answer the investigation and approver questions in two lines.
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
Approver: Paul, the team lead. $18,800 is within Maya's $25,000 authority, but any payment on a claim referred to SIU needs the team lead. Pay the undisputed amount now; don't hold it for the investigation.
```

Each Source cell can name several systems. Don't claim one system per row. A close reading may
also say to lower the $35,500 reserve, because the guidelines say to revise it once the field scope
is written. Point at the Source column.

## Optional closer

Only if the clock shows under 8:30.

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

Use these only if the audience asks "can it do X?".

## Analytics, not just lookups

Sources: Atlas aggregation.

**Prompt:**

```text
For the October hailstorm, CAT-2026-17, break down the number of claims, the total money set aside for open claims, and the total paid by city. Show a small table sorted by claims, highest first.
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

Two Irving sewer backups also carry the CAT code. If Copilot counts only hail and wind claims, it
gets 108 claims and Irving 22. Both are correct for what was counted.

## Joins across data and documents

Sources: Atlas and OneDrive.

**Prompt:**

```text
Priya has two sewer backup claims on Shady Elm Ct in Irving. Check each policy's endorsements and our water backup endorsement document. Is each one covered, and for how much? Keep it under 80 words.
```

**Expected response:**

```text
- Grace Thompson, CLM-2026-10407: her policy has no water backup endorsement, so sewer backup is excluded. Deny.
- Kevin and Lauren Park, CLM-2026-10408: their policy has HO-WB-10, so they are covered up to $10,000.
```

Same street, same storm, and one field on the policy record decides it.

## Revenue angle

Sources: Atlas and OneDrive.

**Prompt:**

```text
How many sewer backup claims have we denied in 2026 because the policy had no water backup endorsement, and how much was claimed? What would the endorsement have cost? Keep it under 60 words.
```

**Expected response:**

```text
8 sewer backup claims were denied for lacking the endorsement, with $103,850 claimed in total. The endorsement costs $45 to $140 a year ($45 to $70 for HO-WB-10, $90 to $140 for HO-WB-25).
```

That's an upsell list for agents.

## Open-ended (riskiest)

Ask it in the same chat, after the main demo and before `--undo`.

**Prompt:**

```text
What needs my attention this morning?
```

**Expected response:**

```text
Answers vary between runs. A good answer leads with the Brennan escalation. It may also mention the Shady Elm sewer backups, the hail inspections or the open DryPeak claims. Treat it as a bonus.
```

---

# Fallbacks

**Copilot can't reach the database** ("needs a connection", the wrong Atlas project, or a "no" that
turns out wrong). Check the model picker first (not Auto). Then re-ask the same prompt from
[prompts-explicit.md](prompts-explicit.md).

**Prompt 2 is vague.** Use this version, which names the exact comparison:

```text
For water damage claims since August 1, 2026 that have a contractor, compare the contractors: number of claims, average estimate, average percent above our pricing guide estimate, how many had an assignment of benefits, and how much we have already paid.
```

**Prompt 3 runs keyword searches.** Use this semantic search version:

```text
Using semantic search on the claim descriptions, find other claims that tell the same story as the Brennan claim: homeowner away, water coming through a ceiling under an upstairs bathroom, and a restoration company on site right away recommending a full tear-out. List only the close matches: claim number, city, contractor and similarity score, then one sentence on what they have in common.
```

If it still does a text match, name the index:

```text
Use the claims_semantic vector search index on loss_description.
```

To see which search ran, ask this and look for `claims_semantic`:

```text
Which query did you run? Show the exact query.
```

**Teams posts not found.** Copilot reads the channel export in OneDrive and says so. Say "the team's
notes".

**After the demo**, remove the live claim:

```bash
.venv/bin/python demos/leafy-insurance/scripts/live_insert.py --undo
```
