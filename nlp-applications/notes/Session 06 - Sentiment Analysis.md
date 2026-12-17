# Session 6 — Sentiment Analysis and Opinion Mining

**Slides:** `materials/lecture-slides/Slides from Taxila/NLP Applications Session 6- Sentiment Analysis.pdf`
**Transcript:** `transcript/Class 7 (12-Dec) - Slot Error Rate and Sentiment Analysis - Prof. Chetana Gavankar.docx` (the first ~15 min finish Conversational AI: slot error rate, observability tools — see the Conversational AI notes)
**Textbook:** Jurafsky & Martin (3rd ed.), Ch. 4 (Naive Bayes & sentiment) and Ch. 25 (lexicons for sentiment, affect)
**Classic refs:** Bing Liu, *Sentiment Analysis and Opinion Mining* (2012); Pang & Lee (2002, 2008); Turney (2002); Hu & Liu (2004); VADER (Hutto & Gilbert 2014)

> **One-line idea:** sentiment analysis = teaching a computer to tell *how people feel* about something from what they write. You can do it with a **word list** (lexicon: "great" = +3), a **classic ML classifier** (Naive Bayes / SVM on word counts), a **fine-tuned BERT**, or just **ask an LLM**. The hard, valuable version is **aspect-based**: not "this phone review is positive" but "camera +, battery −".

---

## What the professor stressed / exam hints

- **Mid-sem syllabus = everything up to and including Sentiment Analysis** (this class). The next class (the last before the mid-sem) is a **recap of the whole mid-sem content + solving evaluation problems + doubts**.
- She will share the **paper structure** (weightage per module and where to expect mathematical problems) plus a **sample paper from last time** on the e-learn (Taxila/Canvas) portal — "don't rely on it, we change every time".
- **"You can expect mathematical problems on evaluation."** The sentiment-analysis evaluation slide (§9) was *not* taught in this class — it was moved to the review session. Practise confusion-matrix numericals (accuracy, precision, recall, F1) for every application.
- Research-paper reference slides are **extra reading, not needed for the mid-sem**. The code notebooks and the one-page HTML summary she showed are for assignments/industry, **not required for the exam**.
- **Design-level message she repeated:** first ask *what the application needs* (just pos/neg/neutral? fine-grained levels? intent? emotion? per-aspect?), then pick the approach by **accuracy vs time (latency) vs cost vs explainability**. Every approach is a trade-off.
- **Hybrid systems are what industry uses** — cheap rules (VADER) for easy, frequent sentences; transformers only for the hard ones. "You don't need to invest money and resources on fancy transformers for simple things."
- **VADER (rule-based) is still widely used in production.** Example she gave: a big global MNC doing sentiment analysis on support tickets found VADER *reduced cost and time* while giving *good accuracy and explainability*, so they shipped it.
- **Most popular industry method:** domain-specific **fine-tuned BERT** models — **FinBERT** (finance), **LegalBERT** (legal), **BioBERT** (biomedical). Plus **ABSA** is "the most common requirement across all industries".
- Memorise the **opinion quintuple (e, a, s, h, t)** and know *why* holder and time matter.
- Know the **limits of lexicon methods**: OK with negation and intensifiers, fail on **sarcasm** and **mixed / aspect-level** sentences.

---

## 1. What and why

- **Definition:** the computational study of opinions, sentiments, evaluations, attitudes, emotions and subjectivity expressed in text. Also called **opinion mining**. Other names for the same thing in papers and APIs: *review mining*, *appraisal extraction*, *opinion extraction*.
  - "Computational" just means a machine works it out — by rules, by ML probabilities, or by transformers. The input can be text, but also **audio and video** (tone, gestures, facial expressions — a happy face is itself a sentiment signal).
- **Motivation:** we are emotional people and we decide by asking others — which house, car, school, whether to do this M.Tech, which electives, whom to vote for. Now there are *too many* reviews (tweets, Amazon/Netflix reviews, blogs) — some true, some fake — to read; we need machines to summarise them.
- **Facts vs opinions:**
  - Fact (objective): "Thursday is a day." / "iPhone is an Apple product."
  - Opinion (subjective): "Thursday was a fun day." / "iPhone is good."
  - Classic search is built for facts. You cannot keyword-search "give me a phone with a better camera" or "a **nice** Japanese restaurant" — what does *nice* mean? Today LLM-based search / AI overviews can partly do this.
- **Why star ratings aren't enough (restaurant example):** you visit a restaurant for many reasons — ambience, service, food quality, cleanliness. One star rating mixes all of these. And maybe you only care about one dish (sushi, ramen) — the machine must find *which part of the text* talks about that dish and whether it's positive.
- **Different people care about different aspects (laptop example):** a student cares about **price**, an older non-technical buyer about **customer service**, someone else about reliability. A laptop can have great battery life (+) but be heavy and not robust (−).
- **Mixed reviews:** one line positive, the next negative. And sentiment has **levels** (how positive? how negative?).
- Slide examples: restaurant reviews with mixed opinions, Amazon review aspect bars, Bitcoin tweets, telecom feedback.

### Types of sentiment analysis
| Type | Output | Class example |
|---|---|---|
| **Polarity** | Positive / Neutral / Negative (or star rating) | Movie review → positive |
| **Emotion** | joy, anger, sadness, fear… | Reaction to a news item or movie |
| **Intent** | intention to buy, sell, complain | IT support tickets — e.g. a complaint ticket about an HP laptop |
| **Aspect-based** | "This **battery** of camera is too short" → battery: negative | Product features, most used in industry |

### Levels of analysis
| Level | Unit classified | Example |
|---|---|---|
| Document | Whole review / article | A 3–4 paragraph blog about iPhone 15, or a whole newspaper article → overall Positive |
| Sentence | Each sentence | Mixed review: sentence 3 → Negative |
| **Aspect** | Each entity/feature mentioned | "Camera is amazing but battery is terrible" → [camera: +] [battery: −] |

### Use cases by industry
| Industry | Use | Typical approach |
|---|---|---|
| E-commerce | Review analysis, product ranking | Hybrid: VADER + Naive Bayes + BERT, and ABSA |
| Finance | Market mood from news & tweets (elections, oil prices, war all move share prices) | Transformers, **FinBERT** |
| Healthcare | Patient feedback (facilities, doctors) | Rule + ML / transformer |
| Politics | Public opinion (elections can be won or lost on it) | DL / transformer |
| Customer support | Prioritise angry tickets ("product delivered was different from what I ordered") | Rule + ML / LLM — **hybrid**: simple frequent lines like "product was good, delivered on time" go to a lexicon, not a transformer |
| Media | Social buzz tracking | Rule + transformer hybrid |

Every app that asks you for a rating (Big Basket, Amazon…) is collecting a sentiment dataset about its service and products.

### The four approaches (and two extras)
Rule-based → classical ML → deep learning / transformers (BERT, RoBERTa, domain BERTs) → LLMs; plus **ABSA** (which can use any of these) and **multimodal** (audio/video — only touched on: audio is usually turned into text with speech-to-text such as Whisper first; video adds gestures and facial expressions. Same techniques, different input).

---

## 2. Approach 1 — Rule / lexicon-based

**Lexicon** = a dictionary of words with sentiment info (e.g. "great" +3, "awful" −3). Analogy: a price list — you look up each item and add up the bill.

Steps:
1. **Tokenize** (split the text into words/phrases) — with NLTK, spaCy or Hugging Face tokenizers. Simple analysers split into whole words (easiest); emoticons and "!" can be separate tokens.
2. Drop words that carry no sentiment — **stop words** and **closed-class words** (articles, prepositions: words whose set never changes). **POS tagging** (part-of-speech: noun/verb/adjective labels) helps, because **adjectives carry most of the sentiment**.
3. Look up each remaining token in the lexicon ("fantastic" positive, "absolutely" roughly neutral, "bad" negative).
4. Apply **valence shifters** — **negation** ("not good" flips), **intensifiers** ("very good" boosts), diminishers ("slightly")
5. **Aggregate** (e.g. add up) the scores → classify the sentence / paragraph.

Simple example: "The food was great" → tokenize → remove stop words → "great" is positive → **positive**.

Pros (as she put it): almost zero processing, practically no latency, very cheap — but writing good rules by hand is hard, which is why you reuse ready-made ones like VADER.

### Popular lexicons
| Lexicon | Notes |
|---|---|
| **VADER** | Built for social media: handles slang, emojis/emoticons, CAPS, "!!!", negation. Outputs neg/neu/pos + **compound** score in [−1, +1]. Open source — you can read the full algorithm and **edit the lexicon/rules for your own domain** (e.g. add emoticons) |
| **SentiWordNet** | Based on **WordNet** (a big graph-like dictionary: word meanings, POS, and links such as car ↔ automobile). Adds positivity/negativity/objectivity scores for ~117,000 synsets (word senses), listed alphabetically; add the scores to get a sentence score |
| **AFINN** | 2,477 words scored −5 to +5 |
| **Opinion Lexicon** (Hu & Liu 2004) | ~6,800 positive/negative words |
| **TextBlob** | Another popular rule-based Python library (shown in the demo; gives a polarity score) |

Domain-specific lexicons (finance, legal, medical) also exist ready-made.

VADER example: "The movie was ABSOLUTELY FANTASTIC! Not bad at all" → {neg 0.0, neu 0.22, pos 0.78, compound 0.87} → **Positive**. Note it correctly treats "not bad" as positive-ish and CAPS + "!" as intensifying.

**Thresholds on the compound score are your choice.** Common rule of thumb: compound ≥ 0.05 positive, ≤ −0.05 negative, else neutral. In class she said you can also simply use > 0 positive / < 0 negative, or set a wider neutral band (e.g. −0.5 to +0.5) — decide per application.

What VADER can and can't do (from her live demo):
| Input type | VADER result |
|---|---|
| Simple sentence "This is a good movie" | Positive (compound ≈ 0.4) ✓ |
| CAPS / quotes / "!" | Score changes — CAPS intensifies ✓ |
| Negation "not good" | Negative ✓ |
| Intensifiers "very", "extremely" | Much stronger score ✓ |
| Sarcasm "Great, another system outage." | **Positive (≈ +0.38)** ✗ |
| Mixed sentence (one half +, other half −) | Neutral — it scores the whole sentence, it doesn't extract aspects ✗ |

✅ No training data, fast, cheap, explainable. ❌ Misses context, sarcasm, aspects, domain meaning (in medicine a "positive biopsy" is bad news).

### Lexicon induction — how lexicons are *built* automatically
Why: for a domain (legal, bio, finance) you may have no ready-made lexicon, so you create one from a few **seed** words.
- **Bootstrapping with conjunctions** (Hatzivassiloglou & McKeown 1997): start with seed adjectives; "fair **and** legitimate" → same polarity; "simplistic **but** well-received" → opposite polarity.
- **Embedding similarity (her explanation):** give seeds like good = positive, bad = negative. For a new word such as "nice", compare its **word embedding** (a vector of numbers that captures meaning) with "good" using **cosine similarity** (how closely two vectors point the same way: 1 = same direction). Very similar to "good" → assume positive; far from it → assume the opposite. (Caveat: opposites like good/bad often sit close in embedding space because they appear in similar sentences, so real systems combine this with seeds on both sides.)
- **Turney (2002)**: extract two-word phrases matching POS patterns (e.g. adjective + noun). Polarity of a phrase = **PMI(phrase, "excellent") − PMI(phrase, "poor")**. A review's score = average phrase polarity.
  - **PMI (Pointwise Mutual Information)** = how much more often two things appear together than chance: log₂ [P(x,y) / (P(x)P(y))].
  - Intuition from class: if "poor" co-occurs with "camera quality" many times and "good" rarely does, the aspect "camera quality" gets a negative polarity. This is the same idea used later for aspect phrases in ABSA.
- **WordNet expansion:** grow positive/negative seed sets through synonyms (same polarity) and antonyms (flip).
- Today embeddings and LLMs mostly replace these, but lexicons still help for **low-resource languages** and **explainability**.

**Who needs a lexicon?** Rule-based and classic ML need you to *supply* sentiment knowledge (lexicon or features). Deep learning / transformers **learn the features themselves**, so you don't have to give them a lexicon.

---

## 3. Approach 2 — Classic machine learning

Pipeline: **raw text → preprocess → feature extraction → train model → predict**. E.g. "The song was good." → tokens → features → classifier → Positive.

In plain words (as a student summarised it in class): (1) get **labelled data** — review texts with their true label; (2) train a **classifier** — binary for pos/neg, **multi-class** for pos/neg/neutral; (3) at test time give a new sentence and get the label. Main drawback: **you need labelled data**.

| Algorithms | Notes |
|---|---|
| **Naive Bayes** | Fast, interpretable baseline; surprisingly strong on text. **Multinomial Naive Bayes** is the variant normally used — she called it the most popular ML algorithm for sentiment |
| **Logistic Regression** | Probabilistic; great with TF-IDF |
| **SVM** | Handles high-dimensional sparse text well (max margin) |
| **Maximum Entropy** | = multinomial logistic regression |
| Random Forest, **XGBoost / LightGBM** | Ensembles; best of classic ML |

| Features | Notes |
|---|---|
| **Bag of Words** | Word counts, order ignored, sparse |
| **TF-IDF** | Counts reweighted so common words matter less — the **standard feature** for NB sentiment |
| **N-grams** | Bigrams like "not good" capture negation |
| **Word embeddings** | Word2Vec, GloVe — dense meaning vectors |
| **POS tags** | Adjectives carry most sentiment |

Lexicons are often used *as features* inside these models (e.g. count of positive words).

**Labels are per review, not per word.** Nobody has time to label each word. You store the whole (cleaned) review + its label as one training row; the vectorizer (e.g. scikit-learn's `TfidfVectorizer`) turns each review into TF-IDF numbers for its words, and the model learns a weight per word. So the learning is word-level, but labelling is review-level.

**Preprocessing still matters** (even for transformers): remove URLs, HTML tags, stop words, often punctuation — so you don't waste training effort/tokens on noise. (Punctuation like "!" *can* carry sentiment, so think before dropping it.) The same cleaning is applied to every new test tweet before it goes to the vectorizer and classifier.

---

## 4. Approach 3 — Deep learning & transformers

- **Feed-forward nets:** the power of deep learning is *learning features* from data instead of hand-crafting them — **no feature engineering**. Input = embeddings of the words (e.g. averaged or concatenated e₁…eₙ) → hidden layer (W) → output layer (U) → softmax over {pos, neg, neutral}.
  - Class version: input window of words → hidden layer of, say, **4 nodes** → a **single output neuron with a sigmoid** (squashes any number into 0–1, read as a probability). Training on (review, label) pairs learns the weights **W** and **U**. At inference compute P(positive | review) and P(negative | review); the higher one wins.
- **Evolution:** RNN/LSTM (2015) → BiLSTM + attention (2016) → **BERT** (2018) → RoBERTa/XLNet (2019) → GPT-4o / Llama 3 (2023–25). ("Deep learning" here includes transformers, which themselves use feed-forward layers and attention inside.)
- **Fine-tuning BERT for sentiment:** take pre-trained BERT (3.3B words of books + Wikipedia), add a classifier on the **[CLS]** token (a special token whose final vector summarises the sentence), train on labelled reviews. Bidirectional context handles long-range dependencies.
  - **Domain BERTs:** FinBERT (finance), LegalBERT (legal), BioBERT (bio). Fine-tuned on that domain's documents, so they give better results there. BERT/RoBERTa are popular because they give **good accuracy while staying cost-effective**.
  - **Fine-tuning vs retraining** (discussed in class): *retraining* = training the whole model's weights again from scratch. *Fine-tuning* = start from a pre-trained model and adapt it with your domain data. It is **not necessarily "only the last layer"** — e.g. **PEFT** (parameter-efficient fine-tuning) methods like **LoRA** (low-rank adapters: learn two small matrices instead of updating a huge weight matrix) and **QLoRA** (LoRA on a quantized — lower-precision, smaller — model) update a small set of extra parameters.
- Illustrative accuracy on a benchmark (slides): VADER ~79% → Naive Bayes ~83% → SVM + TF-IDF ~88% → fine-tuned BERT ~96% (SST-2 is near-saturated — always test on *your* domain; her own IMDB demo gave different numbers, see "Demos").
- **LLM zero-shot:** prompt "Classify sentiment as Positive/Negative/Neutral and return JSON with a confidence score" → ~91% with no training — ideal when labelled data is scarce. Cost: **tokens** (input + output tokens, plus system prompt, all inside the **context window**) if you use an API, or **GPU** cost if you run it yourself. "It boils down to token cost."

### LLMs vs fine-tuned models (2025 studies)
Decide on three things: **data, cost, latency**.

Toolbox: Lexicon/VADER (baseline) → Fine-tuned BERT (domain-specific) → Small LM + LoRA (cheap adapters; small LMs like **Qwen**, Llama) → Zero/few-shot LLM (prompt only) → LLM + small model (hybrid).

| Situation | Winner |
|---|---|
| No labelled data | **LLM** |
| Low latency & low cost needed | **BERT** |
| Stable class balance, enough labels | **BERT** |
| Low-resource languages (e.g. Indonesian — and the same holds for Indian languages: Hindi reviews of Bollywood films, South Indian languages) | **BERT** (LLMs weaker — mostly trained on English. Groups like Sarvam AI and AI4Bharat are building Indian-language models) |
| Finance target-level sentiment | Zero-shot LLMs beat FinBERT |
| ABSA quadruples | Fine-tuned (~60 F1) > 20-shot LLM (~52 F1) |

Also: GPT-4o *without* chain-of-thought matched human labels best (more "reasoning" can overthink).
**Takeaway: prototype with an LLM, then distil into a small fine-tuned model for production.** Her summary: VADER for the baseline/basic things; fine-tuned BERT for domain-specific; zero/few-shot LLM when there's no labelled data; small LMs for lower cost; a large LLM only if you can afford it.

---

## 5. Aspect-Based Sentiment Analysis (ABSA)

Why industry loves it: if Apple wants to launch iPhone 16, it wants to know what users liked in iPhone 15 (keep it) and disliked (fix it). The same for tickets — an Amazon complaint has aspects like delivery time, right product delivered, product quality.

Example review: "(1) I bought an iPhone a few days ago. (2) It was such a nice phone. (3) The touch screen was really cool. (4) The voice quality was clear too. (5) Although the battery life was not long, that is ok for me. (6) However, my mother was mad with me as I did not tell her before I bought it. (7) She also thought the phone was too expensive…"

Notice: positives about screen/voice (from *me*), negative about battery (mild), negative about price (from *mother*), and sentence 6 is an emotion about *me*, not the phone. Two opinion holders in one review — that's what makes it hard.

### The opinion quintuple (Bing Liu) — memorise
An opinion = **(e, a, s, h, t)**
- **e** — entity (iPhone). Often already known (you're collecting feedback *for* the iPhone), so no extraction needed.
- **a** — aspect of the entity (battery life, price). **Aspects depend on the entity**: phone → voice quality, touch screen, battery; restaurant → service, food, experience; department store → discounts, service quality.
- **s** — sentiment on that aspect (+/−/score)
- **h** — opinion **holder** (me, my mother). Matters because some holders count more — an opinion from a famous public figure (her example: Amitabh Bachchan) carries more weight than an ordinary user's.
- **t** — **time** it was expressed. Matters because opinions change: an early version of a phone may be disliked and later versions liked; same for politicians and parties.

E.g. (iPhone, price, negative, mother, date-of-review).

### Finding aspects
- **Fixed list of aspects known in advance** → easy: just spot them in the text and attach a lexicon sentiment (rule-based works).
- Otherwise extract them automatically: (1) **frequency-based** — the most common noun phrases (via co-occurrence/PMI, association rule mining); (2) **train a classifier/tagger** (ML, DL or transformers).
- Key insight: **an opinion always has a target**, so use syntax to link opinion words to their targets.
- Frequency example over 500 reviews: price 450, battery life 350, voice clarity 325, camera resolution 300, screen size 100 → keep phrases above a threshold (e.g. > 100 occurrences) as the key aspects. (Association rule mining can find multi-word aspects.)
- Assumption / weakness: you need **enough reviews** (not 10–15) **for each product**, all about the same product type, and aspects found for one entity **don't transfer** to another entity. That is why pure rule/frequency methods can fail.
- Extracted aspects examples: casino → buffet, pool, resort, beds; department store → selection, sales, clothing; Greek restaurant → food, wine, service, appetizer, lamb.

### ABSA architecture (Blair-Goldensohn et al., Google)
The pioneering paper was from Google; industry still uses the same architecture today, just with transformers inside each step.
1. **Extract** opinion phrases P1…Pn from reviews
2. **Classify** each phrase's sentiment (+/−)
3. **Extract aspects** — attach each phrase to an aspect (screen size, camera, price…)
4. **Aggregate** into a per-aspect summary: Screen size 3/5 (34 reviews), Camera 3.5/5 (74), Price 2/5 (83), Voice quality 1.5/5 (54)…

Benefits: tells product teams *what* to fix — insights for decision-making. Modern (state-of-the-art) ABSA uses transformers to extract and classify jointly, usually in a hybrid with a classic NLP pipeline. Harder to build but far richer than one overall score.

---

## 6. Sarcasm — why it's hard and what helps

"Great, another system outage." — positive words, negative meaning. A lexicon scores it positive (slide: +0.8; VADER in her demo: +0.38).

Sarcasm is not a separate topic — it is part of sentiment analysis, and the **same techniques** (rules, classic ML, deep nets, transformers, LLMs) apply; what changes is the **dataset** (you need sarcasm-labelled data). It's hard even for humans: you need the context and the speaker's tone.

Why hard:
- **Literal ≠ intended meaning**, so word-level lexicon scores are wrong by design.
- **Sentiment contrast** (Riloff et al. 2013): positive sentiment + negative situation ("I *love* being ignored").
- **Context dependence:** needs the parent post, author history, world knowledge; even humans disagree.
- **Noisy labels:** #sarcasm hashtags are unreliable; "positive" training sentences may secretly be sarcastic.
- **Multimodal cues:** tone of voice, face, emojis (MUStARD video dataset) — multimodal input helps more than text alone.
- **Domain & culture:** sarcasm learnt on tweets transfers poorly to news/Reddit (or to finance/legal text).

Transformers/LLMs handle sarcasm better than rules because they were trained on huge data and see context; **LLM fine-tuning and prompting** are the popular modern approaches.

Methods evolved: rules & contrast patterns → classic ML (n-grams + features) → CNN/LSTM + attention → fine-tuned BERT (SemEval-2018) → LLM prompting.
Practical checklist: keep emojis & hashtags ✓, add thread/parent context ✓, class-weighted loss ✓, lexicon-only model ✗. Measure **F1 on the sarcastic class**, not accuracy. Datasets: SARC (Reddit), SemEval-2018 Task 3, News Headlines.

---

## 7. Real-world use cases and a scale case study

- **Finance:** LLMs score news per company → risk, portfolio, trading signals.
- **Contact centres:** transcribe calls + sentiment → flag unhappy customers.
- **Product feedback (ABSA):** "battery +, camera −"; LLM prompting reduces annotation for new domains.
- **Brand/social listening:** streaming Kafka + fine-tuned RoBERTa.
- **Multilingual:** few-shot LLMs improved most of 36 languages, weaker on low-resource ones — validate per language.
- **Airlines & public opinion:** Skytrax reviews linked to delays and service.

**Case study — phone launch on social media** (she presented it as an actual production study, not a made-up one): 2.4M tweets collected live over 72 hrs, 89% accuracy on test data, 94 ms latency. The point: at this scale nobody reads individual scores — you want the overall positive/negative split **per aspect**.
Findings: 60% positive about camera, 28% negative about the USB-C switch, sentiment dip of −0.42 after a competitor's price drop, influencers (>10k followers) amplify sentiment 3.2×.
Architecture: X API / Reddit → **Kafka** (streaming queue) → spaCy preprocessing → **RoBERTa fine-tuned on TweetEval** (a tweet sentiment dataset on Hugging Face) → TorchServe on AWS ECS (autoscaling) → Kibana + Elasticsearch dashboard. Even with a transformer, the cleaning/preprocessing step is still done.

### Tool stack
| Collect | Preprocess | Model | Serve / MLOps | Monitor |
|---|---|---|---|---|
| Tweepy/X API, BeautifulSoup/Scrapy (scrape + strip HTML tags), NewsAPI, Reddit PRAW, Kafka/Kinesis | NLTK, spaCy, HF Tokenizers, TextBlob, ftfy (fix broken unicode) | HF Transformers, PyTorch/TF, scikit-learn (ML), VADER/TextBlob (rules) | FastAPI + TorchServe, MLflow, DVC, Docker + K8s, SageMaker | Grafana + Prometheus, Kibana, W&B, **Evidently AI** (drift — she called it the commonly used monitoring tool for sentiment systems) |

---

## 8. Production issues and fixes (likely exam: "list challenges and solutions")
| Issue | Example | Fix |
|---|---|---|
| **Data / concept drift** | Slang and new entities; a 2020 tweet model degrades on 2024 data | Continuous retraining, sliding windows, drift monitoring (Evidently AI) |
| **Domain mismatch** | Movie-review model on medical forums ("positive biopsy") | Domain fine-tuning, **domain-adaptive pretraining (DAPT)** |
| **Sarcasm & irony** | "Great, another outage" → +0.8 | Contextual models, multimodal signals, discourse features |
| **Multilingual / code-switching** | Hinglish: "This product is shabby but yaar dil se acha hai" | mBERT, XLM-RoBERTa, language detection + routing |
| **Scalability & latency** | BERT ~50 ms/sample → 1M tweets ≈ 13.8 hrs on one GPU | INT8 quantization, distillation (DistilBERT ~60% faster), batching, async queues |
| **Class imbalance** | 65% neutral, 25% positive, 10% negative → biased to majority | SMOTE oversampling, class-weighted loss, per-class threshold tuning |

(Check: 1,000,000 × 50 ms = 50,000 s ≈ 13.9 hours.)

**Latency — training vs inference** (from a class question): *inference* latency (time to answer one new input) is critical for live/online analysis. *Training* time matters less. But even offline batch analysis must finish fast enough to take business decisions on millions of reviews, so latency is never irrelevant.

---

## 9. Evaluation — confusion matrix worked example

> Not covered in this class — moved to the mid-sem review session, where she said to **expect mathematical problems on evaluation**. Be able to do this by hand.

|  | Predicted + | Predicted − |
|---|---|---|
| **Actual +** | TP = 850 | FN = 50 |
| **Actual −** | FP = 30 | TN = 520 |

Plain meaning: **TP** (true positive) = positive reviews correctly called positive; **FN** (false negative) = positive reviews wrongly called negative; **FP** (false positive) = negative reviews wrongly called positive; **TN** (true negative) = negative reviews correctly called negative.

Total = 850 + 50 + 30 + 520 = 1450.
- **Accuracy** = (TP+TN)/total = (850+520)/1450 = 1370/1450 = **94.5%** — "how often is it right overall?"
- **Precision** = TP/(TP+FP) = 850/(850+30) = 850/880 = **96.6%** — "when it says positive, how often is that true?"
- **Recall** = TP/(TP+FN) = 850/(850+50) = 850/900 = **94.4%** — "of all truly positive reviews, how many did it catch?"
- **F1** = 2PR/(P+R) = 2(0.966×0.944)/(0.966+0.944) = 1.824/1.910 = **95.5%** — harmonic mean, punishes a big gap between P and R.

For imbalanced or multi-class data use **macro-F1** (average the F1 of each class equally), per-class recall and the confusion matrix (see Session 1 §3.4 — weighted F1 and accuracy can hide a class the model never predicts). For ABSA, score (aspect, sentiment) pairs. For sarcasm, report F1 on the sarcastic class.

---

## 10. Which approach when (summary table)
| Approach | Accuracy | Speed | Labelled data | Best for |
|---|---|---|---|---|
| Lexicon | Low–Med (~79% slides; ~69% in her IMDB demo) | Very fast | None | Real-time, no training budget, simple generic English |
| Classical ML | Medium (83–88%) | Fast | Required | Interpretability, small data |
| CNN / LSTM | High (90–93%) | Moderate | Large | Sequential patterns |
| Fine-tuned BERT | Very high (94–96%) | Slower | Moderate | High-accuracy production, domain BERTs |
| LLM zero/few-shot | High (~91%) | Slow / API cost | None | Low-data, finance, ABSA prototypes |

**Recommendation:** baseline with **VADER** → prototype with an **LLM** → distil into a fine-tuned **RoBERTa/BERT** for production → validate per language → monitor drift (Evidently AI / WhyLogs).

Her habit: **run a quick comparison on your own data before choosing** — if an 85% ML model is good enough and costs far less than an 88% transformer, take the ML model.

---

## 11. Demos shown in class

All run on her **local laptop, no GPU**, on a small subset; she will share the notebooks and an HTML one-page summary on the e-learn portal (useful for assignments, not required for the exam).

1. **VADER (rule-based)** — Python `vaderSentiment` / NLTK's VADER: you just download the VADER lexicon, no rules to write. Returns `neg`, `neu`, `pos`, `compound`. "This is a good movie" → positive compound ≈ 0.4. Changing a word to CAPS or adding quotes changed the score. Then a test page of tricky cases: negation ✓, intensifiers ✓, sarcasm ✗ (+0.38), mixed/aspect sentence → neutral ✗. Also aggregated scores over whole reviews of a dataset.
2. **Naive Bayes on tweets (classic ML)** — scikit-learn. A Twitter dataset with **three labels** (negative / neutral / positive as 0/1/2). Steps: clean text (remove URLs, HTML, punctuation, stop words) → `CountVectorizer` / TF-IDF features → **80/20 train–test split** → `MultinomialNB` → **cross-validation** (try on several splits, for a more reliable accuracy) → scores. A new tweet goes through exactly the same cleaning and vectorizer before classification.
3. **Four-way comparison on IMDB** — dataset: Stanford NLP **IMDB** movie reviews on Hugging Face, **25,000** reviews, **balanced two classes** (so no class-imbalance problem), binary classifier.

| Method | Type | Result she showed |
|---|---|---|
| VADER, TextBlob | Lexicon / rule-based, no training | Lowest accuracy (~69.3%); VADER more accurate than TextBlob but slower; lowest cost |
| Logistic Regression, Multinomial NB, Linear SVM on TF-IDF | Classical ML | ~85%; all three roughly equal, Linear SVM best F1 but slowest of the three |
| **Pre-trained DistilBERT** (already sentiment-tuned, *no* fine-tuning on IMDB) | Transformer | Accuracy **88.10%**, F1 **87.59%**, ~17.6 s |
| DistilBERT **fine-tuned on IMDB** | Transformer | Surprisingly **not better** than the pre-trained one here — fine-tuning doesn't always help |

Her conclusions: the ML models were almost as good as the transformers at a fraction of the cost/time, so they might be "sufficient"; always weigh **accuracy vs time vs resources (cost)** before choosing. (She also showed an earlier comparison table with run times such as 27.1 s vs 96.1 s to make the same point.) **DistilBERT** = a smaller, faster distilled version of BERT; it runs on a 16 GB-RAM laptop CPU, just slower than on a GPU.

---

## Class Q&A

**Q:** "This is not a bad movie" — "bad" is negative but the sentence isn't. How does a rule-based system handle it?
**A:** Plain token lookup (score "not" and "bad" separately and add) can miss the meaning. VADER has **negation rules**, so it does flip simple cases like "not good". But it is word-and-rule based, so deeper meaning is lost. For many business uses you only need the overall class across millions of reviews, so the compound score is good enough — that's why rules are popular in hybrids.

**Q:** Can VADER detect sarcasm?
**A:** No. "Great, another system outage" came out positive (+0.38). It also can't split a mixed sentence by aspect.

**Q:** When building the ML training set, do we store whole sentences or tokens?
**A:** Whole reviews with their label (labelling word by word is impractical). The TF-IDF vectorizer extracts word features from each review and the model learns a weight per word.

**Q:** In the iPhone review, the same text could be a product review (posted in an Apple forum) or a comment on the generation gap (posted in a social forum). Isn't the posting context important?
**A:** Yes — context and the **purpose** of the system always matter. A product company runs ABSA to learn which product aspects customers like or dislike so it can improve the product; a social application would look at it differently.

**Q:** What is fine-tuning, and how is it different from retraining?
**A:** Retraining updates all weights of the whole model (like training from scratch). Fine-tuning starts from a pre-trained model and adapts it to domain data (e.g. finance docs → FinBERT). It isn't only "the last layer" — PEFT methods like LoRA/QLoRA train small extra low-rank matrices instead.

**Q:** If I analyse reviews offline after collecting them, why should latency matter?
**A:** Inference latency is critical for live analysis. Offline/training time matters less, but you still need results fast enough on huge data to take decisions in time.

**Q:** Can BERT run on a laptop? Is 16 GB RAM enough?
**A:** Yes for DistilBERT — she ran the demo locally without Colab/GPU. It depends on model size; on CPU it will be slower.

**Q:** Up to which topic is the mid-sem?
**A:** Up to Sentiment Analysis (this class). Next Saturday's session is the recap with evaluation problems.

---

## Self-check questions
1. Write the opinion quintuple for "My dad thinks the laptop's keyboard is awful (review from March 2026)."
2. Why does "not bad" break a naive lexicon method? How does VADER cope?
3. Explain Turney's PMI method in two sentences.
4. Recompute precision, recall and F1 if FP rises from 30 to 130 in the matrix above.
5. Give two reasons sarcasm detection is hard and two practical fixes.
6. A startup has zero labelled data and needs a sentiment demo next week, then must handle 5M tweets/day. Which approach for each phase, and why?
7. What does the "positive biopsy" example illustrate?
8. A support team gets 100k tickets a day, most of them short lines like "delivered on time, product good". Design a **hybrid** system and say which tickets go to VADER and which to a transformer.
9. Why do the **holder** and the **time** of an opinion matter in the quintuple? Give one example of each.
10. In her IMDB demo, the fine-tuned DistilBERT did not beat the pre-trained one, and ML models reached ~85%. What would you choose for production, and what three factors decide it?
11. You need a sentiment lexicon for legal documents but none exists. Describe two ways to induce one from seed words.
