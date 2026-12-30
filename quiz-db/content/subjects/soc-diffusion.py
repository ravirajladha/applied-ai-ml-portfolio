from helpers import mcq, tf, out, fill, lesson

SUBJECT = "soc-diffusion"

TOPICS = [
    ("cascades", "Cascades and their shape"),
    ("reproduction", "The reproduction number"),
    ("thresholds", "Threshold models"),
    ("independent-cascade", "Independent-cascade models"),
    ("homophily", "Homophily, influence or shared surroundings"),
    ("seeding", "Influencers and choosing whom to seed"),
    ("reach-effect", "Reach against effect"),
    ("echo-chambers", "Echo chambers and how to measure them"),
    ("network-experiments", "Experiments on networks"),
    ("ethics", "The ethics of influence"),
]

LESSONS = {
    "cascades": lesson(
        "When people pass a post on, the shares form a tree. Its shape tells you whether one big account did the "
        "work or whether the post really travelled from person to person.",
        ["A cascade is the tree of who passed a post to whom, starting from the first person.",
         "Size is the number of people in the tree. Depth is the number of steps in the longest chain, so the first "
         "person is at depth 0.",
         "Breadth is the largest number of people found at one depth.",
         "A broadcast is wide and shallow: many people share straight from one account. Person-to-person spread is "
         "narrower and deeper. Both can have the same size.",
         "Most posts are hardly shared and a few are shared enormously, so the average size says little about a "
         "typical post."],
        example="""
Ila -> Jai -> Kim
Ila -> Lata
Ila -> Mira

depth 0: Ila    depth 1: Jai, Lata, Mira    depth 2: Kim
size 5, depth 2, breadth 3
""",
        lang="text",
        trap="Counting the people in the longest chain and calling it the depth. Depth counts the steps between "
             "them, which is one less."),
    "reproduction": lesson(
        "Will a post keep growing or fade away? One number gives the first answer: how many new sharers each sharer "
        "brings in.",
        ["The reproduction number R is the average number of new sharers that one sharer brings in.",
         "To get the next step, multiply the newest sharers by R. Above 1 each step is larger than the last; below 1 "
         "each step is smaller.",
         "R = (new people who see one person's share) x (the fraction of them who share it on).",
         "With R below 1 a post still gathers people before it fades. If R stays the same, the total is about "
         "starters / (1 - R).",
         "R does not stay the same for ever. It falls when the people within reach have already shared the post or "
         "decided not to."],
        example="""
new = [50]                      # 50 people start
for step in range(3):
    new.append(new[-1] * 2)     # R = 2
print(new)                      # [50, 100, 200, 400]
# 60 start with R = 0.4: total number of sharers
print(round(60 / (1 - 0.4)))    # 100
""",
        trap="Thinking that R below 1 means nobody shares. People do share, but each step brings in fewer than the "
             "step before."),
    "thresholds": lesson(
        "Some things we pick up from one friend. Others, like moving to a new chat app, only make sense once enough "
        "friends are there. Threshold models describe the second kind.",
        ["Each person has a threshold: the number or the share of friends who must act before this person acts.",
         "Trace it in rounds. In each round, look at everyone who has not acted, and add those whose threshold is now "
         "met. Stop when a round adds nobody.",
         "A threshold of zero means that the person acts without waiting for anyone. Such people start the chain.",
         "With a threshold given as a share, one active friend counts for a lot among 2 friends and for little among "
         "50.",
         "A group whose friendships are mostly inside the group is hard to enter: its members see too few active "
         "friends outside."],
        example="""
friends: P-Q, Q-R, R-S, R-T      P has started
rule: act when at least half of your friends have acted
round 1: Q has friends P, R: 1 of 2 acted, so Q acts
round 2: R has friends Q, S, T: 1 of 3 acted, so R waits
round 3: nobody is added, so it stops at P and Q
""",
        lang="text",
        trap="Judging a crowd by its average threshold. One missing step in the chain can stop everything that "
             "would have followed."),
    "independent-cascade": lesson(
        "Another way to picture spread is a chain of small chances. Each share is a coin toss on each link, and you "
        "can work out by hand how likely it is that a post reaches someone.",
        ["In the independent-cascade model a person who has just shared gets one try with each friend. Each try "
         "works with the chance written on the link.",
         "Along a single chain, all tries must work, so multiply the chances.",
         "If several friends try separately, find the chance that all of them fail and take it from 1. Adding the "
         "chances counts some cases twice.",
         "The expected number of friends who share is the sum of the chances of the single links.",
         "Each friend's try stands alone here. In a threshold model it is the total of active friends that matters."],
        example="""
chain = 0.5 * 0.2                 # both tries must work
print(round(chain, 2))            # 0.1
fail_both = (1 - 0.3) * (1 - 0.3)
print(round(1 - fail_both, 2))    # 0.51
""",
        trap="Adding the chances of two friends. Two chances of 0.6 would give 1.2, which cannot be a probability. "
             "Use the chance that both fail."),
    "homophily": lesson(
        "Friends often do the same things. It is tempting to call that contagion, but there are three explanations, "
        "and they call for different actions.",
        ["Homophily: people become friends because they are already alike.",
         "Influence: one friend's behaviour changes the other's.",
         "Shared surroundings: the same outside thing, such as a sale, a teacher or the weather, acts on both.",
         "All three make friends look alike, so likeness between friends is not proof of influence.",
         "Useful clues are what each person did before the friendship, a comparison between people of the same kind, "
         "and friendships or messages that were assigned at random."],
        example="""
what you see                         more likely reason
two players meet at a tournament     homophily
Ana teaches chess to her friend Om   influence
a street buys fans in a heatwave     shared surroundings
""",
        lang="text",
        trap="Reading 'people with a friend who does X do X more often' as 'X spreads'. The friends may have been "
             "alike, or in the same place, from the start."),
    "seeding": lesson(
        "If you can give a message to only a few people first, whom do you choose? The biggest accounts are not "
        "always the answer, because their audiences overlap.",
        ["A seed is a person who gets the message first, in the hope that others hear it from them.",
         "People reached by two accounts = audience of one + audience of the other - people who follow both.",
         "A good step-by-step rule is to pick the account that adds the most people not yet reached, then repeat.",
         "Followers are not action. Followers x the fraction who respond is a better first estimate than followers "
         "alone.",
         "If you cannot see the network, ask random people to name a friend and start with those named. Popular people "
         "are on many friend lists, so they come up often."],
        example="""
x = {"Ali", "Bo", "Cy"}
y = {"Bo", "Cy", "Di"}
z = {"Ed", "Flo"}
print(len(x | y))      # 4
print(len(x | z))      # 5
""",
        trap="Adding up follower counts. Whoever follows both accounts is counted twice, and is still one person."),
    "reach-effect": lesson(
        "A campaign report is full of large numbers. Most say how many people were there, not what changed. This "
        "topic is about finding the part that the campaign caused.",
        ["Reach is the number of people who saw a message. Effect is the difference the message made.",
         "To measure the effect, compare with similar people who did not get the message, best chosen at random.",
         "Extra sales = sales with the message - sales expected without it. The rest would have happened anyway.",
         "Divide the cost by the extra sales, not by all sales, to see what one additional sale costs.",
         "A person who would buy in any case, or in no case, is not changed by a message. Look for the people "
         "whose choice depends on it."],
        example="""
                    people   joined
got the message     2,000    160
held back           2,000    130

extra members: 160 - 130 = 30, not 160
""",
        lang="text",
        trap="Counting every sale that follows a message as its result. The people who respond first are often the "
             "ones who had already decided."),
    "echo-chambers": lesson(
        "People worry about feeds that only repeat what we already think. To discuss that sensibly you need a "
        "measure and something to compare it with.",
        ["An echo chamber is a setting in which people mostly meet views like their own.",
         "One simple measure is the share of a person's feed that comes from another side. Another is the share of "
         "links that join two sides.",
         "Compare with what is available. If nearly everyone in a town agrees, a one-sided feed there is no sign "
         "of a special bubble.",
         "Keep three things apart: what friends post, what the feed shows, and what a person chooses to open.",
         "Look at the spread between people and not only at the average, which can hide two one-sided groups."],
        example="""
feed = ["red"] * 8 + ["blue"] * 2    # a red reader
other = feed.count("blue") / len(feed)
print(other)                         # 0.2
town_blue = 0.5                      # half the town
print(other < town_blue)             # True
""",
        trap="Judging by friends alone. News sites, search, family and television also bring in views, and many "
             "people use several of them."),
    "network-experiments": lesson(
        "An ordinary A/B test assumes that one person's group does not matter to anybody else. Among friends that is "
        "often false, and the test then gives a wrong answer.",
        ["Interference, or spillover, means that a person's result depends on what other people were given.",
         "If a new feature also touches friends in the control group, control is no longer a picture of life without "
         "the feature.",
         "A common repair is to assign whole groups, such as towns or school classes, so that most friends are on the same "
         "side.",
         "The price is fewer independent units: 20 towns are 20 units, however many people live in them. The "
         "analysis must work with towns.",
         "If a change touches only the person who has it, a normal split by user is fine."],
        example="""
Ann (new) --- Bob (old)     Bob hears about it from Ann
Ann (new) --- Cat (new)     both on the same side

split by person: many pairs like Ann and Bob
split by town:   nearly all pairs like Ann and Cat
""",
        lang="text",
        trap="Assigning towns and then analysing as if every person had been assigned alone. The result looks much "
             "more certain than it is."),
    "ethics": lesson(
        "Knowing how influence works brings responsibility. A few plain questions help: is it true, is it open, and "
        "could the person say no?",
        ["If money, a gift or a family tie stands behind a post, readers should be told clearly and where they will "
         "see it.",
         "Informed consent means that people know what will happen, understand the risk and can refuse or leave.",
         "Accepting long terms of use is weak evidence that someone knowingly agreed to an experiment.",
         "Vulnerable people, such as children or those in debt or grief, need more protection, not better targeting.",
         "Look at results for each group as well as the average, because a small group can be harmed while the "
         "total improves."],
        example="""
honest                            not honest
"Paid partnership" at the start   no word about the payment
"312 have joined" (true)          "all have joined" (false)
offer ends when it says so        a timer that restarts
""",
        lang="text",
        trap="Taking a high response as proof that people were well served. Pressure and hidden facts also raise "
             "the response."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- cascades
    mcq("A post was passed on as drawn. Size is the number of people, the first one included. Depth is the number of "
        "steps in the longest chain. What are they here?",
        ["Size 5, depth 3", "Size 5, depth 4", "Size 4, depth 3", "Size 4, depth 4"], 0,
        "Count names for one of them and arrows for the other.",
        "Five different people appear. The longest chain is Asha, Bilal, Chitra, Dev: three arrows, so depth 3. "
        "Counting the four people in that chain gives the wrong 4; leaving out Asha gives the wrong size.",
        code="Asha -> Bilal -> Chitra -> Dev\nAsha -> Esha", lang="text",
        topic="cascades", level=1),
    tf("Two posts were each shared by 1,000 people, so the two posts must have travelled in the same way.", False,
       "Think of one celebrity account, and then of a long chain of friends.",
       "One may be a single broadcast with 1,000 direct shares, the other a long series of small steps. Size counts "
       "people; it does not describe the shape.",
       topic="cascades", level=1),
    mcq("A film star posts a trailer. 5,000 followers share it straight from her post, and almost nobody shares it from "
        "those followers. Which description fits this cascade?",
        ["Wide and shallow: one broadcast does the work", "Narrow and deep: a chain of friends does the work",
         "Wide and deep: every step brings in more people", "Narrow and shallow: the post reached very few people"], 0,
        "How many steps away from the star are the sharers?",
        "Nearly all sharers are one step from the star, so the tree is very wide and only about one step deep. It is "
        "large without having spread from person to person.",
        diagram="""
broadcast            person to person

    S                S - a - b - c
 / / | \\ \\               |   |
a b  c  d e              d   e - f
""",
        analogy="A radio station against gossip: both can reach a whole town, in very different ways.",
        topic="cascades", level=1),
    out("""
parent = {"B": "A", "C": "A", "D": "B", "E": "D", "F": "C"}

def depth(p):
    return 0 if p not in parent else 1 + depth(parent[p])

d = [depth(p) for p in "ABCDEF"]
print(max(d), [d.count(k) for k in range(4)])
""",
        ["3 [1, 2, 2, 1]", "4 [1, 2, 2, 1]", "3 [1, 2, 1, 2]", "2 [1, 2, 3, 0]"], 0,
        "Follow each person back to A and count the steps.",
        "A is at depth 0; B and C at 1; D (from B) and F (from C) at 2; E (from D) at 3. So the depth is 3 and the "
        "levels hold 1, 2, 2 and 1 people.",
        question="parent says from whom each person got a post. What does this print?",
        diagram="""
A --- B --- D --- E
 \\
  --- C --- F
0     1     2     3   depth
""",
        topic="cascades", level=2),
    fill("The breadth of a cascade is the largest number of people at one depth. Meera's post is shared by 4 friends. Two "
         "of them each bring in 3 more people. One person among the newest sharers then brings in 5 more. The breadth is ____ (a whole number).",
         "6",
         "Write down the number of people at each depth.",
         "The levels hold 1, 4, 2 x 3 = 6 and 5 people. The widest level has 6.",
         topic="cascades", level=2),
    out("""
sizes = [1] * 90 + [2] * 6 + [5] * 3 + [883]
mean = sum(sizes) / len(sizes)
middle = sorted(sizes)[len(sizes) // 2]
print(mean, middle, max(sizes) / sum(sizes) > 0.8)
""",
        ["10.0 1 True", "10.0 10 True", "1.0 1 False", "10.0 1 False"], 0,
        "The total is 90 + 12 + 15 + 883.",
        "The total is 1,000 over 100 cascades, so the mean is 10.0, although 90 cascades have size 1 and the middle one "
        "is 1 too. A single cascade holds 88% of all shares. Report the middle value as well as the mean.",
        question="sizes holds the sizes of 100 cascades. What does this print?",
        topic="cascades", level=2),
    out("""
from itertools import combinations
def up(p, parent):
    return [p] + (up(parent[p], parent) if p in parent else [])

def mean_gap(parent):
    pairs = list(combinations("ABCD", 2))
    gaps = [len(set(up(a, parent)) ^ set(up(b, parent))) for a, b in pairs]
    return round(sum(gaps) / len(pairs), 2)

star = {"B": "A", "C": "A", "D": "A"}
chain = {"B": "A", "C": "B", "D": "C"}
print(mean_gap(star), mean_gap(chain))
""",
        ["1.5 1.67", "1.0 2.0", "1.67 1.5", "1.5 1.5"], 0,
        "Draw both cascades and count the steps for each of the six pairs.",
        "In the star, three pairs are 1 step apart and three are 2 apart: 9 / 6 = 1.5. In the chain the gaps are "
        "1, 1, 1, 2, 2, 3: 10 / 6 = 1.67. For larger cascades the star stays below 2 while the chain keeps growing, so "
        "this number tells a broadcast from person-to-person spread. 1.0 and 2.0 are the distances from A only.",
        question="mean_gap gives the average number of steps between two members of a cascade, taken over all pairs. "
                 "What does this print?",
        topic="cascades", level=3),
    mcq("For every share, a dataset names the author of the ORIGINAL post but not the account from which the sharer got "
        "it. You draw an arrow from the named author to each sharer. What happens to the cascades?",
        ["Each one looks like a single broadcast, whatever its real path", "Each one looks deeper than it was, since steps are counted twice",
         "Each one looks smaller than it was, since late sharers are lost", "Each one keeps its true depth, and only the order of shares is lost"], 0,
        "How long can a chain be in such a drawing?",
        "Every sharer is joined straight to the author, so the depth is 1 for all of them. The size is right; the shape "
        "is made up. The real path has to be estimated, for example from who follows whom and from the times.",
        diagram="""
real path:      A -> B -> C -> D
what is drawn:  A -> B,  A -> C,  A -> D
""",
        topic="cascades", level=3),
    mcq("Posts on health have deeper cascades on average than posts on sport. The health cascades are also much larger. "
        "What should you check before saying that health posts travel more from person to person?",
        ["Whether health is still deeper among cascades of equal size", "Whether health is still deeper after adding many more posts",
         "Whether the deepest cascade of all is also a health post", "Whether health cascades have a larger breadth on average too"], 0,
        "What happens to depth when any cascade gets more people?",
        "Larger cascades tend to be deeper whatever the topic, so a gap in depth may only repeat the gap in size. Compare "
        "cascades of the same size. More posts only make the same mixed-up average more exact.",
        topic="cascades", level=4),
    # ---------------------------------------------------------------- reproduction
    fill("Three people post a recipe. On average each new sharer brings in 2 more sharers. Step 1 therefore adds 6 people. "
         "Step 3 adds ____ people (a whole number).",
         "24",
         "Multiply the newest group again at each step.",
         "Step 1 adds 6, step 2 adds 12, step 3 adds 24. Only the newest sharers bring in the next ones.",
         diagram="""
start   step 1   step 2   step 3
  3  ->   6   ->   12  ->   24
""",
         topic="reproduction", level=1),
    mcq("The reproduction number R is the average number of new sharers that one sharer brings in. A post has R = 0.8 at "
        "every step. What do you expect?",
        ["Each step adds fewer people, until it fades out", "Each step adds more people, but the growth is slow",
         "Each step adds the same number, so it stays level", "The first step adds nobody, so it ends at the start"], 0,
        "Start with 100 sharers and work out the next two steps.",
        "100 sharers bring in 80, those bring in 64, and so on: the steps shrink. It would stay level at R = 1 and grow "
        "above 1.",
        analogy="A shop where each customer sends 0.8 new customers: useful, but not enough to keep itself going.",
        topic="reproduction", level=1),
    out("""
new = 100.0
total = new
for step in range(3):
    new = new * 0.5
    total = total + new
print(new, total)
""",
        ["12.5 187.5", "12.5 87.5", "25.0 175.0", "50.0 250.0"], 0,
        "Write down the newest sharers after each of the three steps.",
        "The steps add 50, 25 and 12.5 people. With the 100 who started, that makes 187.5. Leaving out the starters gives "
        "87.5; stopping one step early gives 25.0 and 175.0.",
        question="100 people start a post, and each sharer brings in 0.5 new sharers on average. What does this print?",
        diagram="""
100 |####################
 50 |##########
 25 |#####
 12.5 |##          total 187.5
""",
        topic="reproduction", level=2),
    mcq("On average a share is seen by 150 people who had not seen the post before, and 2 in every 100 of them share it "
        "on. What is R, and what follows for the next steps?",
        ["R is 3, so the post grows at first", "R is 0.02, so the post fades at once",
         "R is 0.3, so the post fades slowly", "R is 150, so the post explodes at once"], 0,
        "R counts new sharers, not viewers.",
        "150 x 0.02 = 3 new sharers for each sharer, which is above 1, so the steps grow. 0.02 is only the share rate, and "
        "150 is only the number of viewers. R needs both.",
        topic="reproduction", level=2),
    out("""
new = [10, 20, 40, 60, 60, 30]       # new sharers at each step
r = [b / a for a, b in zip(new, new[1:])]
print(r)
print([i for i, x in enumerate(r) if x < 1])
""",
        ["[2.0, 2.0, 1.5, 1.0, 0.5]\n[4]", "[2.0, 2.0, 1.5, 1.0, 0.5]\n[3, 4]", "[0.5, 0.5, 0.67, 1.0, 2.0]\n[0, 1, 2]",
         "[10, 20, 20, 0, -30]\n[3, 4]"], 0,
        "Divide each step by the one before it.",
        "20/10, 40/20, 60/40, 60/60 and 30/60. R falls below 1 only for the last pair; at exactly 1.0 the steps stay "
        "level. The post was already slowing down while its numbers still rose, as the drop from 2.0 to 1.5 shows.",
        topic="reproduction", level=2),
    fill("When R stays below 1 and does not change, the total number of sharers is starters / (1 - R), starters included. "
         "20 people start a post with R = 0.75. The total is ____ (a whole number).",
         "80",
         "Work out 1 - R first.",
         "20 / 0.25 = 80. The post fades, yet it reaches four times the number of people who started it.",
         topic="reproduction", level=2),
    mcq("A joke starts with R = 3 on a campus of 2,000 students. Nobody edits it, and students still find it funny. After "
        "a few days R is below 1. What is the most likely reason?",
        ["Most students a sharer can reach have already seen it", "Most sharers have by now lost interest in all new jokes",
         "R always halves with each step, whatever the post is", "R was measured wrongly, as it is fixed for each post"], 0,
        "What does a new sharer need in order to bring in someone new?",
        "R counts NEW sharers. In a limited group the unused audience shrinks, so each share meets fewer people who have "
        "not seen the post. That lowers R even if the content is as good as before.",
        diagram="""
new sharers per step
        ##
     ## ## ##
  ## ## ## ## ##
R>1  ...  R=1  ... R<1
""",
        analogy="A mobile plan sells fast until nearly everyone has a phone; the plan did not get worse.",
        topic="reproduction", level=3),
    out("""
def total(starters, r):
    return round(starters / (1 - r))

print(total(100, 0.5), total(100, 0.6))
print(total(100, 0.8), total(100, 0.9))
""",
        ["200 250\n500 1000", "150 160\n180 190", "200 250\n300 350", "50 60\n80 90"], 0,
        "What is left of 1 - r in each case?",
        "1 - r is 0.5, 0.4, 0.2 and 0.1, which gives 200, 250, 500 and 1000. The same gain of 0.1 in R adds 50 people at the "
        "low end and 500 near 1. 150 to 190 would count only the first step.",
        question="total gives the final number of sharers when r stays below 1. What does this print?",
        topic="reproduction", level=3),
    tf("Post A's daily shares double every day, and post B's double every two days. This shows that A's sharers bring in "
       "more new sharers each than B's.", False,
       "Growth per day depends on two things.",
       "A may only have shorter steps: people pass it on within hours instead of days. With the same R, quicker steps give "
       "faster growth. R per sharer has to be measured on who got it from whom, or with the time between shares known.",
       topic="reproduction", level=3),
    mcq("Each person who shares a puzzle brings in either 3 new sharers or none, with equal chance, so R = 1.5. Many "
        "copies start, each with a single person. The audience is unlimited. What happens to these cascades?",
        ["More than half of them die out, though R is above 1", "Exactly half of them die out, all at the first step",
         "Almost none of them die out, because R is above 1", "All of them die out, because half of the tries fail"], 0,
        "Half stop at the first person. What can happen to the others at step 2?",
        "Half end at once. Of the rest, some end later: at step 2 all three new sharers fail with chance 1/8, and so on. "
        "The chance q of dying out solves q = 0.5 + 0.5 x q^3, about 0.62. R above 1 allows a large cascade, but does not "
        "promise one.",
        topic="reproduction", level=4),
    # ---------------------------------------------------------------- thresholds
    fill("Meena will join a new chat app once at least 40% of her friends use it. She has 10 friends, and 1 of them uses it "
         "now. ____ more friends must join before she does (a whole number).",
         "3",
         "How many friends are 40% of ten?",
         "40% of 10 is 4 friends, and 1 is already there, so 3 more are needed.",
         topic="thresholds", level=1),
    mcq("People often pass on a joke after hearing it once, but change to a new chat app only after several friends have "
        "moved. What is the best reason for the difference?",
        ["The app is only useful if friends are already there", "The joke has a larger audience than any app can have",
         "The app is always seen by fewer people than the joke", "The joke is passed on by friends and the app by adverts"], 0,
        "What does it cost to be the first one to act?",
        "Being the only one on a chat app is useless, so people wait for company: a high threshold. A joke costs nothing to "
        "pass on, so one contact is enough.",
        analogy="A dance floor: few people want to be the first, and many join once it is half full.",
        topic="thresholds", level=1),
    out("""
def final(needs):
    joined = 0
    while True:
        now = sum(n <= joined for n in needs)
        if now == joined:
            return joined
        joined = now

print(final([0, 1, 2, 3, 4]), final([0, 1, 3, 3, 4]))
""",
        ["5 2", "5 4", "5 5", "5 1"], 0,
        "Add people one round at a time. Who needs exactly 2?",
        "In the first crowd each person who joins sets off the next, so all 5 join. In the second, two join and then "
        "everyone left needs at least 3, so it stops at 2. One changed threshold decides the result.",
        question="Each number is how many others must have joined before that person joins. Everyone sees everyone. What "
                 "does this print?",
        diagram="""
0 -> 1 -> 2 -> 3 -> 4     all five join
0 -> 1 -> (nobody needs 2)   3  3  4     stops at two
""",
        topic="thresholds", level=2),
    mcq("A person starts to use a tool when at least half of their friends use it. A and B use it from the beginning. Who "
        "uses it in the end?",
        ["A, B and C", "A and B only", "A, B, C and D", "All six of them"], 0,
        "Check C first, then D. Count all of their friends.",
        "C has the friends A, B and D: 2 of 3 use it, so C starts. D has C, E and F: only 1 of 3, so D does not. E and F "
        "have no active friend. The spread stops at the edge of the second group.",
        code="A --- B\n \\   /\n   C --- D\n        / \\\n       E --- F", lang="text",
        topic="thresholds", level=2),
    out("""
friends = {"Ravi": 3, "Sara": 4, "Tom": 10}
active = 1
print([p for p, n in friends.items() if active / n >= 0.25])
""",
        ["['Ravi', 'Sara']", "['Ravi']", "['Tom']", "['Ravi', 'Sara', 'Tom']"], 0,
        "Work out the active share of the friends for each person.",
        "One active friend is 1/3 for Ravi, 1/4 for Sara and 1/10 for Tom. The rule is 'at least 0.25', so Ravi and Sara act. "
        "When a threshold is a share, people with many friends are harder to move.",
        question="Each person has exactly one active friend and acts when at least a quarter of their friends are active. "
                 "What does this print?",
        topic="thresholds", level=2),
    mcq("In a closely knit group, at least 3 in every 4 friends of each member are inside the group. A person acts when at least "
        "one third of their friends have acted. Nobody inside has acted yet. Can the behaviour come in from outside?",
        ["No: each member has at most 1/4 of friends outside", "No: a closely knit group has thresholds that are higher",
         "Yes: some member has an outside friend who has acted", "Yes: it comes in once all the outside friends have acted"], 0,
        "What is the largest share of active friends that a member can see?",
        "Even if everybody outside acts, a member sees at most 1/4 active friends, below the needed 1/3. So nobody inside "
        "can be the first. It needs a starter within the group.",
        topic="thresholds", level=3),
    mcq("In a large network, people start to use a payment app only when at least two friends use it. You can give the app to "
        "10 people first. Why might 10 people scattered at random over the network be a poor choice?",
        ["Few people would have two of the 10 as friends", "The 10 would share too many of their friends",
         "Random people have higher thresholds than others", "The 10 would each reach fewer friends than usual"], 0,
        "Look at it from the side of someone who does not have the app yet.",
        "In a large network, scattered starters rarely have a friend in common, so hardly anyone sees two of them. Placing them "
        "together, for example in two circles of friends, gives the second signal. When one contact is enough, scattering "
        "is usually the better plan.",
        diagram="""
scattered:  *--o--o--o--*     o sees at most one *

together:   *--o--*           o sees two and joins
""",
        topic="thresholds", level=3),
    out("""
def spread(hops):
    on = {0, 1}
    while True:
        new = {i for i in range(8)
               if sum((i + h) % 8 in on for h in hops) >= 2}
        if new <= on:
            return len(on)
        on |= new

print(spread([-2, -1, 1, 2]), spread([-3, -1, 1, 3]))
""",
        ["8 2", "8 8", "2 8", "4 2"], 0,
        "In each ring, find out whether person 2 has two active friends.",
        "In the first ring person 2 is a friend of both 0 and 1 and joins, then 3, and so on to all 8. In the second ring the "
        "friends of 2 are 7, 1, 3 and 5, so only 1 is active; no one else sees two either. Friends of friends who know each "
        "other help a behaviour that needs two signals.",
        question="Eight people sit in a ring. hops says how many places away each person's four friends are. A person joins "
                 "when two friends have joined; 0 and 1 start. What does this print?",
        topic="thresholds", level=4),
    tf("In a threshold model, nobody ever stops once they have acted. Several people are ready to act at the same moment. "
       "The final set of active people is the same whichever of them goes first.", True,
       "Can someone else's action ever make a ready person unready?",
       "More active friends can only help a person to reach the threshold, so everyone who is ready stays ready and acts in "
       "the end. The order changes the timing, not the final set. This would fail if people could stop again.",
       topic="thresholds", level=4),
    # ---------------------------------------------------------------- independent-cascade
    fill("Farah shares a video. Each of her 40 friends shares it on with a chance of 5%. On average, ____ of her friends share "
         "it (a whole number).",
         "2",
         "Take 5% of the number of friends.",
         "40 x 0.05 = 2. This is an average over many videos; for a single video it may be 0 or 4.",
         topic="independent-cascade", level=1),
    mcq("Anu passes a message to Bela with a chance of 0.5. If Bela gets it, she passes it to Charu with a chance of 0.4. "
        "Charu can only get it from Bela. How likely is it that Charu gets a message that Anu has?",
        ["0.2", "0.9", "0.4", "0.45"], 0,
        "Both steps have to work.",
        "0.5 x 0.4 = 0.2. Of 10 messages about 5 reach Bela, and about 2 of these go on to Charu. 0.9 adds the chances, 0.45 "
        "takes their average, and 0.4 forgets the first step.",
        diagram="""
Anu --0.5--> Bela --0.4--> Charu
10 messages    5             2
""",
        topic="independent-cascade", level=1),
    tf("In the independent-cascade model, each person who has just shared gets one try with each friend. Someone who did not "
       "respond to one friend can still be reached later by another friend.", True,
       "To whom does the single try belong: the person or the pair of friends?",
       "The one try belongs to each pair of friends. A second friend who shares later has a try of their own.",
       topic="independent-cascade", level=1),
    out("""
miss = 1
for p in [0.5, 0.4]:
    miss = miss * (1 - p)
print(round(1 - miss, 2))
""",
        ["0.7", "0.9", "0.2", "0.3"], 0,
        "What does miss stand for after the loop?",
        "Both friends fail with a chance of 0.5 x 0.6 = 0.3, so at least one succeeds with 0.7. 0.9 adds the chances and "
        "counts the cases where both succeed twice; 0.2 is the chance that both succeed.",
        question="Two friends of Zoya have shared a post. They reach her separately, with chances of 0.5 and 0.4. The code "
                 "works out her chance of being reached. What does it print?",
        topic="independent-cascade", level=2),
    out("""
links = [("A", "B", 0.5), ("A", "C", 0.3), ("B", "D", 0.6),
         ("C", "E", 0.9), ("D", "E", 0.4)]
draws = [0.2, 0.7, 0.5, 0.1, 0.3]    # one random number per link
on = {"A"}
for (a, b, p), r in zip(links, draws):
    if a in on and r < p:
        on.add(b)
print(sorted(on))
""",
        ["['A', 'B', 'D', 'E']", "['A', 'B', 'C', 'D', 'E']", "['A', 'B', 'D']", "['A', 'C', 'E']"], 0,
        "A link works when its draw is below its chance and the sender is active.",
        "A reaches B (0.2 < 0.5) but not C (0.7 is not below 0.3). B reaches D (0.5 < 0.6). C is not active, so its good draw is "
        "of no use. D reaches E (0.3 < 0.4).",
        diagram="""
A --yes--> B --yes--> D --yes--> E
 \\--no---> C (never active, so its try is not used)
""",
        topic="independent-cascade", level=2),
    mcq("Kabir has three friends who have shared a post. How do the two classic models treat him?",
        ["Cascade: three separate tries. Threshold: is three enough?", "Cascade: is three enough? Threshold: three separate tries.",
         "Cascade: only the first friend counts. Threshold: all three count.", "Cascade: he always acts. Threshold: he acts with a fixed chance."], 0,
        "One model tosses coins for links, the other counts friends.",
        "In the independent-cascade model each friend has one try with its own chance. In the threshold model Kabir compares "
        "the number, or the share, of active friends with his own limit.",
        topic="independent-cascade", level=2),
    fill("Every arrow in the drawing works with the chance written on it, separately from the others. S has a post. T gets it with a "
         "chance of ____ percent (a whole number).",
         "36",
         "Work out one route first, then the chance that both routes fail.",
         "One route works with 0.5 x 0.4 = 0.2. The two routes share no link, so both fail with 0.8 x 0.8 = 0.64, and T gets "
         "the post with 1 - 0.64 = 0.36. Adding 20 and 20 counts the cases twice in which both routes work.",
         code="S --0.5--> A --0.4--> T\nS --0.5--> B --0.4--> T", lang="text",
         topic="independent-cascade", level=3),
    out("""
from itertools import product

sizes = []
for ab, bc in product([0, 1], repeat=2):   # 1 = the link works
    sizes.append(1 + ab + ab * bc)
print(sizes, sum(sizes) / 4)
""",
        ["[1, 1, 2, 3] 1.75", "[1, 2, 2, 3] 2.0", "[1, 1, 2, 3] 7.0", "[0, 0, 1, 2] 0.75"], 0,
        "The link from B to C can only help when B has the post.",
        "The four cases are none, only B-C, only A-B, and both: sizes 1, 1, 2 and 3, on average 1.75. As a check, "
        "1 + 0.5 + 0.25 = 1.75. Counting B-C even when B has nothing gives 2.0.",
        question="A post starts at A and can go A to B and then B to C. Each link works with a chance of 0.5, so the four cases are "
                 "equally likely. What does this print?",
        topic="independent-cascade", level=3),
    mcq("S has a post, and each arrow works separately with the chance written on it. How likely is T to get the post?",
        ["0.375", "0.4375", "0.5", "0.25"], 0,
        "Do the two routes from S to T succeed and fail separately?",
        "Both routes need the first arrow. If it works (0.5), T is missed only when both last arrows fail (0.25), so the "
        "result is 0.5 x 0.75 = 0.375. Treating the routes as independent gives 1 - 0.75 x 0.75 = 0.4375; adding them gives "
        "0.5; a single route gives 0.25.",
        code="              /--1.0--> A --0.5--\\\nS --0.5--> M                       > T\n              \\--1.0--> B --0.5--/", lang="text",
        analogy="Two backup servers on one power cable: they are not independent.",
        topic="independent-cascade", level=4),
    mcq("You estimate the chance that Ana passes a post to Bo as: posts Bo shared after Ana did / posts Ana shared. Bo also "
        "follows six of Ana's friends, who often share the same posts. What is wrong with the estimate?",
        ["Too high: Ana gets credit for what others passed on", "Too low: Ana's posts are split among all her friends",
         "Too high: posts that Bo ignored are left out of the count", "Too low: posts that Bo shared before Ana are missing"], 0,
        "When Bo shares after Ana, who may have caused it?",
        "Bo may have got the post from any of the seven, or found it alone, yet each success is credited fully to Ana. A "
        "better model splits the credit among all who shared before Bo. The ignored posts are in the denominator already.",
        analogy="Seven people push a car and only the first one is thanked.",
        topic="independent-cascade", level=4),
    # ---------------------------------------------------------------- homophily
    mcq("Two people already ran every morning before they met at a running club and became friends. Why do these friends "
        "behave alike?",
        ["They chose each other because they were alike", "One of them brought the other one to running",
         "Some outside event made both of them start", "Friendship made them more alike over the years"], 0,
        "What came first, the running or the friendship?",
        "Both ran before they knew each other, so neither changed the other. Choosing friends who are like oneself is called "
        "homophily.",
        topic="homophily", level=1),
    mcq("On the same Monday nearly all students of one hostel start to carry umbrellas. Most of them are friends of each "
        "other. What is the most likely explanation?",
        ["The rains began, which affected all of them", "The habit spread from friend to friend that day",
         "Umbrella owners had chosen to live together", "One popular student convinced all of the others"], 0,
        "What could reach everybody at the same time?",
        "One outside cause acting on everyone gives a sudden change in the whole group. Spread from person to person takes "
        "steps, and choosing alike friends does not explain why it began on one day.",
        analogy="Every service in a data centre fails at once: check the power before you blame a chain of calls.",
        topic="homophily", level=1),
    tf("People whose friends go to a gym are more likely to go to one themselves. We could see this pattern even if nobody had "
       "ever influenced a friend.", True,
       "Where do people who like the gym meet their friends?",
       "People with the same interests and incomes, or living near the same gym, become friends. That alone makes friends "
       "alike, so the pattern is not proof of contagion.",
       topic="homophily", level=1),
    out("""
# (day they became friends, day A started, day B started)
pairs = [(10, 3, 5), (10, 4, 20), (10, 12, 30), (10, 2, 8), (10, 1, 6)]
alike_before = sum(a < f and b < f for f, a, b in pairs)
print(alike_before, len(pairs) - alike_before)
""",
        ["3 2", "4 1", "5 0", "2 3"], 0,
        "Count the pairs in which both had started before day 10.",
        "In three pairs, (3, 5), (2, 8) and (1, 6), both had started before they were friends, so this friendship cannot have "
        "caused it. Only the other two pairs could show influence, and even they do not prove it.",
        question="Five pairs of friends all play chess. What does this print?",
        topic="homophily", level=2),
    mcq("A college puts first-year students into shared rooms at random. Researchers like to study habits that room-mates have in "
        "common there. What does the random choice rule out?",
        ["That they share a room because they were alike", "That they changed each other after moving in",
         "That they eat the same food in the same hostel", "That they had any habits before moving in"], 0,
        "Who normally decides which people live together?",
        "Nobody chose a room-mate for being similar, so likeness from the start is only chance. That removes homophily as an "
        "explanation. Influence and shared surroundings are still possible.",
        topic="homophily", level=2),
    fill("In a large school, 80% of the pupils come from the city and 20% from villages. If friendships formed at random, about "
         "____ percent of them would join two pupils of the same type (a whole number).",
         "68",
         "Add the chance of city with city to the chance of village with village.",
         "0.8 x 0.8 + 0.2 x 0.2 = 0.64 + 0.04 = 0.68. So a measured 70% would be hardly any sign of choosing alike friends. "
         "Always compare with what chance alone gives.",
         topic="homophily", level=3),
    out("""
# (buyers, people) with and without a friend who bought
friend = {"student": (40, 50), "retired": (1, 10)}
none = {"student": (8, 10), "retired": (5, 50)}

def rate(t, who):
    return round(sum(t[w][0] for w in who) / sum(t[w][1] for w in who), 2)

for who in (["student"], ["retired"], ["student", "retired"]):
    print(rate(friend, who), rate(none, who))
""",
        ["0.8 0.8\n0.1 0.1\n0.68 0.22", "0.8 0.8\n0.1 0.1\n0.45 0.45", "0.8 0.1\n0.8 0.1\n0.68 0.22", "0.8 0.8\n0.1 0.1\n0.22 0.68"], 0,
        "The last line adds the people of both groups before dividing.",
        "Within each group a friend who bought makes no difference. Together it is 41/60 against 13/60, because students both "
        "buy more and have more friends who buy. The gap comes from likeness, not from influence.",
        topic="homophily", level=3),
    mcq("Friends often start a hobby within a few days of each other. You shuffle the starting dates among all people who "
        "started, and friends' dates are then just as close together as before. What does this suggest?",
        ["The timing gives no sign that friends set each other off", "The timing shows that friends set each other off quickly",
         "The dates must be wrong, as shuffling should change them", "The hobby must have spread through people outside the data"], 0,
        "If one friend triggers the next, does it matter who starts when?",
        "Influence links one friend's date to the next one's, and shuffling would break that link. If nothing changes, the "
        "closeness needs no influence to explain it. That does not prove there was none: when everyone starts within the same few "
        "days, shuffled dates are close together too, and the test can miss real influence.",
        topic="homophily", level=3),
    tf("A college gives out shared rooms at random. A year later, students whose room-mate already played chess before college play "
       "more than students whose room-mate did not. A chess board in the hostel hall is not enough to explain this gap.", True,
       "Which of the two kinds of student has the board in the hall?",
       "The random draw puts both kinds of student in the same halls, so the board acts on both alike. What differs is the "
       "room-mate's past, which the shared year cannot have changed. Two room-mates who merely behave alike after a year could "
       "both be reacting to the board.",
       topic="homophily", level=3),
    mcq("Users with a friend who bought a course are 3 times as likely to buy it. After comparing only users of the same age, city and "
        "purchases from before that friendship, the figure is 1.4 times. How should you read the 1.4?",
        ["As influence plus any likeness that was not measured", "As influence alone, since likeness has been removed",
         "As likeness alone, since influence was in the 3 times", "As random noise, since matching should give 1.0 times"], 0,
        "Did age, city and purchases cover every way in which friends are alike?",
        "Matching removes only the likeness you can see. Friends may also share interests, income or a teacher. So 1.4 still mixes "
        "influence with hidden causes, and is more likely too high than too low as a measure of influence. Purchases made since the "
        "friendship would be a bad thing to match on: the friend may have caused them, so part of the influence would be removed.",
        diagram="""
3.0 x  = likeness we measured + likeness we did not + influence
1.4 x  =                        likeness we did not + influence
""",
        topic="homophily", level=4),
    mcq("On a network with one-way follows, Leo follows Maya, but Maya does not follow Leo. Both start posting about pottery. Over "
        "many such pairs, which finding speaks most for influence and against shared surroundings?",
        ["The follower's start depends more on the other's than the reverse", "The follower and the other start on the same day in most pairs",
         "The follower and the other come from the same city in most pairs", "The follower is as likely to start first as the other one is"], 0,
        "A shared cause does not care who follows whom.",
        "News reaches Leo from Maya and not the other way, so influence should be lopsided. Shared surroundings would act on both "
        "alike. It is a clue and not a proof, since people who are followed may differ in other ways.",
        topic="homophily", level=4),
    # ---------------------------------------------------------------- seeding
    fill("One account has 500 followers and another has 400. 200 people follow both. Together the two accounts can reach ____ "
         "different people (a whole number).",
         "700",
         "In how many of the two lists does a person who follows both appear?",
         "500 + 400 = 900 counts the 200 shared followers twice. 900 - 200 = 700.",
         topic="seeding", level=1),
    mcq("Two food pages have 50,000 followers each, and nearly all of them follow both pages. A gardening page has 30,000 other "
        "followers. A health office can post on two pages. Which pair reaches the most different people?",
        ["One food page and the gardening page", "Both food pages, as each has 50,000",
         "Both food pages, as people see it twice", "Any pair, as each pair makes two posts"], 0,
        "How many NEW people does the second page add?",
        "The second food page adds almost nobody. The gardening page adds 30,000, for about 80,000 in all against a little over "
        "50,000.",
        diagram="""
food 1   [##########]
food 2   [##########]        same people again
garden               [######]   new people
""",
        topic="seeding", level=1),
    tf("Account A has 1,000,000 followers, and 1 in 1,000 of them does what a post asks. Account B has 20,000 followers, and 60 in "
       "1,000 do. A post by A brings more people to act than one by B.", False,
       "Multiply followers by the fraction who act, for each account.",
       "A brings 1,000 people to act, B brings 20 x 60 = 1,200. A smaller audience that listens can beat a huge one that hardly "
       "looks.",
       topic="seeding", level=1),
    out("""
audience = {"A": {1, 2, 3, 4, 5}, "B": {1, 2, 3, 4},
            "C": {6, 7, 8}, "D": {5, 6}}
reached, picks = set(), []
for _ in range(2):
    best = max(audience, key=lambda k: len(audience[k] - reached))
    picks.append(best)
    reached |= audience[best]
print(picks, len(reached))
""",
        ["['A', 'C'] 8", "['A', 'B'] 5", "['A', 'B'] 9", "['A', 'D'] 6"], 0,
        "After the first pick, count only people who are not reached yet.",
        "A is first with 5 people. Now B adds nobody, C adds 3 and D adds 1, so C is next and 8 people are reached. Picking "
        "the two largest audiences, A and B, would reach only 5.",
        diagram="""
        1 2 3 4 5 6 7 8
A       x x x x x
B       x x x x             adds 0 after A
C                 x x x     adds 3 after A
D               x x         adds 1 after A
""",
        topic="seeding", level=2),
    mcq("A village health worker can brief 20 people first but has no map of who knows whom. She asks 20 random people to name one "
        "friend each, and briefs the named friends. Why can this beat briefing the 20 random people?",
        ["Named friends tend to have more connections", "Named friends tend to live closer to the worker",
         "Named friends are certain to pass the news on", "Named friends have fewer friends in common"], 0,
        "Who gets named more often: a person with 3 friends or one with 60?",
        "A person with many friends appears in many people's lists, so naming a friend leans towards well-connected people. It "
        "is a tendency and needs no map of the network.",
        topic="seeding", level=2),
    out("""
options = {"star": (90000, 4000, 1000),    # cost, audience, already reached
           "local": (3000, 250, 50)}
for name, (cost, audience, overlap) in options.items():
    print(name, cost / (audience - overlap))
""",
        ["star 30.0\nlocal 15.0", "star 22.5\nlocal 12.0", "star 90.0\nlocal 60.0", "star 18.0\nlocal 10.0"], 0,
        "How many people does each option add who were not reached before?",
        "The star adds 3,000 new people for 90,000: 30 each. The local page adds 200 for 3,000: 15 each. Dividing by the whole "
        "audience, 22.5 and 12, would count people you have already.",
        question="Some people are reached already. Which extra page is cheaper for each NEW person? What does this print?",
        analogy="Buying a second streaming service: count only the films you cannot watch already.",
        topic="seeding", level=2),
    out("""
from itertools import combinations
a = {"P": {1, 2, 3, 4, 5}, "Q": {1, 2, 3, 6}, "R": {4, 5, 7, 8}}

first = max(a, key=lambda k: len(a[k]))
rest = [k for k in a if k != first]
step_by_step = max(len(a[first] | a[k]) for k in rest)
best_pair = max(len(a[x] | a[y]) for x, y in combinations(a, 2))
print(step_by_step, best_pair)
""",
        ["7 8", "8 8", "6 8", "7 13"], 0,
        "Start with the largest audience, then try all three pairs.",
        "Step by step takes P (5 people), and the best addition is R with 7 and 8: 7 people. The pair Q and R covers all 8. Picking one "
        "at a time is quick and has a known limit on how bad it can be for coverage, but it need not find the best set.",
        topic="seeding", level=3),
    tf("You count how many different people a list of accounts reaches. An extra account X can never add more new people to a long "
       "list than to a shorter list that is part of the long one.", True,
       "Who counts as new when the list is longer?",
       "Everyone who is new for the long list is also new for the shorter one, since the long list only covers more. These "
       "shrinking gains are why the first few seeds bring the most.",
       analogy="Hiring testers: the tenth one finds fewer bugs that nobody has found before.",
       topic="seeding", level=3),
    mcq("You list the people who started last year's 20 largest cascades and pay them to start your campaign. The result is close to "
        "that of ordinary users. What is the best explanation?",
        ["Large cascades are partly luck, and you saw only the wins", "People who are paid always pass on worse posts than others",
         "Large cascades use up all the followers a person ever had", "Twenty people are too few to start a cascade of any size"], 0,
        "How many posts by similar people went nowhere last year?",
        "Choosing by the largest results picks the lucky as well as the able. Many people like them started posts that died. Judge a "
        "starter by the average over all of their posts, and check it on posts from a later period.",
        analogy="Asking only lottery winners how to choose numbers.",
        topic="seeding", level=3),
    mcq("A step-by-step choice of seeds adds, each time, the person who brings the most extra people. In which situation is this most "
        "likely to go badly wrong?",
        ["People act only after two of their friends have acted", "People act after one contact, with a chance on each link",
         "People follow several of the accounts you can choose", "People differ in how many followers they have themselves"], 0,
        "Think of a case where the first seed alone brings nobody and the second brings many.",
        "Step-by-step picking comes close to the best set, though not always equal to it, when gains shrink with each seed, as in simple "
        "coverage or the independent-cascade model. When two "
        "signals are needed, single seeds all look useless, while a well-placed pair starts a wave. The method cannot see that.",
        analogy="One shoe is worth nothing and the second one makes a pair. Buying the best single item each time never finds it.",
        topic="seeding", level=4),
    mcq("To choose a seed you run 20 random simulations for each candidate and keep the best average. Every run of the program names "
        "another winner. The averages vary by about 8 people, and good candidates differ by about 1. What helps most?",
        ["More runs, with the same random draws for every candidate", "The same 20 runs, but with one fixed random seed for ever",
         "Fewer candidates, taken from the top of the last result", "The largest single run in place of the average of the runs"], 0,
        "Is the difference between candidates larger than the noise?",
        "The noise hides the difference. More runs shrink it, and testing all candidates on the same draws cancels much of the luck "
        "they share. Fixing the random seed only makes one lucky answer repeat; it does not make it right.",
        topic="seeding", level=4),
    # ---------------------------------------------------------------- reach-effect
    fill("1,000 customers with a full basket see an advert, and 300 buy. Another 1,000 customers of the same kind, chosen at random, do "
         "not see it, and 280 buy. The advert caused about ____ sales (a whole number).",
         "20",
         "How many of the first group would have bought without it?",
         "Without the advert about 280 of 1,000 buy, so 280 of the 300 sales would have come anyway. 300 - 280 = 20.",
         topic="reach-effect", level=1),
    mcq("A report says: 'Our post was seen by 200,000 people.' What does this number tell you by itself?",
        ["How many people had a chance to be affected", "How many people changed what they think or do",
         "How many sales would be lost without the post", "How many people agreed with what the post says"], 0,
        "Does seeing something mean that something changed?",
        "It is the reach. To know the effect you must compare with similar people who did not see the post.",
        topic="reach-effect", level=1),
    tf("Nita had already decided to buy a phone. On the way to the shop's site she clicked an influencer's link, and she bought the "
       "phone. The influencer caused this sale.", False,
       "What would have happened without the link?",
       "She would have bought the phone in any case. The link was on the path to the sale but did not change it. Reports that count "
       "clicks before a purchase give credit for such sales too.",
       analogy="A doorman who greets every guest does not bring the guests to the hotel.",
       topic="reach-effect", level=1),
    out("""
people = 1000                    # in each group, chosen at random
sales_seen, sales_not_seen = 60, 45
cost = 3000
extra = sales_seen - sales_not_seen
print(extra, cost / sales_seen, cost / extra)
""",
        ["15 50.0 200.0", "15 200.0 50.0", "60 50.0 50.0", "15 50.0 50.0"], 0,
        "How many sales did the campaign add?",
        "45 sales come without the campaign, so it adds 15. The cost looks like 50 for each sale, but it is 200 for each sale that "
        "would not have happened.",
        question="One group saw a campaign and the other did not. What does this print?",
        diagram="""
not shown  45 |###############
saw it     60 |###############+++++
               45 anyway      15 extra
""",
        topic="reach-effect", level=2),
    mcq("A reminder can be sent to only one of the four groups. An experiment measured how many people renew a library card with and "
        "without it. Which group should get it to gain the most renewals?",
        ["Group B", "Group A", "Group C", "Group D"], 0,
        "Look at the change between the columns, not at the size of one column.",
        "B gains 20 in every 100. A renews anyway, C hardly ever does, and D loses 15, perhaps because the reminder makes people think "
        "about leaving. The highest rate, in A, is not the highest effect.",
        code="group   renew without   renew with   (of 100)\nA            89             90\nB            10             30\nC             5              5\nD            35             20", lang="text",
        topic="reach-effect", level=2),
    out("""
usual_sales = 1000        # per day, steady for months
with_code = 300           # sales that used an influencer's code
without_code = 780
total = with_code + without_code
print(with_code, total - usual_sales)
""",
        ["300 80", "300 300", "300 1080", "300 220"], 0,
        "Did the other sales stay at their usual level?",
        "300 people used the code, but the total rose only from 1,000 to 1,080. If the usual level would have held, about 220 of the "
        "300 would have bought at full price. The use of a code shows who found it, not whom it persuaded.",
        question="On the day of a promotion a shop counts its sales. What does this print?",
        topic="reach-effect", level=2),
    mcq("A model scores each customer's chance to buy next week, and adverts go to the 5% with the highest scores. 40% of them buy, yet "
        "an experiment finds almost no effect. Why?",
        ["Most of these customers would have bought without the advert", "Most of these customers never looked at the advert they got",
         "The model must be poor at finding customers who will buy", "The group is too small for an advert to have any effect on it"], 0,
        "What was the model trained to find?",
        "It finds people who will buy, and it does that well: 40% did. But buying is not the same as being changed. To spend well, "
        "estimate the difference that the advert makes, which needs data from people who were randomly left out.",
        diagram="""
             buys without   buys with   changed by the ad
top scores       39%           40%             1
middle           10%           16%             6
""",
        topic="reach-effect", level=3),
    out("""
# customer type: (chance to buy without the ad, with the ad)
chance = {"loyal": (0.80, 0.81), "curious": (0.10, 0.25), "cold": (0.01, 0.02)}

by_response = max(chance, key=lambda c: chance[c][1])
by_change = max(chance, key=lambda c: chance[c][1] - chance[c][0])
print(by_response, by_change)
""",
        ["loyal curious", "curious loyal", "loyal cold", "loyal loyal"], 0,
        "One line looks at a level and the other at a difference.",
        "With the ad, loyal customers buy most (0.81), but the ad moves them by only 0.01. Curious customers gain 0.15. The cold type "
        "doubles, but from 0.01 to 0.02 is still a tiny gain.",
        topic="reach-effect", level=3),
    mcq("Half of all users are assigned to a campaign at random. Only the 40% of them who opened the app saw it. An analyst compares "
        "those who saw it with the whole other half and reports a large effect. What is wrong?",
        ["People who open the app were more active to begin with", "People who saw it are fewer, so their rate must be too low",
         "The other half is larger, so its sales rate must be lower", "The other half should have been shown the same campaign too"], 0,
        "Are the two groups that are compared still alike?",
        "The random split made the halves alike, but keeping only the viewers of one half breaks that. Compare everyone assigned with "
        "everyone not assigned, or find the people in the other half who opened the app and would have seen it.",
        topic="reach-effect", level=4),
    fill("Of the users assigned to a campaign at random, 5.4% buy. Of those held back, 5.0% buy. Only 40% of the assigned users saw the "
         "campaign, and it cannot affect those who did not see it. For those who saw it, the campaign raised the buying rate by ____ "
         "percentage points (a whole number).",
         "1",
         "The gain over the whole assigned group was produced by only a part of it.",
         "The gain over everyone assigned is 0.4 points. It comes from 40% of them, so for that part it is 0.4 / 0.4 = 1 point. "
         "This keeps the random comparison and avoids setting viewers against non-viewers.",
         topic="reach-effect", level=4),
    # ---------------------------------------------------------------- echo-chambers
    fill("A feed shows Imran 40 posts about a new road. 30 of them share his own view and the others oppose it. The share of "
         "opposing posts is ____ percent (a whole number).",
         "25",
         "First find how many posts oppose his view.",
         "10 of 40 posts oppose his view: 10 / 40 = 25%.",
         topic="echo-chambers", level=1),
    mcq("An echo chamber is a setting in which a person meets almost only views like their own. Opinions in a town are split about "
        "evenly on a plan. Whose reading comes closest to an echo chamber?",
        ["Tara: 19 posts for her view, 1 against it", "Uma: 11 posts for her view, 9 against it",
         "Vik: 5 posts for his view, 15 against it", "Wali: 2 posts, one for and one against"], 0,
        "Who hardly meets the other side?",
        "95% of what Tara reads repeats her own view, while the town is split evenly. Vik mostly reads the other side, and Wali reads "
        "little but in balance.",
        topic="echo-chambers", level=1),
    tf("All of Rohan's online friends share his view on a topic. This alone shows that he never meets the opposite view.", False,
       "Where else do people come across opinions?",
       "Family, colleagues, television, news sites and search bring in views as well. A list of friends describes one source, "
       "not everything that a person sees.",
       topic="echo-chambers", level=1),
    out("""
side = {"A": "x", "B": "x", "C": "x", "D": "y", "E": "y"}
links = ["AB", "AC", "BC", "DE", "CD"]
across = sum(side[a] != side[b] for a, b in links)
inside = len(links) - across
print(across, (across - inside) / len(links))
""",
        ["1 -0.6", "1 0.6", "1 0.2", "4 0.6"], 0,
        "Which links join an x to a y?",
        "Only C-D joins the two sides, so 1 link goes across and 4 stay inside: (1 - 4) / 5 = -0.6. The score runs from -1 "
        "(all links inside) to +1 (all across). 0.2 is the plain share of links that go across.",
        diagram="""
A --- B
 \\   /
   C ----- D --- E
 side x      side y
""",
        topic="echo-chambers", level=2),
    mcq("In a town, 90% of the people support a new park. A resident who supports it sees a feed in which 90% of the posts support "
        "it. What does the feed show about an echo chamber?",
        ["Little: it matches the opinions in the town", "Much: nine posts in ten repeat her own view",
         "Much: a fair feed would show 50% of each view", "Little: 90% is below the limit for a chamber"], 0,
        "What would a random sample of the town's posts look like?",
        "A feed drawn at random from the town would look the same. One-sidedness means something only against a baseline: the "
        "opinions that are available around the person.",
        topic="echo-chambers", level=2),
    mcq("30% of the posts that a platform shows its users come from the other side, but only 5% of the posts they open do. What do "
        "these two numbers suggest?",
        ["Other views are shown, and users mostly pass them by", "Other views are hidden, and users have to search for them",
         "Users open other views more often than their own ones", "Users open so few posts that no share can be worked out"], 0,
        "Compare what is offered with what is chosen.",
        "The other side gets 30% of the places and only 5% of the opens, so much of the narrowing happens in the choice of what to "
        "open. Measuring only the clicks would have blamed the feed for all of it.",
        topic="echo-chambers", level=2),
    out("""
# share of posts from the other side, for four users
town_1 = [0.5, 0.5, 0.5, 0.5]
town_2 = [0.0, 0.0, 1.0, 1.0]
for t in (town_1, town_2):
    print(sum(t) / len(t), sum(x < 0.1 for x in t))
""",
        ["0.5 0\n0.5 2", "0.5 0\n0.5 0", "0.5 4\n0.5 2", "0.5 0\n0.25 2"], 0,
        "The second number counts users who see almost nothing from the other side.",
        "Both averages are 0.5. In town 2 half of the users see nothing from the other side, and the rest see nothing else. An average "
        "hides this, so report how the values are spread.",
        diagram="""
share from the other side
          0      0.5      1
town 1            oooo          mean 0.5
town 2    oo              oo    mean 0.5
""",
        topic="echo-chambers", level=3),
    out("""
# percent of posts from the other side; each stage picks from the last
share = [("all posts", 50), ("followed", 30), ("shown", 27), ("opened", 9)]
steps = list(zip(share, share[1:]))

points = max(steps, key=lambda s: s[0][1] - s[1][1])
factor = min(steps, key=lambda s: s[1][1] / s[0][1])
print(points[1][0], "/", factor[1][0])
""",
        ["followed / opened", "followed / followed", "opened / followed", "opened / opened"], 0,
        "For each step, work out the points lost and the fraction that is kept.",
        "In points, following loses most: 20, against 3 and 18. But opening works on the 27% that is left and keeps only a third of it, "
        "while following keeps 30 of 50. Each stage can only narrow what it receives, so compare by fraction. Which stage matters most "
        "differs between platforms, so measure every stage before you blame one.",
        question="The code names the stage that loses most percentage points, then the stage that keeps the smallest fraction. What does "
                 "this print?",
        topic="echo-chambers", level=3),
    mcq("A study draws the reposts of the 1% of users who post most about politics. Two groups appear with hardly any links between "
        "them. The headline reads: 'Users of this platform live in echo chambers.' What is the strongest objection?",
        ["It shows what very active users endorse, not what people read", "It shows two groups, and an echo chamber needs at least three",
         "It counts reposts, and these are too rare to be drawn as links", "It leaves out users' ages, which decide what they will repost"], 0,
        "Who is in the data, and what does a repost usually mean?",
        "A repost often signals approval, so few links across sides are expected even if everyone reads both. And the most active 1% are "
        "not the typical user. The headline needs data on what ordinary users see.",
        topic="echo-chambers", level=4),
    # ---------------------------------------------------------------- network-experiments
    mcq("An app gives a new video-call button to a random half of its users and compares calls per person in the two halves. Friends are "
        "often in different halves. What is the problem?",
        ["Users with the button also call friends in the other half", "Users with the button know that they were chosen at random",
         "Users without the button are fewer than users who have it", "Users in both halves should have been given the new button"], 0,
        "Does the button affect only its owner?",
        "A call involves two people, so the half without the button changes too. It no longer shows what life without the button is like. "
        "This is called interference, or spillover.",
        analogy="Testing a fertiliser on alternate rows of one field: the rain washes it into the other rows.",
        topic="network-experiments", level=1),
    tf("An app tests a larger font that each user sees only on their own screen. For this test, friendships between the two groups are "
       "much less of a worry than in a test of a new way to share posts.", True,
       "Which of the two changes reaches other people?",
       "A font has little effect on anyone but its reader. A sharing feature changes what friends receive, so the groups "
       "affect each other.",
       topic="network-experiments", level=1),
    out("""
usual = 10          # posts per user without the feature
own_effect = 5      # extra posts for a user who has it
from_friends = 3    # extra posts for a user whose friends have it

has_it = usual + own_effect + from_friends
friends_have_it = usual + from_friends
print(has_it - friends_have_it, has_it - usual)
""",
        ["5 8", "8 5", "8 8", "5 3"], 0,
        "What does the control group look like when its friends have the feature?",
        "Control users with friends who have the feature write 13 posts and not 10. The test shows 18 - 13 = 5, while giving it to everyone "
        "adds 18 - 10 = 8. Here the spillover hides part of the gain.",
        question="In a test, users of both groups have friends with the feature. What does this print?",
        diagram="""
nobody has it     10 |##########
control in test   13 |#############      gap seen: 5
has it            18 |##################  true gap: 8
""",
        topic="network-experiments", level=2),
    mcq("You test a group-study feature in an app used by students of 60 colleges. Most friendships are within one college. How should you "
        "choose who gets the feature?",
        ["Choose 30 colleges at random, and give it to all students there", "Choose half of the students in each college at random",
         "Choose the 30 colleges that ask for the feature first", "Choose one student from each pair of friends at random"], 0,
        "How can most friends end up on the same side without losing the random choice?",
        "Whole colleges keep most friends together, and chance decides which ones. Splitting students or pairs puts friends on opposite sides. "
        "Colleges that ask first are probably keener, so they are not a fair comparison.",
        topic="network-experiments", level=2),
    out("""
links = [(1, 2), (2, 3), (1, 3), (4, 5), (5, 6), (4, 6), (3, 4)]

def mixed(new):
    return sum((a in new) != (b in new) for a, b in links)

print(mixed({1, 3, 5}), mixed({1, 2, 3}))
""",
        ["5 1", "2 6", "1 5", "5 0"], 0,
        "Count the friendships with exactly one end in the new group.",
        "With {1, 3, 5}, only 1-3 and 4-6 have both ends on one side, so 5 of 7 are mixed. With {1, 2, 3}, only 3-4 is mixed. Groups of friends "
        "assigned together leave far fewer paths for spillover.",
        question="Six people form two circles of friends joined by one link. new holds those who get a new feature. What does this print?",
        diagram="""
1 --- 2        5 --- 4*
 \\   /          \\   /        * 4 is also linked to 3
   3              6
""",
        topic="network-experiments", level=2),
    fill("24 villages with about 500 people each take part in a test. In 12 villages everyone gets a radio programme, and in the others "
         "nobody does. The number of units that were assigned at random is ____ (a whole number).",
         "24",
         "Who or what did the coin toss decide about?",
         "The draw was made for villages, so there are 24 units and not 12,000. People in one village hear the same programme and share the same "
         "weather, prices and news.",
         topic="network-experiments", level=2),
    mcq("A test first assigned 40,000 students one by one. The new version assigns their 40 colleges. The effect looks just as large, but "
        "the result is now much less certain. Why?",
        ["Students of one college are alike, so 40 units carry less information", "Students of one college talk more, so the effect itself gets smaller",
         "Assigning whole colleges is not random, so no test can be done", "Assigning whole colleges adds spillover, so the noise gets larger"], 0,
        "How much new does the 1,000th student of the same college tell you?",
        "An exam week or a local event moves a whole college, so chance differences between 40 colleges do not average out as they do over 40,000 "
        "separate people. That is the price for less spillover. More, smaller groups help more than more students per group.",
        topic="network-experiments", level=3),
    tf("Whole towns were assigned at random, and people in one town are alike. An analysis that treats every person as separately assigned "
       "will usually give an uncertainty range that is too narrow.", True,
       "Does the formula think it has 20 units or 20,000?",
       "It counts far more independent information than there is, so chance differences between towns look like clear effects. Compare town "
       "averages, or use a method that knows about the towns.",
        analogy="Asking one family of ten about dinner is not the same as asking ten families.",
       topic="network-experiments", level=3),
    fill("Cities were assigned at random to have 0%, 50% or 100% of their users get a chat feature. The table gives messages per user and day. "
         "Launching the feature for everyone, compared with nobody having it, adds ____ messages per user and day (a whole number).",
         "8",
         "Which two rows describe 'nobody' and 'everybody'?",
         "Compare 18 in the 100% cities with 10 in the 0% cities: 8. The gap inside the 50% cities is only 16 - 12 = 4, because users without the "
         "feature already gain 2 from friends who have it.",
         code="share with feature   users with it   users without it\n  0%                      -               10\n 50%                     16               12\n100%                     18                -", lang="text",
         topic="network-experiments", level=3),
    mcq("You want to know two things about a feature: what it does for the user who has it, and what it does for that user's friends who do not. "
        "Which design is best suited to measure both?",
        ["Give it to different shares of users in different groups, and to none in some", "Give it to every user in half of the groups, and to no user in the other half",
         "Give it to a random half of the users, and ignore which group they belong to", "Give it to all users at once, and compare the week before with the week after"], 0,
        "To see the effect on friends, you need people without the feature in two kinds of places.",
        "Users without it in partly treated groups, set against users in untouched groups, show the effect on friends. Users with and without it "
        "inside one group show the rest. All-or-nothing groups give only the total of the two.",
        topic="network-experiments", level=4),
    mcq("A feature goes to a random half of all users. Among users WITHOUT it, those who have at least one friend with it post twice as much as "
        "those who have none. Is this the effect of spillover?",
        ["Not shown: users with more friends more often have such a friend", "Not shown: users without the feature cannot be affected by it",
         "Shown: the feature was given out at random, so groups are alike", "Shown: users with such a friend see the feature and copy its use"], 0,
        "How likely is it that a user with 1 friend, or with 100 friends, has none with the feature?",
        "The feature is random, but having a friend with it is not equally likely for all: about 1/2 with 1 friend and almost certain with 100. "
        "So the comparison sets sociable users against isolated ones. Compare users with equally many friends.",
        diagram="""
friends   chance that at least one has the feature
   1        50%
   3        88%
  10        99.9%
""",
        analogy="People who own more lottery tickets are more likely to hold a winning one.",
        topic="network-experiments", level=4),
    # ---------------------------------------------------------------- ethics
    mcq("A company pays a popular cook to praise its pans in a video. What is the honest way to publish it?",
        ["Say at the start of the video that it is paid for", "Mention the payment if a viewer asks in a comment",
         "Leave the payment out if the cook likes the pans", "Put the payment on a page of the company's website"], 0,
        "When does a viewer need to know it?",
        "Viewers weigh praise differently when they know it was paid for, so they need to know it while they watch. Liking the product does not "
        "remove the reason to tell them.",
        topic="ethics", level=1),
    tf("A blogger got a phone for free in return for a review. No money was paid, so readers do not need to be told.", False,
       "Would the gift matter to you as a reader?",
       "A free phone can colour a review just as money can. Readers should be told about any gift, payment or family tie that they would "
       "want to know about when judging the review.",
       topic="ethics", level=1),
    mcq("A health office wants more people to come to a vaccination camp. Which message persuades without misleading anyone?",
        ["'Free camp on Sunday, 9 to 1. Possible side effects are listed here.'", "'Only 3 places left!' (There are several hundred places.)",
         "'All your neighbours have signed up.' (About a tenth of them have.)", "'A mother writes...' (The office wrote the story and does not say so.)"], 0,
        "Which one would still work if people knew everything about it?",
        "It gives true and useful facts and leaves the choice to the reader. The others invent a shortage, a crowd or a witness. A good purpose "
        "does not make a false claim true, and it costs trust when it comes out.",
        topic="ethics", level=1),
    mcq("Researchers want to find out if a gloomier news feed lowers people's mood. Which plan respects the people in the study best?",
        ["Ask for volunteers, explain the risk, and let them stop at any time", "Change the feed quietly, and tell everybody about it a year later",
         "Change the feed quietly, since the terms of use allow many changes", "Ask for volunteers, but hide the risk so that nobody is put off"], 0,
        "What does a person need in order to agree freely?",
        "Consent needs three things: knowing what will happen, understanding the risk, and being free to refuse or leave. If some detail must "
        "be held back for the study to work, an independent review should agree first and people should be told soon after.",
        topic="ethics", level=2),
    tf("A user who once accepted a platform's long terms of use has thereby given informed consent to an experiment on their mood.", False,
       "Did the user know that there would be an experiment?",
       "Few people read such terms, and a general sentence about research says nothing about this experiment or its risks. A ticked "
       "box does not show that the person understood and agreed.",
       topic="ethics", level=2),
    out("""
posts = ["Love this tea! #ad",
         "#ad Great shoes for the rain",
         "My honest pick for monsoon walks this year #ad"]
shown = 20      # characters visible before 'more'
print(["#ad" in p[:shown] for p in posts])
""",
        ["[True, True, False]", "[True, True, True]", "[False, True, False]", "[True, False, False]"], 0,
        "Is the whole label inside the first 20 characters?",
        "The first post is 18 characters long, so its label is visible. In the third the label comes at the very end, where most readers never "
        "see it. A label that is hidden behind 'more' does not do its job.",
        question="A phone shows only the beginning of each post. The code checks whether the advert label can be seen. What does it print?",
        topic="ethics", level=2),
    out("""
change = {"adults": [2] * 8, "under_18": [-5] * 2}   # one number per person
everyone = change["adults"] + change["under_18"]
print(sum(everyone) / len(everyone))
for group, values in change.items():
    print(group, sum(values) / len(values))
""",
        ["0.6\nadults 2.0\nunder_18 -5.0", "-1.5\nadults 2.0\nunder_18 -5.0", "2.6\nadults 2.0\nunder_18 -5.0", "0.6\nadults 1.6\nunder_18 -1.0"], 0,
        "Add up the changes of all ten people first.",
        "The total is 16 - 10 = 6 over 10 people: 0.6. The average looks good while both young users are clearly worse off. -1.5 averages the two "
        "group averages and ignores their sizes. Always look at the groups, above all at vulnerable ones.",
        question="A new feed is tried on 10 people, and the change in a wellbeing score is recorded. What does this print?",
        topic="ethics", level=3),
    mcq("A model for a loan app finds that people who check their balance many times at night respond best to loan adverts. The team wants to send "
        "them more. What is the main ethical concern?",
        ["The model may have found people in distress, not people it helps", "The model uses the time of day, which is never a useful signal",
         "The model may send too few adverts to people who sleep at night", "The model finds people who respond, which adverts should not aim at"], 0,
        "Why might someone check their balance at 2 a.m.?",
        "A strong response can be a sign of need or panic. Aiming at such moments uses a weakness and can push people deeper into debt. Check what "
        "happens to those who accept, and leave such signals out.",
        analogy="Selling umbrellas in the rain is service; selling them at ten times the price to someone who is soaked is not.",
        topic="ethics", level=3),
    mcq("A prompt that offers a helpline is known to help people in distress. A team has a new version and wants to know if it is better. Which "
        "test is easiest to defend?",
        ["New prompt against current one, stopping if one does clear harm", "New prompt against no prompt, as this gives the largest contrast",
         "New prompt for everyone, then compare with last year's figures", "New prompt against current one, with no look until the very end"], 0,
        "What would the people in the comparison group lose?",
        "Nobody should lose help that is known to work, so compare with the current prompt. A stopping rule set in advance protects "
        "people if one version does harm. Last year's figures differ for many other reasons, so that plan risks harm and "
        "teaches little.",
        topic="ethics", level=4),
    mcq("A company forbids targeting people by illness. Its model never sees health data and is trained only to raise clicks. Later, adverts for a "
        "'miracle cure' go mostly to people who are ill. What is the best lesson?",
        ["Check who is reached, as other signals can stand in for a banned one", "Check the inputs again, as someone must have added the health data",
         "Raise the click target, as more clicks would spread the adverts out", "Remove the model's inputs one by one until it stops getting clicks"], 0,
        "Could pages visited or groups joined give away the same thing?",
        "Searches, groups and purchases can reveal an illness, and a model that is rewarded for clicks will use them. Leaving a column out does not "
        "guarantee the outcome. Measure who gets the adverts, limit what may be advertised, and rethink the goal.",
        topic="ethics", level=4),
]
