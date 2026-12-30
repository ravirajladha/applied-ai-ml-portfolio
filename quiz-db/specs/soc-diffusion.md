# Influence & Information Spread: coverage spec

**Ladder:** Specialist Topics › Social Media Analytics   ·   **Prerequisites:** Python basics (dicts, sets, loops), averages and percentages, the chance of two independent events; soc-networks (nodes and links) helps
**Why it matters for AI/ML:** Recommendation feeds, viral marketing, public-health messages and rumour control all depend on how behaviour moves from person to person. The hard part is not drawing the spread but saying what caused it: friends are alike before they influence each other, buyers would often have bought anyway, and an ordinary A/B test breaks when the two groups talk. The same traps appear in every model trained on behaviour logs.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `cascades` | Cascades and their shape | size and depth of a small cascade; one broadcast against many small steps; equal size does not mean equal shape | depth and people per level in code; breadth by hand; a few huge cascades and a typical size of one | average distance between two members; what is lost when only the original author is recorded | comparing depth fairly between groups of cascades that differ in size |
| 2 | `reproduction` | The reproduction number | growth by hand; what a value below 1 means | adding up a fading cascade; R from viewers and share rate; R from counts per step; the total of a fading cascade | why R falls as people run out; small gains near 1; speed is not R | a cascade with R above 1 can still die early |
| 3 | `thresholds` | Threshold models | how many more friends are needed; why some choices need several friends | a crowd that joins fully or stalls; tracing a small network; one active friend among few or many | tight groups that keep a behaviour out; placing starters together | spread on two rings with different links; the order of joining does not change the end |
| 4 | `independent-cascade` | Independent-cascade models | expected number of friends reached; chance along a chain; one try per link | chance from two active friends; following fixed random draws; difference from a threshold model | two separate routes by hand; expected size over all outcomes | routes that share a link; crediting one friend for what others passed on |
| 5 | `homophily` | Homophily, influence or shared surroundings | telling the three apart; friends alike is not proof of contagion | who was alike before the friendship; what random room-mates rule out | same-type links expected by chance; a gap that vanishes within groups; shuffling the dates and what that test can miss; using a room-mate's past to set shared surroundings aside | what is left after matching, and why to match only on things from before; which direction of a one-way follow tells more |
| 6 | `seeding` | Influencers and choosing whom to seed | different people reached by two accounts; overlap; followers against response | picking for new people each time; naming a friend; cost per new person | greedy picks that miss the best pair; shrinking gains; judging starters by past successes | when shrinking gains fail; noisy simulations |
| 7 | `reach-effect` | Reach against effect | sales that would have happened anyway; what a view count says | extra sales and their real cost; whom a message changes; a discount code against total sales | why the likeliest buyers show little effect; uplift against response in code | comparing viewers with non-viewers; the effect on those who saw it |
| 8 | `echo-chambers` | Echo chambers and how to measure them | share of posts from the other side; which feed is closest to one; friends are not the only source | links inside and across sides; comparing with the surroundings; shown against chosen | an average that hides two extremes; which stage narrows the view most, in points and as a fraction | what retweets of very active users do not show |
| 9 | `network-experiments` | Experiments on networks | why friends in both groups spoil a test; a feature that touches one user only | spillover shrinks the difference; assigning whole groups; mixed friendships; counting assigned units | fewer units and more doubt; intervals that are too narrow; launch effect from groups with different shares treated | a design that measures both effects; people with a treated friend have more friends |
| 10 | `ethics` | The ethics of influence | honest labels for paid posts and gifts; informing without misleading | consent to an experiment; agreeing to terms is not informed consent; a label nobody sees | an average gain that hides harm; targeting people in distress | testing where help already exists; proxies for a banned target |

## Must-know facts
- A cascade is a tree of who passed a post to whom. Size counts people, depth counts steps in the longest chain, breadth counts the people at the widest step.
- A large cascade can be one big broadcast (wide and shallow) or many small steps (narrow and deep). Size alone does not say which.
- Most posts are hardly passed on; a few very large cascades hold much of the total, so the average is far from the typical post.
- R is the average number of new sharers each sharer brings in. Above 1 the steps grow, below 1 they shrink. A fading cascade still adds people: total = starters / (1 - R) when R stays the same.
- R is not a fixed property of a post. It falls as the people within reach have already shared or declined.
- Threshold model: a person acts when enough friends have acted. Independent-cascade model: each new sharer gets one try on each link, with a fixed chance.
- Chance along a chain: multiply. Chance from several separate friends: 1 minus the product of the misses. Routes that share a link are not independent.
- A group with most of its friendships inside keeps a high-threshold behaviour out.
- Friends behave alike for three reasons: they chose each other for being alike (homophily), one affected the other (influence), or the same thing affected both (shared surroundings).
- Correlation between friends does not separate the three. Random assignment does it best; time order, shuffling and matching help but leave doubt.
- Choose seeds for the new people they add, not for their totals. Coverage gains never grow from one pick to the next, so step-by-step picking comes close to the best set; under thresholds it can fail badly.
- Reach is who saw it. Effect is what changed compared with not seeing it. The likeliest buyers often change least.
- A one-sided feed is only surprising compared with what is available around the person. An average can hide two one-sided halves.
- On a network, one person's treatment can change another's outcome. Assigning whole groups keeps most friendships on one side and leaves fewer independent units.
- Paid or gifted posts carry a clear label that people see. Consent means knowing and being free to refuse. A strong response is not proof that a message is good for people.

## Common traps (each one must have at least one question)
- Counting people instead of steps for the depth -> one too many.
- "Same number of shares, same kind of spread" -> shape can differ completely.
- Drawing cascades from data that only names the original author -> every cascade looks one step deep.
- "R below 1 means nobody shares" -> it shares for a while and fades.
- "R above 1 means it must go big" -> many cascades die in the first steps.
- Reading fast growth as a high R -> the steps may only be shorter.
- Adding the chances from two friends -> count the chance that both fail.
- Treating two routes through one person as independent.
- "Friends do the same, so it is contagious" -> likeness and shared surroundings give the same picture.
- Adding up follower counts -> overlapping followers are counted twice.
- Naming influencers from the biggest past successes -> the same kind of people also started many failures.
- Counting every sale after an ad as caused by it -> compare with similar people who did not see it.
- Comparing people who saw a message with those who did not -> the viewers were more active already.
- Calling a feed an echo chamber without a baseline.
- Splitting friends between test and control -> the control group is touched too.
- Treating the members of an assigned group as independent -> intervals that are too narrow.
- "No money changed hands, so no label is needed" -> a gift is a reason to disclose.
- "They accepted the terms" -> that is not informed consent.

## Interview angle
- **"Users whose friends bought the product are four times as likely to buy. Is it viral?"** Not shown. Friends are alike and share surroundings. Compare similar people with and without a buying friend, check the order in time, shuffle the dates, and best of all randomise something, such as who receives an invitation to pass on.
- **"How would you choose 50 people to start a campaign?"** Estimate the people each one adds beyond those already covered, pick step by step, check the spread with simulations, and compare with a cheap rule such as random people or their named friends. Then measure the effect, not the reach.
- **"How do you A/B test a social feature?"** Friends affect each other, so split by groups with few links between them, analyse by group, accept that this needs more groups, and vary the share treated if you want to measure the spillover.
- **"Our campaign reached ten million. Did it work?"** Reach is only a chance to have an effect. Hold back a random group before the launch, compare everyone assigned with everyone held back, and divide the cost by the extra sales.
- **"Where is the line between influence and manipulation?"** True claims, a visible sponsor, a real choice, and no use of people's weak moments. Check who responds, not only how many.

## Source material
To be added.
