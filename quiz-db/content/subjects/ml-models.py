from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-models"

TOPICS = [
    ("linear-regression", "Linear regression"),
    ("logistic-regression", "Logistic regression"),
    ("knn", "k-Nearest Neighbours"),
    ("trees", "Decision trees"),
    ("ensembles", "Random forests and gradient boosting"),
    ("svm", "Support vector machines"),
    ("naive-bayes", "Naive Bayes"),
    ("kmeans", "k-means clustering"),
    ("pca", "PCA"),
    ("choosing", "Choosing a model"),
    ("interpretability", "Interpretability"),
    ("sklearn-api", "The scikit-learn API"),
]

LESSONS = {
    "linear-regression": lesson(
        "Linear regression predicts a number, such as a price or a mark, as a weighted sum of the features. "
        "It is the first baseline for any numeric target and the base that many other models build on.",
        ["The model is `y = w*x + b`: `w` (the coefficient, or slope) is how much `y` changes when `x` goes up by 1, "
         "and `b` (the intercept) is the prediction when `x` is 0.",
         "Ordinary least squares (OLS) picks the `w` and `b` that make the sum of squared errors as small as possible, "
         "so big misses and outliers pull hard on the line.",
         "With several features there is one coefficient per column, in column order, and each one is the effect of "
         "that feature with the others held fixed.",
         "A coefficient depends on the units of its feature: measure a length in millimetres instead of metres and "
         "the coefficient becomes 1000 times smaller, while the predictions stay the same.",
         "\"Linear\" means linear in the weights: add columns such as `x**2` or the product `a*b` "
         "(`PolynomialFeatures` builds them) and the same model fits curves and interactions."],
        example="""
from sklearn.linear_model import LinearRegression
X = [[1], [2], [3]]          # hours studied (2D)
y = [40, 50, 60]             # marks
m = LinearRegression().fit(X, y)
print(m.coef_.round(2))                # [10.]
print(round(float(m.intercept_), 2))   # 30.0
print(m.predict([[5]]).round(2))       # [80.]
# marks = 10 * hours + 30
""",
        trap="Comparing raw coefficients to decide which feature matters most. Their size depends on units, so a tiny "
             "coefficient on income in rupees can matter more than a big one on age in years."),
    "logistic-regression": lesson(
        "Logistic regression answers yes/no questions (spam or not, will churn or not) with a probability. "
        "It is the standard first classifier, and its coefficients can be read.",
        ["It computes a score `w.x + b` and passes it through the sigmoid `1 / (1 + e^-z)`, which squashes any number "
         "into a probability between 0 and 1; a score of 0 gives exactly 0.5.",
         "The score is the log-odds, `log(p / (1 - p))`, so a positive coefficient pushes towards the positive class "
         "and each extra unit of a feature multiplies the odds (not the probability) by `e^coef`.",
         "`predict_proba` returns one row per input and one column per class; each row sums to 1, and the columns "
         "follow `classes_`, which is sorted and not in order of first appearance.",
         "For two classes `predict` uses a fixed 0.5 cut-off on the probability; apply your own threshold to "
         "`predict_proba` when missing a positive costs more than a false alarm.",
         "The boundary where p = 0.5 is `w.x + b = 0`, a straight line or flat plane. scikit-learn adds L2 "
         "regularisation by default with `C=1.0`, and a larger `C` means less regularisation."],
        example="""
from sklearn.linear_model import LogisticRegression
X = [[1], [2], [3], [6], [7], [8]]   # hours practised
y = ['fail'] * 3 + ['pass'] * 3
m = LogisticRegression().fit(X, y)
print(m.classes_)             # ['fail' 'pass']
p = m.predict_proba([[4]])
print(p.shape, p.round(2))    # (1, 2) [[0.63 0.37]]
print(m.predict([[4]]))       # ['fail']
print(p[0, 1] >= 0.3)         # True: 'pass' at a 0.3 cut
""",
        trap="Reading a coefficient as a change in probability. A coefficient of 0.7 does not add 0.7 to the "
             "probability; it adds 0.7 to the log-odds, which multiplies the odds by about 2."),
    "knn": lesson(
        "k-nearest neighbours predicts by looking up the most similar stored examples. It is the easiest model to "
        "picture, and the same idea powers similarity search over embeddings.",
        ["To classify a new point, kNN finds the `k` training points closest to it and takes a majority vote of their "
         "labels; for regression it averages their target values.",
         "`fit` only stores the data (a \"lazy\" learner), so training is quick, but every prediction has to search "
         "the stored rows and gets slower as the data grows.",
         "`predict_proba` is just the vote share among the neighbours, so with `k=3` it can only be 0, 1/3, 2/3 or 1.",
         "Small `k` follows noise: with `k=1` each training point is its own nearest neighbour, so training accuracy "
         "is perfect. Large `k` smooths the boundary, and `k = n` always predicts the majority class.",
         "Because it averages targets it has seen, a kNN regressor can never predict a value outside the range of "
         "the training targets."],
        example="""
from sklearn.neighbors import KNeighborsClassifier
X = [[1], [2], [3], [7], [8]]
y = ['A', 'A', 'B', 'B', 'B']
m = KNeighborsClassifier(n_neighbors=3).fit(X, y)
# nearest to 2.4 are x = 2, 3, 1 -> votes A, B, A
print(m.predict([[2.4]]))                  # ['A']
print(m.predict_proba([[2.4]]).round(2))   # [[0.67 0.33]]
m5 = KNeighborsClassifier(n_neighbors=5).fit(X, y)
print(m5.predict([[1]]))    # ['B']: k = n, majority wins
""",
        trap="Running kNN on unscaled features. With age in years and income in rupees, the income gap decides "
             "every distance and age is ignored. Standardise the features first."),
    "trees": lesson(
        "A decision tree learns a flowchart of yes/no questions such as \"is income above 5 lakh?\". Trees are easy "
        "to read and are the building block of random forests and gradient boosting.",
        ["Impurity measures how mixed the labels in a node are: Gini is `1 - sum(p**2)` over the class shares, so a "
         "pure node scores 0 and a 50/50 node scores 0.5 (entropy gives 0 and 1 bit).",
         "At each node the tree tries thresholds on every feature and keeps the split with the biggest drop in "
         "impurity; `feature_importances_` adds up these drops per feature and sums to 1.",
         "A split only compares one feature with a threshold, so rescaling a feature changes nothing: trees need no "
         "`StandardScaler`.",
         "With no depth limit a tree keeps splitting until every leaf is pure, so it can memorise even random "
         "labels; `max_depth=d` allows at most `2**d` leaves.",
         "A regression tree splits to reduce the variance of the target and each leaf predicts the mean of its "
         "training rows, so predictions form a staircase that stays flat outside the training range."],
        example="""
from sklearn.tree import DecisionTreeRegressor
def gini(yes, no):
    n = yes + no
    return round(1 - (yes / n) ** 2 - (no / n) ** 2, 2)
print(gini(5, 5))     # 0.5   as mixed as it gets
print(gini(9, 1))     # 0.18  nearly pure
print(gini(10, 0))    # 0.0   pure
t = DecisionTreeRegressor().fit([[1], [2], [3]],
                                [10, 20, 30])
print(t.predict([[100]]))   # [30.]  flat beyond the data
""",
        trap="Trusting 100% training accuracy from a tree with no depth limit. It has memorised the training rows, "
             "noise included, and does much worse on new data. Limit the depth and judge it on held-out rows."),
    "ensembles": lesson(
        "One tree is unstable; many trees together are among the strongest models for tables of data. Random forests "
        "and gradient boosting are the two main ways to combine them.",
        ["A random forest trains `n_estimators` separate trees (kept in `estimators_`), each on a bootstrap sample, "
         "meaning rows drawn at random with replacement, and averages their votes. This is called bagging.",
         "Each forest split also looks at only a random subset of the features, so the trees differ and their "
         "mistakes cancel; adding more trees steadies the result and does not cause overfitting.",
         "Gradient boosting builds trees one after another: it starts from a simple guess such as the mean, and "
         "each new shallow tree is fitted to the errors (residuals) that are still left.",
         "Each boosting tree's correction is multiplied by `learning_rate`, so a smaller rate needs more trees: "
         "halve the rate and you need roughly twice the `n_estimators`.",
         "Forest trees can be trained in parallel, but boosting is sequential because every tree needs the "
         "predictions of the trees before it."],
        example="""
# boosting by hand: each step fixes part of what is left
target, pred, lr = 100.0, 60.0, 0.5   # start at the mean
for step in (1, 2, 3):
    residual = target - pred          # what is still wrong
    pred += lr * residual             # add a scaled fix
    print(step, pred)
# 1 80.0
# 2 90.0
# 3 95.0
""",
        trap="Lowering `learning_rate` without adding trees. Each tree now fixes less of the error, so the model "
             "runs out of trees and underfits. Raise `n_estimators` too, or let early stopping choose the count."),
    "svm": lesson(
        "A support vector machine separates two classes with the widest possible gap. It works well on small and "
        "medium datasets, and its ideas (margins, kernels) come up often in interviews.",
        ["Among all boundaries that separate the classes, an SVM picks the one with the largest margin, the distance "
         "from the boundary to the nearest point of each class.",
         "The points on the edge of the margin are the support vectors; they alone fix the boundary, so removing "
         "any other training point leaves it unchanged.",
         "`C` is the price of a training mistake: a large `C` tolerates few mistakes (narrow margin, risk of "
         "overfitting) and a small `C` accepts some in return for a wider, smoother margin.",
         "`decision_function` returns a signed score: the sign says which side of the boundary a point is on, the "
         "size says how far from it, and it is not a probability.",
         "A kernel such as RBF lets the boundary curve, and because kernels work on distances between points you "
         "should standardise the features first."],
        example="""
from sklearn.svm import SVC
X = [[1], [2], [3], [7], [8], [9]]
y = [0, 0, 0, 1, 1, 1]
s = SVC(kernel='linear', C=1000).fit(X, y)
print(s.support_vectors_.ravel())    # [3. 7.]
# boundary at x = 5; the margin edges score -1 and +1
d = s.decision_function([[4], [9]])
print(d.round(2))                    # [-0.5  2. ]
print(s.predict([[4], [9]]))         # [0 1]
""",
        trap="Calling `predict_proba` on a default `SVC`. It raises `AttributeError` because `probability=False` by "
             "default. Use `decision_function` for scores, or build `SVC(probability=True)`, which trains slower."),
    "naive-bayes": lesson(
        "Naive Bayes classifies by counting: how common is each class, and how often does each word appear in it? "
        "It trains in one pass and is a strong, fast baseline for text such as spam filtering.",
        ["It applies Bayes' rule: start from the prior, which is how common each class is before seeing any "
         "evidence, then multiply by how likely each observed word is in that class.",
         "It is \"naive\" because it treats the features as independent given the class, as if \"New\" and \"York\" "
         "had nothing to do with each other. That is false for language, yet the predicted label is often right.",
         "Every word multiplies in its own evidence, so a message with two words typical of spam and one typical of "
         "normal mail leans towards spam.",
         "A word never seen in a class would get probability 0 and wipe out the whole product, so Laplace smoothing "
         "adds `alpha` to every count: `(count + alpha) / (total + alpha * vocab)`.",
         "`MultinomialNB` works on word counts with `alpha=1.0` by default; its probabilities tend to be "
         "over-confident because related words are counted as separate evidence."],
        example="""
# 'lottery' appears 3 times in spam and 0 times in ham.
# Each class has 20 words in total; the vocabulary has 10.
alpha = 1
p_spam = (3 + alpha) / (20 + alpha * 10)
p_ham = (0 + alpha) / (20 + alpha * 10)
print(round(p_spam, 3))   # 0.133
print(round(p_ham, 3))    # 0.033  small, but not zero
""",
        trap="Turning smoothing off. With `alpha=0`, one word that never appeared in spam during training makes "
             "P(spam) exactly 0 for the whole email, however spammy the other words are."),
    "kmeans": lesson(
        "k-means groups similar rows when you have no labels, for example customer segments or themes in support "
        "tickets. You choose the number of groups, `k`.",
        ["It is unsupervised: `fit(X)` takes no `y`, and the result is a cluster number for each row that means "
         "nothing until you look at the rows inside it.",
         "The algorithm repeats two steps until nothing changes: assign every point to its nearest centre, then move "
         "each centre to the mean of the points assigned to it.",
         "After fitting, `cluster_centers_` holds the centres, `labels_` the cluster of each training row and "
         "`inertia_` the sum of squared distances to the centres; `predict` sends a new point to its nearest centre.",
         "Inertia always falls as `k` grows and reaches 0 when every point is its own cluster, so look for the "
         "elbow: the `k` after which the drop becomes small.",
         "The result depends on the starting centres, so k-means++ spreads the first centres out and `n_init` "
         "repeats the run and keeps the lowest inertia; set `random_state` for repeatable clusters."],
        example="""
from sklearn.cluster import KMeans
X = [[2], [4], [20], [22], [24]]
km = KMeans(n_clusters=2, n_init=10, random_state=0).fit(X)
centres = km.cluster_centers_.ravel().tolist()
print(sorted(centres))    # [3.0, 22.0]  mean of each group
print(km.inertia_)        # 10.0 = (1 + 1) + (4 + 0 + 4)
# cluster numbers are arbitrary, so compare, don't assume 0
same = km.predict([[5]])[0] == km.labels_[0]
print(same)               # True: 5 joins the group of 2
""",
        trap="Choosing `k` by the lowest inertia. More clusters always lower it, so this picks `k = n` with one "
             "point per cluster. Use the elbow or the silhouette score instead."),
    "pca": lesson(
        "PCA squeezes many correlated columns into a few new ones while keeping most of the variation. It is used "
        "to compress features, remove redundancy and plot data that has many dimensions.",
        ["PCA builds new axes called principal components, each a mix of the original features, ordered so the "
         "first captures the most variance (spread), the second the next most, and so on.",
         "`explained_variance_ratio_` gives each component's share of the total variance; add the shares up in "
         "order to decide how many components to keep.",
         "PCA only compresses when features are correlated: two columns that are copies of each other collapse "
         "into one component, but independent columns each need their own.",
         "Variance depends on units, so standardise features that are in different units first; otherwise income "
         "in rupees swamps age in years and the first component is just income.",
         "PCA never looks at the labels: it keeps the directions that vary most, which are not always the ones "
         "that help prediction."],
        example="""
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
rng = np.random.default_rng(0)
cm = rng.normal(170, 10, 200)            # height in cm
kg = rng.normal(60, 8, 200)              # unrelated weight
X = np.c_[cm, cm / 2.54, kg]             # cm, inches, kg
Z = StandardScaler().fit_transform(X)
r = PCA().fit(Z).explained_variance_ratio_
print(r.round(2))             # [0.67 0.33 0.  ]
print(np.cumsum(r).round(2))  # [0.67 1.   1.  ]
""",
        trap="Fitting PCA (or a scaler) on the full dataset before the train/test split. The components then use "
             "information from the test rows. Fit on the training rows only, most easily inside a `Pipeline`."),
    "choosing": lesson(
        "No single model wins everywhere. Knowing a sensible first choice for each kind of problem saves days of "
        "trial and error, and it is a favourite interview topic.",
        ["Start with a simple baseline such as logistic or linear regression: it trains in seconds, can be "
         "explained, and sets the score that a more complex model has to beat.",
         "For tables with mixed numeric and categorical columns, gradient-boosted trees (XGBoost, LightGBM, "
         "CatBoost) usually give the best accuracy with little preprocessing.",
         "For text with a few thousand labelled examples, TF-IDF (word weights) plus logistic regression or Naive "
         "Bayes is a fast, strong baseline; with no labels at all, cluster embeddings with k-means instead.",
         "Check the limits as well as the accuracy: kNN must keep and scan the training data for every prediction, "
         "while linear models and small trees answer in microseconds with little memory.",
         "Use a classic model for high-volume predictions on structured data and an LLM for free-form text; an LLM "
         "call costs far more time and money per prediction."],
        example="""
Problem                          Try first
Churn from 50 table columns  ->  logistic regression,
                                 then gradient boosting
Topic of a short review      ->  TF-IDF + logistic reg.
Group unlabelled tickets     ->  embeddings + k-means
Answer in under 1 ms         ->  linear model or small tree
Draft a reply to an email    ->  an LLM
""",
        lang="text",
        trap="Jumping straight to the most complex model. Without a simple baseline you cannot tell whether its "
             "extra accuracy is real, or worth the extra latency, cost and loss of explainability."),
    "interpretability": lesson(
        "A model nobody can question will not be trusted with loans, hiring or medical decisions. Interpretability "
        "tools show which features a model uses and why one prediction came out the way it did.",
        ["Some models explain themselves: a shallow decision tree is a short list of if/else rules (`export_text` "
         "prints them) and a linear model has one coefficient per feature.",
         "Raw coefficients depend on each feature's units, so a bigger coefficient does not mean a more important "
         "feature; compare them only after standardising the features.",
         "Large ensembles and kernel models need outside tools. SHAP splits one prediction into a contribution "
         "from each feature: average prediction + contributions = this row's prediction.",
         "A local explanation covers one row (why was this applicant rejected?), while a global explanation "
         "covers the whole model (which features does it rely on overall?).",
         "Permutation importance is a global check: shuffle one column on held-out data and measure how much the "
         "score drops."],
        example="""
from sklearn.tree import DecisionTreeClassifier, export_text
X = [[2, 30], [9, 25], [3, 45], [8, 50]]   # [years, age]
y = [0, 1, 0, 1]                           # 1 = shortlisted
t = DecisionTreeClassifier(random_state=0).fit(X, y)
print(export_text(t, feature_names=['years', 'age']))
# |--- years <= 5.50
# |   |--- class: 0
# |--- years >  5.50
# |   |--- class: 1
# the rules show that age is never used
""",
        trap="Reading importance as cause. A high importance for pin code says the model relies on it, not that pin "
             "code causes repayment. It may be standing in for income or community, which calls for a fairness check."),
    "sklearn-api": lesson(
        "Every scikit-learn model, scaler and clusterer follows the same few rules. Learn them once and you can "
        "use any of them, and read most machine learning code written in Python.",
        ["`fit(X, y)` learns from data. After that, a model that predicts offers `predict(X)`, and a transformer "
         "such as `StandardScaler` offers `transform(X)`, which returns changed features.",
         "`X` must be 2D with shape (n_samples, n_features), even for a single feature, and `y` is 1D; a 1D `X` "
         "raises `ValueError`, and `x.reshape(-1, 1)` fixes it.",
         "Settings passed when you create the object are hyperparameters and all have defaults "
         "(`KNeighborsClassifier()` uses `n_neighbors=5`); `get_params()` lists them.",
         "What `fit` learns is stored in attributes that end in an underscore, such as `coef_` or `mean_`, and "
         "calling `predict` or `transform` before `fit` raises `NotFittedError`.",
         "`make_pipeline(StandardScaler(), LogisticRegression())` chains steps into one object and names each step "
         "after its class in lower case, for example `standardscaler`."],
        example="""
import numpy as np
from sklearn.preprocessing import StandardScaler
x = np.array([10, 20, 30])     # 1D: fit(x) would fail
X = x.reshape(-1, 1)           # 2D: 3 rows, 1 column
sc = StandardScaler()
print(hasattr(sc, 'mean_'))    # False  not fitted yet
sc.fit(X)                      # learns mean 20, std 8.16
print(sc.mean_)                # [20.]
print(sc.transform([[30]]).round(2))   # [[1.22]]
""",
        trap="Calling `fit_transform` on the test set. The scaler then learns a new mean and standard deviation "
             "from the test rows. Fit on the training rows only, then call `transform` on the test rows."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ linear-regression
    out("from sklearn.linear_model import LinearRegression\nX = [[1], [2], [3], [4]]\ny = [3, 5, 7, 9]\nm = LinearRegression().fit(X, y)\nprint(round(float(m.coef_[0]), 2), round(float(m.intercept_), 2))",
        ["2.0 1.0", "1.0 2.0", "2.0 0.0", "3.0 1.0"], 0,
        "The data follows y = 2x + 1 exactly.",
        "coef_ is the slope (2.0) and intercept_ is the value at x = 0 (1.0). OLS recovers them exactly because the data has no noise.",
        topic="linear-regression", level=1),
    mcq("In a house-price linear regression, the coefficient for 'square_feet' is 150. What does it mean?",
        ["Each extra square foot adds about 150 to the predicted price, other features fixed",
         "Each extra 150 square feet adds about 1 to the predicted price, other features fixed",
         "A house with 0 square feet is predicted to cost 150, whatever its other features",
         "Square feet explains 150 units of the variance in price across the training houses"], 0,
        "A coefficient is a slope: change in y per unit change in x.",
        "Coefficients are per-unit effects with the other features held constant. The 'holding fixed' part matters when features are correlated. The prediction at zero for every feature is the intercept, not a coefficient.",
        topic="linear-regression", level=1),
    fill("Ordinary least squares picks the line that minimises the sum of ____ errors.", "squared",
         "Not absolute errors.",
         "OLS minimises sum((y - y_hat)^2). Squaring makes the maths clean (a closed-form solution) but makes it sensitive to outliers.",
         topic="linear-regression", level=1),
    out("from sklearn.linear_model import LinearRegression\nX = [[1], [2], [3], [4]]\ny = [3, 5, 7, 9]\nm = LinearRegression().fit(X, y)\nprint(m.predict([[10]]))",
        ["[21.]", "21", "[20.]", "[19.]"], 0,
        "predict returns an array, and 2 * 10 + 1 = 21.",
        "predict always returns a NumPy array, one value per input row, printed as [21.].",
        topic="linear-regression", level=2),
    out("import numpy as np\nfrom sklearn.linear_model import LinearRegression\nX = np.array([[1], [2], [3], [4]])\ny = [3, 5, 7, 9]\nm = LinearRegression().fit(X * 1000, y)   # metres -> millimetres\nprint(round(float(m.coef_[0]), 4))",
        ["0.002", "2000.0", "2.0", "0.0"], 0,
        "Same line, but x is now 1000 times bigger.",
        "The slope per millimetre is 2 / 1000 = 0.002. Coefficient size depends on feature units, so you can't compare raw coefficients across features to judge importance.",
        topic="linear-regression", level=2),
    mcq("Which is NOT one of the classic assumptions behind OLS inference (p-values, confidence intervals)?",
        ["The features must be normally distributed", "A linear relationship between features and target",
         "Errors are independent with constant variance", "No perfect multicollinearity between features"], 0,
        "The assumptions are about the errors (residuals), not the inputs.",
        "OLS assumes linearity, independent errors, constant error variance and (for exact inference) normal errors. Features themselves can have any distribution.",
        topic="linear-regression", level=3),
    mcq("Two features are almost copies of each other (height in cm and height in inches with noise). What happens to their linear-regression coefficients?",
        ["They become unstable from sample to sample, though predictions stay fine",
         "Each one settles at exactly half of the true effect, in every sample",
         "Both shrink to zero, because each makes the other one redundant",
         "They stay stable, but the predictions on similar data become unreliable"], 0,
        "The model can't tell which twin deserves the credit.",
        "Multicollinearity makes the split of credit arbitrary: +50 on one and -48 on the other predicts the same, so the coefficients can be large, opposite in sign and different in every sample. Ridge regularisation or dropping one feature stabilises them.",
        topic="linear-regression", level=3),
    tf("Linear regression can only fit straight lines, so it can never model a curve like y = x^2.", False,
       "'Linear' means linear in the weights, not in the inputs.",
       "Add x^2 as a feature (PolynomialFeatures) and the model y = w1*x + w2*x^2 + b is still linear regression, yet it fits a parabola.",
       topic="linear-regression", level=3),
    mcq("Ridge (L2) vs Lasso (L1) regularisation: what is the key behavioural difference?",
        ["Lasso can set some coefficients to exactly 0; Ridge only shrinks them",
         "Ridge can set some coefficients to exactly 0; Lasso only shrinks them",
         "Lasso penalises squared coefficients; Ridge penalises their absolute values",
         "Lasso is used for classification targets; Ridge is used for numeric targets"], 0,
        "Picture the corners of a diamond vs a circle.",
        "The L1 penalty's corners make exact zeros likely, so Lasso selects features. L2 spreads shrinkage smoothly and handles correlated features more stably.",
        topic="linear-regression", level=4),

    # ------------------------------------------------------------------ logistic-regression
    out("import numpy as np\nz = np.array([-2.0, 0.0, 2.0])\nprint((1 / (1 + np.exp(-z))).round(2))",
        ["[0.12 0.5  0.88]", "[0.   0.5  1.  ]", "[-2.  0.  2.]", "[0.88 0.5  0.12]"], 0,
        "sigmoid(0) is exactly one half.",
        "The sigmoid squashes any number into (0, 1): sigmoid(0) = 0.5, large positive -> near 1, large negative -> near 0.",
        diagram="""
 1.0 |            ______
     |          /
 0.5 |---------*          sigmoid(z) = 1 / (1 + e^-z)
     |       /
 0.0 |______/
     +-----------------  z
           0
""",
        topic="logistic-regression", level=1),
    out("from sklearn.linear_model import LogisticRegression\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 0, 0, 1, 1, 1]\nm = LogisticRegression().fit(X, y)\np = m.predict_proba([[0], [5]])\nprint(p.shape, round(float(p[0].sum()), 2))",
        ["(2, 2) 1.0", "(2,) 1.0", "(2, 1) 0.5", "(1, 2) 1.0"], 0,
        "One row per input, one column per class.",
        "predict_proba returns shape (n_rows, n_classes): column 0 is P(class 0), column 1 is P(class 1), and each row sums to 1. Use [:, 1] for the positive class.",
        topic="logistic-regression", level=1),
    mcq("Logistic regression's decision boundary (where P = 0.5) is:",
        ["A straight line or flat plane in feature space",
         "A closed circle or ellipse around one of the classes",
         "An S-shaped curve, because the sigmoid is S-shaped",
         "A staircase of steps parallel to the feature axes"], 0,
        "P = 0.5 exactly when w.x + b = 0.",
        "w.x + b = 0 is a linear equation, so the boundary is a line (2D) or hyperplane. The S-shape is how the probability changes as you cross the boundary, not the boundary itself. To get curved boundaries you must add features like x^2.",
        topic="logistic-regression", level=2),
    out("import math\ncoef = 0.7   # logistic regression coefficient for 'number of past purchases'\nprint(round(math.exp(coef), 2))",
        ["2.01", "0.7", "1.7", "0.67"], 0,
        "Coefficients live in log-odds space; exponentiate to get an odds multiplier.",
        "e^0.7 = 2.01: each extra past purchase roughly doubles the ODDS of buying (not the probability). Coefficients add to the log-odds.",
        topic="logistic-regression", level=2),
    out("from sklearn.linear_model import LogisticRegression\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 0, 0, 1, 1, 1]\nfor C in (0.01, 1, 100):\n    m = LogisticRegression(C=C).fit(X, y)\n    print(C, round(float(m.coef_[0][0]), 2))",
        ["0.01 0.04\n1 1.12\n100 5.65", "0.01 5.65\n1 1.12\n100 0.04", "0.01 1.12\n1 1.12\n100 1.12", "0.01 0.0\n1 1.0\n100 100.0"], 0,
        "C is the INVERSE of regularisation strength.",
        "Small C = strong penalty = tiny weights (soft, unsure probabilities). Large C = weak penalty = big weights (sharp, confident boundary). This trips people coming from Ridge's alpha, which works the other way.",
        topic="logistic-regression", level=3),
    tf("sklearn's LogisticRegression applies L2 regularisation by default, even if you don't ask for it.", True,
       "Check the default of the penalty argument.",
       "Default penalty='l2' with C=1.0. Coefficients are shrunk, so they won't match an unregularised statsmodels fit; set penalty=None to turn it off.",
       topic="logistic-regression", level=3),
    mcq("Perfectly separable data (all x < 3 are class 0, all x > 3 are class 1). What happens to unregularised logistic regression?",
        ["The weights keep growing, chasing probabilities of exactly 0 and 1",
         "The weights shrink to 0, because the classes no longer overlap",
         "The weights settle at the values that put the boundary at x = 3",
         "The loss rises at every step, so the optimiser stops at the start"], 0,
        "Log loss keeps improving as the sigmoid gets steeper.",
        "With separable data the loss approaches 0 only as |w| -> infinity, so there is no finite best weight and the optimiser stops only at its tolerance or iteration limit. The boundary can sit still near x = 3 while the weights go on growing. Regularisation (finite C) keeps the weights finite.",
        topic="logistic-regression", level=4),
    fill("Logistic regression models the ____ of the positive class as a linear function of the features.", "log-odds",
         "log(p / (1 - p))",
         "log(p / (1 - p)) = w.x + b. That's why coefficients are interpreted as changes in log-odds.",
         topic="logistic-regression", level=2),

    # ------------------------------------------------------------------ knn
    out("from sklearn.neighbors import KNeighborsClassifier\nX = [[0], [1], [2], [10], [11]]\ny = [0, 0, 1, 1, 1]\nfor k in (1, 3, 5):\n    print(k, KNeighborsClassifier(n_neighbors=k).fit(X, y).predict([[1.4]]))",
        ["1 [0]\n3 [0]\n5 [1]", "1 [1]\n3 [0]\n5 [1]", "1 [0]\n3 [1]\n5 [1]", "1 [0]\n3 [0]\n5 [0]"], 0,
        "List the training points by distance from 1.4: 1, 2, 0, 10, 11.",
        "k=1: nearest is x=1 (label 0). k=3: 1, 2, 0 -> labels 0, 1, 0 -> 0. k=5: all points, three 1s vs two 0s -> 1. With k = n, kNN just predicts the majority class.",
        topic="knn", level=1),
    mcq("kNN 'training' (calling fit) mostly does what?",
        ["Stores the training rows, leaving the real work to prediction time",
         "Learns one weight per feature by running gradient descent on the rows",
         "Builds a set of if/else rules that prediction then follows",
         "Computes the average row of each class and discards the rest"], 0,
        "It's called a 'lazy' learner.",
        "fit is cheap: it keeps the rows, perhaps in a search tree. predict must search for the nearest neighbours among all stored rows, so prediction gets slower as the dataset grows.",
        analogy="Like answering every request with a full table scan instead of a precomputed index.",
        topic="knn", level=1),
    tf("kNN with k = 1 always scores 100% accuracy on its own training data (if no two identical points have different labels).", True,
       "What is the nearest neighbour of a training point?",
       "Each training point's nearest neighbour is itself, so k=1 memorises the training set: perfect training accuracy, usually poor test accuracy (overfitting).",
       topic="knn", level=2),
    mcq("Features: age (20-70) and income (20,000-2,000,000). You run kNN without scaling. What happens?",
        ["Income dominates the distances, so age barely matters",
         "Age dominates the distances, so income barely matters",
         "Both matter equally, since each is a single column",
         "Both matter equally, since kNN rescales its inputs"], 0,
        "Euclidean distance adds up raw differences.",
        "An income gap of 10,000 swamps an age gap of 40. Put StandardScaler before kNN (in a Pipeline) so each feature contributes on a comparable scale.",
        diagram="""
 dist = sqrt( (age1 - age2)^2 + (inc1 - inc2)^2 )
                 40^2 = 1,600     10,000^2 = 100,000,000
 -> income decides everything unless you scale
""",
        topic="knn", level=2),
    out("import numpy as np\nq = np.array([30, 50000])            # age, income\na = np.array([31, 60000])\nb = np.array([60, 50500])\nprint('a' if np.linalg.norm(q - a) < np.linalg.norm(q - b) else 'b')",
        ["b", "a", "tie", "ValueError"], 0,
        "Compute the income gaps: 10,000 vs 500.",
        "Unscaled, b is 'closer' (gap ~500) even though it's 30 years older; a is a near-twin on age but 10,000 away in income. Scaling would flip this.",
        topic="knn", level=3),
    mcq("How does the choice of k affect kNN's bias and variance?",
        ["Small k: low bias, high variance; large k: higher bias, lower variance",
         "Small k: high bias, low variance; large k: lower bias, higher variance",
         "Small k: low bias, low variance; large k: higher bias, higher variance",
         "Bias and variance stay the same; k only changes the prediction speed"], 0,
        "k=1 listens to a single, possibly noisy, neighbour.",
        "Small k gives a jagged boundary that overfits to noise; large k gives a smooth one that can over-smooth. Pick k by cross-validation, often an odd number for binary problems to avoid ties.",
        topic="knn", level=3),
    mcq("kNN on 500-dimensional embeddings works poorly with Euclidean distance. What is the main reason?",
        ["Distances concentrate: the nearest and farthest points are almost equally far",
         "Distances overflow: summing 500 squared differences exceeds the float range",
         "Distances vanish: with so many dimensions all points move towards the origin",
         "Distances lose their order: the triangle inequality fails above 100 dimensions"], 0,
        "In high dimensions, almost everything is far from everything.",
        "This is the curse of dimensionality. As dimensions grow, the ratio of nearest to farthest distance tends to 1, so neighbours lose meaning. Cosine similarity on normalised embeddings and dimensionality reduction can help. Vector databases add approximate nearest-neighbour indexes, which fix speed rather than meaning.",
        topic="knn", level=4),

    # ------------------------------------------------------------------ trees
    out("import numpy as np\np = np.array([0.5, 0.5])\ngini = 1 - (p ** 2).sum()\nentropy = -(p * np.log2(p)).sum()\nprint(gini, entropy)",
        ["0.5 1.0", "0.25 0.5", "1.0 0.5", "0.0 0.0"], 0,
        "A 50/50 node is the most mixed a binary node can be.",
        "Gini = 1 - (0.25 + 0.25) = 0.5 and entropy = 1 bit: both at their maximum for two classes. A pure node scores 0 on both.",
        topic="trees", level=1),
    mcq("When a decision tree chooses a split, it picks the one that:",
        ["Makes the child nodes as pure as possible",
         "Puts the same number of rows in each child",
         "Uses the feature with the largest values",
         "Leaves the fewest possible rows in one child"], 0,
        "Good questions separate the classes.",
        "At each node the tree tries candidate thresholds on each feature and keeps the split with the largest drop in impurity (Gini or entropy), also called information gain. Equal-sized children are worthless if both are still mixed.",
        topic="trees", level=1),
    tf("Decision trees need features to be scaled (e.g. StandardScaler) to work well.", False,
       "A split is 'is income > 50,000?'. Does multiplying income by 1000 change which rows go left?",
       "Trees only compare a feature with a threshold, so any monotonic rescaling gives the same splits. Scaling matters for kNN, SVM, linear models and neural nets, not trees.",
       topic="trees", level=1),
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeClassifier\nrng = np.random.default_rng(0)\nX = rng.normal(size=(40, 3))\ny = rng.integers(0, 2, 40)     # pure noise labels\nt = DecisionTreeClassifier(random_state=0).fit(X, y)\nprint(t.score(X, y))",
        ["1.0", "0.5", "0.625", "0.0"], 0,
        "No max_depth: the tree keeps splitting until every leaf is pure.",
        "An unlimited tree memorises even random labels: 100% training accuracy, about 50% on new data. Classic overfitting; limit max_depth or min_samples_leaf.",
        topic="trees", level=2),
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeClassifier\nrng = np.random.default_rng(0)\nX = rng.normal(size=(40, 3))\ny = rng.integers(0, 2, 40)\nt = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)\nprint(t.get_depth(), t.get_n_leaves())",
        ["2 4", "2 3", "3 8", "2 2"], 0,
        "A full binary tree of depth d has up to 2^d leaves.",
        "max_depth=2 allows two levels of questions, so at most 2^2 = 4 leaves; here all 4 are used.",
        topic="trees", level=2),
    mcq("A tree's leaf predicts 'house price = 300,000'. You ask it about a house twice as big as any in training. What does it predict?",
        ["At most its largest leaf value; it can't extrapolate past the training data",
         "Roughly double the price, because the leaf value scales with the house size",
         "The average price of all training houses, because no leaf covers that size",
         "Nothing: it raises an error, because the size is outside the training range"], 0,
        "Each leaf outputs the average of the training rows that landed in it.",
        "Tree predictions are piecewise constant, so outside the training range they stay flat at the edge leaf. Linear models extrapolate (sometimes badly); trees and forests don't.",
        diagram="""
 price |            ______________  <- flat beyond data
       |        ___|
       |    ___|
       |___|
       +------------------------- size
              training range | new house
""",
        topic="trees", level=3),
    mcq("Why does sklearn's impurity-based feature_importances_ for trees sometimes rank a random ID-like column highly?",
        ["Many unique values offer many split points, so it gets credit for fitting noise",
         "Many unique values raise the column's variance, and the score measures variance",
         "The score is computed on validation rows, where the IDs have never been seen",
         "The score counts missing values as splits, and an ID column has none of them"], 0,
        "How many thresholds can a tree try on a column where every value is different?",
        "Impurity (MDI) importance is computed on training data and favours high-cardinality features. Permutation importance on a validation set is the safer check.",
        topic="trees", level=4),

    # ------------------------------------------------------------------ ensembles
    mcq("A random forest predicts by:",
        ["Training many trees on random samples and combining their votes",
         "Training one very deep tree on all the rows and following its path",
         "Training trees one after another, each fixing the previous errors",
         "Training many trees on random samples and keeping the best one"], 0,
        "'Forest' = many trees; 'random' = each sees a different slice of the data.",
        "Each tree gets a bootstrap sample of rows and a random subset of features at each split. Classification combines their votes (or class probabilities) and regression averages their numbers; averaging many noisy-but-different trees cancels much of their error.",
        analogy="Like asking 100 engineers who each read different logs, then going with the majority.",
        topic="ensembles", level=1),
    mcq("What is the core difference between a random forest and gradient boosting?",
        ["A forest builds trees independently; boosting builds each to fix earlier errors",
         "Boosting builds trees independently; a forest builds each to fix earlier errors",
         "A forest uses decision trees; boosting uses a chain of linear models instead",
         "A forest handles classification and regression; boosting handles regression only"], 0,
        "Parallel vs sequential.",
        "Bagging (forest) mainly reduces variance by averaging deep trees. Boosting mainly reduces bias by adding many shallow trees that each fit the current residuals.",
        diagram="""
 Random forest (parallel):     tree1  tree2  tree3 -> average
 Boosting (sequential):  base -> +tree1 -> +tree2 -> +tree3
                          each new tree fits what's still wrong
""",
        topic="ensembles", level=1),
    fill("Training each tree on a random sample of rows drawn WITH replacement is called bootstrap aggregating, or ____.", "bagging",
         "b-a-g...",
         "Bagging = bootstrap + aggregate. On average a bootstrap sample contains about 63% of the unique rows; the rest are 'out-of-bag'.",
         topic="ensembles", level=2),
    out("from sklearn.ensemble import GradientBoostingRegressor\nX = [[0], [1], [2], [3]]\ny = [0, 0, 10, 10]\ngb = GradientBoostingRegressor(n_estimators=2, learning_rate=0.1, max_depth=1, random_state=0).fit(X, y)\nfor p in gb.staged_predict([[0], [3]]):\n    print(p.round(2))",
        ["[4.5 5.5]\n[4.05 5.95]", "[0. 10.]\n[0. 10.]", "[5. 5.]\n[4.5 5.5]", "[4.5 5.5]\n[4. 6.]"], 0,
        "Start from the mean (5). Each tree fits the residuals, then only 10% of it is added.",
        "Stage 1: residuals are -5/+5, the stump fits them, 0.1 * 5 = 0.5 -> 4.5 / 5.5. Stage 2: residuals are -4.5/+4.5 -> add 0.45 -> 4.05 / 5.95. Small learning rates need many trees.",
        topic="ensembles", level=2),
    mcq("You halve the learning_rate of a gradient boosting model. What should you usually do with n_estimators?",
        ["Roughly double it, with early stopping on validation data",
         "Halve it as well, so the two settings stay in proportion",
         "Leave it unchanged, since the two settings are independent",
         "Cut it to a few trees, since small steps overfit much sooner"], 0,
        "Each tree now contributes half as much.",
        "learning_rate and n_estimators trade off: smaller steps need more trees but usually generalise better. Early stopping (e.g. n_iter_no_change, or XGBoost/LightGBM early_stopping_rounds) picks the count for you.",
        topic="ensembles", level=2),
    tf("Adding more trees to a random forest makes it overfit more and more.", False,
       "Averaging more independent votes reduces noise.",
       "More trees in a forest only stabilise the average; error plateaus rather than rising. Boosting is different: too many trees with a high learning rate DO overfit.",
       topic="ensembles", level=3),
    mcq("Why does a random forest also pick a random subset of features at each split (max_features), not just random rows?",
        ["To make the trees less alike, so that averaging cancels more error",
         "To make each tree more accurate when it is used on its own",
         "To make sure every feature is used the same number of times",
         "To remove weak features before the trees are trained on them"], 0,
        "What would the trees look like if one feature were always the best first split?",
        "If one feature dominates, bagged trees all split on it first and look alike. Restricting features per split decorrelates them, so the average cancels more error. Each single tree usually gets a little worse; the forest gets better.",
        topic="ensembles", level=3),
    mcq("XGBoost / LightGBM vs sklearn's GradientBoostingClassifier: which is the main practical difference?",
        ["They bin features into histograms, which is much faster on large tables",
         "They replace the trees with small neural networks trained one by one",
         "They train all the trees independently, so no learning rate is needed",
         "They search every exact threshold, which is slower but more accurate"], 0,
        "Same core idea (boosted trees), heavy engineering on top.",
        "Histogram-based splits, built-in L1/L2 on leaf weights, native missing-value handling and parallelism make them fast on large tabular data. The older GradientBoostingClassifier is the one that searches exact thresholds. sklearn's HistGradientBoostingClassifier borrows the histogram idea.",
        topic="ensembles", level=3),
    mcq("A random forest's out-of-bag (OOB) score is:",
        ["Accuracy on each row, using only the trees that did not train on that row",
         "Accuracy on each row, using only the trees that did train on that row",
         "Accuracy on a separate test file that was held out before any training",
         "Accuracy of each tree on its own bootstrap sample, averaged over all trees"], 0,
        "About a third of rows are left out of each tree's sample.",
        "Each row is scored by the ~37% of trees that never trained on it, giving a nearly free validation estimate (oob_score=True). It doesn't replace a proper test set when you tune hyperparameters on it.",
        topic="ensembles", level=4),

    # ------------------------------------------------------------------ svm
    mcq("A support vector machine (SVM) classifier chooses the boundary that:",
        ["Has the widest gap (margin) to the nearest points of each class",
         "Has the smallest total distance to all the points of both classes",
         "Passes exactly halfway between the average points of the classes",
         "Passes through as many of the training points as it possibly can"], 0,
        "Which boundary leaves the most room for a new point that lands slightly off?",
        "SVM maximises the margin. Only the points on the edge of the street (support vectors) decide where it lies.",
        diagram="""
   o   o        |  |  |        x   x
     o    o     |  |  |     x    x
   o      [o]   |  |  |   [x]     x
               margin
  [ ] = support vectors: only they set the line
""",
        topic="svm", level=1),
    out("from sklearn.svm import SVC\nX = [[0, 0], [1, 1], [2, 2], [4, 4], [5, 5], [6, 6]]\ny = [0, 0, 0, 1, 1, 1]\ns = SVC(kernel='linear', C=1000).fit(X, y)\nprint(s.support_vectors_.tolist())",
        ["[[2.0, 2.0], [4.0, 4.0]]", "[[0.0, 0.0], [6.0, 6.0]]", "[[0.0, 0.0], [1.0, 1.0], [2.0, 2.0], [4.0, 4.0], [5.0, 5.0], [6.0, 6.0]]", "[[3.0, 3.0]]"], 0,
        "Which points sit right at the edge of the gap?",
        "Only the closest point of each class, (2, 2) and (4, 4), touch the margin. Delete any other point and the boundary doesn't move.",
        topic="svm", level=2),
    mcq("In an SVM, what does a LARGE value of C do?",
        ["Punishes margin violations heavily: narrower margin, more risk of overfitting",
         "Punishes margin violations lightly: wider margin, more risk of underfitting",
         "Makes each point's influence more local, so that the boundary becomes wigglier",
         "Strengthens the regularisation, so that the weights are pulled closer to zero"], 0,
        "C is the price of each margin violation.",
        "High C = 'don't tolerate errors' -> hard, narrow margin. Low C = 'allow some errors for a wider margin' -> smoother, more regularised. Same inverse sense as C in LogisticRegression. How local each point's influence is belongs to gamma, not C.",
        topic="svm", level=2),
    mcq("What does the RBF kernel let an SVM do?",
        ["Draw curved boundaries, as if points were in a higher-dimensional space",
         "Train faster on huge data, as if there were far fewer rows to compare",
         "Output calibrated probabilities, as if it were trained on the log loss",
         "Skip feature scaling, as if all the columns were in the same units"], 0,
        "The 'kernel trick'.",
        "A kernel computes similarities as if points were in a richer space, without building that space. gamma controls how local each point's influence is: high gamma = wiggly boundary, overfitting risk.",
        topic="svm", level=3),
    tf("SVMs (especially with RBF kernels) are sensitive to feature scaling, so you should standardise features first.", True,
       "The kernel uses distances between points.",
       "Like kNN, RBF and linear SVMs depend on distances/dot products, so a large-range feature dominates. Put StandardScaler and SVC in one Pipeline.",
       topic="svm", level=3),
    mcq("Why is a kernel SVC rarely the first choice for 1,000,000 training rows?",
        ["Training cost grows roughly between n^2 and n^3 with the number of rows",
         "Training cost doubles with every extra feature, whatever the row count",
         "The margin shrinks to zero once there are more rows than features",
         "The kernel is only defined for data that fits in one mini-batch"], 0,
        "It compares points with each other.",
        "Kernel SVMs reason about pairs of points, so time and the memory needed for kernel values scale poorly with rows. For big data use LinearSVC / SGDClassifier, or gradient boosting for tabular data.",
        topic="svm", level=4),

    # ------------------------------------------------------------------ naive-bayes
    mcq("Why is Naive Bayes called 'naive'?",
        ["It assumes the features are independent of each other given the class",
         "It assumes the classes are equally common, whatever the training data says",
         "It assumes every feature follows a bell curve, even when it is a count",
         "It assumes the training labels are all correct and never checks them"], 0,
        "In text: it treats 'New' and 'York' as unrelated words.",
        "It assumes P(word1, word2 | spam) = P(word1 | spam) * P(word2 | spam). Clearly false for language, yet it works surprisingly well for spam and topic classification.",
        topic="naive-bayes", level=1),
    out("from sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.naive_bayes import MultinomialNB\ndocs = ['win money now', 'win a prize now', 'meeting at noon', 'lunch meeting today']\nlabels = ['spam', 'spam', 'ham', 'ham']\ncv = CountVectorizer()\nnb = MultinomialNB().fit(cv.fit_transform(docs), labels)\nprint(nb.predict(cv.transform(['win lunch money', 'lunch meeting now'])))",
        ["['spam' 'ham']", "['ham' 'spam']", "['spam' 'spam']", "['ham' 'ham']"], 0,
        "Count which words appeared in which class during training.",
        "'win' and 'money' are spam words and outvote the single ham word 'lunch'. In the second text, 'lunch' and 'meeting' are ham words and outvote 'now'. Each word multiplies in its own evidence.",
        topic="naive-bayes", level=2),
    mcq("Without smoothing (alpha = 0), a word never seen in spam during training appears in a new email. What happens to P(spam | email)?",
        ["It becomes 0, no matter how spammy the other words are",
         "It stays the same, because unseen words are skipped",
         "It becomes 0.5, because the model has no evidence left",
         "It drops slightly, in proportion to the email's length"], 0,
        "Naive Bayes multiplies the per-word probabilities.",
        "One zero factor zeroes the whole product. Laplace/additive smoothing (MultinomialNB's default alpha=1.0) adds a small count to every word to prevent this.",
        topic="naive-bayes", level=3),
    tf("Naive Bayes is often a strong, fast baseline for text classification even though its probabilities are usually poorly calibrated (pushed towards 0 and 1).", True,
       "Counting correlated words as independent evidence double-counts them.",
       "Ranking and labels are often good, but because correlated evidence is multiplied as if independent, probabilities are over-confident. Calibrate if you need real probabilities.",
       topic="naive-bayes", level=3),
    mcq("Which Naive Bayes variant fits which data?",
        ["MultinomialNB: word counts; BernoulliNB: word present/absent",
         "MultinomialNB: negative values; BernoulliNB: word counts",
         "GaussianNB: word present/absent; MultinomialNB: heights in cm",
         "GaussianNB: word counts; BernoulliNB: continuous measurements"], 0,
        "Each variant assumes a different distribution for P(feature | class).",
        "Multinomial models counts (and rejects negative inputs), Bernoulli models binary flags, and Gaussian is the one for continuous features: it assumes each feature is normal within a class.",
        topic="naive-bayes", level=4),

    # ------------------------------------------------------------------ kmeans
    mcq("k-means clustering is which kind of learning?",
        ["Unsupervised: it groups rows without any labels",
         "Supervised: it learns the groups from labelled rows",
         "Semi-supervised: it needs one labelled row per group",
         "Reinforcement: it is rewarded for each correct group"], 0,
        "There is no y in kmeans.fit(X).",
        "k-means finds k groups by repeatedly assigning points to the nearest centre and moving each centre to the mean of its points.",
        topic="kmeans", level=1),
    out("from sklearn.cluster import KMeans\nX = [[1], [2], [10], [11]]\nkm = KMeans(n_clusters=2, n_init=10, random_state=0).fit(X)\nprint(sorted(km.cluster_centers_.ravel().tolist()), km.inertia_)",
        ["[1.5, 10.5] 1.0", "[1.0, 11.0] 0.0", "[1.5, 10.5] 0.5", "[6.0] 82.0"], 0,
        "Each centre is the mean of its cluster; inertia is the sum of squared distances to the centres.",
        "Clusters {1, 2} and {10, 11} have centres 1.5 and 10.5. Every point is 0.5 away: 4 * 0.25 = 1.0.",
        topic="kmeans", level=1),
    out("from sklearn.cluster import KMeans\nX = [[1], [2], [10], [11], [20]]\nfor k in (1, 2, 3):\n    print(k, round(KMeans(n_clusters=k, n_init=10, random_state=0).fit(X).inertia_, 2))",
        ["1 238.8\n2 61.17\n3 1.0", "1 1.0\n2 61.17\n3 238.8", "1 238.8\n2 238.8\n3 238.8", "1 238.8\n2 1.0\n3 0.0"], 0,
        "More clusters can only reduce the total squared distance.",
        "Inertia always falls as k grows (k = n gives 0), so you can't just minimise it. The elbow method looks for where the drop flattens; here k=3 fits the visible groups.",
        diagram="""
 inertia
 239 | *
     |  \\
  61 |   *
     |    \\___
   1 |        *------*   <- elbow: extra k buys little
     +------------------ k
       1   2   3   4
""",
        topic="kmeans", level=2),
    mcq("Why might you set n_init=10 in sklearn's KMeans, so that it runs ten times from different starting centres?",
        ["A bad start can end in a poor local optimum, so it keeps the best of several",
         "A single run picks k at random, so it keeps the k that most runs agreed on",
         "A single run only sees part of the rows, so it averages the centres of all runs",
         "A single run never converges, so it stops each one early and combines them"], 0,
        "The algorithm only ever moves downhill from where it starts.",
        "k-means only moves downhill from its starting centres. k-means++ spreads the initial centres out; n_init is the number of full runs, and the one with the lowest inertia is kept. In sklearn 1.4 and later the default n_init='auto' does a single run when init is k-means++, so set n_init=10 yourself when stability matters. Fix random_state for reproducible clusters.",
        topic="kmeans", level=2),
    tf("k-means needs features on comparable scales, because it uses Euclidean distance.", True,
       "Same issue as kNN.",
       "Unscaled, the feature with the biggest range decides the clusters. Standardise first, and remember the clusters change when you change scaling.",
       topic="kmeans", level=3),
    mcq("k-means is a poor choice for which data?",
        ["Two interleaved crescents of points",
         "Three round, well-separated blobs",
         "Two round blobs of similar spread",
         "Five compact groups of equal size"], 0,
        "k-means assumes roughly round, similar-sized clusters around a centre.",
        "Each point goes to the nearest centre, which carves space into straight-edged (Voronoi) cells, so crescents get cut in half. Clusters of very different sizes or densities also cause trouble. Crescents need DBSCAN or spectral clustering; a Gaussian mixture helps with stretched or unequal blobs.",
        topic="kmeans", level=4),

    # ------------------------------------------------------------------ pca
    mcq("PCA (principal component analysis) is mainly used to:",
        ["Reduce many features to a few that keep most of the variation",
         "Pick the few original features that best predict the label",
         "Group similar rows together so that each gets a cluster number",
         "Rescale every feature so that they all have the same range"], 0,
        "Think of 100 columns that largely repeat each other.",
        "PCA finds new axes (principal components) ordered by how much variance they capture, so you can keep the first few and drop the rest. Each new axis is a mix of the original features, and the label is never used.",
        analogy="Like photographing a 3D object from the angle that shows the most detail.",
        topic="pca", level=1),
    out("import numpy as np\nfrom sklearn.decomposition import PCA\nx = np.arange(5.0)\nX = np.c_[x, 2 * x]      # second column is exactly 2 * first\np = PCA().fit(X)\nprint(p.explained_variance_ratio_.round(3))",
        ["[1. 0.]", "[0.5 0.5]", "[0.667 0.333]", "[0.8 0.2]"], 0,
        "The points lie on a single straight line.",
        "All variation is along one direction, so the first component explains 100% and the second 0%. Two columns, one piece of information.",
        topic="pca", level=2),
    tf("PCA should usually be run on standardised features when they are in different units.", True,
       "PCA chases variance, and variance depends on units.",
       "Income in rupees has a huge variance compared with age in years, so unscaled PCA's first component would just be 'income'. Standardise first unless the units are comparable.",
       topic="pca", level=2),
    out("import numpy as np\nfrom sklearn.decomposition import PCA\nrng = np.random.default_rng(0)\nX = rng.normal(size=(200, 5))\nprint(PCA(n_components=0.9).fit(X).n_components_)",
        ["5", "1", "2", "4"], 0,
        "Independent random columns all carry similar variance; nothing is redundant.",
        "n_components=0.9 keeps enough components for 90% of the variance. With 5 independent noise columns each holds ~20%, so it needs all 5 (4 give only 84%). PCA only compresses when features are correlated.",
        topic="pca", level=3),
    mcq("You fit PCA on the full dataset, then split into train/test. What is wrong?",
        ["Test rows influenced the components; fit PCA on the training rows only",
         "Nothing is wrong: PCA never sees the labels, so nothing can leak",
         "The components are too weak; fit PCA on the test rows only instead",
         "The split came too late; PCA must be fitted separately on each part"], 0,
        "fit learns statistics (means, directions). From which rows?",
        "Even unsupervised steps learn from the data they see. Fit them on training folds only; a Pipeline inside cross_val_score does this automatically. Fitting a second PCA on the test rows is no fix either: its axes would not match the ones the model was trained on.",
        topic="pca", level=3),
    mcq("A senior asks: 'PCA kept 95% of variance; does that guarantee the classifier keeps 95% of its accuracy?'",
        ["No: a low-variance direction it dropped may be the one that separates the classes",
         "No: dropping 5% of the variance always lowers the accuracy by more than 5%",
         "Yes: accuracy is proportional to the variance kept, for any kind of classifier",
         "Yes, as long as every feature was standardised before the PCA was fitted"], 0,
        "Variance is not the same as usefulness for prediction.",
        "PCA is unsupervised: it keeps high-variance directions, not predictive ones. A tiny-variance direction can carry the whole signal. LDA or supervised feature selection considers labels.",
        topic="pca", level=4),

    # ------------------------------------------------------------------ choosing
    mcq("For a typical tabular business dataset (customers x 50 mixed columns), which model family usually wins on accuracy?",
        ["Gradient-boosted trees",
         "k-nearest neighbours",
         "Gaussian Naive Bayes",
         "A single decision tree"], 0,
        "Kaggle tabular competitions tell the story.",
        "Boosted trees (XGBoost, LightGBM, CatBoost) handle mixed types, non-linearities and interactions with little preprocessing. Start with a simple baseline (logistic/linear) for comparison, then try boosting.",
        topic="choosing", level=1),
    mcq("You need a quick, explainable baseline for 'will this customer churn?'. What's a sensible first model?",
        ["Logistic regression on scaled features",
         "A 50-layer neural network on raw features",
         "k-means with one cluster per outcome",
         "An RBF-kernel SVM on scaled features"], 0,
        "Simple, fast, and its coefficients can be read.",
        "Logistic regression gives probabilities, trains in seconds and its coefficients explain the direction of each effect. It sets the bar more complex models must beat. An RBF SVM has no coefficients to read, and k-means never sees who churned.",
        topic="choosing", level=1),
    mcq("Match the scenario: classify short texts into topics with 2,000 labelled examples, in one hour, on a laptop.",
        ["TF-IDF + logistic regression",
         "TF-IDF + k-means with one cluster per topic",
         "Word counts + linear regression",
         "A large transformer trained from scratch"], 0,
        "Few labels, one hour, no GPU: which of these uses the labels and trains in seconds?",
        "TF-IDF with a linear model is a strong, fast text baseline, and Naive Bayes is another. k-means ignores the labels you have, and 2,000 examples are far too few to train a transformer from scratch. Also compare with embeddings from a pretrained model + logistic regression.",
        topic="choosing", level=2),
    mcq("A model must run on a phone in under 1 ms and the dataset is small and tabular. Which choice is worst?",
        ["kNN over the full training set",
         "Logistic regression on ten features",
         "A decision tree of depth four",
         "A boosted model of 20 small trees"], 0,
        "Which model's prediction cost grows with the training data?",
        "kNN must compare each query against all stored rows and ship the whole dataset. Linear models and small trees predict in microseconds with tiny memory.",
        topic="choosing", level=2),
    mcq("No free lunch: what does it mean in practice for choosing models?",
        ["No model is best everywhere, so compare a few candidates on your own data",
         "Every model does equally well on your data, so simply choose the fastest one",
         "The most flexible model is best everywhere, provided that you have enough data",
         "A model that wins on public benchmarks will also be the best on your own data"], 0,
        "There is no universal winner.",
        "Each model's assumptions suit some data and not others. Pick 2-4 sensible candidates, use the same CV splits and metric, and weigh accuracy against latency and interpretability.",
        topic="choosing", level=3),
    mcq("Bias-variance view: which pair is correct?",
        ["Linear model on curved data = high bias; deep unpruned tree = high variance",
         "Linear model on curved data = high variance; deep unpruned tree = high bias",
         "Linear model on curved data = high bias; deep unpruned tree = high bias too",
         "Linear model on curved data = low bias; deep unpruned tree = low variance"], 0,
        "Too simple vs too flexible.",
        "A straight line can't bend (underfits = bias). An unpruned tree bends to every noisy point (overfits = variance). Forests attack variance; boosting attacks bias.",
        topic="choosing", level=3),
    mcq("Interview: 'Gradient boosting beat logistic regression by 0.5% AUC. Which do you ship?'",
        ["Check the gain beats CV noise, then weigh latency, explainability and upkeep",
         "Ship boosting: a higher AUC on the same folds always means a better product",
         "Ship logistic regression: a gain below 1% AUC is never worth having in practice",
         "Retrain both with new seeds until one of them wins by more than 1%, then ship it"], 0,
        "A tiny gain has costs too.",
        "If 0.5% is within fold-to-fold variance, it's not real. Even if real, regulated credit decisions or tight latency budgets can favour the simpler model.",
        topic="choosing", level=4),

    # ------------------------------------------------------------------ interpretability
    mcq("Which model is the easiest to explain to a non-technical manager?",
        ["A shallow decision tree",
         "A 500-tree boosted model",
         "An SVM with an RBF kernel",
         "A deep neural network"], 0,
        "Could you print it on one slide?",
        "A depth-3 tree is a readable flowchart. Ensembles and kernel methods need post-hoc tools (feature importance, SHAP) to explain.",
        topic="interpretability", level=1),
    tf("In a linear model, a bigger raw coefficient always means a more important feature.", False,
       "What if one feature is in millimetres and another in kilometres?",
       "Coefficient size depends on units. Compare coefficients only after standardising features, and even then correlated features share credit unpredictably.",
       topic="interpretability", level=2),
    mcq("What is the idea behind SHAP values?",
        ["Split one prediction fairly into a contribution from each feature",
         "Rank the features by how often the trees use them for a split",
         "Retrain the model without each feature and compare the scores",
         "Find the smallest change to a row that flips its prediction"], 0,
        "Add a row's SHAP values to the average prediction: what do you get?",
        "SHAP uses Shapley values from game theory: prediction = average prediction + sum of per-feature contributions for THIS row. TreeSHAP computes it fast for tree ensembles. The smallest change that flips a prediction is a counterfactual explanation, a different tool.",
        diagram="""
 base (avg prediction)       0.20
 + income is high           +0.15
 + 3 late payments          +0.30
 - long customer tenure     -0.10
 = this customer's score     0.55
""",
        topic="interpretability", level=2),
    mcq("Permutation importance measures a feature's importance by:",
        ["Shuffling its column on validation data and measuring the score drop",
         "Counting how many times the model uses its column to make a split",
         "Reading the size of its coefficient after the features are scaled",
         "Deleting its column, retraining the model and comparing the scores"], 0,
        "Break the feature, see what breaks.",
        "If shuffling a column barely hurts the score, the model doesn't rely on it. It works for any model, unlike impurity importance which is tree-specific and training-data based. Deleting and retraining is drop-column importance: it answers a different question and costs one training run per feature.",
        topic="interpretability", level=3),
    mcq("Two features are highly correlated (e.g. 'income' and 'tax paid'). What happens to permutation importance?",
        ["Both can look unimportant, because each one backs up the other",
         "Both look twice as important, because the signal is counted twice",
         "The first column gets all the importance and the second gets none",
         "Neither is affected, because each column is shuffled on its own"], 0,
        "After one column is shuffled, what can the model still read?",
        "When one is shuffled, the model still gets much of the information from the other, so the score barely drops. Group correlated features and permute them together, or drop one and check. SHAP splits credit between them, which can also be misleading.",
        topic="interpretability", level=4),
    mcq("A feature importance plot shows 'zip_code' is the top driver of loan approval. What is the most responsible reading?",
        ["The model relies on it, perhaps as a proxy for a protected attribute: review it",
         "Zip code causes people to repay, so moving house would change a person's risk",
         "The model is fair, because no protected attribute appears among its features",
         "The plot must be wrong, because a location cannot carry any signal about loans"], 0,
        "Importance describes the model, not the world.",
        "Importance and SHAP explain what the model uses, not causal effects. Zip code can stand in for race or income and create discriminatory outcomes even when the protected attribute isn't a feature, so it needs a fairness review.",
        topic="interpretability", level=4),

    # ------------------------------------------------------------------ sklearn-api
    fill("In scikit-learn, every model learns from data by calling the method ____.", "fit",
         "Three letters.",
         "model.fit(X, y) trains; then model.predict(X_new) predicts. Transformers like StandardScaler use fit then transform.",
         topic="sklearn-api", level=1),
    mcq("What shape must X have when you call model.fit(X, y) in scikit-learn?",
        ["2D: (n_samples, n_features), even for one feature",
         "2D: (n_features, n_samples), even for one feature",
         "1D: (n_samples,) whenever there is only one feature",
         "3D: (n_batches, n_samples, n_features), as in PyTorch"], 0,
        "Rows are examples, columns are features.",
        "X must be 2D, so one feature looks like [[1], [2], [3]] or x.reshape(-1, 1). y is 1D: one label per row.",
        topic="sklearn-api", level=1),
    out("import numpy as np\nfrom sklearn.linear_model import LinearRegression\nx = np.array([1, 2, 3])\ny = np.array([2, 4, 6])\nLinearRegression().fit(x, y)",
        ["ValueError", "TypeError", "", "IndexError"], 0,
        "Is x 1D or 2D?",
        "sklearn raises ValueError ('Expected 2D array, got 1D array instead') and suggests x.reshape(-1, 1).",
        topic="sklearn-api", level=1),
    out("from sklearn.preprocessing import StandardScaler\nsc = StandardScaler().fit([[0], [10]])\nprint(sc.mean_, sc.transform([[20]]))",
        ["[5.] [[3.]]", "[10.] [[1.]]", "[5.] [[2.]]", "[15.] [[0.]]"], 0,
        "fit learns the mean and standard deviation; transform reuses them.",
        "Mean = 5, std = 5. transform computes (20 - 5) / 5 = 3. The scaler is a transformer: it has fit/transform, not predict.",
        topic="sklearn-api", level=2),
    mcq("What's the difference between an estimator like LogisticRegression and a transformer like StandardScaler?",
        ["A transformer outputs new features; a predictor outputs labels or values",
         "A transformer needs no fit step; a predictor must be fitted before use",
         "A transformer can go inside a Pipeline; a predictor has to stay outside",
         "A transformer learns from y only; a predictor learns from both X and y"], 0,
        "Both share the same fit interface.",
        "All sklearn objects of this kind are estimators with fit. Transformers add transform/fit_transform; predictors add predict (and often predict_proba / score). A Pipeline usually holds several transformers and ends in a predictor.",
        topic="sklearn-api", level=2),
    out("from sklearn.neighbors import KNeighborsClassifier\nm = KNeighborsClassifier()\nm.predict([[1, 2]])",
        ["NotFittedError", "ValueError", "AttributeError", "[0]"], 0,
        "You never called fit.",
        "sklearn raises NotFittedError (a subclass of ValueError and AttributeError) when you predict before fitting.",
        topic="sklearn-api", level=2),
    out("from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\npipe = make_pipeline(StandardScaler(), LogisticRegression())\nprint(list(pipe.named_steps))",
        ["['standardscaler', 'logisticregression']", "['StandardScaler', 'LogisticRegression']", "['step0', 'step1']", "['scaler', 'model']"], 0,
        "make_pipeline names steps automatically from the class names.",
        "make_pipeline lowercases the class names. With Pipeline([('scaler', ...), ('model', ...)]) you choose the names yourself.",
        topic="sklearn-api", level=2),
    mcq("Why put StandardScaler and the model inside one Pipeline before cross-validation?",
        ["So the scaler is fitted on each training fold only, which prevents leakage",
         "So the scaler is fitted once on all the rows, which keeps the folds consistent",
         "So the scaler is fitted on each test fold too, which matches its distribution",
         "So the scaler is skipped during validation, which makes the scoring faster"], 0,
        "Where does the scaler learn its mean from?",
        "Scaling the full dataset first leaks validation statistics into training. A Pipeline makes fit/transform happen inside each fold, and deploys as one object.",
        analogy="Like a build pipeline: the same steps run in the same order in CI and in production.",
        topic="sklearn-api", level=3),
    mcq("You call scaler.fit_transform(X_test) on your test set. What is the bug?",
        ["The test set gets its own mean and std instead of the ones learned on train",
         "The test set gets scaled at all, when only training data should be scaled",
         "The scaler returns the training rows again instead of the scaled test rows",
         "The scaler keeps the training mean and std instead of updating them on test"], 0,
        "Production data won't come with its own statistics.",
        "Fit on train only, then call scaler.transform(X_test) so both use the same parameters. Re-fitting on test shifts features and gives a misleading score.",
        topic="sklearn-api", level=3),
    out("from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\npipe = make_pipeline(StandardScaler(), LogisticRegression(C=0.5))\npipe.set_params(logisticregression__C=10)\nprint(pipe.get_params()['logisticregression__C'])",
        ["10", "0.5", "KeyError", "1.0"], 0,
        "Nested parameters are named <step>__<param>.",
        "The double-underscore syntax reaches inside a step. It's the same naming GridSearchCV uses: param_grid={'logisticregression__C': [0.1, 1, 10]}.",
        topic="sklearn-api", level=3),
    mcq("Which statement about clone() and GridSearchCV is correct?",
        ["It clones the estimator for each candidate and fold; your object stays unfitted",
         "It fits your own object in place for each candidate, so it ends up fitted",
         "It clones the estimator once and keeps training that copy across all the folds",
         "It keeps the best fold's model as best_estimator_, without training it again"], 0,
        "clone copies hyperparameters, not learned state.",
        "clone(est) makes a fresh, unfitted copy with the same params. With refit=True (the default), the best params are retrained on the full training data as best_estimator_.",
        topic="sklearn-api", level=4),
    tf("In scikit-learn, attributes that end with an underscore (coef_, classes_, mean_) only exist after fit has been called.", True,
       "The underscore convention marks learned state.",
       "Constructor arguments (C, n_neighbors) are set in __init__; learned values get a trailing underscore after fit. check_is_fitted relies on this convention.",
       topic="sklearn-api", level=4),

    # ================================================================== round 2
    # ------------------------------------------------------------------ linear-regression
    out("from sklearn.linear_model import LinearRegression\nX = [[1, 0], [0, 1], [1, 1], [2, 1]]\ny = [3, 4, 6, 8]          # y = 2*x1 + 3*x2 + 1\nm = LinearRegression().fit(X, y)\nprint(m.coef_.round(2), round(float(m.intercept_), 2))",
        ["[2. 3.] 1.0", "[3. 2.] 1.0", "[2. 3.] 0.0", "[1. 2.] 3.0"], 0,
        "One coefficient per column, in column order, plus one intercept.",
        "coef_ has one weight per feature in the same order as the columns of X (2 for x1, 3 for x2); intercept_ is the prediction when every feature is 0. With two features the 'line' is a flat plane.",
        topic="linear-regression", level=1),
    out("from sklearn.preprocessing import PolynomialFeatures\nprint(PolynomialFeatures(degree=2).fit_transform([[2, 3]]))",
        ["[[1. 2. 3. 4. 6. 9.]]", "[[2. 3. 4. 9.]]", "[[1. 2. 3. 4. 9.]]", "[[4. 6. 9.]]"], 0,
        "Degree 2 means: a constant, each feature, each square AND each pairwise product.",
        "For (a, b) = (2, 3) you get [1, a, b, a^2, a*b, b^2] = [1, 2, 3, 4, 6, 9]. The a*b interaction term is the one people forget. The column count explodes with degree and feature count, so pair it with regularisation.",
        analogy="Like adding computed columns to a SQL view so a simple query can use them.",
        topic="linear-regression", level=2),
    mcq("You plot residuals (actual - predicted) against predicted price and see a funnel: small errors for cheap houses, huge errors for expensive ones. Which OLS assumption is violated?",
        ["Constant error variance (homoscedasticity)",
         "Normally distributed input features",
         "No perfect multicollinearity between features",
         "Independence between one error and the next"], 0,
        "The spread of the errors changes with the prediction.",
        "A funnel means heteroscedasticity. Predictions can still be fine, but standard errors and p-values are wrong. Common fix: model log(price), which turns multiplicative errors into roughly constant ones.",
        diagram="""
 residual
   +  |                    .  .
      |          .  .   .     .  .
   0  |-..-.-.-.---.-------.---------
      |          .   .    .   .
   -  |                .     .    .
      +------------------------------ predicted price
        cheap: tight      expensive: wide
""",
        topic="linear-regression", level=3),
    mcq("You fit a degree-15 polynomial regression to 20 points. Training R^2 is 0.999 but predictions swing wildly between and beyond the points. What is happening and what is the usual fix?",
        ["Overfitting: lower the degree or add Ridge, chosen by cross-validation",
         "Underfitting: raise the degree until the swings between points disappear",
         "Multicollinearity only: drop the intercept and keep all the 15 powers",
         "Data leakage: refit the same curve after removing the points at the edges"], 0,
        "16 coefficients for 20 points.",
        "With 16 coefficients for 20 points, the curve threads almost every point and oscillates between them, worst near the edges. Pick the degree by cross-validation, and scale the features because x^15 is enormous.",
        analogy="Like a test suite that hard-codes each expected output: perfect on the known cases, useless on new ones.",
        topic="linear-regression", level=3),
    out("import numpy as np\nfrom sklearn.linear_model import Ridge, Lasso\nx = np.arange(10.0)\nX = np.c_[x, x]                 # the same column twice\ny = 2 * x\nprint(Ridge(alpha=0.1).fit(X, y).coef_.round(2))\nprint(Lasso(alpha=0.1).fit(X, y).coef_.round(2))",
        ["[1. 1.]\n[1.99 0.  ]", "[2. 0.]\n[1. 1.]", "[1. 1.]\n[1. 1.]", "[2. 2.]\n[2. 0.]"], 0,
        "Which penalty is cheaper: 1^2 + 1^2 or 2^2 + 0^2? And |1| + |1| or |2| + |0|?",
        "Ridge's squared penalty is smallest when the credit is SPLIT (1 + 1 = 2 < 4), so duplicates share it evenly. Lasso's absolute penalty is the same either way, and coordinate descent hands it all to the first column. So Lasso's choice among correlated features is arbitrary: don't read 'dropped' as 'useless'.",
        diagram="""
 coef     L2 penalty    L1 penalty
 [1, 1]   1 + 1 = 2     1 + 1 = 2
 [2, 0]   4 + 0 = 4     2 + 0 = 2
 Ridge prefers to split; Lasso doesn't care
""",
        topic="linear-regression", level=4),

    # ------------------------------------------------------------------ logistic-regression
    out("import numpy as np\nfrom sklearn.linear_model import LogisticRegression\nX = np.array([[1, 0], [2, 0], [0, 1], [0, 2]] * 3)\ny = [1, 1, 0, 0] * 3\nm = LogisticRegression().fit(X, y)\nprint(np.sign(m.coef_[0]).tolist())",
        ["[1.0, -1.0]", "[-1.0, 1.0]", "[1.0, 1.0]", "[0.0, 0.0]"], 0,
        "Feature 0 shows up in class 1 rows; feature 1 shows up in class 0 rows.",
        "A positive coefficient pushes the log-odds (and so the probability) towards class 1; a negative one pushes towards class 0. The sign is the first thing to check when sanity-testing a model.",
        topic="logistic-regression", level=2),
    out("from sklearn.linear_model import LogisticRegression\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 0, 0, 1, 1, 1]\nm = LogisticRegression().fit(X, y)\np = m.predict_proba([[1.5], [2.2]])[:, 1]\nprint(m.predict([[1.5], [2.2]]), (p >= 0.3).astype(int))",
        ["[0 0] [0 1]", "[0 0] [0 0]", "[0 1] [0 1]", "[1 1] [0 1]"], 0,
        "predict uses a fixed 0.5 cut-off on predict_proba.",
        "Both points have P(class 1) below 0.5, so predict says 0 for both. x = 1.5 has P of about 0.25 and x = 2.2 about 0.42, which passes a 0.3 threshold. Lowering the threshold catches more positives (higher recall, lower precision); pick it from the business cost, not the default.",
        diagram="""
 P(class 1):  x=1.5 -> 0.25    x=2.2 -> 0.42
 cut 0.5:          0                0
 cut 0.3:          0                1
""",
        topic="logistic-regression", level=2),
    out("from sklearn.linear_model import LogisticRegression\nX = [[0], [1], [5], [6], [10], [11]]\ny = ['dog', 'dog', 'cat', 'cat', 'ant', 'ant']\nm = LogisticRegression().fit(X, y)\nprint(m.classes_, m.predict_proba([[0]]).shape)",
        ["['ant' 'cat' 'dog'] (1, 3)", "['dog' 'cat' 'ant'] (1, 3)", "['ant' 'cat' 'dog'] (1, 1)", "['dog' 'cat' 'ant'] (3,)"], 0,
        "sklearn sorts the labels; it doesn't keep the order they first appeared in.",
        "classes_ is sorted, and predict_proba's columns follow classes_. Here column 0 is 'ant', not 'dog'. Always index columns via list(m.classes_).index('dog') instead of assuming an order.",
        diagram="""
 predict_proba columns follow m.classes_
   col 0    col 1    col 2
   'ant'    'cat'    'dog'
""",
        analogy="Like reading a response by array position when the API sorts keys: look things up by name, not by position.",
        topic="logistic-regression", level=2),
    out("import numpy as np\nfrom sklearn.linear_model import LogisticRegression\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 0, 0, 1, 1, 1]\nm = LogisticRegression().fit(X, y)\np = m.predict_proba(X)[:, 1]\nprint(np.allclose(m.decision_function(X), np.log(p / (1 - p))))",
        ["True", "False", "ValueError", "AttributeError"], 0,
        "decision_function returns w.x + b, before the sigmoid.",
        "decision_function gives the raw score w.x + b, which IS the log-odds. Applying the sigmoid to it gives predict_proba. Ranking by either gives the same order, which is why ROC AUC can use either.",
        diagram="""
 x --> w.x + b --> sigmoid --> P(class 1)
       (log-odds)              (probability)
       decision_function()     predict_proba()[:, 1]
""",
        topic="logistic-regression", level=3),
    out("from sklearn.linear_model import LogisticRegression\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 0, 0, 1, 1, 1]\nm = LogisticRegression().fit(X, y)\nw, b = m.coef_[0][0], m.intercept_[0]\nprint(round(float(-b / w), 2))",
        ["2.5", "0.5", "3.0", "0.0"], 0,
        "The boundary is where w*x + b = 0.",
        "P = 0.5 exactly where w*x + b = 0, i.e. x = -b / w. The data is symmetric around 2.5, so that's where the classes switch. In 2D the same equation gives a straight line.",
        topic="logistic-regression", level=3),
    mcq("A 3-class LogisticRegression is trained on 4 features in sklearn 1.6. What is the shape of coef_ and how are probabilities produced?",
        ["(3, 4): one weight vector per class, with a softmax over the 3 scores",
         "(1, 4): one weight vector for all classes, with a sigmoid on its score",
         "(4, 3): one weight vector per feature, with a softmax over the 4 scores",
         "(2, 4): one weight vector per class but the first, with a sigmoid on each"], 0,
        "Binary logistic regression has coef_ shape (1, n_features).",
        "With the default lbfgs solver, multiclass uses the multinomial (softmax) formulation: one score per class, softmax turns scores into probabilities. This is the same softmax that sits at the top of every LLM, just over 3 classes instead of 50,000 tokens.",
        topic="logistic-regression", level=3),
    mcq("Interview: 'Why are logistic regression's probabilities usually more trustworthy than those of Naive Bayes or an SVM?'",
        ["It minimises log loss, which rewards honest probabilities",
         "It maximises the margin, which pushes scores towards 0 and 1",
         "It assumes independent features, which keeps the evidence separate",
         "It passes scores through a sigmoid, which guarantees calibration"], 0,
        "What does the training loss reward?",
        "Log loss is a proper scoring rule: it is minimised only by predicting the true probability, so LR is pushed towards calibration. A sigmoid alone guarantees nothing. Naive Bayes double-counts evidence and SVMs optimise a margin, so both need CalibratedClassifierCV if you need real probabilities. Strong regularisation or a mis-specified model can still miscalibrate LR, so check a reliability curve.",
        topic="logistic-regression", level=4),

    # ------------------------------------------------------------------ knn
    out("from sklearn.neighbors import KNeighborsClassifier\nX = [[0], [1], [2], [8], [9]]\ny = [0, 0, 1, 1, 1]\nm = KNeighborsClassifier(n_neighbors=3).fit(X, y)\nprint(m.predict_proba([[1.2]]).round(2))",
        ["[[0.67 0.33]]", "[[0.33 0.67]]", "[[1. 0.]]", "[[0.4 0.6]]"], 0,
        "The 3 nearest points to 1.2 are 1, 2 and 0.",
        "Their labels are 0, 1, 0, so P(class 0) = 2/3 and P(class 1) = 1/3. kNN 'probabilities' are just vote shares among the k neighbours, so with k = 3 they can only be 0, 1/3, 2/3 or 1.",
        analogy="Like a poll of 3 people: the result can only be 0, 1/3, 2/3 or all of them.",
        topic="knn", level=1),
    out("from sklearn.neighbors import KNeighborsRegressor\nX = [[1], [2], [3], [10]]\ny = [10, 20, 30, 100]\nm = KNeighborsRegressor(n_neighbors=2).fit(X, y)\nprint(m.predict([[2.4], [50]]))",
        ["[25. 65.]", "[24. 500.]", "[20. 100.]", "[25. 100.]"], 0,
        "A kNN regressor averages the targets of the k nearest rows.",
        "x = 2.4: neighbours 2 and 3 give (20 + 30) / 2 = 25. x = 50: neighbours 10 and 3 give (100 + 30) / 2 = 65. Like trees, kNN can never predict outside the range of targets it has seen, so it can't extrapolate a trend.",
        diagram="""
 x:  1    2  2.4  3          10 ....... 50
 y: 10   20   ^  30         100          ^
        avg(20,30)=25      avg(30,100)=65
""",
        topic="knn", level=2),
    out("from sklearn.neighbors import KNeighborsClassifier\nX = [[0], [3], [3.2], [10]]\ny = [0, 1, 1, 0]\nfor w in ('uniform', 'distance'):\n    m = KNeighborsClassifier(n_neighbors=4, weights=w).fit(X, y)\n    print(w, m.predict([[2.9]]))",
        ["uniform [0]\ndistance [1]", "uniform [1]\ndistance [1]", "uniform [0]\ndistance [0]", "uniform [1]\ndistance [0]"], 0,
        "Uniform: a 2-2 tie. Distance: closer neighbours get louder votes.",
        "With 4 equal votes it's 2 vs 2, and sklearn breaks the tie towards the first class in classes_ (0). With weights='distance', 3 and 3.2 are almost on top of 2.9, so their 1/distance votes win easily. Distance weighting also makes the choice of k less sensitive.",
        diagram="""
 0 ........... 2.9 3 3.2 ........... 10
[0]             ?  [1][1]            [0]
 uniform: 2 vs 2 tie   distance: the 1s win
""",
        analogy="Like weighting opinions in an incident review by how close each engineer was to the failing service.",
        topic="knn", level=3),

    # ------------------------------------------------------------------ trees
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeClassifier\nrng = np.random.default_rng(0)\nX = np.c_[np.arange(20), rng.normal(size=20)]\ny = (X[:, 0] >= 10).astype(int)\nt = DecisionTreeClassifier(random_state=0).fit(X, y)\nprint(t.feature_importances_, t.get_depth())",
        ["[1. 0.] 1", "[0.5 0.5] 1", "[1. 0.] 2", "[0. 1.] 1"], 0,
        "The label is fully decided by one threshold on column 0.",
        "One split on column 0 (x <= 9.5) makes both children pure, so the tree stops at depth 1 and column 0 gets all the importance. The random column is never used. Importances always sum to 1.",
        topic="trees", level=2),
    mcq("How does a DecisionTreeRegressor (predicting a number) choose splits, and what does a leaf output?",
        ["It picks splits that most reduce squared error; a leaf outputs the mean target",
         "It picks splits that most reduce Gini impurity; a leaf outputs the commonest target",
         "It splits each feature at its median value; a leaf outputs the median target",
         "It picks splits that most reduce squared error; a leaf outputs a fitted line"], 0,
        "There are no classes to be 'pure' about.",
        "For regression, impurity = variance (criterion='squared_error'). Each leaf predicts the average of its training targets, which is why the prediction is a staircase.",
        topic="trees", level=2),
    out("def gini(a, b):\n    n = a + b\n    return 1 - (a / n) ** 2 - (b / n) ** 2\n# parent: 10 rows (5 yes, 5 no) -> left (4 yes, 1 no), right (1 yes, 4 no)\nchild = 0.5 * gini(4, 1) + 0.5 * gini(1, 4)\nprint(round(gini(5, 5) - child, 2))",
        ["0.18", "0.32", "0.5", "0.68"], 0,
        "Parent Gini is 0.5; each child is 1 - 0.8^2 - 0.2^2.",
        "Each child has Gini 1 - 0.64 - 0.04 = 0.32. Weighted by size (5/10 each) the children average 0.32, so the impurity decrease is 0.5 - 0.32 = 0.18. The tree computes this for every candidate threshold and keeps the biggest.",
        diagram="""
           [5 yes / 5 no]   gini 0.50
             /         \\
   [4 yes / 1 no]   [1 yes / 4 no]
     gini 0.32        gini 0.32
   decrease = 0.50 - (0.5*0.32 + 0.5*0.32) = 0.18
""",
        topic="trees", level=3),
    mcq("The true boundary between two classes is the diagonal line x1 = x2. Why does a single decision tree need many splits to approximate it?",
        ["Each split tests one feature, so a diagonal becomes a staircase of steps",
         "Each feature can be used only once, so the tree soon runs out of splits",
         "Each split needs scaled features, so a raw diagonal is hard to locate",
         "Each split must halve the rows, so the boundary moves a little at a time"], 0,
        "A split looks like 'x1 <= 3.2', never 'x1 - x2 <= 0'.",
        "Trees cut space into rectangles. A diagonal needs many small steps, which wastes depth and overfits. A linear model gets it in one line; or add the feature x1 - x2 and the tree needs one split.",
        analogy="Like drawing a diagonal line using only horizontal and vertical Lego bricks.",
        diagram="""
 x2 |      ____
    |   __|    B      true boundary: x1 = x2
    |__|               tree boundary: staircase
    |  A
    +----------- x1
""",
        topic="trees", level=3),
    mcq("You retrain a single decision tree after removing just 5 of 1,000 rows and the top split changes to a completely different feature. What does this show?",
        ["Trees have high variance: a small data change can flip an early split",
         "Trees have high bias: they are too simple to use the removed rows",
         "The 5 removed rows were outliers, and the first tree was wrong",
         "The top split is chosen at random, so it changes on every training run"], 0,
        "An early split decides everything below it.",
        "Greedy top-down splitting is unstable when two features give similar gains, and an early change cascades down the whole tree. Averaging many trees on resampled data (random forest) is exactly the fix for this instability.",
        analogy="Like a dependency resolver: bump one version and the whole lockfile can reshuffle.",
        topic="trees", level=3),
    mcq("On XOR data, every possible FIRST split gives zero impurity decrease, yet two levels of splits would classify perfectly. What does this reveal about tree learning?",
        ["It is greedy: requiring a gain at each split would stop it at the root",
         "It looks ahead: scoring pairs of splits lets it find the pattern at once",
         "It is linear: no number of splits can ever separate the XOR classes",
         "It is biased by Gini: with entropy the first split would show a clear gain"], 0,
        "The tree never asks 'which pair of splits is best?'.",
        "Finding the optimal tree is NP-hard, so CART picks the locally best split at each node. Interactions with no main effect fool greedy splitting, whichever impurity measure is used. sklearn's default (keep splitting) still finds XOR, but aggressive early stopping such as a positive min_impurity_decrease can hide it. Ensembles and deeper search soften the problem.",
        analogy="Like a greedy scheduler that always grabs the best next job and never considers the best pair of jobs.",
        topic="trees", level=4),

    # ------------------------------------------------------------------ ensembles
    out("from sklearn.ensemble import RandomForestClassifier\nrf = RandomForestClassifier(n_estimators=7, max_depth=2, random_state=0).fit([[0], [1], [2], [3]], [0, 0, 1, 1])\nprint(len(rf.estimators_), type(rf.estimators_[0]).__name__)",
        ["7 DecisionTreeClassifier", "1 RandomForestClassifier", "2 DecisionTreeClassifier", "7 RandomForestClassifier"], 0,
        "n_estimators = number of trees.",
        "A fitted forest keeps its individual trees in estimators_, each a normal DecisionTreeClassifier you can inspect or plot. The forest's prediction is the average of their predicted probabilities.",
        topic="ensembles", level=1),
    tf("Like a random forest, the trees inside a gradient boosting model can all be trained at the same time, in parallel.", False,
       "Tree 2 is fitted to the errors left by tree 1.",
       "Boosting is sequential: each tree needs the current predictions to know what's still wrong. Libraries parallelise the split search INSIDE each tree, but not across trees. Forests are embarrassingly parallel (n_jobs=-1).",
       analogy="Forest = N independent CI jobs run at once; boosting = a chain of patch releases, each built on the previous one.",
       topic="ensembles", level=2),
    mcq("VotingClassifier with voting='soft' vs voting='hard': what is the difference?",
        ["Soft averages predicted probabilities; hard counts predicted labels",
         "Hard averages predicted probabilities; soft counts predicted labels",
         "Soft weights models by their accuracy; hard weights them all equally",
         "Soft trains a final model on the outputs; hard takes the best model"], 0,
        "One counts votes, the other weighs confidence.",
        "Hard: 2 models say A, 1 says B -> A. Soft: if the B model is 99% sure and the A models are 51% sure, the average can pick B. Soft usually works better when the probabilities are reasonable. Ensembles help most when the members are good AND make different mistakes. Training a final model on the outputs is stacking.",
        analogy="Hard voting counts PR approvals; soft voting also weighs how sure each reviewer is.",
        topic="ensembles", level=3),
    mcq("Why does a random forest use deep, fully grown trees while gradient boosting typically uses shallow trees (depth 3-8)?",
        ["Forests average away variance; boosting removes bias step by step",
         "Forests remove bias step by step; boosting averages away variance",
         "Forests train trees in sequence; boosting trains them all in parallel",
         "Forests need pure leaves to vote; boosting can only store small trees"], 0,
        "Which kind of error can averaging many models reduce, and which can't it?",
        "Forests average many low-bias, high-variance trees. Averaging can't remove bias, so forest trees must be individually flexible. Boosting adds many weak, high-bias learners that each reduce bias a little; deep trees would fit noise within a few rounds. Tuning reflex: forest -> more trees, boosting -> depth, learning_rate and early stopping.",
        diagram="""
 Forest:   deep  deep  deep  -> average
           (low bias, high variance each)
           = less variance
 Boosting: stump -> +stump -> +stump -> sum
           (high bias each) = less bias
""",
        topic="ensembles", level=4),
    mcq("Why is it called GRADIENT boosting?",
        ["Each new tree is fitted to the negative gradient of the loss",
         "Each tree's thresholds are tuned by gradient descent on the loss",
         "Each tree gets a weight equal to the gradient of its accuracy",
         "Each new tree is trained on rows sorted by their gradient"], 0,
        "For squared error, the gradient of (y - f)^2 / 2 w.r.t. f is -(y - f).",
        "The gradient is taken with respect to the current predictions; for squared error its negative is just the residual. So boosting is gradient descent in 'function space': each tree is a step in the direction that lowers the loss most. Swap the loss (log loss, Huber, quantile) and the same recipe fits classification, robust or quantile regression.",
        topic="ensembles", level=4),
    tf("HistGradientBoostingClassifier turns early stopping on automatically (early_stopping='auto') when the training set has more than 10,000 samples.", True,
       "Check the default of early_stopping.",
       "With 'auto', it holds out validation_fraction (default 10%) and stops when the score hasn't improved for n_iter_no_change rounds, but only if n_samples > 10,000. On smaller data set early_stopping=True yourself, or max_iter is all you get.",
       topic="ensembles", level=4),

    # ------------------------------------------------------------------ svm
    mcq("What does SVC.decision_function(x) return for a binary problem?",
        ["A signed score: which side of the boundary, and how far from it",
         "A probability between 0 and 1 that the point is in class 1",
         "The predicted class label, written as -1 or +1 for each point",
         "The distance to the nearest support vector, always positive"], 0,
        "Zero means 'exactly on the boundary'.",
        "Positive = class 1 side, negative = class 0 side, bigger magnitude = further from the boundary. You can rank or threshold it (ROC AUC works), but it isn't calibrated.",
        topic="svm", level=2),
    out("from sklearn.svm import SVC\nX = [[0], [1], [2], [8], [9], [10]]\ny = [0, 0, 0, 1, 1, 1]\ns = SVC().fit(X, y)\nprint(s.predict([[3]]))\nprint(s.predict_proba([[3]]))",
        ["[0]\nAttributeError", "[0]\n[[0.9 0.1]]", "AttributeError", "[1]\nAttributeError"], 0,
        "SVC's default is probability=False.",
        "predict works, but predict_proba isn't available unless you build SVC(probability=True), which fits an extra internal cross-validated calibration (slower, and can disagree slightly with predict). For scores, use decision_function.",
        topic="svm", level=3),
    out("import numpy as np\nfrom sklearn.svm import SVC\nrng = np.random.default_rng(0)\nX = rng.normal(size=(60, 2)); y = rng.integers(0, 2, 60)   # random labels\nfor g in (0.1, 100):\n    print(g, SVC(gamma=g).fit(X, y).score(X, y))",
        ["0.1 0.5333333333333333\n100 1.0", "0.1 1.0\n100 0.5333333333333333", "0.1 0.5\n100 0.5", "0.1 1.0\n100 1.0"], 0,
        "Huge gamma: each training point gets its own tiny bubble of influence.",
        "With gamma = 100 the RBF kernel is so local that the boundary wraps around each point, memorising even random labels (training accuracy 1.0). gamma = 0.1 gives a smooth boundary that can't fit noise. Tune gamma and C together with cross-validation.",
        analogy="High gamma is like a cache keyed on exact requests: perfect on what it has seen, no help for anything new.",
        diagram="""
 low gamma:   wide, smooth bumps   -> simple boundary
 high gamma:  a spike per point    -> memorises noise
""",
        topic="svm", level=3),
    out("import numpy as np\nfrom sklearn.svm import SVC\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nrng = np.random.default_rng(0)\nX = rng.normal(size=(200, 2)); y = (X[:, 0] > 0).astype(int)   # only col 0 matters\nX = X * [1, 10_000]                 # col 1 is noise in huge units\nXtr, Xte, ytr, yte = X[:150], X[150:], y[:150], y[150:]\nprint(round(SVC().fit(Xtr, ytr).score(Xte, yte), 2),\n      round(make_pipeline(StandardScaler(), SVC()).fit(Xtr, ytr).score(Xte, yte), 2))",
        ["0.42 0.96", "0.96 0.96", "0.96 0.42", "0.5 0.5"], 0,
        "The RBF kernel measures distance. Which column dominates it?",
        "Unscaled, the huge noise column swamps the distances, so the SVM can't see the useful column: worse than a coin flip. Standardising inside the pipeline gives 0.96. Same data, same model; only the preprocessing changed.",
        topic="svm", level=3),
    mcq("LinearSVC vs SVC(kernel='linear'): why do people pick LinearSVC for large data?",
        ["LinearSVC's solver scales roughly linearly with rows; SVC's scales much worse",
         "LinearSVC's solver works on a random sample of rows; SVC's needs all of them",
         "LinearSVC stores the kernel matrix on disk; SVC has to keep it all in memory",
         "LinearSVC gives exactly the same coefficients; SVC only adds probabilities"], 0,
        "One is a kernel solver used with a linear kernel.",
        "LinearSVC uses liblinear, while SVC is built on libsvm's kernel machinery. Both give a linear boundary, but LinearSVC is far faster for many rows or sparse text features. They aren't identical: LinearSVC defaults to the squared hinge loss and penalises the intercept, so coefficients differ a little.",
        topic="svm", level=3),
    out("import numpy as np\nfrom sklearn.svm import SVC\nX = [[0, 0], [1, 1], [2, 2], [4, 4], [5, 5], [6, 6]]\ny = [0, 0, 0, 1, 1, 1]\nw = SVC(kernel='linear', C=1000).fit(X, y).coef_[0]\nprint(round(float(2 / np.linalg.norm(w)), 2))",
        ["2.83", "1.41", "4.0", "2.0"], 0,
        "The margin width of a linear SVM is 2 / ||w||.",
        "The support vectors (2, 2) and (4, 4) are sqrt(8) = 2.83 apart, and with a near-hard margin the street spans exactly that gap. Maximising the margin is the same as minimising ||w||, which is why the SVM objective is ||w||^2 plus a C-weighted error term.",
        diagram="""
  (2,2) [x]  |      |      |  [o] (4,4)
             |<---- 2/||w|| ---->|
          margin    boundary    margin
""",
        topic="svm", level=4),
    mcq("Hinge loss (SVM) vs log loss (logistic regression): which statement is correct?",
        ["Points correct and beyond the margin add zero hinge loss but some log loss",
         "Points correct and beyond the margin add zero log loss but some hinge loss",
         "Points correct and beyond the margin add the same amount to both losses",
         "Points on the wrong side add a constant hinge loss, however far they are"], 0,
        "hinge = max(0, 1 - y * score).",
        "Once y * score >= 1, hinge loss is flat at 0, so only the points on or inside the margin (support vectors) shape the SVM. Log loss never reaches exactly 0, so far-away points still nudge LR and it yields probabilities. On the wrong side, hinge loss grows with the distance. In practice the two boundaries are often similar.",
        diagram="""
 loss
   |\\
   | \\  hinge: hits 0 at margin, stays 0
   |  \\___________
   |   ~~--___      log loss: never quite 0
   +----------+----------- y * score
              1
""",
        topic="svm", level=4),

    # ------------------------------------------------------------------ naive-bayes
    fill("In Bayes' rule, P(spam) before looking at any words in the email is called the ____ probability.", "prior",
         "It comes before the evidence.",
         "posterior is proportional to prior x likelihood: start from how common spam is (the prior), then update with how likely these words are in spam (the likelihood). sklearn stores the learned priors in class_log_prior_ / class_prior_.",
         analogy="Like a bug-triage guess: '30% of tickets are network issues' is the prior; reading the stack trace updates it.",
         topic="naive-bayes", level=1),
    out("# 'refund' appeared 0 times in spam; spam has 10 words total; vocabulary = 5 words\ncount, total, vocab, alpha = 0, 10, 5, 1\nprint(round((count + alpha) / (total + alpha * vocab), 3))",
        ["0.067", "0.0", "0.1", "0.2"], 0,
        "Laplace smoothing adds alpha to every word's count, so the denominator grows by alpha * vocab.",
        "(0 + 1) / (10 + 5) = 0.067. The unseen word gets a small, non-zero probability instead of 0, so one new word can't wipe out all the other evidence.",
        diagram="""
 P(word | spam) = (count + alpha) / (total + alpha * vocab)
                = (0 + 1) / (10 + 1 * 5) = 1/15
""",
        topic="naive-bayes", level=2),
    mcq("Why do Naive Bayes implementations add log-probabilities instead of multiplying probabilities?",
        ["Products of many small numbers underflow to 0; sums of logs don't",
         "Products of many small numbers overflow to infinity; sums of logs don't",
         "Products assume independent words; sums of logs drop that assumption",
         "Products give uncalibrated scores; sums of logs give calibrated ones"], 0,
        "0.001 multiplied by itself 300 times is 1e-900.",
        "float64 can't represent numbers below about 1e-308 at full precision, so long products become exactly 0 and every class ties. log(a * b) = log a + log b, and log is increasing, so the winning class stays the same. The same trick shows up as log-softmax and log-likelihoods in deep learning.",
        topic="naive-bayes", level=3),
    out("import numpy as np\nfrom sklearn.naive_bayes import MultinomialNB\nX = np.array([[1.0, -0.5], [0.2, 0.3]])   # e.g. standardised features\nMultinomialNB().fit(X, [0, 1])",
        ["ValueError", "TypeError", "", "AttributeError"], 0,
        "MultinomialNB models counts. Can a count be negative?",
        "It raises ValueError ('Negative values in data passed to MultinomialNB'). A StandardScaler before MultinomialNB is a classic pipeline bug. Feed it counts or TF-IDF, or use GaussianNB for continuous features.",
        topic="naive-bayes", level=3),
    out("import numpy as np\nfrom sklearn.naive_bayes import GaussianNB\nrng = np.random.default_rng(0)\nx = np.r_[rng.normal(0, 1, 50), rng.normal(1, 1, 50)].reshape(-1, 1)\ny = np.r_[np.zeros(50), np.ones(50)]\nfor copies in (1, 10):\n    X = np.repeat(x, copies, axis=1)          # same feature repeated\n    p = GaussianNB().fit(X, y).predict_proba(np.full((1, copies), 1.0))[0, 1]\n    print(copies, round(float(p), 2))",
        ["1 0.59\n10 0.97", "1 0.59\n10 0.59", "1 0.97\n10 0.59", "1 0.5\n10 0.5"], 0,
        "Naive Bayes treats each copy as independent new evidence.",
        "Ten copies of one feature are multiplied in ten times, so mild evidence (0.59) becomes near-certainty (0.97) with no new information. This is exactly why NB is over-confident on correlated features like overlapping n-grams.",
        diagram="""
 1 copy:    e                  -> 0.59
 10 copies: e * e * ... * e    -> 0.97
 same information, counted ten times
""",
        topic="naive-bayes", level=4),

    # ------------------------------------------------------------------ kmeans
    mcq("What does one iteration of k-means do?",
        ["Assign points to the nearest centre, then move each centre to their mean",
         "Merge the two closest clusters, then recompute the distances between them",
         "Split the biggest cluster in two, then assign its points to the halves",
         "Pick k new random centres, then keep them if the clusters look tighter"], 0,
        "Two steps, repeated until nothing changes.",
        "Assign, update, repeat. Each step can only lower the inertia, so the algorithm always converges, though possibly to a local optimum. (Merging closest clusters is hierarchical clustering.)",
        diagram="""
 1. assign:  o o o  (C1)      x x x  (C2)
             each point -> nearest centre
 2. update:  C1 = mean of o's, C2 = mean of x's
 3. repeat until assignments stop changing
""",
        topic="kmeans", level=1),
    fill("After KMeans.fit, the coordinates of the k centres are stored in the attribute ____.", "cluster_centers_",
         "Trailing underscore, plural.",
         "km.cluster_centers_ has shape (k, n_features); km.labels_ gives each training row's cluster and km.inertia_ the total squared distance.",
         topic="kmeans", level=1),
    out("from sklearn.cluster import KMeans\nX = [[1, 1], [1, 2], [9, 9], [9, 8]]\nkm = KMeans(n_clusters=2, n_init=10, random_state=0).fit(X)\nprint(km.predict([[2, 1]])[0] == km.labels_[0], km.predict([[8, 9]])[0] == km.labels_[0])",
        ["True False", "False True", "True True", "False False"], 0,
        "predict sends a new point to its nearest learned centre.",
        "(2, 1) is closest to the centre of the [1, 1]/[1, 2] group, so it gets the same label as row 0; (8, 9) joins the other group. Comparing to labels_[0] avoids depending on which cluster happened to be called 0.",
        topic="kmeans", level=2),
    out("import numpy as np\nfrom sklearn.cluster import KMeans\n# customers: [age, yearly spend in rupees]\nX = np.array([[20, 50_000], [22, 90_000], [60, 52_000], [62, 88_000]])\nprint(KMeans(n_clusters=2, n_init=10, random_state=0).fit(X).labels_)",
        ["[0 1 0 1]", "[0 0 1 1]", "[0 0 0 1]", "[1 1 1 1]"], 0,
        "Age gaps are about 40; spend gaps are about 40,000.",
        "Without scaling, spend dominates the distance, so k-means groups low spenders vs high spenders and ignores the obvious young/old split. Standardise first (or choose weights on purpose): the scaling you pick decides what 'similar' means.",
        analogy="Like ranking servers by 'CPU percent + free RAM in bytes': the bytes decide everything.",
        topic="kmeans", level=3),
    out("from sklearn.datasets import make_blobs\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score\nX, _ = make_blobs(n_samples=150, centers=3, random_state=0)\nscores = {k: silhouette_score(X, KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X)) for k in (2, 3, 4, 5)}\nprint(max(scores, key=scores.get))",
        ["3", "5", "2", "4"], 0,
        "Unlike inertia, silhouette does NOT keep improving as k grows.",
        "Silhouette compares each point's distance to its own cluster vs the nearest other cluster (from -1 to 1). It peaks at the natural number of groups, here the 3 generated blobs. Inertia would just keep falling towards k = n.",
        diagram="""
 s(i) = (b - a) / max(a, b)
   a = mean distance to my own cluster
   b = mean distance to the nearest other cluster
 s near 1: well placed   s near 0: on a border
""",
        topic="kmeans", level=3),
    out("from sklearn.datasets import make_moons\nfrom sklearn.cluster import KMeans, DBSCAN\nfrom sklearn.metrics import adjusted_rand_score\nX, y = make_moons(n_samples=200, noise=0.05, random_state=0)\nkm = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(X)\ndb = DBSCAN(eps=0.3).fit_predict(X)\nprint(adjusted_rand_score(y, km) > 0.9, adjusted_rand_score(y, db) > 0.9)",
        ["False True", "True False", "True True", "False False"], 0,
        "k-means draws a straight boundary between two centres.",
        "Two interlocking crescents can't be split by a straight line, so k-means cuts each moon in half. DBSCAN grows clusters through dense neighbourhoods and follows the curved shapes. Choose the clusterer from the cluster SHAPE you expect.",
        diagram="""
   k-means cut:       |
     .-~~-.           |
    /      \\    .-~~-.|
            \\  /      |\\
             '-'      |
   straight line splits each moon in half
""",
        topic="kmeans", level=4),
    mcq("Customer data forms elongated, overlapping, different-sized groups, and you want a probability of belonging to each segment. Which is a better fit than k-means?",
        ["A Gaussian mixture model",
         "k-means with a larger n_init",
         "k-means on scaled features",
         "DBSCAN with a small radius"], 0,
        "k-means gives each point exactly one round cluster.",
        "k-means = hard assignment + spherical, equal-ish clusters (it's a special case of a GMM), and neither scaling nor more restarts gives it probabilities. GaussianMixture learns a covariance per cluster, so clusters can be elliptical with their own size, and gives predict_proba. DBSCAN also assigns each point to one cluster or to noise. Pick the number of components with BIC.",
        analogy="k-means gives every ticket exactly one owner; a mixture model gives percentage ownership.",
        topic="kmeans", level=4),

    # ------------------------------------------------------------------ pca
    out("import numpy as np\nfrom sklearn.decomposition import PCA\nrng = np.random.default_rng(0)\na = rng.normal(size=300)\nX = np.c_[a, a + 0.1 * rng.normal(size=300), rng.normal(size=300)]\nprint(np.cumsum(PCA().fit(X).explained_variance_ratio_).round(2))",
        ["[0.71 1.   1.  ]", "[0.33 0.67 1.  ]", "[1. 1. 1.]", "[0.5 0.75 1.  ]"], 0,
        "Two of the three columns are near-copies; the third is independent.",
        "The near-duplicate pair collapses into one strong component (about 71% of the variance) and the independent column into a second; together they hold ~100%, so the third component is almost pure noise. A cumulative curve like this tells you how many components to keep.",
        topic="pca", level=2),
    tf("sklearn's PCA subtracts the mean of each feature automatically, but it does NOT divide by the standard deviation.", True,
       "Centring is part of the algorithm; scaling is a choice.",
       "PCA always centres, so you don't need to. Scaling to unit variance is a modelling decision you make with StandardScaler first (in a Pipeline). Forgetting it lets large-unit features hijack the first component.",
       topic="pca", level=3),
    mcq("After Z = PCA(n_components=2).fit(X).transform(X) on 5 features, what does pca.inverse_transform(Z) return?",
        ["An approximation of X in the original 5 features",
         "An exact copy of X in the original 5 features",
         "The 2 component directions, one row for each",
         "The 3 dropped components, one column for each"], 0,
        "You threw away 3 directions of information.",
        "Mapping back gives a 'compressed and decompressed' X, missing whatever the dropped 3 components held. The reconstruction error is a handy anomaly score: rows that don't fit the main patterns reconstruct badly.",
        analogy="Like a lossy JPEG: you get the picture back, minus the fine detail the compression dropped.",
        topic="pca", level=3),
    mcq("You want to plot 768-dimensional sentence embeddings in 2D to see if topics form groups. PCA vs t-SNE/UMAP?",
        ["PCA keeps the global spread; t-SNE/UMAP show local groups more clearly",
         "PCA shows local groups more clearly; t-SNE/UMAP keep the global spread",
         "PCA needs topic labels to draw groups; t-SNE/UMAP work without labels",
         "PCA distorts the gaps between groups; t-SNE/UMAP keep them to scale"], 0,
        "One keeps big-picture variance, the others keep 'who is near whom'.",
        "PCA is fast and linear but often blurs groups; t-SNE/UMAP preserve local neighbourhoods. Common recipe: PCA to ~50 dims first (speed, denoise), then UMAP or t-SNE to 2D for the picture. Treat the plot as a sketch: cluster sizes and gaps in t-SNE are not trustworthy measurements.",
        topic="pca", level=3),
    out("import numpy as np\nfrom sklearn.decomposition import PCA\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.pipeline import make_pipeline\nrng = np.random.default_rng(0)\ny = rng.integers(0, 2, 400)\nX = np.c_[rng.normal(0, 10, 400), y + rng.normal(0, 0.1, 400)]  # big noise, small signal\nfull = LogisticRegression().fit(X[:300], y[:300]).score(X[300:], y[300:])\npca = make_pipeline(PCA(n_components=1), LogisticRegression()).fit(X[:300], y[:300]).score(X[300:], y[300:])\nprint(round(full, 1), round(pca, 1))",
        ["1.0 0.6", "1.0 1.0", "0.6 1.0", "0.5 0.5"], 0,
        "Which column has the bigger variance, and which one carries the label?",
        "Column 0 is high-variance noise; column 1 is low-variance but perfectly predictive. PCA(1) keeps the noisy column (it has more variance) and throws away the signal, so accuracy collapses from 1.0 to about chance. PCA is blind to labels.",
        diagram="""
 col 0: variance ~100, pure noise     <- PCA keeps this
 col 1: variance ~0.25, = label       <- PCA drops this
""",
        topic="pca", level=4),

    # ------------------------------------------------------------------ choosing
    mcq("Product asks you to group 20,000 unlabelled support tickets into themes. What is a sensible classic-ML approach?",
        ["Embed each ticket, cluster with k-means, then read samples per cluster",
         "Embed each ticket, train a logistic regression, then read its classes",
         "Count the words in each ticket, then fit a linear regression on length",
         "Sort the tickets by date, then cut them into equal-sized theme groups"], 0,
        "No labels -> unsupervised.",
        "Without labels you can't train a classifier. Embeddings or TF-IDF vectors + k-means (try several k, check silhouette, read examples) gives themes quickly. Once themes are named and labelled, a supervised classifier can route new tickets.",
        analogy="Like grouping error logs by stack-trace similarity before anyone has named the bugs.",
        topic="choosing", level=2),
    mcq("As an AI engineer, when is a classic model (e.g. gradient boosting) a better choice than calling an LLM?",
        ["High-volume predictions from structured tables, such as churn or fraud",
         "Free-form questions that need a written answer, such as support chat",
         "Summaries of long documents, such as contracts or meeting transcripts",
         "New text tasks with no labelled examples, such as a one-off tagging job"], 0,
        "Think latency, cost per call and the shape of the data.",
        "An LLM call costs money and often hundreds of milliseconds per prediction, and isn't built for numeric columns. A boosted tree scores a row in a tiny fraction of that, is easier to evaluate and is usually more accurate on tables. Real systems mix both: LLMs for unstructured text, classic models for tables, sometimes LLM-extracted features feeding a classic model.",
        analogy="Like using a regex vs a full NLP service: pick the lightest tool that solves the problem reliably.",
        topic="choosing", level=2),
    mcq("A discount only increases sales on weekends (no effect on weekdays). Why might a tree model find this when a plain linear model doesn't?",
        ["A tree can split on weekend, then on discount; a linear model adds effects",
         "A tree can use yes/no features; a linear model accepts only numeric ones",
         "A tree gives each feature one fixed effect; a linear model lets it vary",
         "A tree ignores the weekday rows; a linear model has to fit all of them"], 0,
        "In a linear model, each feature's effect is the same whatever the others are.",
        "y = w1*discount + w2*weekend can't express 'discount matters only on weekends'. Add the product term discount x weekend, or use trees/boosting, which find such interactions by splitting one feature inside another.",
        analogy="Like a feature flag that only matters for one tenant: it needs a nested if, not a global setting.",
        diagram="""
            weekend?
           /        \\
         no          yes
        sales=100    discount?
                     /      \\
                   no        yes
                sales=110  sales=160
""",
        topic="choosing", level=3),
    mcq("A credit model must never LOWER someone's score when their income goes up (a regulatory and sanity requirement). How do you enforce that with gradient boosting?",
        ["Set a monotonic constraint on the income feature",
         "Use shallower trees so that the effect is smooth",
         "Standardise income so that its effect is linear",
         "Give the high-income rows a larger sample weight"], 0,
        "Boosted trees can be told the allowed direction of a feature's effect.",
        "Unconstrained trees may learn bumpy, non-monotonic effects from noise, which are hard to defend. Monotonic constraints (monotonic_cst in HistGradientBoosting, monotone_constraints in LightGBM/XGBoost) restrict the splits so predictions only move in the declared direction, usually at a tiny accuracy cost and a big trust gain. Scaling doesn't change what a tree can learn.  Shallower trees are simpler, but nothing stops them from stepping down.",
        analogy="Like enforcing a business rule as a database constraint instead of hoping every code path respects it.",
        topic="choosing", level=4),

    # ------------------------------------------------------------------ interpretability
    out("from sklearn.tree import DecisionTreeClassifier, export_text\nX = [[25, 2], [30, 9], [45, 3], [50, 8], [60, 9], [35, 1]]   # [age, income_lakh]\ny = [0, 1, 0, 1, 1, 0]                                     # 1 = approved\nt = DecisionTreeClassifier(random_state=0).fit(X, y)\nprint(export_text(t, feature_names=['age', 'income']))",
        ["|--- income <= 5.50\n|   |--- class: 0\n|--- income >  5.50\n|   |--- class: 1",
         "|--- age <= 40.00\n|   |--- class: 0\n|--- age >  40.00\n|   |--- class: 1",
         "|--- income <= 5.50\n|   |--- age <= 40.00\n|   |   |--- class: 0\n|   |--- age >  40.00\n|   |   |--- class: 1\n|--- income >  5.50\n|   |--- class: 1",
         "|--- income <= 5.50\n|   |--- class: 1\n|--- income >  5.50\n|   |--- class: 0"], 0,
        "Look at the label column next to each feature: which one alone separates approved from rejected?",
        "Every approved row has income 8-9 and every rejected row 1-3, so one income split makes both sides pure and the tree stops; age never appears. export_text prints the model as if/else rules, which shows at a glance which features it uses (and which it ignores).",
        analogy="A shallow tree is literally an if/else block you could code-review.",
        topic="interpretability", level=2),
    mcq("A loan officer asks 'why was THIS applicant rejected?', while the risk team asks 'which features does the model rely on overall?'. Which tools fit?",
        ["Officer: SHAP values for that row; team: permutation importance",
         "Officer: permutation importance; team: SHAP values for one row",
         "Officer: the model's accuracy; team: the model's confusion matrix",
         "Officer: a partial dependence plot; team: the applicant's score"], 0,
        "One question is about one row, the other about all rows.",
        "Local explanations break down one prediction; global explanations summarise reliance across the dataset. Averaging absolute SHAP values over many rows turns local into global, so mean |SHAP| would also serve the risk team.",
        topic="interpretability", level=2),
    out("import numpy as np\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.preprocessing import StandardScaler\nrng = np.random.default_rng(0)\nsize_m2 = rng.uniform(50, 200, 100); rooms = rng.integers(1, 6, 100)\nprice = 2 * size_m2 + 30 * rooms + rng.normal(0, 5, 100)\nX = np.c_[size_m2, rooms]\nprint(LinearRegression().fit(X, price).coef_.round(0), LinearRegression().fit(StandardScaler().fit_transform(X), price).coef_.round(0))",
        ["[ 2. 30.] [91. 44.]", "[ 2. 30.] [ 2. 30.]", "[91. 44.] [ 2. 30.]", "[30.  2.] [44. 91.]"], 0,
        "Raw coefficients are 'per square metre' and 'per room'. Standardised ones are 'per standard deviation'.",
        "Raw, rooms (30) looks 15x more important than size (2). But size varies over 150 m^2 while rooms vary by ~4, so per standard deviation size moves price about twice as much (91 vs 44). Compare standardised coefficients, or use permutation importance.",
        analogy="Like comparing two salaries by their raw numbers when one is in rupees and the other in dollars.",
        topic="interpretability", level=3),
    out("import numpy as np\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.inspection import permutation_importance\nrng = np.random.default_rng(0)\nX = rng.normal(size=(300, 3))\ny = (X[:, 2] > 0).astype(int)          # only column 2 matters\nrf = RandomForestClassifier(random_state=0).fit(X[:200], y[:200])\nr = permutation_importance(rf, X[200:], y[200:], n_repeats=5, random_state=0)\nprint(int(r.importances_mean.argmax()), r.importances_mean.round(2).tolist())",
        ["2 [0.0, 0.0, 0.49]", "0 [0.49, 0.0, 0.0]", "2 [0.33, 0.33, 0.33]", "2 [0.0, 0.0, 1.0]"], 0,
        "Shuffle a column on held-out data and measure the accuracy drop.",
        "Shuffling column 2 drops accuracy by about 0.49 (from ~1.0 to coin-flip ~0.5); shuffling the noise columns changes nothing. Computed on held-out rows, it measures what the model really needs to generalise, not what it used to fit training noise.",
        topic="interpretability", level=3),
    mcq("A partial dependence plot (PDP) for 'age' is flat, yet SHAP shows age matters a lot for individual customers. How can both be true?",
        ["The PDP shows an average, where opposite effects in two groups cancel out",
         "The PDP shows single rows, where the effect of one feature is too small to see",
         "SHAP shows the effect on the training loss, which is not the prediction",
         "SHAP shows correlation with the label, even for features the model ignores"], 0,
        "What does a PDP do with the separate curves of all the rows?",
        "PDPs hide heterogeneous effects and can mislead when features are correlated (they average over unrealistic combinations). ICE curves (one line per row) or SHAP dependence plots reveal the split.",
        analogy="Like an average latency chart that stays flat because one region got faster while another got slower.",
        diagram="""
 risk |  group A  /
      |         /
      |-------x--------  PDP (average) = flat
      |         \\
      |  group B  \\
      +------------------ age
""",
        topic="interpretability", level=4),
    mcq("City is one-hot encoded with drop='first' (categories BLR, DEL, MUM; BLR is dropped). The logistic coefficient for city_MUM is 0.4. What does it mean?",
        ["MUM multiplies the odds by e^0.4 = 1.49 compared with BLR",
         "MUM multiplies the odds by e^0.4 = 1.49 compared with DEL",
         "MUM raises the probability by 0.4 compared with BLR",
         "MUM multiplies the odds by 0.4 compared with an average city"], 0,
        "With a dropped column, every coefficient is measured against the missing category.",
        "The dropped category, BLR, becomes the reference point, with the other features held fixed. Change the baseline and the coefficients change, even though an unregularised model's predictions don't. State the baseline whenever you report categorical coefficients.",
        topic="interpretability", level=4),

    # ------------------------------------------------------------------ sklearn-api
    fill("KNeighborsClassifier() with no arguments uses n_neighbors = ____.", "5",
         "A small odd number.",
         "The default k is 5. Defaults are a starting point, not a recommendation: tune k with cross-validation on your data. model.get_params() lists every default.",
         topic="sklearn-api", level=1),
    mcq("You write a custom sklearn transformer whose __init__ does self.cols = [c.lower() for c in cols]. Grid search then behaves strangely. Why?",
        ["__init__ must store its arguments unchanged, because clone reads them back",
         "__init__ must call fit itself, because clone copies only fitted estimators",
         "__init__ must accept X and y, because clone passes the training fold to it",
         "__init__ must not take any lists, because clone can copy only single numbers"], 0,
        "clone rebuilds an estimator from get_params().",
        "The contract: __init__ only assigns parameters as passed (no logic), because get_params, set_params and clone rely on those attributes. Validate or transform them in fit, where learned state goes into attributes ending in _. Break it and clone either raises or silently produces a differently configured object in each CV fold.",
        analogy="Like a React component's props: keep them exactly as passed and derive state somewhere else.",
        topic="sklearn-api", level=4),

    # ------------------------------------------------------------------ round 2, extra depth
    mcq("You run kNN on [age (standardised), income (standardised), city one-hot over 30 cities]. What subtle problem remains even after scaling?",
        ["The 30 city columns can swamp the numeric ones: their weight needs choosing",
         "The 30 city columns are mostly zeros, so they never affect any distance",
         "The city columns need no attention: distances are fair once ages are scaled",
         "The city columns make near cities look close, so geography is counted twice"], 0,
        "Scaling fixes units, not how much each GROUP of columns should matter.",
        "Any two different cities are always sqrt(2) apart. Close neighbours differ by far less than that in standardised age and income, so a city mismatch can outweigh both and nearly all of the neighbours come from the same city. The encoding also makes near cities look no closer than distant ones. Distance is a design decision: which columns count, and how much. Options: down-weight the one-hot block, use a mixed-type distance, or learn embeddings and search those. Validate the choice with CV, not intuition.",
        topic="knn", level=4),
    out("from sklearn.svm import SVC\nX = [[0], [1], [5], [6], [10], [11], [15], [16]]\ny = [0, 0, 1, 1, 2, 2, 3, 3]\ns = SVC(decision_function_shape='ovo').fit(X, y)\nprint(s.decision_function([[3]]).shape, SVC().fit(X, y).decision_function([[3]]).shape)",
        ["(1, 6) (1, 4)", "(1, 4) (1, 4)", "(1, 6) (1, 6)", "(1, 3) (1, 4)"], 0,
        "A binary SVM is trained for every PAIR of classes.",
        "SVC always trains one-vs-one internally: 4 * 3 / 2 = 6 pairwise classifiers. The default decision_function_shape='ovr' just aggregates those 6 into one score per class (4 columns). With 100 classes that's 4,950 SVMs, another reason kernel SVMs scale badly.",
        topic="svm", level=3),
    mcq("You need to reduce a 100,000-column sparse TF-IDF matrix to 300 dimensions. Why is TruncatedSVD the usual tool rather than classic PCA?",
        ["Classic PCA centres each column, which would make the sparse matrix dense",
         "Classic PCA drops each zero entry, which would remove most of the words",
         "Classic PCA needs class labels, which a TF-IDF matrix doesn't contain",
         "Classic PCA returns sparse components, which later models can't accept"], 0,
        "Subtracting a non-zero mean from a zero entry gives a non-zero entry.",
        "A TF-IDF matrix is mostly zeros, stored cheaply. Centring fills every cell and can blow up memory. TruncatedSVD computes the top singular vectors without centring, which is classic latent semantic analysis (LSA). Recent sklearn versions can run PCA on sparse input with some solvers via implicit centring, but TruncatedSVD remains the standard choice.",
        analogy="Like a sparse database column: storing 'everything minus the average' forces you to materialise every NULL.",
        topic="pca", level=4),
    mcq("A text classifier has one huge class and several small ones, and MultinomialNB keeps favouring the big class. Which sklearn Naive Bayes variant is designed for this situation?",
        ["ComplementNB, which learns from all the other classes' documents",
         "GaussianNB, which fits a bell curve to each word's counts",
         "BernoulliNB, which records only whether each word is present",
         "CategoricalNB, which treats each document as one category"], 0,
        "Small classes have few documents to estimate word probabilities from.",
        "ComplementNB learns from the complement of each class, so even a small class gets weights estimated from plenty of text. It often beats MultinomialNB on imbalanced text tasks and is just as fast. Still compare against logistic regression on the same CV splits.",
        topic="naive-bayes", level=4),
    mcq("LightGBM grows trees leaf-wise (always split the single leaf with the biggest loss reduction) instead of level-wise. What is the practical consequence?",
        ["Lower training loss for the same leaves, but deep trees that can overfit",
         "Higher training loss for the same leaves, but trees that can't overfit",
         "The same training loss for the same leaves, but perfectly balanced trees",
         "Lower training loss for the same leaves, but only if every tree is a stump"], 0,
        "Best-first growth spends its leaf budget where the loss drops most.",
        "Level-wise growth (classic GBM/XGBoost default) expands every node at a depth before going deeper. Leaf-wise growth chases the biggest gains, which is efficient but can carve one branch very deep, a risk on small data. num_leaves is the main capacity knob in LightGBM, helped by min_child_samples and max_depth.",
        diagram="""
 level-wise:        o              leaf-wise:      o
                  /   \\                          /   \\
                 o     o                        o     o
                / \\   / \\                            / \\
               o   o o   o                          o   o
                                                       / \\
                                                      o   o
""",
        topic="ensembles", level=4),
    mcq("Clustering 50 million embedding vectors with sklearn's KMeans is too slow. What is the standard sklearn alternative and its trade-off?",
        ["MiniBatchKMeans: much faster, for slightly worse inertia",
         "MiniBatchKMeans: much faster, with exactly the same inertia",
         "KMeans with n_init=100: slower per run, but fewer iterations",
         "AgglomerativeClustering: faster, but it needs labelled rows"], 0,
        "Do you need every row to move the centres each step?",
        "Each full k-means iteration touches every row. MiniBatchKMeans updates the centres from small random batches, a noisy but cheap estimate of the update that is also lighter on memory, like SGD vs full-batch gradient descent. Check that the clusters are stable on a sample before trusting them.",
        analogy="Like estimating an average API latency from a sample of requests instead of scanning every log line.",
        topic="kmeans", level=3),
]
