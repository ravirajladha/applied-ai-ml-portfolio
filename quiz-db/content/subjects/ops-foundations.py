from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-foundations"

TOPICS = [
    ("what-why", "What MLOps is and why"),
    ("ml-vs-software", "ML vs ordinary software: code + data + model"),
    ("lifecycle", "The ML lifecycle"),
    ("roles", "Roles in an ML team"),
    ("maturity", "Maturity levels: manual, pipeline automation, CI/CD"),
    ("tech-debt", "Hidden technical debt in ML systems"),
    ("ops-family", "DevOps, DataOps, ModelOps, LLMOps"),
    ("environments", "Dev vs production environments"),
    ("first-steps", "Choosing what to build first"),
]

LESSONS = {
    "what-why": lesson(
        "A model that scores well in a notebook helps nobody until it runs for real users, day after day. "
        "MLOps is the set of habits that gets it there and keeps it working.",
        ["MLOps (machine learning operations) is a set of practices for building, releasing and running ML systems reliably. It is a way of working, not one tool.",
         "It automates the repeated steps: preparing data, training, testing the model, releasing it and watching it in production.",
         "Reproducible means you can rebuild the same model later. That needs the same code, the same data, the same settings and a fixed random seed.",
         "The payoff is speed and safety: a model update takes days instead of months, and a bad one is caught by a check before users see it.",
         "MLOps cannot rescue a wrong problem or bad labels. It makes a good idea repeatable; it does not make a poor one good."],
        example="""
import numpy as np

def train(seed):               # stand-in for a training run
    rng = np.random.default_rng(seed)
    return round(float(rng.normal()), 3)

print(train(0) == train(0))   # True   same seed, same run
print(train(0) == train(1))   # False  new seed, new run
""",
        trap="\"We bought an MLOps platform, so we do MLOps.\" A tool only helps a team that already versions its work, "
             "tests it and repeats it. Start with the habits, then pick tools that support them."),
    "ml-vs-software": lesson(
        "In ordinary software a developer writes the rules. In ML the rules are learned from data. "
        "That one difference changes how you version, test and debug the system.",
        ["An ML system has three parts that change its behaviour: the code, the data it was trained on, and the trained model (the file of learned numbers).",
         "The same training code run on new data gives a different model, so a behaviour change can arrive with no code change at all.",
         "Version all three together: for any model in production you should be able to name the code commit, the dataset and the settings that made it.",
         "A model can get worse while nothing is deployed, because the live data slowly stops looking like the training data.",
         "Tests differ too: you cannot assert one exact output after retraining, so you assert a score above a threshold on a fixed evaluation set."],
        example="""
from statistics import mean

def train(sales):        # the "model" is one average
    return mean(sales)

jan = [120, 130, 125]
jun = [220, 240, 230]
print(train(jan))        # 125
print(train(jun))        # 230
# Same code, different data, different model.
""",
        trap="\"The code did not change, so the behaviour did not change.\" In ML, a retrain on new data or a shift in live "
             "inputs changes behaviour with an empty code diff. Check the data and the model version too."),
    "lifecycle": lesson(
        "Every ML project passes through the same stages. Knowing them tells you what comes next, "
        "and where to go back to when something goes wrong.",
        ["The stages are: scope the problem, collect and prepare data, train and evaluate a model, deploy it, and monitor it.",
         "It is a loop, not a line. What monitoring shows sends you back: to new data, to a new model, or to a changed goal.",
         "Each stage depends on the one before it. A model cannot be better than its data, and a deployment cannot be better than its model.",
         "Evaluate offline first: score the model on held-out data it never saw in training, before any user sees it.",
         "A good offline score does not guarantee a good live result, because live data and real users differ from the test set."],
        example="""
scope -> data -> model -> deploy -> monitor
  ^        ^       ^                   |
  |        |       |                   |
  +--------+-------+-------------------+
       what you learn sends you back

symptom after launch            go back to
inputs look different           data
metric good, business flat      scope
""",
        lang="text",
        trap="Treating deployment as the finish line. A released model starts ageing at once, so the project ends only "
             "when the model is retired. Plan the monitoring and the next retrain before launch."),
    "roles": lesson(
        "No one person builds a production ML system alone. Knowing who does what tells you whom to ask, "
        "and shows where work gets dropped between people.",
        ["A data scientist explores the data and finds a model that solves the problem. A data engineer builds the pipelines that collect, clean and deliver the data.",
         "An ML engineer turns the model into reliable software: a training pipeline, a service, tests and monitoring.",
         "An MLOps or platform engineer builds the shared tooling the others use, such as pipelines, deployment and tracking. In a small team one person covers several roles.",
         "A product manager decides what is worth building and how success is measured. A domain expert knows what the data means and what a mistake costs.",
         "Most failures happen at hand-offs between roles, so the people who build a model should also share responsibility for how it does in production."],
        example="""
data engineer    raw data -> clean tables
data scientist   tables -> features -> a good model
ML engineer      model -> pipeline + service + tests
platform / MLOps shared tools for all of the above
product manager  what to build, how success is measured
domain expert    what the data means, what errors cost
""",
        lang="text",
        trap="\"Throwing the model over the wall\": the data scientist hands over a notebook and moves on. The engineer "
             "then rewrites code they do not understand, and nobody owns the result. Work together from the start."),
    "maturity": lesson(
        "Teams do not jump from a notebook to full automation. Maturity levels describe the steps in between, "
        "so you can say where a team stands and what to add next.",
        ["Google's MLOps maturity model has three levels. Level 0 is manual: every step is run by hand and the model is passed on as a file.",
         "Level 1 automates the training pipeline. New data can trigger a retrain with no person running the steps, which is called continuous training (CT).",
         "Level 2 adds CI/CD for the pipeline itself: a change to the pipeline code is built, tested and released automatically.",
         "CI (continuous integration) tests every code change. CD (continuous delivery) releases what passed. CT retrains the model on new data.",
         "Higher is not always better. A team with one model that changes twice a year gains little from level 2."],
        example="""
def level(pipeline_automated, cicd_for_pipeline):
    if not pipeline_automated:
        return 0               # steps run by hand
    return 2 if cicd_for_pipeline else 1

print(level(False, False))     # 0
print(level(True, False))      # 1
print(level(True, True))       # 2
""",
        trap="Automating retraining without checks. A pipeline that retrains and releases on its own will also ship a model "
             "trained on broken data. Add data validation and model validation gates first."),
    "tech-debt": lesson(
        "Technical debt is the future cost of a shortcut taken today. ML systems collect extra kinds of it "
        "that normal code reviews do not catch.",
        ["In a real ML system the model code is a small part. Data collection, checks, features, serving and monitoring are much larger.",
         "Entanglement: features are learned together, so adding, removing or changing one moves the weights of the others. Changing anything changes everything.",
         "Glue code is the code written only to get data into and out of a library. A pipeline jungle is a tangle of scripts and joins that grew without design.",
         "An undeclared consumer is another system that quietly uses your model's output. Change the model and it breaks, and you do not know it exists.",
         "Configuration is code too. A wrong or misspelt setting can change results as much as a bug, so review and validate it."],
        example="""
A real ML system, by amount of code:

 [config] [data collection] [data checks] [features]
 [ML code]   <- the small box
 [serving] [monitoring] [process tools] [resources]

Entanglement: a model uses features a, b and c.
Remove c  ->  the weights of a and b change too,
so a "small change" is never small.
""",
        lang="text",
        trap="\"Removing one feature is a safe, small change.\" The model relearns the other weights to fill the gap, "
             "so every prediction can move. Treat any feature change as a new model and evaluate it again."),
    "ops-family": lesson(
        "MLOps has several relatives with similar names. Each applies the same idea (automate, test, monitor) "
        "to a different thing.",
        ["DevOps joins development and operations: the team that writes software also releases and runs it, helped by automation.",
         "CI/CD is its main tool. CI (continuous integration) builds and tests every change. CD (continuous delivery) releases what passed.",
         "DataOps applies those habits to data pipelines: automated tests on data, versioned pipeline code and monitoring of data delivery.",
         "MLOps is DevOps plus two more things to manage, data and trained models. ModelOps is a looser, overlapping term, used mostly for governing and running models that are already in production.",
         "LLMOps is the same idea for LLM apps. Prompts are versioned like code, quality is checked on evaluation sets, and each request costs tokens."],
        example="""
name      what it manages
DevOps    application code and its releases
DataOps   data pipelines and data quality
MLOps     code + data + trained models
LLMOps    prompts, LLM calls, evaluation, token cost
AIOps     (different) AI used to run IT operations
""",
        lang="text",
        trap="Reading AIOps as another name for MLOps. AIOps means using AI to help run IT systems, for example to group "
             "alerts. MLOps is about running ML systems."),
    "environments": lesson(
        "Code that works on your laptop can fail on a server. Separate environments, and config kept outside "
        "the code, let you find that out before your users do.",
        ["Dev (development) is where you experiment. Staging is a rehearsal that copies production. Production (prod) is what real users depend on.",
         "Keep settings that differ between environments, such as database addresses and file paths, in environment variables or config files, not in the code.",
         "Pin dependency versions (for example `scikit-learn==1.6.1`) so that every environment runs the same libraries.",
         "Environment variables are always strings. `\"False\"` is a non-empty string, so `bool(\"False\")` is `True`. Compare the text instead.",
         "Secrets such as passwords and API keys never go into Git. They are injected into each environment when it starts."],
        example="""
import os
os.environ.pop("APP_ENV", None)
print(os.environ.get("APP_ENV", "dev"))   # dev
os.environ["APP_ENV"] = "prod"
data = {"dev": "data/sample.csv",
        "prod": "s3://sales/full/"}
print(data[os.environ["APP_ENV"]])        # s3://sales/full/
""",
        trap="Giving a production setting a default value. If the variable is missing, production quietly runs with the "
             "dev value. For settings that must exist, read them strictly so the app fails at startup."),
    "first-steps": lesson(
        "You cannot build everything at once, and most of it is not needed on day one. A few cheap steps give "
        "most of the benefit, so the order matters.",
        ["Start with the problem and a number that measures success. Then build a baseline: the simplest thing that works, such as a rule or a tiny model.",
         "A baseline tells you whether ML is needed at all, and gives every later model something to beat.",
         "Cheap first habits make work repeatable: version the code, script the training so that one command reruns it, and score every model on the same held-out data.",
         "Build a thin version of every stage, from data to a served prediction, before perfecting any single stage.",
         "Automate a step when it is repeated often or keeps going wrong by hand. Weigh the hours it saves against the hours it costs to build."],
        example="""
def rule(amount):        # baseline: one rule, no ML
    return "review" if amount > 50_000 else "ok"

print(rule(75_000))      # review
print(rule(1_200))       # ok
# Any model you build later has to beat this rule.
""",
        trap="Building a platform before the first model is live. Months go into pipelines and tools for needs nobody has "
             "met yet. Ship one model the simple way, then automate what actually hurt."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ what-why
    mcq("What is MLOps?",
        ["A set of practices for building, releasing and running ML systems reliably",
         "A software product that a team installs in order to deploy its machine learning models",
         "A family of algorithms that train machine learning models faster on large datasets",
         "A job title for the person who looks after the servers that models are trained on"], 0,
        "ML + Ops: think about what happens after the model is trained.",
        "MLOps (machine learning operations) is a way of working: version things, automate the repeated steps, test, release safely and monitor. Tools support it but are not the definition.",
        analogy="Like DevOps for a web app: not one product you install, but the habits that let a team ship often without breaking things.",
        topic="what-why", level=1),
    tf("A team with a single model in production still gains from MLOps habits such as versioned code and data, a training script and basic monitoring.", True,
       "Does a single model in production change over time?",
       "Even one model in production needs to be rebuilt, released and watched. A small team needs less tooling, not none: versioned code and data, a training script and basic monitoring already count.",
       topic="what-why", level=1),
    tf("Once a model reaches a high accuracy in a notebook, most of the work needed to make it useful to real users is done.", False,
       "Who feeds it data every day, and who notices when it goes wrong?",
       "A notebook model is a prototype. It still needs a reliable data pipeline, a way to serve predictions, tests, a release process and monitoring, which is usually the larger part of the work.",
       diagram="""
 notebook model            production system
 +-----------+     +------+-------+---------+
 |  train()  | ->  | data | model | serving |
 +-----------+     +------+-------+---------+
                   | tests | release | watch |
                   +-------+---------+-------+""",
       topic="what-why", level=1),
    out("""import numpy as np

def train(seed):                 # stand-in for a training run
    rng = np.random.default_rng(seed)
    return round(float(rng.normal()), 3)

results = [train(seed) for seed in (0, 1, 0, 1, 2)]
print(len(set(results)))""",
        ["3", "5", "2", "1"], 0,
        "A seed fixes the sequence of random numbers. How many different seeds are there?",
        "Five runs, but only three different seeds. Runs with the same seed draw the same random numbers and give the same result, so there are 3 distinct results. Recording the seed is one part of making training repeatable.",
        topic="what-why", level=2),
    mcq("Which set of things must you keep in order to rebuild exactly the same model six months from now?",
        ["The code version, the exact training data, the settings, the random seed and the library versions",
         "The code version and the settings; the training data can be fetched again from its source when needed",
         "The code version, the exact training data and the settings; the seed and libraries do not affect the result",
         "The saved model file and its evaluation report; together they describe how the model was made"], 0,
        "Ask what could differ between two training runs.",
        "A trained model is the result of code + data + settings + randomness + libraries. A source table changes over time, a new seed or library version changes the numbers, and a model file alone does not say how it was made. Being able to rebuild the same model is called reproducibility.",
        analogy="A recipe with exact quantities and oven temperature: anyone can cook the same dish again. \"Add some salt\" cannot be repeated.",
        diagram="""
 code + data + settings + seed + libraries
                   |
                   v
        the same model, every time""",
        topic="what-why", level=2),
    tf("A team can practise MLOps well with Git, plain scripts and a scheduler, without buying a dedicated MLOps platform.", True,
       "Is MLOps a product or a way of working?",
       "The practices matter: version code and data, script the training, check the result, release in a repeatable way, monitor. A platform makes this easier at scale but is not required to start.",
       topic="what-why", level=2),
    mcq("A churn model predicts accurately, but the business sees no benefit because nobody acts on its predictions. What can MLOps do about it?",
        ["Very little: how predictions get used is settled at scoping, not in delivery",
         "Fix it, by adding a CI/CD pipeline so that new predictions reach the business sooner",
         "Fix it, by retraining the model more often so that its predictions rest on fresher data",
         "Fix it, by adding monitoring so that a drop in the model's accuracy raises an alert"], 0,
        "Is the failure in how the model is delivered, or in what it was built for?",
        "MLOps makes a good idea repeatable and safe to run. It cannot rescue a wrongly scoped problem, missing follow-up actions or bad labels. Those are decided at the scoping stage.",
        topic="what-why", level=3),
    mcq("A company buys an expensive MLOps platform. Six months later its models still take months to release. What is the most likely reason?",
        ["The way of working did not change: training is still run by hand and no release check is agreed, so the tool has nothing to automate",
         "The platform has too little compute: release time is mostly training time, so a larger plan would have fixed it",
         "The platform was bought too late: such tools only help if they are in place before the first model is trained",
         "The team has too few data scientists: with more models coming in, the platform would release each one faster"], 0,
        "A tool automates a process. What if there is no defined process?",
        "A platform can only automate steps that are already defined and repeatable. If training lives in hand-run notebooks and nobody has agreed what 'good enough to release' means, the tool has nothing to run.",
        topic="what-why", level=3),
    mcq("Two engineers train from the same Git commit and report AUC 0.81 and 0.84. What is the most useful way to investigate?",
        ["Compare what the commit does not pin: the data snapshot, the settings and seed actually used, and the library versions",
         "Average the two numbers and report 0.825, since a gap of 0.03 between two runs of one commit is just noise",
         "Keep the 0.84 model, since both runs came from reviewed code and the higher score is the better model",
         "Have both engineers retrain several more times, and report the best score that either of them reaches"], 0,
        "Same code is only one of the inputs to a training run.",
        "A commit fixes the code, not the data, the config values, the seed or the installed libraries. Checking each of those tells you whether the gap is a real difference or randomness. Picking the best of many runs just overstates the score.",
        diagram="""
            run A        run B
 code       a1f3         a1f3      same
 data       ?            ?         <- check
 settings   ?            ?         <- check
 seed       ?            ?         <- check
 libraries  ?            ?         <- check""",
        topic="what-why", level=4),
    mcq("A team ships 2 model updates a year. Each takes 6 weeks of manual work, and 1 of the last 4 had to be rolled back. Leadership now wants monthly updates. Where should the effort go first?",
        ["Into a scripted release path with an automated evaluation check, since manual work and failed releases are the block",
         "Into a larger and more accurate model, since a model of better quality is less likely to need a rollback",
         "Into more people for the same manual steps, since several releases can then be prepared side by side",
         "Into monthly releases on the current process right away, since the team will get faster with practice"], 0,
        "What is the bottleneck: finding a better model, or getting any model out safely?",
        "Six weeks per release and a 25% rollback rate are process problems. More people running an unreliable manual process produce more unreliable releases. Remove the manual steps and add a gate, then raise the frequency.",
        topic="what-why", level=4),
    # ------------------------------------------------------------------ ml-vs-software
    mcq("In ordinary software a developer writes the rules. Where do the rules of a machine learning model come from?",
        ["They are learned from examples in the training data",
         "They are typed in by the data scientist as if-else statements",
         "They come ready-made inside the library that trains the model",
         "They are picked at random every time the model is used"], 0,
        "Why does a model need training data at all?",
        "Training finds the rules (the model's numbers) that fit the examples. That is why the data is as much a part of the system as the code is.",
        diagram="""
 ordinary software:  rules + data     ->  answers
 machine learning:   data  + answers  ->  rules (model)""",
        topic="ml-vs-software", level=1),
    out("""from sklearn.dummy import DummyClassifier

def train(labels):   # learns only the most common label
    m = DummyClassifier(strategy="most_frequent")
    return m.fit([[0]] * len(labels), labels)

jan = train(["ham", "ham", "spam"])
jun = train(["spam", "spam", "ham"])
print(jan.predict([[0]])[0], jun.predict([[0]])[0])""",
        ["ham spam", "ham ham", "spam spam", "spam ham"], 0,
        "The code of train() is the same both times. What differs?",
        "The January data is mostly ham, so that model answers ham. The June data is mostly spam, so that model answers spam. Same code, different data, different behaviour.",
        topic="ml-vs-software", level=1),
    fill("An ML system's behaviour depends on three things that must all be tracked: the code, the data and the trained _____.",
         "model",
         "It is the file that training produces.",
         "The trained model is the output of code + data. In production you track all three, because a change in any one of them changes what users get.",
         topic="ml-vs-software", level=1),
    tf("If nobody changes the code of an ML system, the quality of its predictions cannot change.", False,
       "The code is fixed, but is the world it runs in fixed?",
       "The live data can move away from what the model was trained on: new customers, new prices, new behaviour. The model then gets worse with no code change at all.",
       analogy="A printed road map does not change, but the city does. The map gets less useful every year without anyone touching it.",
       topic="ml-vs-software", level=1),
    out("""import hashlib

def fingerprint(code, data, params):
    text = f"{code}|{data}|{params}"
    return hashlib.sha256(text.encode()).hexdigest()[:6]

a = fingerprint("train_v1", "sales_jan", "depth=3")
b = fingerprint("train_v1", "sales_feb", "depth=3")
c = fingerprint("train_v1", "sales_jan", "depth=3")
print(a == b, a == c)""",
        ["False True", "True True", "False False", "True False"], 0,
        "A hash changes when any part of its input changes.",
        "a and b differ only in the data, and that is enough to give a different fingerprint. a and c have the same code, data and settings, so they match. A model's identity is all three together.",
        topic="ml-vs-software", level=2),
    mcq("A customer complains about a loan decision the model made last March. What do you need in order to investigate it properly?",
        ["Which model version made the decision, and the code, data and settings behind that version",
         "The current training code, because the code decides how every version of the model behaves",
         "The model that is live today, because it was trained on everything the March model had seen",
         "The customer's details as they are today, run through the live model to repeat the decision"], 0,
        "The model that answered in March may not be the one running now.",
        "Each prediction should be traceable to a model version, and each model version to the code, data and settings behind it. Rerunning today's model answers a different question.",
        topic="ml-vs-software", level=2),
    mcq("A project keeps its code in Git and runs the second command below on its training data. DVC is a data versioning tool. What does that command add that Git alone handles badly?",
        ["A version of the large data file, kept outside Git, with a small pointer file that Git tracks",
         "A compressed copy of the data file, stored inside the Git history next to the code that reads it",
         "A check that the data file has the expected columns and no missing values before it is used",
         "A record of which model was trained on the data file, and the score it reached"], 0,
        "Git is built for text files that people edit, not for gigabytes of data.",
        "`dvc add` puts the big file in DVC's own storage and leaves a small pointer file (holding a hash of the data) in the repository. Commit that pointer and the Git commit pins both the code and the exact data.",
        code="""git commit -m "tune tree depth"    # versions the code
dvc add data/train.csv              # versions the data""",
        lang="text",
        analogy="Like keeping a receipt in your file and the heavy parcel in a warehouse: the receipt says exactly which parcel is yours.",
        topic="ml-vs-software", level=2),
    out("""from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=200, random_state=0)
model = LogisticRegression().fit(X[:150], y[:150])
acc = model.score(X[150:], y[150:])
print(acc == 1.0, acc >= 0.8)""",
        ["False True", "True True", "False False", "True False"], 0,
        "A healthy model is rarely perfect on unseen data.",
        "The accuracy on the 50 held-out rows is 0.9: not 1.0, but above 0.8. This is how model tests are written: a minimum score on a fixed evaluation set, not an exact expected output.",
        topic="ml-vs-software", level=3),
    mcq("A unit test asserts `model.predict(x) == 0.7312`. After a routine retrain it fails, although the new model is fine. What is a better test?",
        ["Check what should survive a retrain: the output's type and range, and a minimum score on a fixed evaluation set",
         "Update the expected number in the test after every retrain, so that it always matches the newest model",
         "Round the prediction to one decimal place, so that small changes from a retrain no longer fail the test",
         "Test only the code around the model, since a model's own outputs change too much to be tested at all"], 0,
        "What stays true about a good model after it is trained again?",
        "A retrained model gives slightly different numbers, so exact-value tests break for no reason. Test invariants (shape, range, no NaN) and quality against a threshold instead.",
        topic="ml-vs-software", level=3),
    mcq("A pull request changes one line: the training data path now points to a newer month. A reviewer approves it as a trivial change. What did the reviewer miss?",
        ["The diff shows the code change, not the behaviour change: new data gives a new model, which must be evaluated",
         "Nothing: the training logic is untouched, so the model will behave as it did before the change",
         "The path should have been moved into a config file, where such a change would need no review",
         "The new month should have been added to the old data, since more data cannot make a model worse"], 0,
        "What does the model learn its behaviour from?",
        "In ML a tiny code diff can hide a large behaviour change, because the behaviour comes from the data. Reviews of data or config changes need evaluation results, not just a reading of the diff.",
        topic="ml-vs-software", level=3),
    mcq("Complaints rise after a release. The team rolls the serving code back to last week's commit, but the predictions stay bad. What is the most likely explanation?",
        ["The cause is not in that code: the model file or the data feeding it changed and was not rolled back",
         "The rollback has not taken effect yet: a model needs some days of traffic before its predictions recover",
         "The rollback did not go far enough: going back several more commits will reach the one that works",
         "The cause is the rollback itself: old serving code cannot work correctly with this week's requests"], 0,
        "A code rollback restores one of three moving parts.",
        "Behaviour comes from code + model + data. If a retrained model or a changed upstream feature caused the problem, restoring only the code changes nothing. A rollback plan must cover the model version and the data too.",
        diagram="""
 code   : v12 -> v11   rolled back
 model  : m7           still the new one  <- look here
 data   : feed changed upstream           <- and here""",
        topic="ml-vs-software", level=4),
    mcq("An auditor asks you to recreate a model that was trained in January 2024. You have the Git commit and the settings. The training data came from `SELECT * FROM transactions WHERE date < '2024-01-01'`. Why may you still fail?",
        ["The table has probably changed since then (late rows, corrections, deletions), so the same query now returns different data",
         "The table has grown, so the same query now also returns the rows that were added during the last year",
         "The commit pins the code but not the query, so nobody can know which query was run at the time",
         "The settings were tuned for last year's data, so they no longer give a valid model when reused today"], 0,
        "Is a query the same thing as the data it returned on one particular day?",
        "A query is a recipe, not a snapshot. The date filter keeps out rows for later dates, but rows for old dates still arrive late, are corrected or are deleted, so rerunning it gives a different training set. Reproducibility needs a stored snapshot or a table that can be read as of a past time.",
        topic="ml-vs-software", level=4),
    # ------------------------------------------------------------------ lifecycle
    mcq("Which order of stages describes a typical ML project?",
        ["Scope the problem -> collect and prepare data -> train and evaluate a model -> deploy -> monitor",
         "Train a model -> scope the problem -> deploy -> collect and prepare data -> monitor",
         "Deploy -> monitor -> train and evaluate a model -> scope the problem -> collect data",
         "Collect and prepare data -> deploy -> scope the problem -> monitor -> train a model"], 0,
        "Each stage needs the result of the one before it.",
        "You cannot collect the right data before knowing the problem, train before having data, or deploy before having an evaluated model. Monitoring then watches what was deployed.",
        diagram="""
 scope -> data -> model -> deploy -> monitor
   ^                                    |
   +------------ go back ---------------+""",
        topic="lifecycle", level=1),
    tf("Deploying a model begins the monitoring stage, and what is seen there can send a team back to the data, the model or the problem definition.", True,
       "What happens to a model as the world keeps changing?",
       "Deployment is not the end: it starts the longest stage, monitoring. A model ages as the world changes, so the team collects new data, retrains or even redefines the problem. The lifecycle is a loop.",
       analogy="Like buying a car: driving it home is not the end. Servicing and repairs go on for as long as you keep it.",
       topic="lifecycle", level=1),
    mcq("What is decided in the scoping stage of an ML project?",
        ["Which problem to solve, what the model should predict and how success will be measured",
         "Which algorithm to train, how large it should be and which settings it should start from",
         "Which rows of the dataset are wrong or incomplete and how each of them should be repaired",
         "Which servers the model will run on, how many are needed and how they will be watched"], 0,
        "It comes before any data or code.",
        "Scoping fixes the goal: the business problem, the prediction target and the metric. Every later stage is judged against it, so a mistake here cannot be repaired by a better model.",
        topic="lifecycle", level=1),
    fill("Scoring a model on held-out data before any real user sees it is called _____ evaluation.",
         "offline",
         "The opposite word describes tests on live traffic.",
         "Offline evaluation uses stored data the model did not train on. It is the cheap, safe check done before release. Checks on real users after release are called online.",
         topic="lifecycle", level=1),
    out("""from graphlib import TopologicalSorter

# step: the steps it needs first
needs = {"train": {"prepare"}, "prepare": {"collect"},
         "deploy": {"evaluate"}, "evaluate": {"train"},
         "monitor": {"deploy"}}
order = TopologicalSorter(needs).static_order()
print(" > ".join(order))""",
        ["collect > prepare > train > evaluate > deploy > monitor",
         "monitor > deploy > evaluate > train > prepare > collect",
         "train > prepare > deploy > evaluate > monitor > collect",
         "collect > prepare > evaluate > train > deploy > monitor"], 0,
        "A step can run only after everything it needs has run.",
        "The sorter puts each step after the steps it depends on, whatever order the dict lists them in. ML pipelines are described this way: as steps plus their dependencies.",
        topic="lifecycle", level=2),
    mcq("Why do experienced teams often put more effort into the data than into the model code?",
        ["A model can only learn what the data shows, so wrong labels and missing cases limit every algorithm",
         "Model code is fixed after the first training run, so the data is the only part that can still be improved",
         "Modern algorithms tune themselves, so nothing that a team does to the model code changes the final result",
         "Data work is done once at the start, so doing it thoroughly means it need not be repeated in later rounds"], 0,
        "What is the upper limit on what any algorithm can learn?",
        "Garbage in, garbage out. Fixing labels, adding missing kinds of examples and removing leaks often helps more than tuning. And data work is never done once: it returns on every loop.",
        topic="lifecycle", level=2),
    tf("If a new model scores higher than the old one in offline evaluation, it is certain to give better results for users after release.", False,
       "Is the test set the same thing as next month's users?",
       "Offline evaluation is a necessary check, not a guarantee. Live data, speed and how people react can differ from the test set, so a release is also checked on real traffic.",
       topic="lifecycle", level=2),
    mcq("A fraud model is accurate offline and in production, yet fraud losses do not fall, because the cases it catches are low-value payments. Which stage do you go back to?",
        ["Scoping: the target and metric do not match the business goal, so redefine what to predict",
         "Data: collect many more labelled payments of the same kind, so that the model's accuracy rises further",
         "Modelling: try a stronger algorithm on the same target and metric, so that it catches more fraud cases",
         "Monitoring: add alerts on the model's accuracy, so that any drop in it is noticed within the same day"], 0,
        "The model does what it was asked to do. Was it asked the right thing?",
        "When the metric is good and the business result is not, the goal was framed wrongly: here the business cares about money lost, not the number of cases caught. A better model for the same target only optimises the wrong thing harder.",
        topic="lifecycle", level=3),
    mcq("A model that predicts next week's sales was evaluated with a random train/test split over two years of data. It scored very well, then did badly once live. What is the most likely flaw?",
        ["The model trained on days later than its test days; the test set must come after the training data",
         "The random split left too few rows for testing; a larger random test set would have shown the real score",
         "Two years of history is too much; old rows should be dropped before the random split is made",
         "The random split was not stratified; each month needs the same share of rows in train and test"], 0,
        "In production the model never sees the future. Did the evaluation respect that?",
        "Offline evaluation must imitate how the model will be used. With a random split the model sees data from both sides of each test day, which is easier than real forecasting, so the score is too optimistic. Split by time instead, with the test period after the training period.",
        diagram="""
 random split:  T T t T T t T T t T    (t = test day,
                                        future leaks in)
 time split:    T T T T T T T | t t t  (test is later)""",
        analogy="Like \"predicting\" yesterday's cricket score after reading today's newspaper.",
        topic="lifecycle", level=3),
    mcq("A recommender is retrained monthly. In March its offline score improves, but clicks fall after release. The code is unchanged; an upstream job had failed and the March data lost one region's rows. Where did the failure begin, and what catches it earliest?",
        ["In the data stage: a check of row counts per region before training would have stopped the run",
         "In deployment: a gradual release to a few users first would have been the earliest point to catch it",
         "In evaluation: a stricter offline score threshold on the March test set would have rejected the model",
         "In modelling: the model overfitted in March, so stronger regularisation would have kept clicks stable"], 0,
        "The test set was drawn from the same broken data.",
        "The missing region vanished from both training and test data, so the offline score could not show the problem. The cheapest place to catch a failure is the stage where it starts: validate data before training on it.",
        topic="lifecycle", level=4),
    mcq("A team redefines churn from 'no purchase in 30 days' to 'no purchase in 60 days'. What does this change mean for the rest of the lifecycle?",
        ["Everything after scoping is redone, from labels to monitors, and the old scores no longer compare",
         "The labels are rebuilt and the model retrained; the old scores remain a fair baseline for judging the new model",
         "The model stays as it is: only the decision threshold on its scores is moved to match the longer 60-day window",
         "The model is retrained on the new labels; its features, decision threshold and monitors carry over unchanged"], 0,
        "The label is what the model is trained to predict.",
        "A new label definition is a new problem, so the labels, the model, the evaluation, the thresholds and the monitors are all redone. The class balance, the best features, the decision threshold and the baseline all shift, so a 0.85 under the old definition says nothing about the new one.",
        topic="lifecycle", level=4),
    # ------------------------------------------------------------------ roles
    mcq("Who mainly builds and maintains the pipelines that collect, clean and deliver data to the rest of the team?",
        ["The data engineer", "The data scientist", "The product manager", "The front-end developer"], 0,
        "The role is named after what it moves around.",
        "Data engineers own the flow of data: ingesting it from source systems, cleaning it and making it available as reliable tables. Everyone downstream depends on that work.",
        topic="roles", level=1),
    tf("In a small startup, one person may do the work of a data scientist, a data engineer and an ML engineer.", True,
       "Roles describe kinds of work, not a fixed number of people.",
       "The roles are hats, not head-counts. A small team has one or two people wearing several. The work of each role still has to be done by someone.",
       topic="roles", level=1),
    mcq("A data scientist has a model that works in a notebook. Which kind of work does an ML engineer then add?",
        ["Turning it into reliable software: a training pipeline, a service, tests and monitoring",
         "Deciding which business problem the model should solve, and how its success will be measured",
         "Exploring the data and trying different algorithms until one of them gives a good enough score",
         "Explaining what each column of the data means, and what each kind of wrong prediction costs"], 0,
        "The second word of the role says what kind of work it is.",
        "An ML engineer brings software engineering to the model: clean code, automation, testing, deployment and monitoring. Choosing the problem is the product manager's work, exploring is the data scientist's, and the meaning of the data comes from a domain expert.",
        topic="roles", level=1),
    out("""owner = {"ingest": "data engineer", "features": "data engineer",
         "train": "data scientist", "serve": "ML engineer",
         "monitor": "ML engineer"}

steps = list(owner)
handoffs = 0
for a, b in zip(steps, steps[1:]):
    handoffs += owner[a] != owner[b]
print(handoffs)""",
        ["2", "4", "3", "5"], 0,
        "Count the places where the next step has a different owner.",
        "The owner changes between features and train, and between train and serve: 2 hand-offs. Each hand-off is a place where assumptions get lost, so it deserves a clear agreement on what is passed over.",
        diagram="""
 ingest -> features | train | serve -> monitor
 data engineer      | DS    | ML engineer
                    ^       ^
                 hand-off  hand-off""",
        analogy="A relay race: the baton is rarely dropped on the straight, it is dropped at the exchange.",
        question="Each pipeline step has an owner. What does this print?",
        topic="roles", level=2),
    mcq("A model flags insurance claims as possible fraud. Who is best placed to say that a false alarm costs a short phone call, while a missed fraud costs lakhs of rupees?",
        ["A domain expert, such as an experienced claims investigator",
         "The platform engineer who runs the servers for the fraud model",
         "The data engineer who loads and cleans the claims table",
         "The data scientist, by studying the columns of the data"], 0,
        "Who knows the business the data comes from?",
        "A domain expert knows what the data means and what each kind of mistake costs. That knowledge sets the labels, the metric and the decision threshold, and it cannot be read off the data alone.",
        topic="roles", level=2),
    tf("Because the ML engineer deploys the model, the data scientist has no reason to care how the features are computed in production.", False,
       "What if production computes a feature differently from the notebook?",
       "The model only works if production feeds it features computed the way they were in training. The data scientist knows those details, so the two roles must agree on them together.",
       topic="roles", level=2),
    mcq("A data scientist finishes a notebook, emails it to the engineering team and moves on to a new project. Why is this 'over the wall' hand-off risky?",
        ["The engineers rewrite code whose assumptions they do not know, and nobody owns the model's result in production",
         "The notebook format is the problem: the same hand-off as a plain Python script would carry no such risk",
         "The engineers lose some time on the rewrite, but a rewrite cannot change how good the predictions are",
         "The hand-off came too late: it is safest for it to happen before the model has been evaluated at all"], 0,
        "What knowledge stays in the data scientist's head?",
        "The notebook hides choices: how rows were filtered, how features were computed, what the model is bad at. A rewrite without that knowledge causes mismatches, and when results drop each side blames the other.",
        analogy="Like a developer who never sees production: the classic problem that DevOps was created to end.",
        diagram="""
 data science      |  wall  |      engineering
 notebook  --------+--------+-->   "what does
 (assumptions stay |        |       this cell do?\"
  on this side)    |        |""",
        topic="roles", level=3),
    mcq("At 2 a.m. a model's predictions become poor. The backend engineer on call sees no errors and goes back to sleep. Which arrangement closes this gap?",
        ["The model's builders share responsibility for it in production, with alerts on model quality and a guide for on-call",
         "A stricter uptime target for the backend team, with faster paging whenever the service returns an error",
         "A review of the model's offline scores by the data scientists once a quarter, reported to the backend team",
         "A second backend engineer on call each night, so that two people look at the service's error dashboards"], 0,
        "A model can be up and wrong at the same time.",
        "Uptime ownership does not cover a model that answers quickly and wrongly. Someone who understands the model must own its quality in production, and the on-call person needs signals and steps they can act on.",
        topic="roles", level=3),
    mcq("A company has grown to 15 ML teams. Each has built its own training scripts, release method and monitoring. Which change helps, and what is its main risk?",
        ["A platform team offering shared tooling to the 15 teams; the risk is that it builds tools they did not ask for",
         "One central group that releases every team's models by hand; the risk is only the salary of that group",
         "A rule that every team rewrites its tooling in one language; the risk is a short pause in feature work",
         "A yearly audit of each team's scripts, with nothing shared; the risk is that the audits take some time"], 0,
        "Shared problems, solved 15 times.",
        "Duplicated plumbing is waste and makes every team fragile. A platform team removes it, but only if it treats the teams as customers and solves their real problems. A central manual gatekeeper becomes a bottleneck, and one language or an audit still leaves 15 separate toolchains.",
        topic="roles", level=4),
    mcq("Data scientists are rewarded for offline accuracy and engineers for uptime. A model with excellent offline accuracy and 100% uptime is lowering conversions, and no one acts. What is the structural cause?",
        ["Nobody's goal is the production outcome; both groups need a shared target on the live business metric",
         "The engineers' uptime target is too loose; a stricter one would have exposed the falling conversions sooner",
         "The offline accuracy target is too low; a more accurate model would not have lowered conversions",
         "The groups lack a common tool; one shared dashboard of accuracy and uptime would have closed the gap"], 0,
        "Each group has met its own target.",
        "People optimise what they are measured on. When every local target is green and the result is bad, the targets are the problem. A shared goal on the live outcome makes the gap somebody's job.",
        topic="roles", level=4),
    # ------------------------------------------------------------------ maturity
    mcq("A data scientist retrains a model by running notebook cells by hand, then emails the model file to an engineer who copies it to the server. Where does this sit in Google's MLOps maturity model?",
        ["Level 0: a manual process",
         "Level 1: an automated training pipeline",
         "Level 2: CI/CD for the pipeline",
         "Above level 2, because people check every step"], 0,
        "Count the steps a person has to do by hand.",
        "Level 0 means every step (data, training, evaluation, release) is done by hand and the model is passed over as a file. It works for a first model but is slow and easy to get wrong.",
        diagram="""
 level 0   notebook --(by hand)--> model file --> server
 level 1   new data --> [ automated pipeline ] --> model
 level 2   level 1 + the pipeline's own code is built,
           tested and released automatically""",
        topic="maturity", level=1),
    tf("With a fully manual process, models tend to be released rarely, because every release needs hand work from several people.", True,
       "What happens to a chore that takes two weeks each time?",
       "Manual releases are slow and tiring, so teams put them off. The model in production then grows old while the world changes, which is one of the main reasons to automate.",
       topic="maturity", level=1),
    mcq("What does it mean to automate the training pipeline?",
        ["The steps from raw data to a checked model run as one scripted sequence, with no person doing each step",
         "The model's settings are chosen by an automatic search, so that no person has to tune or compare them by hand",
         "A person still runs each step in turn, but follows a written checklist so that none is forgotten",
         "The finished model is copied to the production server by a script, once a person has trained it"], 0,
        "A pipeline is a chain of steps where each output feeds the next.",
        "An automated pipeline chains the steps (get data, check it, train, evaluate, store the model) so that one trigger runs them all the same way every time.",
        analogy="Like a build script for an app: one command does what used to be ten manual steps, in the same order every time.",
        topic="maturity", level=1),
    fill("Retraining a model automatically when new data arrives or a schedule fires is called continuous _____.",
         "training",
         "CI and CD have a third sibling, written CT.",
         "Continuous training (CT) is what an automated training pipeline makes possible, and it is specific to ML: ordinary software has no step that relearns from data.",
         topic="maturity", level=2),
    mcq("In Google's MLOps maturity model, what does level 2 add on top of level 1?",
        ["CI/CD for the pipeline itself: a change to the pipeline's code is built, tested and released automatically",
         "Continuous training: the pipeline retrains the model automatically when new data arrives or a schedule fires",
         "A scripted training pipeline: the steps from data to model run in sequence instead of in notebook cells",
         "A manual approval gate: a person signs off each step of the pipeline before the next one is allowed to run"], 0,
        "Level 1 automates running the pipeline. What about changing it?",
        "At level 1 the pipeline already runs on its own (that is continuous training), but changing it (new features, new model code) is still manual. Level 2 automates that as well, so new ideas reach production quickly and safely.",
        topic="maturity", level=2),
    tf("CI/CD is triggered by a change to code, while continuous training (CT) is triggered by new data, so one ML system can need both.", True,
       "Ask what sets each one off, and what each one produces.",
       "CI/CD tests and releases changes to code. CT reruns the training pipeline to produce a fresh model from new data. They are different processes, not two names for one thing.",
       analogy="CI/CD is improving the recipe. CT is cooking the same recipe again with fresh ingredients.",
       topic="maturity", level=2),
    mcq("What does this pipeline definition show?",
        ["An automated training pipeline that runs on a schedule, with a check before the new model is accepted",
         "Continuous integration: the steps run each time a developer pushes a commit to the project's code repository",
         "A manual process: the file lists the steps that a person has to start one by one, every Monday",
         "An automated pipeline that retrains each night and always replaces the model with the newest one"], 0,
        "Read the schedule line, then the last step.",
        "The schedule starts the run every Monday at 02:00 with nobody involved, and the final step keeps the new model only if it is better. That is continuous training with a validation gate.",
        code="""schedule: "0 2 * * 1"        # every Monday at 02:00
steps:
  - validate_data
  - train
  - evaluate
  - register_if_better""",
        lang="text",
        topic="maturity", level=2),
    out("""def data_age_days(retrain_every, days_to_release):
    youngest = days_to_release             # on the day it ships
    oldest = days_to_release + retrain_every
    return youngest, oldest, (youngest + oldest) / 2

print(data_age_days(90, 14))   # manual, once a quarter
print(data_age_days(7, 1))     # automated, once a week""",
        ["(14, 104, 59.0)\n(1, 8, 4.5)", "(14, 90, 52.0)\n(1, 7, 4.0)",
         "(14, 104, 45.0)\n(1, 8, 3.5)", "(0, 90, 45.0)\n(0, 7, 3.5)"], 0,
        "The live model is replaced only when the next one ships, a full interval later.",
        "A model ships 14 days after its data was collected and then serves for 90 days, so its data is between 14 and 104 days old, 59 on average. The weekly pipeline that ships in a day averages 4.5. Fresher models are what automation buys.",
        question="A model is retrained at a fixed interval, and each new model goes live some days after its training data was collected. The function gives the age of the live model's data. What does this print?",
        topic="maturity", level=3),
    mcq("A team automates nightly retraining and release, but skips the validation steps to save time. What new risk has it created?",
        ["One bad batch of data now yields a bad model that goes live unseen, so data and model checks must come with it",
         "None of note: the same code runs every night, so a model that was good yesterday will be good today",
         "Only wasted compute: on a night when the data has not changed, the retrain gives the same model again",
         "Only overfitting: a model retrained every night memorises its data, whatever checks are added to it"], 0,
        "In the manual process, a person looked at the results. Who looks now?",
        "Automation removes the human who would have noticed something odd. Its job must be taken over by gates: validate the incoming data, and compare the new model with the current one before release.",
        topic="maturity", level=3),
    mcq("On the same day, a developer fixes a bug in the feature code and a new week of data lands. Which process handles which?",
        ["The code fix goes through CI/CD (test, build, release the pipeline); the new data triggers CT (retrain, validate)",
         "The code fix triggers CT (retrain on the fixed code); the new data goes through CI/CD (test and release the data)",
         "Both are handled by CT alone: each of them ends in a new model, and producing a new model is what CT is for",
         "Both are handled by CI/CD alone: new data is one more change, so it is tested and released like a commit"], 0,
        "Match each kind of change to what reacts to it.",
        "An ML system changes along two axes. Code changes are tested and released by CI/CD. Data changes produce a new model through continuous training. Both can end in a new model, which is why the two are confused.",
        diagram="""
 code change --> CI (test) --> CD (release pipeline)
 new data    --> CT (retrain) --> validate --> new model""",
        topic="maturity", level=3),
    mcq("A bank has one credit model. It is retrained once a year, and each release needs a two-month regulatory review. A consultant proposes full CI/CD for the pipeline with nightly retraining (level 2, the top level, in Google's MLOps maturity model). How good is the fit?",
        ["Poor: the review, not tooling, sets the release speed, so nightly models could not be released",
         "Good: the top maturity level is the right target for any team, and a bank can afford to build it",
         "Poor: a regulated company may not automate any part of how a credit model is trained or released",
         "Good: fresh nightly models mean that each one changes little, so the review can be shortened or skipped"], 0,
        "What actually limits how often this model can change?",
        "Maturity should match the need: how many models, how often they change and what constrains a release. Here automation that makes each release repeatable and auditable pays off; nightly models nobody may release do not.",
        topic="maturity", level=4),
    mcq("A team has full CI/CD and continuous training. Even so, a retrained model that halved revenue ran for three weeks before anyone noticed. What does this show about maturity levels?",
        ["They say how automated building and releasing are, not whether the right things are checked",
         "They were misjudged here: a team with real CI/CD and continuous training cannot ship a harmful model",
         "They are harmful at the top: automation caused the loss, so releases should go back to being manual",
         "They need one more level: retraining more often still would have replaced the bad model much sooner"], 0,
        "Fast and automatic is not the same as correct.",
        "A pipeline automates whatever checks you gave it. If none of them looks at the outcome that matters, a harmful model is shipped quickly and reliably. Maturity is about speed and repeatability; choosing gates and monitoring tied to the business outcome is a separate design job.",
        topic="maturity", level=4),
    # ------------------------------------------------------------------ tech-debt
    mcq("What is technical debt?",
        ["The future cost of shortcuts taken today: quick fixes that make later changes slower and riskier",
         "The money that a team still owes for the servers and cloud services its software has been running on",
         "The list of bugs that users have reported in the software and that nobody has fixed so far",
         "The gap between the newest version of a library and the older version that a project uses"], 0,
        "The word 'debt' is a comparison with borrowing money.",
        "A shortcut is like a loan: you get something working sooner, and you pay interest later as extra effort on every change, until the shortcut is cleaned up.",
        analogy="Paying only the minimum due on a credit card: fine this month, but the interest keeps growing until you clear it.",
        topic="tech-debt", level=1),
    mcq("The paper Hidden Technical Debt in Machine Learning Systems has a well-known picture: a small box labelled 'ML code' surrounded by much larger boxes. What is its point?",
        ["Most of a real ML system is the work around the model: data, checks, features, serving, monitoring",
         "Most of the bugs in an ML system sit in the model code, so that box deserves the most careful review",
         "The surrounding parts are extras that a team adds only once the model code itself has grown large",
         "A smaller model is easier to run in production, so the model code should be kept as short as possible"], 0,
        "What do the big boxes stand for?",
        "The learning code is a small share of the system. The debt hides in the larger parts around it, which is why production ML is mostly an engineering problem.",
        diagram="""
 +--------+ +-----------------+ +-------------+
 | config | | data collection | | data checks |
 +--------+ +-----------------+ +-------------+
 +----------+ +---------+ +------------------+
 | features | | ML code | | serving, monitor |
 +----------+ +---------+ +------------------+
               ^ the small box""",
        topic="tech-debt", level=1),
    out("""lines = {"model": 300, "data checks": 900, "features": 1500,
         "serving": 1200, "monitoring": 800, "config": 300}

share = lines["model"] / sum(lines.values())
print(f"{share:.0%}")""",
        ["6%", "30%", "17%", "60%"], 0,
        "Add up all the lines first, then divide.",
        "In this made-up project the total is 5,000 lines and the model is 300 of them: 6%. The exact figure differs from system to system, but the model code is usually a small share, so most bugs and most maintenance sit outside it.",
        question="The dict holds the lines of code in each part of one example ML project. What does this print?",
        topic="tech-debt", level=1),
    fill("Code written only to move data into and out of a general-purpose library, with no logic of its own, is called _____ code.",
         "glue",
         "Its only job is to stick two things together.",
         "When thousands of lines of glue code surround a few calls to a package, the system is frozen around that package's quirks and is hard to test or replace. A thin wrapper with your own interface keeps it small.",
         topic="tech-debt", level=2),
    out("""flags = {"use_new_tokeniser": True, "old_boost_test": False,
         "legacy_scaler": False}

paths = 2 ** len(flags)
print(paths)""",
        ["8", "6", "3", "9"], 0,
        "Each flag can be on or off, independently of the others.",
        "Three on/off flags give 2 x 2 x 2 = 8 possible code paths, and each new flag doubles the number. Old experiment flags left in the code are debt: delete the branches that are no longer used.",
        topic="tech-debt", level=2),
    mcq("To test an idea within two days, a team hard-codes a file path and skips the tests, and writes down that both must be fixed if the idea is kept. How should this shortcut be judged?",
        ["As a fair trade: debt taken on knowingly to learn something fast, and recorded so it can be repaid",
         "As a mistake: a good team never takes a shortcut, because every piece of technical debt is an error",
         "As free: a shortcut costs nothing unless it causes a bug, so there is nothing here that needs repaying",
         "As settled: once the idea is shown to work, the shortcut has proved itself and can stay as it is"], 0,
        "Is borrowing money always a mistake? What makes a loan go wrong?",
        "A deliberate, recorded shortcut can be the right call, for example to test an idea quickly. Debt becomes a problem when it is taken on without noticing or is never paid back: every later change then costs more, like interest.",
        topic="tech-debt", level=2),
    out("""import numpy as np
from sklearn.linear_model import LinearRegression

x1 = np.array([1., 2., 3., 4., 5.])
x2 = np.array([2., 1., 4., 3., 6.])
y = x1 + x2
both = LinearRegression().fit(np.c_[x1, x2], y)
only = LinearRegression().fit(np.c_[x1], y)
print(both.coef_.round(2).tolist(), only.coef_.round(2).tolist())""",
        ["[1.0, 1.0] [2.0]", "[1.0, 1.0] [1.0]", "[0.5, 0.5] [1.0]", "[2.0, 0.0] [2.0]"], 0,
        "x2 tends to rise with x1. What must x1 do when x2 is taken away?",
        "With both features each gets weight 1. Remove x2 and the weight of x1 doubles, because x1 now also stands in for the missing feature. This is entanglement, often summed up as CACE: changing anything changes everything. No input is independent of the others, so any feature change needs a fresh evaluation.",
        question="A model is fitted with two features, then again with `x2` removed. What does this print?",
        topic="tech-debt", level=3),
    out("""defaults = {"lr": 0.1, "depth": 6, "seed": 0}
experiment = {"learning_rate": 0.01, "depth": 8}

cfg = {**defaults, **experiment}
print(cfg["lr"], cfg["depth"], len(cfg))""",
        ["0.1 8 4", "0.01 8 3", "0.01 8 4", "0.1 6 3"], 0,
        "Is `learning_rate` the key that the training code reads?",
        "The experiment used the key `learning_rate`, but the code reads `lr`, so the default 0.1 is used without any error and an unused fourth key sits in the config. Reject unknown keys to catch this kind of configuration debt.",
        topic="tech-debt", level=3),
    out("""old = [0.2, 0.6, 0.7, 0.9]       # scores from model v1
new = [s * 0.8 for s in old]     # v2: same ranking, lower scale

def flagged(scores):             # another team's code
    return sum(s > 0.5 for s in scores)

print(flagged(old), flagged(new))""",
        ["3 2", "3 3", "2 3", "4 3"], 0,
        "The new scores are 0.16, 0.48, 0.56 and 0.72.",
        "The second score falls from 0.6 to 0.48, below the other team's fixed cut-off, so they now flag 2 cases instead of 3. Your model ranks exactly as before, yet a consumer you may not know about has changed behaviour.",
        analogy="A neighbour who quietly runs an extension cord from your socket: you find out when you switch it off.",
        topic="tech-debt", level=3),
    mcq("Your model uses a `customer_score` feature that is produced by another team's model, which they update whenever they like. What is the risk, and the usual remedy?",
        ["An unstable data dependency: their update changes your inputs, so read a pinned version of the scores",
         "No real risk: when their model improves, the better scores can only make your own model more accurate too",
         "A risk only if their model gets worse: watch their accuracy, and drop the feature if it ever falls",
         "A risk of delay only: the scores may arrive late, so cache the latest values and keep reading them live"], 0,
        "Your model learned what the OLD scores meant.",
        "Your model was fitted to the old meaning of that input. Even an improvement upstream changes the input's distribution and can hurt you. Pinning a version lets you test the new one before switching.",
        diagram="""
 their model v1 --> customer_score --> your model
                                       (fitted to v1 scores)
 their model v2 --> customer_score --> your model
                    new meaning        (still fitted to v1)""",
        topic="tech-debt", level=3),
    mcq("A national demand model is wrong for Kerala, so a second model is trained to correct the first model's output for Kerala. Later a third corrects the second for festival weeks. Why is this a trap?",
        ["Each layer is fitted to the errors of the one below, so improving the base model can make the whole stack worse",
         "Each layer adds its own error, so a stack of models is less accurate than any single model would be",
         "Each layer needs its own servers, so the cost of serving predictions grows faster than the accuracy",
         "Each layer sees less data than the one below, so the corrections cannot be learned reliably at all"], 0,
        "What happens to the corrections when the thing they correct changes?",
        "This is a correction cascade. The correcting models depend on the base model's exact errors. Fix those errors and the corrections now over-correct. Often it is cheaper to fix the base model, for example by adding features for the special cases.",
        diagram="""
 base model --> Kerala fix --> festival fix --> output
     ^              |               |
     +--- improve the base, and both fixes
          are now tuned to errors that are gone""",
        topic="tech-debt", level=4),
    mcq("Your fraud scores are written to a shared log. You recalibrate the model, so its scores are lower on average, and a week later another team's reports break. You did not know they read the log. What prevents this kind of problem?",
        ["Access control on the output plus a versioned format, so that every consumer is known",
         "A freeze on recalibration, so that the scale of the scores in the log never moves again for any reader",
         "A copy of the scores in several more shared places, so that each team can read from the one it prefers",
         "A notice to the teams already known to use the scores, sent a week before each change to the model"], 0,
        "You cannot warn a consumer you do not know exists.",
        "Undeclared consumers create hidden coupling: any change to your model becomes a change to their system. Restricting who can read the output, and versioning it, makes the dependencies visible, so each consumer can be warned before a change breaks it.",
        diagram="""
 model --> shared log --> your own service  (known)
                |
                +-------> another team's reports (unknown)""",
        topic="tech-debt", level=4),
    # ------------------------------------------------------------------ ops-family
    mcq("What is DevOps?",
        ["A way of working in which development and operations share the job of releasing and running software",
         "A separate team that takes finished software from the developers and runs it on the company's servers",
         "A tool that builds an application and copies it to a server each time a developer pushes new code",
         "A stage at the end of a project in which the software is tested by hand before it reaches any user"], 0,
        "The name joins two words: Dev and Ops.",
        "Before DevOps, one team wrote the software and another ran it, and problems fell between them. DevOps joins the two with shared ownership and automated building, testing and releasing.",
        topic="ops-family", level=1),
    fill("In CI/CD, the letters CI stand for continuous _____: every code change is merged, built and tested automatically.",
         "integration",
         "Changes from different developers are brought together often.",
         "Continuous integration catches a broken change within minutes of its being pushed. CD (continuous delivery) then releases what passed, in a repeatable way.",
         topic="ops-family", level=1),
    out("""def add_gst(price, rate=0.18):
    return round(price * (1 + rate), 2)

def test_add_gst():
    assert add_gst(100) == 118.0

test_add_gst()
print("tests passed")""",
        ["tests passed", "AssertionError", "118.0", "None"], 0,
        "assert does nothing when its condition is true.",
        "100 plus 18% is 118.0, so the assert passes and the last line runs. Continuous integration (CI) means a server runs checks like this on every code change and blocks the change if one fails.",
        question="A CI server runs this file on every code change. What does it print?",
        topic="ops-family", level=1),
    out("""import pandas as pd

df = pd.DataFrame({"user_id": [1, 2], "amount": [250.0, 99.0]})
expected = ["user_id", "amount", "city"]

missing = [c for c in expected if c not in df.columns]
print(missing)""",
        ["['city']", "[]", "['user_id', 'amount']", "KeyError"], 0,
        "Which expected column is not in the table?",
        "The table has no `city` column, so the check reports it. DataOps applies DevOps habits (automation, testing, monitoring) to data pipelines: tests such as this run on every new batch, before anything downstream uses it.",
        question="A data pipeline runs this check on every new batch. What does it print?",
        topic="ops-family", level=2),
    mcq("How does MLOps relate to DevOps?",
        ["It keeps the DevOps practices for code and adds versioning of data and models, automated training and quality monitoring",
         "It replaces DevOps: a model is tested by its evaluation score, so an ML team no longer needs CI/CD for its code",
         "It is DevOps under a new name: a model is one more file to release, so nothing new has to be versioned or tested",
         "It is a separate field: DevOps covers the servers and networks, while MLOps covers only the training of models"], 0,
        "What does an ML system have that a normal app does not?",
        "ML code is still code, so version control, CI/CD and monitoring all apply. MLOps extends them to the two extra moving parts: the data and the trained model.",
        diagram="""
 DevOps :  code -> build -> test -> release -> monitor
 MLOps  :  all of the above
           + data versions   + training pipeline
           + model versions  + model-quality monitoring""",
        topic="ops-family", level=2),
    out("""prompts = {"v1": "Summarise: {text}",
           "v2": "Summarise in one line: {text}"}
active = "v2"

print(prompts[active].format(text="GST rates changed"))""",
        ["Summarise in one line: GST rates changed",
         "Summarise: GST rates changed",
         "Summarise in one line: {text}",
         "KeyError"], 0,
        "Which version is active, and what does format() fill in?",
        "The active version is v2, and format() puts the text into the {text} slot. In LLMOps a prompt is kept and versioned like code, because a change to it changes the app's behaviour and may need rolling back.",
        topic="ops-family", level=2),
    mcq("A vendor sells an 'AIOps' product that groups related server alerts and flags unusual CPU use. A team that needs to version, release and monitor its own ML models asks whether this is the MLOps tooling it lacks. Is it?",
        ["No: AIOps usually means using AI to help run IT operations, while MLOps is about running ML systems",
         "Yes: AIOps is the newer name for MLOps, so a product sold under either name covers the same set of needs",
         "Yes: a product that itself uses ML for alerts must also contain the tooling to release a team's own models",
         "No: AIOps is the same practice as MLOps, but it applies only to large language models and their prompts"], 0,
        "Ask what is being operated, and what is doing the operating.",
        "In AIOps, AI is the helper and IT operations are the thing being run: grouping alerts, spotting unusual server behaviour. In MLOps the ML system is the thing being run. The names look alike but the direction is opposite.",
        topic="ops-family", level=2),
    mcq("A team builds a support chatbot on a hosted LLM API and trains no model of its own. Which operational concerns remain?",
        ["Versioning prompts and model choice, testing each change on an evaluation set, and tracking cost and quality",
         "Almost none: the provider operates the model, so the team only has to watch that its own API calls succeed",
         "Mainly uptime: answers come from a fixed hosted model, so their quality cannot change between two releases",
         "Mainly cost: each request is paid per token, but a prompt edit is plain text and needs no testing or version"], 0,
        "What can still change the bot's answers?",
        "No training does not mean no change. A prompt edit or a switch of model alters behaviour, each request costs tokens, and answers can be wrong without any error. Those need versions, tests and monitoring.",
        diagram="""
 prompt v3 + model choice --> answer --> user
     |                          |
 versioned             evaluation set, cost, quality""",
        topic="ops-family", level=3),
    mcq("A model's accuracy falls because an upstream table began arriving six hours late, so features are computed from yesterday's data. The team proposes retraining more often. Which practice addresses the actual cause?",
        ["A DataOps one: a freshness check on the table, so that the pipeline fails loudly when the data is late",
         "A continuous training one: retrain every day, so that the model learns to work with the features it gets",
         "A CI one: more unit tests on the feature code, so that a wrong feature value blocks the next release",
         "A model-registry one: roll back to the previous model version, which was accurate before the fall"], 0,
        "The model did not change. What did?",
        "The fault is in data delivery, so the fix belongs there. Retraining on stale features teaches the model nothing useful and hides the problem. A check on data freshness stops the run and points at the cause.",
        topic="ops-family", level=3),
    mcq("Which DevOps habit gives false confidence if it is applied to ML unchanged, and why?",
        ["'All tests pass, so release': code tests say nothing about a model trained on new data, so a quality gate is needed",
         "'Keep everything in version control': notebooks and training code change too often for Git to be of any use",
         "'Automate the release': a model's release needs a person's judgement at every step, so none of it can be safely scripted",
         "'Small, frequent releases': a model must be released rarely, since every release makes its predictions less stable"], 0,
        "What do unit tests check, and what decides a model's behaviour?",
        "Unit tests check the logic of the code. A model's behaviour comes from its data, so the same green tests can sit in front of a good model or a bad one. ML release gates add data validation and an evaluation against the current model.",
        topic="ops-family", level=4),
    # ------------------------------------------------------------------ environments
    mcq("What is the production environment?",
        ["The live system that real users and the business depend on",
         "The laptop on which a developer first writes and runs the code",
         "A spare copy of the system kept only for trying out risky ideas",
         "The folder or bucket in which the training data is stored"], 0,
        "It is the one where a mistake reaches customers.",
        "Production (prod) serves real users. Development (dev) is where you experiment, and staging is a rehearsal copy of production where a release is tried before users are affected. Keeping them apart keeps experiments away from customers.",
        analogy="Staging is the dress rehearsal: the full show, on the real stage, with no audience yet.",
        diagram="""
 dev  ------->  staging  ------->  production
 experiment     rehearsal          real users
 break freely   looks like prod    change with care""",
        topic="environments", level=1),
    mcq("A training script runs on a developer's laptop but crashes on the server with `ModuleNotFoundError`. What is the most likely cause?",
        ["The server's environment is missing a library that is installed on the laptop",
         "The server has too little memory to load the training data that the script reads",
         "The script itself was changed or damaged while it was being copied to the server",
         "The server runs a different operating system, on which Python scripts cannot start"], 0,
        "Read the error name: which thing was not found?",
        "'It works on my machine' usually means the two machines differ: a library is missing or has another version. Listing exact dependencies in the project, and installing from that list everywhere, removes the difference.",
        topic="environments", level=1),
    fill("Settings that differ between dev and production, such as a database address, are usually read from environment _____ and not written into the code.",
         "variables",
         "In Python you read them with `os.environ`.",
         "Environment variables let the same code run everywhere: each environment supplies its own values. Hard-coded settings force a code change for every environment and invite mistakes.",
         analogy="A phone and its SIM: the same handset works on any network because the network details sit on the SIM, not inside the phone.",
         topic="environments", level=1),
    out("""import os

os.environ["USE_GPU"] = "0"            # set by the deploy script
naive = bool(os.environ["USE_GPU"])
safe = os.environ["USE_GPU"] == "1"
print(naive, safe)""",
        ["True False", "False False", "True True", "TypeError"], 0,
        "What is the type of a value read from os.environ?",
        "Environment variables are always strings, and any non-empty string is truthy, including \"0\". So the naive read turns the GPU on although the setting says off. Comparing the text gives the intended False.",
        topic="environments", level=2),
    out("""base = {"db": "localhost", "batch": 32, "debug": True}
prod = {"db": "prod-db.internal", "debug": False}

cfg = {**base, **prod}
print(cfg)""",
        ["{'db': 'prod-db.internal', 'batch': 32, 'debug': False}",
         "{'db': 'localhost', 'batch': 32, 'debug': True}",
         "{'db': 'prod-db.internal', 'debug': False}",
         "{'db': 'localhost', 'batch': 32, 'debug': False}"], 0,
        "When both dicts have the same key, which value survives?",
        "The production values replace `db` and `debug`, and `batch` is kept from the base. This is config layering: shared defaults plus a small override per environment, so the differences are easy to see.",
        topic="environments", level=2),
    tf("It is good practice for experiments in the dev environment to read and write the same database tables that production uses.", False,
       "What happens when an experiment has a bug?",
       "Environments are separated so that mistakes stay contained. An experiment that can write to production tables can corrupt or delete real data. Dev gets its own data, or read-only access to a copy.",
       topic="environments", level=2),
    out("""import os

os.environ.pop("MODEL_PATH", None)        # the variable is not set
path = os.environ.get("MODEL_PATH", "models/dev.pkl")
print(path)
strict = os.environ["MODEL_PATH"]""",
        ["models/dev.pkl\nKeyError", "models/dev.pkl\nmodels/dev.pkl", "None\nKeyError", "KeyError"], 0,
        ".get() with a default never fails. What do square brackets do with a missing key?",
        "The lenient read falls back to the dev model without any warning. The strict read raises KeyError. In production the second is safer: a missing setting should stop the app at startup, not quietly serve the wrong model.",
        analogy="A pilot's checklist: better to refuse to take off than to discover the missing item in the air.",
        topic="environments", level=3),
    out("""import pandas as pd

prod = pd.Series(["UPI"] * 96 + ["card"] * 3 + ["wallet"])
dev = prod.head(50)          # a small sample for development
print(dev.nunique(), prod.nunique())""",
        ["1 3", "3 3", "2 3", "1 2"], 0,
        "Where in the series do the rare payment types sit?",
        "The first 50 rows are all UPI, so the dev sample has 1 payment type where production has 3. Code that only ever saw the sample may fail on the rare values. Sample at random, and by category for rare cases.",
        topic="environments", level=3),
    tf("Copying the full production database, with customers' personal details, onto every developer's laptop is the best way to get realistic dev data.", False,
       "Realistic, yes. But who can now read that data, and from where?",
       "It spreads personal data to machines that are far less protected, which is a privacy and security risk. Use a sample with personal fields masked or replaced, or synthetic data with the same shape.",
       topic="environments", level=2),
    mcq("For the same input row, a model returns 0.62 in dev and 0.71 in production. The code commit is identical. What is the best way to investigate?",
        ["Diff what the commit does not fix: library versions, the model file's hash, config values, and how the row is parsed",
         "Retrain the model inside production, so that the model file is built with the libraries installed there",
         "Rerun the unit tests in production: if they all pass, the two environments are the same and the gap is noise",
         "Compare the two servers' hardware: a gap of this size normally comes from different processors or memory"], 0,
        "Identical code. List everything else that the prediction depends on.",
        "A prediction depends on code, model file, libraries, config and the exact input. Diffing each between the two environments finds the mismatch: often a different library version, an older model file or an input parsed differently.",
        topic="environments", level=4),
    mcq("A release passed every check in staging. Why is that a weaker guarantee for an ML model than for an ordinary web feature?",
        ["Staging lacks production's real data, and a model's failures come mostly from the data it meets",
         "Staging servers are smaller than production ones, and a model's accuracy depends on the size of its server",
         "Staging can run code tests only, and a model has no code of its own that such tests could exercise",
         "Staging gives the same answers every time, and a model's predictions are too random to be checked at all"], 0,
        "What is the model's behaviour decided by, and does staging have it?",
        "Staging proves that the code installs, starts and integrates. Whether the predictions are good depends on real inputs, which staging data only imitates. That is why ML releases add a gradual rollout on live traffic.",
        topic="environments", level=4),
    # ------------------------------------------------------------------ first-steps
    fill("The simplest solution that works, such as a rule or a tiny model, which every later model has to beat, is called a _____.",
         "baseline",
         "It is the line you measure everything else against.",
         "A baseline is cheap to build and shows how hard the problem is. If a complex model barely beats it, the complexity may not be worth its cost.",
         analogy="Before buying a faster bike, time yourself on the old one. Without that number you cannot tell what the new bike gave you.",
         topic="first-steps", level=1),
    tf("A simple hand-written rule can be a sensible first version of a system, before any ML model is built.", True,
       "What does a first version need to prove?",
       "A rule ships quickly, is easy to explain and starts collecting real feedback and data. It also becomes the baseline. ML is added when it clearly beats the rule.",
       topic="first-steps", level=1),
    mcq("A team's first model is a large neural network that reaches 91% accuracy. Nothing simpler was tried. What is the main problem with this number?",
        ["There is nothing to compare it with: a simple rule might already score about the same",
         "It is too low: a large neural network should reach at least 99% before anyone uses it",
         "It is too high: a score above 90% means that the network has memorised its data",
         "It is the wrong kind of number: the quality of a network cannot be given as accuracy"], 0,
        "91% compared with what?",
        "A score means little on its own. If a one-line rule already gets 90%, the large model adds one point for a lot of cost; if the rule gets 60%, it adds a great deal. Start simple so that there is something to compare with.",
        topic="first-steps", level=1),
    out("""manual_hours_per_run = 3
runs_per_month = 8
build_hours = 60          # effort to automate the step

months = build_hours / (manual_hours_per_run * runs_per_month)
print(months)""",
        ["2.5", "20.0", "7.5", "0.4"], 0,
        "How many hours of manual work are saved each month?",
        "The manual step costs 3 x 8 = 24 hours a month, so 60 hours of building pays back in 2.5 months. Frequent, slow manual steps are the first ones worth automating.",
        topic="first-steps", level=2),
    mcq("A new team has one model, living in a notebook. Which first set of habits gives the most value?",
        ["Code in Git, a training script that runs from start to end, and one fixed evaluation set",
         "A feature store and a training cluster, so that later models can share features and compute",
         "A dashboard of live accuracy, drift and latency, set up before the model has been released",
         "A pipeline tool with scheduled nightly retraining, so that the model never becomes stale"], 0,
        "Cheap habits that make the work repeatable.",
        "These three make results repeatable and comparable at almost no cost: you can go back to any version, rerun training with one command, and compare models on the same data. Heavier tools build on them.",
        topic="first-steps", level=2),
    out("""ideas = {"feature store": (8, 40), "eval script": (6, 3),
         "auto retrain": (7, 20), "run tracking": (5, 2)}
# name: (value, effort in days)

score = {k: v / cost for k, (v, cost) in ideas.items()}
print(sorted(score, key=score.get, reverse=True)[:2])""",
        ["['run tracking', 'eval script']",
         "['feature store', 'auto retrain']",
         "['eval script', 'run tracking']",
         "['run tracking', 'auto retrain']"], 0,
        "Divide each value by its effort, then take the two largest.",
        "Value per day of effort is 2.5 for run tracking and 2.0 for the evaluation script, against 0.35 and 0.2 for the big items. The highest-value item (the feature store) comes last once its cost is counted.",
        topic="first-steps", level=3),
    mcq("A team tunes a model offline for four months before building any way to serve it. At integration it finds that two key features are known only a day after the prediction is needed. Which habit would have exposed this in the first week?",
        ["Building a thin end-to-end version first, so that what serving allows shapes the modelling from the start",
         "Holding out a larger test set, so that the offline score of the model is measured more precisely",
         "Tracking every experiment, so that the best of the four months' runs can be found and reproduced",
         "Starting from a simple baseline model, so that the tuned model has a score that it must beat"], 0,
        "The problem was invisible from inside the notebook.",
        "Later stages put limits on earlier ones: which data exists at prediction time, how fast an answer is needed. A crude version of the whole path, from raw data to a served prediction, reveals them while they are cheap to respect. Four months of tuning on features that cannot be used is the cost of finding out late.",
        diagram="""
 deep first:  data [####]  model [##########]  serve [ ]
 thin first:  data [#]     model [#]           serve [#]
              then improve the weakest stage""",
        topic="first-steps", level=3),
    mcq("A three-person team with no model in production spends its first five months building a general-purpose training platform. What is the main risk?",
        ["It is built for guessed needs: with nothing live, the team has not yet learned which steps really hurt",
         "It will be too small: a platform meant for many teams cannot be built well by a team of only three people",
         "It will lower quality: a model trained through a platform is less accurate than one from a notebook",
         "It is not a risk but a need: a platform has to exist before a first model can be released safely"], 0,
        "What does the team know about its real problems before the first release?",
        "Tooling should answer pain you have actually felt, and five months have passed with nothing delivered. Releasing one model the simple way shows which steps are slow or error-prone, and those are the ones worth automating first.",
        topic="first-steps", level=3),
    mcq("You join a team whose model is retrained by hand once a month (two days of work) and has no monitoring. Last quarter a broken input feature went unnoticed for five weeks. You have one month. What do you build first?",
        ["Basic checks and monitoring on inputs and predictions: the costliest failure so far was one that nobody saw",
         "An automated training and release pipeline: it removes the two days of manual work in every month",
         "A feature store: features defined once, in one place, cannot break in the way that this one did",
         "Weekly instead of monthly retraining by hand: a fresher model recovers sooner from a broken feature"], 0,
        "Rank the pains by what they have actually cost.",
        "Prioritise by evidence. Five weeks of bad predictions is a far bigger loss than two days of manual work a month. Automating the retrain first would make an unwatched model get released faster.",
        topic="first-steps", level=4),
    mcq("A manual release step takes 30 minutes a month. Automating the whole step would take three weeks (about 120 hours) of engineering. Twice this year, a person pasted the wrong file name in that step and the wrong model went live. Which reading of these numbers is sound?",
        ["The hours do not justify the work but the errors do justify action: start with a small script that checks the file",
         "The hours justify the work: 30 minutes a month adds up to more than the 120 hours within the first year",
         "Nothing justifies any work: a step that takes only 30 minutes a month is too small to cause real harm",
         "The errors justify only the full three weeks: a check that is added to a manual step cannot catch its slips"], 0,
        "Two different costs: hours spent, and damage from mistakes. Work out the first one.",
        "The step costs 6 hours a year, so 120 hours would take 20 years to repay in time. The real cost is the two wrong models. Both came from one slip, a wrong file name, and a script that verifies the file before release removes that for an hour or two of effort. Fuller automation can follow if errors continue.",
        topic="first-steps", level=4),
]
