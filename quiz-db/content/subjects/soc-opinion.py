from helpers import mcq, tf, out, fill, lesson

SUBJECT = "soc-opinion"

TOPICS = [
    ("counting", "Counting posts and counting people"),
    ("over-time", "Volume, share of voice and sentiment over time"),
    ("aspects", "Aspect and target"),
    ("topic-models", "Topic models in outline"),
    ("topic-names", "Number of topics and honest names"),
    ("stance", "Stance against sentiment"),
    ("informal", "Sarcasm, slang, emoji and code-mixing"),
    ("queries", "Keyword lists: precision and recall of a query"),
    ("weighting", "From posts to public opinion"),
    ("uncertainty", "Reporting with uncertainty"),
]

LESSONS = {
    "counting": lesson(
        "\"Most posts hate the new menu\" sounds like \"most people hate it\". It is not the same claim, and the "
        "difference can turn a result around. You will learn to count both.",
        ["A share of posts divides by the number of posts. A share of people divides by the number of different "
         "authors.",
         "A few accounts often write a large part of all posts, so their view fills the post count.",
         "To speak about people, first reduce each author to one label, for example the label found most often in "
         "their posts, and then count authors.",
         "A repost copies someone else's words. It may be support, a joke or a protest, so it is weak evidence of "
         "the sharer's own view.",
         "Even one vote per author covers only those who post. People who stay silent are not in the data."],
        example="""
posts = {"ana": ["bad"] * 8,   # one author, 8 posts
         "bo": ["good"], "cy": ["good"], "di": ["good"]}
labels = [x for ps in posts.values() for x in ps]
print(labels.count("bad"), "of", len(labels), "posts")
# 8 of 11 posts
people = [max(ps, key=ps.count) for ps in posts.values()]
print(people.count("bad"), "of", len(people), "people")
# 1 of 4 people
""",
        trap="Writing \"73% of users are unhappy\" when 73% of the posts are. In the example it is one user in four."),
    "over-time": lesson(
        "Dashboards show lines going up and down: how much is written, how it compares with rivals, how friendly it "
        "is. Each line answers a different question, and each can mislead alone.",
        ["Volume is the number of posts in a period. It has no direction: praise and outrage both raise it.",
         "Share of voice is the posts about one subject divided by the posts about all subjects you compare. Add a "
         "rival to the set and the share changes.",
         "Net sentiment here means (positive - negative) / all posts, from -1 to 1. Other definitions exist, so say "
         "which one you use.",
         "A share has a top and a bottom part. The negative share can rise because complaints grew or because the "
         "other posts became fewer.",
         "To combine days, add the counts first and then divide. A plain mean of daily shares lets a quiet day weigh "
         "as much as a busy one."],
        example="""
kits = {"home kit": 90, "away kit": 30}    # posts this week
total = sum(kits.values())
print(kits["away kit"] / total)            # 0.25
pos, neg, neutral = 12, 6, 12              # away kit
print((pos - neg) / (pos + neg + neutral)) # 0.2
""",
        trap="Changing the sentiment model, the search words or the set of rivals halfway. The line jumps, and it "
             "looks as if opinion had changed."),
    "aspects": lesson(
        "\"Is it liked?\" is rarely the useful question. A team needs to know what exactly is liked and what is not. "
        "That means finding what each opinion is about.",
        ["The target is the thing an opinion is about, such as a film. An aspect is a part or property of it, such as "
         "the songs or the length.",
         "One post can hold several opinions, each with its own aspect. A single label for the whole post hides them.",
         "An aspect can be implied: \"I needed a cushion after an hour\" is about the seats, though no seat is named.",
         "In a comparison, praise for one product is often criticism of the other. The label belongs to the target, "
         "not to the whole post.",
         "Look at two numbers per aspect: how many mention it, and what share of those are negative."],
        example="""
post: "Lovely songs, but the film is an hour too long."

target   aspect   opinion
film     songs    positive
film     length   negative

whole-post label: "mixed" -> tells the maker nothing to fix
""",
        lang="text",
        trap="Giving the sentiment of the post to every product it names. In \"much quieter than the old bus\", the "
             "old bus did not receive any praise."),
    "topic-models": lesson(
        "You have 50,000 posts and no time to read them. A topic model finds groups of words that tend to appear in "
        "the same posts, which gives a first map of what people talk about.",
        ["A topic is a weight for every word in the vocabulary. We usually look only at the few words with the largest "
         "weights.",
         "A document is a mixture of topics, for example 0.7 of one and 0.3 of another. The shares add up to 1.",
         "The model learns from which words occur together. It needs no labelled examples, and it gives the topics no "
         "names.",
         "The chance of a word in a document is a weighted sum: topic share times the word's weight in that topic, "
         "added over the topics.",
         "LDA, the best-known topic model, works on word counts, so it does not see word order."],
        example="""
mix = {"seats": 0.5, "fares": 0.5}      # one post
p_word = {"ticket": {"seats": 0.0, "fares": 0.3},
          "crowd":  {"seats": 0.2, "fares": 0.0}}
for word, p in p_word.items():
    print(word, sum(mix[t] * p[t] for t in mix))
# ticket 0.15
# crowd 0.1
""",
        trap="Reading a topic as an opinion. A topic says which words are used together, not whether the writers are "
             "pleased."),
    "topic-names": lesson(
        "A topic model returns numbered word lists. People decide how many lists to ask for and what to call them. "
        "Both choices shape the story, so they must be made in the open.",
        ["In LDA you set the number of topics. Too few and different themes share one list; too many and one theme is "
         "split into near copies.",
         "A topic is clear when its top words often occur in the same posts and people can see what joins them.",
         "Before naming a topic, read some posts in which it is strong. The top words alone can mislead.",
         "A name should claim no more than the words and posts show. If the words do not belong together, call the "
         "topic mixed.",
         "Topic numbers mean nothing. After another run, match topics by their words, not by their number."],
        example="""
top words                         honest name     too far
queue, gate, card, scan, wait     ticket gates    lazy staff
song, dance, actor, plot, seat    mixed           (none)

word-intrusion check: show five top words and one stranger
  queue  gate  mango  card  scan  wait
people spot "mango" quickly -> the topic is clear
""",
        lang="text",
        trap="Trying many numbers of topics and showing only the one that supports your idea. Say what you tried and "
             "whether the finding survives at nearby numbers."),
    "stance": lesson(
        "A council wants to know who supports a plan. Counting angry posts will not tell it, because people can be "
        "angry in favour of a plan. You need stance, not only sentiment.",
        ["Sentiment is the tone of a text: positive, negative or neutral. Stance is the side it takes on a stated "
         "proposal: for, against or no clear side.",
         "Stance has no meaning without the proposal. Write the proposal down first, as one sentence.",
         "The same post can be for one proposal and against another.",
         "Negative tone can support a change (\"this mess must end\"), and warm tone can oppose it (\"I love it as it "
         "is\").",
         "Report the posts with no clear side too, or say that a share covers only those who took a side."],
        example="""
proposal: "Allow bicycles on the metro."

post                                      tone      stance
"Shameful that I must leave my bike!"     negative  for
"I adore the calm trains. No bikes."      positive  against
"The vote is on Tuesday."                 neutral   none
""",
        lang="text",
        trap="Reporting the share of negative posts as the share of opponents. Both numbers can be right and still be "
             "far apart."),
    "informal": lesson(
        "People do not post in textbook sentences. They joke, stretch words, mix languages and answer with a single "
        "emoji. Tools made for tidy English quietly drop or misread this.",
        ["An emoji can carry the whole opinion. Deleting emoji as noise can turn a clear post into a neutral one.",
         "Emoji and slang change meaning with the group and the moment: \"wicked\" can be praise, and a laughing "
         "face can be friendly or scornful.",
         "Sarcasm says the opposite of what is meant. It often needs context: the event, the thread or the writer.",
         "Code-mixing means using two languages in one post. A word list for one language sees only half of it.",
         "Words from other scripts are typed in many spellings. Map the variants to one form before counting."],
        example="""
same = {"acha": "accha", "achha": "accha"}  # accha = good
words = "acha phone achha camera accha price".split()
print(words.count("accha"))                       # 1
print([same.get(w, w) for w in words].count("accha"))  # 3
""",
        trap="Keeping only the posts that a language detector calls English. The report then describes those who post "
             "in English, not the customers."),
    "queries": lesson(
        "Before any analysis, a list of search words decides which posts you see. If the list drags in the wrong posts "
        "or misses the right ones, no later step can repair it.",
        ["Precision of a query is the share of the posts it returns that are really on your subject.",
         "Recall of a query is the share of all posts on your subject that it returns.",
         "Reading a sample of the results tells you the precision. It cannot show what was missed.",
         "Adding a word with OR can only keep or raise recall, but it often lowers precision. An exclusion word does "
         "the reverse.",
         "Words such as \"broken\" in the query select complaints. The share of complaints is then high by design."],
        example="""
on_topic = {1, 2, 3, 4, 5}     # posts about the film "Rain"
returned = {1, 2, 3, 8, 9, 10}  # posts with "rain"
right = on_topic & returned
print(len(right) / len(returned))   # 0.5
print(len(right) / len(on_topic))   # 0.6
""",
        trap="Checking 50 results, finding them all on the subject, and calling the query complete. People who used "
             "other words never appear in the check."),
    "weighting": lesson(
        "People who post are not a small copy of the public. If you know how they differ, for example in age, you can "
        "correct part of the difference with weights. Only part of it.",
        ["The weight of a group is its share in the population divided by its share in the sample. Above 1 means the "
         "group was too rare in the sample.",
         "A weighted result is the sum over groups of population share times the group's own result.",
         "Weighting changes how much each person counts, never what the person said.",
         "It cannot help a group with nobody in the sample, or one whose posters think differently from its silent "
         "members.",
         "Large weights let a few people decide the result, so it swings more from sample to sample."],
        example="""
city   = {"under 30": 0.5, "30 and over": 0.5}
sample = {"under 30": 0.9, "30 and over": 0.1}
likes  = {"under 30": 0.8, "30 and over": 0.4}
raw = sum(sample[g] * likes[g] for g in city)
weighted = sum(city[g] * likes[g] for g in city)
print(round(raw, 2), round(weighted, 2))  # 0.76 0.6
""",
        trap="Believing that weighted posts equal a survey. Within each age group, those with strong feelings still "
             "post more, and age weights do not touch that."),
    "uncertainty": lesson(
        "A single percentage hides how it was made. A good report adds how far it could be off by chance, and corrects "
        "or at least names the mistakes of the classifier.",
        ["A margin gives a range around an estimate: 40% with a margin of 3 points means 37% to 43%.",
         "For a random sample of n posts the 95% margin of a share p is about 1.96 * sqrt(p * (1 - p) / n). Four times "
         "the posts halves it.",
         "With small counts, shares jump around. Three out of three is not a sound 100%.",
         "The margin covers chance only. Wrong labels and missing people stay, however many posts you collect.",
         "A classifier flags TPR of the true cases and FPR of the others. So true share = (flagged - FPR) / "
         "(TPR - FPR)."],
        example="""
import math
p, n = 0.2, 1600
print(round(1.96 * math.sqrt(p * (1 - p) / n), 3))  # 0.02
tpr, fpr = 0.7, 0.2    # from posts labelled by hand
flagged = 0.4          # share the classifier flags
print(round((flagged - fpr) / (tpr - fpr), 2))      # 0.4
flagged = 0.3
print(round((flagged - fpr) / (tpr - fpr), 2))      # 0.2
""",
        trap="Reporting the flagged share as the true share. False alarms push it up and missed cases push it down, and "
             "the two rarely cancel."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- counting
    mcq("100 posts complain about the new menu of a food app. One person wrote 70 of them. What can you say about the "
        "number of different people who complained?",
        ["At most 31 people complained in these posts",
         "Exactly 100 people complained in these posts",
         "Exactly 30 people complained in these posts",
         "At least 70 people complained in these posts"], 0,
        "Who could have written the posts that are left?",
        "One person wrote 70 posts. The other 30 posts have at most 30 authors, so there are at most 31 people. There "
        "are fewer if one of those authors also wrote several.",
        diagram="""
70 posts  <- 1 person
30 posts  <- 1 to 30 people
---------------------------
100 posts <- 2 to 31 people
""",
        topic="counting", level=1),
    out("""
posts = [("asha", "slow"), ("rohan", "fast"), ("asha", "late"),
         ("meena", "fast"), ("asha", "slow")]
authors = {name for name, word in posts}
print(len(posts), len(authors))
""",
        ["5 3", "5 5", "3 5", "5 2"], 0,
        "A set keeps each value once.",
        "There are 5 posts, but Asha wrote three of them. The set of names holds asha, rohan and meena, so 3 people.",
        topic="counting", level=1),
    tf("If 70% of the posts about a metro line are negative, then 70% of the people who wrote about it are negative.",
       False,
       "Does everybody write the same number of posts?",
       "The two shares are equal only by luck or when everyone writes equally often. A few people with many negative "
       "posts can fill the post count.",
       analogy="A web server log with 60% errors does not mean that 60% of the users saw an error: one broken script "
               "may be retrying all day.",
       topic="counting", level=1),
    out("""
posts = {"asha": ["good", "good", "bad"],
         "ben": ["bad", "good", "good"],
         "chitra": ["bad", "bad", "good", "bad", "bad"]}
good_posts = sum(ps.count("good") for ps in posts.values())
all_posts = sum(len(ps) for ps in posts.values())
# in favour: more than half of the person's posts are good
fans = [name for name, ps in posts.items()
        if ps.count("good") > len(ps) / 2]
print(good_posts, "of", all_posts, "|", len(fans), "of", len(posts))
""",
        ["5 of 11 | 2 of 3", "5 of 11 | 3 of 3", "5 of 11 | 1 of 3", "6 of 11 | 2 of 3"], 0,
        "For the second part, decide for each person whether good or bad posts are in the majority.",
        "Good posts: 2 + 2 + 1 = 5 of 11, less than half. By majority Asha and Ben are in favour and Chitra is not: 2 of "
        "3 people. Counting anyone with one good post gives 3, and taking only each person's last post gives 1. So a "
        "report must state its rule for people who post mixed opinions.",
        question="Three people post about a phone, and each of them posts both good and bad opinions. What does this print?",
        topic="counting", level=2),
    mcq("A joke about the ending of a film is reposted 5,000 times. A tool counts every repost as one more opinion "
        "about the film. What is the main problem?",
        ["Reposting a text does not show what the sharer thinks of the film",
         "Reposts are always negative, so the film looks worse than it is",
         "Reposts hold no words, so a sentiment model has nothing to score",
         "Each repost should count for more, because sharing takes effort"], 0,
        "Think of the reasons why you might pass on a joke.",
        "People repost to amuse, to warn or to mock. The text is one person's, copied 5,000 times. Count reposts as "
        "reach, and keep them apart from the count of stated opinions.",
        analogy="Forwarding an email to a colleague does not mean that you agree with it.",
        topic="counting", level=2),
    out("""
scores = {"a": [-1, -1, -1, -1], "b": [1], "c": [1, 1]}
every = [s for ss in scores.values() for s in ss]
by_post = sum(every) / len(every)
means = [sum(ss) / len(ss) for ss in scores.values()]
by_person = sum(means) / len(means)
print(round(by_post, 2), round(by_person, 2))
""",
        ["-0.14 0.33", "0.33 -0.14", "-0.14 -0.14", "-0.14 1.0"], 0,
        "First pool all seven scores. Then give each of the three people one mean.",
        "Pooled: (-4 + 1 + 2) / 7 = -0.14. Per person: the means are -1, 1 and 1, and their mean is 0.33. The sign "
        "flips because person a wrote four of the seven posts.",
        diagram="""
by post     a a a a b c c   -> -1/7
by person   a       b c     ->  1/3
""",
        question="Each list holds one person's post scores (-1 negative, 1 positive). What does this print?",
        topic="counting", level=3),
    mcq("In a month, the share of negative posts about a metro line rises from 30% to 50%. The number of people who "
        "post does not change, and the share of these people who are negative stays at 30%. Which explanation fits?",
        ["The negative people now write more posts each, compared with the rest",
         "More people have become negative, and each of them writes one post",
         "The positive people now write more posts each, compared with the rest",
         "New negative people have joined, and no one else has stopped posting"], 0,
        "Which quantity links a count of people to a count of posts?",
        "The number of negative people is the same, so their larger share of the posts must come from posts per person. "
        "The mood of the group did not move. A small part of it became louder.",
        topic="counting", level=3),
    fill("A food app has 10,000 customers, and 5% of them post about it. Counting each person once, 80% of those who "
         "post are unhappy. A survey of all customers finds that only 20% are unhappy. An unhappy customer is therefore "
         "____ times as likely to post as a customer who is not unhappy (a whole number).",
         "16",
         "Work out how many people are in each of the four groups: unhappy or not, posting or not.",
         "500 people post: 400 unhappy, 100 not. Of all customers 2,000 are unhappy and 8,000 are not. So 400 / 2,000 = "
         "20% of the unhappy post, but only 100 / 8,000 = 1.25% of the others. 20 / 1.25 = 16. Counting people instead "
         "of posts did not remove this effect.",
         diagram="""
              all     post    chance to post
unhappy     2,000      400       20%
others      8,000      100        1.25%
total      10,000      500        5%
""",
         topic="counting", level=4),
    # ---------------------------------------------------------------- over-time
    fill("Share of voice is the number of posts about one subject divided by the posts about all the subjects compared. "
         "In one week 40 posts are about the new metro line, 100 about the airport line and 60 about the old line. The "
         "new line's share of voice is ____ percent (a whole number).",
         "20",
         "Add up all three lines first.",
         "40 / (40 + 100 + 60) = 40 / 200 = 20%.",
         topic="over-time", level=1),
    mcq("Posts about a new phone rise from 200 to 900 a day. What does this rise tell you on its own?",
        ["More is being written about the phone, good or bad",
         "More people like the phone now than they did before",
         "More people dislike the phone now than before",
         "The phone is now talked about more than its rivals"], 0,
        "The count says nothing about what the posts contain.",
        "Volume has no direction. A great launch and a dangerous fault can both cause it. To compare with rivals you "
        "would need their counts as well.",
        analogy="A jump in requests to your server may be a successful launch or an attack. The number alone does not "
                "say.",
        topic="over-time", level=1),
    out("""
pos, neg, neutral = 50, 20, 30       # posts about a film
net = (pos - neg) / (pos + neg + neutral)
print(net)
""",
        ["0.3", "0.5", "0.43", "0.6"], 0,
        "The bottom part of the fraction counts all posts.",
        "(50 - 20) / 100 = 0.3. Leaving the neutral posts out would give 30 / 70 = 0.43. That is another definition in "
        "use, so a report must say which one it follows.",
        topic="over-time", level=1),
    out("""
ours = {"week 1": 100, "week 2": 150}    # posts, our phone
everyone = {"week 1": 400, "week 2": 750}  # all phones
for week in ours:
    print(week, ours[week] / everyone[week])
""",
        ["week 1 0.25\nweek 2 0.2", "week 1 0.25\nweek 2 0.3", "week 1 4.0\nweek 2 5.0", "week 1 0.2\nweek 2 0.25"], 0,
        "Divide our count by everyone's count, week by week.",
        "100 / 400 = 0.25 and 150 / 750 = 0.2. Our phone has 50% more posts in week 2, but the whole market grew "
        "faster, so its share of voice fell.",
        diagram="""
          ours  all   share
week 1    100   400   0.25
week 2    150   750   0.20
           up    up   down
""",
        topic="over-time", level=2),
    tf("Net sentiment is (positive - negative) / all posts. If it is 0 for a film, most posts about the film must be "
       "neutral.", False,
       "Which different mixes of posts give the same result?",
       "50 positive and 50 negative posts also give 0, although every post takes a side. Show the three shares next to "
       "the net number, so that indifference and a split audience look different.",
       topic="over-time", level=2),
    mcq("Last week there were 1,000 posts about a cricket team's kit, and 200 of them were negative. This week there "
        "are 500 posts, and again 200 are negative. The negative share went from 20% to 40%. What happened?",
        ["Complaints held steady while the other posts became fewer",
         "Complaints doubled while the other posts held steady",
         "Complaints doubled and the other posts became fewer",
         "Complaints fell by half along with all the other posts"], 0,
        "Compare the counts, not the shares.",
        "Negative posts: 200 both times. Other posts: 800, then 300. The share rose because its bottom part shrank. "
        "Always look at the counts behind a share before you write \"complaints doubled\".",
        topic="over-time", level=2),
    fill("An analyst compares four phones that have 1,000 posts together. Phone X has 300 of them, a share of voice of "
         "30%. She now adds a fifth phone with 250 posts to the comparison. Phone X still has 300 posts. Its share of "
         "voice becomes ____ percent (a whole number).",
         "24",
         "Only the total has changed.",
         "300 / 1,250 = 24%. Nothing happened to phone X: only the set it is compared with changed. Keep the set fixed "
         "when you draw share of voice over time.",
         topic="over-time", level=2),
    out("""
days = [(10, 9), (90, 18)]       # (posts, positive posts)
daily = [pos / n for n, pos in days]
mean_of_days = sum(daily) / len(daily)
pooled = sum(pos for n, pos in days) / sum(n for n, pos in days)
print(round(mean_of_days, 2), round(pooled, 2))
""",
        ["0.55 0.27", "0.27 0.55", "0.55 0.55", "0.27 0.27"], 0,
        "One result gives both days the same weight, the other gives every post the same weight.",
        "The daily shares are 0.9 and 0.2, with a mean of 0.55. Pooled it is 27 / 100 = 0.27. The plain mean lets the "
        "10 posts of the quiet day count as much as the 90 of the busy one.",
        analogy="Averaging the error rates of two servers without looking at their traffic makes the same mistake.",
        question="Two days of posts about a metro line. What does this print?",
        topic="over-time", level=3),
    out("""
# platform: (posts, positive posts)
may  = {"A": (800, 640), "B": (200, 60)}
june = {"A": (200, 170), "B": (800, 280)}
for month in (may, june):
    per = [pos / n for n, pos in month.values()]
    total = sum(p for n, p in month.values()) / 1000
    print(per, total)
""",
        ["[0.8, 0.3] 0.7\n[0.85, 0.35] 0.45", "[0.8, 0.3] 0.7\n[0.85, 0.35] 0.75",
         "[0.8, 0.3] 0.55\n[0.85, 0.35] 0.6", "[0.8, 0.3] 0.45\n[0.85, 0.35] 0.7"], 0,
        "Add the positive posts of both platforms in each month.",
        "May: 700 / 1000. June: 450 / 1000. The positive share rose on both platforms, yet the total fell, because "
        "most posts moved from friendly platform A to grumpy platform B. Show the platforms separately, or hold the "
        "mix fixed.",
        diagram="""
            A            B           total
May    0.80 of 800  0.30 of 200      0.70
June   0.85 of 200  0.35 of 800      0.45
         up           up             down
""",
        topic="over-time", level=3),
    mcq("On 1 June the negative share of posts about a food app jumps overnight from 18% to 27% and stays there. The "
        "volume and the mix of platforms do not change. On the same day the team switched to a new sentiment model. How "
        "do you find out whether opinion really changed?",
        ["Score posts from before and after 1 June with both models",
         "Smooth the line with the mean of the last seven days",
         "Wait for a month and see whether the share falls back",
         "Check how confident the new model is on posts from June"], 0,
        "You need to change one thing at a time.",
        "If the new model also gives about 27% on the May posts, the jump comes from the model. If each model shows a "
        "rise from May to June, opinion moved. Smoothing only hides the step, and a confident model can still be "
        "stricter than the old one.",
        diagram="""
            May posts   June posts
old model      18%          ?
new model       ?          27%
compare along a row, never along the diagonal
""",
        analogy="After swapping a load-testing tool, you rerun the old build with the new tool before you blame the "
                "code.",
        topic="over-time", level=4),
    # ---------------------------------------------------------------- aspects
    mcq("An aspect is a part or property of the thing people talk about. A post says: \"The seats in the new metro are "
        "comfortable, but the announcements are far too loud.\" Which aspect gets a negative opinion?",
        ["The announcements", "The metro seats", "The whole new metro", "The train drivers"], 0,
        "Find the word that the complaint describes.",
        "\"Far too loud\" describes the announcements. The seats are praised, and no opinion is given on the metro as a "
        "whole.",
        topic="aspects", level=1),
    out("""
from collections import Counter
opinions = [("price", "neg"), ("delivery", "pos"), ("price", "neg"),
            ("taste", "pos"), ("delivery", "neg"), ("price", "pos")]
bad = Counter(aspect for aspect, label in opinions if label == "neg")
print(bad["price"], bad["delivery"], bad["taste"])
""",
        ["2 1 0", "3 2 1", "1 1 1", "2 2 0"], 0,
        "Only the pairs with the label neg are counted.",
        "Price has two negative opinions, delivery one and taste none. A Counter returns 0 for a key it has not seen.",
        question="Opinions about a food app, as (aspect, label) pairs. What does this print?",
        topic="aspects", level=1),
    fill("300 posts discuss a cricket team's new kit. 120 of them mention the colour, and 84 of those dislike it. Among "
         "the posts that mention the colour, ____ percent dislike it (a whole number).",
         "70",
         "Which group of posts belongs in the bottom part of the fraction?",
         "84 / 120 = 70%. Dividing by all 300 posts gives 28%, which mixes people who like the colour with people who "
         "never spoke of it.",
         topic="aspects", level=1),
    tf("The post \"My dosa arrived after two hours\" says something about how fast a food app delivers, although it does "
       "not contain the word \"delivery\".", True,
       "What would the app's manager learn from it?",
       "The aspect is implied. A search for the word \"delivery\" would miss this post, so aspect lists need phrases such "
       "as \"arrived after\", or a model trained on examples.",
       topic="aspects", level=2),
    mcq("A post reads: \"Unlike my old phone, this new one lasts all day.\" A tool finds that the post is positive and "
        "gives this label to both phones. What goes wrong?",
        ["The old phone is credited with praise meant for the new one",
         "The new phone is charged with the weak battery of the old one",
         "Both phones end up neutral, as the two opinions cancel out",
         "The post is thrown out, because comparisons hold no opinion"], 0,
        "Ask separately, for each phone, what the writer thinks of it.",
        "The label is right for the new phone and wrong for the old phone, which is criticised. In a comparison the "
        "opinion belongs to a target, not to the whole text.",
        diagram="""
target       aspect    opinion
new phone    battery   positive
old phone    battery   negative   <- tool says positive
""",
        topic="aspects", level=2),
    out("""
likes = {"songs": (90, 10), "story": (20, 60), "length": (8, 12)}
pos = sum(p for p, n in likes.values())
total = sum(p + n for p, n in likes.values())
share = {a: p / (p + n) for a, (p, n) in likes.items()}
print(round(pos / total, 2), min(share, key=share.get))
""",
        ["0.59 story", "0.59 length", "0.52 story", "0.52 length"], 0,
        "Add up all positive posts and all posts. Then compare the three shares.",
        "118 / 200 = 0.59. The shares are 0.9 for the songs, 0.25 for the story and 0.4 for the length, so the story is "
        "worst. The middling total hides a loved and a disliked part. 0.52 would be the plain mean of the three shares.",
        question="Posts about a film, as (positive, negative) per aspect. What does this print?",
        topic="aspects", level=2),
    out("""
words = "the sound in this hall is awful".split()
aspects = {"sound", "hall"}
at = words.index("awful")
near = min((w for w in words if w in aspects),
           key=lambda w: abs(words.index(w) - at))
print(near, abs(words.index(near) - at))
""",
        ["hall 2", "sound 5", "sound 1", "hall 4"], 0,
        "Count the steps from each aspect word to the opinion word.",
        "\"hall\" is 2 words from \"awful\" and \"sound\" is 5 words away, so the rule blames the hall. The writer "
        "criticises the sound. Distance in words is a weak guide: grammar decides what \"awful\" describes.",
        diagram="""
the  sound  in  this  hall  is  awful
      |________________________|      meant
                       |_______|      nearest word
""",
        question="A simple rule links an opinion word to the nearest aspect word. What does this print?",
        topic="aspects", level=3),
    mcq("In posts about a metro, 95% of those that mention the lifts are negative. The maintenance log shows that the "
        "lifts work 99% of the time. How do the two numbers fit together?",
        ["Hardly anyone posts about a lift that works",
         "The log must be wrong, since riders see the lifts",
         "The sentiment model must be wrong on most posts",
         "Riders judge the lifts by how the trains are run"], 0,
        "When would you write a post about a lift?",
        "People mention some aspects only when they fail. The 95% describes the mentions, not the lifts. For such "
        "aspects the number of complaints per day, or per thousand riders, is a better signal than the share.",
        analogy="Nobody opens a ticket to say that the login works.",
        topic="aspects", level=3),
    mcq("A food app's report says that 70% of the opinions on \"delivery\" are negative. Reading them shows that half "
        "of the negative ones blame the restaurant for cooking late, and the other half blame the app's riders. The app "
        "wants to judge its riders. What should the report do?",
        ["Record who is blamed, and score the riders on posts about them",
         "Keep the 70%, because all the posts do speak about delivery",
         "Report 35% for the riders, because half of the 70% is not theirs",
         "Drop the aspect, because delivery posts are impossible to judge"], 0,
        "One aspect can hide more than one target.",
        "The same aspect covers two parties. 35% is not the riders' share: when the posts about restaurants leave the "
        "top of the fraction, they must leave the bottom as well. Of 100 opinions, 35 blame the riders. If all 30 that "
        "are not negative are about riders too, the share is 35 / 65, about 54%. The fewer of them are, the higher it "
        "gets, so those 30 must be read as well.",
        diagram="""
100 delivery opinions
  35 negative, about the restaurant   <- remove
  35 negative, about the riders
  30 not negative, about either       <- sort these too
all 30 about riders:   35 / 65 = 54%   (lowest)
none about riders:     35 / 35 = 100%  (highest)
""",
        topic="aspects", level=4),
    # ---------------------------------------------------------------- topic-models
    mcq("A topic model has read 5,000 posts about restaurants. What is a \"topic\" in its output?",
        ["A list of words with weights, where words often used together rank high",
         "A short title that the model writes to sum up a group of similar posts",
         "One typical post that the model picks to stand for many similar posts",
         "A folder of posts, where each post is placed in exactly one folder"], 0,
        "The model only knows which words appear in which posts.",
        "A topic gives every word a weight, for example spicy 0.04, curry 0.03. A person reads the top words and adds a "
        "name. A post is not put in one folder: it can mix several topics.",
        diagram="""
topic 1: spicy .04  curry .03  rice .03 ...
topic 2: waiter .05  rude .02  table .02 ...
""",
        topic="topic-models", level=1),
    tf("Before a topic model can be fitted, people must mark a set of posts with the right topics.", False,
       "What does the model learn from?",
       "It learns from which words occur together in the same posts, with no labels. That makes it useful for a first "
       "look at posts nobody has read. The topics it finds may not be the ones you had in mind.",
       topic="topic-models", level=1),
    out("""
topic = {"train": 0.20, "late": 0.12, "app": 0.01,
         "platform": 0.09, "mango": 0.002}
top = sorted(topic, key=topic.get, reverse=True)[:3]
print(top)
""",
        ["['train', 'late', 'platform']", "['app', 'late', 'mango']",
         "['mango', 'app', 'platform']", "['train', 'late', 'app']"], 0,
        "The words are sorted by their weight, and the largest comes first.",
        "The three largest weights are 0.20, 0.12 and 0.09. These top words are what an analyst reads. The small "
        "weights belong to the topic too, but say little about it.",
        question="One topic as a dict of word weights. What does this print?",
        topic="topic-models", level=1),
    out("""
mix = {"food": 0.75, "delivery": 0.25}        # one post
p_late = {"food": 0.02, "delivery": 0.10}     # P("late" | topic)
p = sum(mix[t] * p_late[t] for t in mix)
print(round(p, 3))
""",
        ["0.04", "0.12", "0.06", "0.1"], 0,
        "Weigh each topic's chance by how much of the post it fills.",
        "0.75 * 0.02 + 0.25 * 0.10 = 0.015 + 0.025 = 0.04. The plain average, 0.06, forgets that the post is mostly "
        "about food.",
        analogy="It is like a weighted average latency: each service counts by its share of the calls.",
        question="How likely is the word \"late\" in this post, according to a topic model? What does this print?",
        topic="topic-models", level=2),
    mcq("In a topic model of phone posts, the word \"charge\" has a high weight in one topic with \"battery, cable\" and "
        "in another with \"bill, refund\". What is the right reading?",
        ["The word is used in two senses, and its neighbours show which one",
         "The model has failed, since a word may belong to one topic only",
         "The two topics are the same, since they share an important word",
         "The word should be deleted, since the model must not repeat words"], 0,
        "Every topic has a weight for every word.",
        "A topic is a set of weights over the whole vocabulary, so a word can be strong in several topics. That is an "
        "advantage: the words around \"charge\" separate power from payment.",
        topic="topic-models", level=2),
    tf("For a topic model that works on word counts, the posts \"the film beat the book\" and \"the book beat the film\" "
       "are the same input.", True,
       "Count the words in both posts.",
       "Both contain the same words equally often. The model sees counts and not order, so it can find what is talked "
       "about but not who beat whom.",
       topic="topic-models", level=2),
    out("""
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer
docs = (["seat crowd rush seat crowd"] * 20
        + ["refund bill price refund bill"] * 20)
X = CountVectorizer().fit_transform(docs)
lda = LatentDirichletAllocation(n_components=2, random_state=0)
main = lda.fit_transform(X).argmax(axis=1)   # strongest topic
print(bool(main[0] == main[1]), bool(main[0] == main[-1]))
""",
        ["True False", "True True", "False False", "False True"], 0,
        "Which posts share words with the first post, and which share none?",
        "The first two posts use the same words, and the last shares no word with them. With two topics, the model gives "
        "each word group its own. Which of them gets number 0 is arbitrary, so the code compares posts and does not "
        "print a number.",
        question="LDA is a well-known topic model. Two topics are fitted to 40 posts. What does this print?",
        topic="topic-models", level=3),
    mcq("A topic model gives clear topics on long restaurant reviews. On posts of about six words from the same "
        "customers, its topics are muddled. What is the most likely reason?",
        ["Few words occur together in one post, so there is little to learn from",
         "One short post covers many more topics than a long review usually does",
         "The model relies on word order, and short posts have too little of it",
         "Short posts are made of rare words, which a topic model cannot count"], 0,
        "What is the evidence that two words belong to one topic?",
        "Topics are learned from words that share a document. A review of 200 words has thousands of word pairs, a post "
        "of six words has 15. Joining posts of one author or one thread into longer documents is a common remedy.",
        diagram="""
words in a post   word pairs
        6              15
       50           1,225
      200          19,900
""",
        topic="topic-models", level=3),
    out("""
mix = {"food": 0.9, "billing": 0.1}         # topics of one post
p_word = {"food": 0.01, "billing": 0.18}    # P("charge" | topic)
joint = {t: mix[t] * p_word[t] for t in mix}
print(round(joint["billing"] / sum(joint.values()), 2))
""",
        ["0.67", "0.95", "0.1", "0.02"], 0,
        "Combine two pieces of evidence: what the post is about, and which topic likes the word.",
        "food: 0.9 * 0.01 = 0.009. billing: 0.1 * 0.18 = 0.018. So 0.018 / 0.027 = 0.67. The word points strongly to "
        "billing (0.95 on its own), and the mostly-food post pulls the answer back. Methods that fit topic models "
        "repeat steps of this kind.",
        question="The word \"charge\" occurs in a post that is mostly about food. How likely is it that it came from the "
                 "billing topic? What does this print?",
        topic="topic-models", level=4),
    mcq("A topic with the top words \"seat, crowd, stand, rush, door\" grows from 5% to 15% of all words in posts about a "
        "metro. A manager says: \"Complaints about crowding have tripled.\" What is the soundest reply?",
        ["Its share of the talk tripled; we must read posts to see if they complain",
         "Its share of the talk tripled, so complaints about it have tripled as well",
         "The topic now holds 15% of the words, so 15% of riders say it is crowded",
         "The words in it are negative, so it can only have grown through complaints"], 0,
        "What does a topic model measure, and what does it not measure?",
        "The model tracks which words are used together. The posts might praise wider doors or thank staff for managing "
        "the rush. The number of posts can also have changed. Label the stance or sentiment inside the topic before you "
        "speak of complaints.",
        topic="topic-models", level=4),
    # ---------------------------------------------------------------- topic-names
    tf("LDA is a well-known topic model. If you ask it for 12 topics, you get 12 topics, even when the posts hold only "
       "about 5 themes.", True,
       "Who decides on the number, the analyst or the model?",
       "Standard LDA returns as many topics as you ask for, whether or not the posts hold that many themes. So the "
       "number is a decision, and a report should say how it was made.",
       analogy="It is like asking for a set number of folders: you get that many, however the papers would fall "
               "naturally.",
       topic="topic-names", level=1),
    mcq("A topic from posts about a food app has the top words \"late, rider, cold, waiting, hour\". Which name claims no "
        "more than these words show?",
        ["Waiting for late orders", "Rude delivery riders", "Bad cooking overall", "Main reason to leave"], 0,
        "Check every word of the name against the list.",
        "Late, waiting and hour speak of time. No word says that riders are rude or that the cooking is bad. \"Cold\" can "
        "simply follow from the delay. Reasons for leaving are not in the list at all.",
        topic="topic-names", level=1),
    mcq("An analyst wants to name a topic. She has its ten top words. What should she look at next, before she settles "
        "on a name?",
        ["Several posts in which this topic has a large share",
         "The most liked posts of the month, on any topic",
         "The total number of words in the whole collection",
         "The names that similar reports gave to their topics"], 0,
        "Where can you see how the words are really used?",
        "Posts that are strong in the topic show what the words mean together. \"Stand\" may be a phone stand, a food "
        "stand or standing in a train. Names borrowed from other reports push the topic towards what you expect.",
        topic="topic-names", level=1),
    out("""
from itertools import combinations
posts = [{"seat", "crowd", "rush"}, {"seat", "crowd"},
         {"crowd", "rush"}, {"mango", "seat"}]
for a, b in combinations(["seat", "crowd", "mango"], 2):
    print(a, b, sum(a in p and b in p for p in posts))
""",
        ["seat crowd 2\nseat mango 1\ncrowd mango 0", "seat crowd 3\nseat mango 1\ncrowd mango 0",
         "seat crowd 2\nseat mango 3\ncrowd mango 1", "seat crowd 1\nseat mango 1\ncrowd mango 1"], 0,
        "For each pair, count the posts that contain both words.",
        "Seat and crowd share two posts, seat and mango one, crowd and mango none. Coherence scores for topics are built "
        "on counts like these: the top words of a clear topic keep meeting in the same posts. \"Mango\" would lower the "
        "score.",
        question="How often do the top words of a topic occur in the same post? What does this print?",
        topic="topic-names", level=2),
    mcq("Phone posts are fitted with three numbers of topics. With 5, one topic holds \"battery, charger, screen, "
        "glass\". With 10, battery and screen are apart. With 60, five topics are nearly the same list of battery words. "
        "What is the best reading?",
        ["5 mixes themes and 60 repeats one, so a number near 10 suits better",
         "60 is best, because more topics always describe the posts in more detail",
         "5 is best, because fewer topics are always easier to name and to explain",
         "The three runs disagree, so topic models do not work for these posts"], 0,
        "Look for topics that hold two themes, and for themes spread over several topics.",
        "Too few topics force different themes together, too many split one theme into near copies. Different numbers "
        "give different levels of detail, which is expected and not a failure. The purpose of the report decides how "
        "fine the topics should be.",
        diagram="""
 5 topics:  [battery + screen]          too coarse
10 topics:  [battery] [screen]          fits
60 topics:  [battery][battery][batt...  repeats
""",
        topic="topic-names", level=2),
    fill("In a word-intrusion check, people see the top words of a topic plus one word that does not belong. The "
         "topic's score is the share of people who spot the stranger. 20 people try, and 17 find it. The score is ____ "
         "percent (a whole number).",
         "85",
         "Divide those who found it by all who tried.",
         "17 / 20 = 85%. With five top words and one stranger, guessing would give about 17%, so this topic makes sense "
         "to people.",
         topic="topic-names", level=2),
    tf("If one of two topic models predicts the words of unseen posts better, it follows that people will also find its "
       "topics easier to understand.", False,
       "Is a good fit to word counts the same thing as a clear theme?",
       "Fit to unseen words does not measure whether a theme is clear. Studies with human judges have found cases where "
       "the better fit had the less readable topics. If people are to read the topics, check with people.",
       topic="topic-names", level=3),
    out("""
run1 = {"price": {"bill", "refund", "cost", "rupee"},
        "seats": {"seat", "crowd", "rush", "door"}}
run2 = [{"seat", "crowd", "rush", "lift"},
        {"bill", "track", "ticket", "song"}]
for name, words in run1.items():
    best = max(run2, key=lambda t: len(words & t))
    print(name, round(len(words & best) / len(words | best), 2))
""",
        ["price 0.14\nseats 0.6", "price 0.25\nseats 0.75", "price 0.6\nseats 0.14", "price 0.0\nseats 0.6"], 0,
        "Shared words divided by all different words in the two lists.",
        "Price and its best match share 1 of 7 different words: 0.14. Seats share 3 of 5: 0.6. So \"seats\" came back in "
        "the second run, and \"price\" did not. A finding based on a topic that vanishes when you rerun the model is "
        "fragile.",
        question="Top words of two topics in run 1 are compared with run 2, which used another random seed. What does this "
                 "print?",
        topic="topic-names", level=3),
    mcq("A dashboard draws \"topic 3\" for each week. The model is fitted afresh every Monday. For weeks topic 3 was "
        "about prices, and now it is about seats. What is wrong?",
        ["Topic numbers are arbitrary: match topics by words, or keep one fitted model",
         "Riders have lost interest in prices: the line shows a real change of subject",
         "Too few topics were used: with more of them, topic 3 would stay about prices",
         "The posts were not sorted by date: sorting them keeps the topic order stable"], 0,
        "What decides which topic gets number 3?",
        "The order of the topics carries no meaning, and each new fit may shuffle them. The prices topic may still be "
        "there under another number. To follow a topic over time, apply one fitted model to every week, or align the "
        "word lists of the runs.",
        analogy="It is like storing an array index instead of an ID: after the next rebuild it points to something else.",
        topic="topic-names", level=3),
    mcq("An analyst tries every number of topics from 5 to 50. Only with 23 does a topic appear that supports his "
        "manager's idea that people hate the new logo. He shows that model. What would make the work trustworthy?",
        ["Choose the number by a rule set in advance, and test the finding at nearby numbers",
         "Keep the 23 topics, and let the same model run far longer so that it fits better",
         "Keep the 23 topics, and leave the other runs out so that the report stays short",
         "Take 50 topics in every report, since the largest model cannot miss any finding"], 0,
        "He had 46 chances to find what he was looking for.",
        "With enough tries, some model will show almost any theme. A rule fixed before looking removes that freedom, and "
        "a real theme should survive at 20 or 26 topics. Running longer polishes the same picked model.",
        topic="topic-names", level=4),
    mcq("A topic from posts about a film has very coherent top words: \"win, gift, tap, link, now\". Its 1,000 strongest "
        "posts turn out to be copies of four texts. What does the high coherence show, and what should be done?",
        ["Copies make words occur together; remove duplicates and fit again",
         "The theme matters to viewers; report it as a main topic of the film",
         "The model has too few topics; raise the number until the topic splits",
         "The words are too common; drop them from the vocabulary and fit again"], 0,
        "Why do these five words always appear in the same posts?",
        "One text posted 250 times makes its words perfect companions, so coherence is high without any shared interest "
        "among people. Coherence measures company between words, not importance. Dropping five words would leave the "
        "rest of the copied texts to form the topic.",
        topic="topic-names", level=4),
    # ---------------------------------------------------------------- stance
    mcq("Stance is the side that a text takes on a proposal. The proposal is: \"Run the metro until 1 a.m.\" A post says: "
        "\"It is a disgrace that we are left stranded at 11 every night!\" How would you label it?",
        ["Negative tone, and for the proposal",
         "Negative tone, and against the proposal",
         "Positive tone, and for the proposal",
         "Negative tone, and no side on the proposal"], 0,
        "What does the writer want to change?",
        "The tone is angry, but the anger is about trains that stop at 11. The writer wants later trains and so supports "
        "the proposal. Tone and side are two separate labels.",
        diagram="""
                 for            against
negative tone    THIS POST      "Awful idea!"
positive tone    "Great plan!"  "I love it as it is"
""",
        topic="stance", level=1),
    tf("To label the stance of a post, you first have to say which proposal or claim the stance is about.", True,
       "For or against what?",
       "\"For\" and \"against\" mean nothing alone. The same post can support one proposal and oppose another, so the "
       "instructions for the labellers begin with the exact proposal.",
       topic="stance", level=1),
    mcq("Fans discuss their team's shirt. A post says: \"Keep the old yellow shirt, I love it!\" Proposal A is \"Replace "
        "the yellow shirt\". Proposal B is \"Keep the yellow shirt\". What is the post's stance?",
        ["Against A and for B", "For A and against B", "For both A and B", "Against both A and B"], 0,
        "Take the proposals one at a time.",
        "The writer wants the shirt to stay, which goes against A and for B. The warm tone is the same in both cases. "
        "Only the proposal decides the side.",
        topic="stance", level=1),
    out("""
posts = ([("neg", "for")] * 30 + [("neg", "against")] * 20
         + [("pos", "for")] * 40 + [("pos", "against")] * 10)
negative = sum(tone == "neg" for tone, side in posts)
against = sum(side == "against" for tone, side in posts)
print(negative / len(posts), against / len(posts))
""",
        ["0.5 0.3", "0.3 0.5", "0.5 0.2", "0.5 0.5"], 0,
        "One count looks at the first label, the other at the second.",
        "Negative: 30 + 20 = 50 of 100. Against: 20 + 10 = 30 of 100. Reading negative tone as opposition would report "
        "50% opponents instead of 30%.",
        diagram="""
         for   against   sum
neg       30        20    50
pos       40        10    50
sum       70        30   100
""",
        question="Each post about longer metro hours has a tone and a side. What does this print?",
        topic="stance", level=2),
    tf("The proposal is to run the last train later. The calm post \"I have signed the petition for a later last train\" "
       "has a neutral tone, so it takes no side.", False,
       "What did the writer do?",
       "Signing the petition is clear support. Facts and actions can show a side without a single emotional word, so a "
       "sentiment model that says \"neutral\" would miss this supporter.",
       topic="stance", level=2),
    fill("100 posts discuss a plan for bicycle spaces at stations: 48 are for it, 12 are against it and 40 take no clear "
         "side. Among the posts that take a side, ____ percent are for the plan (a whole number).",
         "80",
         "Leave out the posts with no side before you divide.",
         "48 / (48 + 12) = 80%. Of all posts it is 48%. Both numbers are correct, so the report has to say which posts it "
         "counted.",
         topic="stance", level=2),
    out("""
bad, good = {"awful", "crowded"}, {"great", "love"}
posts = [("crowded and awful so add more trains", "for"),
         ("awful idea leave it alone", "against"),
         ("great plan", "for"),
         ("love the quiet streets so no more trains", "against")]
right = 0
for text, side in posts:
    tone = sum((w in good) - (w in bad) for w in text.split())
    right += ("for" if tone > 0 else "against") == side
print(right, "of", len(posts))
""",
        ["2 of 4", "4 of 4", "3 of 4", "1 of 4"], 0,
        "Work out the tone of each post, then compare the guess with the true side.",
        "The rule is right for \"awful idea\" and \"great plan\", where tone and side agree. It calls the angry supporter "
        "an opponent and the happy opponent a supporter. With two sides, 2 of 4 is no better than a coin.",
        question="A rule guesses the stance on \"add more trains\" from the tone. What does this print?",
        topic="stance", level=3),
    mcq("Labellers must mark every post about a new fare plan as \"for\" or \"against\". A third of the posts are plain "
        "questions such as \"When does the vote take place?\" What happens to the labels, and what is the fix?",
        ["Many labels are guesses; add a label for posts without a clear side",
         "The guesses cancel out; collect more posts so that the noise vanishes",
         "The questions count as against; swap the two labels for these posts",
         "The labels stay sound; ask one person to label all of the posts alone"], 0,
        "What would you choose for the question, if you had only two buttons?",
        "A forced choice turns \"no opinion\" into a random or habitual side, and nothing makes such guesses cancel. A "
        "third label keeps these posts visible, and the size of that group is a finding in itself.",
        topic="stance", level=3),
    mcq("A stance model learns from hashtags: posts with #NoLateTrains are taken as against late trains, posts with "
        "#LateTrainsNow as for them. On 5,000 other posts labelled by tag it scores 92%. On 400 random posts labelled by "
        "hand it scores 71%. The hand check also shows that people often quote a tag to mock it. Which score describes "
        "how well it detects stance?",
        ["71%: the hand labels record the side taken, the tags only who used them",
         "92%: the writers chose the tag themselves, and know their own view best",
         "92%: a test on 5,000 posts is far more exact than a test on 400 posts",
         "81.5%: both tests contain some errors, so the mean of the two is fair"], 0,
        "What exactly is the right answer in each of the two tests?",
        "The first test asks \"which tag does this post carry?\", the second \"which side does it take?\". A large test "
        "with the wrong labels gives an exact answer to the wrong question. The mean of the two scores answers no "
        "question at all.",
        analogy="A test suite that checks against the old buggy output passes with 92% and tells you little about "
                "correctness.",
        topic="stance", level=4),
    # ---------------------------------------------------------------- informal
    mcq("A clean-up step deletes all emoji before posts are scored. In these posts, each emoji is "
        "written as its name in square brackets. Which post loses its opinion completely?",
        ["New metro line [heart-eyes face]", "Lovely metro line [heart-eyes face]",
         "Metro line is a mess [angry face]", "Love this line [heart-eyes face]"], 0,
        "Read each post without its emoji.",
        "Without the emoji the first post is just \"New metro line\", a neutral phrase. The others keep \"lovely\", "
        "\"a mess\" or \"love\". Keep the emoji, or replace each one by its name as done here, but do not delete them.",
        topic="informal", level=1),
    tf("The same clapping emoji can express praise in one post and mockery in another.", True,
       "Picture it under good news, and then under bad news.",
       "Under \"We won\" the hands applaud, under \"Late again\" they mock. A fixed score per emoji is a rough start, and "
       "the words around it decide.",
       topic="informal", level=1),
    out("""
score = {"love": 1, "sick": -1}
posts = ["this beat is sick love it", "that new kit is sick",
         "the bus is late"]
print([sum(score.get(w, 0) for w in p.split()) for p in posts])
""",
        ["[0, -1, 0]", "[1, 1, 0]", "[2, 1, 0]", "[0, -1, -1]"], 0,
        "Add the scores of the words. A word that is not in the list counts 0.",
        "The list calls \"sick\" negative: 1 - 1 = 0, then -1. In both posts the slang means \"excellent\", so the true "
        "scores would be positive. \"Late\" is not in the list, so a complaint counts as neutral.",
        question="A small word list scores three posts. What does this print?",
        topic="informal", level=1),
    mcq("A post mixes Hindi and English: \"Khana mast tha but delivery bahut slow thi\" (the food was great, but the "
        "delivery was very slow). A tool has a list of English opinion words only. What does it find?",
        ["Only the complaint, since the praise is in Hindi",
         "Only the praise, since the complaint is in Hindi",
         "Both opinions, since the tone needs no translation",
         "Neither opinion, since no word in it is English"], 0,
        "Which opinion words of the post could be in an English list?",
        "\"Slow\" is in the list, \"mast\" (great) is not. The post looks purely negative. When praise and complaint are "
        "written in different languages, a word list for one of them tilts the result, not only its size.",
        diagram="""
Khana  mast  tha  but  delivery  bahut  slow  thi
       ????                             neg
       great (not in the list)
""",
        topic="informal", level=2),
    out("""
same = {"bohot": "bahut", "bahot": "bahut"}   # bahut = very
words = "bohot good bahut good bahot slow".split()
fixed = [same.get(w, w) for w in words]
print(words.count("bahut"), fixed.count("bahut"))
""",
        ["1 3", "3 3", "1 2", "0 3"], 0,
        "`same.get(w, w)` gives the standard spelling, or the word itself if there is none.",
        "The word is typed in three ways, and only one of them matches. After mapping, all 3 count. Hindi typed in Latin "
        "letters has no fixed spelling, so counting without this step makes common words look rare.",
        analogy="It is like normalising phone numbers before you look for duplicate customers.",
        topic="informal", level=2),
    fill("A model marks 500 of 1,000 posts as positive and 500 as negative. A hand check finds that 40 of the 500 "
         "\"positive\" posts are sarcastic complaints. All other labels are right. The true share of negative posts is "
         "____ percent (a whole number).",
         "54",
         "The 40 posts have to move from one group to the other.",
         "500 + 40 = 540 of 1,000, or 54%. Sarcasm mostly hides complaints among the praise, so its errors push in one "
         "direction and do not cancel.",
         topic="informal", level=2),
    out("""
score = {"\\U0001F44D": 1}                  # thumbs up
post = "\\U0001F44D\\U0001F3FD"              # thumbs up + skin tone
print(len(post), score.get(post, 0),
      sum(score.get(ch, 0) for ch in post))
""",
        ["2 0 1", "1 1 1", "2 1 1", "1 0 1"], 0,
        "The post joins the thumb with something else. Is the joined string a key of the dict?",
        "The skin tone is a second character, so the whole string is not a key of the dict and gets 0. Looking at single "
        "characters finds the thumb. An emoji list that ignores such modifiers misses part of the users.",
        diagram="""
meant as:   one thumb
in memory:  [thumbs up][skin tone]   -> 2 characters
""",
        question="An emoji can be built from several characters. What does this print?",
        topic="informal", level=3),
    mcq("A tool keeps only the posts that its language detector marks as English. For a food app in India this drops 35% "
        "of the posts, most of them written in a mix of Hindi and English. What is the most serious effect?",
        ["The result now speaks for customers who post in plain English",
         "The result is the same, only with a slightly wider margin",
         "The model gets worse at scoring the English posts it keeps",
         "The result turns more negative, as mixed posts praise more"], 0,
        "Are the dropped posts a random third?",
        "The dropped posts come from particular people, perhaps in other cities or age groups, whose views may differ in "
        "either direction. That is a hole in the sample, not just a smaller sample. Report what was dropped, and score "
        "these posts with a tool that can handle them.",
        topic="informal", level=3),
    mcq("Labellers see only the text \"What a start to the season\" and similar posts, and split half and half between "
        "praise and sarcasm. When they also see the match result, 90% agree. A model that reads only the text does badly "
        "on these posts. What follows?",
        ["The text does not settle the meaning; give the model the context as well",
         "The labellers were careless; replace them and label the same texts again",
         "The model is too small; train a larger one on many more texts of this kind",
         "The posts have no meaning; leave them out and report on the others only"], 0,
        "What changed between the two rounds of labelling?",
        "The information needed is not in the text, so neither better labellers nor a larger text-only model can recover "
        "it reliably. With the match result, people agree, so the posts do have a meaning. Feed the model the event, the "
        "thread or the earlier posts.",
        diagram="""
text only              people split 50 / 50
text + match result    90% agree
the missing part is in the context, not in the model
""",
        topic="informal", level=4),
    # ---------------------------------------------------------------- queries
    fill("The precision of a search query is the share of the posts it returns that are really about your subject. A "
         "query returns 200 posts, and 150 of them are about the metro line you study. Its precision is ____ percent (a "
         "whole number).",
         "75",
         "Divide the right posts by the returned posts.",
         "150 / 200 = 75%. The other 50 posts are noise that would go straight into your sentiment count.",
         topic="queries", level=1),
    mcq("The name of a food app is also the everyday word for a lunch box. You collect all posts that contain this "
        "word. What will the query drag in?",
        ["Posts about lunch boxes that have nothing to do with the app",
         "Posts about the app that do not use its name even once",
         "Posts about rival apps that never use the word at all",
         "Posts about the app in which its name is spelled wrongly"], 0,
        "A query returns every post with the word, whatever the word means there.",
        "The word has two meanings, and the query cannot tell them apart. The other three groups do not contain the "
        "word: they are missed, not dragged in. Adding a second word such as \"app\" or \"order\" helps.",
        topic="queries", level=1),
    out("""
posts = ["new kit looks great", "kitchen sale today",
         "both kits arrived"]
part = sum("kit" in p for p in posts)
word = sum("kit" in p.split() for p in posts)
print(part, word)
""",
        ["3 1", "2 1", "3 2", "1 1"], 0,
        "In a string, `in` looks for a run of letters. In a list, it looks for a whole element.",
        "The letters \"kit\" also occur in \"kitchen\" and \"kits\", so all 3 posts match. As a whole word it occurs in the "
        "first post only. One way drags in kitchens, the other misses \"kits\".",
        question="Two ways to search for posts about a cricket kit. What does this print?",
        topic="queries", level=1),
    out("""
posts = [("this bat feels light", 1), ("a bat flew past me", 0),
         ("my new willow has a crack", 1), ("bat handle is loose", 1),
         ("grip wore off in a week", 1)]   # 1 = a cricket bat
hits = [about for text, about in posts if "bat" in text]
precision = sum(hits) / len(hits)
recall = sum(hits) / sum(about for text, about in posts)
print(round(precision, 2), recall)
""",
        ["0.67 0.5", "0.5 0.67", "0.67 0.4", "0.67 0.67"], 0,
        "Count the matches, the right matches, and all posts about cricket bats.",
        "3 posts match, and 2 of them are about a cricket bat: 0.67. 4 posts are about one, and 2 were found: 0.5. The "
        "two missed posts never say \"bat\", and both of them are complaints.",
        diagram="""
matches:       right right wrong          2 / 3
cricket bats:  found found missed missed  2 / 4
""",
        question="The query \"bat\" looks for posts about cricket bats. What does this print?",
        topic="queries", level=2),
    tf("Adding another word to a query with OR can never lower its recall.", True,
       "Can a post that already matched stop matching?",
       "Every post that matched before still matches, so the number of right posts found stays or grows. What can suffer "
       "is precision, if the new word brings in posts on other subjects.",
       topic="queries", level=2),
    mcq("You read 100 random posts from the results of a query, and 90 of them are about your subject. What do you know "
        "about the query?",
        ["Its precision is about 90%, and its recall is still unknown",
         "Its recall is about 90%, and its precision is still unknown",
         "Its precision and its recall are both close to 90%",
         "It misses about 10% of all the posts on your subject"], 0,
        "Which posts did you never get to see?",
        "You looked only at what came back. The posts that the query missed are not in the sample, whether there are ten "
        "of them or ten thousand.",
        analogy="Looking through your inbox tells you how much spam got in, not which real mails were blocked.",
        topic="queries", level=2),
    mcq("To measure opinion on a metro line, a team collects posts with \"metro late\", \"metro crowded\" or \"metro "
        "broken\". 88% of the posts are negative. What is wrong with reporting this as the opinion on the metro?",
        ["The search words select complaints, so a high share was built in",
         "The search words are all English, so the share must be too low",
         "The three searches overlap, so each complaint is counted thrice",
         "The share must be compared with volume before it has a meaning"], 0,
        "Would a happy rider's post be found?",
        "Every search phrase is itself a complaint. Posts such as \"love the new metro\" cannot get in. Collect with "
        "neutral words, for example the name of the line, and let the analysis find out what people feel.",
        topic="queries", level=2),
    fill("A query returns 400 posts about a film, and a hand check puts its precision at 75%. Its recall, measured on "
         "another set of posts, is 60%. The estimated number of posts about the film that exist is ____ (a whole "
         "number).",
         "500",
         "First find how many of the returned posts are right. What share of all posts on the film are they?",
         "Right posts returned: 400 * 0.75 = 300. They are 60% of all posts about the film, so there are 300 / 0.6 = "
         "500. The raw count of 400 is wrong in two ways that partly cancel here, by luck.",
         diagram="""
400 returned -- x 0.75 --> 300 right
300 right    -- / 0.60 --> 500 exist
""",
         topic="queries", level=3),
    mcq("You want to estimate the recall of a keyword query for posts about a food app. Which approach works?",
        ["Gather posts about the app in some other way, and count how many the query finds",
         "Read a larger sample of the query's results, and count how many concern the app",
         "Run the query again on the next day, and count how many posts come back both times",
         "Add more keywords to the query, and count how many posts it returns in total now"], 0,
        "You need posts that had a chance to be missed.",
        "Recall needs a set of on-topic posts that was not chosen by the query, for example replies to the app's own "
        "account, or a random sample of all posts labelled by hand. Reading more results only sharpens the precision.",
        topic="queries", level=3),
    out("""
posts = [("a crane blocks our road", 1), ("crane, a rare bird", 0),
         ("a bird built a nest on the crane at work", 1),
         ("this bird is a crane", 0)]       # 1 = the machine
def score(kept):
    right = sum(kept)
    return right / len(kept), right / 2     # 2 posts on machines
print(score([m for t, m in posts]))
print(score([m for t, m in posts if "bird" not in t]))
""",
        ["(0.5, 1.0)\n(1.0, 0.5)", "(0.5, 1.0)\n(1.0, 1.0)", "(1.0, 0.5)\n(0.5, 1.0)", "(0.5, 0.5)\n(1.0, 1.0)"], 0,
        "Which posts disappear when posts with \"bird\" are excluded?",
        "Without the exclusion all 4 posts are kept: precision 0.5, recall 1.0. Excluding \"bird\" removes both posts "
        "about the animal, and also the post about a nest on the machine: precision 1.0, recall 0.5.",
        question="A city wants posts about building cranes, but a crane is also a bird. Each result is (precision, "
                 "recall). What does this print?",
        topic="queries", level=3),
    mcq("Two queries search for posts about the same film. A finds 200 of them, B finds 150, and 60 posts are found by "
        "both. If the two were independent, the total would be about 200 * 150 / 60 = 500. But posts by keen fans tend "
        "to be found by both queries, and casual posts by neither. How far can you trust the 500?",
        ["It is likely too low, because the overlap is larger than chance would give",
         "It is likely too high, because the overlap is larger than chance would give",
         "It is likely too low, because the overlap is smaller than chance would give",
         "It is about right, because the effect is the same on both of the queries"], 0,
        "The overlap is in the bottom part of the fraction. Which way does it move?",
        "B finds 60 of A's 200, so B seems to catch 30% of all posts. But A's posts are the easy ones, and B catches "
        "fewer of the rest. The true recall of B is lower and the true total higher. The method is used to count animals "
        "by catching them twice, with the same weakness.",
        diagram="""
         found by B   not by B
by A         60          140
not A        90            ?    <- independent: 210
""",
        topic="queries", level=4),
    # ---------------------------------------------------------------- weighting
    mcq("Of the people who post about a metro, 80% are students. Of all riders, 30% are students. You want the posts to "
        "describe the riders. What does weighting do?",
        ["It counts each student for less, and each other rider for more",
         "It counts each student for more, and each other rider for less",
         "It leaves out all the students, and keeps all the other riders",
         "It counts every person once, and so treats everybody the same"], 0,
        "Which group takes up too much room in the sample?",
        "Students fill 80% of the sample but only 30% of the riders, so each one gets a weight of 0.3 / 0.8. The others "
        "get 0.7 / 0.2. Nobody has to be thrown out.",
        diagram="""
            sample  riders   weight
students      80%     30%    0.375
others        20%     70%    3.5
""",
        topic="weighting", level=1),
    fill("A group's weight is its share of the population divided by its share of the sample. People over 50 are 40% of a "
         "metro's riders but only 20% of those who post. The weight of each poster over 50 is ____ (a whole number).",
         "2",
         "Population share on top, sample share below.",
         "0.40 / 0.20 = 2. Each of them stands for two people, because the group is only half as large in the sample as "
         "it should be.",
         topic="weighting", level=1),
    tf("After posts have been weighted by age, some of the people who wrote a negative post are counted as positive.", False,
       "Does a weight touch the label of a post?",
       "The answers stay as they are, and only their share in the total moves. So weighting cannot make a wrong label "
       "right.",
       topic="weighting", level=1),
    out("""
likes = {"young": 0.9, "old": 0.5}         # share who like a film
posters = {"young": 0.8, "old": 0.2}
viewers = {"young": 0.4, "old": 0.6}
raw = sum(posters[g] * likes[g] for g in likes)
weighted = sum(viewers[g] * likes[g] for g in likes)
print(round(raw, 2), round(weighted, 2))
""",
        ["0.82 0.66", "0.66 0.82", "0.82 0.7", "0.7 0.7"], 0,
        "Each result is a mean of 0.9 and 0.5 with different shares.",
        "Raw: 0.8 * 0.9 + 0.2 * 0.5 = 0.82. Weighted: 0.4 * 0.9 + 0.6 * 0.5 = 0.66. The raw number looks better because "
        "the young, who like the film more, post more. 0.7 would treat both groups as equally large.",
        topic="weighting", level=2),
    fill("Among people who post about the metro, 60% of the students and 20% of the workers want later trains. Riders are "
         "25% students and 75% workers. If posters think like the rest of their group, ____ percent of the riders want "
         "later trains (a whole number).",
         "30",
         "Multiply each group's result by the size of the group among riders, and add.",
         "0.25 * 60 + 0.75 * 20 = 15 + 15 = 30%. The \"if\" is the weak point: weighting takes it for granted and cannot "
         "check it.",
         topic="weighting", level=2),
    mcq("Nobody over 70 is among the 2,000 people who post about a metro, but 8% of its riders are over 70. What can "
        "weighting by age do about this group?",
        ["Nothing: there is no opinion from the group to give a weight to",
         "It can give the group a weight of 0, which keeps the result exact",
         "It can give the group the largest weight, since it is the rarest",
         "It can use a weight of 8, which stands for the 8% that is missing"], 0,
        "What would the weight be multiplied with?",
        "The weight would be 0.08 / 0, and there is no answer to multiply it with. You can ask these riders in another "
        "way, or say openly that the result covers riders up to 70. Merging them with the 60s is a guess that they think "
        "alike.",
        analogy="Turning up the volume does not help if nobody is speaking.",
        topic="weighting", level=2),
    out("""
w = [1] * 90 + [10] * 10          # weights of 100 people
total = sum(w)
n_eff = total ** 2 / sum(x * x for x in w)
print(len(w), total, round(n_eff))
""",
        ["100 190 33", "100 190 100", "100 190 190", "100 100 33"], 0,
        "The bottom part is 90 * 1 + 10 * 100.",
        "190 * 190 / 1,090 is about 33. Ten people hold more than half of the total weight, so the result is about as "
        "shaky as one from 33 equally weighted people. Weights reduce bias and pay for it with noise.",
        diagram="""
90 people x  1  ->   90 of the weight
10 people x 10  ->  100 of the weight
""",
        question="The effective sample size says how many equally weighted people would give the same precision. What does "
                 "this print?",
        topic="weighting", level=3),
    mcq("Posts about a food app are weighted so that age, gender and city match all its customers. The result is still 75% "
        "unhappy. A careful survey of random customers says 25%. What is the most likely reason?",
        ["Inside each age, gender and city group, the unhappy are more likely to post",
         "The weights were not large enough, and should be doubled for every group",
         "The survey asked fewer people than posted, so its result must be the wrong one",
         "Weighting works for age only, so gender and city have spoiled the result"], 0,
        "Take one group, such as men under 30 in one city. Who among them writes a post?",
        "Weights repair the mix of groups, but take each group's posters as typical of the group. If anger is what makes "
        "people post, that fails in every group at once. Doubling all weights changes nothing, since only their ratios "
        "matter.",
        topic="weighting", level=3),
    mcq("Posters are weighted so that the total for each age group matches the population, and the total for each gender "
        "matches too. A report says: \"So every combination, such as women over 60, now has its right share.\" Is that "
        "correct?",
        ["No: both totals can match while a combination is still too large or small",
         "Yes: when both totals match, each combination of the two has to match as well",
         "No: weights can use one property only, so the ages cannot match any more",
         "Yes: people of the same age hold the same views, so combinations do not matter"], 0,
        "Try to fill a table of two rows and two columns with fixed totals. Is there only one way?",
        "Many tables share the same row and column totals. Weighting on totals is common, because the true size of each "
        "combination is often unknown, but it leaves the inside of the table open. If women over 60 think differently, "
        "the result is still off.",
        diagram="""
         men  women             men  women
young     25    25      young    40    10
old       25    25      old      10    40
both tables: every row and column total is 50
""",
        topic="weighting", level=4),
    mcq("In a weighted sample most people have a weight near 1, but the only poster over 75 has a weight of 60. The team "
        "caps all weights at 5. What does it gain, and what does it pay?",
        ["One person no longer swings the result, but some of the age bias returns",
         "The age bias disappears, but one person now swings the result even more",
         "One person no longer swings the result, and the age bias disappears as well",
         "The sample becomes larger, but the opinions of older people are now deleted"], 0,
        "What did the weight of 60 do for the over-75s, and what did it risk?",
        "With a weight of 60, one opinion speaks for the whole group: right on average at best, and very unstable. The cap makes "
        "the result steadier and leaves the over-75s with too little influence. It trades noise for bias, and the report "
        "should mention the cap.",
        analogy="A rate limit protects the service from one heavy client, at the price of serving that client less.",
        topic="weighting", level=4),
    # ---------------------------------------------------------------- uncertainty
    mcq("Four posts mention a new dish on a food app, and three of them are negative. A report says: \"75% of customers "
        "dislike the dish.\" What is the main fault?",
        ["Four posts are far too few to say what customers think",
         "The share is wrong, as three of four posts are not 75%",
         "The share should be rounded to 80% to look less exact",
         "Negative posts must be left out before a share is taken"], 0,
        "What would one more post do to the number?",
        "The arithmetic is right, but one more post could change it to 60% or 80%. With such counts, write \"3 of 4 "
        "posts\" and make no claim about customers.",
        analogy="Nobody would judge the uptime of a server by four requests.",
        topic="uncertainty", level=1),
    tf("Two random samples of posts both show 40% negative. One has 100 posts, the other 1,000. The range of likely true "
       "values is narrower for the sample of 1,000.", True,
       "Which of the two would change more if you drew it again?",
       "Chance plays a smaller role in a larger random sample, so the range around 40% is narrower. This holds for random "
       "samples: many posts from one corner of the network do not become fair by being many.",
       topic="uncertainty", level=1),
    fill("A report says that 46% of the posts about a phone are positive, with a margin of 4 points up and down. The "
         "range starts at ____ percent (a whole number).",
         "42",
         "Go down from the estimate by the margin.",
         "46 - 4 = 42, and the range ends at 50. A margin of 4 points means 4 percentage points, not 4% of 46.",
         topic="uncertainty", level=1),
    out("""
import math
p = 0.5                    # share of negative posts
for n in (100, 400):
    print(n, round(1.96 * math.sqrt(p * (1 - p) / n), 3))
""",
        ["100 0.098\n400 0.049", "100 0.098\n400 0.025", "100 0.098\n400 0.098", "100 0.098\n400 0.196"], 0,
        "n is under a square root.",
        "The square root of p(1 - p) is 0.5, so the margin is 0.98 / 10 = 0.098 and 0.98 / 20 = 0.049. Four times the "
        "posts give half the margin, not a quarter.",
        diagram="""
posts    margin (points)
  100    9.8
  400    4.9
1,600    2.45
""",
        question="The 95% margin of a share in a random sample. What does this print?",
        topic="uncertainty", level=2),
    mcq("In one week 48% of a random sample of posts about a metro are positive, in the next week 51%. Each number has a "
        "margin of 5 points. What can the report say?",
        ["The data fit a small rise, no change or even a small fall",
         "The share rose by 3 points, as the later number is higher",
         "The share did not change, as the two ranges do overlap",
         "The share fell, as the margin is larger than the rise"], 0,
        "What range of true values does each week allow?",
        "The difference of 3 points has a margin of its own, about 7 points, so chance alone can produce it. But \"not shown\" is different from \"did not "
        "happen\": a real rise of 3 points fits as well. More posts would settle it.",
        topic="uncertainty", level=2),
    fill("A classifier flags 90% of the truly negative posts, and by mistake 10% of all the others. Of 1,000 posts, 300 "
         "are truly negative. The classifier flags ____ posts in total (a whole number).",
         "340",
         "Add the right flags and the false alarms.",
         "0.9 * 300 = 270 right flags, and 0.1 * 700 = 70 false alarms: 340 together. So it reports 34% where the truth "
         "is 30%, although it is right on 90% of each group.",
         diagram="""
300 negative  x 0.9  ->  270
700 others    x 0.1  ->   70
                         340 flagged
""",
         topic="uncertainty", level=2),
    out("""
parts = {"strap": (2, 2), "fabric": (45, 60), "colour": (30, 100)}
share = {p: bad / n for p, (bad, n) in parts.items()}
print(max(share, key=share.get))
enough = [p for p in parts if parts[p][1] >= 30]
print(max(enough, key=share.get))
""",
        ["strap\nfabric", "fabric\nfabric", "strap\ncolour", "fabric\ncolour"], 0,
        "The second line ranks only the parts with at least 30 posts.",
        "The strap has 2 of 2 negative posts, a share of 1.0, and tops the list. Among the parts with enough posts the "
        "fabric leads with 0.75. Small counts reach extreme shares easily, so they crowd both ends of any ranking.",
        question="Parts of a cricket kit, as (negative posts, all posts). What does this print?",
        topic="uncertainty", level=2),
    out("""
tpr, fpr = 0.8, 0.1    # flags 80% of negatives, 10% of others
flagged = 0.31         # share of the posts that gets flagged
true_share = (flagged - fpr) / (tpr - fpr)
print(round(true_share, 2))
""",
        ["0.3", "0.21", "0.39", "0.44"], 0,
        "Take off the false alarms, then divide by the gap between the two rates.",
        "(0.31 - 0.1) / 0.7 = 0.3. Check it forwards: 0.8 * 0.3 + 0.1 * 0.7 = 0.24 + 0.07 = 0.31. Subtracting alone gives "
        "0.21, dividing by 0.8 alone gives 0.39, and dividing by 0.7 without subtracting gives 0.44.",
        question="A share of negative posts is corrected for the errors of the classifier. What does this print?",
        topic="uncertainty", level=3),
    out("""
import math
may, june = 40, 46            # percent positive
m_may, m_june = 6, 6          # margins in points
m_diff = math.sqrt(m_may ** 2 + m_june ** 2)
print(round(m_diff, 1), june - may > m_diff)
""",
        ["8.5 False", "12.0 False", "6.0 True", "0.0 True"], 0,
        "The margins are squared, added, and the root is taken.",
        "The root of 72 is about 8.5. The difference of 6 points is smaller, so chance could explain it. Two independent "
        "errors partly cancel, so the margin is below 6 + 6 = 12, but it is larger than either one.",
        question="The margin of a difference between two independent samples. What does this print?",
        topic="uncertainty", level=3),
    tf("A classifier wrongly marks 10% of the harmless posts as complaints. If you score 100,000 posts instead of 1,000 "
       "with it, this error becomes small in the reported share of complaints.", False,
       "What happens to 10% when the total grows?",
       "It stays at 10% of the harmless posts. More posts shrink the part of the error that comes from chance, not the "
       "part that is built in. The result gets a very narrow range around a wrong value.",
       analogy="A scale that shows 2 kg too much does not improve when you weigh yourself a hundred times.",
       topic="uncertainty", level=3),
    fill("A classifier flags 80% of the negative posts and 10% of the others, in May and in June. The share it flags rises "
         "from 24% to 38%. With these error rates, the true share of negative posts has risen by ____ percentage points "
         "(a whole number).",
         "20",
         "Correct both months, or think about what one extra point of true share adds to the flagged share.",
         "May: (24 - 10) / 0.7 = 20%. June: (38 - 10) / 0.7 = 40%. The rise is 20 points, not 14. The false alarms cancel "
         "in the difference, but the change is still shrunk by the factor 0.8 - 0.1 = 0.7.",
         diagram="""
          flagged    true
May         24%       20%
June        38%       40%
change      14        20     (14 / 0.7)
""",
         topic="uncertainty", level=4),
    mcq("Last year 2,000 negative and 2,000 other posts were labelled by hand. A classifier flagged 90% of the negative "
        "ones and 15% of the others. On a random 50,000 of this year's posts it flags 9%. The usual correction gives (9 - 15) / 75 = -8%. What is the best conclusion?",
        ["The old error rates do not hold for the new posts; label a fresh sample",
         "The true share is about zero; report 0%, since a share is never negative",
         "The sign is a slip; drop the minus and report a true share of about 8%",
         "The sample is too small; score more new posts until the value is positive"], 0,
        "If 15% of the harmless posts were still flagged, how low could the flagged share go?",
        "With a false alarm rate of 15%, about 15% or more of any large set would be flagged. Chance cannot explain 9%: "
        "with these counts the margins are below 2 points for the 15% and below 0.3 for the 9%. So the rate has changed, "
        "perhaps with the topic or the language. Setting the result to 0 would hide "
        "the broken assumption.",
        diagram="""
flagged = 0.90 * t + 0.15 * (1 - t)
t = 0    -> 15%   (the lowest possible)
t = 1    -> 90%
seen: 9%          (outside the range)
""",
        topic="uncertainty", level=4),
]
