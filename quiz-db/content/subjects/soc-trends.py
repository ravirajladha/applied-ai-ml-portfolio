from helpers import mcq, tf, out, fill, lesson

SUBJECT = "soc-trends"

TOPICS = [
    ("bursts", "What trending means"),
    ("baselines", "Baselines, weekly patterns and z-scores"),
    ("events", "Finding events and merging posts"),
    ("bots", "Bots and signals of automation"),
    ("coordination", "Coordinated accounts and innocent look-alikes"),
    ("base-rates", "Base rates in detection"),
    ("rumours", "Rumours and how they travel"),
    ("checking", "Checking a claim"),
    ("moderation", "Moderation trade-offs"),
    ("engagement", "Ranking for engagement and what it rewards"),
]

LESSONS = {
    "bursts": lesson(
        "A trending list should show what is new, not what is always big. Once you see trending as a comparison "
        "with the past, you can tell a real burst from ordinary noise.",
        ["A burst is a sudden rise above a topic's own usual level. A topic with few posts can trend; a huge "
         "topic that is as huge as ever does not.",
         "When everybody posts more, as in the evening, every count rises. Dividing by the number of all posts "
         "shows whether a topic really grew.",
         "Count different accounts as well as posts. A few very busy accounts can produce many posts without "
         "many people being interested.",
         "A short counting window reacts fast but jumps about by chance. A long window is calm but late.",
         "A rise can also be slow. Comparing only with the last hour misses it; compare with an older level too."],
        example="""
topic         usual/hour   now    times usual
good morning      8,000   8,400   1.05
tram strike          25     500   20

by volume: good morning     by burst: tram strike
""",
        lang="text",
        trap="Sorting topics by number of posts and calling the top ones trends. The same everyday words would "
             "lead the list each day."),
    "baselines": lesson(
        "To say 'unusual' you must first say what is usual. A baseline gives the usual level, and a z-score says "
        "how surprising today is compared with ordinary ups and downs.",
        ["A baseline is the level you expect, often the mean of earlier, similar periods.",
         "z-score = (today - usual) / spread, where the spread (standard deviation) is the typical distance of a "
         "day from the mean.",
         "Compare like with like. Many topics have a weekly rhythm, so a Saturday belongs next to earlier "
         "Saturdays.",
         "On tiny counts a ratio means little: from 1 to 3 posts is three times as much and may be pure chance.",
         "Keep the value you are testing, and old bursts, out of the baseline. A median is moved far less by one "
         "extreme day than a mean."],
        example="""
from statistics import mean, pstdev
past = [48, 52, 48, 52]
usual, spread = mean(past), pstdev(past)
print(usual, spread)             # 50 2.0
print((60 - usual) / spread)     # 5.0
""",
        trap="Using one average for all days of the week. A topic that is always busy at weekends then raises a "
             "false alarm every Saturday."),
    "events": lesson(
        "When something happens, hundreds of people describe it in their own words. Grouping those posts turns a "
        "flood of text into one line that a person can act on.",
        ["An event is one happening, such as a burst pipe. Posts belong together when their words are similar "
         "and they are close in time.",
         "Clean the text before comparing it: capitals, punctuation and extra spaces should not make two posts "
         "different.",
         "A good label for a group is a word that is much more common in the group than in ordinary posts.",
         "A loose rule for merging mixes different events. A strict rule splits one event into several groups.",
         "Merge copies for display, but keep their number: how many people passed a warning on is information."],
        example="""
18:01  Smoke from the bakery on Elm Street
18:03  bakery on elm street is smoking!!
18:04  Anyone found a set of keys?
18:06  Fire engine outside the Elm St bakery

event 1: bakery, Elm Street   3 posts
event 2: lost keys            1 post
""",
        lang="text",
        trap="Grouping by words alone. The same sentence about a power cut in spring and in autumn is about two "
             "events; the time belongs to the comparison."),
    "bots": lesson(
        "Some accounts are run by programs. That can be helpful, harmless or harmful. This topic helps you to "
        "recognise automation and to say no more than the evidence shows.",
        ["A bot is an account whose posts are made by a program. The word says how it posts, not whether it is "
         "honest.",
         "An account that announces earthquakes or bus delays and says that it is automatic is honest "
         "automation.",
         "Typical signs are very many posts, very even gaps between them, and activity at every hour of the day "
         "for weeks.",
         "Each sign has innocent causes: tools that post at a set time, or a team that works in shifts. Several "
         "signs together say more than one.",
         "Good or varied writing does not prove that a person wrote it."],
        example="""
from statistics import pstdev
clock = [300, 300, 301, 299]     # seconds between posts
person = [40, 900, 15, 3000]
print(pstdev(clock) < 10)        # True
print(pstdev(person) < 10)       # False
""",
        trap="Treating 'automated' and 'harmful' as one label. You would block the weather service and miss "
             "people who mislead others by hand."),
    "coordination": lesson(
        "Sometimes many accounts are one voice in disguise. Often they only look that way. Learn what the "
        "evidence can show, so that ordinary people are not accused.",
        ["Deceptive coordination means that accounts follow one plan while they pose as people who do not know "
         "each other.",
         "Open joint action is normal: a club that asks its members to post about its fair hides nothing.",
         "Look for the same text, the same links and the same timing, again and again. Once can be chance.",
         "Innocent reasons are common: a share button that fills in the text, a big piece of news, a school "
         "class with one task.",
         "Rare behaviour says more than common behaviour. Sharing the day's top story links nobody to anybody."],
        example="""
seen together                       how telling?
same top headline, one evening      hardly
same filled-in game score           hardly
same 8 obscure links, for weeks     strong: look closer
""",
        lang="text",
        trap="Calling everybody in a group a fake account. Ordinary people who believed a post and passed it on "
             "end up in the same group as those who planned it."),
    "base-rates": lesson(
        "A detector can be right about most accounts and still be wrong about most of the accounts it flags. A "
        "little counting shows why, and tells you when to trust a flag.",
        ["The base rate is the share of all accounts that really are bots, before any detector is used.",
         "Precision is the share of flagged accounts that really are bots: true flags / all flags.",
         "If bots are rare, genuine accounts are so many that a small error rate on them gives a large number of "
         "false flags.",
         "Work with whole numbers: take 1,000 accounts, split them into bots and genuine, and count the flags in "
         "each group.",
         "A second check on the flagged accounts helps a lot, if it does not make the same mistakes as the "
         "first."],
        example="""
bots, genuine = 50, 950      # out of 1,000 accounts
true_flags = bots * 80 // 100         # catches 80%
false_flags = genuine * 20 // 100     # wrong on 20%
print(true_flags, false_flags)        # 40 190
print(round(true_flags / (true_flags + false_flags), 2))
# 0.17
""",
        trap="Hearing 'wrong on only 2% of genuine accounts' and concluding that 98% of the flags are right. The "
             "answer depends on how many bots there are to find."),
    "rumours": lesson(
        "News often arrives before anyone can confirm it. Knowing how unconfirmed claims move helps you to notice "
        "them early and to pass on less of what is wrong.",
        ["A rumour is a claim that is going around without confirmation. It may turn out true, false or partly "
         "true.",
         "Replies carry signals: questions such as 'is this confirmed?' and denials such as 'I am there, it is "
         "open' show that readers have doubts.",
         "Count sources, not reports. If five pages quote one post, there is one source.",
         "While copies double at a steady pace, each delay in the answer matters a great deal.",
         "A correction does not reach everybody who saw the claim. Measure how many of them it did reach."],
        example="""
page 1 quotes a post by Ira
page 2 quotes page 1
page 3 quotes a post by Ira
page 4 rang the swimming pool and asked

4 reports, but 2 sources: Ira, and the pool itself
""",
        lang="text",
        trap="Taking 'not confirmed' to mean 'false'. Early reports of a real accident are unconfirmed too. Say "
             "what is known and what is still missing."),
    "checking": lesson(
        "Checking a claim is a short list of plain questions: who says so, when, what does the picture really "
        "show, and what would settle it. Anybody can learn to ask them.",
        ["Start with a claim that can be checked: it names a place, a time or a number. 'Things are getting "
         "worse' cannot be settled.",
         "Go to whoever would know first-hand: the road office for a road, the maker for a product.",
         "Look at the date. An old article can be correct and still mislead when it is shared as today's news.",
         "A real picture can carry a false caption. If a copy was online before the event, it does not show the "
         "event.",
         "If nothing settles the claim yet, say 'unconfirmed', and name what is missing."],
        example="""
claim: "Library roof fell in this morning" + photo

who says so?     a page that names no witness
the photo?       online since last winter
who would know?  the library: "we are open as usual"
result           the claim is false, the photo is old
""",
        lang="text",
        trap="Stopping when the picture turns out to be real. The question is not only 'was it edited?' but "
             "'does it show this place on this day?'"),
    "moderation": lesson(
        "Someone has to decide what stays up. Each rule makes two kinds of mistakes, and a team has only so many "
        "hours. This topic is about choosing with open eyes.",
        ["A wrong removal takes down a post that is allowed. Missed harm leaves up a post that breaks the rules. "
         "Making one rarer usually makes the other more common.",
         "People review what programs cannot decide. If more posts arrive than they can read, a backlog grows.",
         "Order the queue by expected harm: how likely the post is to be harmful, how bad it would be, and how "
         "many people will see it.",
         "An appeal lets an author ask for a second look. It corrects wrong removals; it says little about harm "
         "that was missed.",
         "Checking a random sample of all decisions shows both kinds of mistakes."],
        example="""
waiting = 0
for arriving in [50, 90, 30]:      # reports per hour
    waiting = max(0, waiting + arriving - 60)
    print(waiting)                 # 0, then 30, then 0
""",
        trap="Reporting only how much was removed. The number grows when the filter gets better and also when it "
             "takes down more posts that did nothing wrong."),
    "engagement": lesson(
        "A feed has to put something first. Many feeds put first what gets the most reactions. That sounds "
        "neutral, but it decides what people see and what authors write.",
        ["Engagement means reactions: likes, comments, shares, time spent. A ranker gives each a weight and adds "
         "them up.",
         "It does not measure approval or truth. An angry comment counts as much as a grateful one.",
         "Posts at the top are seen more, so they collect more reactions and stay at the top. Small early leads "
         "can grow.",
         "Authors notice what is rewarded and write more of it.",
         "Judge a ranker by several measures: reactions, and also hides, reports and whether people come back."],
        example="""
weights = {"likes": 1, "comments": 4}
recipe = {"likes": 90, "comments": 5}
insult = {"likes": 10, "comments": 40}
for post in (recipe, insult):
    print(sum(weights[k] * post[k] for k in weights))
# 110, then 170
""",
        trap="Reading a rise in engagement as a rise in satisfaction. Quarrels, shocks and corrections of false "
             "claims all raise the number."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ bursts
    mcq("On a social site the topic `weather` gets about 50,000 posts every day, today as well. The topic `Mill Bridge` usually gets 20 posts a day, but today it has 3,000. Which topic belongs on a trending list?",
        ["`Mill Bridge`, since it is far above its own usual level",
         "`weather`, since it has many more posts than the other one",
         "Both of them, since each one has thousands of posts today",
         "Neither, since people were already posting about both topics"], 0,
        "Which of the two would tell a regular reader something new?",
        "Trending means a sudden rise compared with the topic's own past. `Mill Bridge` has 150 times its usual "
        "level. `weather` is large every day, so listing it would tell nobody anything.",
        diagram="""
 posts     weather      #####  #####  #####  #####
           Mill Bridge  .      .      .      ##
                        Mon    Tue    Wed    today
 (heights not to scale: look at the change)
""",
        analogy="A smoke alarm should react to smoke in your kitchen, not to the fact that kitchens are warm.",
        topic="bursts", level=1),
    fill("A topic usually gets 40 posts an hour. In the last hour it got 360. That is ____ times its usual level (a whole number).",
         "9",
         "Compare the new count with the usual one by dividing.",
         "360 / 40 = 9. This ratio is the simplest burst score. The difference, 320 posts, would say less: for a "
         "topic with 100,000 posts an hour, 320 more is nothing.",
         topic="bursts", level=1),
    tf("A trending list compares each topic with its own recent past. A topic can therefore drop off the list while people post about it just as much as yesterday.",
       True,
       "What happens to the 'recent past' when a high level lasts?",
       "After some days the high level is the usual level, so the topic no longer stands out. Leaving the list "
       "does not mean that people lost interest or that somebody removed it.",
       topic="bursts", level=1),
    out("""usual = {"cricket": 9000, "traffic": 4000, "recall": 30}
today = {"cricket": 9900, "traffic": 6000, "recall": 600}
by_count = max(today, key=today.get)
by_rise = max(today, key=lambda t: today[t] / usual[t])
print(by_count, by_rise)""",
        ["cricket recall", "cricket traffic", "recall recall", "cricket cricket"], 0,
        "Work out today / usual for each of the three topics.",
        "By count `cricket` leads with 9,900. The rises are 1.1, 1.5 and 20 times, so `recall` leads by rise. "
        "`traffic` has the largest extra number of posts (2,000), which is a third way to rank.",
        topic="bursts", level=2),
    out("""# (posts on the topic, all posts on the site)
afternoon = (200, 10_000)
evening = (300, 30_000)
for topic, everything in (afternoon, evening):
    print(100 * topic / everything)""",
        ["2.0\n1.0", "2.0\n3.0", "200.0\n300.0", "0.02\n0.01"], 0,
        "The code divides by all posts, not by the topic's earlier count.",
        "The topic has more posts in the evening, but its share fell from 2% to 1%: everybody posts more in the "
        "evening. By count it looks like a rise; by share it is fading.",
        analogy="A shop that sells 50% more umbrellas while the number of shoppers triples has not become an umbrella hit.",
        topic="bursts", level=2),
    mcq("The tag `new ice cream` jumps from 30 to 2,000 posts an hour. A closer look shows that 1,900 of the posts come from six accounts. Which extra measure would have kept this from looking like wide interest?",
        ["The number of different accounts that used the tag",
         "The number of characters in each post with the tag",
         "The average number of posts per hour over one year",
         "The number of other tags that rose in the same hour"], 0,
        "The posts are many. What is few here?",
        "Six people are not a crowd, however often they post. Counting different accounts, or limiting how many "
        "posts of one account count, separates wide interest from a few loud voices. A longer baseline would still "
        "show a huge jump.",
        topic="bursts", level=2),
    mcq("A trend monitor counts posts per topic in windows of 60 minutes. To react faster, the team switches to windows of 2 minutes and keeps the same rule, 'three times the usual count'. What gets worse?",
        ["More small topics pass the limit by chance alone",
         "Large topics can no longer reach the limit at all",
         "Every real burst is now noticed later than before",
         "The usual count of each topic becomes much larger"], 0,
        "A topic with 30 posts an hour has how many in two minutes?",
        "A topic with 30 posts an hour averages 1 in two minutes, and 3 posts in one window happen by chance quite "
        "often. Short windows are faster and noisier, so they need a higher limit or a minimum count.",
        diagram="""
 60-minute windows:  30  28  33  31    calm
  2-minute windows:  1 0 3 1 0 2 1 4   jumpy
""",
        topic="bursts", level=3),
    out("""hours = [100, 140, 190, 260, 360, 500, 700, 980]
sudden = any(b > 2 * a for a, b in zip(hours, hours[1:]))
large = hours[-1] > 5 * hours[0]
print(sudden, large)""",
        ["False True", "True True", "False False", "True False"], 0,
        "The first test looks at neighbouring hours, the second at the two ends.",
        "No hour is more than double the one before (each step is about 1.4 times), yet the last is 9.8 times the "
        "first. A rule that compares only with the previous hour never sees a steady climb, so compare with an "
        "older level as well.",
        topic="bursts", level=3),
    mcq("Topics on your trending list get five times more posts after they are listed. You want to know how much of this the list itself causes. Which comparison answers that best?",
        ["Leave out some qualifying topics at random and compare the two groups",
         "Compare the posts for each listed topic before and after it was listed",
         "Compare the listed topics with the topics that did not reach the limit",
         "Compare the topics at the top of the list with those at the bottom of it"], 0,
        "The two groups should differ in one thing only.",
        "A listed topic was already rising, so before/after mixes its own growth with the effect of the list. "
        "Topics that did not qualify were rising less. Among topics that all qualified, chance decides who is "
        "listed, so the difference is the work of the list.",
        analogy="An A/B test with a holdout: hide the feature from a random part of those who would have got it.",
        topic="bursts", level=4),
    # ------------------------------------------------------------------ baselines
    fill("The topic `bus timetable` had 18, 22, 20, 19 and 21 posts on the last five days. A simple baseline is the mean of these days. The baseline is ____ posts (a whole number).",
         "20",
         "Add the five days up first.",
         "The sum is 100, and 100 / 5 = 20. New days are now compared with 20 posts instead of with a feeling.",
         topic="baselines", level=1),
    mcq("A z-score tells how unusual a value is: subtract the usual value, then divide by the usual spread (how far days typically are from the usual value). A topic usually has 100 posts a day with a spread of 10. Today it has 130. What is its z-score?",
        ["3", "30", "13", "1.3"], 0,
        "Two steps: a subtraction, then a division.",
        "(130 - 100) / 10 = 3: today is three typical distances above normal. 30 forgets to divide, 13 forgets to "
        "subtract, and 1.3 is the ratio of today to usual.",
        diagram="""
 usual 100
   |----10----|----10----|----10----|
  100        110        120        130   today
              z=1        z=2        z=3
""",
        topic="baselines", level=1),
    out("""def z(now, usual, spread):
    return (now - usual) / spread

steady = z(240, usual=200, spread=10)
jumpy = z(240, usual=200, spread=80)
print(steady, jumpy)""",
        ["4.0 0.5", "0.5 4.0", "40.0 40.0", "1.2 1.2"], 0,
        "Both topics rose by the same 40 posts. What differs?",
        "40 / 10 = 4.0 and 40 / 80 = 0.5. For the steady topic 40 extra posts are remarkable; the jumpy one moves "
        "that much on an ordinary day. A ratio (1.2 for both) cannot see the difference.",
        topic="baselines", level=2),
    mcq("The topic `farmers market` has 900 posts today, a Sunday. The last four Sundays had 880, 910, 905 and 895. The mean over all days of the week is 300. What should the monitor report?",
        ["Nothing unusual, as today matches the earlier Sundays",
         "A strong burst, as today has three times the mean of all days",
         "A strong burst, as Sunday has more posts than Saturday had",
         "Nothing at all, as weekend days should be left out of the data"], 0,
        "What did you expect to see on this day of the week?",
        "Compare like with like. Against other Sundays (about 898) today is ordinary. Against the mean of all days "
        "the topic would 'trend' every single Sunday. Dropping weekends would hide real weekend events.",
        analogy="A bakery does not call each Saturday a record because it sells more than on an average Tuesday.",
        topic="baselines", level=2),
    out("""week = [40, 40, 40, 40, 40, 200, 160]   # Mon ... Sun
past = week + week                      # two equal weeks
today = 80                              # a Wednesday
all_days = sum(past) / len(past)
wednesdays = past[2::7]
usual = sum(wednesdays) / len(wednesdays)
print(today / all_days, today / usual)""",
        ["1.0 2.0", "2.0 1.0", "1.0 1.0", "1.0 0.4"], 0,
        "past[2::7] takes every seventh day, beginning with the first Wednesday.",
        "All days average 560 / 7 = 80, so today looks perfectly normal. The two earlier Wednesdays average 40, so "
        "today is twice the usual. One baseline for all days not only raises false alarms at weekends, it also "
        "hides real rises on quiet days. 0.4 compares with a Saturday.",
        topic="baselines", level=2),
    tf("A rise from 1 post to 4 posts is stronger evidence of a real event than a rise from 1,000 posts to 2,000, because the first ratio is larger.",
       False,
       "How easily could three extra posts appear with nothing going on?",
       "Three extra posts need only three people, and among thousands of rare topics some do this every hour by "
       "chance. A thousand extra posts hardly happen without a reason. Ratios mislead when the usual count is tiny.",
       topic="baselines", level=2),
    out("""topics = {              # (usual, now)
    "rare": (2, 14),
    "common": (90, 390),
}
def rise(name, k):
    usual, now = topics[name]
    return (now + k) / (usual + k)
print(max(topics, key=lambda t: rise(t, 0)),
      max(topics, key=lambda t: rise(t, 10)))""",
        ["rare common", "rare rare", "common rare", "common common"], 0,
        "Work out all four values; k is added above and below the line.",
        "With k = 0 the rises are 7.0 and about 4.3, so `rare` wins. With k = 10 they are 24 / 12 = 2.0 and "
        "400 / 100 = 4.0. The constant barely touches large counts but calms tiny ones, where a dozen posts would "
        "otherwise top the list.",
        topic="baselines", level=3),
    out("""from statistics import mean, median
past = [20, 20, 20, 20, 420]    # one old burst
today = 100
print(today / mean(past), today / median(past))""",
        ["1.0 5.0", "5.0 1.0", "1.0 1.0", "5.0 5.0"], 0,
        "How far does a single extreme day move each of the two averages?",
        "The mean is 500 / 5 = 100, so today looks normal. The median, the middle value, is 20, so today is five "
        "times the usual. One old burst in a mean baseline can hide the next event; a median mostly ignores it.",
        diagram="""
 past:  20  20  20  20  420
                |
        median 20      mean 100  (pulled up by 420)
""",
        analogy="One billionaire walks into a cafe: the mean income explodes, the middle guest's income hardly moves.",
        topic="baselines", level=3),
    fill("If posts arrive independently of each other, the spread (standard deviation) of an hourly count is about the square root of its mean. A topic has a mean of 25 posts an hour and gets 45 in the last hour. Under this assumption its z-score is ____ (a whole number).",
         "4",
         "Find the spread from the mean before you use the z-score formula.",
         "The spread is about the square root of 25, which is 5, so z = (45 - 25) / 5 = 4. The rule gives a first "
         "estimate when there is little history. Real posts often trigger other posts, so the real spread is "
         "usually larger.",
         topic="baselines", level=3),
    out("""from statistics import mean, pstdev
def z_last(window):
    return (window[-1] - mean(window)) / pstdev(window)

for now in (50, 5000):
    window = [20] * 9 + [now]
    print(round(z_last(window), 2))""",
        ["3.0\n3.0", "3.0\n498.0", "0.3\n3.0", "30.0\n4980.0"], 0,
        "The value being judged is also in the window. Write its height above the others as h.",
        "With ten values, nine equal and one higher by h, the mean lies h/10 above the nine and the spread is "
        "3h/10. So z = (9h/10) / (3h/10) = 3 for any h. A rule such as 'alert above z = 3' could never fire here. "
        "Leave the current value out of its own baseline.",
        topic="baselines", level=4),
    mcq("A monitor follows 100,000 topics, all of them busy. The mean and spread of each come from two years of quiet hours, and a recount confirms them. If the counts followed the normal curve, about 135 topics would pass z = 3 in a quiet hour. In fact about 600 pass in every quiet hour, and editors find no news behind them. What is the most likely reason?",
        ["Posts set off other posts, so large jumps are commoner than the curve says",
         "Watching many topics at once raises the chance of an alarm for each of them",
         "A z-score above 3 cannot occur in a quiet hour, so the counting is faulty",
         "The spreads are too small, as quiet hours vary less than other hours do"], 0,
        "The 135 rests on the number of topics, their spreads and the shape of the curve.",
        "Replies and shares are not independent, so counts come in clumps: many calm hours and a few very high ones "
        "(a heavy tail). Even with the right spread, more hours then lie beyond z = 3 than the normal curve allows. "
        "Set the limit from past quiet hours, not from the curve. The spreads were measured on quiet hours, so they "
        "fit. More topics give more alarms in total, not a higher chance for each.",
        topic="baselines", level=4),
    # ------------------------------------------------------------------ events
    mcq("Within ten minutes 400 people post that the swimming pool on Hill Road is shut, each in slightly different words. What should a dashboard for the town's service team show?",
        ["One event, with the 400 posts attached to it",
         "One alert per post, so that no report is lost",
         "The first post only, with the others deleted",
         "The most liked post only, with no post count"], 0,
        "How many things have happened in the town?",
        "One thing happened, so the team needs one line, together with how many people reported it and a way to "
        "read the posts. 400 alerts bury other news. Showing a single post loses the size and the details.",
        analogy="An error tracker groups 400 equal crashes into one issue and shows the count next to it.",
        topic="events", level=1),
    fill("Posts that report the same happening belong to one event. The list of posts contains ____ different events (a whole number).",
         "3",
         "Give each post a letter, and use the same letter for the same happening.",
         "Posts 1, 2 and 4 are about water on Lake Road, posts 3 and 5 about the power cut, and post 6 about an "
         "umbrella: 3 events in 6 posts.",
         code="""1  08:02  Lake Road is flooded near the school
2  08:05  Water all over Lake Road!
3  08:06  Power cut in Old Town
4  08:09  Lake Road closed, water knee deep
5  08:11  No electricity in Old Town since 8
6  08:15  Lost a blue umbrella at the station""",
         lang="text",
         topic="events", level=1),
    out("""posts = ["Bridge CLOSED!", "bridge closed", "Bridge closed...",
         "Bridge open again"]
def clean(text):
    return "".join(c for c in text.lower()
                   if c.isalpha() or c == " ")
print(len(set(posts)), len({clean(p) for p in posts}))""",
        ["4 2", "4 1", "3 2", "4 4"], 0,
        "What is left of each post when capitals and punctuation are gone?",
        "All four strings differ, but after cleaning the first three are all `bridge closed`. The fourth says "
        "something else and stays apart. A little cleaning merges many copies before any similarity is computed.",
        topic="events", level=2),
    mcq("A program has grouped 200 posts and needs one word as the label of the event. The table gives the share of posts that contain each word. Which word is the best label?",
        ["`tanker`, as it is far above its usual share",
         "`the`, as it occurs in most posts of the group",
         "`road`, as it is common both here and elsewhere",
         "`today`, as every event happens on some day"], 0,
        "A label should tell this group apart from all other posts.",
        "`tanker` is 350 times more common here than usual, so it says what is special. `the` is everywhere. "
        "`road` is four times its usual share, which helps but fits many events. Comparing with the usual share is "
        "the burst idea applied to words.",
        code="""word     in this group   in all posts
the           90%             88%
road          40%             10%
tanker        35%              0.1%
today         30%             25%""",
        lang="text",
        topic="events", level=2),
    tf("Two posts with exactly the same words can belong to two different events.",
       True,
       "Think of a sentence that is true on several days of the year.",
       "`Fire drill at the town hall` can be posted in March and again in September. Similar words are not enough: time, "
       "and often place, must fit as well.",
       topic="events", level=2),
    out("""minutes = [0, 4, 9, 130, 133]   # posts on `power cut`
events = [[minutes[0]]]
for before, now in zip(minutes, minutes[1:]):
    if now - before > 60:
        events.append([])
    events[-1].append(now)
print([len(e) for e in events])""",
        ["[3, 2]", "[5]", "[3, 1, 1]", "[2, 3]"], 0,
        "A new list starts only after a silence of more than an hour.",
        "The gaps are 4, 5, 121 and 3 minutes. Only 121 is above 60, so the list splits there into 3 and 2 posts. "
        "Splitting at silences is a cheap way to separate two events that use the same words.",
        diagram="""
 0 4 9 ................................ 130 133
 [event 1]        121 min of silence     [event 2]
""",
        topic="events", level=2),
    mcq("A program adds a new post to a group if it resembles the group's newest post. By evening, a group that began with a flooded street is full of posts about a rain quiz on television. What went wrong, and what helps?",
        ["The group drifted in small steps; compare with its centre instead",
         "The posts came too slowly; shorten the time between two checks",
         "The first post was too short; start each group with a longer one",
         "The similarity was too strict; accept posts that are less similar"], 0,
        "Each post was close to the one before it. Was it close to the first?",
        "Flood, rain, rain on television, quiz: each step is small, the whole way is long. Comparing with a summary "
        "of the group (its centre) or with several of its posts slows such chains. It is no full cure, since the "
        "centre moves too, so also look back at the first posts now and then. Accepting less similar posts would "
        "make the drift worse.",
        diagram="""
 flood -- heavy rain -- rain on TV -- rain quiz
   |_______________ far apart ____________|
""",
        topic="events", level=3),
    out("""groups = {"bridge shut": 70, "bridge closed": 90,
          "no way over the bridge": 60, "tea break": 20}
limit = 150
print([g for g in groups if groups[g] >= limit])
bridge = sum(n for g, n in groups.items() if "bridge" in g)
print(bridge, bridge >= limit)""",
        ["[]\n220 True", "[]\n240 True", "['bridge closed']\n220 True", "[]\n90 False"], 0,
        "First check each group alone against the limit, then add the ones that share a word.",
        "No single wording reaches 150, so no alert is raised, though 220 people report the same closure. Merging "
        "has to come before the burst test, or an event told in many ways stays invisible.",
        topic="events", level=3),
    mcq("To keep the trending list clean, a team deletes all near-identical posts before counting. Then the road office's notice about a closed bridge is passed on by 8,000 people, and the event never appears on the list. Which change repairs this and keeps the list clean?",
        ["Show one text per group, but keep the number of accounts behind it",
         "Stop looking for near-identical posts and count each post separately",
         "Lower the limit of the list until events with a single post can pass",
         "Delete only copies that arrive more than a day after the first post"], 0,
        "What information was thrown away together with the copies?",
        "Repetition is a nuisance on the screen but a signal in the count. Grouping keeps both: one line to read "
        "and the size of the crowd (accounts, so that one busy account does not count many times). Without "
        "merging, the list would fill with copies again; a limit of one post lets everything in.",
        topic="events", level=3),
    mcq("A trending list merges posts that share at least 80% of their words and shows the oldest text of each group. A shop posts `Batch 41 of our oat biscuits is recalled, please bring them back`. An hour later it corrects itself: the same sentence with batch 47. The list keeps showing 41. Passed-on copies of both notices often differ by a word or two. What is the best repair?",
        ["Compare numbers, dates and words like `not` separately; split if they differ",
         "Raise the limit to 95% of the words, so that the notices fall into two groups",
         "Merge as before, but show the text that most accounts have passed on so far",
         "Stop merging, so that every wording of the two notices has its own line"], 0,
        "Compare the two notices word by word, then a notice and a copy with one word changed.",
        "The notices share 11 of 12 words, and so do a notice and a copy with one word changed. No limit on shared "
        "words can part the first pair and keep the second together, so 95% would scatter ordinary copies. What "
        "matters is which word changed. The older, wrong text is likely to have the most copies for a while.",
        topic="events", level=4),
    # ------------------------------------------------------------------ bots
    mcq("On social media, what does it mean to call an account a bot?",
        ["Its posts are made by a program, not typed by a person",
         "Its posts contain false claims that mislead the readers",
         "Its owner has hidden the real name and has no picture",
         "Its owner is paid by a company to praise its products"], 0,
        "The word describes how the account works.",
        "Bot is short for robot: a program does the posting. It may tell the truth or not. People can also spread "
        "false claims, hide their names or be paid, and that does not make them bots.",
        topic="bots", level=1),
    tf("An account posts every train delay on one line automatically and says so in its profile. It is a bot, and it can still be useful to travellers.",
       True,
       "Are 'made by a program' and 'harmful' the same thing?",
       "It is automated, open about it, and helpful. A rule such as 'remove all bots' would take it down too, so "
       "ask separately how an account works and what it does.",
       topic="bots", level=1),
    fill("An account published 2,880 posts in one full day of 24 hours. On average that is one post every ____ seconds (a whole number).",
         "30",
         "How many seconds does a day have?",
         "24 x 3,600 = 86,400 seconds, and 86,400 / 2,880 = 30. Nobody types a post every 30 seconds for a whole "
         "day, so a program, or at least a tool, is at work. That alone does not say that it is harmful.",
         topic="bots", level=1),
    out("""from statistics import mean, pstdev
gaps = {                 # seconds between posts
    "account A": [600, 601, 599, 600, 600],
    "account B": [30, 2400, 75, 5200, 610],
}
for name, g in gaps.items():
    print(name, pstdev(g) < 0.1 * mean(g))""",
        ["account A True\naccount B False", "account A False\naccount B True",
         "account A True\naccount B True", "account A False\naccount B False"], 0,
        "pstdev is the typical distance from the mean. Which list hardly moves?",
        "A's gaps stay within a second or so of 600, far below a tenth of the mean. B's gaps run from half a minute "
        "to over an hour, as people's do. Very even gaps point to a timer. They do not say what the timer is for.",
        diagram="""
 A  |----|----|----|----|----|      like a clock
 B  ||--------|-|---------------|   like a person
""",
        topic="bots", level=2),
    mcq("A small cafe's account posts its lunch menu at exactly 11:00 every day. What is the most careful conclusion?",
        ["It probably uses a tool that posts at a set time",
         "It is probably part of a network of fake accounts",
         "It is certainly run by a person with a good clock",
         "It is probably stolen, as shops post at any hour"], 0,
        "What ordinary reason could a busy cook have for such punctuality?",
        "Scheduling posts is common for shops, clubs and offices. The even timing is a sign of automation, and "
        "automation of this kind is harmless. One sign says little about intentions.",
        topic="bots", level=2),
    out("""signs = {   # even gaps, active 24 hours, repeats one text
    "bakery":  (True, False, False),
    "night_dj": (False, True, False),
    "acct_77": (True, True, True),
    "news_desk": (True, True, False),
}
print([a for a, s in signs.items() if sum(s) >= 2])
print([a for a, s in signs.items() if any(s)])""",
        ["['acct_77', 'news_desk']\n['bakery', 'night_dj', 'acct_77', 'news_desk']",
         "['acct_77']\n['bakery', 'night_dj', 'acct_77', 'news_desk']",
         "['acct_77', 'news_desk']\n['acct_77']",
         "['bakery', 'acct_77', 'news_desk']\n['acct_77', 'news_desk']"], 0,
        "True counts as 1 when it is added up.",
        "Asking for two signs leaves two accounts to look at; asking for any sign flags everybody, the bakery "
        "included. Even so `news_desk` may be an honest newsroom, so the list is a place to look and not a verdict.",
        topic="bots", level=2),
    tf("If an account's posts are fluent, polite and never repeat themselves, the account cannot be automated.",
       False,
       "What are programs able to write today?",
       "Programs can produce varied, fluent text, so good writing is weak evidence for a person. Timing, links, "
       "the history of the account and its connections to other accounts say more, and even they can mislead.",
       topic="bots", level=3),
    out("""posts_per_hour = [0] * 23 + [48]
average = sum(posts_per_hour) / 24
print(average, max(posts_per_hour))
print(average > 10, max(posts_per_hour) > 10)""",
        ["2.0 48\nFalse True", "2.0 48\nTrue True", "48.0 48\nTrue True", "2.0 2\nFalse False"], 0,
        "One rule looks at the whole day, the other at the busiest hour.",
        "48 posts spread over 24 hours are 2 an hour, which looks calm, but all of them came within one hour. A "
        "limit on the daily average misses short, intense activity, so check the busiest hour too. A person "
        "commenting live on a match can also look like this.",
        topic="bots", level=3),
    mcq("A bot detector is trained on accounts that were suspended in the past (bots) and on accounts still active (genuine). It scores 97% on held-out accounts from the same data. A manual check of random active accounts then finds many bots it missed. Why did the test look so good?",
        ["The labels hold only the bots that the older rules were able to catch",
         "The held-out accounts were too many, so mistakes averaged themselves out",
         "The detector saw suspended accounts, whose later posts are not available",
         "The manual check used random accounts, which contain fewer bots than usual"], 0,
        "Where did the word 'bot' in the training data come from?",
        "The missed bots sat in the data as 'genuine', in training and in the test. So the model learned to copy "
        "the old rules, and the test rewarded it for that. A random, hand-labelled sample is needed to measure "
        "what the old rules never saw.",
        analogy="Testing a spell checker only on mistakes that the previous spell checker had underlined.",
        topic="bots", level=4),
    mcq("A detector gives a newsroom's account a bot score of 0.93: it posts day and night, very often, and always links to one site. The site plans to suspend every account above 0.9. What is the best objection?",
        ["The score is about automation, while the rule should be about harm or deceit",
         "The score is too close to 0.9, so the limit should simply be raised to 0.95",
         "The score must be wrong, as a real newsroom could not get a value above 0.9",
         "The score punishes links, so accounts that link to one site should be left out"], 0,
        "The number may be quite right. Right about what?",
        "The account probably is automated in part, so the detector did its job. The mistake is using that answer "
        "for another question. Look at what the account does and whether it hides what it is. A higher limit only "
        "moves the same confusion to other accounts.",
        diagram="""
                 open, useful      deceptive
 automated       train status      act on it
 by hand         most people       act on it
""",
        topic="bots", level=3),
    # ------------------------------------------------------------------ coordination
    mcq("Many groups post together. What turns joint posting into deceptive coordination?",
        ["The accounts follow one plan but pose as unrelated people",
         "The accounts belong to people who know each other well",
         "The accounts write about one subject on the same evening",
         "The accounts agree with each other and share their posts"], 0,
        "Which of these hides something from the reader?",
        "Readers are misled about how many independent people are speaking. Friends, fans and neighbours also know "
        "each other, agree and post on one evening, and nothing about that is hidden.",
        analogy="Ten reviews by ten guests are ten opinions. Ten reviews by the owner under ten names are one.",
        topic="coordination", level=1),
    tf("Neighbours agree to post about the same broken street light on Friday evening, each under their own name. This is deceptive, because the posts were arranged.",
       False,
       "Is anybody pretending to be somebody else?",
       "Arranging a joint action is ordinary. Each neighbour is a real person who speaks openly. It would be "
       "deceptive if one person ran all the accounts, or if the neighbours denied that they had agreed.",
       topic="coordination", level=1),
    out("""posts = [("a1", "Buy at Tim's"), ("a2", "Buy at Tim's"),
         ("a3", "Nice soup"), ("a1", "Buy at Tim's"),
         ("a4", "Buy at Tim's"), ("a5", "Nice soup")]
who = {}
for account, text in posts:
    who.setdefault(text, set()).add(account)
print({t: len(a) for t, a in who.items() if len(a) >= 3})""",
        ["{\"Buy at Tim's\": 3}", "{\"Buy at Tim's\": 4}",
         "{\"Buy at Tim's\": 3, 'Nice soup': 2}", "{\"Buy at Tim's\": 4, 'Nice soup': 2}"], 0,
        "A set keeps each account once.",
        "The text was posted four times, but `a1` did it twice, so three different accounts share it. `Nice soup` "
        "has two accounts and is dropped. The result is a list of texts to look at, not a proof.",
        topic="coordination", level=2),
    mcq("On a Sunday morning 500 accounts post `I finished the Lake Run!` with the same wording and the same link, all within an hour. What is the most likely explanation?",
        ["The race app offers a button that fills in the text",
         "One person has written all the posts under 500 names",
         "The runners have copied the wording from each other",
         "A program has taken over the accounts of the runners"], 0,
        "What would 500 runners do on their phones just after the finish?",
        "Share buttons, petitions, quizzes and games produce the same text from many real people. Before you "
        "suspect a plan, look for an app or a page that supplies the words.",
        topic="coordination", level=2),
    mcq("Which finding about 30 accounts is the strongest reason to look closer for a hidden plan?",
        ["For three weeks they shared the same little-known links within minutes",
         "On one evening they all shared the most-read headline within an hour",
         "On the first of January they all posted the same three-word greeting",
         "In one week they all shared a link to the most popular song of the week"], 0,
        "Which one would 30 strangers hardly ever do by accident?",
        "Evidence is strong when chance and ordinary habits rarely produce it. The day's top story, a holiday "
        "greeting and a hit song reach nearly everybody. Little-known links, close in time, again and again, need "
        "another explanation. It can still be innocent, such as a shared newsletter.",
        topic="coordination", level=2),
    out("""from itertools import combinations
from collections import Counter
shared = [            # who posted each link within one minute
    ["a", "b", "c"], ["a", "b"], ["b", "d"],
    ["a", "b", "e"], ["c", "d"], ["a", "b"]]
pairs = Counter()
for group in shared:
    pairs.update(combinations(sorted(group), 2))
print(pairs[("a", "b")], pairs[("c", "d")], pairs[("a", "d")])""",
        ["4 1 0", "4 2 1", "5 1 0", "2 1 0"], 0,
        "For each pair, count the links that both accounts posted.",
        "a and b appear together for four of the six links, c and d for one, a and d for none. One joint link "
        "means little; a pair that keeps returning is worth a look. Counting pairs over many links is a usual "
        "first step.",
        diagram="""
 a ===4=== b        c ---1--- d
 (thick edges are the ones to look at)
""",
        topic="coordination", level=3),
    fill("A day is cut into 100 time slots. Account A posts in 10 of them and account B in 20 of them, and they choose their slots independently. In how many slots do you expect both to post, just by chance? ____ (a whole number)",
         "2",
         "What share of the slots does B use? Apply it to A's slots.",
         "B is active in 20% of the slots, so also in about 20% of A's 10 slots: 10 x 20 / 100 = 2. Joint "
         "timing counts as a sign only when it is well above this number. People who sleep at the same time overlap "
         "more than this simple sum says.",
         topic="coordination", level=3),
    out("""accounts = 20_000
pairs = accounts * (accounts - 1) // 2
chance = 1 / 1_000_000     # a pair matches by accident
print(round(pairs * chance))""",
        ["200", "400", "0", "20000"], 0,
        "How many pairs do 20,000 accounts form?",
        "There are about 200 million pairs, so a one-in-a-million accident happens about 200 times. A match that "
        "seems impossible for two given accounts is expected somewhere among all pairs. Ask for more evidence per "
        "pair as the number of pairs grows. 400 counts each pair twice.",
        analogy="Any one lottery ticket hardly ever wins, yet with enough tickets somebody wins most weeks.",
        topic="coordination", level=4),
    mcq("An investigation finds 12 accounts that ran a false `school closed` message to one plan. The group found by the software has 900 members: the 12, and 888 parents who believed the message and passed it on. The site's rules penalise planned deception, not honest mistakes, and it wants false beliefs corrected. What should it do?",
        ["Act on the 12 accounts, and send the correction to the 888 parents",
         "Act on all 900 accounts, since each of them helped to spread the claim",
         "Act on none of them, since most members of the group did nothing wrong",
         "Act on the accounts with the most followers, since they reached the most"], 0,
        "Who knew that the message was false?",
        "Being in the group shows that an account shared the message, not that it was part of the plan. The parents "
        "made an honest mistake, so they need the correction, not a penalty. Doing nothing would leave the planners free, and "
        "the number of followers says nothing about intent.",
        topic="coordination", level=3),
    # ------------------------------------------------------------------ base rates
    fill("A site checks 1,500 random accounts by hand and finds that 30 of them are bots. The base rate is the share of all accounts that really are bots. Here it is about ____ percent (a whole number).",
         "2",
         "Divide the bots by all the accounts that were checked.",
         "30 / 1,500 = 0.02, which is 2%. The base rate is known before any detector runs, and it decides how far "
         "a detector's flags can be trusted.",
         topic="base-rates", level=1),
    fill("Of 1,000 accounts, 10 are bots and 990 are genuine. A detector wrongly flags one genuine account in ten. It flags ____ genuine accounts (a whole number).",
         "99",
         "The error rate applies to the genuine group only.",
         "One tenth of 990 is 99. Even if the detector also finds all 10 bots, about nine out of ten flagged "
         "accounts belong to genuine people.",
         diagram="""
 1,000 accounts
   |-- 10 bots       --> up to 10 flags
   |-- 990 genuine   --> 99 flags
""",
        topic="base-rates", level=1),
    tf("A group of accounts happens to contain no bots at all. A detector run on this group flags 12 accounts. All 12 flags are wrong.",
       True,
       "Which accounts could a correct flag have pointed to?",
       "With no bots there is nothing to find, so each flag is a mistake, however good the detector is elsewhere. "
       "The rarer bots are, the closer you come to this case.",
       topic="base-rates", level=1),
    mcq("A site has 10,000 accounts, and 100 of them are bots. A detector flags 90 of the bots and 5% of the 9,900 genuine accounts. About what share of the flagged accounts are bots?",
        ["15%", "90%", "95%", "18%"], 0,
        "Count both kinds of flags, then divide.",
        "5% of 9,900 is 495, so there are 90 + 495 = 585 flags, and 90 / 585 is about 15%. 90% is the share of bots "
        "that are caught, 95% the share of genuine accounts left alone, and 18% is 90 / 495, which leaves the 90 "
        "out of the total.",
        diagram="""
 flagged:  90 bots | 495 genuine
           ###     | ################
""",
        topic="base-rates", level=2),
    tf("A detector that wrongly flags only 1% of genuine accounts can be trusted: most of the accounts it flags will be bots, however many bots there are.",
       False,
       "Try 100,000 accounts of which 100 are bots.",
       "With 100 bots among 100,000 accounts, 1% of the 99,900 genuine ones is 999 false flags, against at most 100 "
       "true ones. The same detector is fine where bots are common. The error rate alone does not decide it.",
       analogy="A metal detector on a beach: even a rare false beep outnumbers the gold rings, because rings are rarer.",
       topic="base-rates", level=2),
    mcq("A bot detector is tested on 500 bots and 500 genuine accounts. It flags 450 of the bots and 50 of the genuine accounts, so 90% of its flags are right. On the live site, where about 1 account in 100 is a bot, reviewers find that fewer than one flag in ten is right. The bots and genuine accounts look the same as in the test. What explains the gap?",
        ["In the test half of the accounts were bots, and live hardly any are",
         "In the test the detector had seen the accounts before it judged them",
         "On the live site bots have changed, so the detector cannot find them",
         "On the live site reviewers work faster and overlook most of the bots"], 0,
        "What differs between the two groups, if the accounts themselves look alike?",
        "The detector catches 90% of bots and flags 10% of genuine accounts in both places. With 500 against 500 "
        "that gives 450 true and 50 false flags. With 10 against 990 it gives 9 true and 99 false flags. Test on "
        "the live mix, or correct the figure for it.",
        topic="base-rates", level=3),
    out("""bots, genuine = 1_000, 99_000
def precision(catch, wrong):        # both in percent
    true = bots * catch / 100
    false = genuine * wrong / 100
    return round(true / (true + false), 2)
print(precision(80, 4))       # today
print(precision(100, 4))      # catch every bot
print(precision(80, 1))       # fewer false flags""",
        ["0.17\n0.2\n0.45", "0.17\n0.45\n0.2", "0.8\n1.0\n0.8", "0.17\n0.96\n0.18"], 0,
        "Estimate the number of false flags in each of the three cases.",
        "Today: 800 true and 3,960 false flags. Catching every bot adds only 200 true flags. Cutting the wrong "
        "flags from 4% to 1% removes 2,970 false ones, and precision jumps. When bots are rare, the error rate on "
        "genuine accounts is the number to work on.",
        topic="base-rates", level=3),
    out("""# after the first check: flagged accounts
bots, genuine = 90, 500
# a second, independent check on the flagged ones
bots = bots * 90 // 100          # keeps 90% of bots
genuine = genuine * 4 // 100     # keeps 4% of genuine
print(bots, genuine, round(bots / (bots + genuine), 1))""",
        ["81 20 0.8", "81 20 0.2", "81 480 0.1", "90 20 0.8"], 0,
        "Apply each percentage to its own group.",
        "81 bots and 20 genuine accounts remain, so the share of bots rises from about 15% to about 80%. The second "
        "check starts from a group in which bots are no longer rare. It costs some bots: 9 of the 90 are lost.",
        diagram="""
 all accounts --check 1--> 90 bots + 500 genuine
              --check 2--> 81 bots +  20 genuine
""",
        topic="base-rates", level=3),
    fill("A detector flags 90% of all bots and 5% of all genuine accounts. It is run on 10,000 accounts and flags 925 of them. The best estimate of the number of bots among the 10,000 is ____ (a whole number).",
         "500",
         "Call the number of bots b and write the 925 flags as a sum of two parts.",
         "0.90 b + 0.05 (10,000 - b) = 925, so 500 + 0.85 b = 925 and b = 425 / 0.85 = 500. Reporting '9.25% of the "
         "accounts are bots' would nearly double the true 5%, because 475 of the flags are false.",
         topic="base-rates", level=4),
    mcq("Check 1 flags accounts that post at all hours. Check 2 flags accounts that post very often. Measured on random accounts, both seldom flag genuine people. The team multiplies the two small error rates and expects hardly any false flags when both agree, yet finds many. Why?",
        ["Both checks go wrong on the same people, such as shift teams in newsrooms",
         "Both checks were measured on random accounts, where error rates are too high",
         "Two checks in a row always add up their errors, so more people are flagged",
         "Two checks can agree only on bots, so the false flags are counting mistakes"], 0,
        "When may you multiply two probabilities?",
        "Multiplying assumes that a mistake in one check says nothing about the other. A busy newsroom account "
        "trips both. Requiring agreement never adds flags, but it helps much less than hoped. Choose a second "
        "check that uses another kind of evidence, and measure the pair together.",
        topic="base-rates", level=4),
    # ------------------------------------------------------------------ rumours
    tf("A rumour is a claim that is passed around before it has been confirmed. A rumour can turn out to be true.",
       True,
       "Does 'nobody has confirmed it' say which way the answer will go?",
       "Unconfirmed is not the same as false. `The bridge is shut` may start with one honest witness. The careful "
       "label is 'unconfirmed' until somebody who can know has answered.",
       topic="rumours", level=1),
    mcq("You want a program to notice early that an unconfirmed claim is going around. Which reply to a post is the most useful sign?",
        ["`Is it true that the school is closed tomorrow?`",
         "`Our school has the best football team in town!`",
         "`Can somebody lend me a school bag for tomorrow?`",
         "`Good luck to all who start school this morning!`"], 0,
        "Which reply shows that its writer has heard something and is not sure of it?",
        "People who meet a doubtful claim often ask others about it. Several questions about the same claim are a "
        "sign that it is spreading unconfirmed. The other replies mention school but contain no claim in doubt.",
        topic="rumours", level=1),
    fill("Reports that repeat each other count as one source. The six reports about a closed bridge rest on ____ independent first-hand sources (a whole number).",
         "3",
         "Trace each report back until you reach somebody who saw it or asked.",
         "B stood there, C asked the engineer, and F was turned back: 3 first-hand sources. A, D and E only repeat "
         "them, so they add reach and no evidence.",
         code="""A  news page   "according to B"
B  reporter    stood at the closed bridge
C  radio       asked the road engineer
D  blog        "as C reports"
E  news page   "according to A and B"
F  bus driver  was turned back at the bridge""",
         lang="text",
         diagram="""
 E --> A --> B (saw it)
 E --------> B
 D --> C (asked the engineer)
 F (was there)
""",
         analogy="Five log lines copied from one server are still one observation.",
        topic="rumours", level=2),
    fill("At 09:00 there are 10 copies of a false post about a shut bridge, and the number of copies doubles every 30 minutes. The road office answers at 12:00. By then there are ____ copies (a whole number).",
         "640",
         "How many doublings fit between the two times?",
         "Three hours hold six doublings: 10 x 2 x 2 x 2 x 2 x 2 x 2 = 640. An answer at 10:00 would have met 40 "
         "copies. Real growth slows down at some point, but early on each half hour counts.",
         diagram="""
 09:00  09:30  10:00  10:30  11:00  11:30  12:00
   10     20     40     80    160    320    640
""",
         topic="rumours", level=2),
    out("""replies = ["Is it true?", "Oh no!", "Not true, I am on it now",
           "Thanks for telling us", "Really? Who says so?",
           "Taking the ferry then", "Sharing this", "Wow"]
signs = ("is it true", "not true", "who says")
doubt = [r for r in replies
         if any(s in r.lower() for s in signs)]
print(len(doubt), len(doubt) / len(replies))""",
        ["3 0.375", "2 0.25", "4 0.5", "3 0.6"], 0,
        "Go through the eight replies and look for the three phrases.",
        "The first, third and fifth replies contain a sign: 3 of 8 is 0.375. A share helps to compare a small talk "
        "with a large one. 0.6 divides by the replies without doubt. A high share means 'have somebody look', not "
        "'false'.",
        topic="rumours", level=2),
    out("""posts = ["The recall is fake, I asked the shop",
         "Selling a fake leather bag",
         "Is the milk recall real?",
         "Fake snow for the school play",
         "That recall notice is fake"]
word = [p for p in posts if "fake" in p.lower()]
both = [p for p in word if "recall" in p.lower()]
print(len(word), len(both))""",
        ["4 2", "3 2", "4 3", "5 3"], 0,
        "Capitals are ignored in both tests.",
        "`fake` is in four posts, but only two of them talk about the recall. Words of doubt have everyday "
        "meanings too, so look for them together with the claim. The question in the third post is missed: it "
        "needs a sign of its own.",
        topic="rumours", level=3),
    mcq("A false claim about a food recall was seen by 100,000 people. The correction was seen by 8,000 people, and 6,000 of these had seen the claim. What share of the people who saw the claim did the correction reach?",
        ["6%", "8%", "75%", "2%"], 0,
        "Which group goes below the line?",
        "6,000 of 100,000 is 6%. 8% also counts 2,000 people who never saw the claim, and 75% is the share of the "
        "correction's readers who had seen it. A widely read correction can still miss most of those who need it, "
        "so sending it to the people who saw or shared the claim helps.",
        topic="rumours", level=3),
    mcq("A model predicts from the replies whether a claim will turn out false. Tested on conversations collected 24 hours after the first post, it is right in 90% of cases. In use it judges claims 20 minutes after the first post and is right in 60%. What is the most likely cause?",
        ["It relies on denials, and most of them are written much later",
         "It has learned the old claims by heart and knows no new ones",
         "It needs more computing time than 20 minutes for each claim",
         "It is tested on false claims only, and true ones come first"], 0,
        "Compare what the model could read in the test with what it can read in use.",
        "After a day the replies often contain the answer itself: `the road office says it is open`. After 20 "
        "minutes that information does not exist. Train and test with only what was there at the moment of the "
        "decision. Not knowing new claims would also show in a test on claims kept out of training.",
        analogy="Predicting the score of a match from the newspaper of the next morning.",
        topic="rumours", level=4),
    mcq("A study compares false and true claims, using only claims that fact-checkers have examined, and finds that nearly all false claims spread widely. What is the main reason for doubt?",
        ["Checkers pick claims that already spread, so quiet false ones are absent",
         "Checkers are slower than readers, so all of the claims are out of date",
         "Checkers mark too many claims as false, so true ones are hardly included",
         "Checkers read claims one at a time, so their spread cannot be compared"], 0,
        "How does a claim get into this collection?",
        "A false claim that ten people saw is seldom worth a checker's time. The collection is selected by spread, "
        "so it cannot show how far a typical false claim gets. It can still help to compare claims that were "
        "chosen in the same way.",
        topic="rumours", level=4),
    # ------------------------------------------------------------------ checking
    mcq("Which of these statements can be checked, because some fact would show it to be true or false?",
        ["`Mill Bridge will be closed to cars on 3 June`",
         "`Mill Bridge is the ugliest bridge in the county`",
         "`Mill Bridge deserves more care from all of us`",
         "`Mill Bridge would be nicer with a few flowers`"], 0,
        "For which statement could you ring somebody who knows the answer?",
        "It names a place, an action and a date, so the road office can confirm or deny it. The others are "
        "opinions: people may argue about them, but no fact settles them.",
        topic="checking", level=1),
    tf("A real, unedited photograph can be used to support a false claim.",
       True,
       "The caption is written by whoever posts the picture.",
       "A true picture of a flood in another town, or of last year's flood, becomes misleading through a wrong "
       "caption. So ask where and when it was taken, not only whether it was edited.",
       topic="checking", level=1),
    fill("A post of 12 August says: `This is the flood in our town today.` A picture search finds the same photo on the pages below. The photo was already online ____ days before the post (a whole number).",
         "9",
         "Only the earliest copy matters here.",
         "The earliest copy is from 3 August, and 12 - 3 = 9 days. The photo cannot show something that happened "
         "on 12 August, whatever the caption says.",
         code="""found on           date
travel blog        7 August
weather forum      3 August
news page          10 August""",
         lang="text",
         diagram="""
 3 Aug      7 Aug     10 Aug   12 Aug
 first copy  blog      news     "today's flood"
""",
         topic="checking", level=1),
    mcq("Your neighbour shares an article: `Mill Bridge closed for repairs`. The page is genuine, and its small print shows a date three years ago. How should you describe the share?",
        ["Correct when it was written, but misleading as news for today",
         "False from the beginning, as the bridge can be crossed today",
         "Correct today as well, as the page that carries it is genuine",
         "Impossible to judge, as articles do not say when they apply"], 0,
        "Does the date change the article, or what readers will take from it?",
        "Nothing in the article is wrong. Shared without its date, it makes people believe the bridge is closed "
        "now. Looking for the date is one of the quickest and most useful checks.",
        analogy="A weather forecast from last winter: a good forecast, and no help in choosing today's coat.",
        topic="checking", level=2),
    out("""event = "2026-05-20"             # when it is said to happen
copies = {"forum": "2026-05-21", "blog": "2025-11-02",
          "news": "2026-05-20"}
first = min(copies, key=copies.get)
print(first, copies[first] < event)""",
        ["blog True", "blog False", "forum False", "news True"], 0,
        "Dates written year-month-day sort correctly as text.",
        "The blog's copy of November 2025 is the oldest and lies months before the event, so the picture cannot "
        "show it. Had the oldest copy been from the day itself, the picture could be right, but that would not "
        "prove it.",
        topic="checking", level=2),
    mcq("A post says that batch 41 of a certain biscuit has been recalled by its maker. What would settle the question?",
        ["The maker's own recall page with its list of batches",
         "A photo of a shop shelf on which the biscuit is missing",
         "A large number of people who say they threw theirs away",
         "A friend who works in a shop and thinks it sounds right"], 0,
        "Who decides about a recall, and where would they announce it?",
        "The maker (or the food authority) would know first-hand and publishes batch numbers. An empty shelf has "
        "many causes, and people throw biscuits away because they read the same post. Go to the page yourself and "
        "not through a link in the post.",
        topic="checking", level=2),
    tf("You search the web for a photo and find no earlier copy. This proves that the photo is new.",
       False,
       "Which pictures can a search engine find?",
       "The search covers only what was indexed and what it recognises as the same picture. An old photo from a "
       "private phone, or one that was cropped or mirrored, may not turn up. Finding an earlier copy is strong "
       "evidence; finding none is weak evidence.",
       topic="checking", level=3),
    out("""def fingerprint(pixels):
    middle = sum(pixels) / len(pixels)
    return [p > middle for p in pixels]
def differ(a, b):
    return sum(x != y for x, y in
               zip(fingerprint(a), fingerprint(b)))
photo = [10, 20, 200, 180, 30, 220]
brighter = [p + 20 for p in photo]
mirrored = photo[::-1]
print(differ(photo, brighter), differ(photo, mirrored))""",
        ["0 2", "6 2", "0 0", "0 6"], 0,
        "Each pixel becomes True or False: is it above the average of its own picture?",
        "Adding 20 to all pixels also raises the average by 20, so the fingerprint stays the same. The mean is 110, "
        "which gives F F T T F T, and mirrored T F T T F F: two places differ. Such fingerprints find re-lit "
        "copies, but a mirrored copy has to be searched for separately.",
        topic="checking", level=3),
    mcq("`Accidents at the new crossing have DOUBLED!` The numbers behind it are real. Which question does most to find out if the claim misleads?",
        ["How many accidents were there, and over what periods?",
         "How many people have shared and liked the post so far?",
         "How many crossings like this one has the town built?",
         "How long has the writer of the post lived in the town?"], 0,
        "Doubled from what to what?",
        "From 1 accident to 2 is a doubling and may be chance, and so may a wet winter compared with a dry summer. "
        "From 40 to 80 over equal periods would be serious. A correct ratio needs its counts and its time spans.",
        topic="checking", level=3),
    mcq("A tool compares new posts with a store of checked claims. In 2024 `Mill Bridge is closed` was judged false. Today the bridge really is closed, and the tool marks correct posts as false. What is the right repair?",
        ["Store the place and time of each verdict and match on them too",
         "Demand a higher similarity of words before a verdict is reused",
         "Delete the verdict on the bridge and keep all the other verdicts",
         "Reverse the verdict to true, so that today's posts are accepted"], 0,
        "How similar are the words of the two claims?",
        "The words are identical, so no similarity limit can separate them. What differs is the event. A verdict "
        "belongs to a claim about a certain time and should expire or be checked again. Deleting or reversing one "
        "entry leaves the fault in place for the next road.",
        topic="checking", level=4),
    mcq("Ten people near Mill Bridge post that it has been shut. Two reporters could not reach the road office, and its page says nothing. The posts do not say whether their writers saw it themselves. You write a note for readers now. Which note is best?",
        ["Unconfirmed: ten posts from the area say so; the road office has not replied",
         "False: the road office would have put a real closure on its page at once",
         "True: ten people who say the same thing cannot all be mistaken about it",
         "No note at all: readers should hear nothing until the office has replied"], 0,
        "Does silence from the office speak for or against the claim?",
        "Say what is known, what is missing and that you will update it. A silent page is weak evidence, since "
        "offices are often slower than witnesses. Ten posts may all repeat one source. Waiting in silence leaves "
        "drivers with the unlabelled claim.",
        diagram="""
 known       10 posts from people near the bridge
 missing     the road office's answer
 next step   ask again, then update the note
""",
        topic="checking", level=3),
    # ------------------------------------------------------------------ moderation
    mcq("An automatic filter takes down a genuine notice about a food recall, because it resembles a false one. The notice breaks no rule. What kind of mistake is this?",
        ["A wrong removal: an allowed post was taken down",
         "A missed harm: a harmful post was left standing",
         "A slow decision: the right action came too late",
         "A right removal: the post looked like a false one"], 0,
        "Was the post allowed? What happened to it?",
        "The post was allowed and is gone, so readers lose a useful warning. The opposite mistake leaves a harmful "
        "post up. Every filter makes both kinds, and a rule should be judged by both.",
        diagram="""
               left up         taken down
 allowed       right           WRONG REMOVAL
 harmful       MISSED HARM     right
""",
        topic="moderation", level=1),
    tf("In a whole month a filter did not take down one allowed post by mistake. So the filter is doing its job well.",
       False,
       "Which filter would reach this record without any effort?",
       "A filter that never takes anything down has the same perfect record and misses all harm. You need both "
       "numbers: allowed posts taken down and harmful posts left up.",
       analogy="A guard who never stops anybody never stops an innocent visitor either.",
       topic="moderation", level=1),
    fill("Users report 600 posts per hour. One reviewer can judge 40 posts per hour. To keep up, the team needs ____ reviewers at work (a whole number).",
         "15",
         "How many times does one person's work fit into the total?",
         "600 / 40 = 15. This is the bare minimum: with breaks, difficult cases and busy hours the team needs more, "
         "or fewer posts that require a person.",
         topic="moderation", level=1),
    out("""can_review = 150             # posts per hour
waiting = 0
history = []
for reported in [100, 300, 100, 50]:
    waiting = max(0, waiting + reported - can_review)
    history.append(waiting)
print(history)""",
        ["[0, 150, 100, 0]", "[0, 150, 0, 0]", "[-50, 100, 50, -50]", "[100, 300, 100, 50]"], 0,
        "Posts left over from one hour are added to the next.",
        "Hour 2 leaves 150 waiting. Hour 3 brings 100 more, so 250 - 150 = 100 remain, and hour 4 clears them. One "
        "burst delays decisions for hours after it has ended, just when an event makes them urgent. Free time in "
        "hour 1 cannot be saved up, hence the max with 0.",
        diagram="""
 waiting   hour 1  |
           hour 2  |###############
           hour 3  |##########
           hour 4  |
""",
        topic="moderation", level=2),
    out("""posts = {      # (chance it is harmful, expected views)
    "A": (0.9, 100),
    "B": (0.4, 5000),
    "C": (0.7, 1000),
}
order = sorted(posts, reverse=True,
               key=lambda p: posts[p][0] * posts[p][1])
print(order)""",
        ["['B', 'C', 'A']", "['A', 'C', 'B']", "['A', 'B', 'C']", "['C', 'B', 'A']"], 0,
        "Multiply the two numbers of each post.",
        "The products are 90, 2,000 and 700, so B goes first. A is the most certain case, but hardly anyone will "
        "see it. Sorting by certainty alone (A, C, B) spends the first minutes where they prevent the least. When "
        "posts differ in how bad they are, multiply by that as well.",
        topic="moderation", level=2),
    mcq("Two filters were tried on the same posts, 1,000 of them harmful. The site carries official flood warnings, and its owners say that losing a genuine warning is the worst mistake. Which filter fits?",
        ["Filter B, as it takes down far fewer allowed posts",
         "Filter A, as it takes down more of the harmful posts",
         "Filter A, as it takes down more posts altogether",
         "Either one, as both take down more harm than not"], 0,
        "Which column shows the mistake that the owners fear most?",
        "B wrongly takes down 20 allowed posts and A 300. The price is 200 more harmful posts left up, which people "
        "must catch another way. A site with other fears could sensibly choose A: the numbers show the trade, and "
        "the aims decide.",
        code="""           harmful taken down   allowed taken down
filter A          900                  300
filter B          700                   20""",
        lang="text",
        analogy="A strict spam filter keeps the inbox clean and now and then swallows a job offer.",
        topic="moderation", level=2),
    mcq("Of all posts taken down last month, 1% were appealed by their authors. Of these appeals 60% succeeded. What can the team conclude?",
        ["Many appealed removals were wrong; the others are still unknown",
         "Exactly 60% of all removals were wrong; the filter is a failure",
         "Only 0.6% of all removals were wrong; the filter works very well",
         "Authors who do not appeal agree, so 99% of removals were correct"], 0,
        "Are the authors who appeal a random choice of all authors?",
        "Authors who appeal are not a random sample. Those who feel wronged may appeal more readily, and others who "
        "were wronged give up or do not know that they can appeal, so 60% cannot be carried over to the rest. "
        "0.6% counts only the mistakes that were appealed and put right, so the true share is at least that. A "
        "random sample of the removals nobody appealed gives the answer.",
        topic="moderation", level=3),
    out("""WRONG_REMOVAL, MISSED_HARM = 1, 9      # cost of each mistake
def decide(p):                         # p = chance of harm
    cost_remove = (1 - p) * WRONG_REMOVAL
    cost_keep = p * MISSED_HARM
    return "remove" if cost_remove < cost_keep else "keep"
print([decide(p) for p in (0.05, 0.2, 0.6)])""",
        ["['keep', 'remove', 'remove']", "['keep', 'keep', 'remove']",
         "['remove', 'remove', 'remove']", "['remove', 'keep', 'keep']"], 0,
        "For each p compare (1 - p) x 1 with p x 9.",
        "At 0.05: 0.95 against 0.45, keep. At 0.2: 0.8 against 1.8, remove. At 0.6: 0.4 against 5.4, remove. The "
        "limit lies at 1 / (1 + 9) = 0.1 and not at 0.5, because a miss costs nine times as much. Swap the two "
        "costs and the limit moves to 0.9.",
        topic="moderation", level=3),
    fill("After filtering, 1,000,000 posts stay up. Reviewers read a random sample of 2,000 of them and find 6 harmful ones. About ____ harmful posts are still up (a whole number).",
         "3000",
         "What share of the sample is harmful?",
         "6 / 2,000 = 0.3%, and 0.3% of 1,000,000 is 3,000. No user report or appeal would show this number. With "
         "only 6 finds it is rough: a 95% range runs from about 1,100 to 6,500, so a larger sample helps.",
         topic="moderation", level=3),
    mcq("A filter takes posts down without review, and each month it is retrained on posts judged by people. Those posts all come from user reports on what stayed up. Over the months it takes down more and more harmless jokes, and no measurement shows it. Which step repairs this best?",
        ["Send a random sample of the filter's own removals to reviewers",
         "Retrain the filter every week on the newest reports from users",
         "Ask reviewers to work through the user reports twice as quickly",
         "Add the filter's own removals to the training set as harmful posts"], 0,
        "Which posts does no person ever look at?",
        "Removed posts are invisible to users, so nobody reports the mistake and no label ever contradicts the "
        "filter. A random sample of removals measures the error and gives the missing training examples. Using "
        "the removals as 'harmful' would teach the filter that it is always right.",
        diagram="""
 posts --> filter --> up      --> reports --> labels
              |
              +-----> removed --> (nobody looks)
""",
        topic="moderation", level=4),
    mcq("Two reviewers judge the same 500 posts for `misleading` and agree on only 60%. A model trained on such labels gets 62% on a test set labelled in the same way. The team wants a larger model. What should come first?",
        ["Make the rule clearer with worked examples and measure agreement again",
         "Train the larger model on the same labels, since 62% leaves much room",
         "Keep only the posts on which both agree, then report the score on those",
         "Let one reviewer label everything, so that disagreement cannot appear"], 0,
        "What is the test set able to measure if people do not agree on it?",
        "With labels this uncertain, neither training nor the test says much, and authors get decisions that depend "
        "on who was on duty. Dropping the disputed posts makes the test easy and hides the hard cases. A single "
        "reviewer hides the disagreement without removing it.",
        topic="moderation", level=4),
    # ------------------------------------------------------------------ engagement
    out("""posts = {      # likes, comments, shares
    "sunset": (50, 5, 5),
    "road works": (20, 10, 40),
    "lost dog": (10, 25, 20),
}
score = {p: sum(n) for p, n in posts.items()}
print(max(score, key=score.get), max(score.values()))""",
        ["road works 70", "sunset 60", "sunset 50", "lost dog 55"], 0,
        "Add up the three reactions of each post.",
        "The sums are 60, 70 and 55, so `road works` is shown first. This is the simplest engagement ranker: it "
        "counts reactions (likes, comments, shares) and puts the highest total on top.",
        topic="engagement", level=1),
    tf("A post has far more comments than any other post today. This shows that its readers liked it.",
       False,
       "For what reasons do people write a comment?",
       "People comment to thank, to ask, to argue and to correct mistakes. The number says that they reacted, not "
       "how they felt. You would have to read the comments, or ask the readers.",
       analogy="A full complaints box and a full tip jar are both full.",
       topic="engagement", level=1),
    fill("A post was seen 600 times and shared 30 times. Its share rate is ____ percent (a whole number).",
         "5",
         "Which number tells you how many chances there were to share it?",
         "30 / 600 = 0.05, which is 5%. A rate is fairer than a count: a post seen 60,000 times and shared 300 times "
         "has more shares but a rate of only 0.5%.",
         topic="engagement", level=1),
    mcq("A post claims, wrongly, that a holiday was cancelled. Hundreds of people comment to say that it is wrong. The feed ranks posts by their number of reactions. What is the likely effect of these comments?",
        ["The post is shown to more people, as each comment raises its score",
         "The post is shown to fewer people, as most of the comments object",
         "The post is shown to as many people as before, as only likes count",
         "The post is taken off the feed, as its claim has been proved wrong"], 0,
        "What does the ranker know about the content of a comment?",
        "The ranker counts comments and does not read them, so objections push the post up. A ranker needs another "
        "signal, such as a checked label or reports, to treat a disputed post differently. Readers can post the "
        "correct information separately.",
        topic="engagement", level=2),
    out("""posts = {"calm": (300, 10), "quarrel": (50, 90)}   # likes, comments
for weight in (1, 5):
    best = max(posts, key=lambda p: posts[p][0] + weight * posts[p][1])
    print(weight, best)""",
        ["1 calm\n5 quarrel", "1 quarrel\n5 calm", "1 calm\n5 calm", "1 quarrel\n5 quarrel"], 0,
        "Work out likes + weight x comments, four times.",
        "With weight 1 the scores are 310 and 140; with weight 5 they are 350 and 500. The posts did not change, "
        "only the value given to a comment. Choosing weights is choosing what people will see, so it is a decision "
        "about aims and not a technical detail.",
        diagram="""
 weight 1   calm 310     quarrel 140
 weight 5   calm 350     quarrel 500
""",
        topic="engagement", level=2),
    out("""a, b = 11, 10        # likes of two equally good posts
for hour in range(5):
    top_a = a > b
    # top place: 100 viewers, second place: 20
    # one viewer in ten likes either post
    a += 10 if top_a else 2
    b += 2 if top_a else 10
print(a, b)""",
        ["61 20", "61 60", "21 60", "36 35"], 0,
        "Who is on top in the first hour, and can that change later?",
        "A leads by one like, so it gets the top place and 10 new likes an hour, against 2 for B. After five hours "
        "the lead of 1 has become 41, although readers like both equally. Likes measure place as well as quality. "
        "Changing the order at random for some viewers shows the difference.",
        diagram="""
 start    A 11   B 10
 hour 1   A 21   B 12
 hour 3   A 41   B 16
 hour 5   A 61   B 20
""",
        analogy="The book on the table by the door sells best, partly because it lies by the door.",
        topic="engagement", level=3),
    mcq("In a test, a new ranker raises comments by 8%. In the same test `show me less of this` rises by 25%, and fewer people come back the week after. What is the most sensible reading?",
        ["It provokes more reactions, but people seem to like the feed less",
         "It is better for readers, as they now write more comments than before",
         "It has no effect, as the rise and the falls cancel each other out",
         "It needs a longer feed, as people reach the end and then complain"], 0,
        "Which numbers speak for what people want, and not just for what they react to?",
        "Hides and return visits are closer to satisfaction than comments are. All three together suggest posts "
        "that stir people up and tire them. Percentages of different things do not cancel. Decide before the "
        "test which measures must not get worse.",
        topic="engagement", level=3),
    mcq("To stop rewarding quarrels, a site drops its ranker and shows the newest posts first. Which new problem should it expect?",
        ["Accounts that post very often will fill much of the feed",
         "Posts with the most comments will stay on top for days",
         "Older posts with many likes will push out the new ones",
         "Every account will get an equal share of the feed space"], 0,
        "What can an account do to be the newest again?",
        "Every order rewards something. Newest-first rewards posting often and at busy hours, so careful accounts "
        "that write once a week are buried. A limit on posts per account helps. The feed has no equal shares: ten "
        "posts take ten places.",
        topic="engagement", level=3),
    out("""posts = {      # reactions, chance that it misleads
    "shock": (1000, 0.9),
    "useful": (300, 0.1),
}
minus = {p: r - 50 * h for p, (r, h) in posts.items()}
times = {p: r * (1 - h) for p, (r, h) in posts.items()}
print(max(minus, key=minus.get), max(times, key=times.get))""",
        ["shock useful", "useful shock", "shock shock", "useful useful"], 0,
        "Compute the four scores. How large can the penalty of 50 become next to 1,000 reactions?",
        "Subtracting gives 955 and 295, so `shock` stays on top; multiplying gives about 100 and 270. Reactions "
        "have no upper limit, so a fixed penalty is outgrown by exactly those posts that spread most. A factor "
        "grows with the score.",
        topic="engagement", level=3),
    mcq("A ranker with fixed weights favours quarrels. A large site tests it for four weeks on a random 1% of readers, and the share of angry posts among all new posts stays the same. After launch for everyone it climbs for months. Why could the test not show this?",
        ["Authors adapt to what most readers are shown, and 1% changes nothing for them",
         "Readers in a random group behave more calmly than the readers outside of it",
         "Four weeks on a large site give too few posts to measure the share of angry ones",
         "The ranker went on learning after launch, and so it found more and more quarrels"], 0,
        "Who writes the posts, and what do they notice during the test?",
        "The test compares readers, but the harm comes through authors. Their reactions come almost entirely from "
        "the 99% on the old ranker, so they have little reason to write differently. The weights are "
        "fixed, so the ranker itself did not change. To see it, test on groups that "
        "hold authors and their readers together, and keep watching after launch.",
        topic="engagement", level=4),
]
