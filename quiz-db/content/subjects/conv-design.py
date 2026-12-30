from helpers import mcq, tf, out, fill, lesson

SUBJECT = "conv-design"

TOPICS = [
    ("system-kinds", "Task, question-answering and open chat systems"),
    ("design-approaches", "Rule-based, retrieval, generative and hybrid designs"),
    ("pipeline", "The parts of a pipeline and end-to-end models"),
    ("turns-acts", "Turns and dialogue acts"),
    ("grounding", "Grounding: showing you understood"),
    ("initiative", "Initiative: who leads the conversation"),
    ("prompts-menus", "Opening prompts and menus"),
    ("repair", "Repair when it goes wrong"),
    ("persona-honesty", "Persona, and being honest about being a machine"),
    ("channel-choice", "Chat, voice or an ordinary form"),
]

LESSONS = {
    "system-kinds": lesson(
        "\"Chatbot\" covers very different machines. Knowing which kind you are building tells you what success "
        "looks like, and what the system must be able to do besides talk.",
        ["A task system helps the user finish something specific, such as paying a bill. The conversation should "
         "end when the job is done.",
         "A question-answering system gives information. It changes nothing in the world: it cannot pay the bill, "
         "only explain it.",
         "An open chat system keeps a conversation going on many subjects. No single result marks the end.",
         "For a task, more turns for the same result means more work for the user, not more interest.",
         "Many products mix the three. They must work out what each message needs, because people switch from "
         "asking to doing without warning."],
        example="""
User: What does the gold gym plan cost?      <- question
Bot:  Rs 900 a month.
User: Fine, move me to it from June.         <- task
Bot:  Done. Gold plan from 1 June.
User: Great, my knees will hate you!         <- chat
Bot:  Sorry, knees! Enjoy the classes.
""",
        lang="text",
        trap="Judging every bot by how long people talk to it. Somebody who wants to pay a bill is best served by "
             "a short conversation."),
    "design-approaches": lesson(
        "There are three basic ways to produce a reply: write rules, look one up, or generate one. Each fails in "
        "its own way, so real systems often combine them.",
        ["A rule-based bot checks hand-written patterns, often keywords, and sends the reply tied to the pattern "
         "that matches. Other wordings are missed.",
         "When rules are tried in order, the first match wins. A broad rule placed early hides a narrower one "
         "below it.",
         "A retrieval bot compares the message with a store and returns the closest entry. Every reply can be "
         "checked by people beforehand.",
         "A generative bot composes new text. It copes with new wording, but it can state things that are untrue.",
         "A hybrid splits the work, for example a model for understanding and fixed text for legal wording."],
        example="""
rules = [("parking", "Parking is free."),
         ("dog", "Dogs are welcome.")]
def reply(text):
    for word, answer in rules:
        if word in text.lower():
            return answer
    return "no rule matched"
print(reply("Is there PARKING?"))      # Parking is free.
print(reply("Can I bring my puppy?"))  # no rule matched
""",
        trap="Trusting the closest entry in a store. Something is always closest, even when nothing in the store "
             "answers the question."),
    "pipeline": lesson(
        "A classic dialogue system is a chain of parts, each with one job. Knowing the jobs lets you read a log "
        "and say which part broke.",
        ["Understanding turns the user's words into a structured meaning. State tracking keeps what has been said "
         "so far.",
         "The dialogue policy decides what to do next: ask, answer, or carry out an action. Generation puts that "
         "decision into words.",
         "For voice, speech recognition goes in front and speech synthesis goes at the end.",
         "When every part must be right and errors are unrelated, success rates multiply, so a chain is weaker than "
         "its parts.",
         "An end-to-end model goes from conversation to reply in one learned step. Actions in other systems still "
         "need real calls."],
        example="""
text        "wake me at 6"
understand  set_alarm, time = 06:00
state       {time: 06:00}
policy      create the alarm, then report it
generate    "Alarm set for 6 in the morning."
""",
        lang="text",
        trap="Blaming the understanding part for every bad reply. Read the log from left to right and stop at the "
             "first line that is wrong."),
    "turns-acts": lesson(
        "People do things with words: they ask, request, promise and refuse. A bot that reads only the words and "
        "misses the action will answer the wrong thing.",
        ["A turn is everything one speaker says before the other takes over, even if it is sent as several "
         "messages.",
         "A dialogue act is what the speaker does with an utterance, such as asking, requesting, informing, "
         "agreeing or promising.",
         "The form does not settle the act. \"It is cold in here\" is a statement, and is often a request to close "
         "the window.",
         "Short words such as \"ok\" or \"right\" may show agreement or only that the person is following. The turn "
         "before them helps to tell.",
         "Acts come in pairs: a question expects an answer. A user may ask something first and answer afterwards, "
         "so remember your own question."],
        example="""
Bot:  Shall I wrap it as a gift?      question
User: Does that cost extra?           question (inserted)
Bot:  No, it is free.                 answer to the user
User: Then yes.                       answer to the bot
""",
        lang="text",
        trap="Treating every sentence with a question mark as a request for information. \"Can you open the "
             "gate?\" is a request for action, not a question about ability."),
    "grounding": lesson(
        "In a conversation, being understood is not enough: the other side must be able to see it. Grounding is "
        "the work both sides do to make sure they mean the same thing.",
        ["Good feedback carries content. Repeating the detail you took from the message lets the user notice a "
         "mistake at once.",
         "\"OK\" or \"Got it\" shows that something arrived, not that it was understood correctly.",
         "You can put the feedback inside the next question, which costs no extra turn.",
         "Repeat what is new or was changed. Saying everything again each time is slow and hides the important "
         "part.",
         "Saying it in other words shows more understanding than copying the user's words back."],
        example="""
User: Water the plants every 3 days.

Weak:    Okay! Which room?
Better:  Every 3 days. Which room?

If the bot had read "8 days", only the second reply
would let the user see the mistake.
""",
        lang="text",
        trap="Checking each detail in a separate turn. For cheap, easily changed things, users grow tired of "
             "saying yes and leave."),
    "initiative": lesson(
        "In any conversation somebody is steering. Deciding who leads, and when the lead may change hands, shapes "
        "how fast and how safe a dialogue feels.",
        ["System initiative: the system asks and the user answers. It suits people who are new to the task or "
         "under stress.",
         "User initiative: the user says what they want in their own order, and the system follows.",
         "Mixed initiative: either side can lead. The user may give several details at once or ask something, and "
         "the system asks for the rest.",
         "Do not ask for something the user has already said.",
         "After a side question the system should return to the unfinished job."],
        example="""
wanted = ["size", "colour", "address"]
said = {"colour": "blue"}
for item in wanted:
    if item in said:
        print("have", item)
    else:
        print("ask", item)
# ask size
# have colour
# ask address
""",
        trap="Thinking that a fully open start is always faster. People who do not know which details are needed "
             "leave them out, and the system has to ask anyway."),
    "prompts-menus": lesson(
        "The first message decides what people type next. A clear opening and a well-shaped menu prevent many "
        "errors that no model could repair later.",
        ["A useful opening says what the system can do and finishes with one clear question.",
         "Menu labels should be the users' words and should not overlap. If two labels could hold the same "
         "request, people guess.",
         "If every screen has b options, d screens lead to at most b x b x ... (d times) different ends.",
         "In a spoken list, put the popular choices first, because callers must listen to everything before "
         "theirs.",
         "Each extra level is another chance to choose wrongly, so a very deep menu loses people."],
        example="""
per_screen = 5
for screens in (1, 2, 3):
    print(screens, "screens reach", per_screen ** screens)
# 1 screens reach 5
# 2 screens reach 25
# 3 screens reach 125
""",
        trap="Opening with \"Ask me anything\". It invites requests that the system cannot handle, and the first "
             "thing the user meets is a failure."),
    "repair": lesson(
        "Every system misunderstands sometimes. What it says next decides whether the user recovers or gives up.",
        ["A non-understanding is when the system knows that it has no reading. Its reply is called a fallback.",
         "A misunderstanding is when it acts on a wrong reading. It does not notice; usually the user's "
         "correction is what brings it to light.",
         "Say what is needed and add something new each time: a rephrased question, then an example or choices.",
         "There must be a last step, such as another route or a person, so that nobody is stuck in a loop.",
         "Counting failures in a row and counting failures in the whole task answer different questions."],
        example="""
Bot:  Which floor is the leak on?
User: where the lab is
Bot:  I need a floor number, for example 2.
User: no idea
Bot:  No problem. I will send this to the front desk,
      who can find the lab.
""",
        lang="text",
        trap="Sending \"I did not understand\" again and again. The user learns nothing new and tends to repeat "
             "the same words, only louder."),
    "persona-honesty": lesson(
        "Users give every talking system a character, planned or not. Plan it, and keep it truthful, so that "
        "people know what they are dealing with.",
        ["A persona is the steady character of a system: its manner, its choice of words, perhaps a name.",
         "Its purpose is consistency. It is not a costume for passing as a member of staff.",
         "Say early and plainly that the system is automated. A human name or a photo does not say so.",
         "Never invent experience. A machine has not eaten the soup or slept in the hotel.",
         "The name, picture and manner should fit what the system can really do, because users expect skills to "
         "match."],
        example="""
Name only:   "Hello, this is Kabir."
Honest:      "Hello, I am Kabir, an automated helper."

False:       "I always take this train myself."
Honest:      "This train ran on time on 27 of 30 days."
""",
        lang="text",
        trap="Reading a high rating as proof of good advice. A warm, sure voice is liked even when it is wrong, "
             "and people tend to check it less."),
    "channel-choice": lesson(
        "A conversation is one kind of interface among several. Sometimes the best chatbot is a plain form with "
        "good labels.",
        ["A form shows every field at once. It suits known details, and any field can be corrected directly.",
         "A chat suits people who cannot name what they need: they describe the problem and are led to the right "
         "place.",
         "Voice suits busy hands or eyes. Speech is heard in order and then gone, so long lists are hard to use.",
         "Others can hear a spoken answer, so private matters in public need a silent option.",
         "Channels can be combined: for example a form with a small chat beside the field that confuses people."],
        example="""
seconds_per_item = 2
items = 10
listen_to_all = seconds_per_item * items
print(listen_to_all)      # 20
wanted = 3                # position in the list
print(seconds_per_item * wanted)   # 6
""",
        trap="Turning a working form into a chat because chat seems modern. Ten known fields asked one at a time "
             "usually take longer and are harder to correct."),
}

QUESTIONS = [
    # --- system-kinds ---
    mcq("A task-oriented dialogue system helps the user get one specific thing done. Which of these is one?",
        ["A bot that books a doctor's visit after asking for the day and the time",
         "A bot that talks about films with bored visitors for as long as they like",
         "A bot that explains what a company's leave policy says about sick days",
         "A bot that swaps jokes and riddles with people who are waiting in a queue"], 0,
        "Look for the one after which something has changed for the user.",
        "Booking a visit has a clear end: the visit is booked. Explaining a policy is question answering, and "
        "talking about films or swapping jokes is open chat.",
        analogy="A task bot is like a POST endpoint that changes something; a question-answering bot is like a GET.",
        topic="system-kinds", level=1),
    tf("An open-domain chat system is built to talk about almost any subject, and no single result marks the end "
       "of the conversation.",
       True, "Compare it with a bot that renews a library book.",
       "Open chat has no fixed goal such as a paid bill. That is why it is hard to say when such a conversation "
       "has succeeded.",
       topic="system-kinds", level=1),
    mcq("A bank's bot lets users block a lost card. After a new release the share of users who get the card blocked "
        "is unchanged and no service or safety check was added, but the average conversation has grown from 6 to 11 "
        "turns. How should the team read this?",
        ["Worse: each user now does almost twice the work for the same result",
         "Better: users are more interested in the bot than they were before",
         "Better: a longer talk shows that the bot understands its users more",
         "No change: turns say nothing once the share of blocked cards is equal"], 0,
        "What does a person who has just lost a card want from this conversation?",
        "This is a task system, so turns are a cost to the user. A long conversation can be a good sign in open "
        "chat, but not when somebody needs a card blocked quickly.",
        topic="system-kinds", level=2),
    mcq("An airline has a question-answering bot that searches its help pages. What does the last reply show?",
        ["The user moved from a question to a task, which this bot cannot carry out",
         "The help page is out of date, so the bot found an old baggage allowance",
         "The user wrote unclearly, so the bot searched for a completely wrong topic",
         "The bot has turned into an open chat system and has lost its own subject"], 0,
        "Compare what the user wants to happen after each of the two messages.",
        "The first message asks for information. The second asks for a change to a booking. A system that only finds "
        "text can do no more than show the text again.",
        code="""
User: What is the baggage allowance to Dubai?
Bot:  30 kg in economy class.
User: OK, add 5 kg to my booking.
Bot:  Baggage allowance to Dubai: 30 kg in economy class.
""", lang="text",
        topic="system-kinds", level=2),
    out("""
def route(text):
    t = text.lower()
    if t.startswith(("book", "cancel", "change")):
        return "task"
    if t.endswith("?"):
        return "question"
    return "chat"
for t in ["Cancel my order?", "I want to cancel"]:
    print(route(t))
""",
        ["task\nchat", "question\nchat", "task\ntask", "question\ntask"], 0,
        "The tests are tried from top to bottom, and `startswith` looks only at the beginning.",
        "\"Cancel my order?\" starts with \"cancel\", so it is a task before the question mark is looked at. \"I want "
        "to cancel\" starts with \"i\" and has no question mark, so a clear request is sent to small talk.",
        question="This router picks the part of the bot that gets each message. What does it print?",
        topic="system-kinds", level=2),
    fill("An assistant first sends each message to one of its parts, and picks the right part for 90% of messages. "
         "The right part then handles 80% of the messages it is given. A message sent to a wrong part always fails. "
         "Out of 1000 messages, _____ are handled well (a whole number).",
         "720", "A message must survive both steps.",
         "900 messages reach the right part, and 80% of 900 is 720. Improving the parts alone can never lift the "
         "result above the 900 that are routed correctly.",
         diagram="""
1000 --> router --> 900 right part --> 720 handled
           |                |
           v                v
       100 wrong part   180 failed answers
""",
         topic="system-kinds", level=3),
    mcq("A health insurer's bot answers policy questions. Users who plan surgery ask \"Is my operation covered?\" and "
        "correctly get \"Yes, planned surgery is covered.\" Yet 40% of their claims are refused, because the insurer "
        "must approve the operation three days before it and nobody had asked for approval. Which change deals with "
        "the cause?",
        ["Answer the question, then offer to start the request for approval",
         "Answer the question at more length, quoting the full policy section",
         "Refuse questions on surgery, and tell users to visit a branch instead",
         "Follow the answer with friendly small talk, so that users stay longer"], 0,
        "The answer was true. What did the user need to happen before the operation?",
        "The question stands in front of a goal: having the operation paid for. A true answer that hides the next "
        "step leaves the goal unmet. More policy text might mention approval, but does not make it happen.",
        diagram="""
asked:   is it covered?          -> answered, correctly
goal:    the claim gets paid
needed:  approval 3 days before  -> never mentioned
""",
        topic="system-kinds", level=4),
    # --- design-approaches ---
    mcq("How does a simple rule-based bot produce its reply?",
        ["It matches the message to patterns written by hand, each with its own reply",
         "It learns from past chats which word is likely to come next in a sentence",
         "It turns the message into numbers and finds the most similar stored reply",
         "It passes the message to a member of staff, who then types out an answer"], 0,
        "Who decided, in advance, what the bot would say to this message?",
        "People write both the patterns and the replies. Predicting the next word describes a generative bot, and "
        "finding the most similar stored reply describes retrieval.",
        analogy="It is a chain of if/elif statements: easy to read, and blind to any case nobody wrote.",
        topic="design-approaches", level=1),
    out("""
rules = [("refund", "Refunds take 5 days."),
         ("hours", "We open at 9.")]
def reply(text):
    for word, answer in rules:
        if word in text.lower():
            return answer
    return "Sorry, I did not get that."
print(reply("When will my money come back?"))
""",
        ["Sorry, I did not get that.", "Refunds take 5 days.", "We open at 9.", "None"], 0,
        "The bot compares letters, not meanings.",
        "The message is about a refund but contains neither \"refund\" nor \"hours\", so no rule matches and the last "
        "line of the function runs. Missing other wordings is the main weakness of keyword rules.",
        question="A small rule-based bot gets this message. What does it print?",
        topic="design-approaches", level=1),
    tf("A bot that only picks replies from a fixed store of ready-made ones can never send a sentence that is not in "
       "the store.",
       True, "Where does every reply of such a bot come from?",
       "That is the appeal of retrieval: people can check every reply before any user sees it. The price is that a "
       "question nobody prepared for has no good reply.",
       topic="design-approaches", level=1),
    out("""
rules = [("card", "Card help menu"),
         ("lost card", "Blocking your card")]
def reply(text):
    for phrase, answer in rules:
        if phrase in text:
            return answer
print(reply("i have a lost card"))
""",
        ["Card help menu", "Blocking your card", "Card help menu\nBlocking your card", "None"], 0,
        "A `return` ends the function at once.",
        "\"card\" is found in the message, so the first rule answers and the second is never tried. Put the narrow "
        "rule before the broad one.",
        diagram="""
"i have a lost card"
   |
rule 1  "card"       matches -> reply, stop
rule 2  "lost card"  never tried
""",
        topic="design-approaches", level=2),
    mcq("A pharmacy's rule is that a pharmacist must approve every reply before any user can see it. Users ask "
        "about 300 common questions, worded in many ways. Which design fits?",
        ["Retrieval: match the meaning of the question, then show an approved answer",
         "Generation: let a model write each answer, and check a sample every week",
         "Exact rules: list each wording that users may type, with an answer for it",
         "Generation with a careful tone, since users trust replies that read well"], 0,
        "Two needs must be met: approval in advance, and freedom in how users ask.",
        "Stored answers can all be approved beforehand, and matching by meaning copes with varied wording. New text "
        "written for each user is seen before anybody approves it, and nobody can list every wording.",
        topic="design-approaches", level=2),
    out("""
store = {"how do i reset my password": "Use the reset link.",
         "how do i close my account": "Go to Settings, Close."}
def reply(text):
    words = set(text.split())
    best = max(store, key=lambda q: len(words & set(q.split())))
    return store[best]
print(reply("how do i open an account"))
""",
        ["Go to Settings, Close.", "Use the reset link.", "None", "KeyError"], 0,
        "Count the words that the message shares with each stored question.",
        "The message shares how, do, i with the first question and how, do, i, account with the second. The second "
        "wins 4 to 3, so a user who wants to OPEN an account learns how to close one. The nearest entry is not "
        "always a good one.",
        question="A retrieval bot picks the stored question that shares the most words. What does it print?",
        topic="design-approaches", level=2),
    mcq("A hybrid travel bot tries keyword rules first and sends a message to a generative model only if no rule "
        "matches. A user writes \"Please don't cancel my ticket, just move it to Friday\" and the reply is the fixed "
        "text \"Your ticket has been cancelled.\" What is the most likely cause?",
        ["A rule fired on the word \"cancel\" before the model saw the message",
         "The model invented the cancellation because its replies are too random",
         "The model read the message first, and a rule then repeated its answer",
         "No rule matched, so the model fell back on the reply it uses most often"], 0,
        "The order of the parts and the kind of text in the reply are both clues.",
        "The reply is a fixed text, so a rule sent it. Keyword rules do not see that \"don't\" reverses the meaning, "
        "and because rules go first the model never had a chance.",
        analogy="It is like a route `/cancel*` registered above the careful handler: the request never gets there.",
        topic="design-approaches", level=3),
    mcq("An electricity company's bot must give the exact tariff, which changes monthly and sits in a database. "
        "Users word their questions in countless ways. Which split of the work fits both facts?",
        ["A model handles the wording, and the figures are read from the database",
         "A model handles the wording and the figures, after training on old chats",
         "Rules handle the wording, and a model recalls the figures from memory",
         "Rules handle the wording, and the figures are typed into each rule once"], 0,
        "Ask of each part: does it need flexibility, or does it need exactness?",
        "Varied language is what a trained model is good at. A changing number should come from the place where it is "
        "kept. A model trained on old chats has old tariffs, and a figure typed into a rule goes stale in a month.",
        diagram="""
user's words --> model --> "wants tariff, home use"
                              |
                           database --> exact figure
                              |
reply  <-- wording + exact figure
""",
        topic="design-approaches", level=3),
    out("""
rules = ["pay", "late", "pay bill", "bill"]
dead = [r for i, r in enumerate(rules)
        if any(earlier in r for earlier in rules[:i])]
print(dead)
""",
        ["['pay bill']", "['pay bill', 'bill']", "['pay', 'bill']", "[]"], 0,
        "For each phrase, ask whether a phrase to its LEFT is contained in it.",
        "Any message with \"pay bill\" also contains \"pay\", which is tried first, so \"pay bill\" can never fire. "
        "\"bill\" is safe: no earlier phrase is contained in the word \"bill\" itself.",
        question="A bot answers with the first phrase it finds in the message. This check lists phrases that can "
                 "never fire. What does it print?",
        topic="design-approaches", level=3),
    out("""
old = [("card", "card help"), ("refund", "refund help")]
new = [("re", "reissue help")] + old
def reply(rules, text):
    return next((r for key, r in rules if key in text), "none")
tests = ["refund please", "lost card", "where are you"]
print([t for t in tests if reply(old, t) != reply(new, t)])
""",
        ["['refund please', 'where are you']", "['refund please']", "['where are you']", "[]"], 0,
        "The new key is two letters long. Look for them inside other words too.",
        "\"re\" is inside \"refund\", and also inside \"where\" and \"are\". Both messages now get \"reissue help\". "
        "Comparing old and new replies on saved messages finds such damage before the users do.",
        question="Somebody adds the rule \"re\" at the top of a rule bot. The last line lists the saved messages whose "
                 "reply has changed. What does it print?",
        analogy="It is a regression test: replay old inputs and look at every changed output.",
        topic="design-approaches", level=4),
    # --- pipeline ---
    mcq("A classic text dialogue system is a chain of parts. What is the job of the part called the dialogue policy?",
        ["It decides what the system should do next, given the talk so far",
         "It turns the user's words into a structured form of their meaning",
         "It puts the chosen action into a sentence that the user can read",
         "It checks that users follow the company's rules of polite conduct"], 0,
        "One part listens, one speaks, and one chooses.",
        "The policy chooses the next step: ask for the date, look something up, finish. Turning words into meaning "
        "is understanding, and writing the sentence is generation.",
        analogy="In a web app it is the controller: it takes parsed input and decides which action to run.",
        topic="pipeline", level=1),
    fill("Three parts of a text dialogue system are numbered: 1 = put the reply into words, 2 = work out what the user "
         "means, 3 = decide what to do. A user's message passes through them in the order _____ (write the three "
         "digits with no spaces).",
         "231", "The system cannot choose an action before it knows what was asked.",
         "First the message is understood (2), then an action is chosen (3), and only then can the result be put into "
         "words (1).",
         diagram="""
message -> 2 understand -> 3 decide -> 1 word it -> reply
""",
         topic="pipeline", level=1),
    tf("Before a text dialogue pipeline can serve users who speak instead of type, all of its parts have to be "
       "replaced.",
       False, "What would turn sound into the input that the pipeline already takes?",
       "Speech recognition in front turns sound into text, and speech synthesis at the end turns the reply into "
       "sound. The middle can stay, although it needs tuning for recognition errors and for spoken style.",
       topic="pipeline", level=1),
    out("""
def understand(text):
    return "balance" if "balance" in text else "unknown"
def decide(meaning):
    return "ask_again" if meaning == "unknown" else "tell_balance"
def word(action):
    return {"tell_balance": "You have Rs 500.",
            "ask_again": "Could you say that another way?"}[action]
print(word(decide(understand("how much money is left"))))
""",
        ["Could you say that another way?", "You have Rs 500.", "ask_again", "KeyError"], 0,
        "Start with the innermost call and pass each result outwards.",
        "The text has no \"balance\", so understanding returns \"unknown\", the decision is \"ask_again\", and the last "
        "part words it. Every part worked as written; the weak spot is the first one.",
        topic="pipeline", level=2),
    mcq("A shop's bot keeps this log for one message. Which part made the mistake?",
        ["Generation: the reply names a different order from the one cancelled",
         "Understanding: it took \"second\" to mean the first order in the list",
         "Decision: it chose to cancel the wrong one of the user's two orders",
         "Database: it cancelled an order that the decision had not asked for"], 0,
        "Compare each line with the one before it, from the top.",
        "The meaning, the decision and the database all agree on order 2. Only the reply says order 1. The right "
        "thing happened, but the user was told something false.",
        code="""
user:        Cancel the second order.
understood:  cancel_order, item = 2
decided:     cancel(item = 2)
database:    order 2 is cancelled
reply:       "Order 1 is cancelled."
""", lang="text",
        topic="pipeline", level=2),
    fill("A pipeline has three parts. Each does its job correctly for 90% of messages, independently of the others, "
         "and one mistake anywhere spoils the reply. Out of 1000 messages, about _____ get a good reply (a whole "
         "number).",
         "729", "After the first part, how many messages are still fine?",
         "1000 x 0.9 x 0.9 x 0.9 = 729. Three parts that each look good make a system that fails more than one "
         "message in four.",
         diagram="""
1000 --part 1--> 900 --part 2--> 810 --part 3--> 729
""",
         topic="pipeline", level=2),
    tf("When one end-to-end model replaces a pipeline of separate parts, it usually becomes harder to find out why a "
       "particular reply was wrong.",
       True, "What could you read in the log of the pipeline?",
       "A pipeline leaves readable steps: the meaning found, the action chosen. An end-to-end model has fewer such "
       "steps to inspect. In exchange, there are fewer hand-made connections to build and maintain.",
       topic="pipeline", level=3),
    mcq("An airline replaces its pipeline with one language model that writes each reply from the conversation. In 1 of "
        "25 flight changes the user reads \"I have moved you to the 6 pm flight\", but the booking system still holds "
        "the old flight. Which part of the old design has no replacement?",
        ["The call that makes the change and reports back whether it worked",
         "The part that finds the flight time in the words the user has typed",
         "The part that keeps what the user has already said earlier in the chat",
         "The part that turns a chosen action into a natural, polite sentence"], 0,
        "Which part ever touched the booking system?",
        "The model understood the request, remembered it and worded a fine reply. Writing \"I have moved you\" moves "
        "nobody. The change needs a real call, and the reply should depend on its result.",
        topic="pipeline", level=3),
    out("""
base = 62        # good replies out of 100
with_perfect = {"understanding": 85, "decision": 66, "wording": 64}
gain = {part: s - base for part, s in with_perfect.items()}
best = max(gain, key=gain.get)
print(best, gain[best])
""",
        ["understanding 23", "understanding 85", "decision 4", "wording 2"], 0,
        "The number to compare is how far each score rises above the base.",
        "Perfect understanding would lift 62 to 85, a gain of 23. The other parts promise 4 and 2. Swapping in a "
        "person for one part at a time shows where work would pay off.",
        question="A bot gets 62 of 100 test messages right. The test is repeated with a person doing one part's job "
                 "perfectly. What does this print?",
        topic="pipeline", level=3),
    fill("A bot receives 100 requests. It understands 80 correctly, and for those it takes the right action 90% of the "
         "time. In half of the 20 it does not understand, it notices and asks the user again. In all the other cases "
         "it takes a wrong action. It takes a wrong action on _____ requests (a whole number).",
         "18", "Wrong actions come from two different groups. Count each one.",
         "10% of the 80 understood requests is 8, and half of the 20 others is 10, so 18 in all. Asking again in the "
         "remaining 10 costs a turn but does no harm.",
         diagram="""
100 --+-- 80 understood --+-- 72 right action
      |                   +--  8 wrong action
      +-- 20 not -------- +-- 10 asks again
                          +-- 10 wrong action
""",
         topic="pipeline", level=3),
    mcq("A team improves the understanding part of its bot from 88% to 92% correct in that part's own test, and changes "
        "nothing else. The new version splits the old label `change` into `reschedule` and `amend`. After the "
        "release, tasks completed by the whole bot fall from 71% to 64%. What is the most likely cause?",
        ["The decision part has no rule for the new labels, so it cannot use them",
         "The understanding part got worse, so its own test must have been wrong",
         "The wording part needs longer sentences now that there are more labels",
         "The test set of the whole bot is too easy, so its score cannot go up"], 0,
        "The part got better by its own measure. Who reads its output?",
        "The decision part was written for `change` and has never seen `reschedule` or `amend`. Changing what one part "
        "sends is changing an interface, so test the whole chain and not only the part.",
        analogy="It is like renaming a JSON field in one service: its unit tests pass and the consumer breaks.",
        topic="pipeline", level=4),
    # --- turns-acts ---
    mcq("A dialogue act is what a speaker does with an utterance. What is a visitor doing who writes \"Could you tell "
        "me when the museum opens?\"",
        ["Asking for information", "Promising something", "Giving information", "Agreeing to a plan"], 0,
        "What would a helpful reply contain?",
        "The visitor wants to be told the opening time, so the act is a request for information. The \"could you\" is "
        "only politeness: \"Yes, I could\" would be a poor reply.",
        topic="turns-acts", level=1),
    out("""
speakers = ["user", "user", "bot", "user", "bot", "bot"]
turns = 1
for before, now in zip(speakers, speakers[1:]):
    if now != before:
        turns += 1
print(turns)
""",
        ["4", "6", "3", "5"], 0,
        "The count starts at 1. Look for the places where the speaker changes.",
        "The speaker changes three times (user to bot, bot to user, user to bot), and the first turn is counted "
        "already, so 4. The list has 6 messages, but messages in a row from one speaker are one turn.",
        question="A turn is everything one speaker says before the other takes over. Each item is the sender of one "
                 "message. What does this print?",
        diagram="""
user user | bot | user | bot bot
  turn 1     2      3       4
""",
        topic="turns-acts", level=1),
    tf("When a user types \"ok\", it always means that they agree with what the bot has just proposed.",
       False, "Think of somebody who types \"ok\" while you are still explaining.",
       "\"Ok\" can mean \"I agree\", \"I see, go on\" or \"I am finished\". A bot that treats each one as agreement may "
       "buy something that the user was only reading about.",
       topic="turns-acts", level=1),
    mcq("A cinema's bot can send a lost ticket again. A user writes \"I can't find the ticket you emailed me, and the "
        "film starts in an hour.\" No one gets in without a ticket. How should the bot take this message?",
        ["As a request to send the ticket, worded as a statement",
         "As a plain statement of fact that needs no action at all",
         "As a question about where the cinema sells its tickets",
         "As a complaint about the film that needs an apology"], 0,
        "Why would somebody tell this to the bot, and why now?",
        "The sentence has the form of a statement, but the user needs the ticket within the hour and tells the one who "
        "can send it. The bot should offer to send it again.",
        topic="turns-acts", level=2),
    out("""
def act(text):
    if text.endswith("?"):
        return "question"
    if text.split()[0] in {"book", "show", "send"}:
        return "request"
    return "statement"
print(act("can you send me the bill?"))
print(act("send it to my office"))
""",
        ["question\nrequest", "request\nrequest", "question\nstatement", "request\nstatement"], 0,
        "The code sees only the last character and the first word.",
        "The first text ends in a question mark, so it is labelled a question, although the user is requesting the "
        "bill just as much as in the second. Form alone does not reveal the act.",
        topic="turns-acts", level=2),
    mcq("A train booking bot reaches this point. What does the user's message mean for the question that the bot has "
        "just asked?",
        ["It is still open: the user needs this fact in order to choose",
         "It has been answered: the user has picked the cheaper class",
         "It has been refused: the user no longer wants to book a seat",
         "It was not understood: the user is asking what a class is"], 0,
        "Has the user chosen, refused, or done something else?",
        "The user follows the question well enough to compare the two classes, but cannot choose yet. A question inside "
        "a question is normal: once the inner one is answered, the outer one still waits for its answer.",
        code="""
Bot:  Which class would you like, sleeper or AC?
User: What is the price difference?
""", lang="text",
        diagram="""
Bot:  which class?            (open)
  User: price difference?     (open)
  Bot:  Rs 600 more for AC    (inner one closed)
Bot:  so, sleeper or AC?      (back to the outer one)
""",
        topic="turns-acts", level=2),
    tf("A bot writes \"An engineer will ring you today.\" Because this is only a sentence about the future, nothing "
       "has to be set up behind it.",
       False, "What will the user do after reading it?",
       "The sentence is a promise made for the company, and the user will wait for the call. A bot should make such a "
       "promise only when something, such as a created call-back ticket, is there to keep it.",
       topic="turns-acts", level=2),
    mcq("A phone company's bot asks \"Do you want to keep your old number or get a new one?\" Many users answer just "
        "\"yes\", and the bot cannot continue. Which wording makes \"yes\" a usable answer?",
        ["Shall I keep the number that you have now?",
         "Do you want to keep it or change it, yes or no?",
         "Would you like the old number or a new one?",
         "Which do you prefer, the old one or a new one?"], 0,
        "Say \"yes\" to each wording. After which one do you know what to do?",
        "Only the first offers a single thing to accept or refuse. The others name two choices, and \"yes\" does not "
        "pick between them.",
        topic="turns-acts", level=3),
    out("""
acts = [("bot", "asks"), ("user", "asks"),
        ("bot", "answers"), ("user", "answers")]
open_questions = []
for who, act in acts:
    if act == "asks":
        open_questions.append(who)
    else:
        print(who, "answers", open_questions.pop())
""",
        ["bot answers user\nuser answers bot", "bot answers bot\nuser answers user",
         "user answers bot\nbot answers user", "bot answers user\nuser answers user"], 0,
        "`pop()` takes the item that was added last.",
        "The user's question came last, so the bot closes it first. Then the bot's own, older question is on top and "
        "the user answers that. Nested questions behave like a stack.",
        analogy="It is the call stack: the inner function returns before the outer one can go on.",
        topic="turns-acts", level=3),
    fill("How many questions in this conversation have still had no answer at the end? _____ (a whole number)",
         "2", "Go through the question marks one by one and look for a reply to each.",
         "\"Which branch?\" and \"Which ones open on Sunday?\" were never answered: the bot jumped to parking instead "
         "of replying. The parking and lift questions were both answered.",
         code="""
Bot:  Which branch do you want?
User: Which ones open on Sunday?
Bot:  Do you need parking?
User: Yes. And is there a lift?
Bot:  Every branch has a lift.
""", lang="text",
         topic="turns-acts", level=3),
    mcq("A tagger reads one utterance at a time and labels every \"yeah\" as agreement. Checked by people, about half of "
        "the 200 \"yeah\" turns came in the middle of an explanation and meant only \"go on\"; the rest answered a "
        "yes-or-no question. Which extra input would help the tagger most?",
        ["The bot's turn just before, as it shows what \"yeah\" is a reply to",
         "More examples of \"yeah\" on its own, each with a label from people",
         "A larger vocabulary, because \"yeah\" is a less formal word than \"yes\"",
         "The length of the utterance, as short turns tend to show agreement"], 0,
        "The two groups of \"yeah\" look the same. Where do they differ?",
        "The text \"yeah\" is identical in both groups, so no number of isolated examples and no fact about the word can "
        "separate them. The previous turn does: an explanation in one group, a yes-or-no question in the other.",
        diagram="""
"...then you click Next..."   -> "yeah" = go on
"Shall I delete it?"          -> "yeah" = agreement
""",
        topic="turns-acts", level=4),
    # --- grounding ---
    mcq("A user writes \"A table for four on Friday, please.\" Which reply lets the user see that the request was "
        "understood correctly?",
        ["Friday, four people. What time would you like?",
         "Thank you very much. What time would you like?",
         "Got it, no problem! What time would you like?",
         "One moment, please... What time would you like?"], 0,
        "Suppose the bot had read \"five\". Which reply would reveal it?",
        "Only the first repeats what was taken from the message, so a mistake would be visible. Thanks and \"got it\" "
        "look the same whether the bot is right or wrong.",
        analogy="It is the difference between an API that returns `200 OK` and one that returns the record it saved.",
        topic="grounding", level=1),
    tf("If a bot answers \"OK\" to \"Come on the 13th\", the user can tell that the bot has the right date.",
       False, "Would the reply look different if the bot had read \"the 30th\"?",
       "\"OK\" shows only that a message arrived. \"OK, the 13th\" would show the date that the bot has taken, and the "
       "user could correct it.",
       topic="grounding", level=1),
    out("""
heard = {"city": "Pune", "day": "Monday"}   # user typed "Puri"
print(f"To {heard['city']} on {heard['day']}. How many seats?")
""",
        ["To Pune on Monday. How many seats?", "To Puri on Monday. How many seats?",
         "To city on day. How many seats?", "On Monday. How many seats?"], 0,
        "The bot can only repeat what it has stored.",
        "The reply shows the stored value, Pune. That is the point of repeating it: the user sees the misreading "
        "straight away, instead of finding it on the ticket.",
        topic="grounding", level=1),
    out("""
known = {"from": "Delhi"}
heard = {"from": "Delhi", "to": "Agra", "date": "5 May"}
new = [v for k, v in heard.items() if known.get(k) != v]
print(", ".join(new) + ". Which class?")
""",
        ["Agra, 5 May. Which class?", "Delhi, Agra, 5 May. Which class?",
         "Delhi. Which class?", "to, date. Which class?"], 0,
        "A value is kept only if it differs from what was already known.",
        "Delhi was already shared, so only Agra and 5 May are repeated. Feedback on what is new or changed is short "
        "and still lets the user catch a mistake.",
        topic="grounding", level=2),
    fill("A user writes \"Send 3 chairs to the hall.\" The bot fills its replies from what it has read. Suppose it has read 8 "
         "instead of 3. How many of these five replies would let the user see the mistake? _____ (a whole number)",
         "2", "Imagine each reply with the bot's wrong reading in it. Does anything on the screen change?",
         "Only the second and the fourth repeat the number, so they would say 8. The third repeats something, but only "
         "the place: feedback shows understanding of just the part that it repeats.",
         code="""
1  Got it! Which day?
2  3 chairs. Which day?
3  To the hall, fine. Which day?
4  Sending 3 chairs to the hall. Which day?
5  Thank you, that is clear. Which day?
""", lang="text",
         topic="grounding", level=2),
    mcq("A user writes \"The app forgets me every time I close it.\" The support bot will next search for a fix. "
        "Which reply gives the user the best chance to notice that the bot has the wrong idea of the problem?",
        ["So you have to log in again whenever you open the app, is that it?",
         "You wrote: \"The app forgets me every time I close it.\" Thank you.",
         "I understand your problem fully and will now look for the right fix.",
         "Thank you for telling us. That must be very annoying for you."], 0,
        "Which reply shows what the bot has made of the words?",
        "A restatement in other words shows the interpretation, so the user can say \"no, I stay "
        "logged in, but my settings are gone\". A copy proves only that the words arrived, and \"I understand\" "
        "proves nothing.",
        topic="grounding", level=3),
    mcq("Office staff order lunch for a group in a chat. After every change the bot repeats the whole order and asks \"Is all "
        "of this right?\" While the order has 1 or 2 lines, users catch 8 of 10 misread items; once it has more than 10 "
        "lines, 2 of 10. The misread item is nearly always the one just added. Which change fits these facts?",
        ["Repeat just the latest change each time, and the whole order at the end",
         "Repeat the whole order twice after each change, so that users see more",
         "Stop repeating the items, as users do not read what the bot has written",
         "Keep the whole order, and ask \"Is this really all right?\" in its place"], 0,
        "Where is the mistake usually, and what surrounds it when the order is long?",
        "Users do read feedback when it is short. In a long list the one new line hides among lines that were checked "
        "before. Repeating what is new keeps it visible, and one full summary covers the rest.",
        topic="grounding", level=3),
    out("""
pending, shared = {}, {}
def bot_repeats(key, value):
    pending[key] = value
def user_moves_on():
    shared.update(pending)
    pending.clear()
bot_repeats("day", "Fri")
user_moves_on()
bot_repeats("time", "7 pm")
print(shared, pending)
""",
        ["{'day': 'Fri'} {'time': '7 pm'}", "{'day': 'Fri', 'time': '7 pm'} {}",
         "{} {'day': 'Fri', 'time': '7 pm'}", "{'time': '7 pm'} {'day': 'Fri'}"], 0,
        "What has the user had a chance to react to?",
        "The day was repeated and the user went on without objecting, so it counts as shared. The time has just been "
        "repeated and the user has not replied yet, so it is still pending.",
        question="A detail counts as shared once the bot has repeated it and the user has moved on. What does this print?",
        topic="grounding", level=3),
    mcq("A food bot repeats the order and goes on: \"Two plain dosas.\" Then come three lines of offers, and then \"Any "
        "drinks?\" In 9% of orders the wrong dish is delivered. In those chats the repeated dish was already wrong, and "
        "the users answered only the question about drinks. What do the logs suggest?",
        ["Users answered the last question and may not have read the repeated dish",
         "Users saw the wrong dish and accepted it, because changing it takes time",
         "Repeating an order is useless in a chat, as users can scroll up to check",
         "The dish was repeated too late, and should be shown before users order it"], 0,
        "What does \"no objection\" prove if the text was easy to miss?",
        "Moving on counts as acceptance only if the user noticed the feedback. Here it is buried above the offers and "
        "far from the question. Placing the dish beside the question is a fix worth testing.",
        diagram="""
Two plain dosas.        <- wrong, easy to miss
offer / offer / offer
Any drinks?             <- the only line answered
""",
        topic="grounding", level=4),
    fill("A phone bot handles 1000 calls, and 5% of them contain a misheard detail. An unnoticed error costs 90 seconds "
         "to fix later, and without a repeat no error is noticed. If the bot repeats the details, every call "
         "takes 2 seconds more, and users notice 80% of the "
         "errors and correct each in 10 seconds. Repeating saves _____ seconds in total (a whole number).",
         "1200", "Work out the total cost without repeating, then the three costs with it.",
         "Without: 50 errors x 90 = 4500. With: 1000 x 2 = 2000, plus 40 x 10 = 400, plus 10 missed x 90 = 900, "
         "together 3300. The saving is 1200 seconds. With fewer errors or cheaper fixes it could turn into a loss.",
         topic="grounding", level=4),
    # --- initiative ---
    mcq("In a system-initiative dialogue the system leads and the user follows. Which description fits?",
        ["The bot asks for the city, then for the date, then for the number of guests",
         "The user gives all the details in one message, and the bot picks them out",
         "The user asks one question after another, and the bot answers each of them",
         "The user changes the subject twice, and the bot goes along with each change"], 0,
        "Who decides what is talked about next?",
        "When the bot asks for one thing after another, the bot steers. In the other three the user decides what "
        "comes next.",
        topic="initiative", level=1),
    tf("In a mixed-initiative dialogue the system may ask for a missing detail, and the user may also bring up "
       "something that was not asked for.",
       True, "Think about what \"mixed\" refers to.",
       "Either side can take the lead. It feels closer to talking with a person, and the system must be ready for "
       "messages that do not answer its last question.",
       topic="initiative", level=1),
    fill("A cab bot always asks the same 6 questions, one at a time. A user's first message already answers 4 of them, "
         "but the bot asks all 6 anyway. _____ of its questions were unnecessary (a whole number).",
         "4", "A question is unnecessary if the user has already given the answer.",
         "The 4 details in the first message did not need asking. Only 2 questions were still useful. Being asked "
         "again tells users that the bot did not listen.",
         analogy="It is like a checkout page that asks for the address you saved a minute ago.",
         topic="initiative", level=1),
    out("""
talks = {"A": ["bot", "bot", "user", "bot"],
         "B": ["user", "bot", "user", "user", "user"]}
for name, openers in talks.items():
    print(name, openers.count("user") / len(openers))
""",
        ["A 0.25\nB 0.8", "A 0.75\nB 0.2", "A 0.2\nB 0.8", "A 1\nB 4"], 0,
        "Each conversation is divided by its own number of topics.",
        "In A the user opened 1 of 4 topics, in B 4 of 5. So the system mostly leads in A and the user mostly leads in B. "
        "Who opens the topics tells more about initiative than who talks the most.",
        question="The lists show who opened each new topic in two conversations. What does this print?",
        topic="initiative", level=2),
    mcq("After a road accident, drivers phone an insurer's bot, usually for the first time in their lives. The insurer "
        "needs five facts. When the bot opens with \"Tell me what happened\", callers leave out two of the facts on "
        "average and say afterwards that they did not know what to mention. Who should lead, so that no fact is "
        "missing at the end of the call?",
        ["The system: it asks for one fact at a time, in a sensible order",
         "The user: the bot waits until all of the five facts have come up",
         "The user: the bot speaks only when it is asked a direct question",
         "Neither: the bot reads out all five questions, then stays silent"], 0,
        "What did the callers say they were missing?",
        "The callers cannot tell which facts are needed, and the insurer can, so the system should lead. Waiting for "
        "the facts to come up is what fails today. Five questions at once would be hard to remember on the phone.",
        topic="initiative", level=2),
    fill("A booking needs 6 details. Design A asks for each in its own question, so each detail takes 2 turns: a "
         "question and an answer. In design B the user opens with one turn that holds 4 details, and the bot asks for "
         "the other 2 in the same way as design A. Design B takes _____ fewer turns (a whole number).",
         "7", "Count all the turns of each design first, including the user's opening turn.",
         "Design A: 6 x 2 = 12 turns. Design B: 1 + 2 x 2 = 5 turns. The difference is 7.",
         diagram="""
A:  Q a  Q a  Q a  Q a  Q a  Q a     12 turns
B:  [4 details]  Q a  Q a             5 turns
""",
         topic="initiative", level=2),
    mcq("A warehouse bot asks for item, quantity, shelf and urgency, one at a time. New staff finish without trouble. "
        "Daily staff type \"40 boxes of tape, shelf B2, urgent\" at the start, and the bot still asks all four questions. "
        "One design must serve both groups without adding a step for either. Which one?",
        ["Read what the first message contains, and ask only for what is missing",
         "Ask every person at the start to choose between short and guided mode",
         "Keep the four questions, because the same order for all avoids mistakes",
         "Remove the four questions, and require everything in the first message"], 0,
        "What would each design do with \"I need tape\", and with the long message?",
        "With \"I need tape\" the bot asks for the rest step by step; with the long message it asks nothing. A choice of "
        "mode adds a step for everybody, and an open start alone leaves new staff without guidance.",
        analogy="It is a function with optional arguments: pass what you have, and it asks only for the rest.",
        topic="initiative", level=3),
    out("""
# of 100 users, how many finish when ... leads
finish = {"system": {"new": 90, "daily": 60},
          "user":   {"new": 50, "daily": 95}}
for new in (80, 30):          # new users in every 100
    total = {who: new * f["new"] + (100 - new) * f["daily"]
             for who, f in finish.items()}
    print(new, max(total, key=total.get))
""",
        ["80 system\n30 user", "80 system\n30 system", "80 user\n30 system", "80 user\n30 user"], 0,
        "Weigh the two kinds of user by how many there are of each.",
        "With 80 new users: system 80 x 90 + 20 x 60 = 8400, user 80 x 50 + 20 x 95 = 5900. With 30: system 6900, user "
        "8150. Neither way of leading is better in itself; it depends on who the users are.",
        question="A team has tested two designs, one led by the system and one by the user, on new and on daily users. What "
                 "does this print?",
        topic="initiative", level=3),
    mcq("A repair service replaces its five fixed questions by \"Tell me what you need.\" The bot can read several details "
        "from one message. First messages hold only 1.3 of the 5 details on average, such as \"my fridge\", and the bot "
        "asks for each of the others. Every message from either side counts as a turn, and one confirmation ends the chat: "
        "the average falls only from 11 turns to 10.4. Which explanation and next step fit the data?",
        ["Users do not know what is wanted: show an example of a full request",
         "Users write faster than before: cut the opening down to a single word",
         "Users dislike to be led: ask no questions after the opening message",
         "The bot misses most details: train its reading part on more messages"], 0,
        "Were the missing details lost by the bot, or never written?",
        "\"My fridge\" really holds one detail, so the reading part is not at fault. The open question gives no clue "
        "about brand, fault or date. An example such as \"Two-door fridge, not cooling, free on Friday\" shows what helps.",
        diagram="""
before:    5 x (question + answer) + 1       = 11
now:       opening + answer + 3.7 x 2 + 1    = 10.4
possible:  opening + full answer + 1         = 3
""",
        topic="initiative", level=4),
    # --- prompts-menus ---
    mcq("Most visitors of a clinic's website have never used its bot. Which opening message helps them most to know what "
        "they can ask for?",
        ["I can book, move or cancel a visit. Which of these do you need?",
         "Welcome to the clinic's digital helper! How are you feeling today?",
         "Hello! I am here for you day and night. Please type your message.",
         "Thank you for visiting the clinic's website. What is on your mind?"], 0,
        "After reading each one, could you name something the bot can do?",
        "The first names three things and ends with a clear question. The others are friendly but leave visitors to "
        "guess. \"How are you feeling?\" even invites a medical answer that a booking bot cannot use.",
        topic="prompts-menus", level=1),
    fill("A menu shows 3 options. Each of them opens a second menu with 5 options, and every one of those leads to a "
         "different service. The menu reaches _____ services (a whole number).",
         "15", "How many services lie behind the first option alone?",
         "3 options x 5 options = 15 services. The numbers multiply from level to level; they do not add up.",
         diagram="""
menu --+-- A --> 5 services
       +-- B --> 5 services
       +-- C --> 5 services
""",
         topic="prompts-menus", level=1),
    tf("A menu label should use the words that the users would use, even if the company's own name for the department is "
       "different.",
       True, "Who has to recognise the label?",
       "Users look for their own problem. \"My bill is wrong\" is easy to recognise; \"Revenue assurance\" means something "
       "only inside the company.",
       topic="prompts-menus", level=1),
    out("""
services, per_screen = 27, 3
screens, reach = 0, 1
while reach < services:
    reach *= per_screen
    screens += 1
print(screens)
""",
        ["3", "9", "2", "4"], 0,
        "Follow the value of `reach` until it is no longer below 27.",
        "One screen reaches 3 services, two reach 9 and three reach 27. Each level multiplies the reach by the number "
        "of options. Dividing 27 by 3 gives 9, which is the number of groups and not the number of levels.",
        question="Every screen of a menu shows 3 options. How many screens must a user pass to reach one of 27 services?",
        topic="prompts-menus", level=2),
    out("""
share = {"balance": 0.6, "block card": 0.3, "loans": 0.1}
heard = sum(place * p for place, p in enumerate(share.values(), start=1))
print(round(heard, 1))
""",
        ["1.5", "2.0", "3.0", "0.5"], 0,
        "A caller who wants the second option hears two of them. Weigh each place by its share of callers.",
        "1 x 0.6 + 2 x 0.3 + 3 x 0.1 = 1.5. With the popular choice first, callers hear 1.5 options on average. In "
        "the opposite order it would be 2.5.",
        question="A phone menu reads its options aloud in this order, and callers choose as soon as they hear theirs. "
                 "`share` says how many want each. What does this print?",
        topic="prompts-menus", level=2),
    mcq("A telecom bot opens with the options Billing, Payments, Account and Devices. Of the users who want to know why "
        "they were charged twice, 40% choose Payments, although this is handled under Billing. Which explanation fits "
        "best?",
        ["Two of the labels could both cover the request, so users have to guess",
         "Four options are more than most people can read through in one message",
         "The options are too short, and each needs a full sentence below its name",
         "Users with a complaint pick the first option without reading the others"], 0,
        "Put yourself in the user's place: where would you look for a double charge?",
        "A double charge belongs to Billing and to Payments alike. Merging the two, or naming them by the user's "
        "problem, removes the guess. Four short options are not hard to read.",
        topic="prompts-menus", level=2),
    out("""
right = 0.95      # chance of a correct choice on each screen
for screens in (2, 6):
    print(screens, round(right ** screens, 2))
""",
        ["2 0.9\n6 0.74", "2 0.95\n6 0.95", "2 0.9\n6 0.7", "2 0.1\n6 0.26"], 0,
        "The user must choose correctly on every screen, one after the other.",
        "0.95 x 0.95 is about 0.90, and 0.95 multiplied six times is about 0.74. A small risk on each screen adds up: "
        "with six screens about one user in four ends in the wrong place.",
        question="Both menus lead to 64 services: 2 screens with 8 options each, or 6 screens with 2 each. What does this "
                 "print?",
        topic="prompts-menus", level=2),
    mcq("A delivery bot accepts only its buttons: Track, Return and Other. After pressing Other, users get a text box. "
        "30% of all users press Other, and most of their messages, such as \"change my address\", are ones that the bot "
        "can handle. Which change saves these users a step and still guides the rest?",
        ["Accept typed requests from the start, with the buttons still in view",
         "Take away the buttons, and greet everybody with an empty text box",
         "Rename Other to More, and move it to the first place in the list",
         "Add one button for each kind of request that users have ever typed"], 0,
        "Two groups need something: those who know what to type and those who do not.",
        "The bot already understands these messages, so forcing a button press first is a wasted step. The buttons "
        "still show new users what is possible. A button for every request would make a list too long to scan.",
        topic="prompts-menus", level=3),
    out("""
def seconds(per_screen, screens):
    read_one, load_screen = 0.5, 3
    return screens * (per_screen * read_one + load_screen)
for per_screen, screens in [(2, 6), (8, 2), (64, 1)]:
    print(per_screen, seconds(per_screen, screens))
""",
        ["2 24.0\n8 14.0\n64 35.0", "2 4.0\n8 7.0\n64 35.0", "2 9.0\n8 11.0\n64 35.0", "2 19.0\n8 10.0\n64 35.0"], 0,
        "Both the reading time and the loading time are spent on every screen.",
        "6 x (1 + 3) = 24, 2 x (4 + 3) = 14 and 1 x (32 + 3) = 35. Many tiny screens waste time on loading, one huge "
        "screen wastes it on reading, and something in between is fastest here.",
        question="Three menus lead to the same 64 services. A user reads every option on each screen. What does this print?",
        topic="prompts-menus", level=3),
    mcq("A bank's phone menu is sorted again each week so that last week's most used option comes first. In weeks when the "
        "order changes, errors of daily callers rise from 3% to 9%, while first-time callers make no more errors than "
        "before. Daily callers often press a key before the menu has been read out. What explains the numbers?",
        ["Daily callers know their key by heart, and a new order makes it wrong",
         "Daily callers listen to each option, and a new order takes them longer",
         "First-time callers set the order, so it does not suit the daily callers",
         "The most used option should come last, since callers recall the end best"], 0,
        "What do daily callers rely on if they press before listening?",
        "Pressing early means that they act from memory. Moving the options breaks a habit that made them fast, while "
        "first-time callers listen anyway. A good order that stays put serves both groups.",
        analogy="It is like changing keyboard shortcuts in every release: experts suffer, newcomers do not notice.",
        topic="prompts-menus", level=4),
    # --- repair ---
    mcq("A repair shop's bot handles phones, laptops and tablets. A user writes \"my thingy is broken\", and the bot does "
        "not know which device is meant. Which reply helps the user most to continue?",
        ["I can help. Is it a phone, a laptop or a tablet?",
         "Input not recognised. Please enter a valid request.",
         "I am sorry! I am still learning. Please try again.",
         "I did not understand that. Please repeat your message."], 0,
        "After which reply does the user know what to type?",
        "It asks for exactly what is missing and offers the possible answers. The others report a failure, and the "
        "user has to guess what was wrong with the first message.",
        topic="repair", level=1),
    out("""
replies = ["answer", "fallback", "answer", "answer",
           "fallback", "answer", "answer", "answer"]
rate = replies.count("fallback") / len(replies)
print(rate)
""",
        ["0.25", "2", "0.75", "4.0"], 0,
        "Divide the number of fallbacks by the number of all replies.",
        "2 of the 8 replies are fallbacks: 2 / 8 = 0.25, or one reply in four. A rate can be compared between days "
        "with little and much traffic; a bare count cannot.",
        question="A fallback is the reply that a bot gives when it has not understood. What does this print?",
        topic="repair", level=1),
    tf("Sending the same question again, word for word, after a failed answer tells the user what to do differently.",
       False, "What does the second message contain that the first one did not?",
       "It contains nothing new, so many users repeat the same answer. A changed question, an example or a list of "
       "choices gives them something to work with.",
       analogy="An error page that says only \"Error\" gets the same request again; a useful one names the bad field.",
       topic="repair", level=1),
    out("""
replies = ["answer", "fallback", "fallback", "answer", "fallback"]
in_a_row = 0
for r in replies:
    in_a_row = in_a_row + 1 if r == "fallback" else 0
print(in_a_row)
""",
        ["1", "3", "2", "0"], 0,
        "What happens to the counter when a normal answer comes?",
        "The counter reaches 2, goes back to 0 at the answer, and ends at 1 after the last fallback. There were 3 "
        "fallbacks in all, but this counts only the current run.",
        topic="repair", level=2),
    mcq("A bot cannot read a user's answer. Logs show that most users recover after one small hint, some need to see an "
        "example, and a few never get through on their own. Which order of repairs matches this?",
        ["Rephrase the question, then show an example, then offer a person",
         "Offer a person, then show an example, then rephrase the question",
         "Repeat the question three times, then politely end the conversation",
         "Show ten examples, then the same ten again, then offer a person"], 0,
        "Start with what is cheap and enough for most people.",
        "Help should grow with each failure: little for the many who need little, and a way out for the few who are "
        "stuck. Offering a person first uses staff on cases that a hint would solve.",
        diagram="""
fail 1 --> rephrased question     most recover
fail 2 --> question + example     some more recover
fail 3 --> offer a person         nobody is left stuck
""",
        topic="repair", level=2),
    out("""
prompts = ["Which city?",
           "Please type a city, such as Pune.",
           "Shall I connect you to a person?"]
for fails in (1, 4):
    print(prompts[min(fails, len(prompts) - 1)])
""",
        ["Please type a city, such as Pune.\nShall I connect you to a person?",
         "Which city?\nShall I connect you to a person?",
         "Please type a city, such as Pune.\nIndexError",
         "Which city?\nPlease type a city, such as Pune."], 0,
        "`len(prompts) - 1` is the last valid position in the list.",
        "One failure selects position 1. For four failures `min` limits the position to 2, the last prompt. Without the "
        "limit the bot would crash just when the user needs help most.",
        question="The bot picks its next message by the number of failures so far. What does this print?",
        topic="repair", level=2),
    mcq("A bot's fallback rate (replies that say \"I did not understand\") is only 2%, and the team is pleased. A sample of "
        "chats shows that after 15% of normal answers the user writes something like \"no, I meant the other order\". What "
        "does the fallback rate leave out?",
        ["Wrong readings that the bot took to be right and acted on",
         "Messages that the bot knew it could not match to anything",
         "Users who wrote nothing at all after opening the chat",
         "Answers that were right but took too long to be shown"], 0,
        "When does a bot say \"I did not understand\"?",
        "A fallback is sent only when the bot knows that it is lost. In these chats it is wrong and does not know it. "
        "User corrections are the sign to count for such misunderstandings.",
        analogy="Counting only logged exceptions: a function that returns a wrong value never appears in the error log.",
        diagram="""
                 bot thinks it knows   bot knows it is lost
reading right    good                  needless fallback
reading wrong    MISUNDERSTANDING      useful fallback
""",
        topic="repair", level=3),
    out("""
stuck = 200      # users whose first answer was not understood
for step, recovered in [("rephrase", 120), ("example", 20),
                        ("choices", 45)]:
    print(step, recovered / stuck)
    stuck -= recovered
""",
        ["rephrase 0.6\nexample 0.25\nchoices 0.75", "rephrase 0.6\nexample 0.1\nchoices 0.225",
         "rephrase 0.6\nexample 0.7\nchoices 0.925", "rephrase 0.4\nexample 0.75\nchoices 0.25"], 0,
        "How many users are still stuck when each step begins?",
        "120 of 200, then 20 of the 80 left, then 45 of the 60 left. Judged by the users who reach it, the example is the "
        "weak step. Divided by all 200, the choices would look poor too, although they rescue three in four.",
        question="A bot tries three repairs in this order, each for the users who are still stuck. What does this print?",
        topic="repair", level=3),
    mcq("A bot offers a person after 3 failures in a row. Users who give up have 5 failures per task on average, yet they "
        "are rarely offered a person: between the failures there is usually a simple turn, such as \"yes\", that works. "
        "Which change deals with this pattern?",
        ["Also count the failures of the whole task, and act on that total",
         "Raise the limit to 5 in a row, to match the average of these users",
         "Set the counter back to 0 after each message that the bot sends",
         "Count \"yes\" as a failure, as it adds no new information to the task"], 0,
        "What does a successful \"yes\" do to the counter?",
        "Every easy turn sets the counter back to 0, so scattered failures never add up. A total over the task sees "
        "them. A higher limit in a row would be reached even less often.",
        diagram="""
turns:       F  ok  F  F  ok  F  ok  F
in a row:    1  0   1  2  0   1  0   1    never 3
whole task:  1  1   2  3  3   4  4   5
""",
        topic="repair", level=4),
    mcq("After a failure, bot A says \"Please use other words\" and bot B offers three choices. With A, 40% of the users get "
        "going again; with B, 70% do. But of those who get going, 2% finish the wrong task with A and 18% with B. Many "
        "of the wrong ones had a need that was not among the three choices. The team wants fewer wrong tasks without losing "
        "the better recovery. What should it do?",
        ["Keep the choices, and add \"none of these\" with a way to explain",
         "Keep the choices as they are, because 70% is far better than 40%",
         "Go back to bot A, because its users hardly ever finish a wrong task",
         "Keep the choices, but show just one of them at a time in fixed order"], 0,
        "What can a user press whose need is not in the list?",
        "People without a fitting choice took the nearest one. A way out of the list deals with that cause and keeps the "
        "better recovery: even now B gets about 57 of 100 users to the right task, against 39 with A.",
        topic="repair", level=4),
    # --- persona-honesty ---
    mcq("A bot's persona is its character: its manner, its choice of words, perhaps a name. What is a good reason to write "
        "the persona down before many people start writing replies?",
        ["All replies then sound as if they come from the same source",
         "All facts in the replies are then sure to be free of errors",
         "Users will then take the bot for a member of the staff",
         "The bot will then remember each user from visit to visit"], 0,
        "Imagine ten writers, each with their own style.",
        "A shared description keeps the manner steady, so the bot does not jump from stiff to jokey. It does not check "
        "facts or store users, and passing for a person is not a goal.",
        analogy="It does for wording what a style guide does for the code of a team.",
        topic="persona-honesty", level=1),
    mcq("A user asks a shop's bot: \"Am I talking to a real person?\" Which reply is honest and still useful?",
        ["No, I am an automated assistant. I can call a colleague for you.",
         "I am Priya from the support team. What can I do for you today?",
         "What a funny question! Now, could you tell me your order number?",
         "I am here to help you. Does it matter who is writing the replies?"], 0,
        "After which reply does the user know the answer to the question?",
        "Only the first answers it, and truthfully. The second is false, and the other two avoid the question, which "
        "leaves the user to guess.",
        topic="persona-honesty", level=1),
    tf("If a bot introduces itself as \"Rahul\" and writes in a friendly way, users have been told that they are talking to "
       "a machine.",
       False, "Who else is called Rahul and writes in a friendly way?",
       "A human name and a warm style suggest a person, if anything. Honest disclosure uses plain words, such as "
       "\"automated assistant\", early in the conversation.",
       topic="persona-honesty", level=1),
    mcq("A clinic's bot can only book visits. It is called \"Dr Asha\" and has a photo of a doctor. 28% of its users describe "
        "symptoms and ask what illness they have. Which reading and which step fit best?",
        ["The name and photo suggest a doctor: present it as a booking assistant",
         "The bot knows too little: let it name the illness for common symptoms",
         "The photo is too small: make it larger, so that users look at it longer",
         "The users are careless: show a warning after each symptom they mention"], 0,
        "What would you expect from somebody called Dr Asha?",
        "Users behave sensibly given what they see: the persona promises medical skill. Changing the promise removes the "
        "cause. Letting a booking bot name illnesses would turn a design fault into a danger.",
        topic="persona-honesty", level=2),
    tf("\"I have used this cream myself for years\" is a false claim when a shop's bot writes it, even if the cream is "
       "good.",
       True, "What would have to be true for the sentence to be true?",
       "A machine has no skin and no years of use, so the sentence invents experience to win trust. \"Many buyers rate it "
       "4 out of 5\", if that is what the data says, would be honest.",
       topic="persona-honesty", level=2),
    mcq("Every opening message must pass this check, which should make sure that users are told they are talking to a "
        "machine. \"Hi, I'm Mia. We both love books!\" passes. What is wrong with the check, and what helps?",
        ["It finds \"bot\" inside \"both\": match whole words, and have people read it",
         "It knows too few words: add others to the list, such as \"machine\"",
         "It ignores capital letters: compare the message as it was written",
         "It accepts any one of the words: require all three in each message"], 0,
        "Which of the three words did the check find in this message?",
        "The message tells users nothing, but \"both\" contains the letters b-o-t. More words would only let more messages "
        "pass, and requiring all three would reject honest ones. Even whole words can mislead (\"I'm not a bot\"), so a "
        "person should read the opening too.",
        code="""
words = ("automated", "virtual assistant", "bot")
def says_so(message):
    return any(w in message.lower() for w in words)
""",
        topic="persona-honesty", level=3),
    mcq("A shop tests hiding that its assistant is a bot until the end of the chat. Sales rise by 6%, but complaints triple "
        "once users find out, and fewer of them come back within three months. The shop's stated goal is that customers "
        "trust it and return. Which decision fits the goal?",
        ["Say it is a bot from the first message, and win sales by being useful",
         "Keep hiding it, because a rise in sales is easier to measure than trust",
         "Keep hiding it, and drop the note at the end that makes users complain",
         "Say it is a bot only when a user has asked for the second time"], 0,
        "Which numbers in the test belong to the stated goal?",
        "The goal is trust and return visits, and both got worse. Dropping the final note hides the complaint and not "
        "the cause, and users can still find out in other ways. Honesty and usefulness do not exclude each other.",
        topic="persona-honesty", level=3),
    out("""
intro = "I'm Zia, an automated helper. I can track or exchange orders."
skills = ["track", "return", "refund"]        # what works today
known = ["track", "return", "exchange", "refund"]
claimed = [k for k in known if k in intro.lower()]
print([c for c in claimed if c not in skills])
""",
        ["['exchange']", "['return', 'refund']", "['track', 'exchange']", "[]"], 0,
        "First list what the introduction offers, then cross out what works.",
        "The introduction offers track and exchange, and only track works. It is honest about being a machine, but it "
        "still promises too much. The opposite list, return and refund, shows skills that users are never told about.",
        question="This check compares what a bot says about itself with what it can do. What does it print?",
        topic="persona-honesty", level=2),
    mcq("Two versions of a savings adviser bot give the same advice, wrong in 10% of cases. Version W is warm and always "
        "sounds sure; version P is plain and says when it is unsure. Users rate W 4.6 and P 4.1 out of 5. When the "
        "advice is wrong, 62% follow it with W and 35% with P; when it is right, 80% follow it with either. The "
        "goal is that users make sound decisions. Which "
        "version is better?",
        ["P, because its users act on far fewer of the wrong answers",
         "W, because a higher rating shows that its advice is better",
         "W, because following the advice shows that users trust the bot",
         "Neither, because both of them are wrong in 10% of the cases"], 0,
        "Which of the numbers measures decisions, and which measures liking?",
        "Both make the same errors and good advice is followed equally often, but with P fewer users act on the "
        "bad. The rating measures how pleasant the bot is. "
        "Trust is good only when it rises and falls with how reliable the answer is.",
        diagram="""
per 1000 pieces of advice, 100 are wrong
W:  62 wrong ones followed    rating 4.6
P:  35 wrong ones followed    rating 4.1
""",
        topic="persona-honesty", level=4),
    # --- channel-choice ---
    mcq("A new employee sits at a computer and has to enter 14 details that they know by heart, such as name, address and "
        "bank account. They want to finish quickly and to correct slips easily. What suits this best?",
        ["A form that shows all the fields, which can be filled and fixed in any order",
         "A chat that asks for one detail per message and then moves on to the next",
         "A phone call in which each detail is spoken and then read back to the person",
         "An open chat that lets the employee guess which of the details are needed"], 0,
        "Nothing has to be found out here. What is left to do?",
        "The details are known, so the task is only entering and checking them. A form shows everything at once, and a "
        "wrong field can be fixed directly. One at a time takes longer and hides what was entered before.",
        topic="channel-choice", level=1),
    tf("Voice can suit someone who is cooking and has flour on both hands better than a screen with buttons.",
       True, "What does each channel need from the user's body?",
       "Speaking and listening leave the hands and eyes free. The same person might prefer a screen later, for example "
       "to compare ten recipes.",
       topic="channel-choice", level=1),
    out("""
words = 150
listening = words / 150 * 60    # 150 words a minute
reading = words / 250 * 60      # 250 words a minute
print(listening, reading)
""",
        ["60.0 36.0", "36.0 60.0", "1.0 0.6", "60.0 100.0"], 0,
        "Work out the minutes first, then turn them into seconds.",
        "150 words take 1 minute to hear and 0.6 minutes to read: 60 and 36 seconds. A reader can also skip ahead, "
        "which a listener can hardly do. Long answers are better shown than spoken.",
        question="An answer of 150 words is read aloud to one user, at 150 words a minute, and shown to another, who reads "
                 "250 words a minute. What does this print, in seconds?",
        topic="channel-choice", level=1),
    mcq("A city has 40 forms for damage claims. 45% of the claims arrive on the wrong form, because people do not know the "
        "official names; they can only say things like \"my neighbour's wall fell on my car\". What deals with the cause?",
        ["A chat that asks what happened, then opens the form that fits",
         "One long form that joins all forty, so there is nothing to pick",
         "A page that lists the forty official names in alphabetical order",
         "A phone line that reads out the forty names, and then repeats them"], 0,
        "What can these people say, and what can they not say?",
        "They can describe the event but not name the form. A conversation starts from their words and does the matching. "
        "Any list of official names, read or heard, asks for the knowledge that they lack.",
        topic="channel-choice", level=2),
    fill("A phone menu reads out 9 options, and each takes 4 seconds. A caller wants the seventh option and presses the key "
         "as soon as it has been read out completely. The caller listens for _____ seconds (a whole number).",
         "28", "The caller also has to hear every option that comes earlier.",
         "7 options x 4 seconds = 28 seconds. On a screen the eye would jump to the option in a moment. Speech has to be "
         "heard in order.",
         topic="channel-choice", level=2),
    out("""
def channel(hands_busy, others_can_hear_secrets, fields):
    if hands_busy and not others_can_hear_secrets:
        return "voice"
    return "form" if fields > 5 else "chat"
print(channel(True, True, 3), channel(True, False, 9))
""",
        ["chat voice", "voice voice", "voice form", "chat form"], 0,
        "Voice needs two conditions at the same time.",
        "In the first call others could hear secrets, so voice is ruled out, and 3 fields give \"chat\". In the second, "
        "the hands are busy and nothing is overheard, so it is \"voice\" before the number of fields is looked at.",
        question="A team has written its rule of thumb as code. What does this print?",
        topic="channel-choice", level=2),
    tf("If speech recognition made no errors at all, a voice-only kiosk would be a good way to ask patients in a crowded "
       "waiting room about their illness.",
       False, "Recognition is solved here. Who else is in the room?",
       "The problem is not accuracy but privacy: everybody can hear the answers. A screen or a form should be offered for "
       "such questions, however good the recognition is.",
       analogy="Think of a bank clerk who shouts your balance across the hall: every word is correct.",
       topic="channel-choice", level=2),
    mcq("A shop replaces its address form of 9 fields by a chat that asks for one field per message. Completed orders fall "
        "from 84% to 70%. Recordings show users noticing a slip in an early field and typing \"go back\", which leads to "
        "several extra messages. What did the chat take away?",
        ["Seeing all the answers at once and fixing one of them directly",
         "Help with deciding which of the nine fields apply to the order",
         "The chance to enter the address in the user's own language",
         "The feeling of being guided by a friendly and patient helper"], 0,
        "What could users do with the slip while it was still a form?",
        "In a form every earlier answer stays visible, and one click corrects it. In the chat it has scrolled away, and "
        "each correction is a new exchange. Known fields gain little from a conversation.",
        diagram="""
form:  name [Meera]  pin [56001 ] <- click, fix
chat:  "go back" -> "To which field?" -> "pin"
       -> "What is the pin?" -> "560001"
""",
        topic="channel-choice", level=3),
    out("""
def form(fields):
    return 20 + 5 * fields    # 20 s to look it over
def chat(fields):
    return 5 + 12 * fields    # each field is an exchange
print(next(n for n in range(1, 20) if form(n) < chat(n)))
""",
        ["3", "2", "4", "15"], 0,
        "Try 1, 2 and 3 fields in both functions.",
        "With 2 fields the form takes 30 seconds and the chat 29. With 3 it is 35 against 41, so 3 is the first number "
        "where the form wins. The chat starts faster, but every field costs more.",
        question="These functions estimate the seconds needed to enter some known fields. What does this print?",
        diagram="""
fields   form   chat
  1       25     17
  2       30     29
  3       35     41   <- form is faster from here
""",
        topic="channel-choice", level=3),
    mcq("70% of the users of a tax form finish it in 6 minutes. The other 30% get stuck at one field, \"type of income\", and "
        "leave. In a trial with a chat instead of the form, most of the stuck users finish, but the others now need 15 "
        "minutes instead of 6. What should the tax office do?",
        ["Keep the form, and offer a chat at the field where people get stuck",
         "Replace the form with the chat, as it helps those who need help most",
         "Keep the form as it was, because it works well for most of its users",
         "Send each user to the form or the chat at random, to be fair to all"], 0,
        "The two groups have different problems. Where exactly do they part?",
        "The form is fast for everybody up to one field, and only that field needs a conversation. Combining them keeps the "
        "6 minutes for most users and helps the rest where they are stuck.",
        analogy="Profile first, then optimise the one slow function instead of rewriting the whole program.",
        topic="channel-choice", level=4),
]
