# Leafy Insurance workshop prompts

Open one new Copilot chat with the MongoDB Atlas source enabled. Use [Prompts 1–3](../stage/prompts.md#prompt-1-the-claim-and-the-team)
to investigate the Brennan claim. Add “Use only the shared claims collection in Atlas”
to Prompts 2 and 3. Stop after Prompt 3 and continue here. Skip all presenter terminal commands.

Replace `<CLAIM_NUMBER>` with the claim number the lab gave you. Keep the same number
and chat throughout the exercise.

## Prompt 4a — Before you report the claim

```text
Check the Leafy Insurance lab_events collection in Atlas for a report with kind "leafy_insurance_workshop_claim" and claim_number exactly "<CLAIM_NUMBER>". Has this claim arrived? If there’s no exact match, say so and stop.
```

Expect no match. If Copilot couldn’t reach Atlas, reconnect and repeat the check.
If the number already exists, ask the facilitator for a fresh attempt.

Click **Report claim** in the lab and wait for confirmation.

## Prompt 4b — After you report the claim

```text
Query the Leafy Insurance lab_events collection in Atlas again now. Use only the report with kind "leafy_insurance_workshop_claim" and claim_number exactly "<CLAIM_NUMBER>". Show the claim number, family, city, contractor’s estimate and percent above the pricing guide. Include confirmation_code and date_reported in ISO 8601 UTC with seconds. If there’s no exact match, stop.
```

Check that the number matches yours. Expect Ryan and Katie Holloway in McKinney and
a $42,600 DryPeak estimate against a $30,900 guide, or 37.9% above guide. Submit the
confirmation code and timestamp Copilot found to the lab.

If Copilot repeats its first answer, try this in the same chat.

```text
Run a fresh Atlas find on lab_events with {"kind":"leafy_insurance_workshop_claim","claim_number":"<CLAIM_NUMBER>"}. Return only the matching claim number, confirmation_code and date_reported in UTC with seconds.
```

## Prompt 5 — Decide the Brennan claim

```text
Return to the Brennan claim CLM-2026-10482. Use the shared claims and policies, the team’s notes and the policy documents. For the DryPeak pattern, count only the shared claims plus the single report you just found for <CLAIM_NUMBER>. What should we pay the Brennans today and what should we deny? Show the math, reasons and sources in one table. Leave out living expenses. Should we refer it for fraud review, and who approves payment?
```

Expect seven shared DryPeak claims plus your one report, for eight in this review.
The Brennan decision stays the same. Pay $18,800, refer the claim to the special
investigations unit and get Team Lead approval.
