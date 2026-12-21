# FFTT3 — private backup, restore proof and rollback

## Paused-project recovery from the dashboard backup — December 21, 2026

Supabase paused `fftt-bracket-manager-dev`. The dashboard-downloaded `db_cluster-20-12-2026@16-15-25.backup.gz` (305,086 bytes, SHA-256 `259b203d50d42afa6aa2c84cbb3d82dfd37d76a6402b4c3b5971775803247d26`) was restored locally. The project was not resumed and no API token was used.

**Format:** gzip of a `pg_dumpall` plain-SQL cluster dump (server 17.11, `pg_dump` 17.12).

**Restore procedure** ([official guide](https://supabase.com/docs/guides/local-development/restoring-downloaded-backup)): keep the original; work on a copy in a mode-700 folder outside Git; `gunzip`; `supabase init` in a new unlinked folder with its own `project_id` and ports; write `17.11.0.011` to `supabase/.temp/postgres-version`; `supabase db start --from-backup <file>`. The CLI publishes the database port on all interfaces with a default password, so immediately run `docker network disconnect <network> <db container>` and query with `docker exec`. The CLI can report success for a failed restore, so compare the data. Afterwards run `supabase stop --no-backup` and delete the decompressed dump.

**Verified on the restored database**
- All 65 `COPY` blocks (3,098 rows), including all 22 `fftt_private` tables, matched the dump row for row. The only restore log error was one start-up background-worker message.
- All 13 migration records match `supabase/hosted_migration_baseline.json`.
- All 22 private tables have RLS and no direct `anon`/`authenticated` table privileges; no `fftt_*` function is executable by `anon`.
- 13 Auth users and 13 identities with no orphans; 12 users have password hashes. Sign-in itself was not exercised.
- `registration_gate` holds its one proof row. The five stored guard DDL records match their checksums and installed functions; stored DDL was never executed.
- The published FFTT 3 projection (1 event, 46 matches) rebuilds from private tables with no differences (rolled-back transaction) and agrees with the November 23 postmortem counts and finals.
- A v3 export (21 private tables plus 11 referenced identities) was generated from the restored database and is `LOCAL_VERIFIED`, including 44 foreign keys.

**`--dump-reload`.** Reloading a dump re-parses `CHECK` expressions and flattens nested `AND` chains. Three constraints therefore differ textually from the hosted catalog, and the strict comparison fails closed (the first report records that failure). The dump's own text matches the approved baseline. For exports taken from a reloaded database only, use `./tools/ops/fftt-backup --verify-existing <file> --dump-reload`, which applies the same re-parse to the disposable baseline and then compares exactly. Do not use it for hosted exports.

**Blockers removed:** the denied read-only credential and the missing comprehensive logical dump no longer block preservation of the database as of this backup.

**Limitations.** The dump does not contain database role passwords, Edge Function code, project/Auth settings, API or JWT keys, or Cloudflare and Google secrets (the project held no Storage buckets, objects or Vault secrets). It was restored only locally; restoring into a hosted project is unrehearsed and needs separate approval. It is a point-in-time copy: the latest event change is November 22 and the latest Auth activity November 23. It contains password hashes, session refresh tokens, contact data and the registration proof secret, so treat it as more sensitive than a v3 export.

**Encrypted off-device copy — verified (owner-reported).** On December 21, 2026, the owner reported `FFTT ENCRYPTED COPY: LOCAL HASH VERIFIED` and `FFTT INDEPENDENT RECOVERY: VERIFIED (6 files)` after downloading the AES-256 encrypted DMG independently from the Google Drive website and decrypting it. The archive SHA-256 is `e56539a11a55f5bac92ca1c44e0c9464089bd65291af910a563f557434fe9f53`. The recovery receipt and private files remain owner-local; the terminal results were supplied by the owner. These checks do not constitute a hosted restore or a sign-in test.

Owner-entered passphrase procedure:
`./tools/ops/fftt-cloud-copy --backup <verified export> --include <dump.gz> --include <reports>`, then download the `.dmg` from the Google Drive website and run `./tools/ops/fftt-cloud-copy --verify-download <download> --report <archive>.dmg.report.json`.

**Static results archive (assessment only, nothing published).** Feasible from `fftt_public_tournament_v1` alone. Before publishing: remove identifiers and timestamps; decide on names with participant/guardian consent in mind (first name plus last initial is unambiguous here); state that both singles brackets finished and doubles was not played (the stored status is still `active`); and note that some entries were played by substitutes and three 21–0/0–21 entries are not verified scores.

## Post-FFTT3 procedure update — December 13, 2026

The reviewed v3 exporter covers 21 non-secret private tables and referenced Auth identities (22 groups). It adds `player_departures_v1` and `departure_guard_restore_v1`, including Auth identities referenced by the departure ledger. `registration_gate` remains excluded. A v3 export is still an application-data backup, not a complete Supabase recovery backup: Auth password hashes and other Auth records, the registration proof, project configuration, external credentials and Storage objects require separate recovery planning. Historical v1 and v2 exports retain their original verification baselines and do not certify the current release.

Read-only metadata on December 13 confirmed 13 migration records, including `20261111080000` and `20261111081000`. Their history records do not contain SQL statements; source equivalence is therefore supported by the reviewed release sources and exact six-category catalog fingerprint parity, not a byte comparison against stored migration bodies. The disposable v3 baseline adds pinned scorer-round-depth and post-start-departure sources. The latter seeds five guard records; restoration replaces these local seed rows with the original exported rows and checks their data fingerprints, original DDL hashes and installed guarded function hashes. It never executes exported DDL. Both new tables require RLS and deny direct anonymous and authenticated reads. The rollback source can execute stored DDL, so its use remains a separately reviewed operation.

**No new backup is established by this documentation.** Run `./tools/ops/fftt-backup` with the owner-controlled project-scoped `database_read` token and verify the resulting `LOCAL_VERIFIED` receipt. Then use `./tools/ops/fftt-cloud-copy --backup /absolute/private/verified-export.json`, enter the passphrase privately, confirm Drive sync, independently download and decrypt, compare internal checksums and verify the restore receipt. Preserve prior backups. A fresh verified backup and independent encrypted copy are required before a separate pause decision.

A comprehensive logical database backup also needs the official [Supabase CLI backup and restore procedure](https://supabase.com/docs/guides/platform/migrating-within-supabase/backup-restore): separately capture roles, application schema and data, Auth records and migration history, and assess Auth/Storage schema customizations and other managed-schema exclusions. Supabase's default schema dump excludes managed schemas; database dumps can contain password hashes and secrets and must stay in private storage and an independently verified encrypted off-device copy. Preserve project settings, root encryption keys and external credentials through separate owner-controlled procedures where applicable. Verify restoration in an isolated compatible local database before claiming recovery coverage. No hosted restore or credential rotation is authorized here.

## Historical procedure — November 9, 2026 (PRs #81/#82 merged; owner-held current backup and independent off-device recovery verified)

**This November section is historical; follow the post-FFTT3 update above. Do not follow the October 27-era 14-table SQL restore instructions farther down this document.** They are retained as historical provenance only. The hosted project now contains **20 private tables**; `registration_gate` holds a protected proof secret and remains deliberately excluded. The current protected export covers **19 private tables plus limited referenced Auth identities**, giving **20 table groups**. These include the V6 saved-game progress/decision tables and all three showcase-reset tables. It never exports Auth password hashes, Cloudflare/Google credentials or the registration proof secret.

The protected one-command **owner-local** flow is still `./tools/ops/fftt-backup`, using the owner-controlled project-scoped **read-only** Management API credentials and a mode-700 private directory outside Git. It writes a mode-600 **`fftt-hosted-export-v2`** file with the current schema fingerprints. Verification now uses `restore_verify.mjs <private-export.json> --current-preflight`: a disposable post-V6, post-showcase-reset, post-scoring-permissions database, with all 20 group counts and fingerprints, referential integrity, event-scoped APIs, saved games and append-only decisions, and deny-direct-read RLS checked. The protected tool fails closed on unknown/missing private tables, schema drift, failed restore, unverifiable private file, or inability to reach the read-only endpoint; it does **not** fall back to a write-capable SQL session.

Legacy `fftt-hosted-export-v1` backups (15 groups) remain readable by the separate historical `--v6-preflight` or `--rehearse` verification mode, but **cannot certify readiness for the current 20-table hosted release**. `--verify-existing` chooses the appropriate validation mode by the saved format, preserves the original file and first report, and emits a separate verification record. A local-only verified backup is **not** an encrypted off-device backup. For release readiness, produce and verify a second protected encrypted copy and prove a fresh disposable restore; keep all raw data, contacts, baseline fixtures and credentials out of Git, chat, CI and emailed documents.

**Destructive hosted recovery is not authorized by these instructions.** In particular, the outdated `truncate <the 14 tables>` example below **must not be used** against the current 20-table project. Actual hosted restoration requires a separately reviewed, current-schema, exact-project, all-table recovery transaction and explicit owner approval, with current-state backup, downtime plan, credentials, sequence/foreign-key checks and post-restore verification. Do not improvise a 14-table or partial restore or use `db push` / `migration repair` to bypass migration-history safeguards.

**Release checkpoint (updated after Organizer-authorized SQL installation, November 9):** PRs #81 and #82 are merged, and comprehensive, focused and release-risk checks passed. The Organizer completed the original full 20-group protected export, official separate `LOCAL_VERIFIED` disposable restore receipt, AES-256 archive, local mounted-Drive checksum, and independent Drive download/checksum/passphrase/mount/internal-content/receipt verification. The initial `VERIFICATION_FAILED` report remains intact. **This is the protected pre-install recovery baseline; do not overwrite or re-export it merely to duplicate evidence.** On November 9 the Organizer separately approved the exact-target SQL installation on project `copmkalfkkrkzheohwuc`; the single guarded source-pinned transaction completed, recorded migration `20261109170000`, and post-install read-only checks proved all 19 non-secret application table counts, real-event state and results unchanged, with correctly permissioned new RPCs. Details and post-install function fingerprints are in `docs/REHEARSAL_WALKOVER_RELEASE.md` and `supabase/hosted_migration_baseline.json`. **Staff deployment remains unapproved and has not occurred.** The backed-up schema is the pre-install version, as appropriate for the rollback/recovery baseline; it should not be mistaken for a new post-install snapshot.

**Verifier baseline update (November 11, 2026).** `--current-preflight` now builds its disposable baseline from the Nov 8 layers **plus** the three SQL layers installed on hosted since then, in deployment order: the Nov 9 walkover migration (`20261109170000`) and the Nov 10 completed-event rename and pre-play withdrawal eligibility (`20261110090000`). Each source is pinned by git blob id and the layers are applied to disposable databases only. All six exact schema-fingerprint comparisons, row counts, data fingerprints, foreign keys and fail-closed behavior are unchanged; a backup of the older schema, or of any unexpected schema change, still fails with a categories-only message. When a further hosted migration is installed, this baseline must be extended in the same release before a new backup can be certified.

---

## Historical October 27 procedure (superseded for current releases)

**Status:** procedure written and executed on October 27, 2026 against the existing project `fftt-bracket-manager-dev` (read-only) and a disposable local database. Nothing in this procedure writes to the hosted project.

## Why this shape
Supabase Free has no downloadable managed backups, and this Mac has no `pg_dump`/`psql`/Docker (and the hosted database password is not held by the assistant). The backup therefore uses the one door that is already open and owner-controlled: a **read-only query in the Supabase SQL editor**, whose result is saved privately and **proven restorable** by loading it into a throw-away PostgreSQL (PGlite) built from the repository's SQL.

## What a backup contains (and does not)
* The 14 reviewed application-data tables (explicitly **excluding** `fftt_private.registration_gate`, which holds a secret): (`events`, `players`, `matches`, `brackets`, `event_staff`, `platform_organizers`, `score_decisions_v2`, `result_submissions`, `audit_events`, `consolation_reviews`, `doubles_finale`, `registration_links`, `registration_sources`, `deleted_events`), row for row.
* The Auth identities the staff grants refer to: **id, email, created_at, is_anonymous only** (no password hashes, tokens or secrets), so grants stay meaningful after a restore.
* Not included: Cloudflare secrets, Google credentials, the Supabase Auth password hashes, any Google Form answer (registration answers are never stored).
* Contains staff e-mail addresses and, for a real event, **player names and results** → it is private data. **Never commit it, never paste it in chat, never email it.**

## One-command Mac backup (recommended; V6 preparation)

From the repository checkout, run `./tools/ops/fftt-backup`. The script calls only
Supabase's dedicated `/database/query/read-only` endpoint using a project-scoped
`database_read` token. It never links the Supabase CLI, runs hosted SQL writes, or
accepts database passwords. Before the first run, store such a token securely with
`./tools/ops/fftt-backup --setup` (macOS Keychain prompt; never pass a token as a
command-line argument). An existing `SUPABASE_ACCESS_TOKEN` environment value
takes precedence; a private mode-600 `~/.supabase/access-token` is an optional fallback.

The command writes private mode-600 JSON and a non-sensitive report beneath
`~/Documents/FFTT-private/backups` (mode 700), captures the hosted schema
fingerprint, and auto-installs pinned local test dependencies only if needed. It
verifies a disposable pre-V6 real-mode restore and attempts V6 **only on the
clone**, checking original rows, fingerprint integrity, authorization and
publication flags. If schema definitions differ, the restore or API read fails,
it leaves the private backup marked **UNVERIFIED** and blocks release.

For an independently checked second copy, set `FFTT_BACKUP_MIRROR_DIR` to a
private directory on encrypted removable storage or an owner-controlled
encrypted cloud storage mount. Alternatively run `./tools/ops/fftt-backup
--mirror-dir /absolute/path/to/private/mirror`. Without a verified second
copy, the result is `LOCAL_VERIFIED`, not complete release-readiness.
Never upload raw backup JSON to GitHub, chat, email or CI.

This is a logical FFTT app-data backup. It excludes Auth password hashes,
Cloudflare secrets and public projection caches (which must be rebuilt and
re-reviewed in recovery). The Management API's dedicated read-only endpoint
is currently Beta; a permission failure or missing endpoint blocks the
automation rather than falling back to write-capable SQL.

## Explicit secret exclusion and future schema changes

The live schema currently has 15 private tables: 14 application tables
in this JSON export, plus `fftt_private.registration_gate`.
The latter contains a `secret bytea` proof credential and is deliberately
**not exported**. Its key must be protected or re-established using a
separate owner-controlled procedure if the hosted database is ever rebuilt.
The backup tool checks an unprivileged read-only inventory of all private
tables and refuses success if an unfamiliar table appears. This is **not**
a full Supabase Auth, Cloudflare or proof-secret disaster-recovery export.

## Reverify an already saved backup after an offline verifier fix

If the export succeeded but verification failed, **do not export or paste it
again**. After updating the same private Mac worktree to a reviewed verifier
commit, run `./tools/ops/fftt-backup --verify-existing /absolute/private/path.json`.
The command reuses the original file and checks its SHA-256 against the original
private report; it does not query Supabase, require another access token, write to
the hosted database, or modify the source backup. Only after a successful
disposable restore and V6 rehearsal does it write a new independent
`.reverified-<timestamp>.report.json` with `LOCAL_VERIFIED`. The original
failure report is retained. If verification still fails, it emits only a
predefined safe stage and schema category (never player rows or secret values).
A local verified file **still needs a separate encrypted/off-device copy**.

The November 7 verifier initially omitted the already-deployed Bracket Manager
role, event-day delegation, and registration-gate schema additions; an exact
hosted schema comparison therefore failed before restored rows were loaded.
The updated verifier applies these three reviewed SQL files only to the
disposable clone. It never copies or synthesizes the registration proof secret.

## Google Drive for desktop — encrypted private copy

If Google Drive already appears in Finder on macOS, run the separate offline
helper from the reviewed PR #59 checkout:

`./tools/ops/fftt-cloud-copy --backup /absolute/private/verified-export.json`

The helper will first require an existing **LOCAL_VERIFIED** restore report and
confirm its SHA-256 against the original JSON; it will **not query Supabase**.
It detects exactly one Google Drive File Provider account in
`~/Library/CloudStorage` (or the usual legacy Google Drive mount) or refuses
ambiguity. With multiple Drive accounts, use `--drive-root "/Finder/My Drive/path"`.

macOS `hdiutil` creates an **AES-256** encrypted, compressed, read-only `.dmg`
containing only the verified export JSON and its verified report. The helper
requires a private local TTY and prompts without echo for a new strong passphrase
and confirmation. It supplies the same secret via standard input to both the
create and integrity-verify commands, then clears the buffer. No secret enters
arguments, environment, GitHub or chat, and no GUI dialog is assumed. Headless
sessions without a TTY fail safely. Store that passphrase in your password manager,
independent of Google Drive; without it recovery is impossible.

Only after `hdiutil isencrypted` and `hdiutil verify` pass does the tool
copy the **encrypted `.dmg` only** into Drive's `FFTT Private Backups`
folder and read both local hashes back. The original JSON and original
verification proof stay untouched in their private folder.

`FFTT ENCRYPTED COPY: LOCAL HASH VERIFIED` certifies the encrypted file
was copied intact into the **local** Google Drive mount. It explicitly
prints **`CLOUD SYNC: UNCONFIRMED`** because Drive for desktop can take
additional time to upload. Confirm the actual `.dmg` appears in the
Google Drive website and Google Drive for desktop reports synchronization
completed. Keep multiple dated encrypted copies. Never move the raw JSON,
password or unencrypted `.zip` into Google Drive.

Apple documents the `hdiutil -encryption AES-256 -stdinpass` options; its
image integrity check does not by itself demonstrate that the owner remembers
the passphrase. After cloud sync, perform an owner-controlled recovery test
by opening a **copy** of the encrypted `.dmg` and comparing the contained
JSON's SHA-256 against the original report.

## Legacy manual backup (fallback)
1. Open the SQL editor of `fftt-bracket-manager-dev`, paste the contents of `tools/ops/hosted_export.sql`, **Run**. (Read-only; it changes nothing.)
2. Copy the result into one JSON document (`format: "fftt-hosted-export-v1"`, `tables: {name: {count, fingerprint, rows}}`) and save it as a **mode-600 file in a private folder outside any Git repository**, e.g. `~/Documents/FFTT-private/backups/hosted-export-<purpose>-<UTC-timestamp>.json` (folder mode 700). Record its `shasum -a 256`.
3. Keep at least: one pre-migration copy, one taken right before the Nov 22 doors open, and one after the final result is entered. Copy the newest one to a second private place (an encrypted USB drive or the owner's private cloud storage) — a laptop-only backup is not a backup.

## Prove the backup (always, before relying on it)
```
cd tests/e2e && npm ci && cd ../..
node tools/ops/restore_verify.mjs ~/Documents/FFTT-private/backups/<file>.json --rehearse
```
It restores into a fresh disposable database and checks: every table's **row count and md5 fingerprint equal the values recorded at export time**; every foreign key is satisfied; the application's own organizer snapshot and private export work for each restored event; nothing becomes public by itself; then (`--rehearse`) the in-place upgrade preserves every table, event mode becomes immutable, the **rollback returns the schema fingerprint to the pre-upgrade value**, the upgrade can be re-applied, and the rollback **refuses** once a real event exists. A tampered or truncated file fails.

**Result on October 27, 2026 (real hosted data, taken 19:11 UTC, 73,118 bytes):** all 15 table counts and fingerprints equal (4 events, 18 players, 25 matches, 5 brackets, 20 score decisions, 18 result submissions, 13 staff grants, 1 platform organizer, 52 audit events, 8 consolation reviews, 1 doubles finale, 6 auth identities; 0 saved registration sources, 0 registration links, 0 deleted events), all 35 foreign keys satisfied, the organizer snapshot/export worked for all four events, `ALL CHECKS PASSED`. The same tool is exercised in CI on a fictional tournament (`tests/e2e/ops_restore_rehearsal.test.mjs`, including a tampered-file failure case).

## Schema equality check (done before any migration)
`tools/ops/schema_fingerprint.sql` reads only catalogs. Run it on the hosted project and compare with `node tools/ops/local_schema_fingerprint.mjs` (database built from the repo). On October 27 all six fingerprints were **identical** (148 columns, 88 constraints, 93 functions including every body hash and API grant, 14 RLS tables, 4 triggers, 2 views), i.e. the hosted schema is exactly what the migration was tested against.

## Restoring into the hosted project (disaster recovery)
Restoring means loading the JSON back into the same 14 tables. Because the hosted schema is reproducible from the repo, the safest order is:
1. **Stop writes:** set the Staff Function env `REGISTRATION_GOOGLE_MODE=diagnostic`, tell scorekeepers to use paper (see the event-day guide). Do not drop anything yet.
2. Locally (no new Supabase project, nothing paid), run `restore_verify.mjs` on the chosen backup to confirm it is good.
3. If tables must be reloaded in the hosted project, do it in **one transaction** from the SQL editor: `begin; set local session_replication_role = replica; truncate <the 14 tables> restart identity cascade; insert into fftt_private.<table> select * from jsonb_populate_recordset(null::fftt_private.<table>, '<rows json>'::jsonb); … commit;` then run `tools/ops/schema_fingerprint.sql` and the export query again; every fingerprint must equal the backup's. The load mechanics (replica role, `jsonb_populate_recordset`, parent-before-child order) are exercised by `restore_verify.mjs`; the hosted truncate-and-reload itself has **not** been rehearsed on the hosted project (there is no second project to rehearse on). This is a deliberate, destructive step: **ask the organizer first** and take a fresh backup of the current (damaged) state beforehand.
4. Re-check Staff sign-in for the organizer and both scorekeepers; reopen the event; resume with a fresh backup.

## Rolling back the in-place migration
`python3 tools/release/build_single_project_upgrade.py --rollback-out <new file>` generates `ROLLBACK` SQL pinned to the same reviewed sources. It restores the 12 original function bodies, the original `events_synthetic_only_check`, and removes the mode-immutability trigger. It **refuses to run (and changes nothing)** if any real (non-synthetic) event exists, because deleting real tournament data is never implicit.
* **Before any real event exists** (right after the migration, before the organizer creates FFTT3): run the rollback SQL in the SQL editor; then run `schema_fingerprint.sql` — it must equal the pre-migration fingerprint (tested locally on a restored copy of the real data: all six kinds identical, all data fingerprints unchanged).
* **After the real event exists:** do **not** roll the schema back. Roll **forward**: fix the issue, or restore from a private backup per above. The old Staff bundle cannot read V4/V5 snapshots, so a Cloudflare rollback alone is not a data rollback.
* The Cloudflare deployments are rolled back separately (see the cutover runbook references).
