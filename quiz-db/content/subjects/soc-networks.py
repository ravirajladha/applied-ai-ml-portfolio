from helpers import mcq, tf, out, fill, lesson

SUBJECT = "soc-networks"

TOPICS = [
    ("basics", "Nodes, edges, direction and weight"),
    ("degree", "Degree, average degree and density"),
    ("paths", "Paths, distance and diameter"),
    ("components", "Components"),
    ("clustering", "Clustering coefficient"),
    ("closeness", "Degree and closeness centrality"),
    ("betweenness", "Betweenness and choosing a measure"),
    ("heavy-tails", "Heavy tails, hubs and the friendship paradox"),
    ("small-worlds", "Small worlds"),
    ("building", "Building a network from data"),
]

LESSONS = {
    "basics": lesson(
        "Friendships, follows and payments are all links between two parties. Once you store them as a network, "
        "a handful of simple measures can answer questions about the whole crowd.",
        ["A network (or graph) has nodes, the things, and edges, the links. Each edge joins two nodes.",
         "An undirected edge holds both ways, like being cousins. A directed edge is an arrow that can hold one way "
         "only, like sending money.",
         "A weight is a number on an edge, such as a count of calls or a distance in km. Always say what it means: "
         "large can be strong, or far.",
         "An adjacency matrix has a row and a column per node and a 1 where an edge exists. Undirected edges fill two "
         "mirrored cells.",
         "Neighbour lists store, for each node, only the nodes it is linked to. An undirected edge goes into two lists."],
        example="""
links = [("Uma", "Vik"), ("Vik", "Wen")]
near = {"Uma": [], "Vik": [], "Wen": []}
for a, b in links:
    near[a].append(b)
    near[b].append(a)        # the link holds both ways
print(near["Vik"])           # ['Uma', 'Wen']
print(near["Wen"])           # ['Vik']
""",
        trap="Storing an undirected edge in one direction only. The program still runs, but some nodes silently lose "
             "part of their neighbours."),
    "degree": lesson(
        "The first question about anyone in a network is how many links they have. Degree answers it, and density "
        "answers the same question for the whole network.",
        ["The degree of a node is the number of its edges. With arrows, in-degree counts those that arrive and "
         "out-degree those that leave.",
         "Every undirected edge has two ends, so the degrees add up to twice the number of edges m. The average degree "
         "of n nodes is 2m / n.",
         "The degree distribution says how many nodes have degree 0, 1, 2 and so on.",
         "Density is edges present / edges possible. Without self-loops, n nodes have n(n - 1) / 2 possible undirected "
         "edges and n(n - 1) possible arrows.",
         "People without any edge still belong to the network. Count them in n."],
        example="""
edges = [("P", "Q"), ("Q", "R"), ("R", "S"), ("Q", "S")]
degree = {"P": 0, "Q": 0, "R": 0, "S": 0}
for a, b in edges:
    degree[a] += 1
    degree[b] += 1
print(degree)  # {'P': 1, 'Q': 3, 'R': 2, 'S': 2}
print(2 * len(edges) / 4)          # 2.0
print(round(len(edges) / 6, 2))    # 0.67
""",
        trap="Using the undirected formula for arrows. A and B can follow each other, so there are twice as many "
             "possible arrows as pairs, and the density comes out twice too high."),
    "paths": lesson(
        "News, favours and viruses move from person to person. How far they must travel is a matter of paths, and "
        "you can count that on paper.",
        ["A path is a chain of edges from one node to another. Its length is the number of edges, not the number of "
         "people.",
         "The distance between two nodes is the length of a shortest path. Longer ways round do not matter.",
         "The diameter is the largest distance between any two nodes: the worst case, not the usual one.",
         "Breadth-first search finds distances from one node: first all its neighbours, then their new neighbours, "
         "and so on. Each node keeps the first number it gets.",
         "With arrows, a path must follow their direction, so there and back can differ. With travel times as weights, "
         "add up times and not edges."],
        example="""
edges: P - Q, Q - R, P - R, R - S, S - T

search from P
0 steps: P
1 step:  Q, R
2 steps: S
3 steps: T        distance P to T = 3
""",
        lang="text",
        trap="Counting the people on the path. From P through R and S to T there are four people but three steps, so the "
             "distance is 3."),
    "components": lesson(
        "Before you measure distances or spread, check whether the network is in one piece. Much advice about networks "
        "fails quietly when it is not.",
        ["A component is a largest group of nodes in which everyone can be reached from everyone else by some path.",
         "A node with no edges is a component of its own.",
         "A new edge between two components joins them into one. A new edge inside a component changes nothing in the "
         "count.",
         "With arrows, a strongly connected component is a largest group in which each node can reach every other along "
         "the arrows, there and back.",
         "If direction is ignored, the pieces are called weakly connected components. Large networks often have one big "
         "piece and many tiny ones."],
        example="""
edges: P - Q, Q - R, S - T    components: {P, Q, R}, {S, T}

arrows: U -> V, V -> U, V -> W
U and V reach each other; W has no way back
strong: {U, V} and {W}       ignoring direction: one piece
""",
        lang="text",
        trap="Taking 'same component' to mean 'friends'. It means only that some path exists, and the path may be long."),
    "clustering": lesson(
        "In some networks your friends know each other; in others you are their only link. The clustering coefficient "
        "puts a number on that difference.",
        ["Take a node and all pairs of its friends. The clustering coefficient is the share of those pairs that are "
         "friends themselves.",
         "A node with k friends has k(k - 1) / 2 pairs of friends. Each linked pair closes a triangle with the node.",
         "It runs from 0 (no two friends know each other) to 1 (they all do). With fewer than two friends there is no "
         "pair; many programs then use 0.",
         "For the whole network, the average version takes the mean over the nodes. The global version pools all pairs "
         "first, so nodes with many friends weigh more.",
         "Compare it with the density: if friends of one person are linked far more often than two random people, the "
         "network has tight circles."],
        example="""
X has 4 friends: P, Q, R, S
pairs of friends: 4 x 3 / 2 = 6
friendships among them: P - Q and R - S
clustering of X = 2 / 6 = 0.33
""",
        lang="text",
        trap="Counting friends in place of pairs of friends. The bottom of the fraction grows much faster than the number "
             "of friends, so hubs usually have a low coefficient."),
    "closeness": lesson(
        "'Who is the most central person?' has several honest answers. Degree and closeness are two of them, and they "
        "look at the network from different distances.",
        ["Degree centrality looks one step away: how many direct contacts does a person have?",
         "Closeness looks at everyone: how few steps does it take, on average, to reach all others?",
         "In a connected network of n nodes, closeness = (n - 1) / (sum of the distances to all others). It is 1 when "
         "everyone is one step away.",
         "A person with many friends at the edge of a network can have a lower closeness than someone with few friends in "
         "the middle.",
         "If some nodes cannot be reached, the plain formula breaks. The harmonic version adds up 1 / distance and lets "
         "an unreachable node add 0."],
        example="""
P - Q - R - S      a line of four

from P: 1 + 2 + 3 = 6     closeness 3 / 6 = 0.5
from Q: 1 + 1 + 2 = 4     closeness 3 / 4 = 0.75
""",
        lang="text",
        trap="Reading a large sum of distances as 'more central'. The sum is far-ness. Closeness turns it upside down, so "
             "a small sum gives a high score."),
    "betweenness": lesson(
        "Some people matter because others must go through them. Betweenness finds them, even when they have only a few "
        "contacts.",
        ["Take every pair of other people and look at their shortest routes. The raw betweenness of a node is the number "
         "of pairs whose routes pass through it.",
         "If a pair has several equally short routes, it is shared: a node on one of two such routes gets half a point.",
         "The two ends of a route get nothing for that pair. Someone with one contact is never in the middle.",
         "To compare networks, divide by the number of pairs of other nodes, (n - 1)(n - 2) / 2 without direction.",
         "Pick the measure after the question. Many direct contacts: degree. Quick reach to all: closeness. Standing "
         "between groups: betweenness."],
        example="""
P - Q - R - S      a line of four

pairs through Q: P with R, P with S     raw score 2
pairs through P: none                   raw score 0
pairs of other nodes: 3 x 2 / 2 = 3
normalised score of Q: 2 / 3 = 0.67
""",
        lang="text",
        trap="Expecting the person with the most friends to have the highest betweenness. A person with two contacts, one "
             "in each of two groups, can carry every route between them."),
    "heavy-tails": lesson(
        "Heights gather around the average. Follower counts do not: most are small and a few are enormous. That one fact "
        "changes how you should summarise a network.",
        ["A distribution has a heavy tail when very large values are rare but far more common than a bell curve would "
         "allow. A node with a very large degree is a hub.",
         "A hub pulls the mean up, so most people are below average. The median, the middle value, describes an ordinary "
         "member better.",
         "A few hubs can hold most of the links. Say what share the top accounts have.",
         "Friendship paradox: on average, your friends have more friends than you do. A person with many friends is on many "
         "friend lists, so is counted often.",
         "The paradox is about averages. A hub itself usually has more friends than its friends do."],
        example="""
from statistics import mean, median
followers = [1, 2, 2, 3, 92]
print(mean(followers))                      # 20
print(median(followers))                    # 2
print(sum(f < 20 for f in followers))       # 4
""",
        trap="Reading 'the average user has 20 followers' as 'a typical user has about 20'. With one hub in the data, four "
             "out of five can be far below it."),
    "small-worlds": lesson(
        "Two strangers often find a friend of a friend in common. Networks can be full of tight local circles and still "
        "have short routes across the world.",
        ["A small-world network has high clustering (friends know each other) and short paths between most pairs.",
         "Reach grows by multiplication: if each step brings 30 new people for every person reached, three steps can bring "
         "27,000.",
         "Real circles overlap. Friends share friends, so the true number of new people at each step is smaller.",
         "A few long links between distant circles shorten the routes of very many pairs.",
         "'High' and 'short' need a comparison: a random network with as many nodes and edges. It too has short paths, but "
         "low clustering when it is sparse."],
        example="""
new people per person at each step: 30, no overlap

after 1 step        30
after 2 steps      900
after 3 steps   27,000
after 4 steps  810,000
""",
        lang="text",
        trap="Thinking that a small world means a small network. The number of members can be huge; it is the number of "
             "steps between them that is small."),
    "building": lesson(
        "No network lies ready in the data. You decide who counts as a node, what counts as an edge and over which period, "
        "and every measure depends on it.",
        ["Write the edge rule in one sentence, for example: two people are linked if they exchanged at least four emails in "
         "March.",
         "A higher cut-off keeps fewer, stronger edges. The network can fall apart and another person can come out on top.",
         "A longer time window collects more edges. Compare two networks only if their windows are equally long.",
         "Decide what a node is, too. One person with two accounts should be one node, or links seem to be missing.",
         "Try several reasonable rules. A finding that survives them is worth reporting; one that needs a single cut-off "
         "is not."],
        example="""
emails = {("K", "L"): 9, ("L", "M"): 4, ("M", "N"): 1}
for least in (1, 4, 6):
    kept = [p for p, n in emails.items() if n >= least]
    print(least, len(kept))
# 1 3
# 4 2
# 6 1
""",
        trap="Treating the network as a fact and the cut-off as a detail. Report the rule with the result, because another "
             "rule can give another answer."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- basics
    mcq("In a network, an edge is a link between two nodes. It is directed when it can hold one way without holding the "
        "other way. Which relation needs a directed edge?",
        ["One account follows another", "Two people are siblings", "Two actors were in the same film",
         "Two students share a room"], 0,
        "Swap the two names and ask whether the sentence must still be true.",
        "A can follow B while B does not follow A, so the edge needs an arrow. Being siblings, sharing a film or sharing a "
        "room is true for both people at once.",
        topic="basics", level=1,
        analogy="A follow is like a one-way street; a shared room is a two-way street."),
    out("""edges = [("Asha", "Bala"), ("Bala", "Chitra"),
         ("Asha", "Chitra"), ("Chitra", "Dev"),
         ("Bala", "Dev")]
people = {name for edge in edges for name in edge}
print(len(people), len(edges))""",
        ["4 5", "5 4", "10 5", "5 5"], 0,
        "A set keeps each name once.",
        "The names are Asha, Bala, Chitra and Dev: 4 nodes. The list has 5 pairs: 5 edges. Ten is the number of names "
        "written down, with repeats.",
        question="Each pair is a friendship. What does this print (number of nodes, number of edges)?",
        topic="basics", level=1,
        diagram="""
Asha --- Bala
   \\     /  \\
   Chitra --- Dev
"""),
    fill("A weight is a number attached to an edge. Asha and Bala exchanged 3 messages on Monday, 4 on Tuesday and 5 on "
         "Wednesday. They are joined by one undirected edge whose weight is the total number of messages. The weight is "
         "_____ (a whole number).",
         "12",
         "One edge collects all three days.",
         "3 + 4 + 5 = 12. The three days do not make three edges here: repeated contact goes into the weight.",
         topic="basics", level=1),
    tf("In any weighted network, a larger weight on an edge means that the two nodes are closer to each other.",
       False,
       "Think of a road map with a number on each road.",
       "A weight means what its maker decided. For messages sent, larger is closer; for kilometres or cost, larger is "
       "further apart. Check the meaning before you use it.",
       topic="basics", level=1),
    mcq("An adjacency matrix has a 1 in row i, column j when there is an edge from node i to node j, and a 0 otherwise. What "
        "must be true of the matrix of an undirected network?",
        ["Swapping its rows and columns changes nothing", "All of its rows add up to the same total",
         "Every entry on its main diagonal is 1", "Exactly half of its entries are equal to 1"], 0,
        "If i is linked to j, what about j and i?",
        "Each undirected edge fills two mirrored cells, (i, j) and (j, i), so the matrix is symmetric: it equals its "
        "transpose. Row totals are the degrees, and they can differ.",
        topic="basics", level=2,
        diagram="""
      A  B  C
A  [  0  1  1 ]      A - B, A - C
B  [  1  0  0 ]      mirrored across
C  [  1  0  0 ]      the diagonal
"""),
    out("""edges = [("A", "B"), ("A", "C"), ("B", "C")]
friends = {"A": set(), "B": set(), "C": set()}
for u, v in edges:
    friends[u].add(v)
print(len(friends["A"]), len(friends["B"]), len(friends["C"]))""",
        ["2 1 0", "2 2 2", "1 1 1", "0 1 2"], 0,
        "Follow the code line by line; whose set grows for each pair?",
        "Only the first name of a pair gets a friend, so C ends with none. For friendships that hold both ways the loop also "
        "needs `friends[v].add(u)`; then everyone has 2.",
        question="Three people are all friends with each other. What does this program print?",
        topic="basics", level=2),
    out("""calls = [("A", "B"), ("B", "A"), ("A", "B"), ("C", "B")]
directed, undirected = {}, {}
for u, v in calls:
    directed[u, v] = directed.get((u, v), 0) + 1
    pair = tuple(sorted((u, v)))
    undirected[pair] = undirected.get(pair, 0) + 1
print(len(directed), len(undirected), undirected["A", "B"])""",
        ["3 2 3", "4 2 3", "3 3 2", "3 2 2"], 0,
        "Sorting the two names makes (B, A) and (A, B) the same key.",
        "With direction there are three different arrows: A to B (twice), B to A, C to B. Without direction only two pairs are "
        "left, and A-B collects all 3 calls as its weight.",
        question="Each pair is a call from the first person to the second. What does this print?",
        topic="basics", level=2),
    mcq("On a site many people follow film stars, who never follow them back. You need an undirected network of people who "
        "probably know each other. Which rule for making an edge fits best?",
        ["Link two accounts when each follows the other", "Link two accounts when either follows the other",
         "Link two accounts when both follow the same star", "Link each account to the star it followed first"], 0,
        "Which rule leaves the stars without a million acquaintances?",
        "Following back is a sign of a two-way tie. With 'either follows', a star would seem to know millions of people. "
        "Following the same star says only that two people share a taste.",
        topic="basics", level=3),
    mcq("A network has 1,000,000 people with 20 friends each on average. An adjacency matrix uses 1 byte per cell. Neighbour "
        "lists store 8 bytes per friend entry. Roughly how much memory do the two need?",
        ["Matrix 1 TB, lists 160 MB", "Matrix 1 MB, lists 160 MB", "Matrix 20 MB, lists 8 MB", "Matrix 1 TB, lists 8 TB"], 0,
        "The matrix has a cell for every pair, whether or not it is linked.",
        "The matrix has 1,000,000 x 1,000,000 cells, about 1 TB, nearly all of them 0. The lists hold 1,000,000 x 20 entries "
        "x 8 bytes = 160 MB. Social networks are sparse, so lists (or sparse matrices) are the normal choice.",
        topic="basics", level=3,
        analogy="Storing the matrix is like keeping a form for every pair of citizens, just to write 'never met' on it."),
    out("""import numpy as np
A = np.array([[0, 1, 1, 0],
              [1, 0, 1, 0],
              [1, 1, 0, 1],
              [0, 0, 1, 0]])
two = A @ A
print(two[0, 3], two[2, 2])""",
        ["1 3", "0 0", "1 0", "2 3"], 0,
        "Cell (i, j) of the product adds up A[i, k] * A[k, j] over all k. When is that term 1?",
        "Each term is 1 when k is a neighbour of both i and j, so the product counts walks of two steps. Nodes 0 and 3 share "
        "one neighbour (node 2). From node 2 you can go out and back in 3 ways: its degree.",
        question="`A` is the adjacency matrix of an undirected network of four nodes. What does this print?",
        topic="basics", level=4,
        diagram="""
0 --- 1
 \\   /
   2 --- 3
"""),
    # ---------------------------------------------------------------- degree
    fill("The degree of a node is the number of edges at it. The degree of C in this network is _____ (a whole number).",
         "3",
         "Count the lines that touch C on either side.",
         "C is linked to A, B and D: degree 3. The edge D - E does not touch C.",
         code="""
edges:  A - B
        A - C
        B - C
        C - D
        D - E
""", lang="text",
         topic="degree", level=1),
    mcq("An arrow from X to Y means that X follows Y. In-degree counts the arrows that arrive at a node, out-degree those that "
        "leave it. Meera follows 4 accounts and has 9 followers. What are her degrees?",
        ["In-degree 9, out-degree 4", "In-degree 4, out-degree 9", "In-degree 13, out-degree 13", "In-degree 5, out-degree 4"], 0,
        "At which end of the arrow is Meera when somebody follows her?",
        "Each follower sends an arrow to Meera, so 9 arrive. Each account she follows gets an arrow from her, so 4 leave.",
        topic="degree", level=1,
        diagram="""
9 followers  ---> ( Meera ) --->  4 accounts
      arrive: 9             leave: 4
"""),
    out("""degree = {"A": 4, "B": 2, "C": 2, "D": 1, "E": 1}
print(sum(degree.values()) / len(degree))""",
        ["2.0", "10.0", "1.0", "4.0"], 0,
        "Add up all degrees and share them among the people.",
        "4 + 2 + 2 + 1 + 1 = 10, and 10 / 5 people = 2.0 friends on average. The network has 5 edges, because each edge is "
        "counted once at each of its two ends.",
        question="The dictionary holds the number of friends of each person. What does this print?",
        topic="degree", level=1),
    mcq("Density is the number of edges present divided by the number of edges possible. Five people have 4 friendships among "
        "them (undirected, nobody is their own friend). What is the density?",
        ["0.4", "0.2", "0.8", "0.16"], 0,
        "First count the pairs that five people can form.",
        "Five people form 5 x 4 / 2 = 10 pairs, so 4 / 10 = 0.4. Dividing by 20 counts each pair twice, by 25 also counts "
        "self-friendships, and 4 / 5 compares edges with people.",
        topic="degree", level=2),
    out("""from collections import Counter
edges = [(1, 2), (1, 3), (1, 4), (1, 5), (2, 3)]
degree = Counter(node for edge in edges for node in edge)
spread = Counter(degree.values())
print(spread[1], spread[2], spread[3], spread[4])""",
        ["2 2 0 1", "4 2 2 1", "2 2 1 0", "1 2 0 2"], 0,
        "`spread[k]` answers: how many nodes have exactly k edges?",
        "Node 1 has degree 4, nodes 2 and 3 have degree 2, nodes 4 and 5 have degree 1. So two nodes of degree 1, two of "
        "degree 2, none of degree 3 and one of degree 4. This is the degree distribution.",
        topic="degree", level=2,
        diagram="""
degree 1  ##      nodes 4, 5
degree 2  ##      nodes 2, 3
degree 3
degree 4  #       node 1
"""),
    tf("In a directed network, the average in-degree is always equal to the average out-degree.",
       True,
       "How many arrow heads and how many arrow tails does one arrow have?",
       "Each arrow adds 1 to the total of in-degrees and 1 to the total of out-degrees, so both averages are edges / nodes. "
       "For one single account the two numbers can be very different.",
       topic="degree", level=2,
       analogy="In a group chat of money transfers, the total sent equals the total received, whoever is rich."),
    out("""follows = [("A", "B"), ("B", "A"), ("A", "C"),
           ("C", "D"), ("D", "A"), ("B", "C")]
n, m = 4, len(follows)
print(2 * m / (n * (n - 1)), m / (n * (n - 1)))""",
        ["1.0 0.5", "0.5 1.0", "0.75 0.375", "0.5 0.25"], 0,
        "n * (n - 1) is 12 here.",
        "2 x 6 / 12 = 1.0 and 6 / 12 = 0.5. The first formula is for undirected edges and claims that everybody is linked to "
        "everybody. For arrows, 12 are possible and 6 exist, so the density is 0.5.",
        question="Four accounts follow each other as listed. The code tries the undirected density formula, then the directed "
                 "one. What does it print?",
        topic="degree", level=2),
    out("""users = ["A", "B", "C", "D", "E"]
edges = [("A", "B"), ("B", "C"), ("A", "C")]
seen = {name for edge in edges for name in edge}
ends = 2 * len(edges)
print(ends / len(seen), ends / len(users))""",
        ["2.0 1.2", "1.2 2.0", "1.0 0.6", "2.0 2.0"], 0,
        "Which people never show up in the edge list?",
        "Three edges have 6 ends. Shared among the 3 people in the edge list that is 2.0; shared among all 5 users it is 1.2. "
        "D and E have no friends, so a network built only from edges loses them and looks better connected.",
        question="What does this print (two versions of the average degree)?",
        topic="degree", level=2),
    mcq("An online community grows from 1,000 to 100,000 members. Members keep about 20 friends each, before and after. What "
        "happens to the density of the network?",
        ["It falls to about a hundredth", "It stays at about the same value", "It rises about a hundredfold",
         "It falls to about a tenth"], 0,
        "How fast does the number of possible friends of one person grow?",
        "Density is about average degree / (n - 1): from 20 / 999 = 0.02 to 20 / 99,999 = 0.0002. The people are as well "
        "connected as before; only the number of possible friends has grown.",
        topic="degree", level=3),
    mcq("Five people were each asked how many of the other four are their friends. Each of them said 3. Friendship is "
        "mutual. What follows?",
        ["At least one answer is wrong, as 15 edge ends cannot be paired", "All answers can be right, if the five form a closed ring",
         "All answers can be right, with 15 friendships in the group", "At least one answer is wrong, as the maximum is 2 friends"], 0,
        "Add up the five answers. How many ends does each friendship have?",
        "Each friendship adds 1 to two people's counts, so the total must be even. 5 x 3 = 15 is odd. Any mutual network has "
        "an even total of degrees, which makes this a quick check on survey data.",
        topic="degree", level=3,
        analogy="Fifteen people cannot all be shaking hands in pairs: someone has no partner."),
    mcq("A club of 30 people has friendship density 0.40. A city group of 3,000 people has density 0.02. A manager concludes "
        "that people in the city group have fewer friends in their group. Is that right?",
        ["No: a city member has about 60 friends there, a club member 12", "Yes: a city member has about 20 times fewer friends there",
         "No: both have the same number, since density ignores size", "It is unclear: density says nothing about average degree"], 0,
        "Turn each density back into an average number of friends.",
        "Average degree = density x (n - 1): 0.40 x 29 is about 12, and 0.02 x 2,999 is about 60. Density compares with the "
        "number of possible friends, which is a hundred times larger in the city group.",
        topic="degree", level=4),
    # ---------------------------------------------------------------- paths
    fill("The distance between two people is the smallest number of edges you must cross to get from one to the other. In this "
         "network the distance from A to D is _____ (a whole number).",
         "2",
         "There are two ways round. Count the edges on each.",
         "A - E - D crosses 2 edges. A - B - C - D crosses 3, but distance uses the shortest route only.",
         code="""
edges:  A - B
        B - C
        C - D
        D - E
        E - A
""", lang="text",
         topic="paths", level=1,
         diagram="""
A --- B
|       \\
E --- D --- C      A - E - D : 2 steps
"""),
    tf("If the distance between Asha and Dev is 3, then a shortest path between them passes through exactly 3 other people.",
       False,
       "Write down a chain with three links and count the names in the middle.",
       "Asha - Bala - Chitra - Dev has 3 edges and only 2 people in between. Distance counts edges, not people.",
       topic="paths", level=1),
    mcq("The diameter of a network is the largest distance between any two of its nodes, where distance is the fewest edges "
        "between them. Five people stand in a line and each knows only the people right next to them. What is the diameter?",
        ["4", "5", "2", "1"], 0,
        "Which two people are furthest apart?",
        "The two ends are furthest apart: 4 links join 5 people in a line. Five counts people, and 2 is the largest distance "
        "from the middle person only.",
        topic="paths", level=1),
    out("""near = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"],
        "D": ["B", "C", "E"], "E": ["D"]}
dist, queue = {"A": 0}, ["A"]
for person in queue:
    for friend in near[person]:
        if friend not in dist:
            dist[friend] = dist[person] + 1
            queue.append(friend)
print(dist["D"], dist["E"], len(dist))""",
        ["2 3 5", "3 4 5", "2 3 4", "1 2 5"], 0,
        "Work outwards from A, one circle of friends at a time.",
        "B and C are 1 step from A, D is 2 and E is 3. The search meets D twice (from B and from C), but keeps the first "
        "number. `dist` holds all 5 people, A included. This is breadth-first search.",
        question="The loop also visits the names that are added to `queue` while it runs. What does this print?",
        topic="paths", level=2,
        diagram="""
step 0   step 1   step 2   step 3
  A  ---   B  ---   D  ---   E
  A  ---   C  ---   D
"""),
    mcq("A message can travel only in the direction of an arrow. Distance is the fewest arrows on a route. What are the "
        "distances from A to C, and from C to A?",
        ["2 and 3", "2 and 2", "3 and 2", "1 and 3"], 0,
        "Find each route separately; the way back need not be the way there.",
        "A -> B -> C takes 2 steps. Back, the only route is C -> D -> E -> A: 3 steps. In a directed network the two "
        "distances can differ, and one of them may not exist at all.",
        code="""
arrows:  A -> B
         B -> C
         C -> D
         D -> E
         E -> A
""", lang="text",
        topic="paths", level=2),
    tf("In a road network whose edges carry travel times, the route with the fewest edges is always the quickest one.",
       False,
       "What does the number on each edge add to a journey?",
       "One road of 60 minutes is slower than two roads of 10 minutes each. Counting edges is right only when every edge "
       "costs the same; otherwise add up the weights, as Dijkstra's algorithm does.",
       topic="paths", level=2),
    mcq("A connected network of 10,000 people has an average distance of 4 between two people and a diameter of 19. What "
        "is the most likely picture?",
        ["Most are close, and a few hang on a long thin chain", "Most are 19 steps apart, and a few are close together",
         "It has split into two parts that lie 19 steps apart", "It is one long line in which everybody has two friends"], 0,
        "One of the two numbers is set by a single pair.",
        "The diameter is the worst pair of all, so one chain of loosely attached people is enough to make it large. The average "
        "describes the usual pair. This is why the diameter alone is a fragile summary.",
        topic="paths", level=3,
        diagram="""
 (  dense crowd  )
 (  4 steps to   ) -- o -- o -- o -- ... -- o
 (  most others  )       the far end: 19
"""),
    out("""messages = {("A", "B"): 10, ("B", "C"): 10, ("A", "C"): 2}
length = {pair: 1 / n for pair, n in messages.items()}
direct = length["A", "C"]
via_b = length["A", "B"] + length["B", "C"]
print(direct, via_b, "via B" if via_b < direct else "direct")""",
        ["0.5 0.2 via B", "0.5 0.2 direct", "2.0 20.0 direct", "0.5 0.1 via B"], 0,
        "What does 1 / n do to a pair that writes to each other a lot?",
        "Many messages mean a strong tie, which should be a short length: 1/10 + 1/10 = 0.2 against 1/2 = 0.5. Using the raw "
        "counts as lengths would do the opposite and send the route along the weakest tie.",
        topic="paths", level=3),
    mcq("A program finds distances by searching outwards from every node, and averages all distances it finds. After one "
        "broker's account is deleted, the average falls from 5.1 to 2.4. An analyst reports that people have moved closer "
        "together. What is the likely explanation?",
        ["The network broke up, and unreachable pairs were left out", "The broker's links were slow, and shorter ones replaced them",
         "The others made new friends, which shortened most routes", "The average was divided by one node fewer than before"], 0,
        "What does such a program record for two people with no route between them?",
        "Deleting a node cannot shorten the distance between two others. If the network falls into small pieces, only pairs "
        "inside a piece still have a distance, and those are short. Report the share of pairs that are connected as well.",
        topic="paths", level=4,
        analogy="Like reporting a faster average response time because the slow requests now fail and are not logged."),
    mcq("In a connected, undirected network a breadth-first search from one node finds that the furthest node is 7 steps away. "
        "What does this one search tell you about the diameter?",
        ["It is at least 7 and at most 14", "It is exactly 7, by definition", "It is at least 7, with no upper limit",
         "It is at most 7, and may be less"], 0,
        "Any two nodes can meet by way of the starting node.",
        "One pair is 7 apart, so the diameter is at least 7. Any two nodes can go through the start in at most 7 + 7 = 14 steps, "
        "so it cannot be larger. One cheap search gives bounds; the exact value needs more searches.",
        topic="paths", level=4),
    # ---------------------------------------------------------------- components
    fill("A component is a group of people who can all reach each other through friendships, with no friendship leading out of "
         "the group. Someone with no friends is a component too. This network has _____ components (a whole number).",
         "3",
         "Start with one person, collect everyone you can reach, then start again with someone left over.",
         "{A, B, C}, {D, E} and {F}. F has no friendships and forms a component alone.",
         code="""
people:       A B C D E F
friendships:  A - B
              B - C
              D - E
""", lang="text",
         topic="components", level=1),
    tf("A component of a friendship network is a group in which everyone can be reached from everyone else. So two people in "
       "the same component must be friends with each other.",
       False,
       "Being reached may take several steps.",
       "They need only be joined by some chain of friends. In A - B - C, A and C are in one component without being friends.",
       topic="components", level=1),
    fill("A friendship network has 9 components. Two new friendships are made: one between two people of the same component, and "
         "one between people of two different components. The network now has _____ components (a whole number).",
         "8",
         "Only one of the two friendships connects something that was not connected before.",
         "The friendship inside a component changes nothing. The other joins two components into one: 9 - 1 = 8.",
         topic="components", level=2),
    mcq("A strongly connected component is a largest group of nodes in which each can reach every other by following the arrows. "
        "How many are there here?",
        ["3", "1", "2", "5"], 0,
        "From which nodes can you leave and come back again?",
        "A, B and C can go round and reach each other. D can be reached, but there is no way back from it, and the same holds "
        "for E. So {A, B, C}, {D} and {E}. Ignoring direction, all five form one piece.",
        code="""
arrows:  A -> B
         B -> C
         C -> A
         C -> D
         D -> E
""", lang="text",
        topic="components", level=2,
        diagram="""
A ---> B
 ^    /
  \\  v
   C ---> D ---> E
[ A B C ]  [ D ]  [ E ]
"""),
    tf("If every account in a follow network can reach every other along the arrows, then the network is still in one piece when "
       "you ignore the direction of the arrows.",
       True,
       "What happens to a route when arrows turn into plain lines?",
       "Every route along arrows is also a route along plain lines, so ignoring direction can only add routes. The reverse is "
       "false: A -> B is one piece without direction, but B cannot reach A.",
       topic="components", level=2),
    out("""near = {1: [2], 2: [1, 3], 3: [2], 4: [5], 5: [4], 6: []}
seen, sizes = set(), []
for start in near:
    stack, size = [start], 0
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            size += 1
            stack += near[node]
    sizes.append(size)
print(sizes)""",
        ["[3, 0, 0, 2, 0, 1]", "[3, 3, 3, 2, 2, 1]", "[3, 2, 1, 0, 0, 0]", "[1, 2, 1, 1, 1, 0]"], 0,
        "What does the search count when its start was already seen?",
        "The components have sizes 3, 2 and 1, but the loop also starts from nodes 2, 3 and 5, which were counted before, and "
        "adds a 0 for each. So `len(sizes)` would report 6 components. Skip starts that are in `seen`.",
        question="The program should list the sizes of the components. What does it really print?",
        topic="components", level=3),
    fill("Ten people form a friendship network that is not connected: at least two of them have no path between them. The largest "
         "number of friendships the network can have is _____ (a whole number).",
         "36",
         "Leave out as little as possible: how small can the cut-off part be?",
         "Leave one person alone and let the other nine all be friends: 9 x 8 / 2 = 36. Two groups of five would have only 20. So "
         "a network can be very dense (36 of 45 pairs) and still not be connected.",
         topic="components", level=3),
    out("""follows = {"A": ["B"], "B": ["C"], "C": ["A"], "D": ["A"]}

def reach(start):
    seen, stack = set(), [start]
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack += follows[node]
    return seen

print([n for n in "ABCD" if n in reach("A") and "A" in reach(n)])""",
        ["['A', 'B', 'C']", "['A', 'B', 'C', 'D']", "['B', 'C']", "['A']"], 0,
        "Both conditions must hold: there, and back again.",
        "B and C can be reached from A and can reach A. D can reach A, but nobody follows D, so A never gets to D. The result is "
        "the strongly connected component of A. (A reaches itself with zero steps.)",
        topic="components", level=3),
    mcq("A network of 1,000,000 people has two components of 400,000 people each. Ten new friendships form, each between two "
        "people picked at random. What is the chance that none of the ten joins the two large components?",
        ["About 2%", "About 17%", "About 32%", "About 68%"], 0,
        "For one friendship, the first person may come from either of the two components.",
        "One friendship joins them with chance 2 x 0.4 x 0.4 = 0.32, so it fails with 0.68, and ten fail with 0.68^10 = 0.02. "
        "Forgetting the factor 2 gives 17%. This is why random links leave one giant component, not two.",
        topic="components", level=4),
    # ---------------------------------------------------------------- clustering
    mcq("The clustering coefficient of a person is the share of the pairs of their friends who are friends with each other. "
        "Ravi's friends are P, Q and R. Only P and Q know each other. What is Ravi's clustering coefficient?",
        ["1/3", "2/3", "1/6", "1/2"], 0,
        "List the pairs of friends first.",
        "The pairs are P-Q, P-R and Q-R, and one of the three is linked: 1/3. The 2/3 comes from counting the people P and Q "
        "in place of pairs, and 1/6 from counting each pair twice below the line but once above it.",
        topic="clustering", level=1,
        diagram="""
     Ravi
   /  |  \\
  P   Q   R
  |___|          1 linked pair of 3
"""),
    tf("Nila has four friends, and all of them are friends with each other. Her clustering coefficient, the share of pairs of "
       "her friends who are friends, is 1.",
       True,
       "How many of the pairs are missing a friendship?",
       "All 6 pairs among her four friends are linked, and 6 / 6 = 1, the largest possible value. She sits in a tight circle.",
       topic="clustering", level=1),
    mcq("A wedding planner has 6 clients. None of the clients knows another client. The clustering coefficient is the share of "
        "pairs of a person's contacts who know each other. What is the planner's coefficient?",
        ["0", "1", "1/6", "1/15"], 0,
        "How many of the pairs of clients are linked?",
        "Six clients form 15 pairs, and 0 of them are linked: 0 / 15 = 0. The planner is the only link between them.",
        topic="clustering", level=1,
        analogy="A service that many others call, while they never call each other: a star, not a mesh."),
    fill("A person has 5 friends. Among these friends there are 7 friendships. The clustering coefficient is the share of pairs of "
         "friends who are friends themselves. It is _____ (a decimal with one place).",
         "0.7",
         "Five friends make k(k - 1) / 2 pairs.",
         "5 x 4 / 2 = 10 pairs, and 7 of them are linked: 7 / 10 = 0.7.",
         topic="clustering", level=2),
    out("""friends = {"A": ["B", "C", "D"], "B": ["A", "C"],
           "C": ["A", "B", "D"], "D": ["A", "C"]}

def clustering(person):
    f = friends[person]
    pairs = [(x, y) for x in f for y in f if x < y]
    linked = sum(y in friends[x] for x, y in pairs)
    return round(linked / len(pairs), 2)

print(clustering("A"), clustering("B"))""",
        ["0.67 1.0", "0.33 1.0", "0.67 0.5", "1.0 0.67"], 0,
        "`x < y` keeps each pair of friends once.",
        "A's friends form the pairs B-C, B-D and C-D; the first and last are linked: 2/3. B has only the pair A-C, which is "
        "linked: 1.0. Fewer friends often means a higher coefficient, because there are fewer pairs to fill.",
        topic="clustering", level=2,
        diagram="""
A --- B
| \\   |
|   \\ |      missing: B - D
D --- C
"""),
    mcq("Density is the share of all pairs of people who are friends. In a network the density is 0.001, while two friends of "
        "the same person are friends with each other with probability 0.4. What does the gap tell you?",
        ["People form tight circles inside a sparse network", "Most pairs of people in the network are friends",
         "The network must be split into many components", "One of the values is wrong, as the two must agree"], 0,
        "Compare two random people with two people who share a friend.",
        "Sharing a friend makes a friendship 400 times more likely than for a random pair. That is typical of social networks: "
        "few of all possible links exist, and those that exist gather in circles.",
        topic="clustering", level=2),
    out("""linked_pairs = {"A": 1, "B": 1, "C": 1, "D": 0}
all_pairs = {"A": 1, "B": 1, "C": 3, "D": 0}
each = [linked_pairs[p] / all_pairs[p] if all_pairs[p] else 0
        for p in "ABCD"]
average = sum(each) / 4
overall = sum(linked_pairs.values()) / sum(all_pairs.values())
print(round(average, 2), overall)""",
        ["0.58 0.6", "0.6 0.58", "0.78 0.6", "0.58 0.2"], 0,
        "One value averages four fractions; the other divides two totals.",
        "The fractions are 1, 1, 1/3 and 0 (D has one friend, so no pairs): 2.33 / 4 = 0.58. The totals give 3 / 5 = 0.6. Both "
        "are called the clustering of a network, so say which one you use. Leaving D out would give 0.78.",
        question="A, B and C are all friends, and D is a friend of C only. For each person the code holds the linked pairs of "
                 "friends and all pairs of friends. What does it print?",
        topic="clustering", level=3),
    tf("Two people who have no friend in common become friends. This can lower the clustering coefficient of either of them (the share "
       "of linked pairs among a person's friends), but it cannot raise it.",
       True,
       "Which new pairs of friends does each of the two get, and are any of them linked?",
       "Each gets a new friend whom none of the old friends knows, so only unlinked pairs are added: the bottom of the fraction grows, "
       "the top does not. A coefficient of 0 stays 0. Links that reach out of a circle always cost clustering.",
       topic="clustering", level=3),
    out("""couple_members = 100
hub_linked, hub_pairs = 50, 100 * 99 // 2
average = (couple_members * 1 + hub_linked / hub_pairs) / 101
overall = (couple_members + hub_linked) / (couple_members + hub_pairs)
print(round(average, 2), round(overall, 2))""",
        ["0.99 0.03", "0.99 0.99", "0.03 0.99", "0.5 0.03"], 0,
        "In which of the two does the host weigh more than any guest?",
        "Every guest's two friends (partner and host) know each other, so 100 of 101 people have coefficient 1 and the average "
        "is 0.99. Of the 5,050 pairs in total, 4,950 belong to the host, and nearly all are unlinked: 150 / 5,050 = 0.03.",
        question="A host knows 100 guests, who come as 50 couples; guests know only their partner and the host. The code "
                 "computes the average of the 101 clustering coefficients, then linked pairs / all pairs over the whole "
                 "network. What does it print?",
        topic="clustering", level=4),
    out("""import numpy as np
A = np.ones((4, 4), dtype=int) - np.eye(4, dtype=int)
A[0, 1] = A[1, 0] = 0
walks = np.trace(A @ A @ A)
print(walks, walks // 6)""",
        ["12 2", "24 4", "6 1", "12 4"], 0,
        "The trace of A @ A @ A counts walks of three steps that end where they began.",
        "Four nodes are all linked except 0 and 1, which leaves the triangles 0-2-3 and 1-2-3. Each triangle is walked from 3 "
        "starting points in 2 directions, 6 times in all: 12 walks, 12 / 6 = 2 triangles.",
        question="`A` is the adjacency matrix of an undirected network. What does this print?",
        topic="clustering", level=4),
    # ---------------------------------------------------------------- closeness
    mcq("Degree centrality ranks people by their number of direct friends. Who comes first here?",
        ["A", "D", "E", "F"], 0,
        "Count how often each letter appears in the list.",
        "A has 3 friends (B, C, D). D and E have 2 each, and B, C and F have 1.",
        code="""
friendships:  A - B
              A - C
              A - D
              D - E
              E - F
""", lang="text",
        topic="closeness", level=1),
    fill("Five people stand in a line and each knows only their neighbours: A - B - C - D - E. The distance between two people is "
         "the number of links between them. The distances from C to the four others add up to _____ (a whole number).",
         "6",
         "Two people are one link away. How far are the other two?",
         "B and D are 1 link away, A and E are 2: 1 + 1 + 2 + 2 = 6. From A the sum is 1 + 2 + 3 + 4 = 10. A small sum means "
         "central, and closeness is built on it.",
         topic="closeness", level=1),
    mcq("Closeness centrality is high for a person whose distances to all others are small. Which question does it answer?",
        ["Who can reach everyone in few steps?", "Who has the most direct friends?", "Whose friends all know each other?",
         "Who lies on most routes of others?"], 0,
        "It uses the distance to every other person, not only to the nearest ones.",
        "Small distances to all others mean that news from this person arrives everywhere quickly. Counting direct friends is "
        "degree, lying on the routes of others is betweenness, and friends who know each other is clustering.",
        topic="closeness", level=1,
        analogy="Choosing the site of a warehouse so that all shops are near, not only the shop next door."),
    fill("In a connected network of n people, closeness = (n - 1) / (sum of the distances to all others). Asha's distances to the "
         "five others are 1, 1, 2, 3 and 3. Her closeness is _____ (a decimal with one place).",
         "0.5",
         "n counts Asha as well.",
         "n = 6, so 5 / (1 + 1 + 2 + 3 + 3) = 5 / 10 = 0.5. In other words, the average distance is 2 and closeness is 1 / 2.",
         topic="closeness", level=2),
    out("""steps = {"Asha": [1, 1, 1, 2, 3, 4],
         "Bala": [1, 1, 2, 2, 2, 3]}
for person, d in steps.items():
    print(person, d.count(1), round(len(d) / sum(d), 2))""",
        ["Asha 3 0.5\nBala 2 0.55", "Asha 3 0.55\nBala 2 0.5", "Asha 3 2.0\nBala 2 1.83", "Asha 1 0.5\nBala 1 0.55"], 0,
        "Friends are the people at distance 1.",
        "Asha has 3 friends and closeness 6 / 12 = 0.5. Bala has 2 friends and closeness 6 / 11 = 0.55. Asha knows more people, "
        "but Bala stands nearer the middle, so the two measures rank them differently.",
        question="Each list holds a person's distances to the six others in one network. The code prints the number of friends and "
                 "the closeness, (n - 1) / (sum of distances). What appears?",
        topic="closeness", level=2,
        diagram="""
L1
  \\
   Asha -- Bala -- C -- D -- E
  /
L2
"""),
    tf("In a connected network, the person with the most friends always has the smallest average distance to everyone else.",
       False,
       "One of the two measures looks only one step away. Which one?",
       "A person can have many friends who all sit at the edge of the network, far from the rest. Degree looks one step away; "
       "closeness looks at everyone.",
       topic="closeness", level=2),
    out("""from math import inf
pair = [1, inf, inf, inf, inf]      # knows one person, reaches one
hub = [1, 1, 2, inf, inf]           # knows two, reaches three
for d in (pair, hub):
    known = [x for x in d if x != inf]
    plain = len(known) / sum(known)
    harmonic = sum(1 / x for x in d) / len(d)
    print(plain, harmonic)""",
        ["1.0 0.2\n0.75 0.5", "0.2 1.0\n0.5 0.75", "1.0 1.0\n0.75 0.75", "0.0 0.2\n0.0 0.5"], 0,
        "`1 / inf` is 0.0, so an unreachable person adds nothing.",
        "The plain score skips unreachable people, so someone in a lonely pair gets a perfect 1.0 and beats the better "
        "connected hub (3 / 4). The harmonic score adds 1 / distance for all: 1 / 5 = 0.2 against 2.5 / 5 = 0.5.",
        question="Six people form two separate groups. Each list holds one person's distances to the five others. What does this "
                 "print?",
        topic="closeness", level=3),
    mcq("An arrow u -> v means that u follows v, and a post travels from an account to its followers. You want closeness to rank "
        "accounts by how quickly their posts could reach everyone. Which distances should be added up for an account?",
        ["From all others to this account, along the arrows", "From this account to all others, along the arrows",
         "Between this account and others, ignoring arrows", "From this account to those it follows directly"], 0,
        "In which direction does a post move compared with the arrow?",
        "A post moves against the follow arrow, so an account three arrows away from you, on a path that leads to you, gets your "
        "post after three hand-overs. Libraries choose one direction by default, so check which one before you read a ranking.",
        topic="closeness", level=3,
        diagram="""
follows:  X ---> Y ---> you
posts:    X <--- Y <--- you
"""),
    fill("In a connected friendship network of 102 people, Zoya has exactly one friend, Meera. The distances from Meera to the 101 "
         "others (Zoya included) add up to 200. The distances from Zoya to the 101 others add up to _____ (a whole number).",
         "300",
         "Take any third person. How does Zoya's distance to them compare with Meera's?",
         "Every route from Zoya starts with the step to Meera, so for each of the 100 other people her distance is Meera's plus 1. The "
         "link between the two counts 1 in both sums: 200 + 100 = 300. Closeness falls from 101 / 200 to 101 / 300: who has a single "
         "friend is always about one step further from everyone than that friend.",
         topic="closeness", level=4,
         diagram="""
Zoya --- Meera --- ... --- someone
  1        +       d         Zoya: d + 1,  Meera: d
"""),
    # ---------------------------------------------------------------- betweenness
    mcq("Two teams of ten people work closely inside each team. Nila knows one person in each team, and there is no other link "
        "between the teams. Which measure makes Nila stand out, and why?",
        ["Betweenness: all routes between the teams use her", "Degree: she knows more people than the others do",
         "Clustering: her two contacts know each other well", "Density: she raises the number of links in both teams"], 0,
        "She has only two contacts. What would happen without her?",
        "Betweenness counts how often a person lies on the shortest routes between others, and every route from one team to the "
        "other goes through Nila. Her degree is only 2, and her two contacts do not know each other.",
        topic="betweenness", level=1,
        diagram="""
( team 1 ) --- Nila --- ( team 2 )
"""),
    tf("A person with exactly one friend can never lie in the middle of a shortest path between two other people.",
       True,
       "To be in the middle of a path you must come in and go out again.",
       "A path that enters by the only friendship would have to leave by the same one, so it would not be shortest. The person's "
       "betweenness is 0.",
       topic="betweenness", level=1,
       analogy="A house at the end of a dead-end street has no through traffic."),
    fill("The raw betweenness of a person counts the pairs of other people whose shortest path passes through that person. Five "
         "people stand in a line: A - B - C - D - E. The raw betweenness of C is _____ (a whole number; count each pair once).",
         "4",
         "Which pairs have one person on each side of C?",
         "A or B on the left with D or E on the right: 2 x 2 = 4 pairs. The pair A and B, for example, does not need C.",
         topic="betweenness", level=1),
    mcq("Raw betweenness gives a node one point for each pair of other nodes whose shortest path runs through it. If a pair has "
        "several shortest paths, the node gets the share of them that it lies on. What is the raw betweenness of B?",
        ["0.5", "1", "2", "0"], 0,
        "Which pair is not linked directly, apart from pairs with B in them? How many shortest paths does it have?",
        "Pairs without B: A-C, A-D and C-D. The last two are friends. A and C have two shortest paths, through B and through D, so "
        "B gets half a point. Giving it a full point would count the pair once for B and once for D.",
        code="""
friendships:  A - B
              B - C
              C - D
              D - A
""", lang="text",
        topic="betweenness", level=2,
        diagram="""
A --- B
|     |      A to C:  A-B-C  or  A-D-C
D --- C
"""),
    mcq("You may tell a secret offer to one customer, who will tell all direct friends. The friends will not pass it on. You want as "
        "many people as possible to hear it. By which measure should you choose the customer?",
        ["Degree", "Betweenness", "Closeness", "Clustering"], 0,
        "How many steps does the news travel?",
        "The news stops after one step, so only the number of direct friends counts: degree. Closeness and betweenness look at "
        "longer routes, which this news never takes.",
        topic="betweenness", level=2),
    mcq("The raw betweenness of a node is the number of pairs of other nodes whose shortest path runs through it (all shortest paths "
        "are unique here). Who has the highest degree, and who has the highest betweenness?",
        ["Degree: C and D. Betweenness: M", "Degree: M. Betweenness: C and D", "Degree: C and D. Betweenness: C and D",
         "Degree: M. Betweenness: M"], 0,
        "For M, count the pairs with one person on each side. Then do the same for C.",
        "C and D have 3 friends each, M has 2. M lies between {A, B, C} and {D, E, F}: 3 x 3 = 9 pairs. C lies between {A, B} and "
        "{M, D, E, F}: 2 x 4 = 8 pairs, and so does D. The top broker need not be the most popular.",
        code="""
A         E
| \\     / |
|  C-M-D  |
| /     \\ |
B         F
""", lang="text",
        topic="betweenness", level=3),
    out("""routes = {"A-D": ["ABD", "ACD"], "A-E": ["ABDE", "ACDE"],
          "B-C": ["BAC", "BDC"], "B-E": ["BDE"], "C-E": ["CDE"]}

def score(node):
    total = 0
    for paths in routes.values():
        through = [p for p in paths if node in p[1:-1]]
        total += len(through) / len(paths)
    return total

print(score("B"), score("D"))""",
        ["1.0 3.5", "2.0 5.0", "0.4 0.8", "1.0 4.0"], 0,
        "`p[1:-1]` drops the two ends of a route.",
        "B is on one of two routes for A-D and for A-E: 0.5 + 0.5 = 1.0. D is on both routes of A-E, on one of two of B-C, and on "
        "the only route of B-E and of C-E: 1 + 0.5 + 1 + 1 = 3.5. Counting every route in full would give 2 and 5.",
        question="`routes` lists all shortest paths for the pairs that are not friends. What does this print (raw betweenness of B, "
                 "then of D)?",
        topic="betweenness", level=3,
        diagram="""
    B
  /   \\
A       D --- E
  \\   /
    C
"""),
    fill("Normalised betweenness = raw betweenness / number of pairs of other people. In an undirected network of 12 people, Tara has "
         "a raw betweenness of 11, with each pair counted once. Her normalised betweenness is _____ (a decimal with one place).",
         "0.2",
         "Tara herself is not part of any of these pairs.",
         "The other 11 people form 11 x 10 / 2 = 55 pairs, and 11 / 55 = 0.2. Dividing makes networks of different size comparable; "
         "it does not change the ranking inside one network.",
         topic="betweenness", level=3),
    mcq("Exact betweenness needs a shortest-path search from every node. Your network has 50 million nodes and 1 billion edges, and a "
        "search from one node takes a minute. You need a good list of the top brokers. What is a sound approach?",
        ["Search from a random sample of nodes and scale the counts up", "Compute it exactly on a random 1% of the nodes and their links",
         "Rank the nodes by degree, which gives the same order anyway", "Compute it exactly from the 1,000 nodes with the highest degree"], 0,
        "Keep the whole network, and save on something else.",
        "Each search adds its part to the total, so a random sample of starting nodes gives an estimate on the full network, and the "
        "top nodes usually show up near the top of it. Keeping 1% of the nodes destroys nearly all routes, and starting only from hubs biases the counts.",
        topic="betweenness", level=4),
    mcq("One router has the highest betweenness (share of shortest paths through it) in an office network. It is switched off for "
        "a test. All others stay connected, and the average distance rises only from 3.1 to 3.2. What does this show?",
        ["Other routes, almost as short, existed beside those through it", "Its betweenness was miscalculated, since the paths got longer",
         "Its neighbours had no other links, so few paths ever used it", "Betweenness counts direct links, which a test does not change"], 0,
        "Betweenness sees only the shortest paths. What does it say about the second shortest?",
        "A route through the router may be 3 steps and the detour 4: the router gets all the credit, though losing it costs little. "
        "High betweenness marks where shortest paths run, not what is irreplaceable. To test that, remove the node and measure.",
        topic="betweenness", level=4,
        analogy="The fastest road takes all the traffic, even if the parallel road is one minute slower."),
    # ---------------------------------------------------------------- heavy-tails
    out("""from statistics import mean, median
friends = [2, 2, 2, 2, 2, 2, 2, 2, 74]
print(mean(friends), median(friends))""",
        ["10 2", "2 10", "38 2", "10 10"], 0,
        "The mean shares the total among all nine; the median is the middle value.",
        "The total is 8 x 2 + 74 = 90, so the mean is 10, a number that fits nobody. The median is 2, which is what eight of nine "
        "people have. One hub is enough to pull the mean away.",
        topic="heavy-tails", level=1,
        analogy="One billionaire walks into a tea shop, and the average customer becomes a millionaire."),
    tf("If the members of a site have 35 friends on average, then about half of the members must have more than 35 friends.",
       False,
       "That sentence fits the median. Does it fit the mean?",
       "A few members with thousands of friends pull the average up, so far more than half can lie below it. Only the median "
       "splits people into two halves.",
       topic="heavy-tails", level=1),
    out("""followers = [900, 50, 20, 10, 10, 5, 3, 1, 1, 0]
average = sum(followers) / len(followers)
print(followers[0] / sum(followers))
print(sum(f < average for f in followers))""",
        ["0.9\n9", "0.9\n5", "0.1\n9", "9.0\n1"], 0,
        "The followers add up to 1,000.",
        "One account holds 900 of 1,000 followers: a share of 0.9. The average is 100, and nine of the ten accounts are below it. "
        "For heavy-tailed counts, report the median and the share of the top accounts.",
        topic="heavy-tails", level=2),
    out("""friends = {"A": ["B", "C", "D"], "B": ["A"],
           "C": ["A"], "D": ["A"]}
own = [len(f) for f in friends.values()]
theirs = [sum(len(friends[x]) for x in f) / len(f)
          for f in friends.values()]
print(sum(own) / 4, sum(theirs) / 4)""",
        ["1.5 2.5", "2.5 1.5", "1.5 1.5", "1.5 1.0"], 0,
        "For B, `theirs` holds the number of friends that A has.",
        "People have (3 + 1 + 1 + 1) / 4 = 1.5 friends on average. Their friends have 1 (seen by A) and 3, 3, 3 (seen by B, C, D): "
        "10 / 4 = 2.5. A is counted three times because A is on three lists. This is the friendship paradox.",
        question="The first number is the average number of friends people have. The second is the average number of friends that "
                 "their friends have. What does this print?",
        topic="heavy-tails", level=2,
        diagram="""
B --- A --- C      own:     3 1 1 1
      |            friends': 1 3 3 3
      D
"""),
    tf("In a friendship network where everyone has the same number of friends (at least one), people's friends have, on average, exactly as many "
       "friends as the people themselves.",
       True,
       "What makes friends better connected than people in general, and is it present here?",
       "The friendship paradox comes from differences: popular people are counted on more lists. If everyone has k friends, every "
       "friend has k friends as well, and the gap is 0. The more unequal the degrees, the larger the gap tends to be.",
       topic="heavy-tails", level=3),
    fill("One person has 5 friends, and each of these 5 people is friends only with that person. You pick one of the 5 friendships at "
         "random, then one of its two ends at random. The expected number of friends of the person you get is _____ (a whole "
         "number).",
         "3",
         "How likely is it that you get the popular person?",
         "Every friendship has the popular person at one end, so you get that person half of the time: (5 + 1) / 2 = 3. The plain "
         "average over the six people is only 10 / 6 = 1.67. Following links favours well-connected people.",
         topic="heavy-tails", level=3),
    mcq("In a network most accounts have only one or two links and some hubs have thousands. In test 1 you delete 100 random accounts; in test 2 "
        "the 100 accounts with the most links. What do you expect for the rest of the network?",
        ["Test 1 changes little; test 2 may break it into pieces", "Test 2 changes little; test 1 may break it into pieces",
         "Both do the same damage, as 100 accounts go each time", "Neither does any damage, as most accounts have few links"], 0,
        "Who are you likely to hit when you pick at random?",
        "Random picks mostly hit small accounts, which carry few routes. The hubs hold a large share of the links, so losing them "
        "can cut many others off. Heavy-tailed networks stand up well to random loss and badly to a targeted one.",
        topic="heavy-tails", level=3),
    mcq("From a site with millions of accounts you draw two random samples of 1,000 each. The mean number of followers is 320 in one "
        "sample and 2,900 in the other. The medians are 41 and 43. What is the most likely reason?",
        ["One sample caught a huge account, which moved only its mean", "One sample was not random, or the two means would be close",
         "The medians are wrong, since they should follow the means", "Follower counts rose a lot between the first and second draw"], 0,
        "One summary jumped and the other did not. What are the two sensitive to?",
        "One account with 2,600,000 followers adds 2,600 to the mean of its sample and hardly touches the median. With a heavy tail the "
        "mean jumps from sample to sample even when the sampling is sound, so do not read such a jump as a change on the site.",
        topic="heavy-tails", level=3),
    out("""groups = [10, 10, 10, 170]        # members in each group
per_group = sum(groups) / len(groups)
per_member = sum(g * g for g in groups) / sum(groups)
print(per_group, per_member)""",
        ["50.0 146.0", "50.0 50.0", "146.0 50.0", "50.0 170.0"], 0,
        "How many people would answer '170' if you asked every member for the size of their group?",
        "The average group has 200 / 4 = 50 members. But 170 of the 200 people sit in the large group, so the average answer of a "
        "member is (3 x 100 + 28,900) / 200 = 146. Like the friendship paradox, large things are counted more often.",
        question="Everyone is in exactly one group. What does this print (average size over groups, then over members)?",
        topic="heavy-tails", level=3),
    out("""seen = [1, 4, 4, 4, 4]        # friends of each person reached
plain = sum(seen) / len(seen)
adjusted = len(seen) / sum(1 / k for k in seen)
print(plain, adjusted)""",
        ["3.4 2.5", "3.4 3.4", "2.5 3.4", "3.4 5.0"], 0,
        "`1 / k` for a person with 4 friends is 0.25. Add up the five values.",
        "The plain mean is 17 / 5 = 3.4. A person with k friends is reached k times as often as a person with one, so each answer gets "
        "weight 1 / k: 5 / (1 + 4 x 0.25) = 2.5. Following links without this correction overstates the average degree.",
        question="Interviewers pick friendships at random and visit one end of each, also at random. They want the average number of "
                 "friends of people in the town. The code computes the plain mean and an estimate that corrects for the way people "
                 "were reached. What does it print?",
        topic="heavy-tails", level=4),
    # ---------------------------------------------------------------- small-worlds
    mcq("Researchers often call a social network a 'small world'. Which two features does the name stand for?",
        ["Tight circles of friends, and few steps between any two people", "Few members in total, and a friendship between any two people",
         "Loose circles of friends, and many steps between any two people", "Equal circles of friends, and one leader who knows all people"], 0,
        "Think of meeting a stranger abroad and finding a friend in common.",
        "Friends of a person tend to know each other (high clustering), and still most pairs are joined by a short chain. The number "
        "of members can be very large.",
        topic="small-worlds", level=1),
    tf("A network of hundreds of millions of people cannot be a small-world network, because it has too many members.",
       False,
       "What is small: the number of people, or the number of steps?",
       "'Small' refers to the short chains between people. If each step multiplies the number of people you can reach, even hundreds "
       "of millions are only a few steps away.",
       topic="small-worlds", level=1),
    out("""reached, steps = 1, 0
while reached < 100_000_000:
    reached *= 100
    steps += 1
print(steps)""",
        ["4", "8", "5", "1000000"], 0,
        "Write 100,000,000 as 100 x 100 x ...",
        "100 x 100 x 100 x 100 = 100,000,000, so 4 steps are enough. Reach grows by multiplication, so the number of steps grows only "
        "with the logarithm of the number of people. Real circles overlap, which adds some steps.",
        question="Suppose every step reaches 100 times as many people as the step before. What does this print?",
        topic="small-worlds", level=2),
    mcq("People in a town have about 200 friends each. You expect 200 x 200 = 40,000 people within two steps of a person, but count only "
        "9,000. The data are complete. What is the main reason?",
        ["Friends have friends in common, who were counted many times", "Friends of friends are, by definition, one step away from you",
         "Most people have far more friends than the average suggests", "Two steps lead to 200 + 200 people, and not to 200 x 200"], 0,
        "When would 200 x 200 be exactly right?",
        "The product assumes that no two friends share another friend. In real circles many of your friends know the same people, and "
        "each other. This overlap (clustering) slows down the growth.",
        topic="small-worlds", level=2,
        analogy="Adding up the visitors of each web page counts the same person again on every page."),
    out("""def farthest(near):
    dist, queue = {0: 0}, [0]
    for u in queue:
        for v in near[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                queue.append(v)
    return max(dist.values())
ring = {i: [(i - 1) % 12, (i + 1) % 12] for i in range(12)}
before = farthest(ring)
ring[0].append(6); ring[6].append(0)
print(before, farthest(ring))""",
        ["6 3", "6 1", "11 6", "6 5"], 0,
        "The new link takes person 0 straight to the opposite side. Who is hardest to reach now?",
        "On the plain ring the opposite person, 6, is 6 steps away. With the link 0 - 6, person 6 is 1 step away, 5 and 7 are 2, and "
        "3, 4, 8 and 9 are 3. One long link halved the largest distance from 0.",
        question="Twelve people stand in a ring, and each knows the two next to them. Then persons 0 and 6 become friends. What does "
                 "this print (largest distance from person 0, before and after)?",
        topic="small-worlds", level=3,
        diagram="""
person    0  1  2  3  4  5  6  7  8  9 10 11
before    0  1  2  3  4  5  6  5  4  3  2  1
after     0  1  2  3  3  2  1  2  3  3  2  1
"""),
    mcq("Start with a ring of 10,000 people in which everyone knows the 10 nearest. Now move 1 in 100 links to a random person. Distances drop "
        "sharply, but clustering hardly changes. Why?",
        ["A long link helps very many pairs but breaks few triangles", "A long link helps only two people but closes many triangles",
         "The moved links are too few to have an effect on any path", "The ring had no triangles, so there were none for it to lose"], 0,
        "Count what one moved link does to routes, and what it does to circles of friends.",
        "One long link shortens the way between two whole neighbourhoods, so thousands of pairs gain. It removes only the few triangles "
        "it was part of, and 99% of the links stay. That is how a network can be both tight and small.",
        topic="small-worlds", level=3),
    mcq("In an experiment, people had to pass a letter to a distant stranger, each time through someone they knew. The chains needed about 8 "
        "steps, while a computer with the full network finds routes of 5 steps. Why the difference?",
        ["People see only their own contacts and must guess the best one", "People pass letters at random, so every person gets the letter",
         "A computer counts people and not links, so it gives lower values", "A computer ignores weak contacts, which make the routes longer"], 0,
        "What does the computer know that a person in the chain does not?",
        "Finding a shortest path needs the whole map. A person knows a few contacts and guesses who is nearer to the target, by city or "
        "job. That short paths exist and that people can find them are two separate facts.",
        topic="small-worlds", level=3),
    mcq("A network of 50,000 people has an average degree of 1,000, an average distance of 2 and a clustering coefficient of 0.02. A "
        "report calls it a small world. A random network of the same size and degree is the usual yardstick. Is the report right?",
        ["No: random links alone would give a clustering of 0.02 as well", "No: in a small world the average distance must be larger than 2",
         "Yes: the average distance is short, and that alone is sufficient", "Yes: the clustering is above 0, and random links would give 0"], 0,
        "With random links, how likely are two of your friends to be linked?",
        "With random links any two people are linked with probability of about 1,000 / 50,000 = 0.02, friends of the same person "
        "included. So the clustering is no higher than chance. Short paths are normal in random networks; the circles are missing.",
        topic="small-worlds", level=4),
    mcq("Letters are passed from friend to friend towards a target. At every step a quarter of the letters are thrown away. The letters "
        "that arrived took 6 steps on average. What about the average number of steps for all letters, if none had been thrown away?",
        ["Probably more than 6: long chains were lost more often", "Probably less than 6: lost chains were the shortest ones",
         "Exactly 6: letters were thrown away without any pattern", "Exactly 8: the 6 steps are three quarters of the true average"], 0,
        "Compare the chance of arriving for a chain of 3 steps and one of 10.",
        "A chain of 3 steps survives with chance 0.75^3 = 0.42, a chain of 10 with 0.75^10 = 0.06. So the letters that arrive are mostly "
        "the short ones, and their average is too low. The loss is random per step, but not per chain.",
        topic="small-worlds", level=4,
        analogy="Judging how long downloads take only from those that finished: the long ones broke off more often."),
    # ---------------------------------------------------------------- building
    out("""messages = {("A", "B"): 12, ("B", "C"): 1,
            ("A", "C"): 5, ("C", "D"): 2}
edges = [pair for pair, n in messages.items() if n >= 3]
print(len(edges))""",
        ["2", "4", "3", "1"], 0,
        "Only pairs that meet the cut-off become edges.",
        "12 and 5 are at least 3; 1 and 2 are not. So 2 edges are left, and D has no edge at all any more.",
        question="Two people are linked if they exchanged at least 3 messages. What does this print?",
        topic="building", level=1),
    tf("Two analysts can start from the same complete chat log, make no mistakes, and still end up with different networks.",
       True,
       "Who decides what counts as a link?",
       "One may link people who wrote to each other once, the other only those who wrote ten times. Both are correct for their rule, "
       "so the rule has to be stated with the result.",
       topic="building", level=1),
    mcq("You link two people if they exchanged at least k emails last year. You raise k from 2 to 10. What can happen to the number of "
        "edges?",
        ["It falls or stays the same", "It rises or stays the same", "It can rise or fall", "It always falls to zero"], 0,
        "Can a pair meet the stricter rule without meeting the old one?",
        "Every pair with at least 10 emails also has at least 2, so no new edge can appear. Pairs with 2 to 9 emails lose theirs.",
        topic="building", level=1),
    out("""pairs = {"AB": 1, "AC": 1, "AD": 1, "AE": 1, "BC": 9, "BD": 7}
for least in (1, 5):
    kept = [p for p, n in pairs.items() if n >= least]
    text = "".join(kept)
    print(least, text.count("A"), text.count("B"))""",
        ["1 4 3\n5 0 2", "1 4 3\n5 4 3", "1 4 2\n5 0 2", "1 4 3\n5 2 0"], 0,
        "Count the edges of A and of B, first with all pairs, then with the strong ones.",
        "With all pairs A has 4 contacts and B has 3. With at least 5 messages A has none and B has 2 (C and D). Whether A or B leads "
        "depends on the cut-off: many weak ties against a few strong ones.",
        question="Each key is a pair of people, with the number of messages they exchanged. The code prints the cut-off, then the degree "
                 "of A and of B. What appears?",
        topic="building", level=2),
    mcq("Network X links the people of a company who emailed each other in one week of last March. Network Y links the same people if "
        "they did so at any time last year, that week included. Y has five times the density of X. What can you conclude about the company?",
        ["Little: a longer window collects more links by itself", "People wrote more emails per week in the rest of the year",
         "People had five times as many contacts after March ended", "March was an unusual month and should be left out of both"], 0,
        "What would you see if every week of the year were alike?",
        "A pair is linked in Y if it emailed in any of about 52 weeks, so Y must have at least as many links as X. To compare periods, "
        "use windows of the same length.",
        topic="building", level=2),
    fill("Two people are linked if they talked in at least 2 different weeks. By this rule the network has _____ edges (a whole number).",
         "3",
         "For each pair count the weeks, not the talks.",
         "P-R, Q-R and Q-S talked in at least two different weeks. P-Q talked three times, but all in week 1, and R-S twice in week 4. A "
         "rule of 'at least 2 talks' would have kept all five pairs.",
         code="""
pair    weeks in which they talked
P - Q   1, 1, 1
P - R   1, 3
Q - R   2, 4
R - S   4, 4
Q - S   1, 2, 3
""", lang="text",
         topic="building", level=2),
    mcq("Asha has two email addresses, and the data treat them as two people. With one she writes only to the sales team, with the other only "
        "to the design team. No other route joins the two teams. What does the network get wrong?",
        ["It shows no link between the teams and hides Asha as the bridge", "It shows too many links between the teams, as Asha counts twice",
         "It shows Asha as the bridge, but with twice her true betweenness", "It shows the right links, and only the number of nodes is off"], 0,
        "Try to walk from the sales team to the design team in this network.",
        "The two addresses are separate nodes with no edge between them, so the teams fall into different components, and neither address "
        "lies between them. Merging the accounts of one person comes before any measure.",
        topic="building", level=3,
        diagram="""
as stored:   sales --- asha1      asha2 --- design
as it is:    sales --------- Asha --------- design
"""),
    out("""contacts = [(1, "B", "C"), (5, "A", "B"), (8, "C", "D")]
knows = {"A"}
for day, u, v in sorted(contacts):
    if u in knows or v in knows:
        knows |= {u, v}
print(sorted(knows))""",
        ["['A', 'B']", "['A', 'B', 'C', 'D']", "['A', 'B', 'C']", "['A']"], 0,
        "Go through the days in order. On which day does B learn the news?",
        "B met C on day 1, before hearing the news from A on day 5. So C never gets it, and neither does D. Drawn without dates, A - B - C - D "
        "looks like a path; in time order it is not one.",
        question="Each entry is (day, person, person) for a meeting. A has news from the start and tells it at every meeting, as does "
                 "everyone who has heard it. What does this print?",
        topic="building", level=3,
        diagram="""
day:     1        5        8
       B - C    A - B    C - D
news:           A -> B    (C does not know)
"""),
    mcq("You link colleagues who exchanged at least 3 messages, and Priya has the highest betweenness by far. With at least 2 or at least 4 "
        "messages, she is not even in the top twenty. How should you report this?",
        ["Say that the finding depends on the cut-off and is not reliable", "Report the result for 3, since the other two are outliers",
         "Report the average of her three ranks as the final result", "Say that she is the main broker, as her lead at 3 is so clear"], 0,
        "Was there a reason to choose 3 and not 2 or 4?",
        "Nothing makes 3 better than its neighbours, so a finding that exists only there is likely to be an accident of the rule. Trying "
        "several reasonable rules and keeping what survives is the usual check.",
        topic="building", level=3),
    mcq("In a network, half of all pairs of friends of the same person are friends themselves (clustering over the whole network: 0.5). Your "
        "data contain each friendship only with probability 0.8, independently. About what clustering will you measure over the whole network?",
        ["0.4", "0.5", "0.32", "0.256"], 0,
        "Take a pair of friends that your data do show. What else must be recorded for it to count as linked?",
        "You see a pair of friends only if both friendships are recorded. Of the pairs you see, half are truly linked, and that third "
        "friendship is recorded with chance 0.8: 0.5 x 0.8 = 0.4. Data that miss edges at random make circles look looser than they are.",
        topic="building", level=4),
    mcq("In a survey of 2,000 pupils, each one could name at most 5 friends. An arrow goes from the pupil who answers to each friend named. "
        "Which finding is least likely to be produced by the limit of 5 itself?",
        ["That some pupils are named far more often than others", "That no pupil has more than 5 arrows leaving them",
         "That the average number of friends is just below 5", "That one-sided friendships are very common at school"], 0,
        "At which end of the arrow does the form set a limit?",
        "The form limits what one pupil can write, so out-degree and its average are cut off. It does not limit how often a pupil is named by "
        "others, so large differences there are a real sign. A one-sided arrow may only mean that the other pupil had no place left on the list.",
        topic="building", level=4),
]
