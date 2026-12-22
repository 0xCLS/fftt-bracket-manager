# Static results archive

Build the complete index from all curated events in one invocation:

```sh
python3 tools/results-archive/build.py /private/path/event1.json /private/path/site /private/path/event2.json
```

The index is sorted newest first and each event gets `/results/<slug>/`. Build into a **fresh, private output directory** each time: the builder does not delete old files, so an omitted event in an existing output could remain directly accessible. The build copies the versioned homepage stylesheet, emblem and hero asset into the output; serve it as a static site. By default the archive links to the live FFTT homepage. For a loopback preview only, set `FFTT_ARCHIVE_HOME_URL=/home/` and provide a local homepage copy at that path. Pages have no scripts or database requests. The output links to the existing spectator route.

Curate input outside this repository. The event fields are `slug`, `title`, `date`, `summary`, `venue`, `statistics`, `highlights`, `brackets`, `doubles` and `substituted_places` (registered-place names). `statistics` is a list of objects with string `value` and `label` fields; verify each statistic against the source. Each bracket has `name` and `rounds`, each round has `name` and `matches`; each match has `players` (in score order), `winner`, `score`, `kind` and `note`. Kinds are `played`, `bye`, `concession`, `administrative` and `score-unavailable`. Only a `played` result may carry a score. Substituted places are annotated wherever they appear, without assigning the substitute to any particular round. Validate editorial claims and classifications against evidence; do not infer physical play or points from administrative records.

Only include intended public names, scores and editorial text; never copy backups, identifiers, contacts or credentials. Source evidence and consent belong in a private review record, not the output. The builder enforces structural checks but does not establish consent, data accuracy, or suitability for publication.

Output includes `noindex,nofollow`. Before releasing any event, obtain participant/guardian consent and owner release approval; review all event data, privacy, accessibility and indexing policy; and deploy a clean static output using the existing spectator hosting procedure. Never deploy private source or backup files.

## FFTT3 production release preparation

The owner approved full-name publication and production release. The curated FFTT3 input remains owner-local. The release candidate must retain the live Spectator/TV export at commit `c6137153b5edad3de6a01fa1d975dcea00d85421`: build and verify its manifest against live, then overlay only the reviewed Spectator navigation and the generated `/results/` tree. Use a clean isolated upload directory, no Functions, and check every preserved asset against the captured live manifest. Build the homepage separately from an exact approved commit using `public-site/` only. Confirm current production IDs immediately before deployment and retain them as rollback references. Do not modify Staff, Supabase, DNS, or project configuration.

The existing Spectator project uses `X-Robots-Tag: noindex, nofollow` globally, and generated archive pages also include `noindex,nofollow`. This release preserves that policy; publication here means the URLs are publicly reachable, not search-indexed. A later indexing change requires an independently reviewed headers and metadata change.
