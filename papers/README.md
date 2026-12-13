# 10 AI papers for software engineers

Study notes for a reading list of ten papers that underpin modern LLM and AI systems.
The PDFs are in `materials/`. Like other course material they are git-ignored here, and `bash materials.sh push` sends them to the private materials repo. Full notes are in [STUDY-NOTES.md](STUDY-NOTES.md).

## Suggested reading order

The list as given is not in dependency order. This order builds each idea on the one before it:

| # | Paper | Year | Why at this point | PDF |
|---|---|---|---|---|
| 1 | Neural Machine Translation of Rare Words with Subword Units (BPE) | 2015 | How text becomes tokens. Everything after uses this. | `02-bpe-subword-units.pdf` |
| 2 | Attention Is All You Need | 2017 | The Transformer architecture | `08-attention-is-all-you-need.pdf` |
| 3 | BERT | 2018 | Pre-train, then fine-tune (encoder-only) | `10-bert.pdf` |
| 4 | An Image is Worth 16x16 Words (ViT) | 2020 | The same Transformer applied to images | `05-vit-16x16-words.pdf` |
| 5 | CLIP | 2021 | Text and images in one embedding space | `06-clip.pdf` |
| 6 | Billion-scale Similarity Search with GPUs (Faiss) | 2017 | Searching those embeddings fast (vector DBs, RAG) | `07-faiss-billion-scale-search.pdf` |
| 7 | Outrageously Large Neural Networks (Sparse MoE) | 2017 | Growing capacity without growing compute per token | `01-sparsely-gated-moe.pdf` |
| 8 | Distilling the Knowledge in a Neural Network | 2015 | Shrinking a big model into a cheap one | `03-knowledge-distillation.pdf` |
| 9 | Training LMs to Follow Instructions (InstructGPT) | 2022 | SFT + RLHF: turning a base model into an assistant | `09-instructgpt.pdf` |
| 10 | Chain-of-Thought Prompting | 2022 | Getting better reasoning by prompting alone | `04-chain-of-thought.pdf` |

Links: [1508.07909](https://arxiv.org/abs/1508.07909) · [1706.03762](https://arxiv.org/abs/1706.03762) · [1810.04805](https://arxiv.org/abs/1810.04805) · [2010.11929](https://arxiv.org/abs/2010.11929) · [2103.00020](https://arxiv.org/abs/2103.00020) · [1702.08734](https://arxiv.org/abs/1702.08734) · [1701.06538](https://arxiv.org/abs/1701.06538) · [1503.02531](https://arxiv.org/abs/1503.02531) · [2203.02155](https://arxiv.org/abs/2203.02155) · [2201.11903](https://arxiv.org/abs/2201.11903)

## How to study each one

1. Read STUDY-NOTES first (10 min) so you know what to look for.
2. Read the PDF: abstract, the intro's last paragraph, the main figure, the method section, and the headline results table. Skip related work on a first pass.
3. Answer the "check yourself" questions without looking.
4. Do the small exercise where one is given.

Blog version (shorter): https://attentionisallyouneed.in/blog/ai-papers-for-software-engineers
