from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-pipelines"

TOPICS = [
    ("why-pipelines", "Why pipelines beat notebooks run by hand"),
    ("dags", "DAGs and dependencies"),
    ("idempotency", "Idempotent steps and retries"),
    ("caching", "Caching and incremental runs"),
    ("scheduling", "Scheduling, backfills and late-arriving data"),
    ("validation", "Data validation gates between steps"),
    ("sklearn-pipeline", "scikit-learn Pipeline and ColumnTransformer against leakage"),
    ("feature-stores", "Feature stores: offline and online"),
    ("point-in-time", "Point-in-time correctness"),
    ("orchestrators", "Orchestration tools at a glance"),
]

LESSONS = {
    "why-pipelines": lesson(
        "A notebook is good for exploring. For work that must be repeated every week, it is fragile: "
        "the result depends on which cells a person ran, and in what order. A pipeline removes the person.",
        ["A pipeline is a list of steps (load, clean, build features, train, evaluate) that a machine can run from start to finish with no manual action.",
         "A notebook keeps variables in memory between cells. Run a cell twice, or out of order, and the result changes with no error shown. This is called hidden state.",
         "A pipeline step works like a function: all it needs is passed in and all it produces is written out, so the same data gives the same result on any machine.",
         "Because steps are separate, a pipeline can be scheduled, retried from the step that failed, tested step by step and reviewed like any other code.",
         "The only fair test of a notebook is a restart followed by a run from the top. A pipeline does that on every run."],
        example="""
prices = [100, 200]
prices = [p * 100 for p in prices]   # rupees to paise
prices = [p * 100 for p in prices]   # cell run again
print(prices)                        # [1000000, 2000000]

def to_paise(rupees):                # a step: in -> out
    return [r * 100 for r in rupees]
print(to_paise([100, 200]))          # [10000, 20000]
print(to_paise([100, 200]))          # [10000, 20000]
""",
        trap="\"It ran fine in my notebook.\" The notebook's memory still held values from cells run earlier, edited or "
             "deleted. A fresh run from the top can give a different number, or fail."),
    "dags": lesson(
        "Steps depend on each other: you cannot train before you clean. Drawing those dependencies as a graph "
        "tells a machine what order to use and which steps can run at the same time.",
        ["A DAG is a directed acyclic graph: steps are the nodes, each arrow means \"this must finish before that\", and no path ever loops back.",
         "If B needs A, then A is upstream of B and B is downstream of A.",
         "A valid run order (a topological order) puts every step after all the steps it depends on. There is often more than one valid order.",
         "Steps that do not depend on each other, directly or through other steps, can run in parallel. The total time is then the longest path, not the sum of all steps.",
         "A loop (A needs B and B needs A) has no valid order, so pipeline tools refuse to run it."],
        example="""
from graphlib import TopologicalSorter
dag = {"clean": {"load"}, "train": {"clean"},
       "report": {"train"}}          # step: what it needs
order = list(TopologicalSorter(dag).static_order())
print(order)   # ['load', 'clean', 'train', 'report']
""",
        trap="Leaving out a dependency because \"it always runs in that order anyway\". The order you saw was luck. "
             "Once tasks run in parallel, a step can start before the file it reads has been written."),
    "idempotency": lesson(
        "Steps fail: a network call times out, a machine restarts. The usual cure is to run the step again, "
        "which is only safe if a second run does not add a second copy of the work.",
        ["A step is idempotent when running it twice leaves the same result as running it once. A lift button is idempotent: pressing it again changes nothing.",
         "Appending rows is not idempotent: a rerun adds the same rows again and totals double. Writing by key (an upsert) or replacing the whole day's partition is.",
         "A retry helps with a transient failure such as a timeout. It cannot fix a bug: wrong code fails the same way on every attempt.",
         "A crash in the middle of a write can leave half an output. Write to a temporary place and publish it in one final move, so readers see all of it or none.",
         "A step that acts on the outside world (sends an email, charges a card) needs an idempotency key: an ID the receiver uses to ignore a repeat."],
        example="""
appended, upserted = [], {}
for attempt in range(2):             # the step runs twice
    appended.append(("03-01", 500))
    upserted["03-01"] = 500          # keyed by day
print(len(appended), len(upserted))  # 2 1
print(sum(t for _, t in appended))   # 1000  doubled revenue
""",
        trap="Adding retries to a step that appends. The pipeline goes green on the second attempt, and the table now "
             "holds some rows twice. Make the step idempotent first, then retry it."),
    "caching": lesson(
        "Re-running every step each time wastes hours. If nothing that affects a step has changed, "
        "its saved output is still right, and the step can be skipped.",
        ["Caching a step means saving its output and reusing it when the step is asked to do exactly the same work again.",
         "\"The same work\" is decided by a cache key: a hash of everything that changes the output, which means the input data, the parameters and the step's code version.",
         "A change to one step changes its output, so every step downstream of it gets a new key and runs again. Steps on other branches stay cached.",
         "An incremental run processes only new or changed data, for example only the days that have no output yet, in place of the whole history.",
         "Caching assumes the step is deterministic. A step that reads the clock, an unseeded random number or a \"latest\" table can return a stale answer from the cache."],
        example="""
import hashlib
def cache_key(code_version, params, data):
    raw = repr((code_version, params, data)).encode()
    return hashlib.sha256(raw).hexdigest()[:8]
a = cache_key("v1", {"k": 5}, [1, 2, 3])
b = cache_key("v1", {"k": 5}, [1, 2, 3])
c = cache_key("v2", {"k": 5}, [1, 2, 3])
print(a == b)   # True   reuse the saved output
print(a == c)   # False  code changed, run again
""",
        trap="Building the key from the inputs only. After you fix a bug in the step, the inputs are unchanged, "
             "so the cache hands back the old, buggy output and the fix appears to do nothing."),
    "scheduling": lesson(
        "Production pipelines run on a timetable, and data does not always arrive on time. "
        "A well-written step can be run for any past day and give the right answer for that day.",
        ["A schedule runs a pipeline automatically at fixed times, such as every night at 2 am. Each run covers one period of data, usually the one that just ended.",
         "A backfill runs the pipeline for past periods: days missed during an outage, or all of history after the logic changed.",
         "A step should take the period it covers as a parameter and never read the wall clock. Then a backfill of 1 March really processes 1 March.",
         "Event time is when something happened. Processing time is when the pipeline received it. Late data has an event time inside a period that was already processed.",
         "Late data is handled by waiting longer before a run, or by re-processing the last few days on every run. Both trade fresher results against complete ones."],
        example="""
from datetime import date, timedelta
def run(logical_day):                # day this run covers
    return "sales/" + logical_day.isoformat()
start = date(2025, 3, 1)
for i in range(3):                   # backfill 3 days
    print(run(start + timedelta(days=i)))
# sales/2025-03-01
# sales/2025-03-02
# sales/2025-03-03
""",
        trap="Calling `date.today()` inside a step. A normal nightly run looks fine, but a backfill of thirty old days "
             "processes today thirty times and never touches the days you asked for."),
    "validation": lesson(
        "A step can finish without any error and still hand over rubbish: an empty file, a column of nulls. "
        "A validation gate checks the data itself before the next step may use it.",
        ["A validation gate is a step that tests the data against rules and stops the pipeline when a rule fails. No error from the previous step only proves the code ran.",
         "Common rules are schema (the expected columns and types), nulls, allowed ranges, unique keys, and a row count close to what recent runs produced.",
         "Put a gate where data enters the pipeline and before any expensive or public step, such as training or publishing a table.",
         "Failing loudly is the point. A stopped pipeline keeps yesterday's good output in place; a pipeline that carries on publishes the bad data.",
         "Not every rule should block. Rules that mean \"this data is unusable\" stop the run; softer ones raise a warning for a person to read."],
        example="""
import pandas as pd
df = pd.DataFrame({"user_id": [1, 2, 2],
                   "amount": [250.0, None, 90.0]})
checks = {
    "has rows": len(df) > 0,
    "no null amount": bool(df["amount"].notna().all()),
    "unique user_id": bool(df["user_id"].is_unique),
}
failed = [name for name, ok in checks.items() if not ok]
print(failed)   # ['no null amount', 'unique user_id']
# A gate raises an error here, so training never starts.
""",
        trap="Quietly dropping the rows that fail so the run stays green. The bad rows are rarely a random sample "
             "(often one city, one app version), so the data that is left is biased and nobody was told."),
    "sklearn-pipeline": lesson(
        "Scaling, filling gaps and encoding all learn numbers from data. If they learn from the test rows too, "
        "your test score is too good. A scikit-learn `Pipeline` makes the safe way the easy way.",
        ["Data leakage means information that will not be available at prediction time, such as the test rows or the answer itself, helped to build the model.",
         "A `Pipeline` chains preprocessing steps and a final model into one object. `pipe.fit(X_train, y_train)` fits every step on the training rows only.",
         "`pipe.predict(X_new)` only applies the already-fitted steps to new rows. Nothing is learned again, so a test row is scaled with the training mean.",
         "A `ColumnTransformer` sends different columns to different transformers, such as scaling numbers and one-hot encoding categories. Unlisted columns are dropped by default.",
         "Passed to `cross_val_score`, a Pipeline is refitted inside every fold, so the held-out part never shapes the preprocessing."],
        example="""
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
X_train = np.array([[1.0], [2.0], [3.0]])
y_train = np.array([10.0, 20.0, 30.0])
pipe = make_pipeline(StandardScaler(), LinearRegression())
pipe.fit(X_train, y_train)           # scaler learns 2.0
print(pipe[0].mean_[0])              # 2.0
pred = pipe.predict(np.array([[4.0]]))
print(round(float(pred[0]), 1))      # 40.0
""",
        trap="Scaling or selecting features on the whole dataset first and splitting afterwards. The test rows already "
             "shaped the preprocessing, so the score is too optimistic. Split first, then fit."),
    "feature-stores": lesson(
        "A feature is an input column for a model, such as \"orders in the last 30 days\". A feature store "
        "computes features once and gives the same values to training and to the live service.",
        ["A feature store is a shared system that holds feature definitions and their values, so teams reuse a feature without rewriting its logic.",
         "The offline store keeps the full history of every feature, with timestamps. It is large and slow to query, and is used to build training sets.",
         "The online store keeps only the latest value per key (per user, per product). It answers one lookup in milliseconds, for live predictions.",
         "Training-serving skew is when training and serving compute \"the same\" feature in different ways. One shared definition removes that cause.",
         "Online values are refreshed from time to time, so they can be stale. How fresh a feature must be decides whether a nightly load is enough."],
        example="""
offline = [("u1", "01-01", 2), ("u1", "01-10", 7),
           ("u2", "01-03", 4)]       # full history
online = {}
for user, day, orders in offline:    # oldest first
    online[user] = orders            # latest value per key
print(len(offline), len(online))     # 3 2
print(online["u1"])                  # 7
""",
        trap="Writing the feature once in SQL for training and again in the API code for serving. The two versions "
             "drift apart (one treats a null as 0, the other skips it) and the model gets inputs it never trained on."),
    "point-in-time": lesson(
        "A training row describes a moment in the past. Its features must be the values that were known at that "
        "moment, not the ones in the table today. Getting this wrong is the commonest leak in production ML.",
        ["Point-in-time correctness means each training row is joined to the feature values that were available at that row's own timestamp, never later ones.",
         "Using a later value is leakage: the model learns from the future, scores very well offline and then disappoints on live traffic.",
         "The join that does this is an as-of join: for each label row, take the latest feature row at or before the label's time. In pandas it is `pd.merge_asof`.",
         "`merge_asof` needs both tables sorted by the time column. If no feature row is early enough, the result is a missing value, which is the honest answer.",
         "The time that matters is when a value became available to the system, which can be later than the event it describes."],
        example="""
import pandas as pd
d = pd.to_datetime
feat = pd.DataFrame({"ts": d(["2025-01-01", "2025-01-10"]),
                     "user": [1, 1], "orders": [2, 7]})
lab = pd.DataFrame({"ts": d(["2025-01-05"]), "user": [1]})
j = pd.merge_asof(lab, feat, on="ts", by="user")
print(int(j["orders"][0]))   # 2  known on 5 Jan
# The 10 Jan value (7) did not exist yet on 5 Jan.
""",
        trap="Joining labels to the current feature table by key only (`merge` on user). Every past row then gets "
             "today's value, which may include what happened after the event you are trying to predict."),
    "orchestrators": lesson(
        "An orchestrator is the program that runs your pipeline: it starts each step at the right time and in "
        "the right order, and it remembers what happened. The popular ones share more than they differ.",
        ["An orchestrator starts tasks when their upstream tasks have succeeded, retries failures, and keeps the status and logs of every run.",
         "Airflow, Prefect and Kubeflow Pipelines all have the same core: tasks, dependencies between them, a schedule or trigger, retries and a run history you can inspect.",
         "They differ mainly in how you write the workflow and where a task runs. In Kubeflow Pipelines each step normally runs in its own container on Kubernetes.",
         "Plain cron can start a script on time, but it knows nothing about dependencies, retries, backfills or which run failed.",
         "Tasks should hand each other a reference, such as a file path or a table name, and keep the heavy data in storage."],
        example="""
What you write (in any of the three tools):
  tasks         load, clean, train, evaluate
  dependencies  load -> clean -> train -> evaluate
  schedule      every day at 02:00
  retries       2 per task, 5 minutes apart

What the orchestrator does:
  starts each task when the tasks before it succeed,
  retries failures, skips what depends on a failed task,
  and keeps the status and logs of every run.
""",
        lang="text",
        trap="Choosing the heaviest tool first. Three nightly scripts on one machine do not need a Kubernetes cluster. "
             "Start from what the steps need (isolation, GPUs, scale) and what the team can operate."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ why-pipelines
    mcq("In machine learning, what is a pipeline?",
        ["A set of steps with defined inputs and outputs that a machine runs from start to finish",
         "A single very large notebook that one person runs cell by cell, from the top to the bottom",
         "A faster kind of model that can be trained without any labelled training data",
         "A chart that shows how a model's accuracy changed from one training run to the next"], 0,
        "Think of an assembly line: each station does one job and passes the result on.",
        "A pipeline splits the work into steps that run in a fixed order without a person in the middle. That is what makes the work repeatable.",
        analogy="An assembly line in a factory: each station does one job on what the previous station handed over.",
        topic="why-pipelines", level=1),
    out("""features = ["age", "income"]
# a notebook cell that adds one engineered column ...
features = features + ["age_squared"]
# ... gets run a second time by mistake
features = features + ["age_squared"]
print(len(features))""",
        ["4", "3", "2", "TypeError"], 0,
        "The second run starts from what the first run left in memory.",
        "The cell rebuilds `features` from its current value, so running it twice adds `age_squared` twice: 2 -> 3 -> 4 names, one of them a duplicate. No error appears. This is the hidden-state problem of notebooks.",
        topic="why-pipelines", level=1),
    tf("A notebook whose cells were run out of order can show results that a fresh run from top to bottom would not reproduce.", True,
       "Variables stay in memory after a cell runs.",
       "The notebook's memory holds whatever the cells left behind, including cells run twice, edited or deleted. Restarting and running from the top is the only fair test.",
       diagram="""
 written order :  cell 1 -> cell 2 -> cell 3
 run order     :  cell 1 -> cell 3 -> cell 2 -> cell 3

 memory now holds a state no fresh run would produce""",
       topic="why-pipelines", level=1),
    mcq("A data scientist retrains a model every Monday by opening a notebook and running the cells. Which problem does turning it into a pipeline solve most directly?",
        ["The result no longer depends on a person running every cell in the right order",
         "The model becomes more accurate, because a pipeline trains it with better algorithms",
         "The training data no longer needs cleaning, because a pipeline accepts raw data",
         "The code no longer needs version control, because the pipeline keeps its own copy"], 0,
        "What can go wrong when a human repeats twelve manual actions every week?",
        "A pipeline does not change the maths. It removes the manual actions, so each run is the same sequence with recorded settings, and it can run when the person is on leave.",
        analogy="A recipe written down so that anyone can cook the dish, compared with a dish only one cook can make from memory.",
        topic="why-pipelines", level=2),
    fill("A well-built pipeline step receives its data through explicit ____ and writes explicit outputs, so it does not rely on variables left in memory by earlier code.",
         "inputs",
         "The opposite of outputs.",
         "Explicit inputs and outputs make a step a plain function of what it was given. That is why it can be tested alone, cached and re-run on another machine.",
         topic="why-pipelines", level=2),
    mcq("You are splitting a training notebook into pipeline steps. Which split is the most useful?",
        ["A handful of steps at natural boundaries, such as ingest, validate, features, train and evaluate",
         "One step that contains the whole notebook, so that nothing can ever run out of order or be skipped",
         "One step per line of code, so that every single line can be retried and cached on its own",
         "Two steps: one that does everything with pandas and one that does everything with scikit-learn"], 0,
        "A step boundary is useful where you would want to retry, cache or inspect the result.",
        "One giant step cannot be retried or cached in parts. Hundreds of tiny steps add overhead for starting each one and passing data between them. Split where an output is worth saving and checking.",
        diagram="""
 too coarse :  [ everything ]
 too fine   :  [a]->[b]->[c]->[d]->[e]->[f]->[g]->...
 useful     :  [ingest]->[validate]->[features]
                              ->[train]->[evaluate]""",
        topic="why-pipelines", level=3),
    mcq("A team takes a one-hour training notebook, wraps it unchanged in a single task and schedules it nightly. What have they gained, and what is still missing?",
        ["It runs on time without a person, but a failure in minute 55 restarts from zero and no part can be cached",
         "Nothing has been gained, because a scheduled notebook behaves exactly like one that is run by hand",
         "Everything a pipeline offers, because the scheduler splits the notebook into steps automatically",
         "Protection against data leakage, because code that runs on a schedule cannot see the test set"], 0,
        "Scheduling and step structure are two separate benefits.",
        "Automation removes the manual run, which is real progress. The benefits that come from separate steps (retry from the failed step, caching, gates between steps, parallel branches) need the work to be split.",
        topic="why-pipelines", level=4),

    # ------------------------------------------------------------------ dags
    mcq("A pipeline is often drawn as a DAG, a directed acyclic graph. What do \"directed\" and \"acyclic\" mean here?",
        ["Each arrow points one way, and following the arrows never leads back to the start",
         "Every step is connected to every other step by arrows that point in both directions",
         "The steps always form one straight line, so the graph can never branch or join",
         "The graph is drawn again in a random order every time the pipeline is run"], 0,
        "Directed = arrows. Acyclic = no cycles.",
        "Each arrow runs from a step to the step that needs it, and the lack of loops guarantees that some step can always go first. Branches and joins are allowed; loops are not.",
        diagram="""
 load --> clean --> features --> train
             \\                     ^
              +----> stats --------+

 arrows go one way; no path returns to its start""",
        topic="dags", level=1),
    out("""from graphlib import TopologicalSorter
# each step lists the steps it needs first
dag = {"train": {"clean"}, "clean": {"load"},
       "evaluate": {"train"}}
print(list(TopologicalSorter(dag).static_order()))""",
        ["['load', 'clean', 'train', 'evaluate']",
         "['train', 'clean', 'evaluate', 'load']",
         "['evaluate', 'train', 'clean', 'load']",
         "['clean', 'evaluate', 'load', 'train']"], 0,
        "Which step needs nothing? It goes first.",
        "A topological order puts every step after the steps it depends on. `load` needs nothing, `clean` needs `load`, `train` needs `clean`, `evaluate` needs `train`. The order the dict was written in does not matter.",
        topic="dags", level=1),
    fill("In a pipeline, `clean` must finish before `train` can start. So `clean` is upstream of `train`, and `train` is ____ of `clean`.",
         "downstream",
         "Think of a river: water flows from upstream to here.",
         "Upstream steps run earlier and feed later ones. Downstream steps depend on them, so a failure upstream blocks everything downstream of it.",
         topic="dags", level=1),
    tf("A DAG with several steps always has exactly one valid order in which the steps can run.", False,
       "What about two steps that do not depend on each other?",
       "Steps with no dependency between them can run in either order, or at the same time. Only a pure chain (A -> B -> C) has a single valid order.",
       analogy="Getting dressed: socks must come before shoes, but socks and shirt can go on in either order.",
       topic="dags", level=2),
    out("""from graphlib import TopologicalSorter
dag = {"join": {"users", "orders"}, "train": {"join"}}
ts = TopologicalSorter(dag)
ts.prepare()
while ts.is_active():
    ready = sorted(ts.get_ready())   # all steps that can start now
    print(ready)
    ts.done(*ready)""",
        ["['orders', 'users']\n['join']\n['train']",
         "['orders']\n['users']\n['join']\n['train']",
         "['join', 'orders', 'users']\n['train']",
         "['train']\n['join']\n['orders', 'users']"], 0,
        "Each printed line is a group whose dependencies are all finished.",
        "`users` and `orders` need nothing, so both are ready at once and can run in parallel. `join` becomes ready only when both are done, and `train` after `join`.",
        topic="dags", level=2),
    mcq("In this DAG, which two steps can safely run at the same time?",
        ["`clean_users` and `clean_orders`",
         "`load` and `clean_users`",
         "`clean_orders` and `join`",
         "`join` and `train`"], 0,
        "Look for two steps where neither is upstream of the other.",
        "Both cleaning steps need only `load` and do not need each other. Every other pair has an arrow path between the two steps, so one must wait for the other.",
        lang="text", code="""
            +--> clean_users ---+
 load ------+                   +--> join --> train
            +--> clean_orders --+""",
        topic="dags", level=2),
    out("""from graphlib import TopologicalSorter
dag = {"features": {"clean"}, "clean": {"features"}}
print(list(TopologicalSorter(dag).static_order()))""",
        ["CycleError", "['clean', 'features']", "['features', 'clean']", "[]"], 0,
        "`features` needs `clean`, and `clean` needs `features`. Which one goes first?",
        "Neither step can go first, so there is no valid order and `graphlib` raises `CycleError`. Orchestrators reject such a graph in the same way. The fix is to break the loop, usually by splitting one step in two.",
        topic="dags", level=3),
    out("""dag = {"load": [], "clean": ["load"], "stats": ["load"],
       "train": ["clean"], "report": ["train", "stats"]}
dirty = {"clean"}              # this step's code changed
for task in dag:               # listed in a valid run order
    if any(p in dirty for p in dag[task]):
        dirty.add(task)
print(sorted(dirty))""",
        ["['clean', 'report', 'train']",
         "['clean']",
         "['clean', 'load', 'report', 'stats', 'train']",
         "['clean', 'train']"], 0,
        "A change flows downstream only.",
        "Everything downstream of `clean` must run again: `train` reads its output and `report` reads `train`. `load` is upstream and `stats` is on another branch, so both keep their old results.",
        question="A step's code changed. Which steps does this mark for a rerun?",
        diagram="""
 load --> clean --> train --> report
   \\                            ^
    +-----> stats --------------+""",
        topic="dags", level=3),
    out("""from graphlib import TopologicalSorter
dag = {"a": [], "b": [], "c": ["a", "b"], "d": ["c"]}
mins = {"a": 10, "b": 30, "c": 5, "d": 20}
end = {}
for t in TopologicalSorter(dag).static_order():
    end[t] = mins[t] + max([end[p] for p in dag[t]], default=0)
print(sum(mins.values()), max(end.values()))""",
        ["65 55", "65 65", "55 65", "65 35"], 0,
        "`a` and `b` can run side by side; `c` waits for the slower one.",
        "Run one after another, the steps take 10 + 30 + 5 + 20 = 65 minutes. With `a` and `b` in parallel, `c` starts at minute 30, so the run ends at 30 + 5 + 20 = 55. The longest path (the critical path) sets the time, so speeding up `a` would gain nothing.",
        question="The steps take the minutes shown and enough workers are free. What does this print (total work, then finish time)?",
        diagram="""
 a (10 min) --+
              +--> c (5 min) --> d (20 min)
 b (30 min) --+""",
        topic="dags", level=3),
    mcq("A pipeline has run correctly for months on one worker. After the team allows four tasks to run at once, `train` sometimes fails with \"features.parquet not found\", and a rerun usually passes. What is the most likely cause?",
        ["`train` reads a file that `build_features` writes, but that dependency was never declared",
         "Running tasks in parallel corrupts files on disk, so parallelism should be switched off again",
         "The DAG contains a hidden cycle that only shows up when four workers are used at once",
         "The file is too large to be read while other tasks are using the CPU and the disk"], 0,
        "With one worker, tasks ran in some fixed order even where no arrow required it.",
        "The single worker happened to run `build_features` first, which hid the missing arrow; with four workers the two tasks can start together. A DAG only guarantees the orderings you declare. Declare every real dependency; turning parallelism off would only hide the bug again.",
        diagram="""
 declared:   load --> build_features
             load --> train          (no arrow between them)

 real need:  load --> build_features --> train""",
        topic="dags", level=4),

    # ------------------------------------------------------------------ idempotency
    mcq("What does it mean for a pipeline step to be idempotent?",
        ["Running it again with the same input leaves the same result as running it once",
         "It can never fail, whatever input it is given, so it never needs a retry",
         "It runs faster the second time, because its results from the first run are kept in memory",
         "It may only ever be run once, and any second run is blocked by the scheduler"], 0,
        "Pressing a lift button that is already lit.",
        "An idempotent step can be repeated without piling up extra effects. That is what makes reruns and retries safe.",
        analogy="Pressing the lift call button five times still calls one lift. Pressing 'Pay' five times on a checkout page with no such protection can charge you five times.",
        topic="idempotency", level=1),
    out("""rows = []      # a table written with append
table = {}     # a table written with upsert (keyed by day)

def load(day, total):
    rows.append((day, total))
    table[day] = total

for attempt in range(3):       # the step is retried
    load("2025-01-01", 500)
print(len(rows), len(table))""",
        ["3 1", "1 1", "3 3", "1 3"], 0,
        "Append adds a row every time. Writing to a key replaces what was there.",
        "Three runs append three copies of the same row, but the keyed write keeps one entry for the day. Append is not idempotent; an upsert (insert, or update if the key exists) is.",
        topic="idempotency", level=1),
    tf("If a step fails because of a bug in its code, retrying it three times will usually make it succeed.", False,
       "Does the bug go away between attempts?",
       "Retries help with transient failures such as a network timeout or a busy database. A bug fails the same way on every attempt, so the code has to be fixed.",
       topic="idempotency", level=1),
    out("""store = {}
def write(day, rows, mode):
    if mode == "append":
        store.setdefault(day, []).extend(rows)
    else:                       # overwrite the whole partition
        store[day] = list(rows)

write("03-02", [50, 50], "append")
write("03-02", [50, 50], "append")      # the rerun
print(sum(store["03-02"]))
write("03-02", [50, 50], "overwrite")   # rerun again
print(sum(store["03-02"]))""",
        ["200\n100", "100\n100", "200\n200", "200\n300"], 0,
        "A partition here is all the rows of one day.",
        "The appending rerun doubles the day's total to 200. Replacing the whole partition gives 100 however many times it runs, and it even repairs the earlier duplicate.",
        topic="idempotency", level=2),
    mcq("Which of these daily steps is idempotent as written?",
        ["Delete the rows for the run's date from the target table, then insert that date's fresh rows",
         "Insert that date's rows into the target table with a plain INSERT statement on every run",
         "Add the day's order count to a running total that is stored in a single cell of a table",
         "Send a reminder email to every customer who appears in that date's input file"], 0,
        "Run each one twice in your head and compare with running it once.",
        "Delete-then-insert for one date leaves the same rows however often it runs. A plain insert duplicates rows, the running total is increased twice, and the customers get two emails.",
        analogy="Setting an alarm for 6:00 twice still leaves one alarm at 6:00. Adding Rs 100 to a wallet twice adds Rs 200.",
        topic="idempotency", level=2),
    fill("A write that inserts a row when its key is new and updates the existing row when the key is already there is called an ____.",
         "upsert",
         "A blend of the words 'update' and 'insert'.",
         "Because an upsert is keyed, writing the same row again changes nothing. It is the standard way to make a load step safe to rerun.",
         topic="idempotency", level=2),
    tf("A step that writes its output to a path containing the current clock time, such as `out/run_<now>.csv`, is idempotent, because it never overwrites anything.", False,
       "Rerun it. How many output files are there now?",
       "Every rerun creates one more file, so readers of the folder see the data twice. Name outputs after the period the run covers (`out/2025-03-01.csv`), so a rerun replaces the earlier attempt.",
       topic="idempotency", level=2),
    out("""balance = 0
seen = set()
def apply(event_id, amount):
    global balance
    if event_id in seen:        # already processed
        return
    seen.add(event_id)
    balance += amount

for event in [("e1", 100), ("e2", 50), ("e1", 100)]:
    apply(*event)
print(balance)""",
        ["150", "250", "100", "50"], 0,
        "The third event is a repeat delivery of the first.",
        "`balance += amount` alone is not idempotent. Remembering the IDs already handled turns the repeat of `e1` into a no-op, so the balance is 100 + 50 = 150.",
        topic="idempotency", level=3),
    mcq("A step writes a large table straight into `features/2025-03-01/` and crashes halfway. The next step, started later by a retry of the whole run, finds files in the folder and trains on them. Which change prevents this?",
        ["Write the table to a temporary location, then move it to the final path in one last step",
         "Give the step more retries, so that sooner or later one attempt writes the whole table",
         "Make the next step sleep for ten minutes before it reads the folder, so the write can finish",
         "Write the table as many smaller files, so that fewer of them are lost when a crash happens"], 0,
        "The reader must never be able to see a half-written output.",
        "With an atomic publish (write elsewhere, then one rename, or a success marker written last), a crash leaves nothing at the final path. Retries and sleeps do not tell the reader whether the output is complete.",
        diagram="""
 unsafe:  step --writes--> final/    (crash = half a table)

 safe:    step --writes--> tmp/
          tmp/ --one move--> final/    (all or nothing)""",
        topic="idempotency", level=3),
    mcq("A nightly step calls a payment provider to issue refunds, then records them in your database. The call succeeds, the database write times out, and the orchestrator retries the step. How do you stop customers being refunded twice?",
        ["Send a stable idempotency key with each refund, such as the refund's own ID, so a repeat is ignored",
         "Remove retries from every step of the pipeline, so that no call can ever be made twice",
         "Wrap the provider call and the database write in one database transaction, so both roll back together",
         "Retry only after a much longer delay, so that the provider has had time to finish the first call"], 0,
        "Your database cannot roll back something that happened in another company's system.",
        "A database transaction does not cover an external call, and a timeout does not tell you whether the call took effect. The receiver has to be able to detect a repeat, which is what an idempotency key is for. Dropping retries only turns duplicates into missed refunds.",
        analogy="A cheque carries a number, so a bank can spot the same cheque being presented a second time and refuse to pay it again.",
        topic="idempotency", level=4),
    mcq("A message queue promises at-least-once delivery: after a crash, a message may be delivered again. Your step updates a customer's feature row for each message, and each message must take effect exactly once. Which design achieves that?",
        ["Keep at-least-once delivery and make the update idempotent, so a repeat changes nothing",
         "Switch to at-most-once delivery, so that no message can ever be seen twice by the step",
         "Acknowledge each message before processing it, so that the queue never needs to redeliver it",
         "Process all the messages on a single worker, so that duplicates have no way to appear"], 0,
        "You can lose work, or you can repeat it. Which of the two can be made harmless?",
        "At-most-once delivery, and acknowledging before the work is done, lose messages when a crash comes at the wrong moment. A repeat can be made harmless with an idempotent write (for example, skip a message ID that was already applied), so at-least-once plus idempotency gives the effect of exactly once. One worker can still crash and be sent the message again.",
        diagram="""
 queue --msg 7--> worker   (crashes before confirming)
 queue --msg 7--> worker   (delivered again)

 "msg 7" is already applied: the second delivery is skipped""",
        topic="idempotency", level=4),

    # ------------------------------------------------------------------ caching
    mcq("What does it mean to cache a pipeline step?",
        ["Save the step's output and reuse it when the step is asked to do the same work again",
         "Run the step twice on every run and keep whichever result came back faster",
         "Keep the step's code loaded in memory so that it starts sooner on the next run",
         "Delete the step's output as soon as the next step has finished reading it"], 0,
        "Why cook again if the same dish is already in the fridge?",
        "If nothing that affects a step has changed, its old output is still correct, so the pipeline can skip the work and reuse the saved result.",
        analogy="Yesterday's dal in the fridge: if the recipe and the ingredients are the same, you reheat it. If either changed, you cook again.",
        topic="caching", level=1),
    out("""done = {"03-01", "03-02", "03-03"}
available = ["03-01", "03-02", "03-03", "03-04", "03-05"]
todo = [day for day in available if day not in done]
print(todo)""",
        ["['03-04', '03-05']",
         "['03-01', '03-02', '03-03']",
         "['03-01', '03-02', '03-03', '03-04', '03-05']",
         "[]"], 0,
        "Which days have no output yet?",
        "An incremental run works only on what is new. Three days are already processed, so two are left. Processing all five again would repeat work that is already done.",
        question="A daily job records the days it has already processed. What does it pick up on this run?",
        topic="caching", level=1),
    tf("If a deterministic step gets the same input data, the same parameters and the same code as last time, reusing its saved output gives the same result as running it again.", True,
       "Deterministic means the same inputs always give the same output.",
       "That is the whole basis of caching: when nothing that affects the output has changed, the saved output is still the right answer.",
       topic="caching", level=1),
    out("""import hashlib
cache, runs = {}, 0
def step(data, scale):
    global runs
    raw = repr((data, scale)).encode()
    key = hashlib.sha256(raw).hexdigest()
    if key not in cache:
        runs += 1
        cache[key] = sum(data) * scale
    return cache[key]
step([1, 2, 3], 2); step([1, 2, 3], 2); step([1, 2, 3], 3)
print(runs)""",
        ["2", "3", "1", "0"], 0,
        "The key is a hash of the data and the parameter together.",
        "The second call has the same data and the same `scale`, so its key matches and the saved result is reused. The third call changes `scale`, which changes the key, so the work runs again: 2 real runs.",
        question="How many times is the real work done?",
        topic="caching", level=2),
    mcq("A pipeline tool decides whether a step can be skipped by comparing a cache key. What should that key be built from?",
        ["Everything that can change the output: input data, parameters and the step's code version",
         "Only the name of the step, because a step with the same name always does exactly the same work",
         "Only the date of the run, because data and code can change at most once a day",
         "Only the size of the output file that the step produced on its previous run"], 0,
        "If any one of them changes, the old output may be wrong.",
        "A key that leaves something out gives false hits. The step name alone ignores new data; the date alone forces a rerun every day even when nothing changed.",
        analogy="A build tool such as `make`, or a Docker layer cache: a step is skipped only while its inputs and its instructions are unchanged.",
        topic="caching", level=2),
    fill("A nightly job that works only on the days added since its last run, and leaves the rest of the history untouched, is doing an ____ run.",
         "incremental",
         "It adds a small increment to what is already there.",
         "Incremental runs keep the cost proportional to the new data. A full run recomputes everything from the start.",
         topic="caching", level=2),
    out("""cache = {}
def run(data, fn):
    key = data                  # key = the input only
    if key not in cache:
        cache[key] = fn(data)
    return cache[key]

data = (1, 2, 3)
print(run(data, sum))
print(run(data, max))           # the step's code changed""",
        ["6\n6", "6\n3", "3\n3", "6\nKeyError"], 0,
        "What does the second call look up, and does it find something?",
        "The key ignores which code runs, so the second call finds the old entry and returns 6, where the new logic would give 3. A cache key must include the step's code version, or a bug fix silently has no effect.",
        topic="caching", level=3),
    out("""import hashlib
def key(*parts):
    text = "|".join(parts).encode()
    return hashlib.sha256(text).hexdigest()[:8]

clean_a = key("clean", "code-v1", "raw-jan")
clean_b = key("clean", "code-v2", "raw-jan")
train_a = key("train", "code-v1", clean_a)
train_b = key("train", "code-v1", clean_b)
print(clean_a == clean_b, train_a == train_b)""",
        ["False False", "False True", "True True", "True False"], 0,
        "The `train` key includes the key of the step it reads from.",
        "Changing the code of `clean` changes its key. `train` did not change, but its key is built from its input's key, so it changes too. A change upstream invalidates everything downstream of it.",
        question="Only the code of `clean` changed between run A and run B. What does this print?",
        diagram="""
 raw-jan --> clean (code changed) --> train
             new key                  new key""",
        topic="caching", level=3),
    tf("A step takes one argument, a table name, and reads whatever rows that table holds at the moment. Caching the step on that argument alone is safe.", False,
       "The argument is the same tomorrow. Is the table?",
       "The key never changes while the table's contents do, so a cache hit returns old data. The key has to capture the data itself (a snapshot ID, a partition date or a content hash), or the step should not be cached.",
       topic="caching", level=3),
    mcq("An incremental job computes `avg_basket_value` per user per day and appends only the newest day. On 1 June the team changes the definition to exclude cancelled orders, and deploys. What is true of the table on 10 June?",
        ["Days before 1 June hold the old definition and later days hold the new one",
         "The whole table follows the new definition, because the new code was deployed on 1 June",
         "The whole table still follows the old definition until someone triggers a full run",
         "The table holds only the days from 1 June, because a logic change clears incremental tables"], 0,
        "An incremental job never touches the days it has already written.",
        "Incremental runs save cost by leaving old partitions alone, which also means old logic stays in them, so one column now means two things. A model trained across 1 June sees a feature that jumps for no real reason. After a logic change, backfill the history (or version the feature).",
        diagram="""
 day:    ... 29 May  30 May  31 May | 1 Jun  2 Jun ...
 logic:      old     old     old    | new    new
                                    ^
                              deploy; nothing rewritten""",
        topic="caching", level=4),

    # ------------------------------------------------------------------ scheduling
    mcq("What does scheduling a pipeline mean?",
        ["Telling a system to start the pipeline by itself at set times, such as every night at 2 am",
         "Deciding which team member will start the pipeline by hand on each day of the week",
         "Making sure that the pipeline always finishes within a fixed number of minutes",
         "Sorting the pipeline's steps by how long each one takes, the shortest first"], 0,
        "Like an alarm that rings every morning without you setting it again.",
        "A schedule replaces \"someone remembers to run it\" with a timetable that a machine follows. Each run normally covers one period of data, such as one day.",
        topic="scheduling", level=1),
    mcq("A daily sales pipeline was down from 1 to 5 March. On 6 March an engineer runs it once for each of the five missed days. What is this called?",
        ["A backfill", "A rollback", "A cache hit", "A dry run"], 0,
        "The gaps in the past are being filled.",
        "A backfill runs a pipeline for past periods, either to fill gaps after an outage or to recompute history after the logic changed.",
        analogy="Coming back from a week's holiday and reading the seven newspapers that piled up, one day at a time.",
        topic="scheduling", level=1),
    tf("Event time is when something actually happened, and processing time is when the pipeline received the record. The two can differ.", True,
       "A phone with no network sends its data later.",
       "An order placed at 23:58 may reach the warehouse at 00:10 the next day. Which of the two times a job filters on decides which day that order is counted in.",
       diagram="""
 event time      : order placed    23:58 on 1 March
 processing time : record received 00:10 on 2 March""",
       topic="scheduling", level=1),
    mcq("Many schedulers accept cron syntax, where the five fields are minute, hour, day of month, month and day of week. When does this schedule run?",
        ["At 02:30 on every day of the week",
         "Every 30 minutes for 2 hours",
         "At 30 minutes past midnight on the 2nd of each month",
         "At 02:30 on weekdays only"], 0,
        "Read the fields left to right: minute first, then hour. A star means \"every\".",
        "Minute 30, hour 2, and every day of month, month and day of week: once a day at 02:30. Reading the first two fields in the wrong order is the usual slip.",
        code="30 2 * * *", lang="text",
        topic="scheduling", level=2),
    out("""from datetime import date, timedelta
start, end = date(2025, 2, 26), date(2025, 3, 2)
n = (end - start).days + 1
days = [start + timedelta(days=i) for i in range(n)]
print(len(days), days[-2].isoformat())""",
        ["5 2025-03-01", "4 2025-03-01", "5 2025-02-29", "6 2025-03-01"], 0,
        "Both ends are included, and 2025 is not a leap year.",
        "26, 27 and 28 February, then 1 and 2 March: five runs. Subtracting the dates gives 4, so the `+ 1` is needed to include both ends. Date arithmetic handles the month boundary for you.",
        question="A backfill must cover every day from 26 February to 2 March 2025. What does this print?",
        topic="scheduling", level=2),
    out("""from datetime import datetime, timedelta
run_at = datetime(2025, 3, 2, 0, 0)       # a daily run fires
start = run_at - timedelta(days=1)
print(start.date(), "to", run_at.date())""",
        ["2025-03-01 to 2025-03-02",
         "2025-03-02 to 2025-03-03",
         "2025-03-02 to 2025-03-02",
         "2025-02-28 to 2025-03-01"], 0,
        "At midnight, which day has just become complete?",
        "A daily batch can only process a day once that day is over. So this run, which fires at 00:00 on 2 March, covers 1 March: the interval that just ended, not the day the clock now shows. Some tools even label the run with the start of that interval.",
        question="This daily batch job fires at midnight and processes the day that has just ended. Which interval does it print?",
        diagram="""
 |------ 1 March ------|------ 2 March ------|
                       ^
                run fires here""",
        topic="scheduling", level=2),
    out("""ev = [(1, 1), (1, 2), (2, 2), (1, 3)]   # (event day, arrival day)

def day1_count(as_of_day):
    return sum(1 for e, a in ev if e == 1 and a <= as_of_day)

print(day1_count(1), day1_count(2), day1_count(3))""",
        ["1 2 3", "1 1 1", "3 3 3", "1 3 4"], 0,
        "Three events happened on day 1, but they did not all arrive on day 1.",
        "At the end of day 1 only one day-1 event had arrived. The others came on days 2 and 3. A job that ran once at the end of day 1 reports 1 for ever, unless day 1 is processed again later.",
        topic="scheduling", level=2),
    fill("A record whose event time falls inside a period that the pipeline has already processed is called ____ data.",
         "late",
         "It missed the run it belonged to.",
         "Late (or late-arriving) data comes from offline phones, slow partners and retries. A pipeline needs a rule for it: wait longer before running, re-process recent periods, or accept the gap knowingly.",
         analogy="A postcard posted on Monday and delivered on Thursday: it belongs to Monday's post, but turns up after Monday's bag was counted.",
         topic="scheduling", level=2),
    out("""from datetime import date
TODAY = date(2025, 6, 10)

def partition_a(logical_day):
    return TODAY.isoformat()
def partition_b(logical_day):
    return logical_day.isoformat()

days = [date(2025, 6, d) for d in (1, 2, 3)]   # a backfill
print(len({partition_a(d) for d in days}),
      len({partition_b(d) for d in days}))""",
        ["1 3", "3 3", "3 1", "1 1"], 0,
        "Version A ignores the day it was asked to process.",
        "Version A reads the clock, so all three backfill runs work on 10 June and the three old days are never processed. Version B uses the day the run covers (its logical date), so it touches three different partitions.",
        question="A backfill runs for 1, 2 and 3 June. How many different partitions does each version of the step work on?",
        topic="scheduling", level=3),
    out("""rows = [("09:00", "a"), ("09:05", "b")]   # (event time, id)
watermark = max(t for t, _ in rows)       # run 1 ends here
rows.append(("09:20", "c"))
rows.append(("09:02", "d"))               # arrives late
new = [i for t, i in rows if t > watermark]
print(watermark, new)""",
        ["09:05 ['c']", "09:05 ['c', 'd']", "09:20 ['c', 'd']", "09:05 ['d']"], 0,
        "Row `d` arrived after run 1, but what is its event time?",
        "Run 2 loads rows with an event time after 09:05. Row `d` arrived late with event time 09:02, which is below the mark, so it is skipped now and on every later run. Filter on arrival time, or re-read a lookback window.",
        question="Run 2 of an incremental load takes only rows newer than the highest event time seen so far. What does it print?",
        diagram="""
 event time:  09:00  09:02  09:05 | 09:20
 row       :    a     (d)     b   |   c
                                  ^ watermark
              (d) arrives after run 1""",
        topic="scheduling", level=3),
    mcq("A training job is scheduled for 03:00 because the upstream export \"always finishes by 02:30\". Twice a month the export is slow and the job trains on a half-written day. What is the sound fix?",
        ["Make the job depend on the export's confirmed completion (a success marker), not on a clock time",
         "Move the schedule from 03:00 to 04:00, to leave more room for the nights when the export is slow",
         "Add three retries to the training job, so that a bad night is simply tried again a little later",
         "Run the export twice every night, so that at least one of the two runs finishes on time"], 0,
        "A clock time is a guess about when the data will be ready.",
        "A later start only makes the failure rarer and delays every good day. Retries do not help, because training on partial data does not fail. Depending on the data itself (a task dependency on the export, or a success marker it writes last) is right on slow days and fast days alike.",
        topic="scheduling", level=3),
    mcq("About 2% of a day's events arrive up to 48 hours late. A daily feature job runs at 01:00 for the day before. Which statement describes the choice in front of the team correctly?",
        ["Wait 48 hours for complete but stale features, or run at 01:00 and re-process recent days later",
         "Late data can be ignored safely, because a 2% share is too small to change what any model learns",
         "Running the job every hour through the day removes the problem, because each run is small and quick",
         "Filtering on processing time in place of event time puts every late event back into the day it happened"], 0,
        "Think about what each option does to an event that turns up 40 hours after it happened.",
        "It is a trade of freshness against completeness against cost, and neither extreme is free: running early gives fresh numbers that are corrected later, for extra compute. Re-processing a three-day window computes each day about three times. The missing 2% is rarely random (often offline or rural users). Filtering on processing time just counts late events in the wrong day.",
        topic="scheduling", level=4),
    mcq("After fixing a bug you must backfill two years of a daily job (about 730 runs) that reads from the production orders database. Which plan is the safest?",
        ["Check that each run is idempotent and uses its logical date, then run a few days at a time",
         "Start all 730 runs at once, so that the backfill is over quickly and the table is consistent sooner",
         "Append each recomputed day to the existing table, one day at a time, so that nothing is overwritten",
         "Skip the backfill and let the fix apply from today onwards, since old days are rarely read again"], 0,
        "Two risks: what the reruns write, and what 730 runs do to the system they read from.",
        "A backfill is 730 reruns, so the step must overwrite its own day and must not read the clock. Launching them all together can overload the live database, so run a few days at a time and watch the load on the source. Appending leaves the wrong rows in place beside the corrected ones. Skipping it leaves two years of wrong data.",
        topic="scheduling", level=4),

    # ------------------------------------------------------------------ validation
    mcq("What is a data validation gate in a pipeline?",
        ["A step that checks the data against rules and stops the pipeline if a rule fails",
         "A step that makes the data smaller, so that the training step after it runs faster",
         "A password check that decides which team members are allowed to start the pipeline",
         "A chart of the model's accuracy that is drawn after training has finished"], 0,
        "A gate either lets things through or keeps them out.",
        "The gate sits between two steps. Good data passes; bad data stops the run, so it never reaches training or a published table.",
        analogy="The security check at an airport: every bag is scanned before it reaches the plane, and a bag that fails does not board.",
        topic="validation", level=1),
    out("""import pandas as pd
df = pd.DataFrame({"age": [25, None, 31],
                   "amount": [100, 250, -5]})
problems = []
if df["age"].isna().any():
    problems.append("null age")
if (df["amount"] < 0).any():
    problems.append("negative amount")
print(problems)""",
        ["['null age', 'negative amount']", "['null age']", "['negative amount']", "[]"], 0,
        "Look at each column: is anything missing, is anything impossible?",
        "One age is missing and one amount is below zero, so both rules fail. A gate collects every broken rule, which makes the failure message useful to whoever has to fix the data.",
        topic="validation", level=1),
    tf("If a data-loading step finishes without raising an error, the data it produced must be correct.", False,
       "What does a load of an empty file look like?",
       "A clean exit only proves that the code ran. An empty file, a column full of nulls or yesterday's data loaded again all finish without an error. Only a check on the data can tell.",
       topic="validation", level=1),
    out("""def validate(rows):
    if len(rows) < 3:
        raise ValueError("too few rows")
    return rows

log = []
try:
    data = validate([1, 2])
    log.append("train")
except ValueError as e:
    log.append("stopped: " + str(e))
print(log)""",
        ["['stopped: too few rows']",
         "['train']",
         "['train', 'stopped: too few rows']",
         "[]"], 0,
        "When `validate` raises, which lines of the `try` block still run?",
        "The gate raises before `log.append(\"train\")` is reached, so training never starts. This is how a gate protects downstream steps: by failing loudly, with a message that names the broken rule.",
        topic="validation", level=2),
    mcq("A pipeline goes: ingest -> build features -> train -> publish model. Where do validation gates pay off most?",
        ["Right after ingest, before the expensive steps, and again before the model is published",
         "Only at the very end, once the model has been published and users are already calling it",
         "Nowhere, because a step that receives bad data will always raise an error by itself",
         "Only inside the training step, as a final check once training has already finished"], 0,
        "Catch a problem before you spend an hour of compute on it, and before anyone else sees it.",
        "A check at the entrance stops bad input from wasting the costly steps. A check before publishing stops a bad result from reaching users. A check after the damage is done only tells you about it.",
        diagram="""
 ingest -> [GATE] -> features -> train -> [GATE] -> publish
            data ok?                      result ok?""",
        topic="validation", level=2),
    fill("The agreed list of a table's column names and their types, which a gate can check before anything else, is called the table's ____.",
         "schema",
         "Databases use the same word for the structure of a table.",
         "A schema check is the cheapest gate: a renamed, missing or retyped column is caught in seconds, before any value is looked at.",
         topic="validation", level=2),
    out("""history = [1000, 1040, 980, 1010]     # rows on normal days
today = 430
avg = sum(history) / len(history)
ratio = today / avg
print(round(ratio, 2), ratio < 0.5)""",
        ["0.43 True", "0.43 False", "2.34 False", "0.57 True"], 0,
        "The average of the four normal days is 1007.5.",
        "Today has 43% of the usual number of rows, below the 50% line, so the gate fires. Every row may be perfectly valid; the problem is the rows that are not there, which only a volume check against history can see.",
        question="A gate compares today's row count with recent days. What does it print?",
        topic="validation", level=3),
    out("""import pandas as pd
from io import StringIO
ok = pd.read_csv(StringIO("amount\\n100\\n250\\n"))
bad = pd.read_csv(StringIO("amount\\n100\\n250\\n12x\\n"))
print(ok["amount"].dtype, bad["amount"].dtype)""",
        ["int64 object", "int64 int64", "int64 float64", "object object"], 0,
        "pandas picks one type for the whole column.",
        "One value that is not a number (`12x`) turns the whole column into `object`, which means strings. No error is raised, and sums and comparisons later misbehave. A type check in the gate catches this at once.",
        topic="validation", level=3),
    mcq("A team has twenty validation rules. Should every failed rule stop the pipeline?",
        ["No: rules that mean the data is unusable should block, and softer ones should warn a person",
         "Yes: any failed rule must always stop everything, or there is no point in having the rules at all",
         "No: rules should only ever log a warning, because a stopped pipeline is always worse than bad data",
         "No: a failed rule should quietly remove the offending rows, so that the run can carry on"], 0,
        "What happens to a team whose pipeline is blocked by false alarms three times a week?",
        "If every small wobble (a mean that moved a little) blocks the run, people learn to switch the gate off. If nothing blocks, bad data flows through, and quietly removing rows hides the problem. Sort rules by how bad a violation is, and block only on the ones that make the output wrong, such as a missing column or an empty table.",
        analogy="A compiler: an error stops the build, a warning lets it finish but is shown to the developer.",
        topic="validation", level=3),
    mcq("A gate finds that 4% of today's rows have an impossible timestamp. An engineer proposes dropping those rows inside the gate so that the pipeline stays green. What is the main risk?",
        ["The dropped rows are probably not a random 4%, so the data that is left is quietly biased",
         "Dropping rows makes the pipeline slower, because every later step has to be planned again",
         "Training will crash, because a model needs exactly the same number of rows on every run",
         "There is no real risk, because the remaining 96% is more than enough data to train on"], 0,
        "Why would exactly these rows be broken?",
        "Bad rows usually share a cause (often one app version or one region), so removing them removes a whole group. A sounder design moves them to a quarantine table, counts them, fails the run above a set share, and reports the count either way.",
        topic="validation", level=4),

    # ------------------------------------------------------------------ sklearn-pipeline
    mcq("What is a scikit-learn `Pipeline`?",
        ["One object that chains preprocessing steps and a final model into a single estimator",
         "A tool that downloads public datasets from the internet and caches them on disk",
         "A faster replacement for a pandas DataFrame when the data has many columns",
         "A scheduler that retrains the model every night and saves the new version"], 0,
        "Several steps that behave like a single model.",
        "A `Pipeline` such as scaler -> model is fitted and used as one estimator: `fit` and `predict` run all the steps in order. The preprocessing can then never be forgotten or applied in a different way at prediction time.",
        topic="sklearn-pipeline", level=1),
    tf("Fitting a scaler on the whole dataset and only afterwards splitting it into train and test lets information about the test rows leak into training.", True,
       "What did the scaler's mean and standard deviation get computed from?",
       "The scaler's statistics were computed with the test rows included, so the test set is no longer unseen data. Split first, then fit the scaler on the training part only.",
       analogy="A student who has seen the exam paper while preparing: the marks no longer show what the student really knows.",
       topic="sklearn-pipeline", level=1),
    fill("After `pipe.fit(X_train, y_train)`, you get the model's answers for new rows by calling `pipe.____(X_new)`.",
         "predict",
         "The same method name as on a plain model.",
         "`pipe.predict` passes the new rows through the already-fitted preprocessing steps and then through the model. You never transform the new rows by hand.",
         topic="sklearn-pipeline", level=1),
    out("""import numpy as np
from sklearn.preprocessing import StandardScaler
train = np.array([[1.0], [2.0], [3.0]])
test = np.array([[10.0]])
sc = StandardScaler().fit(train)
print(sc.mean_[0], round(float(sc.transform(test)[0, 0]), 2))""",
        ["2.0 9.8", "2.0 0.0", "10.0 0.0", "4.0 7.35"], 0,
        "The scaler is fitted on `train` only. The standard deviation of 1, 2, 3 is about 0.816.",
        "The scaler remembers the training mean 2.0 and standard deviation 0.816. The test value is scaled with those: (10 - 2) / 0.816 = 9.8. A test value scaled by its own mean would give 0.0, which is the mistake.",
        topic="sklearn-pipeline", level=2),
    out("""import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
df = pd.DataFrame({"age": [20, 30, 40],
                   "city": ["Pune", "Delhi", "Pune"],
                   "user_id": [1, 2, 3]})
ct = ColumnTransformer([("num", StandardScaler(), ["age"]),
                        ("cat", OneHotEncoder(), ["city"])])
print(ct.fit_transform(df).shape)""",
        ["(3, 3)", "(3, 4)", "(3, 2)", "(3, 5)"], 0,
        "One scaled column, plus one column per city. What happens to `user_id`?",
        "`age` gives 1 column and `city` gives 2 (Delhi, Pune). `user_id` is not listed, and a `ColumnTransformer` drops unlisted columns by default (`remainder=\"drop\"`). Use `remainder=\"passthrough\"` to keep them.",
        topic="sklearn-pipeline", level=2),
    mcq("A fitted pipeline is scaler -> model. What does `pipe.predict(X_test)` do with the scaler?",
        ["It only calls the scaler's `transform`, with the statistics learned from the training data",
         "It fits the scaler again on `X_test` and then transforms `X_test` with those new statistics",
         "It skips the scaler, because scaling is only needed while the model is being trained",
         "It fits the scaler on the training and test data together, and then transforms `X_test`"], 0,
        "Prediction must not learn anything from the rows it is predicting.",
        "`fit` learns; `predict` only applies. The test rows are scaled with the training mean and standard deviation, which is exactly what will happen to live data later.",
        diagram="""
 fit(X_train, y):    scaler.fit_transform -> model.fit
 predict(X_test):    scaler.transform     -> model.predict""",
        topic="sklearn-pipeline", level=2),
    out("""import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
sizes = []
class Spy(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None): sizes.append(len(X)); return self
    def transform(self, X): return X
X, y = np.arange(40.0).reshape(20, 2), np.array([0, 1] * 10)
cross_val_score(make_pipeline(Spy(), LogisticRegression()), X, y, cv=5)
print(sizes)""",
        ["[16, 16, 16, 16, 16]", "[20]", "[20, 20, 20, 20, 20]", "[16]"], 0,
        "`Spy` records how many rows it is fitted on. With 5 folds of 20 rows, how big is each training part?",
        "Cross-validation refits the whole pipeline once per fold, each time on the 16 training rows of that fold. The 4 held-out rows never reach `fit`, which is why preprocessing inside a Pipeline cannot leak across folds.",
        topic="sklearn-pipeline", level=3),
    out("""import numpy as np
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
X = np.random.default_rng(0).normal(size=(60, 2000))  # pure noise
y = np.array([0, 1] * 30)                    # unrelated to X
Xs = SelectKBest(k=20).fit_transform(X, y)   # sees every label
a = cross_val_score(LogisticRegression(), Xs, y, cv=5).mean()
pipe = make_pipeline(SelectKBest(k=20), LogisticRegression())
b = cross_val_score(pipe, X, y, cv=5).mean()
print(a > 0.8, b < 0.65)""",
        ["True True", "False True", "True False", "False False"], 0,
        "The features are random noise, so an honest accuracy is near 0.5. Which of the two scores is honest?",
        "Choosing the 20 best of 2000 noise columns using all the labels finds columns that match those labels by chance, including the labels of the held-out folds, so `a` is about 0.9. Inside the pipeline the selection is redone on each fold's training rows only, and `b` is no better than guessing.",
        diagram="""
 a:  all rows -> select features -> CV(model)
 b:  CV( select features -> model )   per fold""",
        topic="sklearn-pipeline", level=3),
    fill("To tune the `C` of the model inside this pipeline with a grid search, the key in the parameter grid is the step name, two underscores, then the parameter. Fill in the key.",
         "clf__C",
         "Step name, then a double underscore, then the parameter name.",
         "`clf__C` reaches the `C` parameter of the step named `clf`. Tuning through the pipeline keeps the scaler inside each cross-validation fold, so the search itself does not leak.",
         code="""pipe = Pipeline([("scale", StandardScaler()),
                 ("clf", LogisticRegression())])
grid = GridSearchCV(pipe, {"____": [0.1, 1, 10]}, cv=5)""", lang="text",
         topic="sklearn-pipeline", level=3),
    out("""import pandas as pd
from sklearn.preprocessing import OneHotEncoder
train = pd.DataFrame({"city": ["Pune", "Delhi", "Pune"]})
one = pd.DataFrame({"city": ["Pune"]})     # one live request
a = pd.get_dummies(train).shape[1]
b = pd.get_dummies(one).shape[1]
c = OneHotEncoder().fit(train).transform(one).shape[1]
print(a, b, c)""",
        ["2 1 2", "2 2 2", "2 1 1", "1 1 2"], 0,
        "`get_dummies` only knows the categories in the frame it is given.",
        "On the training data both methods make 2 columns. On a single live row `get_dummies` makes only 1, so the model would get the wrong number of inputs. The fitted encoder remembers both cities and still returns 2 columns.",
        question="How many columns does each encoding produce (training with `get_dummies`, one live row with `get_dummies`, one live row with the fitted encoder)?",
        topic="sklearn-pipeline", level=3),
    mcq("A churn model has all its preprocessing inside a `Pipeline` and scores 0.99 AUC in cross-validation, which is suspiciously high. Which cause can still be responsible?",
        ["A feature such as `account_closed_date`, which is only filled in after a customer churns",
         "The scaler's mean and standard deviation were computed from the held-out fold as well",
         "The imputer's median was computed from all rows, including the rows of the held-out fold",
         "The one-hot encoder learned its list of categories from the held-out fold as well"], 0,
        "A Pipeline controls which rows the preprocessing learns from. What does it not control?",
        "The other three are exactly what a Pipeline prevents: each fold refits every step on its training rows only. It cannot know that a column encodes the answer (target leakage). Duplicate customers on both sides of a split and a random split of time-ordered data get past it in the same way.",
        topic="sklearn-pipeline", level=4),
    mcq("Which preprocessing can be applied to the full dataset before the train/test split without causing leakage?",
        ["A fixed row-by-row transform such as `log(1 + amount)`, because it learns nothing from other rows",
         "Standard scaling, because the mean and standard deviation hardly change when the test rows are added",
         "Filling missing values with the column's median, because one number per column cannot leak",
         "Keeping the 20 features most correlated with the target, because no rows are removed"], 0,
        "Ask of each one: does it compute anything from the data as a whole?",
        "A stateless transform gives the same output for a row whatever the other rows are, so there is nothing to leak. Scaling, median imputing and feature selection all learn from the data (selection even uses the target), so they must be fitted on training rows only.",
        topic="sklearn-pipeline", level=4),

    # ------------------------------------------------------------------ feature-stores
    mcq("A feature is an input column for a model, such as \"orders in the last 30 days\". What is a feature store?",
        ["A shared system that keeps feature definitions and their values for both training and live prediction",
         "A folder where trained model files are saved after each training run, so that they can be reloaded",
         "An online shop where companies buy ready-made datasets and labels for their models",
         "A shared notebook in which the team lists its ideas for new features to try next"], 0,
        "One place to compute a feature once and use it everywhere.",
        "A feature store computes each feature by one definition and hands the values both to training jobs and to the live service. Teams reuse features without rewriting the logic.",
        analogy="A central kitchen that preps ingredients once for every outlet of a restaurant chain, so each outlet cooks with the same thing.",
        topic="feature-stores", level=1),
    mcq("A feature store usually has two parts, an offline store and an online store. What is the difference?",
        ["The offline store keeps the full history of each feature; the online store keeps only the latest value per key",
         "The offline store works without an internet connection; the online store needs one for every lookup",
         "The offline store holds the feature values; the online store holds the trained models that use them",
         "They are two identical copies of the same data, each kept as a backup in case the other one fails"], 0,
        "Training needs history. A live request needs one row, quickly.",
        "Training reads millions of past rows and can wait minutes. A live request needs the current values for one user within milliseconds. Two different jobs, so two stores, fed by the same definitions.",
        diagram="""
                 +--> offline store: all history
 feature logic --+        -> training sets
                 +--> online store: latest per key
                          -> live predictions (ms)""",
        topic="feature-stores", level=1),
    out("""online = {}
log = [("asha", "01-01", 5), ("ravi", "01-03", 4),
       ("asha", "01-10", 1), ("ravi", "01-12", 6),
       ("asha", "01-15", 3)]
for user, day, orders in log:       # oldest first
    online[user] = orders           # keep the latest per key
print(online["asha"], len(online), len(log))""",
        ["3 2 5", "5 2 5", "3 5 5", "9 2 5"], 0,
        "Writing to a key that already exists replaces the old value.",
        "The history has 5 rows. The online view keeps one value per user, so Asha's older values 5 and 1 are replaced by 3 and only 2 keys remain. That is why the online store is small and fast, and why it cannot answer questions about the past.",
        question="`log` is the feature history (user, day, orders). What does the online view built from it hold?",
        topic="feature-stores", level=1),
    mcq("Which pairing of job and store is right?",
        ["Building last year's training set -> offline store; one user's features for a 50 ms prediction -> online store",
         "Building last year's training set -> online store; one user's features for a 50 ms prediction -> offline store",
         "Both jobs -> online store, because it answers faster and so finishes both jobs sooner",
         "Both jobs -> offline store, because it holds more data and so covers both needs"], 0,
        "Which store has history? Which one answers a single lookup in milliseconds?",
        "The online store has no history, so it cannot build a training set. The offline store is built for large scans, not for one-row lookups under a tight latency budget.",
        topic="feature-stores", level=2),
    out("""import pandas as pd
amounts = pd.Series([100.0, None, 200.0])
train_value = amounts.mean()                    # training job
serve_value = amounts.fillna(0).sum() / len(amounts)   # API code
print(train_value, serve_value)""",
        ["150.0 100.0", "150.0 150.0", "100.0 100.0", "100.0 150.0"], 0,
        "pandas `mean` skips missing values. The API code does not.",
        "The training job averages the two known values (150.0). The serving code counts the missing one as 0 and divides by 3 (100.0). Same feature name, different numbers: this is training-serving skew, and a single shared definition is what prevents it.",
        question="Two teams implement \"average order amount\" for the same customer. What does this print?",
        topic="feature-stores", level=2),
    tf("The online store of a feature store normally keeps the full history of every feature value.", False,
       "What does a live prediction need: last year's values or the current one?",
       "The online store keeps the latest value per key so that lookups are fast and the store stays small. History lives in the offline store.",
       topic="feature-stores", level=2),
    fill("A fraud model must fetch a card's features and answer within 30 ms while the customer waits. Those features are read from the ____ store.",
         "online",
         "The one built for single-row lookups by key.",
         "Low-latency lookups by key are the online store's job. The offline store is for large historical reads when building training sets.",
         topic="feature-stores", level=2),
    mcq("A feature is copied into the online store by a batch job that runs once a night. For which feature is that clearly not good enough?",
        ["The number of failed login attempts on the account in the last 10 minutes",
         "The customer's age in whole years, taken from the date of birth on the account",
         "The customer's total number of orders in the previous calendar year",
         "The city in which the account was first opened, as given at sign-up"], 0,
        "How old can the value be before it is useless?",
        "A nightly load can be up to a day old. Age, last year's total and the opening city barely change in a day, but a 10-minute window is out of date within minutes and needs a streaming or on-request computation.",
        topic="feature-stores", level=3),
    mcq("A team adds a new feature, `support_tickets_90d`, starting today, and wants to retrain on the last two years of labels with it. What do they need first?",
        ["The feature's historical values, computed for past dates from the old raw data",
         "Nothing more: the online store already holds the feature's values for every past date",
         "Only today's value for each customer, copied onto all of that customer's historical rows",
         "Two years of waiting, because a feature's history can never be computed after the fact"], 0,
        "Training rows are in the past. Where would past values of a brand-new feature come from?",
        "The online store has only the latest value, and copying today's value onto old rows is a leak from the future. If the raw events were kept, the feature can be recomputed as of each past date (a backfill into the offline store). If they were not, the history really is missing, which is a reason to store raw data.",
        topic="feature-stores", level=3),
    mcq("A team of three maintains one churn model. It is retrained monthly from warehouse tables and scores all customers in a nightly batch. Someone proposes adding a feature store. What is the sound assessment?",
        ["It adds little here: there is no online serving and no second model to share features with",
         "It is required, because point-in-time correct training sets cannot be built without a feature store",
         "It is required, because scoring all customers in a nightly batch needs an online store",
         "It is worth adding, because a feature store makes a model more accurate by itself"], 0,
        "Which problems does a feature store solve, and does this team have them?",
        "A feature store pays for itself when several models share features, or when live serving must match training. Point-in-time joins can be written in SQL or pandas without one. A new system to run is a real cost, so well-tested feature code in the batch pipeline is enough until those needs appear.",
        topic="feature-stores", level=4),
    mcq("For the same user, the online store returns `txn_count_1h = 3` while the offline store's row for that moment says 9. The offline value comes from a nightly batch job over complete data; the online value comes from a separate streaming job. What is the most useful first hypothesis?",
        ["The two code paths compute the feature differently, so compare them on the same events",
         "The online store is corrupt, so it should be wiped and reloaded from the offline store's nightly values",
         "The model has gone stale, so it should be retrained on more recent data and redeployed",
         "The offline store rounds numbers and the online store does not, which explains the gap"], 0,
        "Look at how each of the two numbers is produced before blaming a store or the model.",
        "Whenever batch and streaming code each implement a feature, differences in window edges, late events and deduplication creep in. The model trains on the batch version and serves on the streaming one. Check the logic on the same events, and aim for one definition that drives both.",
        topic="feature-stores", level=4),

    # ------------------------------------------------------------------ point-in-time
    mcq("You are building training data to predict whether a customer will churn in March. What does \"point-in-time correct\" mean for the features of each row?",
        ["Each row uses only the feature values that were known when its prediction would have been made",
         "Each row uses the newest feature values available today, because they are the most accurate",
         "Every row uses feature values taken from the same single day, so that the rows are comparable",
         "The rows are sorted by time before training, so that the model sees the oldest ones first"], 0,
        "At prediction time, what could the model really have seen?",
        "A model in production only has the past. Training rows must be built the same way, or the model learns from information it will never have when it is live.",
        analogy="Predicting a cricket match fairly means using only what was known before the toss, not the scorecard printed the next day.",
        topic="point-in-time", level=1),
    tf("Joining a feature value that was recorded after the event you are trying to predict onto a training row is a form of data leakage.", True,
       "Would that value exist at the moment of a live prediction?",
       "The value comes from the future relative to the prediction, and may even be caused by the outcome. The model looks excellent offline and then fails live, where the future is not available.",
       topic="point-in-time", level=1),
    out("""import pandas as pd
d = pd.to_datetime
feat = pd.DataFrame({"ts": d(["2025-02-01", "2025-02-10", "2025-02-20"]),
                     "user": [1, 1, 1], "visits_30d": [4, 9, 6]})
lab = pd.DataFrame({"ts": d(["2025-02-14"]),
                    "user": [1], "churned": [0]})
j = pd.merge_asof(lab, feat, on="ts", by="user")
print(int(j["visits_30d"][0]))""",
        ["9", "6", "4", "19"], 0,
        "`merge_asof` looks backwards in time from each row of the left table.",
        "For the label on 14 February, the latest feature row at or before that date is the one from 10 February, so the value is 9. The row from 1 February is older than needed, and the 20 February value did not exist yet.",
        topic="point-in-time", level=2),
    mcq("A label row says a loan was approved on 12 March. The customer's `credit_score` feature has the rows below. Which value belongs on the training row?",
        ["710, the latest value recorded before 12 March",
         "640, because it is the most recent value",
         "690, because the earliest value is the safest",
         "680, the average of the three"], 0,
        "Stand on 12 March and look back.",
        "On 12 March the system knew the 20 February value. The 640 was recorded in April, possibly because the loan went badly, so using it would leak the outcome into the feature.",
        lang="text", code="""
 credit_score:   690          710               640
 time -----------+------------+--------+--------+------>
              5 Jan        20 Feb      |      3 Apr
                                    12 Mar
                                 (loan approved)""",
        topic="point-in-time", level=2),
    fill("By default, `pd.merge_asof` matches each left row with the last right row whose time is at or ____ the left row's time.",
         "before",
         "It never looks into the future.",
         "The default direction is backward: the newest right row that is not later than the left row. That is the rule a point-in-time join needs.",
         topic="point-in-time", level=2),
    out("""import pandas as pd
feat = pd.DataFrame({"ts": pd.to_datetime(["2025-01-01", "2025-01-10"]),
                     "user": [1, 1], "orders_30d": [2, 7]})
lab = pd.DataFrame({"ts": pd.to_datetime(["2025-01-05"]), "user": [1]})
latest = feat.groupby("user")["orders_30d"].last().reset_index()
naive = lab.merge(latest, on="user")
pit = pd.merge_asof(lab, feat, on="ts", by="user")
print(int(naive["orders_30d"][0]), int(pit["orders_30d"][0]))""",
        ["7 2", "2 2", "2 7", "7 7"], 0,
        "One join ignores time and takes the newest value per user.",
        "Joining on the user alone attaches the latest value, 7, which was recorded five days after the label. The as-of join gives 2, the value known on 5 January. The naive join runs without any warning, which is what makes this leak so common.",
        analogy="Writing last week's weather \"forecast\" with today's newspaper open on the table.",
        topic="point-in-time", level=3),
    out("""import pandas as pd
feat = pd.DataFrame({"ts": pd.to_datetime(["2025-01-10"]),
                     "user": [1], "orders_30d": [7]})
lab = pd.DataFrame({"ts": pd.to_datetime(["2025-01-05"]), "user": [1]})
j = pd.merge_asof(lab, feat, on="ts", by="user")
print(len(j), bool(j["orders_30d"].isna()[0]))""",
        ["1 True", "1 False", "0 True", "0 False"], 0,
        "The only feature row is later than the label. Is the label row dropped?",
        "The label row is kept (the join is a left join) and the feature is missing, because nothing was known on 5 January. A missing value is the honest answer; the live model will meet new users with no history too, so it must cope with it.",
        topic="point-in-time", level=3),
    out("""import pandas as pd
feat = pd.DataFrame({"ts": pd.to_datetime(["2025-01-01"]),
                     "user": [1], "orders_30d": [2]})
lab = pd.DataFrame({"ts": pd.to_datetime(["2025-01-05", "2025-03-01"]),
                    "user": [1, 1]})
j = pd.merge_asof(lab, feat, on="ts", by="user",
                  tolerance=pd.Timedelta("7D"))
print(j["orders_30d"].isna().tolist())""",
        ["[False, True]", "[False, False]", "[True, True]", "[True, False]"], 0,
        "`tolerance` is the largest age a matched feature row may have.",
        "On 5 January the feature row is 4 days old, so it is used. On 1 March it is two months old, beyond the 7-day limit, so the join returns a missing value. Without a limit, a very stale \"orders in the last 30 days\" would be joined as if it were current.",
        topic="point-in-time", level=3),
    out("""import pandas as pd
d = pd.to_datetime
feat = pd.DataFrame({"event_ts": d(["2025-01-04"]),
                     "ready_ts": d(["2025-01-06"]),
                     "user": [1], "spend_7d": [900]})
lab = pd.DataFrame({"ts": d(["2025-01-05"]), "user": [1]})
a = pd.merge_asof(lab, feat, left_on="ts", right_on="event_ts", by="user")
b = pd.merge_asof(lab, feat, left_on="ts", right_on="ready_ts", by="user")
print(a["spend_7d"].isna().tolist(), b["spend_7d"].isna().tolist())""",
        ["[False] [True]", "[True] [False]", "[False] [False]", "[True] [True]"], 0,
        "The value describes 4 January but only reached the system on 6 January. The prediction is made on 5 January.",
        "Joining on the event time attaches the value, yet on 5 January the live system did not have it: it arrived on the 6th. Joining on the time the value became available gives a missing value, which is what serving would really have seen. Point-in-time joins need the availability time.",
        question="`event_ts` is the day a feature value describes; `ready_ts` is when it became available. What does this print?",
        diagram="""
   4 Jan           5 Jan            6 Jan
 ----+---------------+----------------+------>
  event_ts       prediction        ready_ts
  (value is      is made          (value reaches
   about this)                     the system)""",
        topic="point-in-time", level=4),
    out("""import pandas as pd
t = pd.to_datetime(["2025-01-05 10:00"])
feat = pd.DataFrame({"ts": t, "user": [1], "refunds_today": [1]})
lab = pd.DataFrame({"ts": t, "user": [1]})
a = pd.merge_asof(lab, feat, on="ts", by="user")
b = pd.merge_asof(lab, feat, on="ts", by="user",
                  allow_exact_matches=False)
print(a["refunds_today"].isna().tolist(),
      b["refunds_today"].isna().tolist())""",
        ["[False] [True]", "[True] [False]", "[False] [False]", "[True] [True]"], 0,
        "The feature row and the label row carry exactly the same timestamp.",
        "By default an equal timestamp counts as a match, so the 10:00 feature row is joined to the 10:00 label. If that row may already include the very event being predicted, this leaks. `allow_exact_matches=False` takes strictly earlier rows only, and here none exists.",
        topic="point-in-time", level=4),
    mcq("A fraud model reaches 0.96 AUC offline and 0.71 on live traffic in its first week. Its training set was built by joining labels to the current feature tables on `card_id`. What should you check first?",
        ["Whether the features were joined as of each transaction's time, and not on `card_id` alone",
         "Whether the model needs more trees or more layers to capture the patterns in live traffic",
         "Whether the live service needs more replicas, because slow responses lower the measured AUC",
         "Whether the training set should be shuffled again with a different random seed and retrained"], 0,
        "Compare what a training row could see with what a live request can see.",
        "A key-only join gives every past transaction today's feature values, which can include chargebacks and blocks that followed the fraud. Offline the model reads the answer; live it cannot. Rebuild the set with an as-of join on availability time, or train on the features that were logged when each prediction was served.",
        topic="point-in-time", level=4),

    # ------------------------------------------------------------------ orchestrators
    mcq("What is the job of a workflow orchestrator such as Airflow or Prefect?",
        ["To start each task at the right time and in the right order, retry failures and record every run",
         "To train models faster by choosing a better optimiser and learning rate for each task",
         "To store the training data in a compressed form, so that every task reads it faster",
         "To write the code of each pipeline step for you from a description of the data"], 0,
        "It conducts; it does not play the instruments.",
        "The orchestrator decides what runs when, watches whether it worked, and remembers the history. The actual work is done by your task code.",
        analogy="A railway control room: it does not pull the coaches, but it decides which train leaves when, holds one until the track is clear, and logs every delay.",
        topic="orchestrators", level=1),
    tf("Airflow, Prefect and Kubeflow Pipelines all let you describe a workflow as tasks with dependencies between them, and they run those tasks in dependency order.", True,
       "Think about what any pipeline tool must know to run your steps.",
       "This is the shared core. The tools differ in how you write the workflow and where each task runs, but tasks, dependencies, retries and a run history are common to all three.",
       topic="orchestrators", level=1),
    mcq("In Airflow, what does `>>` declare in this line?",
        ["That `extract` must succeed before `transform` starts, and `transform` before `load`",
         "That the three tasks start at the same time and run side by side, since no order is implied",
         "That `load` runs first, then `transform`, and `extract` runs last, reading right to left",
         "That the output of `extract` is larger than the output of `transform`"], 0,
        "Read the arrows as \"then\".",
        "The line declares dependencies: extract, then transform, then load. However a tool spells it, declaring which task comes before which is what turns separate functions into a DAG.",
        code="extract >> transform >> load", lang="text",
        topic="orchestrators", level=1),
    out("""from graphlib import TopologicalSorter
dag = {"load": [], "clean": ["load"], "train": ["clean"],
       "report": ["load"]}
state = {}
for t in TopologicalSorter(dag).static_order():
    if any(state[p] != "ok" for p in dag[t]):
        state[t] = "skipped"
    else:
        state[t] = "failed" if t == "clean" else "ok"
print(state["train"], state["report"])""",
        ["skipped ok", "failed ok", "skipped skipped", "ok ok"], 0,
        "`train` needs `clean`. `report` needs only `load`.",
        "`clean` fails, so `train`, which depends on it, is not started. `report` does not depend on `clean` and runs normally. An orchestrator stops only the downstream part of a failure, not the whole pipeline.",
        question="This tiny orchestrator runs a DAG in which `clean` fails. What does it print?",
        diagram="""
 load --> clean (fails) --> train
   \\
    +--> report""",
        topic="orchestrators", level=2),
    mcq("A team starts four scripts with cron at 01:00, 01:30, 02:00 and 02:30, hoping each one is done before the next begins. What does an orchestrator add that plain cron does not have?",
        ["Knowledge of dependencies: a task starts only when its upstream tasks have succeeded",
         "The ability to start a program at a set time of day without a person being there",
         "Faster execution of the Python code inside each script, because tasks are compiled first",
         "A guarantee that the scripts contain no bugs, because every task is checked before it runs"], 0,
        "What happens under cron when the 01:00 script takes 45 minutes, or fails?",
        "Cron only knows clock times. If the first script is slow or fails, the second starts anyway on missing data. An orchestrator links tasks by success, not by guessed durations, retries a failed task, and keeps a history that shows which run of which task failed.",
        analogy="Cron is an alarm clock. An orchestrator is a project manager who knows that task B cannot start until task A has been delivered.",
        topic="orchestrators", level=2),
    fill("In an orchestrator, the setting that says how many extra attempts a failed task gets before it is marked as failed is usually called ____.",
         "retries",
         "The word for trying again, in the plural.",
         "Retries, usually with a delay between attempts, absorb transient failures such as a brief network error. They are only safe when the task is idempotent.",
         topic="orchestrators", level=2),
    mcq("In Kubeflow Pipelines each step normally runs in its own container on Kubernetes. What does that design give you, and what does it cost?",
        ["Each step can have its own libraries and hardware; the cost is start-up time and passing data through storage",
         "Steps share one Python process, so variables pass between them for free; the cost is that all steps need the same libraries",
         "Steps become idempotent automatically, since each container starts clean; the cost is that they cannot be retried",
         "Dependencies between steps no longer need to be declared, since Kubernetes orders them; the cost is slower scheduling"], 0,
        "Separate containers are separate little machines.",
        "Isolation lets a preprocessing step and a GPU training step use different images and hardware, and scale on the cluster. But nothing is shared in memory, so each output must be written somewhere the next step can read, and every step pays a start-up cost. For many tiny steps that overhead dominates.",
        topic="orchestrators", level=3),
    mcq("Task A produces a 20 GB DataFrame that task B needs. The two tasks may run on different machines. How should the data get from A to B?",
        ["A writes it to shared storage (a file or a table) and passes B only the path or table name",
         "A returns the DataFrame, and the orchestrator carries it to B inside its own metadata database",
         "A keeps it in a global variable, which B reads when its turn comes to run",
         "A prints it to the log, and B parses the log to rebuild the DataFrame"], 0,
        "The orchestrator's own database is for small facts about runs.",
        "Tasks can be separate processes on separate machines, so nothing in memory is shared. Orchestrators pass small values between tasks (a path, a date, a row count). Heavy data belongs in storage, which also lets a failed task B be retried without re-running A.",
        diagram="""
 task A --(20 GB)--> storage: s3://bucket/run_42/features
    |                                 ^
    +---- small message: the path ----+----> task B reads it""",
        topic="orchestrators", level=3),
    mcq("Two engineers run four nightly Python jobs on a single VM. There is no Kubernetes cluster. A colleague suggests Kubeflow Pipelines \"because large companies use it\". What is the best reply?",
        ["Use a light Python scheduler, or cron with logging and alerts, until the steps need isolation, GPUs or scale",
         "Adopt it now, because it is the only one of the common orchestrators that supports retries and schedules",
         "Adopt it now, because jobs can never be moved to another orchestrator once they have been written for one",
         "Avoid every kind of scheduler or orchestrator until there are more than a hundred jobs to run each night"], 0,
        "Match the tool to what the steps need and what the team can run.",
        "All the common orchestrators offer scheduling, dependencies and retries, so those do not decide the choice. The deciding questions are where tasks must run and who operates the platform: Kubeflow Pipelines brings a Kubernetes cluster to look after, and container-per-step pays off only when steps need isolation, GPUs or scale. Steps written as plain functions with explicit inputs and outputs can be moved to another tool later.",
        topic="orchestrators", level=4),
    mcq("After this Airflow DAG file is added, the orders database shows the same query arriving again and again through the day, although the DAG is scheduled once a day. Why?",
        ["Top-level code in a DAG file runs every time Airflow parses the file, not once per scheduled run",
         "The schedule is wrong: in Airflow `@daily` starts a run every few minutes, not once a day",
         "Airflow retries the query until the table stops changing, so that the task reads stable data",
         "Each worker machine runs the whole workflow once every minute, to keep its connections warm"], 0,
        "Which lines run when the file is merely read, and which only when a task executes?",
        "A DAG file is ordinary Python that Airflow executes to discover tasks and dependencies, and it parses the files again regularly, far more often than the schedule. Anything outside a task function runs at every parse. Keep top-level code cheap and put real work inside tasks, where it runs once per scheduled run. Any tool that builds a workflow by running a Python file has the same split between definition time and run time.",
        code="""# daily_orders.py, an Airflow DAG file
rows = db.query("SELECT * FROM orders")      # top level

with DAG("daily_orders", schedule="@daily"):
    process = PythonOperator(task_id="process",
                             python_callable=handle,
                             op_args=[rows])""", lang="text",
        topic="orchestrators", level=4),
]
