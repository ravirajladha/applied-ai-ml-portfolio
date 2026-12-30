# Text Classification: coverage spec

**Ladder:** Text -> LLMs › Language Tasks   ·   **Prerequisites:** nlp-tokens (what a token is), nlp-embeddings (bag-of-words and TF-IDF as vectors, sentence embeddings), ml-models (Naive Bayes and logistic regression in outline), ml-metrics (precision, recall, F1), Python basics
**Why it matters for AI/ML:** Most text products are classifiers underneath: spam filters, ticket routers, intent detection in chatbots, content moderation, sentiment dashboards. The same small set of ideas (features from text, a counting model and a linear model as baselines, per-class evaluation, careful labels, a threshold chosen for a cost) decides whether such a system works, long before the choice between a linear model and a fine-tuned encoder does.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `task` | The task and its uses | what a classifier returns; language identification as classification; binary vs multi-class; a keyword rule and its false alarm | choosing the framing for a task; a confidence bar that hands doubtful messages to a person; probabilities of one-label tasks add up to 1 | a softmax always picks a known label (out-of-scope input); a growing 'other' bin means the label list needs redesign | one classifier over combined labels vs separate classifiers per question |
| 2 | `features` | Features from text: words, n-grams, TF-IDF | one column per vocabulary word; why it is a 'bag'; what a word bigram is | TF-IDF rescales and adds no columns; unigram + bigram counts for 'not good'; character trigrams of a misspelling; unseen words and character n-grams | fit the vectoriser on training text only; pruning rare tokens with a minimum document count; two vectorisers number their columns differently | n-gram explosion on small data: memorised one-off n-grams |
| 3 | `naive-bayes` | Naive Bayes for text | word order does not change the score; the prior from class counts; training is counting | a word's pull is a ratio between classes; a text of unknown words is decided by the prior; what a baseline is for | a worked example where each class has an unseen word, with and without add-one; frequent word vs tell-tale word; Naive Bayes vs logistic regression as data grows | padding a message with harmless words to outvote the spam words |
| 4 | `linear` | Logistic regression and linear models on sparse text | a score as a sum of word weights; what a positive weight means | reading the most positive and most negative word; why a flat boundary is enough in high dimensions; counts multiply weights; a weight cannot depend on a neighbouring word | memorised rare tokens and regularisation; dense vs sparse memory | a brand name as top word: a shortcut learned from the training set |
| 5 | `evaluation` | Evaluating text classifiers | what error analysis is; reading a per-class table; high accuracy with a missed topic | the most common confusion pair; micro vs macro F1 when a class is never predicted; recall from a confusion matrix row | two labels confused in both directions; accuracy by slice (text length); wrong test labels counted as model errors | a macro-F1 gap resting on one rare-class text; random split vs a later period or new source |
| 6 | `sentiment` | Sentiment and its traps | what the model outputs; word counting fails on 'not good'; polarity depends on what is described | sarcasm; intensifiers in a unigram model; aspect-level opinions | marking negated words as new tokens; a model moved to another domain | a random test set vs a targeted set of negation and sarcasm |
| 7 | `multi-label` | Multi-label and hierarchical labels | multi-label vs multi-class; thresholding each tag; what a label hierarchy is | softmax vs one sigmoid per tag on the same scores; number of possible tag sets; sigmoid outputs need not add up to 1 | a threshold per tag; exact match vs per-tag accuracy; top-down prediction and error pile-up | independent sigmoids on a tree give impossible parent/child sets |
| 8 | `encoders` | From features to fine-tuned encoders | what pretrained means; what fine-tuning is | the classification token; averaged word vectors as a sentence vector; similar meaning without shared words | size of the classification layer; CPU cost per day of each model | fine-tuning on little data varies with the seed; when TF-IDF + logistic regression is the right start |
| 9 | `data-labels` | Data and labels | why guidelines exist; raw agreement of two annotators; a vague guideline produces disagreement | majority vote and texts without a majority; Cohen's kappa in one line; what a kappa of 0 means | near-duplicate templates leaking between train and test; what to do after low agreement | a model that matches its own annotator more often than a second person does; star ratings as cheap labels |
| 10 | `deployment` | Deploying and maintaining a classifier | accuracy drifts without any code change; the cost of wrongly blocked messages | a review band between two thresholds; why Hinglish is hard for word counts; a ticket that is neither Hindi nor English | the unknown-word rate as a label-free signal; a class collapse hidden in overall accuracy; what can be monitored without labels | re-choosing the threshold after retraining; sampling for a rare class when auditing |

## Must-know facts
- Text classification assigns each text one label from a fixed list; two labels is binary, three or more is multi-class, any subset of labels is multi-label.
- A softmax classifier always answers with a known label. Out-of-scope input needs an 'other' class or a confidence cut-off with a fallback.
- Bag-of-words keeps word counts and discards order. Word n-grams restore local order at the cost of many sparse columns. Character n-grams survive typos and unseen words.
- TF-IDF rescales the same columns; it adds none. The vocabulary and IDF weights are fitted on training text only and reused unchanged.
- A word outside the training vocabulary has no column: a word-level model ignores it.
- Multinomial Naive Bayes is trained by counting: class priors and each word's share of a class's words. Word order plays no part.
- A word's evidence is the ratio of its probability in one class to its probability in the other, not its frequency.
- Add-one smoothing prevents a single unseen word from zeroing a class.
- A linear text classifier's score is the bias plus the sum of count x weight; each word has one fixed weight whatever its neighbours are.
- Text features are high-dimensional and sparse; a flat boundary is usually enough, and sparse storage is what makes it cheap.
- With more features than texts a linear model memorises rare tokens; regularisation and pruning rare tokens counter that.
- Sorting the weights shows what the model learned, including shortcuts such as names, IDs and brands.
- Accuracy hides rare classes. Micro-averaging pools decisions (big classes dominate); macro-averaging averages per-class scores (a missed class shows).
- A confusion matrix shows which pairs of classes are mixed up; confusion in both directions often means overlapping label definitions.
- Error analysis is reading the mistakes and grouping them by cause; some 'errors' are wrong gold labels.
- Negation, intensifiers, sarcasm, mixed aspects and a change of domain are the standard ways sentiment models fail.
- Multi-label models use one sigmoid per label and a threshold per label; the outputs need not add up to 1.
- Exact-match accuracy is all-or-nothing per text; per-label scores give partial credit.
- Top-down hierarchical prediction keeps each decision small, but an early mistake cannot be repaired lower down.
- A pretrained encoder supplies meaning in context; a classification token's vector feeds a small linear layer, and fine-tuning adjusts both.
- Fine-tuning on a few hundred examples varies noticeably with the random seed; report several runs.
- A simple model is the baseline, and stays the sensible choice under tight latency, cost or explanation requirements.
- Guidelines make labels consistent; agreement between annotators measures how clear the task is. Cohen's kappa = (observed - chance) / (1 - chance).
- Duplicates and near-duplicate templates across the train/test split inflate the test score.
- A threshold is chosen for a cost, on validation data, and chosen again for every retrained model.
- Language drifts (new slang, scams, products, code-mixed text); monitor predicted-class shares, confidence and unknown-word rate, and audit quality per class.

## Common traps (each one must have at least one question)
- A keyword rule looks fine on the obvious spam -> it also fires on 'Are you free tonight'.
- "The model will say when it does not know" -> a softmax still picks one of its labels for an off-topic message.
- A huge 'other' class read as a model problem -> the label list no longer covers the traffic.
- One classifier over every combination of labels -> each combination gets a sliver of the data.
- "TF-IDF adds features" -> same columns, new values.
- Fitting the vectoriser on all texts before splitting -> the vocabulary and IDF weights have seen the test set.
- Fitting a second vectoriser on the test texts -> the same column number means a different word.
- Adding bigrams and trigrams on a small dataset -> training accuracy 100%, test accuracy down.
- Taking the most frequent word of a class for its most telling word -> 'you' is frequent everywhere; compare classes.
- No smoothing -> one unseen word zeroes a class, and a message can zero both.
- A text made only of new words -> the vectoriser drops them all and the prior decides.
- "Naive Bayes is always worse than logistic regression" -> with little data it often leads; with plenty it is usually overtaken.
- Appending harmless words to a spam message -> the added evidence outvotes the spam words.
- Reading a weight as a probability or a frequency -> it is what the word adds to the score.
- Expecting a unigram model to handle 'not good' -> 'good' keeps its weight wherever it stands.
- Names and ticket numbers among the top weights -> memorised rare tokens.
- A brand name as the most negative word -> a quirk of the training sample, not of language.
- Storing a text matrix densely -> tens of GB for what fits in megabytes.
- 90% accuracy read as 'every topic works' -> a small topic can have zero recall.
- Comparing two models on macro F1 with four rare-class test texts -> the gap is one text.
- Tuning the model when two labels are confused both ways -> the definitions overlap.
- Counting every test disagreement as a model error -> some are wrong gold labels.
- Trusting a random split of one collection -> text from a later period or new source scores lower.
- Counting opinion words -> 'not good' scores positive.
- One label for a review with two opinions -> aspect-level labels are needed.
- A film-review model used on appliance reviews -> opinion words differ and some flip polarity.
- A high score on a random test set -> negation and sarcasm are too rare in it to show.
- Softmax for tags -> two valid tags share the probability and cannot both pass 0.5.
- "Tag probabilities must add up to 1" -> each sigmoid is its own yes/no.
- One threshold for all tags -> a rare, costly tag is lost.
- Exact-match accuracy read as 'the model is poor' -> most single tag decisions may be right.
- Independent sigmoids on a category tree -> a child switched on with its parent off.
- Reporting the best of three fine-tuning seeds -> that is luck, not the method.
- Choosing an encoder without doing the compute sum -> 75 times the CPU for a few points.
- "Kappa 0 means total disagreement" -> it means no better than chance.
- Checking only exact duplicates -> template messages that differ in a number leak across the split.
- Labelling at scale after low pilot agreement -> the unclear guideline is copied 20,000 times.
- 93% against one annotator read as "better than people" -> the model learned that annotator's habits; score it against a second person too.
- Star ratings taken as clean labels -> noisy, and the mixed middle is missing.
- "The model did not change, so its accuracy did not" -> the text changed.
- Routing tickets to 'Hindi' or 'English' queues -> code-mixed tickets fit neither.
- Watching overall accuracy only -> a 2% class can collapse for one point.
- Keeping the old threshold after retraining -> the scores are distributed differently.
- A random audit sample for a 1% class -> about five examples.

## Interview angle
- **"How would you build a first text classifier for support tickets?"** Split first (deduplicated, by time if possible). TF-IDF over words, plus character n-grams if spellings are messy, fitted on the training split. Naive Bayes or logistic regression as the baseline. Report per-class precision and recall and macro F1, read 50 mistakes, then decide whether a fine-tuned encoder is worth its cost.
- **"Why does a linear model work so well on text?"** Tens of thousands of sparse features, each a small clue, make the classes nearly separable by a flat boundary. Regularisation stops rare tokens from being memorised, and the sorted weights tell you what was learned.
- **"Macro or micro F1?"** Micro pools all decisions and equals accuracy for one-label tasks, so big classes dominate. Macro averages the per-class scores and exposes a class that is ignored. With very few test examples of a class, macro is noisy.
- **"Where do sentiment models fail?"** Negation, intensifiers, sarcasm, reviews with several aspects, and a move to a new domain. A random test set hides these, so keep a targeted set for each.
- **"Multi-class or multi-label, and what changes?"** One label per text: softmax and argmax. Any number of labels: a sigmoid per label, a threshold per label tuned on validation data, and per-label metrics in place of exact match.
- **"When would you not fine-tune an encoder?"** When latency or cost per message is tight, when each decision must be explained word by word, or when the measured gain over the baseline is within the noise of a small test set.
- **"The model's accuracy dropped in production. What do you check?"** Predicted-class shares, confidence and unknown-word rate over time; a labelled sample per class, topped up for rare classes; new slang, templates or code-mixed text; and whether the threshold was re-chosen after the last retraining.

## Source material
To be added.
