# Communities & Link Prediction: coverage spec

**Ladder:** Specialist Topics › Social Media Analytics   ·   **Prerequisites:** Python basics (sets, dicts, loops), averages and percentages; soc-networks (nodes, links, degree, shortest paths) helps
**Why it matters for AI/ML:** Finding groups in a network and guessing the next link are the two everyday tasks on relationship data: friend suggestions, fraud rings, product recommendation, protein networks. Both are easy to run and easy to fool yourself with. The skill is to know what a score measures, what it cannot see, how to test it fairly, and whom a correct prediction can hurt.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `meaning` | What a community is, and groups that overlap | more links inside than expected; a community is not a clique; counting inside links | links inside and leaving in code; a shared interest is not a community; what one label per person loses | people in several groups through triangles that share two members; grouping links instead of people | the overlap of two groups can be the densest part |
| 2 | `cuts` | Cuts and conductance | counting links that cross; reading a low conductance | volume counts inside links twice; conductance in code | the smaller volume goes below the line; why the smallest cut picks scraps; both sides share one conductance | conductance of two groups put together |
| 3 | `modularity` | Modularity by hand | inside links against expected links; a first value from three numbers | two joined groups by hand and in code; one big group gives 0; values below 0 | small groups in a ring are merged; a good score on a network without groups | the size at which two small groups are merged; the resolution setting and its price |
| 4 | `merging` | Merging groups and removing bridges | what greedy merging starts from and does; finding the bridge | what is cut off when a bridge goes, in code; greedy is not always best | the gain of a merge; why path counts are redone after each removal; growth of the work of bridge removal | a found group that falls apart |
| 5 | `label-prop` | Label propagation | the rule; no number of groups needed | a hand trace with a tie rule; why runs differ | tie rules change the result; updating all at once can swing for ever; one shared label is stable | one label floods the network; combining many runs |
| 6 | `judging` | Judging a grouping | group names do not matter | purity in code and how to cheat it; stability; modularity is not meaning | pairs that belong together; profile data is not the truth; purity of a meaningless grouping | a judge that one method was built to please; groups too faint to find; how much of a score is chance |
| 7 | `bipartite` | Two kinds of nodes and projections | what a bipartite network is; a small projection | links made by one group of n; shared-group counts in code; no triangles; which side to project | what a projection forgets; weighting by group size; expected overlap; memory and the biggest group | communities that the projection itself has made |
| 8 | `link-scores` | Scoring pairs that may link | common neighbours in code; what is predicted | Jaccard of two friend lists; Adamic-Adar favours quiet shared friends | the base of the logarithm; why the log is never 0; one shared friend gives Jaccard 1; new accounts | common neighbours fail on two kinds of nodes; skipping hubs when making candidates |
| 9 | `link-eval` | Testing link prediction honestly | hide, predict, compare; the accuracy of always saying no | how many pairs there are; leaks; splitting by time; a link not seen is not a proven no | random hiding against hiding by time; precision on a balanced test; reading a high AUC with rare positives | too easy negatives; links the old system caused |
| 10 | `suggestions` | Friend suggestions and their harms | a suggestion reveals something, even when it is ignored; what a shared contact gives away | hidden lists and mutual friends; suggestions that stay inside a group | people who never joined; the popular get more; why hiding the reason is not enough; mixing in people from outside | probing with a fresh account; rare harm behind a good average |

## Must-know facts
- A community has more links inside than its members' link counts would lead you to expect. It need not be complete, and a shared profile field does not make one.
- People belong to several groups. A method that gives one label per person must drop all but one.
- Cut = number of links between a set and the rest. Volume = sum of the degrees in the set = 2 x inside links + cut.
- Conductance = cut / the smaller of the two volumes (the set's and the rest's). Lower means better separated.
- The smallest cut alone tends to pick single, weakly attached nodes; dividing by volume corrects that.
- Modularity Q = sum over groups of (inside links / m) - (sum of degrees / 2m)^2, with m the number of links.
- Putting everything in one group gives Q = 0. Q can be negative.
- Joining groups a and b changes Q by L_ab / m - d_a x d_b / (2 m^2). With no link between them it never helps.
- In a large network the expected number of links between two small groups falls below 1, so a single link is enough to merge them: the resolution limit.
- Searching for the best Q finds a clearly positive value even in many random networks, so compare with a rewired network.
- Greedy merging never undoes a merge. Removing bridges needs all shortest paths again after each removal, which is slow.
- Label propagation: each node takes the most common label among its neighbours. Fast, no number of groups needed, but it depends on order and ties.
- Group names carry no meaning: compare which people are together, not label numbers.
- Purity is 1 when everybody is alone. Stability under small changes and comparison with random networks work without known labels.
- Projecting a two-kind network turns a group of n members into n(n - 1)/2 links.
- Common neighbours counts shared friends; Jaccard divides by all different friends of the two; Adamic-Adar sums 1 / log(degree of the shared friend).
- New links are rare. Accuracy is useless, precision depends on the ratio in the test, and features must come only from links known before the cut-off.
- A suggestion can expose a relationship even when it is ignored, and friend-of-friend suggestions add links mostly inside existing groups.

## Common traps (each one must have at least one question)
- "Everybody in a community knows everybody" -> that is a clique.
- Counting inside links once in the volume -> they count at both ends.
- Dividing by the bigger side -> a huge set looks perfect.
- Forgetting the expected part of modularity, or its square.
- Comparing a found Q with 0 instead of with the best Q in a random network.
- Trusting modularity to find small groups in a big network.
- Working out betweenness once and removing links in that order.
- Updating all labels at the same moment -> two-sided parts swing for ever.
- Counting swapped group names as errors.
- Taking departments or schools as the only right answer.
- Treating a projected link as a friendship -> one big group creates thousands.
- Using the network with the hidden links to compute the scores.
- Reporting precision on a half-and-half test set.
- Reading an AUC of 0.99 as a good list when pairs that link are rare.
- "We hide the reason, so nothing leaks."

## Interview angle
- **"What is modularity, and where does it fail?"** The share of links inside groups minus the share expected with the same degrees and random partners. It merges small groups in large networks, and a high value alone proves little because random networks reach one too. Vary the resolution setting, compare with rewired networks, check stability.
- **"How would you find communities in 100 million accounts?"** A method whose work grows with the number of links: label propagation or a greedy modularity method that moves nodes. Drop or down-weight huge groups first, run several times, keep what is stable, then check a sample with people who know the domain.
- **"How do you evaluate link prediction?"** Cut by time. Compute scores from the past only, take candidates as the live system would, and report precision among the top few per person against chance. Do not trust accuracy, and do not carry precision over from a balanced sample.
- **"Common neighbours, Jaccard or Adamic-Adar?"** Counts favour people with many friends; Jaccard corrects for that but overrates tiny lists; Adamic-Adar gives less weight to shared friends who know everybody. Try them on held-out links: the best one depends on the network.
- **"What can go wrong with friend suggestions?"** Revealing patients, sources or a new address; people drawn in through other people's contact lists; circles that close. Exclude sensitive signals before ranking, let people opt out, and track reports and not only the acceptance rate.

## Source material
To be added.
