# Leafy Healthcare stage prompts

Start a fresh Copilot chat with the model and account you rehearsed with. Run the numbered prompts in order in the same chat. If you have time for just one or two, stop after the first or second answer. The expected answers are presenter notes.

## 1. What does Dolores need today?

```text
I need to call Dolores Reyes’s daughter back. Four days after Dolores came home, the nurse still hasn’t visited. What did Dolores tell us when she called last night? Did she get all her prescriptions filled, and what’s holding up the nurse visit? Give me today’s priorities, who can help with each, and what you’re basing that on.
```

**Expected answer.** Lead with Carmen’s callback and the clinical escalation. Keep Carmen’s Teams report separate from Dolores’s own nurse-line record. Copilot may group the assignments differently.

| Owner | Action today | Evidence to open |
|---|---|---|
| Jasmine Carter and covering RN | Call Carmen back. Have an RN assess Dolores and contact the treating physician’s office today. | Jasmine’s Teams post, Atlas nurse-line and member records, and OneDrive Transitions of Care Program Guide section 3. |
| Ben Okoro and care-management team lead | Escalate the overdue home nursing authorization and confirm the agency’s first visit once there’s a decision. The request is still pending and the physician order is attached. | Atlas authorization PA-2026-88412 and program guide sections 2 and 5. |
| Jasmine Carter, care coordinator | Coordinate with the pharmacy and plan benefits team about the unfilled prescription. | Atlas discharge record showing two fills and the $47 reversal, plus the Teams and program guide citations in the medication row. |
| Team lead and Jasmine Carter | Assign a named RN care manager and arrange an in-network follow-up within seven days of discharge. Dolores’s LACE score is 13. | Atlas discharge record and program guide sections 1 and 2. |

**If this is your only prompt**, show Carmen’s report, Dolores’s nurse-line record, and the guide’s callback rule. Then point to the $47 reversal and the overdue authorization. The GPT-6.2 Sol opener cited the program guide and two Teams posts. If you ask a pharmacy follow-up and it finds the $0 benefit and Priya’s offer to call the pharmacy, show those citations with that answer. If Copilot cites the OneDrive channel export, identify it as a saved copy of the team’s posts.

## 2. Who else should a nurse review?

```text
Are there any other nurse-line calls in the past month that match Dolores’s? Show me the three closest.
```

**Expected answer.** Three other calls, closest match first. In rehearsal, Copilot reported searching with Dolores’s full call note. A direct Atlas Vector Search using the full note returned the same order after excluding Dolores: Bernice Tolliver, Marlene Oduya, and Gerald Finch. The wording used for the search can change the ranking. Use these excerpts and discharge flags to check the records:

| Caller | Exact words from the call | Recently discharged? |
|---|---|---|
| Gerald Finch | “My wedding ring won't come off and my socks leave deep marks in my legs by dinner time.” | Yes |
| Bernice Tolliver | “I can't lie flat without feeling like I'm drowning.” | Yes |
| Luis Camacho | “I get so short of breath doing the dishes that I have to sit down halfway through.” | Yes |
| Marlene Oduya | “My legs feel like they're full of water and I get winded just walking to the mailbox.” | Yes |
| Frank Delgado | “My shoes don't fit anymore, both feet.” | No |

A nurse can open any of the matching records to review the call in context. Copilot also ranked by symptom overlap on a later run with this prompt. Check the connector request for `$vectorSearch` on `calls_semantic` before attributing the answer to Atlas Vector Search. To demonstrate the search directly, run the [similar-calls JSON pipeline](dolores-similar-calls.pipeline.json) on `leafy_healthcare.nurse_line_calls`.

## 3. Who should we call first?

Move from people who called us to everyone discharged in the past seven days. Run this before inserting Walter. It also works in a fresh chat as an Atlas-only opener if the Microsoft 365 sources are unavailable.

```text
Who should we call first from this week’s discharges? Show me the five highest LACE scores from the past seven days and flag any missing follow-up, unfilled prescriptions, or pending authorizations.
```

| Member | LACE | Follow-up booked? | Prescriptions filled | Authorization |
|---|---:|---|---|---|
| Dolores Reyes | 13 | No | 2 of 3 | Home nursing pending |
| Harold Kim | 12 | Yes | 3 of 3 | None |
| Evelyn Marsh | 11 | Yes | 1 of 1 | Approved |
| Ruth Abernathy | 10 | Yes | None listed | Approved |
| Samuel Ortiz | 9 | Yes | 4 of 4 | Approved |

Dolores has the highest recorded score. She also has three open issues the team can act on. Leafy Healthcare’s high-risk threshold is 10.

## 4a. Has anyone come home from Cedar Ridge today?

Look for someone the team can reach on day one. Wait for the first answer before inserting Walter.

**Prompt:**

```text
Have any new discharges come in from Cedar Ridge Medical Center today?
```

**Expected response:**

```text
No. There are no new discharges from Cedar Ridge Medical Center today.
```

Then, in a terminal at the project root:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/live_insert.py
```

## 4b. Check again after the discharge comes in

Same chat.

**Prompt:**

```text
Check again. Any new discharges from Cedar Ridge today?
```

**Expected response:**

```text
Yes. Walter Jennings, 68, was discharged from Cedar Ridge Medical Center about 20 minutes ago with heart failure (discharge DC-2026-31944). LACE 12, high risk. No follow-up booked, no fills recorded and no authorization on file yet.
```

If Copilot repeats "none":

```text
Has Walter Jennings come home from Cedar Ridge today?
```

If it still misses it:

```text
Show me discharge DC-2026-31944.
```

## 5. Get Walter’s care started

```text
Walter just got home. What should we set up today so he doesn’t run into the same problems Dolores did? Who should handle each step?
```

**Expected answer.** Walter just came home after a heart failure admission. His LACE score is 12. The plan has time to set up the follow-up, the medication check, and the ordered home nursing.

| Who can act | What to set up | What supports it |
|---|---|---|
| Care team lead | Assign Walter a named RN care manager within one business day. | Walter’s discharge and section 1 of the Transitions of Care Program Guide. |
| Assigned RN and pharmacist | Start outreach within two business days. At first contact, check which medicines Walter has filled and whether he can get the rest. Bring in the pharmacist if he needs the plan’s $0 benefit. | The discharge medication list, program guide section 2, and the Heart Failure Medication Program. |
| Care coordinator | Book follow-up within seven days. Check Riverbend if Cedar Ridge can’t see him in time. | Walter’s unbooked follow-up, program guide section 2, and Tom’s team update. |
| RN and care coordinator | Confirm the home nursing order, request status, and expected start within 48 hours. If the request is still pending at 48 hours, escalate it to utilization management. | Walter’s discharge disposition and program guide section 2. |

Walter’s discharge is new. Check for an owner and a deadline on each step. His record has no report of Dolores’s symptoms, no reversed claim, and no overdue authorization.

# After the main run

## If someone asks why the home nurse is delayed

Atlas holds the authorization. Ben’s team post explains the backlog.

**Prompt:**

```text
Why is Dolores still waiting for a home nurse? Check her discharge, her authorization, and the team's updates. Tell me what happened and who can move the review forward.
```

**Expected response:**

```text
Dolores went home with an order for skilled nursing.
- Home health authorization PA-2026-88412 is still pending, past its 72-hour deadline. Ben's queue backed up after the Cedar Ridge fax outage.
- Ben can pull the request forward, review the supporting facts against MP-114, and document his decision. Jasmine relayed Carmen’s call this morning confirming that no nurse had visited.
```

If Copilot cites the OneDrive channel export, call it the team’s saved notes.

## If someone wants the full assignment table

Sources: Atlas, Teams and OneDrive.

**Prompt:**

```text
I’m handing Dolores Reyes’s case to the afternoon team. What still needs doing today, who owns each step, and why did this reach me? Show what supports each action.
```

**Expected response:**

```text
| Action | Owner | Why | Source |
|---|---|---|---|
| RN calls Ms. Reyes today, and the team calls her physician's office | Care manager RN | Up 5 lb, swelling and sleeping upright are red flags; the guide requires both calls the same day | Atlas nurse line call; OneDrive Program Guide section 3 |
| Review the overdue home health request against MP-114 today | Ben Okoro | Expedited, received four days ago, 72-hour window passed; criteria appear met (physician order, homebound, skilled need); a nurse reviewer may approve | Atlas authorization; OneDrive MP-114; Teams (Ben's post) |
| Call the pharmacy with the $0 override for sacubitril/valsartan | Priya Nair | Heart Failure Medication Program covers it for 90 days; the pharmacy doesn't apply it on its own | Atlas reversed claim; Teams (Priya's post); OneDrive HF Medication Program |
| Book the 7-day cardiology follow-up at Riverbend Cardiology | Jasmine Carter | Due in 3 days; Cedar Ridge has no slot in time | Atlas; OneDrive Program Guide section 2; Teams (Tom's post) |
| Assign a care manager | Team lead | LACE 13 is high risk | Atlas; OneDrive Program Guide section 1 |
| Call Carmen back today | Jasmine Carter | A family member's call counts as contact | Teams (Jasmine's post); OneDrive Program Guide section 4 |

Why it reached the team lead (Program Guide section 5): high risk with no contact by day 3, an authorization past its deadline, and a red flag with no callback.
```

Point at the Source column: Atlas, Teams and OneDrive in one answer.

If a citation is missing, ask for the supporting passage from MP-114, the Transitions of Care Program Guide, or the Heart Failure Medication Program.

## Optional closer

Rehearse it first.

**Prompt:**

```text
Draft my Teams reply to Jasmine with today's plan for Ms. Reyes and who owns each step.
```

**Expected response:**

```text
A short Teams message to Jasmine. Wording varies. It should cover:
- The RN calls Ms. Reyes today and the team calls her physician's office.
- Ben reviews the home health authorization today.
- Priya calls the pharmacy with the $0 override.
- Jasmine books Riverbend Cardiology and calls Carmen back.
- The team lead assigns a care manager.
```

---

# Q&A prompts

Use these only if the audience asks "can it do X?".

## Readmissions by hospital

Sources: Atlas aggregation pipeline.

**Prompt:**

```text
For each hospital, what share of heart failure discharges led to a readmission within 30 days? Use discharges from 30 to 180 days ago so everyone had the full follow-up window. Show counts and percentages, highest rate first.
```

**Expected response:**

```text
| Hospital                      | Discharges | Readmitted | Rate  |
|-------------------------------|------------|------------|-------|
| Cedar Ridge Medical Center    | 36         | 12         | 33.3% |
| Prairie Lakes Medical Center  | 22         | 5          | 22.7% |
| Summit View Hospital          | 33         | 5          | 15.2% |
| Riverbend Regional Hospital   | 33         | 5          | 15.2% |
| Harbor Point General Hospital | 34         | 3          | 8.8%  |
```

The fictional plan’s target is under 15%. Check the denominator before quoting a rate. Cedar Ridge has 36 discharges with a complete observation window.

## Utilization management backlog

Sources: Atlas.

**Prompt:**

```text
Which prior authorizations are still pending past their decision deadline? Group them by reviewer with the member, service and how overdue each is.
```

**Expected response:**

```text
Ben Okoro, RN: 4, all home health skilled nursing requests from Cedar Ridge discharge planning
- Miguel Herrera, about 21 hours overdue
- Dolores Reyes, about 20 hours overdue
- Robert Keller, about 3 hours overdue
- Robert Quinn, about 1 hour overdue

Hannah Park, RN: 1
- Lisa Anderson, hospital bed (durable medical equipment), about 2 days overdue
```

The hours are measured at noon on the load day. Later in the day, every item is further overdue.

## A call list from the pharmacy program

Sources: Atlas.

**Prompt:**

```text
Which members discharged with heart failure in the last 30 days have not filled sacubitril/valsartan? List member, discharge date and care manager.
```

**Expected response:**

```text
8 members, newest first:
| Member          | Discharged  | Care manager        |
|-----------------|-------------|---------------------|
| Dolores Reyes   | 4 days ago  | None                |
| Kwame Young     | 6 days ago  | None                |
| Charles Petrov  | 9 days ago  | Sofia Lindqvist, RN |
| Andrew Nguyen   | 12 days ago | None                |
| Andrew Valdez   | 16 days ago | None                |
| Mei Ellis       | 17 days ago | Kofi Mensah, RN     |
| Dorothy Russell | 19 days ago | Sofia Lindqvist, RN |
| Betty Quinn     | 28 days ago | Sofia Lindqvist, RN |
```

Copilot shows calendar dates. They depend on the day you loaded the data.

## Open-ended (riskiest)

**Prompt:**

```text
What needs my attention this morning?
```

**Expected response:**

```text
Answers vary between runs. A good answer leads with Dolores Reyes. Treat it as a bonus.
```

---

## If a source is missing

During rehearsal, check the presenting account’s connection under Settings, Sources. After correcting a connection problem, retry the same care-team question in a fresh chat.

If a policy is missing, ask for the *Transitions of Care Program Guide* and the *Heart Failure Medication Program* by name. If Teams content comes from the OneDrive export, say “the team’s saved notes.” Use the work-list prompt in step 3 if the source documents are unavailable.

See the [rehearsal and reset steps](../README.md#5-dry-run) before the next run.
