# Session 2 — Spell Checkers and Grammar Checkers

**Slides:** `materials/lecture-slides/Slides from Taxila/NLP Applications Session 2- Spell Check and Grammarcheck  Dr. Chetana Gavankar.pdf`
**Transcript:** `transcript/Class 2 (31-Oct) - Spell and Grammar Check - Prof. Chetana Gavankar.docx`
**Textbook:** Jurafsky & Martin (3rd ed.), **Appendix B** (Spelling Correction and the Noisy Channel)

> **One-line idea:** to fix a typo, (1) *generate* nearby real words, then (2) *rank* them by "how likely is this word in general / in this sentence" × "how likely is it that someone mistyped it this way". That's the **noisy channel model**, and it's the heart of this session.

**Why this is the first application of the course:** the professor called it "the simplest application, yet extremely important". Almost every bigger NLP application later in the course (RAG, question answering, chatbots, translation) quietly depends on clean text going in and clean text coming out.

---

## What the professor stressed / exam hints

- **Mid-sem is closed book.** She said she cannot ask "tune this hyperparameter" or "fine-tune this LLM" questions on paper, so expect **numericals on (a) evaluation measures (precision, recall, F0.5) and (b) the statistical techniques (noisy channel, bigram context)**.
- **Watch the ORDER of words when computing bigram probabilities.** Her exact point: "I had specifically told you that in exam, when you calculate, make sure that you see the order of the words as well — whether it is coming before this word or next to this word." P(whose | actress) uses the count of "actress whose" (actress first), not "whose actress".
- **Evaluation is covered in every application session** — every application must be evaluated before it is "production ready". She called evaluation "a very important part" and said "you can expect mathematical problems, so please pay attention".
- **Know Bayes' rule cold:** posterior, prior, likelihood, and *why* we drop the denominator P(x).
- **Know where each probability comes from:** P(w) from simple word counts in any big corpus (no labels needed); P(x|w) needs a **corpus of real misspellings** (labelled pairs of wrong → right).
- **Edit distance 1 covers ~80% of real typos; 2 covers almost all the rest.** That's why candidate generation stops at distance 1 or 2.
- **Real-word errors: the hard part is *detecting which word is wrong*.** After that, it's the same recipe as non-word errors.
- **Spell check → encoder-only (BERT) is enough. Grammar check → encoder-decoder (T5 / BART) is needed**, because it is sequence in, sequence out.
- **Production systems are hybrid** (even Google, Microsoft, Grammarly): cheap dictionary/statistical methods for small fixes, transformers for harder ones. Don't assume "old technique = useless".
- Grammar checking: only know the **steps and tools**; no detailed numerical problems on transformer internals there.
- ERRANT "just tells you the type of error". What's critical is **precision, recall and F0.5**.

---

## 1. Types of errors

| Error type | Example | Easy or hard? |
|---|---|---|
| **Non-word** | *recieve* → receive | Easy to *detect* (not in dictionary) |
| **Real-word** | *their* vs *there*, *two of thew* | Hard — every word is valid, need context |
| **Syntactic** | *She go to school* | Grammar checker |
| **Semantic** | *Colorless green ideas sleep furiously* | Grammatical but meaningless |
| **Punctuation** | missing commas / apostrophes | Grammar checker |

- **Non-word error** = the typed word is not a real English word at all. A simple dictionary lookup catches it.
- **Real-word error** = the typed word *is* a real word, just the wrong one here. Both spellings are valid, so you must look at the surrounding words (the **context**).
- **Syntactic** = breaks grammar rules (verb form, agreement). **Semantic** = grammatically fine but doesn't make sense (the "levels of understanding" example from the NLP course).
- Common everyday grammar slips: dropping **articles** (*a*, *the*) — we all do it in short-hand messages, but they can matter for meaning — and **punctuation** (comma vs colon, single vs double quotes, apostrophes). "None of us are aware of all the rules and sometimes we don't care", but for a machine trying to interpret text, punctuation carries a lot of value.
- **Grammar check includes spell check.** Grammar check is the bigger scope; spell check is an implicit first step. That's why both are taught together and share the same techniques.

Where we use them (class answers): Word, email drafting, phone keyboards, WhatsApp (which "does all kinds of crazy things" because it learns from what you mistyped earlier), documentation.

**Why it still matters in the LLM era** (the professor spent time on this because students ask "doesn't the LLM just handle it?"):
- **Prompts:** everything in agentic AI runs on prompts. A typo distorts the *intent*, and the output quality "may go haywire". Modern AI systems run spell/grammar cleaning as a **pre-processing step** before the prompt reaches the model, and again as a **post-processing step** on the output.
- **Query normalization:** "wether in pune" → "weather in Pune".
- **RAG retrieval:** RAG (Retrieval-Augmented Generation = fetch relevant text chunks, then give them to the LLM) embeds your query into numbers. A misspelled query gets a poor embedding, so the wrong chunks come back.
- **Agent actions and tool calls:** a wrong tool name or argument ("delte file") means the code can't find the tool, or does the wrong thing (travel booking, robotics/physical AI). Outputs passed between agents, or JSON outputs, must also be correctly formatted.
- **Hallucinations:** errors in input or output can compound into confident but false answers.
- **User trust:** visible typos make users immediately doubt the whole system.
- **API cost:** sending a bad prompt to a paid API (OpenAI, Gemini, etc.) wastes tokens; the model may ask the user to correct it, and you pay again. Enterprises care a lot about this.
- **OCR / speech-to-text cleanup:** see section 8's Q&A.

---

## 2. Dictionary-based techniques (finding candidates)

**Why still study "old" methods?** In production, the professor said, companies from Google and Microsoft to small startups use a **hybrid** architecture, including Grammarly (they don't publish their code, but they say they're hybrid). Simple methods sometimes give *better* results for small corrections, need **no training, no GPU and very little memory**, are fast, and have a smaller carbon footprint.

The catch: dictionary methods need a **dictionary of correct words for your application**. You can only measure "how far is this typo from a real word" if you have the real words.

### 2.1 Edit distance (Levenshtein)
- **Definition:** the minimum number of single-character edits — **insert, delete, substitute** — to turn one word into another. Think of it as "how many keystrokes to fix it".
- *receiv* → *receive* = 1 (insert e). "wether" → "weather" = 1 (a letter was deleted by mistake).
- **Damerau-Levenshtein** adds a 4th edit: **transposition** of two adjacent letters (*recieve* ↔ *receive*, *caress* ↔ *acress*). Most real typos are one of these four.
- **How it suggests corrections:** compute the edit distance from the typo to similar-looking dictionary words, then suggest the **top-k** with the smallest distance. The app can either *show options* (human in the loop, like Word/email) or *auto-replace* — your choice per application.
- **Limit of pure dictionary methods:** if several words are all at distance 1, the dictionary alone can't say which is best. Statistical methods (section 3) can rank them using counts.
- Levenshtein is not only for dictionary methods — the statistical and transformer methods also use it to generate candidates.
- In code it is computed with **dynamic programming** (a table that reuses answers to smaller sub-problems, storing the previous insert/delete/substitute operations).

### 2.2 Trie (prefix tree)
- A tree where each node is one letter; walking down spells a word. Lookup costs **O(k)**, k = word length, no matter how big the dictionary.
- Prefix "ca" → car, cat, cake. Great for autocomplete / auto-suggest while typing. (Not covered in depth in class — "not exactly spell check".)

### 2.3 BK-tree
- A tree organised by edit distance, so you can skip whole branches that are too far away. "book" with radius 1 → books, boo, cook. Worst case still checks every word.

### 2.4 Soundex (phonetic)
- Encodes how a word *sounds*: Smith and Smythe → both **S530**. Good for names and speech-to-text, weak for general typos ("phone" vs "fone").
- How the code is built: keep the first letter; **ignore vowels**; map consonants to digits (1–9 groups); result is a **4-character code**. Words with the most similar codes are suggested.
- Not examined in depth — the course focuses on text, not speech.

### 2.5 Faster candidate generation (in increasing cleverness)
1. Scan the whole dictionary computing edit distance (baseline, slow).
2. Trie + **Levenshtein automaton** to prune.
3. Character **k-gram index** (index words by their 2- or 3-letter chunks).
4. **SymSpell** — precompute all *deletion* variants of every dictionary word; at query time only generate deletions of the typo and match. Very fast.
5. Re-rank candidates in context — and **always keep the original word** as a candidate (it might be right).

**Why stop at distance 1 or 2:** people rarely get all 8 letters of an 8-letter word wrong. About **80%** of typos are within 1 edit, most of the rest within 2. Searching further wastes compute and adds latency. You can tune this limit per language, domain and application.

Also handle word-boundary errors: *thisidea* → this idea, *inlaw* → in-law (also distance 1: one hyphen or space).

---

## 3. The Noisy Channel Model (core exam topic)

**Analogy:** the writer *meant* word **w**, but it passed through a "noisy channel" (fat fingers) and came out as **x**. We see x and want to guess w.

The professor's explanation of the name: the system generates many possible "noisy" versions/candidates — it doesn't know which one is right — and the channel model scores how likely each one is to have been garbled into what you typed.

Using Bayes' rule:

ŵ = argmax over w of P(w | x) = argmax P(x | w) · P(w)   (P(x) is the same for all w, so we drop it)

| Part | Name | Plain meaning |
|---|---|---|
| P(w \| x) | **Posterior** | Given the typo x, how likely is it that the writer meant w? (what we want) |
| P(x \| w) | **Likelihood** / channel / error model | If they meant w, how likely is it they typed x? |
| P(w) | **Prior** / language model | How common is w in general? |
| P(x) | Evidence | Probability of the typo itself — **dropped**, because it's the same number for every candidate, so it can't change which one wins |
| argmax | "pick the w with the highest score" | from the vocabulary V |

- **P(w)** — the **language model / prior**. **Easy**: count how many times w appears in a big corpus and divide by total words (e.g. counts from the 404,253,213-word **Corpus of Contemporary English, COCA**). No labelled data needed — Wikipedia, Google Books, web crawls all work. Tells us "the" is far more likely than "thew".
- **P(x | w)** — the **channel / error model**. **Harder**: you need a corpus of *real mistakes* — a history of how often people typed "thier" when they meant "their". Such lists exist openly (e.g. **Peter Norvig's** list of misspellings and counts of single-edit errors, http://norvig.com/ngrams/). In class she opened one: each correct word with all its observed misspellings.
- Real probabilities are tiny (10⁻²⁰ and smaller). You can take **logarithms** to squash them into a manageable range; the winner (argmax) is the same either way. "Probability boils down to counting things."
- This idea is the same one LLMs use implicitly: in an LLM, **attention** plays the role of looking at context. LLMs succeed largely because their training data is web-scale, so they've seen nearly every correct and incorrect spelling — but they need GPUs, which is overkill for a simple spell check.

### 3.1 Confusion matrix (where P(x|w) comes from)
- **Confusion matrix** here = a table counting, for each pair of letters, how often one edit turned one into the other in real typos.
- Count, over a big list of real typos (e.g. Peter Norvig's / Kernighan's lists), how often each edit happens: `del[x,y]`, `ins[x,y]`, `sub[x,y]`, `trans[x,y]`.
- Turn counts into probabilities: how often the edit happened ÷ how often its context letters appear. E.g. for substitution:
  P(x|w) = sub[x,w] / count[w]
- **Add-1 smoothing** (same trick as in Naive Bayes): some edits never appear in the training list (e.g. "qa", "aq" count 0 in Kernighan's chart) even though q and a are neighbours on a keyboard. A 0 would kill the whole product. Fix: add 1 to every count:
  P(x|w) = (sub[x,w] + 1) / (count[w] + |A|), where |A| = alphabet size.

### 3.2 Worked example: "acress"
Step 1 — **generate** candidates within one edit (Damerau-Levenshtein, dictionary lookup):

| Candidate | Edit type | What went wrong |
|---|---|---|
| actress | deletion | the "t" was dropped (typed "c" where "ct" was meant) |
| cress | insertion | an extra "a" was added at the start |
| caress | transposition | "ca" typed as "ac" |
| access | substitution | "r" typed instead of "c" |
| across | substitution | "e" typed instead of "o" |
| acres | insertion | an extra "s" — **listed twice**, because either of the two s's could be the extra one |

Step 2 — **score** each: P(x|w) from the confusion matrix × P(w) from COCA. The standard textbook table (shown on the slide):

| Candidate | Edit x\|w | P(x\|w) | P(w) | 10⁹ · P(x\|w)·P(w) |
|---|---|---|---|---|
| actress | c\|ct | .000117 | .0000231 | **2.7** |
| cress | a\|# | .00000144 | .000000544 | .00078 |
| caress | ac\|ca | .00000164 | .00000170 | .0028 |
| access | r\|c | .000000209 | .0000916 | .019 |
| across | e\|o | .0000093 | .000299 | **2.8** |
| acres | es\|e | .0000321 | .0000318 | 1.0 |
| acres | ss\|s | .0000342 | .0000318 | 1.0 |

How to read one row: actress → 0.000117 × 0.0000231 ≈ 2.7 × 10⁻⁹, so 2.7 in the last column.

Step 3 — **argmax**: **across ≈ 2.8, actress ≈ 2.7** — almost tied (the others are far smaller and can be ignored). Even if real numbers were 10⁻²⁰ vs 10⁻¹⁹, argmax would still work — but here the two are too close. **The channel model alone can't decide. We need context.**

### 3.3 Adding context: bigram language model
- A **bigram** = a pair of neighbouring words. A bigram model looks at the previous word: P(sentence) = P(w1)·P(w2|w1)·…·P(wn|wn−1). This is the **chain rule** (break a sequence's probability into one-word-at-a-time pieces) from the n-gram topic in the NLP course.
- Bigram + unigram is usually enough; trigrams can be added with their own weight.
- For unigrams P(w) is never zero (the dictionary comes from the corpus), but bigram counts are often zero → smooth by **interpolating** with the unigram:
  P(wk|wk−1) = λ·P_uni(wk) + (1−λ)·P_bi(wk|wk−1),  where P_bi = C(wk−1, wk)/C(wk−1).
  (λ = a weight between 0 and 1 that you choose.)
- **Order matters (exam hint):** C(wk−1, wk) counts the pair *in that order*. For P(whose | actress) you count "actress whose", not "whose actress".
- Sentence: "a stellar and versatile **acress** whose combination of sass and glamour…" (counts from COCA with add-1 smoothing)
  - P(actress|versatile)=.000021, P(whose|actress)=.0010
    → .000021 × .0010 = .000000021 = **210×10⁻¹⁰**
  - P(across|versatile)=.000021, P(whose|across)=.000006
    → .000021 × .000006 = .000000000126 ≈ **1×10⁻¹⁰**
  - The left context ("versatile") is equally happy with both; the **right context ("whose")** decides. "actress whose" is common, "across whose" is rare.
  - **actress wins by ~200×.** Context settled it.
- So a non-word correction does **two cheap computations**: (1) noisy channel score per candidate, (2) context (bigram) score. Both run fast even on a CPU — the SymSpell demo returned almost instantly — whereas an LLM API costs money per call, and a local LLM (even a small one like Qwen) needs GPU power.

---

## 4. Real-word spelling errors

Problem: "two of **thew**" — every word is in the dictionary, so a dictionary check finds nothing.

How it differs from non-word errors:
- **Any word** in the sentence might be the wrong one, so you must generate candidates for **every** word, and each word's own spelling must be kept as a candidate (it might be correct).
- **Context is a must** (for non-word errors it only helps break ties).
- The hard part is **detection** — finding *which* word is wrong. For non-words the dictionary told you; here it can't.

Recipe:
1. For **every** word, generate candidates: the word itself + all 1-edit real words + homophones.
   - two → {to, tao, too, two}; of → {off, on, of}; thew → {threw, the, thaw, thew}
2. Score every possible sentence with the language model P(W) = P(w1, w2, w3) using the chain rule (or a classifier) and pick the best (argmax).

This forms a **lattice** (a grid of all choices per position): 4 × 3 × 4 = **48** paths. The best path is "two of **the**". With longer sentences this grows exponentially.

**Simplification — at most one error per sentence:** people usually make one mistake in a phrase, not one in every word. So **hold all words fixed except one**, try that word's alternatives, then move to the next word. Instead of 48, only 3 + 2 + 3 = **8 changed sentences + the original = 9**. Much faster. The professor compared this to the **Viterbi** idea from POS tagging in the NLP course (take the best at each step instead of trying every path).

After this step tells you *which word* is most likely wrong, the rest is the **same as the non-word recipe**: edit-distance-1 candidates → noisy channel score → bigram/trigram context to break ties.

**Norvig's "thew" table:** keeping "thew" has a high P(x|w) (0.95 — people usually type what they mean) but a tiny prior P(w); "the" has a big prior (0.02). Final score: the = 144 vs thew = 90 → correct to "the". In context, "two of the" confirms it.

**Long sentences:** break the sentence into smaller parts (e.g. noun phrase, verb phrase), or only look at a small window (say ±2 words). Usually a few words of context is enough; for long-range dependencies, attention-based models help.

**Link to LLMs:** an LLM does the same P(x|w)·P(w) idea *implicitly* — context replaces hand-built confusion matrices. Risks: it may "correct" a correct word or change meaning, and each call costs tokens. So a **cheap classical corrector first, LLM second** is a sensible hybrid.

---

## 5. Machine-learning / neural approaches

All approaches (statistical, ML, transformer) apply to **both** spell check and grammar check. In practice, **statistical methods are popular for spell check**, and **ML/transformer methods for grammar check** — which is why the statistical part got the deep treatment.

**Framing spell check as ML (class discussion):** it's a **supervised multi-class classification** problem.
- **Classes** = the possible corrections for the input (for *acress*: actress, across, acres, …).
- **Features** (for classic ML like SVM) = context words, part-of-speech tag, whether the word is in the dictionary, edit distance, etc. — hand-made. Deep learning (RNN, LSTM) learns features automatically.
- **Labelled data** is required: "this word is wrong in this context, this is the correct one". Whether it's 20 weights in an SVM or 5 billion in an LLM, you're learning weights from good-quality training data.

| Approach | How it works | Status |
|---|---|---|
| RNN / LSTM / feature classifiers | Classic neural baselines | Historical, for teaching |
| **GECToR** (edit tagging) | Tag each token with an edit: KEEP, DELETE, REPLACE_x, APPEND_x… | Established, fast, explicit local edits; fixed edit vocabulary |
| **T5 / BART** (encoder-decoder) | Translate "bad sentence" → "good sentence" | Flexible; may over-edit |
| **BERT / RoBERTa** | Contextual classifier | Good at *detecting* errors & ranking candidates |
| **LoRA / QLoRA adapted LLMs** | Fine-tune only small adapter weights (e.g. Gemma 2 in MultiGEC-2025) | Efficient adaptation |
| **Minimal-edit LLMs** | Prompt/fine-tune to change only what's wrong | Keeps meaning & correct text |
| **Hybrid post-correction (PoCO, EMNLP 2025)** | Big LLM rewrites broadly (high recall) → small trained model removes over-corrections (precision) | Research |

- **GEC** = Grammatical Error Correction. **GECToR** is a transformer-based tool built specifically for it.
- **Encoder-only vs encoder-decoder (exam-worthy):** spell check emits one word at a time → an **encoder-only** model like BERT is enough. Grammar check takes a whole incorrect sentence and emits a whole corrected sentence (sequence → sequence) → needs an **encoder-decoder** like T5 or BART.
- **LoRA** = instead of retraining all billions of weights, train a tiny add-on (a PEFT method — Parameter-Efficient Fine-Tuning). **QLoRA** = same but with the base model **quantized** (weights squeezed from 32-bit floats to 4-bit/NF4, some now try 1-bit). Fewer bits → less memory and compute, at some cost in accuracy. Same spirit as fine-tuning for your domain: "I want it best at finance, I don't care about Bollywood."
- You can also use small language models (e.g. Qwen) or RAG to adapt to your domain.
- **Minimal edits vs fluency edits:** minimal = fix only errors; fluency = rewrite to sound native. Choose explicitly.
- Research is active (papers up to 2026), especially for **multilingual** spell/grammar check (e.g. Indian languages — covered in the multilingual session).

---

## 6. Grammar checking techniques

Spell check comes first: assume all spellings are fixed, then check grammar.

Classic pipeline: **Tokenize → POS-tag → Parse → Detect error → Suggest**.
- **POS tagging** = label each word noun/verb/adjective… Rule-based, or statistical (**HMM + Viterbi** from the NLP course), or neural.
- **Rule-based** (LanguageTool has thousands of rules): subject–verb agreement, articles, tense. For simple checks like "is subject–verb–object order followed?", rules are enough.
- **Dependency parsing** (who depends on whom: "She" → subject of "go") helps catch agreement errors. **Constituency parsing** (phrase tree, statistical version from the NLP course) supports rule checks. Parsing alone does *not* prove a sentence is correct.
- **Neural GEC** (taggers, encoder-decoders, LLMs) can skip explicit parsing.
- Last step — **suggest**: either auto-correct or show options and let the human choose.
- The professor said no numerical problems on transformer internals (parameters, softmax, attention matrices) here; know the steps and tools.

---

## 7. Tools

**Open-source spelling:** LanguageTool (rules + resources, grammar too), Hunspell (dictionary + affixes; used in LibreOffice/Firefox), SymSpell (symmetric delete + context, very fast, word segmentation), pyspellchecker & TextBlob (frequency + edit distance baselines). None of the simple ones look at the sentence → treat them as baselines. They need **no training**, run locally, and keep your **data private** (nothing sent to an API).

**Open-source grammar:** LanguageTool, GECToR, ERRANT (also labels error *types*), Hugging Face Transformers + PEFT (LoRA/QLoRA).

**Commercial/online:** Grammarly (most popular, grammar + writing support, paid), QuillBot, ProWritingAid, LanguageTool web. Cautions: free ≠ open source; check privacy before pasting confidential text — the professor's example: don't paste an **unpublished research paper** into a free web tool, someone could misuse it; AI rewriting can change meaning. Pick tools by latency, accuracy and quality — which is why evaluation matters.

**Evaluation tools/data:** ERRANT; datasets CoNLL-2014, BEA-2019, JFLEG, MultiGEC (12 languages).

### 7.1 Demo shown in class (notebooks to be shared; the lab session covers them in detail)
- **Levenshtein from scratch:** a dynamic-programming function computing edit distance (insert/delete/substitute), returning a ranked list of suggestions.
- **Noisy channel from scratch:** computes prior and channel probabilities and picks the max as the correction. Output quality was good.
- **Domain terms:** adding technical words (medical examples like **HbA1c**, **LDL cholesterol**) to the corpus so they're not "corrected" away. Point: you can adapt statistical/rule-based checkers to medical, finance, physics, chemistry **without fine-tuning a model**, just by changing the corpus counts and rules.
- **SymSpell** (`symspellpy` library): very fast, very high quality; it split a sentence typed **with no spaces** into correct separate words (word segmentation). Ready-made library, so you can't tweak the algorithm like the from-scratch version.
- **pyspellchecker** and **TextBlob**: more open-source options.
- **Hugging Face transformers** for spell and grammar check.
- Her takeaway: "You don't need an LLM for every little problem in life." Use these as the basic layer, then LLMs / agentic tool calls on top.

---

## 8. Evaluation (formulas + worked numbers)

**First rule:** you need a **ground truth** (the correct answer, made by humans) to compare the system's output against. No ground truth → no evaluation.

**Positive = "there is an error / the system flags it"** (we are hunting for mistakes). Using "I am going for **walk** this afternoon" (missing "a"):

| | Sentence really has an error | Sentence is really correct |
|---|---|---|
| **System flags it** | **TP** ("hit") — flags "…for walk…" | **FP** — flags the correct "…for a walk…" |
| **System stays silent** | **FN** ("miss") — doesn't flag "…for walk…" | **TN** — leaves "…for a walk…" alone |

TP and TN are the "smiley" (good) cells; FP and FN are "sad".

Class example (spelling + grammar mixed):
- *recieve*, and two more misspellings, each correctly fixed → **TP**.
- "They play…" (already correct) but the system suggests a change → **FP** (a false alarm on correct text).
- A misspelled "definitely" left unchanged → **FN** (spelling miss).
- "He are happy" left unchanged → **FN** (grammar miss; should be "He is happy").

| Metric | Formula | Example |
|---|---|---|
| Precision | TP/(TP+FP) | 10 suggestions, 8 right → **0.80** |
| Recall | TP/(TP+FN) | 20 real errors, caught 14 → **0.70** |
| F0.5 | (1+β²)·P·R / (β²·P + R), β=0.5 → 1.25PR/(0.25P+R) | P=.8, R=.7 → 0.70/0.90 = **0.778** |

- **Precision** = "of everything the system flagged, how much was really wrong?" Penalizes false alarms. Precision 1.0 = every suggestion was right.
- **Recall** = "of all real errors, how many did the system catch?" Penalizes misses. If a paragraph has 5 errors and the system finds 2 → low recall (0.4).
- **F-score** balances the two. **F0.5** is the standard for spell/grammar check because it values **precision more**: a wrong "correction" breaks good text, which is worse than missing an error. LLMs in particular tend to suggest unnecessary corrections.

Worked F0.5, step by step (P = 0.8, R = 0.7):
1. β = 0.5 → β² = 0.25, 1 + β² = 1.25
2. Numerator: 1.25 × 0.8 × 0.7 = 1.25 × 0.56 = **0.70**
3. Denominator: 0.25 × 0.8 + 0.7 = 0.20 + 0.70 = **0.90**
4. F0.5 = 0.70 / 0.90 = **0.778** (compare F1 = 2×0.56/1.5 = 0.747)

- β = 0.5 → precision gets ~4× the weight of recall. β = 1 → equal (F1). β = 2 → recall heavier.
- When P > R, F0.5 > F1.
- **CoNLL / BEA use F0.5; JFLEG uses GLEU** (a fluency score). GLEU/BLEU-type scores are deferred to the machine-translation session.
- **ERRANT** labels each edit: e.g. "She **go** → **went** to school yesterday" = `R:VERB:TENSE` (R = Replace). Others: SPELL, ORTH (iphone → iPhone), PREP (on → in), WO (word order), VERB:FORM. Lets you see *which* error types a model is bad at.

Note: the FP/FN discussion confused many students in class and the professor said she would revisit evaluation with simpler examples next session. Anchor yourself on: **FP = flagged correct text; FN = missed a real error.**

**Challenges:** unnecessary edits to correct text, domain jargon (medical/legal), multilingual & code-switching, meaning preservation & author voice, references that miss valid alternative corrections, latency/cost/privacy, LLM judges need human calibration.

**Meaning preservation example:** "…rather be a leader than just a **member**" must not become "…than just a **follower**" — that changes the claim.

**Learner-centred GEC:** explain each edit with a hint, respect the writer's first language and register, track progress with consent.

---

## 9. Recent research (names to recognise)
- Minimal-edit LLM adaptation (BEA 2025)
- QLoRA for multilingual GEC, MultiGEC-2025 (NLP4CALL 2025)
- PoCO — post-correction via over-correction (EMNLP 2025)
- Closest-gold references / edit-similarity evaluation (ACL / TACL 2026)
- Larger context windows reduce over-correction (2026 preprint)

---

## Class Q&A

**Q: In "two of thew", why do candidates include replacement words, not just the words in the sentence?**
A: Every word gets a candidate set that includes itself plus its 1-edit alternatives. With the one-error assumption, you fix two words and try all options for the third (e.g. "two of the / two of threw / two of thaw / two of thew"), then repeat for the other positions.

**Q: For a longer sentence, won't the combinations explode?**
A: Yes. Break the sentence into sub-phrases (noun phrase, verb phrase), or only use a small window of context (e.g. ±2 words), similar to limiting the attention window. A few words of context is usually enough; for long-range dependencies use attention-based models.

**Q: After computing the sequence probabilities, what's next?**
A: Take the argmax to find which word is most likely the wrong one. Then treat that word like a non-word error: generate candidates, apply the noisy channel, and use bigram/trigram context to break ties.

**Q: English has changed a lot (Shakespeare vs today). How do grammar checkers handle that?**
A: Mostly the **vocabulary** changes; the grammar rules have stayed largely the same. Results depend on the training corpus — a model trained on modern text behaves differently from one trained on Shakespeare. Meaning drift is captured by contextual word embeddings (e.g. "broadcast" once meant scattering seeds in farming; now it means media).

**Q: How would you frame spell check as a machine-learning problem?**
A: Supervised multi-class classification: classes = candidate corrections; features = context words, POS tag, edit distance, in-dictionary flag; needs labelled training data.

**Q: Can spell/grammar check be used on images, audio or video?**
A: Not directly. First convert to text — OCR (Optical Character Recognition) for images, speech-to-text (e.g. Whisper) for audio, frames → OCR for video. That conversion is pre-processing; then the normal text spell/grammar checkers run.

**Q: Then what's the ground truth for evaluating such a pipeline?**
A: The same text ground truth used for spell/grammar check. You only need audio/image ground truth to evaluate the *conversion* step (e.g. is speech-to-text correct), not the spell check.

**Q: How do you decide if an output is a false positive or false negative?**
A: Compare against the ground truth. FP = the system flagged/changed text that was correct. FN = there was an error but the system left it alone.

---

## Self-check questions
1. Write the noisy channel formula and name each part.
2. List all candidates within one edit of *acress* and their edit type.
3. Why does context pick *actress* over *across* in "versatile acress whose"?
4. With "one error per sentence", how many sentences are scored for "two of thew"? Why fewer than 48?
5. Why add-1 smoothing in the confusion matrix?
6. Compute F0.5 for P = 0.6, R = 0.9. Compare with F1.
7. GECToR vs T5 for correction — one strength and one weakness each.
8. P(w) needs no labelled data but P(x|w) does. Why? What kind of corpus gives you P(x|w)?
9. To compute P(whose | actress), which bigram count goes in the numerator — C(actress, whose) or C(whose, actress)? What goes in the denominator?
10. Why is an encoder-only model enough for spell check, while grammar check needs an encoder-decoder?
11. A system flags 12 edits; 9 are real fixes. The text had 15 real errors. Find P, R and F0.5.
