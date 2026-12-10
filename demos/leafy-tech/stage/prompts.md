# Leafy Tech: stage prompts

Paste these prompts on stage. Don't type them. They name no project, cluster or database, because a
real user wouldn't. Prompt 5 names Atlas on purpose, for the Source column.

Each prompt has an **Expected response** block. Copy it next to Copilot's answer to compare them.
Copilot words things its own way and may merge, split or reorder items. Check the facts, not the
wording.

## Before you start

1. In Copilot's model picker, choose a named model, not Auto. Auto did not call the connector in
   our tests. This demo uses **Opus 5.5**, with **6.1 sol** as the backup. Rehearse with the model
   you will present on.
2. Open **one** new chat and run every prompt in it. Rehearse every prompt before presenting.
3. Check the Atlas side from the project root:

   ```bash
   .venv/bin/python demos/leafy-tech/scripts/demo_queries.py --check
   ```

4. If you rehearsed since the last reset, put the stock back to 320:

   ```bash
   .venv/bin/python demos/leafy-tech/scripts/live_insert.py --undo
   ```

---

# Full run: 15 minutes

## Prompt 1a: live stock, before the truck

Sources: Atlas, simple lookup.

**Prompt:**

```text
How many MedBook 14 Clinical laptops can we ship right now? Show each warehouse with on hand, reserved and available, then the total available.
```

**Expected response:**

```text
| Warehouse | On hand | Reserved | Available |
|-----------|---------|----------|-----------|
| Chicago   | 150     | 0        | 150       |
| Dallas    | 240     | 100      | 140       |
| Reno      | 30      | 0        | 30        |

Total available: 320.
```

We need 500, so this is 180 short. Then, in a terminal at the project root:

```bash
.venv/bin/python demos/leafy-tech/scripts/live_insert.py
```

## Prompt 1b: live stock, after the truck

Same chat.

**Prompt:**

```text
Check again. How many can we ship right now?
```

**Expected response:**

```text
| Warehouse | On hand | Reserved | Available |
|-----------|---------|----------|-----------|
| Chicago   | 330     | 0        | 330       |
| Dallas    | 240     | 100      | 140       |
| Reno      | 30      | 0        | 30        |

Total available: 500. That covers the full 500 on the quote.
```

If Copilot repeats the old number:

```text
Query the catalog again right now.
```

## Prompt 2: cross-sell (optional)

Sources: Atlas, filter and sort. Skip it if you run long.

**Prompt:**

```text
Which healthcare customers spent the most with us in the last 12 months but bought no security products? Show the top five: customer, account manager and spend.
```

**Expected response:**

```text
| Customer                         | Account manager | Spend, last 12 months |
|----------------------------------|-----------------|-----------------------|
| Copper Crossing Family Clinics   | Tom Becker      | $1,235,175            |
| Hollow Heights Family Clinics    | Priya Raman     | $1,172,221            |
| Hollow Crossing Health           | Marcus Webb     | $1,023,571            |
| Lakeshore Park Family Clinics    | Priya Raman     | $967,707              |
| Clover Heights Regional Hospital | Luis Ortega     | $919,405              |
```

## Prompt 3: warranties ending

Sources: Atlas, aggregation pipeline. This is the sales opportunity.

**Prompt:**

```text
Which customers have the most device warranties running out between November 1, 2026 and January 31, 2027? Show the top 10: customer, industry, account manager, devices expiring and spend in the last 12 months.
```

**Expected response:**

```text
| Customer                         | Industry      | Account manager | Devices expiring | Spend, last 12 months |
|----------------------------------|---------------|-----------------|------------------|-----------------------|
| Willow Bend Health               | Healthcare    | Nina Patel      | 640              | $499,273              |
| Ironwood Heights Law Group       | Legal         | Priya Raman     | 254              | $800,316              |
| Lakeshore Park Family Clinics    | Healthcare    | Priya Raman     | 231              | $967,707              |
| Redwood Crossing Water Authority | Government    | Aisha Grant     | 227              | $801,355              |
| Sable Creek County               | Government    | Jake Sorensen   | 179              | $435,467              |
| Redwood Grove County             | Government    | Nina Patel      | 174              | $404,390              |
| Bluff Heights Medical Center     | Healthcare    | Marcus Webb     | 173              | $557,162              |
| Hollow Crossing Health           | Healthcare    | Marcus Webb     | 168              | $1,023,571            |
| Birch Heights Regional Hospital  | Healthcare    | Elena Ruiz      | 164              | $754,870              |
| Fox Heights Plastics             | Manufacturing | Nina Patel      | 153              | $433,917              |
```

To show the pipeline and its result, run this in the terminal:

```bash
.venv/bin/python demos/leafy-tech/scripts/demo_queries.py --pipeline
```

For a technical room, this follow-up shows Copilot's own query. It is optional, so rehearse it
first:

**Prompt:**

```text
Show me the exact query you ran for that answer.
```

**Expected response:**

```text
An aggregation on the customers collection. Exact syntax varies, but it should have these stages:
1. $unwind the devices array.
2. $match warranty end dates from 2026-11-01 to 2027-01-31.
3. $group by customer and count the devices.
4. $sort by that count, highest first, and $limit 10.
```

## Prompt 4: meaning search

Sources: Teams and Atlas vector search.

**Prompt:**

```text
Nina has a hospital customer who described what their nurses need in their own words. Find out what they said, then match that description to the product descriptions in our catalog by meaning. Show the three closest products with a one-line reason each. Keep it under 80 words.
```

**Expected response:**

```text
1. Fabrikam MedBook 14 Clinical: made for hospital floors; stands up to disinfectant wipes, hot-swappable batteries last through long rounds, drop-tested to four feet, locks onto mobile workstations.
2. Fabrikam MedTab 11: a light bedside charting tablet with a barcode scanner for wristbands and medication labels.
3. Fabrikam CareView 22 All-in-One: a nurses' station computer with an easy-clean glass front.
```

The reasons will be worded differently. The order is what matters: MedBook 14 Clinical (0.765), then
MedTab 11 (0.740), then CareView 22 (0.723). The words "cart", "chemicals" and "12-hour shift" do
not appear in the MedBook's description. That's the point.

The chat already names the MedBook by now. If Copilot answers from the chat with no search, or
searches by keyword and gets it wrong:

```text
Using semantic search on the product descriptions, which product is closest in meaning to what the nurses said?
```

To show the index, the document and the query, run this in the terminal:

```bash
.venv/bin/python demos/leafy-tech/scripts/demo_queries.py --hood
```

## Prompt 5: the quote

Sources: Atlas, Teams and OneDrive. Run it **after** the truck.

**Prompt:**

```text
Nina needs my sign-off on the Willow Bend quote. Show one table with Line, Product, Problem and Source columns. For Source, say Atlas, Teams or OneDrive, and name the document. Then give the draft and corrected totals with margin, the rebate at stake, and who approves it. Keep it short.
```

**Expected response:**

```text
| Line  | Product                              | Problem                                                               | Source |
|-------|--------------------------------------|-----------------------------------------------------------------------|--------|
| All   | Whole quote                          | 14% discount, but the contract fixes 10%                              | OneDrive Willow Bend contract |
| All   | Whole quote                          | Gross margin 14.1%, under the 15% floor                               | OneDrive discount policy; Atlas product cost |
| 2     | Wingtip CartDock G1                  | End of life and doesn't fit the G2 carts. Use CartDock G2             | Atlas catalog; Teams (Omar's post) |
| 3     | Fabrikam 3-Year Onsite Warranty      | Contract requires a 4-year warranty. Use FB-W4                        | OneDrive Willow Bend contract |
| 4     | Leafy Tech Imaging and Asset Tagging | Services were discounted, but services stay at list price             | OneDrive discount policy |
| Quote | No deal registration                 | $27,000 Fabrikam rebate at risk                                       | Atlas quote; OneDrive rebate rules; Teams (Grace's post) |

Draft total: $930,950 at 14.1% margin.
Corrected total: $1,003,500 at 18.3% margin.
Rebate at stake: 4% of $675,000 cost = $27,000, if the deal is registered before the quote goes out.
Approver: the Sales Director, because the quote is over $500,000.
```

Stock is **not** a problem after the truck. If Copilot flags 320 available, the truck did not run.

If the answer skips a source or the table comes back messy, use this longer version:

```text
Nina asked me to sign off the Willow Bend quote before it goes out Friday. Using the quote, our product catalog, the discount policy, the Fabrikam rebate rules, Willow Bend's contract and what the team has said: what's wrong with it? Show one table with Line, Product, Problem and Source columns. Source means quote, catalog, policy, rebate rules, contract or team notes. Then give the draft and corrected quote totals with gross margin, the rebate at stake, and who approves it. Keep it short.
```

## Optional closer

Rehearse it first.

**Prompt:**

```text
Draft my Teams reply to Nina with the corrected quote and what she needs to do before Friday.
```

**Expected response:**

```text
A short Teams message to Nina. Wording varies. It should cover:
- The draft can't be signed: $930,950 at 14.1% is under the 15% margin floor.
- Change the discount to the contract's 10%.
- Swap the CartDock G1 for the CartDock G2.
- Change the warranty to the 4-year FB-W4.
- Put imaging and asset tagging back at list price.
- The corrected total is $1,003,500 at 18.3%.
- File the Fabrikam deal registration now. It takes one business day, and the $27,000 rebate depends on it.
- Send the corrected quote back for sign-off before Friday.
```

---

# Fallbacks

**Copilot says it needs a connection.** Check the model picker first (not Auto). Then check that
Settings, Sources shows the Atlas connection still signed in. Atlas ends the connection after 7 days
of inactivity, or 30 days from the grant. Then put this at the front of the prompt, with your own
project and cluster:

```text
In the Atlas project '<your-project>', cluster <your-cluster>, database leafy_tech,
```

**Teams posts not found.** Copilot reads the channel export in OneDrive and says so. Say "the team's
notes".

**After the demo**, put the stock back:

```bash
.venv/bin/python demos/leafy-tech/scripts/live_insert.py --undo
```
