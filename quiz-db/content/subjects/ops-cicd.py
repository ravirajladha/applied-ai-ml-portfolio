from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-cicd"

TOPICS = [
    ("ci-cd-basics", "What CI and CD mean"),
    ("test-pyramid", "The ML test pyramid"),
    ("unit-tests", "Unit tests for feature and preprocessing code"),
    ("data-tests", "Data tests as pipeline gates"),
    ("model-tests", "Model tests"),
    ("ci-for-ml", "CI for ML: pull request vs nightly"),
    ("promotion", "Continuous delivery and promotion gates"),
    ("continuous-training", "Continuous training"),
    ("iac", "Infrastructure and configuration as code"),
    ("review", "Reviewing ML changes"),
]

LESSONS = {
    "ci-cd-basics": lesson(
        "CI/CD is the habit of letting a machine check and ship every change, so that mistakes are "
        "caught minutes after they are made instead of on release day.",
        ["Continuous integration (CI) means everyone merges small changes into the shared branch often, and each change is built and tested automatically.",
         "A pipeline is the list of automated steps a change goes through, such as lint, test, build and deploy. If one step fails, the later steps do not run.",
         "Continuous delivery means every change that passes the pipeline is ready to release, and a person decides when to release it.",
         "Continuous deployment goes one step further: a change that passes every check goes to production with no manual step.",
         "In ML the thing being shipped depends on code, data and a trained model, so the pipeline has to check all three."],
        example="""
commit -> lint -> tests -> build -> staging -> production
                                            ^
   continuous delivery:   a person approves here
   continuous deployment: automatic if checks pass
""",
        lang="text",
        trap="Reading \"continuous deployment\" as \"no checks\". The checks are still there; only the manual approval "
             "is gone. The automated tests become the last line of defence, so they must be stronger, not weaker."),
    "test-pyramid": lesson(
        "The test pyramid tells you how many tests of each kind to write. ML adds two kinds that ordinary "
        "software does not have: tests on the data and tests on the trained model.",
        ["The base is many unit tests: each checks one small function, runs in milliseconds and points straight at the broken line.",
         "Above them are fewer integration tests, which check that parts work together, and a few slow end-to-end tests of the whole system.",
         "ML behaviour comes from code plus data plus a trained model. Code tests can all pass while the data is broken or the model is poor.",
         "So an ML project also needs data tests (is this batch fit to train on?) and model tests (is this trained model good enough to ship?).",
         "Model tests cannot check exact outputs, because retraining changes the numbers a little. They check thresholds and properties instead."],
        example="""
        /\\         few  : end to end, full training
       /  \\              (minutes to hours)
      /----\\       some : integration tests,
     /      \\             data tests, model tests
    /--------\\     many : unit tests of feature code
   /__________\\           (milliseconds each)
""",
        lang="text",
        trap="Relying on one big end-to-end test that trains the model and checks accuracy. It is slow, and when it "
             "fails it cannot say whether the data, the feature code or the training broke."),
    "unit-tests": lesson(
        "Feature and preprocessing code is ordinary code, and it is where many ML bugs hide. A unit test pins "
        "down what one small function must return, so a later edit cannot quietly change it.",
        ["A unit test calls one function with a small hand-made input and compares the result with the answer you worked out by hand.",
         "`assert condition` does nothing when the condition is true and raises `AssertionError` when it is false. Test tools are built on that.",
         "Test the edge cases, not only the normal one: an empty input, a missing value, a zero, a constant column, a category never seen before.",
         "Compare floats with a tolerance (`math.isclose`, `np.allclose`), because `0.1 + 0.2 == 0.3` is False.",
         "Keep unit tests away from networks, databases and big files, so they stay fast and give the same result on every run."],
        example="""
import math

def scale(x, lo, hi):          # min-max scaling
    return (x - lo) / (hi - lo)

assert scale(5, 0, 10) == 0.5          # passes silently
print(0.1 + 0.2 == 0.3)                # False
print(math.isclose(0.1 + 0.2, 0.3))    # True
try:
    scale(5, 3, 3)                     # constant column
except ZeroDivisionError:
    print("edge case found")           # edge case found
""",
        trap="Testing only the normal input. `scale` works on ordinary numbers and divides by zero on a column where "
             "every value is the same. The bug then shows up in production, on the one day the data is constant."),
    "data-tests": lesson(
        "A model trains happily on broken data and gives no error. Data tests are checks on the data itself, "
        "run as a gate: if the batch fails, training does not start.",
        ["Schema test: the expected columns are present with the expected types. A number stored as text sorts and compares wrongly.",
         "Null test: the share of missing values in each column is within a limit you chose.",
         "Range test: every value is possible, such as an age between 0 and 120 or a label that is only 0 or 1.",
         "Uniqueness test: the key that should identify a row, such as `order_id`, has no repeats. Duplicates often come from a bad join.",
         "These checks prove the data has the right form, not that it is true. Wrong labels in the right format still pass."],
        example="""
import pandas as pd
df = pd.DataFrame({"id": [1, 2, 2],
                   "age": [30, None, 150]})
print(list(df.columns) == ["id", "age"])     # True  schema
print(int(df["age"].isna().sum()))           # 1     nulls
print(int((df["age"] > 120).sum()))          # 1     range
print(int(df["id"].duplicated().sum()))      # 1     repeats
ok = df["id"].is_unique and df["age"].notna().all()
print("train" if ok else "stop")             # stop
""",
        trap="Setting every check to zero tolerance. If 2% of pincodes are always missing, a no-nulls rule fails every "
             "day and the team switches the gate off. Set limits from how the data really behaves."),
    "model-tests": lesson(
        "A model test decides whether a trained model is good enough to ship. It turns \"looks fine to me\" "
        "into rules a pipeline can check on its own.",
        ["A threshold test fails the pipeline when a metric on held-out data is below an agreed minimum, or is not better than a baseline.",
         "A baseline is a simple reference to beat: always predicting the most common class, or the model that is live today.",
         "A per-slice test checks the metric for each group (language, device, city). A good average can hide a group where the model fails.",
         "Behavioural tests check properties. Invariance: changing an irrelevant detail must not change the prediction. Directional: a bigger house must not get a lower price.",
         "A non-regression test compares the new model with the current one on the same data and blocks it if it is clearly worse where it matters."],
        example="""
import pandas as pd
df = pd.DataFrame({"city": ["Pune"] * 8 + ["Kochi"] * 2,
                   "correct": [1] * 8 + [0, 1]})
overall = df["correct"].mean()
print(overall, overall >= 0.85)          # 0.9 True
by_city = df.groupby("city")["correct"].mean()
print(by_city.to_dict())   # {'Kochi': 0.5, 'Pune': 1.0}
print(bool((by_city >= 0.85).all()))     # False
""",
        trap="Gating only on the overall metric. 90% overall can be 100% for the big group and 50% for a small one, "
             "and the small group's users get a broken product."),
    "ci-for-ml": lesson(
        "CI time is limited: people wait for it before they can merge. The skill is deciding which checks "
        "run on every pull request and which run later on a schedule.",
        ["A pull request (PR) is a proposed change waiting to be merged. CI runs on each PR and should answer within minutes.",
         "On every PR: linting (automatic checks for style and obvious mistakes), unit tests, and data tests on a small sample.",
         "Also on every PR: a smoke training run, which trains for a moment on a tiny sample only to prove the pipeline still runs end to end.",
         "Nightly or on a schedule: full training, full evaluation with per-slice checks, and long integration tests.",
         "A smoke run says nothing about model quality. Its job is to catch crashes, wrong shapes and NaN losses cheaply."],
        example="""
on: pull_request              # runs for every PR
jobs:
  checks:
    steps:
      - run: ruff check .               # lint
      - run: pytest tests/unit -q       # unit tests
      - run: python validate.py sample.csv
      - run: python train.py --rows 500 --epochs 1
# full training + evaluation: a nightly schedule
""",
        lang="text",
        trap="Putting full training on every PR. CI then takes hours, people batch many changes into one PR or skip "
             "the checks, and the fast feedback that CI exists for is lost."),
    "promotion": lesson(
        "A model does not jump from a laptop to real users. It moves through environments, and it has to "
        "pass a gate before each move.",
        ["Dev is where you experiment. Staging is a copy of production with no real users, for final checks. Production serves real users.",
         "Promotion is moving a version up one environment. A promotion gate is a condition that must hold first: tests pass, the metric beats the baseline, someone approves.",
         "Build the artifact once and promote that same file. Rebuilding or retraining for production gives you something that was never tested.",
         "Only configuration differs between environments: URLs, credentials, number of replicas. The code and the model file stay identical.",
         "Staging finds what CI cannot: real upstream schemas, permissions and latency under realistic load."],
        example="""
dev --gate--> staging --gate--> production
     unit, data,       integration tests,
     model tests       latency budget, approval

the SAME model file moves right; only config changes
gate fails -> the version stays where it is
""",
        lang="text",
        trap="Retraining \"the same\" model again for production. A new seed, newer data or a changed library gives "
             "different weights, so the tests that passed in staging describe a different model."),
    "continuous-training": lesson(
        "Ordinary software changes only when its code changes. A model also goes stale as the world changes, "
        "so teams automate retraining as a pipeline. This is called continuous training (CT).",
        ["CT means a pipeline retrains and re-checks the model automatically, on a schedule or when new data arrives.",
         "The thing CI/CD delivers is then the training pipeline itself. Once deployed, the pipeline is what produces and ships models.",
         "A CT pipeline runs in a fixed order: validate the data, train, evaluate, check the model against the current one, register it, then deploy.",
         "No person watches each run, so the data gate and the model gate are the only protection. A pipeline without gates ships bad models faster.",
         "Evaluate the new model on data it was not trained on, such as the most recent days held back from training."],
        example="""
def run(rows, new_auc, live_auc):
    if rows < 8_000:                 # data gate
        return "stop: too few rows"
    if new_auc <= live_auc:          # model gate
        return "keep live model"
    return "register new model"

print(run(4_000, 0.93, 0.90))   # stop: too few rows
print(run(9_500, 0.89, 0.90))   # keep live model
print(run(9_500, 0.92, 0.90))   # register new model
""",
        trap="Thinking CT means \"retrain and deploy, no questions asked\". A half-loaded table one night would produce "
             "a bad model and ship it. Every automatic run needs the same gates as a manual release."),
    "iac": lesson(
        "If a server or a setting exists only because someone clicked or typed it once, nobody can rebuild "
        "it or review it. Infrastructure and configuration as code put both into files in version control.",
        ["Infrastructure as code (IaC) describes servers, clusters and networks in files. A tool reads the files and creates or changes the real resources.",
         "The files give infrastructure what code already has: history, review before a change, and a way to recreate an environment exactly.",
         "Declarative files state the end result (\"3 replicas\") and the tool works out the steps. Applying them twice changes nothing the second time.",
         "Configuration as code keeps settings such as data paths, hyperparameters and replica counts in versioned files, with a small override per environment.",
         "Configuration drift is when someone edits the real system by hand, so it no longer matches the files. The files are the source of truth."],
        example="""
base = {"model": "fraud-v7", "replicas": 1, "log": "debug"}
prod = {"replicas": 4, "log": "info"}   # production only
cfg = {**base, **prod}                  # later dict wins
print(cfg["model"], cfg["replicas"], cfg["log"])
# fraud-v7 4 info
""",
        trap="Fixing production by hand \"just this once\". The files now describe a system that does not exist, "
             "the next apply of the files can silently undo the fix, and staging no longer matches production."),
    "review": lesson(
        "In an ML change the code diff can be one line while every prediction changes. A reviewer needs "
        "evidence about the data and the model, not only the code.",
        ["A good ML pull request shows three things: what changed in the data, how the metrics moved, and how to reproduce the result.",
         "Data change: which dataset version, how many rows, the date range and the label rate, compared with the version used before.",
         "Metric change: old and new numbers side by side, on the same held-out data, overall and per slice, including the ones that got worse.",
         "Reproducibility: the exact command, config, seed and versions, so that another person or CI can rerun it and get the same numbers.",
         "A small gain may be noise. On 400 test rows an accuracy near 80% has a standard error of about 2 points, so a 2-point gain alone is weak evidence."],
        example="""
old = {"auc": 0.88, "recall": 0.75}
new = {"auc": 0.89, "recall": 0.66}
for k in old:
    print(k, round(new[k] - old[k], 3))
# auc 0.01
# recall -0.09
# AUC looks better, but recall fell 9 points.
""",
        trap="Approving on the headline number. \"Accuracy went from 91% to 93%\" means little until you know it was "
             "the same test set, what happened to each slice, and whether the gain is larger than run-to-run noise."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ ci-cd-basics
    mcq("What does continuous integration (CI) mean?",
        ["Developers merge small changes often, and each change is built and tested automatically",
         "Every change is released to users the moment it is written, with no manual step and no tests in between",
         "The model is retrained automatically whenever new live data arrives",
         "One person integrates everyone's work by hand at the end of each month"], 0,
        "\"Integration\" is about merging your work with everyone else's.",
        "CI is frequent merging plus automatic checks on each change. Releasing is CD, and retraining is a separate idea (continuous training).",
        topic="ci-cd-basics", level=1),
    out("""checks = {"lint": True, "unit tests": True, "data tests": False}
if all(checks.values()):
    print("merge allowed")
else:
    print("merge blocked")""",
        ["merge blocked", "merge allowed", "False", "data tests"], 0,
        "`all(...)` is True only when every value is True.",
        "One failed check is enough to block the merge. That is the point of CI: a change joins the shared branch only when every check is green.",
        topic="ci-cd-basics", level=1),
    fill("The ordered list of automated steps a change goes through (lint, test, build, deploy) is called a CI/CD _____.",
         "pipeline",
         "Things flow through it one stage after another.",
         "A pipeline runs its stages in order. When a stage fails, the later stages do not run, so a broken change never reaches the deploy step.",
         diagram="""
 commit -> [lint] -> [test] -> [build] -> [deploy]
                       X
               fails here: build and deploy never run""",
         topic="ci-cd-basics", level=1),
    tf("Running the tests again in CI on a clean machine can catch problems that a passing run on your own laptop misses.", True,
       "Think of the phrase \"it works on my machine\".",
       "Your laptop has files, installed packages and settings that are not in the repository. A clean machine uses only what is committed, so it finds the missing dependency or the file you forgot to add.",
       analogy="Like asking a friend to cook from your written recipe: they find the step you do from habit and never wrote down.",
       topic="ci-cd-basics", level=1),
    mcq("What is the difference between continuous delivery and continuous deployment?",
        ["Delivery keeps every passing change ready for a person to release; deployment releases it automatically",
         "Delivery ships code changes to the servers, while deployment ships trained models and their data",
         "Delivery runs the full test suite before a release; deployment skips the tests so that it can release faster",
         "They are two names for one practice, in which a person approves each release after the tests pass"], 0,
        "Look for where a human still presses a button.",
        "Both keep the software releasable at all times. The only difference is the last step: a manual release decision (delivery) or an automatic one (deployment).",
        diagram="""
 delivery:   tests pass -> [person approves] -> production
 deployment: tests pass -----------------------> production""",
        topic="ci-cd-basics", level=2),
    mcq("Why does CI ask for small, frequent merges instead of one big merge at the end of a month?",
        ["Small changes conflict less, and a failed check points to one small edit",
         "Small merges are low-risk enough that the automatic tests can be skipped for them",
         "Version control cannot reliably store a single change of thousands of lines",
         "Each merge then reruns less of the code, so every training run finishes sooner"], 0,
        "Imagine finding one bug in 20 changed lines versus 5,000.",
        "The longer branches stay apart, the more they conflict and the harder a failure is to trace. Small merges keep each failure cheap to find and fix.",
        analogy="Like tidying a room every day instead of once a year: each mess is small and you know where it came from.",
        topic="ci-cd-basics", level=2),
    mcq("A team has CI with unit tests on all its code, and every run is green. A model trained this week is still much worse than last week's. What explains this best?",
        ["Code tests say nothing about a change in the data or in the trained model",
         "Green unit tests prove the model is good, so the metric must be measured wrongly",
         "CI only works for ordinary software, so its result means nothing here",
         "The unit tests must be flaky and are passing by luck on each run"], 0,
        "What changed between the two weeks if the code did not?",
        "The same correct code produces a different model from different data. An ML pipeline therefore also needs data tests and model tests, not only code tests.",
        diagram="""
  code ----+
  data ----+--> trained model --> behaviour
  config --+
  unit tests check only the "code" input""",
        topic="ci-cd-basics", level=3),
    tf("Continuous deployment means changes reach production without being checked.", False,
       "What is removed: the checks, or the person?",
       "Only the manual approval is removed. Every change still has to pass the automated gates, which now carry the whole responsibility and so need to be thorough.",
       topic="ci-cd-basics", level=2),
    mcq("A bank has a credit-approval model, where a wrong decision is costly, is regulated and shows its true outcome (a default) only months later. It also has a video-recommendation model whose clicks arrive in minutes. Which release policy fits best?",
        ["Human sign-off for the credit model; continuous deployment with strong gates and quick rollback for the recommender",
         "Continuous deployment for both: if the automatic tests pass, a human step adds delay and no information",
         "Hand-run releases a few times a year for both, because the output of a model can never be fully predicted",
         "Continuous deployment for the credit model, because it changes rarely, and sign-off for the recommender, because it changes often"], 0,
        "Compare the cost of a mistake and how fast you would find out about it.",
        "Automatic release suits changes whose errors are cheap, visible quickly and easy to undo. A credit model fails expensively and its feedback is slow, so a recorded human decision (continuous delivery) is usually worth the delay.",
        topic="ci-cd-basics", level=4),
    # ------------------------------------------------------------------ test-pyramid
    mcq("The \"test pyramid\" is advice about how many tests of each kind to have. What does it say?",
        ["Many fast unit tests, fewer integration tests, and only a few slow end-to-end tests",
         "Mostly end-to-end tests, because each one covers the whole system at once",
         "The same number of tests at every level, to keep the suite balanced",
         "Mostly integration tests, with unit tests only for the hardest code"], 0,
        "A pyramid is wide at the bottom.",
        "Unit tests are cheap, fast and precise, so you can have many. End-to-end tests are slow and vague about what broke, so you keep only a few.",
        diagram="""
        /\\        few:  end-to-end (slow)
       /  \\
      /----\\      some: integration
     /      \\
    /________\\    many: unit (fast)""",
        topic="test-pyramid", level=1),
    mcq("What do ML projects need to test that ordinary software projects do not?",
        ["The data and the trained model, as well as the code",
         "Nothing extra: a model is built by code, so code tests cover it",
         "Only how fast training runs on the available hardware",
         "The code only, but with every test run twice to allow for randomness"], 0,
        "What decides how a model behaves, besides the code?",
        "A model's behaviour is learned from data. So besides code tests there are data tests and model tests, each catching failures the others cannot see.",
        diagram="""
 ordinary software:  code tests
 ML system:          code tests + data tests + model tests""",
        topic="test-pyramid", level=1),
    tf("If every unit test of the training code passes, the trained model is guaranteed to make good predictions.", False,
       "Correct code can be fed bad data.",
       "Unit tests show the code does what it was written to do. Whether the model is good depends also on the data and on what the training learned, which only data tests and model tests can check.",
       topic="test-pyramid", level=1),
    out("""suite = {"unit": (200, 0.05), "integration": (20, 3), "model": (2, 300)}
for name, (n, sec) in suite.items():
    print(name, n * sec)""",
        ["unit 10.0\nintegration 60\nmodel 600",
         "unit 200\nintegration 20\nmodel 2",
         "unit 10.0\nintegration 60\nmodel 300",
         "unit 600\nintegration 60\nmodel 10.0"], 0,
        "Each pair is (number of tests, seconds per test).",
        "200 unit tests cost 10 seconds in total, while 2 model tests cost 10 minutes. That is why the pyramid has many cheap tests at the bottom and few costly ones at the top.",
        question="Each entry is (number of tests, seconds per test). What does this print?",
        topic="test-pyramid", level=2),
    out("""def mean_age(rows):
    return sum(rows) / len(rows)

assert mean_age([20, 40]) == 30      # the unit test passes
live = [25, 31, -1, -1]              # -1 means "unknown" upstream
print(mean_age(live))""",
        ["13.5", "28.0", "30.0", "AssertionError"], 0,
        "The function does exactly what it was written to do, on whatever it is given.",
        "The code is correct and its unit test passes, yet the result is nonsense because the data uses -1 for \"unknown\". Only a data test (age must be 0 or more) catches this.",
        question="The unit test on the function passes. What does the last line print?",
        topic="test-pyramid", level=2),
    fill("A test that checks several parts working together, for example the feature code, the model and the API in one call, is an _____ test.",
         "integration",
         "It sits in the middle of the pyramid.",
         "Unit tests check one function alone. Integration tests check that the pieces fit: the feature code produces what the model expects, and the API returns what callers expect.",
         topic="test-pyramid", level=2),
    mcq("Why is `assert model.predict(x) == 0.8731` a poor test for a trained model?",
        ["A retrain or a new seed shifts the number slightly, so it fails with nothing wrong",
         "`assert` cannot compare floating-point numbers, so this test raises an error on every run",
         "A model must be tested on the whole test set and never on a single chosen input",
         "A single prediction takes too long to compute inside an automated test run"], 0,
        "Will a retrained model give the very same fourth decimal?",
        "Exact outputs of a learned model are not stable across retrains, seeds or library updates. Good model tests assert things that should stay true: a metric above a minimum, or a prediction that moves in the expected direction.",
        topic="test-pyramid", level=3),
    mcq("A model-accuracy test fails about once in five CI runs with no change to code or data. What is the right response?",
        ["Fix the seeds, and set the threshold with a margin from the measured run-to-run spread",
         "Re-run CI until it passes, since four green runs out of five already show that the model is fine",
         "Delete the test, since a test that sometimes fails cannot be trusted by anyone",
         "Lower the threshold until it never fails, whatever the model then scores"], 0,
        "A test that sometimes fails is telling you about variance.",
        "A flaky test trains people to ignore red builds. Control the randomness so the test repeats, and place the threshold outside normal variation so that a failure means a real problem.",
        topic="test-pyramid", level=3),
    mcq("A team's only automated test trains the full model for three hours and asserts accuracy above 0.90. What is the main weakness of this design, and the fix?",
        ["Failures arrive late and do not say what broke; add unit tests, data tests and a tiny smoke run",
         "Nothing is wrong: one end-to-end test exercises every part, so separate smaller tests would only repeat it",
         "The threshold is the weakness: raise it to 0.99 so that weaker models are caught, and keep the single test",
         "The run is too short to be trusted; train for longer and repeat it three times before each merge"], 0,
        "When it goes red, where do you start looking?",
        "This is an upside-down pyramid. One slow test at the top gives slow, non-specific feedback. Pushing checks down to cheaper layers finds most bugs in seconds and names the broken part. The full run can stay, on a schedule.",
        analogy="Like testing a car only by a long road trip: when it stops, you do not know whether it was the fuel, the battery or a tyre.",
        topic="test-pyramid", level=4),
    tf("Fixing the random seed makes a model test repeatable, but it does not show how much the score would move with another seed.", True,
       "What does a fixed seed stop you from seeing?",
       "A fixed seed makes one run repeatable, which a test needs. It hides the spread across seeds, which may be large. Measure that spread separately by training with several seeds.",
       topic="test-pyramid", level=4),
    # ------------------------------------------------------------------ unit-tests
    mcq("What is a unit test?",
        ["An automatic check that one function returns the expected result for a known input",
         "A test of the whole product by a group of real users before it is released",
         "A measurement of the model's accuracy on the held-out test set after training",
         "A check that the server has enough memory and disk to run the code"], 0,
        "\"Unit\" means one small piece of code.",
        "A unit test isolates one function, feeds it an input whose correct answer you know, and fails if the answer differs. It runs in milliseconds.",
        topic="unit-tests", level=1),
    out("""def clean_city(s):
    return s.strip().lower()

try:
    assert clean_city("  Pune ") == "pune"
    assert clean_city("DELHI") == "Delhi"
    print("all passed")
except AssertionError:
    print("a test failed")""",
        ["a test failed", "all passed", "delhi", "all passed\na test failed"], 0,
        "What does `.lower()` do to \"DELHI\"?",
        "The first assert holds. The second expects \"Delhi\" but the function returns \"delhi\", so `assert` raises AssertionError and the except branch prints. Here the test's expectation is what is wrong.",
        topic="unit-tests", level=1),
    fill("In Python, the statement `_____ x == 3` does nothing when the condition is true and raises an error when it is false. Tests are built on it.",
         "assert",
         "It is also an English word meaning \"to state firmly\".",
         "`assert condition` raises AssertionError when the condition is false. A test is a function full of asserts; if none raises, the test passes.",
         topic="unit-tests", level=1),
    out("""import math

def to_rupees(paise):
    return paise / 100

x = to_rupees(10) + to_rupees(20)
print(x == 0.3, math.isclose(x, 0.3))""",
        ["False True", "True True", "False False", "True False"], 0,
        "0.1 and 0.2 cannot be stored exactly in binary.",
        "0.1 + 0.2 is 0.30000000000000004, so `==` is False. Tests on floats must compare with a tolerance, using `math.isclose` or `np.allclose`.",
        topic="unit-tests", level=2),
    out("""def min_max(xs):
    lo, hi = min(xs), max(xs)
    return [(x - lo) / (hi - lo) for x in xs]

print(min_max([2, 4, 6]))
print(min_max([5, 5, 5]))""",
        ["[0.0, 0.5, 1.0]\nZeroDivisionError",
         "[0.0, 0.5, 1.0]\n[0.0, 0.0, 0.0]",
         "[0.0, 0.5, 1.0]\n[nan, nan, nan]",
         "[2, 4, 6]\n[5, 5, 5]"], 0,
        "What is `hi - lo` when every value is the same?",
        "A constant column gives hi - lo = 0, and dividing plain Python numbers by zero raises ZeroDivisionError. A unit test with this edge case finds the bug before a constant column in real data does.",
        topic="unit-tests", level=2),
    tf("A unit test for a feature function should read its input from the production database, so that it runs on real data.", False,
       "What happens to the test when the database is slow, down or simply has new rows?",
       "A unit test needs a small fixed input whose right answer is known. Production data changes and needs a network, so the test becomes slow and gives different results on different days.",
       topic="unit-tests", level=2),
    out("""import numpy as np
import pandas as pd

got = pd.Series([1.0, np.nan])
want = pd.Series([1.0, np.nan])
print(bool((got == want).all()), got.equals(want))""",
        ["False True", "True True", "False False", "True False"], 0,
        "NaN is not equal to anything, not even to itself.",
        "`==` gives False where both sides are NaN, so the element-wise comparison fails although the two Series match. `.equals` (and pandas' testing helpers) treat NaNs in the same place as equal.",
        topic="unit-tests", level=3),
    out("""import numpy as np
from sklearn.preprocessing import StandardScaler

train = np.array([[1.0], [3.0]])
test = np.array([[100.0]])
sc = StandardScaler().fit(train)
print(sc.mean_[0], sc.transform(test)[0, 0])""",
        ["2.0 98.0", "2.0 100.0", "34.67 1.41", "2.0 49.0"], 0,
        "The scaler learns its mean and standard deviation from `train` only.",
        "The mean is 2.0 and the standard deviation 1.0, both from the training rows, so 100 becomes (100 - 2) / 1 = 98. A unit test that asserts `sc.mean_` equals the training mean guards against fitting on test data by mistake.",
        topic="unit-tests", level=3),
    mcq("Why do good unit tests for preprocessing use a tiny hand-written DataFrame instead of a sample of last month's real data?",
        ["You can work out the expected output by hand, and the test stays fast",
         "Real data always contains errors, so a test that uses it can never pass",
         "pandas cannot load a file of real data from inside a test function",
         "A small DataFrame makes the preprocessing code itself more accurate"], 0,
        "To assert a result you must know the right answer in advance.",
        "A test needs an expected value you trust. On thousands of real rows the only \"expected\" output you have is what the code already produces, which tests nothing. A tiny fixed input also keeps the test fast and repeatable.",
        analogy="Like checking a calculator with 2 + 2: you pick a sum whose answer you already know.",
        topic="unit-tests", level=3),
    mcq("A feature \"days since last order\" is computed in SQL for training and in Python inside the prediction service. Which CI test best protects against the two versions drifting apart?",
        ["Run both versions on the same fixed rows, edge cases included, and assert that the outputs match",
         "Unit test each implementation separately against its own hand-written expected values",
         "Require that the SQL file and the Python file are always changed together in the same commit",
         "Compare the feature's average in training with its average in production once every year"], 0,
        "Two tests that each pass can still disagree with each other.",
        "Separate tests can both be green while the two versions treat nulls or time zones differently. A parity test on shared rows compares them directly, with a small tolerance for floats. Better still is one shared implementation, which removes the risk.",
        diagram="""
 fixed rows --+--> SQL version    --> output A
              +--> Python version --> output B
 test: A matches B within a tolerance""",
        topic="unit-tests", level=4),
    # ------------------------------------------------------------------ data-tests
    mcq("Why run checks on the data before training starts?",
        ["Broken data raises no error in training and quietly gives a bad model",
         "Training always crashes on bad data, and the checks make the crash message nicer",
         "The checks clean the data as they run, so the model then trains in much less time",
         "The checks replace the need for a held-out test set after training"], 0,
        "Does a model complain when an age column contains -1?",
        "A model fits whatever numbers it is given. A data test acts as a gate: a failed batch stops the pipeline before hours of compute are spent on a model nobody should use.",
        analogy="Like checking the vegetables before cooking: a spoiled one is cheap to throw out now, and ruins the whole dish later.",
        topic="data-tests", level=1),
    out("""import pandas as pd

df = pd.DataFrame({"age": [25, None, 40],
                   "city": ["Pune", "Delhi", None]})
print(df.isna().sum().tolist())""",
        ["[1, 1]", "[2, 2]", "[0, 0]", "2"], 0,
        "`isna()` marks missing cells; `sum()` counts them per column.",
        "Each column has one missing value. A null test compares these counts (or shares) with a limit and fails the batch when a column is missing too much.",
        topic="data-tests", level=1),
    fill("The list of columns a table must have, with the type of each one, is called its _____.",
         "schema",
         "Databases use the same word for a table's structure.",
         "A schema test checks that the expected columns exist with the expected types. It catches a renamed column or a number that arrived as text.",
         topic="data-tests", level=1),
    mcq("Which of these is a range test on a dataset?",
        ["Every value in `age` is between 0 and 120",
         "The column `age` exists and holds numbers",
         "No two rows have the same `user_id`",
         "The function `clean_age` returns an integer"], 0,
        "A range has a lowest and a highest allowed value.",
        "A range test checks that values are possible. \"Column exists\" is a schema test, \"no repeats\" is a uniqueness test, and testing a function is a unit test of code.",
        topic="data-tests", level=1),
    out("""import pandas as pd

df = pd.DataFrame({"id": [1, 2, 2], "age": [30, -5, 41]})
problems = []
if df["id"].duplicated().any():
    problems.append("duplicate id")
if not df["age"].between(0, 120).all():
    problems.append("age out of range")
print(problems)""",
        ["['duplicate id', 'age out of range']", "['duplicate id']", "['age out of range']", "[]"], 0,
        "Check each rule against the three rows.",
        "id 2 appears twice and age -5 is outside 0 to 120, so both rules fail. A data-validation step is just a list of such rules; any entry in `problems` stops the pipeline.",
        topic="data-tests", level=2),
    out("""import pandas as pd

df = pd.DataFrame({"amount": ["100", "250", "75"]})
print(df["amount"].dtype == "int64", df["amount"].max())""",
        ["False 75", "True 250", "False 250", "True 75"], 0,
        "The values are in quotes. How are strings compared?",
        "The column holds text, so it is not int64, and `max` compares character by character: \"7\" beats \"2\" and \"1\". A schema test on the dtype catches this before a wrong maximum or sort reaches a feature.",
        topic="data-tests", level=2),
    mcq("A join leaves some `order_id` values appearing twice in a table. The table is then split at random into training rows and test rows. Why should a uniqueness test stop the pipeline before the split?",
        ["Copies of one order can land in both the training and the test rows",
         "Duplicate rows make pandas raise an error as soon as the table is split",
         "Duplicates only waste a little disk space and do no other harm",
         "A model cannot be trained on a table that has repeated rows"], 0,
        "What happens when the model is tested on a row it has already seen?",
        "A join that matches one row to many silently multiplies rows. After a random split the model can be tested on an order it has already trained on, so the reported metric is better than the truth. Repeats also count some orders twice.",
        diagram="""
 orders     payments          joined table
 id 7   x   id 7 (card)  ->   id 7
            id 7 (retry)      id 7   <- one order, two rows""",
        topic="data-tests", level=2),
    out("""import pandas as pd

def gate(df):
    assert df["label"].isin([0, 1]).all(), "bad label"
    assert df["label"].mean() > 0.01, "almost no positives"
    return "train"

df = pd.DataFrame({"label": [0, 0, 1, 2]})
try:
    print(gate(df))
except AssertionError as e:
    print("stopped:", e)""",
        ["stopped: bad label", "train", "stopped: almost no positives", "AssertionError"], 0,
        "The asserts run in order; the first one that fails ends the function.",
        "The label 2 is not allowed, so the first assert raises with its message and \"train\" is never returned. This is a gate: the step after it runs only if every check holds.",
        topic="data-tests", level=3),
    mcq("A rule \"no nulls allowed in `pincode`\" fails the training pipeline every day, because about 2% of customers never give a pincode. What is the better design?",
        ["Set the limit from how the data normally behaves, for example fail above 5% nulls",
         "Keep the rule: a gate that fails every day is proof that it is doing its job",
         "Remove all null checks from the pipeline, since they only cause trouble",
         "Fill the nulls with a random valid pincode so that the rule passes"], 0,
        "A gate that is always red gets switched off.",
        "Limits should separate normal from abnormal. A rule that fires on normal data teaches the team to ignore or disable it, and then a real jump to 40% nulls goes unnoticed. Zero tolerance still suits values that are impossible, such as a negative age.",
        topic="data-tests", level=3),
    tf("A batch can pass its schema, null, range and uniqueness tests while many of its labels are wrong.", True,
       "Would swapping the labels 0 and 1 break any of those four tests?",
       "These tests check form: columns, types, allowed values. Labels that are wrong but well-formed pass all of them. Label quality needs other evidence, such as spot checks or label-rate comparisons.",
       topic="data-tests", level=3),
    mcq("A team writes its data tests by profiling today's table and asserting what it finds: exactly 1,204,551 rows, mean amount 412.7, exactly 31 cities. What is wrong with this approach?",
        ["The tests encode whatever is in today's data, bugs included, and fail on every normal change",
         "Nothing: the tighter a test is, the safer the pipeline, so exact values are the strongest possible rules",
         "Only the speed: profiling is slow, so the exact values should be cached and reused for a year",
         "Row counts and means can never be tested, so only column names and types should be asserted"], 0,
        "What happens tomorrow, when 900 honest new rows arrive?",
        "A test should state a requirement (amount is positive, row count within 20% of last week), not a snapshot. Snapshot tests give false alarms on healthy data and bless any bug that was present on the day of profiling.",
        topic="data-tests", level=4),
    # ------------------------------------------------------------------ model-tests
    mcq("A pipeline has the rule \"recall on the held-out set must be at least 0.80\". What kind of check is this?",
        ["A model test: it fails the pipeline when the model's metric is below a minimum",
         "A unit test: it checks that one function of the feature code returns the right value",
         "A schema test: it checks the columns and types of the training data",
         "A lint rule: it checks the style of the code that computes recall"], 0,
        "It is about the trained model's score, not about code or raw data.",
        "A threshold test turns \"is the model good enough?\" into a yes or no that a pipeline can act on. Held-out means data the model was not trained on.",
        diagram="""
 recall
  0.86 |  o  model B  -> passes
  0.80 |------------------------  minimum (the gate)
  0.74 |  o  model A  -> blocked""",
        topic="model-tests", level=1),
    out("""baseline, candidate = 0.80, 0.83
min_gain = 0.01
print("pass" if candidate >= baseline + min_gain else "fail")""",
        ["pass", "fail", "0.83", "True"], 0,
        "The candidate must reach baseline + min_gain.",
        "The bar is 0.80 + 0.01 = 0.81 and the candidate scores 0.83, so the gate passes. Asking for a minimum gain stops a model that is only equal to the old one from being shipped for nothing.",
        topic="model-tests", level=1),
    fill("A simple reference result that a new model must beat, such as always predicting the most common answer, is called a _____.",
         "baseline",
         "It is the line you measure everything else from.",
         "A metric means little alone. Comparing with a baseline (a trivial rule, or the model that is live today) shows whether the new model adds anything.",
         analogy="Like a new batsman's average: 35 sounds fine until you learn the player he replaces averaged 50.",
         topic="model-tests", level=1),
    out("""import pandas as pd

df = pd.DataFrame({"lang": ["en"] * 6 + ["hi"] * 2,
                   "ok": [1, 1, 1, 1, 1, 1, 0, 1]})
print(df["ok"].mean())
print(df.groupby("lang")["ok"].mean().to_dict())""",
        ["0.875\n{'en': 1.0, 'hi': 0.5}",
         "0.875\n{'en': 0.875, 'hi': 0.875}",
         "0.75\n{'en': 1.0, 'hi': 0.5}",
         "0.875\n{'en': 0.75, 'hi': 0.25}"], 0,
        "`ok` is 1 when the prediction was right. Work out the average for each language.",
        "Overall accuracy is 7/8 = 0.875, but Hindi inputs are right only half the time. A per-slice test reports each group, so a large group cannot hide a small one that fails.",
        analogy="Like a team's average score of 87%: it does not show that one member got half the answers wrong.",
        topic="model-tests", level=2),
    out("""import numpy as np
from sklearn.dummy import DummyClassifier

y = np.array([0] * 95 + [1] * 5)
X = np.zeros((100, 1))
base = DummyClassifier(strategy="most_frequent").fit(X, y)
print(base.score(X, y))""",
        ["0.95", "0.5", "0.05", "1.0"], 0,
        "This \"model\" always predicts the most common label.",
        "Always answering 0 is right for 95 of 100 rows. So on this data a model that reports 95% accuracy has shown nothing beyond that trivial rule: set the threshold against the baseline, and on a metric such as recall.",
        topic="model-tests", level=2),
    fill("A behavioural test that changes an irrelevant detail of the input, such as the customer's name, and requires the prediction to stay the same is an _____ test.",
         "invariance",
         "The output must not vary.",
         "Invariance tests state what should make no difference. If a loan score moves when only the name changes, the model has learned something it should not use.",
         topic="model-tests", level=2),
    mcq("Which of these is a directional expectation test for a house-price model?",
        ["All else equal, a larger area must not give a lower predicted price",
         "The mean absolute error on the held-out test set must be below 5 lakh rupees",
         "The training data must have no missing values in the price column",
         "The prediction function must return exactly one float for each input row"], 0,
        "It says which way the output should move when one input moves.",
        "A directional test encodes domain knowledge as a property. It needs no labels: you compare two predictions for inputs that differ in one known way.",
        diagram="""
 input A: 900 sq ft  -> price A
 input B: 1200 sq ft -> price B     (all else equal)
 test passes if price B >= price A""",
        topic="model-tests", level=2),
    tf("A new model with higher overall accuracy than the old one may still be less accurate for one group of users.", True,
       "Think about what an average over groups of different sizes can hide.",
       "A gain on a large group can outweigh a drop on a small one. That is why a non-regression test compares the two models slice by slice, not only overall.",
       topic="model-tests", level=2),
    out("""from sklearn.tree import DecisionTreeClassifier

X = [[30, 0], [32, 0], [31, 1], [33, 1]]   # [income, gender]
y = [0, 0, 1, 1]                           # loan approved?
m = DecisionTreeClassifier(random_state=0).fit(X, y)
a = int(m.predict([[31, 0]])[0])
b = int(m.predict([[31, 1]])[0])           # only gender changed
print(a, b, "invariant" if a == b else "NOT invariant")""",
        ["0 1 NOT invariant", "1 1 invariant", "0 0 invariant", "1 0 NOT invariant"], 0,
        "Which column separates the two labels perfectly in the training rows?",
        "In the training rows gender alone predicts the label, so the tree splits on it. Two applicants with the same income then get different answers. Accuracy is 100% here; only the invariance test shows the problem.",
        topic="model-tests", level=3),
    out("""champ = {"all": 0.90, "new_users": 0.82}
cand = {"all": 0.92, "new_users": 0.74}
tol = 0.02
failed = [k for k in champ if cand[k] < champ[k] - tol]
print(failed or "promote")""",
        ["['new_users']", "promote", "['all', 'new_users']", "['all']"], 0,
        "A slice fails when the candidate is more than `tol` below the current model.",
        "Overall the candidate is better (0.92 against 0.90), but for new users it falls from 0.82 to 0.74, far beyond the 0.02 tolerance. The non-regression gate blocks it.",
        question="`champ` holds the current model's scores and `cand` the new model's. What does this print?",
        topic="model-tests", level=3),
    out("""import math

baseline, candidate = 0.80, 0.83
need = baseline + 0.03
print(candidate >= need)
print(candidate >= need or math.isclose(candidate, need))""",
        ["False\nTrue", "True\nTrue", "False\nFalse", "True\nFalse"], 0,
        "What is 0.80 + 0.03 in binary floating point?",
        "0.80 + 0.03 is stored as 0.8300000000000001, a hair above 0.83, so the plain comparison fails a model that exactly meets the bar. Gates on floats should use a tolerance or rounded values.",
        topic="model-tests", level=3),
    out("""import statistics as st

live = [0.842, 0.848, 0.845]    # same model, 3 seeds
cand = [0.846, 0.851, 0.849]
gain = st.mean(cand) - st.mean(live)
noise = st.stdev(live)
print(round(gain, 4), round(noise, 4), gain > 2 * noise)""",
        ["0.0037 0.003 False", "0.0037 0.003 True", "0.004 0.001 True", "0.0037 0.0037 False"], 0,
        "Compare the size of the gain with how much one model moves between seeds.",
        "The candidate is better by 0.0037 on average, but one model moves by about 0.003 from seed to seed, so the gain does not clear the bar of twice that spread. The factor 2 and three seeds make a rough rule, not a formal test; more seeds give a sharper answer.",
        question="Each list holds one model's score from three training runs with different seeds. The team's rule of thumb counts a gain as real only if it is more than twice the seed-to-seed standard deviation. What does this print?",
        topic="model-tests", level=4),
    mcq("For a year, every candidate model has been gated on the same test set, and the best-scoring of several hundred candidates was shipped each time. What is the risk?",
        ["The choices have become fitted to that set, so the winner's score is probably optimistic",
         "None: a test set cannot be overfitted, because no model was ever trained on its rows",
         "Only staleness: the set is a year old, but its score is still an unbiased estimate for the chosen model",
         "The opposite bias: reusing a test set makes every later model look worse than it really is"], 0,
        "Picking the best of many tries on one dataset is itself a kind of fitting.",
        "Each selection leaks a little information about the test set into the choice of model. After hundreds of selections the winning score partly reflects luck on those rows. A hold-out that is used rarely, or a refreshed test set, gives a more honest number.",
        topic="model-tests", level=4),
    # ------------------------------------------------------------------ ci-for-ml
    mcq("A pull request (PR) is a proposed change waiting to be merged into the shared branch. What normally happens in CI when one is opened?",
        ["Automatic checks such as linting and tests run on the change",
         "The change goes straight to production, and the checks run afterwards",
         "The full model is retrained on all the data before anyone may comment",
         "Nothing runs until a reviewer approves and starts the checks by hand"], 0,
        "CI exists to check a change before it joins everyone else's work.",
        "Opening or updating a PR triggers the checks. Reviewers and the author see green or red before the merge, so a broken change is stopped at the door.",
        topic="ci-for-ml", level=1),
    mcq("What does a linter do?",
        ["It reads the code without running it and reports style problems and obvious mistakes",
         "It runs the unit tests and reports which of them failed and on which line",
         "It trains the model on a small sample and reports the accuracy it reached",
         "It measures how long each function takes to run and flags the slow ones"], 0,
        "It is the cheapest check in the pipeline, done in seconds.",
        "Linting is static: no code runs. It catches slips such as an unused import or an undefined name early, which is why it is usually the first step on every pull request.",
        topic="ci-for-ml", level=1),
    tf("A model takes three hours to train in full. Every pull request should run that full training before it is allowed to merge.", False,
       "How long would people wait for each merge?",
       "Checks on a pull request must answer in minutes, or people stop waiting for them. So they use fast tests and a tiny training run, and the three-hour training runs on a schedule.",
       topic="ci-for-ml", level=1),
    out("""tests = {"lint": 5, "unit": 40, "smoke_train": 90,
         "full_train": 7200}          # seconds
on_pr = [t for t, sec in tests.items() if sec <= 120]
print(on_pr, sum(tests[t] for t in on_pr))""",
        ["['lint', 'unit', 'smoke_train'] 135",
         "['lint', 'unit'] 45",
         "['lint', 'unit', 'smoke_train', 'full_train'] 7335",
         "['full_train'] 7200"], 0,
        "Only checks of 120 seconds or less are kept for the pull request.",
        "Lint, unit tests and the smoke run fit the budget and take 135 seconds together. The two-hour full training is left for a nightly job.",
        topic="ci-for-ml", level=2),
    mcq("In this CI workflow, what is the purpose of the last step?",
        ["A smoke run: it proves the training code still runs end to end",
         "A release step: it produces the model that will be deployed to production",
         "An evaluation: it measures the final accuracy that reviewers should compare",
         "A data test: it checks 500 rows of the data for missing values"], 0,
        "500 rows and one epoch cannot give a good model. So why run it?",
        "A change can pass lint and unit tests and still crash training with a wrong shape or a missing column. A one-minute run on a few rows catches that on every pull request.",
        code="""on: pull_request
jobs:
  checks:
    steps:
      - run: ruff check .
      - run: pytest tests/unit -q
      - run: python train.py --rows 500 --epochs 1""",
        lang="text",
        topic="ci-for-ml", level=2),
    fill("A very short training run in CI that only proves the pipeline runs from start to end, and says nothing about model quality, is called a _____ test.",
         "smoke",
         "The name comes from switching a device on and seeing whether it smokes.",
         "A smoke test asks only \"does it run at all?\". It is cheap enough for every pull request and catches crashes that unit tests of single functions miss.",
         analogy="Like turning the key to see that the engine starts, before any long test drive.",
         topic="ci-for-ml", level=2),
    out("""import numpy as np
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(0)
X = rng.normal(size=(8, 2))
y = np.array([0, 1, 0, 1, 1, 0, 1, 0])
m = DecisionTreeClassifier(random_state=0).fit(X, y)
print(m.score(X, y))""",
        ["1.0", "0.5", "0.875", "0.0"], 0,
        "An unlimited tree can keep splitting until every training row is alone.",
        "A flexible model should be able to memorise 8 rows. This \"overfit a tiny batch\" check is a cheap CI sanity test: if a model with enough capacity cannot reach a near-perfect score here, suspect a bug in the training code or in how labels are matched to inputs.",
        question="A CI sanity check fits a model on 8 rows and scores it on the same rows. What does this print?",
        topic="ci-for-ml", level=3),
    mcq("Full training and evaluation run only in a nightly job. Six pull requests were merged today and tonight's job fails its accuracy gate. What is the cost of this design, and why is it still used?",
        ["The failure is found late and must be traced to one of six changes; full training on every PR is too slow",
         "No cost: the nightly job names the guilty PR by itself; it is used because one run a day saves compute",
         "The model is always a day stale; it is used because training at night gives better accuracy",
         "PR checks become pointless; it is used because one nightly run covers everything they would check"], 0,
        "Later feedback covers more changes at once.",
        "Slow, costly checks are moved later to keep pull requests fast. The price is delayed and less specific feedback, which is kept small by merging small changes and by cheap PR checks that catch most problems first.",
        diagram="""
 PR checks (minutes):  lint, unit, data sample, smoke run
 nightly (hours):      full training, full evaluation
   red at night -> which of today's merges? bisect""",
        topic="ci-for-ml", level=3),
    mcq("CI on every pull request has grown to 50 minutes. Developers now bundle many changes into one PR to avoid waiting. Which fix keeps the protection and restores fast feedback?",
        ["Cache dependencies, run jobs in parallel and move the heavy jobs to a schedule",
         "Make the checks advisory, so that people can merge on red when they are in a hurry and fix it afterwards",
         "Delete the slowest tests until the run is under ten minutes, whatever those tests were checking",
         "Run every check only after the merge, on the main branch, so that no pull request has to wait"], 0,
        "Aim to shorten the wait without giving up the check before merge.",
        "Slow CI causes the big, risky merges that CI was meant to prevent. The cure is to make the pre-merge path fast and keep it required, not to remove it: optional or post-merge-only checks let broken changes into the shared branch.",
        topic="ci-for-ml", level=4),
    # ------------------------------------------------------------------ promotion
    mcq("Teams usually have three environments: dev, staging and production. What is staging for?",
        ["A copy of production with no real users, used for final checks",
         "The place where real customers use the product every day, on live data",
         "A developer's own laptop, used for quick experiments before any review",
         "A backup store for old model files and the logs of their training runs"], 0,
        "A stage rehearsal happens before the real show.",
        "Dev is for experiments, production serves real users, and staging sits between them: as close to production as possible, so that problems appear there first.",
        diagram="""
 dev  ------->  staging  ------->  production
 (try things)   (final checks)     (real users)""",
        analogy="Like a dress rehearsal: same stage, same lights, no audience.",
        topic="promotion", level=1),
    mcq("What is a promotion gate?",
        ["A condition a version must meet before it moves to the next environment",
         "A firewall rule that keeps outside users away from the model's servers",
         "A scheduled job that removes old model versions from storage to save space",
         "A switch that sends a small share of live users to the new version first"], 0,
        "A gate opens only when you show what it asks for.",
        "Promotion means moving a version up, for example from staging to production. A gate makes the rule explicit, such as \"tests pass\" or \"the metric beats the baseline\": no pass, no move.",
        analogy="Like airport security: you reach the boarding area only after the check, however late you are.",
        topic="promotion", level=1),
    fill("Moving a tested model version up one environment, for example from staging to production, is called a _____.",
         "promotion",
         "The same word is used when an employee moves up a level.",
         "A version is promoted step by step: dev, then staging, then production, with a gate before each step.",
         topic="promotion", level=1),
    out("""gates = {"staging tests": True, "beats baseline": True,
         "p95 under 200 ms": False, "approval": True}
blocked = [g for g, ok in gates.items() if not ok]
print("promote" if not blocked else "blocked by: " + blocked[0])""",
        ["blocked by: p95 under 200 ms", "promote", "blocked by: approval", "blocked by: staging tests"], 0,
        "Which gate is False?",
        "Three gates pass, but the latency gate fails, so the version stays in staging even though someone approved it. Every gate must hold; an approval does not override a failed check.",
        topic="promotion", level=2),
    mcq("A model passed all checks in staging. For production, the team runs the training script again \"to get a fresh copy\". Why is this a mistake?",
        ["A new run can give different weights, so what ships was never tested",
         "Training a second time always gives a worse model than the first run did",
         "Production servers cannot load a model file that was trained on another machine",
         "It is not a mistake: retraining is the safest way to get a clean copy of a model"], 0,
        "Is the second file guaranteed to be identical to the first?",
        "A new seed, newer data or a changed library version can change the result. The rule is build once, promote the same artifact. The exact file that passed the tests moves forward; anything rebuilt is a new, untested thing.",
        analogy="Like a batch of medicine: the batch that passed the lab test is the one that is sold, not a new batch made the same way.",
        diagram="""
 good:  train -> model A -> staging -> SAME model A -> prod
 bad:   train -> model A -> staging (tested)
        train -> model B -------------------------> prod""",
        topic="promotion", level=2),
    tf("When a version is promoted, the same artifact moves to the next environment and only environment-specific configuration (URLs, credentials, number of replicas) changes.", True,
       "What must stay identical for the staging tests to still mean something?",
       "The code and the model file stay the same, so the test results still apply. Settings that describe the environment itself are supplied separately in each one.",
       topic="promotion", level=2),
    mcq("A model passes unit tests, data tests and model tests in CI, then fails in staging. Which kind of problem is staging most likely to have found?",
        ["A mismatch with real neighbours, such as an upstream field in another format",
         "A logic bug inside one feature function, such as a wrong formula for a simple ratio",
         "A unit test whose expected value was worked out wrongly by hand",
         "A style error, such as an unused import, that the linter missed"], 0,
        "What exists in staging that does not exist inside a CI job?",
        "CI runs the code alone, with small fixed inputs. Staging connects it to real neighbours and realistic load, so it exposes mismatched formats, missing permissions and performance limits.",
        topic="promotion", level=3),
    mcq("A team adds a manual approval before every promotion to production. The approver receives a message that says only \"model v12 is ready\" and clicks approve within a minute. What has this step added?",
        ["Delay and a feeling of safety, but little protection: the approver sees no evidence",
         "Strong protection: a person has now checked what the automatic tests cannot see",
         "The same protection as a model test, since the approver now stands in for the metric gate",
         "Only harm: a human step can never catch a problem that automatic gates miss"], 0,
        "What does the approver actually look at?",
        "An approval adds safety only when the approver is shown evidence (metric changes, slices, data version) and has time to judge it. Without that it is a rubber stamp. A well-informed approval can still be worth its delay, for example for a high-risk model.",
        topic="promotion", level=3),
    out("""import hashlib

def digest(b):
    return hashlib.sha256(b).hexdigest()[:8]

tested = b"weights-v7"
rebuilt = b"weights-v7 "     # built again for production
print(digest(tested) == digest(tested),
      digest(tested) == digest(rebuilt))""",
        ["True False", "True True", "False False", "False True"], 0,
        "A hash changes completely when even one byte changes.",
        "The same bytes always give the same digest, and one extra byte gives a different one. Recording the digest of the tested artifact and checking it at release proves that what ships is what was tested.",
        topic="promotion", level=3),
    mcq("A model passes every staging gate and still fails in production on day one: staging used a small three-month-old data sample and a tenth of the traffic. What is the sound conclusion?",
        ["Narrow the gap with representative data and load, then release gradually with fast rollback",
         "Staging has shown it cannot predict production, so remove it and release straight from CI",
         "Copy all production customer data into staging with no access controls, so that the two are identical",
         "Add a second staging environment in front of the first, so that every version is checked twice"], 0,
        "Which gaps can be closed, and how do you handle the ones that cannot?",
        "Staging never fully equals production: it reduces risk and does not remove it. Good teams close the cheap gaps and treat the first production traffic as the last test, exposing a few users first and keeping the old version ready.",
        topic="promotion", level=4),

    # ------------------------------------------------------------------ continuous-training
    mcq("What is continuous training (CT)?",
        ["A pipeline that retrains and re-checks the model automatically",
         "Training a single model for ever, without stopping the run",
         "A person retraining the model by hand whenever it gets worse",
         "Running the unit tests again and again in a loop until they all pass"], 0,
        "It is the ML addition to CI and CD.",
        "Data keeps changing, so a model goes stale. CT automates the retrain-and-validate cycle, on a schedule or when new data arrives, so that a fresh, checked model is produced without anyone doing it by hand.",
        topic="continuous-training", level=1),
    tf("In an ML system, a retrain on new data is enough to change the behaviour users see, with no change to the code.", True,
       "What else, besides code, decides what a model predicts?",
       "A model retrained on new data behaves differently even when not one line of code changed. That is why ML needs automation and gates for model changes, not only for code changes.",
       topic="continuous-training", level=1),
    fill("CI is continuous integration and CD is continuous delivery. In ML, CT stands for continuous _____.",
         "training",
         "It is the step that makes a new model.",
         "CI checks changes, CD ships them, and CT keeps the model fresh by retraining it automatically with the same checks each time.",
         topic="continuous-training", level=1),
    mcq("In a team that uses continuous training, what does the CI/CD system release?",
        ["The training pipeline, which then produces and ships models on its own",
         "Only a single model file, which a person then copies to the server by hand",
         "Only the serving code, because a pipeline is never allowed to release a model",
         "Each new batch of data, once it has passed the unit tests of the feature code"], 0,
        "Think of shipping the machine that makes the product.",
        "With continuous training there are two levels: CI/CD tests and releases the pipeline code, and the released pipeline then turns new data into new models.",
        analogy="Like delivering a factory, not one car: after that, the factory delivers the cars.",
        diagram="""
 code change --CI/CD--> training pipeline (deployed)
 new data ------------> pipeline run --gates--> new model""",
        topic="continuous-training", level=2),
    out("""expected, tol = 10_000, 0.2
for rows in (9_500, 4_000):
    ok = abs(rows - expected) / expected <= tol
    print(rows, "train" if ok else "skip and alert")""",
        ["9500 train\n4000 skip and alert",
         "9500 train\n4000 train",
         "9500 skip and alert\n4000 skip and alert",
         "9500 skip and alert\n4000 train"], 0,
        "The row count may differ from the expected 10,000 by at most 20%.",
        "9,500 rows is 5% off and passes; 4,000 rows is 60% off, which looks like a half-loaded table. An automatic retrain must check its input first, or it will happily train on partial data.",
        question="A retraining pipeline checks today's row count before it trains. What does this print?",
        topic="continuous-training", level=2),
    tf("Because a continuous-training pipeline is automated, it can leave out the data tests and model tests that a manual release would need.", False,
       "Who notices a bad model when no person looks at each run?",
       "Automation removes the human who might have noticed something odd. The gates are the only protection left, so they matter more in an automatic pipeline, not less.",
       analogy="Like a lift with no operator: because nobody is watching, the door sensors have to work every time.",
       topic="continuous-training", level=2),
    mcq("New data arrives and nothing in the repository has changed. Which checks does this event need?",
        ["A pipeline run that must pass its data gate and its model gate",
         "Only the unit tests and the linter, the same checks as for any code change",
         "No checks at all, because the code that was tested has not changed",
         "Only a manual look at a few of the new rows by an engineer"], 0,
        "Match each check to the thing that changed.",
        "A code change is checked by lint and unit tests. New data changes the data and the resulting model, so it is checked by data validation and model validation inside the pipeline run. Unit tests of the unchanged code would add little.",
        diagram="""
 what changed      what must run
 code           -> lint, unit tests, smoke run
 data           -> data gate -> train -> model gate""",
        topic="continuous-training", level=3),
    mcq("A pipeline retrains every night and registers the result automatically. One night an upstream table is only half loaded. Which pair of checks stops a bad model from shipping?",
        ["A data gate before training, and a model gate after it that compares with the current model",
         "A linter and a code formatter that run on the training script before each nightly run",
         "A larger GPU and a longer training time for each nightly run, so that the model converges",
         "A check that the training script exits with code 0, plus an automatic retry if it fails"], 0,
        "One check sits before training and one after.",
        "The data gate (row count, schema, freshness) should stop the run before any compute is spent. If the problem slips through, the model gate is the second net. Training \"finishing without error\" proves nothing about the model.",
        diagram="""
 new data -> [data gate] -> train -> [model gate] -> save
             fail: stop             fail: keep current model""",
        topic="continuous-training", level=3),
    mcq("A weekly pipeline retrains on the last 30 days and promotes the new model if it beats the live one on the last 7 days. The new model wins every single week. What is the flaw?",
        ["The last 7 days are in the new model's training data, so it is tested on rows it has seen",
         "Seven days is too short a window; the same comparison on the last 30 days would be fair to both models",
         "The live model is out of date, so it should first be retrained on the same 30 days and then compared",
         "There is no flaw: a model trained on newer data is expected to win, so a win every week is the healthy result"], 0,
        "Which of the two models has already seen the evaluation rows?",
        "The candidate has trained on its own test rows and the live model has not, so the comparison is unfair in the same direction every week. A time-based hold-out kept out of training gives a fair gate.",
        diagram="""
 day:      1 ...................... 23 24 ........ 30
 train:    [=============================== 30 days ]
 evaluate:                             [ last 7    ]
                                        ^ overlap""",
        topic="continuous-training", level=4),
    mcq("A team wants to add a new feature step to its production training pipeline, which retrains daily and deploys automatically. How should the change to the pipeline reach production?",
        ["Through CI with a small end-to-end run, then a staging run whose model passes the usual gates, and only then production",
         "Edit the production pipeline directly; tomorrow's scheduled run will show whether the new step works or not",
         "Release it without its own tests, since the model gate at the end of the pipeline catches any problem it causes",
         "Stop all retraining for a month while the change is reviewed, then switch the new pipeline on in one go"], 0,
        "A bug in the pipeline is copied into every model it makes from then on.",
        "The pipeline is software that manufactures models, so it is released like software. The model gate is a safety net, not a test plan: it cannot see bugs that leave the metric intact, such as a leaked feature.",
        topic="continuous-training", level=4),

    # ------------------------------------------------------------------ iac
    mcq("What does \"infrastructure as code\" (IaC) mean?",
        ["Servers and networks are described in versioned files that a tool applies",
         "Application code is written and edited directly on the production server",
         "Each server is set up by hand, and the steps are written down in a wiki page",
         "The servers are drawn in an architecture diagram that the team keeps up to date"], 0,
        "The infrastructure is written down the way code is.",
        "With IaC nobody clicks through a cloud console to build an environment. The files are the description, and a tool makes reality match them.",
        diagram="""
 files in git  --(a tool applies them)-->  real servers
 reviewed, with history                    match the files""",
        topic="iac", level=1),
    mcq("What is the main benefit of defining infrastructure in files instead of setting it up by hand?",
        ["The setup can be reviewed, has a history, and can be recreated exactly",
         "The servers run faster than ones that were set up by hand in a cloud console",
         "The cloud provider charges less for resources that were made from files",
         "The model trained on those servers becomes more accurate"], 0,
        "Think of what version control already gives to code.",
        "A hand-built server exists once and nobody knows every step that made it. A definition in a file can be read, reviewed, rolled back and applied again to get the same result.",
        analogy="Like a written recipe against cooking from memory: anyone can make the same dish again.",
        topic="iac", level=1),
    tf("Settings such as the learning rate and the data path are best typed directly into the training script, so that nobody changes them by accident.", False,
       "How would you then see which settings produced which model?",
       "Hard-coded settings are hidden inside code and need a code edit to change. Kept in a versioned config file, they are visible, reviewable and easy to vary per environment.",
       topic="iac", level=1),
    out("""base = {"batch_size": 32, "replicas": 1, "log": "debug"}
prod = {"replicas": 4, "log": "info"}
cfg = {**base, **prod}
print(cfg)""",
        ["{'batch_size': 32, 'replicas': 4, 'log': 'info'}",
         "{'batch_size': 32, 'replicas': 1, 'log': 'debug'}",
         "{'replicas': 4, 'log': 'info'}",
         "{'replicas': 4, 'log': 'info', 'batch_size': 32}"], 0,
        "In `{**a, **b}` a key from `b` replaces the same key from `a`, and keeps its place.",
        "The production file overrides only what differs; everything else comes from the shared base. One base plus small per-environment overrides keeps environments alike except where they must differ.",
        topic="iac", level=2),
    mcq("This file in the repository defines a model service, and a tool applies it to the cloud on every deploy. During a busy hour someone raises the replicas to 5 by hand in the cloud console. What is the right view of that change?",
        ["The file is the source of truth, and the next apply would set replicas back to 3",
         "The console is the source of truth, and the file is only documentation to update later",
         "Both are equally valid, and the tool will merge the two values when it next runs",
         "The file is now out of date and should be deleted, so that nobody applies it"], 0,
        "Which of the two can be reviewed, and rebuilt from scratch?",
        "The hand edit is recorded nowhere, and the next apply of `replicas: 3` would undo it. If reality and the file disagree, nobody can trust either. The rule is to change the file through review and let the tool apply it, so that the repository always describes what is running.",
        code="""# serving.yaml
model: fraud-v7
replicas: 3
memory_gb: 8""",
        lang="text",
        topic="iac", level=2),
    fill("When someone edits a running system by hand, so that it no longer matches the files that define it, the mismatch is called configuration _____.",
         "drift",
         "The real system slowly moves away from its definition.",
         "Drift makes environments differ in ways nobody wrote down. Tools detect it by comparing the declared state with the real one.",
         diagram="""
 declared (git):  replicas: 3
 actual (cloud):  replicas: 5    <- edited by hand
 the gap between the two lines is the problem""",
         topic="iac", level=2),
    out("""replicas = 1

def add_two():                 # imperative: "add 2 servers"
    global replicas
    replicas += 2

def set_three():               # declarative: "there are 3"
    global replicas
    replicas = 3

add_two(); add_two(); print(replicas)
set_three(); set_three(); print(replicas)""",
        ["5\n3", "3\n3", "5\n6", "3\n6"], 0,
        "What happens when each instruction is run a second time?",
        "\"Add two\" run twice gives 5 servers. \"There are three\" run twice still gives 3. Declarative definitions are idempotent, which is why a failed apply can simply be run again.",
        analogy="Like setting a thermostat to 24 degrees, against pressing the \"warmer\" button: pressing twice overshoots, setting twice does not.",
        topic="iac", level=3),
    mcq("An infrastructure tool can show a \"plan\": the list of resources it would create, change or destroy. Why do teams make CI post this plan on the pull request before anything is applied?",
        ["Reviewers see the real effect of the change before any resource is touched",
         "The plan makes the later apply step finish much faster than it otherwise would",
         "The tool cannot read the definition files until a plan has been posted for them",
         "Version control cannot store the files without the plan that belongs to them"], 0,
        "A three-line edit to a file can mean a very large change to real machines.",
        "The file diff shows what was typed; the plan shows what will happen. Reviewing the plan catches destructive surprises, such as a database about to be destroyed, while they are still only text.",
        topic="iac", level=3),
    mcq("A GPU training server was patched by hand for two years: drivers, libraries, small fixes. It dies. The rebuilt server gives different training results and nobody can say why. What principle was broken, and what would have prevented it?",
        ["The server's state lived only on the machine; with its image and setup in versioned files it can be rebuilt",
         "Nothing was broken; training results always differ between two machines, so this could not have been prevented",
         "Servers used for training should never be updated once the first model has been trained on them",
         "The team needed a second server kept in step by applying each manual patch to both machines by hand"], 0,
        "Where was the description of that machine written down?",
        "A hand-tuned machine is a one-off: its exact state is unknown and cannot be recreated. Defining the environment in code turns servers into replaceable copies and makes the result of a rebuild predictable.",
        topic="iac", level=4),

    # ------------------------------------------------------------------ review
    mcq("A pull request changes how a model is trained. Besides the code diff, what should the reviewer be shown?",
        ["What changed in the data, how the metrics moved, and how to reproduce the result",
         "Only the number of lines that were added and removed, as a measure of risk",
         "The final training loss, which already sums up the data and the metrics",
         "Nothing else: the code diff tells the whole story of a training change"], 0,
        "A model is made from more than code.",
        "The code diff shows one of three inputs. The reviewer also needs the data change and the effect on the model, plus a way to check the numbers.",
        diagram="""
 code diff + data change + metric change + how to rerun
                        |
                        v
          reviewer decides: merge or not""",
        topic="review", level=1),
    tf("If a pull request changes only one line of training code, the change in the model's behaviour must be small too.", False,
       "Think of a one-line change to the learning rate or to a filter on the rows.",
       "One line can change which rows are used, how labels are mapped or how fast the model learns, and so change every prediction. The size of a diff says nothing about the size of its effect.",
       topic="review", level=1),
    out("""before = {"auc": 0.912, "recall": 0.70, "p95_ms": 120}
after = {"auc": 0.915, "recall": 0.61, "p95_ms": 118}
for k in before:
    print(k, round(after[k] - before[k], 3))""",
        ["auc 0.003\nrecall -0.09\np95_ms -2",
         "auc 0.003\nrecall 0.09\np95_ms 2",
         "auc 0.915\nrecall 0.61\np95_ms 118",
         "auc -0.003\nrecall 0.09\np95_ms 2"], 0,
        "Each line is the new value minus the old one.",
        "AUC is up a little and latency is slightly better, but recall has dropped 9 points. A before-and-after table with every metric lets the reviewer see the loss that a single headline number would hide.",
        topic="review", level=2),
    mcq("A pull request says only: \"accuracy improved from 91% to 93%\". What should the reviewer ask first?",
        ["Were both numbers measured on the same held-out data, in the same way?",
         "How many lines of code had to be changed to get the two-point gain?",
         "How long did the new model take to train compared with the old one?",
         "Was the accuracy on the training data also higher than before?"], 0,
        "Two numbers can be compared only if they were measured alike.",
        "If the test set, the split or the metric code changed, the two numbers describe different things and the \"gain\" may not exist. A fair comparison comes before any discussion of the size of the gain.",
        analogy="Like comparing two runners' times: it is fair only if they ran the same track.",
        topic="review", level=2),
    fill("A result is called _____ when another person can rerun the same code, data and settings and get the same numbers.",
         "reproducible",
         "Re + produce.",
         "A reviewer cannot trust a number that nobody can obtain again. So a pull request states the command, the config, the seed and the data version behind its metrics.",
         topic="review", level=2),
    out("""import pandas as pd

old = pd.DataFrame({"y": [0] * 90 + [1] * 10})
new = pd.DataFrame({"y": [0] * 60 + [1] * 20})
print(len(new) - len(old), old["y"].mean(), new["y"].mean())""",
        ["-20 0.1 0.25", "20 0.1 0.25", "-20 0.1 0.2", "-20 10.0 20.0"], 0,
        "Count the rows in each table, then the share of 1s.",
        "The new snapshot has 20 fewer rows and its positive rate jumped from 10% to 25%. A short data diff like this tells the reviewer that the metrics before and after were not earned on comparable data.",
        question="A pull request switches training from an `old` data snapshot to a `new` one. What does this data diff print?",
        topic="review", level=3),
    mcq("A pull request changes only one line: the path of the training data now points to a newer snapshot. The code diff is trivial. What should the pull request contain so that it can be reviewed properly?",
        ["A summary of the data change, and old and new metrics on one test set",
         "Nothing more: a one-line diff needs only a one-line description of the change",
         "A screenshot of the training run finishing without an error message",
         "The full new dataset attached, so that the reviewer can read through the rows"], 0,
        "The real change is not in the line that was edited.",
        "The diff shows a path; the change is everything behind that path. Without a data summary (rows, date range, label rate) and a metric comparison, overall and per slice, the reviewer is approving something they cannot see.",
        diagram="""
 PR: "use snapshot 2025-06"
   data:    1.20M -> 1.31M rows, label rate 4.1% -> 5.3%
   metrics: AUC 0.912 -> 0.915
            recall (new users) 0.70 -> 0.61
   rerun:   python train.py --config cfg.yaml --seed 7""",
        topic="review", level=3),
    out("""import math

n, acc_old, acc_new = 400, 0.80, 0.82
se = math.sqrt(acc_old * (1 - acc_old) / n)
print(round(se, 3), (acc_new - acc_old) > 2 * se)""",
        ["0.02 False", "0.02 True", "0.002 True", "0.04 False"], 0,
        "The standard error of a proportion is sqrt(p(1-p)/n).",
        "With 400 test rows, an accuracy near 0.80 has a standard error of 0.02, so a gain of 0.02 is about the size of the sampling noise. The headline number alone is weak evidence: a larger test set, or a row-by-row comparison of the two models on the same rows, is needed to settle it.",
        question="A pull request reports accuracy rising from 0.80 to 0.82 on a test set of 400 rows. As a rough check, the reviewer compares the gain with twice the standard error of one accuracy. What does this print?",
        topic="review", level=4),
    mcq("The metrics in a pull request were typed in by the author from a notebook run on their laptop. Which process gives a reviewer the best reason to trust such numbers?",
        ["CI reruns the evaluation from the committed code, config and data version, and posts the metrics",
         "The author attaches a screenshot of the notebook cell that printed the numbers, with its timestamp",
         "The reviewer retrains the model by hand on their own laptop for every pull request",
         "The numbers are accepted whenever they are higher than those of the previous pull request"], 0,
        "Whose machine, and which code, produced the numbers?",
        "Hand-copied results may come from uncommitted code, a different data file or cells run out of order. Numbers generated by the pipeline from the exact commit are tied to what is being merged, at no cost to the reviewer.",
        topic="review", level=4),
    # END
]
