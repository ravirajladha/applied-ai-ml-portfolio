from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-tracking"

TOPICS = [
    ("runs", "Runs, parameters, metrics and artifacts"),
    ("reproducible", "What makes a run reproducible"),
    ("seeds", "Seeds and random number generators"),
    ("nondeterminism", "Sources of non-determinism"),
    ("environments", "Environments and pinned dependencies"),
    ("configs", "Config files, notebooks and scripts"),
    ("comparing", "Comparing runs and choosing a model honestly"),
    ("hp-search", "Hyperparameter search bookkeeping"),
    ("packaging", "Packaging a model with its signature"),
]

LESSONS = {
    "runs": lesson(
        "A run is one execution of your training code plus the record it leaves behind. With records "
        "you can answer, weeks later, which settings gave which score.",
        ["A parameter is an input you chose before training, such as the learning rate or tree depth. It is logged once and does not change during the run.",
         "A metric is a number measured from the run, such as validation accuracy. It can be logged many times with a step number, which gives a curve.",
         "An artifact is a file the run produced: the saved model, a plot, a table of predictions.",
         "Name each metric by the data it was measured on (`train_loss`, `val_loss`). A bare `accuracy` cannot be compared with anything later.",
         "Tracking tools such as MLflow or Weights & Biases store this record for you, but the idea works even with one JSON file per run."],
        example="""
runs = [
    {"id": "r1", "lr": 0.1, "val_acc": 0.81},
    {"id": "r2", "lr": 0.01, "val_acc": 0.86},
    {"id": "r3", "lr": 0.001, "val_acc": 0.84},
]
best = max(runs, key=lambda r: r["val_acc"])
print(best["id"], best["lr"])      # r2 0.01
""",
        trap="Keeping results in file names like `model_final_v2_best.pkl`. The name cannot hold the data, code "
             "and settings behind the file, and nobody remembers them a month later."),
    "reproducible": lesson(
        "A result is reproducible when someone else, or you in six months, can run the same thing and get "
        "the same result. That needs five things to be written down.",
        ["Code version: the Git commit hash of the code that ran. It is only true if nothing was changed and left uncommitted.",
         "Data version: which exact rows were used. A hash of the file, or a snapshot ID, proves it; a file name does not.",
         "Config: every setting, including the ones you left at their defaults.",
         "Environment: the Python version and the exact version of every package.",
         "Seed: the starting point of the random numbers. With all five recorded, a rerun differs only by small numeric effects, if at all."],
        example="""
import hashlib

def fingerprint(data):
    return hashlib.sha256(data).hexdigest()[:8]

v1 = b"age,income\\n30,50000\\n"
v2 = b"age,income\\n30,50001\\n"   # one digit changed
print(fingerprint(v1) == fingerprint(v1))   # True
print(fingerprint(v1) == fingerprint(v2))   # False
""",
        trap="\"I saved the model file, so it is reproducible.\" The file holds the result, not the recipe. "
             "It cannot tell you which data, code or settings produced it."),
    "seeds": lesson(
        "Training uses random numbers everywhere: splitting data, shuffling, starting weights. A seed makes "
        "that randomness repeatable, so two runs can be compared.",
        ["Computers make pseudo-random numbers: a fixed formula walks from one number to the next. The seed is where the walk starts.",
         "Same seed and the same calls in the same order give the same numbers. Each call still moves the generator on, so two calls in a row differ.",
         "Python's `random`, NumPy and PyTorch each keep their own generator. Seeding one leaves the others unseeded.",
         "In scikit-learn, pass `random_state=<int>` to anything random, such as `train_test_split` or a random forest.",
         "A seed does not make a model better. Scores vary a little from seed to seed, so judge a change over several seeds, not one."],
        example="""
import random
import numpy as np

random.seed(42)
a = random.random()
random.seed(42)
b = random.random()
print(a == b)                       # True

rng = np.random.default_rng(0)
print(rng.integers(0, 100, 3).tolist())   # [85, 63, 51]
print(rng.integers(0, 100, 3).tolist())   # [26, 30, 4]
""",
        trap="Trying ten seeds and reporting the best one. That is tuning on luck: the gain will not appear "
             "on new data. Report the mean and the spread over seeds."),
    "nondeterminism": lesson(
        "Sometimes the same code on the same data gives a slightly different answer. Knowing the usual causes "
        "lets you remove the ones you can and set honest expectations for the rest.",
        ["Non-determinism means the same inputs can give different outputs on different runs.",
         "Float arithmetic is rounded at every step, so adding the same numbers in a different order can change the last digits. Parallel code often changes the order.",
         "The order of a set of strings, and of files returned by `os.listdir`, is not fixed. Sort before you depend on it.",
         "Some GPU operations are non-deterministic by default. Frameworks can force deterministic versions, usually at some cost in speed.",
         "Compare a rerun's metrics with a tolerance (`math.isclose`), not with `==`."],
        example="""
import math

a = (0.1 + 0.2) + 0.3
b = 0.1 + (0.2 + 0.3)
print(a, b)                  # 0.6000000000000001 0.6
print(a == b)                # False
print(math.isclose(a, b))    # True
print(sorted({"b.csv", "a.csv"}))   # ['a.csv', 'b.csv']
""",
        trap="Assuming a seed covers everything. A seed fixes the random numbers, not float rounding order, "
             "set order, file order or GPU kernels. Those need their own fixes."),
    "environments": lesson(
        "Your code is a small part of what runs: most of it is libraries. If their versions change, results "
        "can change with no edit to your code. An environment record stops that.",
        ["A virtual environment is a private set of packages for one project, so projects with different needs do not clash.",
         "Pinning means naming an exact version, `numpy==2.1.3`. A range such as `numpy>=2.0` installs whatever is newest on the day.",
         "`pip freeze` prints every installed package with its exact version. Saved to a file, it is the simplest environment record.",
         "Your packages need other packages (transitive dependencies). A lock file pins those too, so the whole tree is fixed.",
         "Compare versions as numbers, not text: as strings, \"1.10.0\" sorts before \"1.9.0\"."],
        example="""
# requirements.txt, loose: changes over time
pandas>=2.0
scikit-learn

# requirements.txt, pinned: same install every time
pandas==2.2.3
scikit-learn==1.6.1
numpy==2.1.3        # a dependency, pinned too
""",
        lang="text",
        trap="Relying on a library's default settings without logging them. Defaults change between versions, "
             "so after an upgrade the same code trains a different model."),
    "configs": lesson(
        "Settings scattered through code and notebook cells get lost. One config that the code reads, and "
        "that every run saves, makes a run easy to repeat and easy to change.",
        ["A config file (JSON, YAML, TOML) keeps settings such as learning rate, paths and seed in one place, apart from the code.",
         "To try a variant, override a few keys of a base config. Log the final merged config, because that is what really ran.",
         "A notebook remembers variables from every cell you ever ran, in the order you ran them. The page can show code that no longer matches that memory.",
         "\"Restart and run all\" proves a notebook works from a clean state, top to bottom.",
         "Notebooks suit exploring and plotting. Code that must be rerun, reviewed or scheduled belongs in a script that takes a config."],
        example="""
import json

base = {"lr": 0.1, "epochs": 5, "seed": 0}
override = {"lr": 0.01}
cfg = {**base, **override}
print(cfg)    # {'lr': 0.01, 'epochs': 5, 'seed': 0}
# Sorted keys give one fixed text form to save or hash.
print(json.dumps(cfg, sort_keys=True))
# {"epochs": 5, "lr": 0.01, "seed": 0}
""",
        trap="Reading a setting with a fallback, `cfg.get(\"epochs\", 10)`. If the file spells the key `epoch`, "
             "the typo is ignored and the fallback of 10 runs. Reject unknown keys instead."),
    "comparing": lesson(
        "A tracker makes it easy to sort runs by score and pick the top one. Doing that honestly means "
        "knowing which score to sort by and how much of the gap is luck.",
        ["Choose between runs using validation data. Use the test set once, at the end, to report how the chosen run does.",
         "Compare like with like: the same data split, the same metric, computed the same way.",
         "Always log a baseline, a simple model or the current one. A score means little until you know what the easy option gets.",
         "Change one thing per run. If two things changed, you cannot say which one caused the gain.",
         "The best of many noisy scores is partly luck. The more runs you compare, the more the winner's validation score overstates it."],
        example="""
import pandas as pd
runs = pd.DataFrame({"name": ["a", "b", "c"],
                     "val": [0.84, 0.88, 0.86],
                     "test": [0.83, 0.85, 0.87]})
pick = runs.loc[runs["val"].idxmax()]
print(pick["name"], pick["test"])    # b 0.85
# Run c has the top test score, but choosing by test
# would turn the test set into a second validation set.
""",
        trap="Calling a 0.3-point gain a win after one run each. Scores move that much from seed to seed. "
             "Repeat both runs over a few seeds and compare the gap with the spread."),
    "hp-search": lesson(
        "A hyperparameter search is many runs made by a loop. Its record should let you see everything "
        "that was tried, not just the winner.",
        ["A hyperparameter is a setting you choose before training (learning rate, depth). In tracking tools these are the logged \"params\"; learned weights are not.",
         "A trial is one run with one combination of values. A grid search tries every combination, so the count is the product of the list sizes.",
         "Log every trial, including failed and bad ones, with its seed and how long it trained.",
         "Record the search space too. If the best value sits on the edge of the range you tried, the real optimum may lie outside it.",
         "One good trial can be a lucky seed. A setting that wins on average over seeds is the safer pick."],
        example="""
from itertools import product

lrs = [0.1, 0.01, 0.001]
depths = [3, 5]
trials = [{"lr": lr, "depth": d}
          for lr, d in product(lrs, depths)]
print(len(trials))     # 6
print(trials[0])       # {'lr': 0.1, 'depth': 3}
""",
        trap="Deleting the losing trials to keep the tracker tidy. The losers show where the search has already "
             "been and how hard the winner was to find, so the next person does not repeat them."),
    "packaging": lesson(
        "A trained model is used by people and services that never saw the training code. A package tells "
        "them how to call it, and a signature is the core of that.",
        ["A signature describes the inputs a model expects (names, types, order) and the output it returns.",
         "A model package holds the model file, the signature, an input example (one valid request to copy and test with), the pinned dependencies and the ID of the run that made it.",
         "A model trained on a plain array knows only how many columns to expect. Swap two columns and it predicts without any error, wrongly.",
         "Checking inputs against the signature at the door turns a silent wrong answer into a clear error.",
         "A signature checks names and types, not meaning. Rupees sent where the model learned lakhs still passes."],
        example="""
signature = {"age": int, "income": float}

def check(row):
    missing = sorted(set(signature) - set(row))
    wrong = [k for k, t in signature.items()
             if k in row and not isinstance(row[k], t)]
    return missing, wrong

print(check({"age": 30, "income": 5.5}))  # ([], [])
print(check({"age": "30"}))     # (['income'], ['age'])
""",
        trap="Assuming column 0 of `predict_proba` is the \"positive\" class. scikit-learn orders the columns by "
             "sorted class label (`model.classes_`), so check it and record it in the signature."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ runs
    mcq("In experiment tracking, what is a \"run\"?",
        ["One execution of the training code, plus the record of what went in and what came out",
         "The whole project, with all its models, datasets and the people who work on it",
         "One complete pass of the model over the training data, from the first batch to the last",
         "The final trained model that gets deployed to users, with its version number"], 0,
        "Think of one press of the \"train\" button.",
        "Each time you execute training you get one run: its settings, its scores and its output files. "
        "One pass over the data is an epoch, and a run usually contains many of them.",
        diagram="""
 params (lr, depth) --+            +--> metrics
 code + data        --+--> a run --+--> artifacts
 seed               --+            +--> logs""",
        topic="runs", level=1),
    mcq("You train a model with learning rate 0.01 and it reaches a validation accuracy of 0.91. "
        "In a tracker, how are these two numbers recorded?",
        ["Learning rate is a parameter (you chose it); validation accuracy is a metric (you measured it)",
         "Both are metrics, because both are numbers that the tracker stores for the run",
         "Learning rate is a metric (it is a number); validation accuracy is a parameter (it describes the model)",
         "Both are artifacts, because both are outputs that belong to the run"], 0,
        "Which one did you decide before training, and which one did you find out after?",
        "Parameters are the inputs you set. Metrics are the outcomes you measure. Keeping them apart lets you ask "
        "\"which inputs gave the best outcome?\".",
        analogy="Cooking: the recipe quantities are the parameters, the taste score is the metric, "
                "and the dish itself is the artifact.",
        topic="runs", level=1),
    fill("A file that a run produces, such as the saved model or a confusion-matrix image, is called an _____.",
         "artifact",
         "It is the third kind of thing a run records, after parameters and metrics.",
         "Artifacts are the output files of a run. Storing them with the run means the model file always "
         "sits next to the settings and scores that produced it.",
         topic="runs", level=1),
    mcq("A training script logs to MLflow as shown. What does the tracker hold for this run afterwards?",
        ["One parameter `lr`, a `val_loss` history of 3 points, and one stored file",
         "Only the last `val_loss` value, because each new call overwrites the one before",
         "Three separate runs, one for each epoch, because every `log_metric` call opens a run",
         "Three parameters called `val_loss`, because a value logged in a loop becomes a parameter"], 0,
        "`step` says where on the curve each value belongs.",
        "A parameter is logged once. A metric logged with a step keeps its full history, so the tracker can "
        "draw the curve. The file is stored as an artifact of the same run.",
        code="""import mlflow

with mlflow.start_run():
    mlflow.log_param("lr", 0.01)
    for epoch, loss in enumerate([0.9, 0.6, 0.5]):
        mlflow.log_metric("val_loss", loss, step=epoch)
    mlflow.log_artifact("model.pkl")""",
        lang="text",
        topic="runs", level=2),
    mcq("Why is it worth logging the validation loss at every epoch and not only the final value?",
        ["The curve shows how training went, such as where validation loss starts to rise",
         "The final value is unreliable, because the last epoch is always the noisiest one",
         "The average of all the logged values is a fairer score for the run than the final value",
         "A metric with only one logged value cannot be compared across runs"], 0,
        "Two runs can end at the same number after very different journeys.",
        "The history shows overfitting, instability or a run that had not finished improving. "
        "A single final number hides all of that.",
        diagram="""
 loss
  |\\
  | \\   .  val   .-'      <- starts rising here
  |  \\ '-.___.-'
  |   \\______ train ______
  +--------------------------> epoch""",
        topic="runs", level=2),
    out("""from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(max_depth=3)
p = model.get_params()
print(p["max_depth"], p["n_estimators"])""",
        ["3 100", "3 None", "KeyError", "3 10"], 0,
        "You set one value. The model still has a value for everything else.",
        "`get_params()` returns every setting, including defaults you never typed (100 trees here). "
        "Log this full set: if a later version changes a default, your record still says what ran.",
        topic="runs", level=2),
    out("""runs = [
    {"id": "r1", "val_loss": 0.52},
    {"id": "r2", "val_loss": 0.38},
    {"id": "r3", "val_loss": 0.45},
]
best = min(runs, key=lambda r: r["val_loss"])
print(best["id"])""",
        ["r2", "r1", "r3", "0.38"], 0,
        "For a loss, is bigger or smaller better?",
        "Lower loss is better, so the best run is the minimum: r2. Sorting a loss with `max` (as you would "
        "for accuracy) is a common slip, so note the direction of each metric.",
        topic="runs", level=2),
    mcq("A tracker shows two runs, each with a metric called `accuracy`: 0.97 and 0.89. "
        "Later you learn the first was measured on training data and the second on validation data. What is the lesson?",
        ["Put the split in the metric name (`train_accuracy`, `val_accuracy`)",
         "The first run is the better model, because 0.97 is well above 0.89",
         "Accuracy is too unreliable to log, so only the loss should be tracked for each run",
         "The tracker should average the two values into one accuracy for the project"], 0,
        "A score is only meaningful together with what it was scored on.",
        "Training accuracy is almost always higher than validation accuracy, so 0.97 against 0.89 says nothing here. "
        "Without the split in the name the two numbers cannot be compared; with it, the table cannot mix them up.",
        topic="runs", level=3),
    tf("A training run that crashed with an out-of-memory error at epoch 40 of 50 is worth keeping in the tracker, "
       "with its parameters, the metrics logged up to the crash and a \"failed\" status.", True,
       "What would you like to know about the run that died?",
       "A failed run is information: which settings ran out of memory, and how the loss looked up to that point. "
       "This only works if parameters are logged when the run starts and metrics as they happen, not in one call at the very end.",
       analogy="A flight recorder matters most for the flight that went wrong.",
       topic="runs", level=3),
    mcq("Last month's run scored `val_acc` 0.91. Today's run, with a new feature, scores 0.93. Then you find that the "
        "data was re-split at random in between, so each run had its own training and validation rows. "
        "What is the sound way to measure the feature's effect?",
        ["Train both versions on one fixed split and compare their validation scores",
         "Take it as +2 points: both validation sets are random samples of the same data",
         "Score last month's saved model on today's validation rows and compare with 0.93",
         "Subtract a point for noise and report that the feature adds at least 1 point"], 0,
        "Two rulers were used. And which rows did last month's model learn from?",
        "Scores are comparable only on the same evaluation rows; a new split alone can move a score. Re-scoring the old "
        "model on the new validation rows does not fix it: some of those rows were in its training set, so its score is "
        "inflated. Fix the split, log its hash with every run, and retrain both, "
        "so that the two scores come from the same validation rows.",
        analogy="Comparing marks of two students who sat different question papers.",
        topic="runs", level=4),
    mcq("After adding a tracker call that uploads the loss to a remote server on every training step, a job that took "
        "1 hour takes 3. Which change keeps the record useful and gets the time back?",
        ["Log every N steps and send the values in batches, keeping the per-epoch validation metrics",
         "Remove the tracker from training and write down the final scores by hand afterwards",
         "Log only the final loss, since the curve can be worked out from it later",
         "Move the logging call to the end of each step, after the optimiser update, so it no longer blocks training"], 0,
        "How much detail does a loss curve need to be readable?",
        "One network call per step puts I/O inside the hot loop. A point every 50 or 100 steps draws the same curve. "
        "Dropping the history entirely loses the ability to see how training went, "
        "and moving the call within the step still makes one network call per step.",
        topic="runs", level=4),

    # ------------------------------------------------------------------ reproducible
    mcq("What does it mean for a training result to be \"reproducible\"?",
        ["Rerunning the same code, data and settings gives the same result again",
         "The model scores about as well on new data as it did on the validation data",
         "The code runs from start to finish without errors on another person's machine",
         "The model was trained more than once and the best of the results was kept"], 0,
        "Re-produce: produce again.",
        "Reproducible means repeatable from the record: the same result, or one within a tiny numeric tolerance. Scoring well on new data is generalisation, "
        "a different property: a bad model can be perfectly reproducible.",
        topic="reproducible", level=1),
    tf("A saved model file does not, taken alone, show which data, code version and settings were used to train it.", True,
       "Does a cake tell you the oven temperature?",
       "The model file is the result, not the recipe. It does not record which data rows, code version, "
       "settings or library versions produced it. Those must be logged separately.",
       analogy="A finished cake does not come with its recipe, the brand of flour or the oven setting.",
       topic="reproducible", level=1),
    fill("Git gives every saved version of the code a unique ID. A run should record this commit _____ "
         "so you know exactly which code produced it.",
         "hash",
         "It looks like 3f2a9c1. The same word names what a dict uses to find its keys.",
         "The commit hash identifies one exact snapshot of the code. Recording it with the run answers "
         "\"which code made this model?\" without guessing from dates.",
         topic="reproducible", level=1),
    out("""import hashlib

def fp(data):
    return hashlib.sha256(data).hexdigest()

files = {"train_v1.csv": b"a,b\\n1,2\\n",
         "train_final.csv": b"a,b\\n1,2\\n",
         "train_v2.csv": b"a,b\\n1,3\\n"}
print(len({fp(d) for d in files.values()}))""",
        ["2", "3", "1", "64"], 0,
        "A hash depends on the bytes, not on the file name.",
        "Two of the files have identical content, so they share a hash: 2 distinct fingerprints. "
        "A content hash is a reliable data version; a file name like `final` is not.",
        topic="reproducible", level=2),
    mcq("You start a training run while two source files are edited but not committed. "
        "The run records the current Git commit hash. What is wrong with that record?",
        ["The hash points to the last committed code, not the edited code that actually ran",
         "Nothing: the hash always describes the files exactly as they are on disk at that moment",
         "Git refuses to report a commit hash while any tracked file is modified",
         "The hash changes every time a file is saved, so it is never stable enough to log"], 0,
        "A commit is a snapshot taken at commit time.",
        "Uncommitted edits are not part of any commit. Either commit before running, or record a \"dirty\" flag "
        "and the diff with the run, so the code can be rebuilt.",
        diagram="""
 commit 3f2a9c1  ---->  recorded in the run
       |
       +-- your unsaved-to-Git edits  ---->  what really ran
                (in no commit)""",
        topic="reproducible", level=2),
    mcq("A teammate checks out the same Git commit and uses the same config and seed, but gets a different accuracy. "
        "Which ingredients has the commit NOT pinned down?",
        ["The data (a file kept outside Git may have changed) and the installed library versions",
         "The model architecture and the training loop, which are both defined in the source files",
         "The names and arguments of the functions that the training script calls",
         "The order in which the lines of the training script are executed"], 0,
        "What does a run need that usually does not live in the repository?",
        "A commit fixes the code. The data and the environment normally live elsewhere, so they need "
        "their own version records.",
        diagram="""
   code     data     config    environment   seed
  (commit) (hash)  (settings)  (versions)   (int)
     \\        \\        |          /          /
      +--------+-------+---------+----------+
                       |
                same result again""",
        topic="reproducible", level=2),
    fill("A script that trains from `SELECT * FROM orders` on a live table gets different rows every month, because "
         "rows keep being added and edited. To make the run repeatable, train from an immutable _____ of the table "
         "and record its ID.",
         "snapshot",
         "A frozen copy of the data at one moment. The word also means a quick photograph.",
         "A live table is a moving target. A snapshot (an exported file or a table version) never changes, so its ID "
         "names the exact rows. A date filter in the query helps only if old rows are never edited.",
         topic="reproducible", level=3),
    tf("With the same code, data, config, environment and seed, two GPU training runs of a deep network are certain "
       "to give the same validation accuracy, digit for digit.", False,
       "Is bit-for-bit equality always achievable by default?",
       "Parallel float arithmetic on a GPU can differ in the last bits between runs, and training amplifies that a little, "
       "so a rerun at, say, 0.9132 against 0.9127 can be a normal reproduction. The practical goal is the same result within a stated tolerance.",
       topic="reproducible", level=3),
    out("""a = {"commit": "3f2a9c1", "data_hash": "ab12", "lr": 0.01,
     "seed": 0, "numpy": "2.1.3"}
b = {"commit": "3f2a9c1", "data_hash": "cd34", "lr": 0.01,
     "seed": 1, "numpy": "2.1.3"}
print([k for k in a if a[k] != b[k]])""",
        ["['data_hash', 'seed']", "['commit', 'lr', 'numpy']", "[]", "['ab12', 0]"], 0,
        "The loop keeps the keys whose values differ.",
        "Comparing two run records field by field shows at once what changed: the data and the seed. "
        "This diff is the first step when two runs disagree, and it only works if every ingredient was logged.",
        diagram="""
 field       run a      run b
 commit      3f2a9c1    3f2a9c1
 data_hash   ab12       cd34      <- differs
 lr          0.01       0.01
 seed        0          1         <- differs
 numpy       2.1.3      2.1.3""",
        topic="reproducible", level=3),
    mcq("A colleague cannot reproduce your reported accuracy: they get 1.5 points less. "
        "Which approach finds the cause fastest?",
        ["Diff the two run records field by field, then investigate the first field that differs",
         "Rerun your own job several times and send them the average, since 1.5 points is ordinary seed noise",
         "Ask them to try other seeds until their number matches yours, then record that seed",
         "Retrain with more epochs on both machines, so that both runs converge to the same accuracy"], 0,
        "Treat it like a failing build: find what differs before changing anything.",
        "A 1.5-point gap is usually a different ingredient, not noise. Comparing records "
        "(commit, data hash, config, versions, seed, hardware) narrows it to one field. "
        "Hunting for a seed that matches hides the real difference instead of finding it.",
        analogy="Debugging \"works on staging, fails on prod\": you diff the two deployments, you do not redeploy at random.",
        topic="reproducible", level=4),
    mcq("A project pinned every Python package in a lock file. Two years later, rebuilding the environment fails. "
        "Which explanation is realistic, and what would have prevented it?",
        ["A pinned version is no longer installable (removed, or no build for today's Python or OS); a saved container image would have kept it",
         "Lock files expire once the packages in them are a year old; regenerating the file on a schedule would have prevented it",
         "Pinned versions change their contents as maintainers patch them; using `>=` ranges would have prevented it",
         "A newer pip ignores `==` pins and installs the latest release; keeping the old pip would have prevented it"], 0,
        "A lock file is a list of names. Is it the software itself?",
        "A lock file says what to fetch, but the files must still exist and still fit the machine. For long-lived "
        "results, archive the built environment and note the Python and OS versions. The cost is storage.",
        topic="reproducible", level=4),

    # ------------------------------------------------------------------ seeds
    mcq("What is a random seed?",
        ["The starting number of a pseudo-random generator: the same seed replays the same sequence",
         "The first row of the training data, which the model learns from before the others",
         "A number that measures how random a dataset is: higher means more shuffled",
         "The accuracy of the model before training starts, used as a point of comparison"], 0,
        "A seed is what something grows from.",
        "Computers generate random-looking numbers with a fixed formula. The seed is where that formula starts, "
        "so the same seed replays the same numbers.",
        analogy="A world seed in a game such as Minecraft: type the same seed and you get the same \"random\" world.",
        topic="seeds", level=1),
    out("""import random

random.seed(42)
a = [random.randint(1, 6) for _ in range(3)]
random.seed(42)
b = [random.randint(1, 6) for _ in range(3)]
print(a == b)""",
        ["True", "False", "42", "ValueError"], 0,
        "What does the second `random.seed(42)` do to the generator?",
        "Seeding again with 42 restarts the same sequence, so both lists hold the same three dice rolls.",
        topic="seeds", level=1),
    tf("Setting a random seed makes the randomness in training repeatable, but does not in itself make the model more accurate.", True,
       "What does a seed change: the method, or the random numbers it is given?",
       "A seed only makes the randomness repeatable. Some seeds give slightly higher scores by luck, "
       "but that luck does not carry over to new data.",
       topic="seeds", level=1),
    out("""import numpy as np

rng = np.random.default_rng(0)
a = rng.integers(0, 100, 3).tolist()
b = rng.integers(0, 100, 3).tolist()
print(a == b)""",
        ["False", "True", "[0, 0, 0]", "TypeError"], 0,
        "The generator was seeded once. Does each call start again from the beginning?",
        "A seed fixes the whole sequence, not each call. The second call continues where the first stopped, "
        "so it returns the next three numbers. Rerunning the whole script gives the same `a` and the same `b` again.",
        analogy="A playlist shuffled with a fixed seed: the order is the same every time you start it, "
                "but pressing \"next\" still moves to a different song.",
        diagram="""
 seed 0 -> [85, 63, 51, 26, 30, 4, ...]   one fixed sequence
            \\_________/ \\________/
              call 1       call 2""",
        topic="seeds", level=2),
    out("""import random
import numpy as np

random.seed(0); a = np.random.rand()
random.seed(0); b = np.random.rand()
np.random.seed(0); c = np.random.rand()
np.random.seed(0); d = np.random.rand()
print(a == b, c == d)""",
        ["False True", "True True", "True False", "False False"], 0,
        "Which library's generator does `random.seed` control?",
        "`random.seed` seeds Python's own generator only. NumPy keeps a separate one, so `a` and `b` differ. "
        "Seeding NumPy itself makes `c` and `d` equal. PyTorch has a third generator (`torch.manual_seed`).",
        topic="seeds", level=2),
    mcq("This script gave a reproducible split for weeks. Someone adds the marked debug line, and the split changes "
        "even though the seed is still 1. Why?",
        ["The extra call uses up one number of the sequence, so every later random number is shifted",
         "Calling `random.random()` resets the generator's seed to the current time",
         "A seed applies only to the first random call in a program, so every later call is left unseeded",
         "`random.sample` uses its own hidden generator, which the debug line re-seeded"], 0,
        "Same seed, same sequence. But who takes which number from it?",
        "Reproducibility needs the same seed and the same calls in the same order. One extra draw moves everything "
        "after it. Giving each component its own generator avoids this kind of coupling.",
        code="""import random

random.seed(1)
random.random()                        # <- new debug line
rows = list(range(100))
test_rows = random.sample(rows, 20)""",
        topic="seeds", level=2),
    out("""import numpy as np

def worker_batch(seed):
    rng = np.random.default_rng(seed)
    return tuple(rng.integers(0, 100, 3).tolist())

batches = [worker_batch(7) for worker in range(4)]
print(len(set(batches)))""",
        ["1", "4", "3", "12"], 0,
        "All four workers start from the same seed.",
        "Four workers with the same seed produce the same \"random\" numbers, so there is 1 distinct batch. In data loading "
        "this means every worker applies identical augmentations. Give each worker its own seed, derived from the base seed and the worker number.",
        diagram="""
 worker 0  seed 7 -> flip, crop, rotate
 worker 1  seed 7 -> flip, crop, rotate   same "random"
 worker 2  seed 7 -> flip, crop, rotate   choices, 4 times
 worker 3  seed 7 -> flip, crop, rotate""",
        topic="seeds", level=3),
    out("""import numpy as np
from sklearn.model_selection import train_test_split

X = list(range(10))
rs = np.random.RandomState(0)
_, a = train_test_split(X, test_size=0.3, random_state=rs)
_, b = train_test_split(X, test_size=0.3, random_state=rs)
_, c = train_test_split(X, test_size=0.3, random_state=0)
_, d = train_test_split(X, test_size=0.3, random_state=0)
print(a == b, c == d)""",
        ["False True", "True True", "True False", "False False"], 0,
        "What does the first call do to the shared object `rs`? And what does an integer start each time?",
        "With `random_state=0` each call starts a new generator from 0, so `c` equals `d`. A shared `RandomState` "
        "object is advanced by the first call, so the second split differs. Pass integers when you want each call repeatable on its own.",
        topic="seeds", level=3),
    out("""import statistics as st

acc = [0.91, 0.91, 0.90, 0.925, 0.905]   # five seeds
print(round(st.mean(acc), 3), round(st.stdev(acc), 3))""",
        ["0.91 0.009", "0.91 0.008", "0.925 0.009", "0.91 0.025"], 0,
        "`stdev` is the sample standard deviation: it divides by n - 1.",
        "The mean is 0.91 and the sample standard deviation is about 0.009. Reporting \"0.910 +/- 0.009 over 5 seeds\" "
        "tells a reader how much the score moves by chance. 0.025 is the range (max minus min), not the standard deviation.",
        topic="seeds", level=3),
    tf("Training with 20 different seeds and reporting the validation score of the best seed is a fair way to present a model.", False,
       "What did the best seed have that the others did not?",
       "The best of 20 seeds is mostly luck on that validation set, so the number will not hold on new data. "
       "Report the mean and spread over seeds. A seed is not a setting to tune.",
       topic="seeds", level=3),
    mcq("A random forest trained with five seeds scores 0.910, 0.910, 0.900, 0.925 and 0.905 on validation. "
        "You add a new feature, train once with one seed and get 0.920. What is the sound conclusion?",
        ["None yet: one seed of the new setup falls inside the old setup's seed-to-seed range",
         "The feature adds about 1 point, since 0.920 is clearly above the old mean of 0.910",
         "The feature hurts by half a point, since 0.920 is below the old setup's best score of 0.925",
         "The old model is too unstable to serve as a reference, so no comparison can be made"], 0,
        "How big is the change compared with what a seed alone does?",
        "Seed-to-seed spread here is about 0.9 points (range 2.5 points). A single run at 0.920 could be the old setup "
        "on a good seed. Run the new setup over several seeds too: "
        "a claim needs the gap between means to be clearly larger than the spread.",
        diagram="""
  old setup, five seeds:  x    x    xx             x
  new setup, one seed:                        o
                        --+----+----+----+----+----+--
                        .900 .905 .910 .915 .920 .925""",
        topic="seeds", level=4),
    mcq("A team upgrades NumPy and finds that `np.random.default_rng(0)` followed by the same calls now gives "
        "different numbers in one of their sampling steps. Code and seed are unchanged. What is the right reading?",
        ["A seed fixes the numbers only together with the library's algorithm, which a new release may change",
         "It must be a NumPy bug, because a fixed seed guarantees the same numbers on every version for ever",
         "The seed was not applied: after an upgrade, `default_rng` falls back to a seed taken from the clock",
         "Seeds are honoured only by the older `np.random.seed` interface, not by `default_rng` generators"], 0,
        "A seed is an input to an algorithm. What if the algorithm changes?",
        "The seed fixes the start, and the library's algorithm decides what follows. NumPy's compatibility policy lets "
        "`Generator` methods change their output in a new release when an algorithm is improved. So \"seed 0\" means "
        "something only together with the pinned library version.",
        topic="seeds", level=4),

    # ------------------------------------------------------------------ nondeterminism
    mcq("A program is called non-deterministic when...",
        ["the same code with the same inputs can give different outputs on different runs",
         "it contains a bug that makes it crash on some inputs but not on others",
         "it takes a different amount of time on each run but always gives the same output",
         "it uses random numbers anywhere in its code, even when they are seeded"], 0,
        "Determined = fixed in advance.",
        "Deterministic code always maps the same inputs to the same outputs. Non-deterministic code may not, "
        "which makes results hard to compare and bugs hard to chase. Run time alone does not count, "
        "and seeded random numbers repeat exactly, so they do not count either.",
        topic="nondeterminism", level=1),
    mcq("What is the effect of the seed line in this script?",
        ["Every run gets a different seed, so no run's shuffle can be repeated",
         "Every run gets the same seed, because the clock value is fixed when Python starts",
         "The script fails, because a seed must be a whole number typed in the code",
         "The shuffle is skipped, because `random` ignores a seed that is not an integer"], 0,
        "What does the clock read the next time you run it?",
        "The current time is different on every run, so every run shuffles the data differently: this is the same as not seeding at all. "
        "Use a fixed integer from the config, and log it with the run.",
        code="""import random, time

random.seed(time.time())     # seed taken from the clock
random.shuffle(rows)""",
        lang="text",
        topic="nondeterminism", level=1),
    tf("Two runs of the same training script on the same data can give slightly different accuracy "
       "even when the computer's hardware is working correctly.", True,
       "List the places where a training script uses randomness.",
       "Small differences are normal when something was left unseeded (the split, the shuffle, the starting weights) "
       "or when float additions happen in a different order. It is something to control, not a hardware fault.",
       topic="nondeterminism", level=1),
    out("""import math

old = 0.3            # metric from the first run
new = 0.1 + 0.2      # the same metric, computed another way
print(new == old, math.isclose(new, old))""",
        ["False True", "True True", "False False", "True False"], 0,
        "Floats are rounded after every operation.",
        "0.1 + 0.2 is 0.30000000000000004 in binary floating point, so `==` says False. `math.isclose` compares "
        "within a small tolerance, which is the right way to check that a rerun \"matches\".",
        topic="nondeterminism", level=2),
    out("""files = {"part-2.csv", "part-10.csv", "part-1.csv"}
print(sorted(files))""",
        ["['part-1.csv', 'part-10.csv', 'part-2.csv']",
         "['part-1.csv', 'part-2.csv', 'part-10.csv']",
         "['part-2.csv', 'part-10.csv', 'part-1.csv']",
         "['part-10.csv', 'part-2.csv', 'part-1.csv']"], 0,
        "Strings are sorted character by character, like words in a dictionary.",
        "A set of strings has no fixed order from run to run, so sort it before use. `sorted` gives the same order "
        "every time, but as text: \"part-10\" comes before \"part-2\" because \"1\" sorts before \"2\".",
        topic="nondeterminism", level=2),
    out("""def total(xs):
    t = 0.0
    for x in xs:
        t += x
    return t

print(total([1e16, 1.0, -1e16]), total([1e16, -1e16, 1.0]))""",
        ["0.0 1.0", "1.0 1.0", "1.0 0.0", "0.0 0.0"], 0,
        "A float holds about 16 significant digits. What happens to 1e16 + 1.0?",
        "1e16 + 1.0 rounds back to 1e16, so the 1.0 is lost and the first total is 0.0. In the other order the big "
        "numbers cancel first and the 1.0 survives. Float addition depends on order, which is why parallel sums can differ in the last digits.",
        diagram="""
 (1e16 + 1.0) - 1e16  =  1e16 - 1e16  =  0.0   (1.0 lost)
 (1e16 - 1e16) + 1.0  =  0.0 + 1.0    =  1.0""",
        topic="nondeterminism", level=3),
    fill("An image classifier numbers its classes from the folder names, as shown. It trains well on a laptop, but on "
         "the server the saved model calls every cat a dog, because `os.listdir` returns names in no guaranteed order. "
         "Which built-in function, wrapped around the listing, makes the order the same everywhere? "
         "`classes = _____(os.listdir(\"data/train\"))`",
         "sorted",
         "It returns a new list in alphabetical order.",
         "The order of a directory listing depends on the file system. If `cat` is 0 on one machine and 1 on another, "
         "the same weights mean opposite things. Sort the listing, and save the name-to-number mapping with the model.",
         code="""classes = os.listdir("data/train")      # ['cat', 'dog'] ... or not
label_of = {name: i for i, name in enumerate(classes)}""",
         lang="text",
         topic="nondeterminism", level=3),
    mcq("A text model builds its vocabulary with `vocab = list(set(all_words))` and uses a word's position in the "
        "list as its token ID. Training and evaluation run as two separate Python processes. Evaluation gives nonsense. Why?",
        ["String hashing is randomised per process, so the set's order can differ between the two",
         "`set` drops a few words at random when it removes duplicates, so some IDs go missing",
         "A set keeps insertion order, so the evaluation process must have read the words in another order",
         "The two processes must have run different Python versions, the only way a set's order can change"], 0,
        "Is the order of a set part of its definition?",
        "A set promises membership, not order. For strings the order can change from one process to the next, "
        "so the IDs learned in training no longer point at the same words. Sort the vocabulary and save it as a file.",
        diagram="""
 training process     list(set(words)) -> [the, cat, sat]
                      "cat" has ID 1
 evaluation process   list(set(words)) -> [sat, the, cat]
                      ID 1 now means "the\"""",
        topic="nondeterminism", level=3),
    mcq("A team must show an auditor that a GPU training run can be repeated exactly. "
        "Which statement about forcing deterministic GPU algorithms in a framework such as PyTorch is accurate?",
        ["It works for many models, but it can slow training, and some operations have no deterministic version",
         "It is free: the deterministic algorithms are always at least as fast as the default ones",
         "It is impossible: parallel hardware such as a GPU can never repeat a computation exactly",
         "It is unnecessary: fixing the seed already makes every GPU operation deterministic"], 0,
        "Why would a library ship a non-deterministic algorithm at all?",
        "Some fast GPU kernels combine partial results in an order that varies between runs. Frameworks offer a "
        "deterministic mode: PyTorch's, for example, picks repeatable kernels and raises an error where none exists. "
        "A seed does not cover this, so exactness is a choice to make where it is worth the cost.",
        topic="nondeterminism", level=4),
    mcq("The same container image, data, config and seed are used on a laptop CPU and on a server CPU. Suppose that after "
        "one training step the weights agree to about 15 digits, and after 20,000 steps validation accuracy differs by "
        "a fraction of a point. What is the most likely explanation?",
        ["Maths libraries can round differently on different CPUs, and training amplifies it",
         "One of the two machines must have ignored the seed, because a seed fixes every number in a run",
         "The server must have changed the container image, because an image fixes all behaviour",
         "Any difference in accuracy proves that the two data files differ in at least a few rows"], 0,
        "Tiny differences in a long feedback loop do not stay tiny.",
        "Identical software can still round differently on different hardware, for example when a maths library picks "
        "a routine to suit the CPU or splits a sum over a different number of threads. Each step feeds on the last, so the "
        "runs drift apart. Across machines, expect agreement within a tolerance and judge it over several seeds.",
        topic="nondeterminism", level=4),

    # ------------------------------------------------------------------ environments
    fill("In Python, a private set of installed packages for one project, kept apart from the packages of other "
         "projects, is called a virtual _____.",
         "environment",
         "Project A needs an old pandas. Project B needs a new one. Each gets its own.",
         "Each virtual environment has its own packages and versions, so installing something for one project "
         "cannot break another, and you can list exactly what a project uses.",
         analogy="Like each project having its own `node_modules` folder instead of one global install.",
         topic="environments", level=1),
    mcq("What does it mean to \"pin\" a dependency?",
        ["To name one exact version, such as `numpy==2.1.3`, so that every install gets it",
         "To install the newest version of the package each time the project is set up",
         "To keep a copy of the package's source code inside your own repository",
         "To mark a package as required, so that the install fails without it"], 0,
        "A pin holds something in one place.",
        "A pinned version does not move. Without a pin, an install next month may bring a newer release "
        "that behaves differently.",
        topic="environments", level=1),
    fill("The command `pip _____` prints every installed package with its exact version, "
         "which can be saved to a file as a record of the environment.",
         "freeze",
         "It captures the environment as it is right now, like ice.",
         "`pip freeze > requirements.txt` writes lines such as `pandas==2.2.3`. "
         "Installing from that file later recreates the same package versions.",
         topic="environments", level=1),
    tf("If training code runs correctly on your laptop, it is certain to behave the same way on a teammate's machine.", False,
       "What else is on your laptop besides your code?",
       "Your laptop has its own Python version and package versions. A teammate with other versions can get errors "
       "or, worse, different numbers with no error. Sharing the environment record removes that gap.",
       topic="environments", level=1),
    mcq("Two versions of a requirements file are shown. Which one installs the same versions of these two packages again in six months, and why?",
        ["B: `==` names exact versions, while `>=` in A accepts any newer release",
         "A: `>=` always picks the best available version, so results stay the same over time",
         "Both: pip remembers which versions it installed the first time and reuses them",
         "Neither: the versions that pip installs cannot be controlled from a file"], 0,
        "Read `>=` aloud: \"this version or anything later\".",
        "A range is resolved at install time against whatever has been released by then. "
        "Exact pins give the same versions on every install.",
        code="""# A                      # B
pandas>=2.0              pandas==2.2.3
scikit-learn>=1.4        scikit-learn==1.6.1""",
        lang="text",
        topic="environments", level=2),
    fill("A project pins `scikit-learn==1.6.1` and nothing else. A fresh install months later behaves differently, "
         "because the packages that scikit-learn itself needs (NumPy, SciPy) were resolved to newer versions. "
         "Such dependencies of your dependencies are called _____ dependencies.",
         "transitive",
         "The word for a relation that passes along a chain: A needs B, B needs C.",
         "Pinning one package does not pin what it depends on. A lock file (or a full `pip freeze`) "
         "pins the whole tree, not only the packages you named.",
         analogy="`package.json` names what you asked for; `package-lock.json` fixes the whole tree.",
        diagram="""
 your project
   +-- scikit-learn==1.6.1      pinned by you
         +-- numpy  (a range)   floats unless locked
         +-- scipy  (a range)   floats unless locked
         +-- joblib (a range)   floats unless locked""",
        topic="environments", level=2),
    out("""print("1.10.0" > "1.9.0", (1, 10, 0) > (1, 9, 0))""",
        ["False True", "True True", "True False", "False False"], 0,
        "Strings are compared character by character, not as numbers.",
        "As text, \"1.10.0\" is smaller than \"1.9.0\" because \"1\" sorts before \"9\". As tuples of integers, 10 > 9. "
        "A version check written with string comparison silently takes the wrong branch.",
        topic="environments", level=2),
    mcq("After a library upgrade, a training script with the same data and seed produces a noticeably different model. "
        "No line of the script changed. Which cause is typical, and which habit protects against it?",
        ["A default value the script relies on changed; log every effective setting and pin the version",
         "Upgrades reset the random seed to a new value; set the seed again after every import",
         "The upgrade re-saved the data file in a new format; keep a second copy of the data outside the project",
         "New versions train more slowly, so the model is under-trained; add more epochs"], 0,
        "What does your script use that it never spells out?",
        "Arguments you do not pass take the library's defaults, and defaults are sometimes revised: scikit-learn 0.22 "
        "raised a random forest's default `n_estimators` from 10 to 100. "
        "A record of every effective setting, plus a pinned version, makes the change visible and avoidable.",
        topic="environments", level=3),
    tf("A lock file that pins every Python package of a project leaves the operating-system libraries and the "
       "GPU driver that a training job uses unpinned.", True,
       "What does pip not install?",
       "A lock file covers Python packages only. The interpreter, system libraries and GPU stack sit below it, "
       "and a job can behave differently when they change. Record them with the run, or ship them together as a container image.",
       diagram="""
 +------------------------------+
 | your code                    |
 | Python packages (lock file)  |  <- pip can pin this
 +------------------------------+
 | Python interpreter           |
 | OS libraries, GPU driver     |  <- needs an image
 +------------------------------+""",
        topic="environments", level=3),
    mcq("A team pins every dependency exactly and never upgrades, to keep results stable. A year later a security "
        "scan flags several pinned packages. Which policy balances the two needs?",
        ["Keep exact pins, but upgrade them on a schedule and rerun a reference training run first",
         "Switch to unpinned ranges, so that security fixes arrive automatically with every fresh install",
         "Keep the old pins for good: a reproducible result matters more than a security warning",
         "Upgrade packages by hand on the training server whenever a warning appears"], 0,
        "Pinning says when versions change, not that they never change.",
        "Exact pins make an upgrade a visible, testable event (one commit, checked against a reference run) instead of a surprise. Floating ranges trade security "
        "for silent behaviour changes, and hand-patching a server leaves the record out of date.",
        topic="environments", level=4),
    mcq("A repository's `requirements.txt` pins `pandas==2.2.3`. A result from the shared training server cannot be "
        "reproduced from that file. It turns out someone had upgraded pandas by hand on the server. "
        "What should each run record to catch this?",
        ["The package versions actually installed, captured when the run starts",
         "A hash of `requirements.txt`, to prove that the file itself was not edited",
         "The Git commit only, since `requirements.txt` is already part of the repository",
         "The Python version only, since pip derives the package versions from it"], 0,
        "A requirements file is a plan. What is the fact?",
        "The declared environment and the real one can drift apart. Capturing the installed versions from inside "
        "the run, for example the `pip freeze` output saved as an artifact, records what really executed.",
        diagram="""
 requirements.txt (the plan)    pandas==2.2.3
 server, as installed (fact)    a newer pandas, set by hand
 run record should hold         the fact, taken at run start""",
        topic="environments", level=4),

    # ------------------------------------------------------------------ configs
    mcq("What is a config file in a training project?",
        ["One file that holds the run's settings, kept apart from the code",
         "The file that stores the trained weights, written at the end of training",
         "A log of the warnings and error messages printed while training runs",
         "A list of the Python packages that must be installed to run the code"], 0,
        "Config is short for configuration.",
        "Keeping settings such as learning rate, epochs, data path and seed in one place means you can see them all at once, change them without editing code, "
        "and save the file with each run as its record.",
        analogy="Like the settings or `.env` file of a web app: behaviour changes without touching the code.",
        topic="configs", level=1),
    mcq("In a Jupyter notebook the cells, read from top to bottom, are labelled `In [7]`, `In [3]`, `In [12]`. "
        "What does that tell you?",
        ["The cells were not run from top to bottom, so the results may depend on a hidden order",
         "The notebook has 12 cells in total, and only three of them are shown on this page",
         "The numbers are run times in seconds, so the third cell shown is the slowest one",
         "The three cells ran in parallel, and the numbers show which one finished first"], 0,
        "The number counts executions, in the order they happened.",
        "The label is the execution counter. Out-of-order numbers mean the notebook's memory was built in a different "
        "order from what you read, and running it from the top may give something else.",
        diagram="""
 In [7]:   df = load()            run 7th
 In [3]:   df = df.dropna()       run 3rd  (before the load
 In [12]:  model.fit(df)          run 12th  shown above it)""",
        topic="configs", level=1),
    mcq("The learning rate `0.001` is typed directly into three different places in a training script. "
        "What is the main risk?",
        ["Changing it in one place and missing another, so the run mixes two values",
         "The script runs three times slower, because the value is read three times",
         "Python raises an error when the same constant appears more than once in a file",
         "The model overfits, because the same learning rate is applied three times over"], 0,
        "What happens the day you try 0.01?",
        "A value written in several places can drift apart, and no record shows that it did. Read it once from a config and pass it along, "
        "so there is one source of truth and one thing to log.",
        topic="configs", level=1),
    out("""threshold = 0.5
flags = [s > threshold for s in [0.4, 0.6, 0.8]]
threshold = 0.7      # this line was edited and run again later
print(sum(flags))""",
        ["2", "1", "3", "0"], 0,
        "`flags` was computed once. Does changing `threshold` afterwards recompute it?",
        "`flags` still holds the result for 0.5: two scores pass. This is the notebook trap in miniature: you edit one "
        "cell, the page now says 0.7, but variables computed earlier keep the old value until their cells are rerun.",
        topic="configs", level=2),
    out("""base = {"lr": 0.1, "epochs": 5}
cli = {"lr": 0.01}          # typed on the command line
a = {**base, **cli}
b = {**cli, **base}
print(a["lr"], b["lr"])""",
        ["0.01 0.1", "0.1 0.01", "0.01 0.01", "0.1 0.1"], 0,
        "When a key appears twice, the later one wins.",
        "In a merge the right-hand dict overrides the left. `a` applies the command-line value on top of the base (0.01). "
        "`b` has the order reversed, so the base silently wins (0.1). Overrides go last.",
        topic="configs", level=2),
    fill("Before trusting a number produced in a notebook, use \"Restart kernel and run _____\" to check that "
         "the notebook gives the same result from a clean start.",
         "all",
         "Every cell, from the top, with an empty memory.",
         "Restarting clears every leftover variable, and running all cells in order shows what the visible code "
         "really produces. If the number changes, the earlier result depended on hidden state.",
         topic="configs", level=2),
    out("""import json

a = {"lr": 0.01, "depth": 3}
b = {"depth": 3, "lr": 0.01}
plain = json.dumps(a) == json.dumps(b)
canon = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
print(a == b, plain, canon)""",
        ["True False True", "True True True", "False False True", "True False False"], 0,
        "A dict keeps the order its keys were inserted in, and `json.dumps` writes them in that order.",
        "The two dicts are equal, but their JSON text differs because the keys are written in insertion order. "
        "With `sort_keys=True` the text is the same, so a hash of it is a stable ID for \"this exact config\".",
        topic="configs", level=3),
    out("""base = {"model": {"depth": 3, "lr": 0.1}, "seed": 0}
override = {"model": {"lr": 0.01}}
base.update(override)
print(base["model"])""",
        ["{'lr': 0.01}", "{'depth': 3, 'lr': 0.01}", "{'depth': 3, 'lr': 0.1}", "KeyError"], 0,
        "Does `update` merge the two inner dicts, or swap one whole value for another?",
        "`update` is a shallow merge: the whole `model` section is replaced, and `depth` disappears. Code that later "
        "reads `depth` with a default then trains a different model. Nested configs need a recursive merge.",
        topic="configs", level=3),
    out("""cfg = {"learing_rate": 0.01, "epochs": 5}     # from a config file
lr = cfg.get("learning_rate", 0.1)
print(lr)""",
        ["0.1", "0.01", "KeyError", "None"], 0,
        "Compare the spelling of the two keys.",
        "The file has a typo, so `get` does not find `learning_rate` and quietly returns the default 0.1. "
        "The run trains with the wrong value and no error. Validate configs: reject unknown keys and require the needed ones.",
        topic="configs", level=3),
    out("""import json

cfg = json.loads('{"lr": "1e-3", "epochs": 3}')
print(cfg["lr"] * cfg["epochs"])""",
        ["1e-31e-31e-3", "0.003", "TypeError", "3e-3"], 0,
        "Look at the quotes around the learning rate.",
        "The learning rate arrived as the string \"1e-3\", and a string times 3 is the string repeated. Config values can "
        "arrive as text even without quotes: PyYAML reads `lr: 1e-3` as a string (it wants `1.0e-3`), though some other "
        "YAML parsers read a number. Check types when loading.",
        topic="configs", level=3),
    tf("A run is started with `python train.py --config base.yaml --lr 0.01`, where `base.yaml` says `lr: 0.1`. "
       "A saved copy of `base.yaml`, with nothing else, would record the wrong learning rate for this run.", True,
       "Which settings did the code really receive?",
       "The file says lr 0.1 but the run used 0.01. Settings can come from a file, the command line and environment "
       "variables. Only the final resolved config, after all overrides, describes the run, so log that one object.",
       diagram="""
 base.yaml     lr: 0.1, epochs: 5 --+
 command line  --lr 0.01          --+--> resolved config
                                         lr: 0.01, epochs: 5
                                         (log this one)""",
       topic="configs", level=3),
    mcq("A team's weekly retraining lives in a 60-cell notebook that someone runs by hand. Results differ depending on who "
        "runs it. Which restructuring fixes the cause while keeping what notebooks are good at?",
        ["Move the training steps into a script that takes a config; keep notebooks for exploring",
         "Ban notebooks from the team, and do all exploration and plotting in plain scripts from now on",
         "Keep the notebook, and add a first cell that tells everyone to run all the cells in order",
         "Keep the notebook, but let one named person run it each week so that the results agree"], 0,
        "What makes a script easier to rerun, review and schedule than a notebook?",
        "A script starts from a clean state, takes its settings explicitly, shows readable diffs in review and can be run "
        "by a scheduler. Notebooks stay valuable for exploration, where hidden state costs little, and can import the same functions. A comment does not remove hidden state.",
        analogy="A notebook is a whiteboard; the script is the document you sign. Sketch on one, commit the other.",
        topic="configs", level=4),

    # ------------------------------------------------------------------ comparing
    fill("You trained five models and must choose one to keep. The test set is kept aside for the final report, "
         "so the choice is made on the _____ set.",
         "validation",
         "One set is for learning, one for decisions, one for the final report.",
         "Every choice made by looking at a set makes that set less \"unseen\". Choosing on validation keeps the test "
         "set clean, so its score is an honest estimate for new data.",
         diagram="""
 train       -> fit the weights
 validation  -> compare runs, choose one
 test        -> score the chosen run, once""",
         topic="comparing", level=1),
    tf("Picking the model with the highest test score, and then reporting that same test score as its expected "
       "performance on new data, gives an honest estimate.", False,
       "The test set was used to make a decision.",
       "The winner was chosen partly because the test set happened to suit it, so its test score is too rosy. "
       "Select on validation data and report the test score of that one chosen model.",
       analogy="Choosing the best of five practice papers after seeing the marks, then quoting that mark as your usual level.",
       topic="comparing", level=1),
    fill("The simple reference model (or the current production model) that every new run is compared against "
         "is called the _____.",
         "baseline",
         "It is the line you have to beat.",
         "A score means little alone. If always predicting the majority class already gets 0.90, a model at 0.91 has "
         "learned very little. Log the baseline as a run like any other.",
         topic="comparing", level=2),
    mcq("Run B scores 2 points higher than run A. Between A and B you changed the learning rate and also switched to a "
        "newer version of the dataset. What can you say?",
        ["Only that the two changes together gave +2; splitting it needs runs that change one thing at a time",
         "The learning rate caused the gain, because it is the more important of the two settings",
         "The new data caused the gain, because data matters more than any training setting",
         "Each change contributed 1 point, because the gain is shared equally between them"], 0,
        "Two causes, one effect.",
        "When two things change together their effects are mixed up. One could even have hurt while the other helped more. "
        "Change one ingredient per run, and let the tracker show the difference.",
        analogy="Fixing a bug by changing two things at once: it works now, but you do not know which change fixed it.",
        diagram="""
            old data    new data
 old lr       A  .80      ?
 new lr       ?           B  .82
 The two '?' runs are needed to split the +2.""",
        topic="comparing", level=2),
    tf("Two runs that both log a metric named `val_f1` on the same validation set can be compared directly, even if "
       "one computed macro-averaged F1 and the other micro-averaged F1.", False,
       "Same name, different formula.",
       "On imbalanced classes, macro and micro F1 can differ a lot for the very same predictions. A metric name is "
       "comparable across runs only if the code behind it is the same, so use one shared evaluation function and log its version.",
       topic="comparing", level=3),
    out("""import numpy as np

rng = np.random.default_rng(1)
# 50 runs that all have the same true accuracy, 0.80,
# each measured on 200 validation and 200 test rows
val = rng.binomial(200, 0.8, size=50) / 200
test = rng.binomial(200, 0.8, size=50) / 200
best = int(val.argmax())
print(val[best], test[best])""",
        ["0.875 0.805", "0.8 0.8", "0.805 0.875", "0.875 0.875"], 0,
        "The best of 50 noisy measurements is not a typical one. Is the test score of that run selected for luck too?",
        "All 50 runs are equally good, yet the top validation score is 0.875: that is pure luck. The same run's test "
        "score, which played no part in the choice, falls back to about 0.80. Picking the best of many inflates the validation score.",
        topic="comparing", level=3),
    out("""p, n = 0.900, 500     # run A: accuracy on 500 validation rows
se = (p * (1 - p) / n) ** 0.5
gap = 0.904 - p       # run B scored 0.904 on the same rows
print(round(se, 3), gap > 2 * se)""",
        ["0.013 False", "0.013 True", "0.0 True", "0.13 False"], 0,
        "The standard error of a proportion is sqrt(p(1 - p) / n). Is the gap large next to it?",
        "The standard error is about 1.3 points, so a 0.4-point gap between two runs is well inside the sampling noise "
        "of a 500-row validation set. A larger validation set, or several seeds, is needed before calling it a difference.",
        question="Run B beats run A by 0.4 points on 500 validation rows. Is that more than noise? What does this print?",
        topic="comparing", level=3),
    mcq("A run logs `test_acc` after each of its 50 epochs, and the tracker's run table shows the highest value in each "
        "metric's history. The team quotes that table value as the model's test accuracy. What is wrong, and what should the run log?",
        ["The maximum over epochs is itself a selection made on test data; log a single final test score",
         "Nothing is wrong: the number is honest, because no weight was ever trained on a test row",
         "The table should show the average test score over all epochs, which removes the optimism",
         "Test accuracy falls as training continues, so the first epoch's value is the honest one"], 0,
        "A summary column is a selection rule. Which data is it selecting on?",
        "The maximum over 50 epochs is the best of 50 noisy test measurements, and the model that is shipped may come from "
        "another epoch. No weight saw a test label, but the selection did. Choose the checkpoint on validation, then "
        "log a single final test metric for it.",
        topic="comparing", level=4),
    mcq("Model A (a small linear model) scores 0.912 and model B (a large ensemble, 20 times slower) scores 0.915 on "
        "validation. The standard error of each score is about 0.006. Which choice is easiest to defend?",
        ["Prefer A: the gap is inside the noise, so take the simpler, cheaper model",
         "Prefer B: a higher score is a higher score, however small the gap is",
         "Prefer B: a larger model always does better on new data than a small one",
         "Reject both: a model is usable only if it is significantly better than the other"], 0,
        "When the data cannot tell two options apart, what else decides?",
        "A 0.003 gap with 0.006 of noise is no evidence that B is better. A common convention, the one-standard-error rule, "
        "picks the simplest model whose score is within one standard error of the best. B's extra cost buys nothing "
        "measurable; more validation data could change that.",
        topic="comparing", level=4),

    # ------------------------------------------------------------------ hp-search
    mcq("A tracking tool has a column group called \"params\" for each run. What belongs there?",
        ["The settings chosen before training, such as learning rate and number of trees",
         "The millions of weights that the model learned from the training data during the run",
         "The accuracy and loss that were measured on each split of the data",
         "The names of the files that the training code read its data from"], 0,
        "The word \"parameters\" is used for two different things in ML.",
        "In modelling, \"parameters\" often means learned weights. In a tracker, \"params\" means the inputs of the run: "
        "the hyperparameters and other settings. Weights are saved as an artifact.",
        topic="hp-search", level=1),
    fill("In a hyperparameter search, one training run with one particular combination of values "
         "(say learning rate 0.01 with depth 5) is called a _____.",
         "trial",
         "A search tries many combinations. Each attempt has this name.",
         "Each trial trains and scores one combination. The search is the collection of trials, "
         "and each trial should be logged as its own run.",
         topic="hp-search", level=1),
    fill("A grid search over 4 learning rates, 3 batch sizes and 2 optimisers trains every combination. "
         "That is _____ trials.",
         "24",
         "Every value of one list is paired with every value of the others.",
         "A grid multiplies: 4 x 3 x 2 = 24. Adding one more setting with 5 values would make it 120, "
         "which is why grids get expensive quickly.",
         topic="hp-search", level=1),
    mcq("A search script trains 40 trials but logs only the best one to the tracker. What is lost?",
        ["What was tried: the ranges, the settings that did badly, and the number of attempts",
         "Nothing that matters: the best trial holds all the information the search produced",
         "The best trial's own accuracy, which can only be computed from the other trials",
         "The ability to deploy the best model, since deployment needs all 40 trials"], 0,
        "Imagine a colleague asks \"did you try a smaller learning rate?\"",
        "Without all the trials nobody can tell how wide the search was, which regions failed, or whether the winner "
        "is a clear peak or one lucky point among 40. The losers are part of the evidence.",
        analogy="A lab notebook records the experiments that failed too; that is how the next person avoids repeating them.",
        topic="hp-search", level=2),
    out("""lrs, depths, seeds = 4, 3, 3
minutes_per_run = 20
runs = lrs * depths * seeds
print(runs, runs * minutes_per_run / 60)""",
        ["36 12.0", "12 4.0", "10 3.3", "36 720.0"], 0,
        "Each combination is trained once per seed. The second number is in hours.",
        "4 x 3 settings x 3 seeds = 36 runs, and 36 x 20 minutes = 12 hours. Working out the budget before starting "
        "a search tells you whether to shrink the grid or sample it at random.",
        topic="hp-search", level=2),
    out("""import random

def propose(rng):       # a learning rate from 0.0001 to 0.1
    return round(10 ** rng.uniform(-4, -1), 5)

search = random.Random(0)        # the search's own generator
a = [propose(search) for _ in range(3)]
search = random.Random(0)
b = []
for _ in range(3):
    random.random()              # other code draws a number
    b.append(propose(search))
print(a == b)""",
        ["True", "False", "ValueError", "3"], 0,
        "Which generator does `random.random()` draw from, and which one does `propose` use?",
        "`random.Random(0)` is a separate generator, so numbers that other code draws from the global one do not shift it: "
        "the search proposes the same three learning rates. With one shared generator the extra draws would have changed "
        "every proposal. Give the search its own seeded generator and log that seed.",
        topic="hp-search", level=2),
    out("""import pandas as pd

t = pd.DataFrame({"lr":   [0.1, 0.1, 0.1, 0.01, 0.01, 0.01],
                  "seed": [0, 1, 2, 0, 1, 2],
                  "val":  [0.80, 0.93, 0.79, 0.88, 0.89, 0.87]})
best_trial = t.loc[t["val"].idxmax(), "lr"]
best_mean = t.groupby("lr")["val"].mean().idxmax()
print(best_trial, best_mean)""",
        ["0.1 0.01", "0.1 0.1", "0.01 0.01", "0.01 0.1"], 0,
        "One trial of lr 0.1 is the highest of all. What do its other two seeds say?",
        "The single best trial has lr 0.1 (0.93), but that setting averages 0.84 over its seeds, against 0.88 for lr 0.01. "
        "Ranking settings by their mean over seeds protects against choosing a lucky run.",
        topic="hp-search", level=3),
    mcq("A search tried learning rates 0.001, 0.003, 0.01 and 0.03, with the validation scores shown. "
        "What does the log suggest as the next step?",
        ["Extend the range upward: the best value sits at the edge of what was tried",
         "Stop the search here: 0.03 scored highest, so it is the best learning rate there is",
         "Search more finely between 0.001 and 0.003, the low end of the range that was tried",
         "Repeat the same four values with more epochs, until the four scores agree"], 0,
        "Has the score started to come down anywhere?",
        "A best value on the boundary means the search never saw the peak, which may lie beyond 0.03. You can only notice this if the search space "
        "and all trials were recorded, not just the winner.",
        lang="text", code="""
 val
 0.90 |                    *
 0.87 |             *
 0.83 |      *
 0.80 | *
      +---------------------------
       0.001  0.003  0.01  0.03   learning rate""",
        topic="hp-search", level=3),
    out("""import json

def key(cfg):
    return json.dumps(cfg, sort_keys=True)

grid = [{"lr": lr, "depth": d}
        for lr in (0.1, 0.01) for d in (3, 5, 7)]
done = {key({"depth": 3, "lr": 0.1}), key({"depth": 7, "lr": 0.01})}
todo = [cfg for cfg in grid if key(cfg) not in done]
print(len(grid), len(todo))""",
        ["6 4", "6 6", "6 2", "4 6"], 0,
        "The finished trials were stored with their keys in another order. Does `key` care?",
        "A search that crashed after 2 of 6 trials should resume with the other 4. Giving each trial a canonical key "
        "(sorted JSON of its config) lets the script skip finished ones. Without `sort_keys` the keys would not match and all 6 would rerun.",
        topic="hp-search", level=3),
    mcq("A search uses early stopping of weak trials: some trials were stopped after 5 epochs, others ran all 50. "
        "The results table is then sorted by final validation score to study which settings work. What is the flaw?",
        ["Scores reached after different amounts of training are not comparable with each other",
         "There is no flaw: a lower score always means a worse setting, however long the trial ran",
         "Stopped trials should be deleted from the table, since they carry no information",
         "The table should be sorted by training loss, which does not depend on the epochs run"], 0,
        "A slow starter stopped at epoch 5 was never shown at epoch 50.",
        "A setting such as a small learning rate can look poor early and win later. A stopped trial's score describes "
        "epoch 5, not the setting. Log the epochs each trial ran and compare at equal budget, so later analysis does not treat unlike numbers as alike.",
        diagram="""
 trial  lr      epochs run    val score
 A      0.1     50            0.88
 B      0.001   5 (stopped)   0.71   <- not B's final level
 Sorting by score compares epoch 50 with epoch 5.""",
        topic="hp-search", level=4),
    mcq("A new architecture, tuned with 200 trials, reaches 0.940 on validation. The existing model, tuned with 5 trials "
        "two years ago, reaches 0.932. Before claiming the new architecture is better, what does careful bookkeeping call for?",
        ["A comparison at similar tuning effort: the best of 200 tries owes more to luck than the best of 5",
         "Nothing more: 0.940 is higher than 0.932, and more trials only make a score more reliable",
         "Running 200 more trials of the new architecture, to make its best score more certain",
         "Comparing the training accuracy of the two models, which is not affected by tuning"], 0,
        "How many lottery tickets did each side buy?",
        "The maximum over many noisy trials grows with the number of trials, even with no real improvement. Log the "
        "trial count of every search, give the baseline a comparable budget, and settle it on data that no search has touched.",
        topic="hp-search", level=4),

    # ------------------------------------------------------------------ packaging
    mcq("What is a model's \"signature\"?",
        ["A description of the inputs it expects (names, types, order) and the output it returns",
         "The name and team of the person who trained it, stored inside the model file",
         "A secret key that a caller must send before the model file can be loaded",
         "A checksum of the model file that proves the file has not been changed"], 0,
        "Think of a function signature: `def predict(age: int, income: float) -> float`.",
        "A signature is the model's calling contract. It lets a caller, or an automatic check, know what a valid "
        "request looks like without reading the training code.",
        analogy="An API contract or a function's type hints: what goes in, what comes out.",
        topic="packaging", level=1),
    mcq("A model package (the bundle handed to whoever will use the model) often carries a small input example next to "
        "the model file. What is it for?",
        ["It shows what a valid request looks like and lets you test the loaded model",
         "It is the data that the model is retrained on each time the package is loaded",
         "It replaces the test set: accuracy in production is measured on this example",
         "It stores the model's weights in a form that people can read and edit"], 0,
        "What would you want to copy if you had never seen the training code?",
        "The file gives the weights, but not how to call them. One valid request is something to copy, and running it "
        "is a quick check that the package loads and predicts. The other parts answer other questions: the dependency "
        "list says what to install, and the run ID leads back to the code, data and metrics.",
        diagram="""
 model package
  +-- model file          (the weights)
  +-- signature           (inputs and output)
  +-- input example       (one valid request)
  +-- requirements        (pinned versions)
  +-- run id              (link back to the run)""",
        topic="packaging", level=1),
    tf("A model trained on a plain NumPy array remembers the names of its input columns.", False,
       "What does an array of numbers know about its columns?",
       "A NumPy array carries no column names, so the model knows only how many columns it was given. "
       "The names and their order must be written down in the signature.",
       topic="packaging", level=1),
    out("""from sklearn.linear_model import LinearRegression

X = [[20, 2.0], [30, 3.0], [40, 5.0]]     # age, income
model = LinearRegression().fit(X, [1.0, 2.0, 3.0])
print(model.n_features_in_)
model.predict([[20, 2.0, 1.0]])""",
        ["2\nValueError", "2", "3\nValueError", "2\nTypeError"], 0,
        "The model was fitted on two columns. The request has three.",
        "The model stores how many features it saw (2) and refuses an input with a different count. "
        "That is the one check you get for free. It catches a missing or extra column, not a wrong one.",
        topic="packaging", level=2),
    mcq("A model's signature says `age` is an integer. A client sends `\"age\": \"42\"` (a string). "
        "Where is the best place to deal with this?",
        ["At the boundary: check each request against the signature and reject it with a clear error",
         "Nowhere: a trained model works out what the client meant from the other fields",
         "Inside the model: retrain it on string inputs so that either form is accepted",
         "In the monitoring dashboard, where odd predictions will show up within a week"], 0,
        "Fail early and loudly, or late and quietly?",
        "A check against the signature turns a confusing failure, or a silently wrong prediction, into an immediate "
        "message the client can act on. This is what a recorded signature makes possible.",
        topic="packaging", level=2),
    tf("If a model package stores the ID of the training run that produced it, a deployed model can be traced back "
       "to the code commit, data version, config and metrics behind it.", True,
       "How do you get from a file back to its history?",
       "A run ID in the package ties the model to its tracked record. With only a file such as `model_v7_final.pkl`, "
       "you are guessing which of many training runs made it.",
       topic="packaging", level=2),
    out("""import numpy as np
from sklearn.linear_model import LinearRegression

X = np.array([[20, 2.0], [30, 3.0], [40, 5.0], [50, 6.0]])
model = LinearRegression().fit(X, [1.0, 2.0, 3.0, 4.0])
right = model.predict([[20, 2.0]])[0]      # age, income
swapped = model.predict([[2.0, 20]])[0]    # income, age
print(round(float(right), 2), round(float(swapped), 2))""",
        ["1.0 -0.8", "1.0 1.0", "1.0\nValueError", "ValueError"], 0,
        "Both requests have two numbers. Can the model tell which is which?",
        "With plain arrays the model sees only positions. Swapped columns pass the feature-count check and give a wrong "
        "answer with no error. Validating against the signature catches it. So does fitting and predicting with named "
        "columns: scikit-learn raises an error if a DataFrame's column names or order differ from those at fit time.",
        diagram="""
 trained on:   column 0 = age    column 1 = income
 request 1:        20                2.0        correct
 request 2:        2.0               20         swapped
 Both are "two numbers", so both are accepted.""",
        topic="packaging", level=3),
    out("""from sklearn.linear_model import LogisticRegression

X = [[0.0], [1.0], [2.0], [3.0]]
y = ["spam", "spam", "ham", "ham"]
model = LogisticRegression().fit(X, y)
print(model.classes_.tolist())""",
        ["['ham', 'spam']", "['spam', 'ham']", "[0, 1]", "['spam', 'spam', 'ham', 'ham']"], 0,
        "Is the order taken from where each label first appears in `y`, or from the labels themselves?",
        "`classes_` is sorted, so column 0 of `predict_proba` is `ham` even though `spam` came first in the data. "
        "A caller who assumes \"column 0 is spam\" reads every probability backwards. Put the class order in the output signature.",
        topic="packaging", level=3),
    mcq("A loan model was trained with `income` in lakhs of rupees per year. A new client sends `income` in rupees per "
        "month. The request passes signature validation (`income: float`), and predictions are badly wrong. What does this show, and what helps?",
        ["A signature checks names and types, not meaning; document units and valid ranges, and add range checks",
         "The signature validation has a bug, because a correct check would have rejected the request",
         "The model should be retrained on every unit, so that any way of writing income works",
         "Float is the wrong type for income; declaring it as an integer would have caught this"], 0,
        "150000.0 and 18.0 are both valid floats.",
        "Type checks cannot see units or encodings. Range checks (an income of 150000 lakhs is impossible) and a few "
        "\"golden\" examples that a client can replay catch what the types cannot.",
        topic="packaging", level=4),
    mcq("Version 1 of a model returns the probability of fraud. Version 2 returns a label, 0 or 1, under the same model "
        "name. A downstream service that blocks payments when `output > 0.9` suddenly blocks far more payments, with no errors. "
        "What packaging practice prevents this?",
        ["Record the output signature with each version and treat any change to it as breaking",
         "Check before release that version 2 is at least as accurate as version 1 on the test set",
         "Ask downstream teams to read the training code before they accept a new release",
         "Keep the model name and the output field name unchanged, so that callers need no change"], 0,
        "For the downstream service, the model is an API.",
        "A label of 1 passes `> 0.9`, so every payment the model labels as fraud at its own cut-off is now blocked. "
        "With the usual cut-off of 0.5, that is far more than before. The types still fit, so nothing errors. An output change breaks callers like an API change: it needs a signature diff against the previous version before release, and a planned migration.",
        analogy="Changing what a field in an API response means without bumping the API version.",
        topic="packaging", level=4),
]
