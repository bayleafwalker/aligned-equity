# Bounded Finland-first research cases

These cases exercise the source-ledger, evidence, feature and decision-output
contracts on a deliberately narrow Finnish issuer question. They are manually
researched examples, not live feeds, personalized recommendations, accepted
investment decisions, or evidence of realized decision impact.

## Nokia issuer identity and source-adequacy sample

The [case bundle](../../cases/finland/nokia-prh-issuer-record-2026-10-17.json)
records a manually retrieved PRH YTJ Open Data API response, its SHA-256, a
normalized Nokia entity, registered main-business-line feature, evidence links,
the CC BY 4.0 reuse posture, comparability caveats and an explicit
insufficient-evidence research disposition. It contains selected registry
fields, attributes PRH and includes no PRH logo. Linked company documents have
not been copied or treated as licensed sources.

Render the case view from the repository root after installing the project:

```sh
uv run --project . python -m apps.research_case \
  cases/finland/nokia-prh-issuer-record-2026-10-17.json
```

Add `--as-of YYYY-MM-DD` to judge source freshness at a date other than today.

The renderer validates identity, source, evidence, feature and decision
contracts before producing Markdown. The bundle and validator work offline;
they do not fetch source documents at runtime. The source URLs and SHA-256
digests identify the documents manually reviewed when the bundle was prepared.

The sample's watch state is only an example research disposition for the
bounded question. It is not a user portfolio state. The registry classification
does not establish Nokia's consolidated business mix. No investor action,
change in decision, or later outcome was supplied, so the sample makes no
decision-impact claim.

## Nokia follow-up review, 2026-12-23

The [review case](../../cases/finland/nokia-prh-issuer-review-2026-12-23.json)
asks the same question of a newer PRH response. PRH's CC BY 4.0 terms allow
reproduction, so the unmodified response is held in
[captures](../../cases/finland/captures/prh-ytj-0112038-9-2026-12-23.json).
The renderer checks its SHA-256 and compares every quoted field with it. The
first response was not kept, so the original case shows "capture NOT HELD".

An agent did this review. It compares the example's research state before and
after; relevance to a person's decision is still not measured.

## Reading a claim back to its source

Under "Claims and their sources", each interpretive statement in the decision
view names the observations it rests on, with the source link, provenance,
rights, freshness, confidence and uncertainty. A statement without evidence is
shown as "NO SOURCE". Freshness is recalculated for the reading date:

| Recorded status and update frequency | Shown as |
|---|---|
| Recorded `stale`, `unknown` or `not-applicable` | As recorded |
| `daily`, `quarterly`, `annual` | `STALE` after 1, 92 or 366 days |
| `event-driven`, `irregular`, `unknown` | `UNKNOWN` after the day it was checked |
| `one-off` | As recorded |
