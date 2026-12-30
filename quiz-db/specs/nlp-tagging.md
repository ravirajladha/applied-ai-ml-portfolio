# Sequence Labelling: POS & NER: coverage spec

**Ladder:** Text -> LLMs › Language Tasks   ·   **Prerequisites:** nlp-tokens (tokens, sub-word pieces), ml-bayes (conditional probability, counting), ml-metrics (precision, recall, F1), dl-rnn (bidirectional RNNs, in words), Python basics
**Why it matters for AI/ML:** A large share of practical language work is "give every token a label": part-of-speech tags, named entities, the slots of a chatbot request, PII to redact. The same handful of ideas serves all of them: the BIO scheme, decoding a best path rather than a best tag, features or contextual vectors, and scoring whole entities instead of tokens. Someone who can decode BIO by hand, fill a small Viterbi table and compute entity-level F1 can build, debug and honestly evaluate any tagger, classical or neural.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `seq-labelling` | Sequence labelling: one label per token | what the task is; one label per token, punctuation included; words and tags as two equal-length lists | why a per-word table fails (same word, different label); left and right neighbours as context | casting slot filling as tagging rather than classification; why deleting "noise" words before tagging hurts and breaks alignment | — |
| 2 | `pos-tags` | Part-of-speech tags and ambiguity | noun vs verb; `book` as verb and as noun | open vs closed classes; closed-class words are few but frequent; the neighbouring word as the clue; finding ambiguous words in a tagged corpus | why a universal tag names the job (ADP for prepositions and postpositions); ambiguous word types vs ambiguous tokens; accuracy drop on out-of-domain, code-mixed text | — |
| 3 | `bio-scheme` | Named entities and the BIO scheme | what a named entity is; B-, I-, O; one B- per entity | why B- is needed for adjacent entities; 2k + 1 labels; a one-word entity is B- | BIOES tags; converting BIO to BIOES; when the IO scheme loses nothing | nested entities cannot be written in flat BIO |
| 4 | `spans` | Spans from tags and back | entity length from a tag row; a span as (start, end) with exclusive end | decoding BIO into spans; writing spans as tags; legal and illegal sequences; lenient repair of a stray I- | counting illegal transitions (I- after O, type switch); the unflushed last entity | character offsets that fall inside a token; lenient vs strict decoders give different entities |
| 5 | `baselines` | Baselines: most-frequent tag and gazetteers | what the most-frequent-tag baseline does; the count behind it | the baseline's error on the rarer reading; fallback for unknown words; what a gazetteer can and cannot find; a look-alike word | longest-match gazetteer lookup | a gazetteer as a feature rather than a hard rule |
| 6 | `hmm` | Hidden Markov models for tagging | tags are hidden states, words are observations; transition vs emission; reading P(word given tag) | transition counts and probabilities from a tiny corpus; an emission probability from a tagged corpus | P(word given tag) is not P(tag given word); what the Markov assumption leaves out; joint probability of a tagged sentence; size of the transition table | bigram vs trigram HMM: sparsity and cost |
| 7 | `viterbi` | Viterbi decoding by hand | what Viterbi returns; what greedy decoding does; size of the table | what a cell holds; the first column; greedy is not guaranteed to match | a two-word case where greedy is wrong; one column with backpointers; why dynamic programming is exact; K x K work per column | reading the path from backpointers, not column maxima (bug and worked 3-word table) |
| 8 | `crf` | CRFs and feature-based taggers | what a feature is; reading capitalisation and suffix features | discriminative vs generative in words; a feature list with the next word | CRF vs per-token classifier; features as a one-hot matrix; counting allowed label transitions; a CRF does use the previous label | label bias (per-step vs whole-sequence normalisation); over-reliance on capitalisation |
| 9 | `neural-taggers` | Neural taggers and sub-word alignment | contextual vectors give one word several tags; top label per token from a score table | first-piece labelling and the ignore value; aligning labels to pieces; how many positions are graded; per-token argmax can be invalid | reading word predictions back from pieces; what a CRF layer adds; emission plus transition scores | why piece-level scores are not comparable; score word-level spans |
| 10 | `evaluation` | Evaluating taggers | token accuracy; exact match on start, end and type | entity precision, recall and F1 by counting; an all-O tagger with high accuracy; O tokens do not enter entity scores | a boundary error is a false positive and a false negative; per-token vs per-sentence accuracy; token accuracy vs entity matches on one example | seen vs unseen entities behind one headline F1 |

## Must-know facts
- Sequence labelling gives exactly one label to every token; the input and the output have the same length.
- The right label depends on context: the same spelling can be a noun or a verb, a company or a river.
- Open classes (nouns, verbs, adjectives, adverbs) gain new words; closed classes (determiners, adpositions, pronouns, conjunctions) are short lists of very frequent words. Unknown words are almost always open-class.
- A universal POS tag set is a small set (fewer than twenty) of coarse tags that name a word's job and work across languages.
- BIO: B-X opens an entity of type X, I-X continues it, O is outside. Every entity has exactly one B-. With k types there are 2k + 1 labels.
- B- exists to split adjacent entities of the same type. BIOES adds E- (last token) and S- (single token).
- An I- tag must follow a B- or I- of the same type; `O I-X` and `B-X I-Y` are illegal.
- Decoding: open at B-, extend over matching I-, close at anything else, and close what is still open at the end of the sentence.
- Flat BIO cannot represent nested or overlapping entities.
- For a word never seen in training, the most common tag among rare words is a rule of thumb, not a fact about the word.
- The most-frequent-tag baseline is strong on POS tagging and must be reported next to any model; it fails on the rarer reading and on unknown words.
- A gazetteer finds listed names without training, misses unlisted names and fires on look-alike words; it is best used as a feature.
- HMM: tags are hidden states. Transition P(tag | previous tag) = count(previous tag, tag) / count(previous tag). Emission P(word | tag) = count(word, tag) / count(tag).
- P(word | tag) is not P(tag | word).
- The HMM score of a tagged sentence is start x emission, then transition x emission for each further word.
- There are K^n tag sequences; Viterbi finds the best one in about n x K x K steps and is exact.
- A Viterbi cell holds the probability of the best path ending in that tag at that word, plus a backpointer; the answer is read by following backpointers from the best final cell.
- Greedy decoding can be wrong because the best first tag may force a poor transition.
- A CRF is discriminative, takes arbitrary overlapping features, has a score for every label pair and normalises over whole sequences.
- Neural taggers: an encoder gives per-token label scores; a CRF layer adds label-pair scores and Viterbi decoding.
- Sub-word alignment: label the first piece of each word, ignore the other pieces and special tokens in the loss (-100), and evaluate on words.
- Token accuracy suits POS tagging; NER is scored by entity-level precision, recall and F1 with exact match on start, end and type.
- With most tokens O, high token accuracy can go with poor entity F1; a boundary error is one false positive plus one false negative.

## Common traps (each one must have at least one question)
- Looking each word up in a table -> the same word needs different labels in different sentences.
- Removing stop-words before tagging -> the best context clues are gone and labels no longer line up with the text.
- "Frequent, so ambiguous" -> a word is ambiguous only if it was seen with more than one tag.
- "Few words are ambiguous, so tagging is easy" -> the ambiguous words are common, so a large share of tokens need context.
- I- for a one-word entity or for the first word -> every entity starts with B-.
- Counting B- and I- tags as entities -> that counts tokens; entities = number of B- tags.
- Dropping B- (IO tags) -> adjacent entities of the same type merge into one.
- "B- must be followed by I- or O" -> B- may follow anything; B-PER B-PER is two people.
- I-ORG straight after B-PER -> a type switch inside an entity is as illegal as I- after O.
- A decoder that closes spans only at the next tag -> the entity that ends the sentence is lost.
- Comparing systems decoded with different repair rules -> lenient and strict decoders give different entity counts.
- Entity boundaries inside a token (attached punctuation) -> the entity is dropped or stretched without an error.
- Flat BIO for nested entities -> one of the two entities is silently lost.
- The baseline on the rarer reading -> wrong every time, since it never looks at context.
- Shortest gazetteer match first -> `Mumbai` fires inside `Navi Mumbai`; try the longest match first.
- A gazetteer as a hard override -> look-alike ordinary words become entities; use it as a feature.
- Dividing by the word's count for an emission -> that is P(tag | word); the emission divides by the tag's count.
- Counting transitions across sentence boundaries -> pairs are counted inside a sentence only.
- "The transition table grows with sentence length" -> it is K x K, reused at every position.
- More context in an HMM for free -> a trigram model has K^3 transitions, mostly unseen.
- Best tag at each step -> greedy can miss the best path.
- Taking the highest cell in each column -> those cells may not connect; follow the backpointers.
- "The larger previous cell always wins" -> the transition into the current tag matters too.
- "A CRF is a per-token classifier" -> it scores label pairs and decodes the whole sequence.
- "Discriminative means no label dependencies" -> a linear-chain CRF has a score for each label pair.
- Per-step normalisation (MEMM) -> label bias; a CRF normalises over whole sequences.
- Leaning on capital letters -> lower-case queries lose the clue.
- Labelling continuation pieces O -> the model learns that the inside of a name is not an entity; ignore them instead.
- Reading predictions at every piece -> only the first piece of each word was trained.
- Per-token argmax -> can output I- after O.
- Scoring pieces instead of words -> long names count many times and the score depends on the tokenizer.
- Token accuracy for NER -> an all-O tagger scores high and finds nothing.
- Partial credit under exact match -> a span that is too short, too long or wrongly typed is simply wrong, and costs precision and recall together.
- 97% per token read as 97% per sentence -> about half of 20-token sentences contain an error.
- One headline F1 -> it can rest on names memorised from the training data.

## Interview angle
- **"Why BIO, and why is the B needed?"** A tagger emits one label per token, but entities are spans. BIO encodes spans as per-token labels: B- opens, I- continues, O is outside. Without B-, two adjacent entities of the same type would look like one. Decoding back to spans must handle illegal sequences such as I- after O, and the repair rule must be the same for every system compared.
- **"Explain Viterbi and why greedy fails."** There are K^n tag sequences. Because a tag depends only on the previous tag, the best path into each tag at each word is all that needs to be kept: fill an n x K table left to right, each cell = best previous cell x transition x emission, with a backpointer. Read the answer by following backpointers from the best last cell. Greedy commits to the best tag so far and cannot undo a choice that forces a poor transition later.
- **"HMM vs CRF?"** An HMM is generative: P(words, tags) from transition and emission tables, estimated by counting. A CRF is discriminative: P(tags | words) with arbitrary overlapping features (capitalisation, suffixes, neighbouring words, gazetteer hits) and label-pair scores, normalised over whole sequences, which avoids the label bias of discriminative models normalised at each step (MEMMs).
- **"How do you fine-tune a transformer for NER when words split into pieces?"** Tokenise with word ids, give each word's label to its first piece, set the other pieces and special tokens to the ignore value so the loss skips them, read predictions at first pieces, and evaluate on word-level spans. A CRF layer or constrained decoding keeps the output valid BIO.
- **"Your tagger has 97% accuracy. Is it good?"** For POS, compare with the most-frequent-tag baseline and remember 0.97^20 is about 0.54 per sentence. For NER, token accuracy is dominated by O; report entity-level precision, recall and F1 with exact match, and split by seen and unseen entities.

## Source material
To be added.
