# request-for-comment-directory

Public request-for-comment directory for journalists — maintained by
[Prime Rogue Inc](https://primerogueinc.com).

Where to send a request for comment, what the body says it wants in one, when
anybody is actually reading the inbox, and a dated, hashed snapshot of the page
that said so. One entry per body, machine-readable, built to drive a wiki-style
frontend without a CMS.

## Layout

```
entries/<slug>.md          one body per file: YAML front matter + wiki prose
schema/entry.schema.json   the contract the front matter must satisfy
sources/<slug>/            archived snapshot of the page each entry rests on
sources/SHA256SUMS         checksums for every file under sources/
data/directory.json        generated: every entry, for the frontend to fetch
scripts/build_index.py     validates entries, verifies hashes, builds the index
docs/adding-an-entry.md    the template and the house rules
```

`entries/` is the source of truth. `data/directory.json` is a build artifact
and is committed so a static frontend can fetch one file and be done. The build
is deterministic — no build timestamp is baked in — so CI can rebuild and diff
it to catch an index committed stale. Freshness comes from each entry's
`last_verified` and from git.

## Build

```sh
pip install pyyaml jsonschema
python3 scripts/build_index.py          # validate + rebuild data/directory.json
python3 scripts/build_index.py --check  # validate only (what CI runs)
```

The build fails on a schema violation, a slug that disagrees with its filename,
a duplicate slug, a `see_also` pointing nowhere, a missing snapshot, or a
snapshot whose bytes no longer match the SHA-256 recorded in the entry.

## Frontend

Not built yet. `data/directory.json` is shaped for one: every entry carries its
front matter, its body markdown, and its path, plus a tag index at the top
level. A static site can render `entries/<slug>` pages, facet on
`jurisdiction` / `org_type` / `tags`, and link each page to its archived
snapshot.

## What an entry claims

Only what the body itself published. Hours, required fields and restrictions
are recorded as the page states them; where our reading of a stated term differs from its
literal meaning (a page that says EST rather than ET, say), both go in the
notes. Every entry carries the URL, the page's own date modified, our capture
date, and the hash of the capture.

Contact history — requests sent, replies received, bounces, turnaround — is
**not** in this repo. It lives in the private sibling
`request-for-comment-directory-tracking`, joined on the same slug, so a body
cannot read off how often it has been asked or whether it answered. The schema
here rejects a `response_tracking` block outright.

## Coverage

| | |
|---|---|
| Entries | 1 |
| Jurisdictions | CA federal |

## Licence

Code and entry text: MIT (see `LICENSE`). Archived snapshots under `sources/`
are reproductions of third-party material, held for verification, and are not
covered by that licence.
