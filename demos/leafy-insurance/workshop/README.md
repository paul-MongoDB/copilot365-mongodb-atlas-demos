# Leafy Insurance workshop edition

Everyone investigates the Brennan claim in the same database. For Prompt 4, each learner
checks an assigned claim number, reports the Holloway loss through the lab, then asks
Copilot to retrieve that exact report. A new confirmation code and report time let the lab
check that Copilot found the learner’s entry.

The lab writes one document per attempt in `lab_events`. The shared `claims` and `policies`
collections stay unchanged, so a learner running Prompt 2 still finds seven DryPeak claims
even if the rest of the class has finished. Prompt 3 still searches the original descriptions.

**Access limits.** The assigned number keeps other learners’ reports out of the scripted
queries. Anyone with read access to all of `lab_events` can still request other reports.
Use only fictional data and opaque attempt IDs. If learners must be unable to read each
other’s entries, give them separately permissioned environments before running the lab.

## Prepare the shared environment

1. Follow steps 1–3 of the [demo setup](../README.md#setup-about-30-minutes-plus-two-days-for-teams-indexing)
   once in a dedicated sandbox. The loader replaces the shared claims and policies. Give each
   learner their own Copilot session, read access to the Atlas demo data, and access to the
   Teams posts and OneDrive documents. Rehearse with the workshop prompts below.
2. Run `.venv/bin/python demos/leafy-insurance/scripts/demo_queries.py --vector` from the
   repo root. Check for seven DryPeak claims and $97,950 paid in A2. If a presenter rehearsal
   left `CLM-2026-10531`, have the facilitator run
   `.venv/bin/python demos/leafy-insurance/scripts/live_insert.py --undo` before class.
   Keep the presenter insert and undo out of the workshop.
3. With an identity that can create indexes, run the following once from the repo root.
   The [lab script](claims.py) uses `MONGODB_URI` and `MONGODB_DB_INSURANCE` (default
   `leafy_insurance`).

   ```bash
   .venv/bin/python demos/leafy-insurance/workshop/claims.py setup
   ```

4. Keep the connection string on the lab server. Scope the lab actions to `lab_events`.
   Insert needs insert and read access, status and verification need read access, and
   cleanup needs delete access. Copilot only needs read access.

## Wire the lab actions

Run these commands on the lab server from the repo root. Each action returns JSON.
The lab supplies `LAB_RUN_ID` from the authenticated session. Learners supply only the
confirmation code and timestamp for verification.

**Start an attempt.** Run once and save the returned `run_id` and `claim_number` with
the session. Display only the claim number. If the lab already assigns a fresh UUID per
attempt, use `assign --run-id "$LAB_RUN_ID"` to get the same number on every page load.

```bash
.venv/bin/python demos/leafy-insurance/workshop/claims.py assign
```

**Report claim.** Wire this command to the lab’s **Report claim** button after Prompt 4a.

```bash
.venv/bin/python demos/leafy-insurance/workshop/claims.py insert --run-id "$LAB_RUN_ID"
```

The first click returns `inserted`. A repeat click returns `already_inserted` and preserves
the original code and time. If another attempt owns the number, the command returns
`claim_number_unavailable` with exit status 1. Start a fresh attempt in that case.
Prompt 4 uses an exact lookup, so there is no wait for the vector index.

**Check the answer.** Keep the confirmation code and time out of prompts and instructions.
Pass the learner’s answer to the lab as separate arguments. A mismatch returns
`verified: false` with exit status 1.

```bash
.venv/bin/python demos/leafy-insurance/workshop/claims.py verify --run-id "$LAB_RUN_ID" --confirmation-code "$CODE" --date-reported "$DATE_REPORTED"
```

**End or reset.** Disable further clicks and wait for any active insert to finish. Remove
only this attempt’s report, then allocate a fresh UUID for the next attempt. The TTL index
makes abandoned workshop reports eligible for deletion after 24 hours.

```bash
.venv/bin/python demos/leafy-insurance/workshop/claims.py cleanup --run-id "$LAB_RUN_ID"
```

## Two-learner rehearsal

Use the [learner prompts](prompts.md) with two accounts and separate attempt IDs. Check
each attempt independently on the lab server with the following command.

```bash
.venv/bin/python demos/leafy-insurance/workshop/claims.py status --run-id "$LAB_RUN_ID"
```

1. Confirm both numbers are absent. Insert A’s report and verify it. B should still see
   no report for B’s number.
2. Insert B’s report. Verify each answer against its own attempt. Try A’s answer for B
   and confirm it fails. Click **Report claim** again for A and verify the original answer.
3. Clean up A. Confirm A’s number is absent and B’s answer still verifies. Check that A2
   still shows seven DryPeak claims. Clean up B.

With `mongod` installed, run the database checks locally against a temporary server with
`.venv/bin/python -m unittest discover -s demos/leafy-insurance/tests -v`.
