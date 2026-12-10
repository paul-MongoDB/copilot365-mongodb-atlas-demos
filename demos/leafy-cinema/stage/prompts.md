# Leafy Cinema: stage prompts

Paste these prompts on stage. Don't type them. They name no project, cluster or database, because a
real user wouldn't. Prompt 5 names Atlas on purpose, for the Source column.

Each prompt has an **Expected response** block. Copy it next to Copilot's answer to compare them.
Copilot words things its own way and may merge, split or reorder items. Check the facts, not the
wording.

## Before you start

1. In Copilot's model picker, choose a named model, not Auto. Auto did not call the connector in
   our tests. We rehearsed this demo on "6.1 sol". Rehearse with the model you will present on.
2. Open **one** new chat and run every prompt in it. Rehearse every prompt before presenting.
3. Check the Atlas side from the project root:

   ```bash
   .venv/bin/python demos/leafy-cinema/scripts/demo_queries.py --check
   ```

4. Make sure the film from your last rehearsal is gone:

   ```bash
   .venv/bin/python demos/leafy-cinema/scripts/live_insert.py --undo
   ```

---

# Full run: 10 minutes

## Prompt 1a: before the live insert

Sources: Atlas, simple lookup.

**Prompt:**

```text
What are the three most recently updated films in our movie catalog? Show title, year and last updated.
```

**Expected response:**

```text
| Title                  | Year | Last updated       |
|------------------------|------|--------------------|
| Drinking Buddies       | 2013 | Sept 17, 2015      |
| Va Savoir (Who Knows?) | 2001 | Sept 17, 2015      |
| A Town Like Alice      | 1956 | Sept 17, 2015      |
```

Say: "Nothing new in years. Now watch." Then, in a terminal at the project root, and wait for
`vector search sees it`:

```bash
.venv/bin/python demos/leafy-cinema/scripts/live_insert.py
```

## Prompt 1b: after the live insert

Same chat.

**Prompt:**

```text
Check again. What are the three most recently updated films in our movie catalog?
```

**Expected response:**

```text
| Title                               | Year | Last updated       |
|-------------------------------------|------|--------------------|
| The Projectionist of Marigold Falls | 2015 | Today              |
| Drinking Buddies                    | 2013 | Sept 17, 2015      |
| Va Savoir (Who Knows?)              | 2001 | Sept 17, 2015      |
```

If Copilot repeats the old list:

```text
Query the catalog again right now.
```

If it still misses the new film:

```text
Show me the film "The Projectionist of Marigold Falls".
```

Optional follow-up, if there is time:

**Prompt:**

```text
Would it qualify for our Hidden Gems series?
```

**Expected response:**

```text
Yes. The Projectionist of Marigold Falls (2015) has a 98% critic score from 62 critic reviews and 3,100 IMDb votes, so it meets the hidden gem test (95% or higher from at least 40 reviews, under 50,000 votes). It runs 92 minutes, under the 125-minute limit, and is rated PG. Its license fee would be $1,000 (released 2010 or later).
```

## Prompt 2: hidden gems

Sources: Atlas, filter and sort.

**Prompt:**

```text
Which movies do critics love that hardly anyone has seen? I mean a critic score of 95% or higher from at least 40 critic reviews, and under 15,000 IMDb votes. Movies only, no TV series. Show the 10 with the most critic reviews: title, year, runtime, rating, critic score, critic reviews and votes.
```

**Expected response:**

```text
| Title                   | Year | Runtime | Rating | Critic score | Critic reviews | Votes  |
|-------------------------|------|---------|--------|--------------|----------------|--------|
| 13 Hours in a Warehouse | 2008 | 92 min  | R      | 98%          | 267            | 734    |
| Life Itself             | 2014 | 120 min | R      | 97%          | 186            | 8,805  |
| Mr. Turner              | 2014 | 144 min | R      | 98%          | 175            | 13,682 |
| Amy                     | 2015 | 128 min | R      | 97%          | 152            | 6,609  |
| Murderball              | 2005 | 88 min  | R      | 98%          | 138            | 8,731  |
| Spellbound              | 2002 | 97 min  | G      | 98%          | 137            | 10,786 |
| Shaun the Sheep Movie   | 2015 | 85 min  | PG     | 99%          | 134            | 13,623 |
| Project Nim             | 2011 | 93 min  | PG-13  | 98%          | 132            | 6,962  |
| Winged Migration        | 2001 | 89 min  | G      | 96%          | 132            | 10,027 |
| Gloria                  | 2013 | 110 min | R      | 99%          | 123            | 5,430  |
```

112 films qualify after the insert (111 before). Copilot usually doesn't state the total, so don't
quote one.

## Prompt 3: critics vs audiences

Sources: Atlas aggregation pipeline. Keep this one: it is the aggregation example.

**Prompt:**

```text
Which movies did critics love but audiences didn't? Among movies with at least 40 critic reviews and at least 10,000 audience ratings, show the five with the biggest gap between the critic score and the audience score: title, year, critic score and audience score. Then one sentence on what you notice.
```

**Expected response:**

```text
| Title           | Year | Critic score | Audience score |
|-----------------|------|--------------|----------------|
| Spy Kids        | 2001 | 93%          | 45%            |
| Night Moves     | 2013 | 86%          | 41%            |
| Antz            | 1998 | 95%          | 51%            |
| Mr. Turner      | 2014 | 98%          | 56%            |
| Stuart Little 2 | 2002 | 81%          | 41%            |

Fifth place is a tie at 40 points: Nurse Betty (2000), critics 84%, audiences 44%, is equally right.
What stands out: several are family or animated films, which critics rated far higher than audiences did.
```

The closing sentence varies. Any fair observation is fine.

For a technical room, follow with this. It is optional, so rehearse it first:

```text
Show me the exact query you ran for that answer.
```

## Prompt 4: the half-remembered movie

Sources: Teams and Atlas vector search.

**Prompt:**

```text
Dana at the box office has a customer who can't remember the name of a movie. Find out how the customer described it, then tell me which movie it is by matching that description to the plots in our movie catalog. Keep it under 60 words.
```

**Expected response:**

```text
It's Wings of Desire (1987). The customer described angels who watch over a city and hear people's thoughts, one of whom wants to become human after falling in love with a trapeze artist. That matches the plot of Wings of Desire.
```

Behind the scenes: vector search on `fullplot` scores Wings of Desire 0.827. The runner-up, Faraway,
So Close! (1993), scores 0.780.

If Copilot searches by keyword and gets it wrong:

```text
Using semantic search on the plots, which movie is closest in meaning to the customer's description?
```

## Prompt 5: check the lineup

Sources: Atlas, Teams and OneDrive.

**Prompt:**

```text
Helen needs me to check her draft Hidden Gems lineup. Show one table with Film, Fee, Problem and Source columns. For Source, say Atlas, Teams or OneDrive, and name the document. Then give the total against the budget and three swaps that fix every problem and stay within budget. Keep it short.
```

**Expected response:**

```text
| Film                   | Fee    | Problem                                                    | Source |
|------------------------|--------|------------------------------------------------------------|--------|
| Song of the Sea (2014) | $1,000 | None                                                       | Atlas; OneDrive rate card |
| '71 (2014)             | $1,000 | One of three R-rated films (max two)                       | Atlas; OneDrive guidelines |
| Murderball (2005)      | $850   | One of three R-rated films                                 | Atlas; OneDrive guidelines |
| Leviathan (2014)       | $1,000 | 140 min, over the 125-minute limit; third R-rated film     | Atlas; Teams (Walt's post); OneDrive guidelines |
| The Fog of War (2003)  | $850   | Played last year, even though Sam asked to bring it back   | OneDrive past series lineups; Teams (Sam's post) |
| Wings of Desire (1987) | $650   | 128 min, over the 125-minute limit                         | Atlas; Teams (Walt's post) |

Total: $5,350 against the $4,800 budget (Helen's post), over by $550.

Swaps: replace Leviathan, The Fog of War and Wings of Desire with three films that are not rated R, run 125 minutes or less, did not play last year, and keep at least two non-English films. One valid set: The Adventures of Robin Hood (1938), The Rules of the Game (1939) and Belle de Jour (1967), $500 each. New total: $4,350.
```

Copilot may pick other swaps. Check them against the rules, not against this list: under $4,800,
at most two R-rated films, nothing over 125 minutes, nothing from last year, at least two
non-English films.

If the answer skips a source or the table comes back messy, use this longer version:

```text
Helen asked me to check her draft Hidden Gems lineup before she signs the contracts. Using our movie catalog, the series guidelines, the license rate card, last year's lineups and what the team has said: what breaks the rules, and what does it cost against the budget? Show one table with Film, Year, Minutes, Rating, License fee and Problem columns. Name where each rule comes from: catalog, guidelines, rate card, last year's lineups or team notes. Then give the total against the budget and three swaps that fix every problem. Keep it short.
```

Or name the missing source, in the same chat:

```text
Also check last year's lineups.
```

```text
Also check what Walt said about show length.
```

## Optional closer

Only if the clock shows under 8:30.

**Prompt:**

```text
Draft my Teams reply to Helen with the fixed lineup and the new total.
```

**Expected response:**

```text
A short Teams message to Helen. Wording varies. It should cover:
- The problems found: two films over the 125-minute limit, three R-rated films, The Fog of War played last year, and $550 over budget.
- The fixed lineup: Song of the Sea, '71, Murderball and the three swaps from Prompt 5.
- The new total under the $4,800 budget ($4,350 with the example swaps).
```

---

# Q&A prompts

Use these only if someone asks "can it do X?". They are optional, so rehearse them first.

## Analytics across films

Sources: Atlas aggregation pipeline.

**Prompt:**

```text
Which directors with at least six films since 1980 have the highest average IMDb rating? Show the top three with film count and average.
```

**Expected response:**

```text
| Director          | Films | Average IMDb rating |
|-------------------|-------|---------------------|
| Christopher Nolan | 9     | 8.34                |
| Hayao Miyazaki    | 16    | 8.07                |
| Majid Majidi      | 8     | 8.03                |
```

## Location search

Sources: Atlas geospatial query on the theaters collection.

**Prompt:**

```text
Which movie theaters are closest to downtown Minneapolis? Show the three nearest and how far each is in miles.
```

**Expected response:**

```text
1. A theater in Minneapolis, about 0.4 miles away
2. A theater in Minneapolis, about 0.7 miles away
3. A theater in Roseville, about 5.2 miles away
```

Copilot may also give theater IDs and street addresses. The cities and distances are what to check.

## Counting

Sources: Atlas.

**Prompt:**

```text
Which five states have the most movie theaters in our theater list?
```

**Expected response:**

```text
| State | Theaters |
|-------|----------|
| CA    | 169      |
| TX    | 160      |
| FL    | 111      |
| NY    | 81       |
| IL    | 70       |
```

---

# Fallbacks

**Copilot says it needs a connection, or picks the wrong Atlas project.** Check the model picker
first (not Auto). Then put this at the front of the prompt, with your own project and cluster:

```text
In the Atlas project '<your-project>', cluster <your-cluster>, database sample_mflix,
```

**Teams posts not found.** Upload `fallback/Hidden Gems channel export.docx` to the **Leafy Cinema
Demo** folder in OneDrive. The prompts find it unchanged, and Copilot says it used the channel
export. Say "the team's notes".

**After the demo**, remove the live film:

```bash
.venv/bin/python demos/leafy-cinema/scripts/live_insert.py --undo
```
