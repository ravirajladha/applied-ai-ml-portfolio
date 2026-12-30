from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-tokens"

TOPICS = [
    ("preprocessing", "Classic text preprocessing"),
    ("granularity", "Word vs character vs sub-word tokens"),
    ("bpe", "BPE: the merge algorithm"),
    ("wordpiece-unigram", "WordPiece, SentencePiece and Unigram"),
    ("byte-level", "Byte-level BPE and Unicode"),
    ("vocab-size", "Vocabulary size trade-offs"),
    ("special-tokens", "Special tokens"),
    ("ids-embedding", "Token IDs and the embedding lookup"),
    ("padding-masks", "Padding, truncation and attention masks"),
    ("cost-quirks", "Tokens vs words: cost, limits and quirks"),
    ("templates-mismatch", "Chat templates and tokenizer-model mismatch"),
    ("tokenizer-code", "Tokenizer pipeline in code"),
    ("context-budget", "Context budgets, truncation and chunking"),
]

LESSONS = {
    "preprocessing": lesson(
        "Before neural models, text was cleaned by hand before words were counted. Knowing these steps "
        "tells you when they still help (keyword search) and why LLMs skip them.",
        ["The simplest pipeline lowercases the text and splits it on spaces: `text.lower().split()` "
         "turns 'The Cat' into `['the', 'cat']` and removes nothing.",
         "Stopwords are very common words such as 'the', 'is' and 'a'. Old pipelines dropped them "
         "because they say little about the topic of a document.",
         "Stemming chops word endings with simple rules, so it is fast but crude: 'running' becomes "
         "'run', yet 'studies' becomes 'studi', which is not a word.",
         "Lemmatisation looks the word up in a dictionary and returns its real base form (the lemma), "
         "so it can map 'better' to 'good' and 'ran' to 'run'.",
         "LLM tokenizers take the raw text instead: case, endings and small words carry meaning. "
         "Classic cleanup still helps count-based search such as TF-IDF."],
        example="""
stop = {"this", "is", "not", "the"}
text = "This phone is not bad"
words = text.lower().split()
print(words)
# ['this', 'phone', 'is', 'not', 'bad']
print([w for w in words if w not in stop])
# ['phone', 'bad']   'not' is gone, the meaning flipped
""",
        trap="Removing stopwords \"because they mean nothing\". Many stopword lists include 'not', so "
             "'not good' becomes 'good' and the sentiment flips. Which words are safe to drop depends "
             "on the task."),
    "granularity": lesson(
        "A tokenizer must decide how big each piece of text is: a character, a word, or something in "
        "between. That choice sets the vocabulary size and how long every input becomes.",
        ["A token is one piece of text from a fixed list called the vocabulary. Character tokens make "
         "every letter and space a token: a tiny vocabulary (about 100 symbols for English) but very "
         "long sequences.",
         "Word tokens give short sequences, but the vocabulary must list every word. Any word outside "
         "the list becomes the unknown token `<unk>` and its meaning is lost.",
         "Sub-word tokens sit in between: common words stay whole and rare words split into known "
         "pieces, such as 'tokenization' into 'token' + 'ization'.",
         "That is why LLMs use sub-words: sequences stay short, the vocabulary has a fixed size, and "
         "almost no word ends up unknown.",
         "Long sequences are costly because attention compares every token with every other token, "
         "so the work grows with the square of the length."],
        example="""
text = "unhappy cats"
print(list(text)[:4])     # ['u', 'n', 'h', 'a']
print(len(list(text)))    # 12 character tokens
print(text.split())       # ['unhappy', 'cats']
vocab = {"happy": 0, "cats": 1, "<unk>": 2}
print([vocab.get(w, 2) for w in text.split()])  # [2, 1]
# sub-word split: ['un', 'happy', 'cats'], nothing lost
""",
        trap="Thinking a word vocabulary only needs to be \"big enough\". Real text keeps producing new "
             "names, typos and word forms, so some words always fall outside it and all of them turn "
             "into the same `<unk>`."),
    "bpe": lesson(
        "Byte-Pair Encoding (BPE) is how most LLM tokenizers learn their sub-words. Once you can do one "
        "merge by hand, token splits stop looking random.",
        ["Training starts with every word split into single characters (or bytes). It then repeats "
         "one step: find the most frequent adjacent pair and merge it into one new token.",
         "Pairs are counted across the whole corpus, weighted by how often each word occurs: a pair "
         "inside a word seen 5 times counts 5.",
         "Each merge adds exactly one token, so vocabulary size = base symbols + number of merges. "
         "A merged token can be merged again: 'e' + 's' gives 'es', then 'es' + 't' gives 'est'.",
         "To encode new text, split it into characters and replay the learned merges in the order "
         "they were learned. A merge fires only where that exact adjacent pair appears.",
         "The tokenizer is trained by counting, before the model and separately from it, and is then "
         "frozen. It is not learned by backpropagation."],
        example="""
from collections import Counter
corpus = {"hug": 5, "pug": 3, "hugs": 2}
pairs = Counter()
for word, freq in corpus.items():
    for a, b in zip(word, word[1:]):
        pairs[a, b] += freq
print(pairs.most_common(2))
# [(('u', 'g'), 10), (('h', 'u'), 7)]
# merge 1: u + g -> ug, so hug is now ['h', 'ug']
""",
        trap="Expecting a string to be one token because it looks like a word. Only learned merges "
             "apply, in rank order, and they do not overlap: with the single merge (a, a), 'aaa' "
             "becomes `['aa', 'a']`."),
    "wordpiece-unigram": lesson(
        "BPE has two close relatives in real models: WordPiece (BERT) and SentencePiece (T5, Llama 2). "
        "Their markers tell you how to read the tokens and how to put the text back together.",
        ["WordPiece, used by BERT, marks every piece that continues a word with `##`: 'playing' may "
         "become `['play', '##ing']`. A piece without `##` starts a new word.",
         "SentencePiece treats the space as a normal symbol, written `▁` (U+2581), and attaches it to "
         "the start of a word: `['▁New', '▁Delhi']`.",
         "Because the space is stored inside the tokens, decoding needs no guessing: join the pieces "
         "and turn `▁` back into a space. This also suits languages written without spaces.",
         "SentencePiece is a tool, not one algorithm: it can train a BPE model or a Unigram model. "
         "Unigram starts with a large vocabulary and prunes the pieces that help the corpus "
         "likelihood least.",
         "WordPiece encodes each word greedily, always taking the longest vocabulary piece that "
         "matches from the left. If no piece fits at some point, the whole word becomes `[UNK]`."],
        example="""
wp = ["token", "##ization", "is", "fun"]
text = " ".join(wp).replace(" ##", "")
print(text)   # tokenization is fun

sp = ["▁I", "▁love", "▁Ben", "gal", "uru"]
text = "".join(sp).replace("▁", " ").strip()
print(text)   # I love Bengaluru
""",
        trap="Mixing up the two markers. `##` marks a piece that continues a word, while `▁` marks a "
             "piece that starts one. Also, `▁` is not the underscore `_`, so replacing underscores "
             "when decoding does nothing."),
    "byte-level": lesson(
        "Text is stored as bytes, and tokenizers such as GPT-2's start from those bytes. This explains "
        "why they never meet an unknown word and why Hindi or emoji take more tokens.",
        ["A character and a byte are different things. UTF-8, the usual text encoding, stores 'a' in "
         "1 byte, 'é' in 2, a Devanagari letter such as 'न' in 3 and most emoji in 4.",
         "Python's `len(s)` counts characters (code points), while `len(s.encode('utf-8'))` counts "
         "bytes.",
         "Byte-level BPE starts its vocabulary from all 256 possible byte values and learns merges on "
         "top. GPT-2 has 256 bytes + 50,000 merges + 1 special token = 50,257 tokens.",
         "Any string is some sequence of bytes, so everything can be encoded and there is no unknown "
         "token. An unseen word or script just splits into more, smaller tokens.",
         "GPT-2 shows a leading space inside a token as `Ġ`, so `Ġcat` means ' cat'. Text that looks "
         "the same can have different bytes (one-character 'é' vs 'e' plus an accent mark) and so "
         "different tokens."],
        example="""
s = "नमस्ते"                      # namaste
print(len(s))                    # 6 characters
print(len(s.encode("utf-8")))    # 18 bytes
t = "café"
print(len(t), len(t.encode("utf-8")))   # 4 5
""",
        trap="Treating `len(s)` as the size in bytes. 'é' is 1 character but 2 UTF-8 bytes, and a "
             "6-character Hindi word can take 18. A byte-level tokenizer works on those bytes."),
    "vocab-size": lesson(
        "Vocabulary size is the main knob you set when training a tokenizer. It trades shorter "
        "sequences against a bigger table of tokens that is harder to train well.",
        ["A bigger vocabulary means more merges, so tokens are longer and the same text needs fewer "
         "of them. Sequences get shorter, not longer.",
         "Shorter sequences mean more text fits in the context window and each request is cheaper "
         "to process.",
         "The price is memory: the embedding table has one row per token, so it holds vocab size x "
         "d_model numbers, and the output layer must score every token at every position.",
         "Rare tokens are another cost: the more tokens there are, the fewer times each one is seen "
         "in training, so some stay poorly learned. Extra merges also help less and less.",
         "Typical sizes: BERT about 30k, GPT-2 about 50k, recent LLMs 100k to 256k. Multilingual and "
         "code-heavy models sit at the higher end."],
        example="""
d_model = 768
for vocab in (30_522, 50_257, 128_000):
    rows = vocab * d_model
    print(vocab, f"{rows / 1e6:.1f}M numbers")
# 30522 23.4M numbers
# 50257 38.6M numbers
# 128000 98.3M numbers
""",
        trap="Thinking a bigger vocabulary makes sequences longer. It makes them shorter. What grows "
             "is the embedding table and the number of rarely seen tokens."),
    "special-tokens": lesson(
        "Special tokens are control signals, not words. They tell the model where text starts, ends, "
        "splits or is only filler, and getting them wrong breaks training quietly.",
        ["EOS (end of sequence) marks the end of a text, and BOS marks the start. In generation, the "
         "loop stops when the model produces EOS.",
         "BERT wraps its input as `[CLS] A [SEP]`, or `[CLS] A [SEP] B [SEP]` for a pair. The final "
         "vector of `[CLS]` is used for classification, and `[SEP]` separates or ends segments.",
         "`[PAD]` is filler that makes sequences in a batch equal in length, `[UNK]` stands for an "
         "unknown word, and `[MASK]` hides a word the model must predict.",
         "For a sentence pair, `token_type_ids` (segment IDs) are 0 for every token of the first "
         "segment and 1 for the second, so the model knows which sentence a token belongs to.",
         "Some models have no pad token, and people reuse EOS as padding. Then take care not to hide "
         "every EOS from the loss, or the model never learns to stop."],
        example="""
a, b = "how is the pitch", "dry and slow"
toks = ["[CLS]"] + a.split() + ["[SEP]"]
seg = [0] * len(toks)
toks += b.split() + ["[SEP]"]
seg += [1] * (len(toks) - len(seg))
print(len(toks))   # 10  (7 words + 3 special tokens)
print(seg)         # [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]
""",
        trap="Forgetting that special tokens use up length. A 512-token limit on a BERT sentence pair "
             "leaves 509 for the text, because `[CLS]` and the two `[SEP]` tokens are counted too."),
    "ids-embedding": lesson(
        "A model cannot read text. It receives integer token IDs, and its first layer swaps each ID "
        "for a vector. Seeing this as plain row indexing removes most of the mystery.",
        ["Each token has a fixed position in the vocabulary, and that position is its ID. After "
         "tokenisation the model gets only a list of these integers.",
         "The embedding layer is a table with one row per token and `d_model` columns. Looking up "
         "ID 7 just returns row 7, and the same ID always returns the same row.",
         "Shapes: IDs of shape (batch, seq_len) come out as vectors of shape (batch, seq_len, "
         "d_model). The lookup adds one last axis.",
         "The table holds vocab size x d_model learned numbers: 50,257 x 768 is about 38.6 million "
         "parameters.",
         "An ID that is not below the number of rows raises an error. So when you add tokens to a "
         "tokenizer, you must also resize the model's embedding table."],
        example="""
import numpy as np
E = np.arange(8).reshape(4, 2)   # 4 tokens, 2 dims each
ids = np.array([[3, 1, 3]])      # batch of 1, 3 tokens
out = E[ids]                     # lookup = row indexing
print(out.shape)                 # (1, 3, 2)
print(out[0].tolist())           # [[6, 7], [2, 3], [6, 7]]
""",
        trap="Reading meaning into the ID numbers. Token 500 is no closer to token 501 than to token "
             "30000: IDs are arbitrary row numbers, like primary keys. Meaning lives in the learned "
             "vectors."),
    "padding-masks": lesson(
        "Sentences have different lengths, but a batch must be a rectangle. Padding, truncation and "
        "the attention mask make that work without the filler changing the result.",
        ["Padding adds filler tokens (usually on the right) to shorter sequences so every row in the "
         "batch has the same length.",
         "The attention mask has the same shape as the IDs: 1 for a real token, 0 for padding. The "
         "model uses it to ignore the padded positions.",
         "Truncation cuts sequences longer than the limit. It drops text silently, and it must leave "
         "room for special tokens: with a limit of 512 and `[CLS]` + `[SEP]`, 510 content tokens fit.",
         "Inside attention, masked positions get a score of minus infinity before the softmax, so "
         "their weight becomes 0.",
         "Padding each batch only to its own longest sequence (dynamic padding) wastes less compute "
         "than padding everything to the maximum length."],
        example="""
PAD = 0
batch = [[11, 42, 7, 9], [11, 5]]
L = max(len(s) for s in batch)
for s in batch:
    n = L - len(s)
    print(s + [PAD] * n, [1] * len(s) + [0] * n)
# [11, 42, 7, 9] [1, 1, 1, 1]
# [11, 5, 0, 0] [1, 1, 0, 0]
""",
        trap="Right padding when a decoder-only model generates for a batch. The model continues "
             "from the last position, which is a pad token, and the output goes wrong. Pad on the "
             "left for generation."),
    "cost-quirks": lesson(
        "LLM APIs bill and limit you in tokens, not words. A few rules of thumb let you estimate cost "
        "and explain odd behaviour such as wrong letter counts.",
        ["For English, 1 token is about 4 characters or 0.75 words, so 750 words is roughly 1,000 "
         "tokens. Code and other languages differ.",
         "The context window counts the prompt and the reply together. Cost = input tokens x input "
         "price + output tokens x output price, and output tokens usually cost several times more.",
         "The model sees tokens, not letters. A word like 'strawberry' is a few tokens, so counting "
         "its letters is hard unless the model spells the word out first.",
         "A leading space is part of a token: 'hello' and ' hello' are different tokens with "
         "different IDs. Long numbers also split into odd chunks.",
         "A chat app sends the whole history again on every turn, so the input tokens you pay for "
         "grow much faster than the number of turns."],
        example="""
words = 1500
in_tok = round(words / 0.75)     # about 2000 tokens
out_tok = 500
p_in, p_out = 250, 1250          # rupees per 1M tokens
cost = (in_tok * p_in + out_tok * p_out) / 1e6
print(in_tok, cost)              # 2000 1.125
# the 500 output tokens cost more than the 2000 input
""",
        trap="Assuming the same sentence costs the same in every language. Merges are learned mostly "
             "from English-heavy text, so a Hindi or Tamil version usually takes more tokens: it "
             "costs more and fills the context window sooner."),
    "templates-mismatch": lesson(
        "A chat model was fine-tuned on conversations written in one exact text format. Reproduce "
        "that format and it behaves like an assistant; miss it and quality drops with no error.",
        ["A chat template turns a list of messages (system, user, assistant) into the single string "
         "the model was trained on, with special tokens marking each role and the end of each turn.",
         "In the ChatML format, each turn is `<|im_start|>` plus the role, a newline, the content, "
         "then `<|im_end|>`.",
         "The generation prompt is the opening of an assistant turn added at the very end. It tells "
         "the model that it is now its turn to answer.",
         "Without the template, a chat model acts like plain autocomplete: it may continue your "
         "question, ramble, or write both sides of the chat.",
         "Llama, Mistral, Qwen and other families each use a different template. Use the one shipped "
         "with the model: `tokenizer.apply_chat_template(messages, add_generation_prompt=True)`."],
        example="""
<|im_start|>system
Be brief.<|im_end|>
<|im_start|>user
What is UPI?<|im_end|>
<|im_start|>assistant
""",
        lang="text",
        trap="Loading a tokenizer from a different model than the weights. Even with the same "
             "vocabulary size nothing crashes, but each ID now means a different token and the "
             "output is garbage. Take both from the same checkpoint."),
    "tokenizer-code": lesson(
        "Writing a tiny tokenizer yourself shows what the library ones do: build a vocabulary, map "
        "text to IDs, and map IDs back. It also shows where information gets lost.",
        ["A vocabulary is an ordered list of tokens, and a token's index in the list is its ID. "
         "Encoding maps text to IDs, decoding maps IDs back to text.",
         "Put special tokens such as `<pad>` and `<unk>` first, so their IDs (0 and 1) stay the same "
         "however the rest of the vocabulary changes.",
         "A minimum-frequency cut-off keeps only words seen at least N times. It keeps a word "
         "vocabulary small, and every dropped word later maps to `<unk>`.",
         "Decoding does not always give back the input: lowercasing, unknown words and collapsed "
         "spaces are lost on the way.",
         "Library tokenizers run four stages: normalise (clean up Unicode, maybe lowercase), "
         "pre-tokenise (split into words), the model (BPE, WordPiece or Unigram), and post-process "
         "(add special tokens)."],
        example="""
from collections import Counter
docs = ["chai is hot", "chai is sweet"]
n = Counter(w for d in docs for w in d.split())
keep = sorted(w for w in n if n[w] >= 2)
vocab = ["<pad>", "<unk>"] + keep
ids = {w: i for i, w in enumerate(vocab)}
new = "Chai is cold".lower().split()
enc = [ids.get(w, 1) for w in new]
print(vocab)   # ['<pad>', '<unk>', 'chai', 'is']
print(enc)     # [2, 3, 1]
print(" ".join(vocab[i] for i in enc))   # chai is <unk>
""",
        trap="Retraining the tokenizer for a model that is already trained. Every ID then points to "
             "a different token, so the learned embeddings no longer match. Add new tokens at the "
             "end instead and resize the embedding table."),
    "context-budget": lesson(
        "A context window is a fixed token budget that the prompt and the reply share. Planning it "
        "stops answers being cut off and long documents being dropped silently.",
        ["Everything goes into one window: system prompt, chat history, the new question and the "
         "reply. If the prompt nearly fills it, the reply is cut short.",
         "Budget by subtraction: room for history or documents = window - system prompt - question "
         "- tokens reserved for the reply.",
         "When a chat is too long, drop the oldest turns first and keep the system prompt and the "
         "latest messages.",
         "With Hugging Face tokenizers, `truncation=True` with `max_length` cuts an input down to "
         "the limit. Without it, nothing is cut and an over-long input reaches the model.",
         "A long document is split into chunks measured in tokens, often with a small overlap so "
         "that a sentence cut at one chunk's edge is whole in the next."],
        example="""
window, reserve = 16_000, 2_000     # reserve = reply
system, question = 800, 400
room = window - reserve - system - question
print(room)                         # 12800
history = [5000, 4000, 3000, 2500]  # tokens, oldest first
while sum(history) > room:
    history.pop(0)                  # drop the oldest turn
print(history)                      # [4000, 3000, 2500]
""",
        trap="Chunking by characters for a model with a token limit. 2,000 characters may be about "
             "500 tokens of English but far more for code or Hindi, so the extra text is silently "
             "truncated."),
}

QUESTIONS = [
    # ------------------------------------------------------------------
    # preprocessing
    # ------------------------------------------------------------------
    out('text = "The Cat SAT on the Mat"\nprint(text.lower().split())',
        ["['the', 'cat', 'sat', 'on', 'the', 'mat']",
         "['The', 'Cat', 'SAT', 'on', 'the', 'Mat']",
         "['the cat sat on the mat']",
         "['cat', 'sat', 'mat']"], 0,
        "lower() first, then split() on whitespace.",
        "lower() turns every letter to lowercase, split() cuts on spaces. Nothing is removed, so both 'the's stay.",
        topic="preprocessing", level=1),
    mcq("In classic NLP, what are 'stopwords'?",
        ["Very common words, such as 'the' and 'is'",
         "Words that end a sentence, before a full stop",
         "Rude words that the model must not output",
         "Rare words that appear only once in a corpus"], 0,
        "Would dropping them change what the text is about?",
        "Stopwords are high-frequency function words. Old pipelines dropped them to shrink word counts; they carry little topic information.",
        topic="preprocessing", level=1),
    mcq("What does stemming do to the word 'running'?",
        ["Chops off the ending with simple rules",
         "Looks up the base form in a dictionary",
         "Splits the word into single characters",
         "Replaces the word with a common synonym"], 0,
        "'studies' comes out as 'studi'. What kind of method would do that?",
        "A stemmer applies suffix-stripping rules (the Porter stemmer is the classic one), so 'running' becomes 'run'. It is fast but crude: 'studies' becomes 'studi', which is not a real word. Looking up the base form in a dictionary is lemmatisation.",
        analogy="Stemming is a regex that trims suffixes; lemmatisation is a dictionary lookup.",
        topic="preprocessing", level=1),
    mcq("Which pair shows lemmatisation rather than stemming?",
        ["'better' -> 'good', 'ran' -> 'run'",
         "'studies' -> 'studi', 'flies' -> 'fli'",
         "'happiness' -> 'happi', 'argued' -> 'argu'",
         "'running' -> 'runn', 'cities' -> 'citi'"], 0,
        "Only one option needs real knowledge of English grammar.",
        "A lemmatiser uses a dictionary (and the part of speech) to return the real base word, the lemma. No suffix rule turns 'better' into 'good'.",
        topic="preprocessing", level=2),
    out('def stem(w):\n    for suf in ("ing", "ies", "s"):\n        if w.endswith(suf):\n            return w[:-len(suf)]\n    return w\n\nprint([stem(w) for w in ["running", "studies", "bus"]])',
        ["['runn', 'stud', 'bu']", "['run', 'study', 'bus']", "['runn', 'studie', 'bus']", "['running', 'studies', 'bus']"], 0,
        "The rules are applied blindly; check each word against each suffix in order.",
        "'running' loses 'ing' -> 'runn'; 'studies' matches 'ies' -> 'stud'; 'bus' ends in 's' -> 'bu'. Rule-based stemmers make exactly these mistakes.",
        topic="preprocessing", level=2),
    out('stop = {"the", "is", "not", "a"}\ntext = "the movie is not good"\nprint([w for w in text.split() if w not in stop])',
        ["['movie', 'good']", "['movie', 'not', 'good']", "['the', 'movie', 'good']", "['good']"], 0,
        "Is 'not' in the stopword set?",
        "'not' is removed along with the other stopwords, so 'not good' becomes 'good': the sentiment flips. Many standard stopword lists include 'not'.",
        topic="preprocessing", level=2),
    tf("Modern LLM tokenizers usually skip lowercasing, stemming and stopword removal and feed the raw text in.", True,
       "Does 'Apple' (the company) mean the same as 'apple' (the fruit)?",
       "Case, word endings and small words like 'not' carry meaning the model can use. Sub-word tokenizers handle the rare forms, so the old cleanup steps would only throw information away.",
       topic="preprocessing", level=2),
    mcq("You are building a TF-IDF keyword search over support tickets (no neural model). Which preprocessing is most reasonable?",
        ["Lowercase and stem, so 'Refund' and 'refunded' share one entry",
         "Keep the exact case, so 'Refund' and 'refund' stay separate",
         "Remove words under six letters, so only the topic words remain",
         "Keep the raw text, so TF-IDF can learn how the forms relate"], 0,
        "Count-based methods only match strings that are exactly equal.",
        "Bag-of-words / TF-IDF treat each distinct string as a separate column, so normalising word forms helps matching. That is the opposite of an LLM, which learns the relationships itself.",
        topic="preprocessing", level=3),
    tf("Removing stopwords before training a sentiment classifier is always safe because stopwords carry no meaning.", False,
       "Think about 'not', 'no' and 'never'.",
       "Negations are on many stopword lists. Removing them turns 'not good' into 'good'. Stopword removal is a task-dependent choice, not a free win.",
       topic="preprocessing", level=3),

    # ------------------------------------------------------------------
    # granularity
    # ------------------------------------------------------------------
    out('print(list("hi you"))',
        ["['h', 'i', ' ', 'y', 'o', 'u']", "['hi', 'you']", "['h', 'i', 'y', 'o', 'u']", "['hi you']"], 0,
        "list() of a string gives every character, including spaces.",
        "Character tokenisation: every character is a token, the space too. The vocabulary is tiny but sequences get long.",
        topic="granularity", level=1),
    out('vocab = {"i": 0, "like": 1, "cats": 2, "<unk>": 3}\nids = [vocab.get(w, vocab["<unk>"]) for w in "i like dogs".split()]\nprint(ids)',
        ["[0, 1, 3]", "[0, 1, 2]", "KeyError", "[0, 1]"], 0,
        "dict.get(key, default) returns the default when the key is missing.",
        "'dogs' is not in the word vocabulary, so it falls back to <unk> (id 3). A word-level tokenizer loses every unseen word this way.",
        topic="granularity", level=1),
    mcq("Which tokenisation gives the smallest vocabulary but the longest sequences?",
        ["Character-level", "Word-level", "Sub-word (BPE)", "Sentence-level"], 0,
        "The fewer symbols you have, the more of them you need to spell something.",
        "A character vocabulary is tiny (around 100 symbols for English), but every word becomes many tokens, so sequences are long and attention is costly.",
        topic="granularity", level=1),
    mcq("What is the main weakness of word-level tokenisation?",
        ["New, rare or misspelled words all become <unk>",
         "Every sentence needs more tokens than letters",
         "Common words get split into meaningless pieces",
         "Words that look alike must share one token ID"], 0,
        "A word vocabulary is a fixed list, made before the model sees your text.",
        "A word vocabulary is a fixed list. Anything outside it maps to the unknown token, so its meaning is lost, and the vocabulary for real text runs into millions of word forms.",
        topic="granularity", level=1),
    mcq("Why is sub-word tokenisation the default for LLMs?",
        ["Common words stay whole and rare words split into known pieces",
         "Every word becomes one token, however rare the word may be",
         "Every language gets the shortest sequences that are possible",
         "Pieces follow grammar rules, so the model need not learn them"], 0,
        "It is a middle ground between two extremes.",
        "Sub-words combine the short sequences of word-level with the open vocabulary of character-level: 'tokenization' might become 'token' + 'ization'. The vocabulary stays a fixed size, and no word is unknown.",
        diagram="""
 word-level : [tokenization]          1 token, OOV risk
 sub-word   : [token][ization]        2 tokens, no OOV
 char-level : [t][o][k][e][n]...      12 tokens
""",
        topic="granularity", level=2),
    tf("A tokenizer is like the lexer in a compiler: it turns a raw string into a stream of tokens from a fixed vocabulary before the 'real' work starts.", True,
       "Source code -> tokens -> parser. Text -> tokens -> model.",
       "Like a lexer, the tokenizer is fixed, deterministic and runs before the model. The model never sees raw characters, only token IDs.",
       analogy="tokenizer = lexer; vocabulary = the set of token kinds; token ID = the token's enum value.",
       topic="granularity", level=2),
    mcq("For a fixed context window of N tokens, why does character-level tokenisation hurt a transformer?",
        ["Less text fits in N tokens, and the same text costs more attention",
         "Fewer tokens cover the text, so attention has too little to compare",
         "Characters have no embeddings, so attention receives no vectors",
         "Characters often become <unk>, so most of the window is wasted"], 0,
        "Self-attention compares every token with every other token.",
        "Roughly 4-5x more tokens than sub-words for English, and self-attention cost grows with the square of the sequence length. You fit less text and pay more compute for it.",
        topic="granularity", level=3),

    # ------------------------------------------------------------------
    # bpe
    # ------------------------------------------------------------------
    mcq("In one sentence, what does BPE training do?",
        ["Starts from characters and keeps merging the most frequent adjacent pair",
         "Starts from whole words and keeps dropping the least frequent word",
         "Starts from random splits and keeps those that shorten the text most",
         "Starts from sentences and learns the cut points by gradient descent"], 0,
        "Think about what 'pair' refers to in 'byte-pair encoding'.",
        "BPE learns an ordered list of merges. Each merge adds one token to the vocabulary, until the target vocabulary size is reached.",
        topic="bpe", level=1),
    fill("BPE stands for Byte-____ Encoding.", "Pair",
         "The algorithm merges two symbols at a time.",
         "Byte-Pair Encoding: originally a compression trick that replaced the most frequent byte pair with a new symbol.",
         topic="bpe", level=1),
    out('def merge(word, pair):\n    out, i = [], 0\n    while i < len(word):\n        if i < len(word) - 1 and (word[i], word[i + 1]) == pair:\n            out.append(word[i] + word[i + 1]); i += 2\n        else:\n            out.append(word[i]); i += 1\n    return out\n\nprint(merge(list("newest"), ("e", "s")))',
        ["['n', 'e', 'w', 'es', 't']", "['n', 'es', 'w', 'es', 't']", "['n', 'e', 'w', 'e', 's', 't']", "['new', 'est']"], 0,
        "Only the pair 'e' followed by 's' is merged; the first 'e' is followed by 'w'.",
        "The merge only fires where the exact adjacent pair (e, s) appears, which is once in 'newest'.",
        topic="bpe", level=2),
    out('from collections import Counter\ncorpus = {("l","o","w"): 5, ("l","o","w","e","r"): 2,\n          ("n","e","w","e","s","t"): 6, ("w","i","d","e","s","t"): 3}\npairs = Counter()\nfor word, freq in corpus.items():\n    for a, b in zip(word, word[1:]):\n        pairs[a, b] += freq\nprint(pairs.most_common(1))',
        ["[(('e', 's'), 9)]", "[(('l', 'o'), 7)]", "[(('w', 'e'), 8)]", "[(('e', 's'), 2)]"], 0,
        "Each pair is weighted by how often its word appears. 'newest' x6 and 'widest' x3 share a pair.",
        "(e,s) appears in newest (6) and widest (3) = 9; (s,t) also scores 9 but was counted later, and Counter breaks ties by insertion order. (w,e) is 6+2 = 8, (l,o) is 5+2 = 7.",
        diagram="""
 word      freq   pairs
 l o w      5     lo ow
 l o w e r  2     lo ow we er
 n e w e s t 6    ne ew we es st
 w i d e s t 3    wi id de es st
""",
        topic="bpe", level=2),
    fill("A BPE tokenizer starts with 100 base characters and learns 900 merges. Its vocabulary size (ignoring special tokens) is ____.", "1000",
        "Each merge creates exactly one new token.",
        "Vocabulary = base symbols + one new symbol per merge = 100 + 900. 'Vocabulary size' is the knob you set; it decides how many merges to learn.",
        topic="bpe", level=2),
    tf("In BPE, a merged token can itself be merged again later, e.g. 'e'+'s' -> 'es', then 'es'+'t' -> 'est'.", True,
       "Merges work on the current symbols, not only on single characters.",
       "After a merge, the new symbol is just another symbol in the corpus, so later merges can build longer and longer pieces.",
       topic="bpe", level=2),
    out('def encode(word, merges):\n    toks = list(word)\n    for a, b in merges:\n        i = 0\n        while i < len(toks) - 1:\n            if toks[i] == a and toks[i + 1] == b:\n                toks[i:i + 2] = [a + b]\n            else:\n                i += 1\n    return toks\n\nprint(encode("lowest", [("e", "s"), ("es", "t"), ("l", "o")]))',
        ["['lo', 'w', 'est']", "['low', 'est']", "['l', 'o', 'w', 'est']", "['lowest']"], 0,
        "Apply the learned merges one by one, in the order they were learned.",
        "e+s -> es, then es+t -> est, then l+o -> lo. No merge 'lo'+'w' was learned, so 'w' stays alone even though 'low' looks like a word.",
        topic="bpe", level=3),
    out('def merge(word, pair):\n    out, i = [], 0\n    while i < len(word):\n        if i < len(word) - 1 and (word[i], word[i + 1]) == pair:\n            out.append(word[i] + word[i + 1]); i += 2\n        else:\n            out.append(word[i]); i += 1\n    return out\n\nprint(merge(list("aaa"), ("a", "a")))',
        ["['aa', 'a']", "['a', 'aa']", "['aa', 'aa']", "['aaa']"], 0,
        "The scan goes left to right and jumps past a pair once it merges it.",
        "Merges do not overlap: the first two a's become 'aa', the scan jumps to index 2, and the last 'a' has no partner.",
        topic="bpe", level=3),
    mcq("Why does a BPE tokenizer store its merges as an ORDERED list, not just a set of tokens?",
        ["Replaying the merges in another order can split a word differently",
         "Reading the merges in order tells the model each embedding's size",
         "Sorting the merges by length lets the decoder join tokens faster",
         "Keeping the merges in order shows which words were in the corpus"], 0,
        "Encode 'low' by hand with two merges that both want the 'o'.",
        "Encoding new text replays the merges in the learned order. With merges [lo, ow] the word 'low' becomes [lo, w]; with [ow, lo] it becomes [l, ow]. Tokenizers ship a merges file so encoding is reproducible.",
        topic="bpe", level=3),
    out('def encode(word, merges):\n    toks = list(word)\n    for a, b in merges:\n        i = 0\n        while i < len(toks) - 1:\n            if toks[i] == a and toks[i + 1] == b:\n                toks[i:i + 2] = [a + b]\n            else:\n                i += 1\n    return toks\n\nprint(encode("low", [("l", "o"), ("o", "w"), ("lo", "w")]))',
        ["['low']", "['lo', 'w']", "['l', 'ow']", "['l', 'o', 'w']"], 0,
        "After (l, o) fires, can (o, w) still fire? Then look at the third merge.",
        "l+o -> lo consumes the 'o', so (o, w) never matches; then lo+w -> low. The (o, w) merge was learned from other words but loses here because of rank order.",
        topic="bpe", level=4),
    mcq("A BPE tokenizer is trained on English web text only. Which statement about encoding text from a new domain (say, chemistry names) is true?",
        ["It encodes everything, but rare domain words split into many pieces",
         "It encodes everyday words, but rare domain words turn into <unk>",
         "It encodes everything, and learns new merges as the text comes in",
         "It encodes everyday words, and raises an error on the domain words"], 0,
        "What are the smallest units the tokenizer can fall back on?",
        "Chemistry names use letters and digits the tokenizer already has as base symbols, so they are never unknown; they just cost more tokens. (A byte-level BPE gives this guarantee for any string at all.) Merges are frozen after training. That is why domain-specific models sometimes train or extend their own tokenizer.",
        topic="bpe", level=3),
    tf("The BPE tokenizer is trained jointly with the LLM by backpropagation, so its merges change during model training.", False,
       "Which step happens first, and is it differentiable?",
       "The tokenizer is trained once, separately and before the model, with simple counting. Its merges are frozen; the model learns embeddings for whatever tokens it is given.",
       topic="bpe", level=3),
    mcq("BPE training counts pairs only INSIDE words (after a pre-tokenisation split on spaces/punctuation). What would go wrong without that split?",
        ["Merges would cross word boundaries and waste vocabulary on phrases",
         "Merges would stop early and leave only single characters as tokens",
         "Merges would fail on spaces, because a space has no byte value",
         "Merges would give the same tokens, but training would take longer"], 0,
        "Which neighbours are very frequent in raw text, spaces included?",
        "Pre-tokenisation (a regex split) keeps merges within word-like chunks, so the vocabulary is spent on reusable pieces rather than accidental tokens like 'e t' or 'of the'. GPT-2 does this with a regex; SentencePiece instead treats the space as a symbol.",
        topic="bpe", level=4),

    # ------------------------------------------------------------------
    # wordpiece-unigram
    # ------------------------------------------------------------------
    mcq("In BERT's WordPiece tokens, what does the '##' in '##ing' mean?",
        ["The piece continues the previous token",
         "The piece starts a new word in the text",
         "The piece was a hashtag in the raw text",
         "The piece is padding and can be ignored"], 0,
        "Compare 'playing' -> ['play', '##ing'].",
        "'##' marks a word-internal piece, so the tokenizer knows to glue it to the previous piece when decoding.",
        topic="wordpiece-unigram", level=1),
    out('vocab = {"un", "##aff", "##able", "##a", "##ff", "u", "##n"}\n\ndef wordpiece(word):\n    out, start = [], 0\n    while start < len(word):\n        end = len(word)\n        while end > start:\n            piece = word[start:end] if start == 0 else "##" + word[start:end]\n            if piece in vocab:\n                break\n            end -= 1\n        else:\n            return ["[UNK]"]\n        out.append(piece); start = end\n    return out\nprint(wordpiece("unaffable"))',
        ["['un', '##aff', '##able']", "['u', '##n', '##a', '##ff', '##able']", "['un', '##a', '##ff', '##able']", "['[UNK]']"], 0,
        "At each position it tries the LONGEST piece in the vocabulary first.",
        "WordPiece encoding is greedy longest-match-first: 'un' beats 'u', then '##aff' beats '##a', then '##able'.",
        topic="wordpiece-unigram", level=3),
    out('vocab = {"un", "##aff", "##able", "##a", "##ff", "u", "##n"}\n\ndef wordpiece(word):\n    out, start = [], 0\n    while start < len(word):\n        end = len(word)\n        while end > start:\n            piece = word[start:end] if start == 0 else "##" + word[start:end]\n            if piece in vocab:\n                break\n            end -= 1\n        else:\n            return ["[UNK]"]\n        out.append(piece); start = end\n    return out\nprint(wordpiece("unafx"))',
        ["['[UNK]']", "['un', '##a', '[UNK]']", "['un', '##a', '##f', '##x']", "['un', '##afx']"], 0,
        "What does the function return as soon as one position has no match?",
        "BERT-style WordPiece gives up on the WHOLE word if any part cannot be matched, so 'unafx' becomes a single [UNK]. Byte-level BPE never has this problem.",
        topic="wordpiece-unigram", level=4),
    mcq("BPE merges the most FREQUENT pair. What does WordPiece training pick instead?",
        ["The pair with the highest freq(ab) / (freq(a) * freq(b))",
         "The pair with the highest (freq(a) * freq(b)) / freq(ab)",
         "The pair with the highest freq(a) + freq(b) - freq(ab)",
         "The pair with the highest freq(ab) * len(a) * len(b)"], 0,
        "It asks whether the two parts belong together, or are simply common everywhere.",
        "It is a likelihood-style score. Dividing by the parts' frequencies prefers pairs that appear together more than chance would give, not pairs that are frequent only because their parts are everywhere.",
        topic="wordpiece-unigram", level=3),
    out('pairs = {"t+h": (40, 400, 300), "q+u": (5, 6, 10)}   # (pair, a, b) counts\nscore = {p: round(ab / (a * b), 4) for p, (ab, a, b) in pairs.items()}\nprint(score, max(score, key=score.get))',
        ["{'t+h': 0.0003, 'q+u': 0.0833} q+u", "{'t+h': 0.0003, 'q+u': 0.0833} t+h", "{'t+h': 40, 'q+u': 5} t+h", "{'t+h': 0.1, 'q+u': 0.5} q+u"], 0,
        "BPE would pick the pair with count 40. WordPiece divides by the part counts.",
        "'q' is almost always followed by 'u', so the WordPiece score favours q+u even though t+h is 8x more frequent.",
        topic="wordpiece-unigram", level=3),
    mcq("In SentencePiece output like ['▁New', '▁Yor', 'k'], what does the '▁' symbol mean?",
        ["A space came before this piece",
         "The document starts at this piece",
         "This piece is padding to be ignored",
         "This piece starts with a capital"], 0,
        "SentencePiece does not split on spaces first.",
        "SentencePiece treats the space as a normal symbol: it replaces spaces with '▁' (U+2581) and tokenises the raw stream. Decoding is lossless: join the pieces and turn '▁' back into spaces.",
        topic="wordpiece-unigram", level=2),
    out('pieces = ["▁New", "▁Yor", "k", "▁is", "▁big"]\nprint("".join(pieces).replace("▁", " ").strip())',
        ["New York is big", "NewYorkisbig", "New Yor k is big", "▁New▁York▁is▁big"], 0,
        "Join first, then turn the marker back into a space.",
        "Because the space lives inside the tokens, decoding is just concatenation. This is why SentencePiece works for languages without spaces between words, such as Japanese.",
        topic="wordpiece-unigram", level=2),
    mcq("How does a Unigram tokenizer (used via SentencePiece in T5 and ALBERT) build its vocabulary?",
        ["Starts with a large candidate list and prunes the least useful pieces",
         "Starts with single characters and merges the most frequent pair",
         "Starts with whole words and cuts the rarest ones into characters",
         "Starts with an existing vocabulary and adds the words it is missing"], 0,
        "It goes in the opposite direction to BPE.",
        "BPE grows bottom-up by merging; Unigram prunes top-down. It keeps a probability for every piece, repeatedly removes the pieces whose loss hurts the corpus likelihood least, and picks segmentations by likelihood.",
        topic="wordpiece-unigram", level=3),
    out('import math\np = {"hug": 0.1, "s": 0.05, "hu": 0.02, "gs": 0.01, "h": 0.03, "ug": 0.04}\nsegs = [["hu", "gs"], ["h", "ug", "s"], ["hug", "s"]]\nbest = max(segs, key=lambda s: math.prod(p[t] for t in s))\nprint(best)',
        ["['hug', 's']", "['hu', 'gs']", "['h', 'ug', 's']", "['hugs']"], 0,
        "Multiply the piece probabilities for each split; fewer pieces usually means a bigger product.",
        "hug*s = 0.005, hu*gs = 0.0002, h*ug*s = 0.00006. A Unigram tokenizer picks the most likely segmentation (found with the Viterbi algorithm on real input).",
        topic="wordpiece-unigram", level=3),
    tf("SentencePiece is a library and a way of handling raw text (spaces as symbols); it can train either a BPE or a Unigram model.", True,
       "Check the --model_type option.",
       "SentencePiece is often confused with Unigram. It supports both: Llama 1 and 2 used SentencePiece BPE, while T5 used SentencePiece Unigram.",
       topic="wordpiece-unigram", level=3),
    mcq("Unigram tokenizers support 'subword regularisation'. What is it?",
        ["Training on different valid splits of the same word",
         "Adding an L2 penalty to the vectors of rare sub-words",
         "Dropping rare sub-words from the vocabulary over time",
         "Limiting how many sub-words one word may split into"], 0,
        "Regularisation often adds variation during training. What can vary here?",
        "Because Unigram scores all segmentations, it can sample a different one each time a word is seen. This is a kind of data augmentation that makes the model robust to how text is split. BPE-dropout is the BPE equivalent (randomly skipping merges).",
        topic="wordpiece-unigram", level=4),

    # ------------------------------------------------------------------
    # byte-level
    # ------------------------------------------------------------------
    out('s = "héllo"\nprint(len(s), len(s.encode("utf-8")))',
        ["5 6", "5 5", "6 6", "6 5"], 0,
        "'é' is one character but how many UTF-8 bytes?",
        "Python len() counts characters (code points). In UTF-8, 'é' takes 2 bytes, so the byte length is 6.",
        topic="byte-level", level=1),
    fill("Byte-level BPE (GPT-2 and later) starts its vocabulary from all ____ possible byte values.", "256",
        "Any text in any language is a sequence of these.",
        "Starting from 256 bytes means every possible string can be encoded, so there is never an unknown token. Merges are then learned on top.",
        topic="byte-level", level=2),
    out('print(len("👍"), len("👍".encode("utf-8")), len("नमस्ते"), len("नमस्ते".encode("utf-8")))',
        ["1 4 6 18", "1 1 6 6", "1 4 2 6", "2 4 6 12"], 0,
        "Emoji take 4 UTF-8 bytes; Devanagari characters take 3 each.",
        "Scripts outside ASCII use 2-4 bytes per code point. If a byte-level tokenizer has few merges for that script, the text costs many more tokens.",
        topic="byte-level", level=3),
    tf("A GPT-2 style byte-level BPE tokenizer needs an <unk> token for characters it never saw in training.", False,
       "What is the worst case for an unseen character?",
       "Any character can fall back to its raw UTF-8 bytes, and all 256 bytes are in the vocabulary. GPT-2 has no unknown token.",
       topic="byte-level", level=2),
    mcq("In GPT-2's vocabulary file you see tokens like 'Ġthe'. What is 'Ġ'?",
        ["A printable stand-in for the space byte",
         "A marker that the next letter is a capital",
         "A start-of-text token joined to the word",
         "A placeholder for a byte that is not valid"], 0,
        "Compare how 'the' is stored at the very start of a text.",
        "GPT-2 maps each byte to a printable Unicode character, and the space byte becomes 'Ġ'. So ' the' with its leading space is stored as 'Ġthe'. It plays the same role as SentencePiece's '▁'.",
        topic="byte-level", level=3),
    out('b = "é".encode("utf-8")\nprint(list(b))\nprint(b[:1].decode("utf-8", errors="replace"))',
        ["[195, 169]\n\ufffd", "[233]\né", "[195, 169]\né", "UnicodeDecodeError"], 0,
        "Half of a two-byte character is not a valid character on its own.",
        "A byte-level token can stop in the middle of a character. Decoding that token alone gives the replacement character U+FFFD, which is why streaming LLM output must buffer partial bytes.",
        topic="byte-level", level=4),

    # ------------------------------------------------------------------
    # vocab-size
    # ------------------------------------------------------------------
    mcq("What happens to typical sequence length when you make a BPE vocabulary bigger (more merges)?",
        ["It gets shorter, as each token covers more text",
         "It gets longer, as there are more tokens to use",
         "It stays the same, as the text has not changed",
         "It reaches one token per word, whatever the text"], 0,
        "What does each extra merge add to the set of pieces?",
        "A larger vocabulary has longer tokens, so the same text needs fewer of them. The cost is a bigger embedding matrix and more rarely-seen tokens.",
        topic="vocab-size", level=1),
    mcq("Roughly what vocabulary sizes do modern LLM tokenizers use?",
        ["About 32,000 to 256,000 tokens",
         "About 256 to 1,000 tokens",
         "About 2,000 to 8,000 tokens",
         "About 5 to 10 million tokens"], 0,
        "Far more than an alphabet, far fewer than every word form on the web.",
        "BERT-base uses 30,522, GPT-2 50,257, GPT-4's cl100k about 100k, Llama 3 about 128k, and some multilingual models about 256k.",
        topic="vocab-size", level=2),
    out('vocab, d_model, bytes_per = 256_000, 4096, 2   # bf16\nprint(round(vocab * d_model * bytes_per / 1e9, 2), "GB")',
        ["2.1 GB", "1.05 GB", "0.26 GB", "4.19 GB"], 0,
        "Rows x columns x bytes per number.",
        "256,000 x 4096 x 2 bytes is about 2.1 GB just for the input embedding table, and the same again for an untied output layer. Vocabulary size is not free.",
        topic="vocab-size", level=3),
    mcq("Which is NOT a cost of a very large vocabulary?",
        ["Longer sequences for the same text",
         "A larger embedding matrix to store",
         "A slower softmax at every output step",
         "Rare tokens with poorly trained vectors"], 0,
        "Three of these get worse as the vocabulary grows; one gets better.",
        "A bigger vocabulary SHORTENS sequences. The costs are memory, softmax compute over every token, and under-trained rare tokens.",
        topic="vocab-size", level=3),
    mcq("Why did tokenizers grow from ~32k (Llama 2) to ~128k (Llama 3) tokens?",
        ["To fit more text into each token, above all code and non-English text",
         "To let the model use fewer attention layers for texts of equal length",
         "To make emoji and rare symbols possible to encode for the first time",
         "To shrink the embedding table, which takes most of a model's memory"], 0,
        "What does a model pay for on every page it reads?",
        "A larger vocabulary means fewer tokens per document: faster, cheaper generation and more text in the same context window. The embedding table grows, but in a large model that is a small share of the parameters. Byte fallback already let the smaller vocabulary encode emoji.",
        topic="vocab-size", level=4),
    tf("Model code often rounds the embedding table up (e.g. to a multiple of 64), so the embedding matrix can have MORE rows than the tokenizer has tokens.", True,
       "GPU matrix multiplies are fastest on nicely aligned shapes.",
       "For example, a tokenizer with 50,257 tokens may have an embedding of 50,304 rows. The extra rows are never produced by the tokenizer, so `len(tokenizer)` and the embedding size can differ without a bug.",
       topic="vocab-size", level=4),

    # ------------------------------------------------------------------
    # special-tokens
    # ------------------------------------------------------------------
    mcq("What is the job of an EOS (end-of-sequence) token?",
        ["To mark where a text ends, so the model learns to stop",
         "To mark where a sentence ends, so grammar can be checked",
         "To mark where a word ends, so tokens can be joined again",
         "To mark where the prompt ends, so the user's text is hidden"], 0,
        "What would happen at generation time if no such token existed?",
        "During training every document ends with EOS. At generation time, producing EOS is the model's way of saying 'done', and the loop stops.",
        topic="special-tokens", level=1),
    fill("BERT puts the special token ____ at the very start of every input; its final vector is used for classification.", "[CLS]",
         "It is short for 'classification'.",
         "[CLS] goes first, [SEP] separates or ends segments: '[CLS] sentence A [SEP] sentence B [SEP]'.",
         topic="special-tokens", level=1),
    mcq("Match the special token to its job: [PAD]",
        ["Fills short sequences so a batch has equal lengths",
         "Stands in for a word missing from the vocabulary",
         "Marks the border between two input sentences",
         "Hides a word that the model must then predict"], 0,
        "The attention mask tells the model to ignore this token.",
        "[PAD] is filler; the attention mask tells the model to ignore it. [UNK] = unknown, [SEP] = separator, [MASK] = the word to predict in masked language modelling.",
        topic="special-tokens", level=1),
    out('def bert_format(a, b):\n    return ["[CLS]"] + a.split() + ["[SEP]"] + b.split() + ["[SEP]"]\n\ntoks = bert_format("how are you", "fine thanks")\nprint(len(toks), toks.count("[SEP]"))',
        ["8 2", "9 2", "7 1", "8 3"], 0,
        "Count the words, then add every special token.",
        "5 words + [CLS] + 2 x [SEP] = 8 tokens. Special tokens count towards the length limit too.",
        topic="special-tokens", level=2),
    mcq("For a BERT sentence pair, what do 'token_type_ids' (segment IDs) tell the model?",
        ["Which tokens belong to sentence A and which to B",
         "Which tokens are real text and which are padding",
         "Which tokens are nouns, verbs or other word types",
         "Which tokens are special and which are normal words"], 0,
        "BERT's pre-training included a question about how two texts relate.",
        "Segment IDs add a learned 'A' or 'B' embedding to each token. Padding is the attention mask's job, not the segment IDs'.",
        topic="special-tokens", level=2),
    tf("If a user types the literal text '<|endoftext|>' into a chat app, a safe tokenizer setup encodes it as ordinary text, not as the real special token.", True,
       "What could a user do if they could inject real control tokens?",
       "Special tokens are control signals. Parsing them from user text lets users fake message boundaries or end sequences (like SQL injection). Libraries such as tiktoken refuse or escape them unless explicitly allowed.",
       analogy="Treat special tokens like SQL keywords: user input must be escaped, never parsed as control syntax.",
       topic="special-tokens", level=3),
    mcq("GPT-2 has no dedicated pad token. What is the common workaround, and its risk?",
        ["Reuse EOS as PAD; the real EOS may get masked out of the loss",
         "Reuse token ID 0 as PAD; that ID may be missing from the vocabulary",
         "Reuse [MASK] as PAD; the model may try to fill in the blanks",
         "Reuse the space as PAD; the tokenizer may strip out real spaces"], 0,
        "One ID now does two jobs. When could that cause trouble in training?",
        "Reusing EOS as PAD (pad_token = eos_token) is fine as long as the attention mask, not the token id, decides what is padding. Masking the loss by id also hides the genuine EOS, so the model never learns to stop.",
        topic="special-tokens", level=3),
    out('EOS = PAD = 2\nids = [5, 9, 7, EOS, PAD, PAD]\nlabels = [-100 if t == PAD else t for t in ids]\nprint(labels)',
        ["[5, 9, 7, -100, -100, -100]", "[5, 9, 7, 2, -100, -100]", "[5, 9, 7, 2, 2, 2]", "[-100, -100, -100, 2, 2, 2]"], 0,
        "-100 means 'ignore in the loss'. Which positions hold the value 2?",
        "The real EOS has the same id as PAD, so it gets masked too. The model is never trained to emit EOS and rambles on at generation time. Build labels from the attention mask instead.",
        topic="special-tokens", level=4),

    # ------------------------------------------------------------------
    # ids-embedding
    # ------------------------------------------------------------------
    mcq("After tokenisation, what does the model actually receive?",
        ["A list of integer token IDs",
         "A list of the word strings",
         "A list of letter counts",
         "The raw text as one string"], 0,
        "Neural networks need numbers.",
        "Each token is mapped to its index in the vocabulary. The model's first layer turns each ID into a vector.",
        topic="ids-embedding", level=1),
    out('import numpy as np\nE = np.arange(12).reshape(4, 3)   # 4 tokens, 3 dims\nids = np.array([2, 0, 2])\nprint(E[ids])',
        ["[[6 7 8]\n [0 1 2]\n [6 7 8]]", "[[2 0 2]]", "[[0 1 2]\n [6 7 8]]", "[6 7 8 0 1 2 6 7 8]"], 0,
        "Each ID picks one ROW of the table.",
        "The embedding layer is just row indexing: ID 2 -> row 2 = [6 7 8], ID 0 -> row 0. The same token always gets the same row.",
        diagram="""
 E (vocab x dim)     ids = [2, 0, 2]
 row0  [0 1 2]  <------ 0
 row1  [3 4 5]
 row2  [6 7 8]  <------ 2 (twice)
 row3  [9 10 11]
""",
        topic="ids-embedding", level=1),
    out('import numpy as np\nE = np.zeros((50257, 768))\nids = np.zeros((4, 128), dtype=int)   # batch of 4, 128 tokens each\nprint(E[ids].shape)',
        ["(4, 128, 768)", "(4, 128)", "(50257, 768)", "(512, 768)"], 0,
        "Indexing with a (4, 128) array of ids replaces each id with a 768-vector.",
        "Lookup adds a last axis of size d_model: (batch, seq_len) -> (batch, seq_len, d_model). This is the tensor that enters the first transformer block.",
        topic="ids-embedding", level=2),
    tf("A token ID's numeric value carries meaning: token 500 is 'closer' in meaning to token 501 than to token 30000.", False,
       "Where do the IDs come from?",
       "IDs are arbitrary indexes, like primary keys in a database table. All meaning lives in the learned embedding vectors.",
       analogy="A token ID is a primary key; the embedding row is the record it points to.",
       topic="ids-embedding", level=2),
    out('import numpy as np\nE = np.arange(12).reshape(4, 3)\nonehot = np.array([0, 0, 1, 0])\nprint(np.array_equal(onehot @ E, E[2]))',
        ["True", "False", "ValueError", "[6 7 8]"], 0,
        "A one-hot vector times a matrix selects one row.",
        "An embedding lookup is mathematically a one-hot vector times the embedding matrix. Frameworks use indexing because it skips multiplying by thousands of zeros.",
        topic="ids-embedding", level=3),
    out('import numpy as np\nE = np.arange(12).reshape(4, 3)   # vocab of 4\nids = np.array([1, 4])\nprint(E[ids])',
        ["IndexError", "[[3 4 5]\n [0 0 0]]", "[[3 4 5]]", "[[ 3  4  5]\n [12 13 14]]"], 0,
        "Valid row indexes for 4 rows are 0..3.",
        "An ID outside the table raises IndexError. This is exactly what happens when you add tokens to a tokenizer but forget to resize the model's embedding matrix (on GPU it shows up as a cryptic device-side assert).",
        topic="ids-embedding", level=3),
    out('vocab, d = 50257, 768\nprint(vocab * d)',
        ["38597376", "50257768", "3859737", "768"], 0,
        "Parameters = rows x columns.",
        "GPT-2 small has about 38.6M of its 124M parameters in the token embedding table. GPT-2 reuses the same matrix for the output layer (weight tying), saving another 38.6M.",
        topic="ids-embedding", level=3),
    mcq("What is 'weight tying' between the input embedding and the output layer of a language model?",
        ["Using one matrix both to embed input tokens and to score output tokens",
         "Using one matrix for all layers, so every layer has the same weights",
         "Using one embedding row for all the tokens that have similar meanings",
         "Using one frozen matrix for the inputs while the output layer trains"], 0,
        "The output layer maps d -> vocab; the embedding maps vocab -> d.",
        "The output projection is the transpose of the vocab x d embedding matrix. Tying saves parameters and links the 'meaning of token t' on the input and output sides.",
        topic="ids-embedding", level=4),
    mcq("You add 5 new special tokens to a pretrained tokenizer and call model.resize_token_embeddings(len(tokenizer)). What are the new tokens' embeddings before fine-tuning?",
        ["New vectors that carry no learned meaning for those tokens",
         "Copies of the [UNK] vector, which stands for unknown words",
         "Vectors worked out from the spelling of each new token",
         "Copies of the vectors of the most similar existing tokens"], 0,
        "Resizing adds rows; where do their values come from?",
        "New rows start random (some libraries now default to the mean of the old rows, which is a better start but still carries no specific meaning). Until you fine-tune on examples that use them, the model cannot use them.",
        topic="ids-embedding", level=4),

    # ------------------------------------------------------------------
    # padding-masks
    # ------------------------------------------------------------------
    mcq("Why do we pad sequences in a batch?",
        ["A batch is one rectangular tensor, so rows need equal length",
         "A model gets more accurate when its inputs are longer",
         "A tokenizer can only return texts of exactly 512 tokens",
         "An attention mask can only be built from filler tokens"], 0,
        "What does stacking several texts into one array require?",
        "Batching needs equal lengths; padding adds filler tokens and an attention mask marks them as 'ignore'.",
        topic="padding-masks", level=1),
    out('batch = [[5, 8, 2], [7, 2]]\nPAD = 0\nL = max(len(s) for s in batch)\nids = [s + [PAD] * (L - len(s)) for s in batch]\nmask = [[1] * len(s) + [0] * (L - len(s)) for s in batch]\nprint(ids, mask)',
        ["[[5, 8, 2], [7, 2, 0]] [[1, 1, 1], [1, 1, 0]]",
         "[[5, 8, 2], [0, 7, 2]] [[1, 1, 1], [0, 1, 1]]",
         "[[5, 8, 2], [7, 2, 0]] [[0, 0, 0], [0, 0, 1]]",
         "[[5, 8, 2], [7, 2]] [[1, 1, 1], [1, 1]]"], 0,
        "Right padding; the mask is 1 for real tokens.",
        "The attention mask is 1 for real tokens and 0 for padding. It keeps padding from affecting the real tokens' representations.",
        topic="padding-masks", level=2),
    tf("In the attention mask, 1 means 'this is a real token, attend to it' and 0 means 'padding, ignore it'.", True,
       "Hugging Face convention.",
       "Real tokens get 1, padding gets 0. Inside attention, the 0 positions get a large negative score so softmax gives them about zero weight.",
       topic="padding-masks", level=1),
    out('ids = list(range(1, 11))           # 10 content tokens\nmax_len = 6\nkept = ids[:max_len - 2]            # leave room for [CLS] and [SEP]\nprint(["CLS"] + kept + ["SEP"])',
        ["['CLS', 1, 2, 3, 4, 'SEP']", "['CLS', 1, 2, 3, 4, 5, 6, 'SEP']", "['CLS', 1, 2, 3, 4, 5, 'SEP']", "[1, 2, 3, 4, 5, 6]"], 0,
        "max_len counts the special tokens too.",
        "Truncation must leave space for special tokens: 6 - 2 = 4 content tokens. Truncation silently drops text, so check how much you lose.",
        topic="padding-masks", level=2),
    mcq("You batch prompts for a decoder-only LLM (like GPT) to generate continuations. Which padding side is correct and why?",
        ["Left, so new tokens follow directly from the last real token",
         "Right, so new tokens can take the place of the pad tokens",
         "Either, because pad tokens don't take up positions in the batch",
         "Neither, because decoders can only take one prompt at a time"], 0,
        "Where in each row does the model write its next token?",
        "With right padding the model would continue after pad tokens. Left padding puts the real text flush against the generation point. (For training or encoders, right padding is fine.)",
        diagram="""
 right pad:  [Hi  there PAD PAD] -> next token after PAD (bad)
 left pad :  [PAD PAD Hi  there] -> next token after 'there'
""",
        topic="padding-masks", level=3),
    out('batch = [[5, 8, 2], [7, 2]]\nPAD = 0\nL = max(len(s) for s in batch)\nids = [[PAD] * (L - len(s)) + s for s in batch]\nprint([row[-1] for row in ids])',
        ["[2, 2]", "[2, 0]", "[5, 7]", "[0, 2]"], 0,
        "With left padding, where does each row's real text end?",
        "Left padding keeps every row's last element a real token, which is the position a decoder predicts from.",
        topic="padding-masks", level=3),
    mcq("Your training data has lengths from 20 to 2000 tokens. Padding every batch to the global max of 2000 wastes a lot of compute. What is the standard fix?",
        ["Pad each batch to its own longest item, so that less padding is needed",
         "Cut every example to 20 tokens, so that no padding is needed",
         "Remove the attention mask, so that the padding is not wasted",
         "Enlarge the vocabulary, so that long examples become shorter"], 0,
        "Most of the compute in a padded batch goes to tokens that are ignored.",
        "This is dynamic padding with length bucketing: pad per batch, not per dataset, and put similar lengths together. Some setups 'pack' several short examples into one sequence instead, which needs care so examples do not attend to each other.",
        topic="padding-masks", level=3),
    mcq("You mean-pool BERT token vectors to get a sentence vector but forget to use the attention mask. What goes wrong?",
        ["The sentence vector changes with the amount of padding in its batch",
         "The sentence vector is unchanged, since pad positions output zeros",
         "The sentence vector uses only [CLS], so the other words are lost",
         "The sentence vector gets longer, so shapes differ between batches"], 0,
        "Are the hidden states at pad positions zero?",
        "Pad positions still produce non-zero hidden states, and they get averaged in. Without masking, embeddings depend on the batch composition: a subtle, non-deterministic-looking bug.",
        topic="padding-masks", level=4),

    # ------------------------------------------------------------------
    # cost-quirks
    # ------------------------------------------------------------------
    out('words = 3000\ntokens = words / 0.75     # rule of thumb: 1 token ~ 0.75 English words\nprint(round(tokens))',
        ["4000", "2250", "3000", "3750"], 0,
        "Each token is smaller than a word, so tokens > words.",
        "With about 0.75 words per token, 3000 words is roughly 4000 tokens. It is a rough estimate for English only; code and other languages differ.",
        topic="cost-quirks", level=1),
    tf("A model's context window (e.g. 128k tokens) counts both your prompt and the model's reply.", True,
       "The reply is generated into the same sequence.",
       "Input + output share the window. A 127k-token prompt leaves only about 1k tokens for the answer.",
       topic="cost-quirks", level=1),
    out('in_tok, out_tok = 1500, 500\nprice_in, price_out = 3.0, 15.0   # dollars per 1M tokens\ncost = (in_tok * price_in + out_tok * price_out) / 1e6\nprint(round(cost * 1000, 2))     # cost for 1000 requests',
        ["12.0", "4.5", "9.0", "36.0"], 0,
        "Price input and output separately; output tokens are usually priced higher.",
        "1500 x 3 + 500 x 15 = 12,000 per million -> $0.012 per request -> $12 per 1000. Output tokens often dominate cost even when they are fewer.",
        topic="cost-quirks", level=2),
    mcq("Why do LLMs often miscount letters, e.g. 'How many r's are in strawberry?'",
        ["The model sees sub-word tokens, not separate letters",
         "The model sees only the first letters of a long word",
         "The model sees the word as <unk> when it is uncommon",
         "The model sees repeated letters merged into a single one"], 0,
        "What does the model actually receive as input?",
        "Characters are hidden inside tokens: 'strawberry' may arrive as 'str' + 'aw' + 'berry'. The model must have memorised each token's spelling to count letters; asking it to spell the word first or to use code helps.",
        topic="cost-quirks", level=2),
    mcq("In GPT-style tokenizers, 'hello' at the start of a text and ' hello' in the middle of a sentence usually become...",
        ["Different tokens, because the space is part of the second",
         "The same token, because spaces are removed before the lookup",
         "The same token, because position is added in a later layer",
         "Different tokens, because sentence position changes the ID"], 0,
        "Are spaces thrown away before the text is split into tokens?",
        "Most words exist in two versions: with and without a leading space (and often capitalised versions too). A prompt that ends in a trailing space can therefore push the model towards odd continuations.",
        topic="cost-quirks", level=2),
    tf("The same sentence translated into Hindi or Tamil usually costs MORE tokens than in English with a typical LLM tokenizer.", True,
       "Where did most of the tokenizer's training text come from?",
       "Merges are learned mostly from English-heavy data, so other scripts get fewer merges and fall back to short pieces or raw bytes. Users of those languages pay more and fit less into the context.",
       topic="cost-quirks", level=2),
    out('import re\nprint(re.findall(r"\\d{1,3}", "1234567"))',
        ["['123', '456', '7']", "['1', '234', '567']", "['1234567']", "['1', '2', '3', '4', '5', '6', '7']"], 0,
        "The regex groups up to three digits at a time, scanning left to right.",
        "GPT-4's cl100k tokenizer splits numbers into chunks of up to 3 digits from the left, so the chunks do not line up with place value (thousands, millions). That is one reason LLM arithmetic is fragile.",
        topic="cost-quirks", level=3),
    out('import re\npattern = r" ?\\w+| ?[^\\w\\s]+"\nprint(re.findall(pattern, "Hello, world!"))',
        ["['Hello', ',', ' world', '!']", "['Hello', ', world', '!']", "['Hello,', 'world!']", "['Hello', ' ', ',', 'world', '!']"], 0,
        "An optional space is glued to the FRONT of the next word.",
        "A simplified GPT-2 pre-tokenisation regex: words carry their leading space (' world'), punctuation is split off. BPE merges then run inside each chunk.",
        topic="cost-quirks", level=3),
    mcq("Why do some tokenizers (e.g. Llama 1/2) split every number into single digits?",
        ["So that every number is built from the same ten tokens",
         "So that every number takes up fewer tokens than before",
         "So that every number gets an embedding vector of its own",
         "So that digits can be stored as valid UTF-8 characters"], 0,
        "How might a tokenizer built on frequency treat 1234 and 1235?",
        "If numbers merge arbitrarily ('1234' as one token, '1235' as two), the model sees inconsistent patterns. Digit-splitting costs more tokens but helps arithmetic.",
        topic="cost-quirks", level=3),
    mcq("'Glitch tokens' like ' SolidGoldMagikarp' made early GPT models behave strangely. What was the cause?",
        ["The model rarely saw it in training, so its embedding stayed near random",
         "The model saw it too often in training, so its embedding grew too large",
         "It was longer than the context window, so the input was cut in the middle",
         "It was reserved as a control token, so typing it switched the model's mode"], 0,
        "The tokenizer and the model were trained on different datasets.",
        "The token was common in the text used to train the tokenizer but rare in the model's own training data, so it got almost no gradient updates. Its embedding is close to its random start, and the model's output becomes unpredictable when it sees it.",
        topic="cost-quirks", level=4),
    mcq("A prompt ends with 'The answer is ' (trailing space) and output quality drops. What is the most likely tokenizer reason?",
        ["A lone space token before a word is rare in the training text",
         "A trailing space is removed, so the last word is cut off too",
         "A trailing space is read as EOS, so the model wants to stop",
         "A lone space becomes <unk>, so the model loses the question"], 0,
        "How would ' 42' usually be split in the training text?",
        "In training text, the space usually belongs to the next token (' 42'). Ending a prompt with a bare space forces an unusual split and pushes the model off-distribution. This is why some libraries use 'token healing': they back up one token before generating.",
        topic="cost-quirks", level=4),

    # ------------------------------------------------------------------
    # templates-mismatch
    # ------------------------------------------------------------------
    mcq("What is a chat template?",
        ["The format that turns role-tagged messages into one training-style string",
         "The set of ready-made answers that the model copies for common questions",
         "The list of rules that decides which user messages are safe to answer",
         "The layout that decides how message bubbles are drawn on the screen"], 0,
        "How does a list of messages reach a model that reads only tokens?",
        "Each chat model was fine-tuned with a specific format, including special tokens, e.g. '<|im_start|>user\\nHi<|im_end|>'. The template turns a list of {role, content} messages into exactly that format.",
        topic="templates-mismatch", level=1),
    out('msgs = [{"role": "system", "content": "Be brief."},\n        {"role": "user", "content": "Hi"}]\ns = "".join(f"<|im_start|>{m[\'role\']}\\n{m[\'content\']}<|im_end|>\\n" for m in msgs)\ns += "<|im_start|>assistant\\n"      # generation prompt\nprint(s.count("<|im_start|>"), s.endswith("assistant\\n"))',
        ["3 True", "2 True", "2 False", "3 False"], 0,
        "Two messages plus one more opening tag at the end.",
        "The final '<|im_start|>assistant\\n' is the 'generation prompt' (add_generation_prompt=True). It tells the model it is now the assistant's turn to speak.",
        topic="templates-mismatch", level=2),
    mcq("You call a chat model with a plain prompt string instead of applying its chat template. What is the typical symptom?",
        ["It rambles or continues your text like a document",
         "It raises an error, as the role markers are missing",
         "It gives the same answer, as the words are the same",
         "It answers in another language than the one you used"], 0,
        "The model learned to follow the format it was trained on.",
        "Chat models are trained on templated conversations. Without the role markers they act more like a base model doing autocomplete.",
        topic="templates-mismatch", level=2),
    tf("Different model families (Llama, Mistral, Qwen) use different chat templates, so a prompt formatted for one is wrong for another.", True,
       "[INST]...[/INST] vs <|im_start|> vs <|start_header_id|>.",
       "Templates differ in special tokens and layout. Always use the template shipped with the model's own tokenizer (tokenizer.apply_chat_template).",
       topic="templates-mismatch", level=2),
    out('template_out = "<s> [INST] Hi [/INST]"     # template already adds BOS\nids = ["<s>"] + template_out.split()      # tokenizer adds BOS again\nprint(ids[:3])',
        ["['<s>', '<s>', '[INST]']", "['<s>', '[INST]', 'Hi']", "['[INST]', 'Hi', '[/INST]']", "['<s>', '[INST]', '[/INST]']"], 0,
        "Two different steps each add a start token.",
        "The double-BOS bug: the template text already starts with <s>, then encoding with add_special_tokens=True adds another. Quality drops quietly. Tokenise template output with add_special_tokens=False.",
        topic="templates-mismatch", level=3),
    mcq("You fine-tune with one chat format and serve with a different one (e.g. a different system-prompt layout). What usually happens?",
        ["It still answers, but noticeably worse than it should",
         "It stops with a template error on the very first request",
         "It answers equally well, as formatting tokens are ignored",
         "It goes back to giving exactly the base model's answers"], 0,
        "Fine-tuning teaches patterns of tokens, including the formatting tokens.",
        "Train/serve skew: the same bug class as a feature pipeline that differs between training and production. Keep one template and test it end-to-end.",
        analogy="Like a client and server disagreeing on the API schema: requests still arrive but are misread.",
        topic="templates-mismatch", level=3),
    mcq("You load model A's weights but accidentally use model B's tokenizer (same vocabulary size). What happens?",
        ["It runs but outputs garbage, as each ID now means another token",
         "It fails with a shape error, as the embedding rows don't match",
         "It works normally, as the two vocabularies have the same size",
         "It runs but more slowly, as each ID is converted on the way in"], 0,
        "What does the model use an ID for?",
        "The silent failure is the worst kind: shapes match, so nothing crashes. Always load the tokenizer from the same checkpoint as the model.",
        analogy="Like reading a database dump with the wrong schema: every column is filled, but with the wrong data.",
        topic="templates-mismatch", level=3),
    mcq("While fine-tuning a chat model you set labels = input_ids for the whole templated conversation. What subtle problem does this cause?",
        ["The model also learns to write the user and system messages",
         "The model can't compute a loss, as the inputs equal the labels",
         "The model learns only from the last message of each conversation",
         "The model never sees the template tokens, so it can't use them"], 0,
        "Which tokens now count towards the loss?",
        "The usual fix is to set the labels to -100 for every non-assistant token ('train on completions only'). Otherwise capacity is spent imitating users, and the model can learn to write user turns itself.",
        topic="templates-mismatch", level=4),
    mcq("A fine-tuned model never stops generating at inference. The chat template ends assistant turns with '<|im_end|>', but generation is configured to stop on '</s>'. What is the fix?",
        ["Set the stop token to the one that ends the model's turns",
         "Raise max_new_tokens so the model has room to finish",
         "Lower the temperature so the model picks EOS more often",
         "Add padding after each prompt so the model sees an end"], 0,
        "Compare what the model emits with what the loop checks for.",
        "A stop-token mismatch: the model correctly outputs <|im_end|>, but the loop only stops on </s>, so it keeps generating the next fake turn. Set eos_token_id (or a list of stop IDs) to match the template.",
        topic="templates-mismatch", level=4),
    tf("Counting tokens with one model's tokenizer gives an exact cost estimate for a different provider's model.", False,
       "Do different models share one vocabulary?",
       "Each model family has its own tokenizer, and the same text can differ by 20% or more in token count. Budget and truncate with the tokenizer of the model you are actually calling.",
       topic="templates-mismatch", level=4),

    # ------------------------------------------------------------------
    # tokenizer-code (round 2)
    # ------------------------------------------------------------------
    out("""from collections import Counter
corpus = ["the cat sat", "the dog sat", "a cat ran"]
counts = Counter(w for s in corpus for w in s.split())
vocab = ["<pad>", "<unk>"] + sorted(w for w, n in counts.items() if n >= 2)
print(vocab)""",
        ["['<pad>', '<unk>', 'cat', 'sat', 'the']",
         "['<pad>', '<unk>', 'the', 'cat', 'sat']",
         "['<pad>', '<unk>', 'a', 'cat', 'dog', 'ran', 'sat', 'the']",
         "['cat', 'sat', 'the']"], 0,
        "Only words seen at least twice survive, and sorted() orders them.",
        "Words seen once ('dog', 'a', 'ran') are dropped and will map to <unk> later. Special tokens go first so their IDs (0 and 1) never move. A min-frequency cut-off is how word vocabularies stay small, and it is exactly why they lose rare words. The tempting first-seen order is wrong because sorted() reorders alphabetically.",
        question="Building a word vocabulary with a minimum frequency of 2. What does this print?",
        topic="tokenizer-code", level=2),
    out("""vocab = {"<unk>": 0, "hello": 1, "world": 2}
inv = {i: w for w, i in vocab.items()}
ids = [vocab.get(w, 0) for w in "Hello  world!".lower().split()]
print(ids, " ".join(inv[i] for i in ids))""",
        ["[1, 0] hello <unk>", "[1, 2] hello world", "[1, 2] Hello  world!", "KeyError"], 0,
        "split() keeps the '!' glued to 'world'.",
        "'world!' is not in the vocabulary, so it becomes <unk>; the capital H and the double space are lost too. For this tokenizer decode(encode(text)) != text. Byte-level BPE is lossless by design, which matters when a model must reproduce code, URLs or exact quotes. No KeyError, because dict.get has a default.",
        question="A word-level encode/decode round trip. What does this print?",
        topic="tokenizer-code", level=3),
    mcq("A modern tokenizer library runs four stages. In which order?",
        ["Normalise -> pre-tokenise -> model -> post-process",
         "Pre-tokenise -> model -> normalise -> post-process",
         "Model -> normalise -> pre-tokenise -> post-process",
         "Post-process -> normalise -> model -> pre-tokenise"], 0,
        "Where would lowercasing belong, and where would adding [CLS] belong?",
        "Normalisation (Unicode NFKC, lowercasing for uncased models) cleans the raw string. Pre-tokenisation splits it into word-like chunks so merges never cross them. The model stage applies the learned merges or vocabulary (BPE, WordPiece or Unigram). Post-processing adds special tokens. When a tokenizer misbehaves, inspect each stage's output separately, like bisecting a bug.",
        diagram="""
 "Héllo world"
   | normalise     -> "héllo world"
   | pre-tokenise  -> ["héllo", " world"]
   | model (BPE)   -> ["h", "éllo", " world"]
   | post-process  -> ["<s>", "h", "éllo", " world", "</s>"]
""",
        analogy="Like an HTTP middleware chain: each stage has one job, and the order matters.",
        topic="tokenizer-code", level=3),
    out(r"""import re
text = "New York rocks"
offsets = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
print(offsets, text[offsets[1][0]:offsets[1][1]])""",
        ["[(0, 3), (4, 8), (9, 14)] York", "[(0, 3), (3, 8), (8, 14)] York",
         "[(0, 2), (4, 7), (9, 13)] Yor", "[(0, 4), (4, 9), (9, 14)] York "], 0,
        "end is exclusive, like a Python slice.",
        "Each token gets a (start, end) character span into the ORIGINAL text, end exclusive. Offsets are how NER labels or a QA answer span predicted on tokens are mapped back to exact characters for highlighting. Hugging Face fast tokenizers return them with return_offsets_mapping=True.",
        question="Computing token offsets for a whitespace tokenizer. What does this print?",
        topic="tokenizer-code", level=3),
    out("""pieces = {1: "▁Hello", 2: "▁world", 3: "!"}
def decode(ids):
    return "".join(pieces[i] for i in ids).replace("▁", " ").lstrip(" ")
streamed = "".join(decode([i]) for i in [1, 2, 3])
print(repr(streamed), repr(decode([1, 2, 3])))""",
        ["'Helloworld!' 'Hello world!'", "'Hello world!' 'Hello world!'",
         "' Hello world!' 'Hello world!'", "'Hello world !' 'Hello world!'"], 0,
        "decode() strips the leading space of whatever it is given.",
        "SentencePiece-style decoding drops the space marker at the start of a text. Call it one token at a time and every word loses its space. Streaming servers instead keep all IDs, decode the whole prefix each step and emit only the new suffix; that also handles tokens that end mid-character. A classic bug in hand-rolled streaming UIs.",
        question="Streaming output by decoding each token on its own. What does this print?",
        topic="tokenizer-code", level=4),
    mcq("Your legal corpus tokenizes poorly with a pretrained model's tokenizer. A teammate trains a brand-new BPE tokenizer on the legal text (same vocabulary size) and keeps fine-tuning the same pretrained model with it. What happens?",
        ["Most IDs now mean other strings, so most of the pretraining is wasted",
         "Most IDs keep their meaning, so only the rare legal words are affected",
         "The IDs are remapped on loading, so the model keeps what it has learned",
         "The IDs fit the same table, so the model improves on legal text at once"], 0,
        "What is each row of the embedding table tied to?",
        "The embedding table is keyed by ID. A new tokenizer reassigns IDs, so every row now belongs to the wrong token: no crash, but you have thrown away what the model knew. Safe options: add a few hundred domain tokens (new rows, resize, train them), or accept the old splits. Swapping tokenizers is only done with expensive embedding-transfer tricks and continued pretraining.",
        analogy="Like re-numbering every primary key in a database but keeping the old foreign keys.",
        topic="tokenizer-code", level=4),
    mcq("Your fine-tuning GPU sits at 30% utilisation. Profiling shows the time goes to tokenizing each example in a Python loop inside the Dataset's __getitem__. What is the best fix?",
        ["Tokenize the dataset once in batches and cache the token IDs",
         "Move to a bigger GPU that finishes each training step sooner",
         "Pick a smaller vocabulary so that each lookup takes less time",
         "Lower the batch size so that fewer examples wait in the queue"], 0,
        "Does the result of this work differ from one epoch to the next?",
        "Tokenization is deterministic, so redoing it every epoch is pure waste. Pre-tokenize once with a fast (Rust-backed) tokenizer, e.g. a batched map over the dataset, store the IDs, and let the data loader only pad and collate. A bigger GPU would idle even more.",
        analogy="Like compiling assets at build time instead of on every request.",
        topic="tokenizer-code", level=3),
    out("""import unicodedata
s = "ﬁle ２０２４"
n = unicodedata.normalize("NFKC", s)
print(n, len(s), len(n))""",
        ["file 2024 8 9", "ﬁle ２０２４ 8 8", "file 2024 9 9", "file ２０２４ 8 9"], 0,
        "NFKC turns compatibility characters (ligatures, full-width digits) into plain ones.",
        "The single ligature character 'ﬁ' becomes the two letters 'fi', and full-width digits become ASCII digits, so the model sees ordinary 'file 2024'. But the normalised string is longer, so offsets computed on it do not line up with the original text. Tokenizer libraries keep an alignment map for this; if you slice the original string with normalised offsets, highlights drift.",
        question="Unicode NFKC normalisation, as many tokenizers do first. What does this print?",
        topic="tokenizer-code", level=4),
    fill("To get each token's (start, end) character span from a Hugging Face fast tokenizer, pass ____=True.", "return_offsets_mapping",
         "It returns a mapping of offsets.",
         "tokenizer(text, return_offsets_mapping=True) adds an 'offset_mapping' list of (start, end) pairs; special tokens get (0, 0). It is the standard way to map token-level predictions (NER, QA spans) back to characters.",
         topic="tokenizer-code", level=3),
    # ------------------------------------------------------------------
    # context-budget (round 2)
    # ------------------------------------------------------------------
    tf("If a prompt uses 127,000 tokens of a 128,000-token context window, the model can reply with at most about 1,000 tokens.", True,
       "The window is shared by the prompt and the reply.",
       "The context window is one budget for input plus output. A huge prompt leaves little room for the answer, and the reply is cut off at the limit. Always reserve output tokens before you fill the prompt.",
       topic="context-budget", level=1),
    mcq("A model has an 8,192-token window. Your system prompt is 600 tokens, the user question 300, and you reserve 1,024 tokens for the answer. How many tokens of chat history can you include?",
        ["6,268", "7,292", "8,192", "5,244"], 0,
        "What else has to share the window with the history?",
        "8,192 - 600 - 300 - 1,024 = 6,268. Forgetting the reply reserve gives 7,292, and the answer then gets truncated. This budget is computed with the real tokenizer on every request; trim the oldest history to fit.",
        diagram="""
 |<------------------ 8,192 tokens ------------------>|
 | system 600 | history ? | question 300 | reply 1,024 |
""",
        topic="context-budget", level=2),
    fill("In a Hugging Face tokenizer call, pass ____=True together with max_length to cut longer inputs down to size.", "truncation",
         "The opposite of padding.",
         "tokenizer(text, truncation=True, max_length=512) cuts anything longer. Without it, a long input either raises an error later in the model or silently exceeds the position limit. Truncation leaves room for the special tokens automatically.",
         topic="context-budget", level=2),
    out("""ids = list(range(10))
size, overlap = 4, 1
chunks = [ids[i:i + size] for i in range(0, len(ids), size - overlap)]
print(chunks)""",
        ["[[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9], [9]]",
         "[[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9]]",
         "[[0, 1, 2, 3], [4, 5, 6, 7], [8, 9]]",
         "[[0, 1, 2, 3], [2, 3, 4, 5], [4, 5, 6, 7], [6, 7, 8, 9]]"], 0,
        "The window moves by size - overlap = 3 each step; when does range() stop?",
        "Starts are 0, 3, 6, 9. The last chunk [9] is only a copy of the previous chunk's tail: a tiny, useless chunk that still costs an embedding and pollutes search results. Stop at len(ids) - overlap, or merge a short tail into the previous chunk.",
        diagram="""
 tokens: 0 1 2 3 4 5 6 7 8 9
 chunk1: 0 1 2 3
 chunk2:       3 4 5 6
 chunk3:             6 7 8 9
 chunk4:                   9   <- duplicate tail
""",
        question="Sliding-window chunking of token IDs with overlap. What does this print?",
        topic="context-budget", level=3),
    mcq("You split documents into 2,000-character chunks for an embedding model with a 512-token limit. English chunks retrieve well, but Japanese text and source code retrieve badly. What is the most likely cause?",
        ["Those chunks exceed 512 tokens, so their tails are cut off unseen",
         "Those chunks are under 512 tokens, so they hold too little content",
         "Those chunks are rejected by the vector store for being too long",
         "Those chunks contain no spaces, so the encoder returns empty vectors"], 0,
        "Characters per token is about 4 for English. Is it the same for Japanese or code?",
        "Japanese and code use more tokens per character than English prose, so a 2,000-character chunk can be 1,000+ tokens. Most embedding pipelines truncate without warning, so half the chunk is invisible to search. Budget chunks in tokens, using the embedding model's own tokenizer, not in characters or words.",
        topic="context-budget", level=3),
    mcq("A chat app's history no longer fits the window. Which truncation strategy is usually right?",
        ["Keep the system prompt and newest turns; drop or summarise the oldest",
         "Keep the system prompt and oldest turns; drop or summarise the newest",
         "Keep all of the turns; drop the system prompt, which never changes",
         "Keep all of the turns; cut every message down to its first ten tokens"], 0,
        "Which part of the history does the next reply depend on most?",
        "The latest turns hold the current question and context; the system prompt holds the rules. Default right truncation would cut off the newest message, the very thing the user just asked. Tokenizers expose this as truncation_side='left'; chat frameworks usually drop or summarise whole old turns.",
        topic="context-budget", level=3),
    fill("1,000 tokens are chunked with size 256 and overlap 32 (step 224), with chunk starts 0, 224, 448, ... while start < 1000 - 32. The number of chunks is ____.", "5",
         "List the starts: add 224 until you pass 968.",
         "Starts are 0, 224, 448, 672 and 896, so 5 chunks, the last one 104 tokens long. You embed 4 x 256 + 104 = 1,128 tokens for 1,000 tokens of text: overlap is a real storage and cost overhead (about 13% here) traded for not cutting facts in half.",
         topic="context-budget", level=3),
    mcq("Extractive QA over a 3,000-token document with a 512-token encoder. You split the document into non-overlapping 512-token windows. Accuracy drops for answers near window edges. What is the standard fix?",
        ["Overlap the windows, then take the best-scoring span across them",
         "Raise the maximum length to 3,000 and feed the document in one go",
         "Shrink the windows to 128 tokens, so that each has fewer edges",
         "Truncate from the left, so that the end of the document is kept"], 0,
        "An answer cut in half by a boundary cannot be extracted from either half.",
        "With hard boundaries, an answer that straddles a cut exists in no single window. Overlapping windows (return_overflowing_tokens with a stride such as 128 in Hugging Face) make sure each short span appears whole somewhere. The model's position limit is fixed by pretraining, so simply raising max_length fails.",
        diagram="""
 no overlap: [....win1....][....win2....]
                       answer^^^^  <- split
 stride:     [....win1....]
                  [....win2....]   <- answer whole here
""",
        topic="context-budget", level=4),
    out("""layers, kv_heads, head_dim, bytes_per = 32, 8, 128, 2   # fp16, grouped-query attention
per_token = 2 * layers * kv_heads * head_dim * bytes_per   # 2 = keys and values
print(per_token, per_token * 8192 / 2**30)""",
        ["131072 1.0", "65536 0.5", "131072 8.0", "4096 0.03125"], 0,
        "Every token in the context keeps a key AND a value vector in every layer.",
        "2 x 32 x 8 x 128 x 2 bytes = 128 KiB per token, so one 8,192-token sequence holds 1 GiB of KV cache. A batch of 16 such users needs 16 GiB on top of the weights. That is why long contexts are expensive to serve, not just to bill, and why providers limit and price by tokens.",
        question="KV-cache memory for one 8,192-token sequence. What does this print?",
        topic="context-budget", level=4),
    mcq("Your provider offers prompt (prefix) caching. You put the current timestamp on the first line of a 3,000-token system prompt that is otherwise identical on every call. What happens?",
        ["Almost every call misses the cache, as the prefix differs from the start",
         "Almost every call hits the cache, as only one line of the prompt differs",
         "Only the first line is recomputed, as the cache skips over changed tokens",
         "Only the first call is cached, as later ones reuse its old timestamp"], 0,
        "How much of the prompt, counted from its first token, is identical in two calls?",
        "Prefix caching stores the KV cache for a token prefix. Any change at position k invalidates everything after k. A timestamp at the top means no shared prefix at all, so you pay full price and latency every time. Order prompts as: fixed instructions, then tools and examples, then per-request data.",
        analogy="Like adding ?t=<now> to a CDN URL: every request becomes a cache miss.",
        topic="context-budget", level=4),
    # ------------------------------------------------------------------
    # deeper L3/L4 on existing topics (round 2)
    # ------------------------------------------------------------------
    out("""import unicodedata
a = "café"
b = unicodedata.normalize("NFD", a)
print(a == b, len(a), len(b), len(b.encode("utf-8")))""",
        ["False 4 5 6", "True 4 4 5", "False 4 5 5", "True 4 5 6"], 0,
        "NFD splits 'é' into 'e' plus a combining accent.",
        "Both strings render as 'café', but NFD stores 5 code points (6 UTF-8 bytes), so a byte-level tokenizer produces different tokens for them. Exact-match dedupe, cache keys and keyword search all miss. Normalise text (usually NFC) once at ingestion, the same way on the indexing and query paths.",
        question="Two visually identical strings. What does this print?",
        topic="byte-level", level=3),
    mcq("Some SentencePiece tokenizers contain 256 tokens named like '<0xE2>' or '<0x9C>'. What are they for?",
        ["To spell a character missing from the vocabulary as its UTF-8 bytes",
         "To hold the special tokens, whose IDs are written in hexadecimal",
         "To pad sequences, so that their length is a multiple of 256 tokens",
         "To store the numbers 0 to 255, so that arithmetic needs one token"], 0,
        "What kind of value runs from 0x00 to 0xFF?",
        "This is byte fallback. It gives a character-level SentencePiece model the 'never unknown' guarantee of byte-level BPE. A rare 4-byte emoji costs 4 byte tokens instead of collapsing to <unk>. Consequence: rare scripts are representable but expensive, and decoding a single byte token alone gives a broken character.",
        topic="byte-level", level=4),
    out("""import codecs
data = "é!".encode("utf-8")
dec = codecs.getincrementaldecoder("utf-8")()
print([dec.decode(data[i:i + 1]) for i in range(len(data))])""",
        ["['', 'é', '!']", "['�', '�', '!']", "['é', '!']", "UnicodeDecodeError"], 0,
        "An incremental decoder may hold bytes back until a character is complete.",
        "'é' is two bytes. Fed the first byte alone, the incremental decoder returns '' and buffers it; the second byte completes 'é'. Decoding each byte token with bytes.decode(errors='replace') would print two U+FFFD marks instead. Streaming LLM output must buffer like this, because byte-level tokens can end mid-character.",
        diagram="""
 bytes : C3      A9      21
 out   : ''      'é'     '!'
          ^ buffered, waiting for the rest
""",
        question="Decoding a UTF-8 stream one byte at a time. What does this print?",
        topic="byte-level", level=4),
    mcq("Training with batch 8, sequence length 4,096 and a 128k-token vocabulary, roughly how big is the fp32 logits tensor (batch x seq x vocab x 4 bytes) alone?",
        ["About 17 GB",
         "About 1.7 GB",
         "About 170 MB",
         "About 170 GB"], 0,
        "Multiply the four numbers, then convert: 10⁹ bytes is about 1 GB.",
        "8 x 4,096 x 128,000 x 4 bytes is about 16.8e9 bytes (15.6 GiB), many times the size of one layer's hidden states. That is why big-vocabulary training often computes the loss in chunks or with fused cross-entropy kernels. A big vocabulary costs output-layer memory, not just embedding rows.",
        topic="vocab-size", level=3),
    tf("Doubling a BPE vocabulary (e.g. 64k to 128k merges) roughly halves the number of tokens per text.", False,
       "Which merges are added last: frequent pairs or rare ones?",
       "The extra merges are the rarest pairs, so gains shrink fast: going from 32k to 128k typically cuts English token counts by only around 10-20% (more for code and other languages). Meanwhile embedding and softmax costs double, and rare tokens get fewer training updates. Vocabulary growth has strongly diminishing returns.",
       topic="vocab-size", level=4),
    out("""vocab, d_model, total = 256_000, 2048, 2_000_000_000
emb = vocab * d_model
print(round(emb / total * 100, 1), round(2 * emb / total * 100, 1))""",
        ["26.2 52.4", "2.6 5.2", "26.2 26.2", "13.1 26.2"], 0,
        "256,000 x 2,048 is about 524 million parameters.",
        "One vocab x d matrix is 26% of a 2B model; with untied input and output matrices it would be 52%, half the model spent on lookup tables. This is why small models tie embeddings, and why vocabulary size is a bigger decision at small scale than for a 70B model where the same matrix is under 1%.",
        question="Share of a 2B-parameter model spent on vocabulary matrices (tied vs untied). What does this print?",
        topic="vocab-size", level=4),
    out("""a, b, max_len = list(range(10)), list(range(6)), 12
budget = max_len - 3                 # [CLS] a [SEP] b [SEP]
while len(a) + len(b) > budget:
    if len(a) >= len(b):
        a.pop()
    else:
        b.pop()
print(len(a), len(b))""",
        ["4 5", "3 6", "9 0", "5 4"], 0,
        "Three special tokens are reserved first; then remove one token at a time from the longer side.",
        "The budget is 12 - 3 = 9. 'longest_first' trims the longer sequence one token at a time, so both shrink toward equal length: (4, 5). Forgetting the 3 special tokens gives over-long inputs; 'only_second' would instead cut b to 0 here. Pick the strategy deliberately: for QA you usually truncate only the context, never the question.",
        question="'longest_first' truncation of a sentence pair to max_length 12. What does this print?",
        topic="special-tokens", level=3),
    mcq("A model was trained with a BOS token at the start of every sequence. You score sentences by log-probability but tokenize with add_special_tokens=False. What is the effect?",
        ["Scores get less reliable, as the first token lacks its usual context",
         "Scores stay the same, as BOS stands for no word and adds no information",
         "Scores get more reliable, as no attention is spent on an empty token",
         "Scores can't be computed, as the model raises an error without a BOS"], 0,
        "In training, what did the model see before the first word?",
        "Many models use BOS as an attention 'sink' and as the context for the first token. Without it the first word can't be scored at all, and every later prediction is slightly out of distribution, which shows up as worse perplexity and odd rankings. Match the training format exactly: same special tokens, same template.",
        topic="special-tokens", level=3),
    tf("A BERT *uncased* tokenizer lowercases and strips accents during normalisation, so 'Café' and 'cafe' produce the same tokens.", True,
       "'Uncased' changes more than capital letters.",
       "Uncased BERT normalisation lowercases and removes accents (NFD then drop combining marks). Fine for English search, harmful for languages where accents change meaning (Spanish 'año' vs 'ano'). Pick a cased or multilingual model when diacritics matter.",
       topic="wordpiece-unigram", level=3),
    tf("Byte-level 'tokenizer-free' models (e.g. ByT5) avoid tokenizer bugs and unknown words, at the price of sequences several times longer.", True,
       "One token per byte.",
       "Every byte is a token, so there is no vocabulary to mismatch and no OOV, and spelling is visible to the model. But English sequences get about 4x longer and attention cost grows with length squared, so such models are slower for the same text. Sub-words remain the practical default.",
       topic="granularity", level=3),
    out("""merges = [("h", "e"), ("he", "l"), ("l", "o")]
def enc(s):
    t = list(s)
    for a, b in merges:
        out, i = [], 0
        while i < len(t):
            if i + 1 < len(t) and (t[i], t[i + 1]) == (a, b):
                out.append(a + b); i += 2
            else:
                out.append(t[i]); i += 1
        t = out
    return t
print(enc("he") + enc("lo"), enc("helo"))""",
        ["['he', 'lo'] ['hel', 'o']", "['he', 'lo'] ['he', 'lo']", "['hel', 'o'] ['hel', 'o']", "['h', 'e', 'l', 'o'] ['hel', 'o']"], 0,
        "In the joined string, merge 2 ('he' + 'l') fires before merge 3 can make 'lo'.",
        "Tokenization is not compositional: encode(a) + encode(b) can differ from encode(a + b). Here the joined string grabs 'hel' first. In practice, building a prompt by concatenating token-ID lists (template IDs + user IDs) produces sequences the model never saw in training. Render the full string and tokenize it once, or follow the template's documented rules.",
        question="Encoding two pieces separately versus the joined string. What does this print?",
        topic="bpe", level=4),
    mcq("Two teams train BPE on the same corpus with the same target vocabulary size but get different merge lists. Assuming the same normalisation and pre-tokenisation, what is the most likely cause?",
        ["Ties between equally frequent pairs were broken differently",
         "The merges were started from different random initial values",
         "The gradient descent steps were run with different seeds",
         "The longest words were merged first by one team, last by the other"], 0,
        "BPE training is greedy and deterministic, except for one detail.",
        "BPE training has no randomness and no gradients. When two pairs have the same count, the winner depends on the implementation (insertion order, lexicographic order). An early tie decided differently changes which pairs exist afterwards, so the lists diverge. This is why the merges file is part of the model artifact: never retrain it and expect the same IDs.",
        topic="bpe", level=4),
    mcq("You add 50 new tokens and resize the embeddings. The new rows are random with a much larger norm than the trained rows. Early fine-tuning shows a loss spike and the model starts emitting the new tokens everywhere. What is a better initialisation?",
        ["Set the new rows to the mean of the existing embeddings",
         "Set the new rows to zeros and keep them frozen from then on",
         "Set the new rows to copies of the EOS token's embedding",
         "Keep the new rows random, but raise the learning rate"], 0,
        "With tied weights, a large output row means a large logit for that token.",
        "Random rows of large norm produce large logits, so the model predicts the new tokens with high probability before training has taught it anything. Mean initialisation keeps them 'average' and harmless; sub-token mean initialisation even gives them a sensible starting meaning. Recent library versions do mean-resizing by default for this reason.",
        topic="ids-embedding", level=4),
    out("""import torch
scores = torch.tensor([[1.0, 2.0, 3.0]])
mask = torch.tensor([[1, 1, 0]])
scores = scores.masked_fill(mask == 0, float("-inf"))
w = torch.softmax(scores, dim=-1)
print([round(x, 3) for x in w[0].tolist()])""",
        ["[0.269, 0.731, 0.0]", "[0.09, 0.245, 0.665]", "[0.333, 0.333, 0.333]", "[0.5, 0.5, 0.0]"], 0,
        "exp(-inf) is 0; the remaining two scores are renormalised.",
        "The padded position gets exactly zero weight and the real tokens share all of it: softmax([1, 2]) = [0.269, 0.731]. Multiplying the weights by the mask AFTER the softmax would zero the padding but leave the rest summing to less than 1. Masking goes in before the softmax, as an additive -inf (or a very large negative number).",
        question="Applying an attention mask before the softmax. What does this print?",
        topic="padding-masks", level=3),
    out("""import torch
scores = torch.tensor([[1.0, 2.0, 3.0]])
mask = torch.tensor([[0, 0, 0]])            # an all-padding row
w = torch.softmax(scores.masked_fill(mask == 0, float("-inf")), dim=-1)
print(w.tolist(), torch.isnan(w).any().item())""",
        ["[[nan, nan, nan]] True", "[[0.0, 0.0, 0.0]] False", "[[0.333, 0.333, 0.333]] False", "RuntimeError"], 0,
        "softmax of all -inf is 0 / 0.",
        "Every score is -inf, so softmax computes 0/0 = NaN, and NaN then spreads through the layer, the loss and the gradients: one empty example can NaN a whole training run. Fixes: drop empty examples, mask with torch.finfo(dtype).min instead of -inf, or make sure every sequence has at least one real token (such as BOS).",
        question="Masking a row where every position is padding. What does this print?",
        topic="padding-masks", level=4),
    out("""import torch
import torch.nn.functional as F
logits = torch.tensor([[2., 0., 0., 0.], [0., 2., 0., 0.], [0., 0., 0., 0.]])
labels = torch.tensor([0, 1, -100])          # last position is padding
print(round(F.cross_entropy(logits, labels).item(), 4))""",
        ["0.3408", "0.6893", "0.2272", "IndexError"], 0,
        "-100 is cross_entropy's default ignore_index; the mean is over the remaining positions.",
        "Each real position has loss -log(e^2 / (e^2 + 3)) = 0.3408, and the -100 position is skipped entirely, including in the average. 0.6893 would include a uniform loss for the pad; 0.2272 would count it as zero but still divide by 3. This is why padded labels are set to -100.",
        question="Cross-entropy with a padded label. What does this print?",
        topic="padding-masks", level=3),
    mcq("Why are output tokens usually priced higher, and slower, than input tokens?",
        ["Input is read in one parallel pass; output needs a pass per token",
         "Input is stored for a few minutes; output is stored permanently",
         "Input uses the small vocabulary; output uses a much larger one",
         "Input tokens are short strings; output tokens are longer strings"], 0,
        "How many forward passes does a 500-token reply need?",
        "Prefill reads the whole prompt at once and keeps the GPU busy. Decoding is sequential: one token per step, limited by memory bandwidth. So latency grows with the reply length, and providers price output tokens several times higher. Practical lever: ask for short, structured answers.",
        topic="cost-quirks", level=3),
    mcq("A chat app re-sends the full conversation every turn, and each turn adds 200 tokens. Over 10 turns, roughly how many input tokens are billed in total?",
        ["11,000", "2,000", "20,000", "4,000"], 0,
        "Turn t sends all t turns so far.",
        "Billed input = 200 x (1 + 2 + ... + 10) = 200 x 55 = 11,000, growing quadratically with conversation length while the visible text is only 2,000 tokens. Fixes: summarise old turns, cap history, and use prefix caching so the repeated prefix is cheaper.",
        analogy="Like a stateless HTTP API with no session: every request re-uploads the entire cart.",
        topic="cost-quirks", level=3),
    tf("Putting pretty-printed JSON (indentation and newlines) into a prompt costs noticeably more tokens than the same JSON minified.", True,
       "Whitespace is text, and text is tokens.",
       "Indentation, newlines and repeated long keys all become tokens. For large tool results or few-shot examples, minifying JSON, dropping null fields and shortening keys can cut prompt size a lot. Check with the real tokenizer before and after.",
       topic="cost-quirks", level=3),
    mcq("The same Python file costs far more tokens with a tokenizer trained mostly on prose than with one built for code. What is the main reason?",
        ["It has few tokens for indentation and code identifiers",
         "It has no tokens for brackets, so each becomes <unk>",
         "It keeps the comments, which a code tokenizer removes",
         "It reads the file twice, once as prose and once as code"], 0,
        "What does source code contain a lot of that prose doesn't?",
        "Tokenizers learn merges for what is frequent in their training data. Code-aware tokenizers add tokens for whitespace runs and common identifiers, so a 4-space indent is one token, not four. The same file can differ by 30% or more in token count, which matters for both cost and how much code fits in context.",
        topic="cost-quirks", level=3),
    mcq("Chat fine-tuning sequence: system [1, 2], user [3, 4], assistant [5, 6, 7], then the turn-end token 9 ('<|im_end|>'). Which labels train ONLY the assistant reply correctly?",
        ["[-100, -100, -100, -100, 5, 6, 7, 9]",
         "[-100, -100, -100, -100, 5, 6, 7, -100]",
         "[1, 2, 3, 4, 5, 6, 7, 9]",
         "[1, 2, 3, 4, -100, -100, -100, -100]"], 0,
        "Which tokens must the model produce by itself at inference?",
        "Mask the system and user tokens with -100, but KEEP the assistant's turn-end token as a label. If token 9 is masked too, the model never learns to emit <|im_end|>, so at inference it rambles into a fake next turn. Training on everything teaches it to write user messages.",
        diagram="""
 tokens : 1  2 | 3  4 | 5  6  7 | 9
 role   : sys  | user | asst    | end
 labels : -100 .. -100| 5  6  7 | 9
""",
        topic="templates-mismatch", level=3),
    mcq("You fine-tune on conversations with no system message. At serving time the same chat template is used, but it silently inserts a default system prompt when none is given. Quality drops slightly. Why?",
        ["Serving starts with a system block the model never saw in training",
         "Serving uses a second tokenizer for the added system message",
         "Serving pads the missing system message with extra pad tokens",
         "Serving drops the first user message to make room for the prompt"], 0,
        "Render both templated strings and diff them.",
        "This is train/serve skew. Some templates add a default system message, a date line or a BOS when certain fields are missing. Training data rendered one way and serving requests rendered another are different distributions. Debug by printing the exact rendered prompts from both paths and diffing them, like comparing two environments' configs.",
        topic="templates-mismatch", level=4),
]
