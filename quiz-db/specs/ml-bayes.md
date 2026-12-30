# Probability & Bayesian Learning: coverage spec

**Ladder:** ML Fundamentals › Algorithms in Depth   ·   **Prerequisites:** ml-types (generative vs discriminative, in words), ml-models (what Naive Bayes is), ml-metrics (precision, calibration), Python basics, fractions and logarithms at school level
**Why it matters for AI/ML:** Almost every model outputs a probability, and almost every loss is a log-likelihood in disguise. Being able to do the small calculations by hand (a conditional probability from a table, Bayes' rule with a base rate, a maximum likelihood estimate, a smoothed count) is what lets you tell a trustworthy score from an overconfident one, and explain why regularisation, smoothing and calibration exist.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `prob-rules` | Probability rules and conditional probability | conditional probability from a count table; sum rule with overlap; multiplying independent events; P(A and B) is at most P(A) | product rule without replacement; checking independence in a table; "at least one" through the complement | mutually exclusive is not independent; independent given the class is not independent overall | selecting on a common effect creates dependence |
| 2 | `bayes-rule` | Bayes' rule and base rates | the rare-disease test with counts out of 1,000; P(A given B) is not P(B given A) | prior, likelihood, evidence, posterior in a calculation; what the evidence term does; one test at several base rates | sequential updating (posterior becomes prior); odds form with a likelihood ratio; repeated evidence that is not independent | correcting a score for a changed class prior |
| 3 | `expectation` | Expectation and variance of simple distributions | expected value as a weighted average; mean of 0/1 data; binomial mean n x p | Bernoulli variance p(1 - p); binomial variance and standard deviation; Gaussian 68% rule; mean is not the mode | standard error sd / sqrt(n); Var(aX) = a^2 Var(X) | mean of logs is not log of mean (average log-likelihood) |
| 4 | `mle` | Likelihood and maximum likelihood | what a likelihood is; likelihood of a short sequence; coin MLE = observed fraction | picking the best of several candidates; why the log keeps the same maximum; log-likelihood is a sum; comparing two log-likelihoods; Gaussian mean = sample mean = least squares | MLE variance divides by n (`np.var` vs `ddof=1`); MLE overfits tiny samples; a likelihood is not a distribution over the parameter | "0 events in n" does not mean a zero rate |
| 5 | `map-priors` | MAP estimates and priors as regularisation | why one review is weak evidence; pseudo-counts for a coin | MAP with a Beta prior; the prior washes out with data; Gaussian prior gives an L2 penalty | prior width and L2 strength; flat prior makes MAP = MLE; a strong wrong prior underfits | a fixed L2 strength against a growing dataset |
| 6 | `nb-assumption` | Naive Bayes and its independence assumption | the class score by hand (prior x per-word factors); picking the larger score; each feature is counted alone | normalising scores to a posterior; how few numbers the model needs; evidence that fits both classes leaves the prior | double counting keeps the label but inflates the probability; why the label is still often right | a pattern that exists only in a combination of features; what to do with overconfident scores |
| 7 | `nb-variants` | Gaussian, multinomial and Bernoulli Naive Bayes | what Gaussian NB stores per class; counts to present/absent | counts vs presence; absence is evidence in Bernoulli NB; Bernoulli likelihood by hand; multinomial word share vs document share | Gaussian likelihood depends on each class's spread; a skewed feature; a density can exceed 1 | `var_smoothing` with features on very different scales; mixing feature kinds without counting the prior twice |
| 8 | `smoothing-logs` | Laplace smoothing and log-probabilities | what add-one pretends; log of a product is a sum of logs; log scores are negative | smoothed probabilities still sum to 1; underflow of a long product; comparing log scores; smoothing changes seen words too | recovering probabilities from very negative log scores; the effect of alpha | smoothing bias when classes have very different amounts of text |
| 9 | `gen-vs-disc` | Generative vs discriminative, with numbers | the joint from P(y) and P(x given y); P(x given y) from counts | which numbers each kind of model stores; both routes give the same posterior for one feature; logistic regression does not model P(x given y) | changing only the prior; a missing feature; wrong assumptions are not fixed by more data | duplicated features in each kind of model; noticing an input unlike all classes |
| 10 | `bayesian-uncertainty` | Bayesian thinking about uncertainty | same estimate, different certainty; the posterior is a spread of values; more data narrows it | a posterior over two hypotheses; what a credible interval says; Beta posterior by counting | order and batching do not change the posterior; posterior width vs data size; what a confidence interval says; a prior of exactly zero | predicting by averaging over the posterior; how sure "9 of 10 beats 80 of 100" really is |

## Must-know facts
- P(A | B) is the share of A among the cases where B happened; it is not P(B | A).
- Sum rule: P(A or B) = P(A) + P(B) - P(A and B). Product rule: P(A and B) = P(A) x P(B | A).
- A and B are independent when P(B | A) = P(B); only then does P(A and B) = P(A) x P(B). Mutually exclusive events are not independent.
- Independent given the class does not mean independent overall.
- Bayes' rule: posterior = prior x likelihood / evidence, where the evidence is the total probability of the observation over all hypotheses.
- With a rare condition, most positives of a good test are false alarms; the base rate decides.
- Odds form: posterior odds = prior odds x likelihood ratio. Independent pieces of evidence multiply; repeated evidence does not count twice.
- Expected value = sum of value x probability; it need not be a likely or even possible value.
- Bernoulli(p): mean p, variance p(1 - p). Binomial(n, p): mean np, variance np(1 - p). Gaussian: about 68% within 1 sd, about 95% within 2.
- The standard error of a mean is sd / sqrt(n): four times the data halves it. Var(aX) = a^2 Var(X).
- Likelihood is P(data | parameter), a function of the parameter that is not a distribution over it.
- MLE for a coin is the observed fraction; for a Gaussian mean it is the sample mean; the MLE of the variance divides by n and is slightly too small on average.
- The log turns a product of probabilities into a sum and does not move the maximum.
- MAP = the most probable parameter value after combining prior and data. Pseudo-counts are a prior for a rate; a Gaussian prior on weights is an L2 penalty; a flat prior gives back the MLE.
- A prior matters most with little data and is washed out as data grows.
- Naive Bayes: score = P(class) x product of P(feature | class); normalise the scores to get posteriors.
- The independence assumption makes Naive Bayes cheap, usually keeps the right class on top, and makes its probabilities overconfident when features are related.
- Gaussian NB: continuous features (mean and variance per class). Multinomial NB: counts (share of words). Bernoulli NB: present/absent, and absence is evidence.
- Add-alpha smoothing: (count + alpha) / (total + alpha x vocabulary size); the smoothed probabilities still sum to 1.
- Work in log-probabilities: long products underflow to 0.0; the largest (least negative) log score wins.
- A generative classifier models P(y) and P(x | y); a discriminative one models P(y | x) directly.
- A posterior is a distribution: its width is the remaining uncertainty, and it narrows roughly with the square root of the amount of data.
- A 95% credible interval: given data and prior, the quantity is inside with probability 95%. A 95% confidence interval: about 95% of intervals built this way cover the true value.

## Common traps (each one must have at least one question)
- Reading P(positive | sick) as P(sick | positive) -> the second needs the base rate and can be far smaller.
- Ignoring the base rate (0.9 / (0.9 + 0.05)) -> the answer is right only when both groups are the same size.
- Stopping at prior x likelihood -> the numerator is not a probability until it is divided by the evidence.
- Adding probabilities of overlapping events -> the overlap is counted twice.
- Multiplying P(A) x P(B) for dependent events -> use P(B | A).
- "Mutually exclusive, so independent" -> they are as dependent as events can be.
- "Independent within each class, so independent" -> the class links them.
- Studying only rows that passed a filter -> the filter itself creates a relation between its inputs.
- Counting a repeated test, or a repeated feature, as fresh evidence -> the probability inflates without new information.
- Correcting a probability for a new class mix by scaling the probability -> correct the odds.
- Taking the expected value for the most likely value -> the mean of a die is 3.5.
- Dividing the spread by n for an average -> it shrinks with sqrt(n).
- Getting average log loss from the average predicted probability -> the mean of logs is not the log of the mean.
- "Likelihood of p" read as "probability that p is true" -> it is the probability of the data given p.
- "-150 is a better log-likelihood than -120" -> closer to zero is better.
- `np.var` taken for the unbiased variance -> it divides by n; `ddof=1` divides by n - 1.
- MLE on three tosses -> probability 0 for anything unseen.
- "No events in 200 trials, so the rate is 0" -> rates up to about 3/n are still compatible.
- A strong prior that is wrong -> the estimate barely moves; the same as over-regularising.
- Reusing one L2 strength as the dataset grows -> against a summed loss its pull weakens.
- Trusting Naive Bayes probabilities -> good ranking, overconfident numbers; calibrate.
- Expecting Naive Bayes to learn an XOR-like interaction -> each feature alone carries no signal.
- Multinomial vs Bernoulli estimates -> share of words vs share of documents.
- Gaussian NB on a long-tailed feature -> the bell curve fits neither bulk nor tail; standardising does not change the shape.
- "A likelihood above 1 is a bug" -> a density is not a probability.
- Gaussian NB with one feature on a huge scale -> `var_smoothing` flattens the small-scale features.
- Multiplying posteriors from several models -> the prior is counted several times.
- Adding 1 to the total instead of the vocabulary size when smoothing -> the probabilities no longer sum to 1.
- "Smoothing only affects unseen words" -> seen words give up some probability.
- Multiplying many probabilities -> underflow to 0.0; add logs.
- Picking the log score with the biggest magnitude -> the least negative one wins.
- exp() of a very negative log score -> 0.0; subtract the maximum first.
- A word unseen in every class is "neutral" -> with add-one it favours the class with less training text.
- "A missing input is a zero" -> zero is a value; unknown is not.
- "More data fixes a wrong generative assumption" -> the error levels off at what the wrong shape allows, often above what a discriminative model reaches.
- "This confidence interval contains the truth with probability 95%" -> that is the credible-interval sentence.
- A prior of exactly 0 -> no evidence can ever raise it.
- Plugging in the single best parameter to predict -> overconfident on small data; average over the posterior.
- "9 of 10 beats 80 of 100" -> with so few cases the better observed rate is far from certain to be the better rule.

## Interview angle
- **"A test is 90% accurate and comes back positive. How likely is the condition?"** It depends on the base rate. With 1 in 100 affected and 10% false alarms, 1,000 people give 9 true positives and 99 false ones: about 8%. Posterior = prior x likelihood / evidence, and the evidence includes all the false alarms from the large healthy group. A second independent positive lifts it to about 45%.
- **"What is the difference between MLE and MAP?"** MLE picks the parameter that makes the data most probable. MAP also multiplies in a prior and picks the most probable parameter. With a flat prior they agree; with little data the prior keeps MAP away from extremes; with lots of data the prior is washed out. A Gaussian prior on weights is exactly L2 regularisation.
- **"Why does Naive Bayes work when its assumption is false, and when does it not?"** Classification only needs the right class to score highest, and double-counted evidence usually pushes the winner further ahead rather than changing it. What breaks is the probability (overconfident, so calibrate) and any pattern that lives only in a combination of features.
- **"Why smoothing, and why logs?"** A zero count gives a zero factor that vetoes a class, so add a small count to everything. A product of hundreds of probabilities underflows to 0.0, so add log-probabilities and compare those; to get probabilities back, subtract the largest log score before exponentiating.
- **"Generative or discriminative?"** Generative models P(y) and P(x | y): it trains from counts, copes with missing features and a changed class mix, and can say an input is unfamiliar. Discriminative models P(y | x) directly: fewer assumptions, usually more accurate and better calibrated with enough data.
- **"Credible interval vs confidence interval?"** Credible: given data and prior, the quantity is in the range with 95% probability. Confidence: the procedure covers the true value in 95% of repeated samples; any one interval either does or does not.

## Source material
To be added.
