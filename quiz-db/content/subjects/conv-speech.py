from helpers import mcq, tf, out, fill, lesson

SUBJECT = "conv-speech"

TOPICS = [
    ("sound-features", "From sound to features"),
    ("recognition", "How speech becomes text"),
    ("wer", "Word error rate"),
    ("asr-errors", "What recognisers get wrong, and biasing"),
    ("turn-taking", "Endpointing and barge-in"),
    ("wake-words", "Wake words"),
    ("synthesis", "Speech synthesis"),
    ("latency", "The latency budget of a voice turn"),
    ("ear-design", "Designing for the ear"),
    ("voice-security", "Voice privacy, cloning and approval"),
]

LESSONS = {
    "sound-features": lesson(
        "A microphone gives a computer nothing but a long row of numbers. Before a model can find words in it, "
        "the row is cut into short pieces and each piece is turned into a few useful measurements.",
        ["The sampling rate is how many times per second the sound is measured. At 48 kHz, one second "
         "of sound is a row of 48,000 numbers.",
         "A recording can only hold frequencies (cycles per second, Hz) below half its sampling rate.",
         "Sound is cut into frames of about 25 ms, in which speech is nearly steady. A new frame starts every "
         "hop, often 10 ms, so frames overlap and nothing is lost at their faded edges.",
         "A spectrogram holds, for each frame, how strong each frequency is. A longer frame separates close "
         "frequencies better but blurs when things happened.",
         "The mel scale groups frequencies as the ear does: narrow groups for low pitches, wide ones for high."],
        example="""
samples, window, hop = 1000, 300, 100
starts = [s for s in range(0, samples, hop)
          if s + window <= samples]
print(starts)
# [0, 100, 200, 300, 400, 500, 600, 700]
print(1 + (samples - window) // hop)     # 8
""",
        trap="Dividing the samples by the hop to count frames. That gives 10 here, but the last two windows would "
             "run past the end of the recording."),
    "recognition": lesson(
        "A recogniser must turn hundreds of tiny frames into a few words. It weighs what the sound suggests "
        "against what people are likely to say.",
        ["Acoustic evidence says how well the sound fits each letter or sound unit. Language knowledge says which "
         "words are likely together.",
         "A frame-level model gives one label to every frame, so a long vowel is labelled many times.",
         "To read its output, first merge equal labels that stand side by side, then delete the blank, a special "
         "label for 'nothing new here'.",
         "A real double letter survives only if a blank stands between its two parts.",
         "An encoder-decoder model works differently: it reads the sound, then writes the text piece by piece, "
         "each piece depending on those before it."],
        example="""
frames         b b - o o - o o k k -
merge repeats  b - o - o k -
delete blanks  b o o k

frames         b b - o o o o o k k -
merge repeats  b - o k -
delete blanks  b o k          (one o is lost)
""",
        lang="text",
        trap="Deleting the blanks first and merging afterwards. The two o's of 'book' would then touch and melt "
             "into one."),
    "wer": lesson(
        "To compare recognisers you need a number. Word error rate (WER) counts the word changes that separate "
        "the output from what was really said.",
        ["The reference is the correct text, written by a person. The output is lined up with it so that as few "
         "changes as possible are needed.",
         "A substitution is a wrong word, a deletion is a missing word, an insertion is an extra word.",
         "WER = (substitutions + deletions + insertions) / number of words in the reference.",
         "Extra words are not limited by the reference, so WER can be higher than 100%.",
         "Make case, punctuation and number style the same on both sides first, or harmless differences count as "
         "errors."],
        example="""
reference   book  two  tickets  to    pune   today
output      book  to   tickets  ---   pune   today
                  S             D

S = 1, D = 1, I = 0, reference words = 6
WER = 2 / 6 = 33%
""",
        lang="text",
        trap="Treating every word error as equal harm. Here the lost 'to' is harmless, while 'two' heard as 'to' "
             "loses the number of tickets."),
    "asr-errors": lesson(
        "Recognisers do well on common words in a quiet room. Real users have names, accents, traffic behind "
        "them and two languages in one sentence. Knowing the weak spots tells you what to fix.",
        ["Rare words such as names, places and product codes tend to fail most, because the model has seldom or never "
         "met them.",
         "Accents and background noise that were scarce in the training data raise the error rate, so check each "
         "group of users, not only the average.",
         "Code-mixing means using two languages in one sentence. A model that expects only one of them garbles "
         "the other's words.",
         "Biasing gives a bonus to words you expect, such as the user's contacts, so they win close decisions.",
         "Keep the expected list short and tied to the current question: a big bonus makes listed words appear "
         "when nobody said them."],
        example="""
heard = {"meet arun": -3.0, "meet a run": -2.6}
bonus = {"arun": 1.0}          # a name in the calendar
def score(text):
    extra = sum(bonus.get(w, 0) for w in text.split())
    return heard[text] + extra
print(max(heard, key=heard.get))    # meet a run
print(max(heard, key=score))        # meet arun
""",
        trap="Reporting one average error rate. It can look fine while users with one accent are misheard several "
             "times as often as the rest."),
    "turn-taking": lesson(
        "In a chat box the user presses Enter. On a call nobody does: the assistant must guess when the user has "
        "finished, and give way when the user cuts in.",
        ["Endpointing is judging when the user's turn is over. The simplest rule is a fixed length of "
         "silence.",
         "A short limit cuts off people who pause to think. A long limit makes every reply late.",
         "The best limit depends on the question: a yes needs little patience, a long number needs more.",
         "Barge-in means the user speaks while the assistant is speaking. The assistant should stop and listen.",
         "The microphone also hears the assistant's own voice, so that sound must be removed (echo cancellation) "
         "before barge-in is judged."],
        example="""
limit = 600                 # ms of silence that end a turn
pauses = [150, 450, 700]    # silences after three phrases
for i, p in enumerate(pauses, start=1):
    print(i, "end turn" if p >= limit else "keep listening")
# 1 keep listening
# 2 keep listening
# 3 end turn
""",
        trap="Lowering the silence limit to make the assistant feel quick. It then answers half a sentence, and "
             "the repeated turn costs more time than it saved."),
    "wake-words": lesson(
        "A smart speaker cannot send all it hears to a server. A tiny model waits for one phrase and wakes the "
        "rest. Its two kinds of mistake pull against each other.",
        ["The wake-word detector gives each moment of sound a score and wakes the device when the score reaches a "
         "threshold.",
         "A false accept is waking when nobody said the phrase. A false reject is staying asleep when somebody "
         "did.",
         "Raising the threshold gives fewer false accepts and more false rejects; lowering it does the opposite.",
         "It runs on the device itself, so ordinary talk need not be sent anywhere before the phrase is heard.",
         "Longer, unusual phrases are easier to tell apart from everyday speech than short, common ones."],
        example="""
said = [0.92, 0.81, 0.66]       # scores, phrase was said
not_said = [0.71, 0.35, 0.10]   # scores, other sounds
for threshold in (0.6, 0.8):
    missed = sum(s < threshold for s in said)
    false_wakes = sum(s >= threshold for s in not_said)
    print(threshold, missed, false_wakes)
# 0.6 0 1
# 0.8 1 0
""",
        trap="Calling a detector '99.9% right' without saying how much sound it heard. Checked many times a second, "
             "all day, a tiny error rate still means many false wakes."),
    "synthesis": lesson(
        "Speech synthesis turns the written reply into sound. The hard part is often not the sound but deciding "
        "what the text says: is 'St.' a saint or a street?",
        ["Text normalisation comes first: numbers, dates, money and abbreviations are written out as spoken "
         "words.",
         "Then each word gets its pronunciation, from a dictionary or a model. Some spellings have two, and only "
         "the sentence decides.",
         "Prosody is the rhythm, stress and rise and fall of the voice. It can change the meaning of the same "
         "words.",
         "The last stage makes the waveform, the row of numbers that a loudspeaker plays.",
         "Many modern systems learn several of these steps in one model, but the same decisions still have to come "
         "out right."],
        example="""
written    Train 12 leaves at 6:05
normalise  train twelve leaves at six oh five
sounds     'leaves' = goes away  (not those of a tree)
prosody    small pause after 'leaves', fall at the end
waveform   thousands of numbers per second
""",
        lang="text",
        trap="Testing the voice only on clean sentences. Real replies are full of amounts, dates and codes, and "
             "that is where a pleasant voice says the wrong thing."),
    "latency": lesson(
        "On a call, silence feels like a broken line. The time from the user's last word to the first sound of the "
        "reply is a budget that every stage spends from.",
        ["The stages are: wait for silence, finish the text, decide on a reply, make the first sound, and send "
         "it over the network.",
         "The wait for silence is often one of the largest parts, though no computing is being done.",
         "Streaming lets stages overlap: the reply's first sentence can be spoken while the rest is still being "
         "written.",
         "What the user feels is the time to the first sound, not the time to the complete answer.",
         "Real-time factor is the time to make the audio divided by its length. Above 1, playback runs dry and "
         "stutters."],
        example="""
stages = {"wait for silence": 600, "finish text": 100,
          "first sentence": 250, "first sound": 120,
          "network": 80}                 # milliseconds
print(sum(stages.values()))              # 1150
print(max(stages, key=stages.get))       # wait for silence
""",
        trap="Buying a faster language model without measuring first. If the silence wait is 600 of 1,150 ms, "
             "halving a 250 ms stage saves about a tenth."),
    "ear-design": lesson(
        "A reader can skim, scroll and look back. A listener gets each word once, in order. Replies for the ear "
        "have to be written differently.",
        ["Keep prompts short and ask one question at a time, with the question at the end.",
         "Offer a few choices, not a long list, and let the user ask for more.",
         "Say the goal before the command ('For opening times, say hours'), so people know when to start "
         "remembering.",
         "Read important numbers back in small groups, and wait for a yes or a correction.",
         "Tables, links and bold text have no sound. Rewrite them as a sentence or send them to a screen."],
        example="""
for the eye:  Options: 1) Reschedule 2) Refund 3) Upgrade
              4) Add bags 5) Invoice. Reply with a number.

for the ear:  "I can move your trip or refund it.
               Which would you like?"
""",
        lang="text",
        trap="Judging a prompt by reading it on a screen. Have it read aloud once, look away, and see what you can "
             "still repeat."),
    "voice-security": lesson(
        "A voice carries more than words: it says who is speaking and can be copied. Treat recordings as personal "
        "data, and never treat a familiar voice as a key.",
        ["A recording can reveal identity, mood, health and other people in the room, so collect little, say why, "
         "and delete it on time.",
         "A model can learn to speak in a particular person's voice: the result is a cloned voice. A short public "
         "sample can be enough, so assume that any voice can be copied.",
         "Unlike a PIN, a voice cannot be kept secret, and it cannot be replaced after it has been copied.",
         "Let people ask for a payment by voice, but approve it another way, for example in an app where they are "
         "signed in and see the amount.",
         "If a familiar voice asks for urgent money, hang up and call back on a number you had before the call."],
        example="""
request by voice    "Send 8,000 rupees to Meera"
what the voice says who it sounds like (can be copied)
approval            on the customer's own phone, signed in:
                    "Pay Meera K, 8,000 rupees?  Yes / No"
""",
        lang="text",
        trap="Trusting a call because the voice and the caller's name on the screen both look right. Both can be "
             "faked."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- sound-features
    mcq("A voice recording has a sampling rate of 16,000 Hz. What does that mean?",
        ["The sound is measured 16,000 times in each second",
         "Tones of up to 16,000 cycles per second are kept",
         "Each measurement can take 16,000 different values",
         "The recording is cut into 16,000 frames per second"], 0,
        "What is being counted, and per what?",
        "Each number (sample) is the air pressure at one instant, and the rate says how many are taken per second. "
        "The highest tone it can hold is half the rate, not the rate itself.",
        topic="sound-features", level=1,
        diagram="""
pressure
  |    o  o
  |  o      o            o
  | o         o        o
  +--------------o--o-------> time
   one number per dot; 16,000 dots in a second
""",
        analogy="Frames per second in a video: more of them per second lets you follow faster movement."),
    fill("A recording can hold frequencies only up to half of its sampling rate. A phone line that takes 8,000 "
         "samples per second can carry frequencies up to _____ Hz (digits only).", "4000",
         "Take the rule in the first sentence literally.",
         "8,000 / 2 = 4,000 Hz. Much of what tells 's' from 'f' tends to lie above that, which is one reason "
         "why spelling a name over an old phone line is hard.",
         topic="sound-features", level=1),
    tf("Speech is cut into frames of a few hundredths of a second because, within so short a time, the sound "
       "hardly changes.", True,
       "How long does one vowel last compared with 0.025 seconds?",
       "Over a whole sentence the frequencies change all the time. Within about 25 ms they are nearly steady, so "
       "one set of strengths per frame describes the sound well.",
       topic="sound-features", level=1),
    out("""
samples = 8000       # one second of phone audio
window = 200         # samples in one frame
hop = 80             # a new frame starts every 80 samples
starts = [s for s in range(0, samples, hop)
          if s + window <= samples]
print(len(starts))
""",
        ["98", "100", "40", "97"], 0,
        "Where does the last full window start?",
        "Full windows start at 0, 80, ... up to 97 x 80 = 7,760, because a start at 7,840 would run past the end. "
        "That makes 98 frames. 100 also counts the windows that run past the end, 40 is the count without overlap, and 97 forgets the first frame.",
        topic="sound-features", level=2,
        diagram="""
|---- window 200 ----|
        |---- window 200 ----|
                |---- window 200 ----|
 hop 80   hop 80
"""),
    mcq("Before measuring frequencies, each frame is usually faded to nearly zero at both ends. Why do neighbouring "
        "frames then overlap?",
        ["Sound faded in one frame is near the middle of another",
         "Overlap raises the highest frequency that a frame can hold",
         "Overlap makes the recording take less space in the memory",
         "A frame can be measured only if it shares half its samples"], 0,
        "What would happen to a short click that falls exactly between two frames?",
        "Fading avoids false frequencies from the cut edges, but it hides what happens there. With overlap, every "
        "instant is near the middle of some frame. Overlap adds frames, so it costs space.",
        topic="sound-features", level=2),
    mcq("Many speech features group frequencies on the mel scale. What is the idea behind it?",
        ["Narrow bands for low pitches, wide bands for high pitches",
         "Wide bands for low pitches, narrow bands for high pitches",
         "Bands of equal width, each made equally loud before use",
         "One band for each speaker, set by the pitch of the voice"], 0,
        "Can people hear the step from 200 to 300 Hz as easily as the step from 7,000 to 7,100 Hz?",
        "Hearing separates low pitches finely and high pitches coarsely. Mel bands copy that, so a few dozen "
        "numbers per frame keep most of what matters for speech.",
        topic="sound-features", level=2,
        analogy="A map with a large scale for the city centre and a small one for the countryside.",
        diagram="""
low pitch                              high pitch
|-|-|-|--|--|---|----|-----|-------|----------|
"""),
    out("""
import numpy as np
t = np.arange(8) / 8              # 8 samples in one second
def tone(f):                      # f cycles per second
    return np.cos(2 * np.pi * f * t)
print(np.allclose(tone(1), tone(7)), np.allclose(tone(1), tone(3)))
""",
        ["True False", "False False", "True True", "False True"], 0,
        "At 8 samples per second, which of these tones are above the limit?",
        "The limit is 4 Hz. A 7 Hz tone is above it and gives exactly the samples of an 8 - 7 = 1 Hz tone: this is "
        "aliasing. 3 Hz is below the limit and keeps its own pattern. High tones must be filtered out before "
        "sampling.",
        topic="sound-features", level=3,
        analogy="In a film, a fast wheel can seem to turn slowly: the camera takes too few pictures per turn."),
    out("""
rate = 8000                        # samples per second
for window in (200, 800):
    length_ms = 1000 * window // rate
    step_hz = rate // window       # gap between neighbouring
    print(length_ms, step_hz)      # frequencies in the spectrum
""",
        ["25 40\n100 10", "25 10\n100 40", "40 25\n10 100", "25 40\n100 160"], 0,
        "Work out both numbers for the first window before you look at the options.",
        "200 samples last 25 ms and give steps of 40 Hz; 800 samples last 100 ms and give steps of 10 Hz. Four "
        "times the length gives four times finer pitch detail and four times coarser timing.",
        topic="sound-features", level=3),
    mcq("A recogniser was trained on 16 kHz recordings. Phone calls arrive at 8 kHz and are converted correctly to "
        "16 kHz, so pitch and speed are right. It still mixes up 's' and 'f' far more often than on 16 kHz audio. "
        "Why?",
        ["Sound above 4 kHz was never recorded, and converting cannot restore it",
         "Converting doubles every frequency, so an 's' moves out of its usual band",
         "Each frame now holds twice as much time, so short sounds run into others",
         "The converted calls have more samples, so the model sees too many frames"], 0,
        "Which steps in this chain can add information about the sound?",
        "An 8 kHz recording holds nothing above 4 kHz, where much of the difference between 's' and 'f' tends to lie. "
        "Converting only adds samples in between. The other options describe audio labelled with the wrong rate. A "
        "usual cure is to train on phone-like audio too.",
        topic="sound-features", level=4),
    # ---------------------------------------------------------------- recognition
    mcq("A recogniser combines two kinds of evidence: from the sound (acoustic) and from the language. Which "
        "question does the acoustic part answer?",
        ["How well does this sound match each possible speech unit?",
         "How likely is it that people would say these words in a row?",
         "What does the speaker want the assistant to do for them?",
         "Which of the known users is speaking to the device now?"], 0,
        "Which question can be answered by someone who does not know the language at all?",
        "The acoustic part compares sound with speech units. The likelihood of a word sequence is the language part. "
        "What the user wants, and who is speaking, are separate tasks.",
        topic="recognition", level=1),
    fill("A frame-level model gives one label per frame, with '-' as the blank. To read it, first merge equal labels "
         "that stand side by side, then delete the blanks. The frames c c - a a a - t t spell the word _____.",
         "cat",
         "Do the merging first and write down what is left.",
         "Merging gives c - a - t, and deleting the blanks gives 'cat'. The nine frames only say how long each sound "
         "lasted.",
         topic="recognition", level=1,
         diagram="""
c c - a a a - t t
 c  -   a   -  t      merge repeats
 c      a      t      delete blanks
"""),
    tf("A frame-level recogniser that gives a label to 25 or more frames per second of ordinary English speech usually "
       "produces more labels than the text has letters.", True,
       "How many letters does a person speak in one second?",
       "Ordinary English speech runs at very roughly 10 to 20 letters per second, so one letter covers several frames or is "
       "surrounded by blanks. That is why the labels must be collapsed.",
       topic="recognition", level=1),
    out("""
from itertools import groupby
frames = "ss-ee-e--n"              # '-' is the blank
merged = [k for k, _ in groupby(frames)]
print("".join(merged).replace("-", ""))
""",
        ["seen", "sen", "sseeen", "s-e-e-n"], 0,
        "groupby puts equal neighbours into one group. Is a blank a neighbour like any other?",
        "Merging gives s-e-e-n, and removing the blanks leaves 'seen'. The blank between the two groups of e keeps "
        "them apart. 'sen' comes from merging again after the blanks are gone.",
        topic="recognition", level=2),
    fill("Equal neighbours are merged, then blanks are deleted. A model must output at least _____ frames to spell "
         "'coffee' (a whole number).", "8",
         "One frame per letter is not quite enough. Where would letters melt together?",
         "The six letters need one frame each, and a blank is needed inside 'ff' and inside 'ee': 6 + 2 = 8, as in "
         "c o f - f e - e.",
         topic="recognition", level=2),
    out("""
from itertools import product, groupby
p = {"a": 0.4, "-": 0.6}           # the same in both frames
total = {}
for x, y in product(p, p):
    text = "".join(k for k, _ in groupby(x + y)).replace("-", "")
    total[text] = total.get(text, 0) + p[x] * p[y]
print(round(total[""], 2), round(total["a"], 2))
""",
        ["0.36 0.64", "0.36 0.16", "0.36 0.24", "0.6 0.4"], 0,
        "List the four possible rows of two frames. Which text does each one give?",
        "Only '--' gives the empty text: 0.6 x 0.6 = 0.36. 'aa', 'a-' and '-a' all give 'a': 0.16 + 0.24 + 0.24 = "
        "0.64. The single best row is '--', yet the best text is 'a'. That is why decoders add up rows.",
        topic="recognition", level=3,
        diagram="""
row   chance   text
--    0.36     (empty)   <- best single row
a-    0.24     a  \\
-a    0.24     a   > 0.64  <- best text
aa    0.16     a  /
"""),
    out("""
# log scores: (fit to the sound, how usual the words are)
heard = {"book a cap": (-9, -8), "book a cab": (-10, -4)}
for weight in (0, 0.1, 0.5):
    best = max(heard, key=lambda s: heard[s][0] + weight * heard[s][1])
    print(best[-3:])
""",
        ["cap\ncap\ncab", "cap\ncab\ncab", "cab\ncab\ncap", "cap\ncap\ncap"], 0,
        "At which weight is the 4-point lead in language worth more than the 1-point lead in sound?",
        "Weight 0: -9 beats -10. Weight 0.1: -9.8 beats -10.4. Weight 0.5: -13 loses to -12. The language side takes "
        "over once weight x 4 is more than 1, that is, above 0.25. The weight is tuned on held-out speech.",
        topic="recognition", level=3),
    mcq("An encoder-decoder recogniser is given a clip that holds only fan noise and writes a fluent sentence that "
        "nobody said. Why is this kind of model prone to that?",
        ["Its decoder picks each word partly from the words it has already written",
         "Its encoder turns every frame into one letter and never into a blank",
         "Its features drop the loudness, so noise and speech look the same to it",
         "Its training text is always made of single words without any grammar"], 0,
        "Which part of the model could keep going with little help from the sound?",
        "The decoder is partly a language model: once started, likely words follow likely words, even with weak "
        "evidence from the sound. Detecting speech first and rejecting low-confidence output both help.",
        topic="recognition", level=3,
        analogy="A phone keyboard that keeps accepting its own next-word suggestion writes a whole sentence "
                "that you never meant."),
    mcq("Two recognisers are trained on the same speech, with no separate language model, and both can use the whole "
        "recording. One gives every frame a label, then merges repeats and deletes blanks. It often writes things like "
        "'their is a trane'. The other, an encoder-decoder, spells well. Which property explains the difference?",
        ["Given the sound, the frame-level model picks each label without seeing its other picks",
         "Given the sound, the frame-level model reads each frame without any of its neighbours",
         "The frame-level model merges repeated labels, which removes letters that were needed",
         "The frame-level model has a blank label, which takes the place of the letters it doubts"], 0,
        "What does each model know about the text it has produced so far?",
        "In a merge-and-delete-blanks model the label choices are independent of each other once the sound is "
        "given, so nothing makes the letters agree. A decoder sees the text so far. Adding a language model to "
        "the frame-level output closes much of the gap.",
        topic="recognition", level=4),
    out("""
from itertools import groupby
def read(frames):
    merged = "".join(k for k, _ in groupby(frames))
    return merged.replace("-", "")
chunks = ["ss-aa", "aa-t-"]        # sound arrives in two parts
print("".join(read(c) for c in chunks), read("".join(chunks)))
""",
        ["saat sat", "sat saat", "saat saat", "sat sat"], 0,
        "What stands on each side of the border between the two chunks?",
        "Read alone, the chunks give 'sa' and 'at', so the long a that crosses the border is written twice. Joined "
        "first, its four frames merge into one. A streaming reader must remember the last label of the previous "
        "chunk.",
        topic="recognition", level=4,
        diagram="""
s s - a a | a a - t -
      one long a
  'sa'    |   'at'      read alone  -> saat
        s a t           read joined -> sat
"""),
    # ---------------------------------------------------------------- wer
    mcq("A transcript is compared with the correct text (the reference). S words are wrong, D words are missing and I "
        "words are extra. What is the word error rate?",
        ["(S + D + I) / words in the reference",
         "(S + D + I) / words in the transcript",
         "(S + D) / words in the reference",
         "S / words found in both of the texts"], 0,
        "Would an extra word annoy you? And which length stays the same when you change the recogniser?",
        "All three are divided by the length of the reference, which does not depend on the recogniser. Dividing by "
        "the transcript would reward a system for writing extra words.",
        topic="wer", level=1),
    fill("The caller said 'please turn off the light'. The recogniser wrote 'please turn of the light'. The word error "
         "rate is _____% (digits only).", "20",
         "How many words are wrong, and how many were said?",
         "One wrong word ('of' for 'off') out of five spoken words: 1 / 5 = 20%.",
         topic="wer", level=1,
        diagram="""
said       please  turn  off  the  light
written    please  turn  of   the  light
                         S               1 / 5
"""),
    mcq("The caller says only 'stop'. The recogniser writes 'shop the bus'. What is the word error rate?",
        ["300%", "100%", "33%", "200%"], 0,
        "Count the wrong word and the extra words, then divide by what was really said.",
        "One substitution and two insertions make 3 errors, and the reference has 1 word: 3 / 1 = 300%. Extra words "
        "are not limited by the reference, so the rate can pass 100%. Dividing by the 3 words of the output gives 100%, "
        "and counting only the extra words gives 200%.",
        topic="wer", level=2,
        diagram="""
reference   stop   ***   ***
output      shop   the   bus
             S      I     I      3 errors / 1 word
"""),
    fill("In the alignment, *** marks a gap. The word error rate is _____% (digits only).", "40",
         "Look at each column. Then count the words on the reference line only.",
         "One substitution (five -> nine) and one insertion (kumar) are 2 errors. The reference has 5 words, so 2 / 5 "
         "= 40%. Dividing by the 6 words of the output would give 33%.",
         code="""
reference   send   five   hundred   to   ravi   ***
output      send   nine   hundred   to   ravi   kumar
""", lang="text",
         topic="wer", level=2),
    tf("A word error rate of 10% means that about 1 in 10 sentences contains a mistake.", False,
       "What if every sentence has ten words?",
       "It is a rate per word. If one word in ten is wrong and sentences have ten words, as many as every sentence "
       "may contain a mistake. The share of sentences with any error is a separate measure and is usually higher.",
       topic="wer", level=2),
    out("""
said = "ok it is done"
written = "OK, it is done."
def rate(a, b):                    # same number of words here
    a, b = a.split(), b.split()
    return sum(x != y for x, y in zip(a, b)) / len(a)
clean = written.lower().replace(",", "").replace(".", "")
print(rate(said, written), rate(said, clean))
""",
        ["0.5 0.0", "0.25 0.0", "0.0 0.0", "0.5 0.25"], 0,
        "Is 'done.' equal to 'done' for Python?",
        "'OK,' and 'done.' both differ from the reference: 2 / 4 = 0.5. After lower case and removing punctuation "
        "nothing differs. Comparing two recognisers without the same clean-up mostly compares their writing style.",
        topic="wer", level=2),
    out("""
said = "please book a cab now".split()
written = "book a cab now".split()
position_by_position = sum(s != w for s, w in zip(said, written))
missing = len(said) - len(written)
print(position_by_position, missing)
""",
        ["4 1", "1 1", "0 1", "5 1"], 0,
        "Which word of the transcript is compared with 'please'?",
        "zip pairs please/book, book/a, a/cab and cab/now: all 4 differ. In truth one word was dropped. That is why "
        "WER first finds the alignment with the fewest changes, using edit distance over words.",
        topic="wer", level=3,
        diagram="""
by position:   please book a   cab now
               book   a    cab now
aligned:       please book a   cab now
               ---    book a   cab now    1 deletion
"""),
    out("""
calls = [(1, 2), (1, 8)]           # (errors, words said)
mean_of_rates = sum(e / n for e, n in calls) / len(calls)
pooled = sum(e for e, _ in calls) / sum(n for _, n in calls)
print(mean_of_rates, pooled)
""",
        ["0.3125 0.2", "0.2 0.3125", "0.2 0.2", "0.625 0.2"], 0,
        "One number treats both calls as equal; the other treats all words as equal.",
        "(0.5 + 0.125) / 2 = 0.3125, while 2 errors in 10 words is 0.2. In the first number, one slip in a two-word "
        "call weighs as much as four slips in the longer call. WER is normally pooled over all words.",
        topic="wer", level=3),
    mcq("Recognisers P and Q both have a word error rate of 5% on calls to a bank. P mostly drops 'um' and 'the'. Q "
        "mostly confuses amounts and drops 'not'. Which extra measure shows the difference best?",
        ["The error rate on the words that change what the bank does",
         "The error rate on single letters rather than on whole words",
         "The same error rate, measured on ten times as many calls",
         "The average confidence that each recogniser gives its words"], 0,
        "What would a customer of Q complain about?",
        "WER gives every word the same weight. Measuring errors on amounts, names and negations, or the share of "
        "finished tasks, separates harmless slips from costly ones. More calls would only confirm 5% for both.",
        topic="wer", level=3,
        analogy="Two builders each break one item in twenty. One breaks tiles, the other breaks water pipes."),
    mcq("Callers mix Hindi and English. The recogniser writes 'mobile' in Latin letters, some reference texts write "
        "the same word in Devanagari, and WER is 38%. Listeners who check the transcripts find few real mistakes. "
        "What is the soundest fix?",
        ["Map both texts to one agreed spelling for each word, then count the errors",
         "Leave out all sentences with English words, then count the errors again",
         "Make the recogniser write only in Devanagari and keep the references as is",
         "Subtract the usual gap between the two scripts from the final error rate"], 0,
        "Is the recogniser wrong, or is the yardstick?",
        "The same spoken word in two scripts is counted as a substitution. A shared spelling, or a list of accepted "
        "variants, removes false errors on both sides. Writing Devanagari only still clashes wherever the references "
        "use Latin letters, and dropping mixed sentences hides the speech that matters.",
        topic="wer", level=4),
    mcq("After a new release, overall WER fell from 25% to 11%. Yet on quiet calls it rose from 5% to 6%, and on noisy "
        "calls from 30% to 32%. All the numbers are correct. How can this be?",
        ["Quiet calls make up a much larger share of the new test calls",
         "The new test calls have many more words than the old ones had",
         "The new release makes fewer insertions but more substitutions",
         "The two groups were pooled by words and not averaged by calls"], 0,
        "The overall rate is a mixture. Of what, and in which proportions?",
        "The overall rate lies between the group rates, weighted by their words. It fell because the mix moved from "
        "mostly noisy (80%) to mostly quiet (about 80%), although both groups got worse. Compare releases on the "
        "same calls, group by group.",
        topic="wer", level=4,
        analogy="A hospital's survival rate rises when it admits more people with mild illness, even if its "
                "care gets worse.",
        diagram="""
            quiet        noisy        overall
old    20% x 5%   +   80% x 30%   =   25.0%
new    80% x 6%   +   20% x 32%   =   11.2%
"""),
    # ---------------------------------------------------------------- asr-errors
    mcq("A recogniser that is good at everyday speech often gets people's names wrong. What is the main reason?",
        ["Many names were rare or missing in its training data",
         "Names are spoken much faster than all other words are",
         "Names contain sounds that a microphone cannot record",
         "Names are longer than the frames the model works with"], 0,
        "How many times has the model met 'the', and how many times one particular surname?",
        "A model learns what it has seen often. A rare name has weak language evidence, so a common word that sounds "
        "similar wins. The sounds in names are ordinary speech sounds.",
        topic="asr-errors", level=1),
    tf("'Mera order cancel kar do' mixes Hindi and English. A recogniser set up for only one of the two languages may "
       "garble the words of the other.", True,
       "Which words would an English-only system know here?",
       "Using two languages in one sentence is called code-mixing. A single-language system forces the foreign words "
       "into the closest words that it knows.",
       topic="asr-errors", level=1),
    mcq("A phone assistant gives its recogniser the names in the user's contacts before listening. This is called "
        "biasing. What does it do?",
        ["It raises the score of those names in close decisions",
         "It limits the output to those names and nothing else",
         "It teaches the model how each of the contacts speaks",
         "It corrects the names after the user has read them"], 0,
        "The user may still say something that is not a name.",
        "Biasing adds a bonus to expected words, so 'call Meena' can beat 'call me now' when the sound fits both. "
        "Other words stay possible, and the model itself is not retrained.",
        topic="asr-errors", level=1,
        analogy="Knowing that Kabir is due at the door makes you hear 'Kabir' through a bad intercom."),
    out("""
heard = {"call mina": -4.5, "call me now": -4.8, "call meena": -5.0}
contacts = {"meena", "ravi"}
def score(text):
    last = text.split()[-1]
    return heard[text] + (1.0 if last in contacts else 0)
print(max(heard, key=heard.get), "->", max(heard, key=score))
""",
        ["call mina -> call meena", "call mina -> call mina",
         "call mina -> call me now", "call meena -> call mina"], 0,
        "The scores are negative: which is the highest before and after the bonus?",
        "Without the bonus -4.5 wins. With it, 'call meena' rises from -5.0 to -4.0 and passes the other two, whose "
        "last words are not contacts.",
        topic="asr-errors", level=2),
    mcq("A travel bot has just asked 'Which city are you leaving from?'. Which list is the best one to boost in the "
        "recogniser for the caller's answer?",
        ["The cities it serves, for this answer only",
         "The cities it serves, for the whole call",
         "All the words the bot has ever been told",
         "All the cities, streets and surnames known"], 0,
        "When does a boosted word do harm?",
        "A short list that fits the question helps where it is needed. Left on for the whole call, or made huge, "
        "boosted words begin to replace ordinary words that sound alike.",
        topic="asr-errors", level=2),
    tf("If a recogniser's average error rate is low, it works about equally well for every accent.", False,
       "How much does a small group move an average?",
       "A group with few speakers in the test set hardly moves the average, even if its error rate is several times "
       "higher. Error rates should be reported per group.",
       topic="asr-errors", level=2),
    fill("A caller says 10 words: 6 in Hindi and 4 in English. The call was sent to a Hindi-only recogniser, which gets "
         "5 of the Hindi words right and writes one wrong word for each of the other words. The word error rate is "
         "_____% (digits only).", "50",
         "Count the wrong words in both languages.",
         "1 wrong Hindi word and 4 wrong English words are 5 substitutions in 10 words: 50%. Choosing one language "
         "for the whole call fails when speakers mix. A model trained on mixed speech avoids the choice.",
         topic="asr-errors", level=2),
    out("""
# scores for two clips; the first word is what was really said
clips = [{"deepak": -6, "the pack": -5},
         {"the pack": -4, "deepak": -8}]
for bonus in (0, 2, 6):            # added to the contact 'deepak'
    right = 0
    for clip in clips:
        s = {w: v + bonus * (w == "deepak") for w, v in clip.items()}
        right += max(s, key=s.get) == list(clip)[0]
    print(bonus, right)
""",
        ["0 1\n2 2\n6 1", "0 1\n2 2\n6 2", "0 2\n2 1\n6 1", "0 1\n2 1\n6 2"], 0,
        "For each bonus, find the winner of both clips. In only one of them was the name spoken.",
        "Bonus 0: the name is missed in clip 1. Bonus 2: -4 beats -5, and -6 still loses to -4, so both are right. "
        "Bonus 6: in clip 2 the name reaches -2 and wins although nobody said it. Tune the bonus on speech with and "
        "without the names.",
        topic="asr-errors", level=3,
        diagram="""
right
  2 |        *
  1 | *              *
    +-----------------------
      0      2       6    bonus
"""),
    mcq("A caller gives her name, and the recogniser writes 'Laxmi'. The account says 'Lakshmi', and an exact match "
        "finds nothing. Which step finds the account best without asking her again?",
        ["Compare the names by how they sound, among accounts that fit",
         "Lower the recogniser's confidence limit for names to nearly zero",
         "Search for all accounts whose names begin with the same letter",
         "Boost the spelling 'Laxmi' so that it is written every time"], 0,
        "The recogniser heard correctly. What is different?",
        "One spoken name has several spellings, so match by pronunciation and use other known facts, such as the "
        "phone number, to narrow the search. She should still be asked for proof of identity. The first letter alone "
        "gives far too many accounts.",
        topic="asr-errors", level=3),
    tf("Cleaning a call with noise removal, so that people find it easier to listen to, can raise a recogniser's error "
       "rate.", True,
       "Was the cleaner made for human ears or for the model?",
       "Noise removal can smooth away weak consonants and leave odd traces that the model never met in training. "
       "Measure the error rate with and without it, or train the recogniser on cleaned audio.",
       topic="asr-errors", level=3),
    mcq("To improve cheaply, a team retrains its recogniser on live calls, using its own transcripts as labels whenever "
        "its confidence is above 0.9. Overall WER falls, but the accent with the worst WER does not improve. What is "
        "the most likely reason?",
        ["Few calls with that accent reach 0.9, so few of them are used",
         "Calls with that accent are used so often that the model overfits",
         "Its own transcripts are always wrong, so no group can improve",
         "A limit of 0.9 lets in mostly noise and hardly any real speech"], 0,
        "Follow one call with that accent through the filter.",
        "The model is least sure where it is weakest, so the filter drops the calls that hold the lesson. The cure is "
        "to have people transcribe calls from that group, chosen on purpose, and to track its error rate alone.",
        topic="asr-errors", level=4,
        diagram="""
model unsure of the accent --> confidence below 0.9
        ^                              |
        |                              v
  nothing learned  <------  calls left out of training
"""),
    # ---------------------------------------------------------------- turn-taking
    mcq("In a voice assistant, what is endpointing?",
        ["Deciding that the user has finished speaking",
         "Deciding which server will handle the user's call",
         "Ending the call as soon as the user's task is done",
         "Marking where one word stops and the next begins"], 0,
        "In a chat box, the Enter key does this job.",
        "Nobody presses Enter on a call, so the system must judge from silence, words and tone that the turn is over. "
        "Hanging up and splitting speech into words are other matters.",
        topic="turn-taking", level=1,
        analogy="Knowing when a friend on the phone is done, and when they are only taking a breath."),
    mcq("A bot is reading out a long list. The caller says 'the second one' over it. The system supports barge-in. "
        "What should the bot do?",
        ["Stop speaking and deal with what the caller said",
         "Finish the list and then ask the caller to repeat",
         "Speak louder until the end of the list is reached",
         "Start the list again so that no item is missed"], 0,
        "Think of a polite shop assistant who is interrupted.",
        "Barge-in lets a user speak over the system, which falls silent and listens. Frequent users who know the menu "
        "gain the most from it.",
        topic="turn-taking", level=1),
    out("""
speech = [1, 1, 0, 0, 1, 1, 0, 0, 0, 0]   # one flag per 100 ms
quiet = 0
for i, s in enumerate(speech):
    quiet = 0 if s else quiet + 1
    if quiet == 3:                 # 3 quiet flags end the turn
        print(i)
        break
""",
        ["8", "6", "9", "4"], 0,
        "What happens to the counter when speech comes back?",
        "The first pause lasts two flags, then speech resets the counter. The next quiet flags are at 6, 7 and 8, so "
        "the third is at index 8. Without the reset, the third quiet flag in all would be the one at index 6.",
        topic="turn-taking", level=2),
    tf("The same silence limit suits 'Is that right, yes or no?' and 'Please read out your 16-digit card number'.",
       False,
       "Where do people pause when they read a card?",
       "A yes is over in an instant, so a short limit is fine. Card digits are read in groups with pauses, so the "
       "limit must be longer, or the turn should end only when 16 digits have arrived.",
       topic="turn-taking", level=2),
    out("""
# longest pause inside each caller's sentence, in ms
pauses = [200, 350, 900, 400, 1200]
for limit in (300, 700, 1500):
    cut_off = sum(p >= limit for p in pauses)
    print(limit, cut_off)
""",
        ["300 4\n700 2\n1500 0", "300 1\n700 3\n1500 5",
         "300 4\n700 3\n1500 0", "300 5\n700 2\n1500 1"], 0,
        "A caller is cut off when a pause inside the sentence lasts at least as long as the limit.",
        "Four pauses reach 300 ms, two reach 700 ms and none reaches 1,500 ms. The second option counts the callers "
        "who are not cut off. The safest limit is also the slowest: every caller waits 1.5 seconds each turn.",
        topic="turn-taking", level=2),
    mcq("With headphones, barge-in works well. On a loudspeaker, the bot keeps stopping after its own first words, "
        "although the user is silent. What is the best fix?",
        ["Remove the bot's own voice from the microphone signal",
         "Lower the silence limit that ends the turn of the user",
         "Boost the names of the user's contacts in the recogniser",
         "Replace the bot's voice with one that speaks more slowly"], 0,
        "What reaches the microphone in one setup but not in the other?",
        "The microphone picks up the loudspeaker, and the bot takes its own speech for an interruption. The system "
        "knows what it is playing, so echo cancellation can subtract it before looking for the user's voice.",
        topic="turn-taking", level=3,
        diagram="""
bot audio --> loudspeaker ~~~ room ~~~> microphone
     |                                      |
     +---- known signal, subtracted ------> (-) --> user?
"""),
    mcq("Two callers have both been silent for 500 ms. One said 'my number is nine eight four', the other 'yes, that is "
        "correct'. A system that uses the words as well as the silence should do what?",
        ["Wait longer for the first caller and answer the second",
         "Answer the first caller and wait longer for the second",
         "Answer both now, since both have been silent equally long",
         "Wait for both, since words say nothing about the ending"], 0,
        "What would a person on the line expect to come next in each case?",
        "A phone number needs more digits, so more speech is likely. A clear yes is complete. Using the text so far "
        "allows quick replies without cutting off unfinished turns.",
        topic="turn-taking", level=3,
        diagram="""
"my number is nine eight four"  ...  more digits to come
"yes, that is correct"          ...  complete
        same silence, different decision
"""),
    mcq("A bot begins: 'There are three plans: Basic, Plus and Premium.' The caller cuts in right after 'Plus' with "
        "'that one'. The bot books Premium. The recogniser and the model work well. What is the likely bug?",
        ["The history holds the full sentence, not the part that was played",
         "The silence limit was too short, so the caller's words were cut off",
         "The bot's own voice came back and was taken for the caller's words",
         "The recogniser was not given the names of the plans as a boosted list"], 0,
        "What does the model believe the caller has heard?",
        "The reply was written in full before it was spoken, so the model thinks the last plan named was Premium. "
        "After a barge-in, cut the stored turn at the last word that was played, and note the interruption.",
        topic="turn-taking", level=4,
        analogy="Marking a message as read when it is sent, not when it has been seen."),
    mcq("While the bot explains something, callers often say a short 'haan' (yes) or 'ok' to show that they follow. The bot "
        "stops each time and asks what they want. Real interruptions must still work at once. Which design fits best?",
        ["Lower the volume at any speech, and stop fully only if the words show a real turn",
         "Ignore all speech until the bot has finished, and then process what was recorded",
         "Stop at any speech as before, but resume the explanation after a longer silence",
         "Stop only when the caller speaks louder than the bot for at least five seconds"], 0,
        "Can the first reaction be quick and the final decision a little later?",
        "Turning the volume down is instant and easy to undo. A moment later the words tell 'haan' from 'wait, that "
        "is wrong'. The second design removes barge-in, the third still breaks the flow, and five seconds is far too "
        "late.",
        topic="turn-taking", level=4),
    # ---------------------------------------------------------------- wake-words
    mcq("A smart speaker reacts only after hearing a phrase such as 'hello kitchen'. What is the job of its wake-word "
        "detector?",
        ["To listen for that one phrase and then start the rest",
         "To write down everything said and search it for names",
         "To work out what the user wants and choose an answer",
         "To check that the voice belongs to the device's owner"], 0,
        "It must run all day on a small chip. How much can it do?",
        "It is a tiny model with one yes-or-no question: was that the phrase? Only then do the large recogniser and "
        "the assistant start. Checking who is speaking is a separate step.",
        topic="wake-words", level=1,
        analogy="A night porter who does nothing but wait for the bell, and then calls the staff."),
    tf("A false accept happens when the device wakes up although nobody said the wake phrase.", True,
       "What did the device accept, and was it right to?",
       "It accepted some other sound as the phrase. The opposite mistake, sleeping through a real call, is a false "
       "reject.",
       topic="wake-words", level=1),
    fill("Testers say the wake phrase 50 times. The device fails to wake 4 times. Its false reject rate is _____% "
         "(digits only).", "8",
         "Which share of the real calls was missed?",
         "4 / 50 = 8%. This rate looks only at the times when the phrase was really said.",
         topic="wake-words", level=1),
    out("""
said = [0.9, 0.7, 0.55, 0.4]       # phrase was said
other = [0.6, 0.3, 0.2, 0.1]       # it was not
for threshold in (0.5, 0.65):      # wake at or above it
    missed = sum(s < threshold for s in said)
    false_wakes = sum(s >= threshold for s in other)
    print(missed, false_wakes)
""",
        ["1 1\n2 0", "1 1\n0 2", "3 1\n2 0", "1 0\n2 1"], 0,
        "Take one threshold at a time and mark the scores on the wrong side.",
        "At 0.5 the 0.4 is missed and the 0.6 wakes the device. At 0.65 the 0.55 is missed too, but the false wake is "
        "gone. A threshold only trades one mistake for the other; a better model reduces both.",
        topic="wake-words", level=2),
    mcq("Why does the wake-word detector normally run on the device itself and not on a server?",
        ["Sound need not leave the home before the phrase is heard",
         "A server is unable to compare a sound with a fixed phrase",
         "A model on a device never wakes up at the wrong moment",
         "All large recognisers run on a device for the same reason"], 0,
        "What would the other design have to send, all day long?",
        "A server-side detector would need a constant stream of everything said at home, which is bad for privacy, "
        "bandwidth and battery. A small on-device model avoids that, but it still makes mistakes.",
        topic="wake-words", level=2),
    tf("With wake-word detection on the device, no private talk can ever reach the server unless someone says the wake "
       "phrase.", False,
       "Think of everything that can make the device wake up.",
       "A false accept wakes the device, and the sound that follows may be sent. Helpful safeguards are a visible "
       "light, a second check on the server that discards false wakes, and easy deletion.",
       topic="wake-words", level=2),
    mcq("Makers usually quote false accepts per hour of ordinary sound, not as a percentage. Why?",
        ["Background sound is endless and has no natural number of trials",
         "A percentage cannot be worked out for a model with a threshold",
         "The number of false accepts is the same in every hour of the day",
         "People say the phrase once an hour, so the hour is the fair unit"], 0,
        "A percentage of what?",
        "For false rejects there is a clear count: the times the phrase was said. Background sound can be cut into "
        "any number of windows, so a percentage depends on the cutting. 'One false wake in ten hours' is something a "
        "user can judge.",
        topic="wake-words", level=3),
    fill("A detector scores 10 windows of sound per second and hears 10 hours of television a day. It wakes falsely on "
         "1 window in 90,000. On average it wakes falsely _____ times a day (a whole number).", "4",
         "First work out the windows in ten hours.",
         "10 x 3,600 x 10 = 360,000 windows a day, and 360,000 / 90,000 = 4. An error rate of about 0.001% still means "
         "four unwanted wakes every day.",
         topic="wake-words", level=3),
    out("""
said = [0.9, 0.8, 0.72, 0.6]            # phrase was said
other = [0.95, 0.8, 0.7, 0.58, 0.5]     # 20 hours without it
for t in (0.55, 0.65, 0.75, 0.85):
    false_wakes = sum(s >= t for s in other)
    if false_wakes / 20 <= 0.12:        # allowed per hour
        print(t, sum(s < t for s in said))
        break
""",
        ["0.75 2", "0.65 1", "0.85 3", "0.55 0"], 0,
        "Turn the hourly limit into a whole number of false wakes in 20 hours.",
        "0.12 x 20 = 2.4, so at most 2 false wakes are allowed. The counts for the four thresholds are 4, 3, 2 and 1, so 0.75 is the "
        "first that passes, and it misses 0.72 and 0.6. Taking the lowest threshold that meets the limit keeps the "
        "misses as few as possible.",
        topic="wake-words", level=3,
        diagram="""
threshold     0.55  0.65  0.75  0.85
false wakes      4     3     2     1     allowed: 2
missed           0     1     2     3
"""),
    out("""
false_wakes = 40        # per day, let through by stage 1
real_calls = 100        # per day, spoken to the device
stage1_real = 0.98                      # share of real calls passed
stage2_false, stage2_real = 0.05, 0.95  # share that stage 2 passes
print(round(false_wakes * stage2_false),
      round(real_calls * stage1_real * stage2_real))
""",
        ["2 93", "38 93", "2 95", "2 98"], 0,
        "A wake needs a yes from both stages. The 40 false wakes have already passed the first one.",
        "Stage 2 lets through 5% of 40 = 2 false wakes. Real calls need both: 100 x 0.98 x 0.95 = 93.1. A small, "
        "generous first stage saves power, and a larger second one removes its mistakes at the price of a few more "
        "missed calls.",
        question="A tiny first stage passes its wakes on to a larger second stage. What does this print (false wakes "
                 "and real calls that get through)?",
        topic="wake-words", level=3),
    mcq("A national TV advert contains a speaker's wake phrase, spoken clearly. Thousands of speakers wake at the same "
        "moment. Users must still be able to call theirs as easily as before. Which measure fits best?",
        ["Recognise that recording, or the mass wake-up, and ignore it",
         "Raise the threshold on all devices until the advert fails",
         "Retrain the detector with the advert's voice as a wrong phrase",
         "Move the detector to the server and leave the threshold alone"], 0,
        "The detector is not mistaken about the phrase. What sets this event apart from a real call?",
        "The phrase really was spoken, so its sound looks right, and a stricter threshold also rejects real users. "
        "What differs is the context: one known recording, heard in thousands of homes in the same second. Training "
        "on it teaches the model that a good example is wrong.",
        topic="wake-words", level=4),
    # ---------------------------------------------------------------- synthesis
    mcq("The first step of speech synthesis is often text normalisation. What does it do with '₹250'?",
        ["Writes it as 'two hundred and fifty rupees'",
         "Removes it, since symbols cannot be spoken",
         "Changes its volume to match the other words",
         "Turns it directly into a row of sound samples"], 0,
        "What would you say if you read it aloud?",
        "Numbers, dates, money and abbreviations are first turned into the words a person would say. Pronunciation "
        "and sound come in later steps.",
        topic="synthesis", level=1),
    tf("The same words can be a statement or a question depending on how the pitch of the voice moves.", True,
       "Say 'You are coming' in two ways.",
       "Rhythm, stress and pitch together are called prosody. In many languages a rising end turns 'You are coming' "
       "into a question, so a synthesiser must plan it as well as the words.",
       topic="synthesis", level=1),
    mcq("A classic synthesiser works in stages. Which order makes sense?",
        ["Words, pronunciation, rhythm and pitch, waveform",
         "Waveform, rhythm and pitch, pronunciation, words",
         "Pronunciation, words, waveform, rhythm and pitch",
         "Words, waveform, pronunciation, rhythm and pitch"], 0,
        "Which stage needs all the others to be finished?",
        "First decide what to say (numbers as words), then which sounds, then how long and how high each one is, and "
        "only then make the samples that a loudspeaker plays. Recognition goes roughly the other way.",
        topic="synthesis", level=1),
    out("""
amount = "1,50,000"                # one lakh fifty thousand
print([int(part) for part in amount.split(",")],
      int(amount.replace(",", "")))
""",
        ["[1, 50, 0] 150000", "[1, 50, 000] 150000", "[150, 0] 150000", "[1, 50, 0] 15000"], 0,
        "What is int('000')?",
        "Splitting at commas gives three numbers, and int('000') is 0. A synthesiser that treats every comma as a "
        "pause would say 'one, fifty, zero'. Commas inside a number must be removed before it is read.",
        topic="synthesis", level=2),
    mcq("A synthesiser must read 'Dr. Rao lives on Gandhi Dr.' aloud. Why is this hard?",
        ["One abbreviation stands for two different words here",
         "Two abbreviations in a sentence cancel each other out",
         "The names Rao and Gandhi are missing in any dictionary",
         "An abbreviation can be spoken only letter by letter"], 0,
        "Read it aloud yourself. What do you say for the first and for the last word?",
        "The first 'Dr.' is 'Doctor' and the last is 'Drive'. A fixed replacement gets one of them wrong, so "
        "normalisation has to look at the neighbouring words.",
        topic="synthesis", level=2,
        analogy="The same column name in two tables: only the context tells which one is meant."),
    mcq("A shop's phone voice says one brand name, 'Nuvaiq', wrongly in every call. The rest of its speech is fine. Which "
        "fix is the most suitable?",
        ["Add the name, written in sound symbols, to its dictionary",
         "Retrain the whole voice on many more hours of speech",
         "Slow the voice down whenever the brand name comes up",
         "Raise the pitch at the name so that listeners notice it"], 0,
        "Which stage makes the mistake, and how small can the repair be?",
        "The mistake is in the pronunciation step. An entry that spells out the sounds fixes that one word everywhere, "
        "at once and at almost no risk. Speed and pitch do not change which sounds are chosen.",
        topic="synthesis", level=3),
    mcq("Listeners rate a new voice as very natural. Yet callers often type the wrong six-digit code after hearing it. "
        "Which test would have shown the problem?",
        ["Listeners write down the codes they hear, over a phone line",
         "Listeners say which of two voices they would rather listen to",
         "Listeners rate how human the voice sounds, on better speakers",
         "Listeners guess the age and mood of the person who is speaking"], 0,
        "Being pleasant and being understood are two different things.",
        "Naturalness scores do not measure whether the content arrives. An intelligibility test checks what people "
        "understood, under the conditions of use: phone sound, digits, one hearing.",
        topic="synthesis", level=3),
    mcq("A language model streams its reply. To save time, each word is sent to the synthesiser alone as soon as it "
        "arrives. The speech is quick but sounds like a shopping list. What is the best change?",
        ["Send phrases or short sentences, so that pitch and rhythm can be planned",
         "Send single letters, so that the synthesiser can start even earlier",
         "Wait for the complete reply, so that all of it can be planned together",
         "Keep single words, but join them with a longer pause after each one"], 0,
        "How much text does the voice need to know where a sentence rises and falls?",
        "Spoken alone, every word gets the melody of a complete utterance. A phrase is enough to plan natural speech "
        "and still arrives early. Waiting for everything sounds good too, but gives up the time that streaming saved.",
        topic="synthesis", level=3,
        diagram="""
one word at a time:   Your\\ train\\ leaves\\ at\\ six\\
                      (the voice falls after every word)
one phrase:           Your train leaves at six\\
                      (it falls once, at the end)
"""),
    out("""
import re
reply = "Pay Rs 3.50 to Dr. Rao. Thanks."
at_dots = [p for p in reply.split(".") if p]
at_dot_space = re.split(r"(?<=[.])\\s+", reply)
print(len(at_dots), len(at_dot_space))
""",
        ["4 3", "4 2", "3 2", "5 3"], 0,
        "Write out the pieces. The second rule cuts only where white space follows a dot.",
        "Neither rule finds the two real sentences. The first breaks the amount and the title, the second still "
        "breaks after 'Dr.'. The voice would drop its pitch in the wrong places. Normalise first, or cut with a list "
        "of known abbreviations.",
        question="A bot cuts its reply into pieces for the synthesiser, using two rules. What does this print?",
        topic="synthesis", level=4,
        diagram="""
every dot:     Pay Rs 3 | 50 to Dr | Rao | Thanks     4
dot + space:   Pay Rs 3.50 to Dr. | Rao. | Thanks.    3
wanted:        Pay Rs 3.50 to Dr. Rao. | Thanks.      2
"""),
    # ---------------------------------------------------------------- latency
    fill("After the caller's last word, a voice bot waits 500 ms for silence, needs 200 ms to finish the text, 400 ms to "
         "decide on a reply and 150 ms to make the first sound. One step starts when the previous one ends. The caller "
         "waits _____ ms (digits only).", "1250",
         "Every step that must finish first adds to the wait.",
         "500 + 200 + 400 + 150 = 1,250 ms. Less than half of it is spent on the reply and the voice; the wait for "
         "silence alone takes 40%.",
         topic="latency", level=1),
    mcq("The table gives one voice turn, step after step. You can halve the time of one step. Which one shortens the "
        "caller's wait the most?",
        ["wait for silence", "write first sentence", "make first sound", "network, both ways"], 0,
        "Half of what is the largest?",
        "Halving the silence wait saves 450 ms, more than the whole of any other step. The model that writes the "
        "reply gets most of the attention, but halving it saves only 175 ms. The silence wait is not "
        "computing: it shrinks by better guesses about whether the caller has finished, not by faster hardware.",
        code="""
step                   ms
wait for silence      900
finish the text       120
write first sentence  350
make first sound      130
network, both ways     80
""", lang="text",
        topic="latency", level=2),
    out("""
words_per_second = 40              # speed at which the reply is written
first_sentence, whole_reply = 12, 120       # words
first_sound = 150                  # ms to start the voice
for words in (whole_reply, first_sentence):
    print(1000 * words // words_per_second + first_sound)
""",
        ["3150\n450", "3150\n300", "3000\n300", "450\n3150"], 0,
        "How long does it take to write 120 words, and how long for 12?",
        "The complete reply takes 3,000 ms to write, the first sentence 300 ms, and the voice needs 150 ms more in "
        "both cases. Speaking sentence by sentence cuts the wait to a seventh, with the same models.",
        topic="latency", level=2,
        diagram="""
wait for all:  |---- write 120 words ----|voice|-> sound
streaming:     |12|voice|-> sound
                  |--- the rest is written meanwhile ---|
"""),
    fill("The real-time factor of a synthesiser is the time it needs to make the audio divided by the length of that "
         "audio. It makes 6 seconds of speech in 1.5 seconds. Its real-time factor is _____ (a decimal with two "
         "places).", "0.25",
         "Which of the two times goes on top?",
         "1.5 / 6 = 0.25: a quarter of real time. Below 1, sound is made faster than it is played, which streaming "
         "needs. 6 / 1.5 = 4 is the speed-up, not the factor.",
         topic="latency", level=2),
    out("""
ready = [0.4, 1.0, 2.6, 3.0]       # time (s) when each piece is ready
clock, gaps = ready[0], []         # every piece plays for 1 second
for r in ready[1:]:
    clock += 1.0                   # the current piece has ended
    gaps.append(round(max(0.0, r - clock), 1))
    clock = max(clock, r)
print(gaps)
""",
        ["[0.0, 0.2, 0.0]", "[0.0, 0.6, 0.0]", "[0.6, 1.6, 0.4]", "[0.0, 0.2, 0.4]"], 0,
        "At what time does each piece stop playing, and is the next one ready by then?",
        "Piece 1 plays from 0.4 to 1.4, piece 2 from 1.4 to 2.4. Piece 3 is ready only at 2.6, so there is a gap of "
        "0.2 s. It ends at 3.6, when piece 4 has long been ready. Holding back the start by 0.2 s would remove the "
        "gap.",
        question="A voice streams its reply in four pieces. What does this print (the silent gaps between them, in "
                 "seconds)?",
        topic="latency", level=3),
    out("""
final_after = 900      # ms of silence that end the turn
early_after = 300      # ms of silence at which work may start
work = 500             # ms to prepare the first sound
print(final_after + work, max(final_after, early_after + work))
""",
        ["1400 900", "1400 800", "1400 1700", "900 800"], 0,
        "In the early plan, the sound may be ready before the bot is allowed to speak.",
        "Starting after the final decision costs 900 + 500 = 1,400 ms. Starting at 300 ms, the sound is ready at 800 "
        "ms, but the bot still waits for the 900 ms mark. The work is hidden inside the silence. The price: if the caller goes on, "
        "the prepared reply is thrown away.",
        question="A bot can prepare its reply early but must not speak before the turn is over. What does this print "
                 "(wait without and with the early start, in ms)?",
        topic="latency", level=3,
        diagram="""
0      300       800  900            1400
|--quiet-|--work--|....|-> speaks
|--------quiet---------|----work-----|-> speaks
"""),
    mcq("To save time, a bank's bot acts on partial text while the caller is still speaking. The partial text says "
        "'transfer to Anil', and a moment later the final text says 'transfer to Anita'. Which rule keeps most of the "
        "speed safely?",
        ["Look up details from partial text, but carry out actions only from final text",
         "Carry out the action from partial text, then reverse it if the text has changed",
         "Look up nothing before the final text, and answer each caller a little later",
         "Carry out the action from partial text if the same words were seen in it twice"], 0,
        "Which steps do no harm if the text turns out differently?",
        "Partial text is a guess that later sound may change. Reading account data early is harmless and hides the "
        "delay; a transfer cannot always be undone. Seeing the same partial twice does not make it final. A transfer "
        "should also be confirmed.",
        topic="latency", level=4,
        analogy="Loading a page when the mouse is over the link is fine; submitting the order form at that "
                "moment is not."),
    mcq("A voice bot's typical wait is 700 ms. But in 6% of turns it needs 4 seconds, because of a slow account lookup, "
        "and many callers hang up there. The lookup cannot be made faster this month. What helps most now?",
        ["On slow turns, say a short 'One moment, I am checking' while it runs",
         "On all turns, wait 4 seconds so that the delay is always the same",
         "On all turns, use a smaller model so that the typical wait is shorter",
         "On slow turns, answer from memory without waiting for the account"], 0,
        "What does the caller need to know during those four seconds?",
        "A spoken sign shows that the line is alive and that something is happening. A smaller model improves the 94% "
        "that are fine already, and answering without the data risks a wrong balance. Say nothing about the result "
        "before it is known.",
        topic="latency", level=4),
    # ---------------------------------------------------------------- ear-design
    mcq("Which spoken prompt is easiest for a caller to answer?",
        ["'On which day would you like to travel?'",
         "'Which day, which class and which seat?'",
         "'Tell me all the details of your journey.'",
         "'Day, or class? You can also say a seat.'"], 0,
        "How many things must the caller keep in mind?",
        "One clear question gives one expected answer, which also helps the recogniser. Several questions at once, or "
        "'all the details', leave the caller guessing what to say and in which order.",
        topic="ear-design", level=1),
    tf("A listener can go back to an option that was read out earlier as easily as a reader can.", False,
       "Where are the words after they have been spoken?",
       "Text stays on the screen; speech is gone at once and lives only in memory. That is why spoken lists must be "
       "short and why 'repeat' should always work.",
       topic="ear-design", level=1),
    out("""
number = "4082175936"
groups = [number[:3], number[3:6], number[6:]]
print(", ".join(groups))
""",
        ["408, 217, 5936", "408, 217, 593", "4082, 175, 936", "408, 2175, 936"], 0,
        "number[6:] has no end. How far does it go?",
        "Three, three and four digits. Short groups with a pause between them are easier to follow and to check than "
        "ten digits in one breath.",
        question="A bot reads a number back in groups, pausing at each comma. What does this print?",
        topic="ear-design", level=1,
        analogy="Nobody dictates a phone number in one breath; we pause and wait for a 'yes'."),
    mcq("A phone menu says 'Say address to change your address', then 'Say plan to change your plan', and so on. Many "
        "callers recognise the option they need, but by then they have forgotten which word to say. Which wording "
        "helps them most?",
        ["'To change your address, say address.'",
         "'Say address for any address change.'",
         "'Say address, billing or plan here.'",
         "'Address changes can be made here.'"], 0,
        "What have callers already heard by the time they know that the option is theirs?",
        "With the goal first, callers know that the option is theirs before the word to say arrives, and that word comes "
        "last, fresh in memory. The second and third wordings still give the word too early, and the last gives none.",
        topic="ear-design", level=2),
    tf("A chat answer that contains a table and two links works just as well when it is read aloud unchanged.", False,
       "What does a table sound like?",
       "Rows and columns have no sound, and a link becomes a string of characters that nobody can click. Say the one or two facts that "
       "matter in a sentence, and offer to send the rest as a message.",
       topic="ear-design", level=2),
    out("""
digit_right = 0.98                 # chance to hear one digit right
all_ten = digit_right ** 10        # each digit is independent
print(round(100 * all_ten), round(100 * digit_right))
""",
        ["82 98", "98 98", "20 98", "80 98"], 0,
        "Each further digit keeps 98% of what is left, not of the whole.",
        "0.98 to the power 10 is about 0.82, so nearly one in five ten-digit numbers has a mistake although each digit "
        "is 98% safe. Taking off 2 points ten times gives 80, a little too low. That is why numbers that matter are read back or typed on the keypad.",
        topic="ear-design", level=3),
    mcq("A caller orders 'fifteen' chairs, and the bot understands 'fifty'. Which way of checking makes the mistake "
        "easiest to notice?",
        ["'That is five zero, fifty chairs. Right?'",
         "'I have noted your number. Is it right?'",
         "'That is fifty chairs. Shall I go ahead?'",
         "'Did you say a number of chairs just now?'"], 0,
        "The two words were confused once. What would sound clearly different?",
        "'Fifteen' and 'fifty' sound alike in both directions, so the caller may miss a plain 'fifty'. The digits 'one "
        "five' and 'five zero' are much harder to mix up. Not saying the value at all hides the mistake.",
        topic="ear-design", level=3),
    out("""
def seconds(prompt, unclear_share, repair):
    return prompt + unclear_share * repair
long = seconds(prompt=6, unclear_share=0.2, repair=15)
short = seconds(prompt=2, unclear_share=0.6, repair=15)
print(round(long, 1), round(short, 1), short < long)
""",
        ["9.0 11.0 False", "9.0 11.0 True", "6.0 2.0 True", "18.0 10.2 True"], 0,
        "Add the average cost of the repairs to the time of the prompt.",
        "6 + 0.2 x 15 = 9 s and 2 + 0.6 x 15 = 11 s. The four seconds saved by the short prompt are lost again, "
        "because more callers do not know what to answer. Judge a prompt by the time until the task is done, not by "
        "its length.",
        question="A prompt was shortened from 6 to 2 seconds, but more callers then need a repair of 15 seconds. What "
                 "does this print?",
        topic="ear-design", level=4),
    mcq("Barge-in is on for the whole call. A company wants every caller to hear a short notice that the call is "
        "recorded, but many talk over it. Frequent callers also value being able to interrupt. Which change fits best?",
        ["Turn barge-in off for a short notice only, and leave it on elsewhere",
         "Turn barge-in off for the whole call, so that all callers hear it all",
         "Leave barge-in on, and speak the notice twice as fast at the start",
         "Leave barge-in on, and read the notice after the caller has hung up"], 0,
        "Which sentence must be heard, and how much of the call does it affect?",
        "Barge-in can be set for each prompt. A brief sentence that cannot be interrupted meets the aim and costs "
        "little. An objection spoken over it should still be caught and dealt with. A faster notice is harder to understand and can "
        "still be cut off.",
        topic="ear-design", level=4),
    # ---------------------------------------------------------------- voice-security
    mcq("What is a cloned voice?",
        ["Synthetic speech that imitates one real person",
         "A recording of a call that is stored two times",
         "A voice shared by two members of the same family",
         "Speech that was translated into another language"], 0,
        "Who said the words?",
        "A model that has heard samples of a person can produce new sentences in a similar voice, which the person never "
        "said. Used with consent it can help people who lost their voice; used without it, it can deceive.",
        topic="voice-security", level=1),
    tf("If a caller sounds exactly like your brother, that proves the caller is your brother.", False,
       "What would you need in order to be certain?",
       "A synthetic voice can sound very much like a real person. It is a clue, not a proof. Check in another way, for "
       "example by ringing him on the number that you already have.",
       topic="voice-security", level=1),
    mcq("Your manager's voice calls from an unknown number and asks you to pay a supplier at once, in secret. What is the "
        "safest next step?",
        ["End the call and ring the manager on a number you already know",
         "Ask the caller to say it again, and listen for a robotic sound",
         "Ask the caller for the manager's birthday, and pay if it is right",
         "Pay a small part now, and send the rest after the next meeting"], 0,
        "Which check does not depend on anything that the caller controls?",
        "Calling back on a known number reaches the real person, whoever was on the first call. Good copies need not "
        "sound robotic, and a birthday is easy to find. Urgency and secrecy are warning signs in themselves.",
        topic="voice-security", level=1),
    mcq("Why should a voice match alone never approve a payment?",
        ["A voice can be copied, and its owner cannot get a new one",
         "A voice match takes longer than the payment is allowed to",
         "A voice match works only if the caller reads out the PIN too",
         "A voice changes completely each time that a person speaks"], 0,
        "Compare it with a PIN that has become known to others.",
        "People speak in public all the time, so samples are easy to get, and a leaked voice cannot be replaced like a "
        "PIN. At most, a match is one signal beside something the caller holds, such as a signed-in phone.",
        topic="voice-security", level=2,
        analogy="Using your voice as the only key is like having your key's shape printed on your visiting card."),
    tf("A recording that is kept only to improve recognition can still reveal more than the words that were said.", True,
       "What else do you notice when you listen to a call?",
       "A voice hints at identity, age, mood and health, and the background may include other people who never agreed. "
       "So keep few recordings, for a stated time, with limited access.",
       topic="voice-security", level=2),
    out("""
import re
transcript = "card 4412 pin four two"
print(re.sub(r"\\d", "#", transcript))
""",
        ["card #### pin four two", "card #### pin #### ###", "card # pin four two", "card #### pin # #"], 0,
        "\\d stands for one digit character. Which parts of the text consist of digit characters?",
        "Each of the four digits is replaced, but 'four two' is made of letters and stays readable. Speech transcripts "
        "often hold numbers as words, so masking must handle both forms, and the audio needs masking as well.",
        topic="voice-security", level=2),
    out("""
genuine, impostors = 100_000, 50   # callers per month
false_alarms = genuine * 2 // 100  # 2% of genuine callers
caught = impostors * 90 // 100     # 90% of impostors
share = caught / (caught + false_alarms)
print(false_alarms, caught, round(100 * share))
""",
        ["2000 45 2", "2000 45 90", "2000 45 98", "1000 45 4"], 0,
        "Of all callers who are flagged, how many are impostors?",
        "45 of 2,045 flagged callers are impostors: about 2%. When fraud is rare, even a good check mostly stops honest "
        "people. So a flag should lead to another check and not to an accusation or a blocked account.",
        question="A voice check flags suspicious callers. What does this print (false alarms, impostors caught, and the "
                 "percentage of flags that are impostors)?",
        topic="voice-security", level=3),
    mcq("A voice check asks callers to repeat a random phrase that is new each time. Which attack does this stop, and "
        "which can still succeed?",
        ["It stops old recordings; a voice cloned live can still pass",
         "It stops cloned voices; an old recording can still get past it",
         "It stops both of them; only a person who sounds alike can pass",
         "It stops neither of them; the phrase only slows the caller down"], 0,
        "Was each kind of sound made before or after the phrase was chosen?",
        "A recording made earlier does not contain today's phrase. A synthesiser with the copied voice can say any "
        "sentence on demand. The phrase raises the bar, but it cannot be the only check.",
        topic="voice-security", level=3),
    mcq("A customer asks by voice for 50,000 rupees to be sent to a new payee. Which way to approve it protects the "
        "customer best and still lets the request start by voice?",
        ["A yes in the signed-in app, which shows the payee and the amount",
         "A yes on the call, after the bot has read out payee and amount",
         "A second voice match on the call, with a stricter threshold set",
         "A question on the call about the customer's town and date of birth"], 0,
        "Which option asks for something that a voice on the line cannot supply?",
        "The app proves possession of a registered device and shows exactly what is approved. Everything on the call "
        "can come from a copied voice, and towns and birthdays are not secrets.",
        topic="voice-security", level=3,
        diagram="""
call:  "send 50,000 to R. Das"  --> request only
app:   signed in | R. Das | 50,000 | [Approve] [Reject]
                                        |
                                   money moves
"""),
    mcq("A company wants a synthetic copy of an employee's voice for its phone menu. Which arrangement respects the "
        "employee best?",
        ["Written consent for named uses, with a right to end them later",
         "A notice after the launch, with a copy of the finished recordings",
         "No consent, as the company owns the recordings of its meetings",
         "A general consent to any use, given on the first day of the job"], 0,
        "What would you want to know, and be able to stop, if it were your voice?",
        "A voice identifies a person. Consent has to be informed, limited to stated purposes and possible to withdraw; "
        "the model and the samples need tight access. Owning a recording does not settle how a person's voice may be "
        "used.",
        topic="voice-security", level=3),
    mcq("A detector of synthetic speech is right 99% of the time on a test set made with five known generators. On real "
        "calls it misses many fakes. How should the bank use it?",
        ["As one warning sign, tested again on new fakes, beside a check that needs no voice",
         "As the only check, once its threshold has been set again on the same five generators",
         "As the only check for large payments, where a mistake would cost the bank the most",
         "Not at all, since a detector that ever misses a fake adds nothing to the other checks"], 0,
        "What do the five generators have in common that the next one will not?",
        "Such detectors tend to learn traces of the generators they have seen, and phone lines blur those traces. "
        "Results on new generators over real lines are what counts. It still adds some evidence, but safety must not "
        "rest on it.",
        topic="voice-security", level=4),
    mcq("A bank asks callers for a one-time code from a text message. The message reads: 'Your code is 481920'. Fraudsters "
        "ring customers, pretend to be the bank and get the code read out. Which change attacks the cause?",
        ["Show payee and amount, and let the customer approve on the phone's screen",
         "Make the code ten digits long, and let it expire after five minutes",
         "Ask for the code twice in one call, and compare the voice both times",
         "Send the code by voice call, and have a familiar voice read it out"], 0,
        "What does the customer know about the payment at the moment of giving the code?",
        "A bare code can be passed on without knowing what it approves. When the approval names the payee and amount and "
        "there is no code to read out, the customer can notice the fraud. People can still be talked into approving, so "
        "a warning on the screen helps too. A longer code is read out just the same.",
        topic="voice-security", level=4,
        analogy="Signing a blank cheque, compared with signing one on which the name and the amount are already "
                "filled in."),
]
