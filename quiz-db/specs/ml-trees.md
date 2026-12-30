# Decision Trees & Ensembles: coverage spec

**Ladder:** Stage 1 · ML Fundamentals › Algorithms in Depth   ·   **Prerequisites:** ml-models (what a tree, a forest and boosting are), ml-overfitting (bias, variance, train vs test), basic Python and NumPy
**Why it matters for AI/ML:** Boosted trees and random forests are still the first choice for tables of numbers and categories: fraud, credit, churn, pricing. To use them well you need to know how a split is scored, why one tree is shaky, why averaging and boosting fix different problems, what each tuning knob trades, and where feature importance and extrapolation mislead.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `impurity` | How a tree scores a split | impurity = how mixed a node is; Gini from counts; a pure node | weighted impurity of the children; information gain with entropy; candidate thresholds are midpoints; maximum entropy | Gini sees a gain that misclassification error misses; Gini vs entropy in practice | an ID-like column maximises information gain on training data |
| 2 | `reg-trees` | Regression trees | a leaf predicts the mean of its rows; splits make targets alike; one number per leaf | variance reduction by hand; step-shaped predictions | a split that isolates an outlier; squared vs absolute error in a leaf; a market that shifted above the training targets | skewed targets and the log transform |
| 3 | `pruning` | Stopping and pruning | why a fully grown tree memorises; depth and number of leaves; pre- vs post-pruning | minimum samples per leaf; reading depth and leaves of a small tree; fixing a large train/test gap | cost-complexity: error + alpha x leaves; the alpha at which a subtree is cut; choosing alpha by cross-validation | a fixed depth when the data grows 100 times |
| 4 | `instability` | Why a single tree is unstable | high variance in plain words; near-tied splits | one row flips the root; a changed root changes everything below; more data steadies the top | spread of predictions across resamples; depth trades variance for bias; different structure, same accuracy | prediction churn between retrains; hard thresholds |
| 5 | `bagging` | Bagging and out-of-bag error | a bootstrap sample; voting and averaging | about 37% of rows are left out; which trees are out-of-bag for a row; variance of an average | reading the gap between training score and OOB score; bagging does not help a stable learner | OOB is optimistic when rows are grouped or duplicated |
| 6 | `random-forest` | Random forests | bagging plus random features per split; why look-alike trees help little | features are drawn per split, not per tree; all features = bagging; cost of more trees | variance floor from correlated trees; no randomness gives identical trees; averaging probabilities vs counting votes; pure leaves give coarse probabilities | many noise features |
| 7 | `boosting` | Boosting: AdaBoost and gradient boosting | weak learner; residuals; the model is a sum of trees | one boosting step by hand; AdaBoost's say (alpha); misclassified rows gain weight | AdaBoost reweighting worked out; pseudo-residuals y - p; a fully grown tree leaves nothing to fix | label noise in AdaBoost; outliers under squared loss |
| 8 | `boost-knobs` | The knobs of boosted trees | learning rate; a round adds a tree | residual left after k rounds; early stopping on validation loss; low rate with too few rounds | rounds needed at two learning rates; early stopping by hand; row subsampling | stumps cannot model interactions; many small steps vs serving cost; the early-stopping set is no longer a test set |
| 9 | `importance` | Feature importance and its traps | what importance does and does not say; normalising to 1; unused feature = 0 | permutation importance by hand; shuffle one column | a noise column wins on impurity but not on held-out permutation; twin columns share the credit | correlated features under permutation; permutation on training rows of an overfit model |
| 10 | `vs-linear` | Trees vs linear models | why scaling is not needed; box-shaped vs straight boundaries | a feature outlier does not move the split; interactions come free; when a line wins; the ceiling on predictions | no extrapolation of a trend; XOR: line 0.0, tree 1.0; monotone transforms of a feature | forecasting a growing series; wide sparse text features |

## Must-know facts
- Impurity says how mixed a node's labels are. Gini = 1 - sum of p squared; entropy = - sum of p log2 p. Both are 0 for a pure node and largest for an even mix.
- A split is scored by the weighted average impurity of its children (weights = share of rows), not by its best child.
- Information gain = parent impurity - weighted child impurity. The tree takes the largest gain, one split at a time (greedy).
- For a numeric feature the candidate thresholds are the midpoints between neighbouring distinct values.
- A regression tree picks the split that most reduces the variance (squared error) of the targets, and a leaf predicts the mean of its training targets.
- Tree predictions are piecewise constant: at most one value per leaf, and never outside the range of the training targets.
- A fully grown tree fits its training rows almost perfectly. Depth limits, minimum leaf sizes and cost-complexity pruning trade training fit for simplicity.
- Cost-complexity pruning minimises error + alpha x leaves; a larger alpha gives a smaller tree, and alpha is chosen by cross-validation.
- A single tree has high variance: small changes in the rows can change the top split and therefore the whole tree.
- A bootstrap sample draws n rows with replacement: about 63% of distinct rows appear, about 37% are left out (out-of-bag).
- The average of n independent models with variance s2 has variance s2 / n; with correlation rho between them it cannot fall below rho x s2.
- OOB error scores each row using only the trees that did not train on it: a built-in validation estimate.
- A random forest adds a random subset of features at every split so that the trees are less alike.
- Boosting adds trees one after another. Gradient boosting fits each new tree to the current errors (residuals; in general the negative gradient of the loss) and adds a shrunken copy.
- AdaBoost raises the weight of misclassified rows and gives each learner a say alpha = 0.5 ln((1 - err) / err).
- Lower learning rate needs more rounds; the right number of rounds is found by early stopping on validation data.
- Depth of the boosted trees sets how many features can interact in one tree: stumps give a purely additive model.
- Impurity importance is computed on training data and favours features with many distinct values; permutation importance on held-out data is the safer check.
- Correlated features share or hide importance under both methods.
- Trees ignore monotone rescaling of features, find interactions without being told, and cannot extrapolate a trend.

## Common traps (each one must have at least one question)
- Choosing the split with one perfectly pure child -> the score is the weighted average; a tiny pure child barely counts.
- "Misclassification error is a fine split criterion" -> it can show zero gain for a split that Gini or entropy rewards.
- Thinking duplicate values create more thresholds -> only distinct neighbouring values give a midpoint.
- A column with a unique value per row looks like the best possible split -> it only memorises the training rows.
- Expecting a regression tree to continue a trend -> it returns the mean of the nearest edge leaf.
- One extreme target value -> the tree spends a split isolating it, and a leaf mean is dragged by it.
- "Training accuracy 100%, so the tree is good" -> an unpruned tree gets there on noise.
- Picking the pruning strength on training error -> it always chooses no pruning.
- Reading business rules off one tree -> a slightly different sample gives a different tree with the same accuracy.
- "A bootstrap sample is a smaller sample" -> it has n rows, with repeats; about 37% of rows are missing.
- Comparing training score with OOB score as if they were the same thing -> training score of a forest is near 1.0 and says little.
- Trusting OOB when several rows belong to one customer -> twins of a row are in the bag, so OOB is optimistic.
- "Features are sampled once per tree" -> in a random forest they are sampled again at every split.
- "More trees fix everything" -> correlated trees leave a variance floor, and shared bias stays.
- Boosting with fully grown trees -> the first tree leaves zero residual on the training rows and the rest learn nothing.
- AdaBoost on mislabelled data -> the wrong labels keep gaining weight.
- Lowering the learning rate without adding rounds -> an underfitted model.
- Reporting the early-stopping validation score as the test score -> it was used to choose the model.
- Boosted stumps on a pure interaction -> accuracy stays at chance, however many rounds.
- A random ID column tops the impurity importances -> check with permutation importance on held-out rows.
- Two near-copies of a feature both look unimportant under permutation -> the model reads the other copy.
- Scaling features "to help the tree" -> the splits and predictions do not change.
- Forecasting a growing series with trees -> the forecast flattens at the last seen level.

## Interview angle
- **"How does a decision tree choose a split?"** For every feature and every candidate threshold it computes the impurity of the two children, weights each by its share of the rows and keeps the split with the lowest weighted impurity (largest gain). Classification uses Gini or entropy, regression uses variance. It is greedy: one split at a time, never revisited.
- **"Why is a random forest better than one tree?"** One deep tree has low bias and high variance. Averaging many trees trained on bootstrap samples cuts the variance, and choosing from a random subset of features at each split makes the trees less correlated, which lowers the floor that averaging can reach (rho x s2).
- **"Bagging vs boosting?"** Bagging builds independent deep trees and averages them: it reduces variance. Boosting builds shallow trees in sequence, each correcting the errors left by the sum so far: it reduces bias, and it can overfit, so learning rate, depth and rounds are tuned with early stopping.
- **"Can you trust feature importance?"** Impurity importance is measured on training data and inflates features with many distinct values. Permutation importance on held-out data is more honest, but correlated features hide each other. Neither gives direction or causation.
- **"When would you not use a tree model?"** When the target must be extrapolated beyond the training range (trends), when the signal is a smooth linear effect in little data, or with very wide sparse inputs such as bag-of-words, where linear models are strong and cheap.

## Source material
To be added.
