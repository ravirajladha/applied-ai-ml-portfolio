from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-monitoring"

TOPICS = [
    ("why-ml", "Why ML monitoring is different"),
    ("system-metrics", "System metrics, SLOs and dashboards"),
    ("drift-types", "Data, concept and label drift"),
    ("drift-detection", "Detecting drift (PSI, KS, KL/JS, chi-square)"),
    ("ground-truth", "Delayed labels, proxies and prediction monitoring"),
    ("data-quality", "Data quality checks and training-serving skew"),
    ("feedback-loops", "Feedback loops"),
    ("retraining", "Retraining triggers and continuous training"),
    ("online-eval", "A/B testing and online metrics"),
    ("llm-monitoring", "LLM-specific monitoring"),
    ("alerting", "Alerting, alert fatigue, logging and privacy"),
    ("windows", "Monitoring windows, baselines and sample size"),
]

LESSONS = {
    "why-ml": lesson(
        "A normal app tells you when it breaks: it crashes or throws an error. A model usually does not. "
        "It keeps answering, only worse, so you have to go looking for the damage.",
        ["A wrong prediction is still a valid response, so the server returns HTTP 200 and the logs stay clean. This is called a silent failure.",
         "A model can get worse with no change to its code or weights, because the data it sees keeps changing: new users, new products, an upstream team editing a feature.",
         "Monitor in four layers: system (latency, errors), data (are inputs like the training data?), model (predictions, accuracy) and business (KPIs such as conversions).",
         "Each layer catches a different failure: a crash, a broken input pipeline, a degraded model, or an accurate model that no longer helps the business.",
         "Inputs and predictions are available at once, so you can watch them from day one, even when the true answers arrive weeks later."],
        example="""
def predict(income):       # a tiny stand-in for a model
    return round(0.2 + 0.00001 * income, 2)

print(predict(50_000))     # 0.7  healthy input
print(predict(0))          # 0.2  income feature broke
# No exception either time. Only a check on the inputs
# or on the predictions can notice the second case.
""",
        trap="\"No errors in the logs, so the model is fine.\" Uptime checks only prove the code ran. "
             "A broken feature still produces a number, so you need data and prediction checks on top."),
    "system-metrics": lesson(
        "Before asking whether a model is right, ask whether it is up and fast. A few standard numbers "
        "answer that, and a target on them tells you when to worry.",
        ["The basic signals for any model API are latency (how long a request takes), error rate (what share fail) and throughput (requests served per second).",
         "Latency is reported as percentiles: p50 is the median request, p99 is the value that 99% of requests beat. A few slow requests barely move p50 but set p99.",
         "An SLI is the number you measure, for example the share of requests under 300 ms. An SLO is the target for it, for example 99.9% over 30 days.",
         "The error budget is what the SLO lets you fail: 100% minus the SLO. A 99.9% target leaves 0.1% of the period for failures.",
         "Percentiles cannot be averaged across servers or time windows. Combine the raw latency histograms and take the percentile of the total."],
        example="""
import numpy as np
lat = np.array([40, 45, 50, 55, 60, 65, 70, 80, 90, 900])
print(lat.mean())                        # 145.5
print(np.percentile(lat, 50))            # 62.5
print(round(np.percentile(lat, 99), 1))  # 827.1
# One slow request drags the mean and sets the tail.
slo = 0.99
print(round((1 - slo) * 30 * 24, 1))     # 7.2 hours a month
""",
        trap="Averaging the p99 of each server to get \"the p99\". If one of ten servers is slow, the average hides it. "
             "The true tail comes from merging all requests, or their histograms, first."),
    "drift-types": lesson(
        "\"Drift\" means the world moved away from the data the model was trained on. There are three kinds, "
        "and they are noticed and fixed in different ways.",
        ["Data drift (covariate shift) is a change in the inputs, written P(x): new age groups, new devices, a new city. You can see it at once, without labels.",
         "Concept drift is a change in the right answer for the same input, written P(y | x): a payment pattern that was safe last year is fraud today.",
         "Label shift (prior shift) is a change in the class mix, P(y), while each class still looks the same: more flu patients in an outbreak, with the usual symptoms.",
         "Concept drift can happen while every input distribution stays the same, so input monitors cannot see it. Only labels or proxy signals reveal it.",
         "Data drift does not always hurt. If the model already handles the new kind of input well, accuracy holds, so check performance before reacting."],
        example="""
data drift     P(x) changes     new users, new devices
concept drift  P(y | x) changes same input, new answer
label shift    P(y) changes     class mix moves

Label shift in numbers: a model catches 90% of fraud and
wrongly flags 5% of normal payments.
fraud is 5% of traffic -> 49% of flags are real fraud
fraud is 1% of traffic -> 15% of flags are real fraud
""",
        lang="text",
        trap="\"The inputs look stable, so accuracy is stable.\" Concept drift changes what the right answer is "
             "without touching the inputs, so every input-drift chart stays green while the model gets worse."),
    "drift-detection": lesson(
        "To detect drift you compare two samples of one feature: a reference (usually the training data) and "
        "recent live data. A drift score turns \"these look different\" into one number.",
        ["PSI (Population Stability Index) cuts the feature into bins and compares the share of rows per bin: sum of (live - ref) x ln(live / ref). Identical shares give 0.",
         "A common reading of PSI is: below 0.1 stable, 0.1 to 0.25 moderate shift, above 0.25 a big shift to investigate. These are conventions, not laws.",
         "The KS (Kolmogorov-Smirnov) test is for numeric features. Its statistic is the largest gap between the two cumulative distribution curves, from 0 to 1.",
         "Categories such as country or device have no order, so KS does not apply. Use a chi-square test on the counts, or PSI over the category shares.",
         "KL divergence is not symmetric and blows up to infinity on an empty bin. JS divergence is symmetric and bounded, and PSI needs a small epsilon for empty bins."],
        example="""
import numpy as np
ref = np.array([0.5, 0.3, 0.2])    # training share per bin

def psi(live):
    terms = (live - ref) * np.log(live / ref)
    return round(np.sum(terms), 3)

print(psi(np.array([0.5, 0.3, 0.2])))   # 0.0   same
print(psi(np.array([0.4, 0.3, 0.3])))   # 0.063 stable
print(psi(np.array([0.2, 0.3, 0.5])))   # 0.55  big shift
""",
        trap="Trusting a tiny p-value on millions of rows. With huge samples any small difference is \"significant\". "
             "Judge by the size of the effect (the KS statistic or PSI), not only by p < 0.05."),
    "ground-truth": lesson(
        "To measure accuracy you need the real outcome, and in production it often comes late. "
        "You can still watch the model closely in the meantime.",
        ["Ground truth is the real outcome you compare a prediction with: did the customer leave, was the payment fraud. It is also called the true label.",
         "Labels are often delayed. A fraud chargeback can take weeks and a loan default takes months, so today's accuracy cannot be measured today.",
         "The prediction distribution needs no labels: the mean score or the share of positive predictions is known at once, and a sudden jump means something changed.",
         "A proxy metric is an early signal that tends to move with quality, such as clicks for a search ranker. It is not quality itself, so check it against labels later.",
         "Store a prediction ID with every prediction so that late labels can be joined back to the exact prediction they belong to."],
        example="""
import pandas as pd
preds = pd.DataFrame({"pred_id": [1, 2, 3, 4],
                      "flag": [1, 0, 0, 1]})
late = pd.DataFrame({"pred_id": [1], "fraud": [1]})
print(preds["flag"].mean())          # 0.5  known today
j = preds.merge(late, on="pred_id", how="left")
print(j["fraud"].notna().mean())     # 0.25 labelled so far
""",
        trap="Waiting for labels before monitoring anything. That leaves weeks with no view of the model. "
             "Watch inputs, the prediction distribution and proxies now, and add accuracy when labels arrive."),
    "data-quality": lesson(
        "Most model incidents start as bad data, not bad maths. A few cheap checks on every batch stop "
        "a broken feed before it turns into wrong predictions.",
        ["The basic checks are schema (the right columns with the right types), nulls (how much is missing) and ranges (is each value possible, such as age from 0 to 120).",
         "A null check and a range check are both needed: a missing value is not \"out of range\", because comparing NaN with a number gives False.",
         "Data validation tools such as Great Expectations let you write these rules as assertions, called expectations, and run them as a gate that stops a bad batch.",
         "Watch the rate of unseen categories. A value the encoder never met in training becomes an all-zero row or an error, and the model guesses.",
         "Training-serving skew means the live feature is computed differently from the training one. Find it by logging the served features and comparing them with training."],
        example="""
import pandas as pd
batch = pd.DataFrame({"age": [31, None, 240],
                      "city": ["Pune", "Kochi", "Mars"]})
known = {"Pune", "Kochi", "Delhi"}     # seen in training
print(int(batch["age"].isna().sum()))            # 1 null
print(int((batch["age"] > 120).sum()))           # 1 range
print(int((~batch["city"].isin(known)).sum()))   # 1 unseen
""",
        trap="Calling skew \"drift\". Drift is the world changing over time. Skew is your own pipeline feeding the model "
             "something different from training, for example rupees in training and paise when serving. It is a bug to fix."),
    "feedback-loops": lesson(
        "A deployed model does not only read data. Its decisions change what data is collected next, "
        "and that data is what it will be retrained on.",
        ["A feedback loop is when a model's outputs shape its own future training data: a recommender shows items, users can click only what was shown, and those clicks become labels.",
         "In fraud or lending the loop hides outcomes: a blocked payment or a rejected loan never shows whether it would have been fine, so the model's mistakes go unseen.",
         "Logged metrics can keep improving while real quality falls, because the logs only contain outcomes for the choices the model itself made.",
         "To break the loop, keep a small share of traffic where the choice is random or not filtered by the model. This costs a little quality but gives unbiased data."],
        example="""
day 1   model shows mostly cricket videos
day 2   user clicks cricket (little else was shown)
day 3   retrain: "this user only likes cricket"
day 4   model shows only cricket
...     the logs can never show a liking for music

fix     5% of slots are random picks, logged as such;
        clicks there are evidence the model did not shape
""",
        lang="text",
        trap="Reading clicks as proof of relevance. Items at the top get clicked more just for being at the top "
             "(position bias), so retraining on raw clicks teaches the model to repeat its old ranking."),
    "retraining": lesson(
        "A model is a snapshot of the past. Retraining refreshes it, but a new model is not "
        "automatically a better one, so the when and the how both matter.",
        ["Models need retraining because the world drifts away from the training data, and performance decays as it does.",
         "There are two ways to decide when: on a schedule (every week or month) or on a trigger (a drift score or a performance drop crosses a threshold). Many teams use both.",
         "A schedule is simple and predictable but may retrain too early or too late. A trigger reacts to real change but is only as good as the monitor behind it.",
         "The live model is the champion and the retrained one is the challenger. Promote the challenger only if it beats the champion on recent held-out data.",
         "Retraining copies whatever is in the new data. If that data is broken or was filtered by the model's own decisions, the new model learns the fault."],
        example="""
champion, challenger = 0.91, 0.89   # AUC, recent holdout
margin = 0.005                      # must win by this much
promote = challenger > champion + margin
print(promote)                      # False
# The fresh model is worse, so the champion stays live.
""",
        trap="Promoting every retrained model automatically. Newer is not always better: a bad week of data or "
             "a pipeline bug can produce a worse model. Put the same evaluation gate in front of every retrain."),
    "online-eval": lesson(
        "Offline scores say how a model does on old data. An A/B test says what happens when real users "
        "meet it, which is the result that decides a launch.",
        ["An A/B test splits users at random: group A gets the current model, group B the new one. Random assignment makes the groups alike, so a metric gap is due to the model.",
         "Offline metrics (AUC on a test set) and online metrics (clicks, orders, revenue) can disagree, because offline tests miss latency, skew and how users really react.",
         "A guardrail metric is one you are not trying to improve but refuse to harm, such as latency, error rate or complaints. A win that breaks a guardrail is not launched.",
         "A sample ratio mismatch (SRM) is when a planned 50/50 split comes out clearly uneven. It means assignment or logging is broken, so the results cannot be trusted.",
         "Randomise by user, not by request, so one person always sees the same variant."],
        example="""
users = {"A": 10_000, "B": 10_000}    # even split: no SRM
orders = {"A": 500, "B": 560}
for arm in users:
    print(arm, orders[arm] / users[arm])
# A 0.05
# B 0.056
# B converts better. Check the guardrails (latency,
# complaints) before calling it a win.
""",
        trap="Stopping the test the first time p < 0.05 shows up (\"peeking\"). Checking again and again gives chance "
             "many tries to cross the line, so false wins become common. Fix the sample size before you start."),
    "llm-monitoring": lesson(
        "An LLM app can be fast, error-free and still wrong, and each request has a price. So you watch "
        "three things beyond uptime: what happened, what it cost and how good the answer was.",
        ["A trace is the record of every step of one request: retrieval, the prompt, the model call, tool calls. It shows where the time and tokens went.",
         "Log input and output tokens per request, tagged by feature and prompt version. Cost is tokens x price, and output tokens usually cost several times more than input tokens.",
         "TTFT (time to first token) is how long the user waits before text starts to stream. Track it separately from total time, because the causes differ.",
         "Latency and errors say nothing about quality. Measure it with user feedback (thumbs up or down) plus a sample of answers reviewed by people or a judge model.",
         "Thumbs feedback is cheap but biased: most users never click and unhappy ones click more. Use it as one signal, not as the true error rate."],
        example="""
in_tok, out_tok = 2_000, 500
price_in, price_out = 3.0, 15.0     # USD per 1M tokens
cost = (in_tok * price_in + out_tok * price_out) / 1e6
print(round(cost, 4))               # 0.0135 per request
print(round(cost * 10_000, 2))      # 135.0 per 10,000
# Output is 1/5 of the tokens but over half the cost.
""",
        trap="Watching only the monthly bill and the error rate. A prompt edit can make every answer longer, or one "
             "agent can loop, and nothing errors. Per-request token counts show the change the same day."),
    "alerting": lesson(
        "An alert is useful only if someone acts on it. Good alerting is mostly about sending fewer, "
        "better alerts, and about being careful with what the logs contain.",
        ["An alert that fires when nothing is wrong is a false positive. Missing a real incident is a false negative. Tight thresholds cause the first, loose ones the second.",
         "Alert fatigue is what too many alerts do to a team: people stop reading them, so the real one is missed. Alerting on everything is not the safe choice.",
         "Page a person only for a few signals that affect users and have a clear action. Everything else belongs on a dashboard or in a daily report.",
         "A moving average smooths one-off spikes: alert when the average of the last few points crosses the line. You get fewer false alarms for a small delay.",
         "Testing many features at once creates false alarms by chance: 100 tests at p < 0.05 give about 5 alerts per run with no drift at all."],
        example="""
import pandas as pd
err = pd.Series([1, 1, 9, 1, 1, 7, 8, 9])   # % per minute
avg = err.rolling(3).mean()                 # last 3 points
print(int((err > 5).sum()))    # 4 raw points over 5%
print(int((avg > 5).sum()))    # 2 smoothed points over 5%
# The lone spike of 9 is ignored. The sustained rise at
# the end still alerts, one minute later than raw would.
""",
        trap="\"We hashed the emails, so the logs are anonymous.\" Emails and phone numbers are easy to guess, "
             "so an attacker hashes a list of candidates and matches them. Redact personal data when writing logs."),
    "windows": lesson(
        "Every monitoring number is \"recent data compared with something\". Which data you compare, "
        "and how much of it, decides what you can and cannot detect.",
        ["The reference (or baseline) dataset is the fixed sample that live data is compared with. Often it is the training data, or a period known to be healthy.",
         "A window is the slice of recent data being checked, such as the last hour or the last 7 days. A rolling window moves forward as new data arrives.",
         "Short windows react fast but are noisy. Long windows are steady but slow: a real change must fill much of the window before the number moves.",
         "Compare like with like when traffic has a weekly pattern: this Saturday against earlier Saturdays, not against Friday.",
         "For a rare event, size the window by event count, not by time. A daily precision built on five fraud cases swings wildly by chance."],
        example="""
import pandas as pd
x = pd.Series([10] * 6 + [20] * 6)   # level jumps at step 6
short = x.rolling(2).mean()
long = x.rolling(6).mean()
print(int((short > 18).idxmax()))    # 7   one step late
print(int((long > 18).idxmax()))     # 10  four steps late
""",
        trap="Using only a sliding baseline such as \"last week\". When drift is slow the baseline drifts along with it, "
             "so each week looks like the one before and nothing is flagged. Keep a fixed training reference too."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ why-ml
    tf("If a model server returns HTTP 200 for every request and has no errors in its logs, the model's predictions must be good.", False,
       "A wrong prediction is still a valid response.",
       "ML fails silently: the code works perfectly while the answers get worse. You need data and model checks on top of normal uptime monitoring.",
       topic="why-ml", level=1),
    mcq("Which of these is an ML-specific thing to monitor that a normal web app wouldn't have?",
        ["How the distribution of input features shifts over time",
         "How the share of failed HTTP requests changes over time",
         "How much CPU and memory each server instance is using",
         "How many requests per second the service receives"], 0,
        "The other three apply to any web service.",
        "Error rate, CPU, memory and traffic are standard app metrics. ML adds two questions: are the inputs still like the training data, and are the predictions still sensible?",
        topic="why-ml", level=1),
    mcq("A useful way to organise ML monitoring is in layers. Which list is complete?",
        ["System -> data -> model -> business",
         "CPU -> memory -> disk -> network",
         "Training loss -> validation loss -> test loss",
         "Unit tests -> integration tests -> load tests"], 0,
        "Start at the server and move outwards to the reason the model exists.",
        "System is latency and errors, data is input quality and drift, model is predictions and accuracy, business is KPIs such as conversions. Each layer catches different failures: a crash, a broken input pipeline, a degraded model, or a model that is accurate but no longer moves the KPI. The other lists stay inside one layer or stop before production.",
        diagram="""
 business  : conversions, complaints
 model     : prediction mix, accuracy (late)
 data      : schema, nulls, drift
 system    : latency, errors, GPU""",
        topic="why-ml", level=2),
    mcq("You launch a churn model whose true labels (did the customer leave?) arrive 90 days later. What can you monitor in week 1?",
        ["Input drift, the prediction distribution and early proxy signals",
         "Accuracy on this week's customers, using 'has not left yet' as the label",
         "Accuracy on the training set, recomputed every day of the week",
         "Latency and error rate only, since the rest needs the true labels"], 0,
        "What do you have right now, without labels?",
        "Inputs and outputs are available immediately. Drift on inputs and shifts in predicted churn rate are early warnings; label-based metrics come later. Treating 'has not left yet' as the label marks every future churner as loyal.",
        topic="why-ml", level=3),
    mcq("You are designing monitoring for a new credit-risk model. Which plan is strongest?",
        ["Keep a training reference, log features and a prediction ID, check drift daily, join late labels, alert on a few thresholds",
         "Keep a training reference, log features and predictions without an ID, check drift daily, alert on every p-value below 0.05",
         "Log latency, errors and CPU for each request, recompute training accuracy daily, and page the team when it drops",
         "Log only the predictions, wait for the labels to arrive, then compute accuracy once a quarter and retrain if it is low"], 0,
        "Months later someone asks why one score was wrong. What must you have kept?",
        "Without a reference you can't measure drift; without logged features you can't debug skew; without a prediction ID you can't attach labels later; without restraint you drown in alerts. Log the model version too, so a change can be traced to a release.",
        topic="why-ml", level=4),

    # ------------------------------------------------------------------ system-metrics
    mcq("Which three are the basic 'golden signal' style metrics for any model API?",
        ["Latency, error rate and throughput",
         "Accuracy, recall and F1 score",
         "Training loss, epochs and batch size",
         "Feature count, model size and AUC"], 0,
        "What would you check on any web service, ML or not?",
        "These system metrics tell you whether the service is up and responsive. Model-quality metrics are a separate layer.",
        topic="system-metrics", level=1),
    out("""import numpy as np

rng = np.random.default_rng(0)
lat = rng.exponential(scale=100, size=10_000)   # ms, long right tail
p50, p95, p99 = np.percentile(lat, [50, 95, 99])
print(round(p50), round(p95), round(p99))""",
        ["68 301 456", "100 100 100", "50 95 99", "100 301 456"], 0,
        "Exponential latencies: most are fast, a few are very slow.",
        "The median is around 68 ms but p99 is about 6-7x higher. Users who hit the tail feel the p99, which is why SLOs are written on p95/p99.",
        topic="system-metrics", level=1),
    mcq("In SRE terms, what is the difference between an SLI and an SLO?",
        ["An SLI is the measured number; an SLO is the target set for it",
         "An SLO is the measured number; an SLI is the target set for it",
         "An SLI is a contract with refunds; an SLO is an internal wish",
         "An SLI is for a model's quality; an SLO is for server uptime"], 0,
        "Indicator vs objective.",
        "SLI = what you measure (say, the share of requests under 300 ms). SLO = the goal for it (say, 99% over 30 days). SLA = the external contract with penalties.",
        topic="system-metrics", level=2),
    out("""slo = 0.999
minutes_in_30_days = 30 * 24 * 60
budget = (1 - slo) * minutes_in_30_days
print(round(budget, 1))""",
        ["43.2", "4.3", "432.0", "1.4"], 0,
        "0.1% of 43,200 minutes.",
        "A 99.9% SLO allows about 43 minutes of bad time per 30 days. That's the error budget: spend it on risky deploys, or freeze when it's gone.",
        topic="system-metrics", level=2),
    mcq("A GPU-backed model server shows 98% 'GPU utilisation' in nvidia-smi, yet throughput is low. Why might that metric mislead?",
        ["It only shows that some kernel was running, not how much of the GPU it used",
         "It averages in the CPU's load, so a busy CPU makes the GPU look busy as well",
         "It reports how full the GPU's memory is, not whether any kernel is running",
         "It is measured against the power limit, so a hot GPU always reads close to 100%"], 0,
        "Busy doesn't mean efficient.",
        "The figure is the share of the sample window in which at least one kernel was running. A single small kernel running all the time can show about 100% while most compute units sit idle. Pair it with tokens/s or requests/s, batch size and memory use to judge real efficiency.",
        topic="system-metrics", level=3),
    mcq("Your SLO is 99.9% of requests succeed over 30 days. Which alert is best practice?",
        ["Alert when the error budget burns far too fast over both a long and a short window",
         "Alert on every failed request, so that no part of the budget is lost unseen",
         "Alert when the whole 30-day budget is used up, since only then is the SLO broken",
         "Alert when the error rate over any single minute rises above the allowed 0.1%"], 0,
        "Page on things that threaten the SLO.",
        "Burn-rate alerts measure how fast you are spending the budget, for example 14 times the allowed rate over the last hour and still so over the last 5 minutes. The two windows cut flapping. One failed request or one bad minute is noise, and waiting until the budget is gone is too late to act.",
        topic="system-metrics", level=3),
    mcq("Your team only has uptime and latency SLOs. The model's precision drops from 0.9 to 0.6 and nothing alerts. What should be added?",
        ["A quality SLO, such as weekly precision on labelled samples staying above 0.85",
         "A tighter latency SLO, since slow responses are what usually lower precision",
         "A higher uptime SLO, such as 99.99%, so that fewer predictions are lost",
         "An SLO on training loss, checked each time the model file is loaded"], 0,
        "What does the user actually care about?",
        "A fast, available, wrong model breaks the product. Quality can be an SLI too, measured on labelled or judged samples, with the caveat that it lags. Give it an owner and an alert like any other SLO; where labels are too slow, put a band on a proxy metric.",
        topic="system-metrics", level=4),

    tf("To get a fleet-wide p99 latency for the dashboard, it is fine to average the p99 values reported by each server.", False,
       "Would one slow server's tail be weighted correctly?",
       "Percentiles don't compose: the average of per-host p99s can be far from the true p99 over all requests. Export latency histograms (buckets) and compute the percentile over the merged histogram.",
       topic="system-metrics", level=3),
    fill("Fill in the blank: a dashboard that shows how many requests per second the model serves is showing ____ (one word).",
         "throughput",
         "A rate, not a duration.",
         "Throughput = requests (or tokens) completed per second; latency = how long each one takes.",
         topic="system-metrics", level=1),

    # ------------------------------------------------------------------ drift-types
    mcq("A spam model was trained on emails from 2022. In 2026, spammers use new tricks, so emails that look like the old 'normal' emails are now often spam. Which drift is this?",
        ["Concept drift: the same kind of email now has a different label",
         "Label shift: spam is more common, but each class looks the same",
         "Data drift: only the words and length of emails have changed",
         "Training-serving skew: the live features are computed differently"], 0,
        "Same-looking inputs, different correct answer.",
        "Concept drift means P(label | input) changed. The model's learned rule is now wrong even for inputs that look familiar.",
        topic="drift-types", level=1),
    mcq("Match the definitions. Data drift, concept drift and label (prior) shift are changes in, respectively:",
        ["P(x); P(y | x); P(y) while P(x | y) stays the same",
         "P(y); P(x); P(y | x) while P(y) stays the same",
         "P(y | x); P(x); P(x | y) while P(y) stays the same",
         "P(x); P(y); P(y | x) while P(x) stays the same"], 0,
        "x = inputs, y = target.",
        "Data (covariate) drift: input mix changes. Concept drift: the mapping changes. Label shift: the class balance changes, but each class still looks the same.",
        topic="drift-types", level=2),
    tf("If every input feature's distribution is exactly the same as in training, the model's accuracy cannot have dropped.", False,
       "Think of a fraudster who keeps the same transaction pattern but the meaning changes.",
       "Concept drift changes P(y | x) without touching P(x). Input-drift monitors stay green; only labels or proxies reveal the drop.",
       topic="drift-types", level=2),
    mcq("During a flu outbreak, the share of flu patients at a clinic rises from 5% to 30%, but flu patients' symptoms look the same as before. Which drift is this?",
        ["Label (prior) shift", "Concept drift", "Training-serving skew", "No drift"], 0,
        "The class balance changed; what each class looks like didn't.",
        "Label shift: P(y) changes, P(x | y) is stable. Calibrated probabilities and thresholds tuned for 5% prevalence become off.",
        topic="drift-types", level=2),
    mcq("A house-price model trained mostly on 2-3 bedroom homes starts seeing many more 3-bedroom homes (still within training range). Drift alerts fire. Accuracy is unchanged. Why?",
        ["The shift stayed inside a region the model already learned well",
         "The drift test must be broken, because real drift lowers accuracy",
         "Accuracy always follows drift, so the drop simply has not shown yet",
         "The model has overfitted to 3-bedroom homes, which hides the damage"], 0,
        "Did the inputs move outside what the model knows?",
        "Shifts towards well-covered regions are often harmless. Shifts into regions with little training data, or concept changes, are the dangerous ones. Confirm with performance or proxies before retraining. A drift alert is a warning, not proof of harm.",
        topic="drift-types", level=3),
    mcq("An e-commerce model's input monitors are all green, yet weekly conversion from recommendations fell 20% after a competitor launched free shipping. What is the best diagnosis?",
        ["Concept drift: the same inputs now lead to different behaviour",
         "Data drift: the product catalogue moved away from the training data",
         "Training-serving skew: live features are computed differently",
         "Label shift: the class mix moved, so only the threshold is off"], 0,
        "The inputs look the same as before. What else can change?",
        "External events change P(y | x). Business-outcome monitoring and A/B holdouts catch it; feature-drift tests alone never will. Data drift or skew would have turned an input monitor red. Label shift does not fit either: if the inputs look the same but the outcome rate fell, the link between the two has changed.",
        topic="drift-types", level=4),

    # ------------------------------------------------------------------ drift-detection
    mcq("To detect data drift, what do you compare?",
        ["A feature's recent live values with its values in a reference set",
         "Today's model weights with the weights from the day of launch",
         "The code running in production with the latest code in git",
         "The training loss of the model with its validation loss"], 0,
        "Drift = 'live looks different from what the model learned on'.",
        "Pick a reference window (training data or a known-good period) and compare each feature's live distribution to it with a statistic like PSI or KS.",
        topic="drift-detection", level=1),
    fill("Fill in the blank: PSI, a popular drift score, stands for Population ____ Index.",
         "Stability",
         "It asks: is the population still stable?",
         "Population Stability Index: compares the share of data in each bin between a reference and a live sample. 0 means identical.",
         topic="drift-detection", level=1),
    out("""import numpy as np

expected = np.array([0.25, 0.25, 0.25, 0.25])   # training share per bin
actual   = np.array([0.10, 0.20, 0.30, 0.40])   # live share per bin
psi = np.sum((actual - expected) * np.log(actual / expected))
print(round(psi, 3))""",
        ["0.228", "0.0", "0.6", "-0.228"], 0,
        "Each bin contributes (a - e) x ln(a / e), which is never negative.",
        "PSI = 0.228: in the 0.1-0.25 'moderate shift' band. Each term is >= 0 because (a - e) and ln(a / e) always have the same sign.",
        topic="drift-detection", level=2),
    fill("Fill in the blank: a common rule of thumb says PSI above ____ means a significant shift that needs investigation.",
         "0.25",
         "The bands are < 0.1, 0.1 to ?, above ?.",
         "Typical reading: < 0.1 stable, 0.1-0.25 moderate, > 0.25 significant. These are conventions from credit scoring, not laws.",
         topic="drift-detection", level=2),
    out("""from scipy.stats import ks_2samp
import numpy as np

rng = np.random.default_rng(0)
train = rng.normal(0.0, 1.0, 500)
live  = rng.normal(0.5, 1.0, 500)
res = ks_2samp(train, live)
print(round(res.statistic, 2), res.pvalue < 0.05)""",
        ["0.21 True", "0.21 False", "0.5 True", "0.02 False"], 0,
        "The live mean moved by half a standard deviation with 500 samples each.",
        "The KS statistic is the largest vertical gap between the two empirical CDFs (about 0.2 here), and with 500 points each that gap is clearly significant.",
        diagram="""
 CDF 1 |        ____----
       |    _--/  __----   <- gap = KS statistic
       |  _/   _-/
     0 |_/__--/____________ x
         train  live""",
        topic="drift-detection", level=2),
    out("""from scipy.stats import ks_2samp
import numpy as np

rng = np.random.default_rng(1)
train = rng.normal(0.00, 1.0, 1_000_000)
live  = rng.normal(0.01, 1.0, 1_000_000)
res = ks_2samp(train, live)
print(round(res.statistic, 3), res.pvalue < 0.05)""",
        ["0.005 True", "0.005 False", "0.5 True", "0.0 False"], 0,
        "A shift of 0.01 standard deviations, but a million rows each.",
        "The statistic is tiny (about 0.005) yet p < 0.05: with huge samples every negligible difference is 'significant'. Alert on effect size (KS statistic, PSI), not on p-values alone.",
        topic="drift-detection", level=3),
    out("""import numpy as np

expected = np.array([0.5, 0.3, 0.2, 0.0])   # bin never seen in training
actual   = np.array([0.4, 0.3, 0.2, 0.1])
with np.errstate(divide="ignore"):
    psi = np.sum((actual - expected) * np.log(actual / expected))
print(psi)
eps = 1e-4
e, a = np.clip(expected, eps, None), np.clip(actual, eps, None)
print(round(np.sum((a - e) * np.log(a / e)), 2))""",
        ["inf\n0.71", "0.0\n0.71", "nan\n0.0", "inf\ninf"], 0,
        "ln(0.1 / 0) is infinite.",
        "One empty reference bin makes PSI infinite. Clipping to a small epsilon gives a finite (but epsilon-dependent) value; better binning (quantile bins on training data, an 'other' bin) avoids the problem.",
        topic="drift-detection", level=3),
    out("""from scipy.stats import entropy
import numpy as np

p = np.array([0.9, 0.1])
q = np.array([0.5, 0.5])
print(round(entropy(p, q), 3), round(entropy(q, p), 3))""",
        ["0.368 0.511", "0.368 0.368", "0.511 0.511", "0.511 0.368"], 0,
        "scipy.stats.entropy(p, q) is KL(p || q).",
        "KL divergence is not symmetric: KL(p || q) = 0.368 but KL(q || p) = 0.511. Always state which direction you computed, or use a symmetric measure (PSI, JS).",
        topic="drift-detection", level=3),
    out("""from scipy.spatial.distance import jensenshannon
import numpy as np

p = np.array([1.0, 0.0])
q = np.array([0.0, 1.0])
d = jensenshannon(p, q, base=2)
print(round(d, 3), round(d ** 2, 3))""",
        ["1.0 1.0", "0.5 0.25", "inf inf", "0.693 0.48"], 0,
        "Completely non-overlapping distributions hit the maximum.",
        "With base 2, both the JS distance and divergence top out at 1. For partial overlap they differ: scipy returns the distance, which is the square root of the divergence.",
        topic="drift-detection", level=3),
    out("""from scipy.spatial.distance import jensenshannon
import numpy as np

p = np.array([0.5, 0.5])
q = np.array([0.9, 0.1])
d = jensenshannon(p, q, base=2)
print(round(d, 3), round(d ** 2, 3))""",
        ["0.383 0.147", "0.147 0.383", "0.383 0.383", "0.147 0.022"], 0,
        "scipy returns the square root of the JS divergence.",
        "jensenshannon gives the JS distance (0.383); the divergence is its square (0.147). Mixing the two up changes your alert thresholds a lot.",
        topic="drift-detection", level=4),
    out("""from scipy.stats import chi2_contingency
import numpy as np

#                 mobile  desktop  tablet
counts = np.array([[600,    350,     50],    # training
                   [750,    200,     50]])   # live
chi2, p, dof, _ = chi2_contingency(counts)
print(dof, p < 0.05)""",
        ["2 True", "2 False", "6 True", "1 True"], 0,
        "dof = (rows - 1) x (cols - 1).",
        "Device type is categorical, so use a chi-square test on counts (not KS, which needs ordered numbers). dof = 1 x 2 = 2, and the mobile/desktop swing is clearly significant.",
        topic="drift-detection", level=2),
    tf("A two-sample KS test is a good choice for detecting drift in a categorical feature like 'country'.", False,
       "KS works on cumulative distributions of ordered values.",
       "Categories have no natural order, so a CDF is meaningless. Use chi-square on counts, or PSI / JS over category shares.",
       topic="drift-detection", level=2),
    mcq("You check drift daily by comparing each day's live data to the training set. Every day since launch shows 'drift' on a seasonal feature. What is the better reference design?",
        ["A matching period, such as the same season last year",
         "The training set again, but with a much higher threshold",
         "The live data of the day before, so that the gap is small",
         "The held-out test set, as the model never saw those rows"], 0,
        "What's 'normal' changes with the calendar.",
        "Reference choice is a design decision: training data catches distance from what the model learned; a rolling or seasonal reference catches sudden changes. Many teams track both. A higher threshold would hide real drift too, and comparing with yesterday misses slow drift. A test set from the same period as the training data has the same seasonal gap.",
        topic="drift-detection", level=4),

    # ------------------------------------------------------------------ ground-truth
    mcq("Why can't a fraud team measure their model's real accuracy on today's transactions?",
        ["Whether a payment was fraud is often known only weeks later",
         "Fraud is so rare that accuracy cannot be defined for it",
         "Accuracy can be computed only while a model is being trained",
         "The model's score is a probability, so it has no right answer"], 0,
        "When does the bank learn the truth?",
        "Ground truth is delayed. Until labels arrive, teams watch inputs, predictions and proxy signals. For fraud the truth often comes through a chargeback, weeks after the payment.",
        topic="ground-truth", level=1),
    mcq("Which is a reasonable proxy metric for a search-ranking model while true relevance labels are unavailable?",
        ["How often users click a top result or retype the query",
         "How many documents the index holds for each query term",
         "How low the ranking loss was at the end of training",
         "How quickly the first page of results is returned"], 0,
        "Proxies are cheap signals that move with quality.",
        "Proxies correlate with quality but are not quality: clicks can be fooled by clickbait titles. Validate proxies against labels when you get them.",
        topic="ground-truth", level=2),
    out("""import numpy as np

last_week = np.array([0]*95 + [1]*5)        # 5% flagged as fraud
today     = np.array([0]*80 + [1]*20)       # 20% flagged
print(last_week.mean(), today.mean(), today.mean() / last_week.mean())""",
        ["0.05 0.2 4.0", "5 20 4", "0.05 0.2 0.25", "0.2 0.05 4.0"], 0,
        "The mean of 0/1 predictions is the positive rate.",
        "The model's flag rate jumped 4x with no labels needed. Either fraud really spiked or something upstream broke: prediction-distribution monitoring catches both early.",
        topic="ground-truth", level=2),
    out("""# per-class accuracy stays the same; only the class mix changes
acc_pos, acc_neg = 0.70, 0.95
for share_pos in (0.10, 0.50):
    overall = share_pos * acc_pos + (1 - share_pos) * acc_neg
    print(share_pos, round(overall, 3))""",
        ["0.1 0.925\n0.5 0.825", "0.1 0.825\n0.5 0.925", "0.1 0.95\n0.5 0.95", "0.1 0.7\n0.5 0.7"], 0,
        "Overall accuracy is a weighted average of per-class accuracy.",
        "The model hasn't changed, yet overall accuracy falls from 0.925 to 0.825 because positives (the harder class) became more common. That's label shift: report per-class metrics, not just overall accuracy.",
        topic="ground-truth", level=3),
    mcq("Labels for a loan model arrive 60 days later in a separate system. What must you log at prediction time so you can compute accuracy later?",
        ["A prediction ID, the model version, the features and the prediction",
         "The prediction and its date, since labels can be matched by day",
         "The model version alone, since predictions can be recomputed later",
         "Only the customer's name, since the label system has it as well"], 0,
        "How will a label from the other system find its row?",
        "Recomputing later uses today's features and model, not what was actually served. Log the decision and join the label to it.",
        topic="ground-truth", level=3),
    mcq("A fraud model blocks transactions it scores as risky. Labels only exist for transactions that went through. What's wrong with measuring precision/recall on those labels?",
        ["Blocked payments never get a label, so the sample is biased by the model itself",
         "Payments that went through are too few for precision and recall to be computed at all",
         "Nothing is wrong, because a label from a completed payment is always reliable",
         "Recall is biased, but precision is safe because it uses only the flagged payments"], 0,
        "Which outcomes can you never observe?",
        "The model decides which labels exist (selection bias), and its false positives are never seen: nobody learns that a blocked payment was fine. That hits precision directly, since the flagged payments are the ones with no label. A small random share that is let through or reviewed by hand gives an unbiased estimate, at a controlled cost.",
        topic="ground-truth", level=4),
    mcq("Without any labels, which approach can estimate a classifier's accuracy on new data, and what does it assume?",
        ["Average the model's confidence, assuming it is still calibrated",
         "Reuse the test accuracy, assuming the traffic volume is stable",
         "Average the PSI over the features, assuming they are independent",
         "Count the positive predictions, assuming the threshold is 0.5"], 0,
        "What does a score of 0.8 promise when a model is honest about its doubts?",
        "Confidence-based estimation works under covariate shift if calibration holds; under concept drift the model is confidently wrong and the estimate is too optimistic. PSI says how far the inputs moved, not how many answers are right.",
        topic="ground-truth", level=4),

    # ------------------------------------------------------------------ data-quality
    mcq("Which is a basic data-quality check to run on every batch of inputs before scoring?",
        ["Do columns, types, null rates and value ranges match what is expected?",
         "Is the model's accuracy on this batch above the agreed target?",
         "Is the batch at least as large as the one that was scored before it?",
         "Does every row differ from all of the rows used in training?"], 0,
        "Garbage in, garbage out.",
        "Schema, nulls and ranges catch most broken pipelines before they turn into silent bad predictions.",
        topic="data-quality", level=1),
    out("""import pandas as pd
import numpy as np

df = pd.DataFrame({"age": [25, 41, np.nan, 230, 37],
                   "income": [50, 80, 62, None, 71]})
print(df.isna().sum().tolist(), int(((df["age"] < 0) | (df["age"] > 120)).sum()))""",
        ["[1, 1] 1", "[1, 1] 0", "[2, 0] 1", "[0, 0] 1"], 0,
        "None in a float column also becomes NaN; NaN comparisons are False.",
        "Each column has one missing value, and one age (230) is out of range. NaN is not counted as out of range because NaN > 120 is False, so null checks and range checks are both needed.",
        topic="data-quality", level=1),
    out("""import pandas as pd

expected = {"user_id": "int64", "amount": "float64", "country": "object"}
batch = pd.DataFrame({"user_id": [1, 2], "amount": ["10.5", "7"], "country": ["IN", "US"]})
problems = [c for c, t in expected.items() if str(batch[c].dtype) != t]
print(problems)""",
        ["['amount']", "[]", "['amount', 'country']", "['user_id', 'amount']"], 0,
        "Strings in a column are stored with dtype object.",
        "amount arrived as strings (object), not float64. A schema check catches this before the model receives text where it expects numbers.",
        topic="data-quality", level=2),
    mcq("What is the core idea of a tool like Great Expectations (or pandera) in an ML pipeline?",
        ["Declare rules about the data and stop the pipeline when it breaks them",
         "Learn the usual shape of the data and repair the values that look wrong",
         "Store each version of the data so that an old one can be brought back",
         "Track each training run so that its data and its metrics can be compared"], 0,
        "Unit tests, but for data.",
        "Expectations are assertions on data (not null, in range, unique, allowed values), run in CI or before training or scoring. A failing check stops bad data from silently reaching the model. Such a tool reports bad values; it does not repair them.",
        analogy="Like contract tests on an API payload, but for every batch of data.",
        topic="data-quality", level=2),
    mcq("How do you detect training-serving skew in practice?",
        ["Compare the logged live features with offline ones for the same entities",
         "Compare this week's live features with the live features of last week",
         "Compare the model's training loss with its loss on a validation set",
         "Compare the live accuracy with the accuracy of the previous version"], 0,
        "You need both versions of the same feature row.",
        "Skew means the same entity got different feature values online vs offline. Logging served features and recomputing offline for the same keys and times makes mismatches visible. Comparing two weeks of live data finds drift, not skew.",
        topic="data-quality", level=3),
    out("""import numpy as np

train_amount = np.array([12.0, 30.5, 8.2, 45.0])         # in dollars
served_amount = np.array([1200.0, 3050.0, 820.0, 4500.0])  # upstream switched to cents
ratio = np.median(served_amount) / np.median(train_amount)
print(round(ratio), ratio > 10)""",
        ["100 True", "1 False", "10 False", "100 False"], 0,
        "Medians of the same values in different units.",
        "A 100x jump in the median screams unit change (dollars -> cents). The schema still passes (float), nulls are fine; only a distribution check catches it.",
        topic="data-quality", level=3),
    mcq("An upstream team changes a missing-value default for 'last_login_days' from NULL to 0. No schema check fails. What happens and what would catch it?",
        ["'Missing' now reads as 'logged in today'; a check on the distribution catches it",
         "'Missing' and 0 mean the same to a model, so nothing changes and no check is needed",
         "The model raises an error on the first 0 it sees, so the error rate catches it",
         "The rows with a 0 are dropped as outliers before scoring, so a row count catches it"], 0,
        "A valid-looking value with a different meaning.",
        "Silent semantic changes pass type checks. Monitor value distributions and null rates, and treat data contracts with upstream teams like API contracts. Here the signs are a sudden spike at 0 and a null rate that falls to 0%.",
        topic="data-quality", level=4),

    # ------------------------------------------------------------------ feedback-loops
    mcq("A video app's recommender only shows cooking videos to a user, the user only clicks cooking videos (because that's all they see), and the model learns 'this user only likes cooking'. What is this?",
        ["A feedback loop",
         "Label shift",
         "Training-serving skew",
         "A cold start"], 0,
        "Where did the training data come from?",
        "In a feedback loop the model's own outputs shape the data it learns from next. Over time recommendations narrow, and the data can no longer show what the user would have liked. A cold start is the opposite problem: no data on a user yet.",
        topic="feedback-loops", level=1),
    tf("Feedback loops can make a model look better and better on its own logged data while real-world quality gets worse.", True,
       "The model chooses what gets observed.",
       "If the model only sees outcomes for actions it chose, its logged metrics confirm its own choices. Unbiased evaluation needs data it didn't select.",
       topic="feedback-loops", level=2),
    mcq("What is a standard way to keep a recommender's feedback loop in check?",
        ["Give a small share of traffic random or diverse items",
         "Retrain more often on the clicks that were logged",
         "Show each user only the item with the highest score",
         "Train a larger model on the same set of logged clicks"], 0,
        "You need some data that isn't biased by the model.",
        "Exploration (e.g. epsilon-greedy, bandits) and randomised holdouts give unbiased signal for training and evaluation, at a small short-term cost. Retraining more often, or with a bigger model, on the same clicks only turns the loop faster.",
        topic="feedback-loops", level=3),
    out("""import numpy as np

rng = np.random.default_rng(0)
true_like = np.array([0.30, 0.25, 0.20])   # real chance a user clicks each item
shown = np.zeros(3); clicks = np.zeros(3)
for _ in range(3000):
    item = 0                                  # always show the current 'best' item
    shown[item] += 1
    clicks[item] += rng.random() < true_like[item]
print(shown.astype(int).tolist(), int(clicks[1]))""",
        ["[3000, 0, 0] 0", "[1000, 1000, 1000] 250", "[3000, 0, 0] 750", "[0, 3000, 0] 0"], 0,
        "Which items ever get a chance to be clicked?",
        "Items 1 and 2 are never shown, so they have zero clicks and the logs 'prove' item 0 is best. Without exploration the model can never learn whether its other options are good.",
        topic="feedback-loops", level=3),
    mcq("You want to evaluate a new ranking policy offline using logs from the old policy. Why do teams log the old policy's probability of showing each item (propensity)?",
        ["To reweight the logged outcomes and correct for what the old policy chose to show",
         "To drop the items the old policy rarely showed, since their outcomes are too noisy",
         "To check that the new policy gives every item the same probability as the old one",
         "To train the new policy to copy the old one before it is allowed to change anything"], 0,
        "Think of a survey that reached some groups far more often than others.",
        "Inverse propensity scoring divides each outcome by how likely the old policy was to show the item, which removes the old policy's selection bias. It only works if the old policy gave every relevant item a non-zero probability (exploration again). Dropping the rarely shown items would make the bias worse.",
        topic="feedback-loops", level=4),

    # ------------------------------------------------------------------ retraining
    mcq("Why do production models usually need retraining?",
        ["The world changes, so what it learned goes stale",
         "Its weights slowly lose precision as it is used",
         "Serving many requests makes a model overfit them",
         "Each new library version changes what it learned"], 0,
        "What happened since the training data was collected?",
        "Models encode a snapshot of the past. As the present drifts away from it, performance decays and fresh data is needed. The weights themselves do not wear out: the same input gives the same output as on day one.",
        topic="retraining", level=1),
    mcq("What are the two common ways to decide WHEN to retrain?",
        ["On a fixed schedule, or when monitoring crosses a threshold",
         "After every request, or after every hundredth request",
         "When the server restarts, or when the code is refactored",
         "When the training loss rises, or when the GPU is idle"], 0,
        "How do you decide when to service a car?",
        "Schedules are simple and predictable; triggers react to real change but need trustworthy monitors. Many teams do both: a scheduled baseline plus triggers.",
        topic="retraining", level=2),
    mcq("A continuous-training pipeline retrains weekly. What must happen between 'new model trained' and 'new model serves 100% of traffic'?",
        ["It must beat the current model on recent held-out data, then roll out in steps",
         "It must reach a lower training loss than the current model, then replace it at once",
         "It must finish training without errors, since newer data makes a better model",
         "It must agree with the current model on every row, so that no user sees a change"], 0,
        "Treat a retrain like a deploy.",
        "Champion/challenger gating stops a bad training run (broken data, a bug) from replacing a good model. A shadow or canary stage then limits the damage if the offline check missed something. Keep the champion available for rollback. A model that agrees on every row would bring no improvement at all.",
        diagram="""
 new data -> train -> eval vs champion --pass--> canary -> 100%
                            |
                          fail -> keep champion, alert""",
        topic="retraining", level=3),
    tf("If a drift alert fires, the right automatic response is always to retrain immediately on the latest data and deploy.", False,
       "What if the 'drift' is a broken upstream pipeline?",
       "Drift can be a data bug (unit change, nulls) rather than a real-world change. Retraining on broken data bakes the bug into the model. Investigate or gate, then retrain.",
       topic="retraining", level=3),
    mcq("A fraud model retrains weekly on 'last 4 weeks of labelled data', but chargeback labels take 8 weeks to settle. What subtle problem results?",
        ["Recent fraud not yet charged back is labelled as legitimate",
         "Four weeks of data is always too little to train a fraud model",
         "The model overfits to old fraud and never sees recent payments",
         "Each payment is counted twice, once before and once after it settles"], 0,
        "What label does a not-yet-reported fraud have today?",
        "Label lag makes the newest data look cleaner than it is. Train only on matured labels (older than the settlement window) or model label maturity explicitly. Each retrain therefore learns that the newest fraud patterns are safe.",
        topic="retraining", level=4),
    mcq("Which retraining risk comes from feedback loops specifically?",
        ["The new model learns only from cases the old one let through",
         "The new model forgets rare classes because it is trained too often",
         "The new model is tested on rows that were also used to train it",
         "The new model gets features computed by a different code path"], 0,
        "Who decided what data you collected?",
        "Without exploration or reject-inference, each retrain narrows the model further. The fix is unbiased data slices, not more frequent retraining. The other three are real risks too, but they are forgetting, leakage and skew: none of them comes from the model shaping its own data.",
        topic="retraining", level=4),

    # ------------------------------------------------------------------ online-eval
    mcq("What is an A/B test for a model?",
        ["Random groups of users get different models, and a metric is compared",
         "The same users get both models in turn, and they vote for the better one",
         "Two models score one stored test set, and the higher accuracy wins",
         "The new model goes to all users, and sales are compared with last month"], 0,
        "How would you test a new medicine fairly?",
        "Randomisation makes the groups comparable, so a difference in the metric can be attributed to the model. Comparing with last month mixes the model's effect with everything else that changed.",
        topic="online-eval", level=1),
    mcq("A new model has better offline AUC but loses the A/B test on revenue. What is the most likely explanation?",
        ["Offline data misses part of how real users respond to a model",
         "An A/B test is noisy, so the offline result is the one to trust",
         "AUC and revenue measure the same thing, so one was computed wrongly",
         "A higher AUC always lowers revenue, because it favours cheap items"], 0,
        "Offline is a proxy for online.",
        "Offline evaluation can miss skew, feedback effects, latency and misalignment between the training objective and the business metric. The online test is the one that measures real impact.",
        topic="online-eval", level=2),
    mcq("In an A/B test of a new recommender, which is a 'guardrail metric'?",
        ["Page latency, which must not get worse even if sales improve",
         "Sales per user, which the new recommender is meant to raise",
         "Offline AUC, which decides whether the test is run at all",
         "Users per group, which decides how long the test has to run"], 0,
        "Guardrails stop you shipping a win that breaks something else.",
        "You optimise one primary metric but block launches that hurt guardrails (latency, errors, complaints, retention).",
        topic="online-eval", level=2),
    mcq("Why should an A/B test of a chatbot model randomise by user rather than by request?",
        ["Otherwise one user meets both models, which blurs the effect",
         "Otherwise the two groups can never end up the same size",
         "Otherwise the test needs twice as many servers to run",
         "Otherwise each request has to be scored by both models"], 0,
        "A conversation has many requests.",
        "The randomisation unit should match the unit of analysis and avoid carry-over. Sticky user assignment (stable hash) keeps each user in one arm.",
        topic="online-eval", level=3),
    out("""from scipy.stats import chisquare

observed = [5_210, 4_790]            # users in A and B; planned 50/50
res = chisquare(observed, f_exp=[5_000, 5_000])
print(round(res.statistic, 2), res.pvalue < 0.001)""",
        ["17.64 True", "17.64 False", "0.42 False", "420.0 True"], 0,
        "Chi-square = sum((obs - exp)^2 / exp).",
        "(210^2 + 210^2) / 5000 = 17.64, p far below 0.001: a sample ratio mismatch. The split itself is broken (bucketing bug, bots, crashes in one arm), so the test's results can't be trusted.",
        topic="online-eval", level=3),
    out("""import numpy as np

rng = np.random.default_rng(0)
false_wins = 0
for _ in range(2000):                      # A and B are IDENTICAL
    a = rng.normal(0, 1, 1000); b = rng.normal(0, 1, 1000)
    for n in range(100, 1001, 100):        # peek after every 100 users
        diff = b[:n].mean() - a[:n].mean()
        if abs(diff) / np.sqrt(2 / n) > 1.96:
            false_wins += 1
            break
print(round(false_wins / 2000, 2) > 0.05)""",
        ["True", "False", "ValueError", "None"], 0,
        "Each peek is another chance to see a fluke.",
        "With 10 peeks the false-positive rate is about 0.2, far above the nominal 0.05. Fix the sample size up front, or use sequential testing methods designed for peeking.",
        topic="online-eval", level=4),
    mcq("A new recommender's A/B lift is +8% in week 1, +3% in week 2 and +0.5% in week 4. What is the most likely effect, and the lesson?",
        ["Novelty effect: run long enough for the first excitement to fade",
         "Sample ratio mismatch: restart the test with a fresh 50/50 split",
         "Data drift: retrain the new model each week to keep its first lift",
         "Low power: average the four weeks and report that as the true lift"], 0,
        "New things get clicked because they're new.",
        "Novelty (or its opposite, change aversion) distorts short tests. Look at effect over time and by cohort (new vs returning users).",
        topic="online-eval", level=4),

    # ------------------------------------------------------------------ llm-monitoring
    mcq("Which set of signals is most useful to log for every request of an LLM chatbot?",
        ["A trace of each step, with latency, tokens and model version",
         "The HTTP status and the total time taken by each request",
         "The final answer text and the time at which it was sent",
         "The GPU temperature and the memory used by each request"], 0,
        "You need to debug a bad answer AND explain the bill.",
        "Traces show where time and tokens went; feedback and sampled reviews show quality. Status codes alone miss wrong answers. Add cost and any user feedback to the same record.",
        topic="llm-monitoring", level=1),
    tf("A thumbs-up / thumbs-down button gives an LLM app a cheap, if noisy and biased, quality signal.", True,
       "Who bothers to click, and when?",
       "Feedback is valuable but skewed (unhappy users click more, most don't click). Use it as one signal alongside sampled evaluations.",
       topic="llm-monitoring", level=1),
    out("""import pandas as pd

logs = pd.DataFrame({
    "feature": ["chat", "chat", "summarise", "summarise", "chat"],
    "in_tok":  [800, 1200, 6000, 5000, 1000],
    "out_tok": [200, 300, 400, 300, 100],
})
logs["cost"] = logs.in_tok * 3e-6 + logs.out_tok * 15e-6
print(logs.groupby("feature")["cost"].sum().round(4).to_dict())""",
        ["{'chat': 0.018, 'summarise': 0.0435}", "{'chat': 0.0435, 'summarise': 0.018}",
         "{'chat': 0.009, 'summarise': 0.033}", "{'chat': 3000, 'summarise': 11700}"], 0,
        "Price: $3 per million input tokens, $15 per million output tokens.",
        "chat: 3000 input x $3/M + 600 output x $15/M = $0.018. summarise: 11000 x $3/M + 700 x $15/M = $0.0435. Two summaries cost more than twice the three chats: per-feature cost dashboards show where to optimise.",
        topic="llm-monitoring", level=2),
    mcq("For a streaming chat endpoint, which latency metric best matches 'how long until the user sees something'?",
        ["Time to first token",
         "Total response time",
         "Tokens per second",
         "Model loading time"], 0,
        "Streaming changes what 'slow' feels like.",
        "Time to first token (TTFT) is the perceived wait before text appears. Track it and tokens/s or total time (throughput) separately: they have different causes (prompt length vs generation).",
        topic="llm-monitoring", level=2),
    mcq("You can't afford human review of every RAG answer. What is a common way to monitor groundedness (answers supported by the retrieved documents)?",
        ["Have a judge model check a sample of answers against their retrieved context",
         "Have the same model rate its own confidence in every answer from 1 to 10",
         "Track how many documents were retrieved, as more context means fewer errors",
         "Track the average answer length, as grounded answers are longer and more detailed"], 0,
        "What can read thousands of answers when people can't?",
        "LLM-as-judge on a sample gives a trend line for hallucination rate. Calibrate the judge against human labels periodically. A model's own confidence is weak evidence: it can be sure of something the documents never said.",
        topic="llm-monitoring", level=3),
    mcq("Why keep a fixed evaluation set (questions + expected behaviour) and run it in CI on every prompt or model change?",
        ["A change that fixes one case can silently break others",
         "Each run teaches the model the behaviour that is expected",
         "It makes production monitoring unnecessary after a deploy",
         "It lowers the token cost of each request in production"], 0,
        "Prompts are code.",
        "Evals are the test suite of LLM apps. They complement, not replace, production monitoring, which sees real-world inputs the eval set lacks.",
        analogy="Evals = the test suite; a prompt change without evals is a deploy without tests.",
        topic="llm-monitoring", level=3),
    mcq("The provider silently updates the model behind the alias `model-latest`. What monitoring practice helps most?",
        ["Pin a dated version, log it per request, and rerun the evals on any change",
         "Keep the alias, and compare the monthly bill to notice when the model changes",
         "Keep the alias, and set the temperature to 0 so the answers cannot change",
         "Pin the prompt's version, since the same prompt gives the same behaviour"], 0,
        "A dependency upgrade you didn't ship.",
        "Behaviour changes from upstream model updates are a real source of drift in LLM apps. Version pinning plus per-version metrics make them visible. Shifts in answer length, refusal rate and judge scores are the usual signs. Temperature 0 makes one model steadier; it does not make two models agree.",
        topic="llm-monitoring", level=4),
    mcq("How should you monitor for prompt-injection attempts in a production LLM app?",
        ["Flag suspicious text, and alert on unusual tool calls",
         "Block a list of known attack phrases, and log nothing else",
         "Tell the model in the system prompt to report any attack",
         "Watch the token count, since an attack needs a long prompt"], 0,
        "What would a successful attack make the app do?",
        "Injection shows up in inputs (patterns, classifiers) and in behaviour (unusual tool calls, data exfiltration attempts). Alerts on behaviour are often more reliable than on text. Detection is imperfect, so it adds to least-privilege design and does not replace it.",
        topic="llm-monitoring", level=4),
    mcq("Your LLM-as-judge groundedness score jumped from 0.82 to 0.91 overnight with no change to your app. What should you suspect first?",
        ["The judge changed, so the ruler moved and not the app",
         "The app improved, because models get better with use",
         "Users asked easier questions, so no check is needed",
         "The documents grew, so each answer had more support"], 0,
        "Who watches the watcher?",
        "A judge is a model too and can drift. Version it, keep a fixed human-labelled calibration set, and treat judge changes like metric definition changes. Easier questions or new documents are possible, but check the judge first: a jump overnight fits a new judge version better than a slow change in traffic.",
        topic="llm-monitoring", level=4),

    # ------------------------------------------------------------------ alerting
    mcq("Why is getting 200 alerts a day a problem, even if some are real?",
        ["People start to ignore them, so real incidents are missed",
         "Each alert slows the model down, so its latency goes up",
         "Each alert is added to the training data and biases the model",
         "The real alerts are deleted when the daily limit is reached"], 0,
        "Think of the boy who cried wolf.",
        "This is alert fatigue. Every alert should be actionable, because noisy ones train the team to ignore the pager.",
        topic="alerting", level=1),
    out("""import numpy as np

error_rate = np.array([1, 1, 2, 1, 9, 1, 1, 8, 9, 10])   # % per minute
window = 3
moving = np.convolve(error_rate, np.ones(window) / window, mode="valid")
alerts = np.where(moving > 5)[0] + window - 1
print(alerts.tolist())""",
        ["[8, 9]", "[4, 7, 8, 9]", "[4, 8, 9]", "[]"], 0,
        "A 3-minute average smooths out a single spike.",
        "The lone spike at minute 4 averages to 4.0 and doesn't alert; the sustained rise at minutes 7-9 does (averages 6.0 and 9.0). Smoothing trades a little delay for far fewer false alarms.",
        topic="alerting", level=2),
    out("""p_false_alarm = 0.05      # per feature per day, when nothing has drifted
features = 100
print(round(features * p_false_alarm, 1), round(1 - (1 - p_false_alarm) ** features, 3))""",
        ["5.0 0.994", "0.05 0.05", "5.0 0.5", "100 1.0"], 0,
        "Each test independently has a 5% chance of a fluke.",
        "Expect ~5 false drift alerts every day and a 99.4% chance of at least one, with zero real drift. Use effect-size thresholds, corrections (Bonferroni), or alert only on important features.",
        topic="alerting", level=3),
    mcq("Which alert is the most actionable?",
        ["PSI above 0.25 on a top feature for two days, with a runbook",
         "KS p-value below 0.05 on any of the 300 features, with a runbook",
         "CPU above 40% on any server for one minute, sent to the whole team",
         "One user gave a thumbs down, sent to the engineer who is on call"], 0,
        "If it wakes you at 3 a.m., is it worth it, and do you know what to do?",
        "Good alerts are tied to impact, use effect sizes, require persistence, and say what to do next. The others fire constantly or on noise.",
        topic="alerting", level=3),
    tf("Replacing user emails with their SHA-256 hash in logs makes the logs fully anonymous.", False,
       "Could someone hash a list of known emails and compare?",
       "Hashes of guessable values (emails, phone numbers) can be reversed by hashing candidates and matching. That's pseudonymisation at best; use keyed hashing, tokenisation, or don't log them, with access control and retention limits.",
       topic="alerting", level=4),
    out("""import re

log = "user rahul.k@example.com asked to call +91 98765 43210 about order 5512"
log = re.sub(r"[\\w.]+@[\\w.]+", "<EMAIL>", log)
log = re.sub(r"\\+?\\d[\\d ]{8,}\\d", "<PHONE>", log)
print(log)""",
        ["user <EMAIL> asked to call <PHONE> about order 5512",
         "user <EMAIL> asked to call +91 98765 43210 about order 5512",
         "user <EMAIL> asked to call <PHONE> about order <PHONE>",
         "user rahul.k@example.com asked to call <PHONE> about order 5512"], 0,
        "The phone pattern needs at least 10 characters of digits/spaces.",
        "Both PII values are masked before the line is stored; the short order number survives. Redact at write time: logs get copied to many systems and are hard to clean later.",
        topic="alerting", level=4),

    # ---------------- round 2 additions ----------------
    tf("A deployed model can get worse even though nobody changed its code, its weights or its server.",
        True,
        "The model stays the same; what else can change?",
        "The world the model sees keeps changing: new users, new products, new fraud tactics, an upstream team editing a feature. A frozen model on moving data slowly decays. That is the core reason ML needs monitoring beyond 'is the service up?'.",
        analogy="Like a street map printed in 2020: the paper hasn't changed, but the city has.",
        topic="why-ml", level=1),
    mcq("Which of these is a 'silent failure' of an ML service?",
        ["A feature is always zero after a rename, yet the API returns 200",
         "The server runs out of memory, and the API returns a 500 error",
         "The container fails its health check, and is restarted at once",
         "The requests wait too long in a queue, and time out after 30 s"], 0,
        "Which one would no ordinary uptime alert catch?",
        "Crashes, 500s and timeouts trip normal alerts. A broken feature still produces numbers, so the service looks healthy while predictions are wrong. Catching it needs data checks (null/zero rates, ranges) and prediction-distribution monitors.",
        topic="why-ml", level=1),
    fill("Fill in the blank: a model that keeps returning HTTP 200 with wrong answers is said to fail ____ (one word).",
        "silently",
        "No error, no crash, no log line.",
        "Silent failure is the defining problem of ML monitoring: nothing throws, so you need probes for correctness (data checks, prediction drift, labels, proxies), not just for availability.",
        topic="why-ml", level=2),
    tf("Data drift means the distribution of the model's inputs has changed compared with the data it was trained on.",
        True,
        "Drift of what, exactly?",
        "Data drift (covariate shift) = P(x) changes: new age groups, new devices, a new country. It is the easiest drift to see because inputs are available right away, with no labels needed. Whether it hurts accuracy is a separate question.",
        topic="drift-types", level=1),
    fill("Fill in the blank: when the same input now deserves a different answer, so P(y | x) has changed, it is called ____ drift.",
        "concept",
        "The meaning of the pattern changed, not the pattern.",
        "Concept drift: fraudsters change tactics, so a transaction that looked safe last year is now fraud. Input monitors cannot see it, because the inputs look the same; you need labels or proxies.",
        topic="drift-types", level=2),
    fill("Fill in the blank: KS, the two-sample drift test for numeric features, stands for Kolmogorov-____.",
        "Smirnov",
        "Two Russian mathematicians.",
        "The Kolmogorov-Smirnov test compares two samples by the largest gap between their cumulative distribution curves. In SciPy it is scipy.stats.ks_2samp. It is for continuous numbers; use chi-square for categories.",
        topic="drift-detection", level=1),
    fill("Fill in the blank: the real outcome you compare predictions against (did the customer actually churn?) is called the ground ____.",
        "truth",
        "Two words, the second one means 'what really happened'.",
        "Ground truth = the true labels. In production it often arrives late (chargebacks, loan defaults) or only for some cases, which is why monitoring leans on proxies and prediction distributions in the meantime.",
        topic="ground-truth", level=1),
    out("""import numpy as np

yesterday = np.array([0.1, 0.2, 0.15, 0.1, 0.2])   # predicted churn probabilities
today     = np.array([0.6, 0.7, 0.65, 0.5, 0.8])
print(round(float(yesterday.mean()), 2), round(float(today.mean()), 2))""",
        ["0.15 0.65", "0.15 0.15", "0.75 0.65", "0.65 0.15"], 0,
        "Average each day's predictions.",
        "The average predicted churn jumped from 0.15 to 0.65 overnight. You need no labels to see that: something changed (inputs, a pipeline bug, a new model). Monitoring the prediction distribution is the cheapest early warning you have.",
        topic="ground-truth", level=1),
    tf("Monitoring the distribution of a model's predictions requires waiting until the true labels arrive.",
        False,
        "Predictions exist the moment you make them.",
        "Prediction distributions (mean score, % positive, class mix) are available instantly. A sudden shift is a strong hint that inputs or the pipeline changed. Labels are needed to measure accuracy, not to notice that the model's behaviour moved.",
        topic="ground-truth", level=2),
    fill("Fill in the blank: an alert that fires when nothing is wrong is a false positive; staying silent during a real incident is a false ____.",
        "negative",
        "The opposite kind of mistake.",
        "Alert design trades the two: tight thresholds give false positives (fatigue, ignored pages), loose ones give false negatives (missed incidents). Same confusion-matrix thinking you use for the model itself, applied to the monitor.",
        topic="alerting", level=1),
    mcq("Which statement about the 'reference' (baseline) dataset in drift monitoring is right?",
        ["It is what live data is compared with, so choosing it defines 'drift'",
         "It is the latest hour of live data, so that it is always up to date",
         "It is the test set used for the accuracy report, and nothing else will do",
         "It is needed for text and images, while numbers have fixed ranges"], 0,
        "Drift is always 'different from WHAT?'.",
        "Against the training set you ask 'is this still the world the model learned?'. Against last month's traffic you ask 'did something change recently?'. Teams often keep both: a fixed training reference to catch slow drift and a rolling one to catch sudden breaks. The usual choices are the training set or a recent period known to be healthy.",
        topic="windows", level=2),
    fill("Fill in the blank: the fixed dataset you compare live data against in a drift check is called the ____ dataset (also 'baseline').",
        "reference",
        "Tools like Evidently call it 'reference_data'.",
        "Reference vs current is the standard framing: drift tools take a reference dataset and a current window and compare them feature by feature. Version the reference like code, so a drift score is reproducible.",
        topic="windows", level=2),
    tf("Alerting on every metric that moves is the safest monitoring setup, because it guarantees nothing is missed.",
        False,
        "What do people do with a pager that rings 200 times a day?",
        "Too many alerts train people to ignore them, so real incidents get missed: alert fatigue. Page only on a few actionable, user-impacting signals; put the rest on dashboards or in daily reports.",
        topic="alerting", level=2),
    out("""import pandas as pd

train_devices = {"android", "ios", "web"}
live = pd.Series(["ios", "android", "web", "smart_tv", "ios", "smart_tv", "car", "web"])
unseen = ~live.isin(train_devices)
print(unseen.sum(), round(unseen.mean(), 2))""",
        ["3 0.38", "2 0.25", "5 0.62", "3 0.03"], 0,
        "isin checks membership; ~ flips it.",
        "smart_tv twice and car once are new categories: 3 of 8 rows, 0.38 (37.5% rounded). A one-hot encoder fitted on training data maps unseen categories to all-zeros (or errors), so a rising 'unseen category' rate is a data-quality alarm, not something drift tests on known categories will show.",
        topic="data-quality", level=2),
    fill("Fill in the blank: in Great Expectations a single rule about data, like 'column age is between 0 and 120', is called an ____.",
        "expectation",
        "The tool is named after it.",
        "Expectations are unit tests for data: run them as a pipeline gate before training or scoring, and fail the batch (or quarantine it) when they break, the same way a failing test blocks a deploy.",
        topic="data-quality", level=2),
    fill("Fill in the blank: when an A/B test planned 50/50 actually gets 52/48 users, far beyond chance, it is called a sample ratio ____.",
        "mismatch",
        "Abbreviated SRM.",
        "A sample ratio mismatch means assignment or logging is broken (bots filtered on one side, a redirect that drops users). Results from an SRM test cannot be trusted, so check the split with a chi-square test before reading any metric.",
        topic="online-eval", level=2),
    tf("Monitoring average output tokens per request can catch a prompt change that quietly makes answers longer and more expensive.",
        True,
        "Output tokens are the pricier ones.",
        "A prompt edit like 'explain your reasoning' can double output length, so cost and latency jump while answers still look fine. Track tokens in and out per feature and per prompt version, and alert on a step change.",
        topic="llm-monitoring", level=2),
    out("""requests_per_day = 20_000
avg_in, avg_out = 1_500, 400          # tokens
price_in, price_out = 0.40, 1.60      # USD per 1M tokens
daily = requests_per_day * (avg_in * price_in + avg_out * price_out) / 1e6
print(round(daily, 2), round(daily * 30))""",
        ["24.8 744", "12.0 360", "24.8 248", "2480.0 74400"], 0,
        "Per request: 1,500 x 0.40 + 400 x 1.60 micro-dollars.",
        "Per request (1500 x 0.40 + 400 x 1.60) / 1e6 = $0.00124; x 20,000 = $24.80/day, about $744/month. Output is 21% of the tokens but more than half the cost. A cost dashboard per feature turns 'the bill doubled' into 'summarise started sending 3x more context on Tuesday'.",
        topic="llm-monitoring", level=2),
    mcq("Why should an LLM app record token counts for every request, not only total monthly spend?",
        ["It shows which feature, prompt or user drives the cost",
         "It shows how good each answer was, as longer is better",
         "It lets the provider give a refund for each bad answer",
         "It lowers the price, since logged tokens are cached"], 0,
        "A monthly invoice says 'how much', not 'why'.",
        "Per-request tokens (in and out), tagged with feature, prompt version and model, let you slice cost like any other metric, spot a single agent stuck in a loop, and set per-request caps. It is like per-endpoint latency metrics versus one server-wide average. Long outputs also take longer to generate, so the same record helps to explain slow requests.",
        topic="llm-monitoring", level=1),
    out("""import numpy as np

rng = np.random.default_rng(0)
ref = rng.normal(0, 1, 10_000)
live = rng.normal(0.5, 1, 10_000)
edges = np.quantile(ref, np.linspace(0, 1, 11))   # 10 equal-count bins
edges[0], edges[-1] = -np.inf, np.inf
e = np.histogram(ref, edges)[0] / len(ref)
a = np.histogram(live, edges)[0] / len(live)
psi = np.sum((a - e) * np.log(a / e))
print(round(float(e[0]), 2), round(float(psi), 2))""",
        ["0.1 0.24", "0.1 0.0", "0.5 0.24", "0.1 2.4"], 0,
        "Quantile edges put 10% of the reference in each bin.",
        "Bins from reference deciles give expected shares of 0.1 each; a half-standard-deviation shift moves mass into the upper bins and PSI comes out about 0.24, the top of the 'moderate' band. The open-ended outer edges (-inf, inf) catch live values outside the training range, which fixed edges would silently drop.",
        diagram="""
 ref bins   |10%|10%|10%|10%|10%|10%|10%|10%|10%|10%|
 live share | 4 | 5 | 6 | 8 | 8 |11 |11 |12 |14 |22 |
 PSI = sum (a - e) * ln(a / e)  ~ 0.24
""",
        topic="drift-detection", level=3),
    out("""import numpy as np
from scipy.stats import ks_2samp

ref = np.array([1, 2, 3, 4, 5, 6, 7, 8])
live = np.array([3, 4, 5, 6, 7, 8, 9, 10])
grid = np.union1d(ref, live)
cdf = lambda s: np.searchsorted(np.sort(s), grid, side="right") / len(s)
by_hand = np.abs(cdf(ref) - cdf(live)).max()
print(float(by_hand), float(ks_2samp(ref, live).statistic))""",
        ["0.25 0.25", "0.25 0.5", "2.0 0.25", "0.125 0.125"], 0,
        "At x = 2 the reference has 2/8 below or equal, the live sample has 0/8.",
        "The KS statistic is the biggest vertical gap between the two empirical CDFs. Here live is the reference shifted by 2, and the gap peaks at 2/8 = 0.25 (e.g. at x = 2 and x = 8). Computing it by hand once makes the scipy number meaningful: 0.25 means 'at some threshold, 25% of one sample is on a different side than the other'.",
        topic="drift-detection", level=3),
    tf("The PSI value you get for the same two samples depends on how you choose the bins.",
        True,
        "Try 3 bins versus 30 bins in your head.",
        "PSI sums over bins, so more or narrower bins usually give a larger value, and empty bins blow it up. The 0.1/0.25 thresholds assume roughly 10 equal-population bins from the reference. Fix the binning (store the edges with the reference) or your drift scores are not comparable over time.",
        topic="drift-detection", level=3),
    fill("Fill in the blank (one word): by the usual rule of thumb, a PSI of 0.18 means a ____ shift.",
        "moderate",
        "Below 0.1 stable, above 0.25 significant.",
        "0.1-0.25 is the 'moderate, investigate' band: look at which bins moved and whether performance proxies moved, before deciding to retrain. Treat the thresholds as conventions, not laws; they depend on binning and sample size.",
        topic="drift-detection", level=3),
    out("""import pandas as pd

ref_mean = 50.0
daily = pd.Series([49, 51, 50, 52, 58, 61, 63, 64],
                  index=pd.date_range("2026-01-01", periods=8))
rolling = daily.rolling(3).mean()
flag = (rolling - ref_mean).abs() > 5
print(flag.idxmax().day, round(float(rolling.iloc[-1]), 1))""",
        ["6 62.7", "5 62.7", "3 64.0", "6 64.0"], 0,
        "The first two rolling values are NaN; NaN > 5 is False.",
        "3-day means: 50, 51, 53.3, 57, ... The first one more than 5 away from 50 is 57 on Jan 6, though the raw value jumped on Jan 5. A rolling window smooths noise but adds detection delay of about half the window; idxmax on a boolean Series returns the first True.",
        topic="windows", level=3),
    tf("A smaller monitoring window (say 1 hour instead of 1 day) detects sudden changes faster but raises more false alarms.",
        True,
        "Fewer samples per window means noisier statistics.",
        "Short windows react quickly but have few samples, so drift scores and error rates bounce around. Long windows are stable but slow. Common practice: a short window with a high threshold for big breaks plus a long window with a low threshold for slow drift, like multi-window SLO alerts.",
        topic="windows", level=3),
    mcq("A food-delivery model's drift monitor compares each day's inputs with the previous day. It alerts every Saturday and Monday. Nothing is broken. What is the best fix?",
        ["Compare each day with the same weekday in earlier weeks",
         "Raise the threshold until the Saturday alerts disappear",
         "Turn the monitor off on every Saturday and every Monday",
         "Retrain the model each Saturday on the data of that day"], 0,
        "What is different about Saturday compared with Friday, every week?",
        "Weekend traffic looks different every week, so day-over-day comparison flags a normal cycle. Choose references that contain the same seasonality (same weekday last week, a 4-week rolling baseline). Raising the threshold would also hide real drift.",
        diagram="""
 orders  Mon Tue Wed Thu Fri Sat Sun Mon
         ##  ##  ##  ##  ### #### ### ##
 day-over-day:            !    !       !   <- false alarms
 same-weekday ref: no alarm unless the pattern itself moves
""",
        topic="windows", level=3),
    tf("Using a sliding baseline (always comparing this week with last week) can hide slow, gradual drift.",
        True,
        "Each week differs only a little from the one before.",
        "If a feature creeps 2% a week, every week-over-week check looks fine, while after six months it is far from the training data. Keep a fixed training reference alongside the sliding one, the way you track both day-over-day and year-over-year in business metrics.",
        analogy="Like the boiling frog: each degree feels the same as the last one.",
        topic="windows", level=4),
    out("""import numpy as np

pred_day = np.arange(1, 61)          # one batch of predictions per day, days 1..60
label_delay = 30                     # labels arrive 30 days after the prediction
today = 45
matured = pred_day + label_delay <= today
print(int(matured.sum()), round(float(matured.mean()), 2))""",
        ["15 0.25", "45 0.75", "30 0.5", "60 1.0"], 0,
        "A day-d batch is labelled on day d + 30.",
        "Only batches from days 1-15 have labels by day 45: 15 of 60, 25%. Your 'current accuracy' is really accuracy from 30+ days ago, so anything that broke last week is invisible to it. Always report labelled metrics by prediction date (cohort) and pair them with label-free monitors for recent days.",
        topic="ground-truth", level=3),
    out("""slo = 0.999
error_rate_last_hour = 0.0144
burn_rate = error_rate_last_hour / (1 - slo)
budget_used_pct = burn_rate * 1 / (30 * 24) * 100     # 1 hour out of 30 days
print(round(burn_rate, 1), round(budget_used_pct, 1))""",
        ["14.4 2.0", "1.4 0.2", "14.4 14.4", "0.0 0.0"], 0,
        "Burn rate = observed error rate / allowed error rate.",
        "The SLO allows 0.1% errors; 1.44% is 14.4x that. Burning at 14.4x for one hour uses 14.4 / 720 hours = 2% of the 30-day budget. That is the classic 'page now' threshold from SRE practice: at this pace the whole month's budget is gone in about 2 days.",
        topic="system-metrics", level=3),
    out("""import numpy as np

psi = np.array([0.05, 0.31, 0.04, 0.06, 0.27, 0.29, 0.33, 0.08])   # per hour
breach = psi > 0.25
single = int(breach.sum())
# alert only when 3 consecutive hours breach
three_in_row = int(sum(breach[i:i+3].all() for i in range(len(breach) - 2)))
print(single, three_in_row)""",
        ["4 1", "4 2", "1 1", "4 0"], 0,
        "Hours 5, 6 and 7 (0-based 4, 5, 6) breach together.",
        "A single-hour rule fires 4 times, including the lone spike at hour 2. Requiring 3 consecutive breaches fires once, for the sustained shift. 'N of M windows' rules are a cheap way to cut false alarms at the cost of a little detection delay.",
        topic="alerting", level=3),
    fill("Fill in the blank (decimal): you test 50 features for drift each day and want an overall false-alarm rate of about 5%. With a Bonferroni correction, each feature's p-value threshold is ____.",
        "0.001",
        "Divide alpha by the number of tests.",
        "0.05 / 50 = 0.001. Bonferroni is conservative (it can miss real but small drift), but it turns 'about 2.5 false alarms per day' into 'about one every 20 days'. Alternatives: Benjamini-Hochberg (controls false discovery rate) or alerting on effect size plus importance-weighted features.",
        topic="alerting", level=3),
    out("""requests_per_day = 50_000
sample_rate = 0.02
judge_tokens = 2_500                 # prompt + answer + context sent to the judge
price_per_m = 1.00                   # USD per 1M judge tokens
judged = int(requests_per_day * sample_rate)
monthly = judged * judge_tokens * price_per_m / 1e6 * 30
print(judged, round(monthly, 2))""",
        ["1000 75.0", "1000 2.5", "50000 3750.0", "100 7.5"], 0,
        "1,000 judged x 2,500 tokens = 2.5M tokens a day.",
        "2% of 50,000 = 1,000 judged answers a day; 2.5M tokens/day at $1/M = $2.50/day, $75/month. Sampling makes LLM-as-judge quality monitoring affordable; judging 100% would cost $3,750/month and add latency if done inline. Run judges asynchronously, off the request path.",
        topic="llm-monitoring", level=3),
    fill("Fill in the blank (whole dollars): 1,000 requests/day, you judge a 5% sample, and each judge call costs $0.002. Over 30 days the judge costs about $____.",
        "3",
        "50 calls a day.",
        "1,000 x 0.05 = 50 judged per day x $0.002 = $0.10/day, $3 per 30 days. At low traffic you can afford a much higher sample rate; at high traffic a fixed number of judged answers per day (stratified by feature) keeps cost flat.",
        topic="llm-monitoring", level=3),
    tf("Reviewing only the conversations that got a thumbs-down gives an unbiased estimate of the app's overall hallucination rate.",
        False,
        "Who presses thumbs-down, and on which answers?",
        "Thumbs-down answers are a self-selected, very biased sample: most users never vote, and wrong answers that sound right get no downvote. Use them to find failure examples, but estimate rates from a RANDOM sample of all traffic judged the same way.",
        topic="llm-monitoring", level=3),
    tf("Keeping a small random-exploration slice (say 2% of traffic gets a non-personalised ranking) usually costs a little short-term engagement.",
        True,
        "Random choices are, on average, worse than the model's choices.",
        "Exploration is a deliberate cost: those users get slightly worse recommendations. In return you get unbiased data to evaluate and retrain on, and a way to discover items the model never shows. Teams size it as small as possible and treat it like an insurance premium.",
        topic="feedback-loops", level=3),
    tf("A model retrained on the latest data is always better than the model currently in production, so it can be deployed without comparison.",
        False,
        "What if the latest data is broken, or too small?",
        "Recent data can hold pipeline bugs, a holiday spike, or labels that are not settled yet. Every retrained challenger must beat the champion on a held-out recent set (plus slice checks) before promotion, then go through canary like any deploy.",
        topic="retraining", level=3),
    mcq("A team says 'the model drifted' because the served values of feature `amount` differ from what the training pipeline computes for the SAME transactions. What is this, and how do you tell it apart from drift?",
        ["Training-serving skew: the same rows differ, so time is not the cause",
         "Data drift: the values of `amount` moved away from the training data",
         "Concept drift: the same `amount` now leads to a different outcome",
         "Label shift: the class mix changed, which moved the values of `amount`"], 0,
        "How many time periods are being compared here?",
        "Drift is the world changing between periods; skew is your two pipelines disagreeing about the same event. The test for skew is a join: served features (logged at request time) vs offline-computed features keyed by request ID. Retraining does not fix skew, because the next model will be served through the same broken path.",
        topic="data-quality", level=3),
    mcq("Why do teams log the exact feature vector at prediction time instead of recomputing features later from the raw tables when labels arrive?",
        ["Raw tables change later, so recomputed features may differ from what the model saw",
         "Raw tables are deleted after scoring, so the features could never be computed again",
         "Recomputing is exact but slow, so logging is only a way to save computing time",
         "Recomputed features lack the label, so they cannot be joined to the outcome later"], 0,
        "Is 'the customer's balance' the same value today as at 10:03 last Tuesday?",
        "Recomputing a feature after the fact gives its CURRENT value, not the value at decision time, which leaks future information into training and hides skew. Logging served features (or using a feature store with point-in-time joins) is like event sourcing: keep the facts as they were, not a later snapshot.",
        topic="data-quality", level=3),
    mcq("A categorical feature `device` is one-hot encoded with `handle_unknown='ignore'`. A new app version sends 'android_tv', which the encoder never saw. What happens and what should monitoring catch?",
        ["The row gets all zeros for `device`; monitor the rate of unseen values",
         "The row raises an error in the encoder; monitor the rate of failed requests",
         "The row gets a new column for 'android_tv'; monitor the number of columns",
         "The row gets the most frequent device; monitor the share of that device"], 0,
        "'ignore' means no error, not 'handled well'.",
        "With handle_unknown='ignore', unknown categories become an all-zero block: no exception, just a quietly odd input. If 30% of traffic moves to a new device name, predictions shift with no alert. Track the share of unseen categories as a data-quality metric next to null rates.",
        topic="data-quality", level=3),
    mcq("A news recommender is retrained on click logs. Items in slot 1 get 10x the clicks of slot 5. Why is 'clicked = relevant' a biased training label here?",
        ["Position bias: top slots get clicks partly for being on top",
         "Label delay: clicks on slot 5 arrive after the model is retrained",
         "Small sample: with enough clicks the two slots would even out",
         "Label shift: readers click less this month than they did before"], 0,
        "Would the same article get the same clicks in slot 5?",
        "The model's own ranking decides exposure, and exposure drives clicks: a feedback loop. Without correction the retrained model learns 'what the old model liked' more than 'what users like'. More data does not remove a systematic bias. Position-aware models, randomised slots or inverse-propensity weights correct for it.",
        topic="feedback-loops", level=3),
    mcq("A drift-triggered retraining job fires on PSI > 0.2. During a two-week promotion, PSI bounces around 0.2 and the pipeline retrains and redeploys 9 times. What is the best design fix?",
        ["Require a lasting breach, add a cool-down, and keep an evaluation gate",
         "Lower the threshold to 0.1, so that the job reacts before PSI reaches 0.2",
         "Retrain every hour, so that no single retrain changes the model by much",
         "Remove the evaluation gate, so that each new model is live within minutes"], 0,
        "A thermostat with no dead band switches on and off constantly.",
        "Triggers on a noisy signal flap. Persistence (N windows in a row), a cool-down and a dead band (trigger at 0.25, reset below 0.15) stop the thrash. A temporary promotion may not even need a new model, and each churned deploy adds risk and cost for no gain. The evaluation gate stays: a new model is promoted only if it beats the current one on recent labelled data.",
        analogy="Like a thermostat without a dead band: it clicks the heater on and off every few seconds.",
        topic="retraining", level=3),
    out("""import numpy as np

def psi(e, a):
    return float(np.sum((a - e) * np.log(a / e)))

e = np.array([0.6, 0.3, 0.1])
a = np.array([0.3, 0.3, 0.4])
print(round(psi(e, a), 3), round(psi(a, e), 3))""",
        ["0.624 0.624", "0.624 0.347", "0.347 0.624", "0.624 -0.624"], 0,
        "Swap e and a: both factors (a - e) and ln(a / e) flip sign.",
        "PSI is symmetric: swapping the samples flips the sign of both (a - e) and ln(a/e), so each term is unchanged. In fact PSI = KL(a||e) + KL(e||a), the symmetrised KL divergence. So, unlike KL, it does not matter which side you call 'reference', but it is still infinite on empty bins.",
        topic="drift-detection", level=4),
    tf("The two-sample KS test is most sensitive to differences in the tails of a distribution and least sensitive near the median.",
        False,
        "Where can two CDFs be furthest apart?",
        "It is the reverse. Both CDFs are pinned to 0 and 1 at the extremes, so gaps there are small and the KS statistic mostly reacts to shifts near the middle. For tail changes (e.g. more very large transactions) use Anderson-Darling, quantile checks (p99 of the feature) or tail-focused bins in PSI.",
        topic="drift-detection", level=4),
    fill("Fill in the blank (whole number): with log base 2, the Jensen-Shannon divergence between two distributions is at most ____.",
        "1",
        "It is bounded, unlike KL.",
        "JS divergence lies in [0, 1] with base-2 logs (and [0, ln 2] with natural logs); it hits the maximum when the two distributions do not overlap at all. Bounded, symmetric scores are easy to threshold and compare across features, unlike KL, which can be infinite.",
        topic="drift-detection", level=4),
    mcq("Every feature passes its univariate drift test, but the model's error rate doubles. Investigation shows that 'age' and 'income' used to be strongly correlated and now are not. Which monitor would have caught this?",
        ["A classifier trained to tell reference rows from live rows",
         "The same KS tests, each with a much lower p-value threshold",
         "The mean and standard deviation of each feature, every hour",
         "A chi-square test on each feature after it is cut into bins"], 0,
        "Each marginal is unchanged; the relationship between features changed.",
        "Univariate tests look at one column at a time and cannot see a change in how columns move together. A 'reference vs live' classifier sees all features jointly, and its feature importances show what changed. PCA reconstruction error is another multivariate option. An AUC well above 0.5 means it can tell the two apart, so the joint distribution moved.",
        diagram="""
 reference          live
 income             income
  |      . .         | .    .  .
  |   . .            |    .  .
  | . .              |  .  .   .
  +------- age       +------- age
 same marginals, different joint
""",
        topic="drift-detection", level=4),
    out("""tpr, fpr = 0.90, 0.05      # the model itself does not change

def precision(prevalence):
    tp = tpr * prevalence
    fp = fpr * (1 - prevalence)
    return round(tp / (tp + fp), 2)

print(precision(0.10), precision(0.01))""",
        ["0.67 0.15", "0.67 0.67", "0.9 0.9", "0.15 0.67"], 0,
        "False positives come from the big negative class.",
        "Same TPR and FPR, but when positives fall from 10% to 1%, precision drops from 0.67 to 0.15, because false positives now outnumber true ones. That is label (prior) shift: the model is unchanged, yet the alert queue fills with false alarms. Monitor the predicted-positive rate and, when labels arrive, precision by cohort.",
        topic="drift-types", level=4),
    mcq("A loan model's 'early accuracy' is computed from labels that have arrived so far. In the first month it looks great, then steadily worsens as more labels arrive. No real change happened. Why?",
        ["The labels that arrive first are not a random sample of all loans",
         "The model overfits to each new label as soon as the label arrives",
         "Accuracy falls with the number of labels, whatever the model does",
         "The label pipeline drops rows at random, so the average moves down"], 0,
        "Which outcomes can be known after 30 days?",
        "With delayed labels, the label you can observe depends on time. Comparing a 1-month-old cohort with a 12-month-old one mixes label maturity with model quality. Use 'accuracy at 90 days of label age' curves (vintage analysis), the same idea credit teams use for default rates. Which loans resolve first depends on how they end, so the early subset can look much better or worse than the whole.",
        topic="ground-truth", level=4),
    out("""import math

p, delta = 0.10, 0.01           # baseline conversion, smallest lift worth detecting
n_per_arm = 16 * p * (1 - p) / delta ** 2   # rule of thumb: 80% power, alpha 0.05
print(round(n_per_arm))""",
        ["14400", "1440", "144", "900"], 0,
        "16 x 0.09 / 0.0001.",
        "About 14,400 users per arm to detect a 1-point lift on 10% conversion. Halving the detectable lift quadruples the sample (delta is squared). Running 'for a week and seeing' without this arithmetic is how teams declare noise a win, or kill a good model that never had enough traffic.",
        topic="online-eval", level=4),
    out("""import math

n, flagged = 200, 16            # judged answers, unsupported ones
p = flagged / n
half = 1.96 * math.sqrt(p * (1 - p) / n)
print(p, round(p - half, 3), round(p + half, 3))""",
        ["0.08 0.042 0.118", "0.08 0.08 0.08", "0.08 0.079 0.081", "16 14 18"], 0,
        "Standard error of a proportion = sqrt(p(1-p)/n).",
        "8% unsupported answers, but with only 200 judged samples the 95% interval is about 4% to 12%. A dashboard showing '8% -> 10% hallucination' week over week is well within noise. Report rates with intervals, and size the judged sample for the change you need to see.",
        topic="llm-monitoring", level=4),
    out("""alpha, features = 0.05, 100
p_any = 1 - (1 - alpha) ** features
bonf = alpha / features
p_any_bonf = 1 - (1 - bonf) ** features
print(round(p_any, 3), bonf, round(p_any_bonf, 3))""",
        ["0.994 0.0005 0.049", "0.05 0.0005 0.05", "0.994 0.05 0.994", "5.0 0.0005 0.05"], 0,
        "P(at least one false alarm) = 1 - P(no false alarm on any feature).",
        "With 100 independent tests at 0.05, a drift-free day still fires at least one alert 99.4% of the time. A Bonferroni threshold of 0.0005 brings the family-wise rate back to about 4.9%. That is why 'test every feature at p < 0.05' dashboards are always red, and why people stop looking at them.",
        topic="alerting", level=4),
    fill("Fill in the blank (whole number, percent): an SLO-based page fires when the 1-hour burn rate is 14.4. Burning at that rate for 1 hour uses about ____% of a 30-day error budget.",
        "2",
        "A 30-day month has 720 hours.",
        "14.4 x 1 / 720 = 0.02, so 2% of the budget per hour; at that pace the month's budget is gone in about 50 hours. That is why the classic multi-window SLO alert pages on 14.4x over 1 hour (with a 5-minute check that it is still happening) and opens a ticket on slower burns like 1x over 3 days.",
        topic="system-metrics", level=4),
    mcq("You replace 'alert if error rate > 1% for 5 minutes' with multi-window burn-rate alerts on a 99.9% SLO. What problem does the pair of windows (e.g. 1 hour AND 5 minutes both above 14.4x) solve?",
        ["The long one proves the burn matters; the short one ends the alert soon after a fix",
         "The short one proves the burn matters; the long one ends the alert soon after a fix",
         "Either one can fire on its own, so twice as many incidents are caught as before",
         "The two are averaged, so a spike in the short one is hidden by the long one"], 0,
        "One window controls significance, the other controls reset time.",
        "A long window alone can keep firing for up to an hour after recovery; a short window alone pages on every spike. Requiring both gives precision (it mattered) and fast reset (it is still happening). The same idea transfers to ML signals: 'drift high over a day AND still high in the last hour'.",
        topic="alerting", level=4),
    fill("Fill in the blank: to evaluate a new policy offline from old logs, you weight each logged outcome by 1 / (probability the old policy chose that action). That probability is called the ____.",
        "propensity",
        "As in inverse ____ scoring (IPS).",
        "Inverse propensity scoring re-weights logged data as if the new policy had chosen the actions. It only works if the old policy logged its probabilities AND gave every action some non-zero chance; a purely greedy old policy leaves actions with propensity 0 that you can never evaluate. That is why exploration and logging propensities go together.",
        topic="feedback-loops", level=4),
    mcq("An agentic LLM feature's daily cost triples overnight while request count is flat and average latency barely moves. Which monitoring would find the cause fastest?",
        ["Token and tool-call counts per request, with p99 and max",
         "Average tokens per request, over all features together",
         "Average latency per request, split by prompt version",
         "Total requests per hour, split by feature and by region"], 0,
        "A cost spike with flat traffic means some requests got much bigger.",
        "Cost is heavy-tailed: one agent looping 200 tool calls costs as much as thousands of normal requests. Track distributions (p99, max) per request, set hard caps (max steps, max tokens, budget per session) and alert on tail growth. It is like finding the N+1 query that blows up your DB bill: averages hide it. Then split the tail by feature and prompt version to find the source.",
        topic="llm-monitoring", level=4),
    mcq("A ride-hailing company A/B tests a new pricing model by randomising riders. Treatment riders book more, and the test shows a big win. After full launch, total bookings barely change. What most likely went wrong?",
        ["Interference: the treatment group took drivers from the control group",
         "Sample ratio mismatch: the treatment group had far more riders in it",
         "Novelty effect: riders booked more only because the prices were new",
         "Peeking: the test was stopped on the first day that it looked good"], 0,
        "Do treatment and control share a limited resource?",
        "A/B tests assume one user's treatment doesn't affect another's outcome (SUTVA). In two-sided markets that fails: a 'win' can be a transfer from control. Randomise whole markets or alternate treatment by time slot (switchback), accepting more variance for an unbiased answer. The other three can also inflate a win, but nothing here points to them, while a shared pool of drivers is built into the product.",
        topic="online-eval", level=4),
    tf("Training-serving skew can exist even when the served and training distributions of a feature look identical in aggregate.",
        True,
        "Distributions compare groups; skew is about individual rows.",
        "If serving computes 'hour of day' in UTC and training in local time, values are shuffled per row while the overall histogram looks similar. Aggregate drift tests pass, yet each prediction gets the wrong input. Only a row-level comparison of logged served features against offline features for the same IDs catches it.",
        topic="data-quality", level=4),
    mcq("You design monitoring windows for a fraud model that scores 2,000 transactions a day with a fraud rate of 0.2%. Which choice is most defensible for monitoring precision once labels arrive?",
        ["Compute precision over weeks, and watch the score distribution daily",
         "Compute precision every hour, so that a problem shows up quickly",
         "Compute precision daily, since 2,000 rows is a large enough sample",
         "Compute accuracy daily instead, since it uses all of the 2,000 rows"], 0,
        "How many positive cases does a day contain?",
        "A metric's sample size is the number of relevant events, not rows: 0.2% of 2,000 is about 4 frauds a day, so one fraud more or less moves daily precision a lot, by chance alone. Use longer windows (or pooled cohorts) for label-based metrics, report an interval with them, and keep fast windows for high-volume, label-free signals. Accuracy is no way out: calling every payment safe already scores 99.8%.",
        topic="windows", level=4),
]
