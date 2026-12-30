# Meaning: Senses, Roles & Inference: coverage spec

**Ladder:** Text -> LLMs › Language Tasks   ·   **Prerequisites:** nlp-tokens (what a token is), nlp-embeddings (word vectors, cosine similarity, static vs contextual, in outline), Python basics (dicts, sets, loops)
**Why it matters for AI/ML:** Search, translation, question answering and fact-checking all depend on what a sentence means, not on which words it contains. The ideas here (senses, roles, entailment, coreference, discourse) are the vocabulary for saying what a language system got wrong, and each one comes with a cheap baseline and a known shortcut that every evaluation has to rule out.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `word-senses` | Word senses and polysemy | what a sense is ("bank"); polysemy as related senses | homonymy vs polysemy; one static vector blends the senses; part of speech narrows senses; ambiguity multiplies across words | a 90/10 blend is nearly blind to the rare sense; low human agreement makes fine-sense labels uncertain | how finely to split senses for a task (translation) |
| 2 | `lexical-relations` | Lexical relations and sense inventories | hypernym and hyponym by the is-a test; counting hyponyms in a tree; the substitution test for synonyms | part-whole is not is-a; lowest shared ancestor and path length; synsets are meanings, not spellings | edges are not equal in size; collecting all hyponyms for query expansion | expanding a query without choosing the sense first |
| 3 | `wsd` | Word sense disambiguation | the task as a choice among listed senses; counting overlap by hand; the most-frequent-sense baseline ignores context | baseline accuracy from counts; a Lesk-style overlap in code; why the baseline is strong | filler words flip the overlap winner; the commonest sense depends on the domain | scoring on the non-commonest senses; ties broken by dictionary order |
| 4 | `semantic-roles` | Semantic roles: who did what to whom | agent, patient, instrument in an active sentence; picking the instrument | the agent of a passive; an instrument as subject; scoring "subject = agent"; buy and sell describe one event | slot filling from roles instead of word order; the same role as object and as subject | the hidden agent of an infinitive depends on the verb (visited vs persuaded someone to apologise) |
| 5 | `compositionality` | Compositionality and where it breaks | same words, different order, different meaning; idioms; unordered comparison in code | bag-of-words similarity of a sentence and its negation; scope of "not every"; two readings of "every ... a ..." | a one-word scope for "not" in code; summed word vectors lose order | testing composition with unseen combinations of seen parts |
| 6 | `entailment` | Textual entailment and contradiction | an entailed hypothesis; a neutral one; picking the contradiction | entailment runs one way; a rule from a hypernym tree; the constant-answer floor; premise and hypothesis when checking an answer against a source | hypothesis-only scores and annotation artefacts; a hypothesis-only rule in code; a high score is not proof of reasoning | a test set that breaks the word-overlap shortcut; which way inference runs under "no" and "some" |
| 7 | `coreference` | Coreference and anaphora | the antecedent of a pronoun; mentions and clusters | clusters from a mention-to-entity table; number agreement; the trophy and the suitcase | why that sentence needs world knowledge; the nearest-mention rule scored; a pronoun before its name | one wrong link merges two clusters; job-gender shortcuts and pronoun-swap tests |
| 8 | `discourse` | Discourse and coherence | "so" marks cause and result; "but" marks contrast; sentence order changes the story | coherent vs merely grammatical; reading connectives in code; relations with no connective | "because" vs "so" put the cause in different places; copied sentences with dangling "however" and "he" | chunks that depend on earlier text in retrieval |
| 9 | `similarity-relatedness` | Similarity vs relatedness | related but not similar; which one a replacement needs | what a high cosine of context-trained vectors means; cosine of a similar and a related pair | opposites as nearest neighbours in a writing tool; agreement with human similarity ratings; a high cosine is not replaceability | one embedding for "bought together" and for duplicate detection |
| 10 | `contextual-meaning` | What contextual models changed | one vector per occurrence; same-sense occurrences group together | nearest labelled occurrence picks the sense; no sense list is stored | rare senses stay weak; a negation barely moves a sentence vector; numbers as tokens | clusters that follow position, not sense; minimal pairs to test negation |

## Must-know facts
- A sense is one distinct meaning of a word; the same spelling can carry several.
- Polysemy: related senses of one word. Homonymy: unrelated meanings that share a spelling.
- One static vector per word is a frequency-weighted blend of its senses, dominated by the commonest.
- Hypernym = more general, hyponym = more specific; the test is "every X is a Y". Part-whole is a different relation.
- A synset is a set of words sharing one meaning; a word with several senses is in several synsets; relations link synsets.
- Path-based similarity counts edges in the hypernym tree; edges near the root cover bigger jumps than edges near the leaves.
- WSD is classification: a word in context in, one listed sense out.
- The most-frequent-sense baseline ignores context and is strong because sense use is very uneven; the commonest sense depends on the domain.
- The Lesk idea: pick the sense whose definition shares the most words with the context, after removing filler words.
- Roles (agent, patient, instrument, location) describe parts in an event; subject and object describe positions in a sentence. Active and passive share roles.
- Compositionality: meaning comes from the parts and how they are combined. Bag-of-words and summed vectors drop the combining.
- A negation has a scope; "not every X" means "at least one X does not".
- "Every student read a book" has two readings, depending on whether "a book" is chosen once or per student.
- Idioms carry a meaning the parts do not predict.
- Entailment: a reader of the premise would normally conclude the hypothesis is true. Contradiction: false. Neutral: it may or may not be true.
- Entailment runs one way, from specific to general in simple cases; words like "no" reverse the direction.
- A hypothesis-only model scoring above chance shows annotation artefacts; report that baseline.
- Mentions are expressions; entities are things; a cluster is the set of mentions of one entity.
- Agreement and nearness are cues for pronouns, not rules; some cases need world knowledge.
- Coreference is carried along chains, so one wrong link merges whole clusters.
- Connectives mark relations (cause, contrast, sequence); many relations are left implicit; sentence order carries meaning.
- Similar = same kind of thing, replaceable. Related = go together. Context-trained embeddings mix the two, and place opposites close.
- A contextual model computes one vector per occurrence; senses appear as regions, not as a stored list.
- Negation, numbers and rare senses tend to remain weak spots; test them with minimal pairs.

## Common traps (each one must have at least one question)
- "Same spelling, same meaning" -> a word can have several senses, and only context picks one.
- Giving every word one vector -> the rare sense is almost invisible in the blend.
- Chasing the last points on fine-grained senses where people disagree -> the labels themselves are not that consistent.
- Putting a part under its whole in an is-a tree -> a wheel is not a kind of car.
- Counting edges as if they were equal -> one edge near the root is a much bigger jump.
- Expanding a query with the synonyms of every sense -> off-topic results; choose the sense first.
- Reporting WSD accuracy without the most-frequent-sense baseline -> most of the score may be the baseline.
- Taking "most frequent" from general text into a specialised domain -> the commonest sense changes.
- Counting filler words in an overlap -> long definitions win by accident.
- Leaving ties to dictionary order -> the winner depends on how the senses were listed.
- "The subject is the agent" -> wrong for passives and for instrument or patient subjects.
- "The first company named is the buyer" -> wrong for passives; fill slots from roles.
- "The nearest noun is the hidden doer" -> depends on the verb ("visited Gita to apologise" vs "persuaded Gita to apologise").
- Treating "not" as one more word -> a sentence and its negation look almost identical to a bag of words.
- Reading "not every" as "none" -> it only says at least one did not.
- Adding word vectors to represent a sentence -> order is lost.
- Testing composition on a random split -> memorised combinations pass.
- "Not mentioned" taken for "contradicted" -> that is neutral.
- Swapping premise and hypothesis -> the label can change.
- Trusting a high entailment score -> hypothesis wording or word overlap may be doing the work.
- "A pronoun refers to the nearest earlier mention" -> agreement, meaning, or a later name can decide otherwise.
- Linking mentions pair by pair without care -> one false link merges two entities.
- Resolving pronouns by job stereotypes -> check with sentences that differ only in the pronoun.
- Finding causes only by keywords -> implicit relations are missed, and "because" and "so" order cause and effect differently.
- Lifting sentences or chunks out of a text -> "however", "this" and "he" lose their anchors.
- "High cosine means synonym" -> it can mean related, or opposite.
- One embedding for recommending and for deduplicating -> the two need different notions of closeness.
- "Contextual models store senses" -> they compute vectors; sense labels need labelled examples or definitions.
- Clustering occurrence vectors and expecting senses -> the clusters follow the largest variation, which may be position.
- "Close vectors agree" -> a negation or a different number changes the claim and barely moves the vector.

## Interview angle
- **"Why is one vector per word not enough, and what did contextual models change?"** A word like "bank" has several senses, and a static vector is a blend dominated by the commonest. A contextual model computes a vector per occurrence from the sentence, so occurrences of the same sense group together. It still stores no sense labels, and rare senses, negation and numbers tend to remain weak.
- **"How would you baseline a word sense disambiguation system?"** With the most frequent sense per word, counted on in-domain labelled text. It ignores context and is still strong because sense use is skewed. Then report accuracy on the occurrences whose correct sense is not the commonest, where the baseline scores zero.
- **"What is the difference between a subject and an agent?"** Subject is a position in the sentence; agent is a part in the event. "The cake was baked by Asha" has subject "the cake" and agent "Asha". Extraction and question answering need the roles, which stay fixed across active, passive and different verbs for the same event.
- **"Your NLI model scores 90%. Does it understand entailment?"** Not necessarily. Check a hypothesis-only baseline (above chance means the labels leak through the wording) and test on pairs where a shortcut such as word overlap gives the wrong answer half the time.
- **"Your semantic search returned a sentence that says the opposite. Why?"** Embedding similarity mostly tracks shared topic and wording. A negation, an antonym or a different number changes the claim without moving the vector much. Retrieve by similarity, then verify with a model that reads both texts together.
- **"Why is coreference hard?"** Agreement and distance only filter candidates. Cases like "the trophy does not fit in the suitcase because it is too big" need knowledge of the world, links chain together so one error merges entities, and learned stereotypes can override sentence structure.

## Source material
To be added.
