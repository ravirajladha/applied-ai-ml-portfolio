# Data & Model Versioning: coverage spec

**Ladder:** L5 · Shipping It › Production ML   ·   **Prerequisites:** basic Git (commit, clone, diff), ml-basics (train / test), pandas basics (DataFrame, dtype), ops-tracking (what a run is)
**Why it matters for AI/ML:** A model is made of three things: code, data and configuration. Git looks after the code. If the data and the model files are not versioned too, nobody can say which data trained the model in production, repeat an old result, roll back safely, or honour a request to delete someone's data.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-not-git` | Why Git alone does not version data | Git diffs text by line; binary files; big files bloat a repo | what `git diff` can say about a binary; what stays in Git and what moves out | deleting a big file does not shrink history; compressed formats defeat deltas | one big archive vs many files (dedup granularity); the cost of rewriting history vs preventing the commit |
| 2 | `hashes-pointers` | Content hashes and pointer files | what a hash is; same bytes -> same hash; a pointer file is a small text stand-in | content-addressed store and deduplication; one changed character changes the whole hash; what the pointer holds; a pointer pushed without its data | integrity check on download (in-place edits break the address); hashing a directory through a manifest | a hash is about bytes, not meaning (non-deterministic writers); skipping re-hashing by size and modification time, and its risk |
| 3 | `snapshots` | Dataset snapshots and immutability | a snapshot is a frozen, named version; overwriting a file is not versioning; immutable | reference vs copy; append-only data and "as of" reads; a manifest of files; training from a live table | snapshots share unchanged files (no full copies); stable train/test split across snapshots; a fix is a new version | snapshotting a live database (one consistent point in time); late-arriving rows (the stored result, not the query, is the version) |
| 4 | `lineage` | Lineage: which data, code and config made a model | lineage = the recipe record of a model; reading a lineage record | the code commit alone is not enough; impact analysis downstream; comparing two lineage records | a run fingerprint with a canonical config (key order); uncommitted code; identical lineage is not bit-identical weights | lineage gaps: data read from a mutable table, a manual step with no record |
| 5 | `registry` | The model registry: versions, aliases and promotion | a registry is a catalogue of named models with numbered versions; registering is not deploying; alias | promotion moves the alias, not the file; loading by alias vs by fixed version; registry vs a folder of files | running services resolve an alias at load time; rollback moves the alias, it does not delete | promotion across environments (same artifact, not a retrain); the input signature as a promotion check |
| 6 | `model-cards` | Model cards and metadata | what a model card is; limitations and out-of-scope use | the model signature (input names and types, checked on numeric columns); a metric needs its evaluation set | per-slice metrics hide behind an average; comparing metrics across different eval sets; a card generated from the run stays true | slice sizes behind a slice metric; a threshold-dependent metric needs its threshold |
| 7 | `schema-evolution` | Schema evolution and compatibility | a schema = column names, types and meaning; checking missing and extra columns; `dtypes`; adding is safer than renaming | KeyError on a renamed column; a rename looks like remove + add | old + new rows together (nulls, int -> float); retyping (text vs int keys); backward vs forward compatibility (the stem states the definition); same schema, new meaning (units) | expand-then-contract migration; silent defaults vs failing loudly |
| 8 | `retention` | Retention, audit and deletion requests | why not keep everything; retention period; expiring by age; deleting from the live table does not clean snapshots | shared blobs and garbage collection; the audit log | finding every snapshot and model that holds a person's data; models can memorise; backups | immutability vs erasure (rewrite and re-version, or delete a per-user key); tamper-evident logs; what to keep for a regulated model |

## Must-know facts
- Git stores every version of every file in its history. It handles text well because text changes line by line; a retrained model or a changed compressed file shares almost no bytes with its old version, so it is stored as close to a whole new copy.
- For a binary file `git diff` can only say that the file differs, so review and merge are not possible.
- Deleting a large file in a later commit does not shrink the repository: the old commit still holds it, and every full clone still downloads it.
- A hash function turns any bytes into a short fixed-length fingerprint. Same bytes give the same hash; a one-character change gives a completely different hash.
- A content-addressed store saves each file under its own hash, so identical files are stored once and a stored file can be checked against its name.
- The pointer-file idea: Git tracks a tiny text file holding the hash, size and path of the data; the data itself sits in cheap storage (a bucket, a shared disk). `git checkout` picks the pointer, a data pull fetches the matching bytes.
- A hash describes bytes, not meaning: the same rows in another order, or written by another library version, hash differently.
- A snapshot is an immutable, named version of a dataset. Training reads a snapshot ID, never "the current table" or "latest".
- Snapshots do not need full copies: unchanged files are shared between versions, and only new or changed files take new space.
- Lineage is the record of what made what: data version + code commit + config + environment (and seed) -> model version. It answers "what trained this model?" and "which models used this bad data?".
- A Git commit alone does not identify a model: the data and the config can change with the code unchanged, and uncommitted edits are invisible.
- A model registry is a catalogue: a model name, numbered versions whose files never change, metadata, and movable names such as `champion` (called aliases here; some registries call them stages or tags).
- Registering a version does not deploy it. Promotion moves an alias; rollback moves it back. The model file never changes.
- A serving process that resolved an alias at start-up keeps the old version until it reloads.
- Promote the same artifact through staging to production; do not retrain per environment.
- A model card states intended use, out-of-scope use, training data, evaluation data and metrics (overall and per slice), limitations and owner.
- A metric is only comparable with another measured on the same evaluation set and the same threshold.
- A schema is the column names, types and meaning. Adding an optional column is usually safe; removing, renaming or retyping a column breaks readers.
- In the usual schema-registry wording, backward compatible means a reader using the new schema can read old data, and forward compatible means a reader using the old schema can read new data. Some teams use the words the other way round, so a question must state the definition it uses.
- A change of meaning (rupees to paise) with the same name and type passes every schema check, so it needs a new schema version and a note.
- Safe renames go expand-then-contract: add the new column, write both, move readers, then drop the old one.
- Retention is how long data is kept. Deleting a version frees only the files no other kept version still references.
- Acting on a deletion request means finding every copy first: live tables, snapshots, caches, backups, and possibly models trained on the data. Lineage is what makes that search possible. Questions teach this engineering idea and do not say what any law requires.
- An audit log records who did what to which version and when; it is append-only.

## Common traps (each one must have at least one question)
- "Git cannot store binary files" -> it can; it just cannot diff or merge them, and they bloat the history.
- "I deleted the big file, so the repo is small again" -> the history still holds it.
- Zipping a dataset before committing it to save space -> a small data change now changes most of the compressed bytes, so nothing is shared between versions.
- Versioning a dataset as one huge archive in a content-addressed store -> any change is a whole new copy; version the directory of files.
- Committing the pointer file but never pushing the data -> teammates check out a pointer to bytes that exist only on your laptop.
- Editing a file inside the cache in place -> the name (hash) no longer matches the content.
- "Same data, so same hash" -> row order, float formatting or a writer version changes the bytes.
- Overwriting `train.csv` nightly and calling it a version -> the old data is gone; nothing can be repeated.
- A "snapshot" that is only a reference to the live table -> it changes when the table does.
- Training from `latest` -> two runs of the same code read different data.
- Re-splitting train/test at random for every snapshot -> old test rows leak into training.
- "The Git commit reproduces the model" -> not without the data version, the config and the environment.
- Hashing a config without a canonical form -> the same settings in another key order look like a new run.
- "Registered means deployed" -> a registry is a catalogue; promotion is a separate, deliberate step.
- Moving the alias and assuming every server switched -> servers that already loaded the model keep it until they reload.
- Retraining the model separately for staging and for production -> what you tested is not what you shipped.
- Comparing a new model's score with an old score from a different test set -> the comparison means nothing.
- A model card with one overall accuracy -> a weak slice hides behind the average.
- A model card written by hand once -> it goes stale after the next retrain.
- Renaming a column in place -> every old reader fails with a missing-column error (or worse, fills a default silently).
- Mixing old and new rows after adding a column -> nulls appear and an integer column turns into float.
- A key column changing from text to integer -> joins and lookups stop matching, with no error.
- Trusting a schema check after a unit change -> names and types match, values are 100x off.
- "Deleted from the database" as the answer to a deletion request -> snapshots, backups and trained models still hold the data.
- Deleting an old version's files without checking references -> a newer version that shared those files is now broken.
- "Our snapshots are immutable, so we cannot delete a person's data" -> immutable means never edited, not never retired; write a cleaned version and retire the old one.

## Interview angle
- **"Why not just put the dataset in Git?"** Git keeps every version of every file for ever and ships the whole history to every clone. Text deltas are small; binary and compressed files are not, and they cannot be diffed or merged. So keep the data in object storage under its content hash and commit a small pointer file. Git then versions the pointer, and one commit pins code and data together.
- **"How do you make a training run reproducible?"** Record the whole recipe: an immutable dataset snapshot ID or hash, the Git commit (with a clean working tree), the full config, the environment (pinned packages or an image digest) and the seed. Store that record with the model version. Reproducible then means "the same inputs give a model with the same metrics within tolerance"; bit-identical weights need more (deterministic ops, same hardware).
- **"What is a model registry and why not a folder in a bucket?"** A registry adds what a folder lacks: immutable numbered versions under one name, metadata and lineage per version, a movable alias that says which version is live, access control over who may move it, and a history of every move. Deploys and rollbacks become "move the alias" and are auditable.
- **"An upstream team wants to rename a column. How do you do it safely?"** Expand then contract: add the new column next to the old, write both, move every reader (training code, feature code, serving) to the new name, check nothing reads the old one, then drop it. Bump the schema version and record which schema each dataset version and model version expects.
- **"A user asks for their data to be deleted. What has to happen?"** Find every place the data lives using lineage: live tables, dataset snapshots, caches, backups, and models trained on it. Remove it from live stores, write cleaned snapshot versions and retire the old ones (or delete a per-user encryption key), let backups expire within a stated window, decide by policy whether affected models are retrained, and log every step.

## Source material
To be added.
