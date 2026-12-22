# Sourcing Funnel Dashboard

A small dashboard and scoring library for turning a large pool of early-stage
company leads into a short, reviewable list.

In the December 2026 run behind this code, public sources produced
**4,666 deduped leads**. The funnel then applied, in order:

1. **Dedupe** across sources by normalised name and URL.
2. **Relevance filter** — a lead needs a real signal for the market and
   category being screened, not just a keyword match.
3. **Structure gate** — a lead needs a person, team, studio or company
   behind it, plus a live product or other evidence. A standalone repo,
   game or post with nobody identifiable behind it stays in the raw pool
   but does not advance. Result on that run: 1,697 pass, 1,516 unknown,
   1,453 fail. Nothing is deleted; failing rows stay searchable.
4. **Two separate scores**, kept apart on purpose:
   - *Novelty / hard-to-find* (out of 15): how novel the idea is, how
     hard the lead was to surface, and how clearly it fits a category.
   - *Traction* (out of 5): users, revenue, community or other proof.
   Keeping them separate means low traction does not bury a novel idea,
   and high traction does not make a well-known company look like a find.
5. **Manual review** of the top 50: team, stage, traction, funding,
   right to win, why now, and the main risk. Funding that cannot be
   verified from public sources is recorded as unverified, never assumed.

## What is in this repo

- `index.html` / `app.js` / `styles.css` — the dashboard. Open
  `index.html` in a browser, no build step. It shows the aggregate
  funnel and lets you play with the scoring weights on synthetic
  example leads.
- `funnel.py` — the dedupe, structure-gate and scoring logic as a
  dependency-free Python module.
- `tests/test_funnel.py` — unit tests for that logic.

## What is not in this repo

No raw lead data, no company lists, no API keys. The example leads in
the dashboard are synthetic and labelled as such; only aggregate counts
from the real run are shown. The scrapers that produced the pool live in
the companion repo
[sourcing-scrapers](https://github.com/ishaanmat2002/sourcing-scrapers).

## Run the tests

```bash
python3 -m unittest discover -s tests
```
