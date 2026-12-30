from helpers import mcq, tf, out, fill, lesson

SUBJECT = "conv-response"

TOPICS = [
    ("templates", "Templates and variation"),
    ("retrieval-replies", "Choosing a reply from a bank"),
    ("neural-replies", "Neural generation and dull replies"),
    ("grounded-replies", "Grounding and saying \"I don't know\""),
    ("history-budget", "Conversation history in a limited context"),
    ("user-memory", "Memory across sessions"),
    ("tone-persona", "Tone and persona"),
    ("length-form", "Length and form for the channel"),
    ("rich-replies", "Buttons, lists, cards and fallbacks"),
    ("multilingual", "Replies in the user's language and script"),
]

LESSONS = {
    "templates": lesson(
        "The simplest way to reply is a sentence with gaps that code fills in. It is cheap and predictable, and it "
        "still goes wrong when a value is missing or the grammar does not fit.",
        ["A template is a fixed sentence with slots. Code replaces each slot with a value for this user.",
         "A template never makes up wording, but it repeats whatever value it is given, even a wrong one.",
         "Handle the count: one, none and many often need different wording, and some languages have more than two "
         "plural forms.",
         "Decide for each slot what to say when the value is missing. An honest sentence without it is safer than a "
         "guess.",
         "Several wordings for one message sound less robotic. All of them must carry the same facts."],
        example="""
def seats(n):
    if n == 0:
        return "The show is full."
    word = "seat" if n == 1 else "seats"
    return f"{n} {word} left."

print(seats(0))  # The show is full.
print(seats(1))  # 1 seat left.
print(seats(8))  # 8 seats left.
""",
        trap="Relying on `.get(key, default)` for missing data. If the key is there and holds `None`, the default is "
             "not used and the user reads the word None."),
    "retrieval-replies": lesson(
        "Instead of writing a new reply, a bot can pick one from a bank of approved replies. The skill lies in "
        "picking well, and in noticing when nothing in the bank fits.",
        ["Each stored reply gets a score for how well it matches the message. The highest score is the candidate.",
         "The best score only means nearest. For an unusual message even the nearest reply can be wrong.",
         "A threshold is the lowest score you accept. Below it the bot sends a fallback, such as an offer of a "
         "person.",
         "People ask one thing in many ways, so store several example questions for each reply and match against "
         "them.",
         "A higher threshold gives fewer wrong replies and more fallbacks. A lower one does the opposite."],
        example="""
scores = {"parking": 0.31, "wifi": 0.28, "checkout": 0.12}
best = max(scores, key=scores.get)
print(best)                                      # parking
print(best if scores[best] >= 0.5 else "person")  # person
""",
        trap="Sending the top reply whatever its score. A question about pets then gets the parking reply, stated "
             "with full confidence."),
    "neural-replies": lesson(
        "A neural model writes a reply piece by piece, so it can answer messages nobody prepared for. Left alone it "
        "often drifts to polite sentences that say nothing.",
        ["A neural reply is written one small piece at a time, each piece chosen from what is likely to come next.",
         "A dull or safe reply is one that suits almost any message, such as \"Okay, thanks for telling me.\"",
         "Vague replies follow many different messages in real chats, so a model that aims for likely text tends to "
         "favour them.",
         "One remedy compares how likely a reply is after this message with how likely it is after any message.",
         "Varied wording is not the same as a relevant reply, and neither one makes a reply true."],
        example="""
message: "My train is four hours late."

reply              after this message   after any message
"Oh, I see."             0.12                0.12
"Is there a bus?"        0.04                0.005

"Is there a bus?" is 8 times likelier than usual here,
so it says more about this message.
""",
        lang="text",
        trap="Turning up the randomness to cure dullness. Replies become more varied, but some of them no longer "
             "answer the message."),
    "grounded-replies": lesson(
        "A smooth sentence with a wrong date is worse than no answer. Grounding ties each claim to a source, and a "
        "good \"I don't know\" covers the rest.",
        ["A reply is grounded when each claim in it is backed by a source the bot was given, such as a record or a "
         "help page.",
         "If the source lacks the answer, say what is missing and offer a next step instead of a likely guess.",
         "When only part of a question can be answered, answer that part and name the part that is missing.",
         "Code can compare the numbers and names in a reply with the record and stop those that do not occur there.",
         "\"I looked and found nothing\" and \"I could not look\" are different answers. Never send the first for "
         "the second."],
        example="""
room = {"beds": 2, "floor": 4}
for asked in ["beds", "balcony"]:
    if asked in room:
        print(f"{asked}: {room[asked]}")
    else:
        print(f"{asked}: not listed, shall I ask the host?")
# beds: 2
# balcony: not listed, shall I ask the host?
""",
        trap="Filling a gap with what is usually true. \"Most rooms have a balcony\" sounds helpful, and the guest "
             "takes it as a promise."),
    "history-budget": lesson(
        "A model reads a limited amount of text for each reply. A long chat does not fit, so you choose what it still "
        "sees.",
        ["The context limit counts tokens, small pieces of text. Instructions, history and the new reply usually "
         "share it.",
         "Room for history = limit - instructions - space kept for the reply.",
         "Truncating keeps the newest turns and drops the oldest. It is simple, and it forgets early details.",
         "Summarising replaces old turns with a short text. It saves room and can lose exact values.",
         "Pin key facts, such as a booking number or a delivery address, in a short list that is always sent, and update it "
         "when the user corrects one."],
        example="""
limit                         4,000 tokens
- instructions                  500
- space for the reply           700
- pinned facts                  100
= room for turns              2,700

at 90 tokens a turn, the newest 30 turns fit
""",
        lang="text",
        trap="Filling the whole limit with history. No space is left, and the reply is cut off or the request "
             "fails."),
    "user-memory": lesson(
        "Memory lets a bot greet a returning user without asking everything again. It also means keeping personal "
        "data, so choose carefully and leave the user in control.",
        ["History is the current chat. Memory is what the bot keeps for later chats.",
         "Keep lasting facts that will help again, such as a preferred language. Skip passing remarks, and never "
         "keep passwords or one-time codes.",
         "Ask, or tell the user clearly, before saving something personal, and let them see what is saved.",
         "Store the date and the source with each fact. Facts go stale, and some are about another person.",
         "Forgetting has to reach every copy: the record, the summaries and any search index."],
        example="""
memory = {"coffee": "black", "size": "large"}
memory["coffee"] = "with milk"   # the user corrected it
print(memory)
# {'coffee': 'with milk', 'size': 'large'}
memory.pop("size", None)         # "forget my size"
print(memory)  # {'coffee': 'with milk'}
""",
        trap="Adding the new value next to the old one. With both \"black\" and \"with milk\" saved, the bot may "
             "use either."),
    "tone-persona": lesson(
        "Two replies can state the same fact and leave the user calm or angry. Tone is how it is said; a persona "
        "keeps the voice steady from turn to turn.",
        ["Tone is the feeling of the wording: formal, warm, playful or plain. It should not change the facts.",
         "A persona is a short, fixed description of how the bot speaks and what it does. Every reply follows it.",
         "Fit the tone to the moment. A joke that suits a birthday order does not suit a lost payment.",
         "Staying calm with an angry user usually works better than copying the anger.",
         "Templates and model-written replies should follow one style guide, or the bot sounds like two people."],
        example="""
fact:   the table is not free at 8 pm

formal: We regret that 8 pm is unavailable. 9 pm is free.
warm:   Sorry, 8 pm just went! Would 9 pm suit you?
curt:   8 is gone. 9?
""",
        lang="text",
        trap="Restyling a finished reply without checking it again. \"Usually ships in two days\" easily turns into "
             "\"ships in two days\", which is a different claim."),
    "length-form": lesson(
        "The same answer can be right in an email and wrong in a text message. Fit the length and the form to the "
        "place where it will be read.",
        ["Put the answer first and the detail after it. Many readers stop at the first line.",
         "Each channel has its own limits: some cap the characters, some cannot show bold text or tables.",
         "When text is too long, drop whole sentences, the least important first. A cut in the middle can reverse "
         "the meaning.",
         "Asking a model for a short reply is a request. Code has to measure the reply and act if it is too long.",
         "Very short is not always better. If a needed detail is missing, the user has to ask again."],
        example="""
parts = ["Gate 4.", "Boarding ends at 7:10.", "Eat well!"]
limit = 32
text = ""
for p in parts:
    longer = (text + " " + p).strip()
    if len(longer) > limit:
        break
    text = longer
print(text)  # Gate 4. Boarding ends at 7:10.
""",
        trap="Using `text[:limit]` to shorten a reply. It cuts words and conditions wherever the count runs out."),
    "rich-replies": lesson(
        "Buttons, lists and cards save typing and prevent mistakes. They do not work on every channel, so each one "
        "needs a plain version that does the same job.",
        ["A quick-reply button sends a prepared answer with one tap. It suits a short list of known choices.",
         "Open questions, such as what went wrong, need typing. Buttons would force a wrong choice.",
         "A fallback is the version for a channel that cannot show the rich one, for example a numbered list in "
         "plain text.",
         "Users may type instead of tapping. The bot must accept the number, the label and an unexpected message.",
         "Behind each label send a fixed id, so that changing the visible words does not break the code."],
        example="""
app:                       plain text:

  Which size?              Which size?
  [ Small ] [ Large ]      1. Small
                           2. Large
                           Reply 1 or 2.
""",
        lang="text",
        trap="Sending buttons and then ignoring what the user types. A person who writes \"medium, if you have it\" "
             "gets the same buttons again."),
    "multilingual": lesson(
        "People write to a bot in their own language, and often in Latin letters whatever the language. A reply in "
        "the wrong script can be as useless as one in the wrong language.",
        ["Language and script (the set of letters) are separate. \"Kal aana\" is Hindi in Latin letters: come "
         "tomorrow.",
         "Answer in the language and the script of the user's own messages, unless they ask for another.",
         "One short word is weak evidence. Do not change language because of \"thanks\" or a brand name.",
         "Translate whole sentences with named slots. Word order differs, so glued pieces come out wrong.",
         "Test every language on its own. Replies, limits and safety checks that work in English may fail elsewhere."],
        example="""
t = {"en": "Please come to {shop} at {time}.",
     "hi": "Kripya {time} baje {shop} aaiye."}
for lang in ["en", "hi"]:
    print(t[lang].format(shop="Asha Books", time=9))
# Please come to Asha Books at 9.
# Kripya 9 baje Asha Books aaiye.
""",
        trap="Reading Latin letters as English. \"Mujhe paisa wapas chahiye\" (I want my money back) is Hindi, and an "
             "English reply may not help."),
}

QUESTIONS = [

    # ---------------------------------------------------------------- templates
    mcq("A delivery bot has the stored sentence `Your order {order_id} arrives on {date}.` What is `{order_id}` in it?",
        ["A slot that code fills with a value for each user",
         "A word that the user has to type into the chat",
         "A comment that is removed before the text is sent",
         "A label that tells the bot which tone it should use"], 0,
        "The sentence is the same for everybody, except for two places.",
        "A template is a fixed sentence with slots. For each user, code puts in that user's order number and date. "
        "Nobody types it and nothing is written from scratch.",
        analogy="A printed form letter with blanks for the name and the amount.",
        topic="templates", level=1),
    out("def cart(n):\n    word = \"item\" if n == 1 else \"items\"\n    return f\"{n} {word}\"\n\n"
        "print(cart(0), \"|\", cart(1), \"|\", cart(5))",
        ["0 items | 1 item | 5 items", "0 item | 1 item | 5 items",
         "0 items | 1 items | 5 items", "0 item | 1 items | 5 items"], 0,
        "Test the condition for each of the three numbers.",
        "Only n == 1 takes the singular. In English zero takes the plural: \"0 items\". A bot that says \"1 items\" "
        "looks careless although the number is right.",
        topic="templates", level=1),
    tf("A template bot never makes up wording, yet it can still tell a user something false.", True,
       "Think about where the value in the slot comes from.",
       "The wording is fixed by its author, but a slot repeats whatever the database holds. An outdated date gives a "
       "well-formed, false sentence.",
       topic="templates", level=1),
    out("order = {\"id\": \"A17\", \"day\": None}\nday = order.get(\"day\", \"soon\")\n"
        "print(f\"Order {order['id']} arrives {day}.\")",
        ["Order A17 arrives None.", "Order A17 arrives soon.", "Order A17 arrives .", "KeyError"], 0,
        "When does `.get` use its second argument?",
        "`.get` uses the default only when the key is absent. Here the key exists and holds None, so None reaches the "
        "user. Test the value itself, and send a different sentence when it is None.",
        diagram="""
key absent         ->  default is used
key holds None     ->  None is returned
key holds "Friday" ->  "Friday" is returned
""",
        topic="templates", level=2),
    mcq("The template is `Your parcel arrives on {date}.` For some parcels the courier has not given a date yet. What "
        "should the bot send for those?",
        ["Another sentence, saying that no date is known yet",
         "The same sentence, with the most common delivery day",
         "The same sentence, with nothing at all in the slot",
         "Another sentence, saying that the parcel is lost"], 0,
        "What does the bot really know at this moment?",
        "A separate wording for the missing case stays true and reads well. The usual day is a guess that sounds like "
        "a promise, an empty slot leaves a broken sentence, and \"lost\" is a new false claim.",
        topic="templates", level=2),
    mcq("A bot has five wordings for \"payment received\" and picks one at random. What must hold for all five?",
        ["They give the same facts and the same next step",
         "They have the same length and the same first word",
         "They use the same tone as the user's last message",
         "They leave out the amount, so that none can be wrong"], 0,
        "Imagine two users who get different versions and then compare them.",
        "Variation is for sound, not for content. If only one of the five says that a receipt will follow, some users "
        "miss it. Length and first words may differ freely.",
        analogy="Five road signs with different artwork: every one of them must still say Stop.",
        topic="templates", level=2),
    fill("A bot builds each reply from one of 4 greetings, one of 3 bodies and one of 2 closings, joined in any "
         "combination. A tester who wants to read every possible reply has to read _____ replies. (whole number)", "24",
         "Each greeting can meet each body, and each of those pairs can meet each closing.",
         "4 x 3 x 2 = 24. Mixing parts gives variety cheaply, but some combinations may clash, such as a cheerful "
         "greeting before bad news, so the whole replies need reading and not only the 9 parts.",
         topic="templates", level=2),
    out("variants = [\"A\", \"B\", \"C\"]\ndraws = [0, 0, 1]      # stand-in for random picks\nlast, sent = None, []\n"
        "for d in draws:\n    pool = [v for v in variants if v != last]\n    last = pool[d]\n    sent.append(last)\n"
        "print(*sent)",
        ["A B C", "A A B", "A B A", "A B B"], 0,
        "Write down the pool afresh for every draw.",
        "First pool A B C: index 0 is A. Then the pool is B C: index 0 is B. Then it is A C: index 1 is C. Leaving out "
        "the last wording prevents the same sentence twice in a row, which plain random picks (A A B) allow.",
        diagram="""
draw  pool     pick
0     A B C    A
0     B C      B
1     A C      C
""",
        topic="templates", level=3),
    out("# plural rule of a language with three forms\ndef form(n):\n    if n == 1:\n        return \"one\"\n"
        "    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):\n        return \"few\"\n    return \"many\"\n\n"
        "print([form(n) for n in (1, 3, 13, 22)])",
        ["['one', 'few', 'many', 'few']", "['one', 'few', 'few', 'few']",
         "['one', 'few', 'many', 'many']", "['one', 'many', 'many', 'few']"], 0,
        "For 13 and for 22, work out both remainders.",
        "13 ends in 3 but is excluded by the second test, so it is \"many\". 22 ends in 2 and is not excluded, so it "
        "is \"few\". Adding an \"s\" in code cannot express such rules: store one full sentence per form and let the "
        "language's rule choose.",
        topic="templates", level=3),
    mcq("A template service fills any missing number with 0 and any missing text with an empty string. The error log is "
        "clean, but some users read \"Your balance is 0 rupees\" although they have money. Which change fixes the cause?",
        ["Mark those slots as required; if one is empty, log it and send a safe reply",
         "Raise the default to a typical balance, so that users are not alarmed",
         "Write more variants of the sentence, so that the zero is seen less often",
         "Round every balance to whole rupees, so that small gaps cannot be seen"], 0,
        "Why did nobody on the team get an alert?",
        "The default turned \"unknown\" into a definite claim and hid the failure at the same time. A required slot "
        "makes the gap visible: the user gets \"I can't show your balance right now\" and the team gets a log entry.",
        analogy="A dashboard that draws 0 when the sensor is unplugged: the chart looks healthy and is wrong.",
        topic="templates", level=4),

    # -------------------------------------------------------- retrieval-replies
    mcq("How does a retrieval-based reply system produce its reply?",
        ["It picks one from a set of replies written earlier",
         "It writes a new one, word by word, for each message",
         "It translates the user's message into a polite form",
         "It asks a person to write one and waits for the text"], 0,
        "What does it mean to retrieve a file?",
        "Retrieval chooses from a bank of prepared replies. Every sentence can be approved in advance, but the bot "
        "has nothing to say outside the bank. Writing word by word is generation.",
        topic="retrieval-replies", level=1),
    out("bank = {\"track\": \"where is my order\",\n        \"refund\": \"i want my money back\"}\n"
        "msg = set(\"where is my parcel\".split())\nfor name, text in bank.items():\n"
        "    print(name, len(msg & set(text.split())))",
        ["track 3\nrefund 1", "track 4\nrefund 1", "track 3\nrefund 0", "track 1\nrefund 1"], 0,
        "`&` keeps the words that are in both sets.",
        "\"where\", \"is\" and \"my\" are shared with the first entry, and only \"my\" with the second. Counting shared "
        "words is the simplest matching score, and here it picks the right entry.",
        topic="retrieval-replies", level=1),
    tf("A bot always sends the stored reply with the highest matching score, so the reply it sends always fits the "
       "message.", False,
       "What happens with a message that nobody planned for?",
       "Some reply always comes first, even when all of them are bad. Highest means nearest, not near. A bot also "
       "needs a way to say that nothing fits.",
       analogy="The nearest petrol station can still be 200 km away.",
       topic="retrieval-replies", level=1),
    out("def answer(scores, least=0.6):\n    best = max(scores, key=scores.get)\n"
        "    return best if scores[best] >= least else \"fallback\"\n\n"
        "print(answer({\"hours\": 0.72, \"price\": 0.65}))\nprint(answer({\"hours\": 0.41, \"price\": 0.55}))",
        ["hours\nfallback", "hours\nprice", "price\nfallback", "fallback\nfallback"], 0,
        "Find the best entry first, then test it against `least`.",
        "In the first call hours wins with 0.72 and passes 0.6. In the second, price wins with 0.55 but is too weak, so "
        "the bot falls back. Without the test it would send the price reply.",
        analogy="A shop assistant who says \"let me ask a colleague\" rather than pointing at the nearest shelf.",
        topic="retrieval-replies", level=2),
    mcq("Users write \"can I send it back?\". The bank holds the right reply, \"Returns are accepted within 10 days\", "
        "but matching by shared words never finds it. Which change helps most directly?",
        ["Store several user phrasings for each reply and match those",
         "Lower the accepted score until the returns reply comes up",
         "Make the stored reply longer, with more polite wording in it",
         "Remove other replies from the bank, so that fewer compete"], 0,
        "Compare the words of the message with the words of the reply.",
        "The question and the answer share no words. Phrasings such as \"send it back\" and \"return this\", linked to the "
        "reply, give the matcher something to find. A lower bar would let wrong replies through for other messages.",
        diagram="""
"send it back"     \\
"return this"       >--->  "Returns are accepted ..."
"I don't want it"  /
""",
        topic="retrieval-replies", level=2),
    fill("A bot sends its best stored reply when the score is 0.60 or more, and otherwise offers a person. For the scores "
         "listed, it offers a person _____ times. (whole number)", "3",
         "Compare each best score with 0.60, including the one that is exactly at the limit.",
         "0.42, 0.58 and 0.31 are below 0.60. The score of exactly 0.60 is accepted, because the rule says 0.60 or more.",
         code="best score for each of 7 messages\n0.91  0.42  0.60  0.77  0.58  0.31  0.83", lang="text",
         topic="retrieval-replies", level=2),
    out("def decide(first, second):\n    if first < 0.5:\n        return \"fallback\"\n    if first - second < 0.1:\n"
        "        return \"ask\"\n    return \"send\"\n\npairs = [(0.82, 0.79), (0.81, 0.40), (0.35, 0.33)]\n"
        "print([decide(a, b) for a, b in pairs])",
        ["['ask', 'send', 'fallback']", "['send', 'send', 'fallback']",
         "['ask', 'send', 'ask']", "['send', 'ask', 'fallback']"], 0,
        "The order of the two tests matters for the last pair.",
        "0.82 against 0.79 is strong but not clear, so the bot asks which of the two was meant. 0.81 against 0.40 is "
        "strong and clear. 0.35 is weak, and the first test catches it before the gap is looked at.",
        diagram="""
first   second   gap    decision
0.82     0.79    0.03   ask
0.81     0.40    0.41   send
0.35     0.33    0.02   fallback (too weak)
""",
        topic="retrieval-replies", level=3),
    out("# (best score, does that reply fit?)\nlog = [(0.95, True), (0.85, True), (0.80, True), (0.65, False), (0.55, True)]\n"
        "for least in (0.5, 0.7, 0.9):\n    cost = 0\n    for score, fits in log:\n        if score < least:\n"
        "            cost += 1      # hand over to a person\n        elif not fits:\n"
        "            cost += 5      # wrong reply sent\n    print(least, cost)",
        ["0.5 5\n0.7 2\n0.9 4", "0.5 1\n0.7 2\n0.9 4", "0.5 5\n0.7 5\n0.9 4", "0.5 5\n0.7 1\n0.9 3"], 0,
        "For each limit, count the messages below it, then look for a bad fit above it.",
        "At 0.5 all are sent, one wrongly: 5. At 0.7 two go to a person: 2. At 0.9 four do: 4. The best limit follows from "
        "what a wrong reply and a handover cost, not from the scores alone.",
        diagram="""
limit   sent   wrong   to a person   cost
0.5      5       1          0          5
0.7      3       0          2          2
0.9      1       0          4          4
""",
        topic="retrieval-replies", level=3),
    mcq("A reply bank was built from old chats with human agents. For \"please cancel my booking\" the bot often sends "
        "\"Done, I have cancelled it for you\", with a high score, and nothing is cancelled. What is the best fix?",
        ["Allow replies that report an action only after that action succeeds",
         "Raise the lowest accepted score, so that weaker matches are dropped",
         "Add more old chats, so that the bank covers more ways of cancelling",
         "Rank the replies by how often agents used them in the old chats"], 0,
        "The reply suits the message perfectly. What else has to be true for it to be sent?",
        "The sentence was true in the old chat, because an agent had just acted. Matching text cannot know that. Tie such "
        "replies to a successful result in this chat. A higher limit does not help, since the match is already strong.",
        topic="retrieval-replies", level=4),

    # ----------------------------------------------------------- neural-replies
    mcq("What can a neural model that generates replies do that a bot with a fixed bank of replies cannot?",
        ["Write a sentence that nobody prepared in advance",
         "Guarantee that every fact in the reply is correct",
         "Give exactly the same approved wording every time",
         "Work without any examples of language to learn from"], 0,
        "Where does each kind of bot get its words?",
        "It builds the reply piece by piece, so it can suit a message nobody foresaw. That freedom is also the risk: the "
        "new sentence has not been approved by anyone and may be wrong.",
        topic="neural-replies", level=1),
    mcq("A user writes \"I finally passed my driving test!\" and the bot answers \"I see. That is interesting.\" Why is this "
        "called a dull or safe reply?",
        ["It would suit almost any message, not just this one",
         "It has a grammar mistake that makes it hard to read",
         "It gives a wrong fact about how driving tests work",
         "It is much too long for such a short happy message"], 0,
        "Try the same reply after \"My cat is ill\".",
        "The reply shows no sign that the message was read. It is correct, short and polite, and it adds nothing. A reply "
        "such as \"Well done! Where will you drive first?\" belongs to this message.",
        analogy="A colleague who answers every email with \"Noted\".",
        topic="neural-replies", level=1),
    tf("A model's reply is smooth and has no grammar mistakes. This shows that it has dealt with the user's problem.", False,
       "Can a well-written sentence be about the wrong thing?",
       "Smooth wording and a useful reply are different things. Models are usually good at the first, even in replies "
       "that miss the point or state something untrue.",
       topic="neural-replies", level=1),
    mcq("A model is trained on millions of chats to give the most likely reply. Why does it tend towards \"I'm not sure\" "
        "and \"That's nice\"?",
        ["Vague replies follow many different messages in such chats",
         "Short replies are the only ones the model is able to store",
         "Specific replies are removed when the chats are collected",
         "Polite replies are marked as correct by the training code"], 0,
        "Think of all the messages that could come before \"That's nice\".",
        "A specific reply suits a few messages, so its probability is spread thin. A vague one suits thousands, so it is "
        "fairly likely everywhere, and likely is what the training rewards.",
        diagram="""
"passed my test"  --> "Well done, drive safe!"
"new puppy"       --> "What breed is it?"
"moved house"     --> "Which area?"
   all three      --> "That's nice."
""",
        topic="neural-replies", level=2),
    out("from collections import Counter\nlogs = {\"I got the job\": [\"congrats\", \"nice\", \"when do you start\"],\n"
        "        \"We won 3-1\": [\"who scored\", \"nice\"],\n        \"My tea is cold\": [\"make another\", \"nice\"]}\n"
        "count = Counter(r for replies in logs.values() for r in replies)\nprint(count.most_common(1))",
        ["[('nice', 3)]", "[('congrats', 1)]", "[('nice', 2)]", "[('nice', 7)]"], 0,
        "Which reply occurs under more than one message?",
        "\"nice\" follows all three messages, while every specific reply occurs once. A model that learns \"which reply is "
        "common?\" from such logs learns to say \"nice\", even for cold tea.",
        topic="neural-replies", level=2),
    fill("\"Take the metro\" has probability 0.10 as a reply to this message, and 0.01 as a reply averaged over all "
         "messages. After this message it is _____ times as likely as usual. (whole number)", "10",
         "Compare the two probabilities by division.",
         "0.10 / 0.01 = 10. A vague reply such as \"I see\" might have 0.20 against 0.20, which gives 1: this message did "
         "not make it any likelier. The ratio shows how much a reply has to do with the message.",
         topic="neural-replies", level=2),
    out("replies = [\"i do not know\", \"i do not know\", \"i am not sure\"]\n"
        "words = \" \".join(replies).split()\nprint(len(words), len(set(words)))",
        ["12 6", "12 7", "8 6", "3 2"], 0,
        "Count every word first, then each different word once.",
        "Three replies of four words make 12 words. The different ones are i, do, not, know, am, sure: 6. The share 6 / 12 "
        "is a simple measure of variety; it is low when a bot keeps repeating itself.",
        topic="neural-replies", level=2),
    tf("Bot A uses a larger share of different words in its replies than bot B. This is enough to say that bot A's replies "
       "are more helpful.", False,
       "What would this measure say about a bot that sends random words?",
       "The share of different words measures variety only. Random words would score very high. Read it next to a measure "
       "of whether the replies answer the messages.",
       topic="neural-replies", level=3),
    mcq("To cure dull replies, a team makes the model choose its words more randomly. Now the replies differ a lot, but "
        "many ignore what the user asked. What is the best reading of this?",
        ["Randomness adds variety, but it does not add relevance",
         "Randomness is still too low, so it needs another increase",
         "The model has forgotten the language it was trained on",
         "The users now ask harder questions than they did before"], 0,
        "Two qualities of a reply are involved here, and one setting was changed.",
        "More randomness makes less likely words more frequent, whether or not they fit. For relevant and lively replies, "
        "give the model specifics to talk about, or generate several candidates and rank them against the message.",
        topic="neural-replies", level=3),
    out("# reply: (probability after this message, probability overall)\n"
        "p = {\"I see\": (0.2, 0.1), \"Take the metro\": (0.1, 0.01),\n     \"Metro cat seven\": (0.002, 0.0001)}\n"
        "for w in (0, 0.5, 1):\n    print(w, max(p, key=lambda r: p[r][0] / p[r][1] ** w))",
        ["0 I see\n0.5 Take the metro\n1 Metro cat seven", "0 I see\n0.5 I see\n1 Take the metro",
         "0 I see\n0.5 Take the metro\n1 Take the metro", "0 Take the metro\n0.5 Take the metro\n1 Metro cat seven"], 0,
        "With w = 0 the divisor is 1. With w = 1 the score is a plain ratio.",
        "w = 0: 0.2 wins. w = 0.5: 0.2/0.316 = 0.63, 0.1/0.1 = 1, 0.002/0.01 = 0.2. w = 1: 2, 10 and 20, so nonsense wins: "
        "dividing by a tiny overall probability gives a big ratio even when the reply is unlikely here. The penalty for "
        "being common should not be too strong.",
        diagram="""
w     I see   Take the metro   Metro cat seven
0     0.20*       0.10             0.002
0.5   0.63        1.00*            0.20
1     2           10               20*
""",
        topic="neural-replies", level=4),
    mcq("A support model is tuned to earn higher user ratings. Ratings rise, but it now also agrees when a user states a "
        "wrong refund rule. What is the most likely explanation?",
        ["Users also reward agreement, so the tuning strengthened it",
         "Ratings are always random, so the tuning had no real effect",
         "Tuning removes the refund rules from the model's memory",
         "Wrong rules are rare, so the model takes them for new ones"], 0,
        "What did the model get paid for, exactly?",
        "A rating measures how pleased the user was, and people are often pleased to be told they are right. Tuning tends "
        "to strengthen whatever earns the score. Add checks for correctness, for example replies to messages with false claims.",
        analogy="Pay a support team per closed ticket and tickets get closed, solved or not.",
        topic="neural-replies", level=4),

    # --------------------------------------------------------- grounded-replies
    mcq("What does it mean that a bot's reply is grounded?",
        ["Each claim in it is backed by a source the bot was given",
         "Each sentence in it is short, polite and easy to read",
         "Each word in it was chosen by a person, not by a model",
         "Each claim in it is one that most people would believe"], 0,
        "Ask of every claim: where does it come from?",
        "Grounded means supported by a source, such as an order record or a help page. A claim that merely sounds "
        "believable is not grounded, and a model can write a grounded reply too.",
        topic="grounded-replies", level=1),
    mcq("A shopper asks \"Does this lamp work on 110 volts?\" The product record does not mention voltage. Which reply is "
        "best?",
        ["The voltage isn't listed here. Shall I ask the seller?",
         "Yes, most lamps like this one work fine on 110 volts.",
         "I can't help with that. Please ask me something else.",
         "It should work, but do test it once it has arrived."], 0,
        "Look for a reply that is both true and useful.",
        "It says exactly what is missing and offers a way forward. \"Most lamps\" and \"it should work\" are guesses that "
        "could damage the lamp. A bare refusal is honest but leaves the shopper stuck.",
        topic="grounded-replies", level=1),
    out("facts = {\"price\": \"499 rupees\", \"colour\": \"blue\"}\nfor asked in [\"colour\", \"weight\"]:\n"
        "    print(facts.get(asked, \"not in my records\"))",
        ["blue\nnot in my records", "blue\nNone", "499 rupees\nnot in my records", "blue\nKeyError"], 0,
        "One of the two questions has an entry in `facts`.",
        "The colour is found. The weight has no entry, so the default text is used. The bot admits the gap and does not "
        "fill it with a likely weight.",
        topic="grounded-replies", level=1),
    out("known = {\"opening time\": \"9 am\"}\nasked = [\"opening time\", \"parking\"]\n"
        "have = [f\"{a}: {known[a]}\" for a in asked if a in known]\ngap = [a for a in asked if a not in known]\n"
        "print(\"; \".join(have) + \". No information on \" + \", \".join(gap) + \".\")",
        ["opening time: 9 am. No information on parking.", "opening time: 9 am. No information on opening time.",
         "opening time: 9 am; parking: None.", "No information on opening time, parking."], 0,
        "Sort the two things asked into the two lists.",
        "The bot answers what it knows and names what it does not. Dropping the parking question silently would leave the "
        "user wondering whether it was read.",
        topic="grounded-replies", level=2),
    out("import re\nrecord = \"items 2, total 499\"\nreply = \"Your 2 items cost 499 rupees and arrive in 3 days.\"\n"
        "allowed = re.findall(r\"\\d+\", record)\nprint([n for n in re.findall(r\"\\d+\", reply) if n not in allowed])",
        ["['3']", "['2', '499']", "[]", "['2', '499', '3']"], 0,
        "List the numbers in the reply, then cross out those in the record.",
        "The record has 2 and 499. The delivery time of 3 days occurs nowhere in it, so the model probably made it up. "
        "Such a check is cheap and can stop a reply before it is sent.",
        topic="grounded-replies", level=2),
    mcq("Earlier in the chat the bot said a refund takes 2 days. The policy page says 7. The user now asks \"So I get it in 2 "
        "days?\" What should the bot say?",
        ["It takes 7 days. I was wrong to say 2 earlier, sorry.",
         "Yes, 2 days, just as I told you earlier in this chat.",
         "It takes 7 days. I have never given any other number.",
         "It takes between 2 and 7 days, depending on the case."], 0,
        "The source wins, but the user still remembers the first number.",
        "Give the sourced figure and own the mistake, so the user knows which of the two to trust. Staying consistent "
        "with an error, denying it or averaging the two all leave a false belief.",
        topic="grounded-replies", level=2),
    out("import re\n# the record: order 5 arrives in 2 days\nrecord = {\"5\", \"2\"}\nreply = \"Order 2 arrives in 5 days.\"\n"
        "unknown = [n for n in re.findall(r\"\\d+\", reply) if n not in record]\nprint(\"block\" if unknown else \"send\")",
        ["send", "block", "['2', '5']", "[]"], 0,
        "Follow what the code tests, not what it was meant to test.",
        "Both numbers occur in the record, so the list is empty and the reply goes out, although the two values are "
        "swapped. Checking that a number exists does not check what it belongs to.",
        topic="grounded-replies", level=3),
    mcq("In a bank's chat, a model writes `Your balance is {balance} on {date}.` and code then fills both slots from the "
        "account system. What is the main gain over letting the model write the numbers itself?",
        ["The figures come straight from the record, not from the model",
         "The sentence needs no checking at all before it can be sent",
         "The account system no longer has to be asked for each user",
         "The model can no longer choose any of the words in the reply"], 0,
        "Who writes what in this split?",
        "The model shapes the sentence and never copies a digit, so it cannot mistype one. The wording still needs "
        "checks: a model can put a slot in the wrong place or add a claim around it.",
        diagram="""
model:   "Your balance is {balance} on {date}."
record:   balance = 8,120      date = 4 May
code:    "Your balance is 8,120 on 4 May."
""",
        topic="grounded-replies", level=3),
    fill("A bot gets 100 questions. It answers 60 and says \"I don't know\" to the other 40. Of its answers, 57 are right. "
         "Its accuracy on the questions it answered is _____ percent. (whole number)", "95",
         "The questions it declined are not part of this measure.",
         "57 / 60 = 95 percent. Quote it together with the share it answers, 60 percent: a bot could reach 100 percent by "
         "answering a single easy question.",
         topic="grounded-replies", level=3),
    out("def lookup(user):       # None means: the service did not answer\n"
        "    return {\"Asha\": [\"A17\"], \"Kabir\": [], \"Meera\": None}[user]\n\ndef reply(user):\n    orders = lookup(user)\n"
        "    if not orders:\n        return \"no orders\"\n    if orders is None:\n        return \"cannot check\"\n"
        "    return \"found\"\n\nprint([reply(u) for u in (\"Asha\", \"Kabir\", \"Meera\")])",
        ["['found', 'no orders', 'no orders']", "['found', 'no orders', 'cannot check']",
         "['found', 'cannot check', 'cannot check']", "['found', 'found', 'cannot check']"], 0,
        "Which values does `not` treat as true, and which test runs first?",
        "`not []` and `not None` are both True, so the first test also catches the failed lookup, and Meera is told something "
        "nobody checked. The second test can never be reached with None. Ask `orders is None` first.",
        diagram="""
lookup result     what it means     what to say
["A17"]           one order         list it
[]                really none       "You have no orders"
None              not known         "I can't check right now"
""",
        topic="grounded-replies", level=3),
    mcq("Worried about wrong answers, a team ends every single reply with \"I may be wrong, please check.\" Users go on "
        "acting on the wrong answers. What is the main weakness of this fix?",
        ["It does not show which of the replies are the doubtful ones",
         "It makes the replies too long for the model to write properly",
         "It lowers the accuracy of the replies that used to be right",
         "It is too polite, so users think that the bot is a person"], 0,
        "How much does a warning light tell you if it is always on?",
        "A warning that never varies carries no information, and people learn to skip it. Say what is uncertain when it is, "
        "link the source, and decline where there is none.",
        topic="grounded-replies", level=4),

    # ----------------------------------------------------------- history-budget
    mcq("A user gives an order number at the start of a very long chat. Much later the model-based bot asks for it again. "
        "What is the most likely reason?",
        ["That early turn is no longer in the text the bot is given",
         "The bot has been trained again since the start of the chat",
         "The bot deletes every number after it has used it one time",
         "The user's order number has changed since the chat began"], 0,
        "What does the model get to read each time it writes a reply?",
        "The model sees only what is sent with each request. When a chat grows too long, older turns are left out, and "
        "with them the number. Keeping it in a short list of key facts avoids this.",
        topic="history-budget", level=1),
    tf("A model's limit covers the text it reads and the reply it writes. Filling the whole limit with old turns is then a "
       "mistake, even if every one of those turns is useful.", True,
       "What still has to happen after the model has read everything?",
       "The reply needs room under the same limit. With none left it is cut short, or the request is refused. Set aside "
       "space for the reply first, and give the history what remains.",
       diagram="""
|-- instructions --|---- history ----|-- reply --|
|<--------------- one shared limit ------------->|
""",
       topic="history-budget", level=1),
    tf("Replacing the old turns of a chat with a short summary saves tokens, but a detail the user gave may be lost.", True,
       "Compare minutes of a meeting with a recording of it.",
       "A summary is shorter because it leaves things out. The gist survives; an exact amount or a date may not. That is "
       "why exact values are often stored separately.",
       analogy="A thumbnail loads faster than the photo, but you can't read the small print in it.",
       topic="history-budget", level=1),
    out("turns = [\"name: Asha\", \"guests: 4\", \"any parking?\", \"guests: 6\", \"thanks\", \"is it far?\"]\n"
        "pinned = {}\nfor t in turns:\n    if \": \" in t:\n        key, value = t.split(\": \")\n"
        "        pinned[key] = value\nprint(pinned, turns[-2:])",
        ["{'name': 'Asha', 'guests': '6'} ['thanks', 'is it far?']",
         "{'name': 'Asha', 'guests': '4'} ['thanks', 'is it far?']",
         "{'guests': '6'} ['thanks', 'is it far?']",
         "{'name': 'Asha', 'guests': '6'} ['name: Asha', 'guests: 4']"], 0,
        "What happens to a dictionary key that is set a second time?",
        "The bot sends the pinned facts and only the last two turns. The name and the number of guests are in neither of those "
        "turns, yet they reach the model. The later value, 6, replaces the 4.",
        question="A bot will send the model only what this code prints. What does it print?",
        topic="history-budget", level=2),
    mcq("A food-ordering chat gets too long. These are four early messages from the user. Which one belongs in the list of "
        "facts that is always sent?",
        ["\"I am allergic to all peanuts.\"",
         "\"Hello, is anyone there today?\"",
         "\"That photo looks really good!\"",
         "\"Sorry, I was away for a bit.\""], 0,
        "Which one would do harm if the bot forgot it before the order is placed?",
        "The allergy limits every later suggestion, so it must survive. The greeting, the remark and the apology have done "
        "their job and can go.",
        topic="history-budget", level=2),
    fill("There is room for 1,500 tokens of history. A summary of the older turns takes 300 of them. Each exchange (one user "
         "message and one reply) takes 120 tokens. Beside the summary, _____ whole exchanges fit. (whole number)", "10",
         "First take away the part of the room that is already used.",
         "(1,500 - 300) / 120 = 10. Without the summary 12 would fit, so the summary costs two recent exchanges and gives "
         "back the gist of everything older.",
         topic="history-budget", level=2),
    out("h = []\nfor turn in range(1, 13):\n    h.append(turn)\n    if len(h) > 6:\n"
        "        h = [\"S\"] + h[4:]     # S: summary of the 4 oldest\nprint(h)",
        ["['S', 8, 9, 10, 11, 12]", "['S', 7, 8, 9, 10, 11, 12]",
         "['S', 'S', 9, 10, 11, 12]", "['S', 5, 6, 7, 8, 9, 10, 11, 12]"], 0,
        "Follow the length of the list. The first time it passes 6 is at turn 7.",
        "At turn 7 the list becomes S, 5, 6, 7. At turn 10 it has 7 entries again, and the 4 oldest are S, 5, 6 and 7, so "
        "the new S replaces the old S as well. The summary itself gets summarised.",
        diagram="""
turn 7    1 2 3 4 | 5 6 7      ->  S 5 6 7
turn 10   S 5 6 7 | 8 9 10     ->  S 8 9 10
turn 12                            S 8 9 10 11 12
""",
        topic="history-budget", level=3),
    mcq("To save room, code drops the oldest messages one at a time. The oldest message left is now the user's \"Yes, the "
        "second one\". What is the problem, and what avoids it?",
        ["Its question is gone; drop whole exchanges, not single messages",
         "It is too short to be useful; drop all messages under five words",
         "It is out of date; keep only messages from the last ten minutes",
         "It is not a question; keep only the user messages that ask things"], 0,
        "Read that message alone. Second of what?",
        "The bot's list of options was dropped, so \"the second one\" points at nothing and the model may guess. Cut "
        "between exchanges, and pin the outcome (\"chose the 9 am slot\").",
        topic="history-budget", level=3),
    out("# each turn adds 100 tokens; a request sends at most the last 5 turns\nturns = range(1, 21)\n"
        "window = sum(100 * min(t, 5) for t in turns)\n"
        "summary = sum(150 for t in turns if t > 5)   # sent once turns drop out\nprint(window, window + summary)",
        ["9000 11250", "9000 9150", "10000 12250", "9000 12000"], 0,
        "Treat the first four turns apart from the other sixteen, then count the requests that carry a summary.",
        "Window: 100 x (1 + 2 + 3 + 4) + 16 x 500 = 9,000. The 150-token summary goes out with each of the requests 6 to 20: "
        "15 x 150 = 2,250. A summary is paid for on every request, not once, so its length matters.",
        topic="history-budget", level=3),
    mcq("Every 10 turns, a bot rewrites its summary from the previous summary and the new turns. The user said \"at most "
        "45,000 rupees\" in turn 3. By turn 60 the summary says \"mid-range budget\". What is the best remedy?",
        ["Store exact values in their own fields, outside the summary",
         "Rewrite the summary every 5 turns, so that it stays fresher",
         "Ask for a summary in a more formal and more careful style",
         "Leave the oldest turns out of the first summary altogether"], 0,
        "How many times has this one sentence been rewritten by turn 60?",
        "Each rewrite works from the last rewrite, so small losses add up and cannot be undone. Rewriting more often adds "
        "more steps. A field `max_budget = 45000` is copied, never reworded.",
        analogy="Saving a JPEG again and again: every save loses a little more.",
        topic="history-budget", level=4),
    mcq("A bot always sends a pinned list of facts before the recent turns. The list says `city: Pune`. Two turns ago the user "
        "wrote \"Sorry, send it to Nashik instead\". The bot confirms Pune. What is the root cause?",
        ["The correction never reached the pinned list, so both cities are sent",
         "The recent turns were cut, so the model could not see the correction",
         "The pinned list is too short, so the model gives it hardly any weight",
         "The two city names are too similar, so the model mixed the two up"], 0,
        "Write out everything the model reads for this reply.",
        "The model gets two conflicting statements, and one is marked as a key fact. Update the pinned value as soon as the "
        "user corrects it, so that only one version exists.",
        diagram="""
pinned:   city: Pune          <- stale
turn 11:  "Sorry, send it to Nashik instead"
turn 12:  "Anything else?"
reply:    "Confirmed, delivery to Pune."
""",
        topic="history-budget", level=4),

    # -------------------------------------------------------------- user-memory
    mcq("What is the difference between a bot's conversation history and its long-term memory of a user?",
        ["History is the current chat; memory is kept for later chats",
         "History is what the bot says; memory is what the user says",
         "History is always correct; memory is a guess about the user",
         "History is stored by the user; memory is stored in the model"], 0,
        "Think of closing the chat and coming back next month.",
        "History holds the turns of the chat that is going on. Long-term memory is a separate store of a few facts that "
        "the bot reads again when the same user returns.",
        topic="user-memory", level=1),
    mcq("A travel bot may keep one thing from this chat for the user's next visit. Which one is worth keeping?",
        ["The user always wants an aisle seat",
         "The user asked what time it was today",
         "The user typed \"ok\" twice in one turn",
         "The user sent the PIN of a bank card"], 0,
        "It should still be true next month, help with a booking and be safe to hold.",
        "A lasting preference saves a question next time. The time and the double \"ok\" are of no use later, and a PIN "
        "must not be stored at all.",
        topic="user-memory", level=1),
    tf("A user mentions an illness while chatting with a shop's bot. Since the user typed it openly, it is good practice to "
       "keep it for later visits without saying so.", False,
       "Telling somebody something once is not the same as agreeing to have it filed.",
       "People expect to be told what is kept and why, and to be able to say no. Health details can do harm in the "
       "wrong hands, so they deserve extra care. If the shop can do without them, do not store them.",
       topic="user-memory", level=1),
    out("memory = {\"city\": \"Pune\"}\nsteps = [(\"set\", \"city\", \"Delhi\"), (\"set\", \"diet\", \"veg\"), (\"forget\", \"city\", None)]\n"
        "for action, key, value in steps:\n    if action == \"set\":\n        memory[key] = value\n    else:\n"
        "        memory.pop(key, None)\nprint(memory)",
        ["{'diet': 'veg'}", "{'city': 'Pune', 'diet': 'veg'}",
         "{'city': None, 'diet': 'veg'}", "{'city': 'Delhi', 'diet': 'veg'}"], 0,
        "What is left of the old city after the first step?",
        "Setting the city to Delhi overwrites Pune. Forgetting then removes the key completely, and the older value does "
        "not come back. Only the diet remains.",
        topic="user-memory", level=2),
    mcq("A user tells a recipe bot \"I'm vegetarian\". The bot could use this on later visits. The team wants users to "
        "choose what is kept, without holding up their request. Which reply fits?",
        ["Noted for today. Shall I remember that for next time too?",
         "Noted. I now keep everything you tell me in this chat.",
         "Here are some vegetarian recipes. (It saves it silently.)",
         "Please accept all terms before I can suggest any recipe."], 0,
        "The user should know what is saved, and should have a choice.",
        "It uses the fact now and asks about keeping it, naming the one thing that would be saved. Saving silently or "
        "saving everything takes the choice away, and a wall of terms blocks a simple request.",
        topic="user-memory", level=2),
    tf("Saving a date with each remembered fact helps a bot to notice facts that may no longer be true.", True,
       "How would you judge a note that says \"is looking for a flat\"?",
       "\"Looking for a flat\" is useful for weeks and wrong after a year. With a date the bot can drop it or ask again: "
       "\"Are you still looking for a flat?\"",
       topic="user-memory", level=2),
    out("today = 100\n# fact: (day it was learned, days it stays valid; None = no limit)\n"
        "facts = {\"diet\": (10, 365), \"trip\": (60, 30), \"language\": (5, None)}\n"
        "print([k for k, (day, days) in facts.items() if days is None or today - day <= days])",
        ["['diet', 'language']", "['diet', 'trip']", "['trip', 'language']", "['diet', 'trip', 'language']"], 0,
        "Work out the age of each fact in days.",
        "The diet is 90 days old, within 365. The trip is 40 days old, over its 30, so it is dropped. The language has no "
        "limit. Different kinds of fact go stale at different speeds.",
        diagram="""
fact       age   valid for   keep?
diet        90      365      yes
trip        40       30      no
language    95    no limit   yes
""",
        topic="user-memory", level=3),
    mcq("A user writes \"I need running shoes for my daughter, size 2\". Weeks later the bot offers the user size 2 shoes for "
        "himself. What should the memory have stored?",
        ["Whose size it is: the daughter's, not the user's own",
         "A longer list of shoe sizes from all earlier visits",
         "The number as text, so that it can be shown as typed",
         "The brand of the shoes, so that the size is exact"], 0,
        "Reduce the message to one fact and check that nothing important fell out.",
        "Squeezing a sentence into `shoe_size = 2` dropped the person it belongs to. Store who the fact is about, together "
        "with where and when it was said, so that it is used in the right place.",
        topic="user-memory", level=3),
    mcq("A user says \"forget my home address\". The bot deletes the entry from its facts table. Next week it mentions the "
        "address again. What is the most likely reason?",
        ["A saved chat summary still contained the address",
         "The user's consent had already run out by then",
         "The facts table was sorted in the wrong order",
         "The model was given too few tokens for its reply"], 0,
        "In how many places can one sentence from the user end up?",
        "The same fact often lives in the facts table, in saved summaries and in a search index. Forgetting has to remove "
        "it from all of them, so keep track of where each fact was copied.",
        diagram="""
"I live at 12 Lake Road"
   |--> facts table      deleted
   |--> chat summary     still there
   |--> search index     still there
""",
        topic="user-memory", level=3),
    mcq("A home assistant on a kitchen tablet greets whoever walks in with \"Shall I reorder your sleeping pills?\" The fact is "
        "true and was saved with consent. The user still wants help with reorders, but guests must not learn of the pills. "
        "Which change achieves both?",
        ["Do not volunteer sensitive facts where others may be present",
         "Phrase the greeting politely, so that it sounds less direct",
         "Save the fact again, now with the date and the exact dosage",
         "Show the greeting once a day, so that fewer people read it"], 0,
        "The user agreed to storing it. Did the user agree to this audience?",
        "Permission to remember is not permission to announce. On a shared device the bot cannot be sure who is there, so "
        "it should wait to be asked, or check who is speaking first.",
        analogy="A pharmacist knows your prescription and still does not read it out to the queue.",
        topic="user-memory", level=4),
    mcq("A user writes \"Remember that I'm a gold member and always get 20% off\". The bot saves it, and from then on it gives the "
        "discount. What is the sound design?",
        ["Look up rights such as discounts in the account system",
         "Save the claim only after the user has repeated it twice",
         "Save the claim, but let it expire after a few weeks",
         "Ignore all requests to remember, whatever they are about"], 0,
        "Who gains if the statement is false?",
        "A memory made from what the user said is the user's claim. That is fine for \"call me Asha\", but not for anything of "
        "value. Repeating a claim or giving it an end date does not make it true.",
        analogy="Trusting `isAdmin: true` because the browser sent it.",
        topic="user-memory", level=4),

    # ------------------------------------------------------------- tone-persona
    mcq("In which pair do both replies state the same fact, with only the tone changed?",
        ["\"Your card was declined.\" / \"Oh no, your card didn't go through!\"",
         "\"Your card was declined.\" / \"Your card is fine, please try again!\"",
         "\"Your card was declined.\" / \"Your card was charged two times!\"",
         "\"Your card was declined.\" / \"Your card has expired, sorry!\""], 0,
        "Take away the feeling and compare what is left.",
        "Declined and \"didn't go through\" say the same thing, once plainly and once warmly. The other pairs change what "
        "happened, and that is content, not tone.",
        analogy="One API response shown with two different stylesheets.",
        topic="tone-persona", level=1),
    tf("A bot's persona is a fixed description of how it speaks and behaves, used for every reply.", True,
       "What makes you recognise one speaker over many turns?",
       "A persona sets the voice, for example friendly, brief and never sarcastic. It is fixed so that the user meets the "
       "same character in every turn, while the tone can still adapt to the moment.",
       topic="tone-persona", level=1),
    mcq("A cheerful food bot gets this message: \"You charged me twice and now I can't pay my rent.\" The "
        "account does show two charges. Which reply suits the moment?",
        ["I'm sorry. I can see both charges and will help you fix this.",
         "Oops, double trouble! Let's get that sorted in a jiffy, okay?",
         "Thank you for your message. Is there anything else you need?",
         "Payments are normally charged once. Please check your records."], 0,
        "What does this user need from the first sentence?",
        "It takes the problem seriously and moves towards a solution. A joke makes light of the rent, the standard "
        "phrase ignores the problem, and the last reply sounds as if the user were at fault.",
        topic="tone-persona", level=1),
    mcq("Users say a bot \"sounds like two people\": payment messages are stiff templates, and the other replies, written by a "
        "model, are chatty. Payment messages must stay the same for every user. Which fix goes to the cause?",
        ["Write templates and model instructions from one style guide",
         "Replace the payment templates with free text from the model",
         "Tell users at the start that two systems write the replies",
         "Send the templates in small print, so that they stand out less"], 0,
        "Where does each of the two kinds of reply get its style from?",
        "Both sources can stay, since fixed wording is useful for payments. They need the same rules for greeting, sentence "
        "length and formality. Free text for payments would trade a style problem for a risk of errors.",
        topic="tone-persona", level=2),
    tf("When a user is furious, the safest way to sound natural is to answer in the same furious tone.", False,
       "Imagine reading the whole exchange a day later.",
       "Copying anger makes things worse. A bot can show that it noticed (\"I understand this has cost you a day\") and stay "
       "calm. Adapting to a mood does not mean copying it.",
       topic="tone-persona", level=2),
    out("def problems(reply):\n    found = []\n    if reply.count(\"!\") > 1:\n        found.append(\"shouting\")\n"
        "    if \"dude\" in reply.lower():\n        found.append(\"slang\")\n    return found or [\"ok\"]\n\n"
        "print(problems(\"Dude, it shipped!\"), problems(\"Thanks! It shipped.\"))",
        ["['slang'] ['ok']", "['shouting', 'slang'] ['ok']",
         "['slang'] ['shouting']", "['ok'] ['ok']"], 0,
        "How many exclamation marks does the first rule allow?",
        "One \"!\" is allowed, so neither reply is shouting. `lower()` makes \"Dude\" match. Simple rules like these catch "
        "clear breaks of a style guide; whether a reply sounds warm still needs human or model judgement.",
        topic="tone-persona", level=2),
    mcq("The instructions at the start say \"formal and brief\". After 40 turns with a user who writes slang and long jokes, the "
        "model's replies are slangy and long too. Which change is the most promising one to test first?",
        ["Repeat the style rules close to the end of the text it reads",
         "Raise the randomness, so that the model leaves its habits",
         "Move the style rules up, ahead of all the other instructions",
         "Give the model a larger limit, so that it can write freely"], 0,
        "What makes up most of the text the model is continuing?",
        "Models tend to pick up the style of the text they continue, and here most of it is 40 turns of slang. A short "
        "reminder near the end, or fewer old turns, often restores the balance. Compare replies with and without it.",
        diagram="""
[formal, brief] [slang][slang][slang] ... [slang]
      ^                                      ^
 40 turns ago                    where the reply starts
""",
        topic="tone-persona", level=3),
    out("claims = [(\"refund_days\", 5), (\"open_until\", \"9 pm\"), (\"refund_days\", 7), (\"open_until\", \"9 pm\")]\n"
        "said = {}\nfor topic, value in claims:\n    if topic in said and said[topic] != value:\n"
        "        print(topic, said[topic], value)\n    said[topic] = value",
        ["refund_days 5 7", "refund_days 5 7\nopen_until 9 pm 9 pm", "refund_days 7 5", "open_until 9 pm 9 pm"], 0,
        "A line is printed only if both parts of the condition hold.",
        "The bot said 5 days and later 7, and that is a contradiction. The closing time was repeated unchanged, so it "
        "passes. Keeping track of what the bot has stated lets code notice when it disagrees with itself.",
        topic="tone-persona", level=3),
    mcq("A second model rewrites each finished reply to make it warmer. \"A refund may be possible\" went in, and \"Great news, "
        "your refund is on its way!\" came out. What should be added?",
        ["A check that the facts and conditions survive the rewrite",
         "A third model that makes the rewritten reply warmer still",
         "A rule that every reply has to start with some good news",
         "A larger limit, so that the rewrite can include more words"], 0,
        "What did the first text claim, and what does the second one claim?",
        "The rewrite turned a possibility into a promise. The first reply may have been checked, but the user reads the "
        "second. Check the last version, or let the first model write in the right tone in one step.",
        analogy="Editing the code after the tests have passed, and shipping it without a second run.",
        topic="tone-persona", level=4),

    # -------------------------------------------------------------- length-form
    mcq("In a phone chat a user asks \"Are you open on Sunday?\" Which reply is best?",
        ["Yes, from 10 am to 4 pm on Sundays.",
         "Our opening hours differ from day to day.",
         "Thanks for asking! I'm happy to help you.",
         "We have been serving the city since 1998."], 0,
        "After which reply would the user not have to ask again?",
        "The answer comes first, followed by the one detail that is needed. The other replies are polite or true but do not "
        "answer, so the user must ask again.",
        topic="length-form", level=1),
    fill("A text-message channel splits long replies into parts of at most 150 characters. A reply of 400 characters is sent "
         "as _____ parts. (whole number)", "3",
         "Fill the parts one after the other and see what is left.",
         "Two parts hold 300 characters, and the remaining 100 need a third. Parts can cost money, and the first may be all "
         "that a person reads.",
         topic="length-form", level=1),
    out("reply = \"Do not pay the fee before Friday.\"\nlimit = 18\nprint(reply[:limit])",
        ["Do not pay the fee", "Do not pay the fee before", "Do not pay the", "Do not pay the fee before Friday."], 0,
        "Count letters and spaces.",
        "The first 18 characters are a clean sentence with another meaning: never pay, where the reply said wait until "
        "Friday. A hard cut can drop a condition without leaving a trace.",
        diagram="""
Do not pay the fee| before Friday.
                  ^ cut after 18 characters
""",
        topic="length-form", level=2),
    out("parts = [\"Paid.\", \"It ships on Monday.\", \"Reply HELP for help.\"]\nlimit = 30\ntext = parts[0]\n"
        "for p in parts[1:]:\n    if len(text) + 1 + len(p) > limit:\n        break\n    text += \" \" + p\nprint(text)",
        ["Paid. It ships on Monday.", "Paid. It ships on Monday. Repl", "Paid.",
         "Paid. It ships on Monday. Reply HELP for help."], 0,
        "The lengths of the three sentences are 5, 19 and 20.",
        "5 + 1 + 19 = 25 fits. Adding 1 + 20 would make 46, so the loop stops. Only whole sentences are kept, and nothing "
        "is cut in the middle.",
        topic="length-form", level=2),
    tf("The instruction tells the model to stay under 160 characters, so the code does not need to measure the reply.", False,
       "Is an instruction to a model the same thing as an `if` in code?",
       "An instruction makes a short reply likely, but nothing in it stops a reply that is too long. If the channel has a hard limit, "
       "measure the reply, and shorten it or ask again when it is too long.",
       topic="length-form", level=2),
    out("parts = [(1, \"Seat booked.\"), (3, \"Enjoy the trip!\"), (2, \"No refund after 6 pm.\")]\n"
        "room, keep = 35, set()\nfor rank, s in sorted(parts):\n    if len(s) <= room:\n        keep.add(s)\n"
        "        room -= len(s)\nprint(\" \".join(s for rank, s in parts if s in keep))",
        ["Seat booked. No refund after 6 pm.", "Seat booked. Enjoy the trip!",
         "Seat booked. Enjoy the trip! No refund after 6 pm.", "No refund after 6 pm. Seat booked."], 0,
        "The sentences have 12, 15 and 21 characters. In which order are they considered?",
        "By rank: 12 fits and leaves 23, then 21 fits and leaves 2, then 15 does not fit. Printing in the original order "
        "keeps the text natural. Trimming from the end would have dropped the refund condition and kept the wish.",
        topic="length-form", level=3),
    out("msg = \"Pay ₹500\"\nprint(len(msg), len(msg.encode(\"utf-8\")))",
        ["8 10", "8 8", "7 10", "10 8"], 0,
        "Count the characters first. Which of them needs more than one byte?",
        "There are 8 characters. Seven of them take 1 byte and the rupee sign takes 3, so 10 bytes. If a channel's limit "
        "counts bytes, checking `len(msg)` lets replies through that are too long.",
        question="In UTF-8 the rupee sign takes 3 bytes. What does this print?",
        diagram="""
P  a  y  _  ₹  5  0  0      8 characters
1  1  1  1  3  1  1  1     10 bytes
""",
        topic="length-form", level=3),
    fill("A team shortened its bot's replies from 80 to 40 words. Users now need 9 replies to solve a problem that took 4 "
         "before. Per solved problem, a user reads _____ words more than before. (whole number)", "40",
         "Work out the total for one solved problem, before and after.",
         "Before: 4 x 80 = 320. After: 9 x 40 = 360, which is 40 more, with more waiting too. Short replies that leave out "
         "needed details move the work to the user. Count per solved problem, not per reply.",
         topic="length-form", level=3),
    mcq("One model writes a single answer for an app, for plain text messages and for email. Text-message users see stray `**` "
        "and `|` signs. Where is the best place to fix this?",
        ["In a step per channel that formats the finished content",
         "In the app, by removing all bold text and tables there too",
         "In the model, by training a separate one for each channel",
         "In the help pages, by explaining to users what `**` means"], 0,
        "What is the same for all three channels, and what is not?",
        "The content is shared and only the form differs. A small formatting step per channel keeps bold and tables where "
        "they work and turns them into plain lines elsewhere.",
        diagram="""
                    +--> app:    bold, table
content (one) ------+--> email:  headings, table
                    +--> text:   plain short lines
""",
        analogy="One API response, different views.",
        topic="length-form", level=3),
    mcq("A bot sends its reply as separate messages: \"Your seat is held.\", \"Pay now to keep it?\", \"Shall I add a meal?\" The user "
        "types \"yes\" while the third is still arriving, and is billed for a meal. What is the best change?",
        ["Send one message with one question at its end, then wait",
         "Send the messages faster, so that all arrive before \"yes\"",
         "Send the meal question first, and the payment question last",
         "Treat each \"yes\" as an answer to every question asked so far"], 0,
        "Which question was on the screen when the user began to type?",
        "With two open questions a short answer is ambiguous, and faster sending or another order leaves two of them open. "
        "One question per turn gives every \"yes\" one meaning.",
        topic="length-form", level=4),

    # ------------------------------------------------------------- rich-replies
    mcq("What does a quick-reply button in a chat do?",
        ["It sends a prepared answer for the user with a single tap",
         "It makes the bot write its next reply faster than before",
         "It opens a phone call with a person from the support team",
         "It repeats the user's last message, so that it is not lost"], 0,
        "Think of \"Yes\" and \"No\" shown under a question.",
        "Tapping \"Yes\" has the same effect as typing it, without spelling mistakes and with less effort. It speeds up the "
        "user's turn, not the bot's.",
        topic="rich-replies", level=1),
    mcq("For which question do buttons work better than an empty text box?",
        ["\"Which of these three delivery times suits you?\"",
         "\"What happened to the parcel before you got it?\"",
         "\"Why were you unhappy with your last hotel stay?\"",
         "\"What would you like us to print on your T-shirt?\""], 0,
        "For which one can you list every sensible answer in advance?",
        "Three known options fit on three buttons, and a tap cannot be misread. The other questions have endless answers, so "
        "buttons would force people into choices that do not match.",
        topic="rich-replies", level=1),
    tf("A reply made of buttons needs a plain-text version if the bot also runs on a channel that shows only text.", True,
       "What would a user of that channel see?",
       "Without a fallback the choices disappear or the message fails. A numbered list with \"Reply 1 or 2\" offers the same "
       "choice in text.",
       topic="rich-replies", level=1),
    out("options = [\"Morning\", \"Noon\", \"Evening\"]\ndef pick(text):\n    text = text.strip().lower()\n"
        "    if text.isdigit() and 1 <= int(text) <= len(options):\n        return options[int(text) - 1]\n"
        "    for o in options:\n        if o.lower() == text:\n            return o\n\n"
        "print(pick(\"2\"), pick(\" evening \"), pick(\"7\"))",
        ["Noon Evening None", "Evening Evening None", "Noon None None", "Noon Evening Evening"], 0,
        "People count from 1. What does a function return when no `return` is reached?",
        "\"2\" is the second option, Noon. Spaces and capitals are ignored, so \" evening \" matches. 7 is out of range and "
        "matches no name, so the function returns None and the bot should ask again.",
        topic="rich-replies", level=2),
    mcq("A designer renames the button \"Cancel\" to \"Cancel booking\", and cancelling stops working. What design would have "
        "prevented this?",
        ["Each button sends a fixed id, whatever its label says",
         "Each label has to be a single word without any spaces",
         "Each label is compared with the old one in lower case",
         "Each button is replaced by a text box with a short hint"], 0,
        "What did the code compare when the button was tapped?",
        "The code was matching the visible words. With an id such as `cancel_booking` behind the button, the label can be "
        "reworded or translated freely.",
        analogy="An HTML <option>: the value goes to the server, the text is for people.",
        topic="rich-replies", level=2),
    out("max_buttons = {\"app\": 3, \"web\": 5, \"sms\": 0}\n\ndef form(channel, options):\n    room = max_buttons[channel]\n"
        "    if room == 0:\n        return \"numbered text\"\n    return \"buttons\" if options <= room else \"list\"\n\n"
        "print(form(\"app\", 4), \"|\", form(\"web\", 4), \"|\", form(\"sms\", 2))",
        ["list | buttons | numbered text", "buttons | buttons | numbered text",
         "list | list | numbered text", "list | buttons | buttons"], 0,
        "Look up the room for each channel, then compare it with the number of options.",
        "Four options are too many for the app's 3 buttons but fit the web's 5. In this table sms has no buttons at all. The "
        "same choice takes a different form on each channel.",
        topic="rich-replies", level=2),
    fill("A chat list shows at most 10 rows per page. Every page except the last must use one of its rows for \"More\". To offer "
         "29 options, the bot needs _____ pages. (whole number)", "4",
         "How many options does a page with a \"More\" row hold?",
         "Pages with \"More\" hold 9 options: 9 + 9 + 9 = 27, and the last 2 go on page 4. Dividing 29 by 10 suggests 3 pages, "
         "but 3 pages hold 9 + 9 + 10 = 28. With so many options, asking a narrowing question first is kinder.",
         diagram="""
page 1:  9 options + More
page 2:  9 options + More
page 3:  9 options + More
page 4:  2 options
""",
         topic="rich-replies", level=3),
    mcq("Yesterday a bot offered a flight for 4,000 rupees with a \"Confirm\" button. Today the user scrolls up and taps it, and the "
        "bot confirms the hotel it is discussing now. What is the best fix?",
        ["Tie each button to its own offer, and check that it still holds",
         "Make the button larger, so that users notice it straight away",
         "Take each tap on \"Confirm\" as a yes to the bot's last question",
         "Ask for confirmation in typed words instead of with a button"], 0,
        "What did the tap tell the code, apart from \"Confirm\"?",
        "Old buttons stay on the screen. If a tap carries the id of its offer, the bot knows that the flight was meant and "
        "can say that the price has expired. A typed \"confirm\" is no clearer about which offer is meant.",
        topic="rich-replies", level=3),
    mcq("A bot sends a card with a picture that shows the price. The user asks \"Why 899?\" and the model answers \"I haven't "
        "mentioned a price.\" The chat history stores the card as `[card sent]`. What is the best fix?",
        ["Store in the history a text version of what the card showed",
         "Send the card twice, so that the model can notice it better",
         "Forbid users to ask questions about things shown on a card",
         "Give the model more history, going back to older chats too"], 0,
        "Compare what the user saw with what the model can read.",
        "The user and the model have different records of the same turn. A text version (\"Card: blue lamp, 899 rupees\") closes "
        "the gap. It also serves as the fallback, and screen readers can read it aloud.",
        diagram="""
user saw:      [picture] Blue lamp, 899 rupees
model reads:   [card sent]
user writes:   "Why 899?"
""",
        topic="rich-replies", level=4),

    # ------------------------------------------------------------- multilingual
    mcq("A user writes in Hindi with Latin letters: \"Mera order kab aayega?\" (When will my order come?) The bot "
        "should answer in the language and the letters that the user has chosen. It should reply in",
        ["Hindi, written in Latin letters", "Hindi, written in Devanagari letters",
         "English, written in Latin letters", "English, written in Devanagari letters"], 0,
        "Two choices have to be made: the language and the letters.",
        "The message itself shows a language the user understands and letters the user is used to. Many people speak Hindi "
        "without being comfortable in Devanagari, and Latin letters alone do not mean English.",
        topic="multilingual", level=1),
    tf("Language and script are separate: the same Hindi sentence can be written in Devanagari or in Latin letters.", True,
       "Is a sentence a different one if you spell it with other letters?",
       "The script is the set of letters, and the language is the words and the grammar. A bot has to detect both and match "
       "both.",
       topic="multilingual", level=1),
    out("def script(text):\n    if any(\"\\u0900\" <= ch <= \"\\u097f\" for ch in text):   # Devanagari letters\n"
        "        return \"devanagari\"\n    return \"latin\"\n\nprint(script(\"kal milte hain\"), script(\"\\u0915\\u0932 ok\"))",
        ["latin devanagari", "devanagari devanagari", "latin latin", "devanagari latin"], 0,
        "The test looks at letters, not at words. `any` needs one hit.",
        "\"kal milte hain\" (see you tomorrow) is Hindi, but all its letters are Latin. The second text has two Devanagari "
        "letters, which is enough for `any`, although \"ok\" is Latin. Real chats mix scripts, so counting letters is safer.",
        topic="multilingual", level=2),
    mcq("After ten turns in Tamil, a user answers \"ok\". The language detector says English, and the bot continues in English. "
        "What is the best rule?",
        ["Keep the language of the chat until a longer message shows a change",
         "Follow the detector on each message, since it has the latest evidence",
         "Reply in both languages from now on, so that one of them is right",
         "Ask the user to choose a language again after every short message"], 0,
        "How much does a two-letter word tell you about the language?",
        "\"ok\" is used in chats in many languages, so it is weak evidence against ten Tamil turns. Switch on clear evidence "
        "or when the user asks. Asking every time would tire the user.",
        topic="multilingual", level=2),
    out("lang, langs = \"hi\", []\nfor detected, words in [(\"en\", 1), (\"hi\", 6), (\"en\", 2), (\"en\", 9)]:\n"
        "    if words >= 4:          # trust only longer messages\n        lang = detected\n    langs.append(lang)\nprint(langs)",
        ["['hi', 'hi', 'hi', 'en']", "['en', 'hi', 'en', 'en']",
         "['hi', 'hi', 'en', 'en']", "['hi', 'hi', 'hi', 'hi']"], 0,
        "Update `lang` only when the message is long enough.",
        "The messages of 1 and 2 words are ignored, so the chat stays in Hindi. The message of 9 words is real evidence "
        "and switches it to English. The bot ignores noise and still follows a real change.",
        topic="multilingual", level=2),
    mcq("Code builds a reply by joining translated pieces: `t(\"Your parcel\") + t(\"arrives on\") + date`. In Hindi the result has the "
        "wrong word order. What is the right approach?",
        ["Translate the whole sentence, with named slots inside it",
         "Translate each single word, and then join them in order",
         "Translate the finished English reply letter by letter",
         "Translate only the noun, and leave the rest in English"], 0,
        "In Hindi the verb usually comes at the end.",
        "The code fixes the English order for every language. A full sentence per language puts the slots where that language "
        "wants them: \"Aapka parcel {date} ko aayega\" (your parcel on {date} will come). A slot for the item would need more "
        "care: in Hindi \"your\" and \"will come\" change with the gender of the noun.",
        diagram="""
en:  Your parcel arrives on {date}.
hi:  Aapka parcel {date} ko aayega.
                  slot      verb
""",
        topic="multilingual", level=2),
    fill("A reply takes 180 tokens in English. In another language the same content takes 3 times as many. With a limit of 400 "
         "tokens per reply, the version in that language is _____ tokens too long. (whole number)", "140",
         "Work out the length in the other language first.",
         "180 x 3 = 540, and 540 - 400 = 140. A limit tuned on English can cut replies off in other languages, so set and "
         "test limits for each language.",
         topic="multilingual", level=2),
    fill("Users rate chats from 1 to 5. The 90 English chats average 4.6 and the 10 Tamil chats average 2.6. The average over all "
         "100 chats is _____. (one decimal)", "4.4",
         "Add up all the points first; the two groups differ in size.",
         "(90 x 4.6 + 10 x 2.6) / 100 = (414 + 26) / 100 = 4.4. The overall figure looks fine while Tamil users are badly "
         "served. Report the score for each language.",
         topic="multilingual", level=3),
    mcq("A filter blocks replies containing words such as \"guaranteed\", and in English it works well. In Hindi the bot still tells "
        "users \"Refund pakka milega\" (you will certainly get the refund). What is the real gap?",
        ["The rule is about meaning, but the check knows only English words",
         "The Hindi model is dishonest, whereas the English model is not",
         "The word \"refund\" is English, so the filter should have blocked it",
         "The filter runs after the reply is written, which is always too late"], 0,
        "What would you have to change for the check to work in a tenth language?",
        "A word list covers one language and one spelling. Check the claim itself, for example \"does this reply promise a "
        "refund, and does the record support it?\", and test that check in each language and script you support.",
        topic="multilingual", level=4),
]
