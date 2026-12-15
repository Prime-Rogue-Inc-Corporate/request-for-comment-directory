# Adding an entry

## 1. Capture the page first

Archive the page the entry rests on before writing anything. Print-to-PDF or a
WARC is fine; a screenshot is not, because the text has to stay greppable. Save
it to `sources/<slug>/<slug>-<host>-<YYYYMMDD>.<ext>`, then:

```sh
sha256sum sources/<slug>/<file>
(cd sources && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
```

The hash goes in the entry's `source.capture_sha256`. The build verifies it on
every run, so a snapshot that is replaced without updating the entry fails CI.

## 2. Write the entry

`entries/<slug>.md`, front matter validated against `schema/entry.schema.json`.
The slug must equal the filename stem, is lowercase-hyphenated, and never
changes once published — the frontend's URLs hang off it. A body that is
renamed keeps its slug and gets the old name in `aliases`.

Front matter records what the body published. The prose below it is where
reading, inference and practical warnings go, so the structured data stays
quotable on its own.

## 3. Build

```sh
python3 scripts/build_index.py
```

Commit `entries/`, `sources/`, `sources/SHA256SUMS` and the rebuilt
`data/directory.json` together.

## House rules

- **No contact details for private individuals.** Bodies, offices and
  published spokespeople only. If a body publishes a named officer, that is in
  scope; a person's own address or cell is not, whoever they work for.
- **Nothing inferred into the front matter.** If the page does not say whether
  freelancers are accepted, the field is `null`, not a guess. The guess goes in
  the prose, marked as one.
- **`response_tracking` is counts, not grievance.** Requests sent, replies
  received, bounces, median turnaround. Characterising a body's conduct belongs
  in reporting, not in a reference table other people will cite.
- **Re-verify on a cadence.** `last_verified` is the date a human last loaded
  the page, not the date the entry was written. A stale entry with an honest
  date is more useful than a fresh-looking one.

## Template

```yaml
---
slug: example-body
name: Example Body
name_fr: null
acronym: EB
aliases: []
country: CA
jurisdiction: federal        # provincial | territorial | municipal | regional | international | private | other
subdivision: null            # ISO 3166-2, e.g. CA-AB
org_type: agency             # see schema enum
portfolio: null
parent: null
status: active
media_contact:
  email: media@example.gc.ca
  email_alt: []
  phone: null
  phone_after_hours: null
  web_form: null
  mailing_address: null
  social: []
  named_officers: []
hours:
  days: Monday to Friday
  open: "09:00"
  close: "17:00"
  timezone_as_stated: ET
  timezone_iana: America/Toronto
  closed_on: []
  after_hours: null
  note: null
media_only: null
freelancers_accepted: null
credential_required: null
required_in_request: []
languages: [en, fr]
source:
  url: https://example.gc.ca/media
  page_date_modified: null
  captured: 2026-01-01
  capture_file: sources/example-body/example-body-example-gc-ca-20260101.pdf
  capture_sha256: null
  capture_note: null
response_tracking:
  requests_sent: 0
  responses_received: 0
  bounces: 0
  median_response_hours: null
  last_contacted: null
  notes: null
tags: []
see_also: []
last_verified: 2026-01-01
verified_by: Prime Rogue Inc
---

# Example Body

## How the channel works

## Practical notes

## Source
```
