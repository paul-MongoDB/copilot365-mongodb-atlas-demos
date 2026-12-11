# Leafy Tech workshop edition

Every learner shares the same Leafy Tech database and starts with the same Willow Bend quote.
Each learner checks for a warehouse receipt, records it through the lab, and asks Copilot to
find it again. The receipt lives in the shared `lab_events` collection. Its receipt number
belongs to one lab attempt. The shared availability remains 320 laptops.

Use this exercise in place of the live stock update in the [presenter demo](../DEMO_SCRIPT.md).
The learner reads inventory and the rest of the quote as usual. If you ask about fulfillment
after the receipt, discuss projected availability for that learner’s quote.

## Prepare the shared environment

1. Set up the [Leafy Tech demo data and Copilot connection](../README.md#setup) once. Give
   learners their own Copilot sessions with read access to the shared demo database. Run
   the stock check from that setup and confirm 320 are available before the class.
2. From the repo root, use a setup identity with permission to create indexes in the shared
   database. The command uses `MONGODB_URI` and the Leafy Tech database name from
   `MONGODB_DB_TECH`, which defaults to `leafy_tech`.

   ```bash
   .venv/bin/python demos/leafy-tech/workshop/receipts.py setup
   ```

3. Run the receipt action on the lab server with credentials scoped to `lab_events`.
   The receive action needs insert and read access there. Verification needs read access, and
   cleanup needs permission to delete a receipt. Keep the connection string in the protected
   lab environment. The learner’s Copilot connection can stay read-only.

Receipt numbers scope the exercise. With shared database read access, learners can still read
other synthetic receipts. Use opaque attempt IDs and fictional shipment data throughout.

## Wire the lab actions

Append each command below to `.venv/bin/python demos/leafy-tech/workshop/receipts.py`.
Run it from the repo root. The [script](receipts.py) returns JSON on success, a verification
mismatch, or a receipt-number conflict. In these examples, the lab sets `LAB_RUN_ID` from
the UUID stored in the authenticated lab session.

When the learner clicks **Receive shipment**, run the full insert command:

```bash
.venv/bin/python demos/leafy-tech/workshop/receipts.py receive --run-id "$LAB_RUN_ID"
```

| When | Command and behavior |
|---|---|
| Lab starts | Run `assign` once and persist the returned `run_id` and `receipt_number` with the session. If the lab already allocated a UUID for this attempt, pass it as `assign --run-id "$LAB_RUN_ID"`. Show the learner the receipt number. |
| Learner clicks **Receive shipment** | Run the insert command above. It writes one synthetic receipt for 180 laptops. A repeat click during the same attempt returns `already_received` and preserves the original timestamp and confirmation code. If the number belongs to another attempt, the action returns `receipt_number_unavailable` with exit status 1. Start a fresh attempt in that case. |
| Learner submits Copilot’s answer | Run `verify --run-id "$LAB_RUN_ID" --confirmation-code "$CODE" --received-at "$RECEIVED_AT"` in the protected execution context. It checks both values against the stored receipt and exits with status 1 on a mismatch. |
| Lab ends or resets | Close the attempt to new receive clicks and let any active receive finish. Then run `cleanup --run-id "$LAB_RUN_ID"`. That deletes only its receipt. Allocate a new UUID for a new attempt. The TTL index also makes abandoned receipts eligible for deletion after 24 hours. |

The receive action obtains the UUID from the authenticated lab session. Learner input supplies
only the code and timestamp for verification. Keep the confirmation code out of the lab
instructions and Copilot prompts. A correct code and timestamp demonstrate that Copilot
retrieved this attempt’s record after the insert.

## Learner exercise

Use the [workshop prompts](prompts.md) in the same Copilot chat before and after clicking
**Receive shipment**. Keep the receipt number the same for both questions. If Copilot gives
an unclear answer, inspect its source and ask it to check the receiving log again for that exact
receipt. A source connection error calls for a new baseline check once the connection works.

## Two-learner rehearsal

Run the exercise with separate learner accounts and separate attempt IDs in the same database.
Use `status --run-id "$LAB_RUN_ID"` as an independent read of each attempt’s presence.

1. Verify that both receipt numbers start absent and the shared product shows 320 available.
2. Insert A’s receipt. Verify A can retrieve its confirmation code and timestamp, and B’s
   receipt number still returns no result.
3. Insert B’s receipt. Verify both answers against their own attempt IDs. Repeat A’s receive
   action and verify its original confirmation still passes.
4. End A’s run. Verify its receipt is gone, B’s receipt still verifies, and shared inventory
   still shows 320 available. End B’s run.
