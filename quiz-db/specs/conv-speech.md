# Voice: Speech In & Out: coverage spec

**Ladder:** Specialist Topics › Conversational AI   ·   **Prerequisites:** Python basics, NumPy arrays, what a language model does, averages and rates
**Why it matters for AI/ML:** A voice assistant is a chain: sound to features, features to words, words to a reply, reply to sound. Each link adds errors and delay, and people forgive neither on a call. This subject teaches the arithmetic of sound and of word errors, the turn-taking problems that text chat never has, how to write for the ear, and why a voice is not a password.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `sound-features` | From sound to features | sampling rate; half the rate is the limit; why short frames | counting overlapping frames; why frames overlap; the mel idea | aliasing in code; window length against frequency detail | detail that resampling cannot bring back |
| 2 | `recognition` | How speech becomes text | acoustic evidence; collapsing one row by hand; more frames than letters | collapsing in code; fewest frames for a word | best row against best text; language weight; text written over silence | independent labels in a merge-and-delete-blanks model; collapsing chunk by chunk |
| 3 | `wer` | Word error rate | the formula; a rate by hand | a rate above 100%; counting from an alignment; words are not sentences; normalising first | aligning before counting; pooling against averaging; same rate, different harm | two scripts for one word; a rate that falls while every group gets worse |
| 4 | `asr-errors` | What recognisers get wrong, and biasing | why names are hard; code-mixing; what biasing does | biasing in code; a list for one turn; accents behind an average; one language for a mixed sentence | too much bias; matching names by sound; noise removal that hurts | self-training that leaves an accent behind |
| 5 | `turn-taking` | Endpointing and barge-in | the two terms | endpoint from speech flags; one limit for all questions; counting cut-off callers | the bot hears itself; using words as well as silence | what was really heard before the interruption; brief listening sounds |
| 6 | `wake-words` | Wake words | the detector's job; false accept; a false reject rate | moving the threshold; why it runs on the device; what a false wake can send | false alarms per hour; windows checked per day; two stages; threshold under a limit | an advert that says the phrase |
| 7 | `synthesis` | Speech synthesis | normalisation; pitch carries meaning; order of the stages | commas in numbers; one abbreviation, two readings | fixing one mispronounced word; testing understanding; words sent one at a time | cutting a stream into sentences |
| 8 | `latency` | The latency budget of a voice turn | adding a budget | which stage to cut; the wait that is not computing; first sound with and without streaming; real-time factor | gaps in playback; starting early | partial text; the slow few turns |
| 9 | `ear-design` | Designing for the ear | one question; no looking back; reading digits in groups | goal before command; chat text read aloud | fifteen and fifty; errors over ten digits | a short prompt that costs more; a notice that every caller should hear |
| 10 | `voice-security` | Voice privacy, cloning and approval | what a clone is; sounding right is no proof; calling back | why not a voice alone; what a recording reveals; masking spoken digits | few impostors among many callers; replay and random phrases; approval outside the call; consent for a synthetic voice | a detector that meets new fakes; a code read out to a caller |

## Must-know facts
- The sampling rate is the number of measurements per second. It can hold frequencies only below half of itself; a higher tone that is not filtered out first shows up as a false lower one.
- Frames: 1 + (samples - window) // hop when only full windows are kept. Typical speech frames are about 25 ms long and start every 10 ms.
- A longer window separates close frequencies better and places events in time less exactly.
- The mel scale gives low pitches narrow bands and high pitches wide ones, roughly as hearing does.
- Resampling to a higher rate keeps pitch and speed right but adds no lost detail.
- Collapse rule: merge equal neighbours, then delete blanks. A double letter needs a blank between its two parts.
- The probability of a text is the sum over all frame rows that collapse to it, so the best single row may give another text.
- An encoder-decoder writes each piece from the sound and from what it has already written: good spelling, but it can write fluent text over silence.
- WER = (substitutions + deletions + insertions) / words in the reference. Insertions can take it above 100%.
- Pool errors and words over the test set; averaging per-sentence rates lets short sentences dominate.
- The same WER can hide harmless and harmful errors: also measure the words that change the action.
- Biasing raises the score of expected words. Too much makes them appear when nobody said them.
- A short silence limit cuts people off; a long one feels slow. The limit should depend on the question and on the words so far.
- After barge-in, the dialogue history should hold only what was played.
- Lowering a wake threshold trades false rejects for false accepts. False accepts are quoted per hour.
- Synthesis: normalise the text, find the pronunciation, plan rhythm and pitch, make the waveform.
- What the user feels is the time from their last word to the first sound of the reply.
- A voice can be recorded or copied and cannot be replaced like a PIN: never let it approve a payment on its own.

## Common traps (each one must have at least one question)
- Counting frames as samples / hop -> the last windows would run past the end.
- "Convert 8 kHz calls to 16 kHz and the model will hear as well as before" -> the upper band was never recorded.
- Deleting blanks before merging repeats -> double letters vanish.
- Collapsing each chunk alone -> a letter held across the border is written twice.
- Dividing by the words in the output, or thinking WER stops at 100%.
- Comparing word by word at the same position -> one missing word makes all later ones wrong.
- Reading 10% WER as 10% of sentences.
- Scoring "OK," against "ok" as an error.
- Boosting the contact list as hard as possible.
- One silence limit for "yes or no?" and for a card number.
- The microphone picks up the bot's own voice and stops it.
- Quoting wake-word quality as a percentage of all audio.
- Reading 1,50,000 as three numbers; ending a sentence at "Dr.".
- Making the reply faster when the wait for silence is the largest part.
- Acting on partial text.
- Reading a chat answer aloud.
- Masking digits while spoken numbers stay as words.
- A code read aloud in the call it is meant to protect.

## Interview angle
- **"Your recogniser has 6% WER. Is it good enough?"** For what? Look at the errors on names, amounts and negations, at each accent and noise level, and at finished tasks. Two systems at 6% can differ from harmless to unusable.
- **"The bot feels slow. Where do you look?"** Measure from the last word to the first sound, per stage, with the slow tail. The silence wait is often the largest part. Then stream: partial recognition, first sentence to synthesis, first audio chunk to the line.
- **"Callers say it interrupts them."** The silence limit is too short for the question. Raise it for long answers, use the words so far (an unfinished number means wait), and check for echo.
- **"How does a frame-level model output 'hello'?"** One label per frame with a blank; merge repeats, drop blanks; a blank must stand between the two l's; training sums over all rows that give the text.
- **"Can customers approve transfers by voice?"** They can ask by voice. Approval needs something a recording or a clone cannot give, such as a confirmation in the signed-in app that shows payee and amount.

## Source material
To be added.
