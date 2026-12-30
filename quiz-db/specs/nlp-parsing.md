# Syntax & Parsing: coverage spec

**Ladder:** Text -> LLMs › Language Tasks   ·   **Prerequisites:** nlp-tokens (what a token is), nlp-embeddings (bag-of-words in outline), Python basics (lists, loops, tuples); no school grammar is assumed
**Why it matters for AI/ML:** The same words in another arrangement mean something else, so any system that must know who did what to whom needs structure, whether it gets it from an explicit parser or learns it inside a neural network. Trees, head lists, attachment scores and the two classic parsing algorithms are still the vocabulary used to build information extraction and grammar tools, to work with languages of freer word order such as Hindi, and to describe what a transformer has or has not learned about syntax.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-structure` | Why sentence structure matters | same words, different arrangement, different request; the subject; how many orders share one bag of words; what syntax and parsing are | a "first word is the doer" rule against a passive; two phrases with identical word counts and opposite meaning | related words further apart than any fixed window; when counting words is enough and when the task depends on relations | — |
| 2 | `constituency` | Constituency and phrase structure | noun phrase as a unit; the head of a phrase; bracket notation, one bracket per phrase | which words a VP node covers; nesting depth of a bracket string; a one-word phrase | phrases nest or sit apart but never partly overlap; phrases as (label, start, end) spans | helper nodes from binarisation must be removed before scoring |
| 3 | `cfg` | Context-free grammars and derivations | reading a rule S -> NP VP; terminals vs non-terminals; deriving a tiny sentence step by step | counting the sentences of a tiny grammar; which rule is recursive; what "context-free" means; growth of a recursive phrase | agreement needs split symbols; counting strings by multiplying along a rule and adding across alternatives | left recursion makes a top-down parser loop |
| 4 | `ambiguity` | Structural ambiguity | prepositional-phrase attachment in "saw the man with the telescope"; naming the word a phrase attaches to | coordination scope ("old men and women"); bracketings of four words; choices multiply | attachment needs knowledge of the words; Catalan numbers in code | a garden-path sentence and a parser that commits early; a probabilistic grammar that ignores the words |
| 5 | `dependency` | Dependency grammar | head and dependent; one head per word; the root; a head list in code | labelled arcs (subject, object); n - 1 arcs; the root is not a position | checking a head list is a tree (one root, no cycle); schemes that choose heads differently; a passive subject is not the doer: reading labels with care | — |
| 6 | `const-vs-dep` | Constituency vs dependency | phrase nodes above words vs words linked directly; the label NP does not say who did what | node and arc counts for one sentence in both notations | converting with head rules, in outline and in code | why dependency -> constituency is not unique; choosing a representation for relation extraction across languages |
| 7 | `projectivity` | Projectivity and free word order | subject-object-verb order in Hindi; role markers `ne` and `ko`; the verb-final root | crossing arcs in a picture; counting crossings; a subtree is one unbroken stretch; why dependency suits freer order | counting crossings in code; reordering alone does not create crossings | a projective-only transition system and its remedies; per-arc vs per-sentence ceiling |
| 8 | `algorithms` | Parsing algorithms: CKY and shift-reduce | stack and buffer; bottom-up table filling | split points of a span; filling a tiny CKY table; the next action in a stack/buffer trace; 2n transitions | a CKY recogniser in code; a shift-reduce run in code; where n cubed comes from; linear and greedy vs cubic and exhaustive; binary rules for CKY; what a transition parser looks at | error propagation, dynamic oracles and beam search; attaching a dependent too early in arc-standard |
| 9 | `evaluation` | Evaluating parsers | what UAS means; UAS from two head lists | UAS and LAS from (head, label) pairs; LAS as a percentage by hand | bracket precision vs recall; choosing by LAS when labels matter | a test set from another domain; averaging over words vs over sentences |
| 10 | `uses-transformers` | Uses of parsing and syntax in transformers | information extraction reads subjects off a parse | a (subject, verb, object) lookup; question answering over a relative clause; agreement is learned from plain text | an agreement checker: nearest noun vs parsed subject; what a probe is; attention heads that align with relations | decodable is not the same as used; one attention pattern is not proof of a tree |

## Must-know facts
- Syntax is how words combine into phrases and sentences; parsing recovers that structure for one sentence.
- A bag of words is the same for every reordering of a sentence, so it cannot say who did what to whom.
- A constituent (phrase) is a group of words acting as one unit; it is named after its head word (noun phrase, verb phrase). Phrases nest; they never partly overlap.
- Bracket notation writes one labelled bracket per phrase: `(S (NP the dog) (VP barked))`.
- A context-free grammar is a set of rules `A -> B C`. Non-terminals are categories that get rewritten; terminals are the words. A rule applies wherever its left symbol appears, whatever surrounds it.
- A rule that mentions its own left symbol on the right (NP -> NP PP) is recursive and gives unboundedly many sentences from finitely many rules.
- Structural ambiguity: one string of words, more than one tree. The classic cases are prepositional-phrase attachment and coordination scope.
- The number of binary bracketings of n words is a Catalan number (1, 2, 5, 14, 42, ...): choices multiply, they do not add.
- Dependency grammar links words directly: every word has exactly one head except the root (by convention the main verb or predicate), and there are no cycles. A tree over n words has n - 1 arcs between words.
- Arc labels name the relation, such as subject (`nsubj`) and object (`obj`). A grammatical subject is not always the actor (passives).
- Annotation schemes differ, for example on whether a helper verb or the content word is the head. Scores and data are comparable only within one scheme.
- A constituency tree becomes a dependency tree by choosing a head child in each phrase. The reverse needs conventions for phrase labels and nesting.
- A tree is projective when no arcs cross (counting the arc from an artificial ROOT placed before the sentence), equivalently when every word and its descendants form one unbroken stretch. Free word order does not by itself cause crossings; a word separated from its head by outside material does.
- Hindi and most other major Indian languages are verb-final (subject, object, verb) and mark roles with small words such as `ne` and `ko`, so the order can vary; dependency arcs stay the same when the order changes.
- CKY fills a table of spans bottom-up, trying every split point; it needs binary rules and its work grows like n cubed.
- A transition-based parser uses a stack and a buffer, with shift and arc actions; arc-standard with an artificial ROOT takes exactly 2n steps, is greedy, and one early error changes every later state.
- The basic arc-standard system builds only projective trees; a swap action or pseudo-projective conversion extends it.
- UAS = share of words with the right head. LAS = share with the right head and label, so LAS <= UAS.
- Bracket precision = matched phrases / predicted phrases; recall = matched phrases / reference phrases.
- Probing studies and attention analyses have found that much syntactic information can be decoded from transformer language models trained on plain text. That is a finding about what is recoverable, not proof that the model builds or uses a tree.

## Common traps (each one must have at least one question)
- "Same words, same meaning" -> order and grouping decide who did what.
- "The first noun is the doer" -> a passive sentence puts the receiver first.
- "Neighbouring word pairs capture structure" -> the related words can be any distance apart.
- "A phrase needs several words" -> a single name can be a whole noun phrase.
- Brackets that partly overlap -> not a tree.
- Scoring binarised output against a flat treebank -> helper nodes count as wrong brackets.
- Reading `S -> NP VP` backwards or as "followed by" -> the left side is rewritten as the right side.
- A grammar that produces only sensible sentences -> a grammar checks form, not sense, and overgenerates without agreement features.
- Left-recursive rule in a top-down parser -> an endless loop before any word is read.
- "One more prepositional phrase, one more parse" -> the counts go 2, 5, 14.
- "The right tags settle attachment" -> 'with a fork' and 'with olives' have the same tags.
- Committing early on a garden-path sentence -> no verb left.
- A probabilistic grammar without word information -> the same attachment for every sentence of that shape.
- "The root is the first word" -> it is the main predicate, wherever it stands.
- A head list with a cycle or two roots -> not a tree; validate before use.
- Mixing treebanks with different head conventions -> correct parses are scored as errors.
- Treating every `nsubj` as the actor -> wrong for passive subjects.
- "Phrase labels name the subject and object" -> NP only names the kind of phrase.
- "Dependencies convert to one constituency tree" -> nesting and labels are not recorded.
- "Free word order means crossing arcs" -> reordering dependents of one head keeps the tree projective.
- "Arcs that share an end point cross" -> they do not.
- Expecting a larger beam or more data to produce crossing arcs from a projective-only system -> the action set cannot express them.
- A 2% arc-level limit read as a 2% sentence-level limit -> far more sentences are affected.
- "CKY starts from S" -> it starts from the words.
- Using RIGHT-ARC as soon as it is legal -> the dependent loses its own later dependents.
- "A transition parser looks at the whole sentence structure before acting" -> it sees the stack, the buffer and its history.
- Training only on gold action sequences -> the parser has never seen the states that follow its own errors.
- "UAS is per sentence" / "UAS includes labels" -> per word, heads only.
- Precision and recall swapped -> precision divides by what was predicted.
- A high score on news text taken as the score on user text -> measure on the real domain.
- Averaging per sentence vs per word -> different numbers for the same output.
- "Checking the word before the verb is enough for agreement" -> the subject can be far away.
- "A probe score of 85% means the model uses a tree" -> decodable is not used.
- "One attention head matches a relation, so the model parses" -> suggestive, not proof.
- "Language models need trees in training to learn agreement" -> studies of text-only models found otherwise.

## Interview angle
- **"Constituency or dependency: what is the difference and when would you use each?"** Constituency groups words into nested, labelled phrases; dependency links each word to its head with a labelled arc. Use dependency when you need relations (subject, object, modifier) or work with freer word order; use constituency when you need phrase boundaries. A constituency tree converts to dependencies with head rules; the reverse needs conventions.
- **"Why is parsing hard?"** Ambiguity. Attachment and coordination choices multiply, so the number of trees grows like the Catalan numbers, and choosing the right one needs knowledge about the words, not just their categories.
- **"Explain CKY and a transition-based parser."** CKY fills a table over all spans bottom-up, trying each split point: exact under its model, cubic time, binary rules. A transition parser shifts words onto a stack and adds arcs between the top items: about 2n actions, linear time, but greedy, so errors propagate; beam search and dynamic oracles reduce that. The basic arc-standard system is projective-only.
- **"How do you evaluate a parser?"** UAS (right head) and LAS (right head and label) per word for dependencies; bracket precision, recall and F1 for constituency. Check the annotation scheme, the domain of the test set and how the average was taken.
- **"Do large language models make parsing obsolete?"** Many applications no longer run a parser first, because end-to-end models handle much structure implicitly. Probing and attention studies have found syntactic information inside such models, but that shows it is decodable, not how it is used. Explicit parses remain useful for extraction with clear rules, grammar tools, linguistic analysis and low-resource settings.

## Source material
To be added.
