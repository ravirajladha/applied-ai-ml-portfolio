from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-versioning"

TOPICS = [
    ("why-not-git", "Why Git alone does not version data"),
    ("hashes-pointers", "Content hashes and pointer files"),
    ("snapshots", "Dataset snapshots and immutability"),
    ("lineage", "Lineage: which data, code and config made a model"),
    ("registry", "The model registry: versions, aliases and promotion"),
    ("model-cards", "Model cards and metadata"),
    ("schema-evolution", "Schema evolution and compatibility"),
    ("retention", "Retention, audit and deletion requests"),
]

LESSONS = {
    "why-not-git": lesson(
        "Git is the right tool for code, so it is tempting to commit the dataset and the model file too. "
        "Knowing why that goes wrong tells you what a data-versioning tool has to do instead.",
        ["Git keeps every version of every file in its history, and a full clone downloads all of that history.",
         "Text changes line by line, so Git can show the change (a diff), store it compactly and merge two people's edits.",
         "A binary file, such as an image, a Parquet file or a saved model, is not made of readable lines. Git can store it but can only say that it differs.",
         "A retrained model or a changed compressed file shares almost no bytes with its old version, so Git stores close to a full new copy each time and the repository grows fast.",
         "Deleting a big file in a later commit does not shrink the repository, because the earlier commit still holds it."],
        example="""
git diff notes.txt       git diff model.pkl
-lr = 0.1                Binary files a/model.pkl and
+lr = 0.01               b/model.pkl differ

A 2 GB compressed file, changed 10 times:
all in Git       up to about 20 GB in every full clone
pointer in Git   10 tiny text files; the data in a bucket
""",
        lang="text",
        trap="\"Git cannot store binary files.\" It can, and that is the problem: it accepts the 2 GB file without "
             "complaint, and the cost shows up later as slow clones and a history nobody can shrink easily."),
    "hashes-pointers": lesson(
        "A content hash is a short fingerprint of a file's bytes. With it, Git can track a huge file by "
        "tracking one small line of text, which is the idea behind tools such as DVC.",
        ["A hash function such as SHA-256 turns any amount of data into a fixed-length string. The same bytes always give the same hash.",
         "Change one character and the hash changes completely, so comparing two hashes tells you whether two files are identical without comparing the files.",
         "A content-addressed store saves each file under its own hash. Two identical files have one hash, so they are stored once.",
         "A pointer file is a tiny text file with the data's hash, size and path. Git versions the pointer; the data sits in a bucket or a shared disk.",
         "Checking out an old commit brings back the old pointer, and a data pull then fetches the bytes with that hash."],
        example="""
import hashlib
def h(data):
    return hashlib.sha256(data).hexdigest()[:8]
a, b, c = b"1,100\\n", b"1,100\\n", b"1,101\\n"
print(h(a) == h(b), h(a) == h(c))   # True False
store = {}
for data in [b"cat", b"cat", b"cow"]:
    store[h(data)] = data           # the hash is the key
print(len(store))                   # 2
""",
        trap="Committing the pointer but not pushing the data. Git is happy, the commit looks complete, and a "
             "teammate who checks it out gets a pointer to bytes that exist only on your laptop."),
    "snapshots": lesson(
        "A model can only be repeated or debugged if the exact data it saw still exists. A snapshot is how "
        "you keep it: a frozen, named version of a dataset.",
        ["A snapshot is a version of a dataset that is never changed after it is created. That property is called immutability.",
         "Overwriting `train.csv` every night is not versioning: yesterday's rows are gone, so yesterday's model cannot be rebuilt.",
         "Training should read a snapshot by its ID or hash, never \"the current table\" or `latest`, which silently change between runs.",
         "A snapshot is often stored as a manifest, a list of files with their hashes. Versions share the files that did not change, so ten versions do not cost ten full copies.",
         "A fix to the data becomes a new snapshot. The old one stays as it was, so old results still mean what they meant."],
        example="""
snapshot v1          snapshot v2 (one file added)
  a.jpg -> h1          a.jpg -> h1   (shared)
  b.jpg -> h2          b.jpg -> h2   (shared)
                       c.jpg -> h3   (new bytes)

storage holds h1, h2, h3: three files, not five
train.py reads "v1" today and next year: same rows
""",
        lang="text",
        trap="A \"snapshot\" that is only a saved query or a link to the live table. It returns today's rows, "
             "not the rows from the day it was made. A snapshot must pin the bytes, not the place they came from."),
    "lineage": lesson(
        "Lineage is the recipe record of a model: what went in and what came out. It turns \"where did "
        "this model come from?\" from guesswork into a lookup.",
        ["A model is the result of data, code and configuration (settings such as the learning rate). Change any one and you get a different model.",
         "Lineage records, for each model version, the dataset version, the Git commit of the code, the config, and ideally the environment and the random seed.",
         "The Git commit alone does not identify a model: the same code trained on new data or with another setting gives another model.",
         "Read backwards, lineage answers \"what trained this model?\". Read forwards, it answers \"which models used this faulty dataset?\".",
         "When a new version behaves worse, comparing the two lineage records shows what changed, which is where to look first."],
        example="""
v7 = {"data": "snap-12", "code": "4be1a0", "lr": 0.1}
v8 = {"data": "snap-13", "code": "4be1a0", "lr": 0.1}
diff = [k for k in v7 if v7[k] != v8[k]]
print(diff)        # ['data']
# Same code and settings: only the data changed, so
# look there first if v8 behaves differently.
""",
        trap="Training from a working folder with edits that were never committed. The recorded commit is then "
             "not the code that ran, and the lineage record is wrong while looking complete."),
    "registry": lesson(
        "A model registry is the catalogue of your trained models. It answers three questions quickly: "
        "which versions exist, which one is live, and how to go back.",
        ["A registry stores each model under a name with numbered versions (1, 2, 3). The files of a registered version are never changed; a new training run makes a new version.",
         "Registering a model does not deploy it. It only adds an entry to the catalogue, with its metadata and a link to the files.",
         "An alias is a movable name, such as `champion`, that points at one version. Some registries call it a stage or a tag (Staging, Production), but the job is the same.",
         "Promotion means moving the alias to a newer version, and rollback means moving it back. The model files are not touched in either case.",
         "Serving code can ask for the alias instead of a fixed version number, and then a promotion needs no code change."],
        example="""
versions = {1: "a1.pkl", 2: "b2.pkl"}   # never edited
alias = {"champion": 1}
print(versions[alias["champion"]])      # a1.pkl
alias["champion"] = 2                   # promote
print(versions[alias["champion"]])      # b2.pkl
alias["champion"] = 1                   # roll back
print(versions[alias["champion"]])      # a1.pkl
""",
        trap="Assuming every server switched the moment the alias moved. A process that looked the alias up "
             "when it started keeps the old model in memory until it reloads or restarts."),
    "model-cards": lesson(
        "A saved model is a file of numbers that explains nothing. A model card and its metadata say what "
        "the model is for, how good it is, and where it should not be trusted.",
        ["A model card is a short document for a model: intended use, uses it is not meant for, training data, evaluation results, limitations and owner.",
         "Its readers are people who did not train the model: a reviewer, a new teammate, an auditor, a team deciding whether to reuse it.",
         "A metric is meaningful only with its context: which evaluation set, which decision threshold, and when it was measured.",
         "One overall score can hide a weak group. A good card reports metrics per slice, for example per language or per customer type, with the slice sizes.",
         "A model signature lists the input names and types the model expects and what it returns. Programs can check it before calling the model."],
        example="""
model: loan-risk   version: 3   owner: risk-team
intended use : rank applications for manual review
not for      : automatic rejection without a human
trained on   : applications-2024-q4 (snapshot 9f2c)
evaluated on : holdout-2025-01, threshold 0.5
metrics      : AUC 0.86 overall; 0.79 new-to-credit
limits       : few applicants under 21 in training
""",
        lang="text",
        trap="Writing the card by hand once. After the next retrain its numbers describe a model that is no "
             "longer live. Fill the factual fields from the training run and keep one card per version."),
    "schema-evolution": lesson(
        "A schema is the shape of a dataset: its column names, their types and what they mean. Schemas "
        "change over time, and some changes are harmless while others break every model downstream.",
        ["Adding a new optional column is usually safe: code that asks for the old columns by name still finds them.",
         "Removing or renaming a column breaks every reader that asks for the old name. To a program a rename looks like one column removed and another added.",
         "Changing a type is risky even when it loads: the text `\"560001\"` and the number `560001` do not match in a join or a lookup.",
         "When old and new rows are read together, old rows have no value for a new column. They get nulls, and in pandas a plain `int64` column with nulls becomes float.",
         "In the usual schema-registry wording, backward compatible means code on the new schema can still read old data, and forward compatible means code on the old schema can read new data."],
        example="""
import pandas as pd
old = pd.DataFrame({"id": [1, 2], "amount": [50, 70]})
new = pd.DataFrame({"id": [3], "amount": [90],
                    "channel": ["upi"]})
print([c for c in new if c not in old])    # ['channel']
both = pd.concat([old, new], ignore_index=True)
print(int(both["channel"].isna().sum()))   # 2
""",
        trap="Trusting a schema check after a change of meaning. If `amount` moves from rupees to paise, the "
             "name and type are unchanged and every check passes, yet the values are 100 times larger."),
    "retention": lesson(
        "Keeping every version for ever is neither cheap nor always allowed. Retention rules say what to "
        "keep and for how long, and an audit trail shows what was done.",
        ["A retention period is how long a kind of data is kept before it is deleted. It balances cost, the need to repeat old work, and privacy rules.",
         "An audit log is an append-only record of who did what to which version and when: registered, promoted, downloaded, deleted.",
         "Versions share files, so deleting an old version frees only the files that no kept version still refers to.",
         "To act on a person's request to delete their data, you first have to find every copy: live tables, dataset snapshots, caches and backups. Lineage is how you find them.",
         "A model trained on the data may also need attention, because models can memorise examples. Whether to retrain is a policy decision to record."],
        example="""
versions = {"v1": ["h1", "h2"], "v2": ["h2", "h3"]}
keep = ["v2"]                    # v1 is past retention
live = {h for v in keep for h in versions[v]}
old = set(versions["v1"])
print(sorted(old - live))        # ['h1']
# h2 stays: v2 still needs it.
""",
        trap="Answering a deletion request by deleting rows from the live database only. The same rows still "
             "sit in old snapshots and backups, and a retrain from an old snapshot brings them straight back."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ why-not-git
    mcq("A team commits a 5 GB training file to their Git repository and replaces it with a fresh one every week. What is the main problem?",
        ["Git keeps every committed version, so the repository grows by gigabytes each week and every full clone downloads it all",
         "Git refuses any file that is not source code, so the weekly commit fails and nothing at all is saved",
         "Git keeps only the newest version of each file, so last week's data is lost as soon as the new file is committed",
         "Git cannot hold a file larger than a few megabytes, so the data is cut short without any warning"], 0,
        "Git never forgets a committed version.",
        "Keeping history is Git's whole job. For small text files that is cheap; for a large data file it means the repository carries every old copy for ever, and clones get slower each week.",
        analogy="Like emailing the full 5 GB attachment to the whole team every week, where nobody is allowed to delete an old email.",
        topic="why-not-git", level=1),
    tf("Git can only store text files; it rejects binary files such as images or saved models.", False,
       "Think of the logo images that sit in many code repositories.",
       "Git stores any file. What it cannot do with a binary file is show a meaningful diff or merge two edits, and large binaries make the history heavy.",
       topic="why-not-git", level=1),
    fill("A file that is not made of readable lines of text, such as a JPEG image, a Parquet file or a saved model, is called a _____ file.", "binary",
         "The opposite of a text file.",
         "Binary files hold raw bytes meant for a program, not for a person. Git's line-by-line diff has nothing useful to say about them.",
         topic="why-not-git", level=1),
    out("""import difflib
old = ["id,price", "1,100", "2,200", "3,300"]
new = ["id,price", "1,100", "2,250", "3,300"]
changed = [l for l in difflib.ndiff(old, new) if l[0] in "+-"]
print(len(changed))""",
        ["2", "1", "4", "0"], 0,
        "A line diff shows a changed line as one line removed and one line added.",
        "Only the row `2,200` differs, so the diff has two entries: `- 2,200` and `+ 2,250`. This is why Git handles text so well: a small edit is a small change to store and to review.",
        question="A line-by-line diff of two small CSV versions. What does this print?",
        topic="why-not-git", level=1),
    mcq("You retrain a model, save it over the old file, and `git diff` prints the line below. What does it tell you?",
        ["Only that the file changed: Git cannot show what changed inside a binary file",
         "The file is corrupted, probably by the save, and the model has to be trained and written out again",
         "The two versions hold the same model and differ only in a timestamp stored inside the file",
         "Git skipped the new version because the file is binary, so the old model is still what is committed"], 0,
        "Compare this with the +/- lines you get for a Python file.",
        "For text Git shows added and removed lines. For a binary file it can only report a difference. Nobody can review \"what changed in the model\" from that, and two people's edits cannot be merged.",
        code="Binary files a/model.pkl and b/model.pkl differ", lang="text",
        topic="why-not-git", level=2),
    mcq("In a typical data-versioning setup, what is kept where?",
        ["Code, configuration and small pointer files in Git; the large data and model files in separate storage",
         "Everything in Git, with the large files zipped first so that each version takes less room in the history and clones stay quick",
         "The data in Git and the code in the bucket, because code changes more often than data does",
         "Nothing in Git: folder names in the bucket such as `final_v2` are enough to carry the versions"], 0,
        "Git is good at small text files. Give it only those.",
        "Git keeps what it handles well. Each large file is replaced in the repository by a few lines of text that identify it, and the bytes live in cheap storage built for large objects.",
        diagram="""
 Git repository              bucket / shared disk
 --------------              --------------------
 train.py                    3 GB  train data
 params.yaml                 400 MB model file
 train.csv.pointer  ------>  (found by its hash)""",
        topic="why-not-git", level=2),
    mcq("A teammate commits a 900 MB dataset by mistake, removes it in the very next commit, and pushes both commits. What is true about the repository now?",
        ["The 900 MB is still in the history, because the first commit holds the file, so a full clone still downloads it",
         "The repository returns to its old size as soon as the delete commit reaches the server, since the file is gone from it",
         "The file stays only on the teammate's machine: a push sends just the newest commit, which no longer has it",
         "Git drops the file at its next clean-up, because no file in the newest commit refers to it any more"], 0,
        "Can you still check out the commit that added the file?",
        "A delete is just another commit. The earlier commit must stay restorable, so its files stay stored. Git's clean-up (garbage collection) removes only objects that can no longer be reached from any branch or tag.",
        diagram="""
 commit A      commit B            commit C
 code     -->  code + big.csv -->  code   (big.csv removed)
               ^
               still stored, still cloned""",
        topic="why-not-git", level=3),
    out("""import zlib
a = b"".join(b"%d,%d\\n" % (i, i * 7) for i in range(2000))
b = b"9" + a[1:]                     # change the first byte only
ca, cb = zlib.compress(a), zlib.compress(b)
raw_same = sum(x == y for x, y in zip(a, b)) / len(a)
zip_same = sum(x == y for x, y in zip(ca, cb)) / len(ca)
print(raw_same > 0.99, zip_same > 0.5)""",
        ["True False", "True True", "False False", "False True"], 0,
        "Compression mixes information from the whole input into its output bytes.",
        "The raw files agree in all but one byte, but the two compressed outputs agree in fewer than 1% of positions: the change shifts and re-codes what follows it. A tool that stores a version as its byte differences from the last one therefore finds little to reuse between compressed files, so zipping data before versioning it tends to backfire.",
        question="One byte of a CSV is changed, then both versions are compressed. What does this print?",
        topic="why-not-git", level=3),
    mcq("A team versions an image dataset with a tool that stores each tracked file under its content hash. They track one 200 GB tar archive. Each week 1% of the images change and the archive is rebuilt. After 10 weekly versions, about how much storage is used, and what is the fix?",
        ["About 2,000 GB: any change gives the archive a new hash and a full new copy; track the directory of images so unchanged ones are shared",
         "About 220 GB: the tool compares the archives and stores only the 1% of each one that changed that week; nothing needs fixing",
         "About 200 GB: identical images inside the ten archives are found by their hashes and stored only once; nothing needs fixing",
         "About 2,000 GB, and nothing reduces it: versioning data always costs one full copy for every version that is kept"], 0,
        "The tool hashes whole files. How many files does it see?",
        "File-level deduplication can only share whole identical files. One archive is one file, so a 1% change makes a new 200 GB object. As separate files, 99% of the images keep their hashes and are stored once.",
        topic="why-not-git", level=4),
    mcq("A repository's history holds 30 GB of old model checkpoints, and the team wants the repository itself to be small again. Which statement is correct?",
        ["The files must be removed by rewriting history, which changes the ID of every later commit",
         "Deleting the checkpoints in a new commit and pushing it is enough, because a clone fetches only the files of the newest commit",
         "Adding the checkpoint folder to the ignore file removes the copies already in history the next time Git cleans up",
         "Nothing can be done: once a file has been pushed, no operation can ever take it out of a Git history"], 0,
        "A commit's ID depends on its content and on its parent commit.",
        "An ignore rule only affects files that are not yet tracked, and a delete commit leaves the old commits as they were. Rewriting history works, but each rewritten commit gets a new ID and so does every commit built on it, which disrupts everyone: existing clones and open branches have to be redone. A size check before commits is far cheaper.",
        topic="why-not-git", level=4),
    # ------------------------------------------------------------------ hashes-pointers
    mcq("What is a content hash of a file?",
        ["A short fixed-length fingerprint computed from the file's bytes: the same bytes always give the same value",
         "A compressed copy of the file, which can be expanded back into the original data when it is needed",
         "A password that encrypts the file, so that only people on the team are able to read it",
         "A random ID given to the file when it is first created, and kept unchanged even when the content is edited later"], 0,
        "It is computed from the content, and you cannot get the content back from it.",
        "A hash function reads all the bytes and returns a short string. It is one-way (the data cannot be rebuilt from it) and repeatable (the same data gives the same hash on any machine).",
        analogy="A fingerprint: small, it identifies one person, and you cannot rebuild the person from it.",
        topic="hashes-pointers", level=1),
    tf("Two files with different names but exactly the same bytes have the same content hash.", True,
       "What goes into the hash function: the name or the content?",
       "The hash is computed from the bytes only. The file name, folder and date are not part of it, so a renamed or copied file keeps its hash.",
       topic="hashes-pointers", level=1),
    out("""import hashlib
a = hashlib.sha256(b"id,price\\n1,100\\n").hexdigest()
b = hashlib.sha256(b"id,price\\n1,100\\n").hexdigest()
c = hashlib.sha256(b"id,price\\n1,101\\n").hexdigest()
print(a == b, a == c, len(a))""",
        ["True False 64", "True True 64", "False False 64", "True False 15"], 0,
        "Same bytes, then one character changed. The digest length does not depend on the input.",
        "Equal data gives equal hashes, and one changed character gives a different hash. A SHA-256 digest is always 64 hex characters, whether the input is 15 bytes or 15 GB.",
        topic="hashes-pointers", level=1),
    fill("In data versioning, the tiny text file that Git tracks in place of a large data file, holding the data's hash and size, is called a _____ file.", "pointer",
         "It does not hold the data; it says where to find it.",
         "The pointer file is a few lines of text, so Git can version it cheaply. The hash inside it identifies exactly one version of the real data.",
         analogy="Like a cloakroom token: a small tag you carry that stands for the coat kept somewhere else.",
         topic="hashes-pointers", level=1),
    mcq("A repository tracks `train.csv` through the small text file below, not the data itself. (The layout is illustrative; tools such as DVC write something similar.) What does the file let a versioning tool do?",
        ["Find the exact 3 GB file in remote storage by its hash, and check that the downloaded bytes are the right ones",
         "Rebuild the 3 GB of data from the hash, because the hash is a very compact compressed form of the file",
         "Decrypt the data after the download, because the hash is the key that the file was encrypted with",
         "Nothing: it is only a note for people to read, and the tool takes no information from it"], 0,
        "A hash can identify and verify data. It cannot contain it.",
        "The hash names one exact version of the file. The tool looks that name up in storage, downloads the bytes, and can re-hash them to confirm nothing was damaged or swapped.",
        code="""outs:
- md5: 3f8a61c0d2b94e7785aa10c9f6d4e2b1
  size: 3221225472
  path: train.csv""", lang="text",
        topic="hashes-pointers", level=2),
    out("""import hashlib
store = {}
def put(data):
    key = hashlib.sha256(data).hexdigest()
    store[key] = data
    return key
for data in [b"cat,dog", b"cat,dog", b"cat,cow", b"cat,dog"]:
    put(data)
print(len(store), sum(len(v) for v in store.values()))""",
        ["2 14", "4 28", "3 21", "2 28"], 0,
        "The dictionary key is the hash of the content. Each file here is 7 bytes long.",
        "Three of the four files are identical, so they share one key and are stored once: 2 objects and 14 bytes, not 4 objects and 28 bytes. This is deduplication, and it comes for free when the storage key is the content hash.",
        question="A tiny content-addressed store: each file is saved under its own hash. Four files are saved. What does this print (objects stored, bytes stored)?",
        topic="hashes-pointers", level=2),
    tf("After one character is changed in a 1 GB file, its new SHA-256 hash looks unrelated to the old one, so comparing the two hashes cannot show how much of the file changed.", True,
       "Does a good hash give similar outputs for similar inputs?",
       "A tiny change in the input changes the whole hash unpredictably. That is useful: any edit, however small, gives a clearly different version ID. The price is that two hashes say only \"same\" or \"different\", not how big the change was.",
       topic="hashes-pointers", level=2),
    mcq("You check out a teammate's commit and ask the data tool to fetch the dataset. It reports that the object with the hash in the pointer file is not in remote storage. What most likely happened?",
        ["The teammate pushed the pointer file to Git but never uploaded the data itself",
         "The hash in the pointer file has expired, and the teammate must renew it before anyone can fetch",
         "Git changed the hash inside the pointer file when it merged the branch, so it no longer matches",
         "Remote storage gives every object a new name each night, so yesterday's hashes find nothing"], 0,
        "Two things must be pushed: the pointer and the bytes.",
        "Git only carries the pointer. The data upload is a separate step, and forgetting it leaves a commit that looks complete but cannot be reproduced by anyone else.",
        diagram="""
 laptop                 Git server        data remote
 pointer + data  --->   pointer  (ok)     (empty)
                 -X->                     data never sent""",
        topic="hashes-pointers", level=2),
    out("""import hashlib
store = {}
def put(data):
    key = hashlib.sha256(data).hexdigest()
    store[key] = data
    return key
ptr = put(b"1,2,3")
store[ptr] = b"1,2,4"        # someone edits the stored copy
ok = hashlib.sha256(store[ptr]).hexdigest() == ptr
print(ok)""",
        ["False", "True", "KeyError", "None"], 0,
        "In this store a file's name is supposed to be the hash of what is inside.",
        "After the in-place edit the content no longer hashes to its own key. Re-hashing on download catches this, which is how a content-addressed store detects corruption. Stored objects must be treated as read-only.",
        question="A stored object is edited in place, then verified. What does this print?",
        topic="hashes-pointers", level=3),
    out("""import hashlib
h = lambda b: hashlib.sha256(b).hexdigest()
def dir_hash(files):
    lines = [f"{name} {h(data)}" for name, data in sorted(files.items())]
    return h("\\n".join(lines).encode())
a = {"x.csv": b"1", "y.csv": b"2"}
b = {"y.csv": b"2", "x.csv": b"1"}
c = {"x.csv": b"1", "z.csv": b"2"}
print(dir_hash(a) == dir_hash(b), dir_hash(a) == dir_hash(c))""",
        ["True False", "True True", "False False", "False True"], 0,
        "The directory's hash is the hash of a sorted list of names and file hashes.",
        "A folder can be versioned by hashing its manifest: every file name with its hash, in sorted order. Listing order does not matter, but a renamed file changes the folder's hash even though the file's own hash is the same.",
        question="One hash for a whole directory, built from a list of its files. What does this print?",
        diagram="""
 folder hash = hash( "x.csv <hash of x>"
                     "y.csv <hash of y>" )   sorted by name""",
        topic="hashes-pointers", level=3),
    mcq("A nightly job exports a table that has not changed to a Parquet file, yet the versioning tool records a new dataset version every night. What is the most likely cause, and the fix?",
        ["The export is not byte-for-byte repeatable (for example the row order varies), so the hash changes; sort the rows and pin the writer settings",
         "A hash collision: two different files received the same hash, and the tool records that as a change; use a longer hash",
         "The hash function mixes in a random value on every run, so hashes of equal files never match; switch to another function",
         "A content hash includes the file's modification time, so every newly written file hashes differently; copy the old timestamp"], 0,
        "Same rows does not have to mean same bytes.",
        "Content hashes use only the bytes, with no time or randomness. If equal data gives a new hash, the bytes differ. Usual reasons: a query with no fixed order returns rows in another order, a compression setting changed, the file stores a creation time, or a library upgrade changed what the writer puts in the file.",
        topic="hashes-pointers", level=4),
    mcq("To avoid re-hashing a 500 GB dataset on every command, a tool remembers each file's hash together with its size and modification time, and re-hashes a file only when those change. What is the trade-off?",
        ["It is far faster, but a file changed with its size and timestamp left as they were is missed",
         "There is none: a file's size and modification time together identify its content as reliably as a hash does",
         "It is slower overall, because reading the timestamps of many files costs more than hashing their content",
         "It makes the stored hashes depend on timestamps, so copies of the same data on two machines never match"], 0,
        "Size and time are a cheap hint that a file changed, not a proof that it did not.",
        "The stored hash is still a pure content hash; only the decision to recompute it uses metadata. Several versioning and sync tools take this shortcut. It is right almost always and very cheap, but it is weaker evidence than reading the bytes, so a strict check still re-hashes every file.",
        analogy="Like checking a parcel's weight and label instead of opening it: quick and nearly always right, but not proof of what is inside.",
        topic="hashes-pointers", level=4),

    # ------------------------------------------------------------------ snapshots
    mcq("What is a dataset snapshot?",
        ["A frozen, named version of the dataset that is never changed after it is created",
         "A small random sample of the rows, drawn again for each run and used for quick tests",
         "A screenshot of the first few rows, kept with the project's documentation",
         "The newest state of the table, refreshed automatically whenever the underlying data changes"], 0,
        "Think of what a photograph does to a moving scene.",
        "A snapshot captures the data as it was at one moment and keeps it unchanged under a name or ID. Anyone who reads that ID later gets exactly the same rows.",
        analogy="A photograph compared with a live CCTV feed: the feed keeps changing, the photo shows one moment for ever.",
        topic="snapshots", level=1),
    tf("A job that overwrites `train.csv` with fresh data every night, keeping the same file name, gives you dataset versions.", False,
       "Where is the data from three nights ago?",
       "Overwriting destroys the previous data. Versioning means the old versions still exist and can be read by name, so a past model can be rebuilt and compared.",
       topic="snapshots", level=1),
    fill("A dataset version that can never be modified after it is created is said to be _____.", "immutable",
         "The opposite of mutable (changeable).",
         "Immutability is what makes a version trustworthy: if `v3` could be edited, two people reading `v3` on different days might train on different data.",
         topic="snapshots", level=1),
    out("""snapshots = {}
data = [1, 2, 3]
snapshots["v1"] = data            # no copy made
data.append(4)
snapshots["v2"] = tuple(data)     # frozen copy
data.append(5)
print(len(snapshots["v1"]), len(snapshots["v2"]))""",
        ["5 4", "3 4", "3 5", "4 4"], 0,
        "`v1` is another name for the live list. `v2` is a separate, frozen copy.",
        "`v1` only refers to the live data, so it grows whenever the data does. `v2` copied the values at that moment and stays at 4. A snapshot must pin the content, not point at something that keeps changing.",
        question="Two ways of \"saving a version\" of some data. What does this print?",
        topic="snapshots", level=2),
    out("""import pandas as pd
log = pd.DataFrame({"version": [1, 1, 2, 3], "id": [1, 2, 3, 4]})
as_of = lambda v: log[log["version"] <= v]
print(len(as_of(1)), len(as_of(2)), len(as_of(3)))""",
        ["2 3 4", "2 1 1", "4 4 4", "1 2 3"], 0,
        "Rows are only ever added, each marked with the version that added it.",
        "Because nothing is updated or removed, any past state is just \"all rows up to version v\". Append-only storage gives old versions back without keeping separate full copies.",
        question="An append-only table where each row records the version that added it. What does this print?",
        topic="snapshots", level=2),
    mcq("A training script reads a table of orders that grows every day. The same code, run a week apart on the same machine with the same packages, settings and seed, gives two different models. What fixes this?",
        ["Read a pinned snapshot of the data by its ID or hash, not the live table",
         "Set the random seed in more places, including every library the script uses",
         "Run the script twice each time and keep the model with the better score",
         "Use a larger test set, so that the two models are measured more precisely"], 0,
        "Three things make a model: code, settings and data. Which one changed?",
        "The code, settings and seed were the same, but the input was not: the live table had a week of new rows. Only a fixed snapshot makes the data part of what is held constant.",
        analogy="Like depending on a library without pinning its version: the build that passed last week can differ today though you changed nothing.",
        topic="snapshots", level=2),
    fill("The list of every file in a snapshot together with each file's hash is called a _____ (the same word is used for a ship's list of cargo).", "manifest",
         "It starts with 'm'.",
         "A snapshot does not have to copy data. It can be a manifest: names and hashes. The files themselves sit once in content-addressed storage and are shared by every snapshot that lists them.",
         topic="snapshots", level=2),
    out("""v1 = {"a.jpg": "h1", "b.jpg": "h2", "c.jpg": "h3"}
v2 = {**v1, "d.jpg": "h4"}
v3 = {k: v for k, v in v2.items() if k != "a.jpg"}
v3["b.jpg"] = "h5"                # b.jpg was edited
files = sum(len(v) for v in (v1, v2, v3))
blobs = len(set(v1.values()) | set(v2.values()) | set(v3.values()))
print(files, blobs)""",
        ["10 5", "10 10", "5 5", "10 4"], 0,
        "Count the entries listed across the three versions, then the distinct hashes.",
        "The three snapshots list 3 + 4 + 3 = 10 files, but only 5 different contents exist (h1 to h5). Unchanged files are shared, so a new snapshot costs only what was added or changed.",
        question="Three snapshots as manifests (file name -> content hash). What does this print?",
        diagram="""
 v1: a b c        store: h1 h2 h3
 v2: a b c d             + h4        (d added)
 v3:   b' c d            + h5        (b edited, a dropped)""",
        topic="snapshots", level=3),
    out("""import hashlib
def bucket(user_id):
    h = hashlib.md5(str(user_id).encode()).hexdigest()
    return "test" if int(h, 16) % 4 == 0 else "train"
v1 = list(range(1, 9))
v2 = v1 + [9, 10, 11, 12]
old = [bucket(u) for u in v1]
new = [bucket(u) for u in v2]
print(old == new[:8], len(new))""",
        ["True 12", "False 12", "True 8", "False 8"], 0,
        "What does a user's bucket depend on: the user ID, or the snapshot the user appears in?",
        "Each user's side is decided by a hash of the ID, so it never changes when a later snapshot adds users. A fresh random split per snapshot would move some old test users into training, and the test score would look better than it is.",
        question="A train/test split decided by a hash of the user ID, applied to two snapshots. What does this print?",
        topic="snapshots", level=3),
    mcq("Snapshot `v3` of a dataset turns out to have 200 wrong labels. Several published results used `v3`. What is the right way to fix it?",
        ["Create a new version `v4` with the corrected labels and leave `v3` untouched",
         "Correct the labels inside `v3`, so every past experiment uses the fixed data from now on",
         "Delete `v3` and publish the corrected data under the name `v3`, so nothing downstream has to change",
         "Correct only the test rows, because training rows do not affect a reported score"], 0,
        "What should someone get if they ask for `v3` next year?",
        "Editing or reusing `v3` means the name no longer identifies one dataset: old numbers can no longer be explained. A new version keeps both, so earlier results can still be reproduced, and the difference between a model on `v3` and on `v4` is itself useful to know.",
        topic="snapshots", level=3),
    mcq("A snapshot job exports a live database table by table for 40 minutes while the application keeps writing. The `orders` table is exported at 10:00 and `payments` at 10:30. What is wrong with the result, and the fix?",
        ["The tables come from different moments, so `payments` can refer to orders missing from `orders`; read every table as of one point in time",
         "Nothing is wrong as long as every exported file is hashed, because a hash proves that the files agree with each other",
         "The export is only too slow: on a faster machine the tables finish close together, which removes the problem completely",
         "Only the file layout is at fault: writing both tables into one output file would make them agree with each other"], 0,
        "A snapshot should be one moment, not forty minutes.",
        "Hashing proves the files do not change later; it cannot make them agree with each other. A faster export narrows the gap but does not close it. Consistency needs every table read as of the same instant, which a database snapshot or one consistent read transaction provides.",
        diagram="""
 10:00  export orders     (orders 1..500)
 10:10  app writes order 501
 10:20  app writes payment for order 501
 10:30  export payments   (has a payment for 501 !)""",
        topic="snapshots", level=4),
    mcq("A snapshot \"all March events\" is created on 1 April by a query on the event date. On 10 April, late events dated in March arrive from phones that were offline. Running the same query again now returns more rows. What is the sound way to handle this?",
        ["Treat the stored rows as the version: keep the 1 April result as `v1` and publish the fuller data as `v2`",
         "Overwrite the March snapshot with the new result, because a complete snapshot matters more than its history",
         "Conclude that snapshots cannot work for event data that arrives late, and train from the live table instead",
         "Re-run the query whenever the data is needed, since the same SQL text always returns the same rows from a table"], 0,
        "Is a query a fixed set of rows?",
        "A query describes where to look, and its answer changes as data arrives. A version must pin the rows actually captured. Keeping both versions, and recording which one each model used, lets you reproduce the old model and measure what the late data changes.",
        topic="snapshots", level=4),

    # ------------------------------------------------------------------ lineage
    mcq("In ML, what is the lineage of a model?",
        ["The record of which data, code and settings produced it, and what was made from what",
         "The order in which the model's layers are applied to an input",
         "The list of managers who approved the model, with the date and the reason of each approval",
         "The history of the model's accuracy in production, measured week by week"], 0,
        "Think of tracing something back to where it came from.",
        "Lineage links every output to its inputs: this model came from that dataset version, that code commit and those settings. It lets you trace a model back to its sources, and a dataset forward to the models built on it.",
        analogy="The batch number on a strip of tablets: from it the maker can trace the factory, the date and the ingredients, and recall every strip from a bad batch.",
        topic="lineage", level=1),
    out("""lineage = {
    "fraud-v3": {"data": "txns-2024-06", "code": "a1b2c3"},
    "fraud-v4": {"data": "txns-2024-09", "code": "d4e5f6"},
}
live = "fraud-v4"
print(lineage[live]["data"], lineage[live]["code"])""",
        ["txns-2024-09 d4e5f6", "txns-2024-06 a1b2c3", "txns-2024-09 a1b2c3", "txns-2024-06 d4e5f6"], 0,
        "Find the entry for the live model, then read its two fields.",
        "The record for `fraud-v4` says it was trained on the September data with code commit `d4e5f6`. With a lineage table, \"what trained the live model?\" is a lookup, not something to remember.",
        question="A small lineage table for two model versions; `fraud-v4` is live. What does this print?",
        topic="lineage", level=1),
    fill("The record that links a model version back to the exact dataset, code and settings that produced it is called the model's _____ (the word also means a line of family descent).", "lineage",
         "It starts with 'l'.",
         "With lineage, \"which data trained the model that is live today?\" is a lookup. Without it, the answer depends on someone's memory.",
         topic="lineage", level=1),
    tf("Two training runs started from the same Git commit can produce different models when the dataset version or the configuration differs between them.", True,
       "What else, besides code, goes into training?",
       "The same code gives a different model on different data or with different settings, so the commit is only one part of the record. A full record also needs the dataset version and the configuration, and ideally the package versions and the random seed.",
       diagram="""
 data version  --+
 code commit   --+-->  training run  -->  model version
 config        --+
 environment   --+""",
       topic="lineage", level=2),
    out("""made_from = {"clean_v3": ["raw_v3"], "feat_v5": ["clean_v3"],
             "model_a": ["feat_v5"], "model_b": ["feat_v4"]}
def uses(node, bad):
    parents = made_from.get(node, [])
    return bad in parents or any(uses(p, bad) for p in parents)
print([m for m in ("model_a", "model_b") if uses(m, "raw_v3")])""",
        ["['model_a']", "['model_a', 'model_b']", "['model_b']", "[]"], 0,
        "Follow each model back through its inputs until you reach raw data.",
        "`model_a` came from `feat_v5`, which came from `clean_v3`, which came from `raw_v3`. `model_b` used `feat_v4`, which has no recorded link to it. This forward question, \"what did the bad data reach?\", is called impact analysis.",
        question="`raw_v3` is found to contain faulty rows. Which models are affected? What does this print?",
        diagram="""
 raw_v3 -> clean_v3 -> feat_v5 -> model_a
                       feat_v4 -> model_b""",
        topic="lineage", level=2),
    out("""v7 = {"data": "aa1", "code": "c07", "params": "p3", "seed": 0}
v8 = {"data": "aa1", "code": "c09", "params": "p3", "seed": 0}
changed = [k for k in sorted(v7) if v7[k] != v8[k]]
print(changed)""",
        ["['code']", "['data']", "[]", "['code', 'seed']"], 0,
        "Compare the two records field by field.",
        "Data, parameters and seed are identical; only the code commit differs. So the search for the regression starts with the changes between commits `c07` and `c09`, not with the data.",
        question="Model v8 scores worse than v7. Their lineage records are compared. What does this print?",
        analogy="Like `git bisect` in miniature: when something broke between two known states, first list what differs between them.",
        topic="lineage", level=2),
    out("""import hashlib, json
def run_key(data, code, config):
    blob = json.dumps([data, code, config], sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:8]
a = run_key("d1", "c1", {"lr": 0.1, "depth": 3})
b = run_key("d1", "c1", {"depth": 3, "lr": 0.1})
c = run_key("d2", "c1", {"lr": 0.1, "depth": 3})
print(a == b, a == c)""",
        ["True False", "False False", "True True", "False True"], 0,
        "`sort_keys=True` writes the config keys in one fixed order before hashing.",
        "`a` and `b` have the same settings in a different key order; sorting the keys gives the same text and the same fingerprint. `c` uses other data, so its key differs. Without a fixed form, equal configs would look like different runs.",
        question="One fingerprint for a training run, built from its data, code and config. What does this print?",
        topic="lineage", level=3),
    mcq("A run's record says it used commit `4be1a0`. Checking out `4be1a0` and retraining on the same snapshot with the same config gives clearly different metrics. The engineer remembers editing a file just before the original run. What most likely happened?",
        ["The run included edits that were never committed, so the recorded commit is not the code that actually ran",
         "Git commit IDs are not reliable identifiers of code: the same ID can refer to different files on another day",
         "The dataset snapshot must have changed since the first run, because one snapshot ID can return new rows later",
         "Clearly different metrics from identical inputs are normal for any model, so there is nothing to investigate"], 0,
        "The commit ID describes the last commit, not the files on disk.",
        "A commit ID identifies committed code exactly. Local edits on top of it are invisible in the record, which then looks complete while being wrong. The habit that prevents it: the training job refuses to start, or saves the diff, when the working folder has uncommitted changes.",
        topic="lineage", level=3),
    tf("If two training runs have identical lineage (same data hash, code commit, config, package versions and seed), their model weights are guaranteed to be identical bit for bit.", False,
       "Think of parallel threads and GPU arithmetic.",
       "Some operations, especially parallel ones on GPUs, can add numbers in a different order from run to run, and floating-point sums depend on the order. Identical lineage normally gives a model with closely matching metrics; bit-identical weights also need deterministic settings and usually the same hardware.",
       topic="lineage", level=3),
    mcq("A model's lineage says its features came from \"table `customer_profile`\". Six months later an auditor asks for the exact training data, and a retrain from that table gives a different model. What is the gap?",
        ["The record names a place, not a version, and the table has changed since the model was trained",
         "There is no gap: the table name is recorded, and the retrain differs only through random chance in training",
         "The record should also hold the table's row count, because the number of rows identifies what the table contained",
         "The record should hold the SQL text instead, because the same query on the same table always returns the same rows"], 0,
        "What does a table name refer to next month?",
        "A table name, a path or a query all point at something that keeps changing. Row counts do not identify content either. Lineage is only as good as the immutability of what it points to, so it should record an immutable version such as a snapshot ID.",
        topic="lineage", level=4),
    mcq("An analyst downloads an export, cleans it by hand in a spreadsheet and uploads `clean.csv`. Training records the hash of `clean.csv`. What can and cannot be claimed about this model?",
        ["It can be retrained from `clean.csv`, but the way `clean.csv` was made cannot be repeated or checked afterwards",
         "Its lineage is complete back to the raw export, because every file involved in training has a recorded hash",
         "Nothing about it can be reproduced, not even training from `clean.csv`, because one step in the chain was manual",
         "The hash of `clean.csv` encodes the cleaning steps, so they can be recovered from it and applied to a new export"], 0,
        "A hash pins a file. Does it explain how the file was made?",
        "The hash fixes the result of the manual step, so everything after it is repeatable. The step itself left no record, so lineage stops there and a cleaning mistake would stay invisible. A chain is traceable only as far back as its steps are code with recorded inputs, which is why the cleaning should become versioned code.",
        diagram="""
 export.csv --(by hand, no record)--> clean.csv --> model
              ^ lineage stops here    ^ hash recorded""",
        topic="lineage", level=4),

    # ------------------------------------------------------------------ registry
    mcq("Over a year a team trains 30 versions of a churn model. Which of these jobs belongs to a model registry?",
        ["Recording each version under the model's name, with information about it, and showing which version is meant to be used",
         "Answering prediction requests from applications, by running whichever version is the newest one at that moment",
         "Searching automatically for the best hyperparameters, so that each new version beats the last",
         "Showing the live latency and error rate of the model on a dashboard for the on-call engineer"], 0,
        "Think of a catalogue, not of something that runs the model.",
        "The registry is where finished models are recorded and found. It does not train or serve them; it says which versions exist, what is known about each, and which one is meant to be used.",
        analogy="Like a package registry such as PyPI or npm, but for models: a name, numbered releases, and a description of each release.",
        topic="registry", level=1),
    tf("Registering a new model version in a registry automatically sends production traffic to it.", False,
       "Adding a book to a library catalogue does not hand it to every reader.",
       "Registering only adds an entry. Making a version live is a separate, deliberate step (promotion), usually after checks. This separation is what lets many candidate versions exist safely.",
       topic="registry", level=1),
    out("""registry = {}
def register(name, uri):
    versions = registry.setdefault(name, [])
    versions.append(uri)
    return len(versions)
a = register("churn", "store/a1")
b = register("churn", "store/b2")
c = register("fraud", "store/c3")
print(a, b, c)""",
        ["1 2 1", "1 2 3", "1 1 1", "0 1 0"], 0,
        "Each model name has its own list of versions.",
        "Version numbers count up separately for each model name: `churn` gets versions 1 and 2, and `fraud` starts again at 1. A new training result is always a new version; older ones are not replaced.",
        question="A toy registry that returns the version number it assigned. What does this print?",
        topic="registry", level=1),
    fill("In a model registry, a movable name such as `champion` that points at one version is commonly called an _____ (the word also means \"another name\" for a person).", "alias",
         "Five letters, starting with 'a'.",
         "The alias is a pointer. Versions never change, but the alias can be moved from version 4 to version 5, and code that asks for `champion` follows it.",
         analogy="Like a domain name: the name stays the same while the server address behind it can be changed.",
         topic="registry", level=1),
    out("""versions = {1: "a1.pkl", 2: "b2.pkl", 3: "c3.pkl"}
alias = {"champion": 2, "challenger": 3}
alias["champion"] = alias.pop("challenger")   # promote
print(versions[alias["champion"]], len(versions), sorted(alias))""",
        ["c3.pkl 3 ['champion']", "c3.pkl 2 ['champion']", "b2.pkl 3 ['champion']", "c3.pkl 3 ['challenger']"], 0,
        "`pop` removes the `challenger` name and returns the version it pointed to.",
        "Promotion moved the `champion` name from version 2 to version 3. No version was changed or deleted: all three still exist, so version 2 is one alias move away if a rollback is needed.",
        question="Promoting the challenger to champion in a toy registry. What does this print?",
        diagram="""
 before:  champion -> v2     challenger -> v3
 after:   champion -> v3     (v1, v2, v3 all still stored)""",
        topic="registry", level=2),
    mcq("A service can ask a model registry for its model in either of the two ways below. (`load` is illustrative pseudo-code, not one library's function.) What does the second way make possible?",
        ["Promotion and rollback become a change in the registry only, with no edit to the service's code or configuration",
         "Faster start-up and faster predictions, because looking up an alias costs less than looking up a number",
         "Safety from mix-ups: a version number can later be reused for a different model, while an alias cannot",
         "Better accuracy, because the registry picks the best-scoring version each time the alias is looked up"], 0,
        "What has to change in each case when version 8 should go live?",
        "With a fixed number, every release means changing and redeploying the service. With an alias the service asks \"what is champion now?\", and releases are made by moving the pointer. Version numbers are never reused. The price: moving the alias changes what is served, so that move needs the review a code change would get.",
        code="""model = load("churn", version=7)
model = load("churn", alias="champion")""", lang="text",
        topic="registry", level=2),
    mcq("A team keeps its models as files in a bucket folder: `model_final.pkl`, `model_final_v2.pkl`, `model_new.pkl`. What does a registry give them that this folder does not?",
        ["One authoritative answer to \"which version is live?\", with numbered versions and a history of who changed it",
         "Cheaper storage for each gigabyte of model files, because a registry never uses a bucket underneath",
         "Faster predictions from the same model, because a registered model is optimised when it is added",
         "Smaller model files on disk, because the registry stores only the difference between one version and the next"], 0,
        "From the three file names alone, which model is in production?",
        "The files may well stay in the same bucket. What the registry adds is order: stable version numbers, metadata and lineage per version, a pointer to the live one, and a trail of changes to that pointer.",
        topic="registry", level=2),
    out("""alias = {"prod": 4}
class Service:
    def __init__(self):
        self.version = alias["prod"]    # resolved once, at start
s = Service()
alias["prod"] = 5                       # promotion in the registry
print(s.version, alias["prod"])""",
        ["4 5", "5 5", "4 4", "5 4"], 0,
        "When did the service read the alias?",
        "The service looked the alias up when it started and has kept version 4 in memory. Moving the alias changes what the next lookup returns, not what is already loaded. Running services must reload, restart or poll to pick it up.",
        question="A service resolves the alias at start-up; then the alias is moved. What does this print?",
        topic="registry", level=3),
    tf("A bad model version can be rolled back in a registry by pointing the live alias at the previous good version, while the bad version stays stored.", True,
       "What would you want to examine after the incident?",
       "Rollback moves the live alias back to the previous good version; nothing has to be deleted. The bad version stays, marked as such, so it can be investigated and so the record of what was live at the time remains true.",
       topic="registry", level=3),
    mcq("A model passes all tests in staging. For production, the team runs the training pipeline again there \"so that it uses production paths\", and serves the result. What is the risk?",
        ["The model in production is a new artifact that nobody tested: the two training runs can differ",
         "There is no risk: the same code always produces the same model, whichever environment the training runs in",
         "The only cost is the extra compute for the second training; the model that results is the one that was tested",
         "The risk lies in staging: its tests should be dropped, since they describe a different model from the one served"], 0,
        "Which exact file did the tests examine?",
        "Tests say something about one artifact. A retrain is a different artifact, however similar the recipe, because data, randomness or package versions can differ between the two runs, so the tested version itself should be promoted. Build once, then move the same version through the environments, as is done for a compiled binary or a container image.",
        analogy="Like releasing the exact app build that QA tested, not a fresh build made from the same source on release day.",
        diagram="""
 wrong:  train -> test (staging)     train again -> serve
 right:  train -> test (staging) ->  promote SAME version""",
        topic="registry", level=4),
    mcq("Fraud model version 9 was trained with a new input, `device_age_days`. It is promoted, but the service that calls it is released separately and does not send that field yet. Predictions fail or use a default. What should the promotion step have used?",
        ["The model's input signature, stored with the version and compared with what the caller actually sends",
         "A higher accuracy threshold for promotion, so that only clearly better versions are allowed to go live",
         "Nothing: a model simply ignores an input it does not receive, so the two releases can come in any order",
         "A newer version of the registry software, which fills in any field that a calling service leaves out"], 0,
        "A score says how good the model is. What says whether it can be called?",
        "A model version and the code that feeds it form a contract. Recording the expected input names and types with each version turns this mismatch into a failed check before promotion, not an incident after it.",
        topic="registry", level=4),

    # ------------------------------------------------------------------ model-cards
    mcq("What is a model card?",
        ["A short document kept with a model: what it is for, how it was evaluated, and where it should not be trusted",
         "The graphics card (GPU) that the model runs on, described by its memory size and its speed",
         "The file that contains the model's weights, saved in a compact form so that it loads quickly when the service starts",
         "An identity card that lets a user sign in to the model's API and limits how often they may call it"], 0,
        "It is documentation, written for people who did not build the model.",
        "The weights say nothing about purpose or limits. A model card puts the essentials on a page: intended use, training data, evaluation results, known weaknesses and who owns the model.",
        analogy="The leaflet in a medicine box: what it treats, the dose, the side effects, and who should not take it.",
        topic="model-cards", level=1),
    tf("A good model card lists the model's known limitations and the uses it is not meant for.", True,
       "Would you rather learn a model's weak spots from its documentation or from an incident?",
       "Stating limits is the most useful part of a card. A model trained on English product reviews may be fine for that and poor on medical notes; saying so stops someone reusing it where it fails.",
       topic="model-cards", level=1),
    out("""import pandas as pd
signature = {"age": "int64", "income": "float64"}
batch = pd.DataFrame({"age": [31, None], "income": [52000.0, 61000.0]})
bad = [c for c, t in signature.items() if str(batch[c].dtype) != t]
print(bad)""",
        ["['age']", "[]", "['income']", "['age', 'income']"], 0,
        "Look closely at the age values in the batch, then think about the type of each column.",
        "One age is missing. A plain integer column cannot hold a missing value, so pandas stores `age` as `float64`, which is not the `int64` in the signature. A stored signature lets a program catch this before the model is called, where it would fail or misbehave.",
        question="A model's stored input signature is checked against an incoming batch. What does this print?",
        topic="model-cards", level=2),
    fill("The stored description of the input names and types a model expects, and of what it returns, is called the model's _____ (the same word is used for a function's parameters and return type).", "signature",
         "A function has one too: its name, parameters and return type.",
         "A signature is metadata a machine can check: a serving layer or a promotion step can compare it with the data on offer and refuse a mismatch.",
         topic="model-cards", level=2),
    mcq("A model's metadata says only: \"accuracy: 94%\". What is the most important thing missing?",
        ["Which evaluation data the number was measured on, and when it was measured",
         "More decimal places, so that two models with close scores can be told apart reliably",
         "The accuracy on the training data, which is the more reliable of the two figures",
         "Nothing: an accuracy figure describes the model fully, whatever data it is measured on"], 0,
        "94% of what?",
        "A score describes a model on one particular dataset. On an easier or older test set the same model scores differently, so a number without its evaluation set (and its version) cannot be used to decide anything.",
        topic="model-cards", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"lang": ["hi"] * 8 + ["ta"] * 2,
                   "correct": [1, 1, 1, 1, 1, 1, 1, 1, 0, 0]})
print(df["correct"].mean(), df.groupby("lang")["correct"].mean().to_dict())""",
        ["0.8 {'hi': 1.0, 'ta': 0.0}", "0.5 {'hi': 1.0, 'ta': 0.0}", "0.8 {'hi': 0.8, 'ta': 0.8}", "1.0 {'hi': 1.0, 'ta': 0.0}"], 0,
        "Eight Hindi rows are all correct; two Tamil rows are both wrong.",
        "The overall accuracy of 0.8 looks acceptable, yet the model is wrong on every Tamil example. A card that reports only the average hides this. Per-slice metrics are how a card shows who the model fails.",
        question="Accuracy overall and per language for ten predictions. What does this print?",
        analogy="Like a school reporting an 80% pass rate when every student of one section failed.",
        topic="model-cards", level=3),
    out("""runs = [{"v": 1, "auc": 0.91, "eval_set": "test-2023"},
        {"v": 2, "auc": 0.88, "eval_set": "test-2024"},
        {"v": 3, "auc": 0.90, "eval_set": "test-2024"}]
fair = [r for r in runs if r["eval_set"] == "test-2024"]
best_any = max(runs, key=lambda r: r["auc"])["v"]
best_fair = max(fair, key=lambda r: r["auc"])["v"]
print(best_any, best_fair)""",
        ["1 3", "3 3", "1 2", "1 1"], 0,
        "Version 1 was scored on a different test set from the other two.",
        "Picking the highest number across all rows chooses version 1, but its 0.91 comes from an older test set and cannot be compared with the others. Among versions scored on the same set, version 3 is best.",
        question="Choosing the best version from recorded metrics, with and without checking the evaluation set. What does this print?",
        topic="model-cards", level=3),
    mcq("A team's model cards are written by hand at launch. A year and six retrains later, the cards still show the launch metrics. What is the sound fix?",
        ["Generate the factual fields (data version, metrics, date) from each training run, one card per version; write only purpose and limits by hand",
         "Remove every metric from the card, so that nothing on it can go out of date after a retrain; readers can ask the team",
         "Keep one card for the model name, and ask whoever retrains the model to update the numbers when they remember to",
         "Stop retraining the model, so that the launch card stays a correct description of the version that is live"], 0,
        "Which parts of a card does the training run already know?",
        "Facts that the pipeline knows should come from the pipeline, per version, so they cannot drift from the truth. People are still needed for what a run cannot know: what the model is for and where it must not be used.",
        topic="model-cards", level=3),
    mcq("Two model cards report accuracy on the same customer slice: model A has 96% on 25 examples, model B has 91% on 4,000 examples. What can be concluded?",
        ["Little about A: 96% of 25 is 24 correct, and one more error would make it 92%, so the cards do not show that A is better",
         "A is better on this slice: 96% is higher than 91%, and both figures describe the same kind of customer",
         "B is better on this slice, because a model measured on more examples always has the higher true accuracy",
         "Nothing, ever: two accuracy figures cannot be compared unless both were measured on the same number of rows"], 0,
        "How many wrong answers separate 96% from 92% when there are 25 examples?",
        "A rate from 25 rows moves 4 points with every single example, so its uncertainty is far wider than the 5-point gap. This is why a card should give the number of examples behind every slice metric.",
        topic="model-cards", level=4),
    mcq("A fraud model's card says \"precision 0.92\". Later the business lowers the decision threshold from 0.5 to 0.3 to catch more fraud. Does the card's figure still describe the model in use?",
        ["No: precision is measured at one threshold; at 0.3 more cases are flagged, so it has to be measured again at 0.3",
         "Yes: precision is a property of the model's weights, and the weights did not change when the threshold was lowered",
         "Yes: a threshold changes only how many frauds are caught (recall), never the precision of the flags",
         "No: changing the threshold retrains the model, so every metric on the card describes an older model"], 0,
        "Which predictions count as \"flagged\" at each threshold?",
        "The weights are the same, but the decisions are not. Flagging more cases can only keep or raise recall, and it usually (not always) lowers precision, because the extra flags are less certain ones. A metric that depends on a threshold means something only with that threshold written next to it, so the card must state it.",
        topic="model-cards", level=4),

    # ------------------------------------------------------------------ schema-evolution
    mcq("What is the schema of a dataset?",
        ["The names of its columns, the type of each one, and what each one means",
         "The number of rows it holds and the size of its file on disk in megabytes",
         "The query that was used to read it from the database",
         "The order in which its rows were inserted into the table"], 0,
        "It describes the shape of the data, not the data itself.",
        "A schema is the agreement between whoever writes the data and whoever reads it: there is a column called `age`, it is an integer, and it means age in years. Code and models are built on that agreement.",
        analogy="Like the function signature of an API: callers rely on the parameter names and types, and changing them breaks callers.",
        topic="schema-evolution", level=1),
    out("""import pandas as pd
expected = ["id", "age", "city"]
df = pd.DataFrame({"id": [1], "age": [30], "pincode": [560001]})
missing = [c for c in expected if c not in df.columns]
extra = [c for c in df.columns if c not in expected]
print(missing, extra)""",
        ["['city'] ['pincode']", "['pincode'] ['city']", "[] ['pincode']", "['city'] []"], 0,
        "`missing` is what the code expects but the data lacks; `extra` is the reverse.",
        "The data has no `city` column and has a `pincode` column nobody asked for. Comparing the expected column list with the real one is the simplest schema check, and it catches most upstream surprises.",
        question="A basic schema check on a new batch of data. What does this print?",
        topic="schema-evolution", level=1),
    fill("In pandas, `df._____` shows the type of every column of the DataFrame `df`.", "dtypes",
         "\"Data types\", shortened, in the plural.",
         "`df.dtypes` lists each column with its type, such as `int64` or `float64`. Comparing it with the types you expect is the second half of a schema check, after the column names.",
         topic="schema-evolution", level=1),
    tf("Adding a new optional column to a table is generally a safer change than renaming an existing column.", True,
       "Which of the two leaves the old column names in place?",
       "Code that asks for columns by name still finds everything after an addition. After a rename the old name is gone, so every reader that used it fails or, worse, quietly fills in a default.",
       topic="schema-evolution", level=1),
    out("""import pandas as pd
v2 = pd.DataFrame({"id": [1, 2], "amount_inr": [50, 70]})
old_reader = ["id", "amount"]       # columns the old code asks for
print(v2[old_reader].shape)""",
        ["KeyError", "(2, 2)", "(2, 1)", "(0, 2)"], 0,
        "Is there a column called `amount` in the new data?",
        "The old code asks for `amount`, which no longer exists, so pandas raises `KeyError`. A rename is a breaking change for every reader that has not been updated, even though no information was lost.",
        question="An upstream team renamed `amount` to `amount_inr`. The old reading code runs on the new data. What does this print?",
        topic="schema-evolution", level=2),
    out("""old = {"id": "int", "age": "int", "city": "str"}
new = {"id": "int", "age": "float", "town": "str", "plan": "str"}
added = sorted(set(new) - set(old))
removed = sorted(set(old) - set(new))
retyped = sorted(c for c in old if c in new and old[c] != new[c])
print(added, removed, retyped)""",
        ["['plan', 'town'] ['city'] ['age']", "['plan'] [] ['age', 'city']", "['plan', 'town'] ['city'] []", "['town'] ['city'] ['age']"], 0,
        "A program compares names. It cannot know that `town` is the old `city`.",
        "`city` was renamed to `town`, but a comparison of names sees one column removed and one added. `age` kept its name and changed type. Only a person, or a recorded migration, can say that a removal plus an addition was a rename.",
        question="Two schema versions are compared (column name -> type). What does this print?",
        topic="schema-evolution", level=2),
    out("""import pandas as pd
old = pd.DataFrame({"id": [1, 2]})
new = pd.DataFrame({"id": [3], "score": [7]})
both = pd.concat([old, new], ignore_index=True)
print(both["score"].dtype, int(both["score"].isna().sum()))""",
        ["float64 2", "int64 2", "int64 0", "object 2"], 0,
        "The old rows have no `score`. What does pandas put there, and what type can hold it?",
        "The two old rows get `NaN` for the new column. `NaN` is a float, so the integer column becomes `float64`. Adding a column is safe for old readers, but anything that reads old and new rows together must handle the nulls.",
        question="Old rows (before a column was added) are combined with new rows. What does this print?",
        topic="schema-evolution", level=3),
    out("""import pandas as pd
train = pd.Series(["560001", "110001"])    # pincode stored as text
live = pd.Series([560001, 110001])         # now arrives as int
print(int(live.isin(train).sum()), int(live.astype(str).isin(train).sum()))""",
        ["0 2", "2 2", "0 0", "2 0"], 0,
        "Is the number 560001 equal to the text \"560001\"?",
        "A number never equals a piece of text, so no live value is found among the training values until it is converted. After a type change, lookups and category matches can quietly find nothing, with no error at all.",
        question="A pincode column changed from text to integer between training and live data. What does this print?",
        topic="schema-evolution", level=3),
    mcq("Schema registries usually define two kinds of compatibility. Backward: code built for the new schema can read data written with the old one. Forward: code built for the old schema can read data written with the new one. Training code is updated for a new schema with an extra column `channel` (it uses `unknown` when the column is absent) and must still read last year's files, which lack the column. By these definitions, which property does it need?",
        ["Backward compatibility, because here the reader is on the new schema and the data is old",
         "Forward compatibility, because here the code has moved forward to a newer schema than the data",
         "Forward compatibility, because here the reader is on the old schema and the data is new",
         "Neither one, because a schema with an added column can never read files that lack it"], 0,
        "Which side is new here, the reader or the data?",
        "New reader, old data: backward compatible under these definitions. Old reader, new data: forward compatible. ML needs the first constantly, because training usually reads years of history written under earlier schemas. Some teams use the two words the other way round, so say which reader and which data you mean.",
        diagram="""
 old data --> NEW reader  works?   backward
 new data --> OLD reader  works?   forward""",
        topic="schema-evolution", level=3),
    mcq("An upstream team wants to rename `amt` to `amount_inr` in a table read by training code, a feature job and two dashboards, each released on its own schedule. Which plan avoids breaking anything?",
        ["Add `amount_inr` beside `amt` and fill both; move each reader to the new name; drop `amt` only when nothing reads it any more",
         "Rename the column on Friday night and ask every team to release its fix on Monday, before the weekly jobs run",
         "Rename the column and publish a document that maps old names to new ones, so each team can update when it has time",
         "Rename the column and make every reader fall back to 0 when `amt` is missing, so that nothing crashes meanwhile"], 0,
        "Can every reader switch in the same second?",
        "Readers cannot all change at one instant, so for a while both names must work. This is the expand-then-contract pattern: widen the schema, migrate readers one by one, then narrow it. A fallback to 0 hides the break and corrupts the feature.",
        analogy="Like retiring an API endpoint: release v2, keep v1 running while clients move over, then switch v1 off.",
        diagram="""
 1 expand    amt + amount_inr   (write both)
 2 migrate   readers move to amount_inr, one by one
 3 contract  drop amt           (nobody reads it)""",
        topic="schema-evolution", level=4),
    mcq("To make a pipeline \"robust\", a reader fills a missing expected column with 0 and carries on. Later an upstream rename removes a column the model relies on. Why is this design more dangerous than a crash?",
        ["The pipeline keeps running and trains or predicts on a constant column, so quality falls with no error for anyone to see",
         "It is not more dangerous: 0 is a neutral value for any model, so a column of zeros leaves the predictions exactly as they were",
         "It is not more dangerous: a crash is always the worse outcome, because it stops the service for every user at once",
         "It is more dangerous only for tree-based models, which cannot split on a column that holds a single value"], 0,
        "Which failure would you find first: a stopped job, or slightly worse predictions?",
        "A crash is seen within minutes and fixed. A silently defaulted feature can cost weeks of bad predictions before anyone links them to a rename. Fail loudly on what is required; be lenient only where the schema says optional.",
        topic="schema-evolution", level=4),
    out("""import pandas as pd
old = pd.DataFrame({"amount": [120.0, 80.0]})        # rupees
new = pd.DataFrame({"amount": [12000.0, 8000.0]})    # paise
same_schema = old.dtypes.astype(str).to_dict() == new.dtypes.astype(str).to_dict()
print(same_schema, new["amount"].mean() / old["amount"].mean())""",
        ["True 100.0", "False 100.0", "True 1.0", "False 0.01"], 0,
        "Names and types are compared first, then the values.",
        "The column name and type are identical, so a schema check passes, yet every value is 100 times larger. A change of meaning or unit is a breaking change that no name-and-type check can see; it needs a new schema version and a note to every reader.",
        question="An upstream team switches `amount` from rupees to paise. A schema check is run, then the means are compared. What does this print?",
        topic="schema-evolution", level=3),

    # ------------------------------------------------------------------ retention
    mcq("Why do teams not simply keep every dataset version and every model version for ever?",
        ["Storage costs keep growing, and privacy rules in many places limit how long personal data may be kept",
         "Old versions slow down the training of new models, even when the new training never reads them",
         "Stored files become corrupted after a few months on disk, so old versions could not be read back in any case",
         "Version numbers eventually run out, and old versions have to go to make room for new ones"], 0,
        "Think of the bill, and of the people whose data it is.",
        "Old versions do no harm to new training and do not wear out. The real limits are money and privacy: every version costs storage each month, and many privacy rules limit how long personal data may be held. A retention rule writes down what is kept and for how long.",
        topic="retention", level=1),
    fill("The length of time for which data is kept before it has to be deleted is called its _____ period.", "retention",
         "From the verb \"to retain\" (to keep).",
         "A retention period might be 90 days for raw logs and several years for the data behind a model that makes credit decisions. Writing it down turns clean-up from a risky guess into a routine job.",
         topic="retention", level=1),
    tf("Deleting a user's rows from the live database also removes them from older dataset snapshots and backups.", False,
       "Snapshots are separate, frozen copies.",
       "A snapshot was made precisely so that it would not change when the source does. The rows stay in every snapshot, cache and backup taken before the delete, and each of those has to be handled as well.",
       diagram="""
 live table      rows deleted
 snapshot v1     still has the rows
 snapshot v2     still has the rows
 backups         still have the rows""",
       topic="retention", level=1),
    out("""from datetime import date, timedelta
keep = timedelta(days=90)
today = date(2025, 4, 1)
snaps = {"s1": date(2024, 12, 1), "s2": date(2025, 2, 15),
         "s3": date(2025, 3, 30)}
expired = [k for k, made in snaps.items() if today - made > keep]
print(expired)""",
        ["['s1']", "['s1', 's2']", "[]", "['s3']"], 0,
        "How many days before 1 April 2025 was each snapshot made?",
        "`s1` is 121 days old, `s2` is 45 days old and `s3` is 2 days old. Only `s1` is past the 90-day retention period, so only it is due for deletion.",
        question="A 90-day retention rule is applied to three snapshots. What does this print?",
        topic="retention", level=1),
    out("""blobs = {"h1", "h2", "h3", "h4", "h5"}
versions = {"v1": ["h1", "h2", "h5"], "v2": ["h2", "h3"],
            "v3": ["h3", "h4"]}
keep = ["v2", "v3"]                 # v1 is past its retention
live = {h for v in keep for h in versions[v]}
print(sorted(blobs - live))""",
        ["['h1', 'h5']", "['h1', 'h2', 'h5']", "[]", "['h5']"], 0,
        "A stored file may be deleted only if no kept version still lists it.",
        "`v1` listed `h1`, `h2` and `h5`, but `v2` also uses `h2`. Only `h1` and `h5` are unreferenced and safe to remove. Deleting everything `v1` listed would break `v2`. This clean-up of unreferenced files is called garbage collection.",
        question="Version `v1` has expired. Which stored files can be deleted? What does this print?",
        analogy="Like reference counting in memory management: an object is freed only when nothing refers to it any more.",
        diagram="""
 v1: h1 h2       h5  (expired)
 v2:    h2 h3        (kept)
 v3:       h3 h4     (kept)""",
        topic="retention", level=2),
    fill("A record of who did what to which version and when, to which entries are only ever added, is called an _____ log.", "audit",
         "The same word is used for an official check of a company's accounts.",
         "An audit log answers questions after the fact: who promoted version 7, when, and what was live before. It is append-only, because a log that can be edited proves nothing.",
         topic="retention", level=2),
    out("""snapshots = {"2025-01": [7, 42, 99], "2025-02": [7, 99],
             "2025-03": [42, 99, 105]}
trained_on = {"model-v1": "2025-01", "model-v2": "2025-02",
              "model-v3": "2025-03"}
hit = sorted(s for s, users in snapshots.items() if 42 in users)
models = sorted(m for m, s in trained_on.items() if s in hit)
print(hit, models)""",
        ["['2025-01', '2025-03'] ['model-v1', 'model-v3']",
         "['2025-03'] ['model-v3']",
         "['2025-01', '2025-02', '2025-03'] ['model-v1', 'model-v2', 'model-v3']",
         "['2025-01', '2025-03'] []"], 0,
        "First find the snapshots that contain user 42, then the models trained on those snapshots.",
        "User 42 appears in the January and March snapshots, and lineage links those to `model-v1` and `model-v3`. Without the snapshot-to-model record, nobody could say which models were trained on this person's data.",
        question="User 42 asks for their data to be deleted. Which snapshots and models are involved? What does this print?",
        topic="retention", level=3),
    tf("Once a user's rows have been deleted from every dataset, a model that was trained on them can no longer reveal anything about that user.", False,
       "Where does a model keep what it learned?",
       "A model's weights were shaped by its training rows, and models, large ones especially, can memorise individual examples. Whether an affected model must be retrained is a policy and legal question, but deleting rows does not change existing weights.",
       topic="retention", level=3),
    mcq("A user's deletion request has been completed in the live tables and the dataset snapshots. Last month's database backups still contain the user's rows. Which handling keeps the deleted data from coming back?",
        ["Let backups expire on a short schedule, and keep a list of deleted IDs so the deletion is repeated after any restore",
         "Do nothing about the backups: rows deleted from the live tables are removed from older backups automatically",
         "Keep every backup for ever and always restore from the oldest one, since the oldest backup is the most complete",
         "Restore last month's backup at regular intervals, so that every system holds the same rows as the backup again"], 0,
        "What happens to the deleted rows if last month's backup is restored tomorrow?",
        "A backup is a copy, so the rows are still in it, and a restore would bring them straight back. Rewriting each backup is often impractical; a common engineering approach is a bounded backup lifetime plus a re-delete step on restore. How long backups may be kept is a policy decision to write down.",
        topic="retention", level=3),
    mcq("A team's dataset snapshots are immutable by design. A user's rows are in 14 snapshots, and the team has decided to erase them. How can that be done without giving up the idea of immutable versions?",
        ["Write cleaned replacement versions, or destroy a per-user encryption key, and retire the old versions",
         "It cannot be done: a snapshot that is immutable can be neither changed nor removed, whatever the team decides",
         "Edit the 14 snapshots in place, and keep their version IDs and hashes exactly as they were before the edit",
         "Delete the 14 pointer files from Git, which also removes the data they point to from remote storage"], 0,
        "Immutable means \"never edited\", not \"never retired\".",
        "Immutability is the team's own engineering rule: a version can be replaced and removed without ever being edited, as long as the team records which version replaced which. If each user's rows are encrypted with that user's own key, destroying the key makes them unreadable in every copy. In-place edits cannot keep the old hashes, and deleting pointers leaves the bytes in storage. The price is that results on the retired versions can no longer be reproduced exactly, which should be recorded.",
        topic="retention", level=4),
    out("""import hashlib
def chain(entries):
    prev, out = "", []
    for e in entries:
        prev = hashlib.sha256((prev + e).encode()).hexdigest()
        out.append(prev)
    return out
a = chain(["register v1", "promote v1", "delete v1"])
b = chain(["register v1", "promote v2", "delete v1"])
print(a[0] == b[0], a[1] == b[1], a[2] == b[2])""",
        ["True False False", "True False True", "True True True", "False False False"], 0,
        "Each entry's hash is computed from the entry and from the previous hash.",
        "The first entries match. The altered second entry gets a new hash, and because every later hash includes the one before it, the third differs too, although its text is the same. Changing history changes everything after it, so tampering is detectable.",
        question="An audit log in which each entry's hash includes the previous entry's hash. One middle entry is altered. What does this print?",
        diagram="""
 h1 = hash(entry1)
 h2 = hash(h1 + entry2)
 h3 = hash(h2 + entry3)

 change entry2  ->  h2 changes  ->  h3 changes""",
        topic="retention", level=4),
    mcq("A bank's credit model declined a loan in 2023. In 2025 the customer disputes the decision. What must have been kept for the bank to explain it?",
        ["The model version that was live then, its lineage, and the inputs and output recorded for that request",
         "Only the current model, so that the same customer can be scored again today and the two results compared",
         "Only the model's accuracy at the time it was trained, which shows that the decision was probably right",
         "Nothing: a model's past decisions cannot be explained afterwards, so keeping old versions has no use here"], 0,
        "Today's model is not the one that made the decision.",
        "Explaining an old decision needs the model that made it (found through the record of which version was live when), its lineage (data snapshot, code, configuration) and what it was shown. This is why retention for a decision-making model follows how long its decisions can be questioned, and why it has to be weighed against deleting data early.",
        topic="retention", level=4),
]
