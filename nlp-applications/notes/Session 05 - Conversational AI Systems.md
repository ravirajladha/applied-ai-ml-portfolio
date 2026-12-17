# Session 5 — Conversational AI Systems

**Slides:** `materials/lecture-slides/Slides from Taxila/NLP Applications Session 5- Conversational AI Systems.pdf`
**Transcripts:**
- `transcript/Class 6 (05-Dec) - Conversational AI - Prof. Chetana Gavankar.docx` (whole class)
- `transcript/Class 7 (12-Dec) - Slot Error Rate and Sentiment Analysis - Prof. Chetana Gavankar.docx` (first ~20 min only: slot error rate, tech stack, observability)

**Textbook:** Jurafsky & Martin (3rd ed.), **Chapter 15/26 — Chatbots & Dialogue Systems**
**Further reading:** McTear, *Conversational AI* (2020); Rasa docs

> **One-line idea:** a chatbot is three jobs glued together — **understand** what the user said (NLU), **decide** what to do next (Dialogue Manager), **say** it back (NLG). Over 60 years each job moved from hand-written rules → statistics → neural nets → one LLM that does all three → an **agent** that can also *act* (book, refund, update records).

> **The professor's big message:** the *technique* keeps changing (rules → IR → LLM → agents → "skills" tomorrow), but the *job* stays the same: understand the user, remember the conversation, reply like a human. And in industry you don't pick the fanciest technique — you pick the **cheapest one that does the job**, and usually mix several (hybrid).

---

## What the professor stressed / exam hints

- **Mid-sem structure (announced in Class 6):** about **6 questions × ~5 marks**, roughly **one question per application** — spell check, grammar check, question answering / RAG, conversational AI, sentiment analysis, etc. Closed book. The detailed structure and last year's sample paper go up on the eLearn portal (this year's paper will *not* be the same, the content was updated).
- In Class 7 she said the recap session will show **which module has what weightage and where to expect mathematical problems** — expect **numericals on evaluation measures** (e.g. **slot error rate** here; precision/recall/MRR-type measures from QA).
- **The three building blocks — NLU, Dialogue Management, NLG** — she called these "extremely critical" for *every* conversational system, whatever the technique. Know what each does and how each approach (rule / IR / ML / DL / LLM / agentic) implements it (§4, §4.1).
- **Know when to use which approach** — the "which technique would you choose for this requirement?" call is what an AI engineer is paid for. Think: cost, number of users, language, need for predictability, need to *act* (§1.2).
- **Rule-based is still used** in banking/finance/medical FAQs because it is **deterministic** (same input → same output, no hallucination).
- **Hybrid tiered architecture** — cheap tiers first (rules, cache/IR), expensive tiers (LLM, agents) last (§1.3).
- **LLMs are stateless** — the *application* stores memory, not the model (§3.5).
- **Dialogue acts (C-D-C-A)** and the **challenges** (grounding, structure, clarification, inference) — still open problems since ELIZA.
- **Slot error rate** — she finished the topic with this calculation in Class 7 (§8).
- **Guardrails are needed at every step** (input, dialogue manager/tools, output) — full module comes post mid-sem.
- Research-paper references at the end of the slides are **not required for the mid-sem** (said in Class 7).

---

## 1. Kinds of assistants and approaches

### 1.1 Levels of assistants (with the professor's examples)
Assistant maturity ladder (same as Session 1): FAQ → Notification → Contextual → Personalized → Autonomous organisation of assistants.

| Level | What it does | Class example |
|---|---|---|
| **Notification assistant** | Pushes a message when something happens | Bank / UPI sends "₹X debited" the moment a payment happens |
| **FAQ assistant** | Answers a fixed set of common questions | Bank website bot; a university bot answering "fees? duration? specialisations?" |
| **Contextual assistant** | Uses the conversation and user context | Smart-speaker assistants; a shopping site giving a 10-year customer extra offers |
| **Personalized assistant** | Tailored to *one* user's own data and full history | Assistant that knows only your data |
| **Autonomous (multi-agent)** | Agents talk to each other *and take actions* | Marketing agent asks HR agent "do we have people with these skills?", HR agent checks, insurance/claims agents linked in |

Why it matters: a **notification or FAQ bot does not need an expensive LLM agent**. Every LLM call costs money per **token** (a token = a word-piece the model reads/writes). At Amazon scale (millions of users a day) that cost explodes. Privacy, guardrails and **prompt injection** (a user sneaking instructions into the prompt to make the bot misbehave) must be considered at every level.

### 1.2 The five approaches — and when industry uses each
| Approach | Summary | Real-world use |
|---|---|---|
| Rule-based | Fixed rules, decision trees, predictable replies | IVR phone menus, banking/telecom FAQ bots, HR onboarding |
| IR-based | Retrieve best-matching reply from a knowledge base (keywords or vectors) | Enterprise FAQ search, airline/telecom bots, govt portals |
| Deep learning (pre-LLM) | Seq2Seq / early transformers generate replies | Smart reply, domain assistants |
| LLM-based | Large pretrained models with reasoning and context | Advanced chatbots, coding assistants, enterprise RAG |
| Agentic AI | LLM + tools + memory, multi-step planning and execution | Travel booking, finance bots, service copilots, DevOps agents |

What the professor added:
- **Rule-based** — still very popular in **finance and medical**. Experts at large banks told her they need **predictable, responsible** answers with data security. Rules are **deterministic** (no probability, no hallucination). Even big fancy systems use plain rules for **greetings** ("hi" → "hello"). Example: a phone menu "press 1 to approve leave, 2 to reject" — simple but effective.
- **IR-based** — RAG grew out of IR. Popular on **government portals**, e.g. "How do I fill the scholarship form? Which documents are needed?" — often in **Indian languages** (needs training text in that language; groups like AI4Bharat / BharatGen work on this). Almost zero cost.
- **Deep learning / IR / LLM / agentic are all data-driven, so they scale** to many users better than hand-written rules.
- **LLM-based** — powerful but **hallucinates** (makes up confident wrong answers); RAG is added to reduce that. LLM + RAG is "more than enough" for most industry apps. About **80% of industry projects** use RAG for conversational systems (e.g. HR-policy bots).
- **Agentic** — the most powerful and the most expensive (she said multi-agent can cost **3x–10x**). Use it only when the task is unclear/ambiguous, needs external tools, and must **perform an action**. Always think of **ROI** (return on investment).
- How to choose: look at **how many users, what kind of users, which language, how much predictability, does it need to act** — then decide.

QA vs conversational AI: QA is narrow (one factual question, stateless); conversational AI is broad (dialogue, intent, emotion, context, stateful). See Session 4 §1. A conversational system *contains* QA ability, but using it for a one-question-one-answer FAQ is overkill.

**An LLM is not a chatbot.** An LLM (e.g. Llama, Qwen) is only a model trained to **predict the next token**. The chat product you use, or a bank's website bot, is a whole **application** built around one or more models: rules, RAG, memory, tool calling, maybe multi-agent with **MCP** (Model Context Protocol, a standard way to plug tools into a model) and **A2A** (agent-to-agent protocol). Companies don't disclose the exact design, but it's always a *system*, the model being one part.

Industry often uses a **small language model (SLM)** or **edge model** (small enough to run on a phone/device) instead of a huge LLM — cheaper, and many come with **open weights** (trained weights you can download and fine-tune, e.g. Qwen, DeepSeek).

### 1.3 Hybrid tiered architecture (drawn in class)
Analogy: a hospital reception. The receptionist answers "where is the toilet?" herself, sends routine cases to a nurse, and only sends complex cases to the expensive specialist.

```
User prompt
   │
   ▼
Small router model (SLM / edge model) — "what kind of query is this?"
   ├── greeting / menu / authentication  → Rule-based tier     (≈ zero cost)
   ├── frequently asked question          → Semantic cache / IR (≈ zero cost)
   ├── needs knowledge / reasoning        → LLM + RAG           (costly)
   └── ambiguous, needs tools / actions   → Agent(s)            (most costly — last resort)
```
- The rule tier also handles **access control** ("is this user allowed to see this database?") — fixed rules, no need to ask an LLM.
- **Semantic cache** = store answers to past questions; if a new question *means* the same thing, reuse the answer.
- Most mature enterprises build their bots in tiers like this.

Examples of dialogue agents: Siri, Alexa, Cortana, Google Assistant; in-car assistants; sales/insurance bots; mental-health bots; lawyer bots; social chit-chat bots. Multimodal (speech, image, video) is growing fast in every sector — law, health, finance.

---

## 2. What makes conversation hard (linguistics part — exam favourite)

The professor: **the quality of a conversational system is decided first by how well it understands what the user is trying to say.** That is the first and most critical step.

### 2.1 Context in assistants
- **Coreference** = working out which earlier thing a word refers to. "Book a table at Il Fornaio at 7 with my mom." → "Also send **her** an email reminder." (*her* = mom)
- **Ambiguity** = a word with several meanings. "Bank" = money bank or river bank. In "book a table", *book* is a verb (reserve), and *table* is a restaurant table, not a timetable.
- **Clarification questions:** "Chicago pizza" → "Did you mean pizza restaurants in Chicago or Chicago-style pizza?" Class analogy: "Bombay pav bhaji" or "Bangalore Iyengar bakery" — is the user asking about the *city*, or the *style of food* that is sold in Pune too?
- **Pre-processing** (spell check, grammar check, cleaning) is done *before* the LLM even in modern systems, because **tokens are expensive**. Rules can also cap how many tokens a request may use.

### 2.2 Turns
A dialogue is a **sequence of turns** (one speaker's contribution). Systems must know when the user's turn has ended. Multiple turns are what separate conversational AI from QA. You don't know in advance how many turns there will be — it ends when the user says bye, closes the window, or the token budget runs out.

### 2.3 Speech acts / dialogue acts — what a turn *does*
| Type | Meaning | Examples |
|---|---|---|
| **Constatives** | State something about the world | answering, claiming, confirming, denying, disagreeing |
| **Directives** | Try to get the listener to do something | asking, advising, ordering, requesting, inviting, forbidding |
| **Commissives** | Commit the speaker to a future action | promising, planning, vowing, betting, opposing |
| **Acknowledgments** | Express attitude toward the listener | apologising, greeting, thanking, accepting thanks |

Memory trick: **C-D-C-A** — say it, ask it, promise it, thank it.

Professor's points:
- **Both sides** use these acts. In the slide's dialogue, C1 = the customer/user, A1 = the system. The system can also ask, acknowledge, apologise, even disagree — that is what makes it sound human.
- The act type can drive **routing**: a constative (stating/confirming) may go one way; a directive ("write an email", "book this") may need a tool.

### 2.4 Challenges of dialogue systems
These are **still open problems** — present since ELIZA in the 1960s and not fully solved by agentic AI, because LLMs are **probabilistic** (they predict from training data; they don't have a human brain). Good research/PhD topics, she said.
- **Grounding** — signalling "I understood you" ("OK", "Got it, Seattle"). Without it users don't know if the system heard them. More broadly, the system's answers must be anchored to what the user actually meant and to real facts. RAG helps, but RAG can return **noisy chunks**, and wrong context → wrong answer.
- **Dialogue structure / adjacency pairs** — some turns come in pairs: QUESTION → ANSWER, PROPOSAL → ACCEPT/REJECT, COMPLIMENT → DOWNPLAYER ("Nice jacket!" → "Oh, this old thing?"). First pair part sets up an expectation for the second. Today, **structured JSON** output helps: tools get a fixed input/output format (tool calling is basically function calling).
- **Sub-dialogues / clarification** — a mini conversation inserted between request and response: "What do you have going to UNKNOWN WORD on the 5th?" → "Let's see, going *where* on the 5th?" Don't overdo it: if the user already gave source and destination and the bot asks again, **the user gets irritated and leaves**.
- **Inference** — users don't always answer directly. Agent: "What day in May did you want to travel?" Client: "I need to be there for a meeting from the 12th to the 15th." The system must *infer* it should fly **on or before the 12th** and return **on or after the 15th**. LLMs reason better now, but it's still not 100%.

---

## 3. History and architectures

Timeline: **ELIZA (1966, pattern matching) → 1990s–2000s statistical dialogue → 2010s deep learning & seq2seq → 2020+ transformers, LLMs, agentic AI.**

Why study history? Today's tools will be "history" in 10 years, but the concepts stay: hallucination will still happen, human-in-the-loop will still be needed, cost will still matter.

Architectures:
- **Rule-based** — pattern → action rules (ELIZA)
- **Corpus-based** — learn from conversation data: IR, neural encoder-decoder, transformers/LLMs, agentic AI

### 3.1 ELIZA (Weizenbaum, 1966)
- Pretended to be a Rogerian therapist using keyword patterns and reflection: "My boyfriend made me come here." → "YOUR BOYFRIEND MADE YOU COME HERE". "I'm depressed" → "I AM SORRY TO HEAR YOU ARE DEPRESSED". Mentions "father" → "WHO ELSE IN YOUR FAMILY…".
- Built with depressed patients in mind: people who couldn't open up to other humans could talk freely without feeling **judged**. Its replies looked surprisingly natural, so patients were comfortable — until the rules ran out.
- No understanding at all — yet people confided in it (and the privacy worry started here).

### 3.2 Woebot (2017)
- Delivers Cognitive Behaviour Therapy via short daily chats; a small decision tree of language + menu responses ("How are you feeling?"). Added an **emotional vocabulary / knowledge base** on top of the ELIZA-style idea.
- 2-week randomised trial: reduced depression symptoms, not anxiety.

### 3.3 Rule-based demo — NLTK
`nltk.chat` provides a `Chat` class (pairs of regex pattern → responses) and **reflections** (a dictionary that swaps "I am" ↔ "you are", "my" ↔ "your", so replies sound natural).
- **Regex** (regular expression) = a text pattern like `my name is (.*)` that matches many sentences.
- With just **10–15 rules** she built a decent multi-turn bot in about 10 minutes (e.g. "is it raining in Pune?" and follow-ups).
- Rules can be complex, but the system is still **deterministic** — the developer wrote every reply; nothing is generated from training data.
- Modern trick: ask an LLM to **generate the rules** from a corpus, store them, then run the cheap rule-based bot without the LLM.

### 3.4 IR-based chatbots
- Idea: mine a big corpus of human conversations (Twitter/Weibo, movie scripts, blogs, social posts, Cleverbot logs) and reuse replies. Here **"training data" just means this corpus of text/dialogues** the bot searches — the bigger and cleaner, the better the bot.
- **Two designs:**
  1. Find the corpus turn **t** most similar to the user's turn q (TF-IDF / cosine), then return **the reply that followed t**. q = "do you like Doctor Who" → t = "do you like Doctor Strangelove" → reply "Yes, so funny".
  2. Return the most similar turn **t itself**.
- **TF-IDF** = word-importance score (frequent in this text, rare elsewhere). **Cosine similarity** = how much two vectors point the same way (1 = same meaning/words). You can match on **exact words** (TF-IDF, **BM25** — an improved keyword-ranking formula) or on **dense embeddings** (vectors capturing meaning). Both are valid IR.
- Can also use non-dialogue text (Wikipedia; COBOT even used odd sources).
- Weakness (Cleverbot transcript): no consistent identity or memory — "My name is Jason" then "Stephanie IS my real name".
- It does not *make up* words (replies come from the corpus), but it can still return a **wrong or unrelated** reply — quality depends entirely on the corpus.
- **No LLM → it cannot ask clarification questions** on its own; the user can ask follow-ups, but the bot just searches again. Fine for simple FAQ, not for complex conversations.
- **IR bot vs RAG:** both retrieve similar text. IR **returns the retrieved text as the answer**. RAG **appends it as context to the prompt and lets an LLM write** a human-like answer. IR costs almost nothing; RAG pays for LLM tokens.
- Demo: scrape a web page about chatbots and answer questions from its text.

### 3.5 Memory: LLMs are stateless
- **Stateless** = remembers nothing between calls. The LLM itself stores nothing; its only job is to generate tokens.
- Chat apps "remember" because the **application** stores your conversation on its servers and sends the history back with each new message:
  - **Short-term memory** = the context window (like RAM). When it fills up (e.g. a free-tier token limit), old turns are **truncated**, **summarised**, or dropped, keeping the recent ones.
  - **Long-term memory** = a database (vector store like Chroma/Pinecone/Qdrant, or SQL), stored as text or embeddings. Agents also use **episodic** memory (past events) and **procedural** memory (how to do tasks).
- The same trick works for an IR bot: store each user's history in a DB and use it.
- (Side note from class: all this stored data and traffic is part of why data centres have big carbon and water footprints.)

---

## 4. Components of a conversational system

Analogy: a restaurant waiter. **Listen** to the order (NLU), **check** what's missing and what the kitchen can do (Dialogue Manager), **speak** back politely (NLG).

From an older research-paper diagram, but **still valid for every approach**. Often a **speech recogniser** sits in front (e.g. **Whisper**, open-source, handles background noise and accents) turning voice into text. About **80% of industry apps take speech in and give speech out**.

| NLU — understand | Dialogue Management — decide | NLG — respond |
|---|---|---|
| **Intent classification** (what the user wants) | **Dialogue state tracking** (what we know so far: filled slots, goal) | Template-based generation |
| **Slot filling** (the details: city, date, amount) | **Policy** (rule-based or neural: what action next) | Neural text generation |
| NER | Context window management | Persona & tone consistency |
| Semantic parsing | Multi-turn coherence | Fluency & coherence scoring |
| Coreference resolution | Clarification strategies | Multimodal output |
| Sentiment & tone detection | | |

Vocabulary (she said "you should know these terms"):
- **Utterance** — what the user says (speech or text).
- **Intent** — what the user wants (summarise a paper, write code, book a ticket, ask about a medicine…).
- **Entity / slot** — think **key → value**: the *slot* is the key (`from_city`), the *entity* is the value (`Hyderabad`). For a university bot, slots might be programme name, duration, fees.
- **State** — what's known and what's still missing, plus backend checks (are seats available on that date?).

What each block does, per the professor:
- **NLU** — find intent and slots; may use NER, coreference ("my mom"), semantic parsing, sentiment (is the user in distress?). Rule-based: hand-written rules for a limited set of intents. IR: look at the corpus for likely intents. LLM: infers intent and fills slots automatically.
- **Dialogue manager** — tracks history and state, decides what's missing, asks the follow-up, and **avoids re-asking** something the user already said 4 turns ago (**multi-turn coherence**). In rule-based: "booking needs source, destination, time — if missing, ask". In many real systems the DM is plain **developer-written Python flow**.
- **NLG** — say the answer the way the user asked. Rule-based uses **templates**: "Your ticket has been booked from {source} to {destination}". Neural/LLM generates free text; multimodal models can output images or audio.
- You can use **one model for all three**, or a separate small model for each, or domain models (maths, legal, medical, finance).

Example: "Book a flight to Paris on Friday" → intent = `book_flight`, slots = {destination: Paris, date: Friday, origin: ?} → DM sees origin missing → NLG: "Where are you flying from?"

**The machine doesn't "understand" `book_ticket`.** An intent name is just a **label** that routes to a piece of code or tool. You could name it `xyz` and it would work the same. In a rule-based system **you must list every intent** your app supports (book / cancel / view ticket / show options). With an LLM, it maps the user's words to the best-matching tool — but only among the tools you described.

**Hybrid approach:** rule-based precision + neural flexibility = enterprise-ready.

### 4.1 How each approach handles each component
| Approach | NLU | NLG | Dialogue management | Examples |
|---|---|---|---|---|
| **Rule-based / FSM** | Regex, if-else | Fixed templates | Hard-coded flowcharts / state machines | IVR, ELIZA, FAQ scripts |
| **Statistical ML** | SVM, CRF, HMM for intent & slots (needs labelled data) | Templates + statistical ranking | Probabilistic policies (**POMDPs**) | Early Dialogflow, Watson, telecom NLU |
| **Deep learning** | Neural intent classifiers, **BiLSTM-CRF** slot tagging | Seq2Seq | Policy networks (supervised or RL) | Early Alexa Skills, Rasa DL, Siri NLU |
| **LLM-based** | Implicit via prompts / in-context learning, zero-shot | Free-form, high quality, style-controllable | LLM predicts next action; no fixed flow | LLM chat assistants, support bots |
| **Agentic** | LLM extracts intents/slots as structured JSON for tools | Adapts after tool actions | **Thought → Action → Observation** loops, memory | Workflow bots, travel/finance/HR assistants |

- **Rule-based:** zero training data, literally zero cost, deterministic; but templates give no variety.
- **Statistical ML:** intent detection is a **multi-class classification** problem (check flight? calculate fare? …) — needs **labelled** training data. Rasa was very popular here; largely replaced by LLMs now.
- **CRF (Conditional Random Field)** — a sequence tagger that labels each word (e.g. B-CITY, I-CITY, O) considering neighbouring labels.
- **POMDP** — a planning model for when the system is *unsure* what the user said; it keeps a probability over possible states.

---

## 5. LLM-based conversational AI

| Building block | Key pieces |
|---|---|
| Transformer architecture | Self-attention, multi-head attention, positional encoding, feed-forward, layer norm |
| Pre-training | Causal LM (predict next word — GPT), masked LM (fill the blank — BERT), instruction tuning (SFT), RLHF & DPO alignment, Constitutional AI |
| Prompt engineering | Zero/few-shot, Chain-of-Thought, Tree-of-Thought, ReAct, system/user/assistant roles |
| Fine-tuning | Full fine-tuning, LoRA & QLoRA (PEFT), adapter layers, SFT, DPO |

Popular models (slide): GPT-4o, Gemini and other commercial models (closed); LLaMA 3.x (8B–405B), Mistral/Mixtral (MoE = Mixture of Experts, only part of the network runs per token) (open).

**LoRA in one picture (professor's explanation):** fine-tuning = adjusting a model's weights for your domain. Updating all billions of weights needs huge GPUs. **LoRA (Low-Rank Adapters)** learns a small update instead: rather than a 100×100 matrix (10,000 numbers), learn a 100×3 and a 3×100 matrix (600 numbers) whose product approximates it. Far fewer calculations, same idea. It still needs some GPU, which is why many companies prefer **RAG over their own documents** instead of fine-tuning.

**Settings that matter in production (from the demo):**
- **Temperature** — a randomness knob. **0 = same answer every time** (use for bookings, banking, anything non-creative). Higher = more creative/varied (stories, poems).
- **Structured JSON output** — ask the LLM to return only a JSON object like `{"intent": "book_ticket", "from": ..., "to": ..., "date": ...}`. The user can write the date any way ("6th December", "6/12"); the JSON step converts it into the exact format the booking tool expects.

### 5.1 RAG for conversation
Documents → chunk/parse → embedding model → vector store → retriever → LLM + context.
- Retrieval: dense, sparse (BM25), hybrid, cross-encoder reranking, **contextual compression** (trim retrieved text to the relevant bits), **parent-child chunking** (search small chunks, return their bigger parent for context).
- Vector DBs: Pinecone (managed), Weaviate (hybrid native), Chroma (local dev), pgvector (Postgres), Qdrant (Rust, fast), FAISS (in-memory).
- Advanced patterns: **HyDE**, **RAPTOR** (tree of recursive summaries), Self-RAG, Graph RAG, Agentic RAG, multi-hop chains. (Covered in the QA/RAG sessions; she shared an HTML comparing naive RAG, Graph RAG and Agentic RAG.)

### 5.2 Agentic AI for conversation
Loop: **Observe → Reason → Plan → Act → Evaluate.**
- **Tools / function calling:** APIs, web search, code, calculator, DB, file I/O; structured output validation; **MCP** integration.
  - Plain LLM *workflow* (no agent): the **developer** writes code that calls the right tool for each intent.
  - **Agent**: you only give each tool's **name + description**; the LLM picks the right tool from the user's words. It can **only** use tools you listed — so list every action the system should be able to take.
  - Plain LLMs can also be hooked to tools, but agents **perform actions** (actually book the flight), not just give information.
- **Memory:** short-term (context window), long-term (vector DB), episodic (past events) & semantic (facts), session persistence.
- **Multi-agent:** supervisor → worker hierarchy, parallel tasks, LangGraph / AutoGen / CrewAI / Swarm, error recovery & retry.
- **Planning:** ReAct (reasoning + acting — "chain-of-thought in a loop"), Tree-of-Thought, MCTS-based planning, reflection & self-correction.

### 5.3 Hybrid production architecture (layers, top to bottom)
1. **User interface** — chat UI, voice, REST API, SDK, omnichannel
2. **Orchestration** — LangChain, LangGraph, LlamaIndex, Semantic Kernel, custom router
3. **Hybrid reasoning core** — LLM + RAG pipeline + agentic planner
4. **Memory & context** — context window, vector DB, session state store
5. **Tools & integrations** — web search, DBs, APIs, code execution
6. **Knowledge & data** — vector store, document DB, graph DB, structured sources

She noted this same tech stack is used for most NLP applications (QA too), not just conversational AI.

---

## 6. Comparison of approaches (likely exam table)
| Approach | Architecture | Pros | Cons | Best for |
|---|---|---|---|---|
| Rule-based | Decision trees, flowcharts | Easy, predictable | Not scalable, poor with ambiguity | Simple FAQ, IVR |
| Slot-filling (modular) | NLU → DM → NLG | Structured, good for defined tasks | Weak on context, needs labelled data | Food ordering, travel booking |
| End-to-end neural | Seq2Seq / transformer | Learns dialogue patterns, fluid | Data hungry, poor control/explainability | Open-domain chat, companions |
| Retrieval-based | Query → similarity → predefined reply | Fast, grounded | Limited to existing replies | Helpdesk, FAQ |
| LLM-based | Prompted foundation model | Flexible, few-shot | Costly, hallucinates, lacks structure | Virtual agents, support bots |
| Hybrid (LLM + rules/APIs) | LLM + DM + tools | Best of both, robust | Complex to design & integrate | Enterprise assistants, copilots |

Cost ladder to remember (from the enterprise document she showed): **rules ≈ 0 → IR / semantic cache ≈ 0 → LLM (+RAG) costly → agents most costly.**

---

## 7. State of the art (2026) and open challenges

Trends: **agentic assistants** that complete tasks; **real-time speech-to-speech** voice (~300 ms latency, barge-in = user can interrupt) replacing IVR menus; **multimodal** (see the user's screen/images); **grounded knowledge + persistent memory**; interoperable tools via **MCP** and **A2A** (agent-to-agent protocol); **trust & governance** (guardrails, AI-disclosure rules like the EU AI Act, human hand-off).

Numbers quoted: market ~$15B (2024) → ~$41B by 2030; Gartner: agentic AI to resolve 80% of common service issues by 2029; 79% of consumers want a human option.

Open challenges: hallucination (→ grounding, citations, abstaining), latency & cost (voice needs fast turns), **agent security** (prompt injection, data leakage, unsafe tool use → least privilege, sandboxing), privacy & regulation, evaluating multi-turn agents end to end, trust & hand-off with full context.

---

## 8. Evaluation

Tools: **RAGAS** (RAG), **LangSmith** (tracing/eval for LangChain), **TruLens** (feedback functions), **Promptfoo** (red-teaming, prompt regression tests), **OpenAI Evals**, human eval (Likert, A/B tests).
Metric groups: RAG metrics (faithfulness, relevancy, context P/R — covered in the QA session); LLM quality (BLEU/ROUGE, BERTScore, **perplexity** = how "surprised" the model is by text — lower is better, hallucination rate); conversational (turn-level coherence, **task success rate**, CSAT, dialogue-act accuracy).

### Classic task-oriented metrics (with worked example)
- **NLU:**
  - **Slot Error Rate** = (inserted + deleted + substituted slots) / total reference slots. Most important — slot errors drive dialogue quality.
    - **Substituted** = slot found but wrong value. **Deleted** = slot missed. **Inserted** = system invented a slot that wasn't there. **Reference slots** = the correct slots a human would mark.
    - In class she phrased it simply as "out of the slots the system detected, how many are wrong". In the standard example both counts are 3, so the answer is the same — but use the textbook formula (divide by the **reference** slots).
  - **Intent accuracy** — was the right intent detected?
- **Dialogue manager:** state-tracking accuracy; **task success** (end-to-end).

Example: "Make an appointment with Chris at 10:30 in Gates 104"
| Slot | System filled |
|---|---|
| PERSON | Chris ✓ |
| TIME | 11:30 a.m. ✗ (should be 10:30) |
| ROOM | Gates 104 ✓ |

Step by step:
1. Reference slots = PERSON, TIME, ROOM → **3**.
2. Compare each: PERSON correct, ROOM correct, TIME has the wrong value → **1 substitution**, 0 deletions, 0 insertions.
3. SER = (0 + 0 + 1) / 3 = **1/3 ≈ 0.33 (33%)**.
4. **Task success** = was the right meeting actually on the calendar at the end? (Here: no — wrong time.) One wrong slot is enough to fail the task.

More practice: 4 reference slots, system substitutes 1, misses 1, and adds 1 extra → SER = (1+1+1)/4 = **3/4 = 0.75**. Note SER can go **above 1** if the system inserts many junk slots.

### Observability — watching the bot in production (Class 7)
- **Observability** = logging and monitoring a running system so you can see *what happened inside* each request.
- Tools: **LangSmith**, **Datadog**, **Arize** (Arize AI / Arize Phoenix), **OpenTelemetry** (free, open source), plus W&B, Prometheus + Grafana.
- What they give you: **traces** (follow one request through orchestrator → agent → tool), **latency** of each bot/agent, and **failure analysis** — did the request fail at the orchestrator level or at the agent level? Dashboards/graphs show which component is the problem.
- A student uses Arize at work exactly for this: logging chatbot traffic and tracking requests from the orchestrator to each agent. Arize is paid; some alternatives are open source.

### Design
**User-centred design:** (1) study the user and the task, (2) iteratively test designs with real users (e.g. Wizard-of-Oz: a hidden human plays the bot).

---

## 9. Ethics, privacy and guardrails
- **Bias:** models copy the bias in training data. **Microsoft Tay** (Twitter, 2016) learned from users and started posting slurs and conspiracy theories — pulled after **16 hours**.
- Henderson et al. (2017): standard dialogue datasets (Twitter, Reddit, movie dialogs) contain hate speech and bias, which appears in bot output too.
- **Gender stereotypes:** assistants overwhelmingly given female names → "female servant" stereotype.
- **Privacy:** bots may record sensitive data (overheard passwords) which can end up in training data — a worry since ELIZA. (She noted she shouldn't have uploaded her own conference photo in the multimodal demo — a real data-security slip.)
- **Guardrails** = safety checks around the model. Needed **at every step**:
  - **Input / NLU:** block prompt injection, e.g. a user trying to see someone else's bank balance; authentication.
  - **Dialogue manager / tools:** only authorised users reach company data (e.g. HR head vs. solution architect see different data; an ex-employee can't get in).
  - **Output / NLG:** no hate speech, no leaking of **PII** (personally identifiable information).
  - Guardrails are mostly **rule-based** (you want them deterministic), but can also be agentic. Trade-off: every check adds **latency** and cost.
  - Data sovereignty: enterprises use **paid enterprise versions** or self-hosted open models trained on their own data so data stays inside; finance and medical have strict rules (e.g. **HIPAA** for US health data). There is always some risk.
  - Full guardrails module (with implementations) comes **post mid-sem**, together with machine translation.

## 10. Production tech stack
| Orchestration | Deployment | Observability | Guardrails |
|---|---|---|---|
| LangChain/LangGraph, LlamaIndex, Haystack, Semantic Kernel, CrewAI/AutoGen | Azure OpenAI, AWS Bedrock, Vertex AI, HF Endpoints, **vLLM** (self-hosted) | LangSmith, W&B, Prometheus+Grafana, Datadog, Arize Phoenix | NeMo Guardrails, Guardrails AI, Lakera, Azure Content Safety, **Presidio** (PII detection) |

- **Orchestration** = the glue that passes a request between components (router → rule tier / RAG / agents). CrewAI and AutoGen are open-source options.
- Guardrail tools are ready-made APIs you embed — no need to write them from scratch.

MLOps: model versioning (DVC/MLflow), automated eval gates, blue-green deploys, feature flags, A/B tests, rollback. Scaling: Kubernetes autoscaling, **semantic caching** (Redis — reuse answers to similar questions), rate limiting, load balancing, streaming (SSE/WebSocket).

Typical industry recipe (Class 7): **hybrid system, RAG for grounding, LLM for the conversation**, plus the tools above.

## 11. Summary (slide's own)
1. Hybrid (LLM + RAG + agents) beats any single approach.
2. RAG is essential for knowledge-heavy domains.
3. Agentic patterns unlock multi-step workflows.
4. Evaluation (RAGAS, LangSmith, human) must be automated gates in CI/CD.
5. Production needs observability, guardrails, MLOps and scalable infra from day one.

---

## Demos shown in class

She said she showed about 8–10 notebooks plus an interactive HTML page (with a quiz); all are to be uploaded to eLearn.

1. **Rule-based chatbot (NLTK)** — `nltk.chat.util.Chat` with ~10–15 regex pattern → response pairs plus `reflections`. Handled greetings and multi-turn questions like "is it raining in Pune?". Point: deterministic, zero cost, built in minutes. (Shown in the previous class; not re-run.)
2. **IR-based chatbot (Wikipedia/web scraping)** — scrape a web page, split into sentences, vectorise with **TF-IDF**, answer by **cosine similarity** (scikit-learn). Point: returns existing text, no generation, no clarifying questions. Could be extended to dense embeddings + BM25 (hybrid) with LangChain.
3. **Enterprise hybrid architecture document** — a write-up of tiered production bots: rules (greetings, menu routing, authentication) and IR/semantic cache at ≈ zero cost, LLM and agent tiers at high cost.
4. **Interactive HTML walkthrough (rule vs retrieval vs LLM vs hybrid)** —
   - Rule-based bot as a **menu**: Book / Cancel / Status.
   - **NLU panel**: "Book two seats from Hyderabad to Chennai tomorrow" → tokens, entities (Hyderabad, Chennai, tomorrow, 2 seats), intent = `book_ticket`, slots filled.
   - Remove the destination → the panel shows the **missing slot** and the DM asks for it.
   - Multi-turn: "I want to go to Hyderabad", then "I want to go to Mumbai on 6th December" → intent kept, destination **updated** Hyderabad → Mumbai, but it still said **date missing** because the date format didn't match its rules. Lesson: this is why **structured JSON normalisation** matters.
   - Includes a quiz at the end.
5. **LLM without memory vs with memory** — without history: "My name is X and I live in Hyderabad" … "What is my name?" → the bot can't answer. With a `history` list appended to every call (optionally capped to the last N turns) → it answers correctly. Point: **LLMs are stateless; the app keeps memory**.
6. **Temperature demo** — temperature 0 → same answer every time (bookings); higher → creative variety (stories).
7. **JSON intent extraction + tool call** — the LLM does the **NLU** (returns `{intent, from, to, date}` as JSON), the **dialogue management** is ordinary Python code written by the developer, and the JSON is passed to a `book_ticket` / `cancel_ticket` tool. Used a **Groq** API key (Groq = a fast hosted service for running open LLMs; free key from their site).
8. **Agentic tool selection** — tools given only as name + description; the LLM chooses the tool from the user's message. Only listed tools can be used.
9. **Multimodal chatbot** — a multimodal LLM API given a photo plus a question ("what is this picture about?"), then a follow-up with a deliberate typo — it still answered correctly and kept context.
10. (Recap of earlier session) **RAG comparison HTML** — naive RAG vs Graph RAG vs Agentic RAG.

---

## Class Q&A

**Q: An FAQ bot — is that question answering or conversational AI?**
A: If it's one question → one answer with no follow-up turn, it's plain QA. If the user can ask follow-ups over several turns, it becomes conversational AI.

**Q: How can a rule-based system be conversational if rules are just fixed questions?**
A: Rules can be regexes and complex conditions, and they still run multi-turn dialogue (find intent, check what's missing, reply). What makes them rule-based is that a developer wrote every response — nothing is generated from training data — so they're deterministic.

**Q: For an IR bot, what does "training data" mean? I thought it just retrieves chunks.**
A: Correct — the "training data" is the corpus it retrieves from (movie dialogues, blogs, social media conversations, web pages). No LLM is involved, so cost is extremely low. The "Yes, so funny" reply to "Do you like Doctor Who?" is literally a turn that exists in that corpus.

**Q: Can an IR bot ask the user clarification questions?**
A: No. It can't generate new text, so it can't ask its own clarifying questions. The user can still ask follow-ups (it searches again), but quality is lower than an LLM. Good for simple FAQ, not complex conversations.

**Q: In traditional IR, how is the information stored — in a vector DB like RAG?**
A: Either. Store raw strings for exact keyword matching (BM25/TF-IDF) or store embeddings in a vector DB for semantic search — just like RAG, minus the LLM.

**Q: Without an LLM, how does an IR bot remember context over several turns?**
A: The same way LLM apps do — LLMs are stateless too. The app stores each user's history in short-term memory (like RAM / context window) or a long-term store (Chroma, Pinecone, Qdrant, SQL) as text or embeddings, and uses it on the next turn.

**Q: The intent is "book_ticket" — humans understand that, but how does the machine?**
A: It doesn't understand the words. The intent is only a label that routes to a tool or code path; you could call it anything. In rule-based systems you must define every intent your app supports. With an LLM, it maps the user's words to the best tool from the list you gave it — at a cost.

**Q: None of the three components (NLU, DM, NLG) enforce guardrails — where do they go?**
A: At every step: on input (prompt injection, authentication), at the dialogue manager / tool access (who may access which data), and on output (no hate speech, no PII). They're mostly rule-based because you want them deterministic. Organisations also control which models are allowed at all (enterprise versions, self-hosted open models). The cost is extra latency. Covered in a dedicated module post mid-sem.

**Q: Are LLMs the same as the chat systems we use?**
A: No. An LLM is trained only to predict the next token. A chat system is a full application around the model, with memory, retrieval, tools, rules and guardrails.

---

## Self-check questions
1. Classify each: "Thanks!", "I'll call you tomorrow", "Close the door", "It's raining." (speech acts)
2. What is an adjacency pair? Give two examples.
3. Explain the "meeting from the 12th to the 15th" inference problem.
4. Two IR-chatbot designs — what does each return for "do you like Doctor Who"?
5. In "Fly me to Delhi tomorrow morning", list the intent and slots.
6. Compute slot error rate if 4 reference slots, 1 substituted, 1 deleted. *(Answer: 2/4 = 0.5)*
7. Why was Tay a failure, and what design rule does it teach?
8. A bank wants a bot for greetings, balance FAQs, loan advice and actually transferring money. Which tier of a hybrid system handles each, and why not use an agent for everything?
9. An LLM chatbot forgets your name after one message. Why, and how do you fix it?
10. What's the difference between an IR-based chatbot and a RAG chatbot? Which one can ask clarification questions?
11. Name three places to put guardrails in a conversational system, with one example each.
