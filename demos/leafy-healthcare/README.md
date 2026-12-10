# Leafy Healthcare | Four days home

Dolores Reyes came home from the hospital four days ago. Her daughter called this morning because the promised nurse hasn’t arrived. You play the care team lead at a fictional health plan. One Copilot conversation brings together the nurse line call and pharmacy record in Atlas, the team’s updates in Teams, and plan policy in OneDrive.

Open the [presenter script](DEMO_SCRIPT.md) for the spoken lines or the [stage prompts](stage/prompts.md) to present. With one question, show who needs to call Dolores and how the team can resolve a $47 prescription copay. With two, find other callers who described similar symptoms in different words. In the full run, check who needs a call, watch Walter’s discharge arrive from the same hospital, and decide who will handle his first steps at home.

## What is in this folder

| Path | What it is |
|---|---|
| `DEMO_SCRIPT.md` | The story, timing, what to say, expected answers, and the one- and two-prompt versions |
| `stage/prompts.md` | Prompts to paste into Copilot, each with its expected response, plus fallbacks and Q&A prompts |
| `data/*.json` | The generated data, committed so you can load it straight away. `meta.json` holds the anchor day |
| `scripts/generate_data.py` | Rewrites `data/*.json`. Same output every run |
| `scripts/load_atlas.py` | Loads `data/*.json` into Atlas with every date shifted to today, and builds the indexes |
| `scripts/demo_queries.py` | Checks the Atlas data and sample queries. `--check` exits 1 if a number drifted or the anchor is stale |
| `scripts/live_insert.py` | A new discharge arrives during the demo. `--undo` removes it |
| `scripts/build_documents.py` | Builds the Word files and the Teams post sheet |
| `teams/TEAMS_MESSAGES.md` | Five Teams posts to make (subjects included) |
| `onedrive/` | Three Word files to upload to your work OneDrive |
| `fallback/` | A Word copy of the Teams posts, for when Teams is not indexed |

## The data

| Collection | Documents | What it holds |
|---|---|---|
| `members` | 2,000 | Demographics, plan, conditions, a comorbidity index, emergency visits, care manager |
| `discharges` | 729 | One document per hospital discharge over six months: diagnosis, LACE score, discharge medicines and whether each was filled, follow-up visit, outreach attempts, authorization, readmission |
| `prior_auths` | 395 | Service requests with urgency, deadline, status and reviewer |
| `nurse_line_calls` | 191 | Thirty days of calls, each with the caller's words. Vector index `calls_semantic` on `summary` |

Each discharge includes the risk score, follow-up status, and prescription fills. The linked authorization holds the review status, reviewer, and deadline. Dates are written relative to an anchor day and shifted to the load day,
which keeps "discharged four days ago" true whenever you present.

## Setup

Do the [shared setup](../../README.md#shared-setup) first. It creates the Python virtual
environment and the `.env` file that holds `MONGODB_URI`. Run every command below from the
project root.

The scripts use the database `leafy_healthcare`, on the same cluster as the other demos. To use
another name, set `MONGODB_DB_HEALTHCARE` in `.env`. The care team asks about members, medicines, and visits. Copilot chooses where to look, and the presenter checks the evidence it returns.

### 1. Teams (do this at least two days ahead)

Teams posts can take several hours or more to become searchable by Copilot, so do this first.

1. In Teams, create a new team named **Leafy Healthcare (DEMO)**. Sign in as the account you will
   present with, so the posts are visible to it.
2. In that team, add a **standard** channel named **Transitions of Care East Valley**. Do not
   use a private or shared channel.
3. Open [teams/TEAMS_MESSAGES.md](teams/TEAMS_MESSAGES.md). For each of the five posts, in
   order, start a new post in the channel, paste the subject into the subject box and the
   message into the message box. Change nothing. Each message starts with "Posting for" and the
   fictional speaker's name, so you post all five from your own account.

### 2. Atlas

The data is already in `data/*.json`. In an empty sandbox, load it, which populates `leafy_healthcare`
and builds the indexes, including the vector index `calls_semantic`:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/load_atlas.py
```

The loader refuses an existing demo by default. To replace it, or to re-anchor the dates to a new
day, pass `--replace-demo-data`. Do not reload while another process is using the demo.

Then check the numbers the demo depends on:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/demo_queries.py --check
```

You only need `generate_data.py` if you change the data. It rewrites `data/*.json`, and gives the
same output every run:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/generate_data.py
```

### 3. Connect Copilot to Atlas

Follow "Setup in five steps" in [SETUP_ORIENTATION.md](../../SETUP_ORIENTATION.md#setup-in-five-steps).

### 4. OneDrive

1. In your **work** OneDrive, the one that belongs to the account you present with, create a
   folder named **Leafy Healthcare Demo**.
2. Upload the three files in `onedrive/` to that folder:
   - Leafy Healthcare Transitions of Care Program Guide (Rev 2026-09).docx
   - Leafy Healthcare Medical Policy MP-114 Home Health Skilled Nursing.docx
   - Leafy Healthcare Heart Failure Medication Program 2026.docx
3. Also upload `fallback/Transitions of Care East Valley channel export.docx` to the same
   folder. It holds the same five posts as Teams, so Copilot can find the team's notes if Teams
   has not indexed them by demo day. When Copilot cites it, say "the team's notes", not "Teams".

Do this at the same time as the Teams posts. OneDrive files also take time to become searchable.

### 5. Dry run

Open a fresh Copilot chat with the account and model you will use on stage. In earlier rehearsals, a named model called the Atlas connector when Auto did not. Run the numbered [stage prompts](stage/prompts.md) in order in the same chat. For the opener, verify that you can trace the $47 reversal to the Atlas record, the $0 benefit to the OneDrive policy, and the override to Priya’s post. Note whether the post came from Teams or the OneDrive export. Record a successful run for use if retrieval stalls.

For the full run, finish the work list in step 3. In step 4a, ask about Cedar Ridge discharges today, wait for the answer, and then run:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/live_insert.py
```

In step 4b, ask Copilot to check again. Look for Walter Jennings and then run step 5 to test the handoff. Afterward, remove the rehearsal discharge so the first query starts empty next time:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/live_insert.py --undo
```

### On the morning you present

The data is true for the day it was loaded. If that was an earlier day, reload. It takes about a
minute and keeps the vector index:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/load_atlas.py --replace-demo-data
.venv/bin/python demos/leafy-healthcare/scripts/demo_queries.py --check
```

## Rebuild the documents

You only need this if you change the wording of the Word files or the Teams posts. It rebuilds
`onedrive/`, `fallback/` and `teams/TEAMS_MESSAGES.md`:

```bash
.venv/bin/python demos/leafy-healthcare/scripts/build_documents.py
```

## About the data

Every member, clinician, hospital and call is fictional, and no real patient data was used. The LACE
readmission index and the ICD-10 codes are real. The program guide, medical policy, pharmacy program,
deadlines and thresholds are invented for the story. None of it is clinical or coverage guidance.
