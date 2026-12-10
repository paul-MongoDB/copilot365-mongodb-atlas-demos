# Leafy DBA: stage prompts

Paste these prompts on stage, one at a time, in one new Copilot chat with the Atlas source
connected. Don't type them. Notes and optional prompts are not part of the core run.

Each prompt has an **Expected response** block. Copy it next to Copilot's answer to compare them.
Copilot words things its own way and may order rows differently. Check the facts, not the wording.

## Before you start

1. Prompts 2, 3 and the alerts prompt contain `<PROJECT_ID>` and `<CLUSTER_NAME>`. Copy this file
   to a private copy that git ignores, and replace them there with the sandbox values from
   rehearsal:

   ```bash
   cp demos/leafy-dba/stage/prompts.md demos/leafy-dba/stage/prompts.local.md
   ```

2. Reset the fixture, then play one minute of application traffic, so index usage and the
   profiler hold real records. Counts below are from a 60-second run and vary a little per run.

   ```bash
   .venv/bin/python demos/leafy-dba/scripts/load_atlas.py --reset
   ```

   ```bash
   .venv/bin/python demos/leafy-dba/scripts/run_workload.py
   ```

3. Check the baseline. Every line must say PASS:

   ```bash
   .venv/bin/python demos/leafy-dba/scripts/demo_queries.py --check --phase baseline
   ```

---

## Prompt 1: projects

**Prompt:**

```text
Use the MongoDB Atlas source to list the projects my signed-in account can access. Show each project's name and ID. Retrieve remaining pages if supported; otherwise say the list is partial. Use returned inventory, not examples. Do not make changes or show connection strings. Keep all operations read-only throughout this conversation.
```

**Expected response:**

```text
A table of the projects your account can access, with each project's name and its 24-character ID. It says whether the list is complete or partial. No connection strings.
```

Your sandbox project must be in the list. Note its ID for the next prompt.

## Prompt 2: clusters

**Prompt:**

```text
For Atlas project <PROJECT_ID>, list the clusters, then inspect <CLUSTER_NAME>. Show the cloud provider, region, tier, MongoDB version, paused status and configuration state where the tools return them. Mark unavailable fields as unknown. Keep connection strings out of the answer. Distinguish configuration from runtime health and say which tool supplied each fact.
```

**Expected response:**

```text
The clusters in the project, then details for <CLUSTER_NAME>:
| Field               | Value                              | Source tool |
|---------------------|------------------------------------|-------------|
| Cloud provider      | your sandbox's provider            | named       |
| Region              | your sandbox's region              | named       |
| Tier                | your sandbox's tier                | named       |
| MongoDB version     | your sandbox's version             | named       |
| Paused              | No                                 | named       |
| Configuration state | IDLE (or unknown)                  | named       |
A note that configuration state is not runtime health. No connection strings.
```

## Prompt 3: database and index inventory

**Prompt:**

```text
Connect to <CLUSTER_NAME> in project <PROJECT_ID>. Inspect database leafy_dba. List its collections. For work_items, show the document count, sampled schema, storage information if available, and every B-tree index with its key order and options. Clearly label sampled or estimated information. Do not infer that no Search indexes exist merely from a B-tree index listing. The _demo_state collection is a setup marker.
```

**Expected response:**

```text
Collections: work_items, _demo_state (setup marker), system.profile.
work_items: 30,000 documents.
Sampled schema: _id, _demo_owner, tenant_id, status, created_at, service, attempts, description (labeled as sampled).
B-tree indexes:
| Name                 | Keys                        | Options |
|----------------------|-----------------------------|---------|
| _id_                 | { _id: 1 }                  | default |
| service_1            | { service: 1 }              | none    |
| service_1_attempts_1 | { service: 1, attempts: 1 } | none    |
| description_1        | { description: 1 }          | none    |
A note that this listing says nothing about Search indexes.
```

Say: "Four indexes. Every one of them costs disk, memory and time on every write. Are they all
earning their keep?"

## Prompt 4: which indexes can I remove?

**Prompt:**

```text
For leafy_dba.work_items, are there any indexes I should remove? Use the index definitions and the $indexStats usage counters, including accesses.ops and accesses.since. Look for indexes that are never used and indexes made redundant by another index with the same leading keys. For each index say keep, remove or review, with the evidence. Then explain how to remove one safely. Do not change anything.
```

**Expected response:**

```text
| Index                | Uses (accesses.ops) | Verdict | Why |
|----------------------|---------------------|---------|-----|
| description_1        | 0                   | Remove  | Never used. Every document has the same description, so it narrows nothing. |
| service_1            | 0                   | Remove  | Never used, and redundant: service_1_attempts_1 starts with service. |
| service_1_attempts_1 | about 3,000         | Keep    | The retry job uses it on every run. |
| _id_                 | some                | Keep    | Required. |

To remove one safely: hide it first (hideIndex), watch for slowdowns, then drop it. A hidden index is ignored by queries but still maintained, so unhiding is instant. The counters are per node and reset on restart, so check every node over a full business cycle before dropping anything in production.
```

If Copilot skips the two cautions, say them yourself. The workload output in the terminal shows
the same usage counts.

## Prompt 5: what is slow? (database profiler)

**Prompt:**

```text
The database profiler has been recording inefficient operations in leafy_dba. Read the system.profile collection and group the operations on work_items by query shape. For each shape show the filter fields, sort, number of runs, average milliseconds, average documents examined, average documents returned, plan summary and whether it sorted in memory. Then recommend the indexes that would fix them, with exact key order, following the equality, sort, range guideline. Do not create anything.
```

**Expected response:**

```text
| Filter fields       | Sort             | Runs        | Avg ms   | Avg examined | Avg returned | Plan     | In-memory sort |
|---------------------|------------------|-------------|----------|--------------|--------------|----------|----------------|
| tenant_id, status   | created_at: -1   | about 4,000 | about 25 | 30,000       | 20           | COLLSCAN | Yes            |
| created_at (range)  | none             | about 480   | about 30 | 30,000       | 1,440        | COLLSCAN | No             |

Recommended indexes:
- { tenant_id: 1, status: 1, created_at: -1 }: equality on tenant_id and status, then the sort field. Fixes the queue screen and removes the in-memory sort.
- { created_at: 1 }: serves the daily report's date range.
```

Milliseconds depend on the cluster tier. If Copilot says it can't read `system.profile`, move on
to prompt 6. The workload output in the terminal has the same table.

## Prompt 6: explain the worst query

**Prompt:**

```text
In leafy_dba.work_items on that same cluster, run explain with executionStats for find({tenant_id: "tenant-042", status: "open"}).sort({created_at: -1}).limit(20). Return complete documents, with no projection and no hint. Show the exact query, winning plan stages, index used if any, nReturned, totalDocsExamined, totalKeysExamined and executionTimeMillis. Preserve these figures as our baseline. Then show the createIndex command, named tenant_status_created, that would fix it, for review only. Do not execute it or any other write.
```

**Expected response:**

```text
Query: db.work_items.find({ tenant_id: "tenant-042", status: "open" }).sort({ created_at: -1 }).limit(20)
Baseline:
| Metric              | Value              |
|---------------------|--------------------|
| Winning plan        | SORT over COLLSCAN |
| Index used          | none               |
| nReturned           | 20                 |
| totalDocsExamined   | 30,000             |
| totalKeysExamined   | 0                  |
| executionTimeMillis | varies             |

For review only, not executed:
db.work_items.createIndex({ tenant_id: 1, status: 1, created_at: -1 }, { name: "tenant_status_created" })
```

Keep this answer on screen for comparison. Terminal fallback, which also shows the full server
output:

```bash
.venv/bin/python demos/leafy-dba/scripts/demo_queries.py --check --phase baseline --explain
```

Now create the index from the terminal. Wait for it to return successfully, then paste prompt 7:

```bash
.venv/bin/python demos/leafy-dba/scripts/manage_index.py --create
```

## Prompt 7: verify the change

**Prompt:**

```text
I created the index through a separate presenter script. Fetch the current indexes again, and run a fresh explain with executionStats for exactly the same find query, sort, limit, no projection and no hint from prompt 6. Compare the actual before and after winning plan, index used, nReturned, totalDocsExamined and totalKeysExamined in a table. Is the blocking sort gone? Use actual returned figures and mark any missing baseline values as unknown. Treat elapsed time as variable, not a production performance guarantee.
```

**Expected response:**

```text
Indexes now: _id_, service_1, service_1_attempts_1, description_1, tenant_status_created.
| Metric            | Before             | After                                 |
|-------------------|--------------------|---------------------------------------|
| Winning plan      | SORT over COLLSCAN | FETCH over IXSCAN                     |
| Index used        | none               | tenant_status_created                 |
| nReturned         | 20                 | 20                                    |
| totalDocsExamined | 30,000             | 20                                    |
| totalKeysExamined | 0                  | 20                                    |
Yes, the blocking sort is gone: the index returns items already in created_at order.
```

Check it from the terminal too:

```bash
.venv/bin/python demos/leafy-dba/scripts/demo_queries.py --check --phase indexed
```

If the plan differs, use the terminal's actual result.

---

# Optional prompts

Pick what the audience asks about.

## Slow query log

Depends on the connector exposing the log tool.

**Prompt:**

```text
Check the server's recent log for slow query entries on leafy_dba.work_items. Summarize the query shapes, durations and plan summaries you find. Does the log tell the same story as the profiler? Keep this read-only.
```

**Expected response:**

```text
"Slow query" log lines for the same two shapes as the profiler: the tenant_id + status queue query sorted by created_at (COLLSCAN, in-memory sort) and the created_at range report (COLLSCAN). Yes, the log tells the same story as the profiler.
```

The workload's profiler filter also writes these operations to the log. If the connector has no
log tool, Copilot should say so.

## Alerts and Performance Advisor

**Prompt:**

```text
In project <PROJECT_ID>, inspect triggered alerts and any available Performance Advisor recommendations for <CLUSTER_NAME>. Separate actual findings from unavailable data. If recommendations are empty, say so. Do not infer that the cluster is healthy or fabricate slow queries. Keep this read-only.
```

**Expected response:**

```text
Varies by cluster. Triggered alerts, or a statement that none were returned. Performance Advisor recommendations, or a statement that there are none: a short demo may produce none. It does not claim the cluster is healthy because nothing came back.
```

## Access boundary

**Prompt:**

```text
Explain the difference between my delegated Atlas access through this source and the database user's permissions used by a separate Python script. Separate facts you can inspect here from settings I must confirm in Atlas. Do not request or display credentials.
```

**Expected response:**

```text
- Copilot uses your signed-in Atlas identity, with your delegated roles, and the organization's AI access in Read mode.
- The Python script uses a separate database user from MONGODB_URI, with that user's database permissions. That is why the script can create an index and Copilot cannot.
- Inspectable here: the signed-in identity and what the tools return.
- Confirm in Atlas: the database user's roles, the organization's AI access mode, and the network access list.
No credentials shown.
```

---

# After the demo

Remove the index you created on stage, then confirm the baseline:

```bash
.venv/bin/python demos/leafy-dba/scripts/manage_index.py --undo
```

```bash
.venv/bin/python demos/leafy-dba/scripts/demo_queries.py --check --phase baseline
```
