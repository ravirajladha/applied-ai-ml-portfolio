# Machine Translation & Seq2seq: coverage spec

**Ladder:** Text -> LLMs › Language Tasks   ·   **Prerequisites:** nlp-tokens (sub-words), nlp-ngrams (what a language model is), dl-rnn or tf-attention (what an encoder and a decoder are, in words), tf-generation (next-token probabilities), Python basics
**Why it matters for AI/ML:** Translation is the task that produced the encoder-decoder, attention, beam search and BLEU, and every sequence-to-sequence job (summarising, speech recognition, code generation) inherits its ideas and its failure modes. Being able to read an alignment, work a beam search by hand, compute a BLEU score and name the ways a fluent output can be wrong is what lets you build and check any system that turns one sequence into another.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-hard` | Why translation is hard | SVO vs SOV word order; several correct translations; source and target differ in length | word-for-word output keeps the wrong order; same order is still not enough (idioms, senses); an ambiguous word settled by context; how many orders n words have | the target needs a fact the source lacks (kinship words); a verb ending that agrees with a distant subject | verb-final sources in live translation: wait or guess |
| 2 | `parallel-alignment` | Parallel data and word alignment | what a parallel corpus is and why it is the training data; reading a one-to-many link from a grid | null alignments (articles, case markers); guessing a word's translation from co-occurrence counts; alignments are not one-to-one | counting crossing links as a measure of reordering | test sentences leaking into crawled training data |
| 3 | `statistical-mt` | Statistical MT: faithfulness times fluency | the two models of the noisy channel and what each checks; the language model picks the fluent order | fluency from counts of neighbouring words; trading faithfulness against fluency in the product; the language model never sees the source; why phrases beat single words | each model alone picks a different wrong candidate; the language model learns from monolingual text; a language-model weight set too high: fluent but unfaithful | — |
| 4 | `encoder-decoder` | The encoder-decoder and its bottleneck | the jobs of encoder and decoder; outputs decoded together end at different steps | what goes wrong without the end token; predictions scored under teacher forcing; one fixed vector whatever the length; each step uses the output so far | quality falling with sentence length and the remedy; the loss penalises a valid wording that is not the reference | a larger vector moves the bottleneck without removing it |
| 5 | `soft-alignment` | Attention as soft alignment | reading the largest weight in a row; weights are learned, not annotated; a row sums to 1 | size of the attention table, end token included; peaks that leave the diagonal show reordering | which language pairs give a diagonal; column totals reveal an unattended (dropped) source word | attention peaks are not guaranteed alignments; summing sub-word pieces before a word-level conclusion |
| 6 | `decoding` | Decoding: greedy, beam search and length | following the greedy path in a tree; a translation's probability is a product | which hypotheses a width-2 beam keeps; extensions scored over the first steps; the number scored grows with width | a beam that prunes the best path; raw vs length-normalised winner among three lengths | model error vs search error; a length exponent set too high |
| 7 | `rare-words` | Sub-words, names and rare words | which words become unknown and why it matters; copying an unknown word; transliterating a name | numbers are not copied by rule; unknown-word rate on a new sentence; stems + endings as pieces | placeholders for amounts and names | sub-word vocabulary size on little data |
| 8 | `evaluation` | Evaluating translation: BLEU, chrF and people | adequacy vs fluency; brevity penalty of a longer output; unigram precision by hand | clipped vs unclipped precision; counting n-grams; brevity penalty value; bigram precision; test-set vs sentence scores | combining precisions and penalty; character n-grams for word endings (chrF); what clipping caps; several references | corpus-level vs averaged sentence scores; scores from different test sets and tokenisations |
| 9 | `low-resource` | Low-resource and Indian-language translation | what low-resource means; what back-translation needs | directions among n languages; which side of a synthetic pair is noisy; errors compounding through a pivot | shared words appear only in a common script; transfer from a related language; zero-shot directions | too much synthetic data; romanised input to a model trained on native script |
| 10 | `failure-modes` | Failure modes and how to catch them | fluent is not faithful; what a hallucination is; formality (tum/aap) not given by the source | length-ratio check for dropped or repeated content; domain shift; inputs that trigger hallucination; untranslated copies | checking numbers against the source; a lost negation that overlap scores rate like a harmless synonym | gendered output from a neutral source; monitoring live traffic with no references |

## Must-know facts
- Languages differ in word order (English subject-verb-object, Hindi subject-object-verb), so translation reorders as well as replaces.
- One source word can need several target words, different target words in different contexts, or none; the target may need information the source does not state (gender, formality, kinship).
- A sentence has many correct translations; there is no single right answer.
- A parallel corpus is a set of sentence pairs. A word alignment links the words that translate each other; links can be one-to-many, missing (null) and crossing.
- Alignments are rarely labelled by hand: they are estimated from which words co-occur across many sentence pairs, which is why more parallel data helps.
- Noisy-channel scoring: translation model (faithfulness, from parallel data) x language model (fluency, from target-language text alone). The language model never sees the source.
- Phrase-based systems translate runs of words as units, which captures idioms and local reordering.
- Encoder-decoder: the encoder reads the source into vectors; the decoder writes the target one token at a time from those vectors and its own output so far, until an end token.
- Teacher forcing: in training the decoder is given the reference's earlier tokens and scored on each next token, the end token included.
- One fixed-size vector between encoder and decoder is a bottleneck: quality falls as sentences get longer. Attention removes it by letting the decoder look at every source position.
- An attention table has one row per output token and one column per source token; each row sums to 1; its peaks read as a soft alignment, learned without alignment labels and not guaranteed to be exact.
- A translation's probability is the product of its step probabilities (the sum of their logs).
- Greedy search takes the best word at each step and cannot go back. Beam search keeps the best k partial outputs, pooled over all extensions; the number of scored extensions grows with k; no fixed k guarantees the best output.
- Raw scores favour short outputs; dividing the log score by length (raised to a tuned power) corrects it, and too large a power over-rewards length.
- A model error is when the model scores a bad output above a good one; a search error is when the search misses a higher-scoring output.
- Unknown tokens destroy names, numbers and terms. Sub-words split rare words into known pieces; names are copied or transliterated; exact strings can be protected with placeholders.
- BLEU: clipped n-gram precision, combined by a geometric mean, times a brevity penalty exp(1 - r/c) when the output is shorter than the reference.
- BLEU misses synonyms and valid reorderings, depends on the references, test set and tokenisation, and is meaningful over a test set, not a sentence. chrF scores character n-grams, which suits rich morphology. People judge adequacy and fluency.
- Low-resource means little parallel data. Remedies: transfer from a related language, back-translation of target-language text, multilingual models, mapping scripts to a common one.
- Fluent output can be unfaithful: dropped or repeated content, hallucination on noisy input, wrong gender or formality, wrong sense under domain shift. Check lengths, numbers and names against the source, and have speakers review samples.

## Common traps (each one must have at least one question)
- Translating word by word in source order -> right words, wrong sentence.
- Expecting as many output words as input words -> lengths differ.
- Picking the more frequent meaning of an ambiguous word every time -> context decides.
- Assuming one alignment link per word -> one-to-many, null and crossing links are normal.
- Linking a word that has no counterpart -> it stays unlinked (null alignment).
- Trusting a high score when test sentences were in the training crawl -> the score is inflated.
- Choosing by the translation model alone -> word salad; by the language model alone -> fluent and wrong.
- Thinking the language model checks meaning -> it never sees the source.
- Raising the fluency weight -> smoother outputs that drift from the source.
- Counting the end token out of training -> it is a scored prediction; it is how the model learns to stop.
- Thinking a longer sentence gets a larger vector -> the single vector has a fixed size.
- Making the fixed vector bigger to cure the bottleneck -> the limit moves, it does not go.
- Thinking the loss rewards any valid translation -> only the reference's next token counts.
- Believing attention weights are annotated, or are exact alignments -> learned as a by-product; a clue, not proof.
- Reading token-level attention as word-level -> add up the pieces of a word first.
- Taking the greedy path for the most probable output -> a wider search can find a better one.
- Filling the beam with the children of the best parent -> all extensions are ranked together.
- Believing a wide enough beam always finds the best path -> pruning can still drop it.
- Comparing hypotheses of different lengths by raw probability -> the shortest wins.
- Reading length normalisation as "prefer the longest" -> it compares quality per word.
- Widening the beam to fix an output the model itself prefers -> that is a model error.
- Over-correcting for length -> rambling, repetitive outputs.
- Translating a name by its meaning -> copy or transliterate it.
- Trusting digits to be copied -> numbers get altered; check them.
- Judging unknown words by their share -> one unknown word can be the key fact.
- A large sub-word vocabulary on little data -> most pieces are too rare to learn.
- Unclipped counts in BLEU -> repeating a matching word scores 1.0.
- Dividing by the reference length for precision -> that is recall.
- Forgetting the brevity penalty, or using the plain length ratio -> exp(1 - r/c).
- Thinking clipping limits output length -> it limits credit per n-gram.
- Averaging sentence scores and calling it BLEU -> BLEU pools counts over the test set.
- Comparing BLEU across test sets or tokenisations -> not comparable.
- Scoring word endings at word level only -> a right stem with a wrong ending gets nothing; character n-grams give partial credit.
- "Few speakers" as the meaning of low-resource -> it is about parallel data.
- Back-translating the wrong side -> the human-written text must be the target.
- Flooding training with synthetic pairs -> the model adapts to machine-style input.
- Treating related languages in different scripts as sharing words -> only after transliteration.
- Feeding romanised text to a model trained on native script -> unfamiliar tokens, garbage out.
- Trusting a fluent output -> fluency says nothing about faithfulness.
- Relying on overlap scores to catch a lost negation -> a harmless synonym can cost just as much.
- Round-trip translation or the model's own confidence as a quality check -> both can hide errors.

## Interview angle
- **"Walk me through how a neural translation model produces a sentence."** The encoder turns the source tokens into vectors. The decoder writes the target one token at a time, each step using the source (through attention) and the tokens written so far, until it emits an end token. Training uses teacher forcing and cross-entropy against a reference; at inference a search such as beam search picks the output.
- **"Greedy or beam search, and why does beam search need length normalisation?"** Greedy commits to the best word at each step and cannot recover from an early mistake. Beam search keeps k partial outputs and usually finds a higher-scoring one while scoring about k times as many extensions, with no guarantee. Scores are products of numbers below 1, so shorter hypotheses win unfairly; dividing the log score by a power of the length fixes that, and the power is tuned because too much makes outputs ramble.
- **"How does BLEU work and what are its limits?"** Clipped n-gram precision against references for n = 1 to 4, combined by a geometric mean, times a brevity penalty for short outputs. It is cheap and repeatable, but it sees only surface overlap: synonyms and other word orders are punished, a dropped "not" hardly registers, and scores are not comparable across test sets or tokenisations. Use it over whole test sets, alongside chrF for morphologically rich languages and human judgement of adequacy and fluency.
- **"You have 20,000 sentence pairs for a new Indian language. What do you do?"** Train jointly with a related, better-resourced language (shared sub-words, possibly after mapping to a common script), add back-translated target-language text with the ratio under control, keep the sub-word vocabulary small, and evaluate on clean human-translated test data with speaker review.
- **"The translations read well. How do you know they are right?"** Fluency is not faithfulness. Check length ratios, numbers, names and untranslated copies automatically against the source; watch for gender and formality choices the source did not make; test on the real domain; and have speakers review samples, because overlap metrics miss meaning errors.

## Source material
To be added.
