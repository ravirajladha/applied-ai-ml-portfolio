from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-embeddings"

TOPICS = [
    ("one-hot-dense", "One-hot vs dense vectors"),
    ("bow-tfidf", "Bag-of-words and TF-IDF"),
    ("word2vec", "Distributional hypothesis and word2vec"),
    ("glove-fasttext", "GloVe and fastText"),
    ("analogies", "Vector arithmetic and analogies"),
    ("similarity", "Cosine, dot product and Euclidean distance"),
    ("contextual", "Contextual embeddings"),
    ("sentence", "Sentence embeddings, bi- vs cross-encoders"),
    ("dimensions", "Embedding dimension and Matryoshka embeddings"),
    ("vector-search", "Semantic search and vector databases"),
    ("drift-bias", "Embedding drift, mixing models and bias"),
    ("embedding-code", "Embedding layers in PyTorch"),
    ("contrastive", "Contrastive training of embedding models"),
    ("hybrid-search", "Hybrid search, fusion and retrieval evaluation"),
]

LESSONS = {
    "one-hot-dense": lesson(
        "A model needs numbers, not words. How you turn a word into a vector decides whether the model "
        "can see that 'chai' and 'coffee' are related.",
        ["A one-hot vector is as long as the vocabulary and has a single 1 at the word's own position; "
         "every other entry is 0.",
         "Two different one-hot vectors never share a 1, so their dot product is always 0: every word "
         "looks equally unrelated to every other word.",
         "A dense embedding is a short vector of real numbers (a few hundred), learned from data so that "
         "words used in similar ways get similar vectors.",
         "Dense embeddings are also called distributed representations: a meaning is spread over many "
         "dimensions, and each dimension takes part in many meanings."],
        example="""
import numpy as np
vocab = ["chai", "coffee", "bus"]
onehot = np.eye(len(vocab))
print(onehot[1])               # [0. 1. 0.]
print(onehot[0] @ onehot[1])   # 0.0  no similarity
dense = {"chai": np.array([0.9, 0.1]),
         "coffee": np.array([0.8, 0.2]),
         "bus": np.array([0.1, 0.9])}
sim = dense["chai"] @ dense["coffee"]
print(round(float(sim), 2))    # 0.74 related words
sim = dense["chai"] @ dense["bus"]
print(round(float(sim), 2))    # 0.18 unrelated words
""",
        trap="One-hot vectors do not put related words closer together. 'cat' is exactly as far from 'dog' "
             "as from 'carburettor', and the vectors grow with every new word in the vocabulary."),
    "bow-tfidf": lesson(
        "Bag-of-words and TF-IDF are the simplest ways to turn a document into numbers. They are still "
        "the baseline for search and text classification, so you should be able to read their output.",
        ["Bag-of-words counts how many times each vocabulary word occurs in a document and ignores word "
         "order completely.",
         "`CountVectorizer` lowercases the text, sorts its vocabulary alphabetically and, by default, "
         "drops tokens of one character such as 'I' and 'a'.",
         "TF-IDF multiplies term frequency (how much this document uses the word) by inverse document "
         "frequency (how rare the word is across all documents).",
         "The textbook IDF is log(N / df), where df is the number of documents containing the word, so a "
         "word found in every document scores log(1) = 0.",
         "scikit-learn uses a smoothed IDF, ln((1 + N) / (1 + df)) + 1, and scales each row to length 1, "
         "so its numbers differ from a hand calculation."],
        example="""
from sklearn.feature_extraction.text import CountVectorizer
docs = ["I like chai", "chai chai and samosa"]
cv = CountVectorizer()
X = cv.fit_transform(docs)
print(cv.get_feature_names_out())
# ['and' 'chai' 'like' 'samosa']
print(X.toarray())
# [[0 1 1 0]
#  [1 2 0 1]]
""",
        trap="Bag-of-words does not keep word order: 'dog bites man' and 'man bites dog' get the same "
             "vector. Also, words not seen during `fit` are silently ignored at `transform` time, not added."),
    "word2vec": lesson(
        "word2vec was the first widely used way to learn dense word vectors from plain text. Its idea, "
        "learning meaning from neighbouring words, is still behind modern embedding models.",
        ["The distributional hypothesis says that words appearing in similar contexts have similar "
         "meanings: 'tea' and 'coffee' fill the same slots in sentences.",
         "Skip-gram takes the centre word and predicts each word around it inside a window; CBOW does the "
         "reverse, averaging the context word vectors to predict the centre word.",
         "The prediction task is only an excuse to train: afterwards you keep the learned weight matrix, "
         "one row per word, as the embeddings.",
         "A window of 1 gives one training pair for each neighbour, so a word at the edge of a sentence "
         "produces fewer pairs than a word in the middle.",
         "Negative sampling makes training cheap: instead of a softmax over the whole vocabulary, the "
         "model separates the true neighbour from a few randomly drawn words."],
        example="""
words = "virat hits a six".split()
i, window = 1, 1                 # centre word: "hits"
ctx = [words[j] for j in (i - window, i + window)]
print([(words[i], c) for c in ctx])
# [('hits', 'virat'), ('hits', 'a')]   skip-gram pairs
print(ctx, "->", words[i])
# ['virat', 'a'] -> hits               CBOW input -> target
""",
        trap="A high similarity does not mean synonym. Opposites such as 'hot' and 'cold' appear in the "
             "same contexts, so word2vec places them close together."),
    "glove-fasttext": lesson(
        "GloVe and fastText are the two classic alternatives to word2vec. Knowing what each one learns "
        "from tells you which to pick, mainly when your text has rare or misspelt words.",
        ["GloVe (Global Vectors) first counts how often every pair of words occurs together in the whole "
         "corpus, then fits vectors to the logarithm of those counts.",
         "word2vec slides over local windows one at a time, while GloVe works from the global "
         "co-occurrence table; the resulting vectors are similar in quality.",
         "fastText breaks each word into character n-grams (pieces of 3 to 6 characters) and builds the "
         "word vector as the sum of the piece vectors.",
         "Because of this, fastText can build a vector for a word it never saw in training (an "
         "out-of-vocabulary word) from the pieces it shares with known words.",
         "fastText adds `<` and `>` around the word first, so a piece at the start or end of a word is "
         "different from the same letters in the middle."],
        example="""
def grams(w):
    w = "<" + w + ">"          # mark the word's edges
    return [w[i:i + 3] for i in range(len(w) - 2)]
print(grams("chai"))   # ['<ch', 'cha', 'hai', 'ai>']
new = grams("chaiwala")        # pretend it is unseen
print([g for g in new if g in grams("chai")])
# ['<ch', 'cha', 'hai']   shared pieces carry meaning over
""",
        trap="word2vec and GloVe have no vector at all for a word outside their vocabulary: a typo or a new "
             "product name fails the lookup. Only fastText can assemble one from character n-grams."),
    "analogies": lesson(
        "Word vectors can be added and subtracted, and the result often lands near a meaningful word. "
        "This shows that a direction in the space can stand for a relation such as gender or capital-of.",
        ["The classic result is that the vector for king - man + woman lies close to the vector for "
         "queen.",
         "The reason is that the step from 'man' to 'woman' is roughly the same direction as the step "
         "from 'king' to 'queen'.",
         "To solve 'a is to b as c is to ?', compute b - a + c and look for the nearest word vector, "
         "usually by cosine similarity.",
         "The arithmetic is done element by element, so only the dimensions where the two subtracted "
         "words differ change in the result.",
         "Analogies work for some regular relations (gender, capitals, verb tense) and fail for many "
         "others, so they are a demonstration, not a reliable tool."],
        example="""
import numpy as np
v = {"king": [0.9, 0.9], "queen": [0.9, 0.1],
     "man": [0.5, 0.9], "woman": [0.5, 0.1]}
v = {w: np.array(x) for w, x in v.items()}
t = v["king"] - v["man"] + v["woman"]
print(np.round(t, 2))          # [0.9 0.1]
rest = [w for w in v if w not in ("king", "man", "woman")]
print(min(rest, key=lambda w: np.linalg.norm(v[w] - t)))
# queen
""",
        trap="With real vectors the nearest word to king - man + woman is often 'king' itself, because the "
             "result stays close to where it started. Analogy search must exclude the three input words."),
    "similarity": lesson(
        "Every embedding search ends with one question: how close are these two vectors? The three "
        "common measures can rank the same documents differently, so you must know what each one sees.",
        ["The dot product multiplies matching entries and adds them up; it grows when vectors point the "
         "same way and also when they are simply longer.",
         "Cosine similarity is the dot product divided by both lengths (norms), so it measures only the "
         "angle: 1 is the same direction, 0 is perpendicular, -1 is opposite.",
         "Dividing a vector by its norm, `v / np.linalg.norm(v)`, gives a unit vector of length 1 that "
         "points the same way.",
         "For unit vectors the dot product is the cosine similarity, which is why many systems normalise "
         "once and then use the fast dot product.",
         "On unit vectors, Euclidean distance gives the same ranking as cosine too, because the squared "
         "distance equals 2 - 2 x cosine."],
        example="""
import numpy as np
def cos(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
q = np.array([1., 0.])
far = np.array([5., 5.])       # 45 degrees away, but long
near = np.array([0.9, 0.1])    # almost the same direction
print(q @ far, q @ near)       # 5.0 0.9   dot picks far
print(round(float(cos(q, far)), 2))    # 0.71
print(round(float(cos(q, near)), 2))   # 0.99  cosine: near
""",
        trap="A dot product on vectors that were not normalised is not cosine similarity: long vectors win "
             "even when they point in a worse direction. Normalise first, or divide by both norms."),
    "contextual": lesson(
        "The same word can mean different things: a river bank is not a bank that gives loans. "
        "Contextual embeddings give a word a vector that depends on the sentence around it.",
        ["A static embedding such as word2vec or GloVe stores exactly one vector per word, so every "
         "meaning of 'bank' is blended into that single vector.",
         "A contextual model such as BERT returns a different vector for each occurrence of a word, "
         "depending on the words near it.",
         "BERT starts from a fixed vector per token, and its attention layers then mix in information "
         "from the rest of the sentence, layer after layer.",
         "An embedding is a vector taken from inside a model (its hidden states); the text that a chat "
         "model writes back is not an embedding.",
         "For search and similarity, use a model trained to produce embeddings, not raw hidden states "
         "from a general language model."],
        example="""
static (word2vec): one row per word
  "sat on the river bank"   bank -> [0.4, 0.5, ...]
  "bank approved the loan"  bank -> [0.4, 0.5, ...]  same

contextual (BERT): one vector per occurrence
  "sat on the river bank"   bank -> [0.9, 0.1, ...]
  "bank approved the loan"  bank -> [0.1, 0.8, ...]  differs
""",
        lang="text",
        trap="Raw contextual vectors from BERT or an LLM often all look alike, with cosine above 0.8 even "
             "for unrelated text. A high score from such vectors does not prove two texts mean the same."),
    "sentence": lesson(
        "Search and RAG compare whole questions and passages, not single words. A sentence embedding "
        "packs a full text into one vector so that texts with similar meaning sit close together.",
        ["A sentence embedding is one fixed-size vector for a whole sentence or passage, whatever its "
         "length.",
         "A bi-encoder embeds the query and each document separately, so document vectors can be "
         "computed once, stored in an index and reused for every query.",
         "A cross-encoder reads the query and one document together and outputs a relevance score; it is "
         "more accurate but needs one model run per pair and nothing can be stored ahead.",
         "Real systems use both: the bi-encoder quickly retrieves about 100 candidates from millions, "
         "then the cross-encoder re-ranks only those.",
         "The usual way to get the vector is mean pooling, which averages the token vectors while "
         "skipping the padding tokens."],
        example="""
import numpy as np
# cosine score of one query against 4 stored passages
scores = np.array([0.2, 0.9, 0.5, 0.7])
print(np.argsort(scores)[:2])     # [0 2]  the two WORST
print(np.argsort(-scores)[:2])    # [1 3]  the two best
""",
        trap="`np.argsort` sorts from smallest to largest, so `np.argsort(scores)[:k]` returns the k least "
             "similar passages. For top-k, sort the negated scores or reverse the order."),
    "dimensions": lesson(
        "The dimension of an embedding is how many numbers each vector holds. It decides how much "
        "memory your index needs and how fast every search runs.",
        ["Real embedding vectors have hundreds to a few thousand dimensions: about 384 for small models, "
         "768 for BERT-base and 1536 to 3072 for large hosted models.",
         "Raw storage is number of vectors x dimension x bytes per number, and a float32 takes 4 bytes.",
         "A higher dimension can hold finer detail and often scores a little better, but storage and "
         "the cost of each comparison grow in step with it.",
         "A Matryoshka embedding model is trained so that the first few hundred numbers of a vector work "
         "as a smaller embedding on their own.",
         "After cutting a vector short its length is no longer 1, so divide by the norm again before "
         "using a dot product as cosine."],
        example="""
import numpy as np
n, d = 1_000_000, 1536          # 10 lakh chunks
print(n * d * 4 / 1e9, "GB")    # 6.144 GB as float32
print(n * 256 * 4 / 1e9, "GB")  # 1.024 GB at 256 dims
v = np.array([0.6, 0.0, 0.8])   # unit length
short = v[:2]                   # keep only a prefix
print(np.linalg.norm(short))    # 0.6  no longer 1
print(short / np.linalg.norm(short))   # [1. 0.]
""",
        trap="Cutting dimensions off an ordinary embedding badly hurts quality, because its information is "
             "spread over all dimensions. Only models trained the Matryoshka way can be shortened like this."),
    "vector-search": lesson(
        "Semantic search finds documents by meaning, so a query for 'refund not received' can match "
        "'money was not credited back'. It is the retrieval step of most RAG systems.",
        ["Every document is embedded once and stored; at search time the query is embedded with the same "
         "model and the nearest document vectors are returned.",
         "Brute-force search scores the query against every stored vector with one matrix product; it is "
         "exact and fast enough for thousands of vectors.",
         "A normal database index answers 'equal to' and 'between' questions; a vector database is built "
         "to answer 'which k vectors are closest to this one'.",
         "At millions of vectors, an approximate nearest neighbour (ANN) index such as HNSW or IVF looks "
         "at only a small part of the data and answers in milliseconds.",
         "The price of ANN is recall: it can miss a few of the true nearest vectors, and you measure the "
         "miss rate by comparing with brute force."],
        example="""
import numpy as np
docs = np.array([[1., 0.], [0.8, 0.6], [0., 1.]])
q = np.array([0.6, 0.8])      # every vector has length 1
scores = docs @ q             # one product scores all docs
print(scores)                 # [0.6  0.96 0.8 ]
print(np.argsort(-scores)[:2])    # [1 2]  top 2, best first
""",
        trap="An ANN index is not exact. It returns results that are close, but it can skip a true nearest "
             "neighbour, so recall is below 100% unless you tune it and check against brute force."),
    "drift-bias": lesson(
        "Embeddings only make sense relative to the model that made them. Knowing this helps you avoid "
        "a search system that breaks silently after an upgrade, and reminds you that vectors carry bias.",
        ["Each embedding model learns its own space, so a given position in the vector means something "
         "different in every model.",
         "Vectors from two models cannot be compared, even when both have the same number of dimensions; "
         "the similarity score you get is meaningless.",
         "When you change or upgrade the embedding model, every stored document must be embedded again "
         "with the new model before queries use it.",
         "Embeddings are learned from human text, so they absorb its stereotypes, for example linking "
         "some jobs more strongly with one gender.",
         "A system built on such embeddings, like a resume screener or a search engine, can repeat those "
         "biases in its results."],
        example="""
import numpy as np
a = np.array([1., 0.])      # "chai" from model A
R = np.array([[0., -1.],
              [1., 0.]])    # model B: same meaning, but
b = R @ a                   # its axes are rotated
print(a @ a)   # 1.0  same model: perfect match
print(a @ b)   # 0.0  across models: looks unrelated
""",
        trap="Nothing raises an error when old document vectors are searched with queries from a new model. "
             "The shapes match, the search runs and returns confident results that are wrong."),
    "embedding-code": lesson(
        "In PyTorch, the first layer of almost every text model is `nn.Embedding`. It turns token IDs "
        "into vectors, and most bugs with it are about shapes and data types.",
        ["`nn.Embedding(num_embeddings, embedding_dim)` is a table of learnable numbers with one row per "
         "token ID and one column per dimension.",
         "Calling the layer with an ID returns that row of the table; it is a lookup, not a "
         "multiplication.",
         "The output has the shape of the input with the embedding dimension added at the end, so IDs of "
         "shape (2, 5) give vectors of shape (2, 5, dim).",
         "The IDs must be an integer tensor, each from 0 to num_embeddings - 1; a float tensor is "
         "rejected with an error.",
         "The rows start random and are trained by backpropagation like any other weight; "
         "`padding_idx` marks one row that stays at zero for padding tokens."],
        example="""
import torch
torch.manual_seed(0)
emb = torch.nn.Embedding(10, 3)    # 10 IDs, 3 numbers each
ids = torch.tensor([[1, 4], [7, 7]])   # integer token IDs
print(emb.weight.shape)   # torch.Size([10, 3])
print(emb(ids).shape)     # torch.Size([2, 2, 3])
print(torch.equal(emb(ids)[1, 0], emb.weight[7]))  # True
""",
        trap="`nn.Embedding.from_pretrained(vectors)` freezes the table by default, so the loaded vectors "
             "never change during training. Pass `freeze=False` if you want to fine-tune them."),
    "contrastive": lesson(
        "Good embedding models are not just language models with the vectors pulled out. They are "
        "trained to make matching texts close, and this is how that training works.",
        ["Training data is made of positive pairs: two texts that should end up close, such as a "
         "question and the passage that answers it.",
         "The loss pulls each positive pair together and pushes the query away from negatives, which are "
         "texts that do not match it.",
         "With in-batch negatives, the passages of the other queries in the same batch are used as "
         "negatives, so a batch of B pairs gives B - 1 negatives per query for free.",
         "The InfoNCE loss is a softmax over a query's similarities to all passages in the batch, with "
         "the matching passage as the correct class.",
         "The model learns what 'similar' means only from the pairs you label positive, so the training "
         "pairs define what your search will return."],
        example="""
import numpy as np
# rows: 3 queries, columns: 3 passages, match on diagonal
sim = np.array([[0.9, 0.1, 0.2],
                [0.2, 0.8, 0.1],
                [0.1, 0.3, 0.7]])
def info_nce(sim, temp):
    p = np.exp(sim / temp)
    p /= p.sum(axis=1, keepdims=True)   # softmax per row
    return round(float(-np.log(np.diag(p)).mean()), 3)
print(info_nce(sim, 0.1))               # 0.008  trained
print(info_nce(np.zeros((3, 3)), 0.1))  # 1.099 = ln(3)
""",
        trap="If two queries in one batch have the same answer, each one's correct passage is treated as a "
             "negative for the other. These false negatives push matching texts apart, so remove duplicates."),
    "hybrid-search": lesson(
        "Embedding search understands meaning but can miss an exact order ID or error code. Hybrid "
        "search adds keyword search to cover that gap, and recall@k tells you whether it worked.",
        ["BM25 is a keyword ranking formula: a document scores higher when it contains the query words, "
         "more so for rare words, with a correction for document length.",
         "BM25 needs no training and no GPU, and it matches exact tokens such as 'ERR-4012', a PNR "
         "number or a function name.",
         "Dense (embedding) search matches meaning but blurs rare exact tokens, so two different codes "
         "can look almost the same to it.",
         "Hybrid search runs both and merges the two ranked lists; Reciprocal Rank Fusion gives each "
         "document the sum of 1 / (k + rank) over the lists, usually with k = 60.",
         "Recall@k is the share of queries whose correct document appears in the top k results; if the "
         "retriever misses it, the answer step cannot recover it."],
        example="""
bm25 = ["d3", "d1", "d2"]     # keyword ranking, best first
dense = ["d1", "d2", "d3"]    # embedding ranking
k = 60
score = {}
for ranking in (bm25, dense):
    for rank, doc in enumerate(ranking, start=1):
        score[doc] = score.get(doc, 0) + 1 / (k + rank)
for doc in sorted(score, key=score.get, reverse=True):
    print(doc, round(score[doc], 4))
# d1 0.0325
# d3 0.0323
# d2 0.032
""",
        trap="Adding raw BM25 and cosine scores does not work: BM25 scores can be 10 or 20 while cosine "
             "stays below 1, so the keyword side decides everything. Fuse by rank, or rescale first."),
}

QUESTIONS = [
    # ------------------------------------------------------------------
    # one-hot-dense
    # ------------------------------------------------------------------
    out('import numpy as np\nvocab = ["cat", "dog", "fish", "bird"]\nonehot = np.eye(len(vocab))\nprint(onehot[vocab.index("fish")])',
        ["[0. 0. 1. 0.]", "[0 0 1 0]", "[1. 1. 0. 1.]", "[0. 1. 0. 0.]"], 0,
        "np.eye gives an identity matrix of floats; row i has a single 1 at position i.",
        "A one-hot vector has length = vocabulary size and a single 1 at the word's index. 'fish' is index 2.",
        topic="one-hot-dense", level=1),
    mcq("What is the main problem with one-hot word vectors?",
        ["Every pair of words is equally far apart, so similarity is lost",
         "Every pair of words overlaps a little, so all words look alike",
         "Frequent words get longer vectors, so they dominate the distances",
         "Similar words share a position, so they can't be told apart"], 0,
        "Take the dot product of any two different one-hot vectors.",
        "All one-hot vectors are orthogonal (dot product 0), so 'cat' is no closer to 'dog' than to 'carburettor'. They are also as long as the vocabulary.",
        topic="one-hot-dense", level=1),
    mcq("What is a dense embedding?",
        ["A short vector of learned numbers, close for similar words",
         "A long vector of 0s with a single 1 at the word's position",
         "A short vector of the word's letters written as numbers",
         "A long vector counting the documents that use the word"], 0,
        "Dense = most entries are non-zero.",
        "Dense embeddings are low-dimensional (hundreds of numbers) and learned. Meaning is spread across all dimensions.",
        analogy="Like a hash of meaning: a fixed-size fingerprint, but one where similar inputs get nearby outputs (the opposite of a cryptographic hash).",
        topic="one-hot-dense", level=1),
    tf("With a 50,000-word vocabulary, each one-hot vector has 50,000 entries, of which exactly one is 1.", True,
       "Length = vocabulary size.",
       "That is why one-hot vectors are stored as sparse indexes in practice. A dense embedding of 300 numbers is ~170x smaller.",
       topic="one-hot-dense", level=1),
    out('import numpy as np\nE = np.eye(3)\nprint(E[0] @ E[1], E[0] @ E[0])',
        ["0.0 1.0", "1.0 1.0", "0.0 0.0", "1.0 0.0"], 0,
        "Different one-hot vectors share no positions with a 1.",
        "Different one-hot vectors have dot product 0; a vector with itself gives 1. No word is 'a bit similar' to another.",
        topic="one-hot-dense", level=2),
    mcq("Dense embeddings are often called 'distributed representations'. What does that mean?",
        ["Each concept is spread over many dimensions, and dimensions are shared",
         "Each concept has one dimension of its own, and dimensions are not shared",
         "Each vector is split into parts that are stored on different servers",
         "Each vector's values are drawn from the same normal distribution"], 0,
        "Opposite of one-hot, where one dimension = one word.",
        "No single dimension means 'royalty' or 'plural'. Meaning is a pattern over all dimensions, which is why individual dimensions are hard to interpret.",
        topic="one-hot-dense", level=3),

    # ------------------------------------------------------------------
    # bow-tfidf
    # ------------------------------------------------------------------
    out('from sklearn.feature_extraction.text import CountVectorizer\ndocs = ["I love cats", "I love dogs and cats"]\ncv = CountVectorizer()\nX = cv.fit_transform(docs)\nprint(X.shape)',
        ["(2, 4)", "(2, 5)", "(2, 6)", "(4, 2)"], 0,
        "Rows are documents, columns are vocabulary words. Check what happens to 'I'.",
        "2 documents x 4 words (and, cats, dogs, love). The default token_pattern only keeps tokens of 2+ characters, so 'I' is dropped.",
        topic="bow-tfidf", level=1),
    out('from sklearn.feature_extraction.text import CountVectorizer\ndocs = ["I love cats", "I love dogs and cats"]\ncv = CountVectorizer()\ncv.fit(docs)\nprint(cv.get_feature_names_out())',
        ["['and' 'cats' 'dogs' 'love']", "['i' 'love' 'cats' 'dogs' 'and']", "['and' 'cats' 'dogs' 'i' 'love']", "['love' 'cats' 'dogs' 'and']"], 0,
        "Two surprises: the order, and a missing word.",
        "The vocabulary is sorted alphabetically, and the default regex r'(?u)\\b\\w\\w+\\b' ignores single-character tokens like 'I' and 'a'.",
        topic="bow-tfidf", level=2),
    out('from sklearn.feature_extraction.text import CountVectorizer\ndocs = ["the cat sat", "the cat saw the cat"]\ncv = CountVectorizer()\nX = cv.fit_transform(docs)\nprint(cv.get_feature_names_out())\nprint(X.toarray())',
        ["['cat' 'sat' 'saw' 'the']\n[[1 1 0 1]\n [2 0 1 2]]",
         "['the' 'cat' 'sat' 'saw']\n[[1 1 1 0]\n [2 2 0 1]]",
         "['cat' 'sat' 'saw' 'the']\n[[1 1 0 1]\n [1 0 1 1]]",
         "['cat' 'sat' 'saw' 'the']\n[[1 1 1 1]\n [2 2 2 2]]"], 0,
        "Columns are alphabetical; each cell is how many times that word appears in that doc.",
        "Bag-of-words counts: doc 2 has 'cat' twice and 'the' twice. Columns follow the sorted vocabulary: cat, sat, saw, the.",
        topic="bow-tfidf", level=2),
    out('from sklearn.feature_extraction.text import CountVectorizer\nX = CountVectorizer().fit_transform(["dog bites man", "man bites dog"]).toarray()\nprint((X[0] == X[1]).all())',
        ["True", "False", "[ True  True  True]", "ValueError"], 0,
        "Does a word count care about order?",
        "Bag-of-words throws away word order, so 'dog bites man' and 'man bites dog' get identical vectors. n-grams (ngram_range=(1, 2)) bring back a little order.",
        topic="bow-tfidf", level=2),
    mcq("In TF-IDF, what does the IDF part do?",
        ["Down-weights words that appear in many of the documents",
         "Up-weights words that appear often in this document",
         "Down-weights words that appear late in this document",
         "Up-weights words that appear in many of the documents"], 0,
        "IDF = inverse DOCUMENT frequency.",
        "TF says 'how much this doc uses the word'; IDF says 'how rare the word is across the collection'. Their product scores words that are both frequent here and rare elsewhere.",
        topic="bow-tfidf", level=1),
    out('import math\ntf = 3 / 10                  # "cat" is 3 of the 10 words in doc 1\nidf = math.log10(4 / 2)      # 4 docs, "cat" appears in 2 of them\nprint(round(tf * idf, 3))',
        ["0.09", "0.208", "0.6", "0.301"], 0,
        "TF x IDF, with a base-10 log here.",
        "tf = 0.3, idf = log10(2) = 0.301, product = 0.09. With natural log it would be 0.208: textbooks and libraries differ on the log base and smoothing, so always check which formula is used.",
        topic="bow-tfidf", level=2),
    out('import math\nN = 3\ndf_the = 3            # "the" is in every document\nprint(math.log(N / df_the))',
        ["0.0", "1.0", "1.099", "inf"], 0,
        "log(1) = ?",
        "With the plain textbook formula, a word in every document gets IDF = log(1) = 0, so its TF-IDF is 0 everywhere: perfectly common words carry no signal.",
        topic="bow-tfidf", level=2),
    out('from sklearn.feature_extraction.text import TfidfVectorizer\ndocs = ["the cat", "the dog", "the cat sat"]\ntv = TfidfVectorizer().fit(docs)\nprint(tv.idf_[tv.vocabulary_["the"]])',
        ["1.0", "0.0", "0.405", "1.405"], 0,
        "scikit-learn's default IDF is ln((1 + n) / (1 + df)) + 1.",
        "With smooth_idf=True, a word in all 3 docs gets ln(4/4) + 1 = 1.0, not 0. The '+1' stops common words from being zeroed out completely. A classic trap when comparing hand-computed values with sklearn.",
        topic="bow-tfidf", level=3),
    out('import math\nn, df = 3, 1\nprint(round(math.log((1 + n) / (1 + df)) + 1, 3))',
        ["1.693", "2.099", "0.693", "1.099"], 0,
        "Plug into ln((1 + n) / (1 + df)) + 1.",
        "ln(4/2) + 1 = 0.693 + 1 = 1.693. That is the IDF scikit-learn gives a word that appears in 1 of 3 documents.",
        topic="bow-tfidf", level=3),
    out('import numpy as np\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nX = TfidfVectorizer().fit_transform(["red apple", "green apple pie"])\nprint(np.round(np.linalg.norm(X.toarray(), axis=1), 3))',
        ["[1. 1.]", "[1.414 1.732]", "[2. 3.]", "[0.707 0.577]"], 0,
        "Look up the default value of norm= in TfidfVectorizer.",
        "TfidfVectorizer applies L2 normalisation by default (norm='l2'), so every row has length 1 and a plain dot product between rows equals cosine similarity.",
        topic="bow-tfidf", level=3),
    out('from sklearn.feature_extraction.text import CountVectorizer\ncv = CountVectorizer().fit(["cats and dogs", "dogs bark"])\nprint(cv.get_feature_names_out())\nprint(cv.transform(["cats fly high"]).toarray())',
        ["['and' 'bark' 'cats' 'dogs']\n[[0 0 1 0]]",
         "KeyError",
         "['and' 'bark' 'cats' 'dogs']\n[[0 0 1 0 1 1]]",
         "['and' 'bark' 'cats' 'dogs' 'fly' 'high']\n[[0 0 1 0 1 1]]"], 0,
        "transform() uses the vocabulary learned in fit().",
        "Words not seen during fit ('fly', 'high') are silently ignored. This is the bag-of-words version of the out-of-vocabulary problem.",
        topic="bow-tfidf", level=3),
    out('from sklearn.feature_extraction.text import CountVectorizer\ncv = CountVectorizer(stop_words="english")\ncv.fit(["this movie is not good"])\nprint(cv.get_feature_names_out())',
        ["['good' 'movie']", "['good' 'movie' 'not']", "['good' 'is' 'movie' 'not' 'this']", "['movie']"], 0,
        "Is 'not' on scikit-learn's built-in English stopword list?",
        "sklearn's English stopword list includes 'not' (and 'no'), so the negation disappears. Do not use stop_words='english' blindly for sentiment.",
        topic="bow-tfidf", level=3),
    out('from sklearn.feature_extraction.text import CountVectorizer\ncv = CountVectorizer(ngram_range=(1, 2)).fit(["new york city"])\nprint(len(cv.get_feature_names_out()), cv.get_feature_names_out()[-1])',
        ["5 york city", "3 york", "6 york city", "5 new york city"], 0,
        "Unigrams: 3 words. Bigrams: adjacent pairs.",
        "3 unigrams + 2 bigrams ('new york', 'york city') = 5 features, sorted alphabetically. n-grams recover some word order but the vocabulary grows fast.",
        topic="bow-tfidf", level=4),
    mcq("A TF-IDF search engine and an embedding search engine both get the query 'cheap flights'. A document says 'low-cost airfare'. What happens?",
        ["TF-IDF scores it 0; embedding search can still rank it high",
         "Embedding search scores it 0; TF-IDF can still rank it high",
         "Both score it 0, because the two texts share no words at all",
         "Both rank it high, because the two texts mean the same thing"], 0,
        "How many words do the query and the document share?",
        "Lexical methods need shared terms; dense embeddings match meaning. TF-IDF/BM25 still win on exact IDs, names and rare terms, which is why hybrid search combines them.",
        topic="bow-tfidf", level=3),

    # ------------------------------------------------------------------
    # word2vec
    # ------------------------------------------------------------------
    mcq("'You shall know a word by the company it keeps.' This idea, the distributional hypothesis, says:",
        ["Words in similar contexts tend to have similar meanings",
         "Words in the same document always have the same meaning",
         "Words with similar spellings tend to have similar meanings",
         "Words that are used more often tend to have more meanings"], 0,
        "'I drank a cup of ___': coffee, tea, water...",
        "Words that fill the same slots ('coffee', 'tea') get similar vectors. word2vec, GloVe and even LLMs build on this idea.",
        topic="word2vec", level=1),
    mcq("word2vec's skip-gram model is trained to...",
        ["Predict the context words from the centre word",
         "Predict the centre word from its context words",
         "Predict the next sentence from the current one",
         "Predict each word's count from its neighbours"], 0,
        "CBOW, its sibling, does the same job in the opposite direction.",
        "Skip-gram: centre -> context. CBOW (continuous bag of words) does the reverse: context -> centre. The useful product is the learned weight matrix, not the predictions.",
        diagram="""
 skip-gram:   "fox"  ->  [quick, brown, jumps, over]
 CBOW     :   [quick, brown, jumps, over]  ->  "fox"
""",
        topic="word2vec", level=1),
    tf("After training word2vec, we usually throw away the prediction task and keep the learned weight matrix as the word embeddings.", True,
       "The prediction task is only an excuse to learn.",
       "Predicting neighbours is a 'fake' task; the input weight matrix (one row per word) that solves it is the real output.",
       analogy="Like a build step whose only purpose is to produce an artifact; you ship the artifact (the weights), not the build logs.",
       topic="word2vec", level=2),
    out('words = "the quick brown fox".split()\nwindow = 1\npairs = [(words[i], words[j])\n         for i in range(len(words))\n         for j in range(max(0, i - window), min(len(words), i + window + 1))\n         if j != i]\nprint(len(pairs), pairs[:2])',
        ["6 [('the', 'quick'), ('quick', 'the')]", "4 [('the', 'quick'), ('quick', 'brown')]", "8 [('the', 'quick'), ('quick', 'the')]", "3 [('the', 'quick'), ('brown', 'fox')]"], 0,
        "Edge words have one neighbour, middle words have two.",
        "With window 1: the(1) + quick(2) + brown(2) + fox(1) = 6 (centre, context) training pairs for skip-gram.",
        topic="word2vec", level=2),
    out('import numpy as np\nvec = {"the": np.array([1., 0.]), "sat": np.array([0., 2.]),\n       "on": np.array([1., 2.]), "mat": np.array([2., 0.])}\ncontext = ["the", "sat", "on", "mat"]\nprint(np.mean([vec[w] for w in context], axis=0))',
        ["[1. 1.]", "[4. 4.]", "[1. 2.]", "[0.5 0.5]"], 0,
        "Average column by column.",
        "CBOW combines the context vectors by averaging: ([1,0]+[0,2]+[1,2]+[2,0]) / 4 = [1, 1], then predicts the centre word from that vector.",
        topic="word2vec", level=2),
    mcq("Why does word2vec use negative sampling instead of a full softmax?",
        ["To score a few random words per pair instead of the whole vocabulary",
         "To keep negative numbers out of the vectors, so that dot products stay positive",
         "To make the vectors sparse, so that they take up less memory when stored",
         "To remove negative words such as 'not', which would flip the meanings"], 0,
        "Vocabulary = 1,000,000 words. How many scores per training pair?",
        "A full softmax scores every word in the vocabulary for every training pair. Negative sampling turns that huge V-way classification into k+1 small yes/no (logistic) decisions: 'is this a real neighbour?', for the true word and k random ones. Cost drops from O(V) to O(k), with k about 5-20.",
        topic="word2vec", level=3),
    out('import numpy as np\ncounts = np.array([100.0, 1.0])     # a very common and a rare word\nraw = counts / counts.sum()\nsmoothed = counts ** 0.75 / (counts ** 0.75).sum()\nprint(np.round(raw, 3), np.round(smoothed, 3))',
        ["[0.99 0.01] [0.969 0.031]", "[0.99 0.01] [0.99 0.01]", "[0.5 0.5] [0.5 0.5]", "[0.99 0.01] [0.5 0.5]"], 0,
        "Raising to a power below 1 shrinks big numbers more than small ones.",
        "word2vec samples negatives from unigram^0.75. The rare word's chance roughly triples (0.01 -> 0.031), so negatives are not almost always 'the'.",
        topic="word2vec", level=3),
    mcq("CBOW vs skip-gram: which statement is the usual rule of thumb?",
        ["CBOW trains faster; skip-gram does better on rare words",
         "CBOW is better for rare words; skip-gram is faster",
         "They produce identical vectors",
         "Skip-gram needs labelled data; CBOW does not"], 0,
        "Skip-gram makes a separate training example for every (centre, context) pair.",
        "CBOW averages the context into one prediction per position (fast, smooths rare words away). Skip-gram gives each rare word many examples of its own.",
        topic="word2vec", level=3),
    tf("In word2vec, 'hot' and 'cold' usually end up with a HIGH cosine similarity even though they are opposites.", True,
       "Do 'hot' and 'cold' appear in similar sentences?",
       "Antonyms share contexts ('the water is ___'), so distributional embeddings put them close. Similar vectors mean 'related usage', not 'same meaning', which is a trap for synonym search.",
       topic="word2vec", level=3),
    mcq("word2vec context window size: what changes if you use a window of 2 vs a window of 10?",
        ["Small windows capture words that can swap places; large ones capture topic",
         "Large windows capture words that can swap places; small ones capture topic",
         "Small windows give shorter vectors; large ones give vectors with more numbers",
         "Large windows always give better vectors; small ones only save training time"], 0,
        "With window 10, 'doctor' sees 'hospital', 'nurse', 'patient'...",
        "Narrow windows capture functional or syntactic similarity: 'Hogwarts' lands near other schools' names. Wide windows capture topical relatedness: 'Hogwarts' lands near 'Dumbledore', 'wand'. The window is a design choice that shapes what 'similar' means.",
        topic="word2vec", level=4),
    mcq("word2vec learns TWO matrices: input (centre) vectors W and output (context) vectors C. What is the score for a (centre, context) pair?",
        ["The sigmoid of W[centre] · C[context]",
         "The sigmoid of W[centre] · W[context]",
         "The distance from W[centre] to W[context]",
         "The number of times the pair was seen"], 0,
        "Using one matrix for both would make every word its own best neighbour.",
        "Under negative sampling the model is a logistic regression on the dot product of a centre vector and a context vector. Keeping two matrices avoids the trivial solution of a word scoring highest with itself.",
        topic="word2vec", level=4),

    # ------------------------------------------------------------------
    # glove-fasttext
    # ------------------------------------------------------------------
    mcq("How does fastText handle a word it never saw in training, like 'unfriendliness'?",
        ["It combines the vectors of the word's character n-grams",
         "It returns the vector of the closest known spelling",
         "It returns a vector of zeros, as for padding tokens",
         "It averages the vectors of the words around it"], 0,
        "Why would a typo such as 'frendly' still get a sensible vector?",
        "fastText represents a word through its character n-grams (usually 3-6 characters, e.g. 'unf', 'fri', 'ness'), which it did learn, so unseen words and typos still get sensible vectors. word2vec and GloVe cannot do this.",
        topic="glove-fasttext", level=1),
    out('w = "<where>"\nprint([w[i:i + 3] for i in range(len(w) - 2)])',
        ["['<wh', 'whe', 'her', 'ere', 're>']", "['whe', 'her', 'ere']", "['<wh', 'whe', 'her', 'ere', 're>', 'e>']", "['w', 'h', 'e', 'r', 'e']"], 0,
        "fastText adds '<' and '>' to mark the word's start and end.",
        "Character 3-grams of '<where>'. The boundary markers make '<wh' (a prefix) different from 'wh' in the middle of a word.",
        topic="glove-fasttext", level=2),
    tf("In fastText, the trigram 'her' inside '<where>' and the whole word 'her' (written '<her>') get different vectors.", True,
       "Look at the boundary markers.",
       "The whole word 'her' is stored as '<her>', which is a different n-gram from the inner 'her'. Boundary markers keep prefixes, suffixes and whole words apart.",
       topic="glove-fasttext", level=3),
    mcq("What does GloVe learn from, compared with word2vec?",
        ["Global word-word co-occurrence counts for the whole corpus",
         "Character n-grams taken from each word in the corpus",
         "Sentences labelled by people as positive or negative",
         "Hidden states of a transformer trained on the corpus"], 0,
        "Which numbers can you collect in one pass over the text, before any training?",
        "word2vec streams over local windows; GloVe first counts all co-occurrences, then fits vectors with a weighted least-squares objective so that dot products match log counts. Results are similar in quality.",
        topic="glove-fasttext", level=2),
    fill("GloVe stands for Global ____ (for word representation).", "Vectors",
         "Global ___ for Word Representation (Stanford, 2014).",
         "GloVe = Global Vectors: it uses corpus-wide co-occurrence statistics instead of only local windows.",
         topic="glove-fasttext", level=1),
    mcq("For a morphologically rich language (e.g. Finnish or Turkish, with many word forms), which static embedding method suits best?",
        ["fastText, because related word forms share character n-grams",
         "word2vec, because every word form gets its own separate vector",
         "One-hot vectors, because no two word forms are ever confused",
         "GloVe, because it counts each word form over the whole corpus"], 0,
        "Many forms of one root appear only a few times each.",
        "With thousands of forms per root, most forms are rare. fastText's n-grams let 'talossa' and 'talosta' share most of their pieces.",
        topic="glove-fasttext", level=3),
    out('import numpy as np\nngram = {"<ca": np.array([1., 0.]), "cat": np.array([0., 1.]),\n         "ats": np.array([1., 1.]), "ts>": np.array([0., 0.])}\nw = "<cats>"\ngrams = [w[i:i + 3] for i in range(len(w) - 2)]\nprint(grams, np.sum([ngram[g] for g in grams], axis=0))',
        ["['<ca', 'cat', 'ats', 'ts>'] [2. 2.]", "['<ca', 'cat', 'ats', 'ts>'] [0.5 0.5]", "['cat', 'ats'] [1. 2.]", "KeyError"], 0,
        "List the trigrams of '<cats>', then add their vectors.",
        "An OOV word's fastText vector is built from its n-gram vectors (summed here; real fastText also adds the whole-word vector if known and averages).",
        topic="glove-fasttext", level=3),

    # ------------------------------------------------------------------
    # analogies
    # ------------------------------------------------------------------
    mcq("The famous word2vec result 'king - man + woman ≈ ?' gives:",
        ["queen", "prince", "woman", "kingdom"], 0,
        "Which part of 'king' does the subtraction take away?",
        "The difference man -> woman is roughly a consistent 'gender direction', so adding it to 'king' lands near 'queen'.",
        diagram="""
   man ------> woman
    |            |
    |  same      |
    v  offset    v
  king ------> queen
""",
        topic="analogies", level=1),
    out('import numpy as np\nv = {"king": np.array([0.9, 0.8, 0.1]), "man": np.array([0.5, 0.1, 0.1]),\n     "woman": np.array([0.5, 0.1, 0.9])}\nprint(np.round(v["king"] - v["man"] + v["woman"], 2))',
        ["[0.9 0.8 0.9]", "[1.9 1.  1.1]", "[0.1 0.8 0.9]", "[0.9 0.8 0.1]"], 0,
        "Do the arithmetic one position at a time.",
        "[0.9-0.5+0.5, 0.8-0.1+0.1, 0.1-0.1+0.9] = [0.9, 0.8, 0.9]. Only the third ('gender') dimension changed.",
        topic="analogies", level=2),
    mcq("To solve 'Paris is to France as Tokyo is to ?' with word vectors, which expression do you search near?",
        ["France - Paris + Tokyo", "Paris - France + Tokyo", "Paris + France + Tokyo", "Tokyo - France"], 0,
        "Test your expression on a pair you know: it should turn Rome into Italy.",
        "France - Paris is the 'country-of-this-capital' offset; adding it to Tokyo should land near Japan.",
        topic="analogies", level=2),
    out('import numpy as np\ndef cos(a, b):\n    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))\nv = {"king": np.array([1., 1., 0.]), "man": np.array([1., 0., 0.]),\n     "woman": np.array([1., 0., 0.3]), "queen": np.array([0.6, 1., 0.6])}\nt = v["king"] - v["man"] + v["woman"]\nall_best = max(v, key=lambda w: cos(t, v[w]))\nbest = max((w for w in v if w not in ("king", "man", "woman")), key=lambda w: cos(t, v[w]))\nprint(all_best, best)',
        ["king queen", "queen queen", "king king", "woman queen"], 0,
        "Is the result vector closer to 'king' itself or to 'queen'?",
        "The result of king - man + woman is often still nearest to 'king'. Published analogy accuracy EXCLUDES the input words from the search, which hides how often plain nearest-neighbour fails.",
        topic="analogies", level=4),
    tf("Analogy arithmetic like king - man + woman = queen works reliably for almost any relationship you try.", False,
       "Think about how the famous examples were chosen.",
       "It works for some frequent, regular relations (capitals, gender, plurals) and fails often for others. It is also inflated by excluding input words. Treat it as an illustration, not a reasoning engine.",
       topic="analogies", level=3),
    mcq("Why does vector arithmetic on analogies work at all?",
        ["Consistent relationships appear as roughly parallel offsets",
         "Each relationship has a dimension that was designed by hand",
         "Related words always have a cosine similarity close to 1",
         "Subtracting two vectors removes the words they have in common"], 0,
        "Compare he/she with uncle/aunt: what do the two pairs share?",
        "Words differing in one consistent way appear in contexts that differ in the same way, so the model learns a similar offset for each pair. No dimension was designed by hand.",
        topic="analogies", level=3),

    # ------------------------------------------------------------------
    # similarity
    # ------------------------------------------------------------------
    out('import numpy as np\na = np.array([1., 2., 2.])\nb = np.array([2., 4., 4.])\ncos = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))\nprint(round(float(cos), 3))',
        ["1.0", "0.5", "18.0", "0.0"], 0,
        "b is just a scaled up a. What is the angle between them?",
        "Same direction -> cosine 1.0, even though b is twice as long. Cosine looks only at the angle, not the length.",
        topic="similarity", level=1),
    mcq("Cosine similarity ranges from -1 to 1. What does a value near 0 mean?",
        ["The vectors are roughly perpendicular: unrelated",
         "The vectors point the same way: near-identical",
         "The vectors point opposite ways: opposites",
         "The vectors have the same length: equal in size"], 0,
        "cos(90°) = ?",
        "1 = same direction, 0 = perpendicular (unrelated), -1 = opposite directions.",
        topic="similarity", level=1),
    out('import numpy as np\na = np.array([3., 4.])\nprint(np.linalg.norm(a), a / np.linalg.norm(a))',
        ["5.0 [0.6 0.8]", "7.0 [0.43 0.57]", "25.0 [0.12 0.16]", "5.0 [3. 4.]"], 0,
        "Length = sqrt(3² + 4²).",
        "The L2 norm is 5; dividing by it gives a unit vector [0.6, 0.8]. After normalising, a dot product IS the cosine similarity.",
        topic="similarity", level=1),
    out('import numpy as np\nfrom sklearn.metrics.pairwise import cosine_similarity\nX = np.array([[1, 0], [0, 1], [1, 1]])\nprint(np.round(cosine_similarity(X), 2))',
        ["[[1.   0.   0.71]\n [0.   1.   0.71]\n [0.71 0.71 1.  ]]",
         "[[1 0 1]\n [0 1 1]\n [1 1 2]]",
         "[[1.   0.   0.71]]",
         "[[0.   1.   0.71]\n [1.   0.   0.71]\n [0.71 0.71 0.  ]]"], 0,
        "cosine_similarity(X) compares every row with every row.",
        "It returns an n x n matrix; the diagonal is 1 (each vector with itself). [1,0] and [1,1] are 45° apart: cos = 0.71.",
        topic="similarity", level=2),
    out('import numpy as np\nq = np.array([1., 1.])\ndocs = {"short": np.array([1., 1.]), "long": np.array([10., 8.])}\nfor name, d in docs.items():\n    cos = q @ d / (np.linalg.norm(q) * np.linalg.norm(d))\n    print(name, q @ d, round(float(cos), 3))',
        ["short 2.0 1.0\nlong 18.0 0.994", "short 2.0 1.0\nlong 18.0 1.0", "short 1.0 1.0\nlong 0.994 0.994", "short 2.0 0.5\nlong 18.0 0.994"], 0,
        "Dot product grows with length; cosine does not.",
        "By dot product 'long' wins (18 vs 2) just because it is longer. By cosine 'short' is the exact match. On un-normalised vectors, the metric choice changes the ranking.",
        topic="similarity", level=3),
    out('import numpy as np\na = np.array([3., 4.]); a = a / np.linalg.norm(a)\nb = np.array([4., 3.]); b = b / np.linalg.norm(b)\nprint(round(float(np.sum((a - b) ** 2)), 3), round(float(2 - 2 * (a @ b)), 3))',
        ["0.08 0.08", "0.08 0.04", "2.0 0.08", "0.04 0.08"], 0,
        "For unit vectors, ||a - b||² expands to 1 + 1 - 2 a·b.",
        "On unit vectors, squared Euclidean distance = 2 - 2·cos. So cosine, dot product and Euclidean all give the SAME ranking once vectors are normalised.",
        topic="similarity", level=4),
    tf("If all embeddings are L2-normalised, ranking by dot product, by cosine similarity and by Euclidean distance (ascending) gives the same order.", True,
       "Use ||a - b||² = 2 - 2·cos for unit vectors.",
       "With unit vectors, dot = cosine and distance is a decreasing function of cosine. That is why many vector DBs normalise once and then use the cheaper dot product.",
       topic="similarity", level=3),
    mcq("An embedding model's docs say 'use dot product'. Its vectors are NOT normalised. What happens if you switch to cosine?",
        ["Rankings can change, because vector length may carry information",
         "Rankings stay the same, because length never affects a dot product",
         "Rankings are reversed, because cosine measures distance instead",
         "Rankings can't be computed, because cosine needs unit vectors"], 0,
        "What does cosine divide by that the dot product does not?",
        "Some models are trained with dot-product similarity and use the norm as a signal (for example of confidence or popularity), and cosine throws the norm away. Use the metric the model was trained with; for normalised vectors, dot product, cosine and Euclidean distance all give the same ranking.",
        topic="similarity", level=4),
    fill("To turn a vector into a unit vector, divide it by its ____ (np.linalg.norm).", "norm",
         "Also called its length or L2 norm.",
         "v / np.linalg.norm(v) has length 1; then the dot product of two unit vectors is their cosine similarity.",
         topic="similarity", level=2),
    out('import numpy as np\nA = np.array([[3., 4.], [1., 0.]])\nA_unit = A / np.linalg.norm(A, axis=1, keepdims=True)\nprint(A_unit)',
        ["[[0.6 0.8]\n [1.  0. ]]", "[[0.6 0.8]\n [0.2 0. ]]", "[[0.75 1.  ]\n [1.   0.  ]]", "ValueError"], 0,
        "axis=1 gives one norm per row; keepdims keeps it as a column so it broadcasts.",
        "Row norms are [5, 1]; each row is divided by its own norm. Forgetting keepdims=True (or using axis=0) is a common normalisation bug.",
        topic="similarity", level=3),

    # ------------------------------------------------------------------
    # contextual
    # ------------------------------------------------------------------
    tf("In word2vec, the word 'bank' has exactly one vector, whether the sentence is about rivers or money.", True,
       "Static embeddings are a lookup table.",
       "Static embeddings mix all senses into one vector. Contextual models like BERT give 'bank' a different vector in each sentence.",
       topic="contextual", level=1),
    mcq("What makes BERT's token vectors 'contextual'?",
        ["Attention mixes in the rest of the sentence, so a word's vector varies",
         "A larger lookup table stores one vector for each meaning of a word",
         "A dictionary of whole sentences is stored next to the vocabulary",
         "Each token's vector is averaged with those of its most common neighbours"], 0,
        "The input embedding is still a lookup; what happens after it?",
        "BERT starts from a static token embedding, then many attention layers mix in information from the surrounding words. The output for 'bank' depends on 'river' or 'loan' nearby.",
        topic="contextual", level=2),
    mcq("In a decoder-only LLM (GPT-style), which token's hidden state summarises a whole input sentence best, if you must pick one?",
        ["The last token, because only it has seen every other token",
         "The first token, because every other token has seen it",
         "The middle token, because it sees equally far both ways",
         "The longest token, because it carries the most information"], 0,
        "Causal attention: each token sees only the tokens before it.",
        "The first token sees only itself; the last token has attended to everything. That is why LLM-based embedding models often use last-token (or mean) pooling.",
        topic="contextual", level=3),
    mcq("Raw BERT embeddings are known to be 'anisotropic'. What does that mean in practice?",
        ["The vectors crowd into a narrow cone, so unrelated texts look similar",
         "The vectors spread out evenly, so related texts look no closer than others",
         "The vectors depend on batch order, so the same text gives different results",
         "The vectors have very different lengths, so cosine can't be computed for them"], 0,
        "If every vector shares a big common component...",
        "A shared dominant direction inflates every cosine, so even unrelated sentences can score very high. Fixes: fine-tune for similarity (sentence-transformers), or mean-centre / whiten the vectors.",
        topic="contextual", level=4),
    out('import numpy as np\ndef cos(a, b):\n    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))\na = np.array([10., 1., 0.])\nb = np.array([10., 0., 1.])\nmu = (a + b) / 2               # mean of the collection\nprint(round(float(cos(a, b)), 2), round(float(cos(a - mu, b - mu)), 2))',
        ["0.99 -1.0", "0.99 0.99", "0.0 -1.0", "0.5 0.0"], 0,
        "Both vectors share the big '10' component. What remains after removing the mean?",
        "The common component makes everything look similar (0.99). Subtracting the mean reveals the real difference (-1.0). This is the anisotropy problem in miniature.",
        topic="contextual", level=4),
    tf("An LLM's output text is its embedding: you can get good sentence embeddings by asking a chat model to 'describe this sentence'.", False,
       "Embeddings are vectors, not text.",
       "Embeddings come from hidden states (or a dedicated embedding model), not generated text. Dedicated embedding models are trained with contrastive objectives for similarity.",
       topic="contextual", level=2),
    mcq("Which layer of a transformer gives the 'best' contextual embeddings?",
        ["It depends on the task: middle layers are often more general",
         "It depends on the text: longer inputs need the later layers",
         "The last layer: every layer improves on the one before it",
         "The input layer: attention blurs the meaning of each word"], 0,
        "The last layer is shaped to predict the next (or masked) token.",
        "Probing studies show syntax peaks in middle layers and the top layers specialise in the pretraining task. Many embedding models are fine-tuned so the last layer is good, which avoids this choice.",
        topic="contextual", level=4),

    # ------------------------------------------------------------------
    # sentence
    # ------------------------------------------------------------------
    mcq("What is a sentence embedding?",
        ["One vector that represents a whole sentence or passage",
         "One vector for each character in a sentence or passage",
         "One short sentence that summarises a longer passage",
         "One list of the vocabulary ids of a sentence's words"], 0,
        "Semantic search compares a query with whole documents.",
        "A sentence embedding packs a whole text into one fixed-size vector. It is the building block of semantic search and RAG retrieval.",
        topic="sentence", level=1),
    out('import numpy as np\nH = np.array([[[1., 1.], [3., 3.], [9., 9.]]])   # (batch 1, 3 tokens, dim 2); last is PAD\nmask = np.array([[1, 1, 0]])\nnaive = H.mean(axis=1)\nmasked = (H * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)\nprint(naive, masked)',
        ["[[4.33333333 4.33333333]] [[2. 2.]]", "[[2. 2.]] [[2. 2.]]", "[[4.33333333 4.33333333]] [[4.33333333 4.33333333]]", "[[3. 3.]] [[2. 2.]]"], 0,
        "naive averages all 3 rows; masked divides by the number of real tokens only.",
        "Mean pooling must use the attention mask, or padding leaks into the sentence vector. The masked mean is (1+3)/2 = 2.",
        topic="sentence", level=3),
    mcq("Bi-encoder vs cross-encoder: which is correct?",
        ["Bi-encoder embeds the two texts separately; cross-encoder reads them together",
         "Cross-encoder embeds the two texts separately; bi-encoder reads them together",
         "Bi-encoder is the slower but more accurate one; cross-encoder is the faster one",
         "Cross-encoder gives vectors that can be stored; bi-encoder gives only a score"], 0,
        "Which one lets you embed a million documents once, ahead of time?",
        "Bi-encoders produce reusable vectors, perfect for a vector index. Cross-encoders output a relevance score for one (query, doc) pair and cannot be pre-computed. Reading the two texts together makes the cross-encoder more accurate but much slower.",
        diagram="""
 bi-encoder :  q -> [enc] -> vq    d -> [enc] -> vd   score = cos(vq, vd)
 cross-enc  :  [q ; d] -> [enc] -> score
""",
        topic="sentence", level=2),
    mcq("A typical production retrieval pipeline uses both. In what order?",
        ["Bi-encoder finds the top ~100, then a cross-encoder re-ranks them",
         "Cross-encoder finds the top ~100, then a bi-encoder re-ranks them",
         "Both score every document, then the two scores are added together",
         "Bi-encoder handles short queries, and a cross-encoder handles long ones"], 0,
        "Run the expensive model on as few items as possible.",
        "Retrieve cheaply, re-rank precisely. A cross-encoder over 1M documents means 1M forward passes per query, far too slow.",
        analogy="Like a database: a cheap index scan narrows candidates, then an expensive filter runs on the few remaining rows.",
        topic="sentence", level=2),
    tf("Taking BERT's raw [CLS] vector (without fine-tuning) gives strong sentence embeddings for semantic search.", False,
       "What was [CLS] trained to do during pretraining?",
       "Raw [CLS] (and even raw mean pooling) is poor for similarity; it was often worse than averaging GloVe vectors. Sentence-transformers fine-tune with contrastive pairs to fix this.",
       topic="sentence", level=3),
    mcq("How are models like sentence-transformers (SBERT) trained to give good sentence embeddings?",
        ["Contrastive learning: pull matching pairs together, push others apart",
         "Next-token prediction: guess how each sentence is going to continue",
         "Averaging: copy word2vec vectors and take the mean of each sentence",
         "Compression: shorten each vector until the sentence can't be rebuilt"], 0,
        "The training signal should reward exactly what search needs.",
        "Pairs of related texts are pulled together and the other texts in the batch serve as negatives (multiple-negatives ranking / InfoNCE loss). The objective directly matches how embeddings are used.",
        topic="sentence", level=3),
    mcq("Some embedding models (e.g. E5) require prefixes like 'query: ' and 'passage: '. What happens if you embed both sides without them?",
        ["Retrieval quality drops, with no error to warn you",
         "Retrieval fails, with an error about a missing prefix",
         "Retrieval is unchanged, as the prefixes are cosmetic",
         "Retrieval improves, as less text blurs each vector"], 0,
        "Short questions and long passages look very different.",
        "Asymmetric models learn different roles for queries and documents. Skipping the prefixes, or using them on one side only, quietly hurts recall. Read the model card.",
        topic="sentence", level=4),
    out('import numpy as np\nq = np.array([1., 0.])\ndocs = np.array([[0.6, 0.8], [1., 0.], [0., 1.]])\nscores = docs @ q\nprint(scores, np.argsort(scores)[:2], np.argsort(-scores)[:2])',
        ["[0.6 1.  0. ] [2 0] [1 0]", "[0.6 1.  0. ] [1 0] [2 0]", "[0.6 1.  0. ] [0 1] [1 0]", "[1.  0.6 0. ] [2 0] [1 0]"], 0,
        "argsort sorts ascending: smallest score first.",
        "np.argsort(scores)[:2] returns the two LEAST similar docs. For top-k similarity, sort by -scores (or reverse). A classic retrieval bug.",
        topic="sentence", level=2),

    # ------------------------------------------------------------------
    # dimensions
    # ------------------------------------------------------------------
    mcq("Roughly what size are typical embedding vectors?",
        ["A few hundred to a few thousand numbers",
         "Two or three numbers, as in the diagrams",
         "One number for each word in the document",
         "One number for each word in the vocabulary"], 0,
        "Too few numbers can't separate words; one per word is one-hot again.",
        "Small models use about 384 dims, BERT-base 768, popular API embedding models 1536 to 3072. Diagrams show 2D only for drawing.",
        topic="dimensions", level=1),
    out('n_docs, dim, bytes_per_float = 1_000_000, 768, 4\nprint(round(n_docs * dim * bytes_per_float / 1e9, 2), "GB")',
        ["3.07 GB", "0.77 GB", "30.72 GB", "0.31 GB"], 0,
        "documents x dimensions x 4 bytes (float32).",
        "1M x 768 x 4 bytes = 3.07 GB of raw vectors before any index overhead. Dimension directly drives memory, disk and search cost.",
        topic="dimensions", level=2),
    mcq("What is the trade-off when choosing a higher embedding dimension?",
        ["More nuance, but more memory and slower search",
         "More nuance, with the same memory and search time",
         "Less nuance, but less memory and faster search",
         "Slower training, but no effect on search or storage"], 0,
        "Picture a million stored vectors at 768 and then at 3072 numbers each.",
        "Going from 768 to 3072 dims quadruples storage and distance computation. Quality usually improves a little; benchmark on your own data.",
        topic="dimensions", level=2),
    mcq("What is special about Matryoshka embeddings?",
        ["The first k dimensions alone still work as a smaller embedding",
         "Any random k dimensions still work as a smaller embedding",
         "Each embedding holds the embeddings of its document's sections",
         "Each embedding holds one bit per dimension instead of a float"], 0,
        "Named after Russian nesting dolls.",
        "Matryoshka Representation Learning applies the training loss at several prefix lengths, so the most important information sits in the early dimensions. You can truncate to trade quality for cost.",
        topic="dimensions", level=3),
    out('import numpy as np\nv = np.array([0.5, 0.5, 0.5, 0.5])      # unit-length embedding\nt = v[:2]                                # Matryoshka truncation\nprint(round(float(np.linalg.norm(t)), 3), round(float(np.linalg.norm(t / np.linalg.norm(t))), 3))',
        ["0.707 1.0", "1.0 1.0", "0.5 1.0", "0.707 0.707"], 0,
        "Cutting dimensions also cuts the length.",
        "A truncated vector is no longer unit length (0.707). Re-normalise after truncating, or dot-product scores will no longer equal cosine similarity.",
        topic="dimensions", level=4),
    tf("Truncating a normal (non-Matryoshka) embedding to its first 256 dimensions usually keeps most of its quality.", False,
       "Which training trick puts the important information first?",
       "In ordinary models, information is spread across all dimensions, so naive truncation can damage quality badly. Only Matryoshka-trained models are designed to be cut.",
       topic="dimensions", level=3),
    mcq("Besides fewer dimensions, which technique also shrinks vector storage a lot?",
        ["Quantisation: store int8 or 1-bit numbers, not float32",
         "Normalisation: scale every vector to a length of 1",
         "Serialisation: store the vectors as compact JSON text",
         "Over-fetching: retrieve extra candidates and rescore them"], 0,
        "float32 is 4 bytes per number.",
        "int8 quantisation is 4x smaller, binary 32x smaller, usually with a re-ranking step on full vectors to recover accuracy. It combines well with Matryoshka truncation.",
        topic="dimensions", level=4),
    mcq("In very high dimensions with random data, the nearest and farthest neighbours of a point end up at almost the same distance. What is this called?",
        ["Distance concentration",
         "Distance weighting",
         "Distance-metric learning",
         "Embedding collapse"], 0,
        "It is one face of the curse of dimensionality.",
        "As dimensions grow, distances bunch together: for random data the max/min distance ratio approaches 1, so 'nearest' becomes less meaningful. This is part of the curse of dimensionality. Real embeddings lie on lower-dimensional structure, which is why search still works.",
        topic="dimensions", level=4),

    # ------------------------------------------------------------------
    # vector-search
    # ------------------------------------------------------------------
    mcq("What is semantic search?",
        ["Finding the documents whose meaning is closest to the query",
         "Finding the documents that contain the query's exact words",
         "Finding the documents that other documents link to the most",
         "Finding the documents that users opened after similar queries"], 0,
        "'cheap flights' should find 'low-cost airfare'.",
        "Embed every document once, embed the query at search time, return the nearest vectors. Keyword search matches strings; semantic search matches meaning.",
        topic="vector-search", level=1),
    mcq("What does a vector database do that a normal SQL index doesn't?",
        ["Quickly finds the stored vectors most similar to a query vector",
         "Quickly finds the stored rows that exactly equal a query value",
         "Quickly finds the stored rows between a low and a high value",
         "Quickly trains the embedding model on the vectors it has stored"], 0,
        "A B-tree answers 'where id = 42'. What question does a vector index answer?",
        "A B-tree or hash index is built for equality and ranges. A vector index (HNSW, IVF) is built for 'top-k closest by cosine/dot'.",
        analogy="A vector DB is an index for similarity instead of equality.",
        topic="vector-search", level=1),
    out('import numpy as np\nrng = np.random.default_rng(0)\ndocs = rng.normal(size=(1000, 8))\ndocs /= np.linalg.norm(docs, axis=1, keepdims=True)\nq = docs[42] + 0.01 * rng.normal(size=8)\ntop3 = np.argsort(-(docs @ q))[:3]\nprint(top3[0])',
        ["42", "0", "999", "3"], 0,
        "The query is a tiny nudge away from one stored document.",
        "Brute-force search: one matrix-vector product scores every document, then argsort picks the best. Exact, and fine for thousands to a few hundred thousand vectors.",
        topic="vector-search", level=2),
    out('n_docs, dim = 10_000_000, 768\nprint(f"{n_docs * dim:.2e}")',
        ["7.68e+09", "7.68e+06", "1.00e+07", "7.68e+10"], 0,
        "Brute force = one multiply-add per dimension per document.",
        "About 7.7 billion multiply-adds per query for exact search over 10M vectors. At many queries per second, that is why vector DBs use approximate indexes.",
        topic="vector-search", level=3),
    mcq("ANN stands for Approximate Nearest Neighbour. What do you give up for its speed?",
        ["Certainty: it may miss some true nearest neighbours",
         "Freshness: it can't add vectors after it has been built",
         "Flexibility: it works with Euclidean distance only",
         "Precision: it returns each distance as a whole number"], 0,
        "What could be wrong with the list of results it returns?",
        "ANN indexes trade a little recall (say 95-99%) for searching millions of vectors in milliseconds. You measure recall@k against brute force to tune them.",
        topic="vector-search", level=2),
    mcq("What is the main idea behind HNSW (Hierarchical Navigable Small World)?",
        ["A layered graph: long jumps on top, short local links below",
         "A hash table: similar vectors share a bucket and are compared",
         "A set of clusters: only the closest few are searched in full",
         "A sorted list: vectors are ordered by their first dimension"], 0,
        "How does a skip list reach an item without visiting them all?",
        "Search starts on the sparse top layer, hops greedily closer, drops down a layer and repeats. It costs roughly logarithmic time with high recall, at the price of extra memory for the graph links.",
        diagram="""
 L2:  A ---------------- F            (few nodes, long hops)
 L1:  A ------ C ------- F ---- H
 L0:  A - B - C - D - E - F - G - H   (all nodes, short hops)
      search: enter at top, greedy step closer, go down
""",
        analogy="Like a skip list or an airline network: fly hub to hub, then take local roads.",
        topic="vector-search", level=3),
    mcq("In HNSW, raising efSearch (the size of the candidate list during a query) does what?",
        ["Raises recall but makes each query slower",
         "Raises recall and makes each query faster",
         "Lowers recall but makes each query faster",
         "Raises recall but needs the index rebuilt"], 0,
        "More candidates explored = ?",
        "efSearch is the runtime speed/recall knob. M (links per node) and efConstruction affect build time, memory and graph quality.",
        topic="vector-search", level=3),
    mcq("An IVF index clusters vectors (say into 1000 lists) and searches only the closest nprobe lists. What happens with nprobe = 1?",
        ["Very fast, but it misses neighbours in the next cluster",
         "Very slow, but it finds the same results as brute force",
         "Very fast, but it works only if vectors aren't normalised",
         "Very slow, because each vector becomes its own cluster"], 0,
        "What share of the data does one list out of 1000 hold?",
        "IVF trades recall for speed through nprobe: queries near cluster borders lose neighbours that fell into the next cell. nprobe = number of lists gives brute force again.",
        topic="vector-search", level=4),
    mcq("You need 'top 5 similar products that are in stock and under $50'. Filtering AFTER the ANN search returns only 1 result. Why?",
        ["Most of the top-k failed the filter; filter during the search instead",
         "The metadata changed the vectors; keep prices out of the database",
         "Cosine can't compare prices; add the price as an extra dimension",
         "The index missed close neighbours; rebuild it with more links instead"], 0,
        "Which items did the filter get to see?",
        "Post-filtering a small top-k can leave almost nothing. Production vector DBs support filtered HNSW / pre-filtering; otherwise over-fetch (k = 100) and then filter. The index did its job here: a rebuilt one would return much the same top-k, and those items would still fail the filter.",
        topic="vector-search", level=4),
    tf("For a few thousand documents, a plain NumPy matrix multiply (brute force) is often fast enough and simpler than running a vector database.", True,
       "5,000 x 768 multiply-adds is tiny for a CPU.",
       "Exact search over thousands of vectors takes milliseconds. Add an ANN index when scale or latency requires it; avoid extra infrastructure you don't need.",
       topic="vector-search", level=3),

    # ------------------------------------------------------------------
    # drift-bias
    # ------------------------------------------------------------------
    tf("You can safely compare an embedding from model A with an embedding from model B, as long as both have 768 dimensions.", False,
       "Same shape does not mean the same coordinate system.",
       "Each model learns its own space; dimension 17 means something different in each. Cross-model cosine scores are meaningless even when the shapes match.",
       topic="drift-bias", level=1),
    mcq("You upgrade your embedding model. What must you do with the vectors already in your index?",
        ["Re-embed the whole corpus with the new model",
         "Normalise the old vectors to a length of 1",
         "Re-embed only the documents added since then",
         "Pad the old vectors to the new model's size"], 0,
        "Queries and documents must live in the same space.",
        "Mixing old document vectors with new query vectors breaks search silently. Version your index by model name, re-embed, and switch over in one step (blue-green).",
        analogy="Like changing a password-hash algorithm: old hashes don't match new ones, so you must migrate.",
        topic="drift-bias", level=2),
    out('import numpy as np\ndef cos(a, b):\n    return round(float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b))), 2)\nR = np.array([[0., -1.], [1., 0.]])        # model B = model A rotated 90 degrees\ncat_A, kitten_A = np.array([1., 0.2]), np.array([0.9, 0.3])\ncat_B, kitten_B = R @ cat_A, R @ kitten_A\nprint(cos(cat_A, kitten_A), cos(cat_B, kitten_B), cos(cat_A, cat_B))',
        ["0.99 0.99 0.0", "0.99 0.99 1.0", "0.99 0.0 0.0", "1.0 1.0 1.0"], 0,
        "A rotation keeps the angles WITHIN one space but moves every vector.",
        "Each model is self-consistent (cat ~ kitten = 0.99 in both), yet the same word compared ACROSS models scores 0. Real models differ by far more than a rotation, so mixed indexes are garbage.",
        topic="drift-bias", level=3),
    mcq("A team's RAG search quality slowly drops over months; nothing in the code changed. What is a likely embedding-related cause?",
        ["Data drift: new documents and queries use terms the model handles poorly",
         "Weight drift: the embedding model's weights change a little on every call",
         "Index decay: stored vectors lose precision each time that they are read",
         "Metric drift: cosine scores fall as the number of stored vectors grows"], 0,
        "Which parts of the system can change when nobody deploys anything?",
        "New product names, slang or domains shift the input distribution. Monitor retrieval quality with a fixed eval set, and re-evaluate or fine-tune the embedding model.",
        topic="drift-bias", level=3),
    mcq("A provider silently updates the model behind the same embedding API name. Your index has 2M vectors from before the update. What is the safest practice?",
        ["Pin the model version, store it with each vector, and test a fixed probe text",
         "Trust the API name, store only the vectors, and re-embed the corpus every year",
         "Pin the index version, keep the old vectors, and embed new texts with the update",
         "Search with old and new query vectors, and average the two scores for each result"], 0,
        "How would you even DETECT the change?",
        "Treat the embedding model like a schema version: pin it, record it per vector, and run a canary (embed fixed texts and compare with stored vectors). Re-embed on any change.",
        topic="drift-bias", level=4),
    mcq("The word2vec analogy 'man : computer programmer :: woman : ?' famously returned 'homemaker'. What does this show?",
        ["Embeddings absorb social biases from their training text",
         "Embeddings contain an arithmetic bug for long phrases",
         "Embeddings can only solve analogies about countries",
         "Embeddings need a larger vocabulary to handle job titles"], 0,
        "Where did the model learn its associations?",
        "Embeddings reflect co-occurrence statistics, including stereotypes. Downstream systems (search, CV screening) can then reproduce or even amplify those biases.",
        topic="drift-bias", level=2),
    out('import numpy as np\ng = np.array([1., 0., 0.])               # unit "gender direction" (he - she, normalised)\nv = np.array([0.4, 0.7, 0.2])            # embedding of "engineer"\nv_debiased = v - (v @ g) * g\nprint(round(float(v @ g), 2), round(float(v_debiased @ g), 2), v_debiased)',
        ["0.4 0.0 [0.  0.7 0.2]", "0.4 0.4 [0.4 0.7 0.2]", "0.0 0.0 [0.  0.7 0.2]", "0.4 0.0 [0.4 0.  0. ]"], 0,
        "Subtract the vector's projection onto g.",
        "Hard debiasing removes the component along a bias direction. Research later showed bias stays recoverable from other directions, so projection alone is not a full fix.",
        topic="drift-bias", level=4),
    tf("Removing the gender direction from word embeddings fully eliminates gender bias in downstream use.", False,
       "Can a classifier still guess gender-associated words afterwards?",
       "Gonen & Goldberg (2019) showed that 'debiased' words still cluster by their old gender association. Projection hides bias on one axis but it stays encoded elsewhere.",
       topic="drift-bias", level=4),
    # ------------------------------------------------------------------
    # embedding-code (round 2)
    # ------------------------------------------------------------------
    out("""import torch
emb = torch.nn.Embedding(10, 3)
print(emb.weight.shape)""",
        ["torch.Size([10, 3])", "torch.Size([3, 10])", "torch.Size([10])", "torch.Size([30])"], 0,
        "Embedding(num_embeddings, embedding_dim): one row per ID.",
        "nn.Embedding is a learnable table with one row per token ID (10) and one column per dimension (3). Looking up ID 7 returns row 7. It is just a matrix you index into, trained by backprop like any other weight.",
        question="Creating a PyTorch embedding table. What does this print?",
        analogy="A key-value store where the key is an integer ID and the value is a learned vector.",
        topic="embedding-code", level=1),
    tf("nn.Embedding expects integer (long or int) index tensors; passing float IDs like torch.tensor([1.0, 2.0]) raises an error.", True,
       "Can you index row 1.5 of a table?",
       "Indices must be integer tensors. A common bug is building IDs with torch.tensor(list_of_numpy_floats) or after a division, which produces float32 and a RuntimeError. Cast with .long() at the data-loading boundary.",
       topic="embedding-code", level=2),
    out("""import torch
torch.manual_seed(0)
emb = torch.nn.Embedding(5, 2, padding_idx=0)
emb(torch.tensor([0, 3, 0])).sum().backward()
print(emb.weight[0].tolist(), emb.weight.grad[:, 0].tolist())""",
        ["[0.0, 0.0] [0.0, 0.0, 0.0, 1.0, 0.0]",
         "[0.0, 0.0] [2.0, 0.0, 0.0, 1.0, 0.0]",
         "[1.0, 1.0] [0.0, 0.0, 0.0, 1.0, 0.0]",
         "[0.0, 0.0] [1.0, 1.0, 1.0, 1.0, 1.0]"], 0,
        "padding_idx rows start at zero and never receive gradient.",
        "With padding_idx=0 the pad row is initialised to zeros and its gradient is always zero, so padding contributes a zero vector that never learns. Only looked-up rows get gradient: row 3 gets 1.0, the other rows get nothing. Without padding_idx, row 0 would have received 2.0 from the two pad positions.",
        question="An embedding with padding_idx, after one backward pass. What does this print?",
        topic="embedding-code", level=3),
    out("""import torch
E = torch.arange(12.).reshape(4, 3)
bag = torch.nn.EmbeddingBag.from_pretrained(E, mode="mean")
print(bag(torch.tensor([[0, 2]])).tolist())""",
        ["[[3.0, 4.0, 5.0]]", "[[6.0, 8.0, 10.0]]", "[[0.0, 1.0, 2.0], [6.0, 7.0, 8.0]]", "[[1.5, 2.5, 3.5]]"], 0,
        "Rows 0 and 2 are [0, 1, 2] and [6, 7, 8].",
        "EmbeddingBag looks up the rows and reduces them in one fused op: the mean of [0, 1, 2] and [6, 7, 8] is [3, 4, 5]. It is the classic fast bag-of-embeddings text classifier (fastText-style) and saves materialising the (batch, seq, d) tensor. mode='sum' would give [6, 8, 10].",
        question="EmbeddingBag in mean mode. What does this print?",
        topic="embedding-code", level=3),
    tf("nn.Embedding.from_pretrained(weights) creates a trainable table by default, so loading GloVe vectors this way fine-tunes them.", False,
       "Check the default of the freeze argument.",
       "from_pretrained defaults to freeze=True, so weight.requires_grad is False and the vectors never change. If you meant to fine-tune them, pass freeze=False. The reverse bug is also common: fine-tuning pretrained vectors on a tiny dataset and over-fitting them.",
       topic="embedding-code", level=3),
    out("""import torch
torch.manual_seed(0)
emb = torch.nn.Embedding(3, 2)
opt = torch.optim.Adam(emb.parameters(), lr=0.1)
for ids in ([0], [1]):
    opt.zero_grad()
    emb(torch.tensor(ids)).sum().backward()
    before = emb.weight.detach().clone()
    opt.step()
    print((emb.weight - before).abs().sum(1).gt(0).tolist())""",
        ["[True, False, False]\n[True, True, False]",
         "[True, False, False]\n[False, True, False]",
         "[True, True, True]\n[True, True, True]",
         "[True, False, False]\n[True, True, True]"], 0,
        "In step 2 row 0 has zero gradient, but Adam remembers step 1.",
        "Step 1 only touches row 0. In step 2, row 0's gradient is zero, but its Adam momentum from step 1 is not, so it keeps moving. Row 2 was never seen, so its momentum is zero and it stays put. With dense Adam, rows that are absent from a batch still drift; for huge vocabularies use sparse=True with SparseAdam, or accept it.",
        question="Dense Adam on an embedding table over two steps. What does this print?",
        topic="embedding-code", level=4),
    mcq("A recommender has a 50-million-row item embedding table, and each batch touches only a few thousand rows. Training is slow and memory-heavy. What is the standard PyTorch remedy?",
        ["Use nn.Embedding(..., sparse=True) with an optimizer such as SparseAdam",
         "Use nn.Embedding(..., padding_idx=0) with a much smaller batch size",
         "Use nn.Embedding.from_pretrained(..., freeze=True) and train the top layers",
         "Use nn.Embedding(..., dtype=torch.float64) with a lower learning rate"], 0,
        "How many of the 50M rows have a useful gradient after one batch?",
        "By default the embedding gradient is a dense tensor the size of the whole table, plus two Adam state tensors of the same size. sparse=True produces a sparse gradient of only the touched rows, and SparseAdam updates only those rows and their state. Freezing the table would be cheap too, but then the items never learn. The catch: only some optimizers support sparse gradients, and weight decay on all rows no longer happens.",
        topic="embedding-code", level=4),
    tf("nn.Embedding(..., max_norm=1.0) rescales looked-up rows whose norm exceeds 1.0, and it does so by modifying the weight table in place during the forward pass.", True,
       "Read the documentation note about max_norm.",
       "max_norm renormalises the selected rows in place. Surprises: the weight changes even under torch.no_grad() lookups, and if the same weight is used elsewhere (e.g. tied to an output layer) the in-place change can break autograd. Many practitioners normalise the output vectors instead.",
       topic="embedding-code", level=4),
    # ------------------------------------------------------------------
    # contrastive (round 2)
    # ------------------------------------------------------------------
    fill("In contrastive training, a (query, matching passage) pair that should end up close together is called a ____ pair.", "positive",
         "The opposite of a negative pair.",
         "Positive pairs (a question and its answer, two paraphrases) are pulled together; negatives (unrelated texts) are pushed apart. The embedding model learns 'similar' only from which pairs you label as positive, so the training pairs define what your search engine will treat as relevant.",
         topic="contrastive", level=1),
    mcq("What does contrastive training of an embedding model do?",
        ["Pulls matching pairs together and pushes non-matching texts apart",
         "Pulls all the texts together so that they share one narrow region",
         "Predicts the next token so that the model learns fluent language",
         "Groups the texts with k-means so that each gets a cluster label"], 0,
        "What must be true of the cosines for search to rank well?",
        "The loss looks at similarities directly: the matching passage must score higher than the others. That is why contrastively trained models beat raw BERT or LLM hidden states for search: the objective is the same as the way the vectors are used.",
        diagram="""
 before training         after training
   q .      . d+           q . . d+
       . d-                            . d-
 (scattered)             (q near d+, far from d-)
""",
        topic="contrastive", level=2),
    out("""import torch
import torch.nn.functional as F
q = F.normalize(torch.tensor([[1., 0.], [0., 1.]]), dim=1)
d = F.normalize(torch.tensor([[1., 0.1], [0.1, 1.]]), dim=1)
for t in (1.0, 0.1):
    print(round(F.cross_entropy(q @ d.T / t, torch.arange(2)).item(), 4))""",
        ["0.3424\n0.0001", "0.3424\n0.3424", "0.0001\n0.3424", "0.6931\n0.0"], 0,
        "Row i's correct 'class' is document i; the other document in the batch is the negative.",
        "This is InfoNCE with in-batch negatives: a softmax over one row of similarities, target = the diagonal. The positive scores 0.995 and the negative 0.0995. At temperature 1 that gap is small in logit terms (loss 0.34); dividing by 0.1 multiplies the gap by 10 and the loss nearly vanishes. Temperature sets how sharply the loss separates scores, so it is a key hyperparameter (typically 0.01-0.1).",
        question="InfoNCE loss with in-batch negatives at two temperatures. What does this print?",
        topic="contrastive", level=3),
    mcq("Why do contrastive embedding models usually benefit from larger batch sizes when using in-batch negatives?",
        ["Each query is compared with more negatives in every step",
         "Each query is compared with more positives in every step",
         "Each step uses a larger embedding size for every query",
         "Each step sees fewer mistakes in the labels of the pairs"], 0,
        "With batch size B, what is each query compared with?",
        "With batch size B each query gets B - 1 negatives at no extra cost. More negatives make the task harder and the gradients more informative. That is why embedding training uses batches in the thousands and tricks like gradient caching to fit them in memory.",
        topic="contrastive", level=3),
    out("""import numpy as np
a, p, n = np.array([1., 0.]), np.array([0.8, 0.6]), np.array([0.6, 0.8])
d = lambda x, y: np.linalg.norm(x - y)
print(round(max(0.0, d(a, p) - d(a, n) + 0.5), 3))""",
        ["0.238", "0.0", "0.762", "-0.262"], 0,
        "Triplet loss = max(0, d(anchor, positive) - d(anchor, negative) + margin).",
        "d(a, p) = 0.632 and d(a, n) = 0.894. The positive is already closer, but not by the 0.5 margin, so loss = 0.632 - 0.894 + 0.5 = 0.238. Without the margin the loss would be 0, and training would stop as soon as positives are barely closer. The max(0, ...) means satisfied triplets contribute nothing, which is why mining hard triplets matters.",
        question="Triplet loss with a margin of 0.5. What does this print?",
        topic="contrastive", level=3),
    mcq("A Q&A dataset has many near-duplicate questions. With in-batch negatives, two paraphrased questions with the same answer often land in one batch. What goes wrong?",
        ["Correct answers are treated as negatives and pushed away",
         "Duplicate answers are treated as positives and counted twice",
         "Similar questions cancel out, so the batch gives no gradient",
         "Similar questions make the loss negative, so training diverges"], 0,
        "What label does the other question's answer get for this query?",
        "These are false negatives. In-batch negatives assume 'everything else is wrong'. Duplicates break that assumption and the loss actively pushes correct answers away from their question, which hurts recall. Fixes: deduplicate or group by answer before batching, or mask same-answer pairs out of the loss.",
        topic="contrastive", level=4),
    mcq("You mine hard negatives by taking the top 5 BM25 results for each training query that are not labelled positive. Fine-tuning makes retrieval worse. What is the most likely reason?",
        ["Many of the 'negatives' are relevant but unlabelled, so good answers get pushed away",
         "Many of the 'negatives' are far too easy, so the model learns nothing new from them",
         "Hard negatives always hurt retrieval, so only random passages should ever be used",
         "BM25 negatives match on keywords, so they can't be used to train a dense retriever"], 0,
        "How complete are relevance labels usually?",
        "Real datasets label one or two positives per query, and the top BM25 hits often include other correct passages. Treating them as negatives is label noise aimed at your best candidates. Standard practice: skip the very top ranks (mine from, say, 30-100), and drop candidates a cross-encoder scores as relevant.",
        topic="contrastive", level=4),
    tf("In InfoNCE, lowering the temperature makes the loss concentrate on the hardest negatives (those with similarity close to the positive).", True,
       "Dividing by a small number exaggerates differences before the softmax.",
       "A low temperature sharpens the softmax, so the negatives scoring nearest the positive dominate the gradient while easy negatives contribute almost nothing. Too low and training becomes unstable and over-sensitive to false negatives; too high and everything looks equally similar. Many models learn the temperature.",
       topic="contrastive", level=4),
    out("""import math
import torch
import torch.nn.functional as F
z = F.normalize(torch.ones(8, 4), dim=1)       # every text gets the same vector
loss = F.cross_entropy(z @ z.T / 0.05, torch.arange(8))
print(round(loss.item(), 4), round(math.log(8), 4))""",
        ["2.0794 2.0794", "0.0 2.0794", "0.1386 2.0794", "nan 2.0794"], 0,
        "If all similarities are equal, the softmax is uniform over the batch.",
        "When the encoder collapses (every input maps to the same vector), each row of logits is constant, the softmax is uniform and the loss equals ln(batch size) = ln 8 = 2.0794, whatever the temperature. A contrastive loss stuck at ln(B) is a red flag for collapse: check the learning rate, the pooling, and whether the inputs reach the encoder at all.",
        question="Contrastive loss when the encoder has collapsed. What does this print?",
        topic="contrastive", level=4),
    # ------------------------------------------------------------------
    # hybrid-search (round 2)
    # ------------------------------------------------------------------
    mcq("What is BM25?",
        ["A keyword ranking function that refines TF-IDF",
         "A neural embedding model with 25 layers",
         "A vector index that refines the HNSW graph",
         "A compression method for storing embeddings"], 0,
        "It is the classic engine behind Elasticsearch and Lucene.",
        "BM25 scores a document by the query terms it contains, weighted by how rare each term is (IDF), with saturation for repeated terms and a correction for document length. No training, no GPU, and still a strong baseline that dense retrieval is measured against.",
        topic="hybrid-search", level=1),
    mcq("Users search a support index for error codes like 'ERR-4012'. Dense embedding search returns tickets about other errors. What is the usual fix?",
        ["Hybrid search: run BM25 alongside and fuse the rankings",
         "Larger vectors: use a model with more dimensions per text",
         "A lower threshold: accept results with a smaller cosine",
         "Cleaner text: strip the numbers out before embedding"], 0,
        "Which method matches exact strings?",
        "Dense models capture meaning but blur rare exact tokens: 'ERR-4012' and 'ERR-4013' look almost identical to them. BM25 matches the exact term. Hybrid search gets semantic recall plus exact-match precision for IDs, names, SKUs and code symbols, which is why most production RAG stacks use it.",
        topic="hybrid-search", level=2),
    out("""bm25 = {"A": 1, "B": 2, "C": 3}           # doc -> rank
dense = {"C": 1, "A": 2, "D": 3}
k = 60
docs = sorted(set(bm25) | set(dense))
score = {d: sum(1 / (k + r[d]) for r in (bm25, dense) if d in r) for d in docs}
print(sorted(score, key=score.get, reverse=True))""",
        ["['A', 'C', 'B', 'D']", "['C', 'A', 'B', 'D']", "['A', 'B', 'C', 'D']", "['A', 'C', 'D', 'B']"], 0,
        "A is ranked 1 and 2; C is ranked 3 and 1.",
        "Reciprocal Rank Fusion adds 1/(k + rank) from every list. A: 1/61 + 1/62; C: 1/63 + 1/61, slightly less; B and D appear in one list each. Documents found by both retrievers float to the top. RRF only uses ranks, so it needs no score calibration between BM25 and cosine.",
        diagram="""
 doc  bm25  dense   RRF (k=60)
  A    1     2      1/61 + 1/62 = 0.03252
  C    3     1      1/63 + 1/61 = 0.03227
  B    2     -      1/62        = 0.01613
  D    -     3      1/63        = 0.01587
""",
        question="Reciprocal Rank Fusion of a BM25 ranking and a dense ranking. What does this print?",
        topic="hybrid-search", level=3),
    fill("The Reciprocal Rank Fusion score of a document is the sum, over the retrievers, of 1 / (k + ____), with k usually 60.", "rank",
         "It uses positions in the result lists, not raw scores.",
         "RRF(d) = sum over lists of 1 / (k + rank_d). The constant k = 60 damps the advantage of the very top ranks. Because it uses only ranks, it fuses retrievers whose scores live on different scales.",
         topic="hybrid-search", level=3),
    mcq("A teammate fuses BM25 and dense search by adding the raw scores: bm25_score + cosine. Results are basically the BM25 ranking. Why?",
        ["BM25 scores are much larger than cosines, so they dominate the sum",
         "Cosine scores are mostly negative, so they cancel out in the sum",
         "Adding the scores is the same as RRF, which favours keyword matches",
         "Dense scores are given in ranks, so they can't be added to BM25 scores"], 0,
        "Compare a typical BM25 score with a typical cosine.",
        "BM25 is unbounded (often 5-30) while cosine sits in [-1, 1]. Raw-score fusion needs normalisation (min-max or z-score per query) and a tuned weight, and BM25 ranges vary from query to query. Rank-based fusion (RRF) side-steps this, which is why it is a common default in vector databases. It is the classic mistake of summing values in different units.",
        analogy="Like adding milliseconds to seconds and wondering why one term always wins.",
        topic="hybrid-search", level=3),
    out("""retrieved = [["d3", "d1", "d7"], ["d2", "d9", "d4"], ["d8", "d6", "d5"]]
relevant = [{"d1"}, {"d4", "d0"}, {"d2"}]
r = [len(set(ret[:3]) & rel) / len(rel) for ret, rel in zip(retrieved, relevant)]
print([round(x, 2) for x in r], round(sum(r) / len(r), 2))""",
        ["[1.0, 0.5, 0.0] 0.5", "[1.0, 1.0, 0.0] 0.67", "[0.33, 0.33, 0.0] 0.22", "[1.0, 0.5, 0.0] 0.75"], 0,
        "recall@3 = relevant docs found in the top 3 / all relevant docs, per query, then averaged.",
        "Query 1 finds its only relevant doc (1.0), query 2 finds 1 of 2 (0.5), query 3 finds none (0.0); the mean is 0.5. For RAG, recall@k of the retriever caps answer quality: the LLM cannot use a chunk it never received. Build a small labelled query set and track this before tuning prompts.",
        question="Mean recall@3 of an embedding retriever over three queries. What does this print?",
        topic="hybrid-search", level=3),
    out("""def tf_part(tf, k1=1.2):
    return tf * (k1 + 1) / (tf + k1)
print([round(tf_part(t), 2) for t in (1, 2, 10, 100)])""",
        ["[1.0, 1.38, 1.96, 2.17]", "[1, 2, 10, 100]", "[1.0, 1.69, 3.3, 5.6]", "[2.2, 2.2, 2.2, 2.2]"], 0,
        "The term-frequency part approaches k1 + 1 = 2.2 as tf grows.",
        "BM25 saturates term frequency: the 2nd occurrence adds a lot, the 100th almost nothing, and the ceiling is k1 + 1. Raw TF-IDF grows linearly, so keyword-stuffed documents win. Saturation (plus length normalisation, parameter b) is the main reason BM25 beats plain TF-IDF for ranking.",
        question="The term-frequency saturation part of BM25. What does this print?",
        topic="hybrid-search", level=3),
    mcq("You embed whole 20-page documents as single vectors for RAG. Searches for specific facts return the right documents only sometimes. What is the main problem?",
        ["One vector blurs many topics, so a single fact barely affects it",
         "One vector grows with the text, so long documents always score higher",
         "One vector keeps every fact, but cosine can only read the first few",
         "One vector holds only names and dates, so other facts are left out"], 0,
        "Average the meaning of 40 different paragraphs: what is left?",
        "Pooling over thousands of tokens dilutes every individual fact, and many encoders truncate long input anyway. Chunks of a few hundred tokens keep each vector about one thing. Too-small chunks lose context, so a common pattern is 'retrieve small, return big' (small chunks for search, the parent section for the LLM).",
        topic="hybrid-search", level=3),
    mcq("You evaluate a retriever on queries an LLM generated from your own chunks ('write a question this passage answers'). BM25 scores much higher than on real user queries. What is the main issue?",
        ["The questions copy the passages' wording, which favours keyword matching",
         "The questions avoid the passages' wording, which favours keyword matching",
         "The questions are harder than real ones, which only BM25 can cope with",
         "The questions share one topic, which lets BM25 reuse its word counts"], 0,
        "What did the LLM have in front of it when it wrote each question?",
        "Synthetic queries leak the answer's vocabulary, inflating keyword methods and hiding the paraphrase gap that dense retrieval exists to solve. Mitigations: prompt for paraphrased or high-level questions, mix in real logged queries, and check per-source metrics. An eval set that does not look like production traffic is a test suite that tests the wrong thing.",
        topic="hybrid-search", level=4),
    tf("A modern dense retriever always beats BM25, so on a new domain with no training data you can drop keyword search.", False,
       "Think of the BEIR zero-shot benchmark results.",
       "Zero-shot benchmarks across many domains (BEIR) showed BM25 is a stubbornly strong baseline: many dense models lost to it out of domain, especially on rare terms and technical jargon. Newer models close the gap, but hybrid search remains the safe default when you can't fine-tune or evaluate on your own data.",
       topic="hybrid-search", level=4),
    # ------------------------------------------------------------------
    # deeper L3/L4 on existing topics (round 2)
    # ------------------------------------------------------------------
    out("""import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
a = np.array([[0., 0.]]); b = np.array([[1., 2.]])
with np.errstate(invalid="ignore", divide="ignore"):
    manual = (a @ b.T / (np.linalg.norm(a) * np.linalg.norm(b)))[0, 0]
print(float(manual), float(cosine_similarity(a, b)[0, 0]))""",
        ["nan 0.0", "0.0 0.0", "nan nan", "ZeroDivisionError"], 0,
        "A zero vector has norm 0. How does each implementation handle 0 / 0?",
        "The hand-written formula divides 0 by 0 and returns NaN; sklearn normalises first and leaves zero rows as zeros, so it reports 0.0. NumPy only warns, so a NaN score can slip into a sort and silently scramble the ranking (NaN compares false with everything). Zero vectors appear from empty chunks or failed embedding calls: validate them at ingestion.",
        question="Cosine similarity with a zero vector, by hand and with sklearn. What does this print?",
        topic="similarity", level=4),
    out("""import numpy as np
Q = np.array([[1., 0.], [0., 1.]])                     # 2 query token vectors
D = np.array([[0.9, 0.1], [0.2, 0.8], [0.6, 0.6]])     # 3 doc token vectors
S = Q @ D.T
print(S.max(axis=1).round(2).tolist(), round(float(S.max(axis=1).sum()), 2))""",
        ["[0.9, 0.8] 1.7", "[0.9, 0.8, 0.6] 2.3", "[0.6, 0.6] 1.2", "[0.9, 0.8] 0.85"], 0,
        "For each query token, take its best-matching document token, then add.",
        "This is ColBERT-style late interaction (MaxSim): every query token finds its best document token, and the per-token maxima are summed. It keeps token-level detail that a single pooled vector loses, at the cost of storing one vector per token (often 50-100x the storage of one vector per chunk). Taking the max over axis 0 instead would score per document token, the wrong direction.",
        diagram="""
            doc tok1  tok2  tok3     max
 query t1    0.9      0.2   0.6  ->  0.9
 query t2    0.1      0.8   0.6  ->  0.8
                                sum  1.7
""",
        question="Late-interaction (MaxSim) scoring of one document. What does this print?",
        topic="sentence", level=4),
    out("""import numpy as np
rng = np.random.default_rng(0)
A = rng.normal(size=(50, 3))                     # vectors in space A
R, _ = np.linalg.qr(rng.normal(size=(3, 3)))     # a random rotation
B = A @ R                                        # the same vectors, rotated
U, _, Vt = np.linalg.svd(A.T @ B)
W = U @ Vt                                       # orthogonal Procrustes
print(np.allclose(A @ W, B), round(float(np.abs(A @ W - B).max()), 6))""",
        ["True 0.0", "False 1.0", "True 0.5", "False 0.0"], 0,
        "Procrustes finds the best rotation from A to B.",
        "When two spaces differ only by a rotation, orthogonal Procrustes recovers it exactly, using paired vectors of the same items. Real model upgrades are not pure rotations (different training, different geometry), so a learned mapping only approximates the new space and loses recall. It is a stopgap during migration; re-embedding the corpus is the real fix.",
        question="Aligning two embedding spaces with orthogonal Procrustes. What does this print?",
        topic="drift-bias", level=4),
    out("""import math
t = 1e-5                          # subsampling threshold
for f in (0.05, 1e-5):            # word frequency: 'the' vs a rare word
    print(round(1 - math.sqrt(t / f), 3))""",
        ["0.986\n0.0", "0.05\n1e-05", "0.014\n1.0", "0.986\n1.0"], 0,
        "This is the probability of DISCARDING an occurrence of the word.",
        "word2vec randomly drops frequent words during training: 'the' (5% of tokens) is discarded 98.6% of the time, a word at the threshold never. This speeds training and improves rare-word vectors, because 'the' appears next to everything and teaches little. It also effectively widens the context window around content words.",
        question="word2vec's subsampling of frequent words. What does this print?",
        topic="word2vec", level=3),
    out("""exact = [[1, 4, 7], [2, 5, 9]]       # brute-force top-3 (ground truth)
approx = [[1, 7, 3], [2, 5, 9]]      # what the ANN index returned
hits = sum(len(set(e) & set(a)) for e, a in zip(exact, approx))
print(round(hits / 6, 2))""",
        ["0.83", "0.5", "1.0", "0.67"], 0,
        "Count how many of the 6 true neighbours the ANN index found.",
        "ANN recall@k is measured against exact brute-force results on a sample of queries: here 5 of 6 true neighbours were found, recall 0.83. Track it whenever you change index parameters (efSearch, nprobe, quantisation). A fast index with 0.8 recall silently drops one in five good chunks before the LLM ever sees them.",
        question="Measuring an ANN index's recall@3 against brute force. What does this print?",
        topic="vector-search", level=3),
    mcq("To build word-level features from BERT for the word 'tokenization', which WordPiece splits into 'token' + '##ization', what is the usual approach?",
        ["Pool the vectors of its sub-word tokens, for example by averaging",
         "Take the [CLS] vector, because it covers every word in the sentence",
         "Look up its row in the input embedding table, one row for each word",
         "Join all the token vectors of the sentence into one much longer vector"], 0,
        "The model gives one vector per token, not per word.",
        "Contextual models output a vector per sub-word token. To get one vector per word (for NER or word similarity), map tokens back to words with word_ids() or offsets and pool their vectors (mean or first sub-token). The input embedding table row is NOT contextual, so looking up the vocabulary misses the point.",
        topic="contextual", level=3),
    mcq("Your embedding model has a 512-token limit. Some chunks are 900 tokens. What happens in most libraries if you embed them as they are?",
        ["The text is cut to 512 tokens, and the rest is silently ignored",
         "The text is split into two parts, and the vectors are averaged",
         "The text is rejected with an error that gives the token count",
         "The text is embedded in full, and the vector gets longer to fit"], 0,
        "The model has room for 512 positions only. What can a library do with the rest?",
        "Most embedding pipelines set truncation on with a max_seq_length, so the tail is dropped without warning. Facts at the end of long chunks become unsearchable. Measure chunk lengths with the model's tokenizer and keep chunks under the limit.",
        topic="sentence", level=3),
    mcq("You switch an index to binary quantisation (keep only the sign of each dimension, compare with Hamming distance). Storage drops 32x but recall falls. What is the standard way to recover most of the recall?",
        ["Fetch more candidates, then re-score them with fuller-precision vectors",
         "Fetch fewer candidates, then re-score them with the same binary vectors",
         "Normalise the binary vectors, then compare them with cosine similarity",
         "Pad the binary vectors with zeros, then compare them bit by bit as before"], 0,
        "Which data could you keep on disk and read for only a few items?",
        "1 bit per dimension (e.g. 1024 dims = 128 bytes) makes search very fast with XOR and popcount, but ranks coarsely. Over-fetch (say top 200) with binary vectors, then rescore with the original floats kept on disk. That two-stage pattern keeps most of the quality at a fraction of the RAM, and only works well for models that tolerate quantisation.",
        topic="dimensions", level=3),
    tf("Embedding the same text twice with the same model version is guaranteed to give bit-for-bit identical vectors, even on different hardware or batch sizes.", False,
       "Floating-point addition is not associative.",
       "GPU kernels, batch composition and hardware change the order of floating-point sums, so vectors can differ in the last few digits. Cosines match to about 1e-6, but exact-equality dedupe or hashing vectors as cache keys breaks. Hash the input text (plus model version) instead.",
       topic="drift-bias", level=3),
    mcq("fastText does not store a vector per character n-gram; it hashes n-grams into a fixed number of buckets (about 2 million by default). What is the consequence?",
        ["Memory is bounded, but unrelated n-grams can share a vector",
         "Memory is unbounded, but every n-gram gets its own vector",
         "Memory is bounded, but unseen words can't be embedded any more",
         "Memory is unbounded, but similar n-grams always share a vector"], 0,
        "Far more than 2 million distinct n-grams exist. Where do the extra ones go?",
        "The hashing trick caps memory regardless of how many distinct n-grams exist, and collisions are tolerated because each word sums many n-grams. Fewer buckets means smaller models (useful on mobile) but more collisions and lower quality.",
        analogy="Like a fixed-size hash map that silently lets two keys share a slot.",
        topic="glove-fasttext", level=3),
    fill("TfidfVectorizer(____=True) replaces the raw term count tf with 1 + log(tf), so a word repeated 100 times does not dominate.", "sublinear_tf",
         "The option makes tf grow slower than linearly.",
         "sublinear_tf=True dampens repetition: 1 occurrence -> 1.0, 3 -> 2.1, 100 -> 5.6. It often helps long or spammy documents, the same intuition as BM25's term-frequency saturation.",
         topic="bow-tfidf", level=3),
    mcq("When would you choose HashingVectorizer over CountVectorizer?",
        ["When the corpus is huge or streaming, so no vocabulary can be kept",
         "When you must explain the results by printing each feature's name",
         "When the corpus is tiny, so every word needs a column of its own",
         "When you need exact document frequencies for every word you have seen"], 0,
        "What does CountVectorizer have to keep in memory?",
        "CountVectorizer stores a vocabulary dict that can grow to millions of entries and must be fit before transform. HashingVectorizer is stateless: a word's column comes from a hash of the word modulo n_features, so it works in parallel and online with no refit. You lose get_feature_names_out() and accept rare collisions.",
        topic="bow-tfidf", level=3),
    mcq("Theory showed that skip-gram with negative sampling (SGNS) is implicitly doing what?",
        ["Factorising a matrix of pointwise mutual information, shifted by log k",
         "Factorising a matrix of raw word counts, with every row scaled by log k",
         "Building a binary tree over the vocabulary, with a depth of about log k",
         "Clustering the vocabulary into k groups, with one shared vector for each"], 0,
        "It connects word2vec to classic count-based methods.",
        "Levy and Goldberg (2014) showed that at the optimum, w . c = PMI(w, c) - log k, where k is the number of negative samples. So word2vec and count-based methods (PMI + SVD, GloVe) are close cousins: the neural trick mainly changes weighting and efficiency, not the information used. More negatives (larger k) shift the matrix more.",
        topic="word2vec", level=4),
    mcq("GloVe minimises a weighted squared error between w_i . w_j and log X_ij. Why does its weighting function f(X_ij) equal 0 when X_ij = 0 and cap at 1 for very frequent pairs?",
        ["log 0 is undefined, and the cap stops very frequent pairs dominating",
         "log 0 is negative, and the cap stops the total loss from going below zero",
         "Zero counts are typing errors, and the cap gives rare pairs the most weight",
         "Zero counts mark synonyms, and the cap keeps every dot product below one"], 0,
        "Two problems: a math one and a balance one.",
        "f(x) = (x / x_max)^0.75 below x_max (100 in the paper) and 1 above it. Zero counts would make log X undefined and would swamp training, since most pairs never co-occur. The cap is the same 'damp the frequent ones' idea as the 0.75 power in word2vec's negative sampling.",
        topic="glove-fasttext", level=4),
    mcq("Your HNSW-based index gets heavy updates: many documents are deleted and re-inserted every day. Over weeks, recall drops and memory grows, though nothing else changed. Why?",
        ["Deleted nodes stay in the graph and weaken it, so it needs rebuilding",
         "Deleted nodes free their memory, so later inserts land in the wrong layer",
         "Re-inserted vectors are rounded each time, so they drift from the originals",
         "Re-inserted vectors all go to the top layer, so searches stop too early"], 0,
        "What can the index do with a node that other nodes still link to?",
        "Removing a node cleanly would mean re-linking its neighbours, so most implementations just mark it deleted and skip it in results. Searches still walk through dead nodes and the graph quality degrades. Plan for it like a database VACUUM: monitor recall on a fixed query set and rebuild or compact the index on a schedule.",
        analogy="Like soft-deleted rows that still bloat a table until you vacuum it.",
        topic="vector-search", level=4),
]
