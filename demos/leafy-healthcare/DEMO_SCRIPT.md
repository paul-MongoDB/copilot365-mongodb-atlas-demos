# Four days home

**Leafy Healthcare | Presenter script**

You lead care management at a fictional health plan. Dolores Reyes, 72, came home from Cedar Ridge four days ago after a hospital stay for heart failure. Her daughter Carmen called the team this morning. By the end of the full run, another member comes home from the same hospital. You’ll use what you learned from Dolores to set up his care while there’s still time to prevent the same gaps. Start in a fresh Copilot chat and stay in it. Have the [stage prompts](stage/prompts.md) ready to paste.

Ask the questions a care lead would ask. After Copilot answers, use its citations to show where it found the discharge and pharmacy records in Atlas, the team updates in Teams, and the plan policies in OneDrive.

## Run of show

| Aim for | What happens |
|---|---|
| 0:00 | Carmen calls about Dolores. Find out what happened and what the team can do today. |
| 3:00 | Look for other callers who described similar problems. |
| 5:00 | Check the high-risk discharge list for members the team still needs to reach. |
| 6:30 | Another Cedar Ridge discharge comes in while you’re looking. |
| 9:30 | Set up Walter’s care before he runs into the same gaps. |

If you have one prompt, close on the $47 prescription and Priya’s next step. If you have two, close on one caller’s quote. For the full run, keep going in order. Adjust the pacing after rehearsing with your presenting account.

## 1. What does Dolores need today?

**Say:** “Carmen Reyes called this morning about her mom. The discharge paperwork said a nurse would visit. Four days later, nobody’s been to the house, and Carmen says the swelling has gotten worse. Jasmine took the call. I’m her team lead, and she’s asked me to take a look.”

```text
I need to call Dolores Reyes’s daughter back. Four days after Dolores came home, the nurse still hasn’t visited. What did Dolores tell us when she called last night? Did she get all her prescriptions filled, and what’s holding up the nurse visit? Give me today’s priorities, who can help with each, and what you’re basing that on.
```

**Show the first action.** Open Dolores’s nurse line record. Last night she reported gaining five pounds and sleeping in a recliner because she couldn’t breathe lying flat. Section 3 of Leafy Healthcare’s program guide calls for a same-day RN callback and a call to the treating physician’s office. As team lead, assign an RN to make those calls. Jasmine can return Carmen’s call today.

**Then show the prescription.** Open the evidence behind that action. Give the audience a moment to read the dollar amounts.

| Where to look | What to point out |
|---|---|
| Atlas discharge record | The claim was reversed at pickup. The pharmacy note gives the reason: a $47 copay. |
| OneDrive benefit guide | The Heart Failure Medication Program covers this medicine at $0 for 90 days after discharge. |
| Priya’s team post | The pharmacy needs an override. Priya, the plan pharmacist, offers to call it in. |

Show the $47 reversal and the $0 benefit side by side. Then point to Priya’s role. If Copilot cites the OneDrive channel export, say “This is Priya’s update from the team’s saved notes.” If the answer calls for clinical assessment in general terms, open section 3 of the program guide and point out the two calls it requires.

**Close here if time is up:** “I started with a call about a home nurse. Now I know who needs to call Dolores today. And the medicine she left at the pharmacy over $47? Our plan covers it at $0. Priya can call the pharmacy this morning.”

If someone asks about the original home nurse request, open **PA-2026-88412**. It is still pending after its 72-hour deadline. Ben, the utilization management nurse, can review the attached order and supporting facts against policy MP-114. The approval decision is his.

## 2. Who else should a nurse review?

**Say:** “We found Dolores because Carmen picked up the phone. Who else has already called us and described something similar?”

```text
Are there any other nurse-line calls in the past month that match Dolores’s? Show me the three closest.
```

Open one of the matching calls and read a line. For example, Gerald Finch told the nurse line, “My wedding ring won't come off and my socks leave deep marks in my legs by dinner time.” His record also links to a recent discharge. If Frank Delgado appears, his call has no recent discharge recorded.

**Close here if time is up:** “Those are the member’s own words. I can open the call, see whether they recently came home, and ask a nurse to review it.”

**Rehearsal check.** Copilot reported semantic search. A direct Atlas search using Dolores’s full note returned the same ranking of Bernice Tolliver, Marlene Oduya, and Gerald Finch. On stage, say “Copilot found three callers describing a similar problem in their own words.” If you can inspect the Copilot request and it shows `$vectorSearch` on `calls_semantic`, you can also name Atlas Vector Search as the search method for that run.

## 3. Who should we call first?

**Say:** “That tells me who’s already called us. I also want to see who’s come home in the last week and might still be waiting to hear from us.”

```text
Who should we call first from this week’s discharges? Show me the five highest LACE scores from the past seven days and flag any missing follow-up, unfilled prescriptions, or pending authorizations.
```

Point to Dolores’s row. She’s at the top with a LACE score of 13. The team still needs to book her follow-up, help her get the unfilled prescription, and resolve the pending home nursing authorization. Say “Carmen called about one person. Now I can see who’s on our list even before a family calls.” If Microsoft 365 retrieval is down, this prompt also works in a fresh chat against Atlas alone.

## 4. Another Cedar Ridge member comes home

**Say:** “Dolores has been home four days. I want to know if anyone from the same hospital came home today, while we can still get those first steps in place.”

### 4a. Check before the notification

Ask the first question and wait for the answer. With the rehearsal record removed, Cedar Ridge has no discharges today.

```text
Have any new discharges come in from Cedar Ridge Medical Center today?
```

The first answer should show zero records with today’s discharge date. If Copilot distinguishes the discharge date from when a notification was received, say “We’re checking who went home today.”

Run this in a terminal at the project root:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/live_insert.py
```

### 4b. Check after the notification

Return to the same chat.

```text
Check again. Any new discharges from Cedar Ridge today?
```

Point out the change from zero to one in the same conversation. Walter Jennings, 68, has just come home after a heart failure admission. Point to the timestamp in the answer and his LACE score of 12. The insert sets the discharge time about 20 minutes before you run it. His follow-up is unbooked, his fills are unconfirmed, and there’s no authorization on file yet. If Copilot repeats the first result, ask, “Has Walter Jennings come home from Cedar Ridge today?”

## 5. Get Walter’s care started

**Say:** “We’re meeting Walter on day one. What can we put in place now that we wish we’d had in place for Dolores?”

```text
Walter just got home. What should we set up today so he doesn’t run into the same problems Dolores did? Who should handle each step?
```

Show who will own the work. The care lead assigns an RN within one business day. The RN starts outreach within two business days and checks whether Walter can get his medicines on the first call. Priya can help with the $0 benefit if needed. The coordinator works on a seven-day follow-up. For home nursing, show who will confirm that the first visit **starts within 48 hours of arriving home**. If authorization is still pending at 48 hours, the RN escalates it that day. Walter has just come home. His record gives the team gaps to check early, and his care team owns the decisions. See the [expected handoff](stage/prompts.md#5-get-walters-care-started).

**Close:** “Dolores’s daughter called on day four. With Walter, we saw the discharge come in and know who needs to make the first call. The team can start today.”

The [stage prompts](stage/prompts.md#qa-prompts) have additional questions for after the story. If someone asks how the matching works, run `.venv/bin/python demos/leafy-healthcare/scripts/demo_queries.py --hood` to show the direct Atlas query.

## Before and after the run

- **Start fresh with the presenting account.** The December 9, 2026 rehearsal completed all five beats with 6.2 Sol. Run them in one conversation. Open the citations for the Atlas medication record, the OneDrive benefit, and Priya’s update before presenting.
- **Prepare the live check.** Use the [setup and dry-run instructions](README.md#5-dry-run) to verify the data is dated today and reset Walter’s discharge before prompt 4a. Keep his record through prompt 5. Then run `.venv/bin/python demos/leafy-healthcare/scripts/live_insert.py --undo`.
- **Keep a recording of your rehearsal** for a stalled response. All members, policies, and benefits in the scenario are fictional.
