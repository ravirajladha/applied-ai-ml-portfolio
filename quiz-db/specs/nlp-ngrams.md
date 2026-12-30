# Language Models & N-grams: coverage spec

**Ladder:** Text -> LLMs › Language Tasks   ·   **Prerequisites:** nlp-tokens (words, vocabulary, special tokens), ml-bayes (conditional probability, maximum likelihood, logs), Python basics (`collections.Counter`, `zip`)
**Why it matters for AI/ML:** Every large language model is trained to do what an n-gram model does: give a probability to the next word, and be scored by cross-entropy and perplexity. The n-gram model is the one version of that idea small enough to build by hand from counts, so it is where the chain rule, smoothing, unknown words and perplexity are learned properly. Its three weaknesses (sparsity, no sharing between similar words, a fixed window) are the reasons embeddings and neural networks took over.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `lm-basics` | What a language model is and what it is for | a probability for a sentence or for the next word; ranking two candidates that sound alike; a next-word probability from counts; the next-word probabilities share a total of 1 | catching a real-word spelling error from context; the distribution includes the end marker; a recogniser multiplying its sound score by the language-model score | a model reflects the domain of its training text; low probability is not the same as ungrammatical | the weight of the language model against the evidence in a noisy-channel corrector |
| 2 | `chain-markov` | The chain rule and the Markov assumption | the chain rule for three words; what a bigram model assumes; how far back a trigram looks | listing bigrams with start and end markers; padding for a trigram; the chain rule is exact, the Markov step is the approximation | long-distance agreement that a short context cannot see; longer histories repeat less often | why a much higher n hurts on fixed data; the chain rule works in either direction |
| 3 | `counting-mle` | Counting n-grams and maximum-likelihood estimates | bigrams with `zip`; tokens vs types; the MLE formula; one estimate by hand; order matters | estimates with markers from a tiny corpus; reading a count table by row | what goes wrong without an end marker; a trigram estimate; pairs counted across sentence boundaries | an estimate from two observations; training and scoring text cleaned differently |
| 4 | `sentence-prob` | Sentence probability and log-probabilities | multiplying the factors; the end-marker factor; longer sentences score lower | base-2 log-probabilities and back; log of a zero probability; adding logs by hand | comparing texts of different lengths per word; an unseen sentence with seen bigrams gets a probability above 0 | why the end marker makes one distribution over sentences of all lengths |
| 5 | `smoothing` | Zeros, add-one and add-k smoothing | what V is; add-one for an unseen bigram | V taken from the corpus, with `</s>` and without `<s>`; the add-k formula | how much a frequent bigram loses; the share of probability moved to unseen words for k = 1 and k = 0.01; all unseen words in a context are treated alike | a wrong V makes the total differ from 1; why add-one usually does less harm in a classifier (large class totals) than in a language model (small context counts) |
| 6 | `backoff-interp` | Backoff, interpolation and Kneser-Ney | what backing off means; which order a backoff model uses | one worked interpolation; interpolation mixes always, backoff only on a zero; the weights add up to 1 | why the weights are tuned on held-out text; stupid backoff scores; the Kneser-Ney idea of continuation counts | continuation probability against frequency, computed; weights that depend on how often the context was seen |
| 7 | `perplexity` | Perplexity and cross-entropy | perplexity as a number of equally likely choices; bits of surprise for one word; not measured on training text | cross-entropy and perplexity of a bigram model on a sentence, with the right N; bits to perplexity; different test texts are not comparable; a zero gives infinite perplexity | perplexity when the model is confident and mostly right; a suspiciously low perplexity and test text leaked into training | intrinsic against extrinsic evaluation; one near-zero probability outweighs many good ones |
| 8 | `unk-vocab` | Unknown words and the vocabulary | what an out-of-vocabulary word is; closed vs open vocabulary | replacing rare training words by `<unk>` and estimating its probability; why this is done in training; the OOV rate; smoothing does not cover words outside the vocabulary | a new test word scored through `<unk>`; a smaller vocabulary lowers perplexity without a better model | a high cut-off that gives a good perplexity and a useless product |
| 9 | `generation` | Generating text from counts | sampling in proportion to the counts; starting at `<s>` and stopping at `</s>` | always taking the top word can loop; sampling with a cumulative sum | why a high n on a small corpus copies the training text; sampled text holds only seen n-grams | getting variety from little data; a new sentence has probability above 0 under a bigram model and 0 under a trigram model |
| 10 | `to-neural` | From n-grams to neural language models | sparsity; words as unrelated symbols; the number of possible bigrams | the share of possible trigrams a corpus can hold; how word vectors let learning carry over | the fixed window that a feed-forward neural model keeps; table size against network size as n grows | which arguments for still choosing an n-gram model are sound |

## Must-know facts
- A language model gives a probability to a word sequence or, equivalently, to each next word given the history; the next-word probabilities, with the end marker, add up to 1.
- Chain rule: P(w1 ... wk) = P(w1) x P(w2 | w1) x ... x P(wk | w1 ... wk-1). It is exact.
- Markov assumption: keep only the last n - 1 words. Bigram = 1 word of context, trigram = 2.
- Every sentence is wrapped in `<s>` (n - 1 of them for an n-gram model) and `</s>` before counting. `</s>` is predicted and counted; `<s>` is only ever context.
- MLE: P(word | prev) = count(prev word) / count(prev). Divide by the count of the context, never by the count of the predicted word or by the total number of bigrams.
- Order matters, and pairs are never counted across a sentence boundary.
- Sentence probability is the product of the factors, including P(</s> | last word). With the end marker the model is one distribution over sentences of all lengths.
- Log-probabilities are added where probabilities are multiplied; the total is negative and closer to 0 is better. log(0) is undefined.
- Longer texts get lower probabilities; compare per word.
- An unseen n-gram has MLE probability 0, which makes the sentence probability 0 and the perplexity infinite.
- Add-one: (count + 1) / (count(prev) + V). Add-k: (count + k) / (count(prev) + k x V). V is the number of different words that can be predicted.
- Smoothing takes probability from seen n-grams. Add-one takes far too much when V is much larger than the context count, and it treats all unseen words in a context alike.
- Backoff uses a shorter context only when the longer one has no count; interpolation always mixes the orders with weights that add up to 1, tuned on held-out text.
- Kneser-Ney's lower-order estimate uses continuation counts: in how many different contexts a word has appeared, not how often.
- Cross-entropy = average of -log2 P(token) over the test tokens (bits per word). Perplexity = 2 to that power = the N-th root of 1 / P(test text). N counts `</s>` and not `<s>`.
- Lower perplexity is better. It is measured on unseen test text and is comparable only between models with the same vocabulary on the same test text.
- Perplexity is an intrinsic measure; the task result (extrinsic) decides.
- Out-of-vocabulary words are mapped to `<unk>`, which must be given counts in training by replacing rare training words. Smoothing does not handle words outside the vocabulary.
- Mapping more words to `<unk>` lowers perplexity without making the model more useful.
- Generation: start at `<s>`, sample each next word with its probability, stop at `</s>`. Without smoothing only seen n-grams can appear, and a high n on little data replays the training text.
- N-gram weaknesses: sparsity (V to the power n possible n-grams), no sharing between similar words, a fixed window. Embeddings fix the sharing; recurrent networks have no fixed window, and a transformer's is far longer than an n-gram's. The task and the metric stay the same.

## Common traps (each one must have at least one question)
- Dividing the bigram count by the count of the second word, or by all bigrams -> divide by the count of the context word.
- Treating ('chai', 'garam') and ('garam', 'chai') as one bigram -> order matters.
- Counting types as tokens -> `len(Counter)` is the number of different words.
- Forgetting the end marker when counting -> the probabilities after a word that often ends a sentence no longer add up to 1.
- Forgetting the end-marker factor in a sentence probability -> the score is too high and unfinished sentences are not penalised.
- Joining all sentences before counting -> bigrams that cross sentence boundaries are learned.
- Cleaning the training text but not the text being scored -> every changed token is unknown and scores 0.
- Trusting a non-zero estimate from two observations -> it can jump from 0.5 to 0.33 with one more example.
- Adding probabilities where they multiply, or multiplying logs where they add.
- Calling `math.log` on a zero probability -> ValueError; the model needs smoothing.
- Comparing total log-probabilities of texts of different lengths -> the shorter one nearly always wins; compare per word.
- "A low probability means a wrong sentence" -> it means unlike the training text.
- Using the corpus length, or the number of words seen after this context, as V -> the smoothed probabilities do not add up to 1.
- Counting `<s>` in V or leaving `</s>` out -> V is the number of tokens that can be predicted.
- "Smoothing favours likely unseen words" -> add-k gives every unseen word in a context the same probability.
- Add-one for a language model -> most of the probability moves to unseen pairs.
- "Interpolation uses the lower orders only on a zero" -> that is backoff.
- Tuning interpolation weights on the training text -> all the weight goes to the highest order.
- Reading stupid-backoff scores as probabilities -> they do not add up to 1.
- Trusting word frequency in the lower-order model -> a frequent word that follows only one word is a poor guess elsewhere; use continuation counts.
- Counting `<s>` in N, or leaving `</s>` out, when computing perplexity.
- Reporting perplexity on the training text -> always too optimistic.
- Comparing perplexities across different test texts or vocabularies -> meaningless.
- A perplexity that is far too good -> check for test sentences in the training text.
- "Lower perplexity, so a better product" -> check the task metric.
- Averaging 1/p instead of the logs -> perplexity is a geometric mean, and one tiny probability dominates it.
- "Smoothing handles unknown words" -> a word outside the vocabulary has no entry; it needs `<unk>`.
- Adding `<unk>` only at test time -> it has no counts.
- Raising the `<unk>` cut-off to improve perplexity -> the model predicts `<unk>` and loses the words that matter.
- Always taking the most frequent next word -> the same text every time, and loops.
- Taking fluent 4-gram output as creativity -> it is copied; raising n copies more.
- "A feed-forward neural model has unlimited context" -> its window is as fixed as an n-gram's.

## Interview angle
- **"What is a language model, and how does an n-gram model estimate one?"** It gives a probability to a word sequence. The chain rule turns that into one next-word prediction per word; the Markov assumption cuts each history to the last n - 1 words; the probabilities are then count ratios, count(context word) / count(context), with start and end markers around every sentence.
- **"Why smoothing, and what is wrong with add-one?"** New text always has unseen n-grams, and one zero makes the sentence probability 0 and the perplexity infinite. Add-one adds V to every context total; when V is much larger than the context count, nearly all the probability goes to unseen words, and all unseen words are treated alike. Better: a small k, interpolation with lower orders (weights tuned on held-out text), or Kneser-Ney, whose lower order asks in how many contexts a word has appeared.
- **"What is perplexity, and when can two values be compared?"** 2 to the cross-entropy, the N-th root of 1 / P(test text): the effective number of equally likely choices per word. Lower is better. Compare only on the same test text with the same vocabulary and token count; never on training text; and remember it is intrinsic, so confirm on the task.
- **"How do you handle unknown words?"** Fix a vocabulary, replace the other training words by `<unk>` so it gets counts, and map unknown test words to it. A higher cut-off lowers perplexity but makes the model less useful, so vocabulary size is a trade-off judged on the task.
- **"Why did neural language models replace n-grams?"** Three limits: sparsity (V to the power n possible n-grams), no sharing between similar words, and a fixed window. Embeddings let similar words share what is learned, and recurrent networks and transformers read a long history. N-gram models are still useful where a tiny, instant lookup table is enough.

## Source material
To be added.
