from helpers import mcq, tf, out, fill, lesson

SUBJECT = "soc-communities"

TOPICS = [
    ("meaning", "What a community is, and groups that overlap"),
    ("cuts", "Cuts and conductance"),
    ("modularity", "Modularity by hand"),
    ("merging", "Merging groups and removing bridges"),
    ("label-prop", "Label propagation"),
    ("judging", "Judging a grouping"),
    ("bipartite", "Two kinds of nodes and projections"),
    ("link-scores", "Scoring pairs that may link"),
    ("link-eval", "Testing link prediction honestly"),
    ("suggestions", "Friend suggestions and their harms"),
]

LESSONS = {
    "meaning": lesson(
        "A network is a set of nodes (people, accounts) joined by links. Some parts are knitted more tightly than "
        "others. Finding those parts shows circles that nobody wrote down.",
        ["A community is a set of nodes with more links among themselves than you would expect from how many links "
         "each of them has.",
         "It does not have to be complete. A set where everybody is linked to everybody is a clique, which is much "
         "stricter.",
         "Sharing a hobby or a city is a fact about profiles. Without extra links between the people it is not a "
         "network community.",
         "Look at two counts: links with both ends inside the set, and links that leave it.",
         "Real groups overlap: old classmates, neighbours and a cricket club can share members. A method that gives "
         "each person one label has to ignore that."],
        example="""
links = ["PQ", "QR", "RS", "SP", "ST", "TU"]
group = "PQRS"
both = [x for x in links if x[0] in group and x[1] in group]
print(both)             # ['PQ', 'QR', 'RS', 'SP']
print("PR" in links)    # False
""",
        trap="Judging a group by its inside links alone. Forty inside links are many for ten quiet people and few "
             "for ten people with thousands of links each."),
    "cuts": lesson(
        "To say how well a group is separated from the rest, count the links you would have to cut, then compare "
        "that with the size of the group.",
        ["The degree of a node is its number of links. The volume of a set is the sum of the degrees of its members.",
         "The cut of a set is the number of links with one end inside and one end outside.",
         "Volume = 2 x inside links + cut, because an inside link is counted at both of its ends.",
         "Conductance = cut / volume, using the smaller volume of the two sides. 0 means no link leaves; values near "
         "1 mean that nearly all links leave.",
         "The cut alone is a poor guide: one person hanging on a single link has a cut of 1 but is no community."],
        example="""
a set with 7 inside links and 6 links going out
volume of the set   = 2 x 7 + 6 = 20
volume of the rest  = 80
conductance         = 6 / 20 = 0.3   (20 is the smaller one)
""",
        lang="text",
        trap="Dividing by the number of links that touch the set. Conductance uses the sum of degrees, in which every "
             "inside link counts twice."),
    "modularity": lesson(
        "Modularity gives a whole grouping one number: how many more links fall inside the groups than chance would "
        "put there. You can work it out by hand for a small network.",
        ["In words: (links inside groups - links expected inside) / all links. Expected means: same degrees, but "
         "random partners.",
         "As a formula, add up over the groups: inside links / m - (sum of degrees / 2m) squared. Here m is the "
         "number of links in the network.",
         "The square makes size expensive: a group with twice the sum of degrees has an expected share four times as "
         "large.",
         "A higher value means a clearer grouping of the same network. Values from different networks are hard to "
         "compare.",
         "It has a blind spot: in a big network it prefers to join small groups that share only a link or two."],
        example="""
two separate triangles, each one a group
m = 6 links     degrees in a group: 2 + 2 + 2 = 6
one group:   3 / 6 - (6 / 12) squared = 0.5 - 0.25 = 0.25
both groups: 0.25 + 0.25 = 0.5
""",
        lang="text",
        trap="Stopping at the share of links inside the groups. One big group has a share of 100 percent, so without "
             "the expected part it would always win."),
    "merging": lesson(
        "There are two simple ways to find groups: start with single nodes and join them, or start with everything and "
        "take away the links that hold the parts together.",
        ["Greedy merging starts with every node alone. In each step it joins the two groups whose union raises "
         "modularity the most.",
         "Greedy means taking the best step now. A merge is not undone later, so the end result can miss the best "
         "grouping.",
         "A bridge is a link whose removal splits the network into separate parts.",
         "Links between groups carry many shortest paths, because every trip from one group to the other must use "
         "them. Removing the busiest link again and again pulls the groups apart.",
         "Both ways give a series of groupings. A common choice is the one with the highest modularity."],
        example="""
A       D
| \\   / |
|  C-E  |      6 people, C-E is the only way across
| /   \\ |
B       F

trips from {A, B, C} to {D, E, F}: 3 x 3 = 9, all use C-E
""",
        lang="text",
        trap="Working out the busiest links once and removing them in that order. After each removal the paths change, "
             "so the counts have to be made again."),
    "label-prop": lesson(
        "Imagine that everybody copies the badge that most of their friends wear. After a few rounds each tight circle "
        "wears one badge. That is label propagation.",
        ["At the start every node has its own label. Then the nodes are visited one after another.",
         "A visited node takes the label that is most common among its neighbours. Its own label does not vote in the "
         "basic version.",
         "If two labels are equally common, a tie rule decides, for example the smallest label or a random one.",
         "It stops when no visit changes a label. Nodes with the same label form a group; nobody had to say how many "
         "groups there are.",
         "Each round only looks at every link, so it is fast. The price: another order or tie rule can give other "
         "groups."],
        example="""
neighbours = {"P": ["Q", "R", "S"]}
label = {"P": 9, "Q": 4, "R": 4, "S": 7}
seen = [label[n] for n in neighbours["P"]]
label["P"] = max(sorted(set(seen)), key=seen.count)
print(seen, label["P"])       # [4, 4, 7] 4
""",
        trap="Using the labels from the start of the round after some have already changed. When nodes are visited one "
             "by one, each visit uses the current labels."),
    "judging": lesson(
        "Every method returns groups, even when there are none to find. So you need ways to check a grouping, with or "
        "without a known answer.",
        ["Group names mean nothing. If two answers put the same people together, they agree, whatever the numbers "
         "are.",
         "Purity: in each found group count the members of its most common true group, add these up and divide by all "
         "people.",
         "Purity tends to rise as the groups get smaller, so read it together with the number of groups.",
         "Without known answers, test stability: disturb the data slightly and check that the same people still end up "
         "together.",
         "A known label such as a school is one way to divide people. The links may follow a different, equally real "
         "division."],
        example="""
found group 1: red red red blue      most common: 3
found group 2: blue blue             most common: 2
purity = (3 + 2) / 6 = 0.83
""",
        lang="text",
        trap="Taking a high modularity as proof. It says the links are clumped; it does not say that the clumps mean "
             "anything to the people in them."),
    "bipartite": lesson(
        "Much social data is not person to person. It is people and groups, buyers and products, actors and films. "
        "Turning it into a person network is easy, and easy to misread.",
        ["A bipartite network has two kinds of nodes, and links only run between the kinds, such as from a member to "
         "a club.",
         "A projection keeps one kind and links two of its nodes when they share at least one node of the other "
         "kind.",
         "A club with n members becomes n(n - 1)/2 links in the projection, so big clubs swamp the small ones.",
         "A projected link says 'both were in the same club'. It does not say that the two have met.",
         "Keep a weight, such as the number of shared clubs, or count a shared big club for less than a shared small "
         "one."],
        example="""
from itertools import combinations
clubs = {"choir": ["Ila", "Om"],
         "yoga": ["Om", "Jo", "Tara"]}
for club, people in clubs.items():
    print(club, list(combinations(people, 2)))
# choir [('Ila', 'Om')]
# yoga [('Om', 'Jo'), ('Om', 'Tara'), ('Jo', 'Tara')]
""",
        trap="Reading a projected network as friendships. One mailing list with everybody on it links everybody to "
             "everybody."),
    "link-scores": lesson(
        "Which two people will be linked next? A simple and strong clue is the people they both know already. Three "
        "scores use this clue in different ways.",
        ["Link prediction gives a score to pairs that are not linked now. A higher score means a link is more likely "
         "to appear, or is missing from the data.",
         "Common neighbours: count the friends the two share.",
         "Jaccard: shared friends / all different friends of the two. It corrects for people who simply have many "
         "friends.",
         "Adamic-Adar: every shared friend adds 1 / log(number of friends that person has). The natural log is usual.",
         "So under Adamic-Adar a shared friend who knows few people counts more than one who knows everybody."],
        example="""
import math
ana, bo = {"Cy", "Di", "Ed"}, {"Di", "Ed", "Flo", "Gus"}
shared = ana & bo
print(len(shared))                             # 2
print(len(shared) / len(ana | bo))             # 0.4
friends_of = {"Di": 3, "Ed": 50}
for p, n in friends_of.items():
    print(p, round(1 / math.log(n), 2))
# Di 0.91
# Ed 0.26
""",
        trap="Comparing values of different scores. A Jaccard of 0.4 is not weaker than an Adamic-Adar of 1.2: the scales "
             "differ. Compare pairs within one score."),
    "link-eval": lesson(
        "A link predictor always gives you a list. To know whether the list is any good, you have to play fair with "
        "time and with how rare new links are.",
        ["Pick a date. Compute scores from links made before it, and check them against links made after it.",
         "Later links must stay out of every count, also out of friend counts. Otherwise the answer leaks into the "
         "score.",
         "A network of n people has n(n - 1)/2 pairs, and nearly all of them never link. Accuracy is high for a model "
         "that always says no.",
         "Look at the top of the list: what share of the suggested pairs did link, and how does that compare with "
         "picking pairs at random?",
         "A pair that has not linked is not proof of a bad guess. They may link later, or know each other offline."],
        example="""
pairs, will_link = 50_000, 25
chance = will_link / pairs
print(chance)                      # 0.0005
hits, shown = 3, 200               # a model's top 200
print(hits / shown)                # 0.015
print(round(hits / shown / chance))     # 30
""",
        trap="Testing on as many linked as unlinked pairs and reporting that precision. In real use the unlinked pairs "
             "are far more numerous, and most of the precision disappears."),
    "suggestions": lesson(
        "'People you may know' is link prediction with a real person on each side. A correct guess can still do harm, "
        "so accuracy is not the only goal.",
        ["A suggestion is information. It says that the system sees a connection between you and that person.",
         "Clues such as shared contacts can expose what people keep apart: a doctor's patients, a reporter's source, "
         "an old and a new life.",
         "Address books uploaded by others can include people who never joined and never agreed.",
         "Friend-of-friend suggestions mostly add links inside circles that exist already, so the circles can close "
         "further.",
         "Useful guards: leave out sensitive clues before ranking, respect blocks in both directions, offer an "
         "opt-out, and mix in people from other circles."],
        example="""
what the app sees         what a suggestion may reveal
same clinic number        both are patients there
same new home wifi        the two live together
50 shared colleagues      same workplace, often harmless
""",
        lang="text",
        trap="Thinking that an ignored suggestion does no harm. The person has already seen the name, and the name was "
             "the secret."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- meaning
    mcq("In a network, nodes are people and links are friendships. What makes a set of people a community?",
        ["More links among them than their friend counts would suggest",
         "A direct link between every two people who are in the set",
         "The same number of friends for every person in the set",
         "The same city, age or hobby in the profile of each member"], 0,
        "Think about where the links fall, and what you would compare that with.",
        "A community is denser inside than chance would make it, given how many links the members have. A link between "
        "every two members is a clique, which is a far stricter demand.",
        analogy="A lively table at a wedding: far more talk within the table than across tables, though not everybody "
                "there talks to everybody.",
        topic="meaning", level=1),
    tf("A set of people can count as a community in a network only if every two of them are linked directly.", False,
       "Does everybody in your neighbourhood know everybody else in it?",
       "That would be a clique. A community needs clearly more inside links than expected, but some pairs inside it may "
       "have no link.",
       topic="meaning", level=1),
    fill("The network has the links listed below. How many of them have both ends inside the group A, B, C, D? "
         "____ (a whole number)", "5",
         "Go through the links one by one and drop each one that names a person outside the group.",
         "A-B, A-C, B-D, C-D and A-D stay inside. D-E and C-F leave the group, and E-F lies wholly outside it.",
         code="""
A-B   A-C   B-D   C-D
A-D   D-E   E-F   C-F
""", lang="text",
         diagram="""
A --- B
| \\   |
|  \\  |
C --- D       inside {A,B,C,D}: 5 links
|     |       leaving:          C-F, D-E
F --- E       outside:          E-F
""",
         topic="meaning", level=1),
    out('''
links = ["ab", "bc", "ca", "cd", "de", "ef", "fb"]
group = {"a", "b", "c"}
inside = leaving = 0
for x, y in links:
    ends = (x in group) + (y in group)
    if ends == 2:
        inside += 1
    elif ends == 1:
        leaving += 1
print(inside, leaving)
''',
        ["3 2", "3 4", "5 2", "3 1"], 0,
        "ends is the number of ends of the link that lie in the group: 0, 1 or 2.",
        "ab, bc and ca have both ends in the group. cd and fb have one end in it. de and ef have none, so neither counter "
        "moves for them.",
        topic="meaning", level=2),
    mcq("A marketing team lists 5,000 accounts that all follow the same cricket star and calls them a community. Among "
        "the 5,000 there are hardly any links. What is the fair description?",
        ["An audience with a shared interest, but not a network community",
         "A strong network community, since all of them share one interest",
         "A clique, since all of them can be reached through the same star",
         "Several network communities, one for each city in the profiles"], 0,
        "Which links would a community need, and does this set have them?",
        "Each person is tied to the star, not to the others. An audience does not talk among itself, so a message to one "
        "fan will hardly travel to the next.",
        diagram="""
audience:   f1  f2  f3  f4       community:  f1 -- f2
              \\  |  |  /                      | \\  / |
                 star                        f4 -- f3
""",
        topic="meaning", level=2),
    mcq("Asha has a family, a team at work and a choir, and is well linked in all three. A method gives every person "
        "exactly one group. What happens to Asha?",
        ["She lands in one of them and her other memberships vanish",
         "She is placed in all three of them, since she has links in each",
         "She is left without a group, as no single one fits her",
         "She makes the three circles merge into a single group"], 0,
        "One person, one label: how many circles can the output show for her?",
        "A method that splits people into separate groups has room for one label each. For overlapping circles you need a "
        "method that allows several memberships.",
        analogy="A database column `team_id` on the user table: fine for one team, but several teams need a join table.",
        topic="meaning", level=2),
    fill("Groups are built like this. Start with every triangle (three people all linked to each other). Two triangles "
         "belong to the same group if they share two people, and groups grow in this way. In how many groups is E? "
         "____ (a whole number)", "2",
         "List the triangles first, then check for each pair of them how many people they share.",
         "The triangles are ABE, BCE and EFG. ABE and BCE share B and E, so they form one group {A, B, C, E}. EFG shares "
         "only E with them, so it is a second group {E, F, G}, and E is in both.",
         code="""
links:  A-B   A-E   B-E   B-C   C-E   E-F   E-G   F-G
""", lang="text",
         diagram="""
A --- B --- C
 \\    |    /
  \\   |   /        group 1: A B C E
      E            group 2: E F G
     / \\
    F - G
""",
         topic="meaning", level=3),
    out('''
# the LINKS were grouped, not the people
groups = {"work": ["Asha-Bo", "Bo-Cy", "Asha-Cy"],
          "choir": ["Asha-Dev", "Dev-Eli"],
          "chess": ["Bo-Eli"]}
member = {}
for name, links in groups.items():
    for link in links:
        for person in link.split("-"):
            member.setdefault(person, set()).add(name)
print({p: len(member[p]) for p in ["Asha", "Bo", "Cy", "Dev"]})
''',
        ["{'Asha': 2, 'Bo': 2, 'Cy': 1, 'Dev': 1}", "{'Asha': 3, 'Bo': 3, 'Cy': 2, 'Dev': 2}",
         "{'Asha': 1, 'Bo': 1, 'Cy': 1, 'Dev': 1}", "{'Asha': 2, 'Bo': 1, 'Cy': 1, 'Dev': 2}"], 0,
        "member holds a set of group names for each person, so a name counts once.",
        "Each link belongs to one group, but a person has several links and can be in several groups: Asha has work and "
        "choir links, Bo has work and chess links. Grouping links is one neat way to get overlap. (3, 3, 2, 2 are the "
        "numbers of links.)",
        topic="meaning", level=3),
    mcq("In one network each shared circle gives two people a 50% chance of being linked, independently of any other "
        "circle. Two circles overlap: some people are in both. A method finds groups by looking for thinly linked zones "
        "between them. What goes wrong?",
        ["The overlap is the most densely linked zone, so no thin zone separates them",
         "The overlap has no links at all, so the two circles look far apart",
         "The overlap is as dense as each circle, so its people are dropped",
         "The overlap is linked at 25%, so it looks like a border of both"], 0,
        "Two people in the overlap share two circles. Work out their chance of being linked.",
        "Two chances of 50% give 1 - 0.5 x 0.5 = 75%. The overlap is denser than either circle, so a method that expects a "
        "thin border may merge the two or report the overlap as a group of its own.",
        diagram="""
chance that a pair is linked

[ circle 1 only ][  in both  ][ circle 2 only ]
      50%             75%            50%
""",
        topic="meaning", level=4),
    # ---------------------------------------------------------------- cuts
    mcq("Conductance compares the links that leave a group with the group's total number of link ends. What does a "
        "conductance close to 0 say about the group?",
        ["Only a small part of its links leads out of the group",
         "Only a small part of its members has any links at all",
         "Nearly all of its links lead to people outside it",
         "Nearly all of its members are linked to each other"], 0,
        "The links that leave are on top of the fraction.",
        "A small fraction means few leaving links for the size of the group: it is well separated. It does not say that "
        "every two members are linked.",
        topic="cuts", level=1),
    out('''
links = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("b", "d")]
left = {"a", "b"}
cut = 0
for x, y in links:
    if (x in left) != (y in left):
        cut += 1
print(cut)
''',
        ["3", "4", "2", "1"], 0,
        "The condition is true when exactly one of the two ends is in left.",
        "b-c, d-a and b-d have one end on each side. a-b lies inside left and c-d lies on the other side.",
        topic="cuts", level=1),
    fill("The volume of a set is the sum of its members' degrees (a person's degree is the number of links that person "
         "has). A set has 9 links inside it and 4 links that leave it. Its volume is ____ (a whole number).", "22",
         "Each link inside the set belongs to two members. How often does it show up in the sum?",
         "An inside link adds 1 to the degree of both ends, a leaving link adds 1 only once: 2 x 9 + 4 = 22. Adding 9 and "
         "4 to get 13 counts the inside links once only.",
         topic="cuts", level=2),
    out('''
def conductance(inside, cut, total_degree):
    volume = 2 * inside + cut
    return cut / min(volume, total_degree - volume)

print(conductance(inside=8, cut=4, total_degree=100))
''',
        ["0.2", "0.05", "0.5", "0.25"], 0,
        "Work out the volume first, then compare it with what is left of the 100.",
        "The volume is 2 x 8 + 4 = 20, and the rest has 80, so the result is 4 / 20 = 0.2. 0.05 divides by the larger side, "
        "0.5 divides by the 8 inside links, and 0.25 leaves the cut out of the volume.",
        topic="cuts", level=2),
    mcq("The degrees in a network add up to 100. Conductance divides the cut by the smaller of two volumes: the set's and "
        "the rest's. Which set in the table is best separated?",
        ["Set Q, whose conductance is 0.10",
         "Set R, whose conductance is 0.07",
         "Set P, whose conductance is 0.01",
         "Set S, whose conductance is 0.02"], 0,
        "For each set, work out the volume of the rest before you divide.",
        "P: 1 / 1 = 1. Q: 4 / 40 = 0.10. R: 6 / min(90, 10) = 0.60, not 6 / 90. S: 2 / min(5, 95) = 0.40. The other "
        "options come from dividing by the wrong number.",
        code="""
set   cut   volume
P      1       1
Q      4      40
R      6      90
S      2       5
""", lang="text",
        topic="cuts", level=3),
    mcq("To split a friend network into two, a program looks for the split that cuts the fewest links. Again and again it "
        "separates a single person from everybody else. Why?",
        ["Someone with one friend can be cut off by removing one link",
         "Someone with many friends is always linked to both of the halves",
         "Someone without friends has to be removed before the split",
         "Someone in the middle lies on most of the shortest paths"], 0,
        "What is the cheapest split of all if only the number of cut links matters?",
        "Loosely attached people make the cheapest cuts. Dividing by the volume (conductance) corrects this: the "
        "single person scores 1 / 1 = 1, the worst value there is.",
        diagram="""
        o - o        o - o
x ----- | X | - - -  | X |
        o - o        o - o
  cut 1       cut 1
  1/1 = 1     1/13 = 0.08  (much better)
""",
        topic="cuts", level=3),
    tf("With conductance = cut / the smaller of the two volumes, a set and the rest of the network always have the same "
       "conductance.", True,
       "Swap the two sides. What happens to the cut, and what happens to the smaller volume?",
       "The links between the sides are the same from either side, and so is the pair of volumes, of which the smaller is "
       "taken. Conductance describes the split, not one of its sides.",
       analogy="The length of a border is the same from whichever country you measure it.",
        topic="cuts", level=3),
    fill("Two groups in a very large network each have a volume of 50 and a cut of 10. There are 6 links between the two "
         "groups. The conductance of the two groups taken together as one set is ____ (a decimal with two places).", "0.08",
         "Of all the links that leave one group, which ones no longer leave the joined set?",
         "Volumes add up: 100. The 6 shared links were counted in both cuts and are now inside: 10 + 10 - 2 x 6 = 8. So "
         "8 / 100 = 0.08, better than the 0.20 of each group alone. Taking the 6 away only once gives 0.14.",
         topic="cuts", level=4),
    # ---------------------------------------------------------------- modularity
    mcq("Modularity scores a division of a network into groups. It takes the number of links inside the groups and "
        "compares it with something. With what?",
        ["The number expected if the same people linked at random",
         "The number possible if all members of a group knew one another",
         "The number of links that lead from group to group",
         "The number of people in the largest of the groups"], 0,
        "Many inside links are only impressive if chance would not produce them.",
        "The comparison is a random network in which everybody keeps their number of links. Only the surplus over that "
        "counts as evidence of groups.",
        topic="modularity", level=1),
    fill("Modularity = (links inside the groups - links expected inside by chance) / all links. A network has 20 links. 15 "
         "are inside the groups, and chance would put 9 there. The modularity is ____ (a decimal with one place).", "0.3",
         "Take the surplus first, then divide by all links of the network.",
         "(15 - 9) / 20 = 6 / 20 = 0.3. Dividing 15 by 20 gives 0.75, the plain share of inside links, which ignores what "
         "chance would do.",
         topic="modularity", level=1),
    out('''
m = 7                          # links in the whole network
groups = [(3, 7), (3, 7)]      # (links inside, sum of degrees)
q = 0
for inside, degrees in groups:
    q += inside / m - (degrees / (2 * m)) ** 2
print(round(q, 2))
''',
        ["0.36", "0.86", "0.18", "-0.14"], 0,
        "Each group gives 3/7 minus the square of 7/14.",
        "3/7 - 0.25 is about 0.18 for one group, and there are two of them: 0.36. 0.86 leaves out the expected part, and "
        "-0.14 forgets the square.",
        diagram="""
A           E
| \\       / |
|  C --- D  |     m = 7
| /       \\ |     degrees in {A,B,C}: 2 + 2 + 3 = 7
B           F
""",
        topic="modularity", level=2),
    fill("Modularity is the sum over the groups of: links inside / m - (sum of degrees in the group / 2m) squared, where m "
         "is the number of links. For the network below with the groups A, B, C, D and E, F, G, H it is ____ (a decimal "
         "with one place).", "0.3",
         "Count m, then for each group its inside links and the sum of its degrees.",
         "m = 10. Each group has 4 inside links and degrees that add up to 10: 4/10 - (10/20) squared = 0.4 - 0.25 = 0.15. "
         "Twice 0.15 is 0.3.",
         code="""
A --- B --- E --- F
|     |     |     |
|     |     |     |
C --- D --- G --- H
""", lang="text",
         topic="modularity", level=2),
    fill("Modularity is the sum over the groups of: links inside / m - (sum of degrees in the group / 2m) squared, where m "
         "is the number of links. If the whole network is put into one single group, the modularity is ____ (a whole "
         "number).", "0",
         "How many links are inside, and what do all the degrees of a network add up to?",
         "All m links are inside, so the first part is 1. All degrees together make 2m, so the second part is also 1, and "
         "1 - 1 = 0. One big group is no better than chance by definition.",
         topic="modularity", level=2),
    tf("The modularity of a grouping can be below zero.", True,
       "Put every person of a network in a group of their own. How many links are inside groups then?",
       "With everybody alone no link is inside a group, but the expected part is still subtracted, so the result is "
       "negative. Fewer links inside than chance would give means a value below zero.",
       topic="modularity", level=2),
    out('''
# 30 cliques of 5 people in a ring, one link from clique to clique
m = 30 * 10 + 30
def q(groups, inside, degrees):
    return groups * (inside / m - (degrees / (2 * m)) ** 2)

each_alone = q(30, 10, 22)
in_pairs = q(15, 10 + 10 + 1, 44)
print(round(each_alone, 2), round(in_pairs, 2), in_pairs > each_alone)
''',
        ["0.88 0.89 True", "0.88 0.79 False", "0.91 0.95 True", "0.88 0.44 False"], 0,
        "Compare what a pair gains (one more inside link) with the larger expected part it pays for.",
        "Joining neighbours lifts the inside share from 300/330 to 315/330 and the expected part only from 0.03 to 0.07. So "
        "modularity prefers pairs, although the 30 cliques are the obvious groups. 0.91 and 0.95 leave the expected part out.",
        diagram="""
 (K5)---(K5)---(K5)---(K5)--- ...  30 in a ring
 [ pair  ]     [ pair  ]           higher modularity
 [ 1 ] [ 2 ]   [ 3 ] [ 4 ]         what a person would say
""",
        topic="modularity", level=3),
    mcq("A program searches for the division with the highest modularity in a random network. It has 1,000 people "
        "with 6 links each on average, and no planted groups. The program reports a modularity of 0.4. How should you read that?",
        ["The search finds lucky clumps, so 0.4 here is no sign of groups",
         "The network must have groups, as chance alone would give 0.0",
         "The program is wrong, as random networks score below zero",
         "The search stopped too early, as the best value is near 1.0"], 0,
        "The expected value of a fixed grouping is one thing; the best of a huge number of groupings is another.",
        "For one grouping chosen in advance, chance gives about 0. Picking the best of countless groupings gives clearly "
        "more: about 0.4 at this size with 6 links each, and less when people have more links. Compare a real network with "
        "the best value of rewired copies.",
        analogy="Search long enough and you find a cloud that looks like a dog. It says more about the search than about "
                "the sky.",
        topic="modularity", level=3),
    fill("Two small groups each have degrees that add up to 20, and exactly one link joins them. Merging them changes the "
         "modularity by 1/m - (20 x 20) / (2 x m x m), where m is the number of links in the whole network. Merging raises "
         "the modularity as soon as m is larger than ____ (a whole number).", "200",
         "Set the change equal to zero and multiply both sides by m x m.",
         "1/m > 400 / (2 m x m) means m > 200. Beyond that size chance expects fewer than one link between the two, so a "
         "single real link looks like a strong tie. The groups did not change; only the network around them grew.",
         topic="modularity", level=4),
    mcq("Modularity = the sum over groups of: inside share - g x expected share, with g = 1 in the usual version. The "
        "larger g is, the more a group pays for its size. On a large network the usual version merges small teams that you "
        "know are separate. You raise g until the teams come apart. What does that do to the large true groups?",
        ["They may be split as well, since they too pay the higher price",
         "They stay whole, since only the merged teams pay the higher price",
         "They stay whole, since g changes the score but not the groups",
         "They grow larger, since the separated teams are added to them"], 0,
        "Look at the place of g in the sum. To which groups does it apply?",
        "A higher g tends to give more and smaller groups everywhere, not only where you want them. One setting serves "
        "one scale; if group sizes differ widely, no single value may suit all of them.",
        topic="modularity", level=4),
    # ---------------------------------------------------------------- merging
    mcq("Greedy merging looks for groups by joining smaller ones into larger ones. How does it start, and what does it do "
        "in each step?",
        ["Everyone alone; join the two groups that raise the score most",
         "Everyone together; split the group that has the most links",
         "Everyone alone; join the two groups that have the most people",
         "Everyone in random pairs; swap two people if the score rises"], 0,
        "Joining needs small pieces at the start, and greedy means the best step right now.",
        "It begins with one group per node and takes the merge that improves the score (usually modularity) most. "
        "Starting from the whole network and cutting is the other family of methods.",
        topic="merging", level=1),
    fill("A bridge is a link whose removal splits the network into two separate parts. The network below has exactly one "
         "bridge. Write it as its two letters in alphabetical order, without a space or dash: ____", "CE",
         "For each link ask: is there still another way round if it is gone?",
         "Without C-E there is no path from A, B, C, D to E, F, G. Every other link lies on a loop, so a way round remains.",
         code="""
A --- B         F
|     |       / |
|     |      /  |
D --- C --- E - G
""", lang="text",
         topic="merging", level=1),
    out('''
links = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d"), ("d", "e")]
links.remove(("c", "d"))
reached, todo = {"a"}, ["a"]
while todo:
    x = todo.pop()
    for p, q in links:
        for old, new in ((p, q), (q, p)):
            if old == x and new not in reached:
                reached.add(new)
                todo.append(new)
print(sorted(reached))
''',
        ["['a', 'b', 'c']", "['a', 'b', 'c', 'd', 'e']", "['a', 'b', 'c', 'd']", "['b', 'c']"], 0,
        "The loop walks along links, starting at a. Which link is missing?",
        "Without c-d the walk from a reaches only b and c. The link c-d was the bridge, and d and e now form a part of their "
        "own.",
        topic="merging", level=2),
    tf("Greedy merging takes the best merge at each step, so it always ends with the grouping that has the highest possible "
       "modularity.", False,
       "Can a merge that looked good early be taken back later?",
       "Merges are not undone, so an early choice can block a better grouping. Greedy methods give good answers "
       "quickly, with no promise of the best one.",
       analogy="Walking uphill in fog: always stepping up brings you to a top, but perhaps not to the highest one.",
        topic="merging", level=2),
    out('''
m = 10                       # links in the network
# pair: (links between them, degree sum of one, of the other)
pairs = {"P+Q": (1, 2, 2), "R+S": (2, 6, 7), "T+U": (0, 1, 1)}
gain = {}
for name, (between, d1, d2) in pairs.items():
    gain[name] = between / m - d1 * d2 / (2 * m * m)
print(max(gain, key=gain.get), min(gain, key=gain.get))
''',
        ["P+Q R+S", "R+S T+U", "P+Q T+U", "R+S P+Q"], 0,
        "Work out all three gains; the second part grows with the product of the degree sums.",
        "P+Q: 0.1 - 0.02 = 0.08. R+S: 0.2 - 0.21 = -0.01. T+U: 0 - 0.005 = -0.005. R+S has the most links between them, but "
        "with such high degrees chance would give even more.",
        topic="merging", level=3),
    mcq("One method removes the link that carries the most shortest paths, over and over. A programmer counts the paths "
        "once at the start and removes links in that order. Two groups are joined by two links, and only one of them "
        "is busy. What goes wrong?",
        ["Once the busy link is gone its paths move to the other, unseen",
         "Once the busy link is gone the two groups are already separated",
         "The quiet link is removed first, as it has the fewest paths",
         "The two links always tie, so the order of removal is random"], 0,
        "Where do the trips between the two groups go after the first removal?",
        "The second link becomes the only way across and should be next, but the old count still calls it quiet. The counts "
        "have to be made again after each removal, which is what makes the method slow.",
        diagram="""
before:   [group 1] ==== busy ==== [group 2]
                    ---- quiet ---

after:    [group 1] ==== quiet === [group 2]
                    (now all trips run here)
""",
        topic="merging", level=3),
    out('''
# remove the busiest link, count all shortest paths again, repeat
def steps(people, links):
    one_count = people * links       # paths from everybody
    removals = links                 # in the worst case, all of them
    return removals * one_count

print(steps(2000, 10000) // steps(1000, 5000))
''',
        ["8", "4", "2", "16"], 0,
        "Write the total as a product of people and links. How often does each one occur in it?",
        "The work is links x links x people, and all three factors double: 2 x 2 x 2 = 8. With a thousand times the people and "
        "links it is a billion times the work, so large networks need another method.",
        topic="merging", level=3),
    mcq("A fast method moves people one at a time to the group that raises modularity most, until no move helps. One group "
        "in the result consists of two parts with no link between them. How can that happen?",
        ["Someone who connected the parts was moved to another group later",
         "Someone without any links was placed at random in this group",
         "The two parts were joined because they have the same sum of degrees",
         "The two parts were linked, and the method deleted those links"], 0,
        "Moves look at one person. Who checks what the move does to the group left behind?",
        "Say X alone ties two triangles together. Later three other friends of X form a group, and X moves there because that "
        "raises the score. No single move of the people left behind helps, so they keep one label. Check that found groups "
        "are connected; some methods add a refining step for this.",
        diagram="""
before:  a - a - X - b - b      one group, X holds it together
after:   a - a       b - b      X went to another group,
                                the halves share a name
""",
        topic="merging", level=4),
    # ---------------------------------------------------------------- label-prop
    mcq("In label propagation every node of a network starts with a label of its own. What does a node do when its turn "
        "comes?",
        ["It takes the label that most of its neighbours have",
         "It takes the label of the neighbour with most links",
         "It gives its own label to each one of its neighbours",
         "It takes the label that is rarest in the whole network"], 0,
        "Think of a person who goes along with the friends around them.",
        "The most common label among the neighbours wins. Repeated over the network, tightly linked parts settle on one "
        "label each.",
        analogy="Moving to a new town and picking up the accent that most people around you have.",
        topic="label-prop", level=1),
    tf("Before running label propagation you have to decide how many groups it should find.", False,
       "What does the method start with, and when does it stop?",
       "It starts with one label per node and stops when no label changes. The number of labels left over is the number of "
       "groups. Not having to choose it is one of the method's attractions.",
       analogy="Nobody decides in advance how many circles of talk a party will have.",
        topic="label-prop", level=1),
    fill("Label propagation on the network below: every node starts with its own letter as its label. Visit A, B, C, D, E in "
         "this order, once. Each takes the most common current label of its neighbours; in a tie the letter that comes "
         "latest in the alphabet wins. The label of D after its visit is ____ (one letter).", "E",
         "Write down the five labels and update them one at a time, using the newest values.",
         "A sees B, C and takes C. B sees C, C and takes C. C sees A = C, B = C, D = D and takes C. D sees C = C, E = E: a "
         "tie, and E is later. Then E sees only D, which now has E.",
         code="""
links:  A-B   A-C   B-C   C-D   D-E
""", lang="text",
         diagram="""
visit   A  B  C  D  E
start   A  B  C  D  E
A       C  B  C  D  E
B       C  C  C  D  E
C       C  C  C  D  E
D       C  C  C  E  E     two groups: ABC and DE
E       C  C  C  E  E
""",
         topic="label-prop", level=2),
    mcq("You run a library's label propagation twice on the same network with different random seeds and get different "
        "groups. What is the usual reason?",
        ["The visiting order and the choice in ties are random",
         "The links are drawn at random before each of the runs",
         "The method needs the same number of groups both times",
         "The labels are rounded in another way in the two runs"], 0,
        "Which decisions does the rule itself leave open?",
        "'Take the most common label' does not say who goes first or what to do in a tie. Early choices spread, so runs can "
        "end differently. Fix the seed to repeat a run, and compare several runs before you trust one.",
        topic="label-prop", level=2),
    out('''
near = {"a": "bc", "b": "ac", "c": "abd",
        "d": "cef", "e": "df", "f": "de"}
def groups(tie):                     # tie is min or max
    label = {n: n for n in near}
    for _ in range(5):
        for n in "abcdef":
            seen = [label[x] for x in near[n]]
            top = max(seen.count(s) for s in seen)
            label[n] = tie(s for s in seen if seen.count(s) == top)
    return len(set(label.values()))
print(groups(min), groups(max))
''',
        ["1 2", "2 2", "2 1", "1 1"], 0,
        "Two triangles joined by c-d. Trace the visit of d under both rules: it sees three different labels.",
        "With min, a, b and c take b; then d sees b, e, f and takes b too, and the label floods the second triangle. With "
        "max, d takes f and the triangles stay apart. The network is the same; only the tie rule differs.",
        diagram="""
a           e
| \\       / |      min:  b b b b b b   one group
|  c --- d  |      max:  c c c f f f   two groups
| /       \\ |
b           f
""",
        topic="label-prop", level=3),
    out('''
near = {"hub": ["p", "q", "r"], "p": ["hub"], "q": ["hub"], "r": ["hub"]}
label = {"hub": 1, "p": 2, "q": 2, "r": 2}
for step in range(3):
    new = {}
    for n in near:
        seen = [label[x] for x in near[n]]
        new[n] = max(seen, key=seen.count)
    label = new                  # everybody changes at once
print(label["hub"], label["p"])
''',
        ["2 1", "1 2", "2 2", "1 1"], 0,
        "Do the first step on paper: what does the hub see, and what do the others see at the same moment?",
        "Each step swaps the two labels: (1, 2), (2, 1), (1, 2), (2, 1). It would never settle. Visiting nodes one after "
        "another breaks the swing, because the second node already sees the first one's new label.",
        analogy="Two people in a corridor who both step aside to the same side, again and again.",
        topic="label-prop", level=3),
    tf("If every node of a network already has the same label, label propagation changes nothing, however clear the groups in "
       "the network are.", True,
       "Which labels can a node see among its neighbours in that situation?",
       "Each node sees only the one label and keeps it. So 'nothing changes any more' means the process has stopped, not "
       "that the groups are right.",
       topic="label-prop", level=3),
    mcq("Label propagation on a dense follower network gives one label to 97% of the accounts. A colleague concludes that "
        "the network has no communities. What is the best reply?",
        ["One label can flood real groups through links between them; try a second method",
         "One label for most accounts proves it, since the method stopped there by itself",
         "One label comes from too few rounds; with more of them the groups will appear",
         "One label means each account follows all others, so check the data for errors"], 0,
        "What happens at a border where a few ties happen to go the wrong way?",
        "Once a label wins on both sides of a border, nothing brings the other back, and more rounds cannot create new "
        "labels. The flood is a known weakness, so compare with a method that uses a score, or limit how far a label travels.",
        topic="label-prop", level=4),
    mcq("You have run label propagation 50 times on one network, with different orders. The label numbers have no meaning, "
        "and the groups differ in places. How do you get one more reliable grouping out of the runs?",
        ["Count for each linked pair how often they share a group, then group again",
         "Average the 50 label numbers of each person, then round to the nearest",
         "Take for each person the label number that was the most common in the runs",
         "Keep the run that gave the most groups, since it lost the fewest labels"], 0,
        "What stays comparable between two runs when the numbers are arbitrary?",
        "Being together in a group is comparable; the number 17 is not. Pairs that are together in nearly all runs form the "
        "stable core, and people who switch sides show where the borders are unsure.",
        topic="label-prop", level=4),
    # ---------------------------------------------------------------- judging
    tf("The true groups are called 1 and 2. A method puts exactly the same people together, but calls the groups 2 and 1. "
       "So it has placed everybody wrongly.", False,
       "Is the name of a group part of the answer?",
       "Group names are arbitrary. What counts is who is with whom, and that agrees completely. A plain comparison of the "
       "two label columns would report 0% here, so do not use one.",
       topic="judging", level=1),
    out('''
from collections import Counter
found = [["red", "red", "blue"],
         ["blue", "blue", "blue", "red"],
         ["green"]]
right = sum(Counter(g).most_common(1)[0][1] for g in found)
print(right, sum(len(g) for g in found))
''',
        ["6 8", "3 8", "6 3", "5 8"], 0,
        "For each list, how many members have its most common colour?",
        "The largest counts are 2, 3 and 1, together 6 of 8 people: a purity of 0.75. The single green one counts as right "
        "although a group of one shows nothing.",
        topic="judging", level=2),
    mcq("Purity checks for each found group how large its most common true group is. Someone reports a purity of 100% for a "
        "network of 500 people. Which cheap trick would always reach that?",
        ["Put each person in a group of their own",
         "Put all the people together in one group",
         "Put the people at random in two groups",
         "Put people with equal degree in one group"], 0,
        "Which groups can never contain two people who do not belong together?",
        "A group of one is always pure. So purity needs the number of groups beside it, or a measure that also punishes "
        "splitting people who belong together.",
        analogy="A school where every class has one pupil can say that no class mixes good and weak pupils.",
        topic="judging", level=2),
    mcq("You have a grouping of a call network and no known answer to compare it with. Which test tells you most about "
        "whether you can rely on the groups?",
        ["Change a few links, run again, and see which groups stay",
         "Run the same code again on the same data with the same seed",
         "Count the groups and check that the number is a round one",
         "Check that every single person was given a group number"], 0,
        "Real calls could easily have been a little different. Should the groups then be different?",
        "Groups that fall apart when 2% of the links change rest on noise. The same code, data and seed give the same "
        "result whether the groups are good or not.",
        topic="judging", level=2),
    tf("A high modularity shows that the groups found mean something to the people in them.", False,
       "What goes into the formula: links, or what people say about themselves?",
       "It measures how the links are clumped, nothing else. Clumps can come from a shared office, a data error or a mailing "
       "list. Whether they mean something has to be checked with outside knowledge.",
       topic="judging", level=2),
    out('''
from itertools import combinations
true_group = ["law", "law", "law", "art"]     # one found group
pairs = list(combinations(true_group, 2))
together = [a == b for a, b in pairs]
print(sum(together), len(pairs))
''',
        ["3 6", "3 4", "6 6", "9 12"], 0,
        "How many pairs can 4 people form, and in how many of them is nobody from art?",
        "Of 6 pairs, the 3 with the art student are wrong. So 75% of the people are in the right company, but only 50% of the "
        "pairs. Pairs are stricter, because one wrong person spoils several.",
        topic="judging", level=3),
    out('''
from itertools import combinations
truth = {n: n % 10 for n in range(100)}       # 10 true groups
found = [[n, n + 1] for n in range(0, 100, 2)]  # 50 couples
purity = sum(max(sum(truth[a] == truth[b] for b in g)
                 for a in g) for g in found) / 100
good = sum(truth[a] == truth[b]
           for g in found for a, b in combinations(g, 2))
print(purity, good)
''',
        ["0.5 0", "1.0 50", "0.0 0", "0.5 50"], 0,
        "Take the first couple, 0 and 1. Do they share a true group? What is the purity of two people who do not?",
        "No couple belongs together, so there are 0 good pairs. Still each couple has a 'most common' true group of one "
        "person out of two, which gives a purity of 0.5. For tiny groups the lowest possible purity is already high.",
        topic="judging", level=3),
    mcq("A method finds four clear and stable groups in a company's chat network. They do not match the departments in the "
        "staff list. What is the soundest conclusion?",
        ["Chat may follow another division, such as projects or offices",
         "The method failed, as departments are the true groups here",
         "The staff list is out of date and should follow the chats",
         "The network has no groups, or they would match some column"], 0,
        "Is a column in a table the only way in which people can be divided?",
        "A profile column is one view, not the truth. Clear and stable groups that differ from it raise a question: which "
        "other fact explains them? Try project, building or shift before you blame the method.",
        topic="judging", level=3),
    mcq("Method A searches for the grouping with the highest modularity. Method B uses another idea. A team compares the two "
        "by modularity, A wins, and they conclude that A finds the better groups. What is wrong?",
        ["The judge is the very thing A was built to raise, so A starts ahead",
         "The judge is only defined for groupings that A itself has produced",
         "The judge prefers small groups, and B always returns large ones",
         "The judge depends on the group numbers, and those differ for A and B"], 0,
        "What would you say of a runner who also designed the race?",
        "The result shows that A is good at its own goal. For a fair comparison use something neither method optimised: "
        "planted groups, stability, or how well held-back links are predicted.",
        topic="judging", level=4),
    mcq("An agreement score from 0 to 1 compares found groups with 10 known groups of 100 people each. In one test, method A "
        "finds 200 groups and scores 0.40; method B finds 12 and scores 0.38. Then the people are shuffled at random among "
        "the found groups, many times: on average A still scores 0.25 and B 0.02. Which method gives better evidence that it "
        "sees the known groups?",
        ["B, because far less of its score is what chance would give",
         "A, because its score is the higher one of the two methods",
         "A, because it still scores well after the shuffle is done",
         "Neither, because the two scores differ by only two hundredths"], 0,
        "What does a score mean if a shuffled grouping reaches a good part of it?",
        "Above chance A has 0.15 and B 0.36. Many small groups raise such scores by luck. Scores that are 'adjusted for "
        "chance' subtract this part; a shuffle does the same by hand.",
        topic="judging", level=4),
    mcq("A test network was built with two planted groups of 5,000 people. The links were drawn at random, so that a person has "
        "on average 5.2 links into the own group and 4.8 into the other. Several sound methods all do about as badly as "
        "guessing. What is the best explanation?",
        ["The planted groups are too faint for the links to give them away",
         "The planted groups are equal in size, which no method can handle",
         "The methods were stopped early, and any one would succeed in time",
         "The network is far too large, and 100 people would be much easier"], 0,
        "Compare the difference of 0.4 with the natural ups and downs in a person's ten links.",
        "With about ten links per person, chance moves the inside count by one or two, which drowns a lean of 0.2 from the "
        "even 5. In large random networks of this kind there is a proven limit: with 10 links each, the two averages must "
        "differ by more than the square root of 10, about 3.2. Below that no method beats guessing.",
        topic="judging", level=4),
    # ---------------------------------------------------------------- bipartite
    mcq("A network of readers and books has a link wherever a reader has read a book. It is called bipartite. What does that "
        "mean?",
        ["There are two kinds of nodes, and links only join one kind to the other",
         "There are two groups of readers, and only a few links lead across them",
         "There are two links for each book, one from a reader and one to a reader",
         "There are two networks, one with the readers and one with all the books"], 0,
        "Could a link in this network ever join two readers?",
        "Readers link to books, never to readers, and books never link to books. Two communities with few links between them "
        "are something else: there links also run inside each part.",
        topic="bipartite", level=1),
    fill("Two people are linked in the projection if they share at least one club. The clubs have the members listed below. "
         "The projection has ____ links (a whole number).", "4",
         "Write down the pairs of each club, then look for a pair that you wrote twice.",
         "Chess gives A-B, A-C and B-C, tennis gives C-D, and choir gives A-B a second time. A pair is linked or not, so A-B "
         "counts once: 4 links. A weight of 2 could record that A and B share two clubs.",
         code="""
chess:   A, B, C
tennis:  C, D
choir:   A, B
""", lang="text",
         topic="bipartite", level=1),
    out('''
from collections import Counter
from itertools import combinations
clubs = [["Asha", "Bo", "Cy"], ["Asha", "Bo"],
         ["Bo", "Cy"], ["Asha", "Bo", "Dev"]]
shared = Counter()
for members in clubs:
    for pair in combinations(members, 2):
        shared[pair] += 1
print(shared["Asha", "Bo"], shared["Bo", "Cy"], shared["Cy", "Dev"])
''',
        ["3 2 0", "1 1 0", "3 2 1", "4 2 0"], 0,
        "For each of the three pairs, count the clubs that contain both people.",
        "Asha and Bo are together in three clubs, Bo and Cy in two, Cy and Dev in none (a Counter gives 0 for a missing key). "
        "These weights keep more than a plain yes or no.",
        topic="bipartite", level=2),
    fill("In a projection, all members of a group are linked to each other. A single chat group with 100 members adds ____ "
         "links (a whole number, without a comma).", "4950",
         "Each of the 100 is paired with 99 others, and every pair should count once.",
         "100 x 99 / 2 = 4950. Ten groups of 10 members add only 10 x 45 = 450. The big group, where members tend to know "
         "each other least, writes most of the links.",
         topic="bipartite", level=2),
    tf("A bipartite network, whose links only join nodes of different kinds, can never contain a triangle.", True,
       "Walk around a triangle and write down the kind of each node.",
       "Going along a link always changes the kind. After three steps you are at the other kind, not back at the start, so "
       "only loops of even length exist. The triangles in a projection are made by projecting.",
       topic="bipartite", level=2),
    mcq("A shop has a network of customers and products they bought. It wants a 'bought by the same people' box on each "
        "product page. Which network should it build from this data?",
        ["Products, linked when they have customers in common",
         "Customers, linked when they have products in common",
         "Products, linked when they stand in the same category",
         "Customers, linked when they live in the same district"], 0,
        "Which kind of thing appears in the box?",
        "The box shows products, so keep the products and link two of them through shared customers. Linking customers would "
        "suit a question about similar shoppers. Category and district are not in the purchase links.",
        topic="bipartite", level=2),
    mcq("In a projection of people by shared clubs, Asha, Bo and Cy are all linked to each other, without weights. What can you "
        "NOT tell from the projection?",
        ["Whether there is one club with all three or a club for each pair",
         "Whether Asha and Bo have at least one of the clubs in common",
         "Whether Bo has a club in common with both of the other two",
         "Whether each of the three is a member of at least one club"], 0,
        "Think of two different sets of clubs that lead to the same three links.",
        "One club {Asha, Bo, Cy} and three clubs {Asha, Bo}, {Bo, Cy}, {Asha, Cy} give the same triangle. The projection "
        "throws the clubs away, so keep the original data.",
        diagram="""
one club              three clubs
 (Asha Bo Cy)          (Asha Bo) (Bo Cy) (Asha Cy)
        \\                 /
         \\               /
          Asha --- Bo
             \\    /          the same projection
               Cy
""",
        topic="bipartite", level=3),
    out('''
groups = {"flatmates": 2, "alumni list": 101}     # members
def weight(names):
    return sum(1 / (groups[g] - 1) for g in names)

print(weight(["flatmates"]), weight(["alumni list"]))
''',
        ["1.0 0.01", "0.5 0.01", "1.0 100.0", "1.0 1.0"], 0,
        "What does the function divide by for a group of 2, and for a group of 101?",
        "1 / 1 = 1.0 and 1 / 100 = 0.01. Each person has one unit of attention per group, shared among the other members. So "
        "a shared flat outweighs a shared mailing list by 100 to 1.",
        analogy="Dinner for two against a stadium concert: in both cases you were 'at the same event'.",
        topic="bipartite", level=3),
    fill("There are 100 clubs. Person X is in 40 of them and person Y in 30. If the two chose their clubs independently and at "
         "random, they would be expected to share ____ clubs (a whole number).", "12",
         "What share of all clubs has X in it? Apply that share to Y's clubs.",
         "X is in 40% of the clubs, and 40% of Y's 30 clubs is 12. So 12 shared clubs would say nothing about these two, while "
         "5 shared clubs of two people who have 6 each would say a lot.",
         topic="bipartite", level=3),
    mcq("A script turns 2 million rows (user, group) into a user-to-user network and runs out of memory. Which number should "
        "you look at first?",
        ["The size of the largest groups",
         "The average number of groups per user",
         "The number of users without a group",
         "The number of groups with one member"], 0,
        "Which groups write the most pairs, and how fast does that number grow?",
        "Pairs grow with the square of the group size: one group with 100,000 members gives about 5 billion pairs from only "
        "100,000 rows. Averages hide that. Drop or cap such groups; they say little about any two members.",
        diagram="""
members     rows        pairs
     10       10           45
  1,000    1,000      499,500
100,000  100,000   about 5 billion
""",
        topic="bipartite", level=3),
    mcq("You link people who were in the same meeting, run community detection on the result and find many tight groups. How "
        "do you check that they are more than a by-product of linking everybody in each meeting?",
        ["Shuffle who attends what, keep all sizes, project and compare",
         "Remove some links from the projection, run again and compare",
         "Compare with a random network that has as many people and links",
         "Run a second detection method on the same projection and compare"], 0,
        "A meeting of 12 becomes 66 links whoever sits in it. What must the comparison have in common with your data?",
        "Every meeting becomes a clique, so any projection looks tightly grouped. A shuffle of the attendance keeps this "
        "effect and removes only the real ties. A plain random network has no such cliques and makes everything look special.",
        topic="bipartite", level=4),
    # ---------------------------------------------------------------- link-scores
    mcq("What does link prediction do for a friendship network?",
        ["It ranks pairs who are not linked by how likely a link is",
         "It ranks the people in it by how many friends each one has",
         "It counts the links that will be deleted in the next month",
         "It finds the shortest chain of friends between two people"], 0,
        "The candidates are things the network does not contain yet.",
        "Each unlinked pair gets a score, and pairs with high scores are likely future links or links missing from the data. "
        "Counting friends or finding paths describes the network as it is.",
        topic="link-scores", level=1),
    out('''
friends = {"Ana": {"Bo", "Cy", "Di"},
           "Eve": {"Cy", "Di", "Flo", "Gus"},
           "Hal": {"Bo", "Flo"}}
for other in ["Eve", "Hal"]:
    print(other, len(friends["Ana"] & friends[other]))
''',
        ["Eve 2\nHal 1", "Eve 5\nHal 4", "Eve 4\nHal 2", "Eve 1\nHal 2"], 0,
        "The sign & keeps the names that are in both sets.",
        "Ana and Eve share Cy and Di; Ana and Hal share Bo. By common neighbours, Eve is the better suggestion for Ana. 5 and "
        "4 are the sizes of the unions.",
        topic="link-scores", level=1),
    out('''
p = {"Ana", "Bo", "Cy", "Dev", "Eli"}
q = {"Bo", "Cy", "Dev", "Eli", "Flo", "Gus", "Hal"}
shared = len(p & q)
print(shared / len(p | q), round(shared / (len(p) + len(q)), 2))
''',
        ["0.5 0.33", "0.33 0.33", "0.5 0.5", "0.8 0.33"], 0,
        "How many different names are there in the two sets? And how many if you just add the sizes?",
        "Shared: 4. Different friends: 5 + 7 - 4 = 8, so the Jaccard score is 4 / 8 = 0.5. The second number divides by 12, "
        "where the shared friends are counted twice: the usual slip.",
        diagram="""
   only P    shared    only Q
 [ Ana ] [ Bo Cy Dev Eli ] [ Flo Gus Hal ]
    1    +       4        +       3       = 8
""",
        topic="link-scores", level=2),
    out('''
import math
# links of the friends that the two people share
pair_1 = [2, 2]               # two shared friends
pair_2 = [500, 500, 500]      # three shared friends
def score(degrees):
    return sum(1 / math.log(d) for d in degrees)
print(len(pair_1) > len(pair_2), score(pair_1) > score(pair_2))
''',
        ["False True", "False False", "True False", "True True"], 0,
        "The natural log of 2 is about 0.7 and that of 500 is about 6.2.",
        "By number of shared friends pair 2 wins, 3 to 2. This score (Adamic-Adar) gives pair 1 about 2 x 1.44 = 2.9 and pair 2 "
        "about 3 x 0.16 = 0.5.",
        topic="link-scores", level=2),
    mcq("Adamic-Adar adds 1 / log(number of friends) for each friend that two people share. Why should a shared friend with few "
        "friends count for more?",
        ["Few pairs share that friend, so it says more about this pair",
         "Few friends make a person more popular, so more people follow",
         "Few friends mean a new account, and new accounts link faster",
         "Few friends make the log larger, which corrects for the size"], 0,
        "How surprising is it that two people both know a celebrity? And that both know a quiet neighbour?",
        "A person with 1,000 friends is shared by about half a million pairs, most of them strangers. A person with 3 friends is "
        "shared by just 3 pairs, who probably meet. For few friends the log is smaller, so 1 / log is larger.",
        analogy="Search engines do the same with words: two texts that share a rare word have more in common than two that "
                "share 'the'.",
        topic="link-scores", level=2),
    fill("Adamic-Adar adds 1 / log(number of friends) over the shared friends. Take the log with base 10. Two people share three "
         "friends, who have 10, 10 and 100 friends. The score is ____ (a decimal with one place).", "2.5",
         "The base-10 log of 10 is 1. What is it for 100?",
         "1/1 + 1/1 + 1/2 = 2.5. Adding the friends first and taking the log of 120 is a different formula; each shared friend "
         "has a term of its own.",
         topic="link-scores", level=3),
    tf("If you use the base-10 log instead of the natural log in Adamic-Adar, which adds 1 / log(degree) over the shared "
       "friends, all pairs keep the same order.", True,
       "How are the two logs of the same number related?",
       "ln(x) = 2.303 x log10(x) for every x, so all scores are multiplied by the same constant and the ranking stays. Only "
       "compare numbers that use the same base.",
       topic="link-scores", level=3),
    tf("Adamic-Adar divides by log(degree) of each shared friend, and log(1) is 0. In a friendship network this can still never "
       "lead to a division by zero.", True,
       "How many friends must a person have in order to be a shared friend of two others?",
       "A shared friend is linked to both people, so the degree is at least 2 and the log is above 0. It can go wrong if the "
       "degrees are taken from other data than the links, for example from an older copy.",
       topic="link-scores", level=3),
    out('''
def scores(friends_x, friends_y, shared):
    return shared, round(shared / (friends_x + friends_y - shared), 2)

pairs = {"two newcomers": scores(1, 1, 1),
         "two regulars": scores(50, 60, 30)}
print(max(pairs, key=lambda p: pairs[p][0]))
print(max(pairs, key=lambda p: pairs[p][1]))
''',
        ["two regulars\ntwo newcomers", "two regulars\ntwo regulars",
         "two newcomers\ntwo regulars", "two newcomers\ntwo newcomers"], 0,
        "The first line ranks by the number of shared friends, the second by the share.",
        "30 against 1 shared friends: the regulars win. As a share it is 30 / 80 = 0.38 against 1 / 1 = 1, so the newcomers "
        "win on a single friend. A common repair is to ask for a minimum number of shared friends.",
        topic="link-scores", level=3),
    mcq("A site suggests friends by common neighbours. For accounts created today every candidate scores 0. What is a sensible "
        "repair for these accounts?",
        ["Use other clues first, such as chosen interests or a school",
         "Use Jaccard instead, since it also works for short lists",
         "Use Adamic-Adar instead, since it favours the small degrees",
         "Use the same score, but list more candidates per account"], 0,
        "What do all three scores need before they can be above 0?",
        "Without friends there are no shared friends, whatever you divide by. New accounts need clues from outside the network "
        "until they have a few links; ask openly for them and do not take them from a contact list without consent.",
        topic="link-scores", level=3),
    mcq("A shop links users to the products they bought and wants to predict new purchases. A developer scores each user-product "
        "pair by common neighbours. Every score is 0. Why?",
        ["A user's neighbours are products and a product's neighbours are users",
         "A user's neighbours are other users, and they bought other products",
         "The user and the product are linked already, so nothing is left over",
         "The number of purchases is far too small for two of them to ever overlap"], 0,
        "Write down the neighbours of one user and of one product. What kind of node is in each list?",
        "The two lists hold different kinds of nodes, so they never overlap. Use longer paths instead: user, product, similar "
        "user, new product. That is the idea behind 'people who bought this also bought'.",
        diagram="""
user1 --- tea            user1's neighbours: tea, cup
user1 --- cup            pan's neighbours:   user2
user2 --- cup            overlap: always empty
user2 --- pan
path: user1 - cup - user2 - pan   (3 steps)
""",
        topic="link-scores", level=4),
    mcq("To find candidates, a job walks from each account to its friends and their friends. Accounts with 100,000 links make it "
        "crawl. You will rank by Adamic-Adar, which adds 1 / ln(degree) per shared friend. What is a good shortcut?",
        ["Do not walk through the giant accounts, which add little to any score",
         "Do not walk through the small accounts, which are the most numerous",
         "Do not suggest anybody to the giant accounts, which have enough links",
         "Do not use the log, which takes most of the time for giant accounts"], 0,
        "Compare the number of pairs that one such account creates with what it adds to each pair.",
        "One account with 100,000 links is the middle of about 5 billion pairs and adds only 1 / ln(100000), about 0.09, to "
        "each. A shared friend with 5 links adds 0.62. Skipping giants loses little, though pairs that share only giants are "
        "missed.",
        topic="link-scores", level=4),
    # ---------------------------------------------------------------- link-eval
    mcq("You have a friendship network with the date of every link. How can you test today whether a link predictor works?",
        ["Score pairs on links up to a date and check the links made later",
         "Score the links that exist today and check that all score highly",
         "Score pairs on all of the links and check the ones used for that",
         "Score random pairs and check how many people like the suggestions"], 0,
        "Play a day in the past: what did you know then, and what do you know now?",
        "Hiding the later links gives a fair question with a known answer. Checking links that the score was computed from "
        "only shows that the model has seen them.",
        analogy="Testing a trading rule on last year: at each step it may only read the newspapers printed so far.",
        topic="link-eval", level=1),
    out('''
truth = [True] * 5 + [False] * 995     # 5 of 1000 pairs will link
answer = [False] * 1000                # always "they will not"
right = sum(t == a for t, a in zip(truth, answer))
found = sum(t and a for t, a in zip(truth, answer))
print(right / 1000, found)
''',
        ["0.995 0", "0.005 5", "0.995 5", "0.5 0"], 0,
        "For how many of the 1000 pairs is 'they will not' the correct answer?",
        "It is right for 995 pairs, so its accuracy is 99.5%, and it has not found one new friendship. When the thing you look "
        "for is rare, accuracy says almost nothing.",
        topic="link-eval", level=1),
    out('''
people, links = 1000, 5000
pairs = people * (people - 1) // 2
print(pairs, pairs - links)
''',
        ["499500 494500", "999000 994000", "500000 495000", "1000000 995000"], 0,
        "Nobody is paired with themselves, and the pair (x, y) is the same as (y, x).",
        "1000 x 999 / 2 = 499500 pairs, of which 5000 are linked. So about 99% of all pairs are candidates, and only a "
        "tiny part of them will ever link.",
        diagram="""
     a  b  c  d
a    .  x  x  x      4 people: 4 x 3 / 2 = 6 pairs
b    .  .  x  x      the dots are 'with oneself' and
c    .  .  .  x      pairs that were counted already
d    .  .  .  .
""",
        topic="link-eval", level=2),
    mcq("A team hides 10% of the links as a test. Then it computes shared friends for all pairs on the complete network and "
        "gets excellent results. What is the mistake?",
        ["The scores were computed with the hidden links still in place",
         "The test set of 10% is too small for a result of this kind",
         "The shared friends should have been counted for hidden links only",
         "The hidden links should be the ones between popular people"], 0,
        "What did the scoring step see that it could not know in real use?",
        "Hidden links A-B, B-C and A-C are shared-friend evidence for each other, so the answers leak into the scores. Remove "
        "the hidden links first, and only then count friends and shared friends.",
        topic="link-eval", level=2),
    out('''
links = [("a", "b", 2021), ("b", "c", 2021), ("a", "c", 2023),
         ("c", "d", 2022), ("a", "d", 2024)]
known = [l for l in links if l[2] < 2023]
later = [l for l in links if l[2] >= 2023]
friends = {}
for x, y, _ in known:
    friends.setdefault(x, set()).add(y)
    friends.setdefault(y, set()).add(x)
print([len(friends[x] & friends[y]) for x, y, _ in later])
''',
        ["[1, 0]", "[2, 1]", "[1, 1]", "[0, 0]"], 0,
        "Write down the friends of a, b, c and d using only the links before 2023.",
        "Known are a-b, b-c and c-d. a and c share b; a and d share nobody. [2, 1] is what you get if the later links are left "
        "in: they add d as a shared friend of a and c, and c as one of a and d. That is a leak from the future.",
        topic="link-eval", level=2),
    tf("If a suggested pair does not link during the test month, the suggestion was wrong.", False,
       "Think of what the data shows and what it leaves out.",
       "They may link later, or know each other well without being linked on this site. A missing link means 'not seen', not "
       "'proven false', so the measured precision is often too low.",
       topic="link-eval", level=2),
    mcq("Many links form when two friends of the same person meet. Why does hiding random links, instead of the latest ones, "
        "often make a predictor look better than it will be in use?",
        ["Links that formed because of a hidden link stay visible",
         "Links that are hidden at random are always the oldest ones",
         "Links that are hidden at random come from popular people only",
         "Links that stay visible are fewer than with the latest hidden"], 0,
        "A-B came first and then helped A-C to form. Now A-B is hidden and A-C is not.",
        "The score then uses later events to 'predict' an earlier one. In real use nothing from the future is available. "
        "Hiding the latest links asks the question that the live system faces.",
        diagram="""
time ----->   A-B formed    then A-C, C-B formed
random:       A-B hidden    A-C, C-B still visible
              A and B share C: an 'easy' prediction,
              made with links from the future
""",
        topic="link-eval", level=3),
    out('''
found, false_alarm = 0.8, 0.01    # shares of links / non-links flagged
def precision(links, non_links):
    good = found * links
    bad = false_alarm * non_links
    return good / (good + bad)

print(round(precision(1000, 1000), 2))
print(round(precision(1000, 1_000_000), 2))
''',
        ["0.99\n0.07", "0.99\n0.99", "0.8\n0.8", "0.8\n0.01"], 0,
        "In the second case, how many false alarms does 1% of a million make?",
        "With as many non-links as links: 800 / 810. With 1,000 non-links per link: 800 / 10,800. The model is the same; only "
        "the test changed. A half-and-half test set hides how rare links are.",
        diagram="""
flagged by the model     links    non-links
balanced test              800           10
real network               800       10,000
""",
        topic="link-eval", level=3),
    fill("The AUC is the chance that a random pair that will link gets a higher score than a random pair that will not. A model "
         "has an AUC of 0.99, and there are 1,000,000 pairs that will not link. On average ____ of these are ranked above a "
         "pair that will link (a whole number, without a comma).", "10000",
         "What is the chance that one pair that will not link beats the linking one?",
         "The chance is 1 - 0.99 = 0.01, and 0.01 x 1,000,000 = 10000. So a near-perfect AUC can go with a top 100 that holds "
         "no new link at all. Look at the top of the list directly.",
         topic="link-eval", level=3),
    mcq("A model is tested on new links against randomly chosen unlinked pairs and looks superb. In use it must order "
        "friends of friends, and there it does poorly. What explains the gap?",
        ["Random pairs are mostly far apart, so the test was too easy",
         "Random pairs are mostly friends of friends, so it was too hard",
         "Random pairs may be chosen twice, which raises every result",
         "Random pairs contain too few people who have a lot of friends"], 0,
        "In a large network, how many shared friends do two random people usually have?",
        "Nearly all random pairs share nobody, so 'has any shared friend' already separates them from new links. Test on the "
        "candidates that the live system has to order, which are the hard cases.",
        topic="link-eval", level=4),
    mcq("A site has shown friend suggestions from model A for a year. Now model B is compared with A on last month's new links, "
        "and A wins clearly. Why is that not a fair comparison?",
        ["Many of those links exist because A suggested them, so A is favoured",
         "Many of those links are too new, so neither of them can be scored yet",
         "Model B has seen a whole year of data less, so its scores are lower",
         "Model A has been shown for a year, so users have grown tired of it"], 0,
        "Where did last month's links come from?",
        "The system wrote part of its own exam. Test on links that people made without a suggestion, or show A and B to "
        "randomly chosen halves of the users and compare what happens.",
        analogy="Judging two shops by sales in a street where only one of them was allowed to put up signs.",
        topic="link-eval", level=4),
    # ---------------------------------------------------------------- suggestions
    tf("A friend suggestion can reveal something private about a person even if the user who sees it never clicks on it.", True,
       "When does the user learn that the site sees a connection: at the click, or before?",
       "The name on the screen is already the message. If the reason is a shared clinic or a second phone number, the harm is "
       "done by showing it.",
       topic="suggestions", level=1),
    mcq("An app suggests people whose numbers are in the same phone books. Two strangers both have the number of the same "
        "psychiatrist, and each is suggested to the other. What is the main harm?",
        ["Each may learn that the other one is probably a patient",
         "Each may add a person who does not share any hobby at all",
         "Each may get so many suggestions that the app slows down",
         "Each may lose the number of the psychiatrist in the app"], 0,
        "What could one of the two work out when a stranger from the waiting room appears on the screen?",
        "The guess that they are connected is right, and that is the problem: it exposes a health matter. Accuracy is no "
        "protection. Clues from sensitive places should be left out before any ranking.",
        topic="suggestions", level=1),
    out('''
# Ravi hides his friend list, but every profile shows "mutual friends"
hidden = {"Asha", "Bo", "Cy", "Dev"}
visitors = [{"Asha", "Bo", "Zoe"}, {"Cy", "Kim"}, {"Bo", "Lea"}]
learned = set()
for friends in visitors:
    learned |= friends & hidden      # what each visitor is shown
print(sorted(learned), len(hidden - learned))
''',
        ["['Asha', 'Bo', 'Cy'] 1", "['Asha', 'Bo', 'Cy', 'Dev'] 0", "['Bo'] 3", "['Asha', 'Bo'] 2"], 0,
        "Each visitor is shown the names they have in common with Ravi. Put the three answers together.",
        "The visitors see Asha and Bo, then Cy, then Bo again. Together they know three of the four hidden friends. A privacy "
        "setting has to cover every feature that uses the data, not just the page with the list.",
        topic="suggestions", level=2),
    fill("A person's circle has 20 links: 12 inside the circle and 8 to people outside it. The app's suggestions add 20 more "
         "links, all of them inside the circle. Now ____ percent of the links are inside (a whole number).", "80",
         "Add up the inside links and the total after the change.",
         "12 + 20 = 32 of 40 links are inside, which is 80 percent; before it was 60. No outside link was removed, but the "
         "outside voices make up a smaller part.",
        diagram="""
before  IIIIIIIIIIII OOOOOOOO                      12 of 20
after   IIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII OOOOOOOO  32 of 40
        I = inside the circle, O = outside
""",
         topic="suggestions", level=2),
    mcq("Mona has never used a certain site. Still, the site can guess who her friends are. Where can this knowledge come "
        "from?",
        ["From address books uploaded by people who have her number",
         "From her own privacy settings, which are public by default",
         "From the average number of friends that new users have",
         "From the users who decided not to upload any contacts"], 0,
        "She gave nothing away herself. Who else holds data about her?",
        "If five users upload contacts that contain her number, the site can link all five to her. She never agreed and "
        "cannot see or delete an account she does not have. One person's upload is a decision about others.",
        analogy="A friend who gives your phone number to a stranger: the choice was made by somebody else.",
        topic="suggestions", level=3),
    out('''
followers = {"star": 100, "asha": 10, "bo": 10}
for day in range(5):
    # everybody is shown the most followed account
    top = max(followers, key=followers.get)
    followers[top] += 20
total = sum(followers.values())
print(followers["asha"], round(followers["star"] / total, 2))
''',
        ["10 0.91", "10 0.83", "43 0.61", "30 0.77"], 0,
        "Which account is on top on day 1, and can that ever change?",
        "The star gains 20 a day and ends at 200 of 220, up from 100 of 120 (0.83). Asha is never shown, so she stays at 10, "
        "whatever she posts. Ranking by popularity feeds itself.",
        analogy="The longest queue at a food stall attracts the next customers, who make it longer still.",
        topic="suggestions", level=3),
    tf("To protect privacy it is enough to remove the line that gives the reason, such as 'you both know Asha', and to keep the "
       "suggestion itself.", False,
       "What can a user work out from who appears and when?",
       "The user knows their own life. If a stranger from the clinic appears the day after a visit, the reason is easy to "
       "guess. Sensitive clues must stay out of the score, not only out of the text.",
       topic="suggestions", level=3),
    mcq("A team wants its suggestions to open circles up a little and still be useful. Which change fits that aim best?",
        ["Fill a few places with people from other circles who share an interest",
         "Fill all of the places with people picked at random from the whole site",
         "Fill all of the places with those who have the most friends in common",
         "Fill a few places with the accounts that have the most followers of all"], 0,
        "Two aims at once: from outside the circle, and with some reason to connect.",
        "A shared interest gives a reason to connect, and only a few places are risked. Random people are mostly ignored, "
        "shared friends stay inside the circle, and famous accounts make the popular even more popular.",
        topic="suggestions", level=3),
    mcq("Someone wants to know who is close to a certain private person. They open a fresh account, upload an address book with "
        "only that person's number, and read the friend suggestions. Which defence deals with the cause?",
        ["Do not suggest people on the strength of one uploaded contact",
         "Do not show how many friends each of the suggested people has",
         "Do not let the account send more than twenty requests in a day",
         "Do not show a suggestion again after it has been ignored once"], 0,
        "What is the only thing this account has told the site, and what does the site give back?",
        "All suggestions flow from a single clue chosen by the attacker, so the list describes the target's circle. Needing "
        "several independent clues, and the target's consent to be found by number, closes the probe. The others leave the "
        "names visible.",
        diagram="""
fresh account --uploads--> [ one number ]
                                 |
             site: 'people close to that number'
                                 |
fresh account <--reads--- names of the target's circle
""",
        topic="suggestions", level=4),
    mcq("In a test, a random half of several million users gets a new suggestion model for a month. The share of accepted "
        "suggestions is 9%, against 8% with the old model. Reports of the type 'I was shown to a person I had fled from' "
        "number 40, against 2 with the old model. What should the team do?",
        ["Hold the launch and find which clue exposes these people first",
         "Launch it, since 40 cases among millions is within the noise",
         "Launch it, and tell the 40 people how to block an account",
         "Hold the launch until the accepted share has reached 10%"], 0,
        "Do the gain and the harm fall on the same people, and are they of the same size?",
        "The halves are alike, so 40 against 2 is no accident, and many such cases are never reported. An average hides that a "
        "slightly better list for many is paid for with physical danger for a few. Set limits for severe harm beside the average, and check them before a launch.",
        topic="suggestions", level=4),
]
