# Session 3 — RAG Applications (Naive, Graph, Agentic, Multimodal)

**Slides:** `materials/lecture-slides/Slides from Taxila/NLP Applications Session 3- RAG Applications Dr. Chetana Gavankar.pdf`
**Transcripts:**
- `transcript/Class 3 (14-Nov) - RAG part 1 - Prof. Chetana Gavankar.docx` (whole class: recap, naive RAG + demo, graph RAG, agentic RAG)
- `transcript/Class 4 (21-Nov) - RAG part 2 and Question Answering - Prof. Chetana Gavankar.docx` (first half only: comparison demo, multimodal RAG, case studies, RAGAS evaluation)
- `transcript/Class 5 (28-Nov) - Agentic RAG demos and QA Evaluation - Prof. Chetana Gavankar.docx` (first half only: agentic RAG code, visual QA demo)

**Key papers:** Lewis et al. 2020 (RAG); Microsoft GraphRAG 2024 (arXiv 2404.16130); Agentic RAG survey (arXiv 2501.09136)

> **One-line idea:** an LLM is a smart student with an old textbook in its head. **RAG** = let it look things up in *your* documents before answering. Naive RAG looks up similar paragraphs; **Graph RAG** follows relationships between things; **Agentic RAG** lets the LLM plan several lookups and check its own work; **Multimodal RAG** also searches images, tables, audio.

> **The professor's favourite analogy:** in RAG the LLM is an **"English tutor"**. Your code finds the right facts; the LLM only turns those facts into a clean, grammatical answer. In agentic RAG the LLM is promoted from tutor to *decision maker*.

---

## What the professor stressed / exam hints

- **Mid-sem is closed book — expect numericals on evaluation measures** (RAGAS faithfulness, answer relevancy, context recall, context precision; see §9 for worked numbers).
- **Know which RAGAS metric checks which stage.** She quizzed the class on this:
  - **Retrieval stage** (did we fetch the right chunks?) → **context recall, context precision**.
  - **Generation stage** (is the final answer good?) → **faithfulness, answer relevancy**.
  - **Answer correctness** looks at the whole thing end to end.
- **"Hallucination" in RAGAS is measured against the retrieved context, not against the truth.** A correct answer that ignores the context still scores faithfulness 0 (the "who invented Python" example in §9).
- **Use the same embedding model for the documents and the query** — "one important key note you should remember". Different models = vectors that live in different spaces = useless similarity scores.
- **Always start simple** (she quoted Andrew Ng): naive RAG first → graph RAG only if relationships matter → agentic RAG only if nothing else works. Measure with RAGAS at each step; stop as soon as results are good enough.
- **Cost and latency are the two deciding factors.** Graph RAG pays its cost at *indexing* time (building the graph); agentic RAG pays at *query* time (many LLM calls per question). Naive RAG is cheapest and fastest.
- **Naive RAG = vector RAG** — two names, same thing.
- **Agent loops must have a limit** (typically 3 or 5 iterations), otherwise the agent can loop forever. She mentioned agents that "deleted databases" because they were built carelessly.
- **Data quality decides output quality.** Clean, de-duplicated, spell/grammar-checked data before indexing; otherwise duplicate chunks waste the context window.
- The research-paper list at the end of the slides is **extra reading, not needed for the mid-sem**. CRAG/Self-RAG are named but she did not go into detail ("may be covered in another course").

---

## 1. Why RAG?

Problems with a plain LLM:
| Problem | Meaning |
|---|---|
| **Hallucination** | Confidently makes up facts |
| **Knowledge cutoff** | Weights frozen at training time — doesn't know last week |
| **No citations** | Can't show where an answer came from (once trained, you can't trace which training data produced which answer) |
| **Domain blind spots** | Knows nothing about your company's HR policy |
| **Privacy** | Company data can't be released publicly to train a public model |

RAG fixes these **without retraining** the model: just update the documents.

**Why not just fine-tune?** *Fine-tuning* = continuing to train the model on your own data so its weights learn it. It does customise the model, but it needs GPUs, time and money every time the data changes (even with *PEFT* — parameter-efficient fine-tuning, which trains only a small number of extra weights). RAG skips retraining: you only update the document store. That is why RAG is now as standard in apps as "a database behind a front end" used to be.

Example she used: "Who is teaching NLP Applications this semester, in this section?" — no public LLM was trained on that; it lives only in the university's own data. RAG fetches it.

### The RAG flow (HR example from slides)
1. **User query:** "What is our policy on international travel?"
2. **Semantic search** over HR docs (by meaning, not exact words).
3. **Context retrieval:** gets the "Overseas Business Trips and Expense Approval" section.
4. **Prompt enhancement:** "Using the following context: [text], answer: …"
5. **LLM generation:** answers *only from the context*.

Every company's travel policy is different (which airline, business vs economy, yearly limits), which is exactly why the answer must come from *that company's* PDF and not from the LLM's general knowledge.

---

## 2. Naive (Vector) RAG — the classic 6-step pipeline

**Load & parse → Chunk → Embed → Index → Retrieve top-K → Generate**

Key words, one line each:
- **Chunk** — a small piece of a document (e.g. 500 tokens). Needed because you can't turn 1000 pages into one vector, and small pieces match questions more precisely.
- **Token** — a word or word-piece the model counts in (roughly ¾ of a word).
- **Embedding** — a list of numbers (a vector) representing the *meaning* of text. Similar meanings → nearby vectors.
- **Vector database** — a store that finds the nearest vectors fast (FAISS, Chroma, Pinecone, Qdrant, Milvus, Weaviate, pgvector).
- **Cosine similarity** — measures the angle between two vectors; 1 = same direction (same meaning).
- **Top-K** — keep only the K best-matching chunks (K = 5 in her demo).

Phases: **Ingestion** (chunk + embed) → **Indexing** (store vectors) → **Retrieval** (embed query, find nearest) → **Augmentation** (query + chunks into one prompt) → **Generation**.

What she added about each phase:
- **Ingestion:** data can be PDFs, HTML, PPT, Google Drive docs, or structured sources (CSV, Excel, SAP, databases). Parsers such as **PyMuPDF** or **Tesseract** (OCR) turn files into text.
- **Indexing:** vector stores organise vectors for fast search internally, much like the *inverted index* you met in information retrieval (a word → list of documents that contain it). You don't build this yourself.
- **Retrieval:** embed the query with the **same** embedding model, compare with cosine similarity, optionally **rerank** (only if your latency budget allows), keep top-K.
- **Generation:** any LLM — a paid API, or a local open-source model run through Ollama (e.g. Qwen, Llama). Local saves API cost.

These five steps are the same skeleton for naive, graph, agentic **and** multimodal RAG; only the store and the decision-maker change.

**Vectorless RAG (mentioned, not examined in this course):** keep the text as plain words in a keyword index (Lucene / Apache Solr, inverted index) and match exactly, like BM25 / TF-IDF — how search engines worked before embeddings. Great for exact codes; misses synonyms. Industry often runs vector + vectorless together.

### Chunking strategies
| Strategy | How | Trade-off |
|---|---|---|
| Fixed-size | N tokens (or N sentences) with some overlap | Simple and fastest; may cut mid-sentence. Pick when latency matters and data has no complex links |
| Recursive / hierarchical | Split by paragraph → sentence → word until small enough | Keeps coherent units |
| Semantic | Group sentences whose embeddings are similar, so chunk sizes vary (500, 1000 …) | Better topical chunks, costlier |
| Proposition | Break text into atomic facts | Very precise |

**Overlap** = the last few tokens of one chunk repeat at the start of the next, so a sentence split across the boundary is not lost. How much overlap you can afford depends on your context-window budget.

### Retrieval techniques
| Technique | Idea |
|---|---|
| **Dense (bi-encoder)** | Embed query and chunks separately, compare vectors (FAISS cosine/dot product). Matches meaning. |
| **Sparse (BM25 / TF-IDF)** | Classic keyword scoring. BM25 is a refined TF-IDF that handles term saturation and document length. Great for exact terms, codes, names. |
| **Hybrid + RRF** | Run both and merge rankings with **Reciprocal Rank Fusion** (score = Σ 1/(k + rank)). |
| **MMR (Maximal Marginal Relevance)** | Pick results that are relevant *and* not repeats of each other — diversity. |
| **Cross-encoder reranking** | A slower model reads (query, chunk) *together* and re-scores the top-K. Precision pass. |

**Why dense alone is not enough — her course-code example:** searching for "AIMLCZG519" with dense vectors may return loosely "similar" chunks, because the code is turned into a fuzzy meaning-vector. Sparse (keyword) search matches the exact string. Same for medicine names, stock tickers, legal section numbers. Hence hybrid.

**Why MMR matters — money:** every token you send to a paid LLM costs money (she quoted enterprise bills of roughly $1,000 to $50,000 a month). Sending five near-identical chunks wastes tokens and the context window. MMR keeps chunks relevant *and* different.

### Limits of naive RAG
Single-hop only (one lookup), flat chunk retrieval (no notion of entities/relations — each vector is independent of the others), no query planning, no entity linking, limited by context window. It also struggles with "big picture" questions like "what are the main themes across all documents?" (see the comparison demo).

---

## 3. Graph RAG

**Knowledge graph** = nodes (entities: Drug, Disease, Gene, Protein, Trial) + edges (relationships: "Drug A *treats* Disease X"). Facts stored as **S-P-O triples** (Subject–Predicate–Object).

Plain example from class: a university website has entities *student, faculty, course, learning facilitator* and relations *student takes course*, *faculty teaches course*. A finance or medical domain has far more, and far more critical, links.

**Why:** some questions need *connecting the dots* across documents — "Which drugs that target protein B are in Phase 2 trials for disease X?" Flat similarity search finds paragraphs, not paths.

**Why medicine loves graph RAG:** many synonyms (myocardial infarction = heart attack) and dense links between drugs, genes and diseases. A graph captures these explicitly and can *reason* by walking edges, not just compare cosine scores.

**Hops:** 1 hop = an entity's direct neighbours; 2 hops = neighbours of neighbours. Multi-hop questions need several hops, which a graph gives you for free and flat vectors cannot.

How it works at query time: extract entities from the query → **traverse** the graph (walk the edges) → retrieve facts *plus their surrounding relationships* → LLM answers.

How graph data is stored (her Barack Obama / Michelle Obama example): each node and edge can be stored **both as a string** (good for exact, keyword-style lookup) **and as an embedding vector** (good for meaning search). **Neo4j** — the graph database most used in industry — holds both.

**Cypher** = Neo4j's query language, a simpler cousin of SQL. You rarely write it by hand: the LLM converts the user's natural-language question into a Cypher query.

Graph construction is automated: NLP tools (dependency parsing, entity and relation extraction) or an LLM read the PDFs and produce thousands of nodes and edges. Expect some manual clean-up. Ready-made graphs exist too (e.g. Google Knowledge Graph).

**Hybrid vector + graph (very common in industry):** store the same documents in a normal vector store *and* a graph store. At query time pull context from both, rank, append to the prompt, generate. The user only ever types a prompt; all this is back-end.

**Graph RAG vs old knowledge-base QA (Class 5):** before LLMs, *knowledge-base question answering* answered directly from the graph (e.g. returned just "Bram Stoker") with no fluent sentence. Graph RAG uses the same kind of graph, but only as **context**; the LLM writes the final sentence.

### Microsoft GraphRAG — 3 phases
| Phase | What happens |
|---|---|
| 1. Graph construction | LLM extracts entities & relations → triples; **Leiden community detection** groups tightly linked nodes into "communities"; LLM writes a **summary for each community** |
| 2. Indexing | Store in Neo4j / Memgraph / NetworkX; embeddings per node; entity resolution (merge "IBM" and "International Business Machines"); hierarchical summary index |
| 3. Query time | Classify the question: **local** (about specific entities → traverse nearby nodes) vs **global** ("what are the main themes across all these docs?" → combine community summaries) |

Claim: ~3× better on global "sense-making" questions over many documents.

Other notes from slides: **KG embeddings** turn nodes/edges into vectors; KGs **ground** the LLM; Neo4j demo; skills–candidate matching (Ontotext) example.

### Naive vs Graph RAG
| Feature | Naive RAG | Graph RAG |
|---|---|---|
| Data | Unstructured text | Structured graph |
| Retrieval | Dense vector search | Graph traversal / querying (can also do vector search) |
| Reasoning | Limited, single-hop | Multi-hop |
| Explainability | Low | High (you can show the path) |
| Complexity | Moderate (one step fewer — no graph to build) | High (graph building is slow and costly; graph can grow very large, so scaling is harder) |
| Best for | General QA | Domain-specific (biomedical, legal, finance) |

---

## 4. Agentic RAG

**Agent** = an LLM that doesn't just generate text; it decides *what to do next* — search, call an API, run code — looks at the result, and repeats until done.

**The key difference, in her words:** in naive and graph RAG the **developer** hard-codes the logic (always search this store, take top-K, append, generate) and the LLM is a *passive generator*. In agentic RAG the **LLM decides**: does this question need retrieval at all? Which store — vector, graph, web? Is what came back good enough? That is also the difference between plain GenAI and agentic AI.

What it adds over linear RAG:
- **Query decomposition** — split a big question into sub-questions.
- **Iterative retrieval** — refine the search based on what came back.
- **Tool use** — vector DB, graph DB, web search (e.g. the Tavily search API), calculators, calendars, other APIs, code interpreter.
- **Self-correction / reflection** — judge whether retrieved info is relevant/sufficient; retry if not.

Her travel example: "What is my company's travel policy, and book me a flight there" — the policy comes from the internal store, but flight options need an external web-search API. Only an agent can decide to use both.

Components: (1) **LLM agent** (the brain), (2) **memory/scratchpad** (sub-goals, past actions — an LLM's context window is limited, so long-term memory usually lives in a vector store), (3) **retrievers/tools**, (4) **planner/executor**.
Loop: Query → Plan → Retrieve → Reason → (enough? no → re-plan) → Answer.

The "enough?" check can be a human, or **LLM-as-a-judge** (an LLM scoring the answer, possibly with RAGAS metrics). The loop stops on a quality threshold **or** a maximum number of iterations (typically 3 or 5). This careful design of loops is what she called *loop engineering*.

**Agentic AI vs agentic RAG:** agentic AI = agents used for any task. Agentic RAG = agents applied specifically to *retrieval-augmented generation*.

**The catch:** almost every step is an LLM call → high cost, high latency, complex. "Although it's a fancy term … it's not a must to implement an agentic system in each and every application." Use it for research-style questions where you don't know in advance which source has the answer.

### Named agentic patterns
| Pattern | One-line meaning |
|---|---|
| **Corrective RAG (CRAG)** | A grader scores retrieved docs; if confidence is low, fall back to web search |
| **Self-RAG** | Model emits "reflection tokens" (RETRIEVE? IS-RELEVANT?) to decide when to fetch and whether results are useful |
| **Adaptive RAG** | Route by question difficulty: simple → no/one retrieval, complex → multi-step |
| **Multi-agent RAG** | Several specialist agents (searcher, analyst, writer) coordinated by a supervisor |

**Example:** "Compare annual energy output of nuclear vs solar in 2024 globally" → decompose into two sub-queries → search energy reports → extract numbers, units, years → calculate → answer with citations.
What she added: the two figures must be in the **same units and the same year** before comparing, so the agent may call a **calculator API** to convert; and sources must be **authentic** (official reports, not a random blog), because a research answer needs real citations.

### Side-by-side comparison
| | Naive RAG | Graph RAG | Agentic RAG |
|---|---|---|---|
| Retrieval | Flat vector similarity | Graph traversal + community summaries | Dynamic multi-step tool use |
| Reasoning | Single-hop | Multi-hop via entity links | Iterative loops |
| Setup complexity | Low | High | Medium–High |
| Latency | Very low (<1s) | Medium | Variable |
| Main cost | Cheapest overall | At indexing (building the graph) | At query time (many LLM calls) |
| Best for | QA, summarisation, FAQ | Biomedical, legal research | Complex reasoning/research |
| Traceability | Chunk citations | Entity + relation paths | Full agent/tool trace logs |
| Scalability | Linear with vector DB size | Graph size is the bottleneck | Depends on orchestration |

---

## 5. Multimodal RAG

**Modality** = a type of data: text, image, audio, video, table.

Knowledge also lives in images (product photos, diagrams), PDFs with charts/tables, video, audio (support calls). Text-only RAG can't answer "Which product looks like this photo?" or "What's the Q3 trend in this chart?"

How:
1. **Ingestion:** split PDFs into text, images, tables.
2. **Multimodal embeddings:** a model like **CLIP / SigLIP** puts a dog photo and the word "dog" near each other in one shared "meaning space".
3. **Vector DB** stores all of them (Pinecone and Milvus support multimodal vectors).
4. **Hybrid/cross-modal retrieval:** query by text or image, get back text, images or tables.
5. **Generation** with a multimodal LLM (GPT-4o, Gemini, open-source Qwen-VL).

**The CLIP dog example, explained:** CLIP turns the sentence "a photo of a dog" into, say, a 512-number vector, and an actual dog photo into another 512-number vector. Because CLIP was trained on millions of (image, caption) pairs, those two vectors land **close together**, while a cat photo lands further away. So a text query "dog photo" can find the dog image by cosine similarity. Ordinary text embedders (sentence-transformers) cannot do this; you need a model trained on both modalities.

In practice most users still *type* text even when searching images ("birthday photos", "photos of person X"), so text-plus-image hybrid search is the common set-up.

**Tables in PDFs — her research tip:** extracting a table as plain text (PyMuPDF, Tesseract) loses the row/column relationships. Her group got better results treating tables and charts as **images** and reading them with **vision-language models (VLMs)**. Graph RAG also helps keep table relationships.

Multimodal data is large, so it usually needs cloud storage and GPUs; it is still an active research area with few settled algorithms.

Other encoders: OCR for scanned text, ASR (speech-to-text) for audio, VLMs (vision-language models) to caption images. Tools: LangChain, LlamaIndex, Milvus/Pinecone/Weaviate/Qdrant, Morphik (open source, popular), RAG-Anything, Vertex AI / AWS / Azure managed services.

Classical vs multimodal: text only → text+image+video; single index → joint embedding space; BM25/dense → cross-modal retrieval; text output → grounded multimodal output. The pipeline itself is the same as classical RAG.

---

## 6. Case studies (remember the problem → solution → result shape)

| Domain | Setup | Results quoted |
|---|---|---|
| **Healthcare** clinical decision support | Graph RAG over PubMed + guidelines; patient EMR retrieval; drug-interaction KG; HIPAA on-prem vector store (LangChain, Neo4j, GPT-4, FHIR) | 34% fewer adverse drug events, 60% faster guideline lookup, 92% clinician satisfaction |
| **Finance** AI research assistant | Agentic RAG over earnings calls, SEC filings, news | Faster analysis, hidden relationships found, fewer factual errors |
| **Legal** contract intelligence | Hybrid BM25 + dense over clauses, jurisdiction metadata filters, citation trail (LlamaIndex, Cohere reranker, pgvector) | 80% less manual review, 99.2% clause extraction accuracy |
| **Finance** investment research | Multi-agent RAG over SEC, Bloomberg, news; parallel retrieval; conflict reconciliation; confidence scores (LangGraph, Pinecone, GPT-4o) | 75% faster reports, 4× more sources |
| **Customer service** | Agentic RAG over 50k KB articles + live order data; confidence-based escalation; 32 languages | 68% automated resolution, CSAT +41% |
| **E-commerce** | Multimodal (text+image) RAG, real-time catalog sync, personalisation | 3× CTR, 45% fewer zero-result searches |
| **Cybersecurity** | Threat-intel graphs (IPs, malware signatures, actors, campaigns) + agents that detect, alert and suggest mitigation (e.g. Palantir builds graph-RAG security systems) | — |

**Why each domain picks its RAG type (her reasoning):**
- **Healthcare → graph:** a patient on BP and sugar medication, or a pregnant patient, cannot be given certain drugs. Checking these drug–condition–patient links is a relationship problem.
- **Finance research → agentic:** each investor differs (risk appetite, amount, 5- or 10-year horizon), and the answer needs many sources (news, filings, stock data). An agent plans and combines them.
- **Legal → hybrid:** clauses like "Section 304" need **exact** keyword matching, plus semantic search for meaning.
- **Customer service:** simple FAQs → naive RAG is enough; actually doing things (processing a refund) → agentic.
- **E-commerce → multimodal:** products are photos.

**Which RAG for which task:** naive → summarisation, FAQ, open-domain QA; graph → fact verification (FEVER), information extraction (triples), multi-document summarisation, biomedical/legal; agentic → dialogue/conversational AI with memory, code generation (needs reasoning and checking for bugs), financial research.

**Tool landscape she listed:** embeddings — Hugging Face sentence-transformers, Cohere, OpenAI; orchestration — LangChain, LlamaIndex; open-source vector stores — Weaviate, FAISS (from Facebook/Meta), Chroma, Qdrant (fast); commercial — Pinecone, Google Vertex AI; graph — Neo4j (most popular), NebulaGraph, Microsoft GraphRAG; agentic orchestration — CrewAI (open source) and commercial platforms; evaluation — RAGAS.

---

## 7. Choosing a strategy (memorise this list)
- **Basic RAG** — small data, simple questions
- **Hybrid + reranker** — when accuracy matters
- **Multi-step agentic** — reasoning across several documents
- **Structured RAG** — data lives in tables or APIs (e.g. text-to-SQL)
- **Graph RAG** — relationships matter

Her one-line rule: **naive first → graph if you need relationships → agentic only if nothing else gives good results.** Even within agentic RAG, save cost by routing with simple rules or keyword (IR) checks instead of an LLM call where you can, and don't send greetings ("hi") through the RAG pipeline at all.

## 8. Performance bottlenecks
Embedding the query; vector search latency (number of vectors, dimension, index type); LLM generation time (model size, output length); network hops; extra steps in agentic/graph RAG.
Any RAG adds latency because you must fetch data before answering. The main fixes she gave: **cache** answers to frequently asked questions and **pre-compute** what you can.

## 9. Evaluation — RAGAS

**RAGAS** = a popular open-source framework that scores a RAG system automatically. You give it the question, the retrieved context, the generated answer (and, for some metrics, a ground-truth answer); it returns scores between 0 and 1. A **claim** = one separate factual statement inside an answer or chunk; claims can be split out by a human or by an LLM.

| Metric | Question it answers | Stage |
|---|---|---|
| **Faithfulness** | Is every claim in the answer supported by the retrieved context? | Generation |
| **Answer relevancy** | Does the answer address the question? | Generation |
| **Context recall** | Did retrieval fetch everything the ground-truth answer needs? | Retrieval |
| **Context precision** | Are the retrieved chunks mostly useful (signal vs noise), and ranked first? | Retrieval |
| **Answer correctness** | Is the answer factually right vs the ground truth? | End-to-end |

### Worked examples from class

**1. Faithfulness (also called groundedness)**
`Faithfulness = claims in the answer supported by the retrieved context ÷ total claims in the answer`
- The answer makes 2 claims; only 1 can be found in the retrieved context → faithfulness = **1/2 = 0.5**. The other claim came from the LLM's own training memory = an unsupported claim (hallucination w.r.t. the context).
- If the answer had contained only the supported claim → **1/1 = 1.0**, fully grounded.
- High faithfulness = low hallucination. Clients who say "answer *only* from my documents" care about this metric.
- **Trap — "Who invented Python?"** The retriever (badly built) returns irrelevant chunks. The LLM ignores them and answers correctly from memory ("Guido van Rossum"). Supported claims = 0 → **faithfulness = 0**, hallucination = 100%, even though the answer is true. Lesson: faithfulness measures *grounding in the context*, not truth. A low score can point to a broken retriever, not a lying LLM.
- Useful when the client gives you **no ground-truth answers**, only documents: you can still check faithfulness against the retrieved chunks.

**2. Answer relevancy** — compares the **answer with the question only**; it ignores the retrieved context.
Query: *"Suggest a compatible earbud for iPhone 15."* The answer makes 4 claims:
1. AirPods Pro are compatible with iPhone 15 ✔
2. They support spatial audio ✔
3. They are popular for laptop use ✘
4. They have long battery life ✘ (not what was asked)

Relevant claims 2 of 4 → **answer relevancy = 2/4 = 0.5**. Someone (a human or an LLM) must label which claims are relevant.

**3. Context recall** — of the information the question needs, how much did retrieval bring back?
Same iPhone query. The user needs 3 things: **compatibility, features, durability**. Retrieved chunks:
- "AirPods Pro are compatible with iPhone 15" → covers compatibility ✔
- "They support spatial audio" → covers features ✔
- "Galaxy Buds work best with Samsung devices" → wrong product ✘
- "Laptop battery life averages 10 hours" → irrelevant ✘

Durability is never covered → **context recall = 2/3 ≈ 0.67**.

**4. Context precision** — of the chunks retrieved, how many are relevant? Same 4 chunks, 2 relevant → **2/4 = 0.5**. Relevance can be a hard yes/no (1/0) label, or a soft 0–1 score from semantic similarity (e.g. BERTScore or cosine between chunk and query) with a threshold such as 0.5.

**5. Answer correctness** — checks the final answer end to end: both whether it is supported and whether it truly answers the question (against a ground-truth answer).

**Memory trick:** metric names with **"context"** grade the **retriever**; the others grade the **generator**.

Evaluation pipeline: (1) build a **golden dataset** (50–500 curated Q&A pairs), (2) automate **LLM-as-judge**, (3) A/B test chunk size, K, reranker, embedding model, (4) continuous monitoring (drift, latency SLAs, hallucination alerts), (5) human review of ~5% weekly. Human review of a sample is what catches edge cases that automatic metrics miss. (Session 4 works through the QA retrieval metrics with numbers.)

## 10. Production checklist
- **Evaluate first:** define metrics and a 100+ Q&A golden set before coding; baseline against naive retrieval.
- **Data quality:** dedupe, clean (even spell and grammar correction), add metadata (date, author, domain); remove stale data. Duplicate chunks waste the context window.
- **Performance:** semantic caching for repeated questions, async parallel retrieval, quantised embeddings, freshness monitoring and auto re-index.
- **Security:** row-level security in the vector DB (not every user may see every document — critical in finance), **PII scrubbing with NER before indexing** (no patient addresses, emails, photos in a medical RAG), audit logs.
- **Observability:** trace every retrieval, alert on faithfulness drift, dashboards.
- **Continuous learning:** user feedback to tune the retriever, rerankers trained on click-through.

Key challenges: data quality, chunking/embedding choices, evaluation & monitoring.

## 11. Key takeaways (slide's own)
1. Start with naive RAG — covers ~80% of use cases; tune chunking/embedding/retrieval first.
2. Graph RAG when data has rich entity links / multi-hop.
3. Agentic for complex queries.
4. Evaluate before you build.
5. Caching, security, freshness, latency and observability separate demos from production.

## 12. Research names
GraphRAG (2024), **CRAG** (corrective, web fallback), **LightRAG** (dual-level local+global graph retrieval, incremental indexing), **MiniRAG** (RAG for small LLMs), **HippoRAG 2** (memory-inspired, OpenIE triples + Personalized PageRank for multi-hop QA), Agentic RAG survey (2025). Open problems: evaluation metrics, chunk boundaries, privacy, multimodal, real-time graph updates. (Reference only — not required for the mid-sem.)

---

## Demos shown in class

**Demo 1 — Naive RAG from scratch (Class 3).** No LangChain, no paid APIs; everything runs locally (a GPU or Google Colab is needed).
- **Data:** a nutrition textbook PDF, read with **PyMuPDF**. A quick EDA (exploratory data analysis — looking at the data first) showed random pages and average tokens per page.
- **Chunking:** **spaCy**'s sentence splitter (better than splitting on full stops) → fixed-size chunks of **10 sentences** each.
- **Embedding:** Hugging Face **sentence-transformers**, model `all-mpnet-base-v2` → each chunk becomes a **768-number** vector. The model reads at most 384 tokens per input.
- **Storage:** for a small collection (under ~100,000 items) the vectors were kept in a `torch.tensor` in memory; for enterprise size you would use a vector DB such as **Pinecone**.
- **Query:** "macronutrient functions" → embedded with the **same** model → similarity against all chunks → **top-5** chunks shown with their scores (highest first) and their source page.
- **Generation:** the top-5 chunks + question go to a local open-source LLM to write the answer.

**Demo 2 — Knowledge-graph builder + hybrid graph RAG in Neo4j (Class 3).**
- A script automatically built a knowledge graph from input text.
- A hybrid RAG notebook (LangChain, OpenAI embeddings, Neo4j) stored the text both as vector chunks and as graph nodes/relationships.
- Question: *"Where was Amelia Earhart born?"* → entities extracted from the question → graph search around that entity (you can set how many hops / nodes to pull) **plus** vector similarity search over the text → both contexts combined in one RAG chain → LLM answer.
- A TA-led webinar repeated this hands-on in detail.

**Demo 3 — Naive vs graph vs agentic on the same six toy documents (Class 4, built by a colleague).** Six one-sentence documents. **Indexing happens offline, before any question:** naive → sentence embeddings (a sentence vector can be built by averaging the word vectors); graph → relationships extracted (with LLM calls, so costly); agentic → can sit on either.
| Question | Naive | Graph | Agentic | Verdict |
|---|---|---|---|---|
| "Who supervises Ravi Kumar?" (simple fact) | ✔ top-1 chunk already has the answer | ✔ follows the "supervises" edge | ✔ but overkill | **Naive** — cheapest, fastest |
| "What are the main themes across these documents?" (global) | ✘ incomplete, maybe one theme — vectors are independent, no grouping | ✔ finds 2 communities: *academic research* and *clinical use* | ✔ but needs planning, reflection, several LLM calls | **Graph** |
| "In which city is the hospital that uses the model built by Dr. …?" (multi-hop) | ✘ needs facts linked across documents | ✔ follows the path hop by hop | ✔ uses memory to track the hops, costlier | **Graph** (agentic works too) |

Take-away table: plain retrieval/FAQ → naive; relationships/multi-hop → graph; reasoning, external tools, or "not sure which source has the answer" → agentic. Weakness: agentic = cost at query time; graph = cost at indexing.

**Demo 4 — Agentic RAG in code (Class 5).**
- **LLM:** served through the **Groq** API (fast hosted inference with a free API key). Llama 3.3 70B is available; she ran a smaller (~7B) model because it executed faster.
- **Knowledge base:** a few text files plus a RAG survey paper, chunked with a set chunk size and **20-token overlap**, embedded with sentence-transformers (`all-MiniLM`), stored in **ChromaDB** (open-source vector store). So it is naive RAG underneath; the agent sits on top.
- **The agent's functions, in order:**
  1. `route_question` — the LLM decides whether the knowledge base is needed at all (returns true/false + a reason). If not → answer directly.
  2. `retrieve` — top-K chunks from Chroma.
  3. `grade_chunks` — the LLM grades each chunk relevant / not relevant.
  4. `rewrite_query` — if no chunk is good, the LLM rewrites the question and tries again, **max 3 tries**.
  5. Generate — answer **only** from the good chunks.
  6. `check_grounded` — the LLM checks the answer really comes from the context (faithfulness check); if not, retry.
- **Observation:** slow and resource-heavy because the LLM is called in almost every function. Cheaper variant: replace some LLM decisions (like routing) with simple rules or keyword checks.

**Demo 5 — Visual question answering (Class 5, bonus, outside the syllabus).** Related to multimodal RAG.
- **BLIP** (an open-source image-question model): on a generated picture of a green ball inside a blue box, "What colour is the box?" → *blue*; "What colour is the ball?" → *green*.
- **Qwen2-VL 7B** (a free vision-language model) gave a good description of an uploaded photo. Gemini does this too but costs more.

---

## Class Q&A

**Q: There are many chunking strategies. How do I choose one?**
A: Fixed-size is the easiest and fastest; choose it when latency matters and the data has no complex links (e.g. a simple "who teaches this course?" FAQ). Overlap depends on how much context window you can spare. If paragraphs relate to each other (complex finance or medical text), use recursive or semantic chunking. If there are many entities and relationships, don't use naive RAG at all — use graph RAG.

**Q: Recursive chunking also keeps related text together. How is that different from graph RAG?**
A: Chunking only decides *which text sits in the same chunk* before it becomes one vector. The relationships themselves are not stored, so at answer time they are gone. Graph RAG stores entities and relations explicitly as nodes and edges, so they can be used during retrieval.

**Q: What if the answer is spread over two chunks?**
A: In naive RAG, fix it at the retrieval step: retrieve chunks that are most relevant but not near-duplicates (MMR), so both pieces make it into the top-K. In graph RAG the related facts come along through the edges.

**Q: What if the retrieved chunks contain only part of the answer?**
A: That happens. Data parsing, chunking and embedding quality are critical, and a context-window limit can cut off needed chunks. Agentic RAG can notice the answer is incomplete and retrieve again, at extra cost. RAG cannot guarantee completeness, but it is better than no context. Like exam prep: the better you studied (indexed), the more you can recall.

**Q: Why not embed the whole document first and then chunk, so no chunk loses the context of its neighbours?**
A: One vector for a whole huge document would blur everything (global vs local context). Also, embedding models are already pre-trained on huge corpora, so they bring general context with them; they just map each chunk to a vector. Chunk first, then embed.

**Q: Tables in PDFs and heavily numerical data (e.g. engine specifications) embed badly. What can we do?**
A: Treat tables and charts as **images** and read them with vision-language models; this keeps the row/column structure (her team's recent paper on financial reports found this beat text extraction like Tesseract in many cases). For numbers and codes, add **sparse (keyword) vectors** — exact matching works better than meaning-vectors for them. Use a hybrid.

**Q: With 10-sentence chunks, how many tokens is each chunk?**
A: It depends on the tokenizer — e.g. **SentencePiece** (Google) or **byte-pair encoding, BPE** (OpenAI), which splits text into sub-word pieces. The embedding model also has a maximum input length. You fix the chunk size in sentences; the tokenizer decides the token count.

**Q: Even graph RAG misses small entities and implicit relations; accuracy stalls around 90–93%. How do I measure what's missing?**
A: Use RAGAS metrics (faithfulness, context recall/precision, answer correctness) plus **human review of a sample**. Then fix at the right level — data, embedding, or graph — and rebuild. It is a loop, not a one-time job. Agentic RAG can self-improve, at a cost. It's slow, but still cheaper than fine-tuning.

**Q: The LLM reads text, but the store holds vectors. Do we send embeddings to the LLM? And won't the LLM's own embedding model clash with ours?**
A: No. The vector store keeps **both** the vector and the original text of each chunk. Vectors are used **only** to find similar chunks; the matching **text** is pasted into the prompt ("Using the following context … answer …"). The LLM then tokenises that text with its own internal embeddings, so your embedding model never has to match the LLM's.

**Q: Can I use vector and graph RAG on the same corpus?**
A: Yes, hybrid is popular; an agent can route each query to the right store. But start simple — if naive RAG already scores well on RAGAS, stop there.

**Q: What is the difference between agentic AI and agentic RAG?**
A: Agentic AI = agents doing any task (with tools, planning, memory). Agentic RAG = agents applied specifically to retrieval-augmented generation.

**Q: Is there still a knowledge base in agentic RAG?**
A: Yes. Vector stores, graph stores, web APIs all sit in the back end; at run time the agent decides which one(s) to use.

**Q: Should we tell the agent what each data source contains?**
A: Yes — give **metadata** or a small workflow ("for these kinds of questions use this store"). Guidance makes the LLM's choice faster and more accurate, but costs some coding effort.

**Q: Which RAG for a digital-asset manager full of images (PNG, JPG, SVG)?**
A: Multimodal RAG with image embeddings such as CLIP (not sentence-transformers), stored in a store that supports multimodal vectors (Pinecone, Milvus), probably on cloud resources because images are large.

**Q: At very large scale, even hybrid RAG + RRF missed information; only adding an inverted (keyword) index gave near-zero misses, but added latency. Is there a zero-loss RAG?**
A: Zero information loss is very hard because RAG works through vectors. Keyword/inverted index (vectorless) gives exact matches but misses semantic matches, so hybrid is the practical answer. All retrieval adds latency; reduce it with caching and pre-computation.

**Q: How do we measure *readability* of generated answers?**
A: Any evaluation needs a ground truth (e.g. measured reading times or human ratings on a scale). Classic readability formulas exist but are rule-based and often inaccurate. LLM-as-judge scores are hard to interpret. She called it an open, interesting problem.

**Q: The client gives documents but no ground-truth answers. How can we evaluate automatically?**
A: Use **faithfulness**: check whether every claim in the generated answer is backed by the retrieved chunks. It needs no ground truth, though it has limits (see the "who invented Python" trap).

**Q: Is graph RAG the same as the older knowledge-base question answering?**
A: Same idea (knowledge graphs), different last step. Old knowledge-base QA returned the answer straight from the graph, with no LLM and no fluent sentence. Graph RAG uses the graph only as context and lets the LLM write the answer.

---

## Self-check questions
1. Name the 6 steps of naive RAG and what each produces.
2. Dense vs sparse retrieval — when does BM25 beat embeddings?
3. What does a cross-encoder do that a bi-encoder can't, and why only on the top-K?
4. Local vs global queries in GraphRAG — give one example of each.
5. CRAG vs Self-RAG in one sentence each.
6. A legal team needs exact clause numbers *and* semantic search. Which retrieval setup?
7. Which RAGAS metric drops if the retriever misses a needed chunk? Which drops if the LLM invents a fact?
8. Group the RAGAS metrics: which two grade the retriever and which two grade the generator?
9. An answer has 5 claims; 4 are found in the retrieved context. What is the faithfulness? If the answer is factually correct but the retrieved chunks were irrelevant, what happens to faithfulness, and what does that tell you?
10. In the six-document demo, why does naive RAG fail on "What are the main themes across these documents?" while graph RAG succeeds?
11. In the agentic RAG code, list the steps from `route_question` to `check_grounded`. Why must `rewrite_query` have a maximum number of tries?
