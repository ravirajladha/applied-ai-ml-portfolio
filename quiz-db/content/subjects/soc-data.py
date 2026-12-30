from helpers import mcq, tf, out, fill, lesson

SUBJECT = "soc-data"

TOPICS = [
    ("traces", "What a trace of behaviour shows"),
    ("collecting", "Interfaces, limits and paging"),
    ("who-is-missing", "Sampling and who is missing"),
    ("silence", "Self-selection and silence"),
    ("unit", "Post, user or thread"),
    ("cleaning", "Cleaning social data"),
    ("consent", "Public is not consented"),
    ("anonymity", "Anonymity and re-identification"),
    ("harm", "Harm to groups and vulnerable people"),
    ("documenting", "Documenting a dataset"),
]

LESSONS = {
    "traces": lesson(
        "Social apps record what people do: each like, follow, share and view. Knowing what such a record proves, "
        "and what it does not, keeps you from claiming too much.",
        ["A trace is a record that an action left behind. It shows that the action took place, not the reason for "
         "it.",
         "One kind of action has many reasons. People share a text to support it, to mock it, to warn others or to "
         "find it again.",
         "Many apps let people undo an action, so a log of events is not the same as the current state.",
         "The app shapes its own traces. A new button, a default setting or automatic play changes the counts "
         "while people stay the same.",
         "To learn what an action means, read a sample of cases or ask the people who did it."],
        example="""
log = [("ravi", "follow"), ("mia", "follow"),
       ("ravi", "unfollow"), ("ravi", "follow")]
following = set()
for person, action in log:
    if action == "follow":
        following.add(person)
    else:
        following.discard(person)
print(len(log), "events")            # 4 events
print(len(following), "followers")   # 2 followers
""",
        trap="Reading an action as an opinion. A shared article may be shared because the person finds it "
             "outrageous."),
    "collecting": lesson(
        "Many services offer an interface that lets a program ask for data. Used with care, it gives you clean "
        "records. Used without care, it quietly gives you gaps.",
        ["An API (application programming interface) is a documented way for one program to ask another for data "
         "or actions.",
         "A rate limit is the number of requests allowed in a time window. When you are refused, wait as told and "
         "then ask again for the same part.",
         "Terms of use say what you may do with a service and its data. They apply however slowly you collect.",
         "Long results come in pages. A cursor is a marker for where the last page ended. It is safer than a "
         "position number when posts are added or removed.",
         "Many interfaces cap or sample their results, so a result at the maximum size means 'this many or more'."],
        example="""
posts wanted:        2,400
posts per request:   100
requests needed:     2,400 / 100 = 24
limit:               10 requests per window
windows needed:      24 / 10 = 2.4, so 3
""",
        lang="text",
        trap="Believing that a program which ends without an error has collected everything. Shifted pages and "
             "capped results give no error at all."),
    "who-is-missing": lesson(
        "A dataset answers questions about the people in it. Before you speak about a town or a country, find out "
        "who could never have been in the data.",
        ["The population is everyone your claim is about. The sample is the part that you observed.",
         "People reach your data through steps: they have the app, they post, they post on this subject, and your "
         "search finds it. Each step loses some kinds of people.",
         "More data from the same source makes the result steadier, not fairer. The people who are missing stay "
         "missing.",
         "Your filters choose people too. A tag, a language or a place setting is used by some groups more than "
         "others.",
         "Accounts that were closed are missing as well, and those people may have left for the very reason you "
         "study."],
        example="""
adults in the district      50,000
have an account             30,000
posted this year             6,000
posted about the hospital      150

150 / 50,000 = 0.3% of the adults were heard
""",
        lang="text",
        trap="Trusting a huge number of posts. A million posts from a group that differs from the public describe "
             "that group very exactly, and the public badly."),
    "silence": lesson(
        "Nobody is chosen at random to write a post: people choose themselves. So the loudest voices fill the data, "
        "and most members leave hardly a mark.",
        ["Self-selection means that people decide for themselves whether they appear in the data, for example by "
         "writing a review.",
         "On most platforms a small share of the members writes a large share of the posts. Many members only read.",
         "A few very active people pull the mean number of posts up. The median, the middle value, describes a "
         "typical member better.",
         "People with strong feelings write more often than people who feel 'it was fine'.",
         "Silence is not an answer. A silent member may agree, disagree, not care, be afraid or not have seen the "
         "question."],
        example="""
posts = [0, 0, 2, 3, 15, 60]    # one number per member
total = sum(posts)
top = max(posts)
print(total)                       # 80
print(round(100 * top / total))    # 75
print(sum(p == 0 for p in posts))  # 2
""",
        trap="Reading 'nobody complained' as 'everybody is happy'. Count how many saw the question and how many "
             "answered at all."),
    "unit": lesson(
        "Is one row a post, a person or a whole conversation? The answer decides what your percentages are about, "
        "and it can turn a result around.",
        ["The unit of analysis is the thing you count: a post, a user, a thread (a post with its replies) or a "
         "whole group.",
         "Choose the unit from the claim. A sentence about people needs one row, or one vote, per person.",
         "Counting by post gives each person as many votes as they wrote posts.",
         "Posts by one author resemble each other, so 100 posts by 5 people are much weaker evidence than 100 posts "
         "by 100 people.",
         "A pattern among places or groups need not hold for the persons inside them."],
        example="""
from collections import Counter
rows = [("p", "bike"), ("p", "bike"), ("p", "bike"),
        ("p", "bike"), ("q", "bus"), ("r", "bus")]
print(Counter(v for _, v in rows))       # by post
# Counter({'bike': 4, 'bus': 2})
print(Counter(v for _, v in dict(rows).items()))
# Counter({'bus': 2, 'bike': 1})        by person
""",
        trap="Counting posts and then writing about people. 'Most posts say' and 'most people say' are two "
             "different claims."),
    "cleaning": lesson(
        "Raw social data holds the same post twice, posts by programs, and times from several zones. Each cleaning "
        "step can repair the data or bend it.",
        ["A duplicate is one post that was stored twice: same post id. Keep one copy.",
         "A repost is a new action by another person. Whether to keep it depends on whether you study texts or "
         "spreading.",
         "Two people can write the same words. The same text with different ids is not always a copy.",
         "Many services give times in UTC, the world's reference time. Compare in one zone, and convert to local "
         "time before you speak of morning or night.",
         "Automated accounts, such as an hourly weather report, can fill a topic. Decide whether they belong to "
         "your question, and count what you remove."],
        example="""
from datetime import datetime, timedelta, timezone
utc = datetime(2024, 7, 9, 4, 15, tzinfo=timezone.utc)
india = timezone(timedelta(hours=5, minutes=30))
print(utc.strftime("%H:%M"))                    # 04:15
print(utc.astimezone(india).strftime("%H:%M"))  # 09:45
""",
        trap="Cleaning without a record. If you do not note how many rows each rule removed, nobody can tell "
             "whether the result comes from people or from the rule."),
    "consent": lesson(
        "That you can read something does not mean its author agreed to what you plan to do with it. Good practice "
        "starts from what people expected when they wrote.",
        ["Public describes who can see a post. Consent means that the person agreed to a particular use.",
         "Real consent is informed (the person knows the use), free (saying no is possible and costs nothing) and "
         "can be taken back.",
         "People write for an audience they have in mind. Moving their words to another setting can hurt them even "
         "if the words were open to all.",
         "Collect only the fields that your question needs. What you never stored cannot leak, and a "
         "stored copy does not vanish when the author deletes the post.",
         "When you cannot ask everyone, weigh the risk, report totals and let someone outside the team review the "
         "plan."],
        example="""
question:  at which hours do people report power cuts?

field          needed?
hour           yes
district       yes
user name      no
full text      no, once the topic is marked
photo          no
""",
        lang="text",
        trap="'It was public, so we may use it for anything.' Being readable answers a technical question, not the "
             "question of what is fair to the author."),
    "anonymity": lesson(
        "Taking the names out of a table is a first step, not the end. To protect people you must check what the "
        "remaining fields say when they are put together.",
        ["Fields that are harmless alone, such as age, district and job, can point to one person when combined.",
         "Count how many rows share each combination. If every combination is shared by at least k rows, the table "
         "is called k-anonymous.",
         "Each extra field splits the groups into smaller ones. Wider bands, such as an age range, make them larger "
         "again.",
         "A code in place of a name still links everything that one person did. The pattern can give the person "
         "away.",
         "A sentence quoted word for word can often be found with a search, so paraphrase sensitive posts."],
        example="""
from collections import Counter
rows = [("40s", "teacher"), ("40s", "teacher"),
        ("40s", "farmer"), ("50s", "farmer"),
        ("40s", "farmer"), ("50s", "farmer")]
groups = Counter(rows)
print(len(groups), "groups")               # 3 groups
print("smallest:", min(groups.values()))   # smallest: 2
""",
        trap="Checking each field alone. Twenty people may be in their 40s and thirty may be teachers, while only "
             "one is both."),
    "harm": lesson(
        "A study can hurt people it never names: by painting a whole group in one colour, by exposing people at "
        "risk, or by judging some groups wrongly more often.",
        ["Group harm is damage to people because they belong to a group that a result describes, such as a "
         "district, a caste or a language community.",
         "Some people are more easily hurt by exposure or error: children, people who are ill, or people who are "
         "threatened. Studies on them need extra care.",
         "Exact places and times can lead someone to a person's door. Share a wide area and a delayed time "
         "instead.",
         "A model can be wrong more often for one group. Measure its errors for each group, not only overall.",
         "Ask before release: who could use this to hurt someone, and can the release be undone?"],
        example="""
harmless posts that a filter flagged by mistake

language A    12 of 400  =  3%
language B    27 of 300  =  9%
together      39 of 700  =  about 6%
""",
        lang="text",
        trap="'There are no names in it, so nobody can be hurt.' The people of a named district or community carry "
             "the result with them."),
    "documenting": lesson(
        "Data is often used years later by people who did not collect it. A short description lets them see what it "
        "can answer, and stops them from using it for what it cannot.",
        ["Write down who collected the data, how, when, from where and for what purpose.",
         "Record the exact query and the dates with their time zone, so that someone else could repeat the "
         "collection.",
         "List each cleaning step with the number of rows before and after it.",
         "State the limits: who is not covered, which days are missing, which uses would be unsuitable.",
         "Note every change during the collection, with its date. Otherwise it may later look like a change in "
         "people."],
        example="""
purpose    study complaints about late trains
source     public posts, official interface
query      "train late" OR "train delay"
dates      1 to 30 June, India time
gaps       12 June: collector stopped for 5 hours
removed    6,000 fetched, 450 repeated, 5,550 kept
limits     only posts in English; not all travellers
""",
        lang="text",
        trap="Writing the description at the end from memory. Outages, changed queries and quick repairs are "
             "forgotten first, and they matter most."),
}

QUESTIONS = [
    # ---- traces
    mcq("Social apps are full of 'traces of behaviour'. What is such a trace?",
        ["A record that an action leaves behind, such as a like or a follow",
         "An answer that a person gives in a survey about their own views",
         "A guess about which of the new posts a person will open next",
         "A rule that decides which posts a person is shown every day"], 0,
        "Think of footprints on a wet path.",
        "A trace is left by doing something. A survey answer is what people say about themselves, and a guess or a "
        "display rule comes from the app, not from the person.",
        analogy="Like a line in a server's access log: it proves that a request came in, not why someone sent it.",
        topic="traces", level=1),
    mcq("A post says that a flood has closed the main bridge. It has 1,000 likes. Which statement is certain from the "
        "count alone?",
        ["The like button was pressed on this post from 1,000 accounts",
         "About 1,000 people were pleased to hear about the flood",
         "About 1,000 people read the whole post before they reacted",
         "About 1,000 people had checked that the report was true"], 0,
        "Which statement needs no guess about what went on in anyone's head?",
        "The count records an action and nothing more. People press like to thank the writer, to show care or out of "
        "habit, often without reading or checking.",
        diagram="""
recorded:   account pressed "like"
                 |
                 |   not recorded
                 v
why?   thanks / sympathy / habit / agreement / a slip
""",
        topic="traces", level=1),
    tf("A person can follow an account without agreeing with its views.", True,
       "Who else might want to know what an account posts?",
       "Journalists, opponents and curious people follow accounts they disagree with. A follow shows interest in the "
       "posts, or just a tap.",
       topic="traces", level=1),
    out("""
events = [("asha", "like"), ("bo", "like"), ("asha", "unlike"),
          ("cy", "like"), ("bo", "unlike"), ("asha", "like")]
liked = set()
for person, action in events:
    if action == "like":
        liked.add(person)
    else:
        liked.discard(person)
print(len(liked))
""",
        ["2", "3", "4", "6"], 0,
        "Replay the events in order and keep track of who likes the post at the end.",
        "Asha likes, unlikes and likes again; Bo takes his like back; Cy stays. Asha and Cy remain. Counting 'like' "
        "events gives 4, and counting everyone who ever liked gives 3.",
        diagram="""
event        liked afterwards
asha +       asha
bo   +       asha bo
asha -       bo
cy   +       bo cy
bo   -       cy
asha +       asha cy   -> 2
""",
        topic="traces", level=2),
    fill("An article was shared 200 times. Someone reads all 200 shares: 90 praise the article, 70 criticise it and 40 "
         "add no opinion. The share of these posts that criticise it is ____ percent (a whole number).", "35",
         "Divide by all the shares, not only by those with an opinion.",
         "70 / 200 = 35%. Whoever reads '200 shares' as '200 supporters' counts 70 critics on the wrong side.",
         topic="traces", level=2),
    mcq("A team measures each user's interest in politics by the number of political posts the user shares. Meera reads "
        "political news for an hour a day and never shares any. What does the measure do with her?",
        ["It gives her a score of zero, since it sees sharing and not reading",
         "It gives her a high score, since an hour a day is a lot of reading",
         "It leaves her out of the results, since her account has no activity",
         "It gives her an average score, since it knows nothing about her"], 0,
        "What exactly does the program add up?",
        "The measure catches interest that is shown in public. Quiet interest scores the same as none. A name for a "
        "measure, such as 'interest', can promise more than the count holds.",
        topic="traces", level=2),
    mcq("On 1 May an app starts to play videos by itself while people scroll. A view is counted when a video starts. "
        "From that day, views per video are twice as high. What is the best reading?",
        ["Views before and after 1 May measure different things, so do not compare them",
         "People became twice as interested in videos on 1 May, so make more of them",
         "The views after 1 May are false, so set all of them to zero for the analysis",
         "The rise is random noise, so an average over the whole year will remove it"], 0,
        "What did it take to cause a view before 1 May, and what does it take after?",
        "Before, a view needed a choice; after, scrolling past is enough. The app changed how the trace arises. The new "
        "views are real records of something else, and the jump is far too regular to be noise.",
        analogy="Like a door counter that is moved from the shop's entrance to the pavement outside.",
        topic="traces", level=3),
    out("""
# (all followers, followers added by the app at sign-up)
accounts = {"app_news": (900, 850), "poet": (300, 20),
            "chef": (400, 210)}
chosen = {name: total - preset
          for name, (total, preset) in accounts.items()}
print(max(accounts, key=lambda n: accounts[n][0]),
      max(chosen, key=chosen.get))
""",
        ["app_news poet", "app_news chef", "app_news app_news", "poet app_news"], 0,
        "Work out how many followers each account has that the app did not add.",
        "Chosen follows: app_news 50, poet 280, chef 190. The account with the most followers has the fewest that "
        "people picked themselves. A default is the app's choice, not the user's.",
        topic="traces", level=3),
    mcq("A team uses the number of 'angry' reactions to measure how angry readers are at an article's author. The ranking of "
        "articles is nearly the same in two random halves of the readers. Asked why they reacted, 70 of 200 randomly chosen "
        "reactors were angry at the author; 130 felt for a victim in the story. What follows?",
        ["The count is steady, but much of it is not anger at the author",
         "The count is a good measure, as both halves rank articles alike",
         "The count is useless, as 200 people can't speak for all reactors",
         "The count needs more readers, so that the other motives cancel out"], 0,
        "One finding is about whether the number repeats, the other about what it means.",
        "Agreement between the halves shows reliability: the number repeats. Validity, that it measures what its name says, "
        "is a separate question, and here 130 of 200 (65%) meant something else. More readers would repeat the same mixture "
        "of motives more exactly.",
        topic="traces", level=4),
    out("""
viewers, likers = 500, 100
# a survey of the viewers: who agrees with the post?
agree_likers = 60          # of the 100 who liked it
agree_others = 120         # of the 400 who did not
agree = agree_likers + agree_others
print(agree, likers - agree_likers,
      agree_likers * 100 // agree)
""",
        ["180 40 33", "180 40 60", "100 40 60", "60 40 33"], 0,
        "The last number is a share of all who agree, not of all who liked.",
        "180 viewers agree, 40 likes came from people who do not agree, and only 60 of the 180 who agree (33%) pressed "
        "like. The like fails in both directions: some likes without agreement, much agreement without a like.",
        diagram="""
             agree   do not   all
liked           60       40   100
did not like   120      280   400
all            180      320   500
""",
        topic="traces", level=3),
    # ---- collecting
    mcq("Many services offer an API, an application programming interface. What does a researcher use it for?",
        ["To let a program ask the service for data in a documented way",
         "To let a program use the service without any rules or limits",
         "To make the pages of the service look better in a browser",
         "To store a private copy of the service on another computer"], 0,
        "Who is asking whom, and is it a person or a program that asks?",
        "An API is an agreed set of requests and answers between programs. The service decides what can be asked, how "
        "often and by whom.",
        analogy="A counter with a printed order form, where walking into the store room is not allowed.",
        topic="collecting", level=1),
    tf("If a page opens in any browser, a person who collects it by program can ignore the service's terms of use.", False,
       "What does a page that opens tell you, and what does it leave open?",
       "Being able to load a page is a technical fact. The terms state what the service agrees to, and good practice is "
       "to read them, follow them, and ask when they are unclear.",
       topic="collecting", level=1),
    fill("A service allows 60 requests in each one-minute window. A program must make 300 requests. It needs at least "
         "____ windows (a whole number).", "5",
         "How many requests fit in one window?",
         "300 / 60 = 5 windows. Work this out before a collection starts: with millions of posts, the limit decides "
         "whether the job takes an hour or a month.",
         topic="collecting", level=1),
    out("""
pages = {"start": (["p1", "p2"], "c7"),
         "c7": (["p3", "p4"], "c9"),
         "c9": (["p5"], None)}
cursor, posts, requests = "start", [], 0
while cursor is not None:
    batch, cursor = pages[cursor]
    posts += batch
    requests += 1
print(len(posts), requests)
""",
        ["5 3", "4 2", "5 2", "3 5"], 0,
        "Each answer carries posts and the marker for the next page. When does the loop stop?",
        "Three requests bring 2 + 2 + 1 posts. The last page is found by its missing cursor. A program that stops when "
        "it meets a short page may stop too early, since some services return short pages in the middle.",
        diagram="""
start --> [p1 p2] --c7--> [p3 p4] --c9--> [p5] --> None
""",
        topic="collecting", level=2),
    mcq("During a collection the service answers: 'Too many requests. Wait 30 seconds.' What should the program do?",
        ["Wait 30 seconds, then ask for the same page once more",
         "Go on at once with a second account until that one is full",
         "Ask for the same page again and again until it is given",
         "Leave this page out, and go on at once with the next page"], 0,
        "Think of the service, and also of the completeness of your data.",
        "Waiting respects the limit, and asking for the same page leaves no gap. A second account dodges the limit, "
        "hammering makes the load worse, and skipping loses posts without a trace.",
        topic="collecting", level=2),
    mcq("A colleague says: 'We never went over the rate limit, so we may publish the posts.' What is wrong with the "
        "reasoning?",
        ["The limit is about how fast you ask, not about what you may do with the data",
         "The limit is about how many posts you publish, not about how fast you ask",
         "The limit protects the readers of a study, not the servers of the service",
         "The limit is only advice, so keeping to it proves nothing about the program"], 0,
        "Which question does a rate limit answer?",
        "A rate limit protects the service from load. Whether posts may be stored, shared or published is a matter of "
        "the terms, of the authors' expectations and of possible harm.",
        topic="collecting", level=2),
    out("""
feed = [9, 8, 7, 6, 5, 4]           # post ids, newest first
page_1 = feed[0:3]
feed = [11, 10] + feed              # two new posts arrive
page_2 = feed[3:6]                  # "skip 3, take 3"
older = [p for p in feed if p < page_1[-1]][:3]
print(page_2, older)
""",
        ["[8, 7, 6] [6, 5, 4]", "[6, 5, 4] [6, 5, 4]", "[8, 7, 6] [8, 7, 6]", "[7, 6, 5] [6, 5, 4]"], 0,
        "Write down the feed after the new posts arrive, then count three places from its start.",
        "The new posts push everything two places down, so 'skip 3' returns 8 and 7 a second time. 'Older than the last "
        "id I saw' does not depend on positions and goes on with 6.",
        diagram="""
position   0  1  2 | 3  4  5 | 6  7
before     9  8  7 | 6  5  4 |
after     11 10  9 | 8  7  6 | 5  4
                     ^  ^ fetched twice
""",
        topic="collecting", level=3),
    mcq("A program reads a feed of 500 posts, newest first, by position: first posts 1 to 50, then 51 to 100. Between the two requests, "
        "two of the newest posts are deleted. What happens?",
        ["Two posts move up into places already read and are missed, with no error",
         "Two posts move down into places not yet read and are fetched a second time",
         "The second request fails with an error, so the program knows of the change",
         "The second request returns 48 posts, so the program can see that two are gone"], 0,
        "Where are the old posts number 51 and 52 after the deletion?",
        "Old 51 and 52 now sit at 49 and 50, which the program believes it has read. The second request returns 50 posts "
        "as usual, so nothing looks wrong. New posts cause the opposite: repeats.",
        topic="collecting", level=3),
    out("""
CAP = 100        # the search never returns more than this
found = {"09h": 40, "10h": 100, "11h": 100, "12h": 85}
full = [h for h, n in found.items() if n == CAP]
print(sum(found.values()), full)
""",
        ["325 ['10h', '11h']", "325 ['09h', '12h']", "125 ['10h', '11h']", "400 ['10h', '11h']"], 0,
        "The list holds the hours in which the result reached the maximum.",
        "The posts add up to 325, but in two hours the search was full, so the true total is 325 or more. The chart "
        "would show a flat top exactly where the most happened. Splitting those hours into shorter searches helps.",
        question="A search is run once for each hour. What does this print?",
        topic="collecting", level=3),
    mcq("A collection of 10,000 pages stops at page 7,000 when the network fails. Pages may be fetched twice after a "
        "restart. Which design makes a restart both safe and cheap?",
        ["Save posts under their id, and save the cursor after each stored page",
         "Save the cursor before each page is stored, and add posts to a list file",
         "Keep all posts in memory, and write them out when the last page arrives",
         "Start from the first page each time, and add all the posts to a list file"], 0,
        "What if the failure comes between the two writes? Try it for each design.",
        "If the failure comes after the posts are stored but before the cursor is, one page is fetched again and the "
        "same ids are overwritten: no harm. Saving the cursor first can skip a page that was never stored.",
        diagram="""
store page, then cursor:   crash between -> page repeated
                           same ids overwrite -> fine
cursor, then store page:   crash between -> page lost
""",
        analogy="The same as acknowledging a queue message only after an idempotent write.",
        topic="collecting", level=4),
    # ---- who-is-missing
    mcq("A city wants to know what its residents think of a new bus route, and reads posts about it on one app. What is the "
        "population here, the people the question is about?",
        ["Everyone who lives in the city, online or not",
         "Everyone in the city who has an account on the app",
         "Everyone who wrote a post about the bus route",
         "Everyone who read a post about the bus route"], 0,
        "Whose opinion does the city want to know?",
        "The question is about residents. The people who posted are only the part that was observed, and an older person "
        "without a phone who takes the bus daily is in the population but not in the data.",
        diagram="""
residents  [==============================]  population
on the app [================]
posted     [==]                              observed
""",
        topic="who-is-missing", level=1),
    tf("Collecting ten times more posts from the same app brings in the people who do not use it.", False,
       "Where would the posts of non-users come from?",
       "More of the same source gives more of the same people. To hear from non-users you need another source, such as "
       "a survey by phone or at the door.",
       analogy="Asking more passengers on the train does not tell you about those who go by car.",
       topic="who-is-missing", level=1),
    out("""
town = {"under 30": 40, "30 to 59": 40, "60 and over": 20}
app = {"under 30": 70, "30 to 59": 25, "60 and over": 5}
gap = {age: app[age] - town[age] for age in town}
print(min(gap.values()), max(gap, key=gap.get))
""",
        ["-15 under 30", "-15 60 and over", "30 under 30", "5 60 and over"], 0,
        "Subtract the town's percentage from the app's percentage for each age group.",
        "The gaps are +30, -15 and -15 points. Young people are over-represented on this app, and both older groups are "
        "under-represented, so an average over the app's users leans towards the young.",
        question="For each age group, `town` gives its percentage of the town's people and `app` its percentage of an app's "
                 "users. What does this print?",
        topic="who-is-missing", level=1),
    fill("A town has 5,000 adults. 2,000 of them have an account on an app, and 300 of those wrote about the town's "
         "new park. The share of all adults who wrote about it is ____ percent (a whole number).", "6",
         "Which of the three numbers is 'all adults'?",
         "300 / 5,000 = 6%. The figure of 15% (300 / 2,000) describes account holders. Either way most adults were not "
         "heard.",
         diagram="""
adults   5,000
account  2,000   40% of adults
wrote      300   15% of accounts = 6% of adults
""",
         topic="who-is-missing", level=2),
    mcq("A team collects all posts with the tag #SaveOurLake to learn what people think of a plan to build on the lake. "
        "What is the main weakness of this choice?",
        ["The tag is a slogan of one side, so other views are mostly missed",
         "The tag is written as one word, so a program cannot search for it",
         "The tag is used by many people, so there is too much data to read",
         "The tag is public, so people will avoid giving any opinion with it"], 0,
        "Who would put these words under a post, and who would not?",
        "A search word is also a filter on people. Supporters of the plan, and people who just write 'the lake', do not "
        "use this tag. Neutral words and the tags of both sides give a wider picture.",
        topic="who-is-missing", level=2),
    out("""
posts = {"city": 800, "village": 200}
with_place = {"city": 72, "village": 8}   # location switched on
true_share = 100 * posts["village"] // sum(posts.values())
seen_share = 100 * with_place["village"] // sum(with_place.values())
print(true_share, seen_share)
""",
        ["20 10", "20 4", "25 11", "20 20"], 0,
        "Find the villages' share twice: among all posts and among posts with a place.",
        "Villages wrote 20% of the posts, but only 10% of the posts that carry a place, because 9% of city posts and 4% of "
        "village posts had it switched on. A map of the posts with a place shows who shares a location.",
        question="Only posts with a place can be put on a map. What does this print?",
        topic="who-is-missing", level=3),
    mcq("A study of a multilingual city keeps only posts that a language detector marks as English with high confidence. "
        "Many people there mix two languages in one sentence. What does the filter do to the results?",
        ["People who mix languages lose more posts, so their views count for less",
         "All groups lose the same share of posts, so only the total gets smaller",
         "The detector makes random errors, so they cancel out in a large dataset",
         "The mixed posts are still counted, so only the reading of them is harder"], 0,
        "Whose posts get a low confidence, and do these people hold average views?",
        "The loss falls on one group, so it does not cancel out, whatever the size of the data. Compare who is in the "
        "data before and after a filter, and read a sample of what was thrown away.",
        topic="who-is-missing", level=3),
    out("""
import math
truth = 0.40                    # support among all adults
app_support = 0.60              # support among the app's users
# survey: 400 adults drawn at random, 95% margin of error
margin = 1.96 * math.sqrt(truth * (1 - truth) / 400)
print(margin < 0.06, app_support - truth > 3 * margin)
""",
        ["True True", "True False", "False True", "False False"], 0,
        "The square root of 0.24 / 400 is a little under 0.025.",
        "The margin is about 0.048. The app is off by 0.20, more than four times as much, and ten million posts would not "
        "change that. Size shrinks random error; it leaves the error from who is in the data untouched.",
        diagram="""
support   40%          60%
           |            |
survey  |--+--|         |      400 people, centred right
app                     |      10 million posts, wrong place
""",
        topic="who-is-missing", level=3),
    mcq("To study harassment, a team takes accounts that are active today and looks back two years. Accounts that were "
        "attacked post as often as the others, so the team concludes that attacks do not silence people. What is the main "
        "flaw?",
        ["People who gave up their accounts after an attack are not in the data",
         "People who are active today post less than they did two years before",
         "People who were attacked are fewer, so their average can't be worked out",
         "People who attack others are in the data, so they raise both averages"], 0,
        "How did an account get into this sample in the first place?",
        "The sample was chosen by the very outcome under study: still being active. The people who were silenced are gone. "
        "Take the accounts as they were two years ago, and follow them forward.",
        analogy="Judging the safety of a road by asking only the drivers who arrived.",
        topic="who-is-missing", level=4),
    out("""
support = {"young": 0.80, "old": 0.40}     # the same in both years
mix = {2022: {"young": 0.5, "old": 0.5},
       2024: {"young": 0.8, "old": 0.2}}
for year, share in mix.items():
    print(year, round(sum(share[g] * support[g] for g in share), 2))
""",
        ["2022 0.6\n2024 0.72", "2022 0.6\n2024 0.6", "2022 0.6\n2024 0.64", "2022 0.6\n2024 0.8"], 0,
        "Weight each group's support by its share of the users in that year.",
        "2022: 0.5 x 0.8 + 0.5 x 0.4 = 0.60. 2024: 0.8 x 0.8 + 0.2 x 0.4 = 0.72. Nobody changed their mind: the app has "
        "more young users. Check the results within each group before you report a change in opinion.",
        question="Each year's figure is the support among all users of an app. What does this print?",
        topic="who-is-missing", level=3),
    # ---- silence
    tf("On most social platforms, a small share of the users writes a large share of the posts.", True,
       "Think of a group chat with 50 members. Who writes?",
       "Activity is very uneven nearly everywhere: a few write a lot, many write now and then, and many only read. So "
       "'the posts' mostly show the active few.",
       topic="silence", level=1),
    out("""
posts = [50, 30, 10, 5, 3, 1, 1, 0, 0, 0]   # one per member
top_two = sorted(posts, reverse=True)[:2]
print(sum(posts), sum(top_two))
""",
        ["100 80", "100 50", "10 80", "100 2"], 0,
        "Add up all the posts, then only those of the two busiest members.",
        "Two of ten members, 20%, wrote 80 of the 100 posts. The three members with a 0 do not appear in a file of posts "
        "at all.",
        diagram="""
one # is 2 posts
member 1       #########################
member 2       ###############
member 3       #####
members 4-7    #####   (together)
members 8-10   (nothing)
""",
        topic="silence", level=1),
    mcq("In studies of online groups, who is called a lurker?",
        ["A member who reads what others write and rarely or never posts",
         "A member who posts under several names to look like a crowd",
         "A member who writes most of the posts and answers everyone",
         "A member who was removed for breaking the rules of the group"], 0,
        "Think of someone who stands at the edge of a room and listens.",
        "Lurkers read and stay quiet. They are often the majority of a group, and the data of posts says nothing about "
        "them. The word is a term, not an insult.",
        topic="silence", level=1),
    out("""
from statistics import median
posts = [0, 0, 0, 1, 2, 4, 63]       # one number per member
mean = sum(posts) / len(posts)
print(mean, median(posts))
""",
        ["10.0 1", "10.0 0", "17.5 3", "1.0 10"], 0,
        "The seven numbers add up to 70, and they are already sorted.",
        "The mean is 70 / 7 = 10, although six of the seven members wrote 4 posts or fewer. The median, the fourth value, "
        "is 1. Leaving out the silent members would give 17.5 and 3.",
        topic="silence", level=2),
    mcq("A phone has many 5-star and many 1-star reviews, but few in between. A random survey of buyers finds that most "
        "are fairly satisfied. What explains the difference best?",
        ["Buyers with strong feelings are more likely than others to write",
         "Buyers in the survey are more likely to hide their real opinion",
         "Buyers with average feelings find that sites reject their reviews",
         "Buyers change their mind between the review and the survey call"], 0,
        "What would make you take ten minutes to write a review?",
        "Delight and anger move people to write; 'it is fine' rarely does. The reviews are honest, but the writers chose "
        "themselves, while the survey chose its people.",
        topic="silence", level=2),
    mcq("A housing society posts a plan in its group of 400 members: 'Reply if you object.' Three people reply. What do "
        "the other 397 tell you?",
        ["Little: they may agree, disagree quietly or not have seen it",
         "A lot: a member who does not object to a plan agrees with it",
         "A lot: members who object to a plan always answer such a post",
         "Nothing is unclear: 397 members have voted for this plan"], 0,
        "List three reasons why you yourself have not answered a message.",
        "Silence has many causes. It helps to know how many saw the message, to ask for a yes as well as a no, and to "
        "offer a way to answer in private.",
        topic="silence", level=2),
    fill("A forum has 1,200 members. 90 percent of them wrote nothing this year. The other members wrote 3,600 posts. A "
         "member who did write wrote ____ posts on average (a whole number).", "30",
         "First find how many members wrote at all.",
         "10% of 1,200 is 120 writers, and 3,600 / 120 = 30. Dividing by all members gives 3. Both are right for their "
         "own group, so say which group you mean.",
         topic="silence", level=2),
    out("""
happy, unhappy = 800, 200             # customers
reviews_happy = happy // 40           # 1 in 40 writes
reviews_unhappy = unhappy // 5        # 1 in 5 writes
total = reviews_happy + reviews_unhappy
print(total, 100 * unhappy // (happy + unhappy),
      100 * reviews_unhappy // total)
""",
        ["60 20 66", "60 20 20", "60 20 33", "60 25 66"], 0,
        "Count the reviews from each side before you work out the last share.",
        "20 happy and 40 unhappy reviews: two thirds of the reviews are bad, though 20% of the customers are unhappy. A gap in "
        "the chance of writing is enough to turn a minority into a majority.",
        diagram="""
customers   happy 800            unhappy 200    20%
               | 1 in 40            | 1 in 5
reviews     happy 20             unhappy 40     66%
""",
        topic="silence", level=3),
    mcq("A forum starts to show members' real names. In the next month, posts that ask about debt fall by half. Which "
        "reading is best supported?",
        ["People may be less willing to ask in public, so need may not have fallen",
         "People may have paid off their debts, so the need has fallen by one half",
         "People may write longer posts now, so the need is met with fewer of them",
         "People may trust real names more, so they find the answers without asking"], 0,
        "What changed on the forum at the same moment, and how would it feel to a person with debts?",
        "The rule changed what it costs to speak, not the debts. Traces measure the need and the willingness to show it "
        "together. A private channel or a survey could help to separate the two.",
        topic="silence", level=3),
    out("""
members, support, oppose = 1000, 140, 60
silent = members - support - oppose
lowest = support / members
highest = (support + silent) / members
print(silent, lowest, highest)
""",
        ["800 0.14 0.94", "800 0.7 0.94", "800 0.14 0.8", "200 0.14 0.34"], 0,
        "What if every silent member opposes the plan? What if every one supports it?",
        "Among those who spoke, 70% support the plan. For all members the data alone allows anything from 14% to 94%. Any "
        "narrower claim rests on an assumption about the 800 silent members, and that assumption should be stated.",
        question="140 members of a group support a plan in public, 60 oppose it, and the rest say nothing. "
                 "What does this print?",
        diagram="""
0%      14%                                94%    100%
|-------|===================================|-----|
support   silent members: could be either    oppose
""",
        topic="silence", level=3),
    mcq("To hear from silent members, a team sends a survey to 5,000 of them, chosen at random. 4% answer, and most of these "
        "say they are content. Which next step would best test whether silent members in general are content?",
        ["Pick 150 non-responders at random, and follow up until nearly all answer",
         "Send the same survey to 50,000 more members, to get ten times more answers",
         "Weight the answers by age and sex, so that they match all silent members",
         "Ask the people who answered once more, to see if their views are stable"], 0,
        "Which people does the team know nothing about, and which step reaches them?",
        "Choosing to answer is self-selection again. More answers from willing people keep that bias, and weighting assumes "
        "that within an age group the willing think like the rest. A small random group of non-responders, asked by phone "
        "or in person until nearly all have answered, shows whether the 96% differ.",
        topic="silence", level=4),
    # ---- unit
    mcq("A report wants to say: 'The average member wrote three posts last week.' The data has one row per post. Which "
        "table do you need before you can take this average?",
        ["A table with one row per member and the number of posts by each",
         "A table with one row per post and the number of words in each",
         "A table with one row per thread and the number of replies in each",
         "A table with one row per day and the number of posts written on it"], 0,
        "What does the word after 'average' tell you?",
        "The claim is about members, so the member is the unit of analysis: the thing you count and average. Remember to "
        "add rows for members with zero posts.",
        analogy="In SQL terms: GROUP BY the thing that your sentence is about.",
        topic="unit", level=1),
    tf("In a table with one row per post, a single person can fill many of the rows.", True,
       "What does one row stand for here?",
       "Each row is a post, so a busy author has many rows. Counting rows then gives that author many votes.",
       topic="unit", level=1),
    out("""
posts = [("asha", "against"), ("asha", "against"),
         ("asha", "against"), ("bo", "for"), ("cy", "for")]
by_post = sum(v == "against" for _, v in posts) / len(posts)
people = dict(posts)               # one view per person
by_person = (sum(v == "against" for v in people.values())
             / len(people))
print(round(by_post, 2), round(by_person, 2))
""",
        ["0.6 0.33", "0.33 0.6", "0.6 0.6", "0.6 0.5"], 0,
        "How many posts are against? How many different people are?",
        "3 of 5 posts are against, but only 1 of 3 people is. The majority changes with the unit. Neither number is "
        "wrong: one is about posts, the other about people who posted.",
        diagram="""
            against   for
by post     A A A     B C     3 : 2
by person   A         B C     1 : 2
""",
        topic="unit", level=2),
    mcq("An analyst finds that 60% of the posts about a new road are against it. The headline becomes: '60% of residents "
        "are against the new road.' What went wrong?",
        ["A share of posts was turned into a share of people",
         "A share of a sample was rounded to a whole number",
         "A share was given where a plain count is required",
         "A share of the past was used to describe the future"], 0,
        "Compare what each sentence counts.",
        "The unit moved twice: from posts to the people who wrote them, and from those people to all residents. Both "
        "steps need evidence of their own. '60% of the posts we collected' would be honest.",
        topic="unit", level=2),
    fill("A group has 6 members. One wrote 14 posts and each of the other five wrote 2. The mean number of posts per "
         "member is ____ (a whole number).", "4",
         "Count all the posts first.",
         "(14 + 5 x 2) / 6 = 24 / 6 = 4. No member wrote 4 posts: one wrote far more and five wrote 2. A mean per person "
         "can describe nobody.",
         topic="unit", level=2),
    out("""
threads = [1, 1, 1, 9]          # posts in each thread
per_thread = sum(threads) / len(threads)
per_post = sum(n * n for n in threads) / sum(threads)
print(per_thread, per_post)
""",
        ["3.0 7.0", "3.0 3.0", "3.0 9.0", "7.0 3.0"], 0,
        "For the second number, let each post report the size of its own thread, and average the 12 reports.",
        "The average thread has 12 / 4 = 3 posts. But nine posts sit in a thread of 9 and three in a thread of 1: "
        "(81 + 3) / 12 = 7. If you draw posts at random, you land mostly in the long threads.",
        analogy="The average bus may be half empty while the average passenger rides in a full one.",
        topic="unit", level=3),
    mcq("A test compares two topics using 10,000 posts by only 50 authors. Each author writes much the same thing again and "
        "again, but the test treats every post as independent. What is the likely effect?",
        ["The result looks more certain than it is, as it rests on only 50 people",
         "The result looks less certain than it is, as 50 authors is a small number",
         "The result is as certain as it looks, as 10,000 posts is a large number",
         "The result can't be computed, as authors have unequal numbers of posts"], 0,
        "How much new information does the 200th post by the same person add?",
        "The posts cluster by author, so the real amount of evidence is closer to 50 people than to 10,000 votes. Average "
        "per author first, or use a method that knows about the clusters.",
        topic="unit", level=3),
    tf("Cities with more posts about running have healthier residents. This shows that the people who post about running are "
       "the healthier ones.", False,
       "Which unit was measured, and which unit is the conclusion about?",
       "The data compares cities. The healthy residents may be other people, for example because richer cities have both "
       "more parks and better clinics. Going from groups to persons like this is called the ecological fallacy.",
       topic="unit", level=3),
    out("""
before = {"kind": (80, 4), "harsh": (40, 20)}    # posts, rude posts
after = {"kind": (80, 4), "harsh": (10, 5)}
for month in (before, after):
    posts = sum(p for p, _ in month.values())
    rude = sum(r for _, r in month.values())
    print(round(100 * rude / posts))
""",
        ["20\n10", "20\n20", "28\n28", "24\n9"], 0,
        "Add up the posts and the rude posts for each month. Then look at the rate inside each group.",
        "24 / 120 = 20%, then 9 / 90 = 10%. Yet kind members stay at 5% and harsh members at 50%. The rate per post halved "
        "because harsh members wrote less, not because anyone became more polite. Following members, not posts, shows it.",
        question="Two groups of members, before and after a new rule. What does this print?",
        topic="unit", level=3),
    mcq("A politeness reminder is given to 10 whole discussion groups, drawn at random from 20. Of 20,000 posts in these groups "
        "6% are rude, against 14% of 20,000 posts in the other 10. An analyst tests the 40,000 posts and calls the effect "
        "certain. But one very busy group without the reminder has 20% rude posts, and each of the other 19 groups has about "
        "6%. What should the analyst do?",
        ["Compare the 10 group rates with the other 10, as one group makes the gap",
         "Keep the result, as chance can't make such a gap among 40,000 posts",
         "Collect more posts from the same 20 groups, to make the result firmer",
         "Compare the rates of single authors, as it is authors who write rudely"], 0,
        "What was drawn at random, and how many of those units differ from the rest?",
        "Groups were drawn, so the evidence is 10 rates against 10, and only one of the 20 stands out. Had the draw put that "
        "group on the other side, the reminder would seem to cause rudeness. More posts from the same groups, or a count by "
        "author, still let that one group speak many times.",
        diagram="""
group rates    with reminder       without
about 6%       o o o o o o o o o o   o o o o o o o o o
20%                                  O  (12,000 posts)
all posts      6%                  14%
""",
        topic="unit", level=4),
    # ---- cleaning
    tf("A repost by another user and a second stored copy of one post are the same thing for an analysis.", False,
       "In which of the two cases did somebody do something?",
       "A repost is a new action by another person and shows spreading. A second stored copy is an accident of the "
       "collection and shows nothing. Remove the copy; decide about reposts from your question.",
       topic="cleaning", level=1),
    out("""
rows = [(101, "good morning"), (102, "good morning"),
        (101, "good morning"), (103, "bus is late")]
ids = {post_id for post_id, _ in rows}
texts = {text for _, text in rows}
print(len(rows), len(ids), len(texts))
""",
        ["4 3 2", "4 2 3", "4 3 3", "3 3 2"], 0,
        "Count the rows, then the different ids, then the different texts.",
        "Post 101 was stored twice, so there are three posts. Two different posts say 'good morning': the same words, "
        "written twice. Cleaning by text alone would lose one of them.",
        diagram="""
101 good morning  --+ same id: one post, stored twice
101 good morning  --+
102 good morning      same words, another post
103 bus is late
""",
        topic="cleaning", level=1),
    mcq("A collector was restarted and fetched the same evening twice. The chart now shows twice as many posts for that "
        "evening. Which repair is right?",
        ["Keep only one row for each post id", "Keep one row for each author name",
         "Keep one row for each different text", "Divide the counts of all days by two"], 0,
        "What is the same for two copies of one post, and different for two posts?",
        "The post id names one post. One row per author would drop a person's other posts, one per text would drop equal "
        "words by different people, and halving every day would spoil the days that were right.",
        topic="cleaning", level=1),
    out("""
from datetime import datetime, timedelta, timezone
india = timezone(timedelta(hours=5, minutes=30))
post = datetime(2024, 3, 5, 20, 30, tzinfo=timezone.utc)
local = post.astimezone(india)
print(local.strftime("%d March, %H:%M"))
""",
        ["06 March, 02:00", "05 March, 15:00", "05 March, 20:30", "06 March, 01:30"], 0,
        "India is 5 hours 30 minutes ahead of UTC.",
        "20:30 + 5:30 = 26:00, which is 02:00 on the next day. Even the date changes, so counts per day depend on the zone "
        "that you choose. State the zone next to every chart.",
        topic="cleaning", level=2),
    mcq("A cleaning rule deletes every post whose text also appears in a post by another account. On a festival day it "
        "removes far more than usual. What is probably being lost?",
        ["Short greetings that many different people wrote themselves",
         "Long reports that several newspapers wrote at the same time",
         "Posts that the collector had stored twice under the same id",
         "Posts by automated accounts that send a different text each time"], 0,
        "What do thousands of people write on such a day, in the same few words?",
        "Short common phrases repeat without any copying. A safer rule asks for a minimum length, or looks at how the "
        "accounts behave, and is checked by reading a sample of what it removes.",
        topic="cleaning", level=2),
    out("""
# posts in one day: (all posts, posts about rain)
people = (120, 12)
automated = (380, 380)            # hourly weather reports
all_posts = people[0] + automated[0]
rain = people[1] + automated[1]
print(100 * rain // all_posts, 100 * people[1] // people[0])
""",
        ["78 10", "78 100", "10 78", "76 10"], 0,
        "Work out the share about rain in all the posts, then in the posts by people.",
        "392 of 500 posts (78%) are about rain, but only 12 of 120 by people (10%). Weather accounts are useful and honest; "
        "they just do not show what people talk about. Label them and report both numbers.",
        topic="cleaning", level=2),
    out("""
from datetime import datetime
sent = {"post": "2024-01-01T10:00+05:30",
        "reply": "2024-01-01T05:00+00:00"}
by_text = sorted(sent, key=sent.get)
by_time = sorted(sent, key=lambda k: datetime.fromisoformat(sent[k]))
print(by_text[0], by_time[0])
""",
        ["reply post", "post post", "post reply", "reply reply"], 0,
        "Turn both times into UTC. Which came first? Then compare the two strings letter by letter.",
        "10:00+05:30 is 04:30 UTC, so the post comes half an hour before the reply. As strings, '05:00' sorts before "
        "'10:00', and the reply seems to come first. An answer that is older than its question is a sign of mixed zones.",
        question="The first name of each order is printed. What does this print?",
        topic="cleaning", level=3),
    mcq("All posts of one week are fetched once, on Sunday night. An analyst compares their likes and finds that Monday's "
        "posts did much better than Sunday's. What should be done first?",
        ["Compare likes at the same age, such as 24 hours after each post",
         "Compare likes per word, as posts at weekends are often shorter",
         "Compare the medians, as a few posts have a huge number of likes",
         "Compare only posts with at least one like, to remove empty rows"], 0,
        "How long had each post been online when it was counted?",
        "Monday's posts had six days to collect likes and Sunday's a few hours. The counts belong to different ages. Note "
        "the time of the fetch in every row, and read each post again at a fixed age.",
        diagram="""
Mon |=================================| fetch: 6 days
Wed           |=======================| fetch: 4 days
Sun                                 |=| fetch: hours
""",
        topic="cleaning", level=3),
    mcq("A team shares the ids of 50,000 posts it studied. A year later another team fetches the same ids and gets 70% of the "
        "posts, all unedited. With the same method it finds a much smaller share of angry posts. What is the best explanation?",
        ["Angry posts were removed more often than calm ones during the year",
         "Angry posts and calm ones were removed at random, at the same rate",
         "Angry posts are rarer in any smaller set, whatever was removed from it",
         "Angry posts lose their tone with time, so the method now finds fewer"], 0,
        "The method and the wording are the same. So what must differ between the two sets of posts?",
        "Only the set of posts has changed, and a random loss from 50,000 posts would leave the share almost as it was. "
        "Deletions are often not random: regretted or rule-breaking posts may go first. If the first team kept totals by tone, "
        "the two can be compared without bringing back what authors deleted.",
        topic="cleaning", level=3),
    out("""
from collections import Counter
rows = [("a", "x"), ("a", "x"), ("b", "y"), ("b", "z")]
def unique(r):
    return list(dict.fromkeys(r))
def active(r):                    # authors with 2 or more rows
    n = Counter(author for author, _ in r)
    return [row for row in r if n[row[0]] >= 2]
print(len(unique(active(rows))), len(active(unique(rows))))
""",
        ["3 2", "3 3", "2 3", "2 2"], 0,
        "Follow author 'a' through both orders.",
        "Active first: 'a' has two rows and passes, then the copy is removed: 3 rows. Unique first: 'a' has one row left "
        "and is dropped: 2 rows. The same steps in another order give other data, so repair collection errors first and "
        "write the order down.",
        diagram="""
active -> unique :  a a b b -> a b b     3
unique -> active :  a b b   -> b b       2
""",
        topic="cleaning", level=4),
    mcq("To remove automated accounts, a team drops everyone who posts more than 50 times a day. During a flood this also "
        "removes volunteers who pass on calls for help. What is the best way to handle the rule?",
        ["Read a sample of what it drops, and give the results with and without it",
         "Raise the limit until no volunteer is dropped, and leave out the earlier limit",
         "Keep the limit, as the same rule for all accounts treats all of them fairly",
         "Drop the rule, as a rule that makes a single mistake can't be used at all"], 0,
        "Every limit makes errors. How can a reader see how much they matter?",
        "A sample shows whom the rule hits, and two sets of results show whether the finding depends on it. Tuning the limit "
        "in silence hides a choice. An equal rule still falls unequally on people who behave unusually for a good reason.",
        topic="cleaning", level=3),
    # ---- consent
    tf("When a post is open for anyone to read, its author has agreed to every later use of it.", False,
       "What exactly does 'open for anyone to read' settle?",
       "Public describes who can read the post. Agreement is about a particular use, and nobody asked the author about "
       "yours.",
       analogy="A conversation on a train can be overheard. That is not permission to record and publish it.",
       topic="consent", level=1),
    mcq("A woman describes her illness in an open forum for patients. A newspaper prints her post. She is upset, although "
        "the forum was public. Which reason explains this best?",
        ["She wrote for fellow patients, not for the readers of a newspaper",
         "She believed that a post in a forum can't be copied by anyone",
         "She wanted to be paid by the newspaper for the text that she wrote",
         "She thought that a newspaper has fewer readers than the forum has"], 0,
        "For whom did she think she was writing?",
        "People choose their words for an audience and a setting. The same text in another setting can expose them to "
        "family or an employer. Careful researchers ask what the author would expect, not only what is visible.",
        topic="consent", level=1),
    mcq("What makes a person's consent to a study real?",
        ["The person knows the planned use and is free to refuse it",
         "The person has not complained since the study was printed",
         "The person has an open account with a large number of readers",
         "The person was told about the study after it had come to an end"], 0,
        "Think about when the person hears of it, and what choice is left.",
        "Consent needs information before the use and a free choice. Not complaining may mean not knowing, and an open "
        "account is about visibility.",
        topic="consent", level=1),
    out("""
post = {"name": "asha_91", "route": "12B", "hour": 8,
        "text": "so full again, late for my clinic visit"}
needed = {"route", "hour"}
stored = {k: v for k, v in post.items() if k in needed}
print(stored)
""",
        ["{'route': '12B', 'hour': 8}", "{'name': 'asha_91', 'route': '12B'}",
         "{'route', 'hour'}", "{'name': 'asha_91', 'text': 'so full again'}"], 0,
        "Which keys pass the test in the last part of the comprehension?",
        "To learn when each bus route is full, the route and the hour are enough. The text would also have stored a clinic "
        "visit. Data that was never kept cannot leak or be misused.",
        question="A study asks when each bus route is crowded. What does this print?",
        topic="consent", level=2),
    mcq("A researcher wants to study a closed support group for people who have lost a child. Which first step shows the "
        "most respect?",
        ["Explain the study to those who run the group, and then ask the members",
         "Join under an invented story, so that nobody changes what they write",
         "Join without a word, and tell the members once the study is printed",
         "Ask one friendly member to copy the posts, and leave out the names"], 0,
        "Why is this group closed?",
        "People in a closed group rely on it being closed. Asking first gives them a choice, and a 'no' has to be "
        "accepted. The other ways take the choice from them, and a later discovery may destroy the group.",
        topic="consent", level=2),
    tf("A service does not report when authors delete their posts. A team that has promised to drop deleted posts must "
       "therefore check from time to time whether its stored posts still exist.", True,
       "How would the team learn that a post is gone?",
       "A stored copy knows nothing about the original. Without a regular check the promise would be broken without anyone "
       "noticing. Totals that single out nobody can usually stay.",
       topic="consent", level=2),
    mcq("A study counts topics in 2 million public posts, so asking every author is not practical. Which plan is most "
        "careful?",
        ["Weigh the risks, publish only totals, and have the plan reviewed by outsiders",
         "Treat every author who does not write to the team as somebody who agrees",
         "Ask 300 of the authors, and take their answer as the answer of all of them",
         "Collect now, and think about the risks once an author has made a complaint"], 0,
        "If consent is missing, what else can protect the authors?",
        "When people cannot be asked, protection must come from the design: low risk, few fields, results that single out "
        "nobody, and a look from outside. Neither silence nor the yes of 300 others is an author's own consent.",
        topic="consent", level=3),
    out("""
contacts = {"asha": {"bo", "cy"}, "dev": {"cy", "eli", "asha"}}
agreed = set(contacts)            # the two who said yes
listed = set().union(*contacts.values())
print(len(agreed), len(listed - agreed))
""",
        ["2 3", "2 4", "2 5", "4 2"], 0,
        "Collect all the names in the two lists, then take away the people who agreed.",
        "The lists name bo, cy, eli and asha. Asha agreed herself, so three people are in the data without being asked. "
        "Data about relations nearly always includes others: drop their names or store only counts.",
        question="Two people agreed to share their contact lists with a study. What does this print?",
        diagram="""
asha (yes) ---- bo   (not asked)
     |  \\------ cy   (not asked)
     |           |
dev  (yes) ------+
     \\--------- eli  (not asked)
""",
        topic="consent", level=3),
    fill("A setting 'share my posts with researchers' is on for all 2,000 members of an app. Only 4 percent ever change a "
         "setting, whatever it is. With the setting off at the start, ____ fewer members would be sharing (a whole "
         "number).", "1840",
         "Work out how many share under each default, then subtract.",
         "On at the start: 96% stay, 1,920 share. Off at the start: 4% switch it on, 80 share. The gap of 1,840 comes from "
         "the default, not from anyone's wishes, so a default that stays on is weak evidence of consent.",
         topic="consent", level=3),
    mcq("Users agree that a study may use the pages they like. From the likes, a model works out who is pregnant, and the team "
        "wants to add this to the data. A colleague sees no problem: the model is nearly always right, and the data stays in "
        "the team. What is the best reply?",
        ["Users agreed to share likes, not a private fact that is worked out from them",
         "That is fine: whoever shares the likes also shares what follows from them",
         "That is fine: a guess is not personal data, as no user ever wrote it down",
         "That is wrong only as long as the model still makes mistakes about some users"], 0,
        "What did the users know about when they said yes?",
        "A person can agree only to what they can foresee. An inferred fact about a person is new personal data, and may be more "
        "sensitive than anything that was shared. Accuracy does not cure this: a right guess reveals the secret, and a wrong "
        "one labels the person falsely.",
        diagram="""
agreed to:   likes  --->  [ model ]  --->  pregnant?
             shared        not foreseen    never shared
""",
        topic="consent", level=4),
    # ---- anonymity
    mcq("A table of patients has no names, but it lists age, district and job. Why may it still not be anonymous?",
        ["The three fields together may fit only one person in a district",
         "The three fields are text and numbers, which can't be protected",
         "The three fields are about health, which can never be made anonymous",
         "The three fields are wrong for some of the patients in the list"], 0,
        "What happens to the number of matching people each time a field is added?",
        "Each field is harmless alone. Put together, they can single out one person for anybody who knows these facts "
        "already. Check combinations, not only columns.",
        diagram="""
age 34         ~ many people
district N     ~ many people
baker          ~ some people
all three      ~ perhaps one
""",
        topic="anonymity", level=1),
    out("""
from collections import Counter
rows = [("20s", "north"), ("20s", "north"), ("30s", "north"),
        ("30s", "south"), ("30s", "south"), ("20s", "north")]
sizes = Counter(rows)
print([row for row, n in sizes.items() if n == 1])
""",
        ["[('30s', 'north')]", "[('20s', 'north')]", "[('30s', 'south')]", "[]"], 0,
        "Count how many rows share each pair of age and area.",
        "('20s', 'north') appears three times, ('30s', 'south') twice and ('30s', 'north') once. That one person stands "
        "alone and needs protection before the table is shared, for example by joining areas.",
        topic="anonymity", level=1),
    tf("Printing a public post word for word in a report can reveal its author, even if the name is left out.", True,
       "What can a reader do with an exact sentence?",
       "An exact sentence can often be found with a search. For sensitive subjects, describe or paraphrase the post, and "
       "check that the new wording does not lead back to it.",
       topic="anonymity", level=1),
    fill("A shared table holds only age band and district. The combinations occur 7, 4, 9 and 12 times. Every person in it "
         "shares the combination with others in a group of at least ____ people, the person included (a whole number).",
         "4",
         "The promise has to hold for the person who is protected least.",
         "The smallest group decides: 4. The table is 4-anonymous. The average, 8, would promise too much to the people in "
         "the group of 4.",
         topic="anonymity", level=2),
    out("""
from collections import Counter
rows = [("20s", "N", "nurse"), ("20s", "N", "clerk"),
        ("20s", "S", "clerk"), ("20s", "S", "clerk"),
        ("30s", "N", "clerk"), ("30s", "N", "clerk"),
        ("30s", "N", "clerk")]
print([min(Counter(r[:n] for r in rows).values())
       for n in (1, 2, 3)])
""",
        ["[3, 2, 1]", "[4, 3, 2]", "[3, 3, 3]", "[1, 2, 3]"], 0,
        "Find the smallest group by age alone, then by age and area, then by all three fields.",
        "By age: 4 and 3. With area: 2, 2 and 3. With job, the nurse is alone. A further field can split groups and never "
        "makes one larger, so ask of every column whether it is needed.",
        diagram="""
age            20s: 4                  30s: 3
+ area     N: 2        S: 2            N: 3
+ job   nurse clerk    clerk: 2        clerk: 3
          1     1
""",
        topic="anonymity", level=2),
    mcq("Before sharing posts, a team replaces each user name by a code, the same code for all posts of one user. What risk "
        "remains?",
        ["The posts under one code can be read together and may reveal the person",
         "The codes take more space than the names and may slow the analysis",
         "The posts of two users under one code may be mixed up by a reader",
         "The codes hide how many posts each user wrote, so nothing can be counted"], 0,
        "One post says little. What about three hundred by the same hand?",
        "One post names a street, another a job, a third a birthday. The stable code joins them. This is called "
        "pseudonymous data: useful for counting per person, but not anonymous. Without a need to link posts, drop the "
        "code.",
        analogy="A surrogate key in a database: it hides the natural key and still joins all the rows.",
        topic="anonymity", level=2),
    mcq("In a health table, every combination of age band and district is shared by at least 5 people. In one group, all "
        "5 have the same illness. What should the team do before it shares the table?",
        ["Widen this group, as being in it is enough to give the illness away",
         "Nothing more, as nobody can tell which of the five rows is whose",
         "Nothing more, as an illness that all five share is not a secret",
         "Remove the names of the five, as only a name can give them away"], 0,
        "What does the table say about each of the five, whichever row is theirs?",
        "The group hides which row is whose, but here all the rows say the same. Group size is not enough: the sensitive "
        "values inside each group have to differ as well. Widen the group until they do, or leave the illness out.",
        diagram="""
30s, north  | illness X
30s, north  | illness X     which row? unknown
30s, north  | illness X     which illness? X
30s, north  | illness X
30s, north  | illness X
""",
        topic="anonymity", level=3),
    mcq("A support group's page shows the number of members and their exact average age, and updates both whenever somebody "
        "joins or leaves. What should be changed to protect the members?",
        ["Round the average and update it rarely, as each change reveals one age",
         "Show the sum of all ages instead, as a sum hides more than an average",
         "Show more decimals, as a longer number is harder for readers to interpret",
         "Leave it as it is, as an average never says anything about one person"], 0,
        "What is the only difference between the page before and after one person joins?",
        "The number of members times their average is the sum of the ages, and the sum changes by exactly the age of the person "
        "who came or went. So two harmless totals can expose one member. Rounding, rare updates, or no figure at all for a "
        "small group prevent this.",
        topic="anonymity", level=3),
    mcq("Before publishing data, a team replaces each 10-digit phone number by its hash, a fixed scrambled value that can't be "
        "turned back directly. No secret key is used. What should the team change?",
        ["Use random codes instead, as hashes of all possible numbers can be compared",
         "Hash each hash a second time, as a double hash can't be matched to a number",
         "Remove the names as well, as hashes are safe once no name stands beside them",
         "Change nothing, as a value that can't be turned back is always anonymous"], 0,
        "How many different phone numbers are there, and how fast is a computer?",
        "There are at most 10 billion such numbers, few enough for a computer to go through, and hashing twice changes little. "
        "Scrambling protects only when the inputs can't be listed. Random codes, with the link table kept apart or destroyed, "
        "have no such weakness. If nobody needs to link rows, leave the column out.",
        topic="anonymity", level=4),
    out("""
groups = {("city", "20s"): 40, ("city", "60s"): 12,
          ("village", "20s"): 6, ("village", "60s"): 4}
kept = {g: n for g, n in groups.items() if n >= 10}
lost = sum(groups.values()) - sum(kept.values())
print(lost, sorted({place for place, _ in kept}))
""",
        ["10 ['city']", "4 ['city', 'village']", "10 ['city', 'village']", "2 ['city']"], 0,
        "Which groups reach 10, and how many people are in the others?",
        "Only 10 of 62 people are removed, yet they are all the villagers. Dropping small groups protects them and makes "
        "them invisible. One wider group for the village, all ages together, has 10 people and could stay. The "
        "description should say what was dropped.",
        question="To protect people, all groups under 10 are removed. What does this print?",
        topic="anonymity", level=3),
    mcq("A clinic has published a table without names. A library plans to publish one too, and some people are in both. In each "
        "table alone, every combination of fields is shared by at least 10 people. What should the library do first?",
        ["Check the tables together, as two groups may share only a single person",
         "Check that its groups are not smaller than those in the clinic's table",
         "Publish the table, as two groups of 10 protect a person like a group of 20",
         "Publish the table, as each publisher has to protect only its own data"], 0,
        "Draw two circles with ten people each. How small can the part in the middle be?",
        "Protection was checked for each table alone, but the two groups that fit a person can overlap in that person only. Then "
        "the tables together say more than either was meant to. Fewer fields or wider bands in the new table reduce the risk, "
        "and later releases by others remain a reason for caution.",
        diagram="""
clinic group (10+)      library group (10+)
[ o o o o o o o o o ( X ) o o o o o o o o o ]
                      ^
              in both: one person
""",
        topic="anonymity", level=4),
    # ---- harm
    mcq("A team publishes a map of the districts with the most posts about drug use. It contains no names. Who could be "
        "harmed by it?",
        ["People who live in those districts and are then judged by the map",
         "Only the people whose posts were read, as nobody else is in it",
         "Only the team, as readers may find that a district is missing",
         "Nobody at all, as a map of districts does not show any person"], 0,
        "What might an employer or a landlord think when reading an address?",
        "A result about a group sticks to all its members, including those who never wrote a post. The map may also show "
        "where people write openly rather than where drugs are used.",
        topic="harm", level=1),
    tf("A study that names no person can't harm anyone.", False,
       "Think of a published result about one whole village.",
       "Groups can be shamed, feared or treated worse because of a result. Leaving out names protects against one kind of "
       "harm only.",
       topic="harm", level=1),
    mcq("Four studies of public posts are planned. Which one needs the most care to protect the people in it?",
        ["Posts by teenagers who write about hurting themselves",
         "Posts by restaurants that write about their new dishes",
         "Posts by sports clubs that write about their match results",
         "Posts by city offices that write about closed roads"], 0,
        "Who could be hurt the most if a post were traced back to its writer?",
        "Young people in distress are vulnerable, and being exposed could do serious damage. The other three are "
        "organisations that speak in public on purpose.",
        topic="harm", level=1),
    out("""
# harmless posts: (flagged by mistake, all harmless posts)
dialect = {"A": (5, 100), "B": (24, 120)}
wrong = sum(f for f, _ in dialect.values())
total = sum(n for _, n in dialect.values())
print(100 * wrong // total,
      [100 * f // n for f, n in dialect.values()])
""",
        ["13 [5, 20]", "13 [13, 13]", "25 [5, 20]", "13 [5, 24]"], 0,
        "Work out the rate over all posts, then the rate for each dialect.",
        "29 of 220 is 13% overall, but 5% for dialect A and 20% for dialect B. Speakers of B are silenced four times as "
        "often, and the single overall figure hides it.",
        question="A filter looks for abusive posts. What does this print?",
        topic="harm", level=2),
    mcq("After a flood, a team wants to share posts from people who are cut off alone at home. Each post has an exact place "
        "and time. Relief planners outside the team need to see which areas had most need. What should be shared?",
        ["Counts per district and per day, without the exact places",
         "Exact places without names, as names are the only risk",
         "Exact places with names, as the posts are public already",
         "Nothing at all, as data on a flood can never be shared"], 0,
        "What do the planners need to know, and which details would put a person alone at risk?",
        "An exact place leads to a person who is alone. Areas and days answer the planners' question. A rescue team may "
        "need the address, and that is another purpose with its own small circle of people.",
        topic="harm", level=2),
    fill("A program looks for people in distress among 9,100 users: 100 are in distress and 9,000 are not. It marks 90 of "
         "the 100, and by mistake 4 percent of the 9,000. Of all users it marks, ____ percent are in distress (a whole "
         "number).", "20",
         "How many people are marked by mistake?",
         "4% of 9,000 is 360, so 450 are marked and 90 / 450 = 20%. Four out of five marked people would be labelled "
         "wrongly. For a rare condition a good-looking detector still needs a careful person before anyone acts.",
         diagram="""
in distress    100  -> marked   90
not          9,000  -> marked  360
                       -----------
                       marked  450   90 / 450
""",
         topic="harm", level=3),
    mcq("A team has built a model that recognises, from writing style, the members of a persecuted minority. It was made to "
        "study the community's language. What is the strongest reason not to publish the model?",
        ["Others could use it to find and target members of the community",
         "Others could use it to study the languages of other communities",
         "Others could find that it makes mistakes on some of the texts",
         "Others could ask the team to explain the model's many settings"], 0,
        "Imagine the model in the hands of someone with the worst intentions.",
        "A tool can serve a purpose its makers never wanted. When the possible harm is severe, publishing the findings "
        "without the tool, after talking with the community, is the careful choice. A more accurate model makes this risk "
        "larger, not smaller.",
        analogy="Like publishing a master key together with a study of locks.",
        topic="harm", level=3),
    out("""
posts = 10_000                    # in each district
# flagged posts, % hateful of these, % hateful of the others
checked = {"north": (1000, 30, 1), "south": (500, 80, 2)}
hateful = {d: (f * hit + (posts - f) * missed) // 100
           for d, (f, hit, missed) in checked.items()}
print(max(checked, key=lambda d: checked[d][0]), hateful)
""",
        ["north {'north': 390, 'south': 590}", "north {'north': 300, 'south': 400}",
         "south {'north': 390, 'south': 590}", "north {'north': 310, 'south': 410}"], 0,
        "Hateful posts can be among the flagged ones and among the 9,000 or 9,500 that were not flagged.",
        "North: 300 of the flagged and 90 of the others, 390. South: 400 and 190, 590. The model flags twice as many posts in "
        "the north, many of them harmless, and misses more in the south, so a map of raw flags would have blamed the wrong "
        "district. Check samples from both sides, in each district.",
        question="A model flags hateful posts in two districts. People then check random samples of the flagged posts and of the "
                 "others, which gives the percentages. What does this print?",
        topic="harm", level=4),
    # ---- documenting
    mcq("The description of a dataset has a part called 'limits': what the data can't show. Which line belongs there?",
        ["People who only read and never post do not appear in it",
         "The posts were fetched from the first to the last of March",
         "The data was collected to study complaints about buses",
         "The posts were fetched through the official interface"], 0,
        "Which line warns a reader against a wrong conclusion?",
        "The other lines tell when, why and how the data was collected. All of them are needed, but only the first one says "
        "what is missing from it.",
        diagram="""
purpose   why it was collected
method    how it was fetched
dates     when
limits    who and what is not in it
""",
        topic="documenting", level=1),
    tf("A good description of a dataset also names uses that the data is not suitable for.", True,
       "What would help a stranger who finds the data in three years?",
       "The collectors know the weak points best. A line such as 'not suitable for estimating public opinion' can prevent a "
       "wrong use that the numbers alone would never reveal.",
       analogy="Like the warnings on a medicine leaflet, which matter as much as the dose.",
       topic="documenting", level=1),
    out("""
stored = {1: 210, 2: 190, 3: 205, 6: 198, 7: 220}   # day: posts
missing = [d for d in range(1, 8) if d not in stored]
total = sum(stored.values())
print(missing, total // 7, total // len(stored))
""",
        ["[4, 5] 146 204", "[4, 5] 204 146", "[3, 4] 146 204", "[4, 5] 204 204"], 0,
        "The total is 1,023. It is divided by all seven days, and then by the days that have data.",
        "Days 4 and 5 have no rows. Dividing by 7 treats them as days without posts and gives 146; the days that worked "
        "average 204 (rounded down). Two empty days in a busy topic look like a stopped collector. A log of outages settles it.",
        topic="documenting", level=2),
    mcq("Which note would best allow another team to repeat a collection of posts about rain?",
        ["The exact search words, the first and last hour with time zone, and the settings",
         "The number of posts found, the size of the file, and the name of the computer",
         "The most important results, the best charts, and a summary in plain language",
         "The topic of the posts, the year of the collection, and thanks to the helpers"], 0,
        "Imagine that you have to start the same search yourself. What must you type in?",
        "A repeat needs the inputs: what was asked, for which time, under which settings. Counts are useful to compare "
        "afterwards. Even then the result may differ, as posts are deleted and services change.",
        topic="documenting", level=2),
    fill("A cleaning log says: 8,000 posts fetched; 1,000 second copies removed; then 20 percent of the remaining posts "
         "removed as automated. ____ posts are left (a whole number).", "5600",
         "The 20 percent is taken from what is left after the first step.",
         "8,000 - 1,000 = 7,000, and 20% of 7,000 is 1,400, so 5,600 stay. Taking 20% of 8,000 gives 5,400. A log should "
         "give the count after each step, so that nobody has to guess the base.",
         topic="documenting", level=2),
    mcq("Half way through a collection, the service begins to include replies in its search results, each marked as a reply. "
        "The team notices it a week later. What should it do?",
        ["Note the date and the change, and compare only like with like across it",
         "Start again from zero, and delete everything that was collected before",
         "Go on as before, as a larger number of posts can only improve the data",
         "Scale the earlier counts up, until both halves have equally many posts"], 0,
        "Which part of the two halves still means the same thing?",
        "Since replies are marked, the other posts can be compared across the date. Without the note, a later reader would "
        "take the jump for a wave of public interest. Scaling the halves to be equal would erase any real change as well.",
        topic="documenting", level=3),
    mcq("A team shares only the ids of the posts it studied, and each reader fetches the texts from the service, which no longer "
        "returns deleted posts. What does this choice gain, and what does it cost?",
        ["Deleted posts are not passed on, but later readers get an incomplete set",
         "Deleted posts are still passed on, but later readers must pay to read them",
         "Authors can't be found any more, but later readers can't count the posts",
         "Authors have to agree once more, but later readers get a more complete set"], 0,
        "Compare two readers: one fetches the posts this week, the other in three years.",
        "Respect for deletions and repeatable results pull in opposite directions. Many teams share ids together with the "
        "totals they computed. Ids are not anonymous: whoever fetches the post sees its author.",
        diagram="""
             deletion respected   study repeatable
full texts          no                  yes
ids only            yes                 in part
""",
        topic="documenting", level=3),
    fill("A file holds 500 insulting posts and 95 other posts. Its description says: 'All insulting posts were kept, but "
         "only 1 in 100 of the others.' Before this selection, about ____ percent of the posts were insulting (a whole "
         "number).", "5",
         "How many other posts were there before only 1 in 100 was kept?",
         "95 x 100 = 9,500 other posts, so 500 / 10,000 = 5%. In the file itself 84% are insults. Without that one sentence "
         "in the description, a user would believe that the platform is full of abuse, or train a filter to expect it.",
         topic="documenting", level=4),
    mcq("A paper says: 'We took a random sample of 5,000 posts by users.' A reader wants to know how the typical user "
        "writes. Which missing detail matters most?",
        ["Whether posts or users were drawn, as busy users weigh more among posts",
         "Whether 5,000 posts were enough, as only samples above 10,000 are random",
         "Whether the posts were read by people, as programs can't draw at random",
         "Whether the posts were sorted, as a sorted sample is not random any more"], 0,
        "Try both ways with one user who wrote 1,000 posts and ten who wrote one each.",
        "Drawing posts gives a user with 1,000 posts 1,000 chances. Drawing users first, and then a post from each, gives "
        "every user one. Both are 'random', and they answer different questions. State what was drawn, and from which list.",
        diagram="""
draw posts:   chance grows with activity   -> typical post
draw users:   equal chance for each user   -> typical user
""",
        topic="documenting", level=4),
]
