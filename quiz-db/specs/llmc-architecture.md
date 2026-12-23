# Architecture & MoE (M3): coverage spec

**Ladder:** LLMs for Generative AI (AIMLCZG536) › llm4genai   ·   **Prerequisites:** tf-attention, llmc-foundations
**Why it matters for AI/ML:** Module 3 is the "what is inside a modern decoder" module: why every 2025-26 open model uses RMSNorm + Pre-Norm, RoPE, SwiGLU and GQA/MLA, and why the biggest ones are Mixture-of-Experts. An AI engineer reads model cards in these terms (e.g. "671B total / 37B active, 8 KV heads") and has to turn them into memory and compute estimates.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `attn-review` | Self-attention as the course reviews it | Q/K/V roles in the course's words, causal masking | why the score matrix is built "in one go" in training | — | — |
| 2 | `mha-shapes` | Multi-head attention shape calculations | d_k = d/h | per-head W_Q, Q/K/V shapes, concat, W_O | why h heads cost about the same as one full head | parameter counts of the attention block |
| 3 | `decoder-block` | The decoder block, FFN and residual stream | block contents, FFN is 2 layers, d_ff = 2048 | FFN parameter count, FFN is position-wise | Pre-Norm block order, residual stream view | — |
| 4 | `normalization` | LayerNorm, RMSNorm, Pre/Post-Norm, QK-Norm | what normalization does | LayerNorm vs RMSNorm, formulas of Pre/Post-Norm | deep-model choice (RMSNorm + Pre-Norm), QK-Norm for unstable logits | gradient highway argument, OLMo 2 / Gemma 3 placements |
| 5 | `positional-advances` | RoPE and NoPE | why position is needed | RoPE rotates Q and K, relative distance | RoPE worked numbers, θ_i formula | NoPE layers in hybrids |
| 6 | `activations` | GELU, Swish/SiLU, GLU, SwiGLU | what an activation is | ReLU vs SiLU numbers, GLU = 3 matrices | gating intuition, parameter-matched SwiGLU width | the bilinear layer is still nonlinear |
| 7 | `efficient-attention` | MQA, GQA, MLA, sliding window, sparse, linear | what MQA/GQA share | exact vs approximate variants | MLA latent cache numbers, which variant attacks which cost | MLA up-projection absorption, MHA vs GQA as different models |
| 8 | `moe-basics` | Dense vs sparse layers, experts and the router | what an expert is | the router is an FFNN with softmax, output = gate × expert, sparse vs dense MoE | benefits vs issues listed by the course | one router per MoE layer, per-layer paths |
| 9 | `moe-routing` | Top-k routing and KeepTopK | top-1 vs top-k | KeepTopK sets the rest to -inf, renormalised gate | noisy KeepTopK, token choice | routing arithmetic by hand |
| 10 | `moe-balance` | Load balancing, expert capacity, token overflow | why balance matters | expert capacity, token overflow | capacity factor arithmetic, collapse | trade-offs of capacity, auxiliary loss |
| 11 | `moe-params` | Total vs active parameters and expert parallelism | total vs active | FLOPs follow active, memory follows total | Mixtral / DeepSeek-V3 counts, 6·N_active·D | expert parallelism and all-to-all, serving cost |

## Must-know facts
- Course Q/K/V roles: Query = the current element being compared to preceding inputs; Key = a preceding input being compared to determine a similarity weight; Value = what gets weighted and summed into the output.
- Original Transformer: d = 512, h = 8, d_k = d_v = d/h = 64, d_ff = 2048. Each head has W_Q_i, W_K_i in R^(d×d_k), W_V_i in R^(d×d_v); concat is [N × h·d_v]; W_O is [h·d_v × d]; output [N × d].
- h heads cost h · N² · (d/h) = N² · d: about the same as one full-width head.
- FFN = 2 linear layers with an activation between; d_ff > d. FFN params ≈ 2·d·d_ff = 8d² (twice the attention block's 4d²).
- LayerNorm forces zero mean and unit variance (gain γ and bias β). RMSNorm only divides by the root-mean-square and keeps the gain: fewer parameters, no mean, one statistic instead of two; the current deck quotes the RMSNorm paper's 7-64% speed-up (old batch: ~7-15%).
- PostNorm(x) = LayerNorm(x + Sublayer(x)); PreNorm(x) = x + Sublayer(LayerNorm(x)). Pre-Norm keeps a "gradient highway" through the residual, trains stably at 100+ layers and needs less warm-up.
- QK-Norm normalises Q and K (per head) before the dot product (and before RoPE) to stop softmax saturation.
- RoPE rotates Q and K pairwise by position-dependent angles θ_i = 10000^(-2(i-1)/d); the score depends on relative distance m - n. NoPE drops positional info in some layers (SmolLM3: every fourth layer).
- GLU FFNs use 3 matrices instead of 2: SwiGLU(x) = Swish(W_a x) ⊙ (W_b x), then a down projection.
- MQA: one shared K,V; GQA: G groups of K,V; both are exact attention and cut KV-cache memory and bandwidth. MLA (DeepSeek-V2) caches a compressed latent (576 numbers per token per layer vs 32,768 for MHA, ~55× smaller).
- Sliding window and sparse attention (NSA, DSA) are approximate; linear attention (e.g. KDA) replaces the growing cache with a fixed state.
- MoE replaces the dense FFN with many expert FFNs plus a router (gate network, H(x) = Wx, softmax). Output = Σ gate_i × expert_i(x) over the selected experts.
- KeepTopK sets all but the top-k router logits to -inf so their softmax weight is 0; trainable Gaussian noise stops the same experts always winning.
- Expert capacity caps tokens per expert; overflow goes to the next expert or, if all are full, skips the expert layer through the residual (token overflow).
- Total parameters set memory; active parameters set compute per token. DeepSeek-V3 671B total / 37B active; Llama 4 Maverick 128 experts, 17B active; Mixtral 8x7B ≈ 46.7B total / 12.9B active (top-2).
- Expert parallelism puts different experts on different GPUs and needs all-to-all token exchange.
- Pre-Norm needs a final Norm before the LM head (the un-normalised stream grows with depth and would act as a hidden softmax temperature).
- RoPE is applied after the Q/K projections, to Q and K only, in every layer and head, with no learned parameters (RoFormer, 2021).
- Shared experts are always active (DeepSeek-V3: 256 routed + 1 shared, top-8 → 9 experts per token per layer); the number of active experts is fixed per model.
- MoE does not shrink the KV cache: attention stays dense.

## Common traps (each one must have at least one question)
- "More heads = more compute" -> per-head width shrinks; total cost stays ~N²·d.
- "RMSNorm centres the activations" -> it only rescales; no mean is subtracted.
- Writing Post-Norm and Pre-Norm the wrong way round.
- "The FFN mixes information across tokens" -> it is applied per token; attention mixes tokens.
- "RoPE adds a position vector to the embedding" -> it rotates Q and K inside attention.
- "GQA approximates MHA at inference" -> a GQA model is its own model; its attention is exact.
- "Sliding window is exact like FlashAttention" -> it drops far tokens; it is approximate.
- "MoE 8x7B = 56B and all of it runs per token" -> shared attention; only top-k experts run.
- "MoE needs less GPU memory" -> all experts must be resident; memory follows total params.
- "Top-k picks experts, then the outputs are simply averaged" -> they are weighted by the gate values.
- "Overflowed tokens are dropped from the sequence" -> they skip the expert and pass through the residual.
- "The router is a fixed hash" -> it is a learned FFN trained with the model.
- "W_O is [d_k × d]" -> W_O takes the concatenated heads: [h·d_v × d].
- "More heads = fewer projection parameters" -> h · d · (d/h) = d², unchanged.
- "In Pre-Norm the skip path is normalised" -> it is a clean identity; Post-Norm normalises the stream.
- "MoE shrinks the KV cache" -> attention is dense; only FFN compute shrinks.
- "Thinking mode runs more experts" -> the active expert count is fixed per model (current deck).
- "MLA shares K/V heads like GQA" -> each head gets its own reconstructed K and V.

## Interview angle
1. **"Why RMSNorm + Pre-Norm?"** Cheaper (no mean, fewer params) and stable at depth: the residual is an untouched gradient path, so 100+ layers train without fragile warm-up.
2. **"Explain MoE in one minute."** Swap the FFN for N expert FFNs and a learned router; each token runs only its top-k experts weighted by the gate. Capacity grows with total params while per-token FLOPs follow active params. Costs: load balancing, routing overhead, instability, and memory for all experts.
3. **"How do GQA and MLA differ?"** Both shrink the KV cache. GQA shares K/V heads across query groups; MLA caches one compressed latent per token and rebuilds (or absorbs) K/V through learned up-projections, keeping per-head K/V.
4. **"What is expert capacity and token overflow?"** A per-expert token limit; tokens over it go to the next choice or skip the layer through the residual, trading a little quality for predictable compute.

## Source material
- Handout, Module 3 (session 4): classical attention & Transformer review; normalization (LayerNorm, RMSNorm, norm placement); positional encoding advances (RoPE); advanced activations (GELU, Swish, GLU); Mixture of Experts; emerging architectures. Session 7 adds GQA, MQA, MLA; session 13 adds sub-quadratic, sparse and hybrid attention.
- Old-batch slides, "Attention and Transformers Review" (lines ~80-200): Q/K/V roles; the matrix "comparing each token with every token that came before", created "in one go" in training; MHA shape worked example (N = 4, d = 512, h = 8 → d_k = 64, W_O 512×512); FFN d = 512, d_ff = 2048.
- Old-batch slides, M3 deck (lines ~945-1245): RMSNorm (no mean, ~7-15% faster), PostNorm/PreNorm formulas, gradient highway, OLMo 2 and Gemma 3 placements; QK-Norm; RoPE intuition, θ_i = 10000^(-2(i-1)/d) and the q = [1, 0, 0, 1] worked example; NoPE (SmolLM3 every 4th layer); GELU, SiLU/Swish, GLU (3 FC layers), SwiGLU.
- Old-batch slides, MoE: dense vs sparse layers, router H(x) = Wx + softmax, output × gate value, KeepTopK (with trainable Gaussian noise, -inf), token choice (top-1 / top-k), expert capacity, token overflow, sparse vs dense MoE, Llama 4 Maverick (128 experts, 17B active), dynamic sparsity (Qwen3-Next), benefits and issues; sample questions on deep-model normalization, QK-Norm and expert capacity.
- Old-batch slides, M5 efficient attention (lines ~2450-2480, 2730-2960): which method attacks which cost; MQA/GQA exact, "different models"; MLA (DeepSeek-V2, latent 512 + 64 = 576 vs 2·128·128 = 32,768, ~55×); sliding window, NSA/DSA, linear attention (KDA).
- Learner notes (Session-02, Quick-Revision-Sheet): DeepSeek-V3 MoE 671B / 37B active; expert parallelism listed with data/tensor/pipeline/context parallelism; 6·N·D uses active params for MoE.
- Exam patterns: midsem papers ask shape calculations for MHA (d_k, W_Q_i, concat, W_O, "why per-head reduction keeps compute similar"), "which normalization for a 100+ layer model and why", QK-Norm for unstable attention, "explain expert capacity and token overflow", "why SwiGLU/GELU over ReLU", and "GQA and MLA target the same bottleneck: name it and explain each". Answers are marked on naming the course term plus a one-line reason.

### Current-batch top-up (Dec-2026)
46 questions added (92 → 138) from the current-batch decks and notes:
- `CS-4 Advancements in LLM Architecture.txt`: Q/K/V as "What am I looking for / What do I contain / What do I contribute?", √d_k scaling, Llama-3-8B d = 4096, h = 32, d_k = 128; LayerNorm per token (γ, β; 2 statistics) vs RMSNorm (g only; 1 statistic); Pre-/Post-/OLMo 2/Gemma 2-3 norm formulas, gradient highway, final Norm before the LM head; RoPE after Q/K projection, Q and K only, no learned params, offset n - m; SiLU vs GELU, SwiGLU vs GeGLU (Gemma), 3-matrix gated FFN; MoE: only FFN replaced, Mixtral routing follows syntax not domains, shared vs routed experts, DeepSeek-V3 256 + 1 top-8, KV cache unaffected, GPT-OSS MXFP4 on one 80 GB GPU, router drift, aux loss vs bias balancing, the MoE design-spectrum table (8 → 896 experts).
- `CS-4 ... numerical examples (1).txt`: "Cats eat fish" single-head attention by hand and "Red apple" two-head MHA (per-head softmax, concat, W_O mixing), project-then-split implementation.
- `CS-8 Sample QA.txt` Q2 (MHA shapes, N = 6, d = 768, h = 12) mirrored with new numbers (N = 10, d = 1536, h = 12; N = 8, d = 2048, h = 16) and as a spot-the-wrong-line question; Q8 (why GELU/SwiGLU over ReLU) as a "which answer earns the marks" question.
- `CS 7 LLM Optimization II.txt` (architecture angle only): GQA W_K shape in Llama-3-8B, MLA factorisation h[5120] → c[512] → K,V[16,384] parameter count, MLA keeps per-head K/V, the 10× vs 55× figures.
- Learner notes `Session-04-LLM-Architecture-Advancements.md` (🎯 exam list) and `Session-08-Sample-QA.md` (shape-rule emphasis).
- New scenario patterns: worked attention arithmetic by hand, MHA shape lines with one error to spot, per-layer and whole-model parameter counts (Llama-3-8B ≈ 8.03B from its config), MoE memory at bf16 vs 4-bit, expert-combination counting, "will MoE fix KV-cache memory?", router drift after narrow fine-tuning.
- Errors and contradictions found (questions follow the standard fact and say so):
  - Numerical deck rounds attention weights before multiplying by V: "eat" output (1.50, 2.25) is (1.5, 2.26) exactly; "fish" 2.16 is 2.15; Red-apple Head 1 (0.20, 2.40 / 0.80, 0.60) is 2.41 / 0.59; Head 2 row 2 (3.97, 2.03) is (3.96, 2.04); final output 5.90 / 4.77 are 5.91 / 4.76 when computed without intermediate rounding. Only 0.01 slips; the method is right.
  - Numerical deck step 4 text says "Scale by d_k" where it means √d_k (extraction may have dropped the root sign; the numbers use √2).
  - RMSNorm speed: current deck "7-64% faster" (paper's range) vs old batch "~7-15%". Existing explanations updated.
  - Dynamic sparsity: old batch said Qwen3-Next / Llama 4 change the number of active experts between thinking and chat; the current deck says the active count is fixed per model. The existing L4 question was rewritten to follow the current deck.
  - CS 7 says MLA cuts the KV cache "~10×" (slides 32-33) and "≈55×" (slide 49, DeepSeek-V2 config: 32,768 / 576 ≈ 56.9). Both are consistent once the baseline is stated.
  - CS 7 slide 33 lists "every head keeps its own Q" as MLA's advantage; the distinctive point (slide 51) is that every head keeps its own K and V, unlike MQA/GQA.

### Transcript top-up (23-Dec-2026)
34 questions added (138 → 172) from the class transcripts: Session 4 (architecture part), Session 5 (recap, MoE, RoPE) and the MHA-shapes part of the Session 8 Sample-QA walk-through. No new topics.
- What the class stressed: self-attention is in both encoder and decoder (bidirectional vs masked), cross-attention only in encoder-decoder models; "input is N × d, output is N × d for every sublayer: write the operations and match the dimensions, don't memorise shapes"; "the problem is always a dimension mismatch"; the two reasons for W_O (dimension match when h·d_v ≠ d, and mixing heads, "the more important one"); d_k = d_v = d/h is a convention of the original Transformer, not a rule.
- Doubts answered in class that are now questions: concat vs add of heads; LayerNorm is not a weight penalty or regulariser; "doesn't adding un-normalized x defeat Pre-Norm?" (feature-scaling answer); the last layer of the block's FFN is linear, no softmax; the CNN analogy (attention ≈ feature extraction, FFN ≈ the fully connected part); V in the gated FFN is not attention's Value; why the activation is only called a gate in a GLU; "how does MoE reduce parameters?" (it doesn't, it cuts active ones); gate × expert output is not a skip connection; router probabilities change because router weights are trained; in RoPE m is the same for every pair and θ_i differs; how NoPE layers get position from the causal mask.
- Class numbers used as facts: DeepSeek-V3 has 61 blocks, d = 7168, the first 3 blocks with a dense FFN, no input position-embedding layer; Qwen3-Next 80B / ~3B active; Mixtral ~47B / ~13B; staged context-length training (4K → 8K → 32K) as the long-context argument for RoPE; NoPE every 4th layer in both Llama 4 and SmolLM3.
- Exam hints: the mid-sem has about 6 focused questions with sub-parts for 30 marks, numerical or reasoning or a mix, topics split roughly equally; for attention the focus is the attention sublayer's dimensions (FFN dimensions "vary by architecture" and are not the focus); RoPE maths is not to be memorised, the intuition is; theory answers should use the technical terms.
- What the new questions add: by-hand single-query causal attention, mask-before-softmax vs zero-after, shapes when d_v ≠ d/h, parameter count when d_k ≠ d/h, a silent reshape bug when concatenating heads, a Jacobian check of the "clean gradient path" claim, RoPE with different q/k frequencies, the 1/t position signal in a NoPE layer, gradients reaching only the selected expert, and the top-1 gate gradient. 18 of the 34 are computations (12 with code, 6 by hand in mcq/fill).
- Slips and loose statements found (questions follow the standard fact and say so):
  - "We make it infinity" for the causal mask: the masked scores are set to −∞ before the softmax.
  - The king/queen/apple/orange intuition says each head receives its own slice of the input embedding ("only one dimension is going to one head"). The full d-vector is projected by W_Q/W_K/W_V first and the projected result is split, so every head sees all input dimensions.
  - "The FFN is where learning happens; attention only extracts features": both have trained weights (attention ≈ 4d², classic FFN ≈ 8d²).
  - "Is θ the same for query and key?" was left as "should be the same, we have to confirm". It must be the same, or the score no longer depends on m − n.
  - A student said the original Transformer has 12 heads and it was not corrected: it has 8 (12 is BERT-base / GPT-2 small).
  - GPT-OSS 120B was said to fit "into 180 GB GPU" in the recording; the deck (and the bank) say one 80 GB GPU.
  - "In exam, can we expect numericals on these topics?" got "No" followed by a pointer to the sample papers, while the Session 8 sample QA and the closing remarks say numericals will be there. Treat shapes and counts as examinable.

### Re-issued decks (23-Dec-2026)
6 questions added (178 total), all in `activations`, no new topics. Source: `llm-src\decks3\CS-8 Sample QA v1.txt`, Question 8, diffed against the earlier version.
- Question 8 (why GELU / SwiGLU over ReLU) is unchanged in wording; its model answer (FFN(x) = W2 g(W1 x), SwiGLU(x) = Swish(Wa x) ⊙ Wb x, switch vs smart valve, capacity + gradient smoothness + gating) was already tested, so the new questions are by-hand counts and numbers behind it.
- Added: solving 3dh = 8d² for h (4,096 at d = 1,536); a three-matrix count with biases (8,393,044); 8d/3 rounded up to a multiple of 256 (5,632 / 11,008 / 13,824, +3.12% / +0.78% / +1.25%); slopes of ReLU, SiLU and GELU around 0; an ablation that swaps in SwiGLU at the same width and gains 50% FFN parameters (about 403M over 24 layers).
- Loose points in the deck answer (explanations say so): the SwiGLU formula shows only Wa and Wb, the third (down-projection) matrix is implied; the "smart valve" picture is exact for a sigmoid gate (0 to 1), while a Swish gate can exceed 1 and go slightly negative.
- The closing slide says questions from the session slides and notebooks are also in scope.

