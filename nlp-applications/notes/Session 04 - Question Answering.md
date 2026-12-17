# Session 4 — Question Answering (QA) Systems

**Slides:** `materials/lecture-slides/Slides from Taxila/NLP Applications Session 4- Question Answering Dr. Chetana Gavankar.pdf`
**Transcripts:**
- `transcript/Class 4 (21-Nov) - RAG part 2 and Question Answering - Prof. Chetana Gavankar.docx` (second half: QA vs conversational AI, factoid / IR-based QA; the first half is RAG, see the RAG note)
- `transcript/Class 5 (28-Nov) - Agentic RAG demos and QA Evaluation - Prof. Chetana Gavankar.docx` (QA approaches with live code, then the evaluation measures with worked examples)

**Textbook:** Jurafsky & Martin (3rd ed.), **Chapter 25** (QA / IR)
**Papers:** Lewis et al. 2020 (RAG), Gao et al. 2024 (RAG survey), Yao et al. 2022 (ReAct), RAGAS docs

> **One-line idea:** QA = "give me the answer, not ten blue links." It evolved from keyword search → knowledge bases → IBM Watson → BERT highlighting answers → LLMs writing answers → **RAG** (LLM + search, today's default) → **agents** (LLM + tools). The second half of the session is a metric-by-metric worked-example bank — very likely exam material.

---

## What the professor stressed / exam hints

- **Mid-sem is closed book, so expect numericals on evaluation measures.** She said this at the end of Class 4 and again in Class 5 ("these are important; you can expect some mathematical problems"). Practise P@k, R@k, MRR, AP/MAP, nDCG, EM and token F1 by hand (section 4).
- Know **which step each RAGAS metric checks**: context precision and context recall check the **retrieval** step (the chunks); faithfulness and answer relevancy check the **generation** step (the final answer). She asked the class this directly.
- Know **when to use plain QA vs conversational AI** (section 1). The main difference is **single-turn vs multi-turn** (memory), not "fixed answers vs LLM".
- **Don't over-engineer.** For simple, repetitive, factoid questions use rules, IR-based QA or naive RAG. Her advice for picking a RAG type: start with **naive RAG**; if you need relations between many entities, go to **Graph RAG**; only if nothing else works, go to **agentic RAG** (most expensive and slowest).
- **Fundamentals matter** because modern systems borrow from them: Watson's "IR + knowledge graph, then rerank" is today's "naive RAG + Graph RAG, then rerank"; SQuAD's "comprehension passage" is today's RAG "context".
- **Data quality decides results.** If Graph RAG or agentic RAG gives poor accuracy, the cause is often dirty input data or a weak embedding model, not the architecture.
- **Recall@k is hard to compute** in practice (you must know *every* relevant chunk), so research papers mostly report P@k, MAP and nDCG.
- **MRR and nDCG lie between 0 and 1; the ideal is 1.**
- ROUGE and BLEU were skipped in class (to be covered with summarization / machine translation after mid-sem), and BERTScore was postponed to the conversational AI session. The slide examples for them are still in section 4.2.

---

## 1. QA vs Conversational AI

| | Question Answering | Conversational AI |
|---|---|---|
| Goal | Answer one question | Hold a multi-turn dialogue |
| Style | Transactional, one-shot | Relational, goal-oriented (increasingly agentic) |
| Memory | **Stateless** (forgets) | **Stateful** (remembers history) |
| Example | "Capital of France?" → "Paris." | "Book a flight" → "Where to?" → "Paris" → "When?" |

**Use plain QA when:** questions are predictable (store hours, refund policy), answers must be fixed/controlled (banking compliance, medical safety), you need speed & low cost (thousands of queries/min), hallucination is risky (legal/insurance — use grounded RAG + guardrails), single-turn, or the answer comes straight from a DB ("my order status").

**Use conversational AI when:** multi-turn, needs reasoning/explanation/summarising, depends on earlier context ("How old is *he*?"), ambiguous ("delivery charges?" → "domestic or international?"), long unstructured documents, or goes beyond QA (tutoring, booking, refunds via agents).

Rule of thumb: **for simple repetitive questions, conversational AI is overkill** — a simple QA system or small model is cheaper, faster, safer.

**How the professor explained it in class:**
- *Analogy:* a QA system is like the **FAQ counter** at a bank (e.g. HDFC's "Ask EVA" bot): you ask "How do I open a savings account?", it gives the fixed list (Aadhaar card etc.), and it does not remember you. Conversational AI is like a **travel agent** booking your flight: it asks follow-up questions, remembers your answers, and the answer changes turn by turn (e.g. with seat availability).
- Conversational AI *contains* QA, but adds **memory**, **tool calls** and the ability to **do tasks** for you (book, refund, recommend). For a simple FAQ you don't need any of that.
- **Deterministic vs probabilistic QA.** *Deterministic* = fixed questions mapped to fixed answers (rules); it never hallucinates (hallucinate = make up an answer that isn't true). Good for tiny things like "I can't log in, what do I do?". But because users phrase questions in endless ways, most real QA systems today are *probabilistic* (they score and pick the most likely answer). Note: this is **not** the QA-vs-conversational difference — that is single-turn vs multi-turn.
- **Cost / ROI** (ROI = return on investment, value for money): every LLM call costs money per token and adds latency (delay). Amazon-style "my order is late" questions come from thousands of users, so a cheap IR-based or deterministic QA system is the sensible choice there.
- **Production tip:** put a small language model (or simple rules) at the **input** to sort questions. A greeting like "hi" or a repeated question can be answered from a **cache** (stored earlier answers) without ever going to the RAG pipeline. Caching is also the main way to cut RAG latency.
- Real examples she gave for plain QA: refund / order questions, company travel / leave / medical policy, sales figures for a region and quarter, voice-assistant commands ("play music", "set an alarm"), pathology-lab safety instructions, e-learning portal FAQs ("what courses are there?").

### Types of questions
- **Factoid** — short fact answer: "Where is Apple based?", "Who wrote the UDHR?"
- **Complex / narrative** — needs synthesis: "What do scholars think about Jefferson's position on pirates?"

In class: **most industry questions (she estimated 70–80%) are factoid.** A simple QA system (IR-based, knowledge-based, even LSTMs, or naive RAG) is enough for them; using MCP tools or agents there is overkill. Complex questions may need context, fine-tuning or a conversational system.

---

## 2. The journey of QA systems

**IR-based → Knowledge-based → Hybrid → Deep learning → Transformers → RAG → Agentic AI**

(Before IR-based there were **rule-based** systems: hand-written patterns → canned answers. Still useful today for greetings and fixed questions; see the NLTK demo below.)

### 2.1 IR-based (Information Retrieval) QA
- Find relevant documents/passages with **keyword matching, TF-IDF, BM25**.
  - **TF-IDF** = a word scores high if it's frequent in this document but rare overall.
  - **BM25** = improved TF-IDF that stops rewarding repeated words endlessly and normalises for document length.
  - **Inverted index** = like a book's index: word → list of documents containing it.
- Classic 3-stage factoid pipeline:
  1. **Question processing** — detect answer type (PERSON? DATE?), focus, formulate a query
  2. **Passage retrieval** — get documents, split into passages, rerank
  3. **Answer processing** — extract candidate answers, rank with evidence
- Tech: Elasticsearch/OpenSearch, Solr, `rank_bm25`, FAISS/Qdrant, hybrid search. Uses: web search, legal retrieval, PubMed.
- Limitation: no real understanding; returns documents, not answers.
- **Modern replacement:** LLM query rewriting + dense/hybrid retrieval + reranking + LLM answer writing.

**What she added in class:**
- **Inverted index, in plain words:** like the index at the back of a textbook that points you to the page. For each word it stores *which documents* contain it, *at which positions*, and its *weight* (TF-IDF or BM25). Google Search and enterprise search (Elasticsearch) still build such indexes.
- **The full flow:** query → pre-processing (spell check, grammar check, remove stop words — "the", "is", etc. — tokenize) → look up the index → rank documents (BM25, maybe **reciprocal rank fusion** = merging several ranked lists by adding 1/rank scores) → cut into passages and rank them again (by word overlap or similarity) → compare with the detected **answer type** → final answer.
- **Then vs now:** question type and answer type used to be found with hand-written rules; today a small language model does the query analysis and rewriting. The architecture is the same.
- **Why IR is still used** (Google, healthcare, legal): it is **deterministic** (same input → same output), **fast**, and needs **no GPU**.
- **Where it beats dense vectors:** **exact matches** — a course code (e.g. "AIMLCZG519"), a gene name, a medicine name, a stock ticker. Dense embeddings find "similar meaning" and can miss the exact string. Its weakness: no semantic matching (it won't link "heart attack" to "myocardial infarction"). That's why **hybrid** (sparse + dense) is the usual production answer.
- A student said their company chatbot does plain keyword matching over stored documents. Her reply: that is exactly an **IR-based factoid QA system**, and it is common in industry.

### 2.2 Knowledge-based QA (e.g. Siri)
- Turn the question into a structured meaning (times, places, entities, numbers) and **query a structured source** — geo DBs, ontologies (DBpedia, Wikipedia infoboxes, WordNet, YAGO), restaurant/reservation APIs, enterprise KGs.
- **Modern replacement:** LLM **tool calling** (via **MCP** — Model Context Protocol, a standard way to plug tools/data into an LLM), **text-to-SQL / SPARQL**, GraphRAG.

**What she added in class:**
- **Old way (no LLM, no embeddings):** build a **knowledge graph** (a network of facts: entities as dots, relations as arrows) from unstructured text using dependency parsing and RDF triples (subject–relation–object facts), add **ontologies** (a vocabulary of concepts and their relations, used for reasoning). The question is matched directly against the graph and the answer comes straight out of it. The answer was bare ("Bram Stoker"), not a nicely written sentence.
- **Today (Graph RAG):** same graph idea, but the graph only **fetches related facts**; those are added to the prompt and the **LLM writes the answer**. Her analogy: the LLM is like an **English tutor** that turns retrieved facts into grammatical, well-organised sentences.
- **Neo4j** (a popular graph database): stores nodes, edges *and* a vector embedding for each node. You ask in plain English; it is turned into a **Cypher query** (Neo4j's query language, like SQL for graphs), run on the graph, and the result is turned back into natural language.
- Example: "Who is teaching NLP Applications in BITS Pilani?" → a language model extracts the entities "NLP Applications" and "BITS Pilani" (named-entity extraction, covered after mid-sem), finds the relation the user wants ("teaches"), and looks it up in the graph.

### 2.3 Hybrid (IBM Watson, DeepQA)
- Shallow parse of question → generate many candidate answers via IR → enrich with ontologies → score each candidate with many evidence sources (geo, temporal reasoning, taxonomy).
- Watson won **Jeopardy! in Feb 2011** (e.g. clue about Wilkinson's book on Wallachia → "Bram Stoker").
- **Modern replacement:** RAG with learned rerankers + LLM reasoning.

In class: Jeopardy! is a US quiz show — "like *Kaun Banega Crorepati*". Watson beat human champions using only **IR-based + knowledge-based** methods, no LLM. It **combined** the IR output with the knowledge-graph output and **reranked** the candidates. Today's systems do the same thing (naive RAG + Graph RAG, then rerank the retrieved snippets); the only change is that words are now vectors (embeddings). IBM now sells this line as **watsonx**.

### 2.4 Deep learning & extractive QA
- Neural QA with CNN/RNN/attention; then **BERT / RoBERTa** produce contextual embeddings.
- **Extractive QA** — given a question + context, the model outputs the **start and end position** of the answer span. *Analogy: a digital highlighter.*
  - Context: "The Eiffel Tower was completed in 1889 and is located in Paris, France." Q: "Where…?" → "Paris, France".
  - ✅ grounded, low hallucination. ❌ answer must literally be in the text; can't combine info.
- Benchmark: **SQuAD**.
- **Transfer learning:** a model pre-trained on one domain answers questions in another (today: prompting or LoRA fine-tuning).
- **Challenges:** can't reason; can't answer when the answer is spread across the document; multi-hop questions need LLM reasoning + RAG.

**What she added in class:**
- **SQuAD** (Stanford Question Answering Dataset) is like a school **English comprehension** exercise: a paragraph, questions about it, and the answers. These (paragraph, question, answer) triples are **supervised labelled data** (examples with the right answer attached) used to train LSTMs and similar models.
- The catch: the model can only **copy** a sentence/span from the text; it cannot analyse, combine, or write a new answer. For open-domain questions (answers spread over many documents and domains) you need LLMs / transformers.
- Extractive QA is **deterministic** with (near) **zero hallucination** and gives the **same answer every time** — so it still fits strict FAQ bots (her example: a bank bot like EVA). Many modern systems mix extractive for some parts and generative for others.
- The comprehension paragraph is basically the "context" — **RAG borrowed this idea**.

### 2.5 Classic vs modern (summary table)
| Area | Classic | Modern | Why it changed |
|---|---|---|---|
| Retrieval | TF-IDF, BM25 | Dense + hybrid + cross-encoder reranking | Matches meaning, not just words |
| Question analysis | Hand-built answer-type rules | LLM query rewriting & decomposition | No brittle rules |
| Structured data | Semantic parsers, ontology mapping | Tool calling (MCP), text-to-SQL, GraphRAG | Works on live data |
| Pipelines | Multi-stage (Watson DeepQA) | RAG + reranker + LLM | Simpler, cites sources |
| Reading answers | CNN/RNN, BERT spans | Instruction-tuned LLMs, LoRA | Synthesises across docs |
| Benchmarks | bAbI, SQuAD | HotpotQA, Natural Questions, FRAMES, RAGAS / LLM-as-judge | Tests multi-hop, real-world |

---

## 3. Modern approaches

### 3.1 Generative QA
- LLM answers from its **parametric knowledge** (what's stored in its weights). *Analogy: an expert answering from memory.*
- ✅ flexible, handles why/how, conversational. ❌ hallucinations, stale data.
- Techniques: prompt engineering (zero/few-shot, Chain-of-Thought, reasoning models), task fine-tuning (SFT on SQuAD/TriviaQA), instruction tuning, RLHF/DPO alignment, in-context learning.

**What she added in class:**
- Any time an LLM writes the answer, it is **generative QA** — small models (~1–7B parameters) or big ones (~175B). Pick by GPU budget and the application.
- **Instruction tuning / SFT** (supervised fine-tuning): give the pre-trained model many (instruction or question, answer) pairs — written by people or generated by an LLM — e.g. QA pairs about BITS, and **retrain all its weights** (the attention matrices W_Q, W_K, W_V, the feed-forward weights…). Models with an `_instruct` suffix are instruction-tuned versions.
- **LoRA** (low-rank adapters) — a cheaper fine-tune: instead of updating a huge 10,000 × 10,000 weight matrix, train a small low-rank piece (e.g. 10,000 × 1,000) and update only that.
- **Quantization** — store weights with fewer bits: 32-bit floats (e.g. 3.11…) become **NF4** (normalised 4-bit). Much less memory per weight.
- **RLHF / DPO** (learning from human preferences) can also be used; the maths is out of scope for this application-oriented course.
- **Why RAG over fine-tuning for changing data:** fine-tuning is expensive and you can't retrain every time a policy changes. With RAG you just update the document store offline; the model stays the same.
- **Open-source vs paid models:** open models (Llama, Qwen, DeepSeek, Mistral — Mistral is a *mixture of experts*, i.e. several sub-networks where only some run per token) are cheaper and faster; paid commercial models are usually more accurate but cost per user per month and per token at scale. Check ROI before choosing the tech stack.
- Hugging Face has QA datasets for almost every domain (even legal) to fine-tune on, plus visual-QA models (e.g. BLIP).

### 3.2 RAG (Retrieval-Augmented Generation)
- Retriever (search engine) + Generator (LLM). *Analogy: an open-book exam — "use only these pages."* Solves hallucination and staleness.
- Steps (WFH policy example): **Query → Retrieve** top-3 chunks from a vector DB of HR docs **→ Augment** the prompt with them **→ Generate** "Our WFH policy allows 2 days per week…"
- Stack: orchestration (LangChain, LlamaIndex, Haystack); vector DBs (Pinecone, Weaviate, Qdrant, Chroma, pgvector); embeddings (all-MiniLM-L6-v2, text-embedding-3-small, BGE-M3); LLMs; rerankers (Cohere Rerank, SBERT cross-encoder).
- Variants: **Naive**; **Advanced** (reranking, **HyDE** — have the LLM write a *hypothetical answer* and search with that, query expansion); **Modular / GraphRAG** (routing, graphs).

In class: **dense retrieval** (searching by meaning using embedding vectors) finds "heart attack" documents even when the user typed "myocardial infarction", because their embeddings are close. Today's RAG adds query rewriting by small models, MCP / text-to-SQL for database data, Graph RAG for structured data, and reranking. Pinecone, ChromaDB and Qdrant are the vector stores she named; Chroma and Qdrant are open source. (Full RAG details are in the Session 3 RAG note.)

### 3.3 Comparison of the three
| | Extractive | Generative | RAG |
|---|---|---|---|
| Answer source | Exact text span | Model memory | External, current docs |
| Hallucination | Very low | High | Low |
| Freshness | Depends on context | Frozen | Real-time (update docs) |
| Citations | Yes | No | Yes |
| Best for | Fact-checking | Creative chat | Enterprise QA, chatbots |

### 3.4 Case study — "AskHR"
- 10,000-person firm; HR swamped with "How much PTO?", "Travel expense policy?" — answers buried in a 500-page PDF.
- Goal: 24/7 bot, 90% of questions, with citations.
- **Why RAG?** Generative alone doesn't know company policy (would hallucinate). Extractive can't synthesise across complex policies.
- Offline: 200+ HR docs chunked → embedded → Pinecone. Online: LangChain takes question → top-3 chunks → LLM → "Yes, you can use the corporate card for conference tickets, with manager approval (Travel Policy, pg. 4)."

### 3.5 Agentic QA
- LLM as a **reasoning engine** that plans, uses tools, and iterates.
- **ReAct loop:** Observe → Think → Act (call a tool) → Observe the result → … → Answer.
- Capabilities: multi-step reasoning, tool use (search, code, DB, APIs), memory (short-term context + long-term vector store), planning (Tree-of-Thought, LATS, Plan-and-Execute).
- Stack: LangChain/LangGraph, AutoGen, CrewAI, OpenAI Agents SDK, **MCP**, smolagents. Uses: deep-research assistants, coding agents, financial analysis.

In class: in agentic RAG the model itself **decides** — "Can I answer this on my own? Do I need the knowledge base? A web search?" You can write that decision as simple rules ("if the question contains these words, use RAG") or let the LLM decide. Letting the LLM decide at every step is what makes agentic QA slow and costly. Her optimisation tip: **use rules or an IR-based router** to send a question to RAG only when needed. (See the agentic RAG demo below.)

### 3.6 Big comparison
| | IR | Generative | RAG | Agentic |
|---|---|---|---|---|
| Answer type | Document snippet | Free text | Grounded text | Multi-step answer |
| Knowledge | External corpus | Parametric | External + LLM | Tools + LLM + memory |
| Hallucination | Low | High | Medium–Low | Medium |
| Latency | Very low | Low | Medium | High |
| Accuracy (complex Qs) | Low | Medium | High | Very high |
| Cost | Low | Medium | Medium–High | High |

How she read this table: hallucination is (near) **zero for IR-based** and **highest for plain generative**; RAG sits in between, depending on how well it uses the retrieved chunks. Cost is **lowest for IR** and **highest for agentic** (several model calls per query).

---

## 4. Evaluation measures — worked examples (high exam value)

Four families: **Retrieval** (P@k, R@k, MRR, MAP, nDCG) · **Answer quality** (EM, F1, ROUGE-L, BLEU, BERTScore) · **LLM-based / RAGAS** (Faithfulness, Answer Relevance, Context Precision, Context Recall, Hallucination rate) · **End-to-end** (Human Likert, Correctness, Groundedness, Completeness, Conciseness).

**How she framed the four families:**
- **Retrieval metrics** judge the **chunks** the retriever brings back (from naive RAG, Graph RAG, or even a SQL database). They come from classic information retrieval, where "document" meant a web link; in RAG, "document" = a chunk, a paragraph or a whole document.
- **Answer-quality metrics** judge the **final answer** against a **gold (ground-truth) answer**. ROUGE suits summarization and BLEU suits machine translation; BERTScore suits everything.
- **LLM-based metrics** judge how faithful / relevant the model output is.
- **End-to-end metrics** judge the whole system, mostly by human evaluation.
- These same metrics are reused for conversational AI, summarization, machine translation and information extraction — any task that retrieves chunks or produces text.
- **Who decides "relevant"?** Either a **human in the loop** labels each chunk, or an **LLM-as-a-judge** does it. You can also use cosine similarity between the chunk and the query (e.g. from embeddings, like BERTScore) and set a **threshold**: similarity > 0.5 → relevant, < 0.5 → not relevant.

### 4.1 Retrieval metrics
Running example: top-5 results = **R N R R N** (R = relevant), 4 relevant chunks exist in total.

| Metric | Formula | Example |
|---|---|---|
| **Precision@k** | relevant in top-k / k | P@1 = 1.00, P@3 = 2/3 = 0.67, P@5 = 3/5 = **0.60** (40% of context is noise) |
| **Recall@k** | relevant in top-k / total relevant | R@1 = 0.25, R@3 = 0.50, R@5 = 3/4 = **0.75** (one chunk never retrieved) |
| **MRR** | mean of 1/(rank of first relevant) | ranks 1, 3, 2 → (1 + 0.333 + 0.5)/3 = **0.611** |
| **AP / MAP** | AP = (1/R)·Σ P@k at each relevant k; MAP = mean AP | a *different* query A with relevant docs at ranks 1, 3, 5 → (1.00+0.67+0.60)/3 = 0.756; with another query AP=0.5 → MAP = **0.628** |
| **nDCG@k** | DCG = Σ relᵢ / log₂(i+1); nDCG = DCG/IDCG | grades 2,3,0,1,2 → DCG = 2/1 + 3/1.585 + 0 + 1/2.322 + 2/2.585 = 5.097; ideal 3,2,2,1,0 → IDCG = 5.693; nDCG = **0.895** |

Tips: raising k raises recall but lowers precision and adds cost — track both. MRR only cares about the *first* hit (good for factoid QA). MAP needs binary labels; nDCG handles graded relevance (0–3) and rewards putting the best on top.

**Step by step, the way she explained each one in class (Class 5):**

**Precision@k** — "out of what I retrieved, how much is useful?"
- Query: "What is our work-from-home policy?" Ranking R N R R N.
- Look only at the first k positions and count the R's, divide by k.
  - P@1: position 1 is R → 1/1 = 1.00
  - P@3: positions 1–3 are R N R → 2/3 = 0.67
  - P@5: positions 1–5 are R N R R N → 3/5 = 0.60
- *Why it matters:* if you paste the top-5 chunks into the prompt, P@5 = 0.6 means **40% of what the LLM reads is noise**. You want high precision at the top positions and relevant chunks ranked first.

**Recall@k** — "out of everything useful that exists, how much did I find?"
- You must know the **total number of relevant chunks** in the corpus (here 4). Then divide the R's found in the top k by 4.
  - R@1 = 1/4 = 0.25, R@3 = 2/4 = 0.50, R@4 or R@5 = 3/4 = 0.75
- At 0.75 one relevant chunk was never retrieved, so that information may be missing from the final answer.
- *Her point:* recall is important but **hard to calculate**, because for a real query (e.g. "Who is teaching NLP Applications?") you rarely know how many chunks in the whole corpus are relevant. That's why papers mostly report P@k, MAP and nDCG instead.

**MRR (Mean Reciprocal Rank)** — "how quickly do I see the first right answer?"
- *Analogy:* on Google you want the first result to be right, so you don't have to scroll or rewrite your query.
- **Reciprocal rank** = 1 ÷ (position of the **first** relevant result). Ignore everything after the first hit.
  - first relevant at rank 1 → 1/1 = 1.0
  - first relevant at rank 3 → 1/3 = 0.333
  - first relevant at rank 2 → 1/2 = 0.5
- **Mean** = average over the **queries**: (1 + 0.333 + 0.5) / 3 = **0.611**. (Slide queries: "Capital of France?", "Who wrote the UDHR?", "Currency of China?")
- Range 0 to 1; **ideal = 1** (the first result is always relevant). It can never exceed 1 because it's a reciprocal.
- Weakness: relevance is just yes/no, and a hit at rank 2 vs rank 3 isn't graded beyond 1/rank. nDCG fixes that.

**AP and MAP (Mean Average Precision)**
- **Rule she gave:** whenever you see the word **"mean"** in these metric names, it means **average across queries**.
- **AP** for one query = average of the P@k values taken **at each position where a relevant doc appears**.
  - Query A, relevant at ranks 1, 3, 5 (3 relevant in total): P@1 = 1/1 = 1.00, P@3 = 2/3 = 0.67, P@5 = 3/5 = 0.60 → AP = (1.00 + 0.67 + 0.60)/3 = **0.756**
- **MAP** = mean of AP across queries: query B has AP = 0.50 → MAP = (0.756 + 0.500)/2 = **0.628**.
- Ideal MAP = 1. Caution: the AP example uses a different ranking (relevant at 1, 3, 5) from the P@k/R@k example (R N R R N, relevant at 1, 3, 4). If you used R N R R N, AP would be (1.00 + 0.67 + 0.75)/3 = 0.81 — the same number as the context-precision example in 4.3.

**nDCG (normalized Discounted Cumulative Gain)** — "are the *best* results near the top?"
- She called this one "slightly trickier". It uses **graded relevance** (3 = perfect, 2 = good, 1 = marginal, 0 = irrelevant; it could also be a 0–1 cosine-similarity score) **and** the position.
- Word by word: **Gain** = the relevance grade of a result. **Cumulative** = add the gains across positions 1…k. **Discounted** = a result lower down counts less, because you divide it by a number that grows with the rank. **Normalized** = divide by the best possible score so the result lies between 0 and 1.
- Why **log₂(i + 1)** in the denominator? Dividing by a bigger number for lower ranks **penalises** good results that show up late. We use log₂ instead of the raw rank so the penalty grows gently, and **+1** because at rank 1, log₂(1) = 0 and you can't divide by zero.
- Worked example — returned grades: **2, 3, 0, 1, 2**

  | Rank i | Grade | log₂(i+1) | Grade ÷ log |
  |---|---|---|---|
  | 1 | 2 | log₂2 = 1 | 2.000 |
  | 2 | 3 | log₂3 = 1.585 | 1.893 |
  | 3 | 0 | log₂4 = 2 | 0 |
  | 4 | 1 | log₂5 = 2.322 | 0.431 |
  | 5 | 2 | log₂6 = 2.585 | 0.774 |
  | | | **DCG@5** | **5.097** |

- **Ideal order** = sort the same grades high → low: **3, 2, 2, 1, 0** (the class worked this out together).
  - IDCG@5 = 3/1 + 2/1.585 + 2/2 + 1/2.322 + 0/2.585 = 3 + 1.262 + 1 + 0.431 + 0 = **5.693**
- nDCG@5 = 5.097 / 5.693 = **0.895 ≈ 0.90**. Ideal = 1 (actual order = ideal order). Below 1 means the system didn't put the best results first.
- Widely used in research papers, and in RAG to check chunk ranking.
- **Exam method:** (1) write ranks and grades in a table; (2) compute log₂(i+1) for each rank; (3) add up grade/log → DCG; (4) sort grades descending and repeat → IDCG; (5) divide.

### 4.2 Answer-quality metrics
| Metric | Idea | Example |
|---|---|---|
| **Exact Match** | After normalising (lowercase, strip punctuation & articles a/an/the) is it identical? | Paris/Paris ✓, "The Eiffel Tower"/Eiffel Tower ✓, 1889 ✓, "Paris, France" vs Paris ✗, "Eiffel" vs "Gustave Eiffel" ✗ → EM = 3/5 = **0.60** |
| **Token F1** | P = overlap/|pred|, R = overlap/|gold| | Gold "Eiffel Tower, Paris" (3), Pred "Eiffel Tower in Paris, France" (5), overlap 3 → P=0.6, R=1.0, F1 = **0.75** (EM = 0) |
| **ROUGE-L** | Longest Common Subsequence (in-order words, gaps allowed) | Ref 11 words, Cand 9 words, LCS = 8 → P=0.889, R=0.727, F1 = **0.80** |
| **BLEU** (legacy) | n-gram precision × brevity penalty BP = exp(1 − r/c) if shorter | Ref "the cat is on the mat", Cand "the cat is on mat": p1 = 5/5, p2 = 3/4, BP = exp(1−6/5) = 0.819 → BLEU-2 = 0.819·√(1×0.75) = **0.71** |
| **BERTScore** | Match each token to its most similar token by embedding cosine | "The film was excellent" vs "The movie was great": 0.99, 0.86, 0.98, 0.84 → **0.92** despite EM = 0 |

Limitations: EM punishes paraphrases; F1 and ROUGE are still surface overlap (car ≠ automobile); BLEU was built for MT; BERTScore values sit in a compressed high range — compare relatively.

**How she explained EM and F1 in class:**
- Both need a **gold answer** for each question (like SQuAD has). E.g. Q: "Who is the President of India?" → you must already know the correct answer to compare against.
- **Exact Match** is a **Boolean** (yes/no) score per question: 1 if the normalised strings are identical, else 0. Normalise first (lowercase, remove punctuation and stop words) because people phrase the same answer differently ("Paris is the capital of France" vs "Paris").
  - "Paris, France" vs gold "Paris" → **0**, because of the extra entity "France".
  - EM is too harsh for most uses, but it is the right choice where **exact wording is critical**: medicine names, gene names, course codes.
- **Token F1** gives **partial credit** instead of a hard 0/1. Count the tokens in common:
  - Precision = overlap ÷ tokens in the **predicted** answer = 3/5 = 0.6
  - Recall = overlap ÷ tokens in the **gold** answer = 3/3 = 1.0
  - F1 = 2·P·R/(P+R) = 2·0.6·1.0/1.6 = **0.75**
- Unlike retrieval recall, **recall is easy here** because you have the gold answer.
- ROUGE and BLEU were skipped in class (ROUGE was already done with text summarization; BLEU comes with machine translation after mid-sem). BERTScore was postponed to the conversational AI session.

### 4.3 LLM-based (RAGAS) metrics
| Metric | Formula | Example |
|---|---|---|
| **Faithfulness** | supported claims / total claims | 4 claims, 1 (internet reimbursed Rs 5,000) not in context → 3/4 = **0.75** |
| **Answer Relevance** | mean cosine(question, questions an LLM generates *from the answer*) | rambling answer generates "When founded?" 0.35, "Where offices?" 0.30, "Remote allowed?" 0.80 → **0.48** |
| **Context Precision** (rank-aware) | Σ(P@k × relevant_k) / # relevant in top-K | relevance 1,0,1,1,0 → (1.00 + 0.67 + 0.75)/3 = **0.81** (simple ratio would be 0.60) |
| **Context Recall** | ground-truth claims found in context / total | 3 of 4 (core hours missing) → **0.75** |
| **Hallucination rate** | answers with ≥1 unsupported claim / answers | 6 of 50 → **12%**; at claim level 8/160 = 5% — always say which level you report |

Key distinctions:
- **Faithfulness ≠ correctness:** a faithful answer built on a wrong document is still wrong.
- **Answer relevance** doesn't check facts: a wrong but on-topic answer scores high.
- Fixes for low context precision: add a reranker, lower k, better chunking, hybrid search. For low context recall: larger k, query rewriting, hybrid retrieval.

**Which step does each metric check?** (She asked this in class.)

| Step | Metrics | Compares |
|---|---|---|
| **Retrieval** | Context precision, context recall | retrieved chunks ↔ the query / ground truth |
| **Generation** | Faithfulness, answer relevancy | final answer ↔ retrieved context (faithfulness), final answer ↔ question (relevancy) |
| Both | Answer correctness | answer ↔ context **and** ↔ the question |

**How she explained them (Class 4, earbuds example):** query "Suggest a compatible earbud for iPhone 15."
- **Faithfulness** (also called **groundedness**): is every claim in the answer **supported by the retrieved context**? If the LLM adds something from its own pre-training memory, that claim is unsupported, which counts as hallucination. High faithfulness = low hallucination. Some clients insist the bot answers **only** from their documents, and this metric checks exactly that.
  - *Pitfall (Python example):* Q "Who invented Python?" If retrieval brings back the wrong chunks (bad embeddings or bad cleaning) and the LLM answers correctly from its own memory, faithfulness = **0** and hallucination shows **100%**, even though the answer is *correct*. Why: in RAG evaluation, hallucination is measured **against the retrieved context**, not against the truth (there is no ground truth here).
- **Answer relevancy:** ignores the context completely; checks the **final answer against the question**. The answer made 4 claims: "AirPods Pro are compatible with this phone", "they support spatial audio", "popular for laptop use", "long battery life". If 2 are relevant to the question → answer relevancy = **2/4 = 0.5**. (Claims can be extracted by an LLM; the labels need validation. The slide version uses cosine similarity of LLM-generated questions instead — same idea.)
- **Context recall:** of the things the query **needs** (here 3: compatibility, features, durability), how many do the retrieved chunks cover? Chunks covered compatibility and features (spatial audio), but one chunk was about Samsung Galaxy devices and one about laptop battery life, so durability for iPhone 15 wasn't covered → **2/3 = 0.67**.
- **Context precision:** of the retrieved chunks/claims (4 here), how many are relevant to the query? Relevance can be hard 1/0 labels or a 0–1 similarity score with a 0.5 threshold.
- **Answer correctness:** unlike answer relevancy, it checks **both** that the answer comes from the context **and** that it matches what the user asked.
- **Who computes these?** Frameworks like **RAGAS** take (question, retrieved context, generated answer) and compute the scores automatically, often using an LLM as the judge.

### 4.4 End-to-end metrics
| Metric | Formula | Example |
|---|---|---|
| **Human eval (Likert 1–5)** | mean rating + inter-annotator agreement (Cohen's κ) | 4, 5, 4 → **4.33**; κ = 0.72 = substantial agreement |
| **Correctness** (RAGAS) | 0.75 × factual F1 + 0.25 × semantic similarity; factual F1 = TP / (TP + 0.5(FP+FN)) | TP=1, FN=1, FP=0 → F1 = 1/1.5 = 0.67; sim 0.90 → 0.75·0.67 + 0.25·0.90 = **0.73** |
| **Groundedness** | sentences backed by their *cited* source / total | 3 of 4 → **0.75** (differs from faithfulness: a true claim can cite the wrong source) |
| **Completeness** | key points covered / required | 4 of 5 (missed "> Rs 50,000 needs finance sign-off") → **0.80** |
| **Conciseness** | LLM-judge 1–5 and/or answer length ÷ reference length | 9-word direct answer = 5; 23-word fluffy answer (2.6×) = 2 |

Report conciseness *together with* completeness and correctness, or models will just drop facts to get shorter.

(Note: in class she used "groundedness" as another name for faithfulness. The slide's end-to-end "groundedness" is stricter: each sentence must be backed by the **source it cites**.)

---

## 5. Summary (slide's own)
- **IR** — fastest, scalable; fine when document lookup suffices.
- **Generative** — fluent, but hallucinates without grounding.
- **RAG** — today's production sweet spot (hybrid retrieval + reranking + LLM).
- **Agentic** — best for complex multi-step questions; highest cost & latency.
- **Evaluate** retrieval (nDCG, MAP), answer quality (ROUGE-L, BERTScore) and LLM-based metrics (faithfulness, relevance).

---

## Demos shown in class

1. **Naive vs Graph vs Agentic RAG on a factoid question** (Class 4; demo built by another professor). A toy corpus of 6 one-sentence documents. Question: *"Who supervises Ravi Kumar?"*
   - *Indexing (offline, before any question):* naive RAG made one **sentence-transformer** embedding per document (token vectors averaged into a sentence vector) and stored them; Graph RAG extracted relations between entities into a graph (needs LLM calls, so it costs money); agentic RAG can use either.
   - *Query time:* naive RAG embeds the question with the **same** embedding model and ranks documents by cosine similarity (top-1 already had the answer); Graph RAG extracts the entity "Ravi Kumar" and follows the "supervises" relation; agentic RAG's LLM decides it's a simple factual question that needs no tools.
   - *Result:* all three got it right, but **naive RAG was cheapest and fastest**. Lesson: for simple lookups naive RAG is the right choice. A second question ("What are the main themes across these documents?") showed where Graph RAG helps: it can group related documents, which independent vectors can't.
2. **Rule-based chatbot** (Class 5) — NLTK's `Chat` with `reflections` (reflections swap pronouns, e.g. "I am" → "you are") and a list of (regex pattern, response) pairs. Answers "hi", "who created you?" instantly. Fast, no GPU, fully controllable; good for greetings and fixed questions.
3. **IR-based QA over a Wikipedia page** (Class 5) — downloads the Wikipedia "Chatbot" article with `requests`, strips the HTML with **BeautifulSoup**, then NLTK sentence tokenization, stop-word removal and lemmatization (cutting words down to their base form), then scikit-learn's **`TfidfVectorizer`**. The query is put through the same steps and turned into TF-IDF; the best-matching sentence is returned.
   - "hello" → a greeting reply; "What is chatbot?" → a good definition from the page; "What is generative AI chatbot?" → an off-topic sentence about electric power. Plain TF-IDF on one document has limits, but it's very fast and fine for a fixed FAQ.
   - Her point on pre-processing: cleaning text (spell check, stop words) also cuts **token cost** in LLM/agentic systems; **token optimisation** is an active research area.
4. **Extractive QA with transformers** (Class 5) — a Hugging Face model already fine-tuned on SQuAD; give it a context paragraph + question and it returns the answer span. She noted that the passage plays the same role as RAG's context.
5. **Agentic RAG QA** (Class 5; code shared by another faculty member) — LLM served through the **Groq API** (fast inference; free API key) — Llama 3.3 70B was the target, but she ran a ~7B model because it was faster on her machine. The knowledge base was a **RAG survey paper**, chunked with a **20-token overlap**, embedded with a sentence-transformers **all-MiniLM** model and stored in **ChromaDB** (naive vector RAG). The pipeline functions:
   - `route_question` — LLM decides (true/false + reason) whether the knowledge base is needed or it can answer directly;
   - `retrieve` — top-k chunks from Chroma;
   - `grade_chunks` — LLM judges each chunk relevant or not;
   - `rewrite_query` — if no good chunks, LLM rewrites the query, **max 3 tries** (always set a limit or it can loop forever);
   - `generate` — answer **only** from the relevant chunks;
   - `check_grounded` — LLM checks the answer actually comes from the context; if not, retry.
   - Takeaway: it's slow and resource-heavy because an LLM is called at every step. Replace some LLM decisions with rules or IR to save cost.
6. **Visual QA (out of syllabus, for interest)** (Class 5) — **BLIP** (`BlipProcessor` + model) on a generated image of a blue box with a green ball: "What colour is the box?" → blue; "What colour is the ball?" → green. She also showed a Hugging Face Space running **Qwen2-VL 7B** (a vision-language model) giving a good description of an uploaded photo.

All code was to be uploaded on the e-learning portal.

---

## Class Q&A

- **Q:** Is the difference between QA and conversational AI that QA gives fixed, predefined answers while conversational AI uses an LLM to generate them?
  **A:** No. QA can be deterministic (fixed Q→A) *or* probabilistic. The real difference is **single-turn vs multi-turn**: QA answers one question with no memory; conversational AI remembers earlier turns.
- **Q:** So conversational AI is just QA plus context?
  **A:** Plus **memory**, **external tool calls**, and the ability to **perform tasks** for the user — none of which a simple QA system needs.
- **Q:** Is a "knowledge base" the same as a knowledge graph / Graph RAG?
  **A:** Older knowledge-based QA built a knowledge graph from text and answered **directly from the graph, with no LLM**. Graph RAG uses the same graph idea but only to **fetch related content**, which is added to the prompt so the **LLM generates** the answer.
- **Q:** If the knowledge graph only returns entities and relations, how was a full sentence produced?
  **A:** Earlier it wasn't — you just got the bare answer ("Bram Stoker"). Today the LLM acts like an "English tutor", turning retrieved facts into grammatical, organised sentences.
- **Q:** How does the simple TF-IDF demo find its answer?
  **A:** It pre-processes the question the same way as the document (stop words removed, etc.), computes TF-IDF for the query words (e.g. "chatbot"), compares it with the TF-IDF of every sentence in the document, and returns the best match.
- **Q:** What is an instruction-tuned LLM?
  **A:** A pre-trained model that has gone through **supervised fine-tuning (SFT)** on (instruction/question, answer) pairs, so all its weights are retrained for following instructions. Cheaper options: LoRA (train a small low-rank part) and quantization (e.g. NF4).
- **Q:** How can the generated answer contain things that weren't in the retrieved context?
  **A:** The LLM was pre-trained on lots of text. The context only *guides* it, so it can add lines from its own memory, or ignore an unhelpful context entirely.
- **Q:** If the "Who invented Python?" answer is correct, why is hallucination 100%?
  **A:** Because in RAG evaluation hallucination is measured **against the retrieved context**, not against a ground truth. The answer ignored the (wrong) context, so every claim is "unsupported".
- **Q:** Who calculates faithfulness and hallucination?
  **A:** An evaluation framework (e.g. RAGAS) given the retrieved context and the generated response computes them automatically.
- **Q:** What is the ideal value of MRR?
  **A:** **1** — it always lies between 0 and 1 because it is a reciprocal of a rank.
- **Q:** For returned grades 2, 3, 0, 1, 2, what is the ideal ranking?
  **A:** **3, 2, 2, 1, 0** (sort high to low).
- **Q (industry):** RAG, Graph RAG and even agentic RAG still miss some information at very large scale; only adding an inverted (keyword) index gave near-zero misses. Is there a pure-RAG fix?
  **A:** Zero information loss is very hard with vectors alone. Use **hybrid** retrieval: dense vectors for meaning + sparse/keyword ("vectorless") search for exact strings like codes or medicine names, merged with reciprocal rank fusion. The extra latency is reduced by caching and pre-computation.

---

## Self-check questions
1. Ranking R R N N R with 3 relevant docs in total: compute P@3, R@3, AP.
2. Three queries have first-relevant ranks 2, 1, 4. MRR?
3. Gold "New Delhi", prediction "in New Delhi, India". Compute EM and token F1.
4. Why is BLEU called "legacy" for QA? What replaces it?
5. Faithfulness 1.0 but correctness 0.3 — how can both be true?
6. Why did AskHR choose RAG over extractive and over generative QA?
7. Name the stages of the ReAct loop.
8. Returned graded relevances are 3, 0, 2, 1. Compute DCG@4, IDCG@4 and nDCG@4. *(Answer: DCG = 3 + 0 + 2/2 + 1/2.322 = 4.431; ideal 3,2,1,0 → IDCG = 3 + 2/1.585 + 1/2 + 0 = 4.762; nDCG ≈ 0.93.)*
9. Query 1: relevant docs at ranks 2 and 4 (2 relevant in total). Query 2: relevant at ranks 1, 2 and 5 (3 in total). Compute both APs and the MAP. *(Answer: AP1 = (1/2 + 2/4)/2 = 0.50; AP2 = (1 + 1 + 3/5)/3 = 0.867; MAP ≈ 0.68.)*
10. Query "Suggest a compatible earbud for iPhone 15" needs 3 facts (compatibility, features, durability); the retrieved chunks cover 2. The answer makes 4 claims, of which 2 are relevant to the question. Compute context recall and answer relevancy, and say which RAG step each one evaluates. *(Answer: 2/3 = 0.67, retrieval; 2/4 = 0.5, generation.)*
11. Why might a correct answer still get faithfulness = 0? What does that tell you about your retriever?
