from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-metrics"

TOPICS = [
    ("confusion-matrix", "The confusion matrix"),
    ("core-rates", "Accuracy, precision, recall, specificity"),
    ("f-scores", "F1 and F-beta"),
    ("thresholds", "Thresholds and the precision-recall trade-off"),
    ("roc-auc", "ROC curve and AUC"),
    ("pr-curve", "PR curve and average precision"),
    ("probabilistic", "Log loss and calibration"),
    ("multiclass", "Multiclass averaging"),
    ("regression", "Regression metrics"),
    ("ranking", "Ranking and retrieval metrics"),
    ("choosing", "Choosing a metric, baselines and significance"),
    ("llm-eval", "LLM evaluation metrics"),
    ("balanced-metrics", "Balanced accuracy, MCC and Cohen's kappa"),
]

LESSONS = {
    "confusion-matrix": lesson(
        "A confusion matrix counts every prediction by what was true and what the model said. "
        "Almost every classification metric is built from its cells, so reading it correctly comes first.",
        ["A yes/no classifier has four outcomes: true positive (said yes, was yes), false positive (said yes, "
         "was no), false negative (said no, was yes) and true negative (said no, was no).",
         "The second word is what the model said; the first word says whether it was right. A false positive "
         "is a false alarm, a false negative is a miss.",
         "In scikit-learn's `confusion_matrix(y_true, y_pred)` each row is an actual class and each column is "
         "a predicted class, so the correct predictions sit on the diagonal.",
         "Labels are put in sorted order, so for 0/1 labels `.ravel()` gives `tn, fp, fn, tp`, and string "
         "labels go alphabetically (`'ham'` before `'spam'`).",
         "With 3 classes the matrix is 3x3: row i, column j counts items of class i that were predicted as "
         "class j."],
        example="""
from sklearn.metrics import confusion_matrix
y_true = [1, 1, 1, 0, 0, 0, 0]
y_pred = [1, 0, 0, 1, 0, 0, 0]
cm = confusion_matrix(y_true, y_pred)
print(cm)              # [[3 1]
                       #  [2 1]]
tn, fp, fn, tp = cm.ravel()
print(tn, fp, fn, tp)  # 3 1 2 1
""",
        trap="Reading the rows as predictions. In scikit-learn rows are the actual classes, so the bottom-left "
             "cell of a 0/1 matrix is the misses (FN), not the false alarms."),
    "core-rates": lesson(
        "Accuracy, precision, recall and specificity are four different questions asked of the same confusion "
        "matrix. Knowing which one answers your question stops a useless model from looking good.",
        ["Accuracy is the share of all predictions that are correct: (TP + TN) / total.",
         "Precision asks how many of the items flagged positive really are positive: TP / (TP + FP). It drops "
         "when there are many false alarms.",
         "Recall, called sensitivity in medicine, asks how many of the real positives were found: "
         "TP / (TP + FN). It drops when there are many misses.",
         "Specificity is recall for the negative class: TN / (TN + FP), the share of real negatives that were "
         "correctly left alone.",
         "Flagging everything as positive gives recall 1.0 with poor precision, so recall never means much "
         "without precision beside it."],
        example="""
100 UPI payments, 10 are fraud. The model flags 8.
TP = 6   FP = 2   FN = 4   TN = 88

accuracy    = (6 + 88) / 100 = 0.94
precision   = 6 / (6 + 2)    = 0.75
recall      = 6 / (6 + 4)    = 0.60
specificity = 88 / (88 + 2)  = 0.98

Flag nothing at all: accuracy is still 0.90, recall 0.
""",
        lang="text",
        trap="Trusting high accuracy on imbalanced data. If 98% of rows are negative, a model that always says "
             "negative scores 98% and finds nothing. If it flags nothing, precision is 0/0 and scikit-learn "
             "returns its `zero_division` value."),
    "f-scores": lesson(
        "F1 squeezes precision and recall into one number that is high only when both are high. Use it when "
        "you need a single score and neither kind of error can be ignored.",
        ["F1 is the harmonic mean of precision and recall: 2 * P * R / (P + R).",
         "A harmonic mean stays close to the smaller value, so a model with great precision and terrible "
         "recall still gets a low F1. A plain average would hide the bad one.",
         "In counts, F1 = 2TP / (2TP + FP + FN). True negatives do not appear, so F1 ignores how well the "
         "negatives are handled.",
         "F-beta adds a weight: beta above 1 (such as F2) leans towards recall, beta below 1 (such as F0.5) "
         "leans towards precision, and beta = 1 is F1."],
        example="""
p, r = 0.9, 0.2
print(round((p + r) / 2, 2))        # 0.55 plain average
f1 = 2 * p * r / (p + r)
print(round(f1, 2))                 # 0.33 near the weak one

def fbeta(b):
    return (1 + b * b) * p * r / (b * b * p + r)

print(round(fbeta(2), 2))           # 0.24 recall more
print(round(fbeta(0.5), 2))         # 0.53 precision more
""",
        trap="Averaging precision and recall the ordinary way. Precision 0.9 with recall 0.2 averages to a "
             "comfortable 0.55, while F1 is 0.33 and shows that most positives are being missed."),
    "thresholds": lesson(
        "A classifier usually gives a score or probability, and a cut-off turns it into yes or no. Moving "
        "that cut-off is the cheapest way to trade false alarms against misses.",
        ["The threshold is the score at or above which a row is called positive. For a two-class model, "
         "scikit-learn's `.predict()` picks the more likely class, which acts like a cut-off of 0.5.",
         "Raising the threshold flags fewer rows: recall can only stay the same or fall, and precision "
         "usually rises.",
         "Lowering the threshold flags more rows: recall rises and false alarms grow. This suits screening, "
         "where a miss costs far more than an extra check.",
         "The threshold is a setting you choose, like a hyperparameter: pick it on validation data and report "
         "the result on test data.",
         "Recall moves in one direction with the threshold, but precision does not have to: it can dip when "
         "a higher cut-off drops a true positive."],
        example="""
import numpy as np
from sklearn.metrics import precision_score, recall_score
y = np.array([1, 1, 0, 1, 0, 1, 0, 0])
p = np.array([.95, .8, .7, .6, .45, .4, .2, .1])
for t in (0.3, 0.5, 0.75):
    pred = (p >= t).astype(int)
    print(t, round(precision_score(y, pred), 2),
          round(recall_score(y, pred), 2))
# 0.3 0.67 1.0
# 0.5 0.75 0.75
# 0.75 1.0 0.5
""",
        trap="Choosing the threshold that looks best on the test set. The test rows have then helped tune the "
             "model, so the reported score is inflated. Tune on validation data."),
    "roc-auc": lesson(
        "ROC AUC is one number for how well a model ranks positives above negatives, before any threshold is "
        "chosen. It lets you compare models without first agreeing on a cut-off.",
        ["The ROC curve plots the true positive rate (recall) against the false positive rate (the share of "
         "negatives wrongly flagged) as the threshold moves from high to low.",
         "AUC is the area under that curve. It equals the chance that a randomly picked positive gets a "
         "higher score than a randomly picked negative.",
         "AUC 1.0 means every positive is scored above every negative, 0.5 is no better than random scores, "
         "and well below 0.5 means the ranking is upside down.",
         "Only the order of the scores matters, so multiplying or squashing them does not change AUC. For the "
         "same reason AUC cannot tell you whether the probabilities are trustworthy.",
         "Give `roc_auc_score` scores such as `predict_proba(X)[:, 1]` or `decision_function(X)`, not the 0/1 "
         "labels from `predict()`."],
        example="""
from sklearn.metrics import roc_auc_score
y = [0, 0, 0, 1, 1]
s = [0.2, 0.6, 0.3, 0.5, 0.9]
# 2 positives x 3 negatives = 6 pairs, positive wins 5
print(round(roc_auc_score(y, s), 3))     # 0.833
big = [x * 100 for x in s]               # same order
print(round(roc_auc_score(y, big), 3))   # 0.833
flip = [1 - x for x in s]                # reversed order
print(round(roc_auc_score(y, flip), 3))  # 0.167
""",
        trap="Reading an AUC far below 0.5 as a useless model. It means the signal is real but inverted, "
             "often because the labels or the score column are swapped. Flipping the scores gives 1 minus "
             "that AUC."),
    "pr-curve": lesson(
        "When positives are rare, as in fraud or defect detection, the precision-recall curve shows how many "
        "false alarms you pay for each catch. A ROC curve can look fine while that cost is huge.",
        ["A PR curve plots precision against recall, one point for each threshold. Each point is a setting "
         "you could actually run the model at.",
         "A model that scores at random has precision equal to the positive rate (prevalence) at every "
         "recall. With 1% positives the baseline is 0.01, not 0.5.",
         "To meet a rule such as 'precision at least 0.9', keep only the points that satisfy it and take the "
         "one with the highest recall.",
         "Average precision (AP) sums the curve up in one number: the mean of the precision measured at the "
         "rank of each real positive.",
         "Under heavy imbalance the false positive rate stays tiny because it divides by a huge number of "
         "negatives, so ROC AUC barely moves while precision exposes the false alarms."],
        example="""
from sklearn.metrics import average_precision_score
y = [1, 0, 1, 0, 0, 0, 0, 0, 0, 0]    # 20% positives
s = [.9, .8, .7, .6, .5, .4, .3, .2, .1, .05]
# positives sit at rank 1 and rank 3
# precision there: 1/1 and 2/3, mean = 0.833
print(round(average_precision_score(y, s), 3))  # 0.833
print(sum(y) / len(y))   # 0.2, the random baseline
""",
        trap="Judging an AP or PR AUC against 0.5. The random baseline is the positive rate, so 0.30 is strong "
             "when 1% of rows are positive and poor when 40% are. For the same reason PR scores from "
             "datasets with different positive rates cannot be compared."),
    "probabilistic": lesson(
        "Some uses need the probability itself, not just the label: a fraud score that sets a credit limit, a "
        "rain forecast. Log loss and calibration tell you whether those probabilities can be trusted.",
        ["Log loss (cross-entropy) is the average of -ln(probability the model gave to the true class). Lower "
         "is better and 0 is perfect.",
         "The penalty grows very fast as the model becomes confident and wrong: giving the true class 0.6 "
         "costs 0.51, giving it 0.01 costs 4.61.",
         "Accuracy only checks which side of the cut-off a probability falls on, so two models with the same "
         "accuracy can have very different log loss.",
         "A model is calibrated when its probabilities match reality: of all the rows it scores near 0.8, "
         "about 80% turn out positive.",
         "The Brier score, the mean squared gap between probability and outcome, is a gentler check that "
         "stays between 0 and 1."],
        example="""
import math
from sklearn.metrics import log_loss
for q in (0.9, 0.6, 0.01):   # probability of the true class
    print(q, round(-math.log(q), 3))
# 0.9 0.105
# 0.6 0.511
# 0.01 4.605
y = [1, 0, 1]
p = [0.9, 0.4, 0.01]         # predicted P(class 1)
print(round(log_loss(y, p), 3))   # 1.74
""",
        trap="Assuming a high AUC means good probabilities. AUC only checks the order of the scores, so a "
             "model can rank well and still say 0.9 where the true rate is 0.6. Check calibration separately."),
    "multiclass": lesson(
        "With three or more classes you get a precision, recall and F1 for each class. How you combine them "
        "decides whether a failed rare class shows up in the final number or disappears.",
        ["Macro averaging computes the metric for each class and takes the plain mean, so every class has an "
         "equal vote however rare it is.",
         "Weighted averaging also averages per-class scores but weights each by its number of true rows, so "
         "big classes dominate and a failed rare class can hide.",
         "Micro averaging pools the TP, FP and FN counts of all classes first. When each row has exactly one "
         "label, micro F1 equals accuracy.",
         "In scikit-learn, `average=None` returns one score per class, which is the first thing to look at "
         "when a class is doing badly.",
         "The default is `average='binary'`, so calling `f1_score` on multiclass labels without `average=` "
         "raises a `ValueError`."],
        example="""
from sklearn.metrics import f1_score
y_true = [0, 0, 0, 0, 0, 0, 1, 1, 2, 2]
y_pred = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0]
per = f1_score(y_true, y_pred, average=None)
print(per.round(2))              # [0.8  0.67 0.  ]
for a in ('macro', 'weighted', 'micro'):
    print(a, round(f1_score(y_true, y_pred, average=a), 2))
# macro 0.49
# weighted 0.61
# micro 0.7
""",
        trap="Reporting only weighted or micro F1 on imbalanced classes. Above, class 2 is never found, yet "
             "micro F1 is 0.7. Macro F1 and the per-class scores are what reveal it."),
    "regression": lesson(
        "When the model predicts a number, such as a price in rupees or a delivery time, you measure how far "
        "off it is. Each regression metric treats big misses differently.",
        ["MAE (mean absolute error) is the average size of the miss, in the target's own units: an MAE of "
         "20,000 on house prices means predictions are off by 20,000 on average.",
         "MSE averages the squared errors, so its units are squared. RMSE is its square root, which brings "
         "it back to the target's units.",
         "Squaring makes big misses count much more, so one outlier pulls MSE and RMSE up far more than MAE.",
         "R² compares the model with always predicting the mean: 1 is perfect, 0 is no better than the mean, "
         "and it goes negative when the model is worse than the mean.",
         "R² is the share of the target's variance that is explained. It is not the share of predictions "
         "that land within some percentage of the truth."],
        example="""
import numpy as np
from sklearn.metrics import r2_score
y = np.array([10.0, 12.0, 14.0, 16.0])
p = np.array([11.0, 11.0, 15.0, 24.0])   # last is far off
e = y - p                                # [-1, 1, -1, -8]
print(np.abs(e).mean())                  # 2.75  MAE
rmse = np.sqrt((e ** 2).mean())
print(round(rmse, 2))                    # 4.09  RMSE
print(round(r2_score(y, p), 2))          # -2.35
print(r2_score(y, [13.0] * 4))           # 0.0  the mean
""",
        trap="Believing R² cannot go below 0. It is 1 minus (model's squared error / squared error of "
             "predicting the mean), so a model worse than the mean gets a negative R², as in the example."),
    "ranking": lesson(
        "Search, recommendations and RAG retrievers return an ordered list, not a yes/no answer. Ranking "
        "metrics ask whether the useful items are in the list and how near the top they sit.",
        ["Precision@k is the share of the top k results that are relevant: 2 relevant chunks in the top 5 "
         "gives precision@5 = 0.4.",
         "Recall@k is the share of all relevant items that appear in the top k, so its denominator is the "
         "number of relevant items, not k.",
         "The reciprocal rank of a query is 1 divided by the position of the first relevant result: first "
         "place gives 1, third place gives 1/3.",
         "MRR (mean reciprocal rank) averages the reciprocal rank over all queries. A query with no relevant "
         "result counts as 0.",
         "nDCG goes further: it accepts graded relevance (very useful, somewhat useful) and discounts items "
         "by position with a log2 factor."],
        example="""
relevant = {'d2', 'd5', 'd8', 'd4'}
got = ['d7', 'd2', 'd5', 'd9', 'd1']
k = 3
hits = sum(d in relevant for d in got[:k])
print(round(hits / k, 2))               # 0.67 precision@3
print(hits / len(relevant))             # 0.5  recall@3
rank = got.index('d2') + 1              # first hit, rank 2
print(1 / rank)                         # 0.5  recip. rank
# three queries: first hit at rank 2, rank 1, never found
print(round((1 / 2 + 1 / 1 + 0) / 3, 2))  # 0.5  MRR
""",
        trap="Leaving failed queries out of MRR. A query whose results contain nothing relevant must count as "
             "0. Dropping it averages only the successes and makes the retriever look better than it is."),
    "choosing": lesson(
        "No metric is best everywhere. You pick one by asking which mistake costs more, and you trust a "
        "score only after comparing it with a model that learns nothing.",
        ["Start from the cost of each error. If a miss is expensive (fraud, disease), push recall. If a false "
         "alarm is expensive (a client's email sent to spam), push precision.",
         "A majority-class baseline always predicts the most common class. Its accuracy equals that class's "
         "share of the data, and a real model must clearly beat it.",
         "`DummyClassifier(strategy='most_frequent')` and `DummyRegressor(strategy='mean')` give these "
         "baselines in one line. The mean baseline scores R² = 0 on the data it was fitted on.",
         "A score measured on a few hundred rows is noisy: the standard error of an accuracy p on n rows is "
         "about sqrt(p * (1 - p) / n), roughly 3 points for 0.8 on 200 rows.",
         "An overall score can hide a group the model fails on, so check the metric on slices such as "
         "language, region or device."],
        example="""
from sklearn.dummy import DummyClassifier
from sklearn.metrics import recall_score
X = [[i] for i in range(20)]
y = [0] * 19 + [1]                 # 5% positives
d = DummyClassifier(strategy='most_frequent').fit(X, y)
print(d.score(X, y))               # 0.95 accuracy
print(recall_score(y, d.predict(X)))   # 0.0
# a real model at 0.95 accuracy has learned nothing extra
""",
        trap="Celebrating a small gain on a small test set. On 200 rows, moving from 80% to 82% accuracy is "
             "4 more correct rows, which is inside the noise. Compare the models on the same rows with a "
             "paired test before choosing."),
    "llm-eval": lesson(
        "An LLM's answer is free text, so there is no single cell to count. Each text metric checks one "
        "narrow thing, and knowing what it cannot see keeps you from trusting the wrong score.",
        ["Exact match (EM) gives 1 when the answer is the same string as the reference and 0 otherwise. It "
         "is usually computed after normalising case, punctuation and extra spaces.",
         "BLEU and ROUGE count n-grams (runs of n words) shared with a reference text. They measure word "
         "overlap, not meaning.",
         "BLEU is precision-oriented (how much of the output appears in the reference) and came from machine "
         "translation. ROUGE is recall-oriented (how much of the reference is covered) and came from "
         "summarisation.",
         "A correct answer in different words scores low on overlap metrics, and a fluent wrong answer that "
         "reuses the reference's words can score high.",
         "For RAG, judge two things separately: faithfulness (is the answer supported by the retrieved "
         "text?) and relevance (does it answer the question?)."],
        example="""
def norm(s):
    return s.lower().strip(' .').split()

ref = 'The match was called off due to rain.'
a1 = 'the match was called off due to rain'
a2 = 'Rain stopped play.'           # same meaning
print(a1 == ref)                    # False strict match
print(norm(a1) == norm(ref))        # True  normalised
r = set(norm(ref))
print(len(r & set(norm(a2))) / len(r))  # 0.125 overlap
""",
        trap="Treating a low BLEU or ROUGE score as a wrong answer. A correct paraphrase shares few words "
             "with the reference and scores low, as `a2` does above. Check meaning with task checks or a "
             "judge model that has been validated against people."),
    "balanced-metrics": lesson(
        "On imbalanced data plain accuracy rewards a model for ignoring the rare class. Balanced accuracy, "
        "MCC and Cohen's kappa are single numbers that such a lazy model cannot win.",
        ["Balanced accuracy is the mean of the recall of each class. For two classes that is "
         "(sensitivity + specificity) / 2.",
         "A model that always predicts the majority class has recall 1 on that class and 0 on the other, so "
         "its balanced accuracy is 0.5 whatever its accuracy.",
         "MCC (Matthews correlation coefficient) uses all four cells of the confusion matrix and runs from "
         "-1 to 1. It is 0 for random or constant predictions and 1 for perfect ones.",
         "Unlike F1, MCC gives the same value whichever class you call positive.",
         "Cohen's kappa measures agreement between two raters, such as a judge model and a human, after "
         "removing the agreement expected by chance: 0 is chance level, 1 is full agreement."],
        example="""
from sklearn.metrics import (accuracy_score,
    balanced_accuracy_score, matthews_corrcoef)
y_true = [0] * 90 + [1] * 10
lazy = [0] * 100                  # always says 0
real = [0] * 86 + [1] * 4 + [1] * 6 + [0] * 4
for p in (lazy, real):
    print(accuracy_score(y_true, p),
          round(balanced_accuracy_score(y_true, p), 2),
          round(matthews_corrcoef(y_true, p), 2))
# 0.9 0.5 0.0
# 0.92 0.78 0.56
""",
        trap="Taking high raw agreement as proof that two raters agree. If 94% of answers are 'good', two "
             "raters who mostly say 'good' agree about 90% of the time by chance alone. Kappa removes that "
             "chance agreement."),
}

CM = """
                 predicted 0   predicted 1
 actual 0  (row)     TN            FP
 actual 1  (row)     FN            TP

 sklearn: rows = actual, columns = predicted,
 labels in sorted order -> ravel() = tn, fp, fn, tp
"""

QUESTIONS = [
    # ------------------------------------------------------------------ confusion-matrix
    mcq("A covid test says 'positive' but the person is actually healthy. Which cell of the confusion matrix is that?",
        ["False positive (FP)", "False negative (FN)", "True positive (TP)", "True negative (TN)"], 0,
        "The second word is what the model SAID; the first word is whether it was right.",
        "The model said positive and was wrong, so it is a false positive. A false negative is the opposite: said negative, actually sick.",
        analogy="A smoke alarm going off when you are only making toast is a false positive.",
        topic="confusion-matrix", level=1),
    out("from sklearn.metrics import confusion_matrix\ny_true = [0, 1, 1, 0, 1]\ny_pred = [0, 1, 0, 0, 1]\nprint(confusion_matrix(y_true, y_pred))",
        ["[[2 0]\n [1 2]]", "[[2 1]\n [0 2]]", "[[2 0]\n [2 1]]", "[[2 1]\n [2 0]]"], 0,
        "Rows are the TRUE labels, columns the PREDICTED labels.",
        "Row 0 (actual 0): both predicted 0 -> [2 0]. Row 1 (actual 1): one predicted 0, two predicted 1 -> [1 2].",
        diagram=CM, topic="confusion-matrix", level=1),
    fill("A confusion matrix for a yes/no classifier has ____ cells.", "4",
         "Two possible truths times two possible predictions.",
         "2 actual classes x 2 predicted classes = 4 cells: TP, FP, FN, TN.",
         topic="confusion-matrix", level=1),
    out("from sklearn.metrics import confusion_matrix\ny_true = [1, 1, 0, 0, 0, 1]\ny_pred = [1, 0, 0, 1, 0, 1]\ntn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()\nprint(tn, fp, fn, tp)",
        ["2 1 1 2", "2 1 2 1", "2 2 1 1", "1 2 2 1"], 0,
        "ravel() reads the 2x2 matrix row by row: [[tn, fp], [fn, tp]].",
        "Actual 0s at positions 2,3,4: predicted 0,1,0 -> tn=2, fp=1. Actual 1s at 0,1,5: predicted 1,0,1 -> fn=1, tp=2.",
        topic="confusion-matrix", level=2),
    out("from sklearn.metrics import confusion_matrix\ny_true = [1, 1, 0, 0, 0, 1]\ny_pred = [1, 0, 0, 1, 0, 1]\nprint(confusion_matrix(y_true, y_pred, labels=[1, 0]))",
        ["[[2 1]\n [1 2]]", "[[2 1]\n [1 2]] but rows are predicted", "[[2 1]\n [2 1]]", "[[1 2]\n [2 1]]"], 0,
        "labels= sets the ORDER of rows and columns. Now class 1 comes first.",
        "With labels=[1, 0] the top-left cell is TP (2), then FN (1); bottom row is FP (1), TN (2). Same counts, different positions, so ravel() no longer gives tn, fp, fn, tp.",
        topic="confusion-matrix", level=3),
    out("from sklearn.metrics import confusion_matrix\ny_true = ['spam', 'ham', 'spam', 'ham']\ny_pred = ['spam', 'spam', 'spam', 'ham']\nprint(confusion_matrix(y_true, y_pred)[0])",
        ["[1 1]", "[2 0]", "[0 2]", "[1 0]"], 0,
        "String labels are sorted alphabetically to decide the order.",
        "'ham' < 'spam', so row 0 is actual ham: one predicted ham, one predicted spam -> [1 1]. If you assumed 'spam' is row 0 you would read [2 0].",
        topic="confusion-matrix", level=2),

    # ------------------------------------------------------------------ core-rates
    mcq("Accuracy is:",
        ["(TP + TN) / all predictions",
         "TP / all predicted positives",
         "TP / all actual positives",
         "TN / all actual negatives"], 0,
        "It treats both kinds of right answer the same.",
        "Accuracy counts every correct answer (both kinds) over the total. The others are precision, recall and specificity.",
        topic="core-rates", level=1),
    mcq("Specificity measures:",
        ["Of all actual negatives, the share called negative",
         "Of all actual positives, the share called positive",
         "Of all predicted negatives, the share that is negative",
         "Of all predicted positives, the share that is positive"], 0,
        "For a medical test, does it look at the sick people or the healthy ones?",
        "Specificity = TN / (TN + FP). A test with high specificity rarely raises a false alarm on healthy people.",
        topic="core-rates", level=1),
    fill("In medicine, recall is usually called ____.", "sensitivity",
         "Sensitivity and specificity are the medical pair.",
         "Recall = sensitivity = true positive rate = TP / (TP + FN).",
         topic="core-rates", level=1),
    tf("Precision and recall have the same numerator (TP) but different denominators.", True,
       "Write both formulas side by side.",
       "Precision = TP / (TP + FP) divides by what you predicted positive; recall = TP / (TP + FN) divides by what is actually positive.",
       topic="core-rates", level=1),
    out("from sklearn.metrics import precision_score, recall_score\ny_true = [1, 0, 1, 1, 0, 0, 1, 0]\ny_pred = [1, 1, 1, 0, 0, 0, 0, 0]\nprint(round(precision_score(y_true, y_pred), 2), round(recall_score(y_true, y_pred), 2))",
        ["0.67 0.5", "0.5 0.67", "0.67 0.67", "0.75 0.5"], 0,
        "Count TP, FP and FN first.",
        "TP = 2 (positions 0, 2), FP = 1 (position 1), FN = 2 (positions 3, 6). Precision = 2/3 = 0.67, recall = 2/4 = 0.5.",
        diagram=CM,
        topic="core-rates", level=2),
    out("from sklearn.metrics import recall_score, precision_score\ny_true = [1, 0, 0, 0, 1]\ny_pred = [1, 1, 1, 1, 1]\nprint(recall_score(y_true, y_pred), precision_score(y_true, y_pred))",
        ["1.0 0.4", "0.4 1.0", "1.0 1.0", "0.4 0.4"], 0,
        "Saying 'yes' to everything can never miss a positive.",
        "Predict-all-positive gives recall 1.0 (no FN) but precision 2/5 = 0.4. This is why recall alone is easy to game.",
        topic="core-rates", level=2),
    out("from sklearn.metrics import precision_score\ny_true = [1, 0, 1]\ny_pred = [0, 0, 0]\nprint(precision_score(y_true, y_pred, zero_division=0))",
        ["0.0", "1.0", "nan", "ZeroDivisionError"], 0,
        "No positive predictions means TP + FP = 0.",
        "Precision is 0/0 here. sklearn does not crash; it returns the zero_division value (0.0 here; the default also returns 0.0 but warns).",
        topic="core-rates", level=2),
    out("from sklearn.metrics import recall_score\ny_true = [0, 0, 1, 0, 1]\ny_pred = [0, 1, 1, 0, 0]\nprint(round(recall_score(y_true, y_pred, pos_label=0), 2))",
        ["0.67", "0.5", "0.33", "1.0"], 0,
        "pos_label=0 makes class 0 the 'positive' class.",
        "Recall of class 0 is specificity: actual 0s at 0, 1, 3; correctly predicted 0 at 0 and 3 -> 2/3 = 0.67. sklearn has no specificity_score; this is the usual trick.",
        topic="core-rates", level=3),
    mcq("A model reports 98% accuracy on a dataset where 98% of rows are class 0. What is the most likely story?",
        ["It predicts class 0 for nearly every row",
         "It has learned both classes equally well",
         "It has overfitted and needs fewer epochs",
         "It has seen test rows and needs a new split"], 0,
        "Compare it with the dumbest possible model.",
        "A constant 'always 0' model also scores 98%. Accuracy only means something next to the majority-class baseline; check recall on class 1 to see whether the model learned anything.",
        topic="core-rates", level=2),
    mcq("Which pair of metrics does NOT change if you add 1,000,000 extra easy true negatives to the test set?",
        ["Precision and recall", "Accuracy and specificity", "Accuracy and recall", "Specificity and false positive rate"], 0,
        "Which formulas contain TN?",
        "Precision = TP/(TP+FP) and recall = TP/(TP+FN) never use TN. Accuracy, specificity and FPR all include TN, so a flood of easy negatives inflates them.",
        topic="core-rates", level=3),

    # ------------------------------------------------------------------ f-scores
    mcq("Why use the F1 score instead of just averaging precision and recall?",
        ["It is high only when both of them are high",
         "It is high when at least one of them is high",
         "It counts true negatives, which the average ignores",
         "It counts large classes more, which is fairer"], 0,
        "Think of a model with precision 1.0 and recall 0.0.",
        "F1 is the harmonic mean. P = 1.0, R = 0.0 gives a normal average of 0.5 but F1 = 0, which is the honest verdict.",
        topic="f-scores", level=1),
    out("p, r = 1.0, 0.1\nf1 = 2 * p * r / (p + r)\nprint(round(f1, 2), round((p + r) / 2, 2))",
        ["0.18 0.55", "0.55 0.18", "0.1 0.55", "0.18 0.18"], 0,
        "The harmonic mean sits close to the SMALLER number.",
        "F1 = 2 * 1.0 * 0.1 / 1.1 = 0.18, while the plain mean is 0.55. F1 punishes the weak side.",
        topic="f-scores", level=2),
    mcq("In F-beta, what does choosing beta = 2 do?",
        ["Weights recall more than precision", "Weights precision more than recall", "Doubles the F1 score", "Uses squared errors"], 0,
        "Beta says how many times as important one of the two metrics is.",
        "F-beta treats recall as beta times as important as precision. F2 suits screening (misses are costly); F0.5 suits cases where false alarms are costly.",
        topic="f-scores", level=2),
    out("from sklearn.metrics import fbeta_score, f1_score\ny_true = [1, 1, 1, 1, 0, 0]\ny_pred = [1, 0, 0, 0, 0, 0]\nprint(round(f1_score(y_true, y_pred), 2), round(fbeta_score(y_true, y_pred, beta=2), 2), round(fbeta_score(y_true, y_pred, beta=0.5), 2))",
        ["0.4 0.29 0.62", "0.4 0.62 0.29", "0.4 0.4 0.4", "0.29 0.4 0.62"], 0,
        "Precision is 1.0 and recall is 0.25 here. Which beta favours the bad one?",
        "P = 1.0, R = 0.25. F1 = 0.4. F2 leans on the poor recall -> 0.29; F0.5 leans on the perfect precision -> 0.62.",
        diagram="""
 F_beta = (1 + b^2) * P * R / (b^2 * P + R)
   b = 0.5  precision matters more
   b = 1    balanced (F1)
   b = 2    recall matters more
""",
        topic="f-scores", level=3),
    tf("The F1 score ignores true negatives completely.", True,
       "Look at the formula 2TP / (2TP + FP + FN).",
       "F1 = 2TP / (2TP + FP + FN): no TN anywhere. Good for rare positives, but it also means F1 says nothing about how well negatives are handled.",
       topic="f-scores", level=3),
    out("from sklearn.metrics import f1_score\ny_true = [1, 1, 1, 1, 0, 0]\ny_pred = [1, 1, 1, 0, 1, 0]\nprint(round(f1_score(y_true, y_pred, pos_label=1), 2), round(f1_score(y_true, y_pred, pos_label=0), 2))",
        ["0.75 0.5", "0.75 0.75", "0.5 0.75", "0.67 0.67"], 0,
        "F1 depends on which class you call 'positive'.",
        "Class 1: TP=3, FP=1, FN=1 -> F1 = 0.75. Class 0: TP=1, FP=1, FN=1 -> 0.5. Same predictions, different F1, so always state the positive class.",
        topic="f-scores", level=4),
    fill("F1 written with counts only: F1 = 2TP / (2TP + FP + ____).", "FN",
         "The two kinds of error both appear in the denominator.",
         "F1 = 2TP / (2TP + FP + FN). It equals the harmonic mean of precision and recall.",
         topic="f-scores", level=2),

    # ------------------------------------------------------------------ thresholds
    mcq("A logistic regression outputs a probability of 0.62 for 'spam'. With sklearn's default .predict(), what label does it give?",
        ["Spam (1), because the cut-off is 0.5",
         "Not spam (0), because the cut-off is 0.7",
         "Neither: it returns the probability 0.62",
         "Either one: it draws spam with chance 0.62"], 0,
        "The default threshold for a binary probabilistic classifier.",
        "predict() for logistic regression labels a row positive when its probability is above 0.5 (decision value above 0). 0.62 > 0.5, so spam.",
        topic="thresholds", level=1),
    mcq("You raise the decision threshold from 0.5 to 0.9. What usually happens?",
        ["Precision goes up, recall goes down",
         "Precision goes down, recall goes up",
         "Both precision and recall go up",
         "Both precision and recall go down"], 0,
        "Which rows would still be flagged, and which would now slip through?",
        "A stricter threshold flags fewer items: usually fewer false alarms per flag (precision up) but more missed positives (recall down). That is the precision-recall trade-off.",
        diagram="""
 threshold:   0.1 ......... 0.5 ......... 0.9
 flagged:     many                          few
 recall:      high  ------------------->  low
 precision:   low   ------------------->  high (usually)
""",
        topic="thresholds", level=2),
    out("import numpy as np\nfrom sklearn.metrics import recall_score\ny = np.array([1, 1, 0, 1, 0])\np = np.array([0.9, 0.4, 0.35, 0.2, 0.1])\nfor t in (0.5, 0.3):\n    print(t, round(recall_score(y, (p >= t).astype(int)), 2))",
        ["0.5 0.33\n0.3 0.67", "0.5 0.67\n0.3 0.33", "0.5 0.33\n0.3 1.0", "0.5 0.5\n0.3 0.67"], 0,
        "At each threshold, count how many of the three real positives are flagged.",
        "At 0.5 only the 0.9 positive is caught: 1/3. At 0.3 the 0.4 positive joins: 2/3 (the 0.2 positive is still missed).",
        topic="thresholds", level=2),
    tf("As you raise the threshold, recall can never go up.", True,
       "Raising the threshold only ever removes items from the 'positive' pile.",
       "Recall's denominator (all actual positives) is fixed and TP can only shrink, so recall is non-increasing. Precision, by contrast, can wobble up and down.",
       topic="thresholds", level=3),
    tf("As you raise the threshold, precision always goes up or stays the same.", False,
       "What if the next item you drop is a true positive?",
       "Precision is not monotonic. Dropping a high-scored TP while keeping FPs can lower it. That is why a PR curve zig-zags.",
       topic="thresholds", level=3),
    mcq("You pick the threshold that maximises F1 on the TEST set and report that F1. What is wrong?",
        ["The threshold was tuned on the test set, so F1 is inflated",
         "The threshold was tuned on the test set, so F1 is too low",
         "The threshold should come from the training set instead",
         "The threshold can't be chosen with F1, only with accuracy"], 0,
        "What did the test set help to decide?",
        "Choose the threshold on a validation set (or with cross-validation), then report on an untouched test set. Training-set thresholds are biased too, because training scores are over-confident.",
        analogy="Like tuning your code until a specific hidden test passes, then calling it 'tested'.",
        topic="thresholds", level=3),
    out("import numpy as np\nfrom sklearn.metrics import precision_recall_curve\ny = [0, 1, 0, 1, 1]\ns = [0.1, 0.3, 0.4, 0.6, 0.8]\nprec, rec, thr = precision_recall_curve(y, s)\nok = rec[:-1] >= 0.99\nprint(thr[ok].max(), round(prec[:-1][ok].max(), 2))",
        ["0.3 0.75", "0.6 1.0", "0.1 0.6", "0.4 0.67"], 0,
        "To keep recall 1.0 you must flag every positive, including the lowest-scored one.",
        "The lowest positive score is 0.3, so the highest threshold with recall 1.0 is 0.3; it flags 0.3, 0.4, 0.6, 0.8 -> 3 TP, 1 FP -> precision 0.75.",
        topic="thresholds", level=3),
    mcq("sklearn's SVC(probability=True).predict(X) and (predict_proba(X)[:, 1] > 0.5) can disagree for some rows. Why?",
        ["The probabilities come from a separate sigmoid fit",
         "The probabilities come from a separate random forest",
         "The labels come from a cut-off at 0.6 instead of 0.5",
         "The labels come from a vote of several smaller SVMs"], 0,
        "An SVM has no probabilities of its own. How does it get them?",
        "predict uses the sign of the decision function. For the probabilities, SVC fits a sigmoid (Platt scaling) on cross-validated decision values. That mapping is not forced to cross 0.5 exactly where the decision value crosses 0, so labels can differ near the boundary.",
        topic="thresholds", level=4),

    # ------------------------------------------------------------------ roc-auc
    mcq("A model's ROC AUC is 0.5. What does that mean?",
        ["It ranks positives above negatives no better than chance",
         "It ranks each positive below every one of the negatives",
         "It labels half of the rows correctly at any threshold",
         "It labels each row as positive, whatever its features are"], 0,
        "What kind of scores would trace the diagonal of the ROC plot?",
        "AUC 0.5 = random ranking. 1.0 = every positive scored above every negative. Note it is not the same as 50% accuracy.",
        topic="roc-auc", level=1),
    tf("An ROC curve plots the true positive rate (recall) against the false positive rate as the threshold moves.", True,
       "Y axis: how many positives caught. X axis: how many negatives falsely flagged.",
       "Each threshold gives one (FPR, TPR) point; sweeping the threshold traces the curve from (0, 0) to (1, 1).",
       diagram="""
 TPR 1 |     ____----
       |   /      .
       |  /    .   <- random: diagonal, AUC 0.5
       | /  .
       |/.
     0 +------------- FPR
       0            1
""",
       topic="roc-auc", level=1),
    out("from sklearn.metrics import roc_auc_score\ny = [0, 0, 1, 1]\ns = [0.1, 0.4, 0.35, 0.8]\nprint(roc_auc_score(y, s))",
        ["0.75", "0.5", "1.0", "0.875"], 0,
        "Compare every (positive, negative) pair: is the positive scored higher?",
        "Pairs: (0.35 vs 0.1) yes, (0.35 vs 0.4) no, (0.8 vs 0.1) yes, (0.8 vs 0.4) yes -> 3 of 4 = 0.75.",
        topic="roc-auc", level=2),
    mcq("What is the cleanest plain-English meaning of ROC AUC?",
        ["The chance that a random positive outscores a random negative",
         "The chance that a random row gets the right label at 0.5",
         "The chance that a row flagged as positive really is positive",
         "The chance that a random positive gets a score above 0.5"], 0,
        "It stays the same if you divide all the scores by 10.",
        "AUC equals the chance that the model ranks a randomly chosen positive above a randomly chosen negative (ties count half).",
        topic="roc-auc", level=2),
    out("from sklearn.metrics import roc_auc_score\ny = [0, 0, 1, 1]\ns = [0.9, 0.8, 0.2, 0.1]\nprint(roc_auc_score(y, s), roc_auc_score(y, [1 - v for v in s]))",
        ["0.0 1.0", "0.5 0.5", "1.0 0.0", "0.0 0.0"], 0,
        "Every positive is scored BELOW every negative.",
        "AUC 0.0 means perfectly backwards. Flip the scores and you get 1.0. An AUC well below 0.5 means real signal with the sign inverted (often a label mix-up).",
        topic="roc-auc", level=3),
    out("import numpy as np\nfrom sklearn.metrics import roc_auc_score\ny = [0, 1, 0, 1, 1]\ns = np.array([0.2, 0.7, 0.4, 0.3, 0.9])\nprint(round(roc_auc_score(y, s), 3), round(roc_auc_score(y, s ** 5), 3))",
        ["0.833 0.833", "0.833 0.5", "0.833 0.402", "0.5 0.833"], 0,
        "s ** 5 changes the values but not their order.",
        "AUC only uses the ranking of scores, so any increasing transform gives the same AUC. That is also why AUC says nothing about whether probabilities are calibrated.",
        topic="roc-auc", level=3),
    out("from sklearn.metrics import roc_auc_score\ny = [0, 1, 0, 1, 1]\nprobs = [0.2, 0.7, 0.1, 0.3, 0.9]\nlabels = [0, 1, 0, 0, 1]   # = probs thresholded at 0.5\nprint(round(roc_auc_score(y, probs), 3), round(roc_auc_score(y, labels), 3))",
        ["1.0 0.833", "1.0 1.0", "0.833 1.0", "1.0 0.667"], 0,
        "Hard 0/1 labels squash the ranking into two buckets; ties count half.",
        "The probabilities rank every positive above every negative: AUC 1.0. The hard labels tie the 0.3 positive with the negatives, dropping AUC to 0.833. Pass predict_proba(X)[:, 1] to roc_auc_score, not predict(X).",
        topic="roc-auc", level=3),
    out("from sklearn.metrics import roc_auc_score\nprint(roc_auc_score([0, 1, 0, 1], [0.5, 0.5, 0.2, 0.9]))",
        ["0.875", "0.75", "1.0", "0.5"], 0,
        "A tie between a positive and a negative counts as half a win.",
        "Pairs (pos vs neg): 0.5 vs 0.5 tie = 0.5, 0.5 vs 0.2 = 1, 0.9 vs 0.5 = 1, 0.9 vs 0.2 = 1 -> 3.5 / 4 = 0.875.",
        topic="roc-auc", level=4),
    mcq("Model A has ROC AUC 0.95. Which statement is safe?",
        ["Its ranking is good; its probabilities may be far off",
         "Its ranking may be poor; its probabilities are good",
         "Its ranking is good; its accuracy is about 95%",
         "Its ranking may be poor; its accuracy is about 95%"], 0,
        "What happens to AUC if you divide every score by 10?",
        "AUC 0.95 means a random positive outscores a random negative 95% of the time, which is not 95% accuracy. AUC is unchanged by any rescaling that keeps the order of the scores, so it cannot vouch for calibration. It also averages over all thresholds, including ones you will never use, so accuracy or precision at your threshold may still be poor.",
        topic="roc-auc", level=4),

    # ------------------------------------------------------------------ pr-curve
    mcq("On a PR curve (precision vs recall), what does a random classifier score?",
        ["A flat line at the share of positives in the data",
         "A flat line at precision 0.5, whatever the data is",
         "A diagonal line from (0, 0) up to (1, 1), as in ROC",
         "A falling line from precision 1 down to precision 0"], 0,
        "If you flag at random, how often is a flagged item really positive?",
        "Random flagging has precision equal to prevalence. With 1% positives the random baseline AP is about 0.01, not 0.5, so a PR-AUC of 0.3 can be a big win.",
        topic="pr-curve", level=2),
    mcq("Fraud: 1,000 frauds and 1,000,000 normal transactions. The model catches 900 frauds and wrongly flags 9,000 normal ones. Which is true?",
        ["FPR is about 0.9%, and precision is about 9%",
         "FPR is about 9%, and precision is about 0.9%",
         "FPR is about 0.9%, and precision is about 90%",
         "FPR is about 10%, and precision is about 90%"], 0,
        "Which total does each metric divide by?",
        "FPR = 9,000 / 1,000,000 = 0.009 and TPR = 0.9: a near-perfect ROC point. Precision = 900 / 9,900 = 0.09: 10 of every 11 alerts are false. (900 / 1,000 = 90% is recall.) This is why PR beats ROC under heavy imbalance.",
        diagram="""
               pred fraud   pred normal
 actual fraud      900          100
 actual normal   9,000      991,000

 FPR       = 9,000 / 1,000,000 = 0.009  (ROC: looks great)
 precision =   900 /     9,900 = 0.09   (PR: the truth)
""",
        topic="pr-curve", level=3),
    out("from sklearn.metrics import average_precision_score\ny = [0, 0, 1, 1]\ns = [0.1, 0.4, 0.35, 0.8]\nprint(round(average_precision_score(y, s), 2))",
        ["0.83", "0.75", "0.67", "1.0"], 0,
        "Sort by score; AP = sum of (recall step) x (precision at that step).",
        "Ranked: 0.8 (pos): P=1, R=0.5. 0.4 (neg). 0.35 (pos): P=2/3, R=1. AP = 0.5*1 + 0.5*0.667 = 0.83.",
        topic="pr-curve", level=3),
    tf("Average precision in sklearn is NOT the same as the trapezoid area under the PR curve; it uses step-wise sums because straight-line interpolation in PR space is too optimistic.", True,
       "Check what sklearn's docs say about auc(recall, precision).",
       "AP = sum (R_n - R_{n-1}) * P_n. Linear interpolation between PR points overstates the area, so auc(recall, precision) is usually a bit higher than AP.",
       topic="pr-curve", level=4),
    mcq("Two models on a dataset with 0.5% positives: ROC AUC 0.97 vs 0.98, PR AUC 0.20 vs 0.45. What should you conclude?",
        ["The second is much better at the top of the ranking",
         "The second is only slightly better, as ROC AUC shows",
         "The first is better, as its two scores differ more",
         "The two are equal, as both ROC AUCs are above 0.95"], 0,
        "With 0.5% positives, how many false alarms is an FPR of 1%?",
        "With huge numbers of negatives, small FPR changes are many false alarms. PR AUC exposes that: the second model's alerts are far more often real.",
        topic="pr-curve", level=4),

    # ------------------------------------------------------------------ probabilistic
    mcq("Log loss (cross-entropy) mostly punishes which kind of prediction?",
        ["Confident wrong ones, like 0.99 spam for a real email",
         "Unsure ones, like 0.50 spam for a real email",
         "Confident right ones, like 0.01 spam for a real email",
         "Slightly wrong ones, like 0.55 spam for a real email"], 0,
        "Compare -log(p) for p = 0.5 and p = 0.01.",
        "Log loss = -mean(log p_true_class). Being 99% sure of the wrong answer costs a lot; being unsure costs a moderate amount.",
        topic="probabilistic", level=1),
    out("from sklearn.metrics import log_loss\nprint(round(log_loss([1, 0], [0.9, 0.2]), 3))",
        ["0.164", "0.15", "0.329", "0.105"], 0,
        "Probabilities given are for class 1; the true class of row 2 is 0, so use 1 - 0.2.",
        "-(ln 0.9 + ln 0.8) / 2 = (0.105 + 0.223) / 2 = 0.164.",
        topic="probabilistic", level=2),
    tf("Two models with exactly the same accuracy can have very different log loss.", True,
       "Accuracy only looks at which side of 0.5 the probability lands.",
       "0.51 and 0.99 both count as 'correct' for accuracy, but log loss rewards the confident correct one and heavily punishes confident mistakes.",
       topic="probabilistic", level=2),
    out("from sklearn.metrics import log_loss\nprint(round(log_loss([1], [0.01], labels=[0, 1]), 2), round(log_loss([1], [0.5], labels=[0, 1]), 2))",
        ["4.61 0.69", "0.99 0.5", "4.61 0.5", "2.0 0.69"], 0,
        "-ln(0.01) and -ln(0.5).",
        "Being 99% sure of the wrong class costs 4.61; a shrug (0.5) costs only 0.69. One confident mistake can outweigh dozens of good predictions.",
        topic="probabilistic", level=3),
    mcq("A model is 'well calibrated' when:",
        ["Of the rows it scores near 0.8, about 80% are positive",
         "Of the rows it labels positive, about 80% are positive",
         "Of the positive rows, about 80% get a score above 0.5",
         "Of all the rows it scores, about 80% get the right label"], 0,
        "Do the probabilities mean what they say?",
        "Calibration is about honesty of the numbers. Check it with a reliability diagram (calibration_curve): predicted probability vs observed frequency.",
        diagram="""
 observed |          /  <- perfect: diagonal
 fraction |       / .
          |    /  .   <- over-confident model
          | / .        (says 0.9, right 70%)
          +------------ predicted probability
""",
        topic="probabilistic", level=3),
    mcq("You trained with class_weight='balanced' (or undersampled the majority class). What happens to predict_proba?",
        ["It gives the rare class probabilities that are too high",
         "It gives the rare class probabilities that are too low",
         "It gives the same probabilities, but training is faster",
         "It gives better calibrated probabilities for both classes"], 0,
        "You changed the class balance the model saw.",
        "Reweighting is like training on a world where the rare class is common, so its scores are inflated and no longer match real-world rates. Ranking (AUC) can be fine, but use CalibratedClassifierCV or a prior correction before quoting probabilities.",
        topic="probabilistic", level=4),
    mcq("Platt (sigmoid) scaling vs isotonic regression for calibration: which is the right trade-off?",
        ["Isotonic is more flexible; sigmoid is safer on few rows",
         "Sigmoid is more flexible; isotonic is safer on few rows",
         "Isotonic fits a straight line; sigmoid fits a step function",
         "Sigmoid needs true labels; isotonic needs only the scores"], 0,
        "How many numbers does each method have to learn?",
        "Sigmoid fits just slope and offset, so it is stable on small data. Isotonic fits any monotonic step function: better with thousands of rows, overfits with hundreds.",
        topic="probabilistic", level=4),
    out("from sklearn.metrics import brier_score_loss\nprint(round(brier_score_loss([1, 0, 1], [0.8, 0.3, 0.6]), 3))",
        ["0.097", "0.29", "0.311", "0.2"], 0,
        "Brier = mean of (probability - actual)^2.",
        "((0.2)^2 + (0.3)^2 + (0.4)^2) / 3 = (0.04 + 0.09 + 0.16) / 3 = 0.097. Lower is better; it is MSE applied to probabilities.",
        topic="probabilistic", level=3),

    # ------------------------------------------------------------------ multiclass
    mcq("Macro-averaged F1 for a 3-class problem means:",
        ["Compute F1 per class, then take the plain average",
         "Compute F1 per class, then weight by class size",
         "Pool TP, FP and FN over classes, then compute F1",
         "Compute F1 per class, then keep the lowest one"], 0,
        "How much should a class with only 10 rows count?",
        "Macro treats a 10-row class the same as a 10,000-row class. Micro pools counts; weighted averages per-class F1 by support.",
        topic="multiclass", level=2),
    out("from sklearn.metrics import f1_score, accuracy_score\ny_true = [0, 1, 2, 2, 1, 0]\ny_pred = [0, 2, 2, 2, 1, 1]\nprint(round(f1_score(y_true, y_pred, average='micro'), 3), round(accuracy_score(y_true, y_pred), 3))",
        ["0.667 0.667", "0.667 0.5", "0.6 0.667", "0.722 0.667"], 0,
        "In single-label multiclass, every wrong prediction is one FP (for one class) and one FN (for another).",
        "Micro F1 pools the counts, and for single-label multiclass it equals accuracy: 4 correct of 6 = 0.667.",
        topic="multiclass", level=2),
    out("from sklearn.metrics import f1_score\ny_true = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]\ny_pred = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]\nm = f1_score(y_true, y_pred, average='macro', zero_division=0)\nw = f1_score(y_true, y_pred, average='weighted', zero_division=0)\nprint(round(m, 2), round(w, 2))",
        ["0.44 0.71", "0.71 0.44", "0.89 0.89", "0.44 0.44"], 0,
        "Class 0 F1 = 16/18; class 1 F1 = 0. Weighted uses 8 and 2 as weights.",
        "Macro = (0.889 + 0) / 2 = 0.44: the missed rare class drags it down. Weighted = 0.8 * 0.889 + 0.2 * 0 = 0.71: the big class hides the failure.",
        diagram="""
 class  support  F1
   0       8     0.889
   1       2     0.0
 macro    = (0.889 + 0.0) / 2         = 0.44
 weighted = (8*0.889 + 2*0.0) / 10    = 0.71
""",
        topic="multiclass", level=3),
    out("from sklearn.metrics import f1_score\ny_true = [0, 1, 2, 1]\ny_pred = [0, 1, 1, 1]\nprint(f1_score(y_true, y_pred))",
        ["ValueError", "0.75", "0.667", "[1.  0.8 0. ]"], 0,
        "The default is average='binary'.",
        "With 3 classes and the default average='binary', sklearn raises ValueError asking you to choose an average (micro, macro, weighted, or None).",
        topic="multiclass", level=3),
    mcq("A support-ticket classifier has 20 categories; 3 rare ones are legal complaints you must never miss. Which headline number fits best?",
        ["Macro F1, plus recall on each rare category",
         "Micro F1, plus recall over all the tickets",
         "Weighted F1, plus the F1 of the largest category",
         "Accuracy, plus the share of tickets per category"], 0,
        "How much does a category with 10 tickets count in each average?",
        "Micro, weighted and accuracy are dominated by big classes. Macro gives each category equal weight, and per-class recall for the critical ones makes the requirement explicit.",
        topic="multiclass", level=4),
    fill("To get one F1 per class (no averaging) from sklearn, pass average=____.", "None",
         "Python's 'nothing' value.",
         "f1_score(y_true, y_pred, average=None) returns an array with one F1 per class; classification_report shows them as a table.",
         topic="multiclass", level=2),

    # ------------------------------------------------------------------ regression
    mcq("A house-price model has MAE = 20,000. In plain words:",
        ["Its predictions are off by 20,000 on average",
         "Its predictions are 20,000 too high on average",
         "Its predictions are off by 20,000 at the most",
         "Its predictions are wrong for 20,000 houses"], 0,
        "MAE = Mean Absolute Error, in the same units as the target.",
        "MAE averages |actual - predicted|, so misses in both directions count and nothing is said about the direction or the largest miss. It is easy to explain to a business person: 'typically off by 20k'.",
        topic="regression", level=1),
    tf("RMSE is in the same units as the target (e.g. rupees), but MSE is in squared units.", True,
       "The 'R' undoes the square.",
       "MSE averages squared errors (rupees squared). RMSE = sqrt(MSE) brings it back to rupees, which is why RMSE is easier to read.",
       topic="regression", level=1),
    out("import numpy as np\ny = np.array([3.0, 5.0, 2.0])\np = np.array([2.0, 7.0, -1.0])\ne = y - p\nprint(np.abs(e).mean(), round((e ** 2).mean(), 3), round(np.sqrt((e ** 2).mean()), 2))",
        ["2.0 4.667 2.16", "2.0 4.667 2.0", "0.667 4.667 2.16", "2.0 14.0 3.74"], 0,
        "Errors are 1, -2, 3.",
        "MAE = (1 + 2 + 3) / 3 = 2.0. MSE = (1 + 4 + 9) / 3 = 4.667. RMSE = sqrt(4.667) = 2.16.",
        topic="regression", level=2),
    mcq("Errors of [1, 1, 1, 1, 10]. Which metric is pulled up the most by the single big miss?",
        ["MSE / RMSE", "MAE", "Median absolute error", "They are all affected equally"], 0,
        "Compute each metric with and without the 10.",
        "MSE squares errors, so one large error dominates (MSE = 20.8 vs MAE = 2.8). Use MAE when outliers shouldn't dominate, RMSE when big misses are truly worse.",
        topic="regression", level=2),
    out("from sklearn.metrics import r2_score\ny = [2, 4, 6, 8]\nprint(r2_score(y, [5, 5, 5, 5]), r2_score(y, [2, 4, 6, 8]))",
        ["0.0 1.0", "0.5 1.0", "-1.0 1.0", "0.0 0.0"], 0,
        "R² compares your model with always predicting the mean (5 here).",
        "R² = 1 - SS_res / SS_tot. Predicting the mean exactly gives 0.0; perfect predictions give 1.0.",
        diagram="""
 R2 = 1 - (your squared errors) / (squared errors of "always mean")

   1.0  perfect
   0.0  no better than predicting the mean
  < 0   worse than predicting the mean
""",
        topic="regression", level=2),
    out("from sklearn.metrics import r2_score\nprint(r2_score([1, 2, 3], [3, 2, 1]))",
        ["-3.0", "0.0", "-1.0", "ValueError"], 0,
        "R² is not a square of anything here; it can go below zero.",
        "SS_res = 4 + 0 + 4 = 8, SS_tot = 1 + 0 + 1 = 2, so R² = 1 - 8/2 = -3.0. Negative R² means worse than predicting the mean.",
        topic="regression", level=3),
    out("from sklearn.metrics import mean_absolute_percentage_error as mape\nprint(round(mape([100, 1], [110, 2]), 2))",
        ["0.55", "0.1", "5.5", "0.36"], 0,
        "sklearn returns a fraction, not a percentage. Compute each row's |error| / |actual|.",
        "Row 1: 10/100 = 0.1. Row 2: 1/1 = 1.0. Mean = 0.55. An error of 1 on a tiny actual dominates an error of 10 on a big one; at actual 0 MAPE explodes.",
        diagram="""
 actual  pred  |err|  |err|/actual
   100    110    10      0.10
     1      2     1      1.00   <- tiny actual dominates
 MAPE = (0.10 + 1.00) / 2 = 0.55
""",
        topic="regression", level=3),
    mcq("You must predict one constant for every row. Which constant minimises MAE, and which minimises MSE?",
        ["MAE: the median; MSE: the mean", "MAE: the mean; MSE: the median", "Both: the mean", "Both: the mode"], 0,
        "Which summary is robust to outliers?",
        "The median minimises total absolute distance; the mean minimises total squared distance. So a model trained on MAE predicts conditional medians, one trained on MSE predicts conditional means.",
        topic="regression", level=4),
    tf("Adding a useless random feature to a linear regression can raise training R² but never lower it.", True,
       "OLS can always set the new coefficient to 0.",
       "In-sample R² never drops when features are added, which is why adjusted R² and a held-out test R² exist. Test R² can drop (and go negative).",
       topic="regression", level=4),

    # ------------------------------------------------------------------ ranking
    mcq("A RAG retriever returns 5 chunks for a question; 2 of them are relevant. What is precision@5?",
        ["0.4", "2", "0.2", "1.0"], 0,
        "precision@k = relevant items in the top k / k.",
        "2 relevant out of 5 returned = 0.4. It tells you how much junk you are stuffing into the prompt.",
        topic="ranking", level=1),
    out("retrieved = ['d3', 'd1', 'd7', 'd2', 'd9']\nrelevant = {'d1', 'd2', 'd5'}\nk = 3\nhits = sum(d in relevant for d in retrieved[:k])\nprint(round(hits / k, 2), round(hits / len(relevant), 2))",
        ["0.33 0.33", "0.67 0.67", "0.33 0.67", "0.4 0.67"], 0,
        "Only the first 3 retrieved docs count.",
        "Top 3 = d3, d1, d7: one hit (d1). precision@3 = 1/3, recall@3 = 1 of 3 relevant = 1/3. d2 at rank 4 doesn't count.",
        topic="ranking", level=2),
    mcq("For one query the first relevant document appears at rank 3. What is its reciprocal rank?",
        ["1/3", "3", "1/2", "0"], 0,
        "Reciprocal = 1 divided by the rank.",
        "RR = 1/3. MRR is the average of this over many queries. It only cares about the FIRST relevant hit.",
        topic="ranking", level=2),
    out("first_hit = [1, 3, None, 2]   # rank of first relevant doc per query\nrr = [1 / r if r else 0 for r in first_hit]\nprint(round(sum(rr) / len(rr), 3))",
        ["0.458", "0.611", "0.5", "1.833"], 0,
        "A query with no relevant result scores 0, and it still counts in the average.",
        "(1 + 1/3 + 0 + 1/2) / 4 = 1.833 / 4 = 0.458. Dropping the failed query (dividing by 3) gives 0.611, which flatters the system.",
        diagram="""
 query  first hit   1/rank
   q1      1         1.0
   q2      3         0.333
   q3     none       0.0
   q4      2         0.5
 MRR = 1.833 / 4 = 0.458
""",
        topic="ranking", level=3),
    mcq("Why does nDCG suit search better than precision@k?",
        ["It uses graded relevance and rewards a better order",
         "It uses yes/no relevance and ignores the order",
         "It uses only the rank of the first relevant result",
         "It uses only the share of relevant items retrieved"], 0,
        "What would swapping results 1 and 5 do to each metric?",
        "Precision@k treats all hits equally and ignores order inside the top k. nDCG gives highly relevant items more gain, discounts lower ranks (by log2(rank + 1)) and divides by the ideal ordering's DCG so scores lie in 0..1.",
        diagram="""
 rank:      1     2      3      4
 discount: 1/1  1/1.58  1/2   1/2.32   (1 / log2(rank+1))
 DCG  = sum(rel_i * discount_i)
 nDCG = DCG / DCG(ideal order)
""",
        topic="ranking", level=3),
    out("from sklearn.metrics import ndcg_score\ntrue_rel = [[3, 2, 0, 1]]\nscores = [[4, 3, 2, 1]]\nprint(round(ndcg_score(true_rel, scores), 3))",
        ["0.985", "1.0", "0.75", "0.936"], 0,
        "The model's order puts the 0-relevance doc at rank 3, ahead of the 1-relevance doc.",
        "DCG = 3/1 + 2/1.585 + 0/2 + 1/2.322 = 4.693. Ideal order 3, 2, 1, 0 gives 4.762. nDCG = 0.985: a small swap low in the list costs little.",
        topic="ranking", level=4),
    mcq("You evaluate a RAG retriever with recall@10 but your labels only mark ONE known relevant chunk per question, while many other chunks also contain the answer. What goes wrong?",
        ["Good retrievals count as misses, so scores are too low",
         "Bad retrievals count as hits, so scores are too high",
         "Unlabelled chunks are skipped, so scores don't change",
         "Unlabelled chunks are ranked last, so only MRR changes"], 0,
        "How does the metric count a relevant chunk that nobody labelled?",
        "Incomplete relevance labels make good retrievals look like failures. Fixes: label more, pool and judge the top results, or use an LLM/human relevance judge on retrieved chunks.",
        topic="ranking", level=4),
    fill("The retrieval metric that averages 1/rank of the first relevant result over all queries is called ____.", "MRR",
         "Mean ... Rank.",
         "Mean Reciprocal Rank. Good when the user (or the LLM) mostly uses the top hit.",
         topic="ranking", level=2),

    # ------------------------------------------------------------------ choosing
    mcq("Card fraud: a missed fraud costs about 500 dollars; a false alarm (a quick SMS check) costs about 1 dollar. Which metric should you push up?",
        ["Recall on the fraud class",
         "Precision on the fraud class",
         "Recall on the normal class",
         "Accuracy on all transactions"], 0,
        "Which mistake is 500x more expensive?",
        "Missing fraud (FN) is the expensive error, so you favour recall on fraud and tolerate more of the cheap false positives. Recall on the normal class (specificity) and precision would reward fewer false alarms instead.",
        topic="choosing", level=1),
    mcq("What is a 'majority-class baseline'?",
        ["A model that predicts the most common class for each row",
         "A model that is trained on rows of the most common class",
         "A model that most of the teams on a leaderboard have used",
         "A model that predicts each class equally often, at random"], 0,
        "What is the best you can do without looking at the features?",
        "If 90% of emails are not spam, 'always not spam' scores 90% accuracy. Any real model must clearly beat that number.",
        analogy="Like checking your new caching layer is actually faster than no cache at all.",
        topic="choosing", level=1),
    out("from sklearn.dummy import DummyClassifier\nX = [[0], [1], [2], [3], [4]]\ny = [0, 0, 0, 1, 0]\nd = DummyClassifier(strategy='most_frequent').fit(X, y)\nprint(d.predict([[9]]), d.score(X, y))",
        ["[0] 0.8", "[1] 0.2", "[0] 1.0", "[0] 0.0"], 0,
        "It ignores X completely.",
        "most_frequent always predicts 0, so accuracy on this data is 4/5 = 0.8. That 0.8 is the bar your real model must beat.",
        topic="choosing", level=2),
    out("from sklearn.dummy import DummyRegressor\nX = [[1], [2], [3], [4]]\ny = [10, 20, 30, 40]\nd = DummyRegressor(strategy='mean').fit(X, y)\nprint(d.predict([[100]]), d.score(X, y))",
        ["[25.] 0.0", "[1000.] 1.0", "[25.] 1.0", "[40.] 0.0"], 0,
        "It always predicts the training mean. What R² does that give?",
        "The mean of y is 25, predicted for any input. .score() for regressors is R², and predicting the mean scores exactly 0.0.",
        topic="choosing", level=2),
    mcq("A spam filter for a company's inbox: users are furious when a real client email lands in spam, but they tolerate some spam. Which metric matters most?",
        ["Precision on the spam class",
         "Recall on the spam class",
         "Precision on the ham class",
         "Accuracy on all the emails"], 0,
        "Which cell of the confusion matrix is the lost client email in?",
        "The painful error is a real email flagged as spam: a false positive. High precision for 'spam' means when it says spam, it is spam. You accept lower recall (some spam gets through), which is what lowers precision on ham.",
        topic="choosing", level=2),
    out("c_fp, c_fn = 1, 10\nt = c_fp / (c_fp + c_fn)\nprint(round(t, 3))",
        ["0.091", "0.5", "0.909", "0.1"], 0,
        "Flag when the expected cost of NOT flagging (p * c_fn) beats the cost of flagging ((1 - p) * c_fp).",
        "Flag when p * 10 > (1 - p) * 1 -> p > 1/11 = 0.091. With calibrated probabilities and known costs, the best threshold falls out of the cost ratio, not 0.5.",
        diagram="""
 cost if you flag      = (1 - p) * c_fp
 cost if you don't     =      p  * c_fn
 flag when  p > c_fp / (c_fp + c_fn)
""",
        topic="choosing", level=3),
    mcq("Your offline metric went up (F1 0.81 -> 0.84) but the business KPI (fraud losses) did not improve. What is the most likely issue?",
        ["F1 doesn't reflect what each error costs the business",
         "F1 has to pass 0.90 before a business KPI can move",
         "F1 ignores precision, so false alarms went up unseen",
         "F1 is mostly true negatives, which cost nothing"], 0,
        "What does F1 charge for a missed fraud, and for a false alarm?",
        "F1 combines precision and recall but knows nothing about amounts, and the gain may be at a threshold you don't use. Choose the metric from the cost of each error and the operating point (e.g. recall at a fixed alert budget). A generic score can improve without moving the needle.",
        topic="choosing", level=3),
    mcq("Two models are scored on the same 5 folds. What is the best reading of these scores?",
    ["B looks better: it leads by about 0.02 on every single fold",
     "They are equal: the gap is smaller than the spread of 0.05",
     "A looks better: its worst fold is 0.78, which is a safe score",
     "Nothing can be said: 5 folds are too few to compare models"], 0,
    "Compare the two models inside each column before you compare the averages.",
    "The spread of about 0.05 mostly shows that some folds are harder than others, and that hits both models alike. Inside each fold B wins by 0.02, so the differences are steady even though the averages (0.848 and 0.868) are closer than the spread. Report the per-fold differences. Folds share training rows, so treat this as good evidence, not proof.",
    code="""fold      1     2     3     4     5
A       0.82  0.91  0.78  0.88  0.85
B       0.84  0.93  0.80  0.90  0.87""", lang="text",
    analogy="Two runners on five courses: compare them on each course, not hilly times against flat times.",
    topic="choosing", level=3),
    out("import math\nacc, n = 0.85, 200\nse = math.sqrt(acc * (1 - acc) / n)\nprint(round(se, 4), round(1.96 * se, 3))",
        ["0.0252 0.049", "0.0252 0.025", "0.0006 0.001", "0.357 0.7"], 0,
        "Accuracy is a proportion: standard error = sqrt(p(1-p)/n).",
        "SE = sqrt(0.85 * 0.15 / 200) = 0.025, so the 95% interval is about 0.85 +/- 0.049. A rival at 0.87 on the same 200 rows is well inside the noise.",
        topic="choosing", level=4),
    mcq("You bootstrap the F1 difference between two models on one test set. Each round draws rows with replacement. Why score both models on the same drawn rows, not on a separate draw for each?",
    ["Hard and easy rows then hit both, so shared luck cancels out",
     "F1 is only defined when both models see equally many positives",
     "The two models then become independent, as the bootstrap needs",
     "Separate draws would leave some of the test rows out of a round"], 0,
    "What would a draw full of hard rows do to the difference, in each of the two designs?",
    "If a draw holds many hard rows, both scores fall and the difference barely moves. With separate draws, one model may get the hard rows and the other the easy ones, which adds noise that has nothing to do with the models and widens the interval. Pairing works for any metric, F1 included, while McNemar's test only compares right and wrong answers.",
    analogy="Like an A/B latency test that replays the same requests against both builds.",
    topic="choosing", level=4),
    tf("If you try 50 model variants and keep the best one by test-set score, that best score is an unbiased estimate of how it will do in production.", False,
       "Picking the max of many noisy numbers.",
       "Selecting the maximum of many noisy scores is biased upward (the winner's curse). Select on validation, then score the single chosen model once on a fresh test set.",
       topic="choosing", level=4),

    # ------------------------------------------------------------------ llm-eval
    mcq("Exact match (EM) for a QA system means:",
        ["The answer is the same string as the reference",
         "The answer has the same meaning as the reference",
         "The answer shares a key word with the reference",
         "The answer contains the reference somewhere in it"], 0,
        "Would 'Paris, France' match the reference 'Paris'?",
        "Strings are compared after light normalisation (case, punctuation). EM is strict: 'Paris, France' vs 'Paris' scores 0 even though both are right. Good for short factual answers, harsh for free text.",
        topic="llm-eval", level=1),
    out("def norm(s):\n    return ' '.join(s.lower().strip().rstrip('.').split())\npreds = ['Paris.', 'the moon', 'Delhi ']\nrefs = ['paris', 'The Moon', 'New Delhi']\nem = sum(norm(p) == norm(r) for p, r in zip(preds, refs)) / len(refs)\nprint(round(em, 2))",
        ["0.67", "0.33", "1.0", "0.0"], 0,
        "Normalisation fixes case, spaces and the final dot, but not missing words.",
        "'paris' == 'paris' and 'the moon' == 'the moon' match; 'delhi' != 'new delhi'. EM = 2/3 = 0.67.",
        topic="llm-eval", level=3),
    mcq("What is the main weakness of BLEU and ROUGE for judging LLM answers?",
        ["They compare word overlap, not meaning",
         "They compare meaning, not exact wording",
         "They compare answer length, not content",
         "They compare grammar, not factual content"], 0,
        "What would they give a correct answer that uses other words?",
        "Both measure surface n-gram overlap with a reference, so a correct paraphrase can score low and a wrong answer with the right words can score high. 'The car is fast' vs 'The automobile is quick' shares few n-grams but means the same; 'The car is not fast' shares many and means the opposite.",
        topic="llm-eval", level=2),
    tf("ROUGE is recall-oriented and was designed for evaluating summaries; BLEU is precision-oriented and was designed for machine translation.", True,
       "R in ROUGE stands for Recall-Oriented.",
       "ROUGE asks 'how much of the reference did the summary cover?'; BLEU asks 'how much of the output appears in the references?' (with a brevity penalty).",
       topic="llm-eval", level=2),
    mcq("You use a strong LLM as a judge to compare two answers A and B. Which bias is well documented, and what is the usual fix?",
        ["Position bias: judge both orders, (A, B) and (B, A)",
         "Brevity bias: ask both models for longer answers",
         "Grammar bias: correct both answers before judging",
         "Novelty bias: show the judge the older model first"], 0,
        "What could change the verdict while both answers stay the same?",
        "Judges tend to favour the first (or second) slot, longer rather than shorter answers, and outputs from their own model family. Swap positions, score against a rubric that rewards concise answers, and check agreement with human labels.",
        topic="llm-eval", level=3),
    mcq("Before trusting an LLM-as-judge score to gate releases, what should you do first?",
        ["Measure how well it agrees with human labels",
         "Measure how well it agrees with BLEU scores",
         "Measure how often it repeats its own verdict",
         "Measure how much it varies at high temperature"], 0,
        "Who evaluates the evaluator?",
        "A judge is itself a model with errors. Treat it like any classifier: build a small human-labelled set, measure agreement (e.g. accuracy or Cohen's kappa), and re-check when prompts change. Repeating its own verdict shows it is consistent, not that it is right.",
        analogy="Like checking that your test harness itself catches known-bad builds before trusting its green ticks.",
        topic="llm-eval", level=4),
    mcq("For a support chatbot, which evaluation set-up is the strongest?",
        ["A fixed set of real questions with task-specific checks",
         "A fixed set of reference answers scored with BLEU",
         "A new set of questions for each release, rated by the bot",
         "A public text corpus scored with the model's perplexity"], 0,
        "Think 'regression test suite' for answers.",
        "Task-specific checks (facts present, correct tool call) plus a judge validated against humans, run on a stable golden set, give comparable numbers across releases. Changing the questions each time breaks the comparison, and self-ratings, perplexity and BLEU say little about whether users got correct help.",
        topic="llm-eval", level=4),

    # ================================================================== additions
    # ------------------------------------------------------------------ confusion-matrix
    out("from sklearn.metrics import confusion_matrix\ny_true = ['cat', 'dog', 'dog', 'bird', 'cat', 'dog']\ny_pred = ['cat', 'cat', 'dog', 'bird', 'dog', 'cat']\nprint(confusion_matrix(y_true, y_pred))",
        ["[[1 0 0]\n [0 1 1]\n [0 2 1]]", "[[1 0 0]\n [0 1 2]\n [0 1 1]]", "[[1 1 0]\n [0 2 0]\n [0 1 1]]", "[[1 0 0]\n [0 1 0]\n [0 0 1]]"], 0,
        "Labels are sorted: bird, cat, dog. Rows are the true class.",
        "Row 'cat' (true cats): one predicted cat, one predicted dog. Row 'dog': two predicted cat, one dog. The big off-diagonal cell (true dog, predicted cat) tells you which confusion to fix first: more useful than any single score.",
        topic="confusion-matrix", level=2),
    out("from sklearn.metrics import confusion_matrix\ny_true = [0, 0, 0, 0, 1, 1]\ny_pred = [0, 0, 0, 1, 1, 0]\nprint(confusion_matrix(y_true, y_pred, normalize='true'))",
        ["[[0.75 0.25]\n [0.5  0.5 ]]", "[[0.6 0.5]\n [0.4 0.5]]", "[[3 1]\n [1 1]]", "[[0.5  0.17]\n [0.17 0.17]]"], 0,
        "normalize='true' divides each ROW by its total.",
        "Each row now sums to 1, so the diagonal is per-class recall: 0.75 for class 0 (specificity) and 0.5 for class 1 (sensitivity). normalize='pred' would divide columns (precision); normalize='all' divides by the grand total.",
        topic="confusion-matrix", level=3),
    out("from sklearn.metrics import multilabel_confusion_matrix\ny_true = [0, 1, 2, 2]\ny_pred = [2, 2, 2, 1]\nprint(multilabel_confusion_matrix(y_true, y_pred)[2].ravel())",
        ["[0 2 1 1]", "[1 1 2 0]", "[1 1 1 1]", "[2 0 1 1]"], 0,
        "Each class gets its own one-vs-rest 2x2 in the order [[tn, fp], [fn, tp]].",
        "For class 2: predicted 2 at rows 0, 1, 2; actually 2 at rows 2, 3. TP = 1 (row 2), FP = 2 (rows 0, 1), FN = 1 (row 3), TN = 0. So ravel() = [0 2 1 1]. Handy for per-class precision/recall in multiclass work.",
        topic="confusion-matrix", level=3),

    # ------------------------------------------------------------------ core-rates
    mcq("Your on-call alerting paged 50 times last month; 40 pages were real incidents. Which metric is 40 / 50 = 0.8?",
        ["Precision: the share of pages that were real incidents",
         "Recall: the share of real incidents that were paged",
         "Accuracy: the share of all decisions that were right",
         "Specificity: the share of quiet periods with no page"], 0,
        "What does the 50 count: pages, or incidents?",
        "Precision = TP / (TP + FP) = 40 / 50. To get recall you'd need the number of incidents that never paged anyone (FN). Low precision = alert fatigue; low recall = silent outages.",
        analogy="Precision: 'when my phone buzzes, is it real?' Recall: 'did every outage buzz my phone?'",
        topic="core-rates", level=1),
    out("prev, sens, spec = 0.001, 0.99, 0.99\nn = 1_000_000\nsick = n * prev\ntp = sens * sick\nfp = (1 - spec) * (n - sick)\nprint(round(tp), round(fp), round(tp / (tp + fp), 3))",
        ["990 9990 0.09", "990 10 0.99", "990 9990 0.99", "999 9990 0.5"], 0,
        "1% of the 999,000 healthy people is a lot of false alarms.",
        "A 99%-sensitive, 99%-specific test on a disease with 0.1% prevalence: only about 9% of positives are really sick. Precision (PPV) depends on prevalence; sensitivity and specificity don't. That's why screening programmes confirm positives with a second test.",
        diagram="""
 1,000,000 people
   1,000 sick    -> 99% caught   ->    990 TP
 999,000 healthy -> 1% flagged   ->  9,990 FP
 precision = 990 / (990 + 9,990) = 0.09
""",
        question="A screening test on 1 million people. It prints true positives, false positives and precision. What does it print?",
        topic="core-rates", level=3),
    mcq("A fraud model built in a region with 2% fraud is deployed to a region with 0.2% fraud. The fraud and normal transactions look the same as before. What happens to its metrics at the same threshold?",
        ["Recall and FPR stay about the same, but precision drops",
         "Precision and FPR stay about the same, but recall drops",
         "Recall and precision stay about the same, but FPR drops",
         "Recall and FPR stay about the same, but precision rises"], 0,
        "Which metrics are computed within one true class, and which mix the classes?",
        "Recall (within actual frauds) and FPR (within actual normals) don't care how many of each there are. Precision mixes the two: with 10x fewer frauds, the same FPR produces about 10x more false alarms per real fraud. Always re-check precision at the target population's prevalence.",
        analogy="Like moving an alert rule from a noisy service to a quiet one: it fires on the same share of bad events, but a larger share of its pages are now false alarms.",
        topic="core-rates", level=4),

    # ------------------------------------------------------------------ f-scores
    out("from sklearn.metrics import f1_score\ny1, p1 = [1, 0, 0, 0], [1, 0, 0, 0]\ny2, p2 = [1, 1, 1, 1], [1, 0, 0, 0]\navg = (f1_score(y1, p1) + f1_score(y2, p2)) / 2\npooled = f1_score(y1 + y2, p1 + p2)\nprint(round(avg, 2), round(pooled, 2))",
        ["0.7 0.57", "0.57 0.7", "0.7 0.7", "1.0 0.4"], 0,
        "F1 is not a simple average of per-row scores, so averaging per batch is not the same as pooling.",
        "Batch 1 F1 = 1.0, batch 2 F1 = 0.4, mean 0.7. Pooled counts: TP = 2, FN = 3, FP = 0 -> F1 = 4/7 = 0.57. Averaging F1 over batches, folds or days gives a different (here rosier) number than computing it on all rows; say which you report.",
        question="F1 averaged over two batches vs F1 on the pooled rows. What does this print?",
        diagram="""
          TP  FP  FN   F1
 batch 1   1   0   0   1.0
 batch 2   1   0   3   0.4    mean of F1s = 0.7
 pooled    2   0   3   0.57   F1 of all rows
""",
        topic="f-scores", level=4),
    mcq("For a well-calibrated classifier, a known result says the threshold that maximises F1 equals half the best achievable F1. If the best F1 is 0.6, which threshold should you expect to be near-optimal?",
        ["About 0.3",
         "About 0.5",
         "About 0.6",
         "About 0.8"], 0,
        "Put the numbers into the rule in the question.",
        "Threshold* = F1* / 2 = 0.6 / 2 = 0.3. Since F1 is always at most 1, the F1-optimal threshold is at most 0.5, and on hard problems it is much lower. So the default 0.5 is rarely the best cut-off for F1; sweep thresholds on validation data instead.",
        topic="f-scores", level=4),

    # ------------------------------------------------------------------ thresholds
    mcq("A cancer-screening model at threshold 0.5 misses 15% of cancers. Doctors say a miss is far worse than an extra biopsy. What is the first thing to change?",
        ["Lower the threshold, so that more cases are flagged",
         "Raise the threshold, so that fewer cases are flagged",
         "Keep the threshold, and report accuracy to the doctors",
         "Keep the threshold, and retrain with fewer cancer cases"], 0,
        "What happens today to a cancer case that is scored 0.4?",
        "Lowering the threshold flags more cases: recall up, precision down. Choose the new threshold on validation data so recall meets the clinical target (say 98%) and the biopsy load stays manageable.",
        analogy="Like setting a CPU alert at 70% instead of 95%: you'll catch every real problem, at the cost of more false pages.",
        topic="thresholds", level=2),
    fill("The sklearn 1.5+ meta-estimator that picks a decision threshold by cross-validation for a chosen metric is ____.",
         "TunedThresholdClassifierCV",
         "It lives in sklearn.model_selection and wraps any classifier.",
         "TunedThresholdClassifierCV(estimator, scoring='f1') searches thresholds with internal CV, so you don't tune on the test set. FixedThresholdClassifier applies a threshold you already chose.",
         topic="thresholds", level=3),
    out("import numpy as np\ny = np.array([1, 0, 1, 0, 0, 1, 0, 1])\ns = np.array([0.95, 0.9, 0.8, 0.6, 0.5, 0.4, 0.3, 0.1])\nbudget = 3   # analysts can review 3 cases a day\ntop = np.argsort(-s)[:budget]\nhits = int(y[top].sum())\nprint(round(hits / budget, 2), hits / int(y.sum()))",
        ["0.67 0.5", "0.5 0.67", "0.67 0.75", "1.0 0.5"], 0,
        "Take the 3 highest scores and count how many are real.",
        "Top 3 = 0.95 (fraud), 0.9 (not), 0.8 (fraud): precision@3 = 2/3, recall = 2 of 4 frauds = 0.5. When a team can only review k cases, precision and recall at that budget are the metrics that match the job.",
        question="Fraud alerts with a fixed review budget. It prints precision and recall at the budget. What does it print?",
        topic="thresholds", level=3),
    tf("For sklearn's LogisticRegression, decision_function(X) > 0 gives exactly the same labels as predict_proba(X)[:, 1] > 0.5.", True,
       "The probability is sigmoid(decision value).",
       "sigmoid(z) > 0.5 exactly when z > 0, so the two cut-offs agree for logistic regression. That is not guaranteed for SVC, whose probabilities come from a separately fitted calibration.",
       topic="thresholds", level=3),
    out("import numpy as np\ny = np.array([0, 1, 1, 0, 1])\ns = np.array([0.9, 0.8, 0.7, 0.4, 0.2])\nfor t in [0.6, 0.75, 0.85]:\n    print(t, round(float(y[s >= t].mean()), 2))",
        ["0.6 0.67\n0.75 0.5\n0.85 0.0", "0.6 0.67\n0.75 1.0\n0.85 1.0", "0.6 0.5\n0.75 0.67\n0.85 1.0", "0.6 0.6\n0.75 0.6\n0.85 0.6"], 0,
        "The single highest-scored item is a negative.",
        "Raising the threshold drops the true positives at 0.7 and 0.8 but keeps the 0.9 negative, so precision FALLS from 0.67 to 0.5 to 0.0. Precision is not monotonic in the threshold; always look at the curve, not an assumed direction.",
        question="Precision of the flagged items at three thresholds. What does it print?",
        topic="thresholds", level=3),

    # ------------------------------------------------------------------ roc-auc
    tf("A ROC AUC of 1.0 means the model gives every positive a higher score than every negative.", True,
       "AUC is about ranking positives above negatives.",
       "AUC 1.0 = perfect ranking: some threshold separates the classes completely. It does not mean the probabilities are calibrated, only that the order is perfect.",
       topic="roc-auc", level=1),
    out("from sklearn.metrics import roc_curve\ny = [0, 0, 1, 1]\ns = [0.1, 0.4, 0.35, 0.8]\nfpr, tpr, thr = roc_curve(y, s)\nprint(fpr.tolist(), tpr.tolist())",
        ["[0.0, 0.0, 0.5, 0.5, 1.0] [0.0, 0.5, 0.5, 1.0, 1.0]", "[0.0, 0.5, 0.5, 1.0, 1.0] [0.0, 0.0, 0.5, 0.5, 1.0]",
         "[0.0, 0.5, 1.0] [0.0, 0.5, 1.0]", "[0.0, 0.25, 0.5, 0.75, 1.0] [0.0, 0.5, 0.5, 1.0, 1.0]"], 0,
        "Lower the threshold past each score in turn: a positive moves you up, a negative moves you right.",
        "Scores from high to low: 0.8 (pos) up to TPR 0.5; 0.4 (neg) right to FPR 0.5; 0.35 (pos) up to TPR 1.0; 0.1 (neg) right to FPR 1.0. The curve starts at (0, 0) for the 'flag nothing' threshold. Its area is 0.75.",
        topic="roc-auc", level=3),
    out("from sklearn.metrics import roc_auc_score\ny = [0, 1, 2, 1]\np = [[0.8, 0.1, 0.1], [0.2, 0.7, 0.1], [0.1, 0.2, 0.7], [0.3, 0.4, 0.3]]\nprint(roc_auc_score(y, p, multi_class='ovr'))\nprint(roc_auc_score(y, p))",
        ["1.0\nValueError", "1.0\n1.0", "ValueError", "0.5\nValueError"], 0,
        "For more than two classes you must say how to turn it into binary problems.",
        "With multi_class='ovr' sklearn computes one-vs-rest AUC per class and averages (macro): every class is ranked perfectly, so 1.0. Without it, the default multi_class='raise' raises ValueError. The rows must be probabilities that sum to 1.",
        topic="roc-auc", level=3),
    out("from sklearn.metrics import roc_auc_score\ny = [0, 0, 1, 1, 0, 1]\ns = [0.1, 0.2, 0.3, 0.6, 0.7, 0.9]\nauc = roc_auc_score(y, s)\nprint(round(auc, 3), round(2 * auc - 1, 2))",
        ["0.778 0.56", "0.778 0.78", "0.667 0.33", "0.556 0.78"], 0,
        "Gini = 2 x AUC - 1. Count the (positive, negative) pairs ordered correctly first.",
        "Positives 0.3, 0.6, 0.9 vs negatives 0.1, 0.2, 0.7: 2 + 2 + 3 = 7 of 9 pairs right, AUC = 0.778. Credit-risk teams report the Gini coefficient, 2 x AUC - 1 = 0.56: same information, rescaled so random = 0.",
        topic="roc-auc", level=3),
    out("import numpy as np\nfrom scipy.stats import rankdata\nfrom sklearn.metrics import roc_auc_score\ny = np.array([0, 1, 0, 1, 1, 0])\ns = np.array([0.3, 0.8, 0.5, 0.5, 0.9, 0.1])\nr = rankdata(s)                      # ties get the average rank\nn1, n0 = y.sum(), (1 - y).sum()\nauc = (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)\nprint(round(float(auc), 3), round(roc_auc_score(y, s), 3))",
        ["0.944 0.944", "0.889 0.944", "0.944 1.0", "1.0 1.0"], 0,
        "This is the Mann-Whitney U statistic divided by the number of pairs.",
        "Ranks of the positives: 5, 3.5 (tied with a negative) and 6, total 14.5. Subtract 6, divide by 3 x 3 pairs: 8.5 / 9 = 0.944, the same as sklearn. AUC IS the normalised Mann-Whitney U, which is why ties count half and it can be computed with one sort.",
        topic="roc-auc", level=4),
    mcq("Two fraud models have the same ROC AUC, but their ROC curves cross: A is higher at FPR below 1%, B is higher at FPR above 10%. You can only afford FPR around 0.5%. What should you do?",
        ["Prefer A: it is higher at the FPR you can afford",
         "Prefer B: it is higher on more of the FPR range",
         "Pick either: the same AUC means the same results",
         "Pick neither: crossing curves can't be compared"], 0,
        "Which part of the two curves will you use?",
        "Full AUC sums performance over all FPRs, so a win at high FPR can cancel a loss at low FPR. If your operating point is FPR 0.5%, only the left edge matters. Partial AUC (roc_auc_score with max_fpr=0.01) or recall at 0.5% FPR match the business constraint.",
        diagram="""
 TPR |      B ___-----
     |   A_-''
     |  /'  <- A higher here (low FPR, where you operate)
     | /
     +--|--------------- FPR
       0.01
""",
        topic="roc-auc", level=4),

    # ------------------------------------------------------------------ pr-curve
    mcq("The product team needs precision of at least 0.9 on flagged items. From this validation table, what is the best recall you can promise?",
        ["0.55, at threshold 0.7", "0.70, at threshold 0.5", "0.30, at threshold 0.9", "0.88, at threshold 0.3"], 0,
        "Which rows of the table meet the target?",
        "Thresholds 0.9 and 0.7 both meet precision >= 0.9; 0.7 gives more recall (0.55). Pick the operating point from the constraint, on validation data, and confirm it on test.",
        lang="text", code="""
 threshold  precision  recall
    0.9       0.95      0.30
    0.7       0.91      0.55
    0.5       0.82      0.70
    0.3       0.60      0.88
""",
        topic="pr-curve", level=2),
    out("import numpy as np\nfrom sklearn.metrics import average_precision_score, roc_auc_score\nrng = np.random.default_rng(0)\ny = (rng.random(20000) < 0.05).astype(int)   # 5% positives\ns = rng.random(20000)                        # random scores\nprint(round(roc_auc_score(y, s), 1), round(average_precision_score(y, s), 2))",
        ["0.5 0.05", "0.5 0.5", "0.05 0.05", "0.5 0.95"], 0,
        "Random ROC AUC is always about 0.5. What precision does random flagging get?",
        "Random scores give ROC AUC about 0.5 regardless of class balance, but average precision about equal to the positive rate (0.05 here). So 'AP = 0.25' on a 5%-positive problem is five times better than chance, not 'bad'.",
        topic="pr-curve", level=3),
    mcq("Dataset A has 20% positives and dataset B has 1% positives. Your model gets PR AUC 0.60 on A and 0.30 on B. Can you conclude the model is worse on B?",
        ["No: the random baseline is 0.20 on A but 0.01 on B",
         "No: a PR AUC is only valid with 50% positives",
         "Yes: 0.30 is half of 0.60 on the same 0-1 scale",
         "Yes: the share of positives doesn't affect PR AUC"], 0,
        "What does a random model score on each dataset?",
        "Precision mixes classes, so the whole PR curve shifts with the positive rate. 0.30 is 30x the random baseline on B; 0.60 is 3x on A. Compare PR AUC only on the same data or population, or report lift over prevalence.",
        topic="pr-curve", level=4),

    # ------------------------------------------------------------------ probabilistic
    out("from sklearn.calibration import calibration_curve\ny = [0, 0, 1, 0, 1, 1, 1, 1]\np = [0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9]\nfrac, mean_p = calibration_curve(y, p, n_bins=2)\nprint([round(float(v), 2) for v in frac], [round(float(v), 2) for v in mean_p])",
        ["[0.25, 1.0] [0.25, 0.75]", "[0.25, 0.75] [0.25, 1.0]", "[0.5, 0.5] [0.25, 0.75]", "[0.25, 1.0] [0.5, 0.5]"], 0,
        "Two bins: probabilities below 0.5 and above 0.5. In each, compare the share of real positives with the average prediction.",
        "Low bin: 1 positive out of 4, average prediction 0.25: well calibrated. High bin: 4 of 4 positive, average prediction 0.75: under-confident. calibration_curve returns (observed fraction, mean predicted), which is exactly the reliability diagram.",
        topic="probabilistic", level=3),
    tf("Applying a fitted Platt (sigmoid) calibration map to a model's scores changes its ROC AUC.", False,
       "Is the sigmoid map increasing?",
       "A fitted sigmoid with positive slope is a strictly increasing function, so it keeps the ranking and AUC is unchanged. Calibration fixes what the numbers mean, not how well they rank. (Isotonic can create ties, which can shift AUC slightly.)",
       topic="probabilistic", level=3),
    mcq("Why is the Brier score sometimes preferred over log loss for reporting probability quality?",
        ["One confident mistake can't dominate the Brier score",
         "One confident mistake costs more in the Brier score",
         "The Brier score uses only the labels, so it is simpler",
         "The Brier score ignores calibration, so it is steadier"], 0,
        "What is the worst possible penalty for one row in each?",
        "Brier is mean squared error on probabilities: the worst single-row cost is 1. Log loss for a confident wrong answer grows without limit (-ln 0.0001 = 9.2). Log loss is better for training; Brier is a steadier report number. Both reward calibration.",
        topic="probabilistic", level=3),
    out("import numpy as np\np = np.array([0.9, 0.9, 0.9, 0.9, 0.6, 0.6, 0.6, 0.6, 0.6])\ny = np.array([1, 1, 0, 0, 1, 1, 1, 0, 0])\nece = 0.0\nfor v in np.unique(p):\n    m = p == v\n    ece += m.mean() * abs(y[m].mean() - v)\nprint(round(float(ece), 3))",
        ["0.178", "0.4", "0.2", "0.0"], 0,
        "Per bin: |observed rate - predicted probability|, weighted by the bin's share of rows.",
        "The 0.6 bin is right on (3 of 5 positive). The 0.9 bin is only 50% positive: gap 0.4, weighted by 4/9 = 0.178. Expected calibration error is the standard single-number calibration summary for classifiers and LLM confidence scores.",
        diagram="""
 bin   rows  predicted  observed  |gap|  weight
 0.6    5      0.6        0.6      0.0    5/9
 0.9    4      0.9        0.5      0.4    4/9
 ECE = 5/9 * 0.0 + 4/9 * 0.4 = 0.178
""",
        question="Expected calibration error with two confidence bins. What does this print?",
        analogy="A weather forecaster is calibrated if it rains on about 90% of the days they say 90%.",
        topic="probabilistic", level=4),
    mcq("A neural classifier is over-confident. You apply temperature scaling: divide the logits by one learned T > 1 before softmax. What does it change?",
        ["The probabilities get softer; the predicted class stays",
         "The probabilities get sharper; the predicted class stays",
         "The predicted class changes; the probabilities stay",
         "Both change, as the last layer's weights are retrained"], 0,
        "What does dividing by the same T do to the largest logit?",
        "argmax(z / T) = argmax(z), so predictions and accuracy are unchanged, but with T > 1 the softmax gets flatter and log loss / calibration error usually improve. Only T is fitted, on a validation set. The same knob is the 'temperature' in LLM sampling.",
        topic="probabilistic", level=4),

    # ------------------------------------------------------------------ multiclass
    out("from sklearn.metrics import precision_score\ny_true = [0, 0, 0, 0, 1, 2]\ny_pred = [0, 0, 0, 0, 2, 2]\nmi = precision_score(y_true, y_pred, average='micro', zero_division=0)\nma = precision_score(y_true, y_pred, average='macro', zero_division=0)\nprint(round(mi, 2), round(ma, 2))",
        ["0.83 0.5", "0.5 0.83", "0.83 0.83", "1.0 0.5"], 0,
        "Class 1 is never predicted, so its precision is 0/0, set to 0 here.",
        "Micro pools all rows: 5 of 6 right = 0.83 (equals accuracy). Macro averages per class: class 0 = 1.0, class 1 = 0 (never predicted), class 2 = 0.5, mean 0.5. Macro exposes the class the model ignores.",
        topic="multiclass", level=3),
    out("from sklearn.metrics import top_k_accuracy_score\ny = [0, 1, 2, 2]\np = [[0.5, 0.3, 0.2], [0.4, 0.35, 0.25], [0.1, 0.6, 0.3], [0.2, 0.3, 0.5]]\nprint(top_k_accuracy_score(y, p, k=1), top_k_accuracy_score(y, p, k=2))",
        ["0.5 1.0", "0.5 0.75", "1.0 1.0", "0.25 0.5"], 0,
        "Top-k counts a row as right if the true class is among the k highest scores.",
        "Top-1: rows 0 and 3 are right = 0.5. Top-2: rows 1 and 2 have the true class in second place, so all 4 count = 1.0. Top-k suits cases where a user sees several suggestions (tag pickers, autocomplete, product categories).",
        topic="multiclass", level=3),

    # ------------------------------------------------------------------ regression
    mcq("You built a model that predicts house prices in rupees. Which metric family fits?",
        ["MAE or RMSE",
         "Recall or F1",
         "ROC or PR AUC",
         "Accuracy"], 0,
        "Is the output a category or a number?",
        "Accuracy, precision, recall and AUC are for classes. A price is a number, so you measure how far off it is: MAE ('off by 2 lakh on average') or RMSE (punishes big misses more).",
        topic="regression", level=1),
    tf("An R² of 0.9 means the predictions are within 10% of the actual values.", False,
       "R² compares squared errors with the target's variance, not with the values themselves.",
       "R² = 0.9 means the model removes 90% of the squared error of 'always predict the mean'. Individual predictions can still be far off in percentage terms, especially for small targets. To talk about percent error, report MAPE or MAE alongside.",
       topic="regression", level=2),
    out("from sklearn.metrics import mean_absolute_error, median_absolute_error, mean_squared_error\ny = [10, 12, 11, 13, 100]\np = [11, 11, 12, 12, 12]\nprint(mean_absolute_error(y, p), median_absolute_error(y, p), mean_squared_error(y, p))",
        ["18.4 1.0 1549.6", "1.0 18.4 1549.6", "18.4 1.0 39.4", "18.4 18.4 1549.6"], 0,
        "Errors are 1, 1, 1, 1 and 88.",
        "MAE = 92 / 5 = 18.4, MSE = (4 + 7744) / 5 = 1549.6, but the median error is 1.0. One outlier dominates MSE, shifts MAE, and barely touches the median. Report the median (or a percentile) when a few wild rows shouldn't define 'typical'.",
        topic="regression", level=3),
    out("from sklearn.metrics import mean_squared_log_error\ny = [100, 100]\nprint(round(mean_squared_log_error(y, [50, 100]), 3), round(mean_squared_log_error(y, [150, 100]), 3))",
        ["0.233 0.081", "0.081 0.233", "0.233 0.233", "1250.0 1250.0"], 0,
        "MSLE compares log(1 + y) with log(1 + prediction).",
        "Missing by 50 below costs ln(101/51)^2 / 2 = 0.233; by 50 above costs ln(151/101)^2 / 2 = 0.081. Log errors measure ratios, so under-predicting is punished more, and a 10% miss on a big house counts the same as on a small one. Plain MSE would score both cases the same (1250).",
        topic="regression", level=3),
    mcq("Model A has test R² 0.85 on Bangalore houses; model B has test R² 0.60 on a dataset mixing villas and studio flats. Which conclusion is safe?",
        ["Neither is shown to be better, as the test sets differ",
         "Neither is shown to be better, as both R² are below 0.9",
         "B is better, as mixed housing is harder to predict",
         "A is better, as R² has no units and so compares anywhere"], 0,
        "What does R² divide the squared error by?",
        "R² = 1 - SS_res / SS_tot, and SS_tot depends on how spread out the target is. A dataset with a huge spread (villas + studios) makes SS_tot big, so the same RMSE gives a higher R²; a narrow one does the opposite. Compare models on the same test set, and look at MAE/RMSE too.",
        topic="regression", level=4),
    out("from sklearn.metrics import mean_pinball_loss\ny = [10, 10]\nlow = mean_pinball_loss(y, [8, 10], alpha=0.9)\nhigh = mean_pinball_loss(y, [12, 10], alpha=0.9)\nprint(round(low, 2), round(high, 2))",
        ["0.9 0.1", "0.1 0.9", "1.0 1.0", "1.8 0.2"], 0,
        "For alpha = 0.9, being BELOW the truth costs 0.9 per unit; being above costs 0.1.",
        "Pinball loss for the 90th percentile charges 9x more for under-prediction, so the best prediction is the value the truth exceeds only 10% of the time. That's how quantile models give prediction intervals (e.g. delivery-time 'arrives by' promises). Averaged over 2 rows: 1.8/2 and 0.2/2.",
        question="Pinball (quantile) loss for a 90th-percentile forecast: 2 units too low vs 2 units too high. What does this print?",
        diagram="""
 pinball loss, alpha = 0.9
 loss
  |\\
  | \\                     ..--''
  |  \\           ..--''
  |   \\  ..--''
  +----^-----------------> prediction - truth
       0
  too low: slope 0.9      too high: slope 0.1
""",
        topic="regression", level=4),

    # ------------------------------------------------------------------ ranking
    out("first_hit = [1, 4, None, 2, 7]   # rank of the first relevant chunk per question\nfor k in [1, 3, 5]:\n    print(k, sum(r is not None and r <= k for r in first_hit) / len(first_hit))",
        ["1 0.2\n3 0.4\n5 0.6", "1 0.2\n3 0.6\n5 0.8", "1 0.25\n3 0.5\n5 0.75", "1 1.0\n3 0.67\n5 0.6"], 0,
        "Hit rate@k: share of questions with at least one relevant chunk in the top k. Failed questions still count in the denominator.",
        "k=1: only the rank-1 hit = 1/5. k=3: ranks 1 and 2 = 2/5. k=5: ranks 1, 2 and 4 = 3/5. The rank-7 and no-hit questions fail. For RAG, hit rate@k at your real k (how many chunks fit in the prompt) is the first retrieval number to track.",
        question="Hit rate@k for a RAG retriever over 5 questions. What does it print?",
        diagram="""
 question  first hit  @1  @3  @5
 q1        1          y   y   y
 q2        4          -   -   y
 q3        none       -   -   -
 q4        2          -   y   y
 q5        7          -   -   -
""",
        topic="ranking", level=3),
    mcq("When should you prefer MAP (mean average precision) over MRR for evaluating retrieval?",
        ["When the answer needs many of the relevant documents",
         "When the answer needs just the first relevant document",
         "When the relevance labels are graded from 0 to 3",
         "When each query has exactly one relevant document"], 0,
        "What does each metric do after the first relevant hit?",
        "MRR stops at the first relevant item, fine for 'find the one answer' search. AP averages precision at every relevant item's rank, so a system that puts all 5 relevant chunks near the top beats one that gets 1 at the top and buries 4. With one relevant document per query the two are equal. For graded relevance, use nDCG.",
        topic="ranking", level=4),
    mcq("Your RAG prompt fits 5 chunks. Recall@20 is 0.95 but recall@5 is 0.60. What does that suggest?",
        ["The right chunks are found but ranked too low",
         "The right chunks are missing from the vector index",
         "The right chunks are ranked well but too long",
         "The right chunks reach the prompt but get ignored"], 0,
        "Where are the chunks that count at 20 but not at 5?",
        "The relevant chunks are in the candidate set, but a large part of them sit below position 5. That's the classic case for a cross-encoder reranker over the top 20-50. Measure recall at the k you actually use in the prompt.",
        analogy="Like search results where the right answer is on page 2: technically found, practically missed.",
        topic="ranking", level=3),

    # ------------------------------------------------------------------ choosing
    out("c_fp, c_fn = 5, 200        # cost of a false alarm, cost of a missed fraud\nmodels = {'A': (120, 30), 'B': (400, 12)}   # (FP, FN) on the same validation set\nfor name, (fp, fn) in models.items():\n    print(name, fp * c_fp + fn * c_fn)",
        ["A 6600\nB 4400", "A 4400\nB 6600", "A 150\nB 412", "A 6000\nB 2400"], 0,
        "Total cost = FP x cost per false alarm + FN x cost per miss.",
        "A: 600 + 6000 = 6600. B: 2000 + 2400 = 4400. B raises 3x more false alarms yet is cheaper, because misses cost 40x more. When you know the costs, compare models (and thresholds) by expected cost, not by F1.",
        question="Comparing two fraud models by total business cost. What does this print?",
        diagram="""
 model   FP x 5    FN x 200    total
 A       120 x 5   30 x 200    6,600
 B       400 x 5   12 x 200    4,400  <- cheaper
""",
        topic="choosing", level=3),
    mcq("Overall recall of your loan-default model is 0.85, but for applicants under 25 (8% of rows) it is 0.40. Which practice would have caught this before launch?",
        ["Reporting recall for each important group of applicants",
         "Reporting recall on a test set that is ten times larger",
         "Reporting accuracy next to recall for all the applicants",
         "Reporting recall as an average over five random seeds"], 0,
        "How far can an 8% group move the overall number?",
        "This is slice-based evaluation. Aggregate metrics are weighted by segment size, so an 8% slice can fail badly while the headline looks fine. Define the slices that matter (age band, region, device, key customers) and gate releases on each.",
        analogy="Like a p50 latency dashboard that looks fine while the p99 for one region is on fire.",
        topic="choosing", level=3),
    out("import numpy as np\nrng = np.random.default_rng(2)\na = rng.random(200) < 0.85    # model A correct on each row?\nb = rng.random(200) < 0.87    # model B correct on each row?\ndiffs = []\nfor _ in range(2000):\n    i = rng.integers(0, 200, 200)  # resample the SAME rows for both\n    diffs.append(b[i].mean() - a[i].mean())\nlo, hi = np.percentile(diffs, [2.5, 97.5])\nprint(round(float(b.mean() - a.mean()), 3), bool(lo < 0 < hi))",
        ["0.02 True", "0.02 False", "0.2 False", "0.0 True"], 0,
        "With 200 rows, a 2-point gap is small compared with the noise.",
        "B leads by 2 points (0.865 vs 0.845). The paired bootstrap resamples rows and recomputes B - A each time; its 95% interval (about -0.045 to +0.08) includes 0, so the data can't tell the two models apart. Report the interval, not only 'B wins by 2 points'.",
        question="Paired bootstrap of the accuracy difference between two models on 200 rows. It prints B's observed lead and whether the 95% interval contains 0. What does it print?",
        topic="choosing", level=4),
    out("b, c = 15, 5   # rows only A got right, rows only B got right\nstat = (abs(b - c) - 1) ** 2 / (b + c)\nprint(stat, stat > 3.84)",
        ["4.05 True", "5.0 True", "4.05 False", "0.5 False"], 0,
        "McNemar uses only the rows where the models disagree; 3.84 is the 5% cut-off for chi-square with 1 degree of freedom.",
        "(|15 - 5| - 1)^2 / 20 = 81 / 20 = 4.05 > 3.84, so the difference is significant at the 5% level. Rows both models got right (or wrong) carry no evidence and are ignored. The -1 is the continuity correction.",
        question="McNemar's test (with continuity correction) for two models on the same test rows. What does this print?",
        diagram="""
                B right   B wrong
 A right          160       15  (b)
 A wrong            5 (c)   20
 only b and c (the disagreements) enter the test
""",
        topic="choosing", level=4),

    # ------------------------------------------------------------------ llm-eval
    out("def tok_f1(pred, ref):\n    p, r = pred.lower().split(), ref.lower().split()\n    common = sum(min(p.count(w), r.count(w)) for w in set(p))\n    if common == 0:\n        return 0.0\n    prec, rec = common / len(p), common / len(r)\n    return round(2 * prec * rec / (prec + rec), 2)\nprint(tok_f1('New Delhi India', 'new delhi'), tok_f1('Mumbai', 'new delhi'))",
        ["0.8 0.0", "1.0 0.0", "0.67 0.0", "0.8 0.5"], 0,
        "Precision = shared tokens / predicted tokens; recall = shared tokens / reference tokens.",
        "2 shared tokens: precision 2/3, recall 2/2, F1 = 0.8. Exact match would give 0 for 'New Delhi India'; token F1 (used in SQuAD) gives partial credit for extra words but still 0 for a wrong city.",
        question="SQuAD-style token F1 for two QA answers. What does this print?",
        topic="llm-eval", level=3),
    mcq("A RAG answer is fluent and directly addresses the question, but one key claim appears nowhere in the retrieved chunks. Which evaluation dimension does it fail?",
        ["Faithfulness",
         "Answer relevance",
         "Context recall",
         "Context precision"], 0,
        "What would a fact-checker who has only the chunks object to?",
        "RAG evals split the job: context precision/recall (did retrieval find the right chunks?), faithfulness or groundedness (is every claim backed by them?) and answer relevance (does it address the question?). A claim the context doesn't support is a hallucination here, even if it happens to be true.",
        topic="llm-eval", level=3),
    out("from math import comb\ndef pass_at_k(n, c, k):     # n samples, c of them pass the tests\n    return 1 - comb(n - c, k) / comb(n, k)\nprint(round(pass_at_k(10, 2, 1), 3), round(pass_at_k(10, 2, 5), 3))",
        ["0.2 0.778", "0.2 1.0", "0.2 0.672", "0.02 0.1"], 0,
        "pass@k = chance that at least one of k samples, drawn from the n generated, passes.",
        "With 2 passing out of 10: pass@1 = 2/10 = 0.2. pass@5 = 1 - C(8,5)/C(10,5) = 1 - 56/252 = 0.778. This unbiased estimator (from the Codex paper) is how code-generation models are scored; the naive 1 - (1 - 0.2)^5 = 0.672 assumes sampling with replacement.",
        question="pass@k for a code model: 10 samples per problem, 2 pass the unit tests. What does this print?",
        analogy="Like a flaky test you may re-run k times: pass@k asks how likely at least one of k runs goes green.",
        topic="llm-eval", level=4),
    mcq("Model A reports perplexity 8.1 and model B reports 12.4 on the same text. They use different tokenizers. Can you say A is the better language model?",
        ["No: perplexity is per token, and their tokens differ",
         "No: perplexity can't be used to compare two models",
         "Yes: perplexity was measured on the same text for both",
         "Yes: perplexity is lower for A, so its loss is lower too"], 0,
        "What is perplexity averaged over?",
        "Perplexity = exp(loss per token). Different tokenizers split the same text into different numbers of tokens. One with bigger tokens has fewer, harder predictions per sentence, so its perplexity is not on the same scale. Normalise by bytes or characters (bits per byte), or compare on downstream tasks.",
        analogy="Like comparing API latency 'per request' when one client batches 10 calls into one request.",
        topic="llm-eval", level=4),

    # ------------------------------------------------------------------ balanced-metrics
    mcq("What is balanced accuracy?",
        ["The average of the recall of each class",
         "The average of precision and recall",
         "The accuracy after deleting majority rows",
         "The accuracy divided by the majority share"], 0,
        "How could you stop the big class from drowning out the small one?",
        "Balanced accuracy = (sensitivity + specificity) / 2 for binary (mean per-class recall in general). On a 98/2 dataset, 'always negative' gets 98% accuracy but only 50% balanced accuracy, which is the honest 'no skill' score.",
        analogy="Like averaging uptime per region instead of per request: a dead small region can't hide behind a busy healthy one.",
        topic="balanced-metrics", level=2),
    out("from sklearn.metrics import balanced_accuracy_score, accuracy_score\ny_true = [0] * 8 + [1] * 2\ny_pred = [0] * 10\nprint(accuracy_score(y_true, y_pred), balanced_accuracy_score(y_true, y_pred))",
        ["0.8 0.5", "0.8 0.8", "0.5 0.8", "0.8 0.0"], 0,
        "Recall of class 0 is 1.0, recall of class 1 is 0.0.",
        "Accuracy rewards the lazy majority guess (8/10). Balanced accuracy averages the two recalls, (1.0 + 0.0) / 2 = 0.5, which is chance level.",
        topic="balanced-metrics", level=2),
    out("from sklearn.metrics import matthews_corrcoef, accuracy_score\ny_true = [0] * 9 + [1]\ny_pred = [0] * 10\nprint(accuracy_score(y_true, y_pred), matthews_corrcoef(y_true, y_pred))",
        ["0.9 0.0", "0.9 0.9", "0.9 -1.0", "0.9 0.5"], 0,
        "MCC is a correlation between predictions and truth. What is the correlation with a constant?",
        "A constant prediction has no correlation with the truth, so MCC = 0.0 (sklearn returns 0 for this 0/0 case) even though accuracy is 0.9. MCC runs from -1 (always wrong) through 0 (no skill) to +1 (perfect).",
        topic="balanced-metrics", level=3),
    mcq("Why do many practitioners prefer the Matthews correlation coefficient (MCC) over F1 for imbalanced binary problems?",
        ["MCC uses all four cells; F1 ignores true negatives",
         "MCC uses only the rare class; F1 uses both classes",
         "MCC uses probabilities; F1 uses only hard labels",
         "MCC uses three cells; F1 also uses true negatives"], 0,
        "Write both formulas as counts. Which of TP, FP, FN and TN appear in each?",
        "MCC = (TP*TN - FP*FN) / sqrt((TP+FP)(TP+FN)(TN+FP)(TN+FN)). Because it uses every cell, it is high only when the model does well on both classes. It is also unchanged if you swap which class is called positive, unlike F1.",
        diagram="""
          pred 0   pred 1
 true 0     TN       FP      F1 uses : TP, FP, FN
 true 1     FN       TP      MCC uses: TP, FP, FN, TN
""",
        topic="balanced-metrics", level=3),
    tf("Swapping which class you call 'positive' leaves MCC unchanged, while F1 usually changes.", True,
       "Swapping classes exchanges TP with TN and FP with FN. Look at the MCC formula.",
       "MCC's formula is symmetric under that swap, so it describes the classifier, not your naming choice. F1 for class 1 and F1 for class 0 are different numbers; always state the positive class when reporting F1.",
       topic="balanced-metrics", level=3),
    out("import math\ntp, tn, fp, fn = 90, 5, 4, 1   # positives are the majority here\nmcc = (tp * tn - fp * fn) / math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))\nf1 = 2 * tp / (2 * tp + fp + fn)\nprint(round(f1, 3), round(mcc, 3))",
        ["0.973 0.656", "0.656 0.973", "0.973 0.973", "0.973 0.946"], 0,
        "F1 = 2TP / (2TP + FP + FN). The model finds only 5 of the 9 negatives.",
        "F1 = 180 / 185 = 0.973, which looks excellent. MCC = 446 / 679.6 = 0.656, because the model catches only 5 of 9 negatives (specificity 0.56). When the 'positive' class is the majority, F1 flatters; MCC doesn't.",
        question="F1 and MCC by hand for a model whose positives are the majority class. What does this print?",
        topic="balanced-metrics", level=4),
    out("from sklearn.metrics import cohen_kappa_score\nhuman = ['ok', 'ok', 'bad', 'ok', 'bad', 'ok', 'ok', 'ok', 'bad', 'ok']\njudge = ['ok', 'ok', 'bad', 'bad', 'bad', 'ok', 'ok', 'ok', 'ok', 'ok']\nagree = sum(h == j for h, j in zip(human, judge)) / len(human)\nprint(agree, round(cohen_kappa_score(human, judge), 2))",
        ["0.8 0.52", "0.8 0.8", "0.52 0.8", "0.8 0.58"], 0,
        "Kappa = (observed agreement - chance agreement) / (1 - chance agreement).",
        "Both raters say 'ok' 70% of the time, so chance agreement = 0.7^2 + 0.3^2 = 0.58. Kappa = (0.8 - 0.58) / 0.42 = 0.52: only moderate agreement once luck is removed. This is how you validate an LLM judge against human labels.",
        question="Raw agreement and Cohen's kappa between a human rater and an LLM judge on 10 answers. What does this print?",
        topic="balanced-metrics", level=3),
    mcq("An LLM judge agrees with humans on 95% of answers, but Cohen's kappa is only about 0.35. Humans label 94% of answers 'good' and the judge labels 98% 'good'. What explains this?",
        ["Chance agreement is already high when one label dominates",
         "Chance agreement is close to zero when one label dominates",
         "Kappa falls whenever the two raters use only two labels",
         "Kappa counts the judge's errors on the 'good' answers twice"], 0,
        "If both raters said 'good' to everything, what would their raw agreement be?",
        "Two raters who both mostly say 'good' agree by chance most of the time: 0.94 x 0.98 + 0.06 x 0.02 = 0.922. Kappa subtracts that: (0.95 - 0.922) / (1 - 0.922) comes to roughly the 0.35 reported. Here the judge catches only about 1.5 of the 6 'bad' answers in every 100, and those are the ones you care about. Check per-class agreement (judge recall on 'bad').",
        topic="balanced-metrics", level=4),
]
