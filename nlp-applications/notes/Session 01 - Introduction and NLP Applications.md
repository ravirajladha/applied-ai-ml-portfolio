# Session 1 — Introduction: What NLP Applications Are

**Slides:** `materials/lecture-slides/Slides from Taxila/NLP Applications Session 1 Introduction -Dr. Chetana Gavankar.pdf`
**Transcript:** `transcript/Class 1 (24-Oct) - Introduction - Prof. Chetana Gavankar.docx`
**Textbook:** Jurafsky & Martin, *Speech and Language Processing* (3rd ed.), Ch. 1

> **One-line idea:** this course is a tour of *real products* built with NLP (spell checkers, chatbots, search, translation, sentiment), and for each one we ask three questions: how was it done the old way, how is it done now with LLMs, and how do we measure if it works?

The professor called this first class **"the trailer of the movie"**: nothing hard is taught yet. It covers what's coming, the logistics, and a quick tour of each application. The objective of the whole course, in her words: take the algorithms and architectures you already learned (transformers, LLMs, RAG, agentic AI, even deep RL) and see **how to apply them to real-world NLP applications**, using real tools and libraries (open source and commercial) and building complete pipelines.

---

## What the professor stressed / exam hints

- **For exams, her slides + Jurafsky & Martin are enough** for both mid-sem and end-sem. Extra papers and references she gives each session are for general study.
- **Mid-sem is closed book (30%)**, end-sem is **open book (35%)**.
- **The evaluation-measures part of the slides (Section 3 below) was skipped in this class** and taken up in the next one. It is the numerical part of the session (precision, recall, F1, F0.5, macro vs weighted F1), so practise those calculations.
- **"Hybrid approach" is the theme of the course.** Even Google and Microsoft don't jump straight to agentic AI. Agentic AI costs a lot, so you **start simple (rules, statistics) and move to advanced methods only where needed.** That's why the course still teaches statistical methods. Expect "which approach suits which part of this application, and why?"
- **Cost and latency are the two key factors** in every design choice. Something that works in a **POC** (proof of concept, a small demo) can fail in production with latency, scale and cost problems.
- **Human in the loop (HITL)** = a person checks or takes over from the AI. She stressed it everywhere, and said it is a **must for machine translation**, because MT quality has not yet reached human level.
- **Guardrails** (rules that stop a model from doing harmful things), privacy, data leakage and ethics are core parts of a production NLP system, not extras.
- **Match the pipeline to the problem:** a simple FAQ bot does not need a knowledge graph + agent. A complicated multi-source question might.
- Ranking of difficulty she gave: **spam detection easiest → … → machine translation hardest** (see 1.1).

---

## 1. Course map (what's coming)

| # | Application | Everyday example | Session |
|---|---|---|---|
| 1 | Spell check & grammar check | Grammarly, the red squiggle in Word | 2 |
| 2 | RAG (Retrieval-Augmented Generation) and Knowledge Graphs | "Chat with your company PDFs" | 3 |
| 3 | Question Answering | Google's answer box, HR bots | 4 |
| 4 | Conversational AI | Siri, Alexa, bank chatbots | 5 |
| 5 | Sentiment Analysis | Amazon "customers say..." review summary | 6 |
| 6 | Machine Translation | Google Translate | later |
| 7 | Information Extraction | Pulling names/dates out of contracts | later |

Plus two cross-cutting themes: **privacy & ethics**, and **scalable / efficient NLP systems** (making it cheap and fast in production). The scalability topic, agentic RAG and agentic AI for applications are **new this semester**, so use the updated course handout on the eLearn portal.

How the topics were picked (as she explained): the program committee asks people in industry (Google, Microsoft, startups) and academics (IITs, on-campus faculty) what's trending, then keeps the overlap that fits into 16 sessions.
- **Machine translation** was suggested by many companies. It matters a lot in India: AI4Bharat (IIT Madras), Sarvam (building Indian-language models), BharatGen. She hopes to arrange an expert talk.
- **Information extraction** (named entities, relations, events) was suggested by a former student working at Google.
- Spell/grammar check gets about **one session** (easier, mostly solved). The others get **2–3 sessions each**. MT gets three.
- **Out of scope:** speech recognition (Whisper already handles it; there's a separate course), text summarization (done in the NLP course), multimodal (image/audio/video), byte-pair encoding (covered in other courses). She designed the course to have almost no overlap with other courses.
- **Prerequisites assumed, not re-taught:** attention, self/cross-attention, transformers, contextual word embeddings. If you skipped the NLP course, revise these from its slides.

The phrase the professor repeats: **"hybrid approaches"**. Real systems mix *rules* (hand-written if/else), *statistics* (counting words in big text collections), *deep learning / LLMs*, and *agentic AI* (an LLM that can call tools). Expect exam questions of the form "compare rule-based vs statistical vs LLM approach for X".

### 1.1 The difficulty ladder (from the class)
Language is everywhere, so NLP applications are everywhere, and real products often combine several (e.g. sentiment + translation). From easiest to hardest:

| Application | Why it sits here |
|---|---|
| **Spam detection** | Easiest. Classic ML like **Naive Bayes** (a simple word-counting probability classifier) gets close to 100% accuracy at almost no cost. No agentic AI needed. |
| **Language detection** | A classification problem. Needed before translation when you don't know the input language (paste unknown text into Google Translate and it guesses), and for **code-switching**: mixing languages in one sentence (English + Hindi, English + Malayalam), so each word's language must be detected. |
| **Intelligent document processing** | Pulling out named entities, removing stop words, finding key words. Named entities are usually proper nouns, so **part-of-speech (POS) tagging** (labelling each word noun/verb/…) helps. Feeds conversational AI and other advanced apps. |
| **Sentiment analysis** | Positive/negative for movie, book and product reviews. Even stock prices move with people's fear or happiness. |
| **Speech recognition** | Signal processing. Out of scope here. Fifteen years ago (tools like GIZA, Moses) you needed a quiet room. Today LLM-based tools work even in noise. |
| **Question answering, conversational AI** | Very popular, harder. Conversational AI is only touched here (separate course). |
| **Summarization** | **Extractive** = copy the most important sentences from the original. **Abstractive** = rewrite in new words, like a human would. Abstractive is harder. Industry often uses extractive because it's more accurate, easier, and good enough. |
| **Machine translation** | Hardest. Every ambiguity of one language, plus different grammar and different words for the same idea in the other. |

### 1.2 Technologies behind the applications (bird's-eye view)
- **Attention / transformers**: assumed knowledge.
- **Sparse retrieval** = matching on exact words, e.g. **TF-IDF** (scores words that are frequent in this document but rare overall) and **BM25** (an improved TF-IDF). **Dense retrieval** = matching on meaning using vector embeddings.
- **RAG variants**: naive RAG, graph RAG, agentic RAG, with hands-on work on vector stores like **Qdrant**.
- **NER and IE** with spaCy / Hugging Face. **Relation extraction** used to rely on **dependency parsers** (tools that find which word grammatically depends on which). LLMs can now do it too. Extracted relations go into **knowledge graphs**, which in turn help RAG: "a win-win".
- Spell/grammar check, MT, and evaluation of all of the above.

### Evaluation plan
| Component | Weight |
|---|---|
| Quiz 1 (before mid-sem) + Quiz 2 (after mid-sem) | 10% |
| Assignment 1 + 2 (10% each programming + 5% situated learning) | 25% |
| Mid-sem exam (closed book) | 30% |
| End-sem exam (open book) | 35% |

- Quizzes can be done on mobile and have a wide window. **No extensions**, so put the dates in your calendar once they're announced.
- Assignments are **group work, 4 per group**, building an **end-to-end application**. **Situated learning** = part of the assignment tied to your own workplace and domain. Every member must contribute, and each person's contribution must be written down on submission.
- Quiz/assignment questions are a mix of easy, medium (most of them) and 1–2 hard ones. Grading is **percentile-based**, so focus on learning rather than absolute marks.
- Virtual labs have tools pre-installed for the assignments. Code and slides go up on eLearn session by session.

### Books
- **T1** Jurafsky & Martin — *Speech and Language Processing* (main textbook; free online draft at web.stanford.edu/~jurafsky/slp3)
- **R1** Manning & Schütze — *Foundations of Statistical NLP*
- **R2** Koehn — *Neural Machine Translation*
- **R3** Fensel et al. — *Knowledge Graphs* (Springer 2019)
- **R4** NLTK book (nltk.org/book)

---

## 2. Quick tour of each application (with the case studies from the slides)

### 2.1 Spell & grammar checking
- **Why it matters for everything else:** it's the first step of almost every application. If the prompt you type into a chatbot is clean, the result is better. It's in Word, phone messages, email and search.
- Easy errors: non-words like *recieve*. Hard errors: real words used wrongly — *your/you're*, *affect/effect*, *aid/aide* (aid = help, a verb or noun; aide = a person who assists).
- **The aid/aide trap (class example):** if a model was only trained on text with "aid", it may "correct" a correctly written "aide" into "aid". So the system must read the **context** (is it about a person or about help?) and may need **fine-tuning** (extra training on your own data) to know rarer words. Contextual embeddings help but are "not foolproof".
- **Case study — AI writing assistant (Grammarly-style):** old tools missed context errors. Solution = hybrid: rules + statistics (probabilities learned from past data in your domain) + transformers / agentic AI. It also goes "beyond grammar": tone (formal / friendly), clarity, plagiarism, full-sentence rewrites, and keeps learning from user accept/reject clicks.
- **Tone** matters: a bank chatbot or a legal document needs formal language, a casual chat app can be friendly. Systems should improve over time from user interaction. She said that's where **reinforcement learning** and agentic AI come in.

### 2.2 Question Answering (QA) & chatbots
- **Why:** support desks get huge, repetitive volumes (her example: a laptop maker may get ~10,000 complaints a day and must answer 24×7 with little waiting). People get irritated by slow responses, such as cancelling an order or booking a ticket.
- **Case study — support QA bot:** trained on the top 100 most frequent customer questions; acts as first point of contact; **hand-off** to a human for complex/sensitive issues *along with the full chat history* (so the customer doesn't repeat themselves). She called it a "seamless handoff protocol": if the AI fails, a live agent must take over smoothly.
- **Case study — HDFC Bank's EVA chatbot:**
  - Problem: too many repetitive queries, slow replies, high cost.
  - Her point: when questions are repetitive, a plain **FAQ assistant alone can answer 50–60% of queries**, cheaply. "Why go for an agentic AI system" for that?
  - NLP pieces used:
    - **Intent recognition** = figure out *what the user wants* ("check balance", "card blocked"). Think of it as sorting mail into labelled trays.
    - **NER (Named Entity Recognition)** = find the *important nouns*: dates, amounts, account types.
    - **Context management** = remember earlier turns in a multi-turn chat.
    - **Multilingual** = English + Hindi. Multilingual support matters a lot in India: farming, schools, colleges.
  - Results: 2.7M queries in 6 months, 85% solved without a human, <0.4s reply time ("nobody has patience these days", so latency is critical), 24×7, lower cost per query, happier customers.
  - Challenges: domain-specific data (solve with **RAG** or **fine-tuning** on the bank's data), security and transparency (one customer's data must never leak to another), escalating to a human without losing the chat context.
- **Kinds of AI assistants** (a maturity ladder, simplest first, as she explained it):
  1. **Notification assistant** — reminders ("pay your electricity bill"). Simple.
  2. **FAQ assistant** — fixed questions, like EVA for credit-card upgrades, forex cards, policies. Rules or statistics can do these two "with 100% accuracy". No memory needed.
  3. **Contextual assistant** — **this is where memory starts.** It needs to track the conversation, know the specific customer and maybe call tools. Complexity jumps here, and you may need LLMs or agentic AI.
  4. **Personalized assistant** — also tracks *your* history and likes, like a personal secretary.
  5. **Autonomous organisation of assistants** — multi-agent systems (one agent each for sales, HR, finance, with sub-agents). Example: ask the HR agent "do we have developers who know Qdrant and RAG?", and it answers or suggests hiring. She mentioned **Paperclip**, a platform for building agents for whole pipelines. Even here, HITL is essential.

### 2.3 RAG (Retrieval-Augmented Generation)
- **Analogy:** an open-book exam. The LLM doesn't answer from memory; we first *fetch the relevant pages* and hand them over, then it writes the answer.
- **Why (class recap):** an LLM on its own makes up answers (**hallucination**) and doesn't know your company's private data. RAG **grounds** it (ties the answer to real documents) and keeps it **up to date**. Supplying this context is called **context engineering**. In agentic AI the industry calls it part of the **harness** (the setup around the model).
- Pipeline: ingest documents (PDFs, databases) → pre-process → turn them into vectors (**embeddings**, lists of numbers that capture meaning) → store in a **vector database** → embed the user's question the same way → similarity search, take the top chunks (e.g. top 10) → add them to the prompt → LLM answers.
- **Choosing a vector store** is like choosing SQL vs NoSQL vs Oracle: Qdrant, Milvus, Pinecone, depending on cloud vs your own GPUs.
- Why: fewer hallucinations (made-up facts), up-to-date info, can cite sources, keeps enterprise knowledge inside the enterprise.
- **Agentic AI orchestration:** an agent decides *when* to retrieve and *when* to just answer.

### 2.4 Knowledge Graphs + Agents — "Ask Me" enterprise case study
- **Knowledge Graph (KG)** = a database of *things* (nodes) and *how they're related* (edges), often stored as **triples** (subject, relation, object). Like a family tree, but for anything. WordNet is a well-known language example.
- Problem: in a large tech company, info about projects, people, docs was scattered over wiki, Jira, HR DB, shared drives. Searching such mixed (heterogeneous) data with one system is hard. Example questions:
  - "Who worked on the auth module for Project X and what docs did they write?" (KG needs project → module → team members → documents)
  - "Which *active* projects for client C use technology T?" (check delivered vs ongoing, then client, then tech stack)
  - "Find design docs for A's UI redesign" (find A's team → their documents → version control)
- Because a **graph RAG** stores these relations, such chained questions become answerable. Plain chunk search would struggle.
- Built an **Enterprise Knowledge Graph (EKG)**:
  - Entities: Employee, Project, Team, Document, Skill, Client, CodeModule
  - Relations: `WORKS_ON`, `MEMBER_OF`, `AUTHORED`, `RELATED_TO`, `HAS_SKILL`, `SERVES_CLIENT`, `IMPLEMENTS`
  - Filled using NER + Relation Extraction (+ event extraction) on text; structured sources (HR DB, Jira) mapped directly.
- Agent "Ask Me" = LLM + two tools: `query_EKG` (turns English into a graph query, e.g. **Cypher** for Neo4j) and `document_search`.
- Example run: "Who led backend for Project X and what did they write recently?" → plan: (1) find the lead via EKG, (2) find documents AUTHORED by that person, (3) write the answer. This is **multi-hop** reasoning: answer one sub-question, use it to ask the next.
- Her caution: this heavy setup (planning, tools, LLM) suits complex questions. For a simple FAQ, don't build it.

### 2.5 Machine Translation (MT)
- Example tool: IIT Kanpur's AnglaHindi (English→Hindi).
- **Google Translate demo (class):** she typed "NLP Applications is interesting with lot of applications", translated it to Portuguese, then back to English, several times. **Each round trip gave a slightly different sentence** from the original. Lesson: translation is not perfectly reversible. Tools have options (and APIs) to keep certain text unchanged. Many companies use the Google Translate API for its quality. Translators also **auto-detect** the input language.
- **Code mixing / keep-as-is words:** in "M.Tech AIML WILP…", you don't want those words translated.
- **Transliteration** = writing one language in another's alphabet, e.g. typing Hindi in English letters ("aap kaise ho") instead of Devanagari. It exists because **keyboards are designed for English**. On-screen Indian-language keyboards are clumsy.
- Challenges:
  - **Accents / diacritics** (marks like é, ñ, ü in French, Spanish, German) are not decoration. They change meaning.
  - **Capitalization:** "Turkey" (country) vs "turkey" (bird). In ALL CAPS you can't tell, and a wrong translation could cause a diplomatic problem.
  - **Word sense disambiguation** (same word, different meaning — "bank" of a river vs money bank; "sentence" in law vs in grammar), idioms, **polysemy** (one word, many related meanings).
  - **Text-to-speech:** English isn't phonetic ("BUT" vs "PUT" are spelled alike but sound different, her Amitabh Bachchan example). Most Indian languages are written the way they're spoken, so TTS/STT is comparatively easier for them.
  - Translating into many languages at once multiplies the problem.
- Many countries build models for their own languages (India: AI4Bharat, Sarvam, BharatGen; also China, France, Spain).
- **Case study — global company:** custom MT engines trained on its own terminology, one central platform, and **MT + post-editing** (humans fix the machine draft instead of translating from scratch) for important content. This is HITL, which she called a must for MT.

### 2.6 Information Extraction (IE)
- **IE = filling database slots from free text.** From a news article, extract a table of (NAME, TITLE, ORGANIZATION) → (Bill Gates, CEO, Microsoft), (Bill Veghte, VP, Microsoft), (Richard Stallman, founder, Free Software Foundation).
- IE is an **umbrella** covering: **NER** (Bill Gates = PERSON, Microsoft = ORG), **relation extraction** (CEO is the relation linking them), and **event extraction** (things tied to time, e.g. "class runs 3:40–5:40").
- Difficulty ladder of things to find:
  - **Closed set** — e.g. US states, countries, months (a fixed list; just look up with a dictionary or simple rules)
  - **Regular set** — e.g. phone numbers, emails (a regex works)
  - **Complex pattern** — e.g. postal addresses (how many lines make up the address?)
  - **Ambiguous** — e.g. person names ("Hope" is a city *and* a person's name) — needs context
- **NER** is the core IE task: tag spans as PERSON / ORG / LOCATION / DATE / MONEY …
- Challenges discussed in class:
  - **Span:** in "Ratan Tata Foundation", "Ratan Tata" alone is a PERSON, but the right entity is the whole span, an ORGANIZATION.
  - **Rules break:** "first letter capital = name" can't tell a person from an organization. Models need **labelled data** to learn.
  - **Abbreviations** (airline short forms in the slide example). An LLM may guess the most popular full form.
  - **Same name, many places:** a city name can exist in several countries (e.g. London).
  - **Numbers** and nested names (e.g. "Microsoft Windows" — product inside a company name).
  - **Domain-specific entity types** (drug, disease, stock names): fine-tune with **LoRA / PEFT** (cheap fine-tuning that trains only a small add-on) or fetch them at runtime with RAG.
  - The course covers **text only**. She said about 80% of data ends up as text (even audio gets transcribed).
- Uses: classified ads (ad placement at Google), restaurant reviews (what to improve: ambience, ventilation), bibliographic citations, medical appointment emails, legal opinions, clinical studies.

### 2.7 Sentiment analysis
- Predict star rating / positive-negative from a review. "Humans are emotional": it's used in market analysis, politics, stock trading, Twitter analysis, movie/product/restaurant reviews.
- Simplest level: **classification** (binary or multi-class: positive / negative / neutral) with traditional methods and labelled data. Hard parts: sarcasm, negation.
- **Aspect-based sentiment analysis (ABSA)** = sentiment per feature. Her phone example: a high rating for battery life but a poor one for camera quality. She mentioned a well-known ABSA paper that started this idea.
- **Case study — hotel chain:** all reviews in one dashboard; **aspect-based sentiment** (not just "positive" but "room: +, breakfast: −"); real-time filters by property/region/date/topic. Her extension: a location-based dashboard helps decide where to open a shop or restaurant (what's missing, what people want there).

### 2.8 Other application areas listed (and tools she showed)
Text-to-speech & speech recognition, natural-language interfaces to databases, document image analysis, summarization (`sumy`), fake news & cyberbullying detection, social media monitoring (hate speech), plagiarism detection, QA (`haystack`), Amazon Textract (OCR + forms).

| Tool (shown in class) | What it does | Her note |
|---|---|---|
| **Whisper** | Speech recognition | An M.Tech dissertation used it for ambulance triage: panicked callers in noisy places, still transcribed well enough to book an ambulance. |
| **Chat2DB** | Natural language → SQL query → answer back in plain English | You don't have to write complicated SQL. Lots of open-source and commercial tools do this. |
| **QuillBot** | Paraphrase, grammar, plagiarism check, translation, summarization, citations | Free up to a limit, then paid. |
| **Amazon Textract** | OCR (reading text from images/scans, including tables) | For large-scale commercial use. PyPDF is an open-source option. |
| **Google Translate / API** | Translation with auto-detect, file upload | See the round-trip demo in 2.5. |
| **Grammarly**, Gmail/Word plugins | Spell & grammar check | Free open-source checkers exist but don't support every language. For Indian languages see **AI4Bharat** tools. |
| **Hugging Face Spaces** | Ready demos, models, datasets (e.g. search "sentiment analysis") | |

- **Plagiarism:** she said it's a growing problem for everyone. You can copy code without knowing it, so be careful.
- **Trend:** industry is moving from large language models to **small language models (SLMs)**, edge models, fine-tuned models and RAG, to get a better **ROI** (return on investment), fewer GPUs and a smaller carbon footprint.

### 2.9 Domains (the "horizontals")
The applications above are the "verticals" (technical areas). Across domains ("horizontals"):
- **Healthcare / insurance:** electronic health record analysis. Insurance paperwork after a hospital discharge can take 8+ hours, and AI cuts that time and improves accuracy.
- **Finance:** fraud detection, compliance monitoring, sentiment for stock trading.
- **E-commerce:** recommendations (Amazon, Netflix).
- **Telecom / IT services:** call routing, complaint-ticket resolution.
- **Manufacturing:** smart manufacturing, fault detection.
- **Legal:** summarising complex contracts and NDAs most people don't have time to read.

### Market view (slide table, in short)
RAG apps are the fastest-growing (~40–50%+ over 5 yrs; roles: RAG/GenAI engineer), then sentiment & IE (~25–35%), MT (~20–30%), grammar check (~15–25%). Skills that keep showing up: vector DBs, embeddings, LangChain, BERT fine-tuning, NER, evaluation. In class she added: job titles (NLP engineer, data scientist, ML engineer, IE engineer, research scientist, MT engineer) across finance, healthcare, legal, e-commerce, defence and government. Wanted skills include RAG, LLMs, fine-tuning, LangChain, real-time stream processing, multilingual model evaluation, **RLHF** (reinforcement learning from human feedback) and prompt engineering.

---

## 3. Evaluation — the most exam-worthy part of this session

> In class this section was **skipped for lack of time and taken up in the next class**. It's still part of the Session 1 slides, so learn it from here.

First, four words you'll see in every session:
- **TP (True Positive)** — system said "yes" and it was right.
- **FP (False Positive)** — system said "yes" but was wrong (a false alarm).
- **FN (False Negative)** — system said "no" but should have said "yes" (a miss).
- **Precision = TP / (TP+FP)** — "of what I flagged, how much was right?"
- **Recall = TP / (TP+FN)** — "of everything I should have found, how much did I find?"
- **F1** = harmonic mean of the two = 2PR/(P+R).

### 3.1 Machine translation evaluation
- **BLEU / chrF** — count word / character overlap with a human reference. Cheap baseline.
- **COMET / XCOMET** — a trained neural model scores quality; XCOMET also marks error spans.
- **Human review** — meaning, terminology, critical errors, post-editing time.
- Trap example: reference "Le paiement est dû dans **15** jours", output "… dans **30** jours". Almost every word overlaps → high BLEU, but the meaning is dangerously wrong. **Lesson: overlap metrics can hide critical errors.**

### 3.2 Spelling / grammar (GEC) evaluation — F0.5
- GEC prefers **precision** (a wrong "correction" annoys users more than a missed one), so it uses **F0.5**, which weighs precision more:

  F0.5 = 1.25·P·R / (0.25·P + R)

- Worked example: 10 proposed edits, 8 correct, 12 edits in the reference.
  - TP=8, FP=2, FN=4 → P = 8/10 = 0.80, R = 8/12 = 0.667
  - F0.5 = 1.25×0.8×0.667 / (0.25×0.8 + 0.667) = 0.667/0.867 = **0.769**
- **ERRANT** tool reports scores per error type (spelling, verb tense, preposition…).
- For LLM writing assistants also check **meaning preservation** and **unnecessary rewrites**.

### 3.3 IE evaluation
- **Strict entity F1**: both the span *and* the type must match exactly. Gold "New York"=LOC, predicted "York"=LOC → counts as **1 FP + 1 FN** (not a half-credit). This is the "span" problem from 2.6 (Ratan Tata vs Ratan Tata Foundation) showing up in the score.
- Example: TP=72, FP=18, FN=28 → P = 72/90 = 0.80, R = 72/100 = 0.72, F1 = 2·0.8·0.72/1.52 = **0.758**.
- For LLM-based extraction: check field values, schema validity (is the JSON shape right?), and evidence in the source.

### 3.4 Sentiment evaluation — why accuracy lies
- 100 reviews: 90 positive, 10 negative. A lazy model says "positive" for all.
  - Positive class: TP=90, FP=10, FN=0 → F1 = 180/190 = 0.947
  - Negative class: TP=0 → F1 = 0
  - **Macro F1** (plain average of class F1s) = (0.947+0)/2 = **0.474** → exposes the failure.
  - **Weighted F1** (average weighted by class size) = 0.9×0.947 = **0.853** → hides it.
  - Accuracy = 90% → also hides it.
- **Lesson:** on imbalanced data use macro-F1, per-class recall, and a confusion matrix.
- Aspect example: "Fast delivery, but the item arrived broken." → delivery: +, condition: −. Score aspect–sentiment pairs.

---

## 4. Security, ethics, scale (one-liners)
- **Security/privacy:** prompt injection (user text that hijacks the model's instructions), data leakage, misuse, **guardrails**. Do **ethical hacking / adversarial testing** so nobody can tamper with the system.
- **Ethics:** bias mitigation, fairness testing, regulatory compliance.
- **Scale:** smaller/efficient models, **distillation** (train a small model to copy a big one), **quantization** (store weights in fewer bits), good serving infra. Her framing: computer science has always cared about time, memory and latency, and all of it comes down to **cost**. That's why people move to small and edge models. It's like **client–server**: do some work on the client instead of everything on the server.
- **Monitoring:** keep logging and evaluating after deployment (tools like Ragas for RAG).

## 5. When to use an LLM vs classic NLP (deployment checklist)
| Use conventional NLP when… | Use an LLM when… |
|---|---|
| Task and labels are well defined | Context or open-ended generation matters |
| Rules or a small model already meet quality, cost and latency | Measured gains over the baseline justify extra cost and risk |

Before release, **all four gates must pass**: (1) Quality on representative test data, (2) Safety — privacy, access, adversarial checks, (3) Operations — latency, cost, load, (4) Control — human fallback, monitoring, rollback. Any failure → fix and retest.

Her commentary on the gates:
- **Quality:** what works in a POC may cause chaos in production. Test before real customers see it.
- **Operations:** a cost overrun can get the project (and you) thrown out. There must be an ROI.
- **Control:** always keep a **plan B / fallback and rollback**. She cited news stories of agents deleting databases or introducing bugs. Give a system full autonomy and you lose control. That's true for rule-based, ML and agentic systems alike.

## 6. Tools/communities named
Hugging Face LLM course & Agents course, ACL Anthology (papers), spaCy (NER pipelines), Sentence-Transformers (embeddings & reranking), Ragas (RAG evaluation). Ollama (running LLMs locally) is to be shown in later classes.

### 6.1 Code demo shown at the end of class
A short notebook (to be shared on eLearn) using free, lightweight libraries that need no GPU:
- **POS tagging** — skipped (done in the NLP course).
- **NER with spaCy** (`en_core_web_sm`, the small English model), using its built-in NER with no training. On a sentence about Elon Musk and Tesla it tagged **Elon Musk → PERSON, Tesla → ORG, United States → GPE** (geo-political entity: a country/city/state). It runs almost instantly. **NLTK** is an alternative and supports more Indian languages than spaCy.
- **Sentiment with VADER** (Valence Aware Dictionary and sEntiment Reasoner) — a **rule-based** scorer built on a word list (lexicon) of sentiment scores. It also understands **emoticons/emojis**, is open source, and you can **edit its dictionary for your domain's vocabulary**. Still used today for support-ticket sentiment ("is the user happy?"). One company paired it with other models and got a good ROI.
- **Text generation** with a Hugging Face `transformers` model (GPT-2).

Why she shows these: spaCy and NLTK are open source, cheap and fast, so industry uses them for pre-processing steps that don't need an advanced model. That ties back to efficiency and scale.

---

## Class Q&A

**Q: Why do we need language detection? Can't we just know in advance it's English→French?**
A: Often you don't know the input language (people paste unknown text into a translator). And in **code-switching** one sentence mixes languages (English + Hindi), so each word's language must be detected before translation or other processing.

**Q: What's the difference between extractive and abstractive summarization?**
A: Extractive copies sentences from the original text, so every summary sentence appears in the input. Abstractive rewrites it in a more human way (synonyms, shortening, adding words). Abstractive is harder. Industry often prefers extractive because it's accurate, easy and good enough, though generative models now make abstractive practical.

**Q: What is RAG and why use it?**
A: LLMs hallucinate and don't know enterprise data. RAG retrieves relevant chunks of your own documents from a vector store and adds them to the prompt as context. The answer is grounded, up to date, and the knowledge stays inside the company.

**Q: What is a knowledge graph?**
A: Information stored as nodes (things) and edges (relations), i.e. triples. Relation extraction fills it. It lets you answer questions that need several linked facts.

**Q: What are the challenges in information extraction?**
A: Ambiguity, deciding the span (Ratan Tata vs Ratan Tata Foundation), capital-letter rules that can't separate person from org, abbreviations, same city names in different countries, numbers, nested entities (Microsoft Windows), and domain-specific entity types that need labelled data, fine-tuning or RAG.

**Q: In a RAG pipeline we split documents into chunks. Won't chunking break the relations or sentiment that span across chunks?**
A: Yes, it can. That's why there are **chunking strategies** beyond fixed-size (e.g. 300–400 tokens): **overlapping** chunks, **semantic** chunks (split by meaning), relation-aware chunks, **hierarchical** chunks. Pick one to suit the application. In **graph RAG** you can avoid chunking: store the named entities and the relations between them directly. "Vectorless RAG" is also emerging. More detail in the RAG sessions.

---

## Self-check questions
1. Why does BLEU fail on the "15 days vs 30 days" example?
2. Compute F0.5 when P = 0.9, R = 0.5. Is it closer to P or R? Why does GEC want that?
3. A model gets 95% accuracy on data that is 95% positive. What two metrics would you report instead?
4. In the "Ask Me" case study, name the two tools and why the question needed two hops.
5. Give one example each of a closed-set, regular-set and ambiguous entity for IE.
6. Order these by difficulty and give one reason for the easiest and the hardest: sentiment analysis, machine translation, spam detection, language detection.
7. In the assistant ladder (notification → FAQ → contextual → personalized → autonomous), at which level does the system first need **memory**, and why can the first two be built with rules?
8. Why might a spell checker wrongly change "aide" to "aid", and what two things fix it?
9. What is transliteration, and why is it so common for Indian languages?
