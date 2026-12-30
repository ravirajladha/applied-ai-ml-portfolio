# Image, Audio & Video Search: coverage spec

**Ladder:** Specialisations › Search & Information Retrieval   ·   **Prerequisites:** ir-indexing (inverted index), nlp-embeddings (vectors, cosine similarity), dl-transfer (features from a pretrained network), NumPy basics
**Why it matters for AI/ML:** Most stored data is pictures, sound and video, and none of it holds words to match. Product search by photo, song recognition, meeting search and photo libraries all rest on the same few ideas: turn the item into features, place it near similar items, and combine several imperfect signals. Knowing what each kind of feature keeps and what it throws away is what lets an engineer explain a strange result instead of guessing.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `no-words` | Searching things that have no words | query by example; an untagged photo cannot be found by word matching; a tag lookup | the semantic gap; pixel distance against meaning; text around an image can mislead; the cost of tagging by hand | two vocabularies for one thing in hand-written tags | what a one-sentence automatic caption leaves out of the index |
| 2 | `low-level` | Colour, texture and local features | what a colour histogram counts; one by hand; equal histograms do not mean equal pictures | number of bins; histogram intersection; texture as change between neighbours; what a keypoint is | layout lost, and one histogram per band; hard bin edges | matched keypoints that fit one movement only if a change of size is allowed |
| 3 | `visual-words` | Bag of visual words | what a visual word is; counting them; position is dropped | assigning patches to the nearest centre; reusing the inverted index; rare visual words count more | vocabulary too small; two near-equal patches across a border; posting-list length | one repeated patch that dominates the score |
| 4 | `image-embeddings` | Learned image embeddings and similarity | what an image embedding is; the nearest vector; same object, different pixels | counting region vectors; what the training taught the network to ignore cannot be searched for | an embedding keeps what its training needed; a small object in a big photo; averaging hides one region | choosing training pairs that match how users search |
| 5 | `shared-space` | Shared text-image spaces | text and images in one space; finding photos without captions; ranking photos for a sentence | zero-shot labelling; wording of a label; number of encoder passes; captions and images scored on different ranges | how to test whether a model sees who does what to whom | negation; merging lists from two kinds of item |
| 6 | `contrastive` | Contrastive training of a text-image space | what the training data is; counting wrong pairs in a batch | reading the similarity matrix by column for a text query; a useless caption; two separately trained encoders do not share a space | row and column probabilities; hard batches; misaligned pairs | accuracy in a batch against accuracy in a large collection; learning a shortcut |
| 7 | `audio` | Audio search: spectrograms, fingerprints, transcripts | what a spectrogram shows; reading a tiny one; exact recording or similar sound | the strongest frequency; number of windows; a cover version; a misheard name | time offsets that agree; overall word error rate against errors on the words people search for | surviving a change of speed |
| 8 | `video` | Video search: shots, keyframes and moments | what a shot is; frames per minute; why keyframes are enough for many queries | finding cuts; frames saved by sampling; queries a still cannot answer | fades; merging hits into moments; encoding time | footage without cuts; the cheapest useful signals for a library |
| 9 | `fusion` | Combining several signals | late fusion; a weighted score; which signal holds the answer | a missing signal is not a score of 0; averaging what is present | fusing per moment and per video give different winners; when early fusion is needed | training for missing signals; signals that are not independent |
| 10 | `eval-risks` | Evaluation and failure modes | counting distinct results when copies fill the page; faces and voices are personal | visible text in a photo; a simple hash for copies; biased captions | average hiding a group; pairs-only test sets; false matches in a large gallery; face vectors are personal data | a match against a million faces as evidence; text planted in product pictures |

## Must-know facts
- An image, sound or video file holds measurements, not words. A word index needs text from somewhere: captions, tags, nearby text, a transcript or a generated description.
- Query by example: the query is itself an image or a sound, and the answer is a list of similar items.
- Semantic gap: the distance between what is computed from pixels and what a person sees in the picture.
- A colour histogram counts pixels per colour range. It ignores where the colours are and what the objects are.
- Histogram intersection = sum of the smaller share in each bin; 1 means identical histograms.
- A keypoint is a distinctive spot that can be found again in another photo; its descriptor describes the patch around it.
- A visual word is a cluster centre of patch descriptors. Counting visual words turns an image into a "document" that an inverted index can hold.
- Vocabulary too small: unlike patches share a word. Too large: like patches are split between words.
- An image embedding keeps what its training objective needed. "Similar" means similar in the sense of that training.
- One vector per photo loses small objects; region vectors keep them at a cost in storage.
- In a shared space, an image encoder and a text encoder give vectors of the same length that can be compared directly.
- Zero-shot labelling: encode each label as text and take the label nearest to the image. Something is always nearest.
- Contrastive training: in a batch of n pairs, n similarities are pushed up and n x n - n are pushed down, by row and by column.
- Spectrogram: strength of each frequency over time. Fingerprint: exact recording. Embedding: similar sound. Transcript: spoken words.
- A recognition error on a name matters more to search than one on "the".
- Shot: frames between two cuts. Keyframe: a frame that stands for a shot. A moment is a time span, so times must be indexed.
- Frames = seconds x frames per second; sampling is what makes video indexing affordable.
- Late fusion combines scores; early fusion combines features before one model decides.
- A missing signal is unknown, not zero. Scores on different scales must be rescaled before they are added.
- Expected false matches = gallery size x false-match rate per comparison.

## Common traps (each one must have at least one question)
- "The search engine can see the photo" -> word matching sees only text.
- Comparing photos pixel by pixel -> a small shift looks like a large difference.
- Trusting text near an image -> the page may be about something else.
- "Same histogram, same picture" -> layout and objects are ignored.
- Hard bins and hard visual words -> two almost equal values can land on different sides of a border.
- Letting one repeated patch dominate -> damp the counts.
- "The best match in the gallery is the right one" -> something is always nearest.
- Same vector length, so same space -> only training on matching pairs lines two encoders up.
- One vector for a photo with a small object -> the object is averaged away.
- Training pairs that do not look like user queries -> the model learns the wrong kind of similarity.
- Using one threshold for text-image and text-text scores -> the ranges differ.
- Typing "no people" and expecting it to filter -> a query vector is not a check; test it, or use a detector.
- Reading accuracy inside a batch as accuracy in a collection -> the choice is far easier.
- Shuffled or sorted captions -> the diagonal no longer holds the true pairs.
- Expecting a fingerprint to find a cover version -> it matches one recording.
- Choosing a recogniser by overall word error rate -> it depends on which words are wrong.
- Comparing only neighbouring frames -> a slow fade is missed.
- One keyframe per shot on a fixed camera -> a whole day is one shot.
- Treating a missing caption as a score of 0 -> the item is punished for having no text.
- Adding the best picture score and the best speech score of a whole video -> they may come from different minutes.
- Counting copies as separate good results -> the user has fewer choices.
- Reporting only the average -> a failing group is hidden.
- "An embedding of a face is just numbers" -> it can still identify a person.
- Trusting the best match in a huge gallery -> some stranger will look alike.

## Interview angle
- **"How would you build search by photo for a shop?"** Encode every catalogue photo (and crops of it) with one image model, store the vectors in a nearest-neighbour index, encode the customer's photo the same way, and return the nearest items after removing copies. Train on pairs of customer photo and catalogue photo of the same product, because that is the query users make. Measure on real customer photos.
- **"How can a sentence find an image that has no caption?"** Two encoders are trained on image-text pairs so that a matching pair gets close vectors and mismatched pairs in the batch are pushed apart. At search time only the sentence is encoded and compared with the stored image vectors. The same trick labels images without a trained classifier.
- **"Fingerprint or embedding for audio?"** A fingerprint is built from details of one recording and finds that recording through noise; it fails on a cover version. An embedding places similar sounds together and cannot prove that two clips are the same recording.
- **"How do you index 100,000 hours of video?"** Not every frame. Split into shots or sample at a fixed step, encode the chosen frames with their times, add timestamped transcripts, and merge neighbouring hits into moments. Work out frames, encoder hours and storage before choosing the step.
- **"What goes wrong in production?"** Copies fill the first page, captions carry social bias, words visible in a picture mislead the model, an average hides a failing group, and faces and voices identify people who did not agree to be searchable.

## Source material
To be added.
