# Microsoft 365 Copilot + MongoDB Atlas demos

Demos of Microsoft 365 Copilot (with Work IQ) reading live data in MongoDB Atlas through the
Atlas federated connector, together with Teams and OneDrive.

| Demo | Story | Data | Folder |
|---|---|---|---|
| Leafy Insurance (claims) | A claims team lead checks a water damage claim and uncovers a contractor pattern | `leafy_insurance`, generated and loaded by script | [demos/leafy-insurance](demos/leafy-insurance/README.md) |
| Leafy Cinema (movies) | A cinema programmer checks a film lineup and finds a customer's forgotten movie | `sample_mflix`, ships with Atlas | [demos/leafy-cinema](demos/leafy-cinema/README.md) |
| Leafy Tech (IT reseller) | A sales director checks a laptop quote for technical audiences | `leafy_tech`, generated and loaded by script | [demos/leafy-tech](demos/leafy-tech/README.md) |
| Leafy DBA (operations) | A DBA finds indexes to drop, reads the profiler for slow queries, and verifies an index fix | `leafy_dba`, generated and loaded by script | [demos/leafy-dba](demos/leafy-dba/README.md) |
| Leafy Healthcare (health plan) | A daughter calls about a missed nurse visit. The care team uncovers a $47 prescription the plan covers at $0 | `leafy_healthcare`, generated and loaded by script | [demos/leafy-healthcare](demos/leafy-healthcare/README.md) |

Start with the [setup guide](docs/SETUP.md) for accounts, licensing, permissions and configuration.
For how Copilot connects to Atlas, see [SETUP_ORIENTATION.md](SETUP_ORIENTATION.md).

Each demo folder has `DEMO_SCRIPT.md`, `README.md`, `stage/` (prompts) and `scripts/`.
The business demos also have `teams/`, `onedrive/` and `fallback/`. The Leafy DBA demo runs directly
against Atlas and needs no Microsoft 365 content seeding.

## Shared setup

You need:

- Python 3 (tested with 3.13).
- A dedicated sandbox Atlas cluster. We used an M10. The Leafy DBA demo runs the database
  profiler, which free and shared tiers may not allow.
- Qualifying Microsoft base subscriptions and assigned Microsoft 365 Copilot licenses, with Work IQ available,
  and an admin who can turn on the MongoDB
  Atlas connector. [SETUP_ORIENTATION.md](SETUP_ORIENTATION.md) has the five setup steps.
- For the business demos, Teams and OneDrive in the same tenant, to hold the seeded posts and
  documents.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # then put your connection string in .env
```

`common/_env.py` loads `.env` for every script, so you can run any script from the project root:

```bash
.venv/bin/python demos/leafy-cinema/scripts/demo_queries.py --check
.venv/bin/python demos/leafy-insurance/scripts/demo_queries.py
.venv/bin/python demos/leafy-dba/scripts/load_atlas.py --preview
```

Use the MongoDB Atlas source and one new Copilot chat per run. Rehearse the selected model's
tool calls before presenting. The business demos also use Work IQ for Microsoft 365 content;
the Leafy DBA demo requires only Atlas. See each walkthrough for its rehearsal settings.

## Adding a demo

Copy a folder under `demos/`, change the data and prompts, and keep the same layout.

## Security

- Use a dedicated sandbox Atlas cluster. Never point these scripts at production data.
  `load_atlas.py` drops and reloads the `leafy_insurance`, `leafy_tech` and `leafy_healthcare` collections.
  `live_insert.py` writes a demo record, and `--undo` removes it.
  The Leafy DBA loader creates `leafy_dba.work_items` and a `_demo_state` marker; `--reset`
  replaces only its owned fixture and indexes. Its presenter script creates or removes one named
  index in that collection. Its workload script turns the database profiler on for `leafy_dba`
  only, replaces `leafy_dba.system.profile`, and turns the profiler off again when done.
- The Leafy Tech and Leafy Healthcare loaders refuse nonempty demo collections by default; `--replace-demo-data`
  explicitly replaces them. Use it only when intentionally reloading disposable demo data.
- Keep your connection string in `.env`, which git ignores. Never commit it or paste it into a
  prompt, issue or pull request.
- Give the scripts a database user limited to the demo databases. Give Copilot users read-only
  Atlas access, as described in [SETUP_ORIENTATION.md](SETUP_ORIENTATION.md).
- Seed Teams and OneDrive in a demo team or folder, away from real business content. The
  documents and posts are fictional, and Copilot treats them as real once they are indexed.
- If a credential is ever exposed, rotate it in Atlas first, then clean up the repo.

## Disclaimer

This is sample code for demonstrations. It is provided as is, with no warranty, and it is not
an official MongoDB or Microsoft product. It is not supported by either company.

All people, companies, contractors, claims, policies, addresses, quotes and conversations are
fictional. Any resemblance to a real person, business or address is a coincidence, and no real
business is accused of anything. Fabrikam, Wingtip, Litware, Proseware and Adatum are
Microsoft's sample names. The Leafy Cinema demo uses the film catalog from MongoDB's public
`sample_mflix` dataset, and its license rates and film series are made up.

The insurance rules, coverage amounts and approval limits are invented for the story. They are
not insurance, legal or financial advice. The Leafy Healthcare demo uses no real patient data; its
members, clinicians, hospitals, policies and program rules are fictional, and nothing in it is
clinical or coverage guidance. MongoDB, Atlas, Microsoft, Copilot, Teams and OneDrive
are trademarks of their respective owners.

## License

Licensed under the [Apache License 2.0](LICENSE).
