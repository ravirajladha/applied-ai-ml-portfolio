from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-overfitting"

TOPICS = [
    ("symptoms", "Spotting under- and overfitting"),
    ("curves", "Learning curves, validation curves and CV"),
    ("bias-variance", "Bias-variance trade-off"),
    ("capacity", "Model capacity and complexity"),
    ("regularisation", "L1 / L2 regularisation"),
    ("nn-regularisers", "Dropout, early stopping, augmentation"),
    ("data-ensembles", "More data and ensembling"),
    ("double-descent", "Double descent and big networks"),
    ("llm-finetune", "Overfitting in LLM fine-tuning"),
    ("val-overfit", "Overfitting the validation set"),
]

LESSONS = {
    "symptoms": lesson(
        "A model can fail by memorising or by being too weak. Comparing its training score with its "
        "validation score tells you which, and so which fix to try.",
        ["Overfitting means the model memorised its training rows, noise included: the training score is "
         "high and the validation score (on rows it never trained on) is much lower.",
         "Underfitting means the model is too simple to learn the pattern: both scores are poor and close "
         "together.",
         "Always read the two numbers as a pair. A perfect training score is fine when validation is nearly "
         "as high, and is a problem only when validation falls far behind.",
         "A decision tree with no depth limit keeps splitting until it scores 1.0 on its training rows, "
         "so a 1.0 training score says nothing about new data.",
         "If training and validation agree but live results are bad, it is not overfitting: suspect "
         "leakage or data that has changed since training."],
        example="""
train  val    reading
0.99   0.71   overfitting: big gap
0.62   0.60   underfitting: both low
0.93   0.91   healthy: both high and close
""",
        lang="text",
        trap="\"Small gap means a good model\" is wrong. A small gap only says the model is not "
             "overfitting much. If both scores are low, or below a simple baseline, it is underfitting."),
    "curves": lesson(
        "Two plots turn a vague \"is it overfitting?\" into a clear answer, and tell you whether "
        "collecting more data is worth the effort.",
        ["A learning curve plots training and validation score against the number of training rows.",
         "A validation curve plots the same two scores against one hyperparameter (a setting you choose, "
         "such as `max_depth`).",
         "A wide gap, with validation still rising as rows are added, is overfitting: more data or more "
         "regularisation should help.",
         "Two curves that meet early at a low score and stay flat show underfitting: add capacity or "
         "better features, because more rows will not move them.",
         "Cross-validation (k-fold CV) repeats the split k times, so the train-versus-validation gap is "
         "an average and not the luck of one split. It measures overfitting, it does not fix it."],
        example="""
from sklearn.datasets import make_classification
from sklearn.model_selection import learning_curve
from sklearn.tree import DecisionTreeClassifier
X, y = make_classification(n_samples=600, flip_y=0.1,
                           random_state=0)
m = DecisionTreeClassifier(max_depth=4, random_state=0)
n, tr, va = learning_curve(m, X, y, cv=5,
                           train_sizes=[0.1, 0.4, 1.0])
r = lambda s: s.mean(axis=1).round(2).tolist()
print(n.tolist())   # [48, 192, 480]
print(r(tr))        # [1.0, 0.97, 0.95]  train falls
print(r(va))        # [0.82, 0.85, 0.91] validation rises
""",
        trap="A falling training score on a learning curve is normal, not a bug. A few rows are easy to "
             "memorise, more rows are not, so the training score drops while validation rises to meet it."),
    "bias-variance": lesson(
        "Every prediction error has three sources. Knowing which one dominates tells you whether to make "
        "the model simpler, more flexible, or leave it alone.",
        ["Bias is error from a model that is too simple: it misses in the same direction whatever "
         "training data it gets. Underfitting is high bias.",
         "Variance is how much the model changes when it is trained on a different sample of the same "
         "kind of data. Overfitting is high variance.",
         "For squared error, expected error = bias^2 + variance + noise. Note that bias is squared and "
         "the other two are not.",
         "Noise is the irreducible error: identical inputs can have different labels, so no model and no "
         "amount of data removes it.",
         "Stronger regularisation or a simpler model lowers variance and raises bias. More data lowers "
         "variance but does not lower bias or noise."],
        example="""
import numpy as np
true = 50.0
# same input, models trained on 4 different samples
preds = np.array([44.0, 46.0, 48.0, 46.0])
bias2 = (preds.mean() - true) ** 2   # (46 - 50)^2
var = preds.var()                    # spread around 46
noise = 1.0
print(bias2, var)                    # 16.0 2.0
print(bias2 + var + noise)           # 19.0
""",
        trap="Adding bias instead of bias squared gives the wrong total. Also, the neat three-part split "
             "holds for squared error only; it does not carry over cleanly to classification accuracy."),
    "capacity": lesson(
        "Capacity is how flexible a model is. Picking the right amount is most of the work of avoiding "
        "both underfitting and overfitting.",
        ["Capacity is the range of shapes a model can fit. A straight line has low capacity; a deep tree "
         "or a high-degree polynomial has high capacity.",
         "Too little capacity underfits. Too much, without enough data or regularisation, lets the model "
         "fit noise as well as the pattern.",
         "A polynomial of degree n-1 can pass through any n points with distinct x values, so its "
         "training error is zero. That tells you nothing about the points in between.",
         "For a decision tree, a larger `max_depth` adds capacity, while `min_samples_leaf`, "
         "`max_leaf_nodes` and `ccp_alpha` restrict it. The leaf count shows how much a tree has used.",
         "For k-nearest neighbours, k=1 is the most flexible setting: every training point is its own "
         "nearest neighbour. A larger k averages more neighbours and is smoother."],
        example="""
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
X, y = make_classification(n_samples=400, flip_y=0.2,
                           random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)
for k in [1, 15]:
    m = KNeighborsClassifier(n_neighbors=k).fit(Xtr, ytr)
    print(k, round(m.score(Xtr, ytr), 2),
          round(m.score(Xte, yte), 2))
# 1 1.0 0.65     train 1.0, test much lower
# 15 0.76 0.75   lower train, better test
""",
        trap="Zero training error is not a perfect model. A curve through every training point has "
             "usually fitted the noise too, and can swing wildly between the points."),
    "regularisation": lesson(
        "Regularisation is the standard way to stop a model leaning too hard on its training data "
        "without throwing away features by hand.",
        ["Regularisation adds a penalty on weight size to the loss, so the model gives up a little "
         "training fit in exchange for smaller, simpler weights.",
         "The L1 penalty is the sum of absolute weights and the L2 penalty is the sum of squared "
         "weights. For weights 1 and -2, L1 is 3 and L2 is 5.",
         "L1 (Lasso) pushes some weights to exactly zero, which acts as feature selection. L2 (Ridge) "
         "shrinks every weight but leaves them non-zero.",
         "The strength knob runs in opposite directions in scikit-learn: a bigger `alpha` in `Ridge` or "
         "`Lasso` is stronger, but a smaller `C` in `LogisticRegression` or `SVC` is stronger.",
         "Choose the strength on validation data or cross-validation, and scale the features first, "
         "because the penalty depends on the units of each column."],
        example="""
import numpy as np
from sklearn.linear_model import Lasso, Ridge
rng = np.random.default_rng(1)
X = rng.normal(size=(200, 4))
# only column 0 matters; its true weight is 5
y = 5 * X[:, 0] + rng.normal(0, 1, 200)
l = Lasso(alpha=0.5).fit(X, y).coef_
r = Ridge(alpha=100).fit(X, y).coef_
print(int((l == 0).sum()), int((r == 0).sum()))  # 3 0
print(r.round(2).tolist())  # [3.2, -0.02, -0.08, -0.04]
""",
        trap="Picking `alpha` by the training score always selects the weakest penalty, because any "
             "penalty can only lower the training fit. And a bigger `C` means less regularisation, "
             "not more."),
    "nn-regularisers": lesson(
        "Neural networks have enough weights to memorise almost anything. These four tools keep them "
        "honest, and each has one rule that is easy to break.",
        ["Dropout sets a random share of activations to zero at each training step, so the network "
         "cannot rely on any single unit. It runs only in training mode.",
         "Calling `model.eval()` turns dropout off, so the layer passes its input through unchanged. "
         "In training, PyTorch scales the kept values by 1/(1-p) to keep the average the same.",
         "Early stopping watches validation loss, stops after `patience` epochs in a row without a new "
         "best, and keeps the weights from the best epoch, not the last one.",
         "Data augmentation makes changed copies of training inputs that keep the same label, such as "
         "a small shift or flip of an image. It is applied to training data only.",
         "Weight decay pulls every weight a little toward zero at each step. In PyTorch it is the "
         "`weight_decay` argument of the optimiser."],
        example="""
import torch
import torch.nn as nn
torch.manual_seed(0)
d = nn.Dropout(p=0.5)
x = torch.ones(6)
print(d(x).tolist())  # [2.0, 0.0, 0.0, 2.0, 2.0, 0.0]
d.eval()
print(d(x).tolist())  # [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
""",
        trap="Forgetting `model.eval()` before predicting leaves dropout on, so the same input gives "
             "different, worse answers each time. Augmenting validation or test data is the matching "
             "mistake: those sets must look like real inputs."),
    "data-ensembles": lesson(
        "When one model overfits, two reliable fixes are to give it more real data or to average many "
        "models. Each fix helps with one kind of error.",
        ["More representative training rows reduce variance: noise averages out and memorising gets "
         "harder. They do not fix underfitting.",
         "Bagging trains many models, each on a bootstrap sample (rows drawn with replacement), and "
         "averages their predictions. A random forest is bagged decision trees.",
         "Bagging mainly reduces variance, so it suits deep trees that overfit. Boosting adds shallow "
         "trees one after another, each correcting the errors left so far, and mainly reduces bias.",
         "More trees in a random forest do not make it overfit; the gain just levels off. More "
         "boosting rounds can overfit.",
         "A bootstrap sample holds about 63% of the distinct rows. The rows left out (out-of-bag) can "
         "score each tree without a separate validation set."],
        example="""
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
X, y = make_classification(n_samples=600, flip_y=0.1,
                           random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)
t = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr)
rf = RandomForestClassifier(random_state=0)  # 100 trees
f = rf.fit(Xtr, ytr)
print(round(t.score(Xte, yte), 2))   # 0.82  one deep tree
print(round(f.score(Xte, yte), 2))   # 0.91  the forest
""",
        trap="Copying every row to double the dataset is not more data. Copies carry no new "
             "information; they act like extra passes over the same rows. Only new, independent rows "
             "reduce variance."),
    "double-descent": lesson(
        "The classic rule says a model with too much capacity must overfit. Very large models break "
        "that rule, and this explains why huge networks still work.",
        ["The classic picture is a U: as capacity grows, test error falls, then rises once the model "
         "starts fitting noise.",
         "The interpolation threshold is the point where the model is just big enough to fit the "
         "training data exactly, roughly when parameters equal training rows. Test error peaks there.",
         "Past that point test error can fall a second time. This second fall is called double descent.",
         "Beyond the threshold many different solutions fit the training data perfectly, and training "
         "tends to settle on a small, smooth one. This is called implicit regularisation.",
         "A big network can fit even randomly shuffled labels, so it has the capacity to memorise. "
         "Whether it has generalised must be measured on held-out data, not guessed from its size."],
        example="""
test error
 |  \\            /\\
 |   \\          /  \\
 |    \\__    __/    \\___
 |       \\__/           \\_____
 +----------------+-------------> model size
  classic U       ^  second descent
                  params ~ training rows
""",
        lang="text",
        trap="\"More parameters than training rows means it must overfit\" is false for deep networks. "
             "The risky zone is near the threshold, where the model can only just fit the data, and "
             "even that is settled by measuring, not by counting."),
    "llm-finetune": lesson(
        "A large language model can memorise a small fine-tuning set in a few passes. Reading two loss "
        "numbers tells you when to stop and which checkpoint to keep.",
        ["Track two losses: training loss on the examples the model learns from, and eval loss on "
         "held-out examples it never trains on.",
         "Training loss that keeps falling while eval loss rises means the model is memorising. Keep "
         "the checkpoint with the lowest eval loss, not the last one.",
         "Perplexity is `exp(loss)`. A training perplexity close to 1 means the model predicts its "
         "training text almost perfectly, which on a small dataset is memorisation.",
         "Things that reduce overfitting: fewer epochs (1 to 3 is a sensible start), a lower learning "
         "rate, more varied and deduplicated data, and LoRA, which trains only small added matrices.",
         "A model that repeats training answers word for word on similar prompts has memorised them. "
         "That is also a privacy risk if the data held personal details."],
        example="""
epoch  train loss  eval loss
1      1.60        1.45
2      1.10        1.30   <- lowest eval: keep this one
3      0.60        1.38
4      0.20        1.62   memorising

exp(0.20) = 1.22   training perplexity close to 1
""",
        lang="text",
        trap="Falling training loss alone proves nothing: it only shows the model fits the examples it "
             "has seen. LoRA does not make overfitting impossible either; a large adapter can still "
             "memorise a small dataset."),
    "val-overfit": lesson(
        "Validation data is never trained on, yet you can still overfit it. Knowing how keeps you from "
        "trusting a score that will not hold up later.",
        ["Each time you keep a change because the validation score went up, you fit that set a little. "
         "No weights see it, but your choices do.",
         "The best of many noisy scores is biased upward. Try enough variants on a small validation "
         "set and one will look good by luck alone.",
         "This is why a team that tops a public leaderboard after hundreds of submissions can drop on "
         "the private one: their choices fitted the noise of the small public slice.",
         "`GridSearchCV.best_score_` is the highest of many cross-validation scores, so it is "
         "optimistic. It is not a fair estimate of performance on new data.",
         "For an honest number, keep a test set that you score once at the end, or use nested "
         "cross-validation, where an outer loop scores the whole tuning process."],
        example="""
import numpy as np
rng = np.random.default_rng(0)
y = rng.integers(0, 2, 50)       # 50 validation labels
# 200 "models" that only flip a coin (true skill 0.5)
guesses = rng.integers(0, 2, (200, 50))
acc = (guesses == y).mean(axis=1)
print(acc[0], acc.max())         # 0.52 0.68
""",
        trap="\"The model never trained on it, so the score is unbiased\" is wrong. Hundreds of "
             "decisions made by looking at one evaluation set fit its noise, and the reported score "
             "ends up too high."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ symptoms
    mcq("What is overfitting, in plain words?",
        ["The model learns its training rows' noise and does worse on new data",
         "The model is too simple, so it does badly on both old and new data",
         "The model learns too slowly, so training stops before it is ready",
         "The model has seen too few features, so it guesses the common class"], 0,
        "Think of a student who memorised last year's answers.",
        "Overfitting = great on data it has seen, worse on data it hasn't. Noise here means random quirks that won't repeat.",
        analogy="Tests that pass because the expected values are hard-coded: green in CI, broken on real input.",
        topic="symptoms", level=1),
    mcq("Train accuracy 62%, validation accuracy 60%, and a simple rule-of-thumb baseline gets 85%. What is the diagnosis?",
        ["Underfitting: the model is too weak for the pattern",
         "Overfitting: the model has memorised the training rows",
         "Leakage: the model has seen the validation rows",
         "A good fit: the two scores are close to each other"], 0,
        "Both scores are low and close together.",
        "Small gap + low scores = underfitting (high bias). Try a more flexible model, better features, or less regularisation.",
        topic="symptoms", level=1),
    tf("A small gap between training and validation scores always means the model is good.", False,
       "Both scores could be bad.",
       "A small gap only says it isn't overfitting much. If both scores are poor, it is underfitting.",
       topic="symptoms", level=1),
    out("train_acc, val_acc = 0.99, 0.71\ngap = train_acc - val_acc\nprint('overfit' if gap > 0.1 else 'ok', round(gap, 2))",
        ["overfit 0.28", "ok 0.28", "overfit 0.71", "ok 0.99"], 0,
        "Subtract, then compare with 0.1.",
        "A 28-point train/val gap is a classic overfitting signal.",
        topic="symptoms", level=1),
    out("from sklearn.datasets import make_classification\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.tree import DecisionTreeClassifier\nX, y = make_classification(n_samples=300, n_features=20, flip_y=0.2, random_state=0)\nXtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)\nt = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr)\nprint(t.score(Xtr, ytr), round(t.score(Xte, yte), 2))",
        ["1.0 0.67", "0.67 0.67", "1.0 1.0", "0.85 0.84"], 0,
        "An unlimited tree keeps splitting until every training leaf is pure.",
        "With no max_depth, a decision tree memorises the training set (score 1.0) but does much worse on test data with 20% label noise.",
        topic="symptoms", level=2),
    mcq("Which pair of numbers most clearly shows overfitting?",
        ["train loss 0.05, val loss 0.90", "train loss 0.80, val loss 0.82", "train loss 0.30, val loss 0.28", "train loss 1.20, val loss 1.25"], 0,
        "What happens to each of the two losses when a model memorises its rows?",
        "Training loss tiny, validation loss high: the model fits what it saw and fails on the rest.",
        topic="symptoms", level=2),
    tf("Validation loss can be slightly lower than training loss without any bug, for example when dropout is active during training only.", True,
       "What does dropout do to training-time predictions?",
       "Dropout and augmentation make training harder than evaluation, and training loss is often averaged over an epoch while the model was still improving. A small reverse gap is normal; a huge one hints at leakage or an easy validation set.",
       topic="symptoms", level=3),
    mcq("Your model's validation accuracy is 98% but production accuracy is 70%, and train accuracy is 99%. Train and val are close. What is the most likely issue?",
        ["Leakage or shift, which a better validation set would show",
         "Classic overfitting, which more dropout should fix",
         "Underfitting, which a bigger model should fix",
         "Chance, which averaging over several random seeds should fix"], 0,
        "Overfitting shows up as a train/val gap. Is there one?",
        "Train is close to val, so the model generalises to the validation set. The problem is that validation does not represent production: either information leaked into it, or production data looks different (distribution shift).",
        topic="symptoms", level=3),

    # ------------------------------------------------------------------ curves
    mcq("What does a learning curve plot?",
        ["The train and validation scores against training set size",
         "The train and validation scores against a hyperparameter",
         "The training loss against the learning rate that was used",
         "The validation loss against the number of model weights"], 0,
        "It helps you decide whether a data-labelling budget is worth it.",
        "A learning curve varies training set size. A validation curve varies one hyperparameter.",
        topic="curves", level=1),
    fill("A plot of train and validation score as you vary ONE hyperparameter (e.g. max_depth) is a ________ curve.",
         "validation",
         "sklearn has a function with this name.",
         "sklearn.model_selection.validation_curve scores the model at each hyperparameter value. learning_curve varies the training size.",
         topic="curves", level=1),
    mcq("On a learning curve, training score stays high, validation score is much lower but still rising as data grows. What should help?",
        ["More training data",
         "A bigger model",
         "Less regularisation",
         "Fewer training rows"], 0,
        "What does the trend at the right end tell you?",
        "A big gap that shrinks with more data is the variance (overfitting) picture. More data, or more regularisation, should help.",
        diagram="""
 score
  | train ------------------
  |                 ___----  val (still rising)
  |          __----
  |    __----
  +-------------------------> training set size
""",
        topic="curves", level=2),
    mcq("On a learning curve, training and validation scores meet early at a low value and stay flat as data grows. What should you try?",
        ["A more flexible model or better features",
         "Ten times more rows of the same kind",
         "More dropout or a stronger weight penalty",
         "A smaller model with the same features"], 0,
        "The curves have already met. Can more data close a gap that isn't there?",
        "Both curves plateau low = high bias (underfitting). The gap is already closed, so more data won't help much. Add capacity or features, or reduce regularisation.",
        topic="curves", level=2),
    out("import numpy as np\nfrom sklearn.datasets import load_iris\nfrom sklearn.model_selection import learning_curve\nfrom sklearn.tree import DecisionTreeClassifier\nX, y = load_iris(return_X_y=True)\nsizes, tr, va = learning_curve(DecisionTreeClassifier(random_state=0), X, y, train_sizes=[0.3, 1.0], cv=5)\nprint(sizes.tolist(), tr.shape)",
        ["[36, 120] (2, 5)", "[45, 150] (2, 5)", "[0.3, 1.0] (2, 5)", "[36, 120] (5, 2)"], 0,
        "Sizes are fractions of the TRAINING part of each fold (4/5 of 150).",
        "Each fold trains on 120 rows, so 0.3 -> 36 and 1.0 -> 120. Scores come back as (n_sizes, n_folds).",
        topic="curves", level=3),
    out("import numpy as np\nfrom sklearn.datasets import make_classification\nfrom sklearn.model_selection import validation_curve\nfrom sklearn.tree import DecisionTreeClassifier\nX, y = make_classification(n_samples=400, n_features=10, flip_y=0.15, random_state=0)\ntr, va = validation_curve(DecisionTreeClassifier(random_state=0), X, y, param_name='max_depth', param_range=[1, 3, 20], cv=5)\nprint([round(float(s), 2) for s in tr.mean(axis=1)])",
        ["[0.81, 0.86, 1.0]", "[1.0, 0.86, 0.81]", "[0.81, 0.81, 0.81]", "[0.5, 0.7, 0.9]"], 0,
        "Deeper trees can fit the training folds more closely.",
        "Training score rises with depth and reaches 1.0 at depth 20. The validation score is what you use to pick the depth.",
        topic="curves", level=3),
    mcq("How does k-fold cross-validation help you detect overfitting compared with one train/test split?",
        ["It shows the average train/validation gap and its spread",
         "It shows which training rows the model has memorised",
         "It stops the model from fitting noise in each training fold",
         "It closes the gap by averaging the k models into one"], 0,
        "One split = one sample of the score.",
        "One split gives one score, which may be lucky or unlucky; k folds give k of them. CV detects and measures; it doesn't fix. Comparing mean train score vs mean CV score (return_train_score=True) shows the gap reliably.",
        topic="curves", level=2),
    mcq("A validation curve over regularisation strength shows the best score at alpha=1, but scores from alpha=0.3 to 3 are all within one standard error. Which alpha is a sensible pick?",
        ["alpha=3, the simplest model among the tied ones",
         "alpha=1, the model with the highest mean score",
         "alpha=0.3, the most flexible among the tied ones",
         "alpha=1.4, the average of the three tied models"], 0,
        "When scores tie within noise, which model is safer?",
        "The 'one standard error rule' prefers the simplest (most regularised) model whose score is within one SE of the best. alpha=1 has the top mean, but differences inside the noise aren't real.",
        topic="curves", level=4),

    # ------------------------------------------------------------------ bias-variance
    mcq("In the bias-variance picture, what is 'bias'?",
        ["Error from assumptions that are too simple for the pattern",
         "Error from reacting strongly to which rows were sampled",
         "Error from random noise in the labels of the training rows",
         "Error from stopping the training after too many epochs"], 0,
        "A straight line through a curve is always off in the same way.",
        "Bias = systematic error from being too simple. Variance = sensitivity to which training data you happened to get.",
        diagram="""
   low bias,   low var : darts tight on the bullseye
   high bias,  low var : tight cluster, off-centre
   low bias,  high var : scattered around the bullseye
   high bias, high var : scattered and off-centre
""",
        topic="bias-variance", level=1),
    tf("High variance means that if you trained the model on a different sample of the same kind of data, it could end up very different.", True,
       "Variance = how much it wobbles across training sets.",
       "Overfitting models have high variance: small changes in the training data change predictions a lot.",
       topic="bias-variance", level=1),
    mcq("Which pairing is right?",
        ["Underfitting ~ high bias; overfitting ~ high variance",
         "Underfitting ~ high variance; overfitting ~ high bias",
         "Underfitting ~ high bias; overfitting ~ even higher bias",
         "Underfitting ~ high noise; overfitting ~ low variance"], 0,
        "Too simple = always off in the same way.",
        "Too simple -> high bias (underfit). Too flexible -> high variance (overfit). Good models balance the two.",
        topic="bias-variance", level=1),
    out("bias, variance, noise = 2.0, 3.0, 1.0\nexpected_mse = bias ** 2 + variance + noise\nprint(expected_mse)",
        ["8.0", "6.0", "14.0", "36.0"], 0,
        "Bias is squared; variance is already a squared quantity.",
        "Expected squared error = bias^2 + variance + irreducible noise = 4 + 3 + 1 = 8.",
        topic="bias-variance", level=2),
    mcq("What is 'irreducible error' (noise) in the bias-variance decomposition?",
        ["Error from randomness in the label that features can't explain",
         "Error from a model class that is too simple for the true pattern",
         "Error from the model changing whenever its training rows change",
         "Error from training that was stopped before the loss was lowest"], 0,
        "Even a perfect model can't predict a coin flip.",
        "If two identical inputs can have different labels, some error is unavoidable. It sets the floor on test error.",
        topic="bias-variance", level=2),
    out("import numpy as np\nrng = np.random.default_rng(0)\nx0 = 0.25; true = np.sin(2 * np.pi * x0)\npreds = {1: [], 3: [], 9: []}\nfor _ in range(300):\n    x = rng.uniform(0, 1, 20); y = np.sin(2 * np.pi * x) + rng.normal(0, 0.3, 20)\n    for d in preds:\n        preds[d].append(np.polyval(np.polyfit(x, y, d), x0))\nfor d, p in preds.items():\n    print(d, round(float(np.mean(p) - true) ** 2, 2), round(float(np.var(p)), 2))",
        ["1 0.24 0.03\n3 0.0 0.02\n9 0.0 0.43", "1 0.0 0.43\n3 0.0 0.02\n9 0.24 0.03", "1 0.24 0.43\n3 0.0 0.02\n9 0.0 0.03", "1 0.0 0.03\n3 0.0 0.02\n9 0.24 0.43"], 0,
        "A straight line can't bend to follow a sine wave; a degree-9 curve bends to follow the noise.",
        "Degree 1 is consistently wrong at x = 0.25 (high bias, low variance). Degree 9 is right on average but swings across training sets (high variance). Degree 3 gets both low: the sweet spot.",
        question="300 noisy training sets from a sine curve; polynomials of degree 1, 3 and 9 predict at x = 0.25. Each row prints: degree, bias^2, variance. What does it print?",
        topic="bias-variance", level=3),
    mcq("In the derivation E[(y - f_hat(x))^2] = noise + bias^2 + variance, why do the cross terms disappear?",
        ["Each one averages to zero, as it has an independent zero-mean factor",
         "Each one is negative, so it cancels one of the squared terms",
         "Each one is zero for linear models, and small for other models",
         "Each one is dropped, so the formula is only an approximation"], 0,
        "Expand the square around E[f_hat] and look at one cross term at a time.",
        "Write y - f_hat = (y - f) + (f - E f_hat) + (E f_hat - f_hat). Noise has mean 0 and is independent of f_hat, and the deviation of f_hat from its own mean averages to 0, so every cross term has expectation 0. The formula is exact for any model.",
        topic="bias-variance", level=4),
    tf("For classification with 0-1 loss, test error splits neatly into bias^2 + variance + noise exactly like squared error.", False,
       "The clean decomposition relies on squared loss.",
       "For 0-1 loss there is no simple additive decomposition; variance can even help when the bias is high. The clean formula is for squared error (other losses need more complex versions).",
       topic="bias-variance", level=4),

    # ------------------------------------------------------------------ capacity
    mcq("What does 'model capacity' mean?",
        ["How complex a pattern the model can fit",
         "How many training rows the model can hold",
         "How many requests the model can serve at once",
         "How much disk space the model's file takes"], 0,
        "A straight line has little; a deep tree has a lot.",
        "Higher capacity = can fit more complex shapes, including noise. Too little underfits, too much (without regularisation or data) overfits.",
        topic="capacity", level=1),
    out("import numpy as np\nx = np.linspace(0, 1, 8)\ny = np.sin(2 * np.pi * x)\nfor deg in [1, 7]:\n    fit = np.polyval(np.polyfit(x, y, deg), x)\n    print(deg, round(float(np.mean((fit - y) ** 2)), 3))",
        ["1 0.28\n7 0.0", "1 0.0\n7 0.28", "1 0.28\n7 0.28", "1 0.5\n7 0.1"], 0,
        "A degree-7 polynomial has 8 coefficients. How many points are there?",
        "With 8 points, degree 7 can pass through every one: training error 0. That says nothing about the points in between.",
        topic="capacity", level=2),
    mcq("Which change INCREASES a decision tree's capacity?",
        ["Raising max_depth",
         "Raising ccp_alpha",
         "Raising min_samples_leaf",
         "Lowering max_leaf_nodes"], 0,
        "Which one lets the tree split more?",
        "Deeper trees can carve finer regions. min_samples_leaf, max_leaf_nodes and ccp_alpha (the pruning strength) all restrict the tree when changed in these directions.",
        topic="capacity", level=2),
    tf("For k-nearest neighbours, k=1 is the most flexible (highest variance) setting.", True,
       "With k=1 each prediction copies one training point.",
       "k=1 follows every noisy point (training accuracy 100% on distinct points). Larger k averages more neighbours: smoother, more bias, less variance.",
       topic="capacity", level=2),
    out("from sklearn.datasets import make_classification\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.neighbors import KNeighborsClassifier\nX, y = make_classification(n_samples=300, n_features=5, flip_y=0.2, random_state=1)\nXtr, Xte, ytr, yte = train_test_split(X, y, random_state=1)\nfor k in [1, 25]:\n    m = KNeighborsClassifier(n_neighbors=k).fit(Xtr, ytr)\n    print(k, m.score(Xtr, ytr), round(m.score(Xte, yte), 2))",
        ["1 1.0 0.68\n25 0.84 0.76", "1 0.84 0.76\n25 1.0 0.68", "1 1.0 1.0\n25 0.84 0.76", "1 0.68 0.68\n25 0.76 0.76"], 0,
        "With k=1, every training point's nearest neighbour is itself.",
        "k=1 scores 1.0 on training data (memorising) but lower on test. k=25 is smoother: lower train score, better test score.",
        topic="capacity", level=3),
    mcq("Which statement about the number of parameters as a measure of capacity is most accurate?",
        ["It's a rough guide: the way the model is trained matters too",
         "It's an exact measure: twice the parameters, twice the capacity",
         "It's a misleading guide: it has no link with what a model can fit",
         "It's a safe rule: the model with more parameters overfits more"], 0,
        "A 100M-parameter net with strong weight decay vs one without.",
        "Effective capacity is what the model can actually fit given how it's trained. Regularisation, early stopping, the data and SGD itself shrink it, which is why big nets can generalise.",
        topic="capacity", level=3),

    # ------------------------------------------------------------------ regularisation
    mcq("What does regularisation do, in plain words?",
        ["Adds a penalty for complexity, such as large weights",
         "Adds more rows, so that the noise is averaged out",
         "Rescales the features, so that all have equal weight",
         "Removes the outliers, so that the loss gets smaller"], 0,
        "Two models have the same training error. Which one should win?",
        "The loss becomes error + lambda x penalty. The model trades a little training fit for simpler, smoother behaviour.",
        analogy="Like a code reviewer who rejects clever special cases unless they really pay for themselves.",
        topic="regularisation", level=1),
    out("w = [3.0, -4.0]\nl1 = sum(abs(v) for v in w)\nl2 = sum(v ** 2 for v in w)\nprint(l1, l2)",
        ["7.0 25.0", "1.0 25.0", "7.0 5.0", "-1.0 25.0"], 0,
        "L1 adds absolute values; L2 (as used in ridge) adds squares.",
        "L1 penalty = |3| + |-4| = 7. L2 penalty (sum of squares) = 9 + 16 = 25.",
        topic="regularisation", level=1),
    mcq("What is the key practical difference between L1 (Lasso) and L2 (Ridge) regularisation?",
        ["L1 can make weights exactly zero; L2 only shrinks them",
         "L2 can make weights exactly zero; L1 only shrinks them",
         "L1 is meant for classification; L2 is meant for regression",
         "L1 penalises large weights; L2 penalises small weights"], 0,
        "Which one is famous for 'sparse' models?",
        "L1's penalty has a sharp corner at zero, so the optimum often sits exactly at zero, which works as feature selection. L2's penalty is smooth, so weights get small but almost always stay non-zero.",
        topic="regularisation", level=1),
    out("import numpy as np\nfrom sklearn.linear_model import Lasso, Ridge\nrng = np.random.default_rng(0)\nX = rng.normal(size=(100, 10))\ny = 3 * X[:, 0] - 2 * X[:, 1] + rng.normal(0, 0.5, 100)\nlasso = Lasso(alpha=0.1).fit(X, y)\nridge = Ridge(alpha=1.0).fit(X, y)\nprint(int(np.sum(lasso.coef_ == 0)), int(np.sum(ridge.coef_ == 0)))",
        ["8 0", "0 8", "8 8", "0 0"], 0,
        "Only 2 of the 10 features matter. Which model zeros the rest?",
        "Lasso sets the 8 useless coefficients exactly to 0. Ridge shrinks them toward 0 but leaves them non-zero.",
        topic="regularisation", level=2),
    mcq("In sklearn, LogisticRegression has a parameter C. What does a SMALLER C do?",
        ["Makes the penalty stronger, so the model is simpler",
         "Makes the penalty weaker, so the model is more flexible",
         "Makes the solver stop sooner, after fewer iterations",
         "Makes the decision threshold lower, so recall goes up"], 0,
        "In Ridge, a bigger alpha means a bigger penalty. Does C point the same way?",
        "C = 1 / lambda. Small C = big penalty = smaller weights. The same holds for SVC and LinearSVC. Ridge/Lasso use alpha, where bigger = stronger.",
        topic="regularisation", level=2),
    out("import numpy as np\nfrom sklearn.linear_model import Ridge\nrng = np.random.default_rng(0)\nX = rng.normal(size=(50, 3)); y = X @ np.array([4.0, -2.0, 1.0])\nfor a in [0.01, 100, 10000]:\n    print(a, round(float(np.abs(Ridge(alpha=a).fit(X, y).coef_).sum()), 2))",
        ["0.01 7.0\n100 2.38\n10000 0.04", "0.01 0.04\n100 2.38\n10000 7.0", "0.01 7.0\n100 7.0\n10000 7.0", "0.01 7.0\n100 2.38\n10000 0.0"], 0,
        "In Ridge, alpha is the penalty strength.",
        "Tiny alpha: coefficients near the true 4, -2, 1 (sum of sizes 7). Bigger alpha shrinks them toward zero, smoothly and never exactly to zero.",
        topic="regularisation", level=2),
    out("import numpy as np\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.datasets import make_classification\nX, y = make_classification(n_samples=200, n_features=5, random_state=0)\nfor C in [0.001, 1000]:\n    m = LogisticRegression(C=C, max_iter=1000).fit(X, y)\n    print(C, round(float(np.abs(m.coef_).max()), 2))",
        ["0.001 0.09\n1000 2.87", "0.001 2.87\n1000 0.09", "0.001 2.87\n1000 2.87", "0.001 0.0\n1000 2.87"], 0,
        "C goes the opposite way from alpha.",
        "C=0.001 is a huge penalty, so weights stay tiny. C=1000 is almost no penalty, so weights grow.",
        topic="regularisation", level=3),
    tf("You should usually scale features (e.g. StandardScaler) before L1 or L2 regularisation.", True,
       "The penalty treats a weight of 1 the same for 'metres' and 'millimetres'.",
       "The penalty depends on weight size, which depends on feature units. Without scaling, features in small units get penalised more than ones in large units for no good reason.",
       topic="regularisation", level=3),
    mcq("Two features are almost identical copies of each other. How do Lasso and Ridge usually treat them?",
        ["Lasso tends to keep one; Ridge shares the weight",
         "Ridge tends to keep one; Lasso shares the weight",
         "Lasso drops both copies; Ridge keeps both at full weight",
         "Both share the weight equally between the copies"], 0,
        "Compare the two penalties for weights (2, 0) and (1, 1).",
        "Spreading weight across copies lowers the L2 penalty, so Ridge shares. L1 is indifferent to how it splits, so it often picks one arbitrarily. Elastic Net mixes both behaviours.",
        topic="regularisation", level=3),
    fill("The sklearn model that mixes L1 and L2 penalties (controlled by l1_ratio) is ________.",
         "ElasticNet",
         "Elastic: stretches between the two.",
         "ElasticNet(alpha, l1_ratio) blends Lasso-style sparsity with Ridge-style grouping of correlated features.",
         topic="regularisation", level=3),
    mcq("From a probabilistic view, what does L2 regularisation correspond to?",
        ["A Gaussian prior on the weights",
         "A Laplace prior on the weights",
         "A uniform prior on the weights",
         "A Gaussian prior on the features"], 0,
        "Penalty = negative log prior.",
        "The penalised fit is the MAP estimate: penalty = -log prior. -log of a Gaussian density is proportional to w^2, giving the L2 penalty. -log of a Laplace density is proportional to |w|, giving L1. The Laplace's sharp peak at 0 is why L1 makes zeros.",
        topic="regularisation", level=4),
    mcq("You train with torch.optim.AdamW. You cut the learning rate from 1e-3 to 1e-4 and leave weight_decay=0.01 as it is. What happens to the shrinkage that weight decay causes in each step?",
    ["It gets 10 times weaker, as each step shrinks w by lr x 0.01 x w",
     "It stays the same, as decoupled decay does not use the lr at all",
     "It gets 10 times stronger, as smaller updates no longer hide it",
     "It stops completely, as Adam's scaling cancels a decay this small"], 0,
    "Decoupled from the gradient does not mean decoupled from everything.",
    "PyTorch's AdamW applies w -= lr * weight_decay * w, separate from the gradient and from Adam's scaling, but still multiplied by the learning rate. So a lower rate, or a schedule that decays it, also weakens the regularisation of each step. When you change the learning rate a lot, tune weight_decay again too.",
    topic="regularisation", level=4),
    tf("In sklearn's Ridge, the intercept is also shrunk toward zero by alpha.", False,
       "Would penalising the overall offset make sense?",
       "The intercept is not penalised (the data is centred internally when fit_intercept=True). Shrinking it would just bias predictions toward 0.",
       topic="regularisation", level=4),

    # ------------------------------------------------------------------ nn-regularisers
    mcq("What is dropout in a neural network?",
        ["Randomly zeroing some activations at each training step",
         "Randomly removing some training rows at each epoch",
         "Permanently deleting the neurons with small weights",
         "Permanently freezing some layers after a few epochs"], 0,
        "Like a team where random members are absent each day.",
        "Each step a random subset of activations is set to zero, so the network can't rely on any one neuron and learns redundant, robust features. Dropout is turned off at evaluation time.",
        analogy="Like chaos testing: randomly kill services so the system can't depend on any single one.",
        topic="nn-regularisers", level=1),
    mcq("What is early stopping?",
        ["Stop when validation loss stops improving",
         "Stop when training loss stops improving",
         "Stop when validation loss reaches zero",
         "Stop when a fixed number of epochs is done"], 0,
        "Which signal shows that the model has begun to memorise?",
        "Training loss keeps falling, but past some point validation loss rises. Early stopping halts there and keeps the checkpoint from the best validation point.",
        diagram="""
 loss
  |\\
  | \\   val          ___---
  |  \\_______----'''
  |   \\___  train
  |       '''----______
  +-----------^-----------> epochs
           stop here
""",
        topic="nn-regularisers", level=1),
    mcq("What is data augmentation for an image classifier?",
        ["Adding flipped, cropped or rotated copies with the same label",
         "Adding flipped, cropped or rotated copies to the test set",
         "Adding unlabelled images and letting the model guess the label",
         "Adding more pixels to each image by raising its resolution"], 0,
        "A cat flipped left-to-right is still a cat.",
        "Augmentation teaches the model that some changes don't matter, which acts like having more data. It is applied to training data only.",
        topic="nn-regularisers", level=1),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nd = nn.Dropout(p=0.5)\nx = torch.ones(8)\nd.eval()\nprint(d(x).sum().item())",
        ["8.0", "4.0", "0.0", "16.0"], 0,
        "What does dropout do in eval mode?",
        "In eval() mode dropout does nothing, so the output is the input and the sum is 8.0. Forgetting model.eval() at inference is a common bug.",
        topic="nn-regularisers", level=2),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nd = nn.Dropout(p=0.5)\nd.train()\nprint(sorted(set(d(torch.ones(1000)).tolist())))",
        ["[0.0, 2.0]", "[0.0, 1.0]", "[0.0, 0.5]", "[1.0]"], 0,
        "PyTorch uses 'inverted' dropout: it scales the survivors during training.",
        "Kept values are divided by (1 - p) = 0.5, so they become 2.0. That keeps the expected value the same, so nothing needs rescaling at test time.",
        topic="nn-regularisers", level=3),
    out("val = [0.90, 0.70, 0.60, 0.62, 0.61, 0.65, 0.70]\nbest, best_epoch, waited, patience = float('inf'), None, 0, 2\nfor epoch, v in enumerate(val):\n    if v < best:\n        best, best_epoch, waited = v, epoch, 0\n    else:\n        waited += 1\n        if waited >= patience:\n            break\nprint(best_epoch, epoch)",
        ["2 4", "2 6", "4 4", "6 6"], 0,
        "Patience counts epochs WITHOUT improvement after the best one.",
        "Best val loss 0.60 at epoch 2. Epochs 3 and 4 don't beat it, so with patience=2 training stops at epoch 4, keeping the epoch-2 weights.",
        topic="nn-regularisers", level=2),
    tf("Data augmentation should be applied to the validation and test sets too, so they match the training data.", False,
       "Should the exam be different from what users will send?",
       "Random augmentation is for training only. Validation and test should look like real inputs. (Test-time augmentation, averaging predictions over fixed variants, is a separate deliberate technique.)",
       topic="nn-regularisers", level=2),
    mcq("Which augmentation would HURT a handwritten-digit classifier?",
        ["Random rotations by 180 degrees",
         "Random shifts by a few pixels",
         "Random rotations by a few degrees",
         "Random small changes of stroke width"], 0,
        "Augmentation must not change the label.",
        "Augmentations must preserve the label. Rotating a 6 by 180 degrees makes a 9, so it teaches the model the wrong answer.",
        topic="nn-regularisers", level=3),
    mcq("Why is dropout often described as training an ensemble?",
        ["Each step trains a random sub-network, and they share weights",
         "Each step trains a separate network, and they share no weights",
         "Each step corrects the errors of the last one, as in boosting",
         "Each step saves a checkpoint, and the last few are averaged"], 0,
        "How many different masks are possible for n units?",
        "With n units there are 2^n possible thinned networks. Weight sharing plus the (1-p) scaling makes the full network at test time a cheap approximation to averaging them.",
        topic="nn-regularisers", level=4),
    mcq("For linear regression trained with gradient descent from zero weights, how does early stopping relate to L2 regularisation?",
        ["Fewer steps act like a larger L2 penalty",
         "Fewer steps act like a smaller L2 penalty",
         "Fewer steps act like an L1 penalty, giving zeros",
         "Fewer steps have no effect on the weight sizes"], 0,
        "Where do the weights start, and how far can they move in t steps?",
        "Weights start at zero and move toward the least-squares solution. Stopping after t steps limits how far they travel; for quadratic losses this is approximately L2 with lambda ~ 1 / (learning rate x t).",
        topic="nn-regularisers", level=4),

    # ------------------------------------------------------------------ data-ensembles
    tf("Getting more (good, representative) training data is one of the most reliable fixes for overfitting.", True,
       "More examples, less room to memorise quirks.",
       "With more data, noise averages out and memorising becomes harder than learning the pattern. It does not fix underfitting.",
       topic="data-ensembles", level=1),
    mcq("What is 'bagging' (bootstrap aggregating)?",
        ["Train models on random resamples and average them",
         "Train models one by one, each fixing the last one's errors",
         "Train models of different types and keep the best one",
         "Train one model on the average of several resamples"], 0,
        "Random forest is the famous example.",
        "Each model sees a bootstrap sample (drawn with replacement). Averaging many noisy models reduces variance.",
        topic="data-ensembles", level=1),
    mcq("Which ensemble method mainly reduces VARIANCE, and which mainly reduces BIAS?",
        ["Bagging reduces variance; boosting reduces bias",
         "Bagging reduces bias; boosting reduces variance",
         "Random forests reduce variance; bagging reduces bias",
         "Boosting reduces variance; random forests reduce bias"], 0,
        "Averaging many deep trees vs adding up many shallow ones.",
        "Bagging averages deep (low-bias, high-variance) trees, so their errors cancel. Boosting adds shallow (high-bias) trees one by one, each fixing remaining errors. A random forest is bagging plus random feature subsets, so it is on the variance side too.",
        topic="data-ensembles", level=2),
    out("from sklearn.datasets import make_classification\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.tree import DecisionTreeClassifier\nfrom sklearn.ensemble import RandomForestClassifier\nX, y = make_classification(n_samples=500, n_features=20, n_informative=5, flip_y=0.1, random_state=0)\nXtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)\nfor m in [DecisionTreeClassifier(random_state=0), RandomForestClassifier(n_estimators=200, random_state=0)]:\n    m.fit(Xtr, ytr)\n    print(m.score(Xtr, ytr), round(m.score(Xte, yte), 2))",
        ["1.0 0.81\n1.0 0.88", "1.0 0.88\n1.0 0.81", "0.81 0.81\n0.88 0.88", "1.0 0.81\n0.88 0.88"], 0,
        "Both fit training data perfectly. Which generalises better?",
        "Both reach 1.0 on training data, but averaging 200 decorrelated trees gives a clearly better test score: lower variance.",
        topic="data-ensembles", level=3),
    tf("Adding more trees to a random forest makes it overfit more.", False,
       "More trees = more averaging.",
       "More trees only lower variance (with diminishing returns). Overfitting in a forest comes from each tree's depth and the data, not the number of trees.",
       topic="data-ensembles", level=2),
    tf("Adding more and more rounds to gradient boosting (with no early stopping) can lead to overfitting.", True,
       "Each round fits the remaining errors, including noise.",
       "Boosting keeps reducing training error, eventually fitting noise. Control it with a small learning_rate, shallow trees, subsampling and early stopping (n_iter_no_change).",
       topic="data-ensembles", level=3),
    out("rho, sigma2 = 0.3, 1.0\nfor B in [1, 10, 1000]:\n    print(B, round(rho * sigma2 + (1 - rho) * sigma2 / B, 3))",
        ["1 1.0\n10 0.37\n1000 0.301", "1 1.0\n10 0.1\n1000 0.001", "1 0.3\n10 0.3\n1000 0.3", "1 1.0\n10 0.73\n1000 0.7"], 0,
        "The first term doesn't shrink with B.",
        "Variance of an average of B models with correlation rho: rho*s^2 + (1-rho)*s^2/B. It levels off at rho*s^2, which is why random forests decorrelate trees with feature subsampling.",
        question="Variance of an average of B equally-correlated models (correlation 0.3). What does this print?",
        topic="data-ensembles", level=4),

    # ------------------------------------------------------------------ double-descent
    mcq("What is 'double descent'?",
        ["Test error falls, rises to a peak, then falls again as models grow",
         "Test error rises, falls to a low point, then rises again as models grow",
         "Training error falls, rises to a peak, then falls again as models grow",
         "Training error falls quickly at first, then slowly, as models grow"], 0,
        "It extends the classic U-shaped curve to very large models.",
        "Classic theory stops at the U. The peak sits around the 'interpolation threshold', where the model can just fit the training data exactly (zero training error). Beyond it, bigger models can generalise better again.",
        diagram="""
 test error
  |\\        /\\
  | \\      /  \\
  |  \\    /    \\___
  |   \\__/         '''---___
  +-------------^--------------> model size
          interpolation threshold
""",
        topic="double-descent", level=3),
    tf("Large deep networks can reach 100% training accuracy (even on random labels) and still generalise well on real labels.", True,
       "Zhang et al., 'Understanding deep learning requires rethinking generalization'.",
       "Capacity alone doesn't predict generalisation. The training procedure (SGD, architecture, implicit regularisation) decides which of the many zero-error solutions you get.",
       topic="double-descent", level=3),
    mcq("In min-norm least squares with n training points and p features, why is the test error worst near p = n?",
        ["Fitting the noise exactly there takes huge weights",
         "The model there has too few weights to fit the signal",
         "The solver there divides by zero and returns random weights",
         "The minimum-norm rule there forces the weights to zero"], 0,
        "Look at the smallest singular value when the matrix is square.",
        "At p = n the system is just solvable and the design matrix is badly conditioned, so interpolating noise needs huge weights. Extra dimensions let the minimum-norm solution spread the fit out with small weights.",
        topic="double-descent", level=4),
    out("import numpy as np\nrng = np.random.default_rng(0)\nn, d = 20, 200\nX = rng.normal(size=(n, d)); Xt = rng.normal(size=(500, d))\nw = rng.normal(size=d) / np.sqrt(d)\ny = X @ w + rng.normal(0, 0.5, n); yt = Xt @ w\nerr = {}\nfor p in [5, 20, 200]:\n    b = np.linalg.pinv(X[:, :p]) @ y\n    err[p] = np.mean((Xt[:, :p] @ b - yt) ** 2)\nprint(max(err, key=err.get))",
        ["20", "5", "200", "None"], 0,
        "n = 20 training points. Where is the interpolation threshold?",
        "Using the first p features with the min-norm fit (pinv), the error peaks at p = n = 20, where the model just interpolates the noise. Both smaller and much larger p do better.",
        question="Min-norm regression with n = 20 points, using the first p features. Which p gives the largest test error?",
        topic="double-descent", level=4),
    mcq("What does 'implicit regularisation' of SGD refer to?",
        ["SGD tends to reach solutions that generalise, with no added penalty",
         "SGD adds a small L2 penalty to the loss, with no need to set it",
         "SGD drops the weights it doesn't need, so the model gets smaller",
         "SGD skips the noisy training rows, so they don't affect the fit"], 0,
        "Many zero-loss solutions exist. Which one does the optimiser land on?",
        "Many weight settings give zero training loss, and the optimiser prefers some of them. For example, gradient descent on least squares from zero converges to the minimum-norm solution. Small-batch noise is also thought to favour flat minima. That's regularisation from the algorithm itself.",
        topic="double-descent", level=4),
    mcq("A practitioner says: 'My network has 10x more parameters than training examples, so it must be overfitting.' What is the best reply?",
        ["Not necessarily: check the score on held-out data",
         "Not necessarily: check that training loss is near zero",
         "Correct: use fewer parameters than training examples",
         "Correct: double descent shows that big nets overfit"], 0,
        "What evidence would show that a model has overfitted?",
        "Overparameterised nets often generalise well, so parameter count vs examples is not a reliable overfitting test for deep nets. The held-out score is the evidence.",
        topic="double-descent", level=3),
    tf("'Grokking' describes a network whose validation accuracy jumps up long after its training accuracy has already reached 100%.", True,
       "Keep training past memorisation, usually with weight decay.",
       "On some small algorithmic tasks, models memorise first and then, much later, switch to a general solution. Weight decay makes it more likely.",
       topic="double-descent", level=4),

    # ------------------------------------------------------------------ llm-finetune
    mcq("You fine-tune an LLM on 2,000 examples. Training loss keeps dropping each epoch, but eval loss starts rising after epoch 2. What is happening?",
        ["Overfitting: it is memorising the training examples",
         "Underfitting: it needs more epochs on these examples",
         "Leakage: the eval examples are also in the training set",
         "Forgetting: it is losing what it learned in pre-training"], 0,
        "Same signature as any other model.",
        "Diverging train and eval loss = overfitting. Keep the checkpoint with the lowest eval loss, use fewer epochs, or lower the learning rate.",
        topic="llm-finetune", level=1),
    out("eval_loss = {100: 1.42, 200: 1.31, 300: 1.27, 400: 1.29, 500: 1.36}\nbest_step = min(eval_loss, key=eval_loss.get)\nprint(best_step, eval_loss[best_step])",
        ["300 1.27", "500 1.36", "100 1.42", "400 1.29"], 0,
        "Pick the checkpoint with the lowest eval loss.",
        "Eval loss bottoms out at step 300 and then rises. That checkpoint is the one to keep (load_best_model_at_end in HF Trainer does this).",
        topic="llm-finetune", level=1),
    out("import math\nfor loss in [2.0, 0.05]:\n    print(round(math.exp(loss), 2))",
        ["7.39\n1.05", "2.0\n0.05", "0.14\n0.95", "7.39\n0.05"], 0,
        "Perplexity = exp(average cross-entropy loss).",
        "A training perplexity near 1.0 means the model predicts its training text almost perfectly: on a small dataset that is memorisation, not skill.",
        topic="llm-finetune", level=2),
    mcq("Which change is LEAST likely to reduce overfitting when fine-tuning an LLM on a small dataset?",
        ["Training for 10 epochs instead of 2",
         "Using low-rank LoRA instead of full tuning",
         "Using a lower learning rate than before",
         "Adding more diverse, deduplicated rows"], 0,
        "Which option gives it more chances to memorise?",
        "More epochs repeat the same examples more times. LoRA limits how many weights change, a lower learning rate makes smaller updates, and more varied data helps.",
        topic="llm-finetune", level=2),
    tf("A fine-tuned model repeating training answers word for word when given similar prompts is a sign of memorisation.", True,
       "Did it learn the style, or copy the text?",
       "Verbatim regurgitation shows the model memorised examples instead of the pattern. It's also a privacy risk if training data contained personal information.",
       topic="llm-finetune", level=2),
    mcq("After fine-tuning on legal Q&A, the model's legal eval improves but it gets worse at general maths and coding. What is this called?",
        ["Catastrophic forgetting",
         "Benchmark contamination",
         "Epoch-wise double descent",
         "Underfitting of legal data"], 0,
        "Compare its maths and coding before and after the fine-tuning.",
        "Narrow fine-tuning overwrote general abilities the model had before. Forgetting is different from overfitting the fine-tuning set: you need a general eval set too. Mixing in some general data, lower learning rates or LoRA reduce it.",
        topic="llm-finetune", level=3),
    mcq("Why does deduplicating the fine-tuning set matter for overfitting?",
        ["Repeated rows act like extra epochs on those rows",
         "Repeated rows make the learning rate fall too early",
         "Repeated rows cost disk space but don't affect the fit",
         "Repeated rows act like dropout on the other rows"], 0,
        "If a row appears 50 times, what does the model go through in one pass?",
        "A row that appears 50 times is trained on 50 times per epoch, which pushes the model to memorise it. Dedup (exact and near-duplicate) is standard in both pre-training and fine-tuning pipelines.",
        topic="llm-finetune", level=3),
    mcq("A team reports eval loss only on a held-out split of their own fine-tuning data. Eval loss looks good, but users say answers got worse. What is the most likely gap?",
        ["The held-out split doesn't look like real user prompts",
         "The held-out split should be scored with training loss",
         "The held-out split is too close to real user prompts",
         "The held-out split can't be scored for a fine-tuned LLM"], 0,
        "Where did the text in the held-out split come from?",
        "Loss on an in-distribution split measures fit to that data's style. Production quality needs task metrics (or judged evals) on prompts that look like real traffic.",
        topic="llm-finetune", level=4),
    mcq("Why can a LoRA adapter with a very large rank and many epochs still overfit a 500-example dataset, even though the base model is frozen?",
        ["The adapter alone has enough weights to memorise 500 rows",
         "The base weights start to change once the rank is large",
         "The adapter's rank affects its speed but not its capacity",
         "The frozen base has already memorised the same 500 rows"], 0,
        "Which parameters are trained here, and roughly how many are there?",
        "LoRA lowers capacity compared with full fine-tuning, but millions of adapter parameters can still memorise a few hundred examples. Rank, epochs and learning rate all control it.",
        topic="llm-finetune", level=4),

    # ================================================================== additions
    # ------------------------------------------------------------------ symptoms
    tf("A training accuracy of 100% on its own proves the model is overfitting.", False,
       "What does the validation score say?",
       "Overfitting is judged on held-out data. 100% train with 97% val on an easy, clean task is fine; 100% train with 70% val is not. Always read the pair, never one number.",
       topic="symptoms", level=2),
    mcq("From epoch 1, validation loss is 0.20 while training loss is 0.90. There is no dropout or augmentation, and the gap never closes. What should you check first?",
        ["Rows shared by both sets, or a validation set that is easier",
         "A learning rate that is too high for the training rows alone",
         "A model that is too small to fit rows from the training set",
         "The test score, as a low validation loss means it is ready"], 0,
        "A small reverse gap has innocent causes. Does a huge, permanent one?",
        "Without dropout or augmentation, training should not be much harder than validation. A large reverse gap usually means validation rows (or near-copies) were seen in training, or validation is an easier slice. Dedupe across splits and re-check how the split was made.",
        diagram="""
 loss
 0.9 | train ---------------------------
     |
 0.2 | val   ---------------------------   <- suspicious
     +--------------------------------> epochs
""",
        topic="symptoms", level=3),
    mcq("Training a classifier: validation ACCURACY is still slowly rising, but validation LOSS (cross-entropy) has started to rise. What is the most likely explanation?",
        ["A few wrong predictions are getting very confident",
         "A few right predictions are getting less confident",
         "The model is underfitting and needs more epochs",
         "The validation rows have leaked into the training set"], 0,
        "What does cross-entropy measure that accuracy ignores?",
        "Accuracy only counts which class wins, but cross-entropy grows fast when a wrong prediction is confident, so loss can rise while accuracy improves. Right answers that got a little less sure would cost far less. It is an early overfitting sign on the probabilities. Pick the checkpoint by the metric you actually ship, and recalibrate if you need honest probabilities.",
        diagram="""
         val accuracy          val loss
  0.90 |        ____---   1.2 |          __--
       |   __---              |  \\__  __--
  0.80 | _-              0.8 |     ''
       +-------> epochs       +-------> epochs
""",
        topic="symptoms", level=4),

    # ------------------------------------------------------------------ curves
    tf("On a typical learning curve, the TRAINING score goes down as the training set grows.", True,
       "Is it easier to memorise 10 rows or 10,000?",
       "With few rows a flexible model fits them all; with more rows it can't memorise everything, so training score falls while validation score rises. The two curves move toward each other.",
       topic="curves", level=2),
    out("from sklearn.datasets import make_classification\nfrom sklearn.model_selection import cross_validate\nfrom sklearn.tree import DecisionTreeClassifier\nX, y = make_classification(n_samples=300, n_features=10, flip_y=0.2, random_state=0)\nfor d in [2, None]:\n    r = cross_validate(DecisionTreeClassifier(max_depth=d, random_state=0), X, y, cv=5, return_train_score=True)\n    print(d, round(r['train_score'].mean(), 2), round(r['test_score'].mean(), 2))",
        ["2 0.88 0.86\nNone 1.0 0.74", "2 1.0 0.74\nNone 0.88 0.86", "2 0.88 0.88\nNone 1.0 1.0", "2 0.86 0.88\nNone 0.74 1.0"], 0,
        "return_train_score=True gives you both sides of the gap, fold by fold.",
        "The depth-2 tree has a small gap (slight bias); the unlimited tree scores 1.0 on its training folds but lower on the held-out folds: a big variance gap. cross_validate measures this gap more reliably than one split.",
        topic="curves", level=3),
    out("import numpy as np\nfrom sklearn.datasets import make_moons\nfrom sklearn.model_selection import validation_curve\nfrom sklearn.neighbors import KNeighborsClassifier\nX, y = make_moons(n_samples=200, noise=0.35, random_state=0)\nks = [1, 5, 15, 50, 150]\ntr, va = validation_curve(KNeighborsClassifier(), X, y, param_name='n_neighbors', param_range=ks, cv=5)\nprint(ks[int(np.argmax(va.mean(axis=1)))], round(float(tr.mean(axis=1)[0]), 2))",
        ["15 1.0", "1 1.0", "150 0.5", "15 0.85"], 0,
        "k=1 memorises; k=150 averages almost the whole dataset.",
        "k=1 scores 1.0 on its training folds (each point is its own neighbour) but not best on validation. A middle k wins on validation; huge k underfits the moon shapes. The validation curve, not the training curve, picks k.",
        question="A validation curve over k for kNN on noisy moons. It prints the best k by mean validation score, then the mean training score at k=1. What does it print?",
        topic="curves", level=3),
    out("import numpy as np\nalphas = np.array([0.01, 0.1, 1, 10, 100])\nmean = np.array([0.80, 0.84, 0.85, 0.845, 0.70])\nstd = np.array([0.03, 0.03, 0.02, 0.03, 0.04])\nk = 5   # folds\nse = std[np.argmax(mean)] / np.sqrt(k)\nok = mean >= mean.max() - se\nprint(float(alphas[ok].max()), round(float(se), 3))",
        ["10.0 0.009", "1.0 0.009", "10.0 0.02", "100.0 0.02"], 0,
        "The standard error is the fold std divided by sqrt(number of folds). Bigger alpha = simpler model.",
        "SE = 0.02 / sqrt(5) = 0.009, so anything scoring at least 0.841 counts as a tie with the best (0.85). alpha=10 (0.845) qualifies and is the most regularised, so the one-standard-error rule picks it over the raw best, alpha=1.",
        question="One-standard-error rule on 5-fold CV results for Ridge. It prints the chosen alpha and the standard error. What does it print?",
        diagram="""
 alpha   mean   within best - SE (0.841)?
 0.01    0.80   no
 0.1     0.84   no
 1       0.85   yes  <- raw best
 10      0.845  yes  <- simplest tie: pick this
 100     0.70   no
""",
        topic="curves", level=4),
    mcq("Your learning curve has wide shaded bands (mean +/- std across folds) at small training sizes that narrow as size grows. How should you read the left end?",
        ["Scores there depend a lot on which rows each fold got",
         "Scores there are low because the model is underfitting",
         "Scores there are the most reliable part of the curve",
         "Scores there show that the folds share too many rows"], 0,
        "Why would five folds disagree with each other?",
        "The band shows how much the score varies across folds. Small training sets give unstable models and unstable scores, so treat those points as rough. Decisions like 'more data will help' should rest on the overall trend and the gap at the right end, not on one noisy point.",
        diagram="""
 score
  |   ......____________________ train
  |  :  :    ___-----''''''
  | :    :_-''   val
  |:  __-'       (band = +/- 1 std across folds)
  +----------------------------> training size
""",
        topic="curves", level=3),

    # ------------------------------------------------------------------ bias-variance
    mcq("You increase the regularisation strength of a model. How do bias and variance usually move?",
        ["Bias goes up, variance goes down",
         "Bias goes down, variance goes up",
         "Both bias and variance go down",
         "Both bias and variance go up"], 0,
        "Imagine a penalty so strong that all the weights are close to zero.",
        "A stronger penalty limits how far the model can bend to the training sample: less wobble across samples (variance down) but more systematic misses (bias up). The best strength is where their sum is smallest on validation.",
        analogy="Like a strict lint config: it blocks weird one-off hacks (variance) but also flags some legitimate code (bias).",
        topic="bias-variance", level=2),
    out("import numpy as np\ntrue = 10.0\npreds = np.array([12.0, 14.0, 12.0, 14.0])   # same x, 4 different training sets\nbias2 = (preds.mean() - true) ** 2\nvar = preds.var()\nprint(bias2, var)",
        ["9.0 1.0", "3.0 1.0", "9.0 1.33", "1.0 9.0"], 0,
        "Bias uses the AVERAGE prediction; variance is the spread around that average.",
        "Average prediction 13, so bias = 3 and bias^2 = 9. The predictions spread +/- 1 around 13, so variance = 1. This model is consistently too high (bias) more than it is jumpy (variance).",
        question="Four models trained on different samples predict the same point, whose true value is 10. What does this print?",
        topic="bias-variance", level=2),
    tf("Collecting many more rows of the same kind lowers the irreducible error.", False,
       "Where does irreducible error come from?",
       "Irreducible error is randomness in the label that the features can't explain. More rows reduce variance, not this floor. To lower it you need better features, cleaner labels or less noisy measurement.",
       topic="bias-variance", level=3),
    mcq("For a fixed model class (say, linear regression), why does adding training data mainly reduce variance and not bias?",
        ["Bias comes from the model class, which more rows don't change",
         "Bias comes from noisy labels, which more rows don't clean up",
         "Variance comes from the model class, which more rows make larger",
         "Variance comes from the features, which more rows make smaller"], 0,
        "Can a million points make a straight line fit a parabola?",
        "With more data, the fitted model moves less from sample to sample (variance down) and settles on the best line. If the truth is curved, a line still can't bend, so it is wrong in the same way: bias stays. That's why flat, low learning curves call for more capacity, not more data.",
        topic="bias-variance", level=3),
    mcq("For k-nearest-neighbour regression with label noise variance sigma^2, the expected error at a point is about sigma^2 + bias^2 + sigma^2 / k. What does that tell you about k?",
        ["Raising k lowers variance but raises bias, so tune it",
         "Raising k lowers both variance and bias, so use a large k",
         "Raising k raises variance but lowers bias, so tune it",
         "Raising k lowers the noise floor sigma^2, so use a large k"], 0,
        "Which terms depend on k, and how far away is the k-th neighbour?",
        "Averaging k noisy labels divides their variance by k, giving sigma^2 / k. But the k-th neighbour is farther away, so its true value differs more from the query point's: bias rises. The noise floor sigma^2 never moves. Tune k on validation data.",
        diagram="""
 error
  |\\                          /  bias^2 (grows with k)
  | \\  sigma^2/k          _-'
  |  \\_               _-''
  |    '--..____..--''   <- total is lowest in the middle
  +------------------------------> k
""",
        topic="bias-variance", level=4),

    # ------------------------------------------------------------------ capacity
    mcq("Which of these models has the LOWEST capacity (is the least flexible)?",
        ["Linear regression on 2 features",
         "A decision tree with no depth limit",
         "k-nearest neighbours with k=1",
         "Degree-15 polynomial regression"], 0,
        "Which one has the fewest ways to bend towards a noisy point?",
        "A linear model on 2 features can only fit a flat plane, so it can't memorise noise. Unlimited trees, 1-NN and high-degree polynomials can all bend to fit almost any training set.",
        analogy="A linear model is a config file with two knobs; an unlimited tree is a lookup table with one entry per training row.",
        topic="capacity", level=1),
    out("from sklearn.datasets import make_classification\nfrom sklearn.tree import DecisionTreeClassifier\nX, y = make_classification(n_samples=200, flip_y=0.2, random_state=0)\nfor d in [3, None]:\n    t = DecisionTreeClassifier(max_depth=d, random_state=0).fit(X, y)\n    print(d, t.get_n_leaves(), t.score(X, y))",
        ["3 8 0.905\nNone 25 1.0", "3 25 1.0\nNone 8 0.905", "3 3 0.905\nNone 200 1.0", "3 8 1.0\nNone 25 1.0"], 0,
        "A depth-3 tree has at most 2^3 leaves. An unlimited one keeps splitting until leaves are pure.",
        "Leaf count is a direct capacity gauge for a tree. With 20% label noise the unlimited tree needs many tiny leaves to isolate noisy rows: that's memorisation, which is why it reaches 1.0 on training data.",
        topic="capacity", level=2),
    out("import numpy as np\nfrom sklearn.preprocessing import PolynomialFeatures\nX = np.zeros((1, 2))   # 2 input features\nfor d in [1, 3, 10]:\n    print(d, PolynomialFeatures(degree=d).fit(X).n_output_features_)",
        ["1 3\n3 10\n10 66", "1 2\n3 6\n10 20", "1 3\n3 9\n10 30", "1 2\n3 8\n10 1024"], 0,
        "Count every term x1^a * x2^b with a + b <= degree, including the constant 1.",
        "For 2 inputs the count is C(d + 2, 2): 3, 10 and 66. Capacity grows fast with degree (and much faster with more inputs), so a linear model on polynomial features can overfit quickly without a penalty.",
        topic="capacity", level=3),
    fill("A straight-line classifier in 2-D can shatter (label every possible way) at most ____ points; this is its VC dimension.",
         "3",
         "Try 3 points in a triangle, then 4 points in a square with diagonal labels.",
         "Any 3 points not on a line can be split every way by some line, but no 4 points can (the XOR pattern fails). In d dimensions a linear classifier's VC dimension is d + 1: a classic capacity measure.",
         topic="capacity", level=4),

    # ------------------------------------------------------------------ regularisation
    mcq("You try Ridge with alpha in [0.001, 0.1, 10] and pick the one with the best TRAINING R². What happens?",
        ["alpha=0.001 wins, as the weakest penalty fits training best",
         "alpha=10 wins, as the strongest penalty fits training best",
         "alpha=0.1 wins, as it balances the training fit and the penalty",
         "All three tie, as the penalty doesn't affect the training fit"], 0,
        "Can adding a penalty ever improve the fit to the training rows?",
        "Regularisation trades training fit for generalisation, so the training score always prefers the weakest penalty. Hyperparameters like alpha must be judged on data the model didn't train on: a validation set or CV (e.g. RidgeCV).",
        analogy="Like judging a caching policy only by hits on the exact requests you warmed it with.",
        topic="regularisation", level=2),
    out("import numpy as np\nfrom sklearn.linear_model import Lasso\nrng = np.random.default_rng(1)\nX = rng.normal(size=(100, 6))\ny = X @ np.array([5.0, 3.0, 1.0, 0.5, 0.0, 0.0]) + rng.normal(0, 0.5, 100)\nfor a in [0.01, 0.8, 4.0]:\n    print(a, int(np.sum(Lasso(alpha=a).fit(X, y).coef_ != 0)))",
        ["0.01 6\n0.8 2\n4.0 1", "0.01 1\n0.8 2\n4.0 6", "0.01 6\n0.8 6\n4.0 6", "0.01 4\n0.8 4\n4.0 4"], 0,
        "As alpha grows, the weakest true effects are the first to be zeroed.",
        "Tiny alpha keeps every feature (even the useless ones get small non-zero weights). As alpha grows, Lasso zeros the weak features first and finally keeps only the strongest. This 'Lasso path' is a quick feature-importance ranking.",
        topic="regularisation", level=3),
    out("import numpy as np\nw_ols = np.array([3.0, 0.4, -1.5])   # plain least-squares weights\nlam = 1.0\nlasso = np.sign(w_ols) * np.maximum(np.abs(w_ols) - lam, 0)\nridge = w_ols / (1 + lam)\nprint(lasso.tolist(), ridge.tolist())",
        ["[2.0, 0.0, -0.5] [1.5, 0.2, -0.75]", "[1.5, 0.2, -0.75] [2.0, 0.0, -0.5]", "[2.0, -0.6, -2.5] [1.5, 0.2, -0.75]", "[3.0, 0.0, -1.5] [1.5, 0.2, -0.75]"], 0,
        "Lasso subtracts a fixed amount (and stops at zero); Ridge divides.",
        "With orthonormal features (and the penalty scaled so the threshold is lambda), Lasso soft-thresholds: every weight moves 1 toward 0 and the small one (0.4) lands exactly on 0. Ridge shrinks by a factor, so 0.4 only becomes 0.2. This is the mechanism behind 'L1 gives zeros, L2 gives small'.",
        question="For orthonormal features, Lasso and Ridge have closed-form answers in terms of the plain least-squares weights. What does this print?",
        diagram="""
 OLS weight:   -1.5      0.4       3.0
 Lasso (-1):   -0.5      0.0       2.0   move 1 toward 0, stop at 0
 Ridge (/2):   -0.75     0.2       1.5   halve: never reaches 0
""",
        topic="regularisation", level=4),
    tf("sklearn's LogisticRegression() with default arguments is unregularised.", False,
       "Check the default penalty and C.",
       "The defaults are penalty='l2' and C=1.0, so it is L2-regularised out of the box. On small or unscaled data this can noticeably shrink coefficients; set C (or penalty=None) on purpose rather than by accident.",
       topic="regularisation", level=3),
    mcq("Why does L1 tend to land exactly on zero while L2 does not?",
        ["The L1 region has corners on the axes, where a weight is 0",
         "The L2 region has corners on the axes, where a weight is 0",
         "The L1 solver rounds any weight below a small limit to 0",
         "The L1 region is a circle, so it touches the axes more often"], 0,
        "Draw |w1| + |w2| = 1 and w1^2 + w2^2 = 1.",
        "Regularised fitting = find the lowest loss inside the constraint region. The L1 region is a diamond whose sharp corners sit on the axes (some weight = 0), so they are the likeliest touch points for the loss contours. The L2 circle is smooth, so the touch point is usually off the axes.",
        diagram=r"""
  L1: |w1| + |w2| <= t          L2: w1^2 + w2^2 <= t
          w2                          w2
          /\   <- contours            .--.
         /  \     touch a corner     /    \   touch a smooth
        <    > w1 (w1 = 0)          |      | w1 edge (both
         \  /                        \    /   weights non-zero)
          \/                          '--'
""",
        topic="regularisation", level=3),
    out("import numpy as np\nfrom sklearn.linear_model import Ridge\nrng = np.random.default_rng(0)\na, b = rng.normal(size=100), rng.normal(size=100)\ny = a + b                              # both matter equally\nX = np.column_stack([a, b / 1000])     # b stored in 'thousands'\nm = Ridge(alpha=10).fit(X, y)\nprint(round(float(m.coef_[0]), 2), round(float(m.coef_[1] / 1000), 2))",
        ["0.95 0.0", "0.95 0.95", "0.0 0.95", "1.0 1.0"], 0,
        "To use the shrunken column, its weight would have to be about 1000. What does the penalty think of that?",
        "Both features matter equally, but the rescaled one needs a huge coefficient, which the L2 penalty crushes; its effective effect per unit of b drops to about 0. Units, not usefulness, decided the shrinkage. Put StandardScaler before Ridge/Lasso in a Pipeline.",
        question="Two equally useful features, one stored in different units, with Ridge. It prints the weight on a and the effective weight per unit of b. What does it print?",
        topic="regularisation", level=3),
    mcq("When training a transformer with AdamW, why do many recipes exclude biases and LayerNorm weights from weight decay?",
        ["Pulling them toward 0 can hurt without limiting complexity",
         "Pulling them toward 0 makes the model overfit much sooner",
         "They get no gradients, so weight decay has nothing to change",
         "They are 1-D tensors, which AdamW's decay can't be applied to"], 0,
        "What does a LayerNorm gain of 0 do to a layer's output?",
        "Weight decay pulls parameters toward 0. For big matrices that limits capacity, which is the point. A LayerNorm gain pulled toward 0 shrinks the layer's output instead, and a bias adds very little capacity to limit. So optimisers get two parameter groups: decay for matrices, none for biases and norms (often embeddings too).",
        topic="regularisation", level=4),

    # ------------------------------------------------------------------ nn-regularisers
    tf("Weight decay nudges every weight a little toward zero at each training step, unless the data keeps pushing it back.", True,
       "The name says what happens to the weights.",
       "Each step multiplies the weights by slightly less than 1 (or adds an L2 penalty gradient). Weights the data really needs stay large; weights that only fit noise fade away. It is the neural-network name for L2-style regularisation.",
       analogy="Like a cache with a TTL: entries that keep getting used stay, entries nobody touches expire.",
       topic="nn-regularisers", level=1),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nnet = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Dropout(0.5), nn.Linear(16, 1))\nx = torch.ones(1, 4)\nnet.train(); a, b = net(x), net(x)\nnet.eval();  c, d = net(x), net(x)\nprint(torch.equal(a, b), torch.equal(c, d))",
        ["False True", "True True", "True False", "False False"], 0,
        "In train mode each forward pass draws a new dropout mask.",
        "Two forward passes in train mode use different random masks, so the outputs differ. In eval mode dropout is off and the network is deterministic. If your 'inference' gives different answers on the same input, check for a missing model.eval().",
        topic="nn-regularisers", level=3),
    mcq("A model uses BatchNorm. You forget model.eval() and serve requests in very small batches. What goes wrong?",
        ["BatchNorm normalises with the current batch's statistics",
         "BatchNorm normalises with the running averages from training",
         "BatchNorm is skipped, so activations are not normalised",
         "BatchNorm is unaffected, as eval() only turns off dropout"], 0,
        "Which mean and variance should a served request be normalised with?",
        "eval() switches BatchNorm to the running mean/variance learned in training. In train mode a small batch is normalised against itself: predictions depend on what else is in the batch, and the running stats drift. With a batch of one, BatchNorm1d even raises an error in PyTorch. model.eval() is mandatory for inference; torch.no_grad() is worth adding to save memory.",
        topic="nn-regularisers", level=3),
    out("import numpy as np\neps, K = 0.1, 4\ntarget = np.eye(K)[0]          # one-hot: class 0\nsmooth = target * (1 - eps) + eps / K\nprint([round(v, 3) for v in smooth.tolist()])",
        ["[0.925, 0.025, 0.025, 0.025]", "[0.9, 0.1, 0.1, 0.1]", "[0.9, 0.033, 0.033, 0.033]", "[1.0, 0.0, 0.0, 0.0]"], 0,
        "Keep 1 - eps of the one-hot, then spread eps evenly over all K classes.",
        "Label smoothing gives 0.9 + 0.025 to the true class and 0.025 to each other class. Targets are never exactly 1, so the model can't push logits to infinity to become ever more confident: a cheap regulariser used in many image and transformer models.",
        question="Label smoothing with eps = 0.1 over 4 classes. What does this print?",
        topic="nn-regularisers", level=3),
    out("val = [0.80, 0.70, 0.695, 0.692, 0.69, 0.60]\nbest, waited, patience, min_delta = float('inf'), 0, 3, 0.01\nfor epoch, v in enumerate(val):\n    if v < best - min_delta:\n        best, waited = v, 0\n    else:\n        waited += 1\n        if waited >= patience:\n            break\nprint(epoch, best)",
        ["4 0.7", "5 0.6", "4 0.69", "2 0.695"], 0,
        "With min_delta, an improvement only counts if it beats the best by more than 0.01.",
        "After 0.70, the drops to 0.695, 0.692 and 0.69 are each smaller than min_delta, so patience runs out at epoch 4, before the real drop to 0.60. A min_delta that's too large (or patience too small) stops on a slow plateau.",
        diagram="""
 epoch  val    beats best - 0.01?  waited
 0      0.80   yes (new best)       0
 1      0.70   yes (new best)       0
 2      0.695  no  (needs < 0.69)   1
 3      0.692  no                   2
 4      0.69   no                   3 -> stop
 5      0.60   never seen
""",
        topic="nn-regularisers", level=3),
    out("import numpy as np\nlam = 0.7\nx1, x2 = np.array([1.0, 0.0]), np.array([0.0, 1.0])\ny1, y2 = np.array([1, 0, 0]), np.array([0, 0, 1])\nx = lam * x1 + (1 - lam) * x2\ny = lam * y1 + (1 - lam) * y2\nprint([round(v, 2) for v in x.tolist()], [round(v, 2) for v in y.tolist()])",
        ["[0.7, 0.3] [0.7, 0.0, 0.3]", "[0.7, 0.3] [1.0, 0.0, 0.0]", "[1.0, 1.0] [1.0, 0.0, 1.0]", "[0.7, 0.3] [0.0, 0.0, 1.0]"], 0,
        "Mixup blends the inputs AND the labels with the same weight.",
        "Mixup trains on 70/30 blends of two examples with 70/30 blended labels. The model learns to behave linearly between examples instead of making sharp, memorised jumps. Keeping the hard label (option 2) would teach a wrong target.",
        question="Mixup augmentation with lambda = 0.7. What does this print?",
        topic="nn-regularisers", level=3),
    fill("Fill the keyword that sets decoupled weight decay: torch.optim.AdamW(model.parameters(), lr=1e-3, ____=0.01)",
         "weight_decay",
         "Two words joined by an underscore.",
         "weight_decay=0.01 shrinks every weight by lr x 0.01 each step. In SGD the same keyword acts like an L2 penalty; in AdamW it is applied separately from the adaptive step.",
         topic="nn-regularisers", level=2),
    mcq("Why do most large LLM pre-training runs use little or no dropout?",
        ["Each token is seen about once, so there is little to memorise",
         "Each token is seen many times, so dropout can no longer help",
         "Attention layers break when some activations are set to zero",
         "Dropout is applied at inference instead, when text is sampled"], 0,
        "When does a model get the chance to memorise a training example?",
        "Overfitting needs repeated exposure. With roughly one pass over trillions of tokens there is little chance to memorise, so regularisers that slow fitting cost more than they save. Small-data fine-tuning is different: there dropout (e.g. LoRA dropout), early stopping and few epochs matter.",
        topic="nn-regularisers", level=4),

    # ------------------------------------------------------------------ data-ensembles
    tf("Duplicating every training row (so the dataset is twice as big) helps against overfitting about as much as collecting twice as much new data.", False,
       "Does a copy add any new information?",
       "Copies add no new patterns; they just weight the same rows more, like extra epochs. New, independent rows are what reduce variance. Augmentation sits in between: it adds realistic variation, not exact copies.",
       analogy="Running the same unit test twice doesn't double your coverage.",
       topic="data-ensembles", level=2),
    out("import numpy as np\nrng = np.random.default_rng(0)\nn = 10000\nidx = rng.integers(0, n, n)        # one bootstrap sample\nprint(round(len(np.unique(idx)) / n, 2), round(1 - (1 - 1 / n) ** n, 3))",
        ["0.64 0.632", "1.0 1.0", "0.5 0.5", "0.37 0.368"], 0,
        "The chance a given row is never picked in n draws is (1 - 1/n)^n, about 1/e.",
        "A bootstrap sample contains about 63.2% of the distinct rows; the other ~36.8% are 'out-of-bag' for that tree. Different trees see different rows, which is what makes bagging's averaging useful, and the left-out rows give a free validation score.",
        question="How many distinct rows does one bootstrap sample contain? What does this print?",
        topic="data-ensembles", level=3),
    out("from sklearn.datasets import make_classification\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.model_selection import train_test_split\nX, y = make_classification(n_samples=600, n_features=20, n_informative=5, flip_y=0.1, random_state=0)\nXtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)\nrf = RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0).fit(Xtr, ytr)\nprint(rf.score(Xtr, ytr), round(rf.oob_score_, 2), round(rf.score(Xte, yte), 2))",
        ["1.0 0.85 0.91", "1.0 1.0 0.91", "0.85 0.85 0.85", "1.0 0.5 0.91"], 0,
        "Each row's OOB prediction only uses trees that never saw that row.",
        "Training accuracy 1.0 means nothing for a forest. The out-of-bag score uses trees that didn't train on each row, so it is an honest estimate in the same range as the test score (often a little pessimistic, since each row is scored by only about a third of the trees): a free validation estimate without a holdout.",
        topic="data-ensembles", level=3),
    out("import numpy as np\nfrom sklearn.datasets import make_classification\nfrom sklearn.ensemble import GradientBoostingClassifier\nfrom sklearn.model_selection import train_test_split\nX, y = make_classification(n_samples=400, n_features=10, flip_y=0.3, random_state=0)\nXtr, Xte, ytr, yte = train_test_split(X, y, random_state=0)\ngb = GradientBoostingClassifier(n_estimators=300, learning_rate=0.5, random_state=0).fit(Xtr, ytr)\nerr = [np.mean(p != yte) for p in gb.staged_predict(Xte)]\nprint(gb.score(Xtr, ytr), int(np.argmin(err)) + 1 < 300)",
        ["1.0 True", "1.0 False", "0.7 True", "0.7 False"], 0,
        "staged_predict gives the prediction after each boosting round.",
        "With noisy labels and a high learning rate, boosting drives training accuracy to 1.0 by fitting noise, and the best test error comes long before round 300. Use a small learning_rate plus early stopping (n_iter_no_change, or HistGradientBoosting's early_stopping).",
        question="Boosting for 300 rounds on noisy labels. It prints the training accuracy and whether the best test round comes before the last one. What does it print?",
        topic="data-ensembles", level=3),
    mcq("Why does a random forest consider only a random subset of features at each split (max_features), even though that makes each tree a bit worse?",
        ["It makes the trees less correlated, so averaging helps more",
         "It makes the trees more correlated, so they agree more often",
         "It makes each tree less biased, so fewer trees are needed",
         "It makes each tree deeper, so rare features are also used"], 0,
        "Recall: variance of an average = rho*s^2 + (1 - rho)*s^2/B.",
        "If every tree could use the one dominant feature, they'd all split the same way (high rho), and adding trees would stop helping: averaging can't remove the rho * sigma^2 part of the variance. Random feature subsets make trees disagree, lowering rho. Each tree loses a little accuracy, but the average gains more.",
        topic="data-ensembles", level=4),
    mcq("You stack models: a meta-model is trained on the base models' predictions. Why must those predictions be out-of-fold, not made on the rows the base models trained on?",
        ["An overfitted base model would look better than it is",
         "An overfitted base model would look worse than it is",
         "The meta-model would get fewer rows than the base models",
         "The base models would be trained on the meta-model's output"], 0,
        "What does an unlimited tree predict for its own training rows?",
        "An unlimited tree reproduces its training labels exactly, so on those rows it looks like the best base model. The meta-model learns to trust it and fails on new data. Out-of-fold predictions (cross_val_predict, or StackingClassifier's internal cv) show each model's honest error, so the meta-model learns sensible weights.",
        analogy="Like judging engineers by code they reviewed themselves.",
        topic="data-ensembles", level=4),
    mcq("You bag 500 decision stumps (depth-1 trees) on a problem with a curved boundary. Test accuracy barely improves over one stump. Why?",
        ["Stumps have mostly bias, and averaging cuts variance",
         "Stumps have mostly variance, and averaging cuts bias",
         "Stumps need far more than 500 copies to be averaged",
         "Stumps see bootstrap samples that are too small to fit"], 0,
        "What kind of error does averaging remove?",
        "Bagging averages away the random part of each model's error. A stump's error is mostly systematic (it can only draw one cut), and the stumps make roughly the same mistake. Boosting suits stumps better: it adds them one after another to correct the remaining errors, which attacks bias.",
        topic="data-ensembles", level=4),

    # ------------------------------------------------------------------ double-descent
    out("import numpy as np\nX = np.array([[1.0, 1.0]]); y = np.array([2.0])   # 1 row, 2 weights\nw = np.linalg.pinv(X) @ y\nother = np.array([2.0, 0.0])                          # also fits exactly\nprint(np.round(w, 3).tolist(), round(float(np.linalg.norm(w)), 3), float(np.linalg.norm(other)))",
        ["[1.0, 1.0] 1.414 2.0", "[2.0, 0.0] 2.0 2.0", "[1.0, 1.0] 2.0 1.414", "[0.0, 2.0] 2.0 2.0"], 0,
        "pinv returns the exact-fit solution with the smallest length.",
        "w1 + w2 = 2 has infinitely many solutions. The pseudo-inverse picks the minimum-norm one, [1, 1], length 1.414, rather than [2, 0], length 2. Past the interpolation threshold, this 'pick the smallest weights' bias is what lets big models generalise.",
        question="One equation, two unknowns: which exact solution does the pseudo-inverse pick? What does this print?",
        diagram="""
 w2
 2 |*            every point on the line w1 + w2 = 2
   |  *           fits the one row exactly
 1 |    o  <- min-norm [1, 1], closest to the origin
   |      *
 0 +--------*---> w1
   0    1    2 [2, 0]
""",
        topic="double-descent", level=3),
    tf("Near the interpolation threshold, adding MORE training samples can make test error worse for a fixed-size model.", True,
       "Moving n moves the threshold p = n.",
       "Sample-wise double descent: if extra rows push n up to about the parameter count, the model lands right on the badly conditioned peak. It's a reason to tune regularisation along with model and data size, not to stop collecting data.",
       topic="double-descent", level=4),
    mcq("A large network shows 'epoch-wise double descent': test error drops, rises, then drops again with more epochs. What does this mean for early stopping?",
        ["Stopping at the first minimum may miss a better one later",
         "Stopping at the first minimum still gives the best checkpoint",
         "Stopping should be based on training loss, which has no peak",
         "Stopping should happen at the peak, before the second drop"], 0,
        "Patience assumes 'once worse, always worse'.",
        "Epoch-wise double descent shows up in big models, especially with label noise. It's not universal, but it means short patience can stop too early. Use more patience, log the full curve and compare the best checkpoint over a longer run.",
        diagram="""
 test error
  |\\       _
  | \\    _' '-._
  |  '--'       '-.___
  |   ^first min       '--...___ later, lower min
  +--------------------------------> epochs
""",
        topic="double-descent", level=4),
    mcq("What happens to the double-descent peak when you add a well-tuned ridge penalty?",
        ["It mostly flattens, as huge weights are penalised",
         "It gets taller, as the penalty adds to the test error",
         "It moves to p = 2n, as the penalty halves the weights",
         "It stays the same, as the penalty affects only small models"], 0,
        "What causes the spike at p = n in the first place?",
        "The spike at the interpolation threshold comes from fitting noise exactly with a badly conditioned system. A tuned penalty refuses those huge weights, so test error becomes smooth in model size. Double descent is mostly a story about unregularised or weakly regularised fits.",
        topic="double-descent", level=4),

    # ------------------------------------------------------------------ llm-finetune
    tf("If training loss keeps going down during fine-tuning, the model is definitely getting better.", False,
       "Better at what: the training rows or new prompts?",
       "Training loss only says it fits the training examples. Watch eval loss on held-out examples and test real prompts; falling train loss with rising eval loss means it is memorising.",
       topic="llm-finetune", level=1),
    mcq("You fine-tune a 7B model on 1,500 instruction examples. How many epochs is a sensible starting point?",
        ["About 1 to 3, checking eval loss after each one",
         "About 50 to 100, checking that training loss is near 0",
         "About 20 to 30, checking eval loss after the last one",
         "Less than 0.01, checking eval loss after a single step"], 0,
        "How quickly can a huge model memorise a small dataset?",
        "Big pre-trained models pick up a small dataset's format in a few passes; more epochs mostly memorise. Start small, evaluate each epoch, and keep the best checkpoint (load_best_model_at_end).",
        topic="llm-finetune", level=2),
    out("d_in = d_out = 4096\nr = 8\nfull = d_in * d_out\nlora = r * (d_in + d_out)\nprint(full, lora, round(lora / full * 100, 2))",
        ["16777216 65536 0.39", "16777216 32768 0.2", "16777216 65536 3.9", "8192 65536 800.0"], 0,
        "LoRA trains two thin matrices: d_in x r and r x d_out.",
        "One 4096 x 4096 layer has 16.8M weights; a rank-8 adapter trains only 65,536 (0.39%). That limits capacity, but across dozens of layers and several matrices it is still millions of parameters: enough to memorise a few hundred examples.",
        question="Trainable parameters for one 4096 x 4096 weight matrix: full fine-tuning vs a rank-8 LoRA adapter. What does this print?",
        topic="llm-finetune", level=3),
    mcq("Your fine-tuned model scores 95% on a public benchmark, but much lower on fresh questions of the same kind written by your team. Training data was scraped from the web. What is the most likely cause?",
        ["Contamination: benchmark questions were in the training data",
         "Underfitting: the model needs more epochs on the benchmark",
         "Forgetting: the model lost the skills the benchmark measures",
         "Double descent: the model is at the peak of its test error"], 0,
        "Where might the benchmark's questions also live?",
        "Public benchmarks are all over the web. If they (or close copies) end up in training data, the score measures memory, not skill. Check n-gram overlap between training data and the eval set, and keep a private eval set that never goes online.",
        topic="llm-finetune", level=3),
    mcq("During SFT, eval loss on the held-out split rises after epoch 2, but a judged task metric on held-out prompts keeps improving through epoch 3. Which checkpoint signal should you trust more?",
        ["The task metric, as it judges the answer and not the wording",
         "The eval loss, as it is computed without anyone's judgement",
         "The training loss, as it is measured on the largest set of rows",
         "Neither one, as the last checkpoint has seen the most training"], 0,
        "What happens to each signal when a good answer is phrased differently?",
        "Token loss on the reference wording is only a proxy: a good answer phrased differently still costs loss, and growing confidence raises loss on rows the model gets wrong. Eval loss is a cheap early warning; the decision should use the metric that matches the product, plus checks for verbatim copying and lost general skills.",
        topic="llm-finetune", level=4),

    # ------------------------------------------------------------------ val-overfit
    mcq("What does 'overfitting the validation set' mean?",
        ["Many tuning choices came to fit the quirks of that set",
         "Many validation rows were used to train the weights",
         "The set is so large that the model can't fit all of it",
         "The set is so easy that its loss is below training loss"], 0,
        "The weights never see these rows. What else could be fitted to them?",
        "No weights train on validation data, but YOU do: each hyperparameter, feature or prompt change kept because validation went up fits it a little, so the score becomes too optimistic. Keep a test set you look at once, and refresh validation data when you can.",
        analogy="Like tweaking code until one flaky integration test goes green, then treating that green as proof the code works.",
        topic="val-overfit", level=2),
    mcq("A Kaggle team is 1st on the public leaderboard (scored on a small public slice of the test data) after 400 submissions, then drops to 60th on the private leaderboard. What happened?",
        ["They tuned to the noise of the public slice",
         "They trained on rows of the private slice",
         "They used a model that was too simple",
         "They submitted too few models to be sure"], 0,
        "400 looks at the same small slice.",
        "Each submission is a peek at the public score. Picking whatever went up fits that slice's noise: the classic 'shake-up'. Trust your own cross-validation more than a small public leaderboard.",
        diagram="""
 test data: [ public 20% | private 80%           ]
                 ^ 400 peeks     ^ scored once, at the end
 public rank:  1st   (fit to the slice's noise)
 private rank: 60th
""",
        topic="val-overfit", level=2),
    out("import numpy as np\nrng = np.random.default_rng(0)\ny_val = rng.integers(0, 2, 50)\nguesses = rng.integers(0, 2, (200, 50))      # 200 'models' that guess at random\naccs = (guesses == y_val).mean(axis=1)\ny_new = rng.integers(0, 2, 20000)\nbest_on_new = rng.integers(0, 2, 20000)       # the 'best' one is still a coin flip on new rows\nprint(round(float(accs.max()), 2), round(float((best_on_new == y_new).mean()), 2))",
        ["0.68 0.5", "0.5 0.5", "1.0 0.5", "0.68 0.68"], 0,
        "The maximum of 200 noisy scores is far above their average.",
        "Every 'model' is a coin flip, yet the best of 200 scores well above 0.5 on 50 validation rows, purely by luck. On new data it is back to about 0.5. Picking the best of many candidates on a small set inflates the winning score.",
        question="200 random-guess models scored on 50 validation rows: the best score, then the best model's accuracy on fresh rows. What does it print?",
        topic="val-overfit", level=3),
    mcq("Two people tune the same model on the same 400 rows with 5-fold CV. One tries 10 random settings, the other 1,000. For whom will the best CV score probably overstate the score on new data by more?",
    ["The one who tried 1,000: more tries, more room for luck",
     "The one who tried 10: fewer tries, so a less stable score",
     "Neither: both best scores are averages over the same 5 folds",
     "Neither: no setting was ever scored on rows it was fitted on"], 0,
    "Every CV score is part skill and part luck. What does taking the best one favour?",
    "Each CV score is the true quality plus some noise. The best of many scores tends to be one whose noise was lucky, and the more you try, the luckier the best one gets. Held-out folds stop a single score from being inflated; they do not stop the choice among 1,000 from being. The wider search may still find a better model, so score its winner on fresh data.",
    analogy="The best of 1,000 people guessing coin flips looks more gifted than the best of 10.",
    topic="val-overfit", level=3),
    mcq("You run nested cross-validation with 5 outer folds, 3 inner folds and a grid of 20 settings, using GridSearchCV with its default refit. How many times is a model fitted?",
    ["305", "300", "100", "65"], 0,
    "Work out one outer fold completely, including what happens after its search ends.",
    "In one outer fold, the inner search fits 20 settings x 3 folds = 60 models, then refits the winner on the whole outer-training part: 61. Five outer folds make 305. 300 forgets the refits, and 100 forgets the inner folds. The cost multiplies, so nested CV is mostly kept for small datasets and cheap models.",
    diagram=""" one outer fold:  20 settings x 3 inner folds = 60
                  refit the winner            =  1
 5 outer folds:   5 x 61                      = 305""",
    topic="val-overfit", level=4),
    mcq("Over six months a team tried 300 prompt and model variants against the same 100-example eval set. The best scores 91%. What is the most honest next step before claiming 91%?",
        ["Score the chosen variant once on fresh, unseen examples",
         "Score the chosen variant again on the same 100 examples",
         "Average the scores of the ten best variants on the same set",
         "Report 91%, since no variant was trained on the eval set"], 0,
        "300 decisions were made by looking at those 100 rows.",
        "Picking from 300 variants on 100 examples bakes in a winner's-curse bonus of several points, and scoring again on the same examples repeats it. A fresh holdout that played no part in any decision removes it, and an interval (about +/- 6 points at n = 100 for a 95% range) shows how much the score can move by chance. Refresh eval sets regularly, like rotating secrets.",
        analogy="An eval set you've peeked at 300 times is a known test suite: passing it no longer proves much.",
        topic="val-overfit", level=4),
]
