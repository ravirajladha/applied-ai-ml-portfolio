# Study notes: 10 AI papers for software engineers

Each paper gets the same sections: the problem, the core idea, how it works, results I checked against the PDF, what it means for an engineer, and questions to check yourself. They are in the reading order from [README.md](README.md).

---

## 1. Neural Machine Translation of Rare Words with Subword Units (BPE)

Sennrich, Haddow, Birch, ACL 2016 · [arXiv 1508.07909](https://arxiv.org/abs/1508.07909) · `materials/02-bpe-subword-units.pdf`

**Problem.** Translation models had a fixed word vocabulary (about 30k to 80k words). Any word outside it became `<unk>`, so names, numbers, rare words and German compounds like *Abwasserbehandlungsanlage* were lost. Earlier fixes looked unknown words up in a dictionary as a back-off.

**Core idea.** Make the vocabulary out of **subword units**. Frequent words stay whole and rare words are split into pieces the model has seen (`low` + `est`). The model becomes open-vocabulary: any word can be written with the pieces.

**How it works (Byte Pair Encoding, adapted from compression):**
1. Start with a vocabulary of single characters, with every word split into characters plus an end-of-word marker.
2. Count every adjacent symbol pair across the corpus, weighted by word frequency.
3. Merge the most frequent pair into a new symbol (`e` + `s` → `es`) and add it to the vocabulary.
4. Repeat for a fixed number of merges. The number of merges is the one hyperparameter and sets the vocabulary size.
5. To encode new text, apply the learned merges in the same order.

The paper's Algorithm 1 is about 20 lines of Python. It also tests a **joint BPE** learned on source and target together, so names are split the same way in both languages and can be copied across.

**Results.** On WMT15 English→German and English→Russian, subword models beat the dictionary back-off baseline by up to 1.1 and 1.3 BLEU, and translated rare and unseen words much better.

**What it means for an engineer.**
- GPT-2/3/4, Llama and most LLMs use a BPE variant (byte-level BPE, tiktoken, SentencePiece). **Tokens, not words, are the unit you pay for and the unit of the context window.**
- Tokenization explains odd behaviour: models struggle to count letters (they never see letters), arithmetic on long numbers is uneven, and non-English text costs more tokens per word.
- When you estimate cost or chunk documents for RAG, count tokens with the model's own tokenizer.

**Check yourself.**
- Why is a character-level model open-vocabulary but slow, and a word-level model fast but closed? Where does BPE sit?
- What does the number of merges control?
- Why would the same sentence cost more tokens in Hindi than in English with an English-heavy tokenizer?

**Exercise.** Implement the paper's Algorithm 1 on a paragraph of text, run 10 merges, and print the vocabulary after each. Then compare with `tiktoken.get_encoding("cl100k_base").encode(...)`.

---

## 2. Attention Is All You Need (the Transformer)

Vaswani et al., NeurIPS 2017 · [arXiv 1706.03762](https://arxiv.org/abs/1706.03762) · `materials/08-attention-is-all-you-need.pdf`

**Problem.** Sequence models (RNNs, LSTMs) process tokens one after another. That step-by-step dependency stops parallel training across a sequence, and information from far back must pass through many steps to arrive.

**Core idea.** Drop recurrence and convolution completely. Use **self-attention**: every token looks at every other token in one step, with weights it learns. The whole sequence is processed in parallel.

**How it works.**
- **Scaled dot-product attention:** each token is projected to a query *Q*, key *K* and value *V*. Output = `softmax(QKᵀ / √d_k) V`. The `√d_k` keeps the dot products from growing with dimension and saturating the softmax.
- **Multi-head attention:** run 8 attention heads in parallel on smaller projections (d_k = 64), concatenate, project. Different heads can learn different relations (syntax, coreference, position).
- **Positional encoding:** attention has no sense of order, so sine/cosine signals of different frequencies are added to the input embeddings.
- **Encoder-decoder stack:** 6 encoder layers (self-attention + feed-forward) and 6 decoder layers (masked self-attention + attention over the encoder output + feed-forward), each wrapped in residual connections and layer norm. d_model = 512, feed-forward 2048.
- **Masking:** the decoder can't attend to future positions, which is what makes it able to generate left to right.
- Training details worth knowing: Adam with a warm-up then inverse-square-root learning rate schedule, dropout 0.1, label smoothing 0.1.

**Results.** 28.4 BLEU on WMT14 English→German (over 2 BLEU better than the previous best, ensembles included) and 41.8 BLEU on English→French as a single model, after 3.5 days on 8 GPUs, a fraction of the training cost of earlier models. It also worked for English constituency parsing.

**Complexity (Table 1 of the paper).** Self-attention costs O(n²·d) per layer against O(n·d²) for recurrence, but needs only O(1) sequential steps against O(n). This is the n² that makes long context expensive today.

**What it means for an engineer.**
- Every modern LLM is this architecture or a close variant. GPT is the decoder half, BERT the encoder half, T5 both.
- Quadratic attention cost in sequence length is why context windows have limits and prices, and why KV caching, FlashAttention and sliding windows exist.
- Generation is sequential at inference time even though training is parallel: one token per forward pass. That explains latency per output token.

**Check yourself.**
- Write the attention formula from memory and explain each term.
- Why divide by √d_k?
- What would go wrong in the decoder without the mask?
- Why can training process a whole sequence at once while generation can't?

**Exercise.** Implement single-head scaled dot-product attention in NumPy for a 4-token input with d = 8 and confirm each row of the attention weights sums to 1.

---

## 3. BERT: Pre-training of Deep Bidirectional Transformers

Devlin, Chang, Lee, Toutanova, NAACL 2019 · [arXiv 1810.04805](https://arxiv.org/abs/1810.04805) · `materials/10-bert.pdf`

**Problem.** Pre-trained language models (OpenAI GPT, ELMo) were one-directional, or joined two one-directional models shallowly. Many tasks, like question answering, need each word to see context from both sides.

**Core idea.** Pre-train a **Transformer encoder** that sees left and right context in every layer, then fine-tune the whole thing on each task with one small output layer added.

**How it works.**
- **Masked Language Model (MLM):** pick 15% of tokens. Of those, 80% become `[MASK]`, 10% a random token, 10% stay unchanged. The model predicts the original. The 80/10/10 split avoids a mismatch, since `[MASK]` never appears during fine-tuning.
- **Next Sentence Prediction (NSP):** given sentences A and B, predict whether B really follows A (50/50). Later work (RoBERTa) found NSP adds little.
- **Input format:** `[CLS] A [SEP] B [SEP]`, WordPiece tokens (30k vocabulary), plus segment and position embeddings. The `[CLS]` output is used for classification.
- **Sizes:** BERT-Base 12 layers, 768 hidden, 110M parameters; BERT-Large 24 layers, 1024 hidden, 340M. Pre-trained on BooksCorpus + English Wikipedia (3.3B words).
- **Fine-tuning:** the same pre-trained weights for every task, with a few epochs at a small learning rate.

**Results.** New state of the art on 11 NLP tasks, including a GLUE score of 80.5 (7.7 points absolute improvement) and SQuAD v1.1 test F1 of 93.2.

**What it means for an engineer.**
- It set the **pre-train once, fine-tune cheaply** pattern used everywhere since.
- Encoder models like BERT are still the right tool for classification, NER and **embeddings for search and RAG** (sentence-transformers grew out of this line). They are much smaller and cheaper than a generative LLM.
- Know when you need an encoder (understand or classify text) and when you need a decoder (generate text).

**Check yourself.**
- Why can't a standard left-to-right model be trained bidirectionally with normal language modelling? (Each word would indirectly see itself.)
- Why the 80/10/10 masking split?
- What is the `[CLS]` token for?

---

## 4. An Image is Worth 16x16 Words (Vision Transformer, ViT)

Dosovitskiy et al., ICLR 2021 · [arXiv 2010.11929](https://arxiv.org/abs/2010.11929) · `materials/05-vit-16x16-words.pdf`

**Problem.** Transformers had taken over NLP, but vision still relied on convolutional networks (CNNs), with attention only added on top of them.

**Core idea.** Treat an image as a sequence of patches and feed it to a **plain Transformer encoder**, with almost no vision-specific design.

**How it works.**
1. Cut a 224×224 image into 16×16 patches, which gives 196 patches.
2. Flatten each patch and project it linearly to a vector, the "word" embedding.
3. Prepend a learnable `[class]` token (the same idea as BERT's `[CLS]`) and add learned position embeddings.
4. Run a standard Transformer encoder and classify from the `[class]` token's output.
5. Pre-train on a large labelled dataset, then fine-tune on the target task, often at higher resolution.

**Key finding: data scale beats inductive bias.** CNNs have built-in assumptions (locality, translation equivariance). ViT doesn't, so on ImageNet alone (1.3M images) it does worse than a ResNet of similar size. Pre-trained on ImageNet-21k (14M) or JFT-300M (303M images) it matches or beats the best CNNs. With enough data, the model learns those assumptions itself.

**Results.** ViT-H/14 pre-trained on JFT-300M reached 88.55% on ImageNet, 90.72% on ImageNet-ReaL and 94.55% on CIFAR-100, with substantially less pre-training compute than comparable CNNs.

**What it means for an engineer.**
- One architecture now covers text, images, audio and video. Multimodal LLMs use a ViT-style encoder to turn an image into tokens for the language model.
- Patch size is a cost lever: smaller patches give more tokens and better accuracy, at quadratic attention cost.
- The general lesson: a less constrained model needs more data. With little data, pick architectures with the right built-in bias, or start from a pre-trained model.

**Check yourself.**
- How many tokens does a 224×224 image become with 16×16 patches? With 14×14?
- Why does ViT lose to ResNet when trained only on ImageNet?
- What does the `[class]` token do?

---

## 5. CLIP: Learning Transferable Visual Models From Natural Language Supervision

Radford et al. (OpenAI), ICML 2021 · [arXiv 2103.00020](https://arxiv.org/abs/2103.00020) · `materials/06-clip.pdf`

**Problem.** Vision models were trained on a fixed set of labels (the 1000 ImageNet classes). Every new concept needed a new labelled dataset.

**Core idea.** Learn from the huge amount of free supervision on the internet: images with their captions. Train an image encoder and a text encoder together so that **matching image-text pairs end up close in one shared embedding space**.

**How it works.**
- Dataset: 400 million (image, text) pairs collected from the internet.
- Two encoders: an image encoder (ResNet or ViT) and a text encoder (Transformer), each followed by a linear projection to the same embedding size.
- **Contrastive objective:** in a batch of N pairs (N = 32,768) compute the N×N matrix of cosine similarities. Train with cross-entropy so each image picks its own caption among the N, and each caption its own image. The diagonal is pulled up, everything else pushed down. A learned temperature scales the logits.
- Predicting which caption goes with an image is much cheaper to learn than generating the exact caption. The paper reports the contrastive objective was several times more efficient than predicting caption text.
- **Zero-shot classification:** turn each class name into a prompt such as "a photo of a {dog}", embed all of them, embed the image, and pick the closest. No training on the target dataset. Prompt wording and ensembles of prompts improve accuracy.

**Results.** Zero-shot, CLIP matches the original ResNet-50 on ImageNet (76.2%) without using any of its 1.28M training images. It is also much more robust under distribution shift (sketches, renditions, adversarial images) than models trained on ImageNet.

**Limitations the paper states.** Weak at fine-grained tasks and counting, poor on handwritten digits (MNIST) because they are rare online, and it picks up the social biases in web data.

**What it means for an engineer.**
- **Image search by text**, deduplication and zero-shot tagging work with just two encoders and a vector index.
- CLIP's text encoder guides Stable Diffusion and many text-to-image systems. CLIP-style encoders are the vision side of many multimodal models.
- The pattern of two encoders, one space and contrastive training is the same one used for text embedding models in RAG.

**Check yourself.**
- In a batch of N pairs, how many positives and negatives does each image get?
- How do you classify an image into classes CLIP was never trained on?
- Why is contrastive training cheaper than caption generation?

**Exercise.** Use `openai/clip-vit-base-patch32` from Hugging Face to classify 5 of your own photos zero-shot with 4 labels you choose.

---

## 6. Billion-scale Similarity Search with GPUs (Faiss)

Johnson, Douze, Jégou (Facebook AI Research), 2017 · [arXiv 1702.08734](https://arxiv.org/abs/1702.08734) · `materials/07-faiss-billion-scale-search.pdf`

The reading list recommends a video before this paper. It helps, because the paper is about GPU engineering as much as ML.

**Problem.** Embeddings (images, text) live in high-dimensional spaces. Finding the k nearest neighbours of a query among a billion vectors by brute force is too slow and needs too much memory. GPU versions existed but were limited by **k-selection** (picking the k smallest distances), which is hard to parallelise, and by poor use of GPU memory.

**Core ideas.**
1. **Fast k-selection on GPU (WarpSelect):** keep the k best candidates in registers, split across a warp of 32 threads, using odd-size merging networks. It reaches up to 55% of theoretical peak performance.
2. **Compression with product quantization (PQ):** split each vector into m sub-vectors and replace each with the id of its nearest centroid from a small codebook (for example 256 centroids, 1 byte). A 128-dim float vector (512 bytes) becomes a few bytes. Distances are approximated with lookup tables.
3. **Inverted file index (IVF):** cluster the vectors with k-means. At query time scan only the `nprobe` closest clusters instead of everything. IVF + PQ (IVFADC) is the main index in the paper.
4. Engineering for GPUs: matrix multiplication for exact distances, data layout tuned to the memory hierarchy, and sharding or replication across several GPUs.

**Results.** Up to 8.5× faster than prior GPU state of the art. A k-NN graph over 95 million images (YFCC100M) built in 35 minutes, and a graph connecting 1 billion vectors in under 12 hours on 4 Maxwell GPUs. The code was released as the **Faiss** library.

**What it means for an engineer.**
- This is the engine under **vector databases and RAG retrieval**. Faiss is used directly, and Milvus, pgvector and many other systems use the same index families (IVF, PQ, HNSW).
- Approximate nearest neighbour search is a **recall vs latency vs memory** trade-off. `nlist`, `nprobe` and the PQ code size are the knobs, and you should measure recall@k on your own data.
- Rough sizing: 10M vectors × 768 dims × 4 bytes ≈ 30 GB as float32 for a flat index. PQ is how that fits in RAM or on a GPU.

**Check yourself.**
- Explain IVF in one sentence. What does `nprobe` control?
- How does product quantization shrink a vector, and why does it make distances approximate?
- Why is top-k selection the bottleneck on a GPU and not the distance computation?

**Exercise.** `pip install faiss-cpu`. Index 100k random 128-d vectors with `IndexFlatL2` and with `IndexIVFPQ`, then compare query time and recall@10 for `nprobe` = 1, 8 and 64.

---

## 7. Outrageously Large Neural Networks: the Sparsely-Gated Mixture-of-Experts Layer

Shazeer, Mirhoseini, Maziarz, Davis, Le, Hinton, Dean (Google), ICLR 2017 · [arXiv 1701.06538](https://arxiv.org/abs/1701.06538) · `materials/01-sparsely-gated-moe.pdf`

**Problem.** A model's capacity to absorb knowledge grows with its parameter count, but in a dense network every parameter is used for every input, so compute grows with size too. **Conditional computation**, where only part of the network runs for each input, had been proposed but not made to work at scale.

**Core idea.** A **Mixture-of-Experts (MoE) layer**: many feed-forward sub-networks (experts) and a trainable **gating network** that picks a small subset of them, for example 4 out of thousands, for each input. Parameters grow with the number of experts. Compute per example stays roughly fixed.

**How it works.**
- Output = Σ G(x)ᵢ · Eᵢ(x), summed only over the experts the gate picked.
- **Noisy top-k gating:** add learnable Gaussian noise to the gate logits, keep the top k, set the rest to −∞, then apply softmax. The noise helps spread load.
- **Load balancing:** without help the gate keeps choosing the same few experts, which then get better and get chosen more. An **importance loss** (the coefficient of variation of each expert's total gate weight) and a **load loss** push towards an even spread.
- **The shrinking-batch problem:** each expert sees only a fraction of the batch. The fix is to mix data parallelism and model parallelism, so each expert gathers its examples from all devices and gets a large batch.
- In the paper the MoE layer sits between stacked LSTM layers. Today it replaces the feed-forward block in Transformers.

**Results.** Over 1000× more capacity with only small losses in computational efficiency. Models up to 137 billion parameters beat the state of the art on language modelling (1B Word benchmark) and machine translation (WMT'14 En→Fr and En→De) at lower computational cost.

**What it means for an engineer.**
- Mixtral, DeepSeek-V3, and reportedly GPT-4 are MoE models. "47B total, 13B active" means **memory scales with total parameters, compute per token with active parameters**.
- So MoE models are cheap per token but need a lot of GPU memory to host, and serving them brings expert-parallelism and load-imbalance problems.
- The load-balancing problem is a classic distributed-systems hot-spot problem (like a hot shard), solved with an auxiliary loss.

**Check yourself.**
- Why does MoE separate parameter count from FLOPs per token?
- What goes wrong without the load-balancing losses?
- Why does each expert receive a smaller batch, and how does the paper fix it?

---

## 8. Distilling the Knowledge in a Neural Network

Hinton, Vinyals, Dean, NIPS 2014 Deep Learning Workshop · [arXiv 1503.02531](https://arxiv.org/abs/1503.02531) · `materials/03-knowledge-distillation.pdf`

**Problem.** Big models and ensembles are the most accurate but too slow and expensive to deploy to many users. The paper's analogy: insects have a larval form for feeding and an adult form for moving around. Training and deployment have different needs too.

**Core idea.** Train a large **teacher** (or ensemble), then train a small **student** to match the teacher's **soft probabilities**, not just the true labels. The soft outputs carry "dark knowledge": a teacher that says a 2 is 10⁻⁶ likely to be a 3 and 10⁻⁹ likely to be a 7 is telling the student how classes resemble each other.

**How it works.**
- **Softmax with temperature:** qᵢ = exp(zᵢ/T) / Σⱼ exp(zⱼ/T). T = 1 is the normal softmax. A higher T flattens the distribution and brings out the small probabilities.
- Train the student at the same high T on the teacher's soft targets, and add a second loss on the true labels at T = 1 with a lower weight.
- Multiply the soft-target loss by T², because its gradients shrink by 1/T². That keeps the two losses balanced when you change T.
- As T grows large, matching soft targets becomes the same as matching logits (Caruana's earlier method).
- The paper also proposes **specialist models**: small models each trained on a confusable subset of classes (for example kinds of mushroom), alongside a generalist. Unlike a mixture of experts they can be trained independently and in parallel.

**Results.**
- MNIST: the big net makes 67 test errors and a small net trained normally makes 146. The small net distilled from the big one at T = 20 makes 74. Even with every example of the digit 3 removed from the student's transfer set, it learned to recognise 3s from soft targets alone.
- Speech recognition (Android voice search acoustic model): baseline 58.9% frame accuracy and 10.9% WER. An ensemble of 10 models reaches 61.1% and 10.7%. One distilled model reaches 60.8% and 10.7%, so it keeps most of the ensemble's gain at the cost of one model.

**What it means for an engineer.**
- DistilBERT, small Llama/Qwen/Gemma variants and many "mini" API models are distilled. It is one of the main ways to **cut inference cost**.
- Today's common LLM version: generate outputs with a strong model and fine-tune a small model on them (sequence-level distillation). Check the licence of the teacher model first.
- It fits with quantization and pruning. Distillation shrinks the architecture, quantization shrinks the numbers.

**Check yourself.**
- What does raising the temperature do to the output distribution, and why does that help the student?
- Why multiply the soft loss by T²?
- How could the student learn the digit 3 without ever seeing one?

**Exercise.** Write the distillation loss in PyTorch: `KLDiv(log_softmax(s/T), softmax(t/T)) * T*T * alpha + CE(s, y) * (1 - alpha)`.

---

## 9. Training Language Models to Follow Instructions with Human Feedback (InstructGPT)

Ouyang et al. (OpenAI), NeurIPS 2022 · [arXiv 2203.02155](https://arxiv.org/abs/2203.02155) · `materials/09-instructgpt.pdf`

**Problem.** A bigger language model isn't automatically more helpful. GPT-3 is trained to predict the next token on the internet, not to do what the user asked, so it makes things up, produces toxic text, or continues a question with more questions. In the paper's words, the model is not **aligned** with the user's intent.

**Core idea.** Fine-tune GPT-3 on human preferences in three steps. This is the recipe behind ChatGPT.

**How it works.**
1. **Supervised fine-tuning (SFT):** labellers write good responses to prompts (from labellers and from the OpenAI API). Fine-tune GPT-3 on these demonstrations, about 13k prompts.
2. **Reward model (RM):** for each prompt, sample several outputs (4 to 9) and have labellers rank them. Train a 6B model to give a scalar score so preferred outputs score higher, using a pairwise loss on every pair from each ranking (about 33k prompts).
3. **Reinforcement learning (PPO):** optimise the SFT model to maximise the reward model's score, with a **KL penalty** that keeps it close to the SFT model so it doesn't exploit flaws in the reward model (reward hacking). **PPO-ptx** also mixes in the original pre-training objective to reduce the "alignment tax", the drop on standard NLP benchmarks.

**Results.**
- Outputs from the **1.3B InstructGPT are preferred to the 175B GPT-3**, despite 100× fewer parameters.
- More truthful (TruthfulQA), fewer made-up facts on closed-domain tasks, and less toxic output when asked to be respectful. Little change on bias.
- Small regressions on public NLP datasets, mostly recovered by PPO-ptx.
- The preference generalised to labellers who didn't produce training data, and the model followed instructions in other languages and about code with little such data.
- Limitations: it still follows harmful instructions, makes simple mistakes, and is aligned to a particular group of labellers and researchers, not to "human values" in general.

**What it means for an engineer.**
- It explains the **base model vs instruct/chat model** split on Hugging Face. Use the instruct version for apps.
- **Data quality beats size**: a few tens of thousands of good human examples changed behaviour more than 100× the parameters.
- Today **DPO** often replaces the reward model + PPO stage because it is simpler. The idea of training on preference pairs is the same. TRL implements SFT, reward modelling, PPO and DPO.
- The KL penalty is a guardrail pattern worth remembering: optimise a proxy metric, but stay close to a known-good baseline.

**Check yourself.**
- Name the three stages and what data each one needs.
- Why does the reward model use rankings and not absolute scores?
- What is the KL penalty for? What happens without it?
- What is the alignment tax and how does PPO-ptx reduce it?

---

## 10. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models

Wei et al. (Google Brain), NeurIPS 2022 · [arXiv 2201.11903](https://arxiv.org/abs/2201.11903) · `materials/04-chain-of-thought.pdf`

**Problem.** Scaling models up improved many tasks but not multi-step reasoning: math word problems, symbolic manipulation, commonsense questions that need a few steps.

**Core idea.** In few-shot prompts, show **worked examples that include the intermediate reasoning steps**, not just question → answer. The model then writes its own steps before the answer. No fine-tuning, only a change to the prompt.

Example exemplar: *"Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls..."* → *"Roger started with 5 balls. 2 cans of 3 tennis balls each is 6 tennis balls. 5 + 6 = 11. The answer is 11."*

**Why it helps.** The model spends more computation (more tokens) on harder problems, the problem is broken into steps, and the reasoning is visible, so you can debug it.

**Results.**
- **Emergent with scale:** chain of thought only helps at about 100B parameters and above. Smaller models write fluent but wrong reasoning, and accuracy can go down.
- PaLM 540B with **eight CoT exemplars** goes from 17.9% to 56.9% on GSM8K (grade-school math), beating the previous best of fine-tuned GPT-3 with a verifier.
- Gains on arithmetic (GSM8K, SVAMP, MAWPS), commonsense (StrategyQA, date understanding, sports understanding) and symbolic tasks (last-letter concatenation, coin flip), including generalising to longer inputs than in the exemplars.
- Ablations: an equation alone helps less, and extra "dots" to spend tokens without reasoning don't help. The reasoning in natural language matters. Results hold across different annotators and exemplar sets.

**What it means for an engineer.**
- The origin of "let's think step by step" (zero-shot CoT, Kojima et al. 2022, came months later), self-consistency (sample several chains and take a majority vote), and the reasoning models that now think before answering.
- It is a **cost/latency vs accuracy trade-off**: reasoning tokens are output tokens you pay for. Use it for multi-step tasks, not simple lookups.
- In production, ask for reasoning followed by a final answer in a fixed, parseable format, and only parse the final answer.
- The written reasoning isn't guaranteed to be the process the model actually used. Treat it as a useful trace, not proof.

**Check yourself.**
- Why does CoT help large models but not small ones?
- What do the ablations (equation only, dots only) tell you about why it works?
- When would you not use CoT in a product?

---

## How the ten fit together

```
text ──BPE──▶ tokens ──Transformer──▶ ┬─ encoder pre-training (BERT) ──▶ embeddings ──Faiss──▶ search / RAG
                                      ├─ patches instead of tokens (ViT) ──▶ CLIP: image + text in one space
                                      └─ decoder LLM ──▶ scale cheaply (MoE)
                                                     ──▶ shrink for serving (distillation)
                                                     ──▶ make it follow instructions (InstructGPT / RLHF)
                                                     ──▶ get more reasoning at inference (chain of thought)
```

An LLM product today uses nearly all of them: BPE tokens, a Transformer, often MoE layers, instruction tuning with preference data, CoT-style reasoning, an embedding model with a vector index for retrieval, a CLIP-style encoder for images, and distilled small models where cost matters.
