# Network Measures: coverage spec

**Ladder:** Specialist Topics › Social Media Analytics   ·   **Prerequisites:** Python basics (dicts, sets, loops), averages, the median, fractions
**Why it matters for AI/ML:** Friendships, follows, payments, papers and proteins are all stored as networks. The measures here are the first features an analyst or a graph model is given: who is well connected, who joins two groups, how far a message must travel. Each number is easy to compute and easy to misread, because it depends on a definition and on how the network was built.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `basics` | Nodes, edges, direction and weight | which relation needs a direction; counting nodes and edges; what a weight is | the symmetric matrix of an undirected network; storing an edge both ways; merging repeated contacts into a weight | turning follows into an undirected network; matrix against neighbour lists in memory | what the square of the adjacency matrix counts |
| 2 | `degree` | Degree, average degree and density | degree of a node; in-degree and out-degree; the average degree | the degree distribution; density with both formulas; average in-degree equals average out-degree; people who have no edges | density when a network grows; why the total of degrees is even | comparing density between networks of different size |
| 3 | `paths` | Paths, distance and diameter | fewest steps between two people; people between and steps between; diameter of a line | breadth-first search by hand; distances along arrows; fewest edges against least time | average distance and diameter tell different stories; turning strength into length | unreachable pairs that are silently skipped; what one search says about the diameter |
| 4 | `components` | Components | counting components; same component does not mean directly linked | what a new edge does to the count; strongly connected components; strong implies weak | a counting bug; the most edges a disconnected network can have; finding a strong component by reaching both ways | why one component grows far larger than the others |
| 5 | `clustering` | Clustering coefficient | of a node with three friends; its two extremes | with a larger friend circle; in code; reading it beside the density | average of the nodes against the network-wide ratio; what a friend from outside the circle does to it | when the two network-wide versions disagree; triangles from matrix powers |
| 6 | `closeness` | Degree and closeness centrality | highest degree in a drawing; the sum of distances; the question closeness answers | normalised closeness; degree and closeness together; most friends does not mean closest | unreachable nodes and the harmonic version; which direction to measure along | what a single link to the network does to the sum of distances |
| 7 | `betweenness` | Betweenness and choosing a measure | the person who joins two teams; one friend means no betweenness; the middle of a line | sharing a pair between two equal routes; when degree is the right question | degree and betweenness pick different people; a score from listed routes; normalising by the number of pairs | estimating it on a large network; a high score with an easy detour |
| 8 | `heavy-tails` | Heavy tails, hubs and the friendship paradox | mean and median with one hub; the average is not the middle | the share held by the top account; the friendship paradox on four people | losing random nodes against losing hubs; the average seen from a link; averages that jump from sample to sample; group size as members see it | correcting an average for people who were reached along links |
| 9 | `small-worlds` | Small worlds | the two features together; it is not about few members | how fast circles grow; friends in common slow that growth | what one shortcut does to a ring; why shortcuts leave the clustering high | comparing with a random network; lost chains bias the average length |
| 10 | `building` | Building a network from data | an edge rule with a cut-off; one log, several networks; a higher cut-off | the cut-off changes who leads; the time window; counting weeks and not contacts | one person stored as two nodes; contacts in time order; a finding that hangs on one cut-off | what missing edges do to clustering; a survey that limits the names |

## Must-know facts
- A network (graph) is a set of nodes and a set of edges, each joining two nodes. A directed edge can hold one way only. A weight is a number on an edge; its meaning (strength, cost, distance) must be stated.
- The degree of a node is its number of edges. In a directed network, in-degree counts arrows in and out-degree arrows out.
- In an undirected network the degrees add up to twice the number of edges, so average degree = 2m / n. In a directed network average in-degree = average out-degree = m / n.
- Density = edges present / edges possible: 2m / (n(n - 1)) undirected, m / (n(n - 1)) directed, without self-loops.
- Real social networks are sparse. If people keep about the same number of friends while the network grows, density falls.
- Distance = fewest edges on any path. Diameter = the largest distance between any two nodes. Breadth-first search finds distances when every edge counts the same.
- Two nodes in different components have no path, so no finite distance. An average that skips such pairs can look better when the network breaks.
- A strongly connected component is a largest set of nodes in which each can reach every other along the arrows.
- Clustering of a node = linked pairs of its neighbours / all pairs of its neighbours, k(k - 1) / 2 pairs for k neighbours. With fewer than two neighbours it is undefined, often set to 0.
- Average clustering gives every node the same say. Global clustering (3 x triangles / connected triples) gives hubs a larger say. They can be far apart.
- Degree asks: who has many direct contacts? Closeness: who is few steps from everyone? Betweenness: who lies on the shortest routes of others?
- Closeness = (n - 1) / sum of distances, in a connected network. With unreachable nodes, use the harmonic version or a correction for the share reached.
- Betweenness = the sum over pairs of other nodes of the share of their shortest paths that pass through the node; divide by (n - 1)(n - 2) / 2 to normalise an undirected one.
- Degrees in social networks are often heavy-tailed: most small, a few huge. The mean is pulled up by hubs; the median describes the middle user.
- Friendship paradox: on average, friends have more friends than people do, because a person with k friends is counted k times. It is a statement about averages.
- Small world = high clustering together with short paths. "High" and "short" are judged against a random network with the same nodes and average degree.
- A network is a modelling choice. The edge rule, the cut-off and the time window change every measure.

## Common traps (each one must have at least one question)
- Storing an undirected edge one way only -> some nodes lose friends.
- Taking a large weight for a long distance when it means strength -> shortest paths avoid the closest friends.
- Using the undirected density formula on arrows -> the density comes out twice too high.
- Building the node list from the edge list -> people without edges vanish and the average degree is too high.
- "Lower density, so people have fewer friends" -> multiply by n - 1 first.
- Counting the people on a path and not its edges -> distance is off by one.
- Averaging only the distances that exist -> a broken network looks tighter.
- Same component = friends -> only a path is needed.
- Ignoring direction when asking for strong components.
- Counting linked pairs over all ordered pairs -> clustering comes out at half its value.
- Averaging node clustering and calling it the global value.
- Closeness from reachable nodes only -> a lonely pair gets the best score.
- "Most friends = most central" -> a person with two contacts can have the top betweenness.
- Counting a pair in full for each of its equal routes -> the credit must be shared.
- Reading the mean of a heavy tail as the typical user.
- "Every person has fewer friends than each friend" -> it holds for averages.
- "Small world = few members".
- Keeping two accounts of one person as two nodes -> a bridge disappears.
- Comparing a week's network with a year's.
- Joining contacts that happened in the wrong order.

## Interview angle
- **"Who is the most important person in this network?"** Ask what important means. Many direct contacts: degree. Quick reach to all: closeness. Control of routes between groups: betweenness. Then check that the answer holds for other reasonable edge rules.
- **"Average degree is 40. What does that tell you?"** Little about a typical user when degrees are heavy-tailed. Show the median and the share held by the top 1%, and say whether people without edges are included.
- **"What is a small-world network, and how would you test for one?"** Short paths and high clustering together. Compute both, then compare with random networks of the same size and average degree.
- **"Compute betweenness for a hundred million nodes."** Exact work grows with nodes times edges. Run the shortest-path step from a sample of nodes and scale up, or ask a cheaper question.
- **"How did you get this network?"** Say what a node and an edge are, the cut-off, the window and what the collection missed; show that the main finding survives when these change.

## Source material
To be added.
