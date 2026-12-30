# Web Search & Link Analysis: coverage spec

**Ladder:** Specialisations › Search & Information Retrieval   ·   **Prerequisites:** Python basics (dicts, sets, loops), averages and percentages; ir-indexing (what an index is) helps for the last topic
**Why it matters for AI/ML:** The web is where most training text and most search results come from. Collecting it (crawling, robots rules, removing near-copies), judging it (links, spam) and serving answers from it at scale are the daily work behind search engines, retrieval systems and dataset pipelines. PageRank is also the cleanest first example of a score defined by its own neighbours, an idea that returns in graph learning and recommendation.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `crawling` | Crawling and freshness | the frontier; how long a polite crawl of one host takes; what a stale copy is | visiting order with a frontier and a seen set; when two URLs are the same page; which page to revisit first; asking for a page only if it changed | crawler traps and how to limit them; per-host queues ordered by the next allowed time | why daily visits cannot measure a fast change rate; equal visits against visits in proportion to the change rate |
| 2 | `robots-canonical` | Robots rules and canonical pages | a robots rule asks and does not block; what a canonical link is for | prefix matching of paths; one robots file per host; a disallowed URL can still be listed; the canonical link is a hint | the group for a named crawler replaces the general group; a `noindex` tag that is never read because fetching is disallowed | a canonical link is seen only after a fetch, so it does not prevent requests |
| 3 | `near-dup` | Near-duplicate pages | shingles of a short text; Jaccard similarity of two small sets | Jaccard of two texts by their shingles; why runs of words beat single words; reading similarity from two MinHash signatures | what a MinHash match estimates; SimHash and differing bits; a copy inside a much longer page; similarity is not transitive | bands and rows: fewer false candidates against more missed pairs |
| 4 | `web-graph` | The web as a graph and anchor text | pages as nodes, links as directed edges; counting in-links; which page anchor text describes | in-degree and out-degree in code; a page with no in-links; found by a word that is not on the page | which pages can be reached from a start page; repeated anchor text from one site | skewed in-degree and one very slow worker |
| 5 | `pagerank` | PageRank by hand | a vote weighs more from an important page; sharing rank among out-links; worked out before any query | one round on three pages; the steady state of three pages; one strong in-link against ten weak ones; the two scalings | multiplying on the wrong side of the link matrix; ranks that swing for ever without damping | a stopping rule that is too coarse for low-ranked pages |
| 6 | `damping` | Damping, dead ends and spider traps | the random surfer; what a dead end does; the share every page gets from jumps | rank lost at a dead end; a trap that collects the rank; one damped update by hand | what a lower damping factor changes; deleting dead ends can create new ones | handing back the rank of dead ends; jumps to a trusted set, which lift that set and the pages close behind it; a page that links only to itself |
| 7 | `hits` | Hubs and authorities | a hub points, an authority is pointed at; one page can be both; an authority score by hand | one round of both scores; scores for each query against scores in advance | the two updates as matrix products; which of the two scores an owner can raise alone | the larger, denser community takes over the scores of an ambiguous query |
| 8 | `spam` | Spam and why every signal gets gamed | recognising hidden repeated words and link farms | catching a page that shows crawlers something else; a repetition check; links added by strangers | trust passed on from hand-checked pages; a rewarded measure stops measuring; secrecy is not a defence | why bad links should be ignored rather than punished |
| 9 | `query-intent` | Query intent and query logs | telling an informational query from the others; the same words can mean different things | clicks that gather on one site; a mix of results for an ambiguous query; meaning that depends on place and time | what a quick rewrite shows; why random ids do not make a log anonymous; publishing only what many people asked | how many places to give the less likely meaning |
| 10 | `serving` | Serving search at scale | why caching results works; load left after the cache; waiting for the slowest part | hits and misses on a small log; index tiers and their average cost | slow parts against slow answers; lifetimes of cached results; load when the cache is lost | a partial answer kept in the cache; why the servers behind a cache look slower |

## Must-know facts
- The frontier holds URLs that are known but not yet fetched; a seen set stops the same URL from being queued twice.
- Politeness is per host: a limit on how often one host is contacted, however many machines the crawler has.
- A crawler trap makes endless new URLs. A seen set does not help, because each URL is new; limits per host and on depth do.
- A stored copy is stale when the live page has changed since the fetch, whatever its age.
- Revisit where a visit does the most good: likely to have changed, and important to searchers. A page that changes faster than it can be fetched gains little from more visits. A visit shows only whether a page changed, not how often.
- robots.txt asks crawlers not to fetch. It is not access control, and it does not promise that a URL stays out of the results.
- robots.txt covers one host. Paths match by prefix. A crawler with its own group follows that group and not the general one.
- `noindex` works only if the page can be fetched. A canonical link states a preference, which an engine may overrule, and it is seen only after a fetch.
- Jaccard similarity = shared items / all different items. Shingles are runs of k neighbouring words.
- For one random hash function, the chance that two sets have the same minimum equals their Jaccard similarity; a signature repeats this many times. SimHash gives similar texts fingerprints that differ in few bits.
- The web is a directed graph. Anchor text describes the page the link leads to.
- PageRank: each page shares its rank equally among its out-links. It uses links only, and no query.
- With ranks that sum to 1: PR(p) = (1 - d) / N + d x sum of PR(q) / L(q) over the pages q that link to p, where L(q) is the number of links out of q. In the other scaling the first term is 1 - d and the ranks sum to N (when there are no dead ends).
- A dead end loses rank; a spider trap collects it. Damping frees rank from traps; rank at dead ends must be handed back to all pages.
- HITS: authority = sum of the hub scores that point to the page; hub = sum of the authority scores the page points to; normalise after each round.
- Any signal that brings traffic is attacked. Signals in the owner's own hands (own text, own out-links) are the cheapest to fake.
- Navigational: reach a known site. Informational: learn something. Transactional: do something, such as buy or download.
- Replacing names by ids does not make a query log anonymous.
- When all parts must reply, an answer is as slow as the slowest part. A cache keeps the popular queries away from the index servers, which must still survive its loss.

## Common traps (each one must have at least one question)
- "A seen set protects against traps" -> each trap URL is new.
- Lowercasing a whole URL -> only the host ignores case; paths may differ by case.
- Visiting pages in proportion to how often they change -> visits are wasted on pages that no visit can keep fresh.
- "robots.txt protects private files" -> anyone can still open them, and the file itself is public.
- `Disallow: /cart` -> also covers `/cartoons`.
- Adding the general rules to those of a named group -> only the named group applies.
- Disallowing a page that carries `noindex` -> the tag is never read.
- Using canonical links to save fetches -> the page must be fetched to see the link.
- Dividing shared items by the size of one set, or by the sum of both sizes -> divide by the union.
- Expecting a high Jaccard score for a short text copied into a long page -> the union is large, so the score is low.
- Treating "similar" as transitive -> chains of small changes join pages that differ.
- Counting in-links as PageRank -> the rank of the linking page and its number of out-links matter.
- Taking rank away from a page because it links out -> it shares a vote; it does not pay.
- Forgetting to divide 1 - d by N when ranks sum to 1.
- Multiplying the link matrix on the wrong side.
- "Damping alone repairs dead ends" -> the total still falls below 1 unless their rank is handed back.
- Removing dead ends once -> pages that linked only to them are new dead ends.
- Mixing up hub and authority updates.
- Punishing a site for the links it receives -> rivals can create such links.
- Reading a query only by its words -> place and time are part of the meaning.
- Taking "changed at every visit" for the change rate -> several changes between two visits look like one.
- "User ids removed, so the log is safe" -> the queries themselves identify people.
- Judging a split index by the average part -> the slowest part decides.
- Caching a partial answer -> it is served long after the overload has passed.

## Interview angle
- **"Design a crawler."** A frontier with one queue per host, ordered by importance and by the next time each host may be contacted; robots rules fetched and cached per host; URLs normalised before the seen check; content checked for near-copies; limits per host and on depth against traps; revisits planned by the chance of change and by importance.
- **"How do you find near-duplicates among a billion pages?"** Strip menus, cut the text into shingles, make a MinHash signature or a SimHash fingerprint, group signatures by bands so that only likely pairs are compared, then check those pairs. More rows per band mean fewer false candidates and more misses.
- **"Explain PageRank, and what damping is for."** A random surfer's long-run share of time on each page. Each page shares its rank among its out-links. Damping adds random jumps, so rank is not caught in traps and the result settles to one answer; the rank of dead ends is spread over all pages.
- **"Why is link analysis not enough?"** It says nothing about the query, favours old pages, and links can be made for money. It is one signal among many, with spam checks around it.
- **"Your search answers are slow for a few users. Why?"** Each query goes to many parts and waits for the slowest. Reduce the parts contacted (tiers, caching), set a deadline and accept partial answers, and never cache those partial answers.

## Source material
To be added.
