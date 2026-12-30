# Linear & Logistic Regression in Depth: coverage spec

**Ladder:** Stage 1 · ML Fundamentals › Algorithms in Depth   ·   **Prerequisites:** ml-models (what linear and logistic regression are, the scikit-learn fit/predict API), ml-overfitting (the idea of regularisation), ml-metrics (log loss as a metric), NumPy arrays and matrix products
**Why it matters for AI/ML:** Linear and logistic regression are the models people reach for first, the baselines everything else is compared with, and the last layer of most neural networks. Knowing the arithmetic behind them (least squares, gradients, log-odds, likelihood) is what lets you debug a fit, explain a coefficient to a business user and see when the model's assumptions have quietly failed.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `least-squares` | The least-squares fit and the normal equation | residual; why squared; SSE by hand; line passes through the mean point | slope and intercept from the formula; the normal equation in NumPy; a missing ones column | residuals are orthogonal to the columns; cost in rows vs columns | why QR/SVD and not the inverse (condition number squared); minimum-norm answer when rows < weights |
| 2 | `gd-regression` | Gradient descent for regression | which way the update moves w; one step by hand; one bowl, same answer as the normal equation | a learning rate that diverges; gradient for the intercept; a flat loss above zero is convergence | safe learning rate falls with the square of the feature scale; unscaled features give a thin valley | uncentred feature couples w and b; with more weights than rows the answer depends on the start |
| 3 | `residuals` | Assumptions and residuals | a healthy residual plot; sign of a residual; a U shape means a missed curve | residuals of a line fitted to a curve; high R^2 does not prove the shape; repeated customers break independence | a high-leverage point hides behind a small residual; autocorrelated residuals | omitted-variable bias; residuals against actual y always trend |
| 4 | `multicollinearity` | Multicollinearity | what it is (features with each other, not with the target) | different weights with identical predictions; VIF from R^2; the dummy-variable trap as rank | singular X.T @ X; standardising does not remove it; standard error grows with sqrt(VIF) | harmless only until the correlation breaks in production |
| 5 | `poly-interaction` | Polynomial and interaction features | a product column for "depends on"; a squared column for an arch | polyfit coefficient order; slope under an interaction; the product is new information | column count growth; centring before squaring; a main effect is the effect at zero; extrapolation | dropping a main effect under an interaction; global polynomials vs splines |
| 6 | `regularised` | Ridge, lasso and elastic net | the ridge penalty by hand; training error can only rise; a huge alpha gives the mean | ridge slope Sxy / (Sxx + alpha) and the mean point; l1_ratio | ridge solves a singular system; bias for variance; elastic net keeps correlated features together; a ridge alpha on the sum of errors weakens as rows are added | the alpha at which each lasso weight leaves zero (alpha_max); a ridge coefficient can grow or flip; shrinkage by direction |
| 7 | `log-odds` | Logistic regression as log-odds | odds from a probability; why a straight line fails for a probability; odds back to probability | probability from w, b and x; doubling log-odds does not double probability | equal log-odds steps, unequal probability steps (w/4 rule); odds ratio vs probability; deriving the sigmoid; linear log-odds is monotonic | intercept correction after under-sampling (exact when the logistic form fits) |
| 8 | `mle-logloss` | Maximum likelihood and log loss | likelihood as the probability of what happened; a likelihood by hand | sum of logs against underflow; gradient p - y; max likelihood = min log loss | one gradient step; why not squared error; the base-rate log loss | predicted probabilities sum to the positives; one minimum, so runs must agree |
| 9 | `multiclass` | Multiclass: one-vs-rest and softmax | one-vs-rest count and decision; softmax by hand; classes compete | softmax ignores a common shift; cross-entropy of one row; one-vs-one count | 2-class softmax is the sigmoid; multi-label needs sigmoids | softmax weights are not unique; one-vs-rest outputs are not comparable |
| 10 | `coefficients` | Reading coefficients | the intercept is the prediction at zero; change per unit | coefficient times a typical change; dummy coefficients after changing the dropped baseline; e^coef for a negative coefficient | confidence interval containing 0; log target as percent; a sign that flips "at fixed area"; p-value is not size | Simpson's paradox with a grouping column; regularised fits depend on units |

## Must-know facts
- A residual is actual minus predicted. Least squares minimises the sum of squared residuals.
- One feature: slope = Sxy / Sxx, intercept = mean_y - slope * mean_x, so the line passes through the mean point.
- Normal equation: `X.T @ X @ w = X.T @ y`, with a column of ones in X for the intercept. Equivalent: `X.T @ residuals = 0`.
- Building X.T @ X costs about n * d^2 and solving costs about d^3; least-squares routines factorise X itself (SVD or QR) because cond(X.T @ X) = cond(X)^2.
- The MSE of a linear model is convex: gradient descent with a small enough step reaches the least-squares answer.
- Gradient for y = w * x: -2 * mean(x * residual). The safe learning rate shrinks with the square of the feature scale.
- With more weights than rows (or collinear columns) there are infinitely many exact fits; lstsq and descent-from-zero return the shortest one.
- A healthy residual plot is a patternless band. A curve means a missed shape, a funnel means changing error size, runs of one sign mean dependence.
- Non-constant variance and dependent errors leave the line usable but make standard errors and p-values wrong.
- A high-leverage point pulls the line and can have a small residual.
- Multicollinearity is correlation among features. VIF = 1 / (1 - R^2); the standard error grows by sqrt(VIF); predictions are fine while the correlation holds.
- One-hot encoding all categories plus an intercept is perfectly collinear. Drop one; it becomes the baseline.
- Polynomial and interaction columns keep the model linear in its weights. With an interaction, a main effect is the effect where the other feature is 0.
- Ridge: (X.T @ X + alpha * I) w = X.T @ y; shrinks, never selects. Lasso: subtracts and clips to zero, so it selects. Elastic net does both and keeps correlated features together.
- Training error never falls as alpha rises; alpha is chosen on validation data. The intercept is not penalised.
- Logistic regression: log-odds = b + w * x, p = 1 / (1 + e^-(b + w * x)). One unit of x multiplies the odds by e^w.
- The slope of probability is w * p * (1 - p), at most w / 4.
- Likelihood = product of the probabilities given to the observed labels; log loss = -(mean log-likelihood); gradient = mean((p - y) * x).
- With an unpenalised intercept the predicted probabilities sum to the number of positives on the training data.
- Softmax: p_k = e^z_k / sum e^z_j; only score differences matter; 2-class softmax is the sigmoid.
- One-vs-rest: K separate binary models, highest score wins. One-vs-one: K * (K - 1) / 2 models.
- A coefficient is a change per unit with the other features fixed, in the units of the feature, relative to the baseline category, and it is association, not cause.

## Common traps (each one must have at least one question)
- Summing plain errors -> positives and negatives cancel; a bad line looks perfect.
- Forgetting the column of ones -> the line is forced through the origin and the slope is wrong.
- Reading polyfit's coefficients lowest power first -> it returns the highest power first.
- Computing inv(X.T @ X) on ill-conditioned data -> the condition number is squared and digits are lost.
- A learning rate that is too large -> each step overshoots further and the weights explode.
- "The loss stopped above zero, so it is stuck" -> a line cannot fit scatter; convex loss has no local minima.
- Unscaled or uncentred features in gradient descent -> a long thin valley and a crawl.
- "R^2 is high, so the model is right" -> a line on a curve can score 0.95 with U-shaped residuals.
- Hunting for outliers by large residuals only -> the high-leverage point has a small one.
- Plotting residuals against actual y -> a built-in upward trend, corr = sqrt(1 - R^2).
- Treating 5,000 rows from 100 customers as 5,000 independent rows -> standard errors too small.
- Leaving out a variable that drives both a feature and the target -> the feature's coefficient absorbs it.
- "Multicollinearity means correlated with the target" -> it is correlation among the features.
- Standardising to cure collinearity -> correlation is unchanged.
- One-hot encoding every category with an intercept -> rank-deficient X.
- Collinear model that validates well -> breaks when the features stop moving together.
- Reading a main effect as an average effect when an interaction is present -> it is the effect at zero.
- Dropping a main effect but keeping its interaction -> forces zero effect at an arbitrary zero point.
- Trusting a polynomial outside the data range -> the high powers explode.
- Reusing a Ridge alpha tuned on a sample for the full data -> the same alpha is much weaker with more rows.
- "Every ridge coefficient shrinks as alpha grows" -> only the overall size does; one can grow or flip.
- Using lasso on a group of correlated features -> it keeps one twin arbitrarily; elastic net keeps the group together.
- "Odds doubled, so probability doubled" -> only for rare outcomes.
- "Log-odds doubled, so probability doubled" -> probability follows an S-curve.
- Using raw probabilities from a model trained on under-sampled negatives -> shift the intercept by ln(sampling rate).
- Fitting a U-shaped risk with one linear term -> coefficient near zero.
- Multiplying thousands of probabilities -> underflow to 0.0; add logs.
- Judging log loss against 0.69 on skewed data -> the base-rate model already beats it.
- Squared error on a sigmoid -> confidently wrong rows get almost no gradient.
- Dividing raw scores by their sum and calling it softmax -> softmax exponentiates first.
- Softmax for tags that can be true together -> use one sigmoid per tag.
- Comparing raw one-vs-rest outputs as if they were one probability table -> separately trained, need not sum to 1.
- Comparing raw coefficients across features -> units differ; multiply by a typical change.
- Reading a dummy coefficient as an absolute level -> it is the gap from the dropped category.
- "Small p-value means big effect" -> with many rows a tiny effect is significant.
- "Not significant means no effect" -> the interval may simply be wide.
- A coefficient whose sign flips when a grouping column is added -> Simpson's paradox.
- Reading coefficients of a regularised model fitted on unscaled features -> they depend on the units.

## Interview angle
- **"Derive the normal equation."** Minimise the sum of squared residuals. At the minimum the residual vector has no component along any column of X, i.e. `X.T @ (y - X @ w) = 0`, which rearranges to `X.T @ X @ w = X.T @ y`. Geometrically the prediction is the projection of y onto the columns of X. In code you solve it with QR or SVD, never by inverting, because forming X.T @ X squares the condition number.
- **"When would you use gradient descent instead of the closed form?"** When the number of features is large (the d x d system costs d^3), when the data does not fit in memory or arrives as a stream, or when the loss has no closed form (lasso, logistic regression). Scale and centre the features first: the step size is limited by the steepest direction.
- **"What does multicollinearity break, and what does it leave alone?"** Predictions on data like the training data are fine. Individual coefficients become unstable: large, opposite-signed, with standard errors inflated by sqrt(VIF). It also becomes dangerous if the correlation between the features changes in production. Fixes: drop or combine features, or use ridge, which damps the directions the data barely covers.
- **"Why log loss and not squared error for logistic regression?"** Log loss is the negative log-likelihood of a Bernoulli model, it is convex in the weights, and its gradient (p - y) * x is largest when the model is most wrong. Squared error through a sigmoid adds a factor p * (1 - p) that vanishes for confident mistakes and makes the loss non-convex.
- **"Interpret this logistic coefficient of 0.7."** One more unit of the feature adds 0.7 to the log-odds, which multiplies the odds by e^0.7, about 2, with the other features fixed. It does not double the probability unless the outcome is rare; near p = 0.5 the probability rises by at most 0.7 / 4 per unit. If the model was regularised on unscaled features, the number also depends on the units.

## Source material
To be added.
