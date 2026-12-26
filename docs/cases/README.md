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
[captures](../../cases/finland/captures/prh-ytj-0112038-9-2026-12-23.json) with an
[attribution notice](../../cases/finland/captures/NOTICE.md).
The renderer checks its SHA-256 and compares every quoted field with it. The
first response was not kept, so the original case shows "capture NOT HELD".

The October case was amended on 2026-12-23: `decision_claims` were added, and
"English parallel name" was removed as a description of "Nokia Corporation". Its
sources, evidence links and decision are unchanged.

An agent did this review. The gaps are the ones the October case already
listed, so the outcome is `preserved_non_decision`. The review compares the example's research state before and
after; relevance to a person's decision is still not measured.

## Nokia governance register review, 2026-12-26

The [governance register case](../../cases/finland/nokia-prh-governance-register-review-2026-12-26.json)
holds a PRH registered-notices response and quotes the newest board,
managing-director and auditor notices from it. The terms that allow this are
quoted in the [attribution notice](../../cases/finland/captures/NOTICE.md).

The source dates register entries. It does not say who joined or left or what
was decided, and it is not a governance statement or remuneration report. The
research state stays at watch.

## Reading a claim back to its source

Under "Claims and their sources", each interpretive statement in the decision
view names the observations it rests on, with the source link, provenance,
rights, freshness, confidence and uncertainty. A statement without evidence is
shown as "NO SOURCE".

`case.decision_claims` is required. It must trace `rationale`,
`likely_action_implication` and `value_of_information_note` once each, and every
cited evidence ID needs an observation. A review's `prior_case_id` is looked up
beside the case file and in `cases/`; if it is absent, the view says so.

"Verified" means that the stored file matches its SHA-256 and contains the quoted
fields. It does not cover the sentence written about them. An `exact_field`
feature must equal the quoted field that carries its `feature_id`, in an
observation the feature cites; an unknown `feature_id` is rejected. Other
features are shown as not checked. A recheck marked `unchanged` must have the
same observation text as the prior case, and the same quoted values where the
prior case holds them.

Freshness is recalculated for the reading date:

| Recorded status and update frequency | Shown as |
|---|---|
| Recorded `stale`, `unknown` or `not-applicable` | As recorded |
| `daily`, `quarterly`, `annual` | `STALE` after 1, 92 or 366 days |
| `event-driven`, `irregular`, `unknown` | `UNKNOWN` after the day it was checked |
| `one-off` | As recorded |
