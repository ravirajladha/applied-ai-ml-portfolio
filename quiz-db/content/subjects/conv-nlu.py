from helpers import mcq, tf, out, fill, lesson

SUBJECT = "conv-nlu"

TOPICS = [
    ("intents", "Intents and how to cut them"),
    ("slots", "Slots and entity values"),
    ("training-phrases", "Training phrases"),
    ("joint-models", "Joint intent-and-slot models"),
    ("thresholds", "Confidence: accept, ask or fall back"),
    ("out-of-scope", "Out-of-scope requests"),
    ("normalising", "Normalising and checking values"),
    ("multi-intent", "Several requests in one message"),
    ("noisy-input", "Code-mixed, misspelt and noisy input"),
    ("improving", "Improving from logs"),
]

LESSONS = {
    "intents": lesson(
        "People ask for the same thing in hundreds of ways. An assistant can only do a limited set of things, so "
        "its first job is to decide which of them is wanted.",
        ["An intent is the goal behind a message, chosen from a fixed list such as `track_order` or `pay_bill`. "
         "Messages with different words can share one intent.",
         "Give two messages different intents when the assistant must handle them differently.",
         "An intent that covers several kinds of handling is too broad: knowing the label does not tell the "
         "assistant what to do.",
         "If two intents differ only in a value, such as a city, they are too fine. Keep one intent and store the "
         "value as a detail, called a slot.",
         "Two intents overlap when people cannot agree which one fits a message. A model trained on such labels "
         "will mix them up too."],
        example="""
message                          intent
"when does my gas bill fall due" bill_due_date
"last day to pay for gas?"       bill_due_date
"pay my gas bill"                pay_bill

too fine:   pay_gas_bill, pay_water_bill, pay_phone_bill
better:     pay_bill  +  slot bill_type
""",
        lang="text",
        trap="Making a new intent for every value. The list grows with every product and place, and each intent "
             "is left with only a few examples to learn from."),
    "slots": lesson(
        "Knowing that someone wants to send a parcel is not enough. The assistant also needs to know where to, how "
        "heavy, and when. Those details are slots.",
        ["A slot is a named detail that the action needs, such as `weight` or `drop_city`. The words that fill it "
         "in one message are its value.",
         "Some slots take a value from a known list, such as a cabin class. Others are open: a name or a note can "
         "be any text, so no list can cover them.",
         "One type of value can serve several slots. Two cities in a message may be the pickup and the drop, and "
         "nearby words such as `from` tell them apart.",
         "A slot the user did not mention is empty. If the system fills in a default, it should record that the "
         "user did not say it."],
        example="""
"send 3 kg from surat to nagpur"

intent   send_parcel
weight   3 kg
pickup   surat       the word before it is "from"
drop     nagpur      the word before it is "to"
day      (empty)     the user did not say
""",
        lang="text",
        trap="Reading values off a list without looking at the words around them. Both cities are found, and "
             "nobody knows which one is the pickup."),
    "training-phrases": lesson(
        "A model learns an intent from example messages, called training phrases. Which examples you pick matters "
        "more than how many.",
        ["Good phrases vary: questions, commands, single words, long stories, polite and annoyed. Copies of one "
         "sentence add almost nothing.",
         "Real user messages are the best source. Phrases invented by the team tend to be longer and tidier than "
         "what users type.",
         "A template such as `recharge {number}` with many numbers filled in makes many phrases but only one "
         "wording.",
         "Keep all phrases from one template on the same side of the train and test split. Otherwise the test "
         "contains near-copies of the training data.",
         "If one intent has far more phrases than the others, a model can score well by favouring it. Look at each "
         "intent on its own."],
        example="""
templates = ["recharge {}", "top up {} please"]
numbers = ["my phone", "dad's phone", "the tablet"]
phrases = [t.format(n) for t in templates for n in numbers]
print(len(phrases))      # 6
print(len(templates))    # 2
print(phrases[0])        # recharge my phone
print(phrases[1])        # recharge dad's phone
""",
        trap="Splitting template-made phrases at random. The model has already met each test sentence with another "
             "value in it, so the score says nothing about new wordings."),
    "joint-models": lesson(
        "Finding the intent and finding the slots are two views of the same sentence. A joint model does both in "
        "one reading.",
        ["A joint model turns the words into vectors once, in a shared part called the encoder. Two small output "
         "layers, called heads, then use those vectors.",
         "The intent head gives one answer per message. The slot head gives one label per word, with `O` for words "
         "that belong to no slot.",
         "Each task gives hints for the other: a song title in the sentence makes a music intent more likely, and "
         "the other way round.",
         "Training adds the two losses, often with a weight that says how much the slot part counts.",
         "The assistant acts correctly only if the intent and all slots are right, so report that whole-message "
         "rate as well."],
        example="""
words:   play   some   ilaiyaraaja   songs
slots:   O      O      artist        O       one per word
intent:  play_music                          one per message

loss = intent loss + 0.5 x slot loss
     = 0.6         + 0.5 x 1.0        = 1.1
""",
        lang="text",
        trap="Assuming that one model cannot contradict itself. The heads choose separately, so the pair can be "
             "impossible, such as a music intent with a `drop_city` slot."),
    "thresholds": lesson(
        "A model always has a best guess. The assistant must decide what to do with it: act, ask the user, or admit "
        "that it did not understand.",
        ["The confidence is the model's score for its best intent. A score of 0.9 is a strong guess and can still "
         "be wrong.",
         "Accept means act on the guess. Ask means check with the user. A fallback is the reply used when no guess "
         "is good enough, such as offering a menu.",
         "Choose the action with the lowest expected cost. The expected cost of acting is the chance of being "
         "wrong times what a wrong action costs.",
         "Risky actions such as paying money need a higher bar than harmless ones such as showing the weather.",
         "If the two best intents have close scores, a question that names both settles it faster than asking the "
         "user to repeat."],
        example="""
confidence = 0.75
wrong_action = 12        # cost of doing the wrong thing
question = 2             # cost of asking first
act = (1 - confidence) * wrong_action
print(act)                                 # 3.0
print("ask" if question < act else "act")  # ask
""",
        trap="Using scores as chances without checking. If the model is right only 70% of the time when it says "
             "0.9, the cost of acting worked out from 0.9 is too low."),
    "out-of-scope": lesson(
        "Users ask for things an assistant was never built to do. Doing the wrong thing with confidence is worse "
        "than saying so.",
        ["A request is out of scope when it matches none of the intents that the assistant supports. It may be "
         "clear, polite and perfectly spelt.",
         "Requests far from the domain are the easy ones. Near misses share words with a supported intent and are "
         "much harder to notice.",
         "One defence is a minimum score: if nothing matches well enough, decline. A higher bar catches more "
         "out-of-scope messages and also turns away more good ones.",
         "Another defence is an `other` class trained on out-of-scope examples. It covers what it has seen; new "
         "kinds of request can still slip through.",
         "Users often ask for things that belong to the business and that the assistant cannot do. They deserve an "
         "honest reply and a pointer to who can help."],
        example="""
train-ticket assistant supports: book, cancel, status

"cancel my 12 June ticket"         supported
"tell me a joke"                   out of scope, far
"cancel my hotel in Agra"          out of scope, near miss
"can I carry a cycle on board?"    train topic, unsupported
""",
        lang="text",
        trap="Testing only with supported requests. Such a test can show a very high score for an assistant that "
             "never declines anything."),
    "normalising": lesson(
        "Users write one value in many ways: `6 pm`, `18:00`, `six in the evening`. Software needs one form, and it "
        "needs to know that the value makes sense.",
        ["Normalising turns the user's words into one standard form, such as a number, an ISO date "
         "(year-month-day) or one agreed name per option.",
         "Indian amounts use lakh (100,000) and crore (10,000,000). The unit has to be multiplied in, and the "
         "result stored as a number, not as text.",
         "Relative times such as `in 2 days` are counted from the moment the user sent the message, in the user's "
         "time zone.",
         "Some forms are ambiguous: in 05/06/2026, countries differ on which number is the month. Do not guess: "
         "ask whether `5 June` is meant.",
         "Check after converting: does the date exist, is it in the future, is the amount within limits? Keep the "
         "raw words next to the value."],
        example="""
from datetime import date, timedelta
sent = date(2026, 6, 29)                # when it was typed
print(sent + timedelta(days=2))         # 2026-07-01
print(round(0.75 * 100_000))            # 75000
names = {"2nd ac": "2A", "two tier ac": "2A"}
print(names["two tier ac"])             # 2A
""",
        trap="Joining text instead of adding numbers. `\"10\" + \"5\"` is `\"105\"`, so a value read from a message "
             "must be converted before any sum."),
    "multi-intent": lesson(
        "People do not send one request per message. `Turn off the fan and lock the door` is two jobs, and an "
        "assistant that hears only one has failed half of it.",
        ["A model that returns a single intent can serve one request per message at most. The rest is lost, often "
         "without any sign to the user.",
         "One way out is to split the message and handle each part. The word `and` is a weak signal, because it "
         "also joins names and lists.",
         "One request can also carry several values of one slot, so a slot may need to hold a list.",
         "Each value must be tied to the request it belongs to. A bag of intents and a bag of values is not "
         "enough.",
         "Order can matter: if the second request depends on the first, run them in the order given."],
        example="""
message = "turn off the fan and lock the door"
print(message.split(" and "))
# ['turn off the fan', 'lock the door']
message = "order bread and butter"
print(message.split(" and "))
# ['order bread', 'butter']
""",
        trap="Splitting at every `and`. The second message above is one order with two items, and the part "
             "`butter` has lost its verb."),
    "noisy-input": lesson(
        "Real messages are typed on a phone, in a hurry, in two languages at once. An assistant that understands "
        "only tidy sentences fails most real users.",
        ["Code-mixed text uses two languages in one message, such as `mera refund kab aayega` (when will my refund "
         "come).",
         "Safe cleaning keeps the meaning: lower-casing, trimming spaces, shortening letters repeated for effect.",
         "Correcting spelling can do harm. A name or a product code that is not in the dictionary may be changed "
         "into another real word.",
         "Hindi written in Latin letters has no single spelling, so one word turns up in several forms. Collect the "
         "forms from real messages.",
         "Unknown words are not useless words. A short word such as `mat` (do not) or `nahi` (not) can reverse the "
         "request."],
        example="""
import re
text = "  Refund KAB aayega???  "    # when will it come?
text = text.strip().lower()
text = re.sub(r"\\?+", "?", text)
print(text)                          # refund kab aayega?
""",
        trap="Deleting every word that is not in the English vocabulary. What remains may look like a clean request "
             "and mean the opposite."),
    "improving": lesson(
        "An assistant meets its real test after launch. The log of what people typed shows what to add, what to "
        "relabel and what to leave alone.",
        ["Fallbacks are messages the assistant declined. Group them by topic: a large group is a missing intent or "
         "a wording it has not learned.",
         "Confident mistakes never reach the fallback list. Find them by reading a random sample of accepted "
         "messages, and by watching for users who ask again.",
         "Label the messages the model is unsure about first. A small margin, the gap between its two best scores, "
         "is a common sign.",
         "Compare confusions as a share of each intent's messages, not as raw counts.",
         "Messages picked because they are hard are good for training. They cannot tell you how the assistant does "
         "on ordinary traffic."],
        example="""
log = {"where is my cab": (0.48, 0.41),   # two best scores
       "cab late again": (0.66, 0.12),
       "driver no": (0.35, 0.32)}
for text, (first, second) in log.items():
    print(text, round(first - second, 2))
# where is my cab 0.07
# cab late again 0.54
# driver no 0.03
""",
        trap="Being proud of a low fallback rate. An assistant that accepts every guess never falls back, and turns "
             "every misunderstanding into a wrong action."),
}

QUESTIONS = [
    # --- intents
    mcq("In a chat or voice assistant, what is an intent?",
        ["The goal of a message, picked from a list the assistant can handle",
         "The most important word in a message, once common words are removed",
         "The mood of the person writing, such as calm, happy or annoyed",
         "The reply that the assistant has prepared for a certain message"], 0,
        "Think about what the user is trying to get done.",
        "`Where is my parcel?` and `has it shipped yet?` have the same goal, so both get an intent such as `track_order`. The assistant then runs whatever it does for that intent.",
        analogy="An intent is like a route in a web app: many different requests may arrive, and the route decides which handler runs.",
        topic="intents", level=1),
    mcq("An assistant for a phone company groups messages by goal. Which two messages should get the same intent?",
        ["`how much data do I have left` and `is my internet data nearly used up`",
         "`how much data do I have left` and `how much does a data pack cost`",
         "`stop my internet pack` and `is my internet data nearly used up`",
         "`recharge my number today` and `change my number to a new one`"], 0,
        "Ignore shared words and compare what each person wants to find out or do.",
        "Both ask about the remaining data, though they share hardly any words. The other pairs share words but want different things: a balance and a price, a cancellation and a balance, a payment and a new number.",
        topic="intents", level=1),
    tf("Two messages that have no word in common can still have the same intent.",
       True,
       "Try to say `cancel my booking` in completely different words.",
       "`cancel my booking` and `I won't be coming, drop it` want the same thing. An intent is about the goal, so the examples of one intent should cover many wordings.",
       topic="intents", level=1),
    mcq("A bank assistant has one intent, `account_help`. It covers forgotten passwords, a change of address and closing an account, and each of these needs a different set of steps. What is wrong with this intent?",
        ["It is too broad: the label does not say which steps to run",
         "It is too fine: every wording of a request has its own label",
         "It is too long: intent names should be made of a single word",
         "It is too rare: few customers ever ask about their accounts"], 0,
        "The model gets the label right. What does the assistant do next?",
        "Even a perfect classifier is no use here, because three different procedures hide behind one label. Splitting it by the steps needed gives labels the assistant can act on.",
        diagram="""
account_help --+--> reset the password?
               +--> change the address?
               +--> close the account?
""",
        topic="intents", level=2),
    mcq("A travel assistant has the intents `book_bus_pune`, `book_bus_nashik`, `book_bus_surat` and 40 more like them. The steps are the same for every city. What is the better design?",
        ["One intent `book_bus`, with the city kept as a separate detail",
         "One intent `travel`, covering bookings, refunds and timetables",
         "One intent per city, with more example messages for each city",
         "One intent per state, with a list of its cities in the name"], 0,
        "What changes in the steps when the city changes?",
        "Only a value changes, so the city belongs in a slot. All example messages then teach one intent, and a new city needs a new list entry instead of a new class. `travel` goes too far the other way: the steps would differ inside it.",
        topic="intents", level=2),
    fill("An assistant has 4 actions (book, cancel, change, status) and one intent for every pair of action and city, for 15 cities. The city is then moved into a slot, leaving one intent per action. The number of intents falls by ____ (a whole number).",
         "56",
         "Count the intents before and after, then subtract.",
         "Before: 4 x 15 = 60 intents. After: 4. The drop is 56. The number of cities no longer affects the number of intents, and each intent gets the examples of all cities.",
         topic="intents", level=2),
    mcq("An intent called `complaint` gets 25% of all messages, and every one is sent to a person. The team wants to split it into intents the assistant can handle itself. What is the best basis for the split?",
        ["Read a sample and group the messages by the handling they need",
         "Split the messages by length, so each new intent has a similar size",
         "Cluster the messages by shared words and use each cluster as an intent",
         "Split the messages by how angry they sound, from mild to very strong"], 0,
        "An intent is useful when knowing it tells the assistant what to do.",
        "Late parcel, broken item and wrong bill need different steps, so they are useful intents. Word clusters are a helpful first look, but they often follow the wording or the product instead of the handling, so someone has to read them.",
        topic="intents", level=3),
    out("""import numpy as np
# rows: true intent, columns: predicted; order A, B, C
cm = np.array([[25, 15,  0],
               [10, 28,  2],
               [ 1,  2, 17]])
before = np.trace(cm) / cm.sum()
merged = cm[:2, :2].sum() + cm[2, 2]     # A and B become one intent
print(before, merged / cm.sum())""",
        ["0.7 0.95", "0.7 0.7", "0.7 0.78", "0.53 0.95"], 0,
        "After the merge, a message of A predicted as B is no longer an error.",
        "Before: (25 + 28 + 17) / 100 = 0.7. After: 25 + 15 + 10 + 28 = 78, plus 17, is 95 out of 100. The model did not get better; the question got easier. The merge is a real gain only if A and B lead to the same action.",
        analogy="Counting `close enough` as a hit raises the score without improving the aim.",
        topic="intents", level=3),
    mcq("A shop has the intents `cancel_order` (not yet sent) and `return_order` (already delivered). Messages such as `I don't want these shoes any more` are labelled at random between the two, and more examples do not help. The assistant can look up the user's order and see whether it was delivered. What is the best repair?",
        ["Use one intent for `do not want it`, and let the order's status choose the steps",
         "Keep both intents, and have three people vote on the label of each such message",
         "Keep both intents, and train a larger model on a longer list of such messages",
         "Use one intent for `do not want it`, and always start with the return steps"], 0,
        "Could a careful person tell the two apart from the text alone?",
        "The missing fact is whether the shoes have been delivered. It is in the order record, not in the words, so neither voting nor a larger model can recover it. Merge what the text cannot separate, then branch on data the system already has.",
        diagram="""
message --> do_not_want --> look up the order
                              |
              not yet sent ---+--- delivered
              cancel steps         return steps
""",
        topic="intents", level=4),
    # --- slots
    mcq("A slot is a detail that an action needs, and its value is what the user gave for it. For the message `get me a cab to the airport at 6 am`, which reading is right?",
        ["Intent: book_cab. Slots: drop = airport, time = 6 am",
         "Intent: airport. Slots: vehicle = cab, time = 6 am",
         "Intent: book_cab_airport_6am. Slots: none are needed",
         "Intent: 6 am. Slots: action = book, drop = airport"], 0,
        "Which part would stay the same for another passenger with another trip?",
        "The goal, booking a cab, is the intent. The place and the time change from trip to trip, so they are slot values.",
        analogy="The intent is the name of a function and the slots are its parameters: book_cab(drop=\"airport\", time=\"6 am\").",
        topic="slots", level=1),
    out("""cities = {"pune", "goa", "kochi"}
message = "is there a bus from pune to goa tonight"
found = [w for w in message.split() if w in cities]
print(found)""",
        ["['pune', 'goa']", "['pune', 'goa', 'kochi']", "['goa']", "['from', 'to']"], 0,
        "The loop walks through the words of the message, not through the list of cities.",
        "Two words of the message are in the set of known cities, and they come out in the order of the message. `kochi` is a known city, but the user never said it.",
        topic="slots", level=1),
    fill("An assistant's `play_music` intent has four slots: artist, number_of_songs, room and start_time. The message is `play three songs by Shreya Ghoshal in the kitchen`. The number of slots that this message fills is ____ (a whole number).",
         "3",
         "Go through the four slots one at a time and look for a value.",
         "artist = Shreya Ghoshal (two words, one value), number_of_songs = three, room = kitchen. Nothing is said about the start time, so that slot stays empty.",
         topic="slots", level=1),
    out("""message = "to goa from pune on monday"
role = {"from": "origin", "to": "destination", "on": "day"}
words = message.split()
slots = {}
for before, word in zip(words, words[1:]):
    if before in role:
        slots[role[before]] = word
print(slots["origin"], slots["destination"])""",
        ["pune goa", "goa pune", "from to", "goa monday"], 0,
        "Each slot is chosen by the word that stands just before the value.",
        "`goa` follows `to`, so it is the destination, and `pune` follows `from`, so it is the origin. A rule that takes the first city as the origin would send this traveller the wrong way.",
        topic="slots", level=2),
    mcq("A messaging assistant has the intent `send_message` with the slots `contact` and `message_text`. The user says `tell Asha I will be late because of the rain`. Why can `message_text` not be found with a list of allowed values?",
        ["It can be any text, so the model must mark where it starts and ends",
         "It is too long, since a list of values may only hold single words",
         "It belongs to the intent, so it should not be a slot in the first place",
         "It has no fixed type, so the assistant must ask for it every time"], 0,
        "How many different things could a person want to say to Asha?",
        "A cabin class has a handful of values and a list works. A free-text slot has endless values, so the extractor has to find the span from the words around it: here, all that follows the contact's name.",
        topic="slots", level=2),
    tf("Within one intent, two different slots may take values of the same type, such as two dates.",
       True,
       "Think of a hotel stay.",
       "Check-in and check-out are both dates. The type says what a value looks like, the slot says what part it plays, so finding `a date` is only half the work.",
       topic="slots", level=2),
    out("""menu = ["tea", "steak"]
message = "one steak please"
in_text = [item for item in menu if item in message]
words = message.split()
in_words = [item for item in menu if item in words]
print(in_text, in_words)""",
        ["['tea', 'steak'] ['steak']", "['steak'] ['steak']",
         "['tea', 'steak'] ['tea', 'steak']", "['steak'] ['tea', 'steak']"], 0,
        "`in` on a piece of text looks for a run of letters; `in` on a list compares whole items.",
        "The letters t-e-a stand inside `steak`, so the search in the text finds a tea that nobody ordered. Comparing whole words finds only the steak. An item of two words, such as `green tea`, then has to be compared with pairs of neighbouring words.",
        diagram="""
text search:   one s[tea]k please     finds tea
word search:   [one] [steak] [please]  finds steak only
""",
        topic="slots", level=3),
    mcq("In a train-booking assistant, code fills the `date` slot with the date of sending whenever the user gives none. Later steps show only the final slots. Users complain about tickets for the wrong day. What is the core mistake?",
        ["A guessed value is stored as though the user had stated it",
         "A date slot is optional, so it should have been left out",
         "The default should be the next day, which is more common",
         "The date should be part of the intent instead of a slot"], 0,
        "Compare what the user said with what the later steps believe.",
        "Once the default sits in the slot, nothing downstream can see that it was a guess, so nobody checks it. Keep the slot empty or mark the value as assumed; then a later step can ask or show it for approval. Another default would just be wrong for other users.",
        analogy="Like a database column that turns NULL into 0: afterwards `unknown` and `zero` look the same.",
        topic="slots", level=3),
    mcq("A user tells a clinic assistant `any day this week except Friday`. The extractor correctly finds one weekday and stores `day = Friday`. The assistant offers Friday. What has to change?",
        ["The slot must be able to hold an exclusion, not only a chosen day",
         "The extractor must be trained on more messages that name a Friday",
         "The confidence needed to accept a weekday should be set much higher",
         "The word `except` should be removed before the slots are extracted"], 0,
        "Write down the right slot content for this message, using the present format.",
        "In the present format there is no way to write `not Friday`, so even a perfect extractor must lose the meaning. The representation needs an operator, such as day != Friday, and training labels that use it. Removing `except` deletes the only clue.",
        diagram="""
said:     Mon  Tue  Wed  Thu  Sat  Sun    not Fri
stored:   day = Friday
needed:   day != Friday
""",
        topic="slots", level=4),
    # --- training-phrases
    mcq("Training phrases are the example messages that teach a model one intent. Which three phrases teach `check_balance` best?",
        ["`balance?` / `how much money is left` / `what's the total in my account`",
         "`check my balance` / `check my balance please` / `please check my balance`",
         "`check my balance` / `block my debit card` / `find an ATM near my office`",
         "`check balance 1` / `check balance 2` / `check balance number 3 for me`"], 0,
        "Users will not all phrase it the way you would.",
        "Three different wordings of one goal show the model what may vary. The second set is nearly one sentence three times, the third mixes three goals under one label, and the fourth varies only a number.",
        topic="training-phrases", level=1),
    tf("Fifty copies of one sentence teach a model as much about an intent as fifty different wordings of it.",
       False,
       "What has the model seen after the second copy that it had not seen after the first?",
       "Copies repeat the same evidence. Different wordings show which words matter for the goal and which are chance, and that is what helps with messages the model has never seen.",
       analogy="Fifty copies of one unit test do not raise the coverage.",
       topic="training-phrases", level=1),
    out("""phrases = {"balance": 300, "loan": 80, "block_card": 20}
largest = max(phrases, key=phrases.get)
print(largest, phrases[largest] / sum(phrases.values()))""",
        ["balance 0.75", "balance 300.0", "balance 0.33", "block_card 0.05"], 0,
        "The last number is a share of all the phrases.",
        "300 of the 400 phrases are `balance`. On a test set with the same mix, a model that always answers `balance` is right 75% of the time, so an overall score near that means very little.",
        topic="training-phrases", level=1),
    mcq("A team writes 30 sentence templates such as `any trains to {city} today`, fills each with 40 cities, and splits the 1,200 phrases at random into training and test sets. The model scores 99% on the test set. Why is this no evidence that it will do well with users?",
        ["Nearly every test phrase has a twin from its template in the training set",
         "A test set should be larger than the training set to give a stable score",
         "The city names should have been left out of the training phrases entirely",
         "Scores close to 100% are caused by errors in the labels of the test set"], 0,
        "Pick a test phrase and ask what the training set contains.",
        "The test repeats known wordings with another city, so it measures memory. Users bring wordings that no template has. Test on real messages, or at least on templates that were kept out of training.",
        topic="training-phrases", level=2),
    fill("To collect phrases for a `weather` intent, someone writes 8 templates and fills each one with 25 city names, giving 200 phrases. Apart from the city name, the number of different wordings that the model sees is ____ (a whole number).",
         "8",
         "Cross out the city in every phrase and count what is still different.",
         "Each template is one wording, however many cities go into it. The 200 phrases help the model learn where a city can stand, but for the intent they are 8 examples.",
         topic="training-phrases", level=2),
    mcq("Three engineers wrote all the training phrases for a bank assistant, in full and polite sentences. Real messages look like `bal?` and `card not wrking`. Which source of new phrases will help most?",
        ["Real user messages, with personal details removed, then labelled",
         "More sentences by the same engineers, written with greater care",
         "The bank's website text, cut up into sentences and then labelled",
         "The present phrases, reworded into longer and more formal English"], 0,
        "The training data should look like the messages that will arrive.",
        "The model meets short, misspelt messages and has never seen one. Real messages bring the right length, words and mistakes. The other sources add more of the tidy style it already knows.",
        topic="training-phrases", level=2),
    out("""phrases = [(t, city) for t in range(10) for city in range(20)]
def seen_share(test):
    held_out = set(test)
    train = [p for p in phrases if p not in held_out]
    templates = {t for t, city in train}
    return sum(t in templates for t, city in test) / len(test)
print(seen_share(phrases[::5]))                  # every 5th phrase
print(seen_share([p for p in phrases if p[0] >= 8]))""",
        ["1.0\n0.0", "0.2\n0.0", "1.0\n0.2", "0.8\n0.2"], 0,
        "For each test phrase, ask whether its template is also used in training.",
        "Every 5th phrase takes 4 of the 20 cities from every template, so each template is still in training: share 1.0. Holding out templates 8 and 9 as a whole leaves nothing of them in training: share 0.0. Only the second split tests new wordings.",
        diagram="""
split by phrase       split by template
t0  xTTTT xTTTT ...   t0..t7   all train
t1  xTTTT xTTTT ...   t8, t9   all test
(T = train, x = test)
""",
        topic="training-phrases", level=3),
    mcq("For a support assistant, the phrases for `complaint` were copied from emails and nearly all end in `Regards`. The other intents came from chat. The test set was built the same way and the score is high. In live chat, most complaints are missed. What happened?",
        ["The model learned the email sign-off as the sign of a complaint",
         "The model needs more complaints, copied from the same mailbox",
         "The chat window cut off the ends of the longer live complaints",
         "The intent `complaint` is too rare in live chat to be detected"], 0,
        "What separates the complaint phrases from all others, apart from their meaning?",
        "`Regards` predicts the label perfectly in this data, so the model can lean on it, and the test set shares the flaw. Live chat has no sign-off. Each intent should be collected from the same mix of channels.",
        topic="training-phrases", level=3),
    out("""# a model trained on equal numbers of phrases per intent
score = {"balance": 0.4, "block_card": 0.6}
live = {"balance": 0.95, "block_card": 0.05}    # share of real traffic
weighted = {k: score[k] * live[k] for k in score}
total = sum(weighted.values())
best = max(weighted, key=weighted.get)
print(best, round(weighted[best] / total, 2))""",
        ["balance 0.93", "block_card 0.6", "balance 0.38", "block_card 0.07"], 0,
        "Multiply each score by the intent's share of live traffic, then rescale so that they sum to 1.",
        "0.4 x 0.95 = 0.38 and 0.6 x 0.05 = 0.03, and 0.38 / 0.41 = 0.93. Balanced training treats both intents as equally common, so the rare one is predicted too often. The correction is Bayes' rule with the live shares. It needs calibrated scores, and messages within an intent that look the same in both mixes.",
        question="A model's scores are well calibrated for a mix with equal numbers of each intent: of the messages it gives 0.6, 60% have that intent. Live traffic has another mix. What does this print?",
        topic="training-phrases", level=4),
    # --- joint-models
    mcq("A joint intent-and-slot model reads the message `wake me at seven` once. What does it return?",
        ["One intent for the message and one slot label for each word",
         "One intent for each word and one slot label for the message",
         "One reply to the user, with the time written as a number",
         "One list of similar messages, each with an intent attached"], 0,
        "Two questions are answered: what is wanted, and which words are details?",
        "The intent, such as `set_alarm`, belongs to the whole message. The slot labels go word by word: `seven` is a time, and the other words belong to no slot.",
        diagram="""
wake  me  at  seven        whole message
 O    O   O   time         set_alarm
""",
        topic="joint-models", level=1),
    tf("To train a joint model in the usual way, each training message needs an intent label and also a slot label for every word.",
       True,
       "The model gives two kinds of answer. What does it compare each of them with?",
       "Each output learns from its own right answers. Marking the words takes far longer than naming the intent, which is why slot labels are often the scarce part. A message with only an intent label can still train the intent part.",
       topic="joint-models", level=1),
    out("""import torch
from torch import nn
words = torch.zeros(2, 6, 16)      # 2 messages, 6 words, 16 numbers per word
intent_head = nn.Linear(16, 5)     # 5 intents
slot_head = nn.Linear(16, 9)       # 9 slot labels
message = words.mean(dim=1)        # one vector per message
print(tuple(intent_head(message).shape), tuple(slot_head(words).shape))""",
        ["(2, 5) (2, 6, 9)", "(2, 6, 5) (2, 6, 9)", "(2, 5) (2, 9)", "(6, 5) (2, 6, 9)"], 0,
        "mean(dim=1) removes the word axis; a linear layer changes only the last axis.",
        "The average over the words leaves one vector per message, so the intent scores are 2 x 5. The slot head runs on every word, so its scores are 2 x 6 x 9: nine label scores for each word.",
        topic="joint-models", level=2),
    mcq("Why can training one model on intents and slots together work better than training two separate models on the same few hundred messages?",
        ["The tasks share clues, so what helps one can help the other",
         "The message is read twice, so slips in one pass are repaired",
         "The slot labels are no longer needed once the intent is known",
         "The model can skip the words that carry no slot at all"], 0,
        "If you already know that a sentence contains a song title, what might the intent be?",
        "A dish name points to ordering food, and a food order points to a dish and a quantity. The shared part learns from the labels of both tasks, which matters most when data is scarce. It is a tendency, not a guarantee, so compare it with separate models.",
        topic="joint-models", level=2),
    fill("A joint model is trained on: total loss = intent loss + 2 x slot loss. For one batch the intent loss is 0.4 and the slot loss is 0.9. The total loss is ____ (a decimal with one place).",
         "2.2",
         "Apply the weight to the slot loss first.",
         "2 x 0.9 = 1.8, and 1.8 + 0.4 = 2.2. The weight decides how much a slot mistake counts against an intent mistake, and it is tuned like any other setting.",
         topic="joint-models", level=2),
    out("""# per message: intent right?, number of wrong slots
results = [(True, 0), (True, 1), (False, 0), (True, 0),
           (True, 2), (True, 0), (True, 0), (False, 1)]
n = len(results)
intent_ok = sum(ok for ok, wrong in results) / n
slots_ok = sum(wrong == 0 for ok, wrong in results) / n
both = sum(ok and wrong == 0 for ok, wrong in results) / n
print(intent_ok, slots_ok, both)""",
        ["0.75 0.625 0.5", "0.75 0.625 0.625", "0.75 0.5 0.5", "0.625 0.75 0.5"], 0,
        "The last number counts messages with the right intent and no wrong slot.",
        "Six intents are right (0.75), five messages have all slots right (0.625), and four have both (0.5). The user is served only in those four, so the last number is the closest to what users feel.",
        diagram="""
message        1  2  3  4  5  6  7  8
intent right   y  y  -  y  y  y  y  -     6 of 8
slots right    y  -  y  y  -  y  y  -     5 of 8
both           y  -  -  y  -  y  y  -     4 of 8
""",
        topic="joint-models", level=3),
    mcq("An assistant first predicts the intent, then runs a slot extractor made for that intent. `Put Monsoon Wedding on my watch list` is wrongly read as `check_weather`, whose extractor looks only for a city and a day. What follows for the slots?",
        ["The weather extractor runs, so the film title has no slot to go into",
         "The film title is still found, as the extractors work independently",
         "The slot extractor notices the error and changes the intent to match",
         "The slots are filled first, so a wrong intent makes no difference to them"], 0,
        "Which extractor gets the message?",
        "In a pipeline, a mistake in the first step decides what the second step can even look for. A joint model avoids that hard hand-over, although its two answers can then disagree with each other.",
        diagram="""
message -> intent step -> check_weather (wrong)
                              |
                              v
            extractor knows only: city, day
""",
        topic="joint-models", level=3),
    tf("If the intent is right in 90% of messages and all slots are right in 80%, then intent and slots are both right in exactly 72% of messages.",
       False,
       "Multiplying two rates needs an assumption about how the errors are spread.",
       "0.9 x 0.8 = 72% holds only if the two kinds of error are independent. If they fall on the same messages it can be 80%, and if they never do it is 70%. Hard messages tend to break both, so measure the joint rate instead of computing it.",
       topic="joint-models", level=3),
    out("""intent = {"play": 0.55, "navigate": 0.45}
slot = {"song": 0.2, "place": 0.8}             # label of the word 'airport'
free = (max(intent, key=intent.get), max(slot, key=slot.get))
allowed = [("play", "song"), ("navigate", "place")]
best = max(allowed, key=lambda pair: intent[pair[0]] * slot[pair[1]])
print(free, best)""",
        ["('play', 'place') ('navigate', 'place')", "('play', 'place') ('play', 'song')",
         "('navigate', 'place') ('navigate', 'place')", "('play', 'song') ('navigate', 'place')"], 0,
        "First take each winner alone. Then compare the products of the two allowed pairs.",
        "Chosen separately, the heads give `play` with a place, which no intent allows. Among the allowed pairs, 0.45 x 0.8 = 0.36 beats 0.55 x 0.2 = 0.11, so the strong slot evidence corrects the weak intent guess.",
        analogy="A foreign key check: each column may look fine, yet the pair must exist in the other table.",
        topic="joint-models", level=4),
    mcq("A team lets a large language model return the intent and slots as JSON that must match a schema. For `book me a room in Mysuru`, sent on 1 April 2026, it returns a valid object with `city: Mysuru` and `check_in: 2026-04-10`. The user gave no date. Which check catches this kind of error?",
        ["Each value must be traceable to words that the user typed",
         "Each reply must be parsed again with a stricter JSON parser",
         "Each field in the schema must be marked as a required field",
         "Each date must be a real calendar day that lies in the future"], 0,
        "The object passes every test of form. Where did the date come from?",
        "A schema checks shape and type, not truth, and this date is well formed, real and in the future. Asking for the supporting words of each value shows that the date has none, so the slot should be empty. Making every field required pushes a model to invent even more.",
        topic="joint-models", level=4),
    # --- thresholds
    mcq("What is a fallback in an assistant?",
        ["The reply it gives when it has no guess good enough to act on",
         "The older version of the model it returns to after an update",
         "The second message a user sends when the first got no answer",
         "The intent that gets the most messages on an ordinary day"], 0,
        "Think of the moment when the assistant has not understood.",
        "Instead of acting on a poor guess, the assistant says that it did not understand and offers a way on, such as a short menu or a person to talk to.",
        analogy="The `else` branch that handles whatever no other branch could.",
        topic="thresholds", level=1),
    fill("An assistant asks `Did you mean ...?` when its confidence is at least 0.5 and below 0.8. Above that band it acts, below it uses the fallback. Six messages score 0.3, 0.55, 0.62, 0.7, 0.79 and 0.9. It asks on ____ of them (a whole number).",
         "4",
         "Strike out the scores that lie outside the band.",
         "0.55, 0.62, 0.7 and 0.79 lie in the band. 0.9 is acted on and 0.3 gets the fallback.",
         diagram="""
0.0        0.5         0.8       1.0
 | fallback |    ask    |   act   |
     0.3      .55 .62      0.9
              .70 .79
""",
         topic="thresholds", level=1),
    tf("If an intent model gives its best guess a confidence of 0.95, the guess is certain to be right.",
       False,
       "What does the remaining 0.05 stand for?",
       "Even an honest 0.95 means about 1 wrong in 20, and many models score higher than they deserve. For actions that are hard to undo, a check with the user is still worth it.",
       analogy="A forecast of 95% sunshine still leaves some wet days.",
       topic="thresholds", level=1),
    out("""def cheapest(p):             # p = chance that the guess is right
    cost = {"accept": (1 - p) * 10,
            "ask": 1 + (1 - p) * 6,
            "fall back": 4}
    return min(cost, key=cost.get)
print(cheapest(0.9), "|", cheapest(0.6), "|", cheapest(0.3))""",
        ["accept | ask | fall back", "accept | accept | fall back", "ask | ask | fall back", "accept | ask | ask"], 0,
        "Work out three costs for each p and take the smallest.",
        "p = 0.9: costs 1, 1.6 and 4, so accept. p = 0.6: 4, 3.4 and 4, so ask. p = 0.3: 7, 5.2 and 4, so fall back. The three bands come out of the costs; nobody had to pick them by feel.",
        diagram="""
  p    accept   ask   fall back
 0.9     1.0    1.6      4       accept
 0.6     4.0    3.4      4       ask
 0.3     7.0    5.2      4       fall back
""",
        topic="thresholds", level=2),
    mcq("For `my card is gone`, an intent model scores `card_lost` 0.47, `card_blocked` 0.44 and everything else close to 0. What should the assistant do?",
        ["Ask one question that offers these two choices",
         "Act on card_lost, since it has the best score",
         "Reply that it did not understand the message",
         "Ask the user to type the whole message again"], 0,
        "What does the model know here, and what does it not know?",
        "It is nearly sure that one of the two is right, so a short choice settles it in one turn. Acting is close to a coin toss. A fallback or `please repeat` throws away the useful part: the message was understood down to two options.",
        topic="thresholds", level=2),
    mcq("One assistant can show the account balance and can send money to a contact. Its confidence is 0.85 in both cases. Why may it act at once on the first and ask on the second?",
        ["A wrong transfer costs far more than a wrong balance screen",
         "A transfer has more slots, which makes the 0.85 less exact",
         "A balance is asked for more often, so its score is trusted",
         "A transfer is a longer message, so it needs a higher score"], 0,
        "The chance of a mistake is the same. What about the damage?",
        "Expected cost is the chance of an error times its cost. With the chance fixed at 0.15, only the cost differs: a needless screen against lost money. So the bar belongs to the action, not to the model as a whole.",
        analogy="Reading a row needs no confirmation dialog; DROP TABLE does.",
        topic="thresholds", level=2),
    fill("A wrong action costs 10 points. Asking the user first costs 2 points and always leads to the right action. A right action without asking costs 0. Acting at once is the cheaper choice when the chance of being right is above ____ (a decimal with one place).",
         "0.8",
         "Find the chance of being wrong at which both choices cost the same.",
         "Acting costs (1 - p) x 10. It equals 2 when 1 - p = 0.2, so p = 0.8. In general the break-even point is 1 - (cost of asking) / (cost of a wrong action). It is only as good as the chances fed into it.",
         topic="thresholds", level=3),
    out("""scores = [0.9, 0.9, 0.9, 0.9, 0.9]        # model's confidence
right = [1, 0, 1, 1, 0]                   # was the intent right?
def choice(p, wrong=10, ask=2):
    return "act" if (1 - p) * wrong < ask else "ask"
claimed = sum(scores) / len(scores)
actual = sum(right) / len(right)
print(round(claimed, 1), choice(claimed), "|", actual, choice(actual))""",
        ["0.9 act | 0.6 ask", "0.9 act | 0.6 act", "0.9 ask | 0.6 ask", "0.9 ask | 0.6 act"], 0,
        "Compute the expected cost of acting twice: with the claimed chance and with the measured one.",
        "Claimed: 0.1 x 10 = 1, below 2, so act. Measured: 0.4 x 10 = 4, above 2, so ask. Five messages only illustrate the sum and prove nothing about a model. If the same gap showed up on hundreds of labelled messages, the model would be overconfident, and a cost rule fed with its raw scores would act too often.",
        question="A toy example with five labelled messages. The cost rule is used twice, with the claimed and with the measured chance of being right. What does this print?",
        topic="thresholds", level=3),
    out("""log = [(0.95, True), (0.90, True), (0.85, False),
       (0.80, True), (0.60, False), (0.55, True)]   # score, right?
def cost(bar):
    total = 0
    for score, right in log:
        if score < bar:
            total += 2                    # asked first
        elif not right:
            total += 10                   # wrong action
    return total
print([cost(bar) for bar in (0.5, 0.7, 0.88, 0.99)])""",
        ["[20, 14, 8, 12]", "[20, 10, 0, 0]", "[20, 14, 8, 8]", "[0, 4, 8, 12]"], 0,
        "For each bar, count the messages below it, then the wrong ones at or above it.",
        "0.5: two wrong actions = 20. 0.7: one wrong and two questions = 14. 0.88: four questions = 8. 0.99: six questions = 12. The cost falls and then rises, because a bar that is too high asks about messages it had right. A real choice needs many more than six messages.",
        topic="thresholds", level=3),
    mcq("For a certain action the model is right 95% of the time in the score band from 0.6 to 0.8. A wrong action drives away 50% of the users it happens to. A question always leads to the right action, but it drives away 12% of the users who are asked. The only cost that counts is users who leave. What should the assistant do in this band?",
        ["Act, since acting loses about 2.5% of users and asking loses 12%",
         "Ask, since a question loses 12% of users and a wrong action 50%",
         "Ask, since every score in the band is lower than the measured 95%",
         "Act, since a measured rate of 95% makes a wrong action impossible"], 0,
        "For each choice, work out the share of all users in the band who leave.",
        "Acting: 5% wrong x 50% = 2.5% lost. Asking: 12% lost, whether the guess was right or not. Comparing 12% with 50% forgets that a wrong action is rare here. Questions are not free, and the raw score matters less than the measured rate.",
        topic="thresholds", level=4),
    # --- out-of-scope
    mcq("A bank's assistant can show balances, block cards and find branches. Which message is out of scope, meaning that it matches nothing the assistant was built for?",
        ["`which phone is best under 15,000 rupees`",
         "`whr is ur nearest brnch in jaipur pls`",
         "`i lost my wallet, stop the card now`",
         "`paisa kitna bacha hai` (how much money is left)"], 0,
        "Judge what is being asked for, not how it is written.",
        "Shopping advice matches none of the three abilities. The others are misspelt, indirect or in Hindi, and all of them ask for something the assistant can do.",
        topic="out-of-scope", level=1),
    tf("A message that is clear, polite and spelt correctly can still be out of scope for an assistant.",
       True,
       "Scope is about what the assistant can do.",
       "`Could you please translate this letter for me?` is a perfect sentence and useless to a cab-booking assistant. Scope depends on the request, while noise is about how it was typed.",
       topic="out-of-scope", level=1),
    mcq("An internet provider's assistant handles `pay_bill` and `restart_router`. Which out-of-scope message is it most likely to accept by mistake?",
        ["`pay my electricity bill`", "`tell me a bedtime story`", "`who won today's match`", "`will it rain tonight`"], 0,
        "Compare the words with those of the intents it knows.",
        "It shares `pay` and `bill` with a supported intent, yet the bill belongs to a different company. Such near misses need their own test examples; jokes and weather are easy to turn away.",
        topic="out-of-scope", level=2),
    out("""known = {"block_card": "block my card", "balance": "show my balance"}
def best(message):
    m = set(message.split())
    def overlap(name):                    # shared words / all words
        k = set(known[name].split())
        return len(m & k) / len(m | k)
    name = max(known, key=overlap)
    return name if overlap(name) >= 0.5 else "out of scope"
print(best("any good film tonight"), "|", best("block my sim card"))""",
        ["out of scope | block_card", "out of scope | out of scope", "balance | block_card", "block_card | out of scope"], 0,
        "Work out the best overlap for each message and compare it with 0.5.",
        "The film message shares no word with either example: 0, so it is declined. `block my sim card` shares 3 of 4 different words: 0.75, so it is accepted, although a bank cannot block a SIM. A minimum score stops far requests and lets near misses through.",
        topic="out-of-scope", level=2),
    tf("A test set that contains only supported requests cannot show how an assistant treats out-of-scope messages.",
       True,
       "Imagine an assistant that never declines anything. How would it score on such a test?",
       "The assistant that never declines could even score 100% on that test. Out-of-scope messages must be in the test set, and their results reported on their own.",
       analogy="A login test that tries only correct passwords says nothing about wrong ones.",
       topic="out-of-scope", level=2),
    mcq("An insurance assistant declines hundreds of messages a week that ask to change the nominee on a policy. The company offers this service, but only by phone. What is the best improvement?",
        ["Add an intent for it whose reply explains how to do it by phone",
         "Lower the minimum score until these messages are no longer declined",
         "Add these messages to the examples of the closest supported intent",
         "Leave it, since a declined message shows that the bot works well"], 0,
        "Does the assistant have to carry out a request to be of use?",
        "The request is understood and frequent; only the action is missing. An intent of its own gives an honest, useful answer. A lower bar, or mixing the examples into another intent, would start the wrong action instead.",
        topic="out-of-scope", level=2),
    out("""inside = [0.9, 0.8, 0.75, 0.6, 0.5]      # best score, supported requests
outside = [0.7, 0.55, 0.4, 0.3]          # best score, out of scope
for bar in (0.5, 0.65, 0.78):
    accepted = sum(s >= bar for s in inside) / len(inside)
    declined = sum(s < bar for s in outside) / len(outside)
    print(accepted, declined)""",
        ["1.0 0.5\n0.6 0.75\n0.4 1.0", "1.0 0.5\n0.6 0.25\n0.4 0.0",
         "0.4 1.0\n0.6 0.75\n1.0 0.5", "1.0 0.5\n0.8 0.75\n0.6 1.0"], 0,
        "Take one bar at a time and count each list against it.",
        "As the bar rises, more out-of-scope messages are declined and fewer good requests get through. The two groups overlap between 0.5 and 0.7, so no bar gets everything right. A better model or a question in the overlap is needed.",
        diagram="""
score      0.3   0.4   0.5   0.6   0.7   0.8   0.9
supported               x     x      x    x     x
outside     o     o       o         o
                         |<- overlap ->|
""",
        topic="out-of-scope", level=3),
    mcq("A recipe assistant gets an extra class `other`, trained on 2,000 messages about cricket, films and weather. It declines new messages on those topics well. In live use it accepts questions about income tax as recipes. Why?",
        ["The class learned those three topics, not everything outside recipes",
         "The class has too many phrases, so the model has learned to avoid it",
         "Tax questions share most of their words with ordinary cooking recipes",
         "An extra class is only used when all the other scores are exactly zero"], 0,
        "What did the training data show the model about tax?",
        "A classifier learns the regions it was shown. `Everything else` has no end, so 2,000 phrases on three topics leave most of it empty, and a new topic can land anywhere. Vary the examples, keep a minimum score as well, and test on topics left out of training.",
        diagram="""
 [recipes]        [cricket] [films] [weather]  = other

          income tax ?      never shown, so it may
                            fall on either side
""",
        topic="out-of-scope", level=3),
    fill("A test set has 1,000 out-of-scope messages: 900 on distant topics and 100 near misses. The assistant declines 920 in all, and 882 of these are on distant topics. It declines ____ percent of the near misses (a whole number).",
         "38",
         "Find out how many near misses are among the declined messages.",
         "920 - 882 = 38 near misses declined, out of 100: 38 percent. The overall 92% looks fine only because distant topics (98% declined) fill the test. Report the two groups apart.",
         topic="out-of-scope", level=3),
    out("""def precision(out_share, caught=0.8, false_alarm=0.1):
    # of the declined messages, how many were really out of scope?
    hits = out_share * caught
    mistakes = (1 - out_share) * false_alarm
    return hits / (hits + mistakes)
print(round(precision(0.30), 2), round(precision(0.05), 2))""",
        ["0.77 0.3", "0.8 0.8", "0.77 0.77", "0.3 0.77"], 0,
        "Take 1,000 messages and count both kinds of declined message for each share.",
        "With 300 of 1,000 out of scope: 240 hits and 70 mistakes, 0.77. With 50 of 1,000: 40 hits and 95 mistakes, 0.3. The detector is the same, but when nearly all users ask supported things, most declined messages are good requests turned away. Tune on the live share.",
        topic="out-of-scope", level=4),
    # --- normalising
    mcq("Users write `5 pm`, `17:00` and `five in the evening`. An assistant normalises all three. What does that mean?",
        ["It turns them all into one standard form, such as 17:00",
         "It checks that the user is free at that time of the day",
         "It repeats the time back to the user in the same words",
         "It picks the way of writing that most of the users use"], 0,
        "The booking system behind the assistant expects one format.",
        "Normalising changes many ways of writing one value into a single form. After that, the code can compare, sort and store times without knowing how each user typed them.",
        topic="normalising", level=1),
    fill("One lakh is 100,000. A user types `my budget is 2 lakh`. Stored as a plain number, in digits without commas, the budget is ____.",
         "200000",
         "Multiply the number by its unit.",
         "2 x 100,000 = 200000. An assistant that stores only the 2 would look for something that costs two rupees.",
         topic="normalising", level=1),
    out("""seats = "4"                 # taken from: book 4 seats
print(seats + seats, int(seats) + int(seats))""",
        ["44 8", "8 8", "44 44", "4 8"], 0,
        "What does `+` do with two pieces of text?",
        "A value cut out of a message is text, and `+` joins text: `44`. After int() it is a number and the sum is 8. Convert values when they are read, not later.",
        topic="normalising", level=1),
    out("""units = {"k": 1_000, "lakh": 100_000, "crore": 10_000_000}
def amount(text):
    number, unit = text.split()
    return int(float(number) * units[unit])
print(amount("40 k"), amount("2.5 lakh"), amount("1 crore"))""",
        ["40000 250000 10000000", "4000 250000 1000000", "40000 25000 10000000", "40000 200000 10000000"], 0,
        "One crore is 100 lakh. Count the zeros in the table.",
        "40 x 1,000 = 40000, 2.5 x 100,000 = 250000 and 1 x 10,000,000 = 10000000. float() is needed because int(\"2.5\") raises a ValueError.",
        topic="normalising", level=2),
    out("""from datetime import date, timedelta
sent = date(2026, 3, 30)                  # when the user typed it
words = "deliver it in 3 days".split()
days = int(words[words.index("days") - 1])
print(sent + timedelta(days=days))""",
        ["2026-04-02", "2026-03-33", "2026-04-03", "2026-03-27"], 0,
        "March has 31 days.",
        "Three days after 30 March: 31 March, 1 April, 2 April. Date arithmetic belongs in a date library, which knows the lengths of the months. The stored value is an absolute date, so it means the same tomorrow.",
        topic="normalising", level=2),
    mcq("A user from an unknown country types `03/04/2026` as a travel date. What should the assistant do before it books?",
        ["Show the date with the month as a word and let the user confirm it",
         "Read it as 3 April, as putting the day first is the only valid order",
         "Read it as 4 March, as putting the month first is the only valid order",
         "Reject it, as a date written with slashes cannot be turned into a day"], 0,
        "Would every reader in the world see the same day?",
        "Some countries put the day first and some the month, and both readings are real dates, so no check on the value can settle it. `3 April 2026, right?` costs one short turn. If the user's region is known, it gives a good first guess.",
        topic="normalising", level=2),
    tf("Keeping the user's own words next to the normalised value makes a wrong conversion easier to find later.",
       True,
       "Imagine a log with nothing in it but `2026-04-03`.",
       "Many different texts lead to one normalised value, so the value alone does not say what was typed. With both in the log, a wrong conversion can be seen, repaired, and turned into a test case.",
       analogy="Keep the raw request in the log, not only the parsed object: a parser bug can then be replayed.",
       topic="normalising", level=2),
    mcq("A user types `remind me tomorrow` at 23:50 on 30 March. The message waits in a queue, and a program reads it at 00:10 on 31 March. It uses its own clock and stores 1 April. What is the right rule?",
        ["Count from the time the user sent it, in the user's time zone",
         "Count from the time the program reads it, in the server's time zone",
         "Count from the server's midnight, and then add twenty-four hours",
         "Count from the time the reminder is saved, then take off one day"], 0,
        "What day did the user have in mind while typing?",
        "For the user it was 30 March, so `tomorrow` is 31 March. The reading time depends on queues and retries, which the user cannot see. Taking off a day would break every message that is read promptly.",
        diagram="""
30 March               | 31 March
        23:50 typed    |  00:10 read
        tomorrow = 31  |  tomorrow = 1 April (wrong)
""",
        analogy="A letter that says `come tomorrow` is read by the date at its top, not by the day it was opened.",
        topic="normalising", level=3),
    out("""from datetime import date
# rule for "on Friday": days to add; Monday is weekday 0, Friday is 4
def days_to_friday(sent):
    return (4 - sent.weekday()) % 7
wednesday = date(2026, 3, 11)
friday = date(2026, 3, 13)
print(days_to_friday(wednesday), days_to_friday(friday))""",
        ["2 0", "2 7", "5 0", "2 -7"], 0,
        "Put weekday 2 and weekday 4 into the formula.",
        "(4 - 2) % 7 = 2 and (4 - 4) % 7 = 0. A user who types `on Friday` on a Friday gets today, though many would mean a week later. The formula is silent about this case, so it needs a rule or a question.",
        topic="normalising", level=3),
    out("""def read(text):
    number, *unit = text.split()
    return int(number) * (100_000 if unit == ["lakh"] else 1)
low, high = "2 to 3 lakh".split(" to ")
print(read(low), read(high))""",
        ["2 300000", "200000 300000", "2 3", "200000 3"], 0,
        "Write down the two pieces that split() returns.",
        "The pieces are `2` and `3 lakh`. People say the unit once and mean it for both numbers, so the first must take over the unit of the second. A check that the two ends of a range are of a similar size would catch the slip.",
        topic="normalising", level=3),
    mcq("At 21:00 on 13 March a user types `call me tonight at 12`. The code stores 2026-03-13 00:00. What did the user most likely mean, and which general check would have caught the error?",
        ["00:00 on 14 March; check that the time lies after the message",
         "00:00 on 14 March; check that the date is a real calendar day",
         "12:00 on 14 March; check that the time lies after the message",
         "12:00 on 13 March; check that the time is in 24-hour form"], 0,
        "Place the message and the stored time on one time line.",
        "`Tonight at 12` is the midnight that is about to come, and by the calendar that is 00:00 of the next day. The stored time was 21 hours in the past, and a call cannot happen in the past. The stored value is a real day in perfect 24-hour form, so checks of form let it pass.",
        diagram="""
13 Mar 00:00          21:00        14 Mar 00:00
    |-------------------|---------------|
  stored             message          meant
""",
        topic="normalising", level=4),
    # --- multi-intent
    fill("A user types `block my card, send me a new one and tell me my balance`. The number of separate requests in this message is ____ (a whole number).",
         "3",
         "Count the things the assistant would have to do.",
         "Block the card, send a new card, tell the balance: three actions, each with its own intent. A request often starts with its own verb.",
         topic="multi-intent", level=1),
    tf("Each intent of an assistant stands for one kind of request, and its model returns exactly one intent per message. When a message holds two different requests, at least one of them must be missed.",
       True,
       "How many labels would it need?",
       "One label cannot name two goals. The user sees one job done and may not notice that the other was dropped.",
       topic="multi-intent", level=1),
    mcq("An assistant hears `book a cab for 4 am and wake me at 3`. It sets the alarm, says `Done`, and does nothing about the cab. What went wrong?",
        ["The message held two requests, and only one was handled",
         "The message held one request with one detail too many",
         "The two times in the message cancelled each other out",
         "The alarm must always be set after the cab is booked"], 0,
        "Write down what the user expects to have happened by 4 am.",
        "There are two goals, a cab and an alarm, and one was lost. `Done` makes it worse, because the user believes that the cab is coming. A reply that names what was done would reveal the gap.",
        topic="multi-intent", level=1),
    out("""message = "play rock and roll and set an alarm"
print(message.split(" and "))""",
        ["['play rock', 'roll', 'set an alarm']", "['play rock and roll', 'set an alarm']",
         "['play rock', 'roll and set an alarm']", "['play', 'rock', 'roll', 'set an alarm']"], 0,
        "split() knows nothing about music.",
        "Both `and`s are cut, though the first is part of a name. The user has two requests and the code finds three pieces. `and` is only a hint of a new request; a new verb after it is a better one.",
        topic="multi-intent", level=2),
    out("""# message: cancel my 5 pm and 6 pm bookings
found = [("time", "5 pm"), ("time", "6 pm")]
single, many = {}, {}
for name, value in found:
    single[name] = value
    many.setdefault(name, []).append(value)
print(single, many)""",
        ["{'time': '6 pm'} {'time': ['5 pm', '6 pm']}", "{'time': '5 pm'} {'time': ['5 pm', '6 pm']}",
         "{'time': '5 pm 6 pm'} {'time': ['5 pm', '6 pm']}", "{'time': '6 pm'} {'time': ['6 pm']}"], 0,
        "What happens when a dictionary key is assigned for the second time?",
        "The second assignment replaces the first, so the 5 pm booking is silently forgotten. The intent is a single `cancel_booking`; its slot has to hold a list.",
        topic="multi-intent", level=2),
    mcq("A user types `send 5,000 to Meera and tell me how much is left`. The assistant finds both intents and runs them at the same moment. What can go wrong?",
        ["The balance may be read before the transfer has gone through",
         "The transfer may be sent twice, once for each intent it found",
         "The balance may be sent to Meera, who is named in the message",
         "The transfer may fail, as two intents cannot share an amount"], 0,
        "What does `left` refer to?",
        "`Left` means after the transfer. Run together, the second job may read the old balance and give a wrong answer although both intents were right. Requests that depend on each other must run in the order given.",
        analogy="Two async calls without `await`: the read may finish before the write.",
        topic="multi-intent", level=2),
    out("""message = "at 5 book a cab and at 3 set an alarm"
starts = {"cab": "book_cab", "alarm": "set_alarm"}
current, times = None, {}
for word in message.split():
    if word in starts:
        current = starts[word]
    elif word.isdigit():
        times[current] = int(word)      # time goes to the latest request
print(times)""",
        ["{None: 5, 'book_cab': 3}", "{'book_cab': 5, 'set_alarm': 3}",
         "{'book_cab': 3, 'set_alarm': 5}", "{None: 5, 'set_alarm': 3}"], 0,
        "Go word by word and write down `current` each time a number appears.",
        "At `5` no request has been seen, so the time belongs to nothing. At `3` the latest request is still the cab. Both intents and both times were found, yet the pairing is wrong. The rule works only when the time follows the request; grouping by the two halves of the sentence works here.",
        diagram="""
at 5  book a cab   and   at 3  set an alarm
 |        ^               |        ^
 +--------+               +--------+     meant
""",
        topic="multi-intent", level=3),
    mcq("`Get me a flight to Goa on Friday and a hotel there for two nights.` The assistant splits this into two parts and handles each part without looking at the other. What will the hotel part lack?",
        ["The city and the first night, which are given only in the flight part",
         "The number of nights, which is given in the flight part of the message",
         "The intent, since a request without a verb cannot be given an intent",
         "Nothing, since each part of a split message is always complete by itself"], 0,
        "Read `a hotel there for two nights` as if it were the whole message.",
        "`There` points to Goa and the stay starts on Friday, but both are in the other half. After a split, later parts need access to the values of earlier ones. `A hotel` has no verb of its own either, though its goal is still easy to see.",
        topic="multi-intent", level=3),
    fill("In a test of 100 messages, 75 hold one request and 25 hold two different ones. The model returns one intent per message, and it counts as right if it matches any request in the message. It is right for 90 messages. Out of all the requests, it finds ____ percent (a whole number).",
         "72",
         "How many requests are there in the 100 messages?",
         "There are 75 + 2 x 25 = 125 requests, and at most one can be found per message: 90 / 125 = 72 percent. The 90% score hides every second request. Score per request to see them.",
         diagram="""
75 messages x 1 request  =  75
25 messages x 2 requests =  50
                    total  125     found: 90
""",
         topic="multi-intent", level=4),
    mcq("An assistant cuts messages at `and`, then classifies each piece alone. `Cancel the Pune and Goa tickets` becomes `cancel the Pune` and `Goa tickets`, and the second is read as a new booking. Which change removes the cause?",
        ["Read the whole message at once, and mark which words belong to which request",
         "Classify the pieces in reverse order, so that the last one comes out correct",
         "Raise the minimum score, so that the second piece ends up in the fallback",
         "Cut at commas as well as at `and`, so that the pieces become more uniform"], 0,
        "At what moment is the link between `cancel` and `Goa` lost?",
        "The cut comes before anything has been understood, and it separates the verb from half of its objects. No classifier can recover a word that it is not given. Reading the full message lets one `cancel` cover both cities. A higher bar would only turn a wrong action into a lost request.",
        topic="multi-intent", level=4),
    # --- noisy-input
    mcq("`Kal ki meeting cancel karo` means `cancel tomorrow's meeting`. It mixes Hindi and English in one message. What is such text called?",
        ["Code-mixed text", "Encrypted text", "Translated text", "Compressed text"], 0,
        "`Code` is an old term for a language here, not for a program.",
        "Mixing two languages inside one message is called code-mixing. It is everyday writing for many users, so an assistant should learn from such messages instead of treating them as errors.",
        topic="noisy-input", level=1),
    out("""message = "  BLOCK My Card!! "
print(message.lower().strip(" !"))""",
        ["block my card", "BLOCK My Card", "block my card!!", "blockmycard"], 0,
        "strip(\" !\") removes spaces and exclamation marks from both ends only.",
        "Lower-casing makes `BLOCK` and `block` the same word, and strip cleans the ends without touching the spaces between the words. The meaning is unchanged, which is the test of safe cleaning.",
        topic="noisy-input", level=1),
    tf("Changing every unknown word into the closest dictionary word is always a safe way to clean a message.",
       False,
       "Which words of a message would never be in a dictionary?",
       "Names of people and places, product codes and words of another language are missing from the dictionary and quite correct. `Closest` can turn them into something the user never wrote.",
       analogy="Phone autocorrect that changes a surname into an ordinary word.",
       topic="noisy-input", level=1),
    out("""import re
def squeeze(text):          # 3 or more of one letter become 2
    return re.sub(r"(.)\\1{2,}", r"\\1\\1", text)
print(squeeze("pleeeease heeelp"), "|", squeeze("need a room"))""",
        ["pleease heelp | need a room", "please help | need a room", "please help | ned a rom", "pleease heelp | ned a rom"], 0,
        "The comment says how many letters are left after a long run.",
        "Runs of three or more shrink to two, and normal doubles as in `need` and `room` stay. Any amount of stretching now gives one form, `pleease`, so the model has one odd spelling to learn in place of many. Shrinking to one letter would damage `need`.",
        topic="noisy-input", level=2),
    mcq("In Hindi, `kal` can mean either yesterday or tomorrow. A user types `kal ki train book karo` (book the train for `kal`). How should the assistant fill the date?",
        ["As tomorrow, since only a train still to come can be booked",
         "As yesterday, since that is the first meaning in the list",
         "As today, since that lies halfway between the two meanings",
         "As empty, since a word with two meanings carries no value"], 0,
        "Which of the two readings fits the action?",
        "The word alone is ambiguous; the request is not, because a booking is for the future. A fixed table `kal = tomorrow` would fail on `kal ka refund nahi aaya` (yesterday's refund did not come), so the intent or the tense has to decide.",
        topic="noisy-input", level=2),
    mcq("A keyword rule looks for the Hindi word `chahiye` (is wanted), as in `refund chahiye`. Users who type Hindi in Latin letters also write `chahie`, `chaiye` and `chahye` for it, and the rule misses them. What is the best remedy?",
        ["Collect the spellings seen in real messages and treat them as one word",
         "Tell users the right spelling and ask them to type the message again",
         "Delete the word everywhere, so that all the messages look the same",
         "Add an English spelling checker that runs before the keyword rule"], 0,
        "There is no official spelling to correct them to.",
        "Hindi in Latin letters has no fixed spelling, so the variants are normal. A list from the logs, or a model trained on such messages, covers them. An English checker does not know the word and may turn it into an English one, and deleting it loses the sign that something is wanted.",
        topic="noisy-input", level=2),
    out("""from difflib import get_close_matches
vocabulary = ["transfer", "balance", "ravi"]
fixed = []
for word in "tranfer to rani".split():
    # closest known word with a similarity of 0.7 or more, if any
    close = get_close_matches(word, vocabulary, n=1, cutoff=0.7)
    fixed.append(close[0] if close else word)
print(" ".join(fixed))""",
        ["transfer to ravi", "transfer to rani", "tranfer to rani", "transfer transfer ravi"], 0,
        "How many letters of `rani` also stand, in the same order, in `ravi`? Put that number into the rule.",
        "`tranfer` is repaired as hoped. But `rani` and `ravi` share r, a and i: 2 x 3 / 8 = 0.75, above 0.7, so the money would go to another person. The words that fill name slots must be kept out of spelling correction, or checked against the user's contacts.",
        question="Here the similarity of two words is 2 x (letters they share in the same order) / (letters in both words together). What does this print?",
        topic="noisy-input", level=3),
    out("""known = {"order", "cancel", "refund", "status"}
message = "order cancel mat karo"     # do not cancel the order
kept = [w for w in message.split() if w in known]
print(kept, "mat" in kept)""",
        ["['order', 'cancel'] False", "['order', 'cancel', 'mat'] True",
         "['order'] False", "['cancel', 'order'] False"], 0,
        "Only words of the English vocabulary are kept.",
        "`mat` means `do not`, and the filter throws it away. The rest reads like a request to cancel, the opposite of what was asked. Unknown words may carry the meaning, so mark them or learn them; do not drop them silently.",
        topic="noisy-input", level=3),
    mcq("An assistant first detects the language of a message, then sends it to an English-only or a Hindi-only model. Pure English and pure Hindi work well. `Mera balance check karna hai` (I want to check my balance) often fails, whichever of the two models gets it. A third of the live messages are mixed like this, and labelled examples of all three kinds are at hand. Which change removes the cause?",
        ["Train one model on English, Hindi and mixed messages, and drop the routing",
         "Train the language detector longer, until it is sure about every message",
         "Send each mixed message to both models and act on the first reply to arrive",
         "Send each word to the model of its language and join the two intents found"], 0,
        "What is the right answer to `which language is this message in`?",
        "The routing assumes one language per message, and here that is false: whichever model gets it, many of the words are strange to it. A surer detector still has to choose wrongly. Single words carry too little context for an intent.",
        diagram="""
mera   balance   check   karna   hai
 hi      en       en      hi      hi

English model: knows 2 of 5     Hindi model: 3 of 5
""",
        topic="noisy-input", level=4),
    mcq("A model reads a message and writes out the intent and the slot values. To prepare it for typos, a team replaces random characters in the training messages and keeps the old labels. Intent accuracy on messy text rises, but the `amount` slot gets worse: the model often returns wrong digits. The slot labels are the correct values from before the change. Why?",
        ["Changed digits now disagree with their labels, so wrong pairs are taught",
         "Changed letters make the messages longer, so the amounts are cut off at the end",
         "Changed messages teach the intent head only, so the slot head is never trained",
         "Changed digits are rare in real messages, so the slot head has too few examples"], 0,
        "Take `pay 1500` with the label 1500 and change one random character.",
        "`pay 1900` labelled 1500 teaches the model that the digits it reads are not to be trusted. A typo in a letter usually leaves the word readable; a typo in a digit makes a new value. Add noise only outside the slot values, or only where the label stays true.",
        topic="noisy-input", level=4),
    # --- improving
    mcq("An assistant has been live for a month. The team wants to find requests that users make and that no intent covers. Which messages should they read first?",
        ["Those that ended in the fallback, grouped by topic",
         "Those with the highest confidence, sorted by length",
         "Those used for training, sorted by date of writing",
         "Those that led to a finished booking, newest first"], 0,
        "Where does a request end up when nothing matches it?",
        "A request without an intent tends to get low scores and end in the fallback. A large group on one topic there is a good candidate for a new intent. Some will also have been accepted by mistake, so a look at other messages comes next.",
        topic="improving", level=1),
    out("""from collections import Counter
# topics of messages that the assistant could not handle
topics = ["refund", "seat", "refund", "meal", "seat", "refund"]
print(Counter(topics).most_common(2))""",
        ["[('refund', 3), ('seat', 2)]", "[('refund', 3), ('meal', 1)]",
         "['refund', 'seat']", "[('seat', 2), ('refund', 3)]"], 0,
        "most_common(2) returns pairs of a value and its count, largest count first.",
        "Refunds come up three times and seats twice. Counting unhandled topics is a simple way to decide what to build next: the largest group helps the most users.",
        topic="improving", level=1),
    tf("If an assistant did not use its fallback once last week, it understood every message.",
       False,
       "What else can happen to a message that is not declined?",
       "It may have acted on wrong guesses. With a very low bar an assistant never falls back and is often wrong. The fallback counts only the failures that the assistant noticed.",
       analogy="An empty error log can also mean that nobody logs the errors.",
       topic="improving", level=1),
    out("""scores = {"stop it now": [0.45, 0.10, 0.09],
          "card not here": [0.48, 0.46, 0.02],
          "pay my bill": [0.93, 0.04, 0.01]}      # best three per message
lowest_top = min(scores, key=lambda m: scores[m][0])
smallest_gap = min(scores, key=lambda m: scores[m][0] - scores[m][1])
print(lowest_top, "|", smallest_gap)""",
        ["stop it now | card not here", "stop it now | stop it now",
         "card not here | card not here", "card not here | stop it now"], 0,
        "One rule looks at the best score alone, the other at its lead over the second.",
        "0.45 is the lowest best score, but its lead is 0.35. `card not here` has a lead of only 0.02: the model is torn between two intents, and one label shows it where the border runs. Both rules are used to choose what to label next, and they can disagree.",
        topic="improving", level=2),
    fill("In a labelled log, 12 of 50 `card_lost` messages were read as `card_blocked`, and 12 of 200 `card_blocked` messages were read as `card_lost`. The counts are equal, the rates are not. The higher of the two rates is ____ percent (a whole number).",
         "24",
         "Divide each count by the number of messages with that true intent.",
         "12 / 50 = 24 percent and 12 / 200 = 6 percent. Users who lost a card are hit four times as often. Compare confusions within the true intent, because raw counts mostly show which intent is common.",
         diagram="""
true \\ read as    card_lost   card_blocked   total
card_lost            38           12            50
card_blocked         12          188           200
""",
         topic="improving", level=2),
    mcq("An assistant accepted a message and acted. Which event in the log is the strongest sign that it had chosen the wrong intent?",
        ["The user at once cancels the action and asks again in other words",
         "The user takes some time before sending a message on another topic",
         "The user sends a message that is longer than most of the others",
         "The user ends the chat with a word of thanks after the action"], 0,
        "What would you do if a shop assistant handed you the wrong item?",
        "Undoing and rephrasing says that the action was not what the user wanted. Such pairs are valuable: the second wording often shows what the first one meant. Length and pauses have many harmless causes.",
        topic="improving", level=2),
    tf("A team labels only the messages its model was least sure about. The accuracy on these messages is a fair estimate of the accuracy on all live messages.",
       False,
       "How were the messages chosen?",
       "They were chosen because they are hard, so the accuracy there is usually well below the live figure. Use them for training, and draw a separate random sample to measure.",
       topic="improving", level=3),
    out("""# share of live traffic, labelled messages, intent right
low = (0.2, 100, 50)            # low-confidence messages
high = (0.8, 100, 95)           # high-confidence messages
pooled = (low[2] + high[2]) / (low[1] + high[1])
weighted = sum(share * right / n for share, n, right in (low, high))
print(round(pooled, 3), round(weighted, 3))""",
        ["0.725 0.86", "0.725 0.725", "0.86 0.725", "0.725 0.59"], 0,
        "The second figure gives each group its share of live traffic.",
        "Pooled: 145 / 200 = 0.725, as if half of the traffic were hard. Weighted: 0.2 x 0.5 + 0.8 x 0.95 = 0.86, the estimate for live traffic. Labelling extra hard messages is fine as long as the result is weighted back.",
        diagram="""
group    share   accuracy   part of the total
low       0.2      0.50          0.10
high      0.8      0.95          0.76
                          sum    0.86
""",
        topic="improving", level=3),
    mcq("After 400 new `refund` phrases were added, recall for `refund` rose from 70% to 90%, while recall for `cancel_order` fell from 92% to 71%. The lost messages are now read as `refund`. What should be checked first?",
        ["Whether the new phrases include ones that belong to cancel_order",
         "Whether the new phrases were too short to teach the model anything",
         "Whether the live messages about refunds have become less common",
         "Whether the old phrases for refund should be deleted from the set"], 0,
        "The border between two intents moved. What pushed it?",
        "Phrases such as `cancel it and give my money back` under `refund` pull the border into the neighbour's area. The size also counts: 400 more phrases make `refund` the likelier guess. Read the new phrases next to the lost messages, and check all intents after each data change.",
        diagram="""
before:   [ cancel_order      |   refund ]
after:    [ cancel_order |        refund ]
                          ^^^^
              these messages changed sides
""",
        topic="improving", level=4),
    mcq("When unsure, an assistant shows two buttons, the model's best guess always first. The team uses each click as the true label and retrains every week. The model becomes surer of its old habits, mistakes included. What is the flaw?",
        ["Many users click the first button, so the model's own guess becomes the label",
         "Many users click no button at all, so there are too few labels to learn from",
         "A click names one intent, while a message in a log can never have only one",
         "A weekly rhythm is too slow, so the labels are out of date before being used"], 0,
        "Where does the position of a button come from?",
        "The first place tends to attract clicks whether it is right or not, so the labels partly repeat what the model already believed. Mix up the order of the buttons, and compare a sample of clicks with labels given by people before trusting them.",
        analogy="Like a code review in which the author's own comment `looks good` is counted as an approval.",
        topic="improving", level=4),
    # END
]
