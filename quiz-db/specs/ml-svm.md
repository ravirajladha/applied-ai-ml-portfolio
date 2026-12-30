# SVMs & Kernels: coverage spec

**Ladder:** Stage 1 · ML Fundamentals › Algorithms in Depth   ·   **Prerequisites:** ml-models (the overview of SVMs: widest gap, support vectors, C, RBF), ml-overfitting (bias and variance, regularisation), NumPy basics (dot product, `np.exp`)
**Why it matters for AI/ML:** The support vector machine is the cleanest place to learn three ideas that come back everywhere: a margin (confidence, not only correctness), a loss that ignores easy points (hinge), and a kernel (a similarity function standing in for features). On small and medium tabular or text data it is still a strong baseline, and "explain the kernel trick" is a standard interview question.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `max-margin` | The maximum-margin idea | many lines separate; the margin of a boundary; why a wide street is safer | the fitted boundary sits in the middle of the gap; margin edges score -1 and +1; distance of a point from the boundary | rescaling `w` and `b` leaves the boundary unchanged; widest street = shortest `w`; one convex problem with one optimum | why the margin, not the dimension, controls capacity |
| 2 | `support-vectors` | Support vectors | which points decide the boundary; far points are not support vectors; counting them in a picture | deleting or moving a non-support point and a support point; the model stores only support vectors | points inside the margin and misclassified points are support vectors too; reading a high support-vector count | weights capped at `C` for violators and below `C` on the edge; the leave-one-out bound |
| 3 | `soft-margin` | Soft margin and `C` | why a hard margin fails on one bad point; violations at a price; small `C` keeps the wide street | small `C` ignores an outlier, large `C` chases it; slack and where the point lies; `C` is not chosen by training accuracy | the objective as a sum of two costs; more support vectors as `C` falls | `C` multiplies a sum over rows; a per-class `C` on unbalanced data |
| 4 | `hinge-loss` | Hinge loss | `max(0, 1 - y * score)` on easy numbers; correct but inside the margin still costs; zero from 1 upwards | total hinge loss vs a count of mistakes; why the loss asks for 1, not 0 | hinge vs log loss in numbers; the gradient is zero for easy points; squared hinge and outliers | separable data: hinge reaches zero, log loss never does; why the scores are not probabilities |
| 5 | `kernel-trick` | The kernel trick | a kernel is a similarity of two points; adding a feature untangles data | XOR; the kernel matrix; the hidden features are never built | what one kernel value costs; no `coef_`; prediction is a weighted sum of similarities to support vectors | the dual form uses only dot products; Mercer's condition, in words and checked on a matrix |
| 6 | `rbf-gamma` | The RBF kernel and `gamma` | similarity 1 at distance 0, falling with distance; larger `gamma` = smaller reach | computing `exp(-gamma * d^2)`; a tiny `gamma` underfits | islands around points and scores that fall back to the intercept; `C` and `gamma` tuned as pairs; the kernel matrix at a huge `gamma` | debugging a `gamma` that is far too large; infinitely many hidden features |
| 7 | `kernel-choice` | Linear and polynomial kernels, choosing a kernel | linear and polynomial kernel values on easy numbers; degree = how far the boundary can bend | the lowest degree that holds a product of two features; text data and the linear kernel | why RBF is the usual non-linear default; equal scores: ship the simpler kernel; kernels for sequences | the constant term of a polynomial kernel |
| 8 | `scaling` | Scaling and preprocessing | a big-unit feature dominates distance; trees do not need scaling | RBF similarity collapses to 0 on raw units; the scaler is refitted in every fold; categories need one-hot | the default `gamma` is one global number; a linear SVM needs scaling too; sparse text and centring | — |
| 9 | `svr-multiclass` | SVM for regression and for multiclass | epsilon-insensitive loss on easy numbers; one-vs-rest count | one-vs-one count and voting; a tube wider than the targets gives a flat line | SVR picks the flattest line inside the tube; SVR vs least squares with an outlier | comparing scores of separately trained classifiers |
| 10 | `cost-choice` | Cost on large data and when to pick an SVM | cost grows faster than the rows; where a kernel SVM fits | kernel-matrix memory; needing probabilities (logistic regression); mixed tables (trees) | a rising calibration curve keeps the ranking; prediction cost grows with the support vectors | `predict` and `predict_proba` disagreeing |

(Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
- If two classes can be separated, infinitely many lines do it. The SVM picks the one whose nearest training points are as far away as possible.
- The margin is the distance from the boundary to the nearest training point. The street is twice that wide.
- The boundary is `w . x + b = 0`. The SVM scales `w` and `b` so the margin edges score exactly -1 and +1; the street is then `2 / ||w||` wide, so a wide street means a short `w`.
- Distance of a point from the boundary = `|w . x + b| / ||w||`.
- Support vectors are the training points on the margin edge, inside the margin or on the wrong side. All other points can be deleted without changing the model.
- The hard-margin problem has no solution when the classes overlap. The soft margin lets points violate the margin and charges `C` per unit of violation (slack).
- Slack = `max(0, 1 - y * score)`: 0 outside the margin, between 0 and 1 inside it on the right side, above 1 on the wrong side.
- Small `C` = wide street, more violations, more support vectors, more regularisation. Large `C` = narrow street that chases every point.
- Hinge loss is that same slack. It is exactly 0 for points beyond the margin; log loss is never exactly 0.
- A kernel `K(x, z)` is a similarity that equals a dot product of hidden features. The SVM needs only those dot products, so the hidden features are never built.
- A kernel SVM predicts with `sum(alpha_i * y_i * K(x_i, x)) + b` over the support vectors. There is no weight per input feature.
- RBF: `K = exp(-gamma * distance^2)`. It is 1 for identical points and falls towards 0. Large `gamma` = short reach = islands around points (overfit). Small `gamma` = long reach = nearly flat (underfit).
- A valid kernel gives a positive semi-definite kernel matrix for every set of points (Mercer's condition). That keeps the training problem convex.
- Linear kernel for many features or many rows; RBF for few features and a curved pattern; polynomial when interactions of a known degree matter.
- Every kernel works on dot products or distances, so features must be on one scale. Fit the scaler on the training fold only.
- SVR fits the flattest function that keeps points inside a tube of half-width epsilon; errors inside the tube cost nothing.
- Multiclass is built from binary SVMs: one-vs-rest trains `k`, one-vs-one trains `k(k-1)/2` small ones.
- Kernel SVM training grows roughly with the square to the cube of the number of rows, and the kernel matrix has `n * n` entries.
- An SVM gives scores, not probabilities. Probabilities need an extra calibration step fitted on held-out scores.

## Common traps (each one must have at least one question)
- "A separating line is unique" -> there are infinitely many; the SVM adds a rule (widest margin) to choose one.
- "Every training point shapes the boundary" -> only support vectors do; far points can be deleted.
- "Support vectors are only the points exactly on the margin edge" -> points inside the margin and misclassified points are support vectors as well.
- "A correctly classified point has zero loss" -> inside the margin it still pays hinge loss.
- "Large C is safer because it makes fewer training mistakes" -> it chases outliers and narrows the street.
- Choosing `C` or `gamma` by training accuracy -> it always prefers the largest values.
- "The kernel SVM builds the high-dimensional features" -> it only ever computes similarities of pairs of points.
- Asking a kernel SVM for `coef_` -> there is no weight vector in the input space.
- "Any similarity function can be a kernel" -> it must give a positive semi-definite matrix, or the problem stops being convex.
- Huge `gamma` -> the kernel matrix is close to the identity, every point is a support vector, and far-away inputs all get the intercept's class.
- Tiny `gamma` -> every similarity is close to 1 and the model cannot bend.
- Feeding rupees and years to an RBF SVM unscaled -> the similarity of almost every pair is 0.
- "The default gamma adapts to the data, so scaling is not needed" -> it is one number for all features.
- Integer codes for a category (city = 1, 2, 3) -> invents distances between cities.
- Centring sparse text features -> the matrix becomes dense and memory explodes.
- "SVR with a wide tube is more accurate" -> past the spread of the targets it predicts a constant.
- "10 times more rows, 10 times more time" -> a kernel SVM needs roughly 100 to 1,000 times more.
- Reading the decision score as a probability -> it is a distance-like number with no upper limit.
- `probability=True` -> an extra cross-validated fit, and `predict_proba` can disagree with `predict`.

## Interview angle
- **"Explain an SVM in one minute."** Of all the lines that separate two classes, pick the one with the widest empty street around it. Only the points touching the street (support vectors) matter. Real data overlaps, so points may enter the street at a price `C` each: that is the soft margin, and the price paid is the hinge loss.
- **"What is the kernel trick?"** Training and prediction can both be written using only dot products between points. Replace each dot product with a function `K(x, z)` that equals a dot product in some richer feature space, and the same algorithm draws a curved boundary without ever building those features. RBF and polynomial are the common choices.
- **"What do C and gamma do?"** `C` is the price of a margin violation: large fits the training data tightly, small gives a wide, smooth margin. `gamma` is how far one training point's influence reaches: large means islands around points, small means an almost linear boundary. Tune both together on a log grid with cross-validation.
- **"SVM or logistic regression?"** Both are linear models with different losses. Logistic regression gives probabilities and scales to huge data. An SVM gives a sparse, margin-based solution and, with a kernel, a non-linear boundary on small or medium data. Need probabilities or millions of rows: logistic regression or boosting.
- **"What is Mercer's condition?"** A function is a valid kernel when the matrix of its values on any set of points is symmetric and positive semi-definite. Then it really is a dot product in some space, and the SVM's optimisation problem keeps a single optimum.

## Source material
To be added.
