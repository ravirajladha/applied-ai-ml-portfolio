from helpers import mcq, tf, out, fill, lesson

SUBJECT = "conv-dialogue"

TOPICS = [
    ("state", "Dialogue state"),
    ("slot-filling", "Slot filling: what to ask next"),
    ("tracking", "Tracking changes and joint goal accuracy"),
    ("references", "Carrying context across turns"),
    ("policies", "Policies: choosing the next step"),
    ("confirmation", "Confirmation and the cost of a mistake"),
    ("tool-calls", "Calling tools and telling the truth"),
    ("digressions", "Digressions and resuming"),
    ("safe-actions", "Actions that cannot be undone"),
    ("learning", "Learning a policy by reward"),
]

LESSONS = {
    "state": lesson(
        "People give a request in pieces, over several messages. An assistant that reads only the newest message "
        "loses the rest, so it keeps a running record: the dialogue state.",
        ["The dialogue state holds what the user wants, the details known so far, what the assistant asked last, and "
         "what it has already done.",
         "Each new message changes the state a little. Details that the message does not touch stay as they were.",
         "A short reply gets its meaning from the state: 'Six' is a time after 'When?' and a number of people after "
         "'How many?'.",
         "Every conversation has its own state, stored under its own id, so that two users never mix.",
         "Values that can go stale, such as a price or the seats left, are fetched again before they are used."],
        example="""
state = {"task": "taxi", "last_asked": "pickup"}
reply = "City Mall"
state[state["last_asked"]] = reply     # what was asked?
state["last_asked"] = "passengers"
print(state["pickup"])                 # City Mall
print(state["last_asked"])             # passengers
""",
        trap="Treating the newest message as the whole request. After 'a taxi' and then 'from City Mall', the second "
             "message alone no longer says that a taxi is wanted."),
    "slot-filling": lesson(
        "Many tasks are like filling in a form: a few details are needed before anything can happen. Slot filling "
        "decides which blank to ask about next, and when to stop asking.",
        ["A slot is a named blank in the task, such as `day` or `guests`. A required slot must be filled before the "
         "assistant can act.",
         "The basic rule: ask for the first required slot that is still empty. When none is empty, move on.",
         "Never ask for something the user has already said. One message may fill several slots, or a slot you have "
         "not asked about yet.",
         "Optional slots get a sensible default. Some slots are needed only in some cases, such as a delivery "
         "address when the order is not picked up.",
         "An answer of 0 or 'no preference' fills the slot. Empty means 'not answered yet'."],
        example="""
required = ["dish", "extra_chutney", "pickup_time"]
state = {}
for said in [{"dish": "idli"}, {"extra_chutney": 0}]:
    state.update(said)       # 0 is an answer too
empty = [s for s in required if s not in state]
print(empty)                 # ['pickup_time']
""",
        trap="Walking through the questions in a fixed order whatever the user says. People notice at once when they "
             "are asked for something they gave a moment ago."),
    "tracking": lesson(
        "Users change their minds and correct mistakes. State tracking keeps the record right after every message, "
        "and joint goal accuracy measures how often it does.",
        ["A correction such as 'sorry, I meant the 9th' replaces one value and leaves the other values alone.",
         "A user can also drop a detail ('no breakfast after all'). The tracker must be able to remove a value, not "
         "only add one.",
         "If other values depended on the old one, they must be checked again. A new film makes the chosen show "
         "time doubtful.",
         "Joint goal accuracy is the share of turns at which the whole state is right. One wrong slot makes the "
         "whole turn wrong.",
         "The state is carried forward, so a mistake that nobody repairs also spoils the turns after it."],
        example="""
truth   = [("Ooty", 1), ("Ooty", 3), ("Ooty", 3)]
tracked = [("Ooty", 1), ("Ooty", 1), ("Ooty", 3)]
right = 0
for t, p in zip(truth, tracked):
    right += (t == p)        # the whole state must match
print(right, "of", len(truth), "turns")   # 2 of 3 turns
""",
        trap="Quoting accuracy per slot. When most slots are empty at most turns, a tracker that does nothing already "
             "gets most of them right."),
    "references": lesson(
        "People do not repeat themselves: they say 'that one', 'the later train' or 'and on Sunday?'. The assistant "
        "must fill in the missing part from what came before.",
        ["To understand 'the last one', the assistant must remember the list it showed, in the order it showed it.",
         "A follow-up question often gives only what changed. Everything it leaves out is taken from the question "
         "before it.",
         "Rewriting a follow-up as a full question that makes sense alone helps every later step, such as a search.",
         "Once you know which item the user means, store the item's id, not the words 'that one'.",
         "A model that sees only the last few messages forgets older facts. Keep important facts in the state."],
        example="""
user: Any direct buses to Madurai on Friday?
bot:  Two: one at 21:00 and one at 23:30.
user: And on Sunday?

left out:    direct buses, to Madurai
stands alone: "Any direct buses to Madurai on Sunday?"
""",
        lang="text",
        trap="Working out 'the first one' from a list that was fetched or sorted again after the user saw it. Count "
             "in the list that was on the user's screen."),
    "policies": lesson(
        "Knowing the state is half the job. The policy is the part that looks at the state and picks the next step: "
        "ask, confirm, call a tool, answer or hand over to a person.",
        ["A finite-state policy is a fixed map of steps. It is easy to test, but it breaks down when users answer out "
         "of order.",
         "A frame-based policy works like a form: it accepts the details in any order and asks for what is missing.",
         "A learned policy is trained, either on past conversations or by reward. A language model can also be asked "
         "to pick the next step.",
         "A language model is flexible but can pick a step that is not allowed. Ordinary code should check each step "
         "before it runs.",
         "Designs can be mixed: an open conversation around a strict, fixed payment flow."],
        example="""
def policy(state):
    if "flavour" not in state:
        return "ask flavour"
    if not state.get("agreed"):
        return "confirm order"
    return "place order"
print(policy({}))                     # ask flavour
print(policy({"flavour": "mango"}))   # confirm order
""",
        trap="Writing a safety rule only as a sentence in a prompt. The model will follow it most of the time, and "
             "'most of the time' is not enough for money or private data."),
    "confirmation": lesson(
        "Assistants mishear and misread. A confirmation gives the user the chance to stop a mistake, but every extra "
        "question costs time and patience.",
        ["Explicit confirmation asks directly: 'Cancel order 52, is that right?' The user has to answer before "
         "anything happens.",
         "Implicit confirmation shows the value while moving on: 'A haircut on Tuesday. What time?' The user can "
         "object, but does not have to reply.",
         "Compare the chance of a mistake times its cost with the cost of asking. Costly or permanent: ask. Cheap and "
         "easy to undo: just do it.",
         "When the user answers 'no' and gives the right value in the same message, use that value.",
         "Name the exact values in the question. 'Shall I continue?' gives the user nothing to check."],
        example="""
seconds_to_ask = 4
chance_wrong = 0.05
seconds_lost = {"dim lights": 10, "order": 700}
for action, lost in seconds_lost.items():
    average = chance_wrong * lost
    print(action, average, average > seconds_to_ask)
# dim lights 0.5 False
# order 35.0 True
""",
        trap="Asking 'Are you sure?' at every step. People soon say yes without reading, and the one question that "
             "mattered gets the same quick yes."),
    "tool-calls": lesson(
        "To do something real, the assistant calls a tool: a function or service that searches, books or pays. "
        "Tools need the right inputs, and they fail in ways the user must hear about.",
        ["Before a call, check that every required argument is there. If one is missing, ask for it; do not guess.",
         "Validate the values too: the right type, a date that exists, a number within the allowed range.",
         "Give every call a time limit. If it runs out, say that the service is not answering and offer a next step.",
         "If one part of a job works and another fails, report each part. Do not round it up to 'done' or down to "
         "'failed'.",
         "Keep 'I looked and found nothing' apart from 'I could not look'. They lead the user to different choices."],
        example="""
def tell(result):
    if result["status"] == "error":
        return "I could not check right now."
    if not result["rooms"]:
        return "No rooms are free that night."
    return f"{len(result['rooms'])} rooms are free."
print(tell({"status": "ok", "rooms": []}))
# No rooms are free that night.
print(tell({"status": "error"}))
# I could not check right now.
""",
        trap="Announcing success when the request is sent. 'Your room is booked' is true only after the booking "
             "service has said so."),
    "digressions": lesson(
        "In the middle of a booking, people ask about parking, prices or something else entirely. A good assistant "
        "answers and then picks up where it left off.",
        ["A digression is a side question during a task. Answer it, keep the task's details, and return to the "
         "question that was open.",
         "A stack is a simple way to remember the open tasks: a new task goes on top, and when it ends you continue "
         "with the one below.",
         "Remind the user where you were: 'Back to your haircut on Monday: what time?'",
         "A side question differs from a change of task. After 'forget that, I need something else', do not drag the "
         "user back.",
         "Keep each task's slots separate, so that a date in a side question does not replace the date of the "
         "haircut."],
        example="""
bot:  What time on Monday?          open: haircut
user: Do you cut children's hair?   open: haircut, question
bot:  Yes, from age 3.              open: haircut
bot:  Back to Monday: what time?
""",
        lang="text",
        trap="Reading a side question as the answer to the open question. 'Do you take cards?' is not a time, and "
             "saying 'invalid time' does not help the user."),
    "safe-actions": lesson(
        "A search can be repeated for free. A payment, a sent message or a deletion cannot be taken back so easily, "
        "so the assistant must do it once, and only when asked.",
        ["Before an action that is hard to undo, show the exact details and get one clear yes.",
         "A timeout means the outcome is unknown. The action may have happened and only the reply was lost.",
         "An idempotency key is an id for one request. A service that remembers keys treats a repeat with the same "
         "key as the same request and does not act again.",
         "Create the key once, when the user confirms, and send the same key on every retry. A new request gets a "
         "new key.",
         "Record what has been done in the state, so that code can refuse to do it again."],
        example="""
sent = {}
def send_parcel(key, address):
    if key not in sent:
        sent[key] = address
        return "sent now"
    return "was already sent"
print(send_parcel("p1", "MG Road"))   # sent now
print(send_parcel("p1", "MG Road"))   # was already sent
print(send_parcel("p2", "MG Road"))   # sent now
""",
        trap="Trying again after a timeout as if nothing had happened. If the first request did get through, the user "
             "now has two bookings."),
    "learning": lesson(
        "Instead of writing every rule, you can let a policy learn from the results of whole conversations. The hard "
        "parts are scoring a conversation fairly and practising safely.",
        ["A reward is a number that says how well a conversation went. A common shape is a large bonus for success "
         "and a small cost for every turn.",
         "The policy tries different steps and shifts towards those that lead to a higher total reward.",
         "Learning this way takes many conversations, some of them bad. A simulated user, a program that plays the "
         "user, makes them cheap.",
         "A policy can also be trained to copy what human agents did in past conversations. That needs examples, not "
         "a reward.",
         "The policy pursues the reward as written. If the reward leaves out something you care about, so will the "
         "policy."],
        example="""
def reward(success, turns):
    bonus = 30 if success else 0
    return bonus - 2 * turns       # each turn costs 2
print(reward(True, 5))             # 20
print(reward(True, 11))            # 8
print(reward(False, 3))            # -6
""",
        trap="Judging a policy only by simulated users. They do what their author thought of; real people mumble, "
             "change their minds and wander off."),
}

QUESTIONS = [
    # ---------------- state ----------------
    mcq("The dialogue state is an assistant's running record of what the user wants and what has been settled. A "
        "user sends three messages: 'A table for two', 'On Saturday', 'At eight'. What should the state hold after "
        "the third?",
        ["Two people, Saturday and eight o'clock",
         "Eight o'clock, as the newest message counts",
         "Saturday and eight o'clock, the last two",
         "Two people, the request that came first"], 0,
        "Does a new detail cancel the earlier ones?",
        "Each message adds one detail and leaves the others alone. The state is what lets the assistant act on all "
        "three together, although no single message contains them all.",
        diagram="""
message          state after it
A table for two  people=2
On Saturday      people=2, day=Sat
At eight         people=2, day=Sat, time=20:00
""",
        analogy="A waiter's order pad: each remark adds a line, and the earlier lines stay on the page.",
        topic="state", level=1),
    out("""state = {}
messages = [{"city": "Pune"}, {"nights": 2}, {}]   # last one: "thanks"
for details in messages:
    state.update(details)
print(state)""",
        ["{'city': 'Pune', 'nights': 2}", "{'nights': 2}", "{}", "{'city': 'Pune'}"], 0,
        "What does updating with an empty dictionary change?",
        "Each message contributes the details found in it. 'Thanks' contains none, so the state stays as it was. "
        "Starting a new state per message would have left it empty.",
        question="Each dictionary holds the details found in one message. What does this print?",
        topic="state", level=1),
    tf("The message 'Make it seven' tells an assistant what to do, even if it has kept nothing from earlier in the "
       "conversation.", False,
       "Seven what?",
       "It could mean seven o'clock, seven people or seven boxes. Only the earlier turns say which value 'it' stands "
       "for, so the assistant has to remember them.",
       topic="state", level=1),
    out("""states = {}
log = [("chat1", "city", "Goa"), ("chat2", "city", "Kochi"),
       ("chat1", "day", "Friday"), ("chat2", "nights", 3)]
for chat, slot, value in log:
    states.setdefault(chat, {})[slot] = value
print(states["chat1"])""",
        ["{'city': 'Goa', 'day': 'Friday'}", "{'city': 'Kochi', 'day': 'Friday'}",
         "{'day': 'Friday'}", "{'city': 'Kochi', 'nights': 3}"], 0,
        "Follow only the lines that belong to chat1.",
        "The state is stored per conversation, so messages from two users may arrive mixed up without harm. With one "
        "shared state, the first user would have ended up with a trip to Kochi.",
        question="Messages from two users arrive mixed together. What does this print?",
        diagram="""
chat1 -> {city: Goa,   day: Friday}
chat2 -> {city: Kochi, nights: 3}
""",
        topic="state", level=2),
    mcq("A flight assistant has the slots `origin` and `destination`, both empty. It asks 'Where are you flying "
        "from?' and the user replies 'Delhi'. Which item in the state tells it which slot Delhi belongs to?",
        ["The question the assistant asked last",
         "The list of cities the airline serves",
         "The number of turns there have been so far",
         "The order in which the slots are stored"], 0,
        "The same reply after a different question would mean something else.",
        "'Delhi' fits both slots. It is the origin because the assistant had just asked for the origin. So the state "
        "should record the assistant's own last move, and not only what the user said.",
        topic="state", level=2),
    mcq("An assistant passes the whole conversation to a language model at every turn. What does it gain by also "
        "keeping an explicit record such as `{day: Fri, guests: 4}`?",
        ["Code can check and correct each value before acting on it",
         "The model can no longer misread anything that the user says",
         "Users no longer have to answer the questions they are asked",
         "The conversation itself can be deleted with nothing being lost"], 0,
        "Think about what ordinary code can do with fields but not with free text.",
        "Fields can be validated, logged, shown to the user and compared with what was booked. The record can still "
        "be wrong if the model misreads a message, and it never holds every detail of the conversation.",
        topic="state", level=3),
    out("""belief = {"Goa": 0.6, "Pune": 0.4}     # after turn 1
fits   = {"Goa": 0.3, "Pune": 0.8}     # how well turn 2 fits each
raw = {c: belief[c] * fits[c] for c in belief}
total = sum(raw.values())
belief = {c: raw[c] / total for c in raw}
best = max(belief, key=belief.get)
print(best, round(belief[best], 2))""",
        ["Pune 0.64", "Pune 0.8", "Goa 0.6", "Pune 0.32"], 0,
        "Multiply for each city, then divide by the sum so that the two add up to 1.",
        "0.6 x 0.3 = 0.18 and 0.4 x 0.8 = 0.32. Divided by 0.50 they become 0.36 and 0.64. Keeping several guesses "
        "with probabilities lets a later turn overturn an early mishearing. 0.32 is the value before dividing.",
        question="A voice assistant is unsure which city it heard, so its state holds a probability for each. "
                 "What does this print?",
        diagram="""
        before   fits   product   after
Goa      0.6     0.3     0.18     0.36
Pune     0.4     0.8     0.32     0.64
                 sum     0.50     1.00
""",
        topic="state", level=3),
    out("""saved = {"city": "Mysuru"}
a = dict(saved)               # worker A loads the state
b = dict(saved)               # worker B loads the state
a["nights"] = 2               # A reads "two nights"
b["breakfast"] = "yes"        # B reads "with breakfast"
saved = a                     # A saves the whole state
saved = b                     # B saves the whole state
print(saved)""",
        ["{'city': 'Mysuru', 'breakfast': 'yes'}", "{'city': 'Mysuru', 'nights': 2, 'breakfast': 'yes'}",
         "{'city': 'Mysuru', 'nights': 2}", "{'city': 'Mysuru'}"], 0,
        "Which copy is saved last, and what did that copy never see?",
        "B started from the old state, so its save wipes out A's change. Handle the messages of one conversation one "
        "after another, or refuse a save that is based on an outdated version.",
        question="A user sends two quick messages, and two workers handle them at the same time. What does this print?",
        analogy="Two people editing copies of the same file: whoever uploads last erases the other's work.",
        topic="state", level=3),
    mcq("A user picked a flight at Rs 4,200 in a chat and left. Two days later they return and type 'book it'. The "
        "state still holds the flight and the price. Fares change daily, users must never pay a price they have not "
        "seen, and they should not have to repeat themselves. What is the next step?",
        ["Look the flight up again, and show any change before booking",
         "Book at Rs 4,200, since that is the price the user agreed to",
         "Clear the state, and ask for the route and the date once more",
         "Book at today's price, since the user has already said 'book it'"], 0,
        "Which parts of the state are the user's choices, and which are facts about the world?",
        "The user's choices are still useful, but a price and the seats left can change within minutes. Fetch those "
        "again. If nothing has changed, book; if something has, the user decides on the new facts. Clearing everything "
        "throws away what is still right.",
        topic="state", level=4),

    # ---------------- slot-filling ----------------
    mcq("A train assistant needs three details, called slots: where from, where to, and the date. The user writes: "
        "'I want to go from Nagpur to Surat.' What should the assistant ask next?",
        ["What date would you like to travel?",
         "Which city are you travelling from?",
         "Would you like to pay now by card?",
         "Which city would you like to go to?"], 0,
        "Tick off what the message already contains.",
        "Two of the three slots are filled by the first message, so only the date is missing. Asking for a city again "
        "would show that the assistant did not listen, and payment comes after the slots are complete.",
        topic="slot-filling", level=1),
    out("""needed = ["service", "day", "time"]
filled = {"day": "Monday", "service": "haircut"}
missing = [slot for slot in needed if slot not in filled]
print(missing[0])""",
        ["time", "service", "day", "IndexError"], 0,
        "Go through the needed slots and cross out the filled ones.",
        "Service and day are filled, whatever the order they arrived in. Only time is missing, so that is the next "
        "question.",
        question="This code picks the slot to ask about next. What does it print?",
        topic="slot-filling", level=1),
    fill("A repair booking has 6 required slots. The user's first message fills 3 of them, and the reply to the next "
         "question fills 1 more. The number of required slots still empty is ____ (a whole number).", "2",
         "Take away everything that has been filled so far.",
         "6 - 3 - 1 = 2. A message can fill several slots at once, so the number of questions is often smaller than "
         "the number of slots.",
         topic="slot-filling", level=1),
    mcq("A pizza assistant asks about 12 slots one after another. Only 3 are needed to place an order. Many users "
        "leave before the end. Which change should come first?",
        ["Ask only for the 3 needed slots, and give the others defaults",
         "Ask for all 12 slots in one message, so there is a single turn",
         "Ask for the 9 other slots first, while users are still patient",
         "Ask again for any slot that a user skips, until all 12 are full"], 0,
        "Which questions could the order do without?",
        "Every question is a chance to lose the user. Defaults such as 'normal crust' keep the order possible, and "
        "users who care can still change them. One message with 12 questions is as much work as before.",
        topic="slot-filling", level=2),
    out("""def needed(state):
    slots = ["from", "to", "trip"]
    if state.get("trip") == "round":
        slots.append("return_date")
    return slots

for trip in ["one-way", "round"]:
    state = {"from": "Agra", "to": "Leh", "trip": trip}
    left = [s for s in needed(state) if s not in state]
    print(left)""",
        ["[]\n['return_date']", "['return_date']\n['return_date']", "[]\n[]", "['return_date']\n[]"], 0,
        "For which kind of trip does the list of needed slots grow?",
        "Some slots are needed only when another slot has a certain value. A one-way trip is complete with three "
        "slots, while a round trip still needs the date of return.",
        topic="slot-filling", level=2),
    tf("A restaurant assistant needs a time and the number of guests. It asks 'What time?' and the "
       "user answers 'There will be four of us'. The assistant should discard "
       "the answer, because it is not a time.", False,
       "Is the information useful for the task, even if it came early?",
       "The answer fills the slot for the number of people. A good slot filler stores it and then asks for the time "
       "again. Throwing it away means asking later for something the user has already said.",
       topic="slot-filling", level=2),
    out("""# 100 phones; each question splits them into these groups
groups = {"brand": [60, 20, 20], "size": [25, 25, 25, 25],
          "5G": [95, 5]}
def left(sizes):            # average number left after the answer
    return sum(n * n for n in sizes) / sum(sizes)

best = min(groups, key=lambda q: left(groups[q]))
print(best, left(groups[best]))""",
        ["size 25.0", "5G 5.0", "brand 20.0", "5G 90.5"], 0,
        "A phone from a group of n is wanted with chance n / 100, and then n phones are left.",
        "Averages: brand (3600 + 400 + 400) / 100 = 44, size 2500 / 100 = 25, 5G (9025 + 25) / 100 = 90.5. The 5G "
        "question looks strong because one answer leaves only 5 phones, but that answer is rare.",
        question="An assistant wants to ask the question that narrows the choice most on average (every phone is "
                 "equally likely to be the wanted one). What does this print?",
        diagram="""
brand  60 | 20 | 20       average left 44
size   25 | 25 | 25 | 25  average left 25
5G     95 | 5             average left 90.5
""",
        topic="slot-filling", level=3),
    mcq("Users of a hotel assistant who travel without children are asked 'How many children?' over and over, however "
        "they answer. The code below picks the next question. What is wrong?",
        ["The answer 0 counts as false, so the slot still looks empty",
         "The loop stops at `adults`, so `children` is never checked",
         "The answer is stored as text, so it never equals a number",
         "The slots are checked in the wrong order, so one is skipped"], 0,
        "What does `not 0` give in Python?",
        "`state.get('children')` returns 0, and `not 0` is True, so the answered slot looks unanswered. Test whether "
        "the slot is present (`slot not in state`) instead of whether its value is truthy.",
        code="""
def next_question(state):
    for slot in ["adults", "children", "date"]:
        if not state.get(slot):
            return slot
    return None

state = {"adults": 2, "children": 0}
""",
        analogy="An empty letterbox is not the same as a letter that says 'none'.",
        topic="slot-filling", level=3),
    out("""slots = 3
p_one = 0.9        # chance that a single question works
p_all = 0.5        # chance that one big question fills all three
single = slots / p_one
# if the big one fails, nothing is filled: ask one by one
big = 1 + (1 - p_all) * single
print(round(single, 1), round(big, 1))""",
        ["3.3 2.7", "3.3 1.7", "2.7 2.4", "3.3 4.3"], 0,
        "A question that works with chance p has to be asked 1 / p times on average.",
        "3 / 0.9 = 3.33 questions. The big question costs 1, and half of the time the 3.33 follow: 1 + 1.67 = 2.67. "
        "1.7 forgets the big question itself, and 4.3 assumes that it always fails. If the big question worked less "
        "than 30% of the time, it would cost more than it saves.",
        question="Average number of questions under two ways of filling three slots. A single question is repeated "
                 "until it works. What does this print?",
        topic="slot-filling", level=4),

    # ---------------- tracking ----------------
    mcq("The state says: doctor = Rao, day = Thursday, time = 10:00. The user says 'No, make it Friday.' What should "
        "the state say now? (Whether the doctor is free then is checked in the next step.)",
        ["Doctor Rao, Friday at 10:00",
         "Doctor Rao, Thursday at 10:00",
         "Friday, with the rest empty",
         "Nothing, as the user said no"], 0,
        "What is the one thing that the user objected to?",
        "'No' here rejects one value and 'Friday' replaces it. The doctor and the time were not questioned, so they "
        "stay. If 10:00 turns out to be taken on Friday, the assistant offers other times.",
        topic="tracking", level=1),
    fill("Joint goal accuracy is the share of turns after which the WHOLE tracked state is right. In a conversation "
         "of 5 turns the state is fully right after turns 1, 2 and 5. The joint goal accuracy is ____ percent (a "
         "whole number).", "60",
         "Count the turns that are fully right and divide by all turns.",
         "3 of the 5 turns are fully right: 3 / 5 = 60%.",
         topic="tracking", level=1),
    tf("Joint goal accuracy scores the whole state at each turn. A turn at which five of the six slots are right "
       "therefore earns five sixths of a point.", False,
       "What does the word 'joint' ask of the slots?",
       "All slots must be right together, so this turn earns nothing. The measure is strict because one wrong slot, "
       "such as the date, is enough to spoil a booking.",
       topic="tracking", level=1),
    out("""truth = [{"city": "Agra"},
         {"city": "Agra", "day": "Sat"},
         {"city": "Agra", "day": "Sun"},
         {"city": "Agra", "day": "Sun", "seats": 2}]
tracked = [{"city": "Agra"},
           {"city": "Agra", "day": "Sat"},
           {"city": "Agra", "day": "Sat"},
           {"city": "Agra", "day": "Sat", "seats": 2}]
right = [t == p for t, p in zip(truth, tracked)]
print(sum(right) / len(right))""",
        ["0.5", "0.75", "2", "1.0"], 0,
        "Compare the two states turn by turn. Do all the slots match?",
        "The tracker misses the change from Saturday to Sunday at turn 3, and turn 4 inherits the error, although "
        "the seats are right. Turns 1 and 2 match: 2 / 4 = 0.5. Counting only turn 3 as wrong would give 0.75.",
        question="The user changes the day in the third turn. This computes joint goal accuracy, the share of turns "
                 "where the whole state matches. What does it print?",
        diagram="""
turn   day (true)   day (tracked)   whole state
 1        -             -             right
 2       Sat           Sat            right
 3       Sun           Sat            wrong
 4       Sun           Sat            wrong (inherited)
""",
        topic="tracking", level=2),
    out("""def update(state, changes):
    new = {**state, **changes}
    return {slot: v for slot, v in new.items() if v is not None}

state = {"city": "Mysuru", "parking": "yes"}
# user: "Forget the parking. Two nights, please."
state = update(state, {"parking": None, "nights": 2})
print(state)""",
        ["{'city': 'Mysuru', 'nights': 2}", "{'city': 'Mysuru', 'parking': None, 'nights': 2}",
         "{'city': 'Mysuru', 'parking': 'yes', 'nights': 2}", "{'nights': 2}"], 0,
        "What does the function do with a slot whose new value is None?",
        "None marks a slot that the user has withdrawn, and the filter removes it. A tracker that can only add or "
        "overwrite values has no way to follow 'forget the parking'.",
        topic="tracking", level=2),
    out("""history = [{}]
def say(**details):
    history.append({**history[-1], **details})
def undo():
    history.pop()

say(day="Mon")
say(day="Tue", time="17:00")
undo()                     # "go back to what I had before"
say(seats=2)
print(history[-1])""",
        ["{'day': 'Mon', 'seats': 2}", "{'day': 'Tue', 'time': '17:00', 'seats': 2}",
         "{'day': 'Mon', 'time': '17:00', 'seats': 2}", "{'seats': 2}"], 0,
        "What is the last item in the list just after undo()?",
        "Every turn saves a complete new state, so going back means dropping the newest one. The time came in the "
        "same turn as Tuesday, so it goes too. If the state were changed in place, there would be nothing to go back to.",
        analogy="Commits in version control: each one is a full snapshot, so you can return to the one before.",
        topic="tracking", level=3),
    mcq("A travel assistant's state is: city = Jaipur, hotel = Rose Inn (a hotel in Jaipur), nights = 2. The user "
        "had asked for two nights before naming any city, and now says 'Actually, make it Udaipur.' The design rule is: a "
        "change clears exactly those values that were chosen because of the old one. What is the new state?",
        ["Udaipur, with the hotel cleared and the 2 nights kept",
         "Udaipur, with the hotel kept and the 2 nights kept",
         "Udaipur, with the hotel cleared and the nights cleared",
         "Jaipur, with the hotel now set to Udaipur for 2 nights"], 0,
        "Take the other values one at a time: when was each one chosen, and from what?",
        "The hotel was chosen within Jaipur, so it cannot survive the change. The two nights were settled before "
        "there was a city, so they stay and are not asked for again. Knowing which slots depend on which is part of the design.",
        diagram="""
city ---> hotel        (depends on the city: clear it)
nights                 (stands alone: keep it)
""",
        topic="tracking", level=3),
    fill("A form has 30 slots, and at a typical turn 27 of them are truly empty. A broken tracker leaves every slot "
         "empty at every turn. Counted slot by slot, its accuracy at a typical turn is ____ percent (a whole number).",
         "90",
         "On how many slots is 'empty' the right answer?",
         "27 / 30 = 90%, for a tracker that understood nothing. Its joint goal accuracy at such a turn is 0, because "
         "the 3 filled slots are wrong. That is why accuracy per slot is a flattering number.",
         topic="tracking", level=3),
    mcq("A new tracker's joint goal accuracy is far below the old one's, yet people who read the conversations say it "
        "makes fewer mistakes. It writes times as '7 pm', while the reference answers say '19:00'. What should "
        "be done first?",
        ["Turn both sides into one standard form, then score again",
         "Go back to the old tracker, since the score has dropped",
         "Leave every time slot out of the score, then compare again",
         "Train the new tracker for longer, until the score recovers"], 0,
        "Is '7 pm' a misunderstanding?",
        "An exact match counts '7 pm' and '19:00' as different, and one such slot makes the whole turn wrong. The "
        "score is measuring spelling. Dropping the slot would also hide the real mistakes about times.",
        topic="tracking", level=3),
    out("""# was the update made at each turn right?
ok = [True, True, True, False, True,
      True, True, True, True, True]
state_right = True
joint = 0
for update_ok in ok:
    state_right = state_right and update_ok
    joint += state_right
print(sum(ok) / 10, joint / 10)""",
        ["0.9 0.3", "0.9 0.9", "0.3 0.3", "0.9 0.4"], 0,
        "Once `state_right` is False, can it become True again?",
        "Nine of ten updates are right, but the error at turn 4 stays in the state, so only turns 1 to 3 count. A low "
        "joint score with a high score per update points to errors that are never repaired, not to poor reading.",
        question="A tracker carries its state forward and never repairs an old error. This prints the share of right "
                 "updates, then joint goal accuracy. What is the output?",
        diagram="""
turn     1  2  3  4  5  6  7  8  9 10
update   +  +  +  x  +  +  +  +  +  +
state    +  +  +  x  x  x  x  x  x  x
""",
        topic="tracking", level=4),
    mcq("A cab assistant holds: from = home, to = airport, time = 5:00. The user adds: 'And another one to the "
        "station at 6.' The tracker sets to = station and time = 6:00, and the airport cab is lost. Which change "
        "deals with the cause?",
        ["Let the state hold a list of bookings, each with its own slots",
         "Add a slot named `to_2`, so that a second place can be stored",
         "Forbid changes to a slot once the user has given it a value",
         "Ask the user to repeat the whole request after each message"], 0,
        "Is the new message a correction, or something else?",
        "The state has room for one booking only, so every new value looks like a correction. With a list, the tracker "
        "can tell 'another one' from 'change it'. A slot `to_2` still has no time of its own and fails at a third cab.",
        topic="tracking", level=4),

    # ---------------- references ----------------
    mcq("An assistant lists three hotels. The user asks 'Which of those is the cheapest?' What must the assistant "
        "have kept in order to answer?",
        ["The hotels it has just listed, with their prices",
         "The first message that the user sent in this chat",
         "The names of all the hotels in that part of town",
         "The hotel that most other users choose to book"], 0,
        "What does 'those' stand for?",
        "'Those' points at the assistant's own last message. So the assistant must remember what it said and showed, "
        "not only what the user said.",
        topic="references", level=1),
    out("""shown = ["10:15", "12:40", "18:05"]       # trains on the screen
position = {"first": 0, "second": 1, "last": -1}
for word in ["second", "last"]:
    print(shown[position[word]])""",
        ["12:40\n18:05", "18:05\n10:15", "10:15\n18:05", "12:40\n10:15"], 0,
        "Python counts positions from 0, and -1 is the end of the list.",
        "'The second one' is at index 1, and 'the last one' is at index -1. This works only because the list that was "
        "shown has been kept, in the order in which it was shown.",
        topic="references", level=1),
    fill("A user asks 'What is the weather in Shimla?' and, after the answer, 'And in Manali?' The one word that "
         "names what the second message wants to know about Manali, but leaves out, is ____.", "weather",
         "Say the second question in full.",
         "The full question is 'What is the weather in Manali?' A follow-up gives what is new and leaves the rest to "
         "be taken from the question before it.",
         topic="references", level=1),
    mcq("A user asks 'What is the baggage limit on flights to Dubai?', then 'And for infants?' The assistant rewrites "
        "the second message so that it makes sense alone. Which version is right?",
        ["What is the baggage limit for infants on flights to Dubai?",
         "What is the ticket price for infants on flights to Dubai?",
         "What is the baggage limit for all passengers on flights?",
         "Are infants allowed to travel on flights that go to Dubai?"], 0,
        "Keep everything from the first question that the second one did not change.",
        "The topic (baggage limit) and the route (to Dubai) carry over, and only the passenger changes. The other "
        "versions swap the topic or drop a detail, which a later search cannot repair.",
        topic="references", level=2),
    out("""question = {"about": "weather", "city": "Leh", "day": "today"}
follow_ups = [{"day": "tomorrow"},      # "and tomorrow?"
              {"city": "Kargil"}]       # "and in Kargil?"
for change in follow_ups:
    question = {**question, **change}
print(question["about"], question["city"], question["day"])""",
        ["weather Kargil tomorrow", "weather Kargil today", "weather Leh tomorrow", "weather Leh today"], 0,
        "Each follow-up builds on the question just before it.",
        "The second follow-up changes only the city, and the day stays at 'tomorrow' from the first follow-up. Starting "
        "again from the original question each time would give 'today'.",
        topic="references", level=2),
    tf("An app shows five restaurants, and the user types 'the second one'. The assistant should count in the order "
       "shown to the user, even if its own database lists them in another order.", True,
       "Which list was the user looking at?",
       "The user can refer only to what they saw. The assistant should therefore keep the list as it was displayed.",
       topic="references", level=2),
    out("""shown = [("Asha Inn", 900), ("Bay View", 700), ("City Stay", 800)]
# the user says "the second one", but the code first sorts by price
fresh = sorted(shown, key=lambda hotel: hotel[1])
second = 1
print("user means:", shown[second][0])
print("code books:", fresh[second][0])""",
        ["user means: Bay View\ncode books: City Stay", "user means: Bay View\ncode books: Bay View",
         "user means: Bay View\ncode books: Asha Inn", "user means: City Stay\ncode books: Bay View"], 0,
        "Write out the sorted list, then take the item at index 1 of each list.",
        "Sorted by price the list is Bay View, City Stay, Asha Inn, so 'the second one' becomes City Stay. Nothing "
        "crashes, and the wrong hotel is booked. Resolve the words against the list that was on the screen.",
        diagram="""
position   on the screen   after sorting
   1       Asha Inn 900    Bay View 700
   2       Bay View 700    City Stay 800   <- "second"
   3       City Stay 800   Asha Inn 900
""",
        topic="references", level=3),
    mcq("An assistant sends a language model only the last 6 messages. In message 2 a user mentions a nut allergy. In "
        "message 15 the assistant suggests an almond cake. Which fix is the most reliable?",
        ["Store the allergy in the state, and send it at every turn",
         "Send the last 12 messages, so that more of the chat is seen",
         "Tell the model in its prompt never to forget an allergy",
         "Ask the user to mention the allergy again in each message"], 0,
        "Does message 2 fall inside the last 12 when message 15 is written?",
        "A window forgets by age, not by importance. With 12 messages, message 2 is still out of view by then, and a "
        "prompt cannot bring back text that was never sent. A field in the state stays for as long as it is needed.",
        topic="references", level=3),
    mcq("A shopper says 'I'll take the blue one'. The state stores the text 'the blue one'. Three turns later, after "
        "more lamps were shown, a different blue lamp goes into the basket. What should have been done?",
        ["Store the id of the lamp at the moment the user picked it",
         "Store the whole sentence, so that no word of it gets lost",
         "Search for 'blue lamp' again just before filling the basket",
         "Show fewer lamps, so that no two of them share one colour"], 0,
        "What did 'the blue one' mean when it was said, and what does it mean three turns later?",
        "The words point at something only in their own context. Once the assistant knows which lamp is meant, the id "
        "keeps that meaning fixed. Storing words, however many, or searching later resolves them in the wrong context.",
        analogy="Keeping a primary key instead of 'the third row on the page'.",
        topic="references", level=4),

    # ---------------- policies ----------------
    mcq("The dialogue policy is the part of an assistant that picks its next step. The state shows that the date is "
        "missing. Which of these is the policy's decision?",
        ["To ask the user for the date",
         "To turn the user's voice into text",
         "To find the date in a message",
         "To pronounce the date correctly"], 0,
        "Which one is about what to do next?",
        "The policy looks at the state and chooses an action: ask, confirm, call a tool, answer. Turning speech into "
        "text, reading a message and speaking are jobs of other parts.",
        diagram="""
message -> understand -> state -> POLICY -> reply
                                  ask? confirm? act?
""",
        topic="policies", level=1),
    out("""next_step = {
    ("ask_city", "city"): "ask_date",
    ("ask_date", "date"): "confirm",
    ("confirm", "yes"): "book",
}
step = "ask_city"
for heard in ["city", "date"]:
    step = next_step[(step, heard)]
print(step)""",
        ["confirm", "ask_date", "book", "ask_city"], 0,
        "Follow one arrow for each thing heard.",
        "From ask_city, hearing a city leads to ask_date, and hearing a date leads to confirm. The table of (step, "
        "input) pairs is the whole policy: this is a finite-state machine.",
        question="A policy written as a table of steps. What does this print?",
        diagram="""
ask_city --city--> ask_date --date--> confirm --yes--> book
""",
        topic="policies", level=1),
    mcq("Users of a clinic assistant give the details in any order and often several at once: 'Friday, for my son, "
        "with Dr Iyer if possible'. Which design fits best?",
        ["A form of slots that can be filled in any order",
         "A fixed list of questions, asked one after another",
         "A menu that offers one numbered choice at a time",
         "A tree with a separate branch for each first word"], 0,
        "Which design does not care what comes first?",
        "This is the frame-based design: take whatever slots a message fills, then ask for one that is still empty. "
        "The other three all fix the order in which the details have to arrive.",
        analogy="A paper form does not mind which box you fill in first.",
        topic="policies", level=2),
    out("""next_step = {("ask_city", "city"): "ask_date",
             ("ask_date", "date"): "confirm",
             ("confirm", "yes"): "book"}
step = "ask_city"
for heard in ["date", "city", "yes", "date"]:
    # unexpected input: stay on the same step
    step = next_step.get((step, heard), step)
print(step)""",
        ["confirm", "book", "ask_date", "ask_city"], 0,
        "Only a pair that is in the table moves the machine.",
        "'date' does nothing at ask_city, 'city' moves to ask_date, 'yes' does nothing there, and 'date' moves to "
        "confirm. The early 'yes' is not remembered, so nothing is booked yet.",
        question="This assistant stays where it is when it hears something unexpected. What does this print?",
        topic="policies", level=2),
    fill("A phone menu asks 5 yes/no questions one after another. Each answer opens a separate branch, and branches "
         "never join again. The number of different end points is ____ (a whole number).", "32",
         "How does the number of branches change with each question?",
         "It doubles with each question: 2 x 2 x 2 x 2 x 2 = 32. Fixed flows that branch at every step soon become too "
         "large to write and test, which is one reason to use slots instead.",
         topic="policies", level=2),
    mcq("A language model picks the next step in a banking assistant: ask, look up, transfer or answer. Which check "
        "should ordinary code still make before the step runs?",
        ["Whether that step is allowed in the current state",
         "Whether the reply sounds friendly enough to users",
         "Whether the model gave a long reason for the step",
         "Whether the same step was chosen in the last chat"], 0,
        "Which check stops a transfer that nobody has confirmed?",
        "The model is good at open-ended choices, but it can pick 'transfer' too early. Code can test a hard condition "
        "every time: signed in, amount known, confirmed. A convincing reason from the model proves nothing.",
        topic="policies", level=3),
    out("""def guard(proposed, state):
    if proposed == "book" and not state["confirmed"]:
        return "confirm"
    return proposed

state, done = {"confirmed": False}, []
for proposed in ["search", "book", "book"]:    # model's choices
    step = guard(proposed, state)
    if step == "confirm":
        state["confirmed"] = True              # the user says yes
    done.append(step)
print(done)""",
        ["['search', 'confirm', 'book']", "['search', 'book', 'book']",
         "['search', 'confirm', 'confirm']", "['confirm', 'search', 'book']"], 0,
        "What is `confirmed` the first time the model proposes to book, and what is it the second time?",
        "The first 'book' is replaced by 'confirm', because the user has not agreed yet. After the yes, the second "
        "'book' passes. The model stays free to choose, but it cannot skip the confirmation.",
        topic="policies", level=3),
    tf("One assistant can use a language model for open conversation and still run its payment as a fixed sequence of "
       "steps.", True,
       "Must a single design cover every part of the conversation?",
       "Mixing is common: free choice where mistakes are cheap, and a small state machine where the order matters and "
       "every path has to be tested.",
       topic="policies", level=3),
    mcq("A language model chooses each step of a bank assistant. Its prompt says in capitals to verify identity "
        "first, yet in 2% of chats the balance is shown without that check. What is the strongest fix?",
        ["Make the balance tool refuse until the session is verified",
         "Repeat the rule at the beginning and the end of the prompt",
         "Set the temperature to 0, so that the choice does not vary",
         "Add twenty example chats in which the check is done first"], 0,
        "Which fix still works when the model makes the wrong choice?",
        "The other three may lower the 2%, but none makes the wrong step impossible. A check inside the tool holds "
        "whatever the model proposes. Rules that must never be broken belong where the action runs.",
        analogy="A web form can hide the admin button, but it is the server that must check the permission.",
        topic="policies", level=4),
    mcq("You score a new policy on old conversations: at each turn you count how often it picks the step that the "
        "human agent took. It agrees 70% of the time. What can this number NOT tell you?",
        ["Whether the other 30% are mistakes or equally good steps",
         "How often the policy picks a step that the agent did not take",
         "Whether it matches the agents at more than half of the turns",
         "How many matches to expect in 100 turns of similar chats"], 0,
        "Often there is more than one sensible thing to do next.",
        "Asking for the date before the city may be just as good as the agent's order. The old log also cannot show "
        "how the user would have replied to a different step. To judge results, run whole conversations.",
        topic="policies", level=4),

    # ---------------- confirmation ----------------
    mcq("An explicit confirmation asks the user to say yes or no to a value. An implicit one shows the value while "
        "moving on to something else. Which reply is an implicit confirmation?",
        ["A cab to Dadar. What time should it come?",
         "You want a cab to Dadar. Is that correct?",
         "Where would you like the cab to take you?",
         "What time would you like the cab to come?"], 0,
        "Look for a reply that both shows a value and asks about a different one.",
        "It lets the user see 'Dadar' and object, while the talk moves on to the time. 'Is that correct?' is explicit, "
        "and the last two replies show no value to check.",
        topic="confirmation", level=1),
    mcq("For which request is it most important to ask 'Is that right?' before acting?",
        ["Sending Rs 40,000 to a new account",
         "Searching for morning flights to Leh",
         "Playing the next song in a playlist",
         "Showing the opening hours of a shop"], 0,
        "What would it take to repair a mistake in each case?",
        "A payment to the wrong person is costly and may never come back. A wrong search, song or page is noticed at "
        "once and put right in one more message, so a question there only slows the user down.",
        topic="confirmation", level=1),
    tf("An implicit confirmation, such as 'Two tickets for Sunday. Which film?', lets the user catch a mistake without "
       "spending an extra turn on it.", True,
       "What does the user see, and what are they asked?",
       "The value is visible and the conversation moves on. The risk is that some users do not object even when the "
       "value is wrong, so it suits mistakes that are cheap to fix.",
       topic="confirmation", level=1),
    out("""def choose(sure, risky):     # sure: 0 to 1
    if risky:
        return "explicit"
    if sure < 0.5:
        return "ask again"
    return "implicit" if sure < 0.9 else "none"

cases = [(0.95, True), (0.7, False), (0.3, False)]
print([choose(sure, risky) for sure, risky in cases])""",
        ["['explicit', 'implicit', 'ask again']", "['none', 'implicit', 'ask again']",
         "['explicit', 'none', 'ask again']", "['explicit', 'ask again', 'ask again']"], 0,
        "Take the rules from the top. The first one that fits decides.",
        "The first case is risky, so it is confirmed however sure the assistant is. 0.7 lies between the two limits: "
        "implicit. 0.3 is too low to build on, so the question is asked again.",
        diagram="""
risky?  yes -------------------------> explicit
        no -> sure:  0 ... 0.5 ... 0.9 ... 1
                   ask again | implicit | none
""",
        topic="confirmation", level=2),
    mcq("The assistant asks 'You are going to Panvel, right?' and the user answers 'No, Thane.' What should the "
        "assistant do next?",
        ["Set the destination to Thane and go on",
         "Ask 'Where would you like to go, then?'",
         "Clear the whole booking and start again",
         "Ask 'So you are not going to Panvel?'"], 0,
        "What did the user give besides the 'no'?",
        "The reply rejects the old value and supplies the new one. Asking for the destination again throws away what "
        "was just said. Reading only the 'no' is a common fault of simple yes/no handling.",
        topic="confirmation", level=2),
    out("""ask_cost = 5       # seconds the user spends on one more question
actions = {        # (chance it is wrong, seconds lost if it is)
    "play song": (0.10, 8),
    "set alarm": (0.04, 90),
    "send money": (0.01, 3600),
}
ask = [name for name, (p, loss) in actions.items()
       if p * loss > ask_cost]
print(ask)""",
        ["['send money']", "['play song']", "['set alarm', 'send money']", "[]"], 0,
        "Multiply the chance by the loss for each action and compare with 5.",
        "0.10 x 8 = 0.8, 0.04 x 90 = 3.6, 0.01 x 3600 = 36. Only the last is above 5 seconds. The action least likely "
        "to be wrong is the one to confirm, because the cost of a mistake outweighs its small chance.",
        topic="confirmation", level=3),
    fill("A wrong order costs a user 10 minutes, and 5% of orders are misunderstood. Suppose one confirming question "
         "catches every mistake, and putting a caught mistake right takes no time. On average the question saves time as "
         "long as it takes less than ____ seconds (a whole number).",
         "30",
         "Work out the average loss per order without the question, in seconds.",
         "10 minutes = 600 seconds, and 5% of 600 = 30 seconds lost per order on average. A question that takes 6 "
         "seconds is well worth it. In practice some users say yes to a wrong value, and corrections take time, so the "
         "true limit is lower.",
         topic="confirmation", level=3),
    mcq("An ordering assistant asks 'Shall I go on?' before each of its eight steps. Users nearly always tap Yes, yet "
        "many complain about wrong orders. What is the best change?",
        ["Ask once before ordering, and show the items and the address",
         "Ask twice at every step, so that users have time to think",
         "Make the Yes button bigger, so that nobody can overlook it",
         "Remove every question, since users say yes to all of them"], 0,
        "What did the question 'Shall I go on?' give the user to check?",
        "Frequent questions without content train people to tap Yes without reading. One question at the point that "
        "matters, with the actual values, gives them something to notice. No question at all would let every mistake through.",
        topic="confirmation", level=3),
    mcq("The assistant asks 'Send Rs 5,000 to Asha?' Before answering, the user types 'make it 8,000' and then 'yes'. "
        "The assistant sends Rs 5,000. Which rule prevents this kind of error?",
        ["Tie each yes to the exact values asked, and ask anew after a change",
         "Take the amount from the first question, since it was asked clearly",
         "Let one yes cover the rest of the chat, whatever details may change",
         "Ask for the yes twice in a row, so that the second one is on purpose"], 0,
        "Which question was the 'yes' an answer to?",
        "The question on record was about 5,000, but the user had moved on to 8,000. A change should cancel the open "
        "question and bring a new one: 'Send Rs 8,000 to Asha?' Then the yes has one possible meaning.",
        analogy="A signature applies to the version of the contract that was signed, not to a later draft.",
        topic="confirmation", level=4),

    # ---------------- tool-calls ----------------
    mcq("An assistant can call `check_delivery(pin_code)`, which needs a PIN code. The user asks 'Do you deliver to my "
        "area?' and has not given one. What should the assistant do?",
        ["Ask the user for the PIN code",
         "Call it with an empty PIN code",
         "Call it with a common PIN code",
         "Say that delivery is possible"], 0,
        "What does the call need that nobody has said yet?",
        "A required argument is missing, so the assistant asks for it. An empty or made-up code gives an error, or "
        "worse, a correct answer about the wrong area.",
        topic="tool-calls", level=1),
    out("""def reply(result):
    if result["ok"]:
        return "Booked for " + result["time"]
    return "Not booked: " + result["reason"]

print(reply({"ok": False, "reason": "no seats left"}))""",
        ["Not booked: no seats left", "Booked for no seats left", "KeyError", "Not booked:"], 0,
        "Which branch runs when ok is False?",
        "The reply is built from what the booking service returned, not from what the user hoped for. The failure and "
        "its reason reach the user, who can then choose something else.",
        topic="tool-calls", level=1),
    out("""def problems(args):
    found = []
    if "date" not in args:
        found.append("date is missing")
    if not 1 <= args.get("guests", 1) <= 8:
        found.append("guests must be 1 to 8")
    return found

print(problems({"guests": 12}))""",
        ["['date is missing', 'guests must be 1 to 8']", "['date is missing']", "['guests must be 1 to 8']", "[]"], 0,
        "The two checks do not depend on each other.",
        "There is no date, and 12 is outside the range, so both problems are found. Checking everything before the "
        "call lets the assistant sort it out in one turn, and in its own words instead of the service's error.",
        topic="tool-calls", level=2),
    fill("To plan a trip, an assistant needs three independent searches that take 2, 3 and 4 seconds. It starts all "
         "three at the same moment. The user waits ____ seconds for the last result (a whole number).", "4",
         "When does the slowest one finish?",
         "The searches overlap, so the wait is the longest of them: 4 seconds instead of 2 + 3 + 4 = 9. This works "
         "only because no search needs the result of another.",
         diagram="""
flights  |==|
hotels   |===|
trains   |====|
seconds  0   4
""",
         topic="tool-calls", level=2),
    mcq("A user asks for a flight and a hotel. The flight is booked, and then the hotel booking fails. What should the "
        "assistant tell the user?",
        ["The flight is booked and the hotel is not. Here are your options.",
         "Your trip could not be booked. Please try again at a later time.",
         "Your trip is booked. (It goes on trying the hotel in secret.)",
         "I am still working on it. (It says no more until both are done.)"], 0,
        "Which reply is true for both parts?",
        "The user now owns a flight, so 'could not be booked' may lead to a second one, and 'your trip is booked' "
        "leaves them without a room. Report each part, then let the user choose: another hotel, or cancel the flight.",
        topic="tool-calls", level=3),
    out("""steps = [("hold seat", True), ("add meal", True),
         ("charge card", False), ("send ticket", True)]
done = []
for name, works in steps:
    if not works:
        print("failed:", name)
        print("undo:", done[::-1])
        break
    done.append(name)""",
        ["failed: charge card\nundo: ['add meal', 'hold seat']",
         "failed: charge card\nundo: ['hold seat', 'add meal']",
         "failed: charge card\nundo: ['send ticket', 'add meal', 'hold seat']",
         "failed: charge card\nundo: ['charge card', 'add meal', 'hold seat']"], 0,
        "What is in `done` when the failure happens, and what does [::-1] do to it?",
        "Two steps had worked. Undoing in reverse order is the safe habit, because a later step may depend on an "
        "earlier one: the meal belongs to the held seat. The ticket was never sent, so there is nothing to undo for it.",
        analogy="Taking off your shoes before your socks: undo in the opposite order.",
        topic="tool-calls", level=3),
    mcq("A search tool returns an empty list when there are no flights, and also when the airline's system is down. "
        "On busy days users are told 'There are no flights' although there are. What should change?",
        ["The tool should report an error when it could not search",
         "The tool should search twice before returning an empty list",
         "The assistant should never mention that a list was empty",
         "The assistant should always add that it might be mistaken"], 0,
        "The assistant cannot tell the user a difference that it cannot see.",
        "'Nothing found' and 'could not look' need different replies: one suggests another day, the other suggests "
        "trying again. With one shared value for both, no wording by the assistant can be both clear and right each time.",
        analogy="An HTTP 200 with no rows and an HTTP 503 are different answers, and a client should treat them so.",
        topic="tool-calls", level=3),
    tf("If every argument of a tool call has the right type and lies in the allowed range, the call does what the user "
       "asked for.", False,
       "Could a perfectly valid date still be the wrong date?",
       "Validation catches impossible values, not misunderstood ones. 5 June is a valid date even if the user said "
       "6 June. For costly actions, show the values to the user as well.",
       topic="tool-calls", level=3),
    mcq("A language model calls `book_table(day='Sat', time='19:00', guests=2)`. The call passes every check, but the "
        "user never said how many guests there are. Which control catches this kind of error?",
        ["Require a source for each value: the user or a known default",
         "Require `guests` to be a whole number that is larger than zero",
         "Ask the model for the call twice, and compare the two answers",
         "Rename the argument to `party_size`, so that its role is clearer"], 0,
        "The value 2 is valid. What is wrong with it?",
        "The model filled the gap with a likely number. Type checks accept it, and a second try may well give the same "
        "guess. If a value cannot be traced to the user or to a stated default, the assistant should ask for it.",
        topic="tool-calls", level=4),
    out("""needs = [5, 2, 4]              # seconds each call would take
# plan A: every call has its own limit of 5 seconds
plan_a = sum(min(n, 5) for n in needs)
# plan B: one limit of 8 seconds for the whole turn
left = 8
for n in needs:
    left -= min(n, left)
print(plan_a, 8 - left)""",
        ["11 8", "15 8", "11 11", "5 8"], 0,
        "In plan B, how many seconds are left when the third call starts?",
        "Plan A lets each call run in full: 5 + 2 + 4 = 11 seconds, although no call broke its limit. Plan B has 8, "
        "then 3, then 1 second left, so the third call is cut off at 8. Limits per call do not bound the user's wait.",
        question="Three calls run one after another in a single turn. This prints how long the user waits under two "
                 "plans. What is the output?",
        diagram="""
plan A  |=====|==|====|         11 s
plan B  |=====|==|=x             8 s, then tell the user
""",
        topic="tool-calls", level=4),

    # ---------------- digressions ----------------
    mcq("An assistant booking a table has just asked 'Which day?' The user replies 'Do you have parking?' (they do, "
        "and it is free). Which answer is best?",
        ["Yes, parking is free. Which day would you like to come?",
         "Sorry, that is not a day. Which day would you like?",
         "Yes, parking is free. What else can I help you with?",
         "Thank you, noted. What time would you like to come?"], 0,
        "Two things are open: the user's question and the booking.",
        "Answer the side question, then return to the open one. The second reply ignores the user, the third forgets "
        "the booking, and the last treats 'parking' as if it were a day.",
        topic="digressions", level=1),
    out("""tasks = ["book table"]
tasks.append("parking question")     # a side question comes up
tasks.pop()                          # it has been answered
print("Back to:", tasks[-1])""",
        ["Back to: book table", "Back to: parking question", "IndexError", "Back to: None"], 0,
        "pop() takes away the item added last.",
        "The side question went on top of the stack and came off when it was answered. The booking is on top again, so "
        "that is where the assistant continues.",
        diagram="""
            parking question
book table  book table        book table
  start       side question     answered
""",
        topic="digressions", level=1),
    out("""tasks = []
events = ["start repair", "start price", "end", "start hours"]
for event in events:
    if event == "end":
        tasks.pop()
    else:
        tasks.append(event.split()[1])
print(tasks)""",
        ["['repair', 'hours']", "['repair', 'price', 'hours']", "['price', 'hours']", "['hours']"], 0,
        "Keep the list on paper: add on 'start', remove the newest on 'end'.",
        "'end' closes the task on top, the price question. Then the question about hours is put on top of the repair, "
        "which is still waiting underneath.",
        topic="digressions", level=2),
    mcq("In the middle of booking a new cab, the user writes: 'Leave it, I'd rather cancel the cab I booked "
        "yesterday.' How should the assistant treat this message?",
        ["As a change of task: drop the booking, start a cancellation",
         "As a side question: answer it, then return to the booking",
         "As a correction: put yesterday's date into the new booking",
         "As a goodbye: end the chat, since the user wants to leave it"], 0,
        "Does the user expect to come back to the new booking?",
        "'Leave it' closes the current task, and a new goal follows. Returning to the booking afterwards would annoy "
        "the user. The words 'cancel' and 'yesterday' are not values for the booking in progress.",
        topic="digressions", level=2),
    fill("A user starts a hotel booking. They interrupt it with a question about prices, and interrupt that with a "
         "question about breakfast. While the breakfast question is being answered, ____ earlier tasks are waiting "
         "(a whole number).", "2",
         "Which tasks have been started but not finished?",
         "The booking and the price question are both paused. When breakfast is dealt with, the price question comes "
         "first, then the booking: the newest paused task is the first to be resumed.",
         topic="digressions", level=2),
    mcq("While booking a hotel in Goa, a user asks 'What is the weather in Shimla?' The assistant answers, and then "
        "books a hotel in Shimla. Which change prevents this?",
        ["Give each task its own slots, so one cannot overwrite another",
         "Refuse to answer side questions until the booking is finished",
         "Clear the slots of the booking whenever a side question comes",
         "Always keep the first city that is mentioned, in every task"], 0,
        "Where did the word 'Shimla' get stored?",
        "One shared `city` slot served both the weather and the booking. With slots per task, the question fills only "
        "its own city. Keeping the first city for ever would block real corrections.",
        diagram="""
shared slots            slots per task
city: Goa -> Shimla     booking: city = Goa
                        weather: city = Shimla
""",
        analogy="Two functions with their own local variables, instead of one shared global.",
        topic="digressions", level=3),
    out("""paused = [("order food", 3), ("book cab", 11)]   # (task, turn)
turn_now = 14
limit = 6            # forget tasks paused for more than 6 turns
alive = [task for task, turn in paused
         if turn_now - turn <= limit]
if alive:
    print("Shall we go on with:", alive[-1])
else:
    print("What would you like to do?")""",
        ["Shall we go on with: book cab", "Shall we go on with: order food",
         "What would you like to do?", "IndexError"], 0,
        "How many turns has each task been waiting?",
        "The food order was paused 11 turns ago and has lapsed. The cab was paused 3 turns ago, so it is offered. "
        "A limit stops the assistant from bringing up something the user has long forgotten.",
        topic="digressions", level=3),
    mcq("Bot: 'Shall I cancel your order?' User: 'Would I get a refund?' Bot: 'Yes, within 5 days. Is that clear?' "
        "User: 'Yes.' The order is cancelled at once, and the user is upset. What is the fault in the design?",
        ["The yes was matched to an older question, not to the latest one",
         "The side question was answered, when it should have been refused",
         "The refund was explained before the order had been cancelled",
         "The word yes was accepted, when a longer reply was needed"], 0,
        "Which question had the user just been asked?",
        "The yes answered 'Is that clear?', but the assistant was still waiting for a yes to the cancellation. A new "
        "question should replace the old one, and after a digression the cancellation must be asked again.",
        topic="digressions", level=4),

    # ---------------- safe-actions ----------------
    mcq("Which of these actions by an assistant is the hardest to undo?",
        ["Sending a message to a customer",
         "Searching for a flight to Kochi",
         "Saving a private draft of a note",
         "Adding an item to a shopping list"], 0,
        "After which one has somebody else already seen the result?",
        "Once a message has been read, it cannot be taken back. The search changes nothing, and the draft and the list "
        "can be edited later. Actions that reach the outside world deserve more care.",
        topic="safe-actions", level=1),
    fill("A payment page is slow, so the user taps Pay twice. Each tap sends a charge of Rs 300, and nothing checks "
         "for repeats. The total charged is Rs ____ (a whole number).", "600",
         "What does the payment service do with each request it gets?",
         "Two requests arrive and both are carried out: 2 x 300 = 600. The service cannot know that the second tap was "
         "impatience, unless both requests carry the same id.",
         topic="safe-actions", level=1),
    tf("An assistant sends a booking request and gets no reply before the time limit. It can now be sure that no "
       "booking was made.", False,
       "At which point could the reply have got lost?",
       "The request may have arrived and been carried out, with only the reply lost or late. After a timeout the outcome "
       "is unknown, which is different from failed.",
       diagram="""
assistant --- book ---> service   (books the room)
assistant   x--- ok --- service   (reply is lost)
assistant: no answer ... what happened?
""",
       topic="safe-actions", level=2),
    mcq("A call to book a restaurant table times out. The booking system can be searched by the request's reference "
        "number, and the search shows every booking that was made. What should the assistant do next?",
        ["Look up the reference, and book again only if nothing is found",
         "Book again straight away, since a timeout means that it failed",
         "Book again with a new reference, so that the two stay separate",
         "Tell the user that it is booked, since the request was sent off"], 0,
        "What does the assistant need to find out first?",
        "The first request may have worked. Looking it up turns 'unknown' into 'booked' or 'not booked'. Booking again "
        "blindly risks two tables. Claiming success risks a user who arrives and has no table.",
        analogy="The phone line drops just after you place an order: you ring back and ask whether they got it.",
        topic="safe-actions", level=2),
    out("""made = {}                    # the service's own records
def book(key, seat, lose_reply=False):
    made.setdefault(key, seat)     # a known key adds nothing
    if lose_reply:
        raise TimeoutError
    return made[key]

try:
    book("k7", "12A", lose_reply=True)
except TimeoutError:
    print("retry gives", book("k7", "12A"))
print("bookings:", len(made))""",
        ["retry gives 12A\nbookings: 1", "retry gives 12A\nbookings: 2", "retry gives None\nbookings: 1",
         "TimeoutError"], 0,
        "What was already in the records when the reply was lost?",
        "The first call did make the booking, and only its reply was lost. The retry carries the same key, so the "
        "service finds the record and returns it instead of adding a second one.",
        question="The first reply is lost and the assistant tries again. What does this print?",
        topic="safe-actions", level=2),
    out("""made = {}                       # the service's own records
def book(key):
    made[key] = "table for two"

for attempt in range(3):        # every reply gets lost
    key = f"request-{attempt}"
    book(key)
print(len(made))""",
        ["3", "1", "2", "0"], 0,
        "Write down the key used in each attempt.",
        "The key is created inside the loop, so the attempts look like three different requests. Create the key once, "
        "before the first attempt, and reuse it. The service can only recognise a repeat by its key.",
        question="An assistant retries one booking. How many bookings does the service end up with?",
        topic="safe-actions", level=3),
    mcq("A food assistant builds its idempotency key (an id the shop uses to ignore repeats) from the user and the "
        "dish: `ravi-dosa`. Retries are safe, but some real orders never arrive. Which orders?",
        ["A second dosa that the same user orders on a later day",
         "A dosa that two different users order at the same moment",
         "A first order whose reply was lost, so that it was retried",
         "An order for several different dishes by the same user"], 0,
        "When does a new request get a key that was used before?",
        "The key names the user and the dish, not the request, so next week's dosa looks like a repeat and is ignored. "
        "Use one new key for each order the user confirms. Other users and other dishes already get other keys.",
        topic="safe-actions", level=3),
    tf("An assistant sends the same idempotency key (an id that marks repeats) with every retry of a payment. The user "
       "can still be charged twice.", True,
       "Who has to notice the repeat?",
       "The key is only a label. The service has to store the keys it has handled and compare each new request with "
       "them. A service that ignores the key charges again, so there you must look up the first payment "
       "before trying again.",
       topic="safe-actions", level=3),
    mcq("In a long chat, old messages are cut to save space. A language model sees 'yes, pay the bill' but no longer "
        "sees that the payment was made, so it calls the payment tool again with a new key. What is the best fix?",
        ["Record the payment in the state, and have code block a repeat",
         "Tell the model in its prompt to pay each bill only one time",
         "Keep twice as many messages, so that the result stays in view",
         "Set the temperature to 0, so that the model's choice is fixed"], 0,
        "What should decide that a bill is already paid: the model's view of the chat, or a record?",
        "The model acts on what it can see, and at some length the evidence will be cut again. A record outside the "
        "chat, checked by code before every payment, does not depend on the window or on the model's choice.",
        topic="safe-actions", level=4),
    mcq("A transfer of Rs 500 with key K times out. The user now says 'make it 800 in total'. If a key has been used "
        "before, this bank moves no money and just answers 'done', without an amount. It can also look up what was sent "
        "under a key. Which step is right?",
        ["Find out what happened to K, then settle the change with the user",
         "Send Rs 800 with key K, so that it takes the place of the first one",
         "Send Rs 800 with a new key at once, since the first one timed out",
         "Send Rs 300 with key K, so that the two add up to the new amount"], 0,
        "Work out what each option does if the first transfer went through, and if it did not.",
        "If the Rs 500 went through, a new key at once makes it 1,300. With key K the bank says 'done' either way, "
        "and nobody knows whether 500 or 800 was sent. Once the fate of K is known, the change can be made safely. Some "
        "services reject a used key that comes with a new amount; the first payment must be looked up there too.",
        diagram="""
total sent, if the first 500    went through   did not
 800, key K                          500          800
 800, new key                      1,300          800
 300, key K                          500          300
""",
        topic="safe-actions", level=4),
    mcq("An assistant may crash at any moment while it books a courier. It must neither book twice nor lose a request. "
        "The courier can be asked whether it has booked a reference, and its answer is always right and final. Which way "
        "of keeping notes works?",
        ["Note 'started' before and 'done' after; if only 'started', ask the courier",
         "Note 'done' before the call; after a crash, trust the note and do nothing",
         "Note 'done' after the call; after a crash without a note, book once again",
         "Keep no notes at all; after a crash, ask the user to send the request again"], 0,
        "For each option, imagine a crash just before the call and one just after it.",
        "'Done' written too early loses the request if the crash comes before the call. Written only afterwards, it "
        "leads to a second booking if the crash comes in between. 'Started' marks the doubtful cases, which can then be checked.",
        topic="safe-actions", level=4),

    # ---------------- learning ----------------
    mcq("A policy can learn from a reward, a number that says how well a conversation went. Which reward suits an "
        "assistant that should book the right table without wasting time?",
        ["+20 for a correct booking, and -1 for every turn",
         "+20 when the chat ends, and +1 for every turn",
         "+1 for every turn, and 0 for a correct booking",
         "-20 for a correct booking, and -1 for every turn"], 0,
        "What should earn points, and what should cost a little?",
        "Success earns a lot, and each turn costs a little, so the best score is a correct booking in few turns. "
        "Points per turn would teach the assistant to keep people talking.",
        topic="learning", level=1),
    fill("A conversation earns +20 if the task succeeds, and loses 1 point for every turn. A booking succeeds after 6 "
         "turns. Its total reward is ____ (a whole number).", "14",
         "Add the bonus, then take off the cost of the turns.",
         "20 - 6 = 14. The same success in 10 turns would earn 10, so shorter successful conversations score higher.",
         topic="learning", level=1),
    tf("A simulated user is a program that plays the part of the user, so that a policy can practise on many "
       "conversations without real people.", True,
       "Who would have to sit through thousands of clumsy practice conversations otherwise?",
       "It gets a goal, such as 'a table for four on Friday', and answers the assistant's questions. Practice becomes "
       "cheap and mistakes harm nobody, but the program behaves only as it was built to.",
       analogy="A flight simulator: crash as often as you need to before you carry passengers.",
       topic="learning", level=1),
    out("""def score(turns, success):
    return (20 if success else -10) - turns

quick   = [score(4, True), score(4, False)]
careful = [score(9, True), score(9, True)]
print(sum(quick) / 2, sum(careful) / 2)""",
        ["1.0 11.0", "16.0 11.0", "3.0 11.0", "5.0 20.0"], 0,
        "Work out the four scores first. A failure loses the turns as well.",
        "quick: 20 - 4 = 16 and -10 - 4 = -14, so the average is 1. careful: 11 and 11. The short policy fails half of "
        "the time, and here a failure costs far more than five extra turns.",
        question="Two policies are compared on two conversations each. What does this print?",
        topic="learning", level=2),
    mcq("A policy may ask, confirm, book or end the chat at any turn. A team gives it -1 for every turn and nothing for "
        "success or failure. After long training, what is it most likely to do?",
        ["End the chat as early as it can, with nothing booked",
         "Ask about every slot, since that makes success likely",
         "Confirm every value, since a mistake would cost points",
         "Book correctly and quickly, since that is what users want"], 0,
        "Which behaviour loses the fewest points under this rule?",
        "A chat of one turn scores -1, and a correct booking in 6 turns scores -6. The policy sees only the reward, so "
        "giving up at once is the best it can do. Success has to be worth more than the turns it takes.",
        topic="learning", level=2),
    tf("A dialogue policy can be trained by copying the next steps that human agents chose in past conversations, "
       "without any reward.", True,
       "What does each past turn give you: a score, or an example of what to do?",
       "Each turn is a labelled example: this state, that next step. This is ordinary supervised learning, often used "
       "as a starting point. Its limit is that it copies the agents' habits, good and bad.",
       topic="learning", level=2),
    out("""def value(p_right, extra_turns):
    # right booking: +20, wrong booking: -30, each turn: -1
    return p_right * 20 - (1 - p_right) * 30 - extra_turns

book_now  = value(0.8, 0)
ask_first = value(0.98, 1)     # one question, fewer mistakes
print(round(book_now, 1), round(ask_first, 1))""",
        ["10.0 18.0", "10.0 19.0", "16.0 18.6", "22.0 19.2"], 0,
        "Work out three parts for each: the gain, the loss, and the cost of the turn.",
        "Book now: 16 - 6 = 10. Ask first: 19.6 - 0.6 - 1 = 18. With these rewards a policy learns to ask when it is "
        "unsure. Nobody wrote that rule: it follows from the price of a mistake.",
        question="The average reward of two choices when the assistant is not sure of the date. What does this print?",
        topic="learning", level=3),
    mcq("A policy trained with simulated users books correctly in 95% of simulated chats, but in only 61% of chats "
        "with real people. What is the most likely reason?",
        ["Real people do things that the simulated users never did",
         "Real chats are longer, and each turn takes a point off the score",
         "The policy needs more practice with the same simulated users",
         "The policy stops working when it is no longer being trained"], 0,
        "What has the policy never met in practice?",
        "Simulated users answer clearly and stay on topic, unless someone builds in the opposite. Real users change "
        "their minds, joke and leave. More practice with the same program improves only the 95%.",
        topic="learning", level=3),
    tf("Old logs come from a policy that confirmed every payment. They are enough to measure how well a policy that "
       "never confirms would do.", False,
       "Do the logs contain a single payment without a confirmation?",
       "The logs show nothing about what happens when the question is left out. A choice that was never tried cannot be "
       "scored from the record, so it has to be tested, in small numbers or with simulated users.",
       topic="learning", level=3),
    mcq("A support assistant earns +1 whenever the user does not write again within 24 hours. During training the "
        "reward climbs, but more and more of these users phone the company about the same problem. What has probably "
        "happened?",
        ["It learned to make people give up, which counts as solved",
         "It learned to answer too fast for people to read the reply",
         "It stopped learning, so the reward rose only by pure chance",
         "It solved more problems, and the phone calls are unrelated"], 0,
        "In how many ways can a user fall silent?",
        "Silence stands for 'solved', but it also covers 'gave up' and 'phoned instead'. The policy found the cheaper "
        "way to get silence. Reward the thing itself, such as a fixed fault or a confirmed answer, and watch a second measure.",
        analogy="Judging a help desk by closed tickets, and then finding that tickets are closed unanswered.",
        topic="learning", level=4),
]
