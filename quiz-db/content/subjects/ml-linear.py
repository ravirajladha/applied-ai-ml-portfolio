from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-linear"

TOPICS = [
    ("least-squares", "The least-squares fit and the normal equation"),
    ("gd-regression", "Gradient descent for regression"),
    ("residuals", "Assumptions and residuals"),
    ("multicollinearity", "Multicollinearity"),
    ("poly-interaction", "Polynomial and interaction features"),
    ("regularised", "Ridge, lasso and elastic net"),
    ("log-odds", "Logistic regression as log-odds"),
    ("mle-logloss", "Maximum likelihood and log loss"),
    ("multiclass", "Multiclass: one-vs-rest and softmax"),
    ("coefficients", "Reading coefficients"),
]

LESSONS = {
    "least-squares": lesson(
        "Fitting a line means choosing the slope and intercept that bring the predictions as close as "
        "possible to the data. Least squares is the rule that defines \"close\", and the normal equation "
        "finds the answer in one step.",
        ["A residual is actual minus predicted. Least squares picks the line with the smallest sum of squared residuals (SSE).",
         "Squaring stops positive and negative misses from cancelling, and it punishes one big miss more than several small ones.",
         "For one feature: slope = sum((x - mean_x) * (y - mean_y)) / sum((x - mean_x)^2), and intercept = mean_y - slope * mean_x.",
         "With many features, put them in a matrix `X` with a column of ones for the intercept. The best weights solve the normal equation `X.T @ X @ w = X.T @ y`.",
         "At the solution the residuals add up to zero and are uncorrelated with every feature: nothing linear is left to learn."],
        example="""
import numpy as np
x = np.array([1.0, 2.0, 4.0])
y = np.array([3.0, 4.0, 8.0])
X = np.c_[np.ones(3), x]        # ones column = intercept
w = np.linalg.solve(X.T @ X, X.T @ y)
print(w.round(2).tolist())      # [1.0, 1.71]
r = y - X @ w                   # residuals
print(round(float((r ** 2).sum()), 2))   # 0.29
""",
        trap="Leaving out the column of ones. The line is then forced through the origin, and the slope bends "
             "to make up for the missing intercept."),
    "gd-regression": lesson(
        "Gradient descent reaches the same line by taking many small downhill steps on the error instead of "
        "solving an equation. It still works when the data is huge or the loss has no formula for its minimum.",
        ["Start from a guess such as w = 0, then compute the gradient: the slope of the mean squared error (MSE) with respect to each weight.",
         "For y = w * x the gradient is -2 * mean(x * residual). Predictions that are too low give positive residuals, a negative gradient, and so a larger w.",
         "The update is w = w - learning_rate * gradient. The learning rate is the size of each step.",
         "MSE for a linear model is one bowl (convex): it has a single lowest point and no other dips, so small enough steps always reach it. The error there is rarely zero, because real data scatters.",
         "Too large a step overshoots further every time and the error blows up. Features with big values make the bowl steeper, so they need a smaller step or scaling."],
        example="""
x, y = [1, 2, 3], [4, 8, 12]      # the true w is 4
w, lr = 0.0, 0.05
for step in range(3):
    res = [b - w * a for a, b in zip(x, y)]
    grad = -2 * sum(a * r for a, r in zip(x, res)) / 3
    w -= lr * grad
    print(round(w, 2))
# 1.87
# 2.86
# 3.39
""",
        trap="Choosing the learning rate without looking at the feature scale. A step that works for x in years "
             "explodes for x in rupees, because the error bowl is far steeper."),
    "residuals": lesson(
        "A fitted line always gives numbers back, even when a line is the wrong shape for the data. "
        "The residuals, plotted, are how you find out.",
        ["Residual = actual - predicted, so its sign tells you on which side of the actual value the prediction fell.",
         "Plot the residuals against the predictions. A healthy plot has no pattern: an even cloud of points above and below zero.",
         "A curve (a U or an arch) in that plot means the relationship is not a straight line: add a curved feature or transform a variable.",
         "A funnel means the error size changes with the prediction. Rows that share a source (one customer, neighbouring days) have errors that are not independent. Both make standard errors and p-values wrong.",
         "A point far from the others in x has high leverage: it pulls the line towards itself, so its own residual can look small."],
        example="""
 healthy          curve missed        funnel
  . .  . .        .         .               . .
 --.-.--.-.-     --.-------.--       -..-.-.-.-.--
  .  . .  .          . . .                  . .
 no pattern      add x^2 or log      error grows
""",
        lang="text",
        trap="Trusting a high R^2. The four datasets of Anscombe's quartet have almost exactly the same fitted "
             "line and R^2, yet only one of them suits a straight line. The plots show it; the summary numbers do not."),
    "multicollinearity": lesson(
        "When two features carry nearly the same information, the model cannot tell which one deserves the "
        "credit. Predictions survive; the individual coefficients stop meaning much.",
        ["Multicollinearity means a feature can be predicted well from the other features, such as a monthly salary column next to an annual salary column.",
         "Many different coefficient pairs then fit almost equally well, so a small change in the data swings the coefficients and can flip their signs.",
         "VIF (variance inflation factor) = 1 / (1 - R^2), where R^2 comes from regressing one feature on the others. 1 means no overlap; above about 5 to 10 is a warning.",
         "Perfect collinearity makes `X.T @ X` singular: it has no inverse, and infinitely many weight vectors fit equally well.",
         "One-hot encoding every category and also fitting an intercept is perfectly collinear, because the dummy columns add up to the ones column. Drop one category."],
        example="""
import numpy as np
a = np.array([1.0, 2.0, 3.0, 4.0])
b = np.array([1.1, 1.9, 3.2, 3.8])   # nearly a copy of a
r = np.corrcoef(a, b)[0, 1]
print(round(float(r), 3))            # 0.991
print(round(1 / (1 - r ** 2), 1))    # 54.9   (the VIF)
""",
        trap="Standardising the features to cure it. Scaling changes the units, not the correlation: the two "
             "columns overlap as much as before. Drop one, combine them, or use ridge."),
    "poly-interaction": lesson(
        "A linear model can only add up its columns, but you choose the columns. Squares and products of "
        "features let the same model draw curves and let one feature's effect depend on another.",
        ["A polynomial feature is a power of a feature, such as `x**2`. y = b + w1*x + w2*x^2 fits a curve yet stays linear in its weights. `np.polyfit(x, y, 2)` fits it and returns the weights highest power first.",
         "An interaction feature is a product of two features, such as area * is_metro. Its weight says how much the slope of one feature changes as the other changes.",
         "With an interaction in the model, the plain coefficient of area is its slope only where the other feature is 0.",
         "The number of columns grows fast: degree 2 on 10 features already gives 65 columns, so these features are usually paired with regularisation.",
         "Polynomials behave wildly outside the range of the training data, so they should not be trusted to extrapolate."],
        example="""
def rent(area, metro):          # thousand rupees
    return 5 + 1 * area + 4 * metro + 2 * area * metro

print(rent(3, 0), rent(4, 0))   # 8 9     slope 1 away
print(rent(3, 1), rent(4, 1))   # 18 21   slope 3 near metro
""",
        trap="Reading a zero slope from a straight-line fit as \"x does not matter\". On U-shaped data the best "
             "line is flat, yet y depends on x completely. Plot it, then add `x**2`."),
    "regularised": lesson(
        "Ridge, lasso and elastic net add a price for large coefficients to the least-squares error. That "
        "trades a little accuracy on the training rows for a model that is steadier on new rows.",
        ["Ridge minimises squared error + alpha * sum(w^2). It shrinks every coefficient towards zero but rarely to exactly zero.",
         "Lasso minimises squared error + alpha * sum(|w|). It can set coefficients to exactly zero, which removes those features.",
         "Elastic net mixes the two penalties (`l1_ratio` sets the mix). It can drop features yet keeps correlated ones together instead of picking one arbitrarily.",
         "alpha = 0 is plain least squares. As alpha grows, the training error can only rise and the model moves towards predicting the mean of y. The intercept is not penalised.",
         "For one centred feature, ridge gives slope = Sxy / (Sxx + alpha). The penalty sits in the denominator, which is also why ridge can solve collinear data."],
        example="""
from sklearn.linear_model import Ridge
X = [[-2], [0], [2]]          # centred, Sxx = 8
y = [-4, 0, 4]                # Sxy = 16, plain slope 2
for alpha in (0, 8, 24):
    m = Ridge(alpha=alpha).fit(X, y)
    print(alpha, round(float(m.coef_[0]), 2))
# 0 2.0
# 8 1.0
# 24 0.5
""",
        trap="Penalising unscaled features. A feature measured in large units needs only a tiny coefficient and "
             "escapes the penalty. Standardise first, and choose alpha by cross-validation, not by training error."),
    "log-odds": lesson(
        "Logistic regression is a linear model for a yes/no answer. It does not predict the probability "
        "directly: it predicts the log-odds, which can be any number, and converts that into a probability.",
        ["Odds = p / (1 - p). A probability of 0.9 is odds of 9 (nine to one), and a probability of 0.2 is odds of 0.25.",
         "Log-odds = ln(odds). It runs from minus infinity to plus infinity, is 0 at p = 0.5 and is negative below 0.5.",
         "The model is log-odds = b + w * x. Solving that for p gives the sigmoid: p = 1 / (1 + e^-(b + w * x)).",
         "Each extra unit of x adds w to the log-odds, which multiplies the odds by e^w.",
         "The same step in log-odds moves the probability a lot near 0.5 and very little near 0 or 1."],
        example="""
import math
b, w = -3.0, 1.0
for x in (1, 3, 5, 7):
    z = b + w * x                   # the log-odds
    p = 1 / (1 + math.exp(-z))
    print(x, z, round(p, 2))
# 1 -2.0 0.12
# 3 0.0 0.5
# 5 2.0 0.88
# 7 4.0 0.98
""",
        trap="Saying \"the odds doubled, so the probability doubled\". Odds going from 5 to 10 move p from 0.83 "
             "to 0.91. Odds and probability are close only when p is small."),
    "mle-logloss": lesson(
        "Logistic regression has no formula for its best weights. It is trained by asking which weights make "
        "the labels we actually saw most probable. That is maximum likelihood, and log loss is the same idea "
        "written as an error.",
        ["The likelihood is the probability the model gives to the observed labels: multiply p for each row labelled 1 and (1 - p) for each row labelled 0.",
         "Maximum likelihood chooses the weights that make the likelihood largest.",
         "A product of many probabilities underflows to 0, so we add logs instead. Taking the log does not change which weights are best.",
         "Log loss is the log-likelihood with its sign flipped and divided by the number of rows, which turns \"bigger is better\" into an error where smaller is better.",
         "The gradient for a weight is mean((p - y) * x), prediction error times input. No formula sets it to zero, so a solver iterates."],
        example="""
import math
y = [1, 0, 1]
p = [0.6, 0.1, 0.7]                 # model's P(y = 1)
like = 0.6 * (1 - 0.1) * 0.7
print(round(like, 3))               # 0.378
loss = -math.log(like) / 3          # mean log loss
print(round(loss, 3))               # 0.324
""",
        trap="Judging a log loss against 0.69. That is the score of a 50-50 guess on balanced classes. On data "
             "with 10% positives, always predicting 0.1 already scores about 0.33, so compare with that."),
    "multiclass": lesson(
        "With three or more classes there are two ways to stretch logistic regression: train one yes/no "
        "model per class, or train one model that scores all the classes together with a softmax.",
        ["One-vs-rest (OvR) trains K binary models, each asking \"this class, or any other?\", and predicts the class whose model is most confident.",
         "Softmax (multinomial) regression gives each class a score z_k and sets p_k = e^z_k / (sum of e^z_j over all classes). The results are positive and sum to 1.",
         "Only the differences between scores matter: adding the same number to every score leaves the softmax unchanged.",
         "The loss for one row is -ln(probability given to the true class), the multiclass form of log loss.",
         "Use softmax when exactly one class is true. When several labels can be true together, as with tags, use one sigmoid per label."],
        example="""
import numpy as np
z = np.array([3.0, 1.0, 1.0])       # scores for 3 classes
p = np.exp(z) / np.exp(z).sum()
print(p.round(2).tolist())          # [0.79, 0.11, 0.11]
print(round(float(-np.log(p[0])), 2))   # 0.24
""",
        trap="Reading raw OvR outputs as a probability table. Each model was trained alone, so the K numbers "
             "need not sum to 1 until they are rescaled."),
    "coefficients": lesson(
        "A linear model's coefficients look like a ready-made explanation. They are, provided you read them "
        "with the right units, the right baseline and the words \"other features held fixed\".",
        ["In linear regression a coefficient is the change in the prediction for a one-unit rise in that feature, with the other features held fixed.",
         "The intercept is the prediction when every feature is 0, which may be a case that cannot exist, such as a flat of 0 square feet.",
         "Coefficient size depends on units, so compare features by coefficient times a typical change (one standard deviation), or standardise first.",
         "A one-hot (dummy) coefficient is the difference from the category that was dropped, not an absolute level.",
         "In logistic regression a coefficient adds to the log-odds, and e^coefficient is the factor by which the odds are multiplied."],
        example="""
price (lakh) = 12 + 0.04*sqft + 6*is_metro - 0.5*age

  0.04   +1 sq ft       -> +0.04 lakh, rest fixed
  6      metro vs not   -> +6 lakh (baseline: not metro)
 -0.5    +1 year old    -> -0.5 lakh
  12     0 sq ft, new   -> not a real flat
""",
        lang="text",
        trap="Treating a coefficient as cause and effect. It describes how the prediction moves in this data; a "
             "hidden factor tied to both the feature and the target can create it, shrink it or flip its sign."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ least-squares
    mcq("A line misses three points by +4, -4 and 0. Why does least squares add up the SQUARED misses instead of the plain misses?",
        ["Plain misses of +4 and -4 cancel to 0 and hide the error",
         "Squaring makes every miss smaller, so the fit looks better",
         "Plain misses cannot be added up because they carry units",
         "Squaring removes the effect of points far from the line"], 0,
        "Add +4, -4 and 0 and see what you get.",
        "The plain sum is 0, which would call a poor line perfect. The squares give 16 + 16 + 0 = 32. Squaring does the opposite of ignoring far points: a miss of 4 costs 16 times a miss of 1.",
        analogy="Like a bank statement where a credit of 4,000 and a debit of 4,000 net to zero, although plenty happened in the account.",
        topic="least-squares", level=1),
    out("y    = [3, 5, 8]\npred = [2, 5, 10]\nres = [a - p for a, p in zip(y, pred)]\nprint(res, sum(r ** 2 for r in res))",
        ["[1, 0, -2] 5", "[-1, 0, 2] 5", "[1, 0, -2] -1", "[1, 0, 2] 3"], 0,
        "A residual is actual minus predicted. Then square each one and add.",
        "Residuals: 3 - 2 = 1, 5 - 5 = 0, 8 - 10 = -2. Squares: 1 + 0 + 4 = 5. This total is the sum of squared errors (SSE), the number least squares makes as small as possible.",
        topic="least-squares", level=1),
    fill("A model predicts 50 lakh for a flat that actually sold for 46 lakh. The residual (actual minus predicted) is ____ lakh.",
         "-4",
         "Keep the order: actual first.",
         "46 - 50 = -4. A negative residual means the model predicted too high; a positive one means it predicted too low.",
         topic="least-squares", level=1),
    tf("A least-squares line that has an intercept passes through the point (mean of x, mean of y).", True,
       "Look at how the intercept is computed from the slope and the two means.",
       "intercept = mean_y - slope * mean_x, so at x = mean_x the prediction is exactly mean_y. The slope decides how the line tilts around that fixed point.",
       diagram="""
  y |            /
    |          /
 my |- - - - *        the line pivots on
    |      / :        (mean x, mean y)
    |    /   :
    +--------+------ x
             mx
""",
       topic="least-squares", level=1),
    out("x = [0, 1, 2]\ny = [1, 2, 6]\nxm, ym = sum(x) / 3, sum(y) / 3\nnum = sum((a - xm) * (b - ym) for a, b in zip(x, y))\nden = sum((a - xm) ** 2 for a in x)\nslope = num / den\nprint(slope, ym - slope * xm)",
        ["2.5 0.5", "2.5 3.0", "5.0 -2.0", "0.4 2.6"], 0,
        "The means are x = 1 and y = 3. Work out each point's distance from them.",
        "num = (-1)(-2) + (0)(-1) + (1)(3) = 5 and den = 1 + 0 + 1 = 2, so the slope is 2.5. The intercept is 3 - 2.5 * 1 = 0.5. Forgetting to divide by den gives 5.0; using mean_y as the intercept gives 3.0.",
        topic="least-squares", level=2),
    out("import numpy as np\nx = np.array([1.0, 2.0, 3.0])\ny = np.array([3.0, 5.0, 7.0])        # y = 2x + 1\nw = (x @ y) / (x @ x)                # no column of ones\nprint(round(float(w), 2))",
        ["2.43", "2.0", "3.0", "2.5"], 0,
        "With no intercept, the fitted line has to pass through (0, 0).",
        "x @ y = 3 + 10 + 21 = 34 and x @ x = 14, so w = 34 / 14 = 2.43. The data has slope 2, but a line through the origin cannot supply the +1, so it tilts steeper to compensate. Always check whether the intercept is in the model.",
        diagram="""
 y
 7 |        *        true line: y = 2x + 1
 5 |    *
 3 | *               a line through (0, 0) has
   |                 no +1, so it tilts steeper
 0 +------------ x
     1   2   3
""",
        topic="least-squares", level=2),
    out("import numpy as np\nX = np.array([[1, 1], [1, 2], [1, 3], [1, 4]])   # ones, x\ny = np.array([2, 3, 5, 6])\nw = np.linalg.solve(X.T @ X, X.T @ y)\nprint(w.round(2).tolist())",
        ["[0.5, 1.4]", "[1.4, 0.5]", "[0.0, 1.57]", "[1.0, 1.0]"], 0,
        "The weights come out in the same order as the columns of X.",
        "This is the normal equation X.T @ X @ w = X.T @ y. The slope is 7 / 5 = 1.4 and the intercept is 4 - 1.4 * 2.5 = 0.5. The ones column is first, so the intercept is first: [0.5, 1.4].",
        topic="least-squares", level=2),
    out("import numpy as np\nX = np.array([[1, 1], [1, 2], [1, 3], [1, 4]])\ny = np.array([2, 3, 5, 6])\nw = np.linalg.solve(X.T @ X, X.T @ y)\nr = y - X @ w\nprint(np.allclose(X.T @ r, 0), r.round(1).tolist())",
        ["True [0.1, -0.3, 0.3, -0.1]", "False [0.1, -0.3, 0.3, -0.1]",
         "True [0.0, 0.0, 0.0, 0.0]", "False [1.5, 0.5, -0.5, -1.5]"], 0,
        "Rearrange the normal equation so that y - X @ w appears in it.",
        "X.T @ X @ w = X.T @ y is the same as X.T @ (y - X @ w) = 0: the residuals are at right angles to every column of X. The ones column gives 'residuals sum to 0', the x column gives 'residuals are uncorrelated with x'. The fit is not perfect, so the residuals are not all zero.",
        analogy="Like a shadow at noon: the prediction is the shadow of y on the floor that the columns of X span, and the residual is the straight drop from y to its shadow.",
        topic="least-squares", level=3),
    mcq("X has n = 1,000,000 rows and d = 20 columns, and the normal equation solves in a moment. What kind of data makes the normal equation expensive?",
        ["Many columns: X.T @ X is d x d and solving it costs about d^3",
         "Many rows: X.T @ X is n x n and solving it costs about n^3",
         "Many rows: the equation has to be solved once for every row",
         "Many columns: each one needs its own separate pass over the rows"], 0,
        "What is the shape of X.T @ X?",
        "X.T @ X is d x d whatever n is. Building it costs about n * d^2 and solving costs about d^3. With d = 100,000 the matrix alone has 10^10 entries (80 GB as float64), which is when iterative methods such as gradient descent take over.",
        topic="least-squares", level=3),
    mcq("Least-squares routines such as NumPy's `lstsq` factorise X itself, with an SVD or a QR factorisation, and do not compute inv(X.T @ X) @ X.T @ y. What is the main reason?",
        ["Forming X.T @ X squares the condition number, so rounding errors grow",
         "Inverting X.T @ X needs more memory than X itself whenever n exceeds d",
         "The inverse formula gives the right weights only when X is a square matrix",
         "SVD and QR are faster than an inverse for every shape that X can have"], 0,
        "If X is a little ill-conditioned, how ill-conditioned is X.T @ X?",
        "The condition number says how much a solver magnifies rounding error. cond(X.T @ X) = cond(X)^2, so a harmless 10^8 becomes 10^16, the limit of float64's 16 digits. QR and SVD work on X directly and keep the smaller number. The formula is fine on paper and risky in code.",
        topic="least-squares", level=4),
    out("import numpy as np\nX = np.array([[1.0, 1.0]])      # 1 row, 2 unknown weights\ny = np.array([2.0])\nw = np.linalg.lstsq(X, y, rcond=None)[0]\nprint(w.round(2).tolist())",
        ["[1.0, 1.0]", "[2.0, 0.0]", "[0.0, 2.0]", "LinAlgError"], 0,
        "Every pair with w1 + w2 = 2 fits this row exactly. lstsq has a rule for choosing among them.",
        "With more unknowns than rows there are infinitely many exact fits. `lstsq` returns the one with the smallest length: 1^2 + 1^2 = 2 beats 2^2 + 0^2 = 4. It does not raise, and the answer is a convention, not the 'true' weights. That is why wide data (more features than rows) needs regularisation or more rows.",
        topic="least-squares", level=4),

    # ------------------------------------------------------------------ gd-regression
    mcq("You fit y = w * x by gradient descent and every x is positive. At the current w every prediction is too LOW. The gradient is the slope of the error with respect to w. What does the next update do to w?",
        ["Raises w, because the gradient of the error is negative",
         "Lowers w, because the gradient of the error is negative",
         "Raises w, because the gradient of the error is positive",
         "Leaves w alone until the learning rate is increased"], 0,
        "The update subtracts the gradient. Which way does the error fall here?",
        "Predictions too low means positive residuals, so the gradient -2 * mean(x * residual) is negative. The update w - learning_rate * gradient subtracts a negative number, which raises w and lifts the predictions.",
        analogy="Like walking down a hill in fog: you feel which way the ground slopes under your feet and step the other way from uphill.",
        topic="gd-regression", level=1),
    out("x = [1, 3]\ny = [3, 9]\nw, lr = 0.0, 0.05\ngrad = -2 * sum(a * (b - w * a) for a, b in zip(x, y)) / 2\nw = w - lr * grad\nprint(grad, round(w, 2))",
        ["-30.0 1.5", "30.0 -1.5", "-30.0 -1.5", "-15.0 0.75"], 0,
        "At w = 0 every prediction is 0, so each residual is just y.",
        "x * residual is 1 * 3 = 3 and 3 * 9 = 27, with mean 15, so the gradient is -2 * 15 = -30. The update is 0 - 0.05 * (-30) = 1.5. One step has moved w halfway to the true value 3.",
        topic="gd-regression", level=1),
    tf("For a straight-line model with one best fit, gradient descent with a small enough learning rate and enough steps ends at the same line as the normal equation.", True,
       "How many valleys does the mean squared error of a linear model have?",
       "The MSE of a linear model is a single bowl (convex): one lowest point and no other dips to get stuck in. Both methods find that point. Gradient descent just walks there instead of jumping.",
       diagram="""
 MSE
   \\             /
    \\           /
     \\         /
      \\_______/      one lowest point,
          w          no other dips
""",
       topic="gd-regression", level=1),
    out("x, y = [1, 2], [2, 4]\nw, lr, seen = 0.0, 0.5, []\nfor _ in range(3):\n    grad = -2 * sum(a * (b - w * a) for a, b in zip(x, y)) / 2\n    w -= lr * grad\n    seen.append(round(w, 2))\nprint(seen)",
        ["[5.0, -2.5, 8.75]", "[1.0, 1.5, 1.75]", "[5.0, 3.5, 2.75]", "[5.0, -2.5, -10.0]"], 0,
        "The best w is 2. Check whether each step lands closer to 2 or further from it.",
        "At w = 0 the gradient is -10, so a step of 0.5 jumps to 5: it started 2 away from the best value and is now 3 away on the other side. Every step multiplies that distance by -1.5, so the error grows. With lr = 0.1 the factor would be 0.5 and w would settle at 2.",
        diagram="""
 w:   -2.5        2        5       8.75
     step 2     best     step 1   step 3

 each jump crosses the best value
 and lands further out than before
""",
        analogy="Like turning a shower tap too far each time: too hot, then too cold, then hotter still.",
        topic="gd-regression", level=2),
    fill("For the line y = w * x + b, the gradient of the MSE with respect to b is -2 * mean(residuals). With residuals [2, -1, 5] that gradient is ____.",
         "-4",
         "Find the mean of the three residuals first.",
         "The mean residual is (2 - 1 + 5) / 3 = 2, so the gradient is -4. It is negative because the predictions are too low on average, and subtracting it raises b.",
         topic="gd-regression", level=2),
    mcq("Gradient descent on a linear regression takes the MSE from 40.0 down to 3.2, and then it stays at 3.2 however long you run. The residuals are not zero. What is the right reading?",
        ["It has converged: 3.2 is scatter that no line can fit",
         "The learning rate is too small, because the MSE should reach 0",
         "It is stuck in a local minimum, so restart from a different w",
         "It has overfitted, because the training error stopped falling"], 0,
        "A straight line through noisy points cannot touch all of them.",
        "The lowest point of the bowl is rarely at zero error: real data scatters around any line. A flat loss with a near-zero gradient means you are at the bottom. Linear-regression MSE has no local minima to be stuck in.",
        diagram="""
 MSE
  40 |*
     | *
     |   *
 3.2 |      *  *  *  *  *  *  *
     +--------------------------- steps
""",
        topic="gd-regression", level=2),
    out("def max_lr(x):\n    curvature = 2 * sum(a * a for a in x) / len(x)\n    return 2 / curvature\nprint(max_lr([1, 2]), max_lr([10, 20]))",
        ["0.4 0.004", "0.4 0.04", "0.2 0.002", "2.5 250.0"], 0,
        "Multiplying every x by 10 multiplies x * x by 100.",
        "For [1, 2] the curvature is 2 * (1 + 4) / 2 = 5, so the limit is 2 / 5 = 0.4. For [10, 20] it is 500, so the limit is 0.004. The safe learning rate falls with the SQUARE of the feature's scale, which is why unscaled features make gradient descent explode.",
        question="For y = w * x the MSE is a parabola in w with curvature 2 * mean(x^2), and gradient descent converges only when the learning rate is below 2 / curvature. What does this print?",
        topic="gd-regression", level=3),
    mcq("Two unscaled features: age in years (20 to 60) and income in rupees (2,00,000 to 20,00,000). Gradient descent needs a tiny learning rate and then barely moves the age weight. Why?",
        ["The step must suit the steep income direction, which is far too small for age",
         "Income has more distinct values, so its gradient takes more steps to average out",
         "Age is less correlated with the target, so its gradient is close to zero anyway",
         "Rupee values overflow float64, which forces the optimiser to shrink every step"], 0,
        "There is one learning rate for both weights. Which weight sets its upper limit?",
        "The error bowl is extremely steep along the income weight and almost flat along the age weight. The learning rate has to be small enough for the steep side, and at that size the flat side hardly moves. Standardising both features makes the bowl round, so one step size suits both.",
        diagram="""
 w_income
   |    __________________________
   |   (__________________________)
   |
   +--------------------------------- w_age
 narrow and steep across (income),
 long and almost flat along (age)
""",
        topic="gd-regression", level=3),
    mcq("x is the year (2015 to 2024) and the model is y = w * x + b. You divide x by its standard deviation, so x is now about 700 with a spread of 1, yet gradient descent still crawls. What is the cause and the fix?",
        ["x is nearly a multiple of the ones column, so w and b trade off; subtract the mean",
         "Dividing by the standard deviation makes the gradients vanish; multiply x back up",
         "Yearly rows are not independent, so descent cannot converge; shuffle the rows first",
         "The intercept gets no gradient when x is large; fit the model without an intercept"], 0,
        "Compare a column that is 700 give or take 1 with a column of ones.",
        "A column of values near 700 is almost 700 times the ones column, so raising w a little and lowering b a lot gives nearly the same predictions. That makes a long, thin valley (a huge condition number) whatever the spread is. Centring x to mean 0 removes the overlap: w and b can then be learned independently.",
        topic="gd-regression", level=4),
    out("import numpy as np\nX = np.array([[1.0, 2.0]])     # one row, two weights\ny = np.array([5.0])\ndef descend(w):\n    for _ in range(50):\n        w = w - 0.05 * (-2 * X.T @ (y - X @ w))\n    return w.round(2).tolist()\nprint(descend(np.zeros(2)), descend(np.array([3.0, 0.0])))",
        ["[1.0, 2.0] [3.4, 0.8]", "[1.0, 2.0] [1.0, 2.0]", "[2.5, 1.25] [3.4, 0.8]", "[5.0, 0.0] [3.0, 1.0]"], 0,
        "Every update is a multiple of the row [1, 2], so descent can only move in that direction from where it starts.",
        "Any weights with w1 + 2 * w2 = 5 fit the row exactly, so the bowl has a flat floor, not one lowest point. Descent only moves along [1, 2]: from [0, 0] it reaches [1, 2], the shortest solution, and from [3, 0] it reaches [3.4, 0.8]. When there are more weights than rows, the answer depends on the starting point, and starting at zero quietly prefers small weights.",
        topic="gd-regression", level=4),

    # ------------------------------------------------------------------ residuals
    mcq("You plot the residuals (actual minus predicted) against the predictions. Which picture says a straight-line model suits the data?",
        ["A shapeless band of points scattered evenly around zero",
         "A clear U shape, low in the middle and high at both ends",
         "A band that fans out wider as the prediction grows",
         "Points above zero for small predictions, below zero for large"], 0,
        "If the model has captured the pattern, what is left over should have none.",
        "Residuals are what the model could not explain. If they still show a shape (a curve, a funnel, a tilt), there is structure the model missed. A boring, patternless band is the good result.",
        topic="residuals", level=1),
    fill("A residual is actual minus predicted. If a residual is +6, the model predicted too ____ (write high or low).",
         "low",
         "Which of the two numbers is bigger when the difference is positive?",
         "actual - predicted = +6 means the actual value is 6 above the prediction, so the model predicted too low.",
         topic="residuals", level=1),
    mcq("The residual plot of a straight-line fit looks like this. What is the most likely problem?",
        ["The true relationship is curved, so a line is the wrong shape",
         "The errors are too large, so more training rows are needed",
         "The features are correlated with each other, so drop one",
         "The model has overfitted, so the line should be made simpler"], 0,
        "The line is too low at both ends and too high in the middle.",
        "A U-shaped residual plot means the line under-predicts at the ends and over-predicts in the middle: the data bends and the line cannot. Add a curved feature such as x^2, or transform a variable. More rows would only draw the same U more clearly.",
        lang="text", code="""
 residual
   + | .                     .
     |    .               .
   0 |-------.---------.---------
     |          . . .
   - |
     +---------------------------- predicted
""",
        topic="residuals", level=1),
    out("import numpy as np\nx = np.array([-2, -1, 0, 1, 2])\ny = x ** 2\nslope, icpt = np.polyfit(x, y, 1)\nr = y - (slope * x + icpt)\nprint(round(float(abs(slope)), 2), r.round(1).tolist())",
        ["0.0 [2.0, -1.0, -2.0, -1.0, 2.0]", "0.0 [0.0, 0.0, 0.0, 0.0, 0.0]",
         "1.0 [2.0, -1.0, -2.0, -1.0, 2.0]", "0.0 [4.0, 1.0, 0.0, 1.0, 4.0]"], 0,
        "The data is symmetric about x = 0. Settle the slope first, then the height of the line.",
        "y is [4, 1, 0, 1, 4]. By symmetry the best line is flat, at the mean of y, which is 2. The residuals are y - 2: high at both ends and low in the middle. That U is the signature of a curve fitted with a line.",
        topic="residuals", level=2),
    tf("If a linear regression reaches R^2 = 0.95, its residual plot does not need checking, because the straight-line assumption must hold.", False,
       "R^2 is one number. Can one number describe a shape?",
       "R^2 measures how much of the variation is explained, not whether the shape is right. A line fitted to y = x^2 for x = 1 to 10 scores about 0.95 while its residuals form a clean U. Always look at the plot.",
       topic="residuals", level=2),
    mcq("A dataset has 5,000 rows, but they come from only 100 customers with 50 orders each. Which least-squares assumption is in doubt, and what does it distort?",
        ["Independence of errors: the model looks surer than it is",
         "Linearity: the fitted line bends towards the repeat customers",
         "Constant variance: the errors fan out as the order size grows",
         "Normality: the residual histogram gets two separate peaks"], 0,
        "Do 50 orders from one customer carry 50 separate pieces of information?",
        "Rows from the same customer share that customer's habits, so their errors move together. The formulas for standard errors assume 5,000 independent rows, so they come out too small and p-values look too good. The same happens with rows ordered in time.",
        analogy="Like asking one family 50 times which film they liked: fifty answers, but one opinion.",
        topic="residuals", level=2),
    out("import numpy as np\nx = np.array([1, 2, 3, 4, 20])\ny = np.array([1, 2, 3, 4, 0])\ns, b = np.polyfit(x, y, 1)\nr = y - (s * x + b)\nprint(bool(s < 0), int(np.abs(r).argmax()), round(float(abs(r[4])), 1))",
        ["True 3 0.3", "False 4 20.0", "True 4 1.8", "False 3 0.3"], 0,
        "A point far out in x has a long lever arm on the line.",
        "The far point (x = 20) has high leverage: it drags the whole line down to itself, turning a slope of 1 into a negative one. Its own residual ends up tiny (0.3), and the largest residual (1.8) belongs to an innocent point at index 3. Looking for big residuals alone misses the point doing the damage.",
        question="Four points lie exactly on y = x. A fifth, far to the right, does not. The code prints whether the fitted slope is negative, the index of the largest |residual| and the |residual| of the far point. What does it print?",
        analogy="Like a see-saw: a small child sitting far from the pivot moves the plank more than an adult sitting near it.",
        diagram="""
 y |       *
   |     *            fitted line is pulled
   |   *              down towards the far point
   | *                                      *
   +------------------------------------------ x
     1 2 3 4                               20
""",
        topic="residuals", level=3),
    out("import numpy as np\nr = np.array([1.0, 2.0, 1.5, -1.0, -2.0, -1.5])  # in time order\nprint(round(float(np.corrcoef(r[:-1], r[1:])[0, 1]), 2))",
        ["0.7", "0.0", "-0.7", "1.0"], 0,
        "Positive residuals are followed by positive ones, except at one switch.",
        "Each residual mostly has the same sign as the next, so the correlation is clearly positive (0.7), though not perfect because of the one switch. This is autocorrelation: the errors are not independent. It usually means a trend or season is missing from the model, and it makes standard errors too small.",
        question="These residuals are listed in time order. The code correlates each residual with the one after it. What does it print?",
        diagram="""
 residual
   + |  *  *  *
   0 |---------------------
   - |           *  *  *
     +--------------------- time
""",
        topic="residuals", level=3),
    mcq("A model predicts ice-cream sales from advertising spend alone. The firm advertises more in summer, and heat also raises sales by itself. What happens to the advertising coefficient?",
        ["It is biased upward, because it absorbs the effect of the heat",
         "It is unbiased, but its standard error becomes much larger",
         "It is biased towards zero, because heat adds noise to the sales",
         "It is unaffected, because heat is not a column of the model"], 0,
        "The error term now contains heat. Is that error unrelated to advertising?",
        "This is omitted-variable bias. Heat sits in the error term and rises with advertising, so the model credits advertising with part of what heat did. Plots of residuals against the features in the model cannot show it, because those are uncorrelated by construction. Plot the residuals against candidates you left out, such as temperature.",
        topic="residuals", level=4),
    mcq("A teammate plots the residuals against the ACTUAL y values, sees a clear upward trend and concludes that the model is biased. The model's R^2 is 0.5. What is the right reply?",
        ["That trend appears for any imperfect fit; plot against predictions",
         "The trend proves a missing feature; add polynomial terms first",
         "The trend shows unequal variance; refit with a log target",
         "The trend means the slope is too small; refit without an intercept"], 0,
        "actual = predicted + residual. What does that say about how actual and residual move together?",
        "Since y = prediction + residual, and least-squares residuals are uncorrelated with the predictions, the residuals are always positively correlated with y: the correlation is sqrt(1 - R^2), about 0.71 here. It says nothing about bias. Against the predictions that built-in correlation is zero, so any pattern there is real.",
        topic="residuals", level=4),

    # ------------------------------------------------------------------ multicollinearity
    mcq("Multicollinearity means that one feature can be predicted well from the other features. Which pair in a flat-price model is the clearest case?",
        ["Area in square feet and area in square metres",
         "Area in square feet and the age of the building",
         "Number of bedrooms and the price of the flat",
         "Floor number and distance to the nearest metro"], 0,
        "Look for two feature columns where knowing one tells you the other.",
        "Square feet and square metres are the same measurement in two units, so one column is a fixed multiple of the other. Price is the target, not a feature: a feature that tracks the target is useful, not a collinearity problem.",
        topic="multicollinearity", level=1),
    tf("Multicollinearity means that a feature is strongly correlated with the target.", False,
       "Who is correlated with whom?",
       "It is about features being correlated with EACH OTHER. A feature that is strongly correlated with the target is exactly what you want. The trouble starts when two features tell the same story and the model cannot split the credit between them.",
       analogy="Like two witnesses who always repeat each other: their agreement adds no new evidence, and you cannot tell which one actually saw the event.",
       topic="multicollinearity", level=1),
    tf("Suppose column x2 equals 2 * x1 in every row. Then the weights [3, 0] and [-1, 2] give identical predictions for every row.", True,
       "Write the prediction w1 * x1 + w2 * x2 with x2 replaced by 2 * x1.",
       "[3, 0] predicts 3 * x1. [-1, 2] predicts -x1 + 2 * (2 * x1) = 3 * x1. The data cannot choose between them, or between infinitely many other pairs, so the individual weights carry no meaning even though the predictions are fine.",
       topic="multicollinearity", level=2),
    fill("VIF = 1 / (1 - R^2), where R^2 comes from predicting one feature from the other features. If that R^2 is 0.8, the VIF is ____.",
         "5",
         "Work out 1 - 0.8 first.",
         "1 / (1 - 0.8) = 1 / 0.2 = 5. The variance of that feature's coefficient is 5 times what it would be if the feature were unrelated to the others. An R^2 of 0 gives the smallest possible VIF, 1.",
         topic="multicollinearity", level=2),
    out("import numpy as np\nX = np.array([[1, 1, 0],     # ones, is_veg, is_nonveg\n              [1, 0, 1],\n              [1, 1, 0],\n              [1, 0, 1]])\nprint(np.linalg.matrix_rank(X), X.shape[1])",
        ["2 3", "3 3", "1 3", "2 4"], 0,
        "Add the is_veg and is_nonveg columns together and compare with the first column.",
        "is_veg + is_nonveg equals the ones column in every row, so only 2 of the 3 columns are independent: rank 2. This is the dummy-variable trap. With an intercept, drop one category (for example `drop_first=True` in `pd.get_dummies`) and it becomes the baseline.",
        question="The rank of a matrix is the number of columns that are not combinations of the others. What does this print?",
        topic="multicollinearity", level=2),
    out("import numpy as np\nX = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]])\ntry:\n    np.linalg.inv(X.T @ X)\n    print(\"inverted\")\nexcept np.linalg.LinAlgError:\n    print(\"singular\")",
        ["singular", "inverted", "ValueError", "ZeroDivisionError"], 0,
        "Compare the two columns of X before thinking about the inverse.",
        "The second column is twice the first, so X.T @ X = [[14, 28], [28, 56]] has determinant 14 * 56 - 28 * 28 = 0 and no inverse. Nearly collinear columns are worse in a way: the inverse exists, no error appears, and the weights come out huge and unstable.",
        topic="multicollinearity", level=3),
    tf("Standardising two highly correlated features (mean 0, variance 1) removes the multicollinearity between them.", False,
       "Does changing centimetres to metres change a correlation?",
       "Correlation does not depend on units or on shifting, so the standardised columns overlap exactly as much as before and the VIF is unchanged. Standardising helps gradient descent and makes penalties fair; it does not make features independent.",
       topic="multicollinearity", level=3),
    mcq("A coefficient has a standard error of 2.0 when its feature is unrelated to the others (VIF = 1). With everything else equal but VIF = 9, what would the standard error be, and why?",
        ["6.0: the variance is multiplied by 9, so the error by 3",
         "18.0: the standard error itself is multiplied by the VIF",
         "2.0: collinearity biases a coefficient but not its error",
         "0.67: shared information makes the estimate more precise"], 0,
        "The name says which quantity is inflated.",
        "VIF multiplies the VARIANCE of the coefficient. The standard error is the square root of the variance, so it grows by sqrt(9) = 3, from 2.0 to 6.0. The confidence interval is three times wider, which is how a truly useful feature ends up 'not significant'. The estimate stays unbiased.",
        diagram="""
 same estimate, two interval widths

 VIF = 1          |--*--|
 VIF = 9    |--------*--------|
""",
        topic="multicollinearity", level=3),
    mcq("A churn model uses app_opens and minutes_in_app, which move together in the training data (r = 0.97). Validation error is excellent. Then a new widget makes people open the app often but briefly. What is the risk?",
        ["Large opposite-signed weights stop cancelling, so predictions swing",
         "Nothing: collinearity never affects the predictions of a model",
         "The model cannot predict, as the new rows make X.T @ X singular",
         "Both weights shrink to zero, as the two features now disagree"], 0,
        "The model only ever saw the two features rise and fall together. What did it learn about each one alone?",
        "Collinear features often get weights like +50 and -48, which net out to +2 while the two move together. Collinearity is harmless for prediction only as long as that link holds. Once one feature moves alone, a weight of 50 acts unopposed. Ridge, or dropping one feature, keeps the weights small enough to survive the shift.",
        analogy="Like two tug-of-war teams leaning hard against each other: the rope stays still only while both keep pulling.",
        topic="multicollinearity", level=4),

    # ------------------------------------------------------------------ poly-interaction
    mcq("Fertiliser helps a crop only when there is enough water. Which new feature lets a linear model say 'the effect of fertiliser depends on water'?",
        ["The product fertiliser * water as a new column",
         "The sum fertiliser + water as a new column",
         "The square of the fertiliser amount as a new column",
         "A larger coefficient on the water column"], 0,
        "A sum lets each feature add its own fixed amount. Here the two have to act together.",
        "A product column is an interaction feature: its weight changes the slope of fertiliser as water changes. The sum adds nothing new, because the model already adds a weighted fertiliser and a weighted water.",
        analogy="Like tea and sugar: sugar improves the cup only if there is tea in it. The benefit of one depends on the amount of the other.",
        topic="poly-interaction", level=1),
    mcq("A scatter of fuel mileage against speed rises, peaks and falls again. A straight line cannot follow it. Which change lets linear regression follow the arch?",
        ["Add speed squared as a second column",
         "Add a second copy of the speed column",
         "Multiply the speed column by a constant",
         "Remove the intercept from the model"], 0,
        "The model can only add up weighted columns. Which new column is itself curved?",
        "With columns speed and speed^2 the model is b + w1 * speed + w2 * speed^2, and a negative w2 bends it into an arch. It is still linear regression: linear in the weights, curved in the input. A copy or a rescaled column gives the same straight line.",
        diagram="""
 mileage
   |        . . .
   |     .         .
   |   .             .
   | .                 .
   +----------------------- speed
""",
        topic="poly-interaction", level=1),
    out("import numpy as np\nx = np.array([0, 1, 2, 3])\ny = np.array([3, 6, 13, 24])\nprint(np.polyfit(x, y, 2).round(2).tolist())",
        ["[2.0, 1.0, 3.0]", "[3.0, 1.0, 2.0]", "[2.0, 3.0, 1.0]", "[1.0, 2.0, 3.0]"], 0,
        "Check the order in which np.polyfit returns its coefficients.",
        "Four points on a parabola are fitted exactly, so the coefficients are 2, 1 and 3. `np.polyfit` returns the highest power first: [2.0, 1.0, 3.0] means 2x^2 + 1x + 3. Reading the list in the other order silently swaps the curve's bend and its height.",
        question="The y values follow y = 2x^2 + x + 3 exactly. What does this print?",
        topic="poly-interaction", level=2),
    fill("sales = 10 + 2 * ads + 5 * festival + 3 * ads * festival, where festival is 0 or 1. In a festival week (festival = 1), each extra unit of ads adds ____ to the sales.",
         "5",
         "Set festival to 1 and collect every term that contains ads.",
         "With festival = 1 the ads terms are 2 * ads + 3 * ads = 5 * ads. In an ordinary week the slope is only 2. The interaction weight, 3, is the amount by which the slope changes.",
         diagram="""
 sales            festival = 1  (slope 5)
   |            /
   |          /        _ - festival = 0  (slope 2)
   |        /    _ - '
   |      / _ - '
   +------------------------ ads
 an interaction makes the lines non-parallel
""",
         topic="poly-interaction", level=2),
    tf("Adding the column x1 * x2 to a model that already has x1 and x2 cannot change the fit, because the product holds no information beyond the two columns.", False,
       "Can a weighted sum of x1 and x2 ever equal x1 * x2?",
       "A linear model can only form w1 * x1 + w2 * x2, and no choice of weights makes that equal to x1 * x2. The product is a new shape the model could not reach before. Compare the sum x1 + x2, which really is redundant and would be perfectly collinear.",
       topic="poly-interaction", level=2),
    out("import numpy as np\nfrom sklearn.preprocessing import PolynomialFeatures\nrow = np.ones((1, 3))                      # 3 features\nfor d in (2, 3, 4):\n    n = PolynomialFeatures(d, include_bias=False).fit_transform(row)\n    print(d, n.shape[1])",
        ["2 9\n3 19\n4 34", "2 6\n3 9\n4 12", "2 9\n3 27\n4 81", "2 10\n3 20\n4 35"], 0,
        "Degree 2 on features a, b, c keeps the 3 originals and adds 3 squares and 3 pairwise products.",
        "Degree 2 gives 3 + 3 + 3 = 9 columns. Degree 3 adds 10 cubic terms (19) and degree 4 adds 15 more (34). The count is not 3 * d and not 3^d, but it still climbs fast: 100 features at degree 2 make 5,150 columns. Without regularisation that many columns overfit.",
        topic="poly-interaction", level=3),
    out("import numpy as np\nx = np.array([1.0, 2.0, 3.0, 4.0, 5.0])\nc = x - x.mean()\na = np.corrcoef(x, x ** 2)[0, 1]\nb = np.corrcoef(c, c ** 2)[0, 1]\nprint(round(float(a), 2), round(float(abs(b)), 2))",
        ["0.98 0.0", "0.98 0.98", "1.0 0.0", "0.0 0.98"], 0,
        "After centring, x runs from -2 to 2. What does squaring do to -2 and +2?",
        "For positive x, x and x^2 rise together (0.98), so their coefficients are unstable. After centring, the square is the same for -2 and +2, so it no longer rises with x: correlation 0. Centring BEFORE building powers or products removes this self-made collinearity. The fitted curve is the same; only the coefficients become steadier and easier to read.",
        question="x runs from 1 to 5. The code prints the correlation between x and x^2, first as given and then after subtracting the mean of x. What does it print?",
        topic="poly-interaction", level=3),
    mcq("A fitted model is marks = 30 + 4 * hours - 3 * coaching + 2 * hours * coaching, where coaching is 0 or 1. Someone reads the -3 and says that coaching lowers marks. What is the correct reading?",
        ["-3 is the coaching gap at 0 hours; at 5 hours it is +7",
         "-3 is the average coaching gap across all study hours",
         "-3 is the coaching gap at the mean number of hours",
         "-3 shows that the interaction term should be removed"], 0,
        "Collect every term that contains coaching and try two values of hours.",
        "The coaching terms are (-3 + 2 * hours) * coaching. At 0 hours the gap is -3, at 5 hours it is -3 + 10 = +7. With an interaction in the model, a plain coefficient describes only the point where the other feature is 0, which may lie outside the data. Centre hours and the same coefficient becomes the gap at the average.",
        topic="poly-interaction", level=3),
    out("import numpy as np\nx = np.array([0.0, 1.0, 2.0, 3.0])\ny = np.array([0.0, 1.0, 0.0, 1.0])\nline = np.polyfit(x, y, 1)\ncubic = np.polyfit(x, y, 3)\nprint(round(float(np.polyval(line, 6)), 1),\n      round(float(np.polyval(cubic, 6)), 1))",
        ["1.4 56.0", "1.4 1.0", "1.4 0.0", "56.0 1.4"], 0,
        "A cubic through four points fits them exactly. What does x^3 do once x leaves the data range?",
        "The line predicts 1.4, a modest step beyond the data. The cubic passes through all four points and then shoots to 56 at x = 6, though no y in the data is above 1. High powers grow without limit outside the training range, so a polynomial that fits well inside it can be absurd just beyond it.",
        question="A line and a cubic are fitted to the same four points, whose y values are 0 or 1. Both then predict at x = 6, outside the data. What does this print?",
        diagram="""
 y |                              / cubic
   |                             /
 1 |    *       *               /   ___ line
 0 | *      *            ___---
   +-+--+---+---+--------------+--- x
     0  1   2   3              6
""",
        topic="poly-interaction", level=3),
    mcq("A model keeps the interaction temp * humidity and the column humidity, but the column temp was dropped because its p-value was high. What does the fitted model now assume?",
        ["Temperature has no effect at all when humidity is exactly 0",
         "Temperature has no effect at all at the average humidity",
         "Temperature and humidity have no joint effect on the target",
         "Temperature has the same effect at every level of humidity"], 0,
        "Write down the slope of the prediction with respect to temp.",
        "Without a temp column the slope with respect to temp is w * humidity, which is forced to 0 where humidity = 0. That zero point is an accident of units: shift humidity (centre it, say) and the fit changes. Keep the main effect of every feature that appears in an interaction. Its p-value only tests the slope at the other feature's zero, so it is no reason to drop it.",
        topic="poly-interaction", level=4),
    mcq("A degree-6 polynomial is fitted to a year of daily temperatures. Correcting one wrong reading in January visibly changes the fitted curve in December. Why, and what is the usual alternative?",
        ["Each power of x spans the whole range; use piecewise splines",
         "The degree is too low to isolate January; raise it to 12",
         "The readings are autocorrelated; shuffle the days before fitting",
         "Least squares weights early rows more; reverse the row order"], 0,
        "Over which days is the column x^6 non-zero?",
        "Every polynomial column is non-zero over the whole year, so each weight is set by all the points and a change anywhere moves the curve everywhere. Splines fit low-degree pieces joined smoothly at chosen points, so a change in January stays near January. That gives flexibility without the wild swings of a high degree.",
        analogy="Like one long steel ruler bent to fit the points: push it at one end and the far end moves. A spline is several short rulers hinged together.",
        topic="poly-interaction", level=4),

    # ------------------------------------------------------------------ regularised
    fill("Ridge adds alpha * (sum of squared coefficients) to the error. For coefficients [1, -2] and alpha = 3 the penalty is ____.",
         "15",
         "Square each coefficient, add them, then multiply.",
         "1^2 + (-2)^2 = 5, and 3 * 5 = 15. The sign of a coefficient does not matter, only its size, and a coefficient twice as large costs four times as much.",
         topic="regularised", level=1),
    mcq("Ridge regression adds a penalty, alpha * (sum of squared coefficients), to the squared error. You refit a ridge model with a larger alpha. What happens to the error on the TRAINING rows, and why would anyone accept that?",
        ["It rises or stays equal; the aim is lower error on new rows",
         "It falls, because the penalty removes noise from the training rows",
         "It falls at first, then rises once alpha passes its best value",
         "It stays exactly the same; only the error on new rows can change"], 0,
        "Plain least squares already has the lowest training error any line can have.",
        "alpha = 0 is least squares, the best possible fit to the training rows, so any penalty can only match or worsen that fit. The payoff is on unseen rows: smaller coefficients react less to the noise of one particular sample. That is why alpha is chosen on validation data.",
        topic="regularised", level=1),
    mcq("In ridge regression with an intercept, what does a very large alpha (a very heavy penalty on the slope) do to the fitted line?",
        ["Flattens it towards a horizontal line at the mean of y",
         "Pushes it down towards the horizontal line y = 0",
         "Tilts it more steeply so that it reaches the far points",
         "Leaves it in place and only removes the outlying points"], 0,
        "The penalty is on the slope. Is the intercept penalised?",
        "A huge alpha forces the slope towards 0. The intercept is not penalised, so the best remaining guess is one constant for everyone: the mean of y. The model has become the simplest possible one, and it underfits.",
        diagram="""
 y |          * /      alpha = 0: least squares
   |        * /
   |--------/--------  alpha huge: flat at mean(y)
   |    * /
   |  * /
   +-------------------- x
""",
        analogy="Like a tight budget on a road trip: with almost no fuel money you stop making detours and stay close to home.",
        topic="regularised", level=1),
    out("from sklearn.linear_model import Ridge\nX = [[0], [1], [2]]\ny = [0, 2, 4]\nm = Ridge(alpha=2).fit(X, y)\nprint(round(float(m.coef_[0]), 2), round(float(m.intercept_), 2))",
        ["1.0 1.0", "2.0 0.0", "1.0 0.0", "0.5 1.5"], 0,
        "The centred sums are Sxy = 4 and Sxx = 2. Where does alpha enter, and which point must the line still pass through?",
        "Least squares gives slope 4 / 2 = 2. Ridge adds alpha to the denominator: 4 / (2 + 2) = 1. The line still passes through the mean point (1, 2), so the intercept becomes 2 - 1 * 1 = 1. Ridge flattens the line around the centre of the data; it does not simply halve everything.",
        topic="regularised", level=2),
    fill("`ElasticNet(l1_ratio=...)` mixes the L1 and L2 penalties. With l1_ratio = 0 the penalty is pure L2, so the model behaves like ____ regression.",
         "ridge",
         "Which model uses the sum of squared coefficients as its penalty?",
         "l1_ratio is the share of the penalty that is L1. At 1 it is lasso, at 0 it is ridge, and in between you get some exact zeros together with ridge's steadiness on correlated features.",
         topic="regularised", level=2),
    out("import numpy as np\nX = np.array([[1.0, 1.0], [2.0, 2.0]])   # two identical columns\ny = np.array([2.0, 4.0])\nA = X.T @ X\nprint(round(float(np.linalg.det(A)), 2))\nw = np.linalg.solve(A + 1.0 * np.eye(2), X.T @ y)\nprint(w.round(2).tolist())",
        ["0.0\n[0.91, 0.91]", "0.0\n[1.0, 1.0]", "0.0\n[2.0, 0.0]", "1.0\n[0.91, 0.91]"], 0,
        "Adding alpha = 1 to the diagonal turns [[5, 5], [5, 5]] into [[6, 5], [5, 6]].",
        "X.T @ X is singular (determinant 0), so least squares has no single answer. Ridge solves (X.T @ X + alpha * I) w = X.T @ y, and the added diagonal makes the matrix invertible. Both weights come out as 10 / 11 = 0.91: equal by symmetry, and a little below the 1.0 that would fit exactly, because of the shrinkage.",
        topic="regularised", level=3),
    mcq("Least squares is unbiased, and ridge is deliberately biased towards zero. How can ridge still have the lower test error?",
        ["Its estimates vary less from sample to sample, which outweighs the bias",
         "Its bias cancels the noise in the test rows, so the errors net to zero",
         "Its training error is lower, and test error always follows training error",
         "Its coefficients are larger, so it reacts more strongly to the real signal"], 0,
        "Test error has two parts: being wrong on average, and jumping around from one sample to the next.",
        "Expected test error is bias squared plus variance plus noise. With few rows, many features or collinearity, least-squares coefficients swing a lot between samples. Ridge accepts a small systematic pull towards zero in exchange for a large cut in that swing. 'Unbiased' is not the same as 'accurate'.",
        analogy="Like two darts players: one scatters darts all around the bullseye, the other groups them tightly a little off-centre. The second one's darts land closer to the bullseye on average.",
        topic="regularised", level=3),
    mcq("Five sensors report almost the same temperature. Lasso keeps one of the five and zeroes the rest, and which one it keeps changes when the model is refitted on a new sample. Elastic net adds an L2 term to the L1 penalty. What does that change for these five features?",
        ["They tend to share the weight, because splitting it lowers the L2 cost",
         "They are all set to zero, because the two penalties add up on each one",
         "One is still kept, but the L2 term makes that choice the same each time",
         "They all keep large weights, because the L2 term cancels the L1 shrinkage"], 0,
        "For two twin features, work out the L1 cost and the L2 cost of the weights [2, 0] and of [1, 1].",
        "The L1 cost of [2, 0] and [1, 1] is the same, 2, so lasso has no reason to prefer either and settles on one twin almost by accident. The L2 cost is 4 against 2, so with elastic net an even split is cheaper, and near-copies enter or leave the model together (the grouping effect). Use it when correlated features should be kept or dropped as a group, and do not read lasso's 'dropped' as 'useless'.",
        topic="regularised", level=3),
    mcq("Ridge is often written as: minimise (sum of squared errors over all rows) + alpha * (sum of squared weights). scikit-learn's `Ridge` uses this form. You tune alpha = 10 on a 1,000-row sample, then refit on all 1,000,000 rows with alpha = 10. How strong is the regularisation now?",
        ["Far weaker: the error sum grew about 1,000 times, the penalty did not",
         "The same: alpha is a setting of the model and not of the data it sees",
         "Far stronger: the penalty is applied once for each row of the data",
         "The same: the error sum is divided by the number of rows before use"], 0,
        "Which of the two terms in the objective grows when rows are added?",
        "The error term is a sum over rows, so with 1,000 times the rows it is about 1,000 times larger, while alpha * sum(w^2) has not moved: the same alpha now barely shrinks anything. Retune on the full data, or scale alpha with the row count. Objectives built on the MEAN error (scikit-learn's `Lasso` and `ElasticNet` divide the error by the number of rows) keep roughly the same strength as the data grows, so check which form a library uses before reusing an alpha.",
        topic="regularised", level=3),
    out("import numpy as np\nfrom sklearn.linear_model import Lasso\nX = np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]])\ny = np.array([-4, -2, 0, 6])\nfor a in (1.0, 2.5, 3.5):\n    coef = Lasso(alpha=a).fit(X, y).coef_\n    print(a, int((coef != 0).sum()))",
        ["1.0 2\n2.5 1\n3.5 0", "1.0 2\n2.5 2\n3.5 2",
         "1.0 2\n2.5 2\n3.5 0", "1.0 1\n2.5 0\n3.5 0"], 0,
        "At w = 0 the error term pulls on weight j with a strength of |column j . y| / n. The penalty can hold a weight at zero only while alpha is at least that large.",
        "Column 1 . y / n = 12 / 4 = 3 and column 2 . y / n = 8 / 4 = 2. A weight leaves zero only when alpha drops below its own value: at alpha = 1 both are in, at 2.5 only the first, at 3.5 none. Ridge would keep both at every alpha. The smallest alpha that empties the model, max|X.T @ y| / n, is where an alpha grid should start, and features then enter one by one as alpha falls. (With correlated columns the later entry points shift, but the top of the grid is exact.)",
        question="Lasso here minimises (sum of squared errors) / (2n) + alpha * sum(|w|), the form scikit-learn uses. The two columns of X are centred and at right angles to each other, and y is centred. The code counts the non-zero coefficients at three values of alpha. What does it print?",
        topic="regularised", level=4),
    tf("As alpha increases in ridge regression, every individual coefficient moves steadily closer to zero.", False,
       "The penalty is on the total of the squares, not on each coefficient separately.",
       "Only the overall size (the sum of squares) is sure to shrink. With correlated features, one coefficient can grow or change sign while its partner shrinks: weights near [3, -1] on two near-twin features first move towards a shared positive value and only then shrink together. A coefficient path that crosses zero is not a bug.",
       topic="regularised", level=4),
    mcq("In terms of directions in feature space, why does ridge calm the unstable coefficients of collinear data?",
        ["It shrinks most along directions where the data barely varies",
         "It shrinks most along directions where the data varies widely",
         "It shrinks every direction by the same factor, 1 / (1 + alpha)",
         "It deletes the direction of least variance and keeps the rest"], 0,
        "Collinear columns leave one direction, such as x1 - x2, with almost no spread in the data. How well can the data pin down the weight along it?",
        "Collinearity means the data hardly varies along some direction (such as x1 - x2), so least squares divides by a tiny d^2 there (d is the data's spread along it, a singular value) and magnifies noise. Ridge multiplies the least-squares fit along each direction by d^2 / (d^2 + alpha), about 0.99 for d = 10 and 0.01 for d = 0.1 at alpha = 1: well-supported directions are left alone and the noisy one is damped. It is a soft version of dropping low-variance components.",
        diagram="""
 x2 |          . '
    |       . '
    |    . '        the data spreads along x1 + x2
    | . '           and hardly at all along x1 - x2
    +---------------- x1
""",
        topic="regularised", level=4),

    # ------------------------------------------------------------------ log-odds
    out("for p in (0.5, 0.8):\n    print(p, round(p / (1 - p), 2))",
        ["0.5 1.0\n0.8 4.0", "0.5 0.5\n0.8 0.8", "0.5 1.0\n0.8 1.6", "0.5 2.0\n0.8 1.25"], 0,
        "Odds compare the chance of yes with the chance of no.",
        "Odds = p / (1 - p). At p = 0.5 yes and no are equally likely: odds 1. At p = 0.8 it is 0.8 / 0.2 = 4, four chances of yes for each chance of no. Odds can be any positive number, while a probability stops at 1.",
        question="Odds are the probability of yes divided by the probability of no. What does this print?",
        topic="log-odds", level=1),
    mcq("Why is plain linear regression a poor way to predict the probability that a loan defaults (yes = 1, no = 0)?",
        ["Its line can go below 0 or above 1, which no probability can",
         "It cannot use more than one feature when the target is 0 or 1",
         "It needs the target to take at least three different values",
         "Its coefficients cannot be negative when the target is 0 or 1"], 0,
        "Follow a straight line far enough to the right or the left.",
        "A straight line keeps rising or falling for ever, so for extreme inputs it predicts 1.3 or -0.2, which are not probabilities. Logistic regression lets the line predict the log-odds, which may be any number, and bends it into an S-curve that stays between 0 and 1.",
        diagram="""
 1 |- - - - - - - - -/- - -     ______
   |               /           /
   |             /            /
 0 |- - - - - -/- - - - -  __/
   |         /
   straight line: leaves 0..1   S-curve: stays inside
""",
        topic="log-odds", level=1),
    fill("Odds of 3 (\"three to one\") mean 3 chances of yes for every 1 chance of no. As a probability of yes, that is ____.",
         "0.75",
         "How many chances are there in total?",
         "3 chances out of 3 + 1 = 4, so p = 3 / 4 = 0.75. In general p = odds / (1 + odds), the reverse of odds = p / (1 - p).",
         topic="log-odds", level=1),
    out("import math\nw, b, x = 0.5, -2.0, 6\nz = w * x + b\nprint(z, round(1 / (1 + math.exp(-z)), 2))",
        ["1.0 0.73", "1.0 0.27", "-1.0 0.27", "1.0 0.5"], 0,
        "First the log-odds z = w * x + b, then the sigmoid. Is z positive or negative?",
        "z = 0.5 * 6 - 2 = 1.0. That is the log-odds. A positive log-odds means a probability above 0.5: 1 / (1 + e^-1) = 0.73. A z of -1 would give the mirror image, 0.27.",
        topic="log-odds", level=2),
    tf("If the log-odds double from 1 to 2, the predicted probability also doubles.", False,
       "sigmoid(1) is about 0.73. Can a probability double from there?",
       "Log-odds of 1 give p = 0.73 and log-odds of 2 give p = 0.88. The model is linear in the log-odds only. Probability follows an S-curve, so equal steps in log-odds give unequal steps in probability.",
       topic="log-odds", level=2),
    out("import math\ns = lambda z: 1 / (1 + math.exp(-z))\nprint(round(s(1) - s(0), 2), round(s(4) - s(3), 2))",
        ["0.23 0.03", "0.23 0.23", "0.03 0.23", "0.25 0.25"], 0,
        "Where is the S-curve steepest: in the middle or near its flat ends?",
        "From z = 0 to 1 the probability goes from 0.50 to 0.73. From z = 3 to 4 it goes from 0.95 to 0.98. The slope of the curve is w * p * (1 - p), largest at p = 0.5, where it equals w / 4. So a coefficient changes the probability by at most a quarter of its value per unit of x, and by much less for cases that are already near 0 or 1.",
        question="Both differences raise the log-odds by exactly 1. What does this print?",
        diagram="""
 p
 1.0 |                   ________
     |               _--          z: 3 -> 4  barely moves
 0.5 |- - - - - - -/
     |          _-                z: 0 -> 1  moves a lot
 0.0 |________--
     +------------+-------------- z
                  0
""",
        topic="log-odds", level=3),
    out("for p in (0.01, 0.5, 0.9):\n    odds = 2 * p / (1 - p)          # the odds double\n    print(p, round(odds / (1 + odds), 2))",
        ["0.01 0.02\n0.5 0.67\n0.9 0.95", "0.01 0.02\n0.5 1.0\n0.9 1.8",
         "0.01 0.02\n0.5 0.75\n0.9 0.95", "0.01 0.01\n0.5 0.5\n0.9 0.9"], 0,
        "At p = 0.5 the odds are 1. Double them and convert back to a probability.",
        "Doubling the odds takes 0.01 to 0.02, 0.5 to 0.67 and 0.9 to 0.95. Only for a rare outcome does 'odds doubled' mean roughly 'probability doubled'. Reporting an odds ratio of 2 as 'twice as likely' is wrong for common outcomes.",
        question="A feature's coefficient doubles the odds (e^w = 2). The code shows the new probability for three starting probabilities. What does it print?",
        topic="log-odds", level=3),
    mcq("Logistic regression assumes ln(p / (1 - p)) = z, where z = b + w * x. Solving this for p gives which formula?",
        ["p = 1 / (1 + e^(-z))", "p = 1 / (1 + e^z)", "p = e^z / (1 - e^z)", "p = 1 - e^(-z)"], 0,
        "Exponentiate both sides, then collect the terms that contain p.",
        "p / (1 - p) = e^z, so p = e^z - p * e^z, so p * (1 + e^z) = e^z and p = e^z / (1 + e^z) = 1 / (1 + e^(-z)). The sigmoid is not an arbitrary squashing function: it is exactly the inverse of the log-odds.",
        topic="log-odds", level=3),
    out("import math\nz = 0.0                 # log-odds from the model\nkeep = 0.1              # share of normal rows kept\nz_true = z + math.log(keep)\nprint(round(1 / (1 + math.exp(-z_true)), 2))",
        ["0.09", "0.5", "0.91", "0.05"], 0,
        "Dropping 9 of every 10 normal rows made the odds of fraud look 10 times too high.",
        "Keeping 1 in 10 negatives multiplies the true odds of fraud by 10 at every input. A model that fits the sampled data therefore learns log-odds that are ln(10) too high: the shift lands in the intercept, and the slopes are untouched when the logistic form really fits the data (otherwise the correction is approximate). Subtracting ln(10) gives odds of 1 to 10, so p = 1 / 11 = 0.09. Ranking is unaffected, but a threshold or an expected-loss sum on the raw 0.5 would be badly off.",
        question="A fraud model was trained on data that kept every fraud row but only 1 in 10 normal rows. For one transaction it outputs log-odds 0, a probability of 0.5. The code corrects for the sampling. What does it print?",
        analogy="Like a survey taken outside a cricket stadium: the share of cricket fans is inflated by where you asked, and has to be scaled back for the whole city.",
        topic="log-odds", level=4),
    mcq("In hospital data the risk of a complication is high for the very young and the very old and low in between. A logistic regression on age alone gets a coefficient near 0 and an AUC near 0.5. Why?",
        ["Linear log-odds can only rise or only fall with age, never both",
         "Age must be standardised before a logistic model can use it",
         "The sigmoid flattens near 0 and 1, which hides both extremes",
         "Logistic regression needs equal numbers of the two outcomes"], 0,
        "Sketch b + w * age against age and pass it through an S-curve. Can the result be U-shaped?",
        "b + w * age is a straight line, and the sigmoid keeps its direction, so the predicted risk is monotonic in age. A U-shaped risk has no good monotonic fit, so the best w is about 0 and the model predicts the base rate for everyone. Adding age^2, or age bands, lets the log-odds bend.",
        diagram="""
 risk
   | *                   *
   |   *               *
   |     *  *  *  *  *
   +------------------------ age
""",
        topic="log-odds", level=3),

    # ------------------------------------------------------------------ mle-logloss
    mcq("Two models forecast P(rain) for three days, and it rained on all three. Model A said 0.9, 0.8 and 0.9. Model B said 0.5 each day. In maximum-likelihood terms, why is A the better model?",
        ["A gave what actually happened a higher joint probability",
         "A's forecasts are further from 0.5, which always scores higher",
         "A's forecasts change from day to day, which shows it has learned",
         "A has the smaller average forecast, so it is the more cautious"], 0,
        "Multiply each model's probabilities for the three rainy days.",
        "The likelihood is the probability a model gave to what really happened: 0.9 * 0.8 * 0.9 = 0.648 for A against 0.5^3 = 0.125 for B. Being far from 0.5 helps only when you are right. Had all three days been dry, A would score 0.1 * 0.2 * 0.1 = 0.002.",
        analogy="Like marking a weather forecaster: the one who said 90% before the days it rained was more believable than the one who always said 50-50.",
        topic="mle-logloss", level=1),
    out("p = [0.9, 0.8, 0.3]      # predicted P(y = 1)\ny = [1, 1, 0]\nlike = 1.0\nfor pi, yi in zip(p, y):\n    like *= pi if yi == 1 else 1 - pi\nprint(round(like, 3))",
        ["0.504", "0.216", "2.4", "0.72"], 0,
        "For a row labelled 0, the probability the model gave to the truth is 1 - p.",
        "The model gave the true labels probabilities 0.9, 0.8 and 1 - 0.3 = 0.7. Their product, 0.504, is the likelihood. Multiplying in 0.3 for the last row (0.216) would reward the model for expecting a 1 that did not happen.",
        topic="mle-logloss", level=1),
    out("import math\np = [0.5] * 2000              # probability given to each row's label\nprint(math.prod(p), round(sum(math.log(v) for v in p), 1))",
        ["0.0 -1386.3", "0.0 -inf", "1e-602 -1386.3", "1e-602 -602.1"], 0,
        "Compare 0.5 ** 2000, about 10^-602, with the smallest positive float64, about 10^-324.",
        "The product is too small for a float and underflows to exactly 0.0. It would do so for every setting of the weights, so it cannot tell a good model from a bad one. The sum of logs is an ordinary number, 2000 * ln(0.5) = -1386.3. The log is an increasing function, so the weights that maximise the sum of logs also maximise the product. This is why training code works with log-likelihoods.",
        question="A likelihood is the product of the probabilities a model gave to the labels of 2,000 rows. The code computes it directly and then as a sum of logs. What does it print?",
        topic="mle-logloss", level=2),
    fill("For one row, the gradient of the log loss with respect to the log-odds z is p - y. A row with label y = 1 and prediction p = 0.9 has gradient ____.",
         "-0.1",
         "Subtract the label from the prediction.",
         "0.9 - 1 = -0.1: a small push upward, because the row is already nearly right. A prediction of 0.1 for the same row would give -0.9. The push is proportional to the error, which keeps training focused on the rows the model gets wrong.",
         topic="mle-logloss", level=2),
    tf("For logistic regression, maximising the likelihood and minimising the log loss choose the same weights.", True,
       "Log loss is built from the log-likelihood. What is done to it?",
       "Log loss = -(1 / n) * log-likelihood. Taking the log does not move the best point, the minus sign turns 'maximise' into 'minimise', and dividing by n only rescales. They are one criterion written two ways.",
       topic="mle-logloss", level=2),
    out("x, y = [1, 2], [0, 1]\nw, lr = 0.0, 1.0\np = [0.5, 0.5]                      # sigmoid(0 * x) for both rows\ngrad = sum((pi - yi) * xi for pi, yi, xi in zip(p, y, x)) / 2\nw -= lr * grad\nprint(grad, w)",
        ["-0.25 0.25", "0.25 -0.25", "-0.5 0.5", "0.0 0.0"], 0,
        "Each row contributes (p - y) * x. One row pushes w down and the other pushes it up harder.",
        "Row 1: (0.5 - 0) * 1 = 0.5. Row 2: (0.5 - 1) * 2 = -1.0. The mean is -0.25, so w moves to 0 - 1.0 * (-0.25) = 0.25. A positive w is right: the larger x belongs to the positive row. The gradient has the same form as in linear regression, error times input.",
        question="One step of gradient descent on the log loss of the model p = sigmoid(w * x), starting at w = 0. What does this print?",
        topic="mle-logloss", level=3),
    mcq("Why is squared error on the sigmoid output a poor loss for training logistic regression, compared with log loss?",
        ["A confidently wrong row gets almost no gradient, so it stays wrong",
         "Squared error cannot be computed when the label is exactly 0 or 1",
         "Squared error punishes confident mistakes so hard that weights explode",
         "Squared error needs balanced classes before it can be minimised"], 0,
        "The gradient of squared error through a sigmoid contains the factor p * (1 - p).",
        "With squared error the gradient is (p - y) * p * (1 - p) * x. If the true label is 1 and p is near 0, the factor p * (1 - p) is near 0 and the row hardly moves the weights. The loss is also no longer convex. Log loss cancels that factor: its gradient is (p - y) * x, largest exactly when the model is most wrong.",
        diagram="""
 true label 1, model says p = 0.01

 loss            gradient factor      effect
 squared error   (p-y) * p * (1-p)    about -0.01: stalls
 log loss        (p-y)                about -0.99: big fix
""",
        analogy="Like a teacher who gives the least feedback to the student who is most confidently wrong.",
        topic="mle-logloss", level=3),
    out("import math\ny = [1, 1, 1, 0]\np = sum(y) / len(y)\nloss = -sum(math.log(p if t else 1 - p) for t in y) / 4\nprint(p, round(loss, 2))",
        ["0.75 0.56", "0.75 0.69", "0.5 0.69", "0.75 0.29"], 0,
        "Three rows cost -ln(0.75) each and one row costs -ln(0.25). Average them.",
        "With no features the best constant is the share of positives, 0.75. Its log loss is (3 * 0.288 + 1.386) / 4 = 0.56. That is the baseline a real model has to beat. The familiar 0.69 (ln 2) is the baseline only when the classes are balanced, so judging against 0.69 on skewed data flatters a useless model.",
        question="A model with no features must predict one probability for every row, and maximum likelihood sets it to the share of positives. What does this print?",
        topic="mle-logloss", level=3),
    out("from sklearn.linear_model import LogisticRegression\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 0, 1, 0, 1, 1]\nm = LogisticRegression(penalty=None).fit(X, y)\np = m.predict_proba(X)[:, 1]\nprint(round(float(p.sum()), 1), sum(y))",
        ["3.0 3", "2.5 3", "3.5 3", "6.0 3"], 0,
        "Write down the gradient of the log loss with respect to the intercept. What is its value at the optimum?",
        "The intercept's gradient is sum(p - y), and it is zero at the maximum-likelihood fit, so the predicted probabilities add up to the number of positives (to within the solver's tolerance). The model's average prediction matches the base rate of its training data. This needs only an unpenalised intercept, so a mismatch points to an unfinished fit, a penalised intercept, or training data sampled differently from the data being scored.",
        question="The model is fitted with an intercept and no regularisation. The code adds up the predicted probabilities of class 1 over the training rows and counts the actual positives. What does it print?",
        topic="mle-logloss", level=4),
    mcq("Two engineers fit the same unregularised logistic regression to the same data with different solvers and starting weights. The classes overlap and no feature is redundant. What should they expect?",
        ["The same weights up to solver tolerance: the loss has one minimum",
         "Different weights with similar loss: log loss has many local minima",
         "The same loss but mirrored signs: the sigmoid is symmetric about 0",
         "Different weights: only gradient descent reaches the global minimum"], 0,
        "The curvature of the log loss is X.T @ diag(p * (1 - p)) @ X. Can it be negative?",
        "Every p * (1 - p) is positive, so that curvature matrix is positive definite when the columns of X are independent: the loss is a single bowl with one lowest point. If two runs disagree, look for unfinished optimisation (a ConvergenceWarning), unscaled features or different penalty settings, not bad luck. The guarantee fails for separable or collinear data, where the minimum is at infinity or not unique.",
        topic="mle-logloss", level=4),

    # ------------------------------------------------------------------ multiclass
    mcq("You must sort fruit photos into apple, banana, mango or orange using only yes/no logistic models. With one-vs-rest, how many models are trained and how is the answer picked?",
        ["Four, one per fruit; the most confident 'yes' wins",
         "Six, one per pair of fruits; the majority vote wins",
         "One, with four outputs that are forced to sum to 1",
         "Two, splitting the fruits into halves and then again"], 0,
        "'Rest' means each model lumps all the other classes together.",
        "One-vs-rest trains one binary model per class: apple or not, banana or not, and so on. A new photo goes to all four and the class whose model gives the highest score wins. Six pairwise models with voting is one-vs-one, and a single model with outputs summing to 1 is softmax regression.",
        analogy="Like four specialists who are each asked 'is this one yours?'. The case goes to whoever says yes most firmly.",
        topic="multiclass", level=1),
    out("import numpy as np\nz = np.array([2.0, 1.0, 0.0])\np = np.exp(z) / np.exp(z).sum()\nprint(p.round(2).tolist())",
        ["[0.67, 0.24, 0.09]", "[0.67, 0.33, 0.0]", "[0.88, 0.73, 0.5]", "[0.33, 0.33, 0.33]"], 0,
        "e^2 is about 7.4, e^1 about 2.7 and e^0 is 1. Each is divided by their total.",
        "The total is about 11.1, so the shares are 7.4 / 11.1 = 0.67, 2.7 / 11.1 = 0.24 and 1 / 11.1 = 0.09. Softmax keeps the order of the scores, makes every value positive (even a score of 0 gets a share) and makes them sum to 1. Dividing the raw scores by their sum is not softmax.",
        question="Softmax turns class scores into probabilities: each is e^score divided by the total. What does this print?",
        topic="multiclass", level=1),
    tf("In a 3-class softmax model, raising the score of one class lowers the probabilities of the other two, even if their own scores stay the same.", True,
       "All three probabilities share one denominator.",
       "Each probability is e^score divided by the sum over all classes. Raising one score enlarges that shared denominator, so the other two shares shrink. The classes compete for a total of 1, which is right when exactly one class can be true.",
       topic="multiclass", level=1),
    mcq("Scores of [1, 0, 0] for three classes give softmax probabilities of about [0.58, 0.21, 0.21]. Another row gets the scores [101, 100, 100]. What are its softmax probabilities?",
        ["[0.58, 0.21, 0.21]: only the gaps between the scores matter",
         "[0.34, 0.33, 0.33]: 101 and 100 are nearly the same size",
         "[1.00, 0.00, 0.00]: bigger scores make the softmax sharper",
         "[0.42, 0.29, 0.29]: a shift pulls the shares towards equal"], 0,
        "Write e^(z + 100) as e^z * e^100 and look for what cancels.",
        "e^(z + 100) = e^z * e^100, and the factor e^100 appears in the numerator and in every term of the denominator, so it cancels: the result is [0.58, 0.21, 0.21] again. MULTIPLYING the scores by a constant would sharpen the softmax; adding one does nothing. Libraries use this to subtract the largest score before exponentiating, which avoids overflow.",
        topic="multiclass", level=2),
    out("import math\np = [0.7, 0.2, 0.1]      # predicted probabilities, 3 classes\ntrue = 1\nprint(round(-math.log(p[true]), 2))",
        ["1.61", "0.36", "2.3", "0.2"], 0,
        "Only the probability given to the true class enters the loss.",
        "The true class is index 1, which got 0.2, so the loss is -ln(0.2) = 1.61. The 0.7 given to a wrong class is not used directly: it hurts only by leaving little for the right one. Had the true class been index 0, the loss would be -ln(0.7) = 0.36.",
        question="The multiclass log loss (cross-entropy) for one row is -ln(probability given to the true class). What does this print?",
        topic="multiclass", level=2),
    fill("One-vs-one trains a separate binary model for every pair of classes. For 5 classes that is ____ models.",
         "10",
         "Each class meets each of the 4 others, and A against B is the same model as B against A.",
         "5 * 4 / 2 = 10 pairs. One-vs-rest would need only 5 models. One-vs-one trains more models, but each sees only the rows of its two classes, which suits methods that scale badly with the number of rows.",
         topic="multiclass", level=2),
    tf("A softmax over the two scores [z, 0] gives the first class the same probability as sigmoid(z).", True,
       "Write e^z / (e^z + e^0) and divide the top and the bottom by e^z.",
       "e^z / (e^z + 1) = 1 / (1 + e^(-z)), which is the sigmoid. Binary logistic regression is a 2-class softmax with one class's score fixed at 0, so z is the DIFFERENCE between the two class scores.",
       topic="multiclass", level=3),
    mcq("A news app tags each article with any of sports, business and politics. An article on cricket-league finances should get both sports and business. Which output on top of the linear scores suits this?",
        ["One sigmoid per tag, each with its own yes/no decision",
         "One softmax over the three tags, keeping the top two",
         "One softmax over the three tags, keeping the largest",
         "One sigmoid shared by the tags, keeping the largest"], 0,
        "Softmax makes the tags compete for a total of 1. Should 'sports' lose probability because 'business' is also true?",
        "This is a multi-label problem: the tags are not exclusive. Softmax would force sports and business to share one unit of probability, and 'top two' fails for articles with one tag or three. Independent sigmoids let each tag be judged alone, so an article can score 0.9 on two tags at once.",
        analogy="Like a web form: softmax is a set of radio buttons (pick exactly one), sigmoids are checkboxes (tick all that apply).",
        topic="multiclass", level=3),
    mcq("A 3-class softmax regression has one weight vector per class. You subtract the same vector v from all three. What happens to the predicted probabilities, and what follows from that?",
        ["Nothing changes, so without a penalty the weights are not unique",
         "Nothing changes, so one of the classes can never be predicted",
         "They all move towards 1/3, so the weights must be kept normalised",
         "They swap between classes, so the class order must be fixed first"], 0,
        "Every class score drops by the same amount, v . x. What does softmax do with a shift common to all scores?",
        "A common shift cancels in the softmax, so infinitely many weight sets give identical predictions: K classes need only K - 1 free vectors. Software either fixes one class at zero (as binary logistic regression does) or lets an L2 penalty choose the set whose vectors sum to zero. So a single class's weights mean little alone; read the differences between classes.",
        topic="multiclass", level=4),
    mcq("Three balanced classes are trained one-vs-rest. For one row the three raw outputs are 0.62, 0.58 and 0.10, and a colleague treats 0.62 against 0.58 as a meaningful margin. What is the weakness?",
        ["The models were fitted separately, so their scales are not comparable",
         "The outputs sum to 1.30, which proves that one of the models is broken",
         "One-vs-rest is valid only when the classes are heavily imbalanced",
         "The sigmoid outputs are log-odds and must be exponentiated first"], 0,
        "Each model solved its own 1-against-2 problem. Did anything tie the three together during training?",
        "Each binary model has its own intercept and its own 'rest' group, and nothing in training made their outputs agree with one another, so a small gap between two of them is weak evidence. A sum of 1.30 is normal for one-vs-rest. Softmax regression trains all the scores jointly against one loss, which makes them comparable and makes the probabilities sum to 1.",
        diagram="""
 model A: class 1 vs {2, 3}  ->  0.62
 model B: class 2 vs {1, 3}  ->  0.58
 model C: class 3 vs {1, 2}  ->  0.10
""",
        topic="multiclass", level=4),

    # ------------------------------------------------------------------ coefficients
    mcq("A model fitted on adults is weight = -95 + 0.9 * height (kg, with height in cm). What does the intercept -95 stand for, and how far should you trust it?",
        ["The predicted weight at a height of 0 cm, far outside the data",
         "The average weight of all the adults in the training data",
         "The weight added for each extra centimetre of a person's height",
         "The typical size of the model's error, measured in kilograms"], 0,
        "Put height = 0 into the formula.",
        "The intercept is the prediction when every feature is 0. Nobody is 0 cm tall, so -95 is only where the line happens to cross the axis, which is why it can be an impossible weight. If you subtract the mean from height first, the intercept becomes the predicted weight of a person of average height, which is readable.",
        topic="coefficients", level=1),
    fill("A model is price = 50 - 2 * age (lakh rupees, age in years). Going from a 5-year-old flat to an 8-year-old flat changes the predicted price by ____ lakh.",
         "-6",
         "Three more years, each worth the age coefficient.",
         "The coefficient -2 is the change per extra year, so three years change the price by 3 * (-2) = -6. The sign gives the direction and the size gives the change per unit.",
         topic="coefficients", level=1),
    mcq("A salary model has coefficients 2.0 for years of experience and 0.001 for monthly sales in rupees. Experience has a standard deviation of 3 years and sales of 10,000 rupees. Which feature moves the prediction more for a typical (one standard deviation) change?",
        ["Sales: 0.001 * 10,000 = 10 beats 2.0 * 3 = 6",
         "Experience: its coefficient is 2,000 times larger",
         "Experience: 2.0 / 3 = 0.67 beats 0.001 / 10,000",
         "Neither: different units can never be compared"], 0,
        "A coefficient is 'per one unit'. How big is one typical step of each feature?",
        "A raw coefficient depends on the unit: one rupee is a tiny step, one year a big one. Multiply each coefficient by its feature's standard deviation to compare typical moves: 10 for sales against 6 for experience. Standardising the features before fitting gives these comparable coefficients directly.",
        topic="coefficients", level=2),
    mcq("A least-squares rent model one-hot encodes city as Pune, Mumbai and Delhi and drops the Pune column. It gives city_Mumbai = 12 and city_Delhi = 5. The model is refitted with the Mumbai column dropped instead. What is the new coefficient of city_Delhi, and do the predictions change?",
        ["-7, the Delhi gap from Mumbai; the predictions stay the same",
         "5, the fixed level of Delhi; the predictions stay the same",
         "-7, the Delhi gap from Mumbai; every prediction falls by 12",
         "17, the two gaps added up; the predictions stay the same"], 0,
        "A dummy coefficient is a gap from whichever city has no column. Which city is that after the refit?",
        "With Pune dropped, each coefficient is the gap from a similar Pune flat: Mumbai +12, Delhi +5. With Mumbai dropped the gaps are measured from Mumbai, so Delhi becomes 5 - 12 = -7 and Pune -12, and the intercept rises by 12 to make up for it. It is the same fitted model written another way, so no prediction moves. A dummy coefficient is never an absolute level: always say which category is the baseline.",
        diagram="""
 city      city_Mumbai   city_Delhi
 Pune           0            0
 Mumbai         1            0
 Delhi          0            1
""",
        analogy="Like floor numbers in a building: change which floor you call zero and every number changes, but the building does not.",
        topic="coefficients", level=2),
    tf("If a feature's coefficient in a logistic regression is negative, then e^coefficient is negative, so the odds become negative.", False,
       "What is the sign of e raised to any power?",
       "e^x is positive for every x. A negative coefficient gives a factor between 0 and 1: e^(-0.69) = 0.5 halves the odds for each extra unit. A positive coefficient gives a factor above 1, and a coefficient of 0 gives exactly 1, meaning no change.",
       topic="coefficients", level=2),
    out("coef, se = 1.2, 0.8\nlo, hi = coef - 1.96 * se, coef + 1.96 * se\nprint(round(lo, 2), round(hi, 2), lo < 0 < hi)",
        ["-0.37 2.77 True", "-0.37 2.77 False", "0.4 2.0 False", "0.4 2.0 True"], 0,
        "The interval reaches 1.96 standard errors on each side of the estimate.",
        "1.96 * 0.8 = 1.57, so the interval runs from -0.37 to 2.77 and contains 0. The data fits 'no effect' and also an effect as large as 2.77. 'Not significant' does not mean 'no effect': the estimate is simply too imprecise to tell, and more data or less collinearity would narrow it.",
        question="A coefficient is estimated as 1.2 with a standard error of 0.8. The code builds the approximate 95% confidence interval and checks whether it contains 0. What does it print?",
        topic="coefficients", level=3),
    fill("A model predicts ln(salary), and the coefficient of years of experience is 0.05. Each extra year multiplies the predicted salary by e^0.05, an increase of about ____ percent.",
         "5",
         "For a small c, e^c is close to 1 + c.",
         "e^0.05 = 1.051, about a 5% rise per year. With a log target, coefficients act as percentage changes, not rupee amounts. The shortcut holds only for small coefficients: 0.7 means e^0.7 = 2.01, a doubling, not +70%.",
         topic="coefficients", level=3),
    mcq("A price model with area and bedrooms gives bedrooms a NEGATIVE coefficient, although flats with more bedrooms cost more on average. What is the most sensible reading?",
        ["At a fixed area, more bedrooms means smaller rooms, worth less",
         "The model is broken, because a real effect cannot change its sign",
         "Bedrooms should be removed, because its true effect on price is zero",
         "The area coefficient is wrong and has absorbed the bedroom effect"], 0,
        "The coefficient compares flats that have the SAME area.",
        "A coefficient answers 'what if this feature changes and the others stay put?'. More bedrooms in the same area means cramped rooms. On average, bigger flats have more bedrooms, and that is where the positive raw link comes from. Both are true: they answer different questions. If the two features are almost collinear, also check the interval, since the sign may simply be unstable.",
        topic="coefficients", level=3),
    tf("A coefficient with a very small p-value, such as 0.0001, must have a large effect on the prediction.", False,
       "What happens to standard errors when the dataset has ten million rows?",
       "A p-value measures how sure you are that the effect is not zero, not how big it is. With millions of rows the standard errors are tiny, so an effect of 0.01% can have p = 0.0001. Judge the size from the coefficient times a realistic change in the feature, and the certainty from the interval.",
       topic="coefficients", level=3),
    out("import numpy as np\nx = np.array([1.0, 2.0, 5.0, 6.0])\ny = np.array([5.0, 4.0, 9.0, 8.0])\ng = np.array([0.0, 0.0, 1.0, 1.0])        # which city\npooled = np.polyfit(x, y, 1)[0]\nX = np.c_[np.ones(4), x, g]\nwithin = np.linalg.lstsq(X, y, rcond=None)[0][1]\nprint(round(float(pooled), 2), round(float(within), 2))",
        ["0.88 -1.0", "0.88 0.88", "-1.0 0.88", "-1.0 -1.0"], 0,
        "Inside each city, look at what happens to y when x goes up by 1.",
        "Across all four rows y rises with x (slope 0.88), because the second city is higher on both. Inside each city y falls by 1 per unit of x, and adding the city column reveals it: -1.0. This is Simpson's paradox. A coefficient is conditional on what else is in the model, and a missing grouping variable can reverse its sign.",
        question="Rows 0-1 come from one city and rows 2-3 from another. The code fits y on x alone, then on x plus a city column, and prints the coefficient of x each time. What does it print?",
        diagram="""
 y |                  B
   |                     B
   |   A
   |      A
   +-------------------------- x
 inside a city: y falls as x rises
 across the cities: y rises with x
""",
        topic="coefficients", level=4),
    out("import numpy as np\nfrom sklearn.linear_model import LogisticRegression\ndose = np.array([[0]] * 6 + [[1]] * 5)       # grams\ny = [1, 1, 1, 0, 0, 0] + [1, 1, 1, 1, 0]\nfor s in (1, 1000):                           # grams, then mg\n    m = LogisticRegression().fit(dose * s, y)\n    print(s, round(float(m.predict_proba([[s]])[0, 1]), 1))",
        ["1 0.7\n1000 0.8", "1 0.8\n1000 0.8", "1 0.8\n1000 0.7", "1 0.7\n1000 0.5"], 0,
        "The default settings put an L2 penalty on the coefficient. In which unit does the coefficient have to be large?",
        "Without a penalty both fits would give the dosed group its observed rate, 4 / 5 = 0.8, with a coefficient 1,000 times smaller in milligrams. But the default `LogisticRegression` penalises the coefficient's size. In grams the coefficient it needs (about 1.4) is costly, so it is shrunk and the prediction is pulled towards the overall rate: 0.7. In milligrams the needed coefficient is tiny, the penalty costs almost nothing, and the fit reaches 0.8. With regularisation, coefficients AND predictions depend on the units, so standardise before fitting and before reading coefficients.",
        question="Six patients got no drug and five got a dose of 1 gram; y = 1 means the patient recovered, and 4 of the 5 dosed patients did. scikit-learn's `LogisticRegression` is fitted with its default settings, first with the dose in grams (0 or 1) and then in milligrams (0 or 1000). Each time it scores a dosed patient. What does this print?",
        topic="coefficients", level=4),
]
