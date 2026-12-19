# Prerequisites: Transformers and LLM Basics (for NLP Apps + LLM Engineering)

> **Why this sheet exists:** Prof. Chetana said in NLP Apps Session 1 that she **assumes, and won't re-teach**, attention, self/cross-attention, transformers and contextual word embeddings. LLM Engineering Session 1 (Prof. Monali) starts straight at tokenization, embeddings, positional encoding and the LM head, and gives an "NLP Primer" deck for self-study. This sheet puts both sets of prerequisites in one place, short enough to print and revise in an hour.

**Sources:** LLM `materials/NLP_Primer_SelfStudy_llm.pptx`, LLM `CS-1 Intro to LLM.pptx`, NLP Apps Session 1 notes, Jurafsky & Martin Ch. 2, 7, 8, 9, Vaswani et al. 2017 (*Attention Is All You Need*).

| # | Topic | Needed most in |
|---|---|---|
| 1 | Text → numbers: tokens, vocabulary, embeddings, cosine | both |
| 2 | Language models, softmax, cross-entropy, perplexity | LLM (Session 1–2) |
| 3 | Why attention: RNN bottleneck | both |
| 4 | Self-attention, Q/K/V, masking, multi-head, cross-attention | both (core) |
| 5 | The transformer block, positional encoding, LM head | LLM (Session 1, 4) |
| 6 | Encoder / decoder / encoder-decoder (BERT, GPT, T5) | both |
| 7 | Pre-training → fine-tuning → alignment, prompting | LLM (Session 2–3), NLP Apps (all apps) |
| 8 | Decoding: greedy, beam, temperature, top-k, top-p | LLM (Session 5) |
| 9 | Sentence embeddings and retrieval (for RAG) | NLP Apps (Session 3–4) |

---

## 1. Text → numbers

A model only does maths, so text must be turned into numbers in three steps: **cut it into tokens → give each token an ID → look the ID up in an embedding table**.

- **Corpus:** the big collection of text a model learns from (web pages, books, code).
- **Token:** the unit the model reads. Today it is usually a **subword**: common words stay whole, rare words are split. `unhappiness!` → `un` `happi` `ness` `!`.
- **Tokenization (BPE):** start from characters (or the 256 **bytes**, which is *byte-level BPE*), then repeatedly **merge the most frequent adjacent pair** into a new token, until the vocabulary is the size you want. Byte-level BPE never hits an unknown character, so there is **no OOV** (out-of-vocabulary) problem.
- **Vocabulary |V|:** the fixed list of tokens, each with an integer ID (GPT-2: ~50k, Llama 3: ~128k). Fixed once the tokenizer is trained.
- **One-hot vector:** length |V|, all zeros except a 1 at the token's ID. Identifies the token but says nothing about meaning ("cat" and "dog" are as far apart as "cat" and "car").
- **Embedding:** a short dense vector (d = 768, 4096 …) per token, **learned** during training. Similar meanings end up close together. In code it is just a matrix **E (|V| × d)**, and "embedding a token" = **picking row ID** of E.

### Static vs contextual embeddings

| | Static (word2vec, GloVe) | Contextual (BERT, GPT, any transformer) |
|---|---|---|
| Vector per word | **one**, fixed | **different in every sentence** |
| "river **bank**" vs "**bank** loan" | same vector, meaning mixed up | two different vectors |
| Where it comes from | trained on co-occurrence counts / windows | output of the transformer layers |

> **Exam phrase:** a contextual embedding is the token's vector *after* attention has mixed in information from the surrounding words. That is exactly why "bank" gets two different vectors.

### Similarity: dot product and cosine

**cos θ = (a · b) / (|a| |b|)**, from −1 (opposite) through 0 (unrelated) to 1 (same direction). Cosine ignores length, so a long and a short document on the same topic still match.

**Worked example:** a = (1, 2, 2), b = (2, 1, 2), c = (−2, 0, 1).
- a · b = 2 + 2 + 4 = **8**, |a| = |b| = √9 = **3**, so cos(a, b) = 8 / 9 = **0.89** (very similar).
- a · c = −2 + 0 + 2 = **0**, so cos(a, c) = **0** (unrelated, at 90°).

This same calculation is what a vector database does in RAG to find the chunks closest to your question.

---

## 2. Language models

A **language model (LM)** gives a probability to the **next token given the previous ones**: P(wₙ | w₁ … wₙ₋₁). Multiplying these gives the probability of a whole sentence (the **chain rule**). An LLM is just a very large neural LM.

**Old way: n-grams (count and divide).** Corpus: *"I like tea. I like coffee. I drink tea."*
- P(like | I) = count(I like) / count(I) = 2 / 3 = **0.67**
- P(drink | I) = 1 / 3 = **0.33**, P(tea | like) = 1 / 2 = **0.5**
- Problem: any pair never seen gets probability 0 (needs **smoothing**), and the model only sees 1–2 words back. Neural LMs fix both.

**Autoregressive generation:** predict a token → append it to the input → predict the next → … until an end token. That is why LLMs "type" one token at a time, and why the **context length** (max tokens it can look at) matters.

**Conditional generation:** almost any task can be phrased as next-word prediction. Sentiment = compare P("positive" | "The sentiment of 'I like it' is:") with P("negative" | …).

### Softmax: scores → probabilities

The model's last layer outputs one raw score (**logit**) per vocabulary token. **Softmax** turns them into probabilities that are positive and sum to 1: **p_i = e^(z_i) / Σ_j e^(z_j)**.

**Worked example:** logits z = (2.0, 1.0, 0.1) → e^z = (7.39, 2.72, 1.11), sum = 11.21 → **p = (0.66, 0.24, 0.10)**.

### Cross-entropy loss and perplexity

- **Training loss = cross-entropy = −log P(correct next token)**. If the model gives the right token 0.25, loss = −ln 0.25 = **1.39**. If it gives 0.9, loss = 0.11. Training pushes the probability of the true token up.
- **Perplexity = e^(average cross-entropy)**, read as "how many tokens the model is choosing between on average". Lower is better. If the true tokens got 0.5, 0.25, 0.125 → mean loss = 1.39 → **perplexity = 4**.

---

## 3. Why attention was invented

Before 2017, sequences were handled by **RNNs / LSTMs**: read one word at a time and carry a single **hidden state** forward.

- **Bottleneck:** in an RNN translator (seq2seq), the encoder squeezes the *whole* input sentence into one final vector, and the decoder must work only from that. Long sentences lose information.
- **Slow:** word 10 can't be processed until word 9 is done, so training can't run in parallel on a GPU.
- **Forgets far words:** information from 50 words back fades (vanishing gradients).

**Attention (Bahdanau 2014)** let the decoder look back at **all** encoder states and take a weighted average of the useful ones at each step. **The Transformer (2017)** went further: *drop the RNN completely* and use attention everywhere. Every token looks at every other token directly, all positions are computed **in parallel**, and distance no longer matters.

---

## 4. Self-attention (the core idea)

<div class="fig"><svg viewBox="0 0 720 150" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial" font-size="13">
<rect x="10" y="55" width="90" height="40" rx="8" fill="#dbeafe" stroke="#2563eb"/><text x="55" y="80" text-anchor="middle">token x</text>
<line x1="100" y1="75" x2="140" y2="30" stroke="#64748b"/><line x1="100" y1="75" x2="140" y2="75" stroke="#64748b"/><line x1="100" y1="75" x2="140" y2="120" stroke="#64748b"/>
<rect x="140" y="12" width="120" height="34" rx="8" fill="#ede9fe" stroke="#7c3aed"/><text x="200" y="34" text-anchor="middle">Q = x·W_Q</text>
<rect x="140" y="58" width="120" height="34" rx="8" fill="#ede9fe" stroke="#7c3aed"/><text x="200" y="80" text-anchor="middle">K = x·W_K</text>
<rect x="140" y="104" width="120" height="34" rx="8" fill="#ede9fe" stroke="#7c3aed"/><text x="200" y="126" text-anchor="middle">V = x·W_V</text>
<line x1="260" y1="29" x2="300" y2="55" stroke="#64748b"/><line x1="260" y1="75" x2="300" y2="62" stroke="#64748b"/>
<rect x="300" y="40" width="130" height="40" rx="8" fill="#fef3c7" stroke="#d97706"/><text x="365" y="58" text-anchor="middle">scores</text><text x="365" y="73" text-anchor="middle" font-size="11">Q·Kᵀ / √d</text>
<line x1="430" y1="60" x2="460" y2="60" stroke="#64748b"/>
<rect x="460" y="40" width="100" height="40" rx="8" fill="#fef3c7" stroke="#d97706"/><text x="510" y="58" text-anchor="middle">softmax</text><text x="510" y="73" text-anchor="middle" font-size="11">(+ mask)</text>
<line x1="560" y1="60" x2="595" y2="85" stroke="#64748b"/><line x1="260" y1="121" x2="595" y2="100" stroke="#64748b"/>
<rect x="595" y="72" width="115" height="40" rx="8" fill="#dcfce7" stroke="#16a34a"/><text x="652" y="90" text-anchor="middle">weights · V</text><text x="652" y="105" text-anchor="middle" font-size="11">= new vector</text>
</svg><figcaption>Self-attention for one head: every token makes a Query, Key and Value; scores decide how much of each Value to mix in.</figcaption></div>

Each token's embedding x is multiplied by three learned matrices to make three vectors:
- **Query (Q):** "what am I looking for?"
- **Key (K):** "what do I contain?" (the label other tokens match against)
- **Value (V):** "what I hand over if you pick me"

Library analogy: your **query** is the search you type, the **keys** are the book titles, the **values** are the books' contents. You get a blend of contents, weighted by how well each title matched.

**Attention(Q, K, V) = softmax(Q·Kᵀ / √d_k) · V**

1. **Score** every pair: query of token i · key of token j (dot product = similarity).
2. **Divide by √d_k** (d_k = size of the key vectors). Without it, scores grow with d, softmax becomes almost one-hot, and gradients vanish.
3. **Softmax** each row → attention weights that sum to 1.
4. **Weighted sum of V** → the token's new, *contextual* vector.

### Worked example (3 tokens, d_k = 2)

Q = K = [(1, 0), (0, 1), (1, 1)], V = [(1, 0), (0, 2), (1, 1)].

| | Scores Q·Kᵀ/√2 | Weights (softmax of row) | Output = weights · V |
|---|---|---|---|
| token 1 | (0.71, 0, 0.71) | (0.40, 0.20, 0.40) | (0.80, 0.80) |
| token 2 | (0, 0.71, 0.71) | (0.20, 0.40, 0.40) | (0.60, 1.20) |
| token 3 | (0.71, 0.71, 1.41) | (0.25, 0.25, 0.50) | (0.75, 1.00) |

Check row 1: 0.40·(1, 0) + 0.20·(0, 2) + 0.40·(1, 1) = (0.80, 0.80). ✓

### Causal mask (decoders like GPT)

When generating, token i must **not see the future** (tokens after it). Set the scores above the diagonal to **−∞** before softmax, so their weights become 0. Same example with the mask: token 1 → weights (1, 0, 0) → output (1, 0). Token 2 → (0.33, 0.67, 0) → output (0.33, 1.34). Token 3 is unchanged (it may see all three).

### Multi-head attention

Run **h** attention "heads" in parallel, each with its own W_Q, W_K, W_V and a smaller size d/h, then **concatenate** the outputs and multiply by W_O. Each head can learn a different relation (one tracks the subject of a verb, another nearby words, another coreference "it → the animal"). Cost is about the same as one big head.

### Self vs cross attention

| | Q from | K, V from | Used in |
|---|---|---|---|
| **Self-attention** | the same sequence | the same sequence | every encoder and decoder layer |
| **Cross-attention** | the decoder (output so far) | the **encoder** output (the input) | encoder-decoder models: translation, T5, summarization |

> **One line to remember:** attention = tokens talking to each other; the feed-forward layer = each token thinking on its own; the residual stream = each layer *adds* to the vector, never replaces it.

---

## 5. The transformer block

<div class="fig"><svg viewBox="0 0 720 120" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial" font-size="12.5">
<rect x="5" y="40" width="95" height="44" rx="8" fill="#dbeafe" stroke="#2563eb"/><text x="52" y="58" text-anchor="middle">token embed</text><text x="52" y="74" text-anchor="middle">+ position</text>
<line x1="100" y1="62" x2="125" y2="62" stroke="#64748b"/>
<rect x="125" y="10" width="420" height="104" rx="12" fill="none" stroke="#7c3aed" stroke-dasharray="5 4"/>
<text x="335" y="27" text-anchor="middle" fill="#7c3aed">× N blocks (12 in BERT-base, 32 in Llama-7B)</text>
<rect x="140" y="40" width="85" height="44" rx="8" fill="#f1f5f9" stroke="#64748b"/><text x="182" y="66" text-anchor="middle">LayerNorm</text>
<rect x="235" y="40" width="105" height="44" rx="8" fill="#ede9fe" stroke="#7c3aed"/><text x="287" y="58" text-anchor="middle">multi-head</text><text x="287" y="74" text-anchor="middle">attention</text>
<text x="352" y="67" text-anchor="middle" font-size="16">⊕</text>
<rect x="365" y="40" width="70" height="44" rx="8" fill="#f1f5f9" stroke="#64748b"/><text x="400" y="66" text-anchor="middle">LayerNorm</text>
<rect x="443" y="40" width="70" height="44" rx="8" fill="#dcfce7" stroke="#16a34a"/><text x="478" y="66" text-anchor="middle">FFN</text>
<text x="530" y="67" text-anchor="middle" font-size="16">⊕</text>
<line x1="545" y1="62" x2="570" y2="62" stroke="#64748b"/>
<rect x="570" y="40" width="145" height="44" rx="8" fill="#fef3c7" stroke="#d97706"/><text x="642" y="58" text-anchor="middle">LM head: × Eᵀ</text><text x="642" y="74" text-anchor="middle">→ softmax over |V|</text>
<text x="335" y="104" text-anchor="middle" font-size="11" fill="#475569">⊕ = residual: the block's input is added back to its output</text>
</svg><figcaption>A decoder-only (GPT-style) transformer: embed, N identical blocks, then the LM head picks the next token.</figcaption></div>

- **Positional encoding:** attention itself has **no sense of order** ("dog bites man" = "man bites dog" without it). So position information is added to each token embedding. Three kinds: **sinusoidal** (fixed sine/cosine waves, original Transformer), **learned** (a trainable table, GPT-2, BERT), **RoPE** (rotates Q and K by an angle that depends on position, Llama, Qwen; works better for long contexts).
- **Multi-head attention:** the mixing step from Section 4.
- **Feed-forward network (FFN):** two linear layers with a non-linearity (ReLU / GELU / SwiGLU) in between, applied to **each token separately**. Usually 4× wider than d. Holds most of the parameters, and much of the model's "knowledge".
- **Residual connection (⊕):** output = input + sublayer(input). Keeps gradients flowing through deep stacks.
- **LayerNorm:** rescales each token's vector to mean 0, variance 1, which keeps training stable. Modern models put it **before** each sublayer (*pre-norm*) and often use RMSNorm.
- **LM head (unembedding):** final vector × Eᵀ → one logit per vocabulary token → softmax → next-token probabilities. Eᵀ is often **tied** to the input embedding matrix E (saves parameters).

---

## 6. Three transformer families

| | Encoder-only | Decoder-only | Encoder-decoder |
|---|---|---|---|
| Examples | **BERT**, RoBERTa | **GPT**, Llama, Qwen, Claude | **T5**, BART, original Transformer |
| Attention | bidirectional (sees left + right) | **causal** (left only) | encoder bidirectional, decoder causal + **cross-attention** |
| Pre-training task | **MLM**: hide 15% of tokens, predict them | **CLM**: predict the next token | span corruption / denoising |
| Good at (**NLU vs NLG**) | understanding: classification, NER, embeddings, retrieval | generating: chat, code, everything via prompting | input → output text: translation, summarization |
| In NLP Apps | sentiment classifiers, NER, cross-encoder re-rankers | RAG answer generation, agents, chatbots | MT (Session on translation), summarizers |

**NLU** (understanding: labels, entities, intent) vs **NLG** (generating new text). Most of today's apps use a decoder-only LLM for NLG and small encoder models for the cheap NLU parts. That is the professor's "hybrid approach".

---

## 7. From pre-training to a useful assistant

1. **Pre-training:** next-token prediction (CLM) on trillions of tokens (Llama 3: ~15T). Gives a **base model** that continues text but doesn't follow instructions. **Scaling laws:** loss falls predictably as parameters, data and compute grow; Chinchilla's rule of thumb is **~20 tokens per parameter**.
2. **Continued pre-training (CPT) / domain adaptation:** more next-token training on domain text (medical, legal, your company's docs).
3. **Supervised fine-tuning (SFT) / instruction tuning:** train on (instruction, good answer) pairs → the model follows instructions.
4. **Preference alignment:** **RLHF** (train a reward model from human rankings, then optimise with PPO) or **DPO** (learn directly from chosen-vs-rejected pairs, no reward model). Makes answers helpful and safe.
5. **Parameter-efficient fine-tuning (PEFT):** **LoRA** freezes the big weight matrix W and learns a small low-rank update **ΔW = B·A** (rank r ≪ d), so you train ~1% of the parameters. **QLoRA** = LoRA on a 4-bit quantized base model, so it fits on one GPU.
6. **Prompting instead of training:** **zero-shot** (just ask), **few-shot / in-context learning** (show a few examples in the prompt), **chain-of-thought** (ask it to reason step by step). **RAG** = paste retrieved documents into the prompt so the model answers from them.

---

## 8. Decoding: choosing the next token

The model gives a probability for every token. How we pick one changes the output:

| Method | How | Effect |
|---|---|---|
| **Greedy** | always take the top token | deterministic, can repeat itself |
| **Beam search** (width k) | keep the k best partial sentences | good for translation, dull for chat |
| **Temperature T** | softmax(z / T) | T < 1 sharper (safer), T > 1 flatter (more creative) |
| **Top-k** | sample only from the k most likely | cuts off nonsense tail |
| **Top-p (nucleus)** | sample from the smallest set whose probabilities add up to ≥ p | adapts the cut-off to how sure the model is |

**Temperature on the softmax example:** logits (2.0, 1.0, 0.1) give (0.66, 0.24, 0.10) at T = 1, **(0.86, 0.12, 0.02)** at T = 0.5, and **(0.50, 0.30, 0.19)** at T = 2.

**Inference terms you will meet in LLM Engineering:** *prefill* (process the whole prompt at once) vs *decode* (one token at a time); the **KV cache** stores each past token's K and V so they aren't recomputed every step; **TTFT** (time to first token) and **tokens/second** are the two latency numbers; **quantization** (16-bit → 8/4-bit weights) cuts memory and cost.

---

## 9. Sentence embeddings and retrieval (the base of RAG)

- **Sentence embedding:** one vector for a whole sentence or chunk, usually the average (mean-pool) of a transformer's token vectors, trained so that similar meanings get high cosine similarity (Sentence-BERT, `all-MiniLM`, OpenAI / BGE embeddings).
- **Bi-encoder:** embed the query and every document **separately**, compare with cosine. Documents are embedded once and stored in a **vector database** (FAISS, Chroma, pgvector), so search is fast. Used for the first retrieval step.
- **Cross-encoder:** feed **query + document together** into one model that outputs a relevance score. Much more accurate, but must run once per pair, so it is used only to **re-rank** the top 20–100 results.
- **Sparse vs dense:** **BM25 / TF-IDF** match exact words (great for names, codes, IDs). Dense embeddings match meaning (synonyms, paraphrases). **Hybrid search** combines both.
- **RAG pipeline in one line:** chunk documents → embed → store → embed the question → retrieve top-k by cosine → (re-rank) → put the chunks in the prompt → LLM answers from them.

---

## Self-check (cover the answers)

**Q:** Why divide by √d_k in attention?

**A:** Dot products grow with vector size. Big scores make softmax almost one-hot and the gradients tiny. Dividing by √d_k keeps scores in a sensible range.

**Q:** Which part of the transformer knows word order?

**A:** None of the attention maths does. Order comes only from the positional encoding added to the embeddings (sinusoidal, learned or RoPE).

**Q:** BERT or GPT for (a) classifying reviews cheaply, (b) a chatbot, (c) a RAG re-ranker?

**A:** (a) BERT-style encoder, (b) GPT-style decoder, (c) a cross-encoder, which is a BERT-style encoder reading query + passage together.

**Q:** What is the difference between self-attention and cross-attention?

**A:** In self-attention Q, K and V all come from the same sequence. In cross-attention Q comes from the decoder and K, V come from the encoder output.

**Q:** Why does "bank" get two vectors in a transformer but one in word2vec?

**A:** word2vec stores one fixed vector per word. A transformer's output vector is built by attention over the surrounding words, so it changes with context.

**Q:** Logits (2, 1, 0.1). Probabilities? What does T = 0.5 do?

**A:** (0.66, 0.24, 0.10). T = 0.5 divides logits by 0.5, giving a sharper distribution: (0.86, 0.12, 0.02).

**Q:** The model gives the true tokens probabilities 0.5, 0.25, 0.125. Perplexity?

**A:** Mean cross-entropy = 1.39, so perplexity = e^1.39 = 4.

**Q:** What does the causal mask do, and which models use it?

**A:** It sets scores for future positions to −∞ so their weights are 0; a token can only attend to itself and earlier tokens. Used in decoder-only models (GPT, Llama) and in the decoder of encoder-decoder models.

**Q:** LoRA in one sentence?

**A:** Freeze the pretrained weight W and train only a small low-rank update ΔW = B·A, so you fine-tune ~1% of the parameters.

**Q:** Bi-encoder vs cross-encoder?

**A:** Bi-encoder embeds query and documents separately (fast, used for retrieval from a vector DB). Cross-encoder reads them together (accurate, slow, used to re-rank the top results).
