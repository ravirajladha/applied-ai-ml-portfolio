from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ir-web"

TOPICS = [
    ("crawling", "Crawling and freshness"),
    ("robots-canonical", "Robots rules and canonical pages"),
    ("near-dup", "Near-duplicate pages"),
    ("web-graph", "The web as a graph and anchor text"),
    ("pagerank", "PageRank by hand"),
    ("damping", "Damping, dead ends and spider traps"),
    ("hits", "Hubs and authorities"),
    ("spam", "Spam and why every signal gets gamed"),
    ("query-intent", "Query intent and query logs"),
    ("serving", "Serving search at scale"),
]

LESSONS = {
    "crawling": lesson(
        "Before anything can be searched, a program has to collect it. A crawler starts from a few known pages "
        "and follows links. The hard parts are being a polite guest and deciding what to visit again.",
        ["The frontier is the list of URLs that are known but not yet fetched. A second record of URLs already "
         "seen stops the crawler from queueing the same one twice.",
         "Politeness means leaving a gap between two requests to the same host, so that a small server is not "
         "overloaded. Many hosts can be crawled side by side.",
         "Clean up a URL before comparing it: the host name ignores upper and lower case, and the part after "
         "`#` is not sent to the server. The path can be case-sensitive.",
         "A stored copy is stale once the live page has changed. Revisit first where a change is likely and "
         "where many searchers would notice it.",
         "A crawler trap is a site that produces new URLs without end, such as filters that can be combined for "
         "ever. Limits on depth and on URLs per host contain it."],
        example="""
p1 links to p2 and p3     p2 links to p3 and p4

fetched   new URLs   frontier afterwards
p1        p2, p3     p2, p3
p2        p4         p3, p4      (p3 was seen before)
p3        none       p4
p4        none       empty: the crawl is finished
""",
        lang="text",
        trap="Thinking the seen list stops a trap. It only stops repeats. In a trap every URL is new, so the "
             "crawler needs limits as well."),
    "robots-canonical": lesson(
        "Site owners can leave messages for crawlers. Each message promises less than people think, and mixing "
        "them up is a common cause of pages that vanish from search or will not go away.",
        ["`robots.txt` is a public text file on a host. It asks crawlers not to fetch certain paths. Good "
         "crawlers obey; nothing forces the others to.",
         "It is not access control. Private files need a login, because anyone can still open a disallowed URL.",
         "A rule covers every path that starts with the given text, and the file covers only its own host.",
         "`noindex` is a request inside a page: do not list me. A crawler must fetch the page to read it.",
         "A canonical link says which URL the owner prefers when the same content has several. It is a strong "
         "hint and not an order, and a crawler sees it only after fetching the page."],
        example="""
goal                              tool
keep strangers out of /payroll    login
stop crawlers fetching /search    robots.txt rule
public page, but not in results   noindex, fetching allowed
two URLs, one product page        canonical link
""",
        lang="text",
        trap="Using a robots rule to get a page out of the results. The rule stops the fetch, not the listing: "
             "a URL that other sites link to can still be shown."),
    "near-dup": lesson(
        "The same article often lives at many addresses with a different menu or date. Search results and "
        "training data both suffer from such copies, so we need a number for 'almost the same'.",
        ["A checksum finds only identical files. One changed character gives a different checksum.",
         "A shingle is a run of k neighbouring words. Cutting a page into shingles keeps some word order, which "
         "a bag of single words loses.",
         "Jaccard similarity = items in both sets / different items in either set. It is 1 for equal sets and 0 "
         "for sets with nothing in common.",
         "MinHash replaces a long set of shingles by a short list of numbers. The share of positions where two "
         "lists agree estimates the Jaccard similarity.",
         "SimHash gives each page one bit pattern. Similar pages tend to get patterns that differ in only a few "
         "bits."],
        example="""
a = {"red", "blue", "green"}
b = {"blue", "green", "pink", "grey"}
print(sorted(a & b))                 # ['blue', 'green']
print(len(a & b), len(a | b))        # 2 5
print(len(a & b) / len(a | b))       # 0.4
""",
        trap="Dividing by the two sizes added together. Shared items would be counted twice; the bottom of the "
             "fraction is the union, where each different item counts once."),
    "web-graph": lesson(
        "Text tells you what a page says about itself. Links tell you what other people say about it. To use "
        "them, treat the web as a network of pages.",
        ["In the web graph each page is a node and each link is an arrow from the page that has the link to the "
         "page it opens.",
         "In-links arrive at a page and are made by others. Out-links leave it and are chosen by its owner.",
         "Arrows have a direction: a page that links to you can lead a crawler to you, but your link to it "
         "cannot bring anyone back.",
         "Anchor text is the clickable words of a link. It describes the page at the other end, often in the "
         "words that searchers use.",
         "Many equal links from one site are usually one decision repeated by a template, so they are worth much "
         "less than links from separate sites."],
        example="""
blog  --"best dosa in Mysuru"-->  cafe
guide --"old dosa place"------->  cafe
cafe  --"how to reach us"------>  map

cafe: 2 in-links, 1 out-link, described as a dosa place
""",
        lang="text",
        trap="Reading the arrows backwards. A page with hundreds of out-links has not been recommended by "
             "anyone; only its in-links say that."),
    "pagerank": lesson(
        "PageRank turns the link network into one importance score per page. On three or four pages you can work "
        "it out by hand, and that is the best way to understand it.",
        ["Each page splits its own rank equally among its out-links. A page's new rank is the sum of the shares "
         "it receives.",
         "So a link from a page with a high rank and few out-links is worth more than one from a weak page or "
         "from a page with hundreds of links.",
         "Start with equal ranks and repeat the sharing until the numbers stop changing.",
         "It uses links only. The score is ready before anyone searches and is the same for every query.",
         "Two scalings are in use: ranks that sum to 1, or ranks that sum to the number of pages N. Multiply the "
         "first by N to get the second."],
        example="""
P links to Q and R. Q links to R. R links to P.
points now:   P 12   Q 12   R 12
shares sent:  P -> Q 6, P -> R 6, Q -> R 12, R -> P 12
points next:  P 12   Q 6    R 18
total: 36 before, 36 after
""",
        lang="text",
        trap="Counting in-links and calling it PageRank. One link from a strong page can beat many links from "
             "weak pages that also link to everyone else."),
    "damping": lesson(
        "Simple rank sharing breaks on real links: some pages have no way out and some groups never let go. A "
        "small chance of jumping to a random page repairs most of this.",
        ["Picture a surfer who follows a random link with probability d and otherwise jumps to any page at "
         "random. A usual value for d is 0.85.",
         "With ranks that sum to 1 over N pages: new rank = (1 - d) / N + d x (sum of the shares received).",
         "A dead end is a page with no out-links. Rank that arrives there is not passed on, so the total shrinks "
         "unless it is spread over all pages.",
         "A spider trap is a group of pages with no links leading out of the group. Without jumps it slowly "
         "collects the rank.",
         "Thanks to the jumps every page gets at least (1 - d) / N, even with no in-links."],
        example="""
d, N = 0.9, 5
base = (1 - d) / N           # from random jumps
shares = 0.2 / 1 + 0.2 / 2   # two pages link here
print(round(base, 2))                  # 0.02
print(round(base + d * shares, 2))     # 0.29
""",
        trap="Expecting the damping factor to fix dead ends by itself. The jumps are only the 1 - d part; the "
             "d part of a dead end's rank is still lost unless you hand it back."),
    "hits": lesson(
        "Some pages are useful for what they say, others for where they send you. The HITS algorithm gives each "
        "page a separate score for each of the two jobs.",
        ["An authority is a page that good guides point to. A hub is a page that points to good sources, like a "
         "well-kept reading list.",
         "Authority score = the sum of the hub scores of the pages that link to it. Hub score = the sum of the "
         "authority scores of the pages it links to.",
         "The two rules feed each other, so they are repeated. The scores are scaled down after each round, or "
         "they would grow without end.",
         "Every page gets both scores. They are worked out from different links, so one says little about the other.",
         "Classic HITS works on a small set of pages gathered for one query, so it runs after the query "
         "arrives."],
        example="""
links: list1 -> x, y      list2 -> y
start: every hub score is 1
authority:  x = 1         y = 1 + 1 = 2
hub:        list1 = 1 + 2 = 3     list2 = 2
best authority: y         best hub: list1
""",
        lang="text",
        trap="Swapping the two directions. Authority is earned from links coming in; the hub score comes from "
             "links going out."),
    "spam": lesson(
        "A high place in search is worth money, so some people work on the score instead of the page. Knowing "
        "the usual signs helps you to keep a search engine, or a training set, clean.",
        ["Content spam is written for the ranking and not for readers: words repeated without sense, text hidden "
         "in the background colour, copied pages.",
         "Link spam creates links that nobody meant as a recommendation, such as groups of sites that exist to "
         "link to each other.",
         "Cloaking shows the crawler one page and visitors another, so the stored copy no longer tells you "
         "what people see.",
         "When a measure is rewarded, people raise the measure without raising the quality behind it. This "
         "happens to every signal sooner or later.",
         "Defences work together: many signals, trust that starts from checked pages, and ignoring suspicious "
         "links instead of counting them."],
        example="""
words = "pizza pizza best pizza pizza order".split()
share = words.count("pizza") / len(words)
print(len(words), round(share, 2))     # 6 0.67
print(share > 0.5)                     # True
""",
        trap="Believing that one clever signal ends spam. It works until it matters, then it is copied. Plan to "
             "watch each signal and to change it."),
    "query-intent": lesson(
        "People type two or three words and expect to be understood. Behind the words is a purpose, and the "
        "best result depends on that purpose.",
        ["Navigational: the person wants to reach a site they already have in mind. One result is right.",
         "Informational: the person wants to learn something, and several pages may help.",
         "Transactional: the person wants to do something, such as buy, book or download.",
         "Many queries are ambiguous. If the meaning is unclear, showing results for more than one meaning is "
         "safer than betting on one.",
         "Query logs show what people click and how they rewrite a query. They are also very personal: health, "
         "money and home town are in there, even without a name."],
        example="""
query                     likely intent
passport seva portal      navigational
how do vaccines work      informational
book train to Mysuru      transactional
apple                     ambiguous: fruit or company
""",
        lang="text",
        trap="Assuming a log is safe once user names are replaced by numbers. All queries under one number, read "
             "together, can point to one person."),
    "serving": lesson(
        "A web index is far too big for one machine, and people expect an answer at once. Three ideas do most of "
        "the work: remember, search less, and do not wait for ever.",
        ["A few queries are very common, so keeping their finished results in memory (a cache) saves a lot of "
         "work. Rare queries still go to the index.",
         "Cached results grow old. Each one needs a lifetime: short for news, longer for facts that rarely "
         "change.",
         "Index tiers put the most useful pages in a small first index. The large one is searched only when the "
         "first does not give enough.",
         "Fan-out means sending one query to many parts of the index at once. If all must reply, the slowest one "
         "sets the time.",
         "A deadline limits the wait: answer with the parts that have replied, and accept that a few results may "
         "be missing."],
        example="""
parts_ms = [20, 25, 22, 140]     # one query, four parts
print(max(parts_ms))                    # 140
print(sum(parts_ms) / len(parts_ms))    # 51.75
in_time = [t for t in parts_ms if t <= 60]
print(max(in_time), len(in_time))       # 25 3
""",
        trap="Looking only at the average time of the parts. Users feel the slowest part of each query, and with "
             "many parts there is nearly always a slow one."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ crawling
    mcq("A crawler is a program that downloads pages by following links. It keeps a list called the frontier. What does the frontier hold?",
        ["URLs that are known but have not been fetched yet",
         "URLs that were fetched but have not been indexed yet",
         "URLs that refused the crawler on the last visit",
         "URLs that sit deepest in the folders of a site"], 0,
        "Think of the line between what has been explored and what has not.",
        "Each fetched page adds newly found URLs to the frontier, and the crawler takes its next URL from there. "
        "Fetched pages move on to storage and indexing.",
        diagram="""
 frontier --take one--> fetch --> store the page
    ^                     |
    +---- new links ------+
""",
        analogy="A to-do list of places to visit: each visit tells you about more places.",
        topic="crawling", level=1),
    fill("A polite crawler starts one request every 2 seconds to a certain host. The host has 5,400 pages. Fetching them all once takes ____ hours (a whole number).",
         "3",
         "Find the seconds first; an hour has 3,600 of them.",
         "5,400 x 2 = 10,800 seconds, and 10,800 / 3,600 = 3 hours. More crawler machines would not shorten this: "
         "the gap protects the host, so it applies to the whole crawler.",
         topic="crawling", level=1),
    mcq("A search engine stores a copy of every page it fetches. When is a stored copy called stale?",
        ["When the live page has changed since the copy was made",
         "When more than a month has passed since the copy was made",
         "When no searcher has opened the page since it was copied",
         "When the live page has stayed the same for a long time"], 0,
        "Would an old copy of a page that never changes mislead anyone?",
        "Stale is about a difference, not about age. A ten-year-old copy of a page that never changed is still "
        "fresh, and a copy of a live score can be stale after a minute.",
        analogy="A cached API response: it is wrong when the source changed, not when it reaches a certain age.",
        topic="crawling", level=1),
    out("""links = {"home": ["news", "shop"], "news": ["home", "cricket"],
         "shop": [], "cricket": ["news"]}
frontier, seen, order = ["home"], {"home"}, []
while frontier:
    url = frontier.pop(0)
    order.append(url)
    for u in links[url]:
        if u not in seen:
            seen.add(u)
            frontier.append(u)
print(order)""",
        ["['home', 'news', 'shop', 'cricket']",
         "['home', 'news', 'cricket', 'shop']",
         "['home', 'shop', 'news', 'cricket']",
         "['home', 'news', 'shop', 'home', 'cricket']"], 0,
        "pop(0) takes the URL that has waited longest.",
        "The oldest URL goes first, so both links of `home` are visited before `cricket`, which was found later. "
        "Taking the newest URL would go deep first. `home` is in `seen`, so the link back to it is ignored.",
        diagram="""
 home ---> news ---> cricket
   |
   +-----> shop
 visit order: home, news, shop, cricket
""",
        topic="crawling", level=2),
    out("""from urllib.parse import urlsplit
urls = ["https://Shop.example/a#top",
        "https://shop.example/a",
        "https://shop.example/A"]
keys = set()
for u in urls:
    p = urlsplit(u)
    keys.add((p.netloc.lower(), p.path))
print(len(urls), len(keys))""",
        ["3 2", "3 1", "3 3", "2 2"], 0,
        "Which parts of each URL reach the key, and which of them are lowercased?",
        "The first two URLs give the same key: the host ignores case and the part after `#` is not used. `/a` and "
        "`/A` stay apart, because paths can be case-sensitive. Lowercasing the whole URL would risk skipping a "
        "real page.",
        topic="crawling", level=2),
    out("""pages = {              # (chance it changed, views a day)
    "scores": (0.9, 100),
    "recipe": (0.1, 500),
    "terms": (0.01, 900),
}
gain = {p: chance * views for p, (chance, views) in pages.items()}
print(max(gain, key=gain.get), round(gain["terms"]))""",
        ["scores 9", "terms 9", "recipe 9", "terms 900"], 0,
        "Work out the three products first.",
        "Expected views that a revisit would repair: scores 90, recipe 50, terms 9. The most viewed page comes "
        "last, because it has almost surely not changed. Neither views nor change alone decides the order.",
        question="Only one page can be fetched again now. The code ranks pages by how many views a day would stop seeing an old copy. What does it print?",
        topic="crawling", level=2),
    mcq("A crawler often revisits a 2 MB page that rarely changes. How can it check for a change reliably without downloading the page each time?",
        ["Ask the server to send the page only if it changed since the last fetch",
         "Fetch the first few kilobytes and compare them with the stored copy",
         "Look at the date printed in the stored copy and skip the page if it is old",
         "Compare the URL with the stored URL and skip the page if they are equal"], 0,
        "Who already knows whether the page has changed?",
        "This is a conditional request: the crawler sends the date or the tag of its copy, and a server that "
        "supports it answers 'not modified' without the body. Checking only the start misses changes further "
        "down.",
        analogy="The same mechanism that lets a browser reuse a cached image after a short 'still valid?' check.",
        topic="crawling", level=2),
    mcq("One host's part of the frontier grows by thousands of URLs a day, such as `/calendar?month=2093-04`. Every one of these pages is empty. What is the best general defence?",
        ["Limit URLs and depth per host, and demote patterns that bring nothing new",
         "Record every URL that was fetched, so that no URL is ever fetched twice",
         "Leave longer gaps between requests, so that the host's queue can drain",
         "Follow the newest links first, so that the branch is finished sooner"], 0,
        "Each URL here appears for the first time.",
        "This is a crawler trap: 'next month' always leads to one more new URL. A record of fetched URLs only "
        "stops repeats, longer gaps make the queue grow faster than it empties, and an endless branch cannot be "
        "finished.",
        topic="crawling", level=3),
    out("""import heapq
queues = {"a": ["a1", "a2", "a3"], "b": ["b1"]}
ready = [(0, "a"), (1, "b")]     # (earliest second, host)
delay, log = 5, []
while ready:
    t, host = heapq.heappop(ready)
    log.append((t, queues[host].pop(0)))
    if queues[host]:
        heapq.heappush(ready, (t + delay, host))
print(log)""",
        ["[(0, 'a1'), (1, 'b1'), (5, 'a2'), (10, 'a3')]",
         "[(0, 'a1'), (1, 'b1'), (6, 'a2'), (11, 'a3')]",
         "[(0, 'a1'), (5, 'a2'), (10, 'a3'), (1, 'b1')]",
         "[(0, 'a1'), (1, 'b1'), (2, 'a2'), (3, 'a3')]"], 0,
        "The heap always gives the host that may be contacted soonest.",
        "Host `a` is put back with a time 5 seconds after its own last request: 0, 5, 10. Host `b` fits into the "
        "gap at second 1. One queue per host plus a heap of 'next allowed' times keeps a crawler both polite and "
        "busy.",
        diagram="""
 second  0    1    ...   5    ...   10
 host a  a1              a2         a3
 host b       b1
""",
        topic="crawling", level=3),
    mcq("To plan its revisits, a crawler estimates how often each page changes. It fetched one page once a day for 100 days, and the page was different every time. It notes 'one change a day'. What is the main problem with this estimate?",
        ["It may be far too low, since many changes between two visits look like one",
         "It may be far too high, since one change can be seen again at later visits",
         "It is only uncertain by chance, and 100 more daily visits would settle it",
         "It is right on average, but it says nothing about the size of the changes"], 0,
        "What would the crawler have noted if the page changed every minute?",
        "A visit only tells 'changed' or 'not changed', so daily visits can never report more than one change a "
        "day. A page that changed at random moments, once a day on average, would look unchanged on about 37 of "
        "100 visits. Changed on all 100 hints at a faster page; a short spell of more frequent visits would show it.",
        diagram="""
 visits     |-----------|-----------|
 changes      x x xx x     x
 noted           1           1
""",
        topic="crawling", level=4),
    out("""import math
def fresh(changes, visits):     # share of time a copy is current
    r = changes / visits
    return (1 - math.exp(-r)) / r
# a day: page A changes 9 times, page B once; 10 visits to share
proportional = (fresh(9, 9) + fresh(1, 1)) / 2
equal = (fresh(9, 5) + fresh(1, 5)) / 2
print(round(proportional, 2), equal > proportional)""",
        ["0.63 True", "0.63 False", "0.37 True", "0.37 False"], 0,
        "In the first plan r is 1 for both pages, and exp(-1) is about 0.37. Then ask what page B gains and page A loses.",
        "With r = 1 both pages are current 1 - 0.37 = 0.63 of the time. With equal visits, B (r = 0.2) rises to "
        "about 0.91 and A (r = 1.8) falls only to about 0.46, an average near 0.69. Giving more visits to the "
        "page that changes more is the intuitive plan, and here it loses. In the extreme, a page that changes "
        "every few seconds would swallow nearly all visits and still be out of date.",
        question="Pages change at random moments and visits are evenly spaced. The code compares visits in proportion to the change rate with equal visits. What does it print?",
        topic="crawling", level=4),
    # ------------------------------------------------------------------ robots-canonical
    mcq("A site's robots.txt file contains the line `Disallow: /drafts/` for all crawlers. What does this line do?",
        ["It asks crawlers not to fetch URLs under that path",
         "It makes the server refuse requests under that path",
         "It removes pages under that path from all search results",
         "It hides links to that path from the site's visitors"], 0,
        "It is only a line in a public text file. Who has to act on it?",
        "The file states a wish, and well-behaved crawlers respect it. The server still answers anyone who asks, "
        "and a URL that is already known elsewhere can still be listed.",
        analogy="A 'please do not walk on the grass' sign: polite people obey it, but it is not a fence.",
        topic="robots-canonical", level=1),
    tf("A `Disallow` rule in robots.txt is enough to protect a folder of customer invoices from strangers.", False,
       "Try to imagine opening an invoice URL in an ordinary browser.",
       "robots.txt is not access control. The file is public, so the rule even tells strangers where the folder is. "
       "Private files need a login or another check on the server.",
       topic="robots-canonical", level=1),
    mcq("The same shoe page opens at `/shoe` and at `/shoe?ref=email`. The second one carries a canonical link that names `/shoe`. What is this link for?",
        ["It tells search engines which of the URLs the owner prefers",
         "It sends the visitor's browser on to the other URL at once",
         "It stops crawlers from fetching the URL that carries it",
         "It deletes the URL that carries it from the site's server"], 0,
        "Both URLs keep working for visitors.",
        "The canonical link says 'treat these as one page, and this is its main address', so that links and "
        "clicks can be counted together. Sending browsers elsewhere is the job of a redirect.",
        topic="robots-canonical", level=1),
    out("""from urllib.robotparser import RobotFileParser
rp = RobotFileParser()
rp.parse(["User-agent: *", "Disallow: /cart"])
site = "https://shop.example"
paths = ["/cart", "/cart/pay", "/shoes", "/cartoons"]
print([rp.can_fetch("mybot", site + p) for p in paths])""",
        ["[False, False, True, False]",
         "[False, False, True, True]",
         "[False, True, True, True]",
         "[True, True, False, True]"], 0,
        "The rule is compared with the beginning of each path.",
        "A rule matches every path that starts with its text, so `/cart` also covers `/cartoons`. Writing "
        "`/cart/` would leave the cartoons open, but then `/cart` itself is open too.",
        topic="robots-canonical", level=2),
    mcq("A page is disallowed in robots.txt and the crawler obeys. Even so, the page's URL shows up in search results, without a description. How can that happen?",
        ["Other pages link to it, so the engine knows the URL without fetching the page",
         "Visitors' browsers fetched the page and passed its text on to the engine",
         "The rule has run out, because robots rules must be renewed from time to time",
         "The engine fetched the page anyway and then left out only the description"], 0,
        "Which information about a page can be had without opening it?",
        "The rule covers fetching, not listing. Links from elsewhere reveal the URL and often some words about it. "
        "To keep a page out of the results, let it be fetched and give it a `noindex` tag, or put it behind a "
        "login.",
        topic="robots-canonical", level=2),
    tf("A search engine may pick a different main URL from the one that a page's canonical link names.", True,
       "Is the link an order or a stated preference?",
       "A canonical link is a strong hint. If it contradicts other signs, for example when the named page is "
       "missing or has different content, an engine can overrule it.",
       topic="robots-canonical", level=2),
    fill("A company runs `www.shop.example`, `blog.shop.example` and `help.shop.example`, and wants its own crawl rules to apply on all of them. The number of these hosts that must serve a robots.txt file is ____ (a whole number).",
         "3",
         "Where does a crawler look for the file before it visits the blog?",
         "The rules at one host say nothing about another, subdomains included. The crawler asks each host for its "
         "own `/robots.txt`, so all 3 need one.",
         topic="robots-canonical", level=2),
    out("""from urllib.robotparser import RobotFileParser
rp = RobotFileParser()
rp.parse(["User-agent: *", "Disallow: /a", "",
          "User-agent: newsbot", "Disallow: /b"])
site = "https://daily.example"
print(rp.can_fetch("newsbot", site + "/a"),
      rp.can_fetch("newsbot", site + "/b"),
      rp.can_fetch("otherbot", site + "/b"))""",
        ["True False True", "False False True", "False True False", "True False False"], 0,
        "Does a crawler with a group of its own also read the `*` group?",
        "A crawler uses the group that names it and falls back to `*` only if there is none. So `newsbot` may "
        "fetch `/a`. This surprises owners who add one small rule for a crawler and thereby free it from all the "
        "general rules.",
        diagram="""
 newsbot  --> group "newsbot": Disallow /b
 otherbot --> group "*":       Disallow /a
""",
        analogy="Like overriding a method without calling the parent: the general version no longer runs.",
        topic="robots-canonical", level=3),
    mcq("An old offer page is still in the search results. The owner adds a `noindex` tag to the page and also disallows the page in robots.txt. Months later it is still listed. What should change?",
        ["Allow the fetch again, so that a crawler can read the tag on the page",
         "Disallow the whole site, so that a crawler drops everything it has listed",
         "Add a canonical link to the page, so that the tag is given more weight",
         "Copy the tag into robots.txt, so that a crawler reads both together"], 0,
        "What must a crawler do before it can see a tag?",
        "The two messages work against each other: the robots rule stops the fetch, so the tag is never seen. "
        "Allow fetching until the page is gone from the results. Only then is a robots rule harmless.",
        diagram="""
 disallowed --> no fetch --> noindex never read
 allowed -----> fetch -----> noindex read --> dropped
""",
        topic="robots-canonical", level=3),
    mcq("A shop's filters create 60,000 URLs such as `/shoes?colour=red&size=9`. All carry a correct canonical link to `/shoes`, and search results look fine, yet crawlers still request thousands of these URLs. Why does the link not prevent that?",
        ["A crawler has to fetch a page before it can see that page's canonical link",
         "A canonical link makes a crawler fetch both the page and its target each time",
         "A canonical link takes effect only after the other pages have been deleted",
         "A crawler ignores canonical links when the URL contains a question mark"], 0,
        "At which moment does the crawler learn that the page is a copy?",
        "Canonical links are meant to tidy up the index. An engine may later visit known copies less often, but each "
        "new combination must be fetched at least once. To save requests, stop linking to useless "
        "combinations or disallow the pattern in robots.txt. The price: a disallowed page is no longer read, so "
        "its canonical link cannot help either.",
        topic="robots-canonical", level=4),
    # ------------------------------------------------------------------ near-dup
    mcq("To compare pages, a text is cut into 2-word shingles: every run of two neighbouring words. What are the shingles of `rain stops play today`?",
        ["rain stops, stops play, play today",
         "rain stops, stops play, play today, today",
         "rain play, stops today, rain today",
         "rain stops play, stops play today"], 0,
        "Slide a window that is two words wide, one word at a time.",
        "Neighbouring shingles overlap, so 4 words give 3 shingles of 2 words. Cutting without overlap would make "
        "the result depend on where the cutting starts.",
        diagram="""
 rain  stops  play  today
 [--------]
       [---------]
              [--------]
""",
        topic="near-dup", level=1),
    fill("The Jaccard similarity of two sets is the number of items in both, divided by the number of different items in either. For {a, b, c, d} and {c, d, e, f, g, h} it is ____ percent (a whole number, without the sign).",
         "25",
         "Write out all the different letters once.",
         "In both: c and d, so 2. In either: a, b, c, d, e, f, g, h, so 8. 2 / 8 = 25 percent. Dividing by "
         "4 + 6 = 10 would count c and d twice.",
         diagram="""
 only in one: a b  |  in both: c d  |  only in other: e f g h
""",
         topic="near-dup", level=1),
    out("""def shingles(text, k):
    w = text.split()
    return {tuple(w[i:i + k]) for i in range(len(w) - k + 1)}
a = shingles("fresh mango juice at home", 2)
b = shingles("fresh mango juice at work", 2)
print(len(a & b), len(a | b))""",
        ["3 5", "4 6", "3 8", "4 4"], 0,
        "Each text has 5 words. How many 2-word runs is that, and which one differs?",
        "Each text has 4 shingles and only the last one differs: 3 shared, 5 different ones in all, so the "
        "Jaccard similarity is 0.6. With single words it would be 4 of 6. Longer shingles punish a change harder.",
        topic="near-dup", level=2),
    mcq("Two unrelated news pages score as fairly similar when each is treated as a set of single words. Switching to 4-word shingles fixes it. Why?",
        ["Separately written pages rarely share runs of several words",
         "Separately written pages rarely share any of their common words",
         "Longer shingles make both sets smaller, so all scores drop alike",
         "Longer shingles ignore word order, so only the topic is compared"], 0,
        "Which would you expect to find in two unrelated articles: the word 'today', or the same four words in a row?",
        "Common words turn up everywhere, so single words make most pages look related. A shared run of words is "
        "real evidence of copying. If k is too large, though, a few edited words hide a true copy.",
        topic="near-dup", level=2),
    out("""sig_a = [3, 8, 1, 5, 9, 2, 7, 4]
sig_b = [3, 6, 1, 5, 2, 2, 7, 9]
same = sum(x == y for x, y in zip(sig_a, sig_b))
print(same / len(sig_a))""",
        ["0.625", "0.75", "0.375", "0.5"], 0,
        "Compare position by position. A number that appears elsewhere in the other list does not count.",
        "Positions 0, 2, 3, 5 and 6 agree: 5 of 8 = 0.625. Each position belongs to one hash function, so only "
        "equal positions mean something. The answer is an estimate, and longer signatures make it more accurate.",
        question="These are the MinHash signatures of two pages. The code estimates the pages' similarity. What does it print?",
        analogy="Like two people answering the same 8 survey questions: you compare answer 1 with answer 1.",
        topic="near-dup", level=2),
    mcq("MinHash applies one random hash function to every shingle of a page and keeps only the smallest value. For two pages, the chance that these smallest values are equal is close to which quantity?",
        ["The Jaccard similarity of the two shingle sets",
         "The share of the shorter page found in the longer",
         "One divided by the number of shared shingles",
         "The share of positions at which the texts agree"], 0,
        "Take all different shingles of both pages. Each is equally likely to have the smallest value of all.",
        "The overall smallest value belongs to a random shingle of the union. The two minimums are equal exactly "
        "when that shingle is in both pages: shared / union. That is why a few hundred minimums can stand in for "
        "a set of thousands.",
        topic="near-dup", level=3),
    out("""a = 0b10110010
b = 0b10110110
c = 0b01001101
def differ(x, y):
    return (x ^ y).bit_count()
print(differ(a, b), differ(a, c))""",
        ["1 8", "7 0", "1 4", "2 8"], 0,
        "`^` leaves a 1 wherever the two bits differ.",
        "a and b differ in one bit, a and c in all 8. A SimHash is built so that similar pages tend to get close "
        "bit patterns, unlike an ordinary checksum, where one changed letter scrambles everything.",
        question="These are 8-bit SimHash fingerprints of three pages. What does this print?",
        diagram="""
 a  1 0 1 1 0 0 1 0
 b  1 0 1 1 0 1 1 0
              ^        one bit differs
""",
        topic="near-dup", level=3),
    fill("A news item with 100 different shingles is copied whole into a page that has 1,000 different shingles in total. The Jaccard similarity of the item and the page is ____ percent (a whole number, without the sign).",
         "10",
         "How large is the union when one set lies inside the other?",
         "Shared 100, union 1,000: 10 percent, although the item was copied completely. To catch copied parts, "
         "divide by the smaller set (containment, here 100 percent) or compare section by section.",
         topic="near-dup", level=3),
    out("""def jaccard(x, y):
    return len(x & y) / len(x | y)
v1 = set(range(0, 10))       # shingles of version 1
v2 = set(range(1, 11))       # version 2: one out, one in
v3 = set(range(2, 12))       # version 3: again one out, one in
pairs = [(v1, v2), (v2, v3), (v1, v3)]
print([jaccard(x, y) > 0.75 for x, y in pairs])""",
        ["[True, True, False]", "[True, True, True]", "[True, False, False]", "[False, False, False]"], 0,
        "Neighbouring versions share 9 items. How many do the first and the last share, and out of how many?",
        "Neighbours: 9 / 11 = 0.82. First and last: 8 / 12 = 0.67, below the limit. Being similar is not passed on "
        "along a chain, so 'join everything that is linked by similar pairs' can put quite different pages into "
        "one group.",
        analogy="Each edit to a function is small, yet version 50 may share nothing with version 1.",
        topic="near-dup", level=3),
    mcq("MinHash signatures of 100 values are cut into bands. Two pages are compared in full only if at least one whole band is identical. You change from 20 bands of 5 values to 10 bands of 10 values. What happens?",
        ["Fewer unrelated pairs are compared, but more true near-copies are missed",
         "Fewer true near-copies are missed, but more unrelated pairs are compared",
         "The same pairs are compared, because the signatures still have 100 values",
         "More pairs of both kinds are compared, because each band holds more values"], 0,
        "Is it easier for 5 values in a row to match, or for 10? And how many chances does a pair get?",
        "A longer band is harder to match and there are fewer of them. For a pair with similarity 0.8 the chance "
        "of being compared drops from 1 - (1 - 0.8^5)^20, about 0.9996, to 1 - (1 - 0.8^10)^10, about 0.68. For "
        "unrelated pairs it drops to almost nothing.",
        diagram="""
 chance that a pair is compared
 similarity     20 bands of 5    10 bands of 10
    0.3             0.05             0.0001
    0.8             0.9996           0.68
""",
        topic="near-dup", level=4),
    # ------------------------------------------------------------------ web-graph
    mcq("The web can be drawn as a graph: dots (nodes) joined by arrows (edges). What do the dots and arrows stand for?",
        ["Dots are pages; an arrow goes from the page with the link to the page it opens",
         "Dots are pages; an arrow goes from the page a link opens to the page with it",
         "Dots are links; an arrow goes from each link to the next link on the page",
         "Dots are sites; an arrow goes between any two sites that have similar text"], 0,
        "Which way does a visitor travel when clicking?",
        "The arrow follows the click. The direction matters: you choose whom you link to, but other people choose "
        "whether to link to you.",
        analogy="Following on a social network: you can follow a cricketer without being followed back.",
        topic="web-graph", level=1),
    fill("An in-link of a page is a link that arrives from another page. In this small web, page C has ____ in-links (a whole number).",
         "3",
         "Look at the right-hand side of the arrows only.",
         "C is the target in A -> C, B -> C and D -> C. The link C -> A is an out-link of C.",
         code="""A -> B
A -> C
B -> C
C -> A
D -> C""", lang="text",
         topic="web-graph", level=1),
    mcq("A travel blog has a link whose clickable words are `monsoon trek guide`. These words are the link's anchor text. Which page do they tell a search engine most about?",
        ["The page that the link leads to",
         "The page that contains the link",
         "The home page of the travel blog",
         "Every page that the blog links to"], 0,
        "Why does an author choose exactly these words for a link?",
        "Authors use the clickable words to say what the reader will find after the click. Search engines "
        "therefore store anchor text with the target page, as a short description written by someone else.",
        analogy="A label on a door describes the room behind it, not the corridor.",
        topic="web-graph", level=1),
    out("""from collections import Counter
links = [("a", "c"), ("b", "c"), ("c", "a"), ("d", "c"), ("d", "a")]
out_links = Counter(src for src, dst in links)
in_links = Counter(dst for src, dst in links)
print(in_links["c"], out_links["c"], in_links["d"])""",
        ["3 1 0", "1 3 2", "3 1 2", "4 1 0"], 0,
        "Each pair is (from, to). A Counter gives 0 for a key it has never seen.",
        "c is the target of a, b and d, and links out once, to a. Nobody links to d, although d itself has two "
        "out-links.",
        topic="web-graph", level=2),
    mcq("A new page links out to 40 well-known pages, but no page anywhere links to it. A crawler finds pages only by following links. What happens to the new page?",
        ["It is not found, however many links it has going out",
         "It is found when the crawler visits the 40 linked pages",
         "It is found once its text matches a common search query",
         "It is found last, after all pages with in-links are done"], 0,
        "Put yourself on one of the 40 pages. Is there anything there to click?",
        "Links can be followed only forwards, so the well-known pages give no sign of the new one. This is why "
        "sites also publish a sitemap, a file that lists their URLs.",
        topic="web-graph", level=2),
    tf("A search engine can return a page for a query word that appears nowhere on that page.", True,
       "What else besides its own text can describe a page?",
       "Links to the page may use the word in their anchor text. This helps with pages that hardly describe "
       "themselves, for example a home page made of pictures. It also opens a door to abuse, because strangers "
       "write those words.",
       topic="web-graph", level=2),
    out("""from collections import Counter
anchors = [("blog.example", "cheap flights")] * 3 + [
           ("news.example", "flight deals"),
           ("uni.example", "flight deals")]
raw = Counter(text for site, text in anchors)
per_site = Counter(text for site, text in set(anchors))
print(raw.most_common(1)[0][0], "|", per_site.most_common(1)[0][0])""",
        ["cheap flights | flight deals", "cheap flights | cheap flights",
         "flight deals | flight deals", "flight deals | cheap flights"], 0,
        "What does `set` do to the three equal pairs?",
        "Raw counts give 3 against 2 for 'cheap flights'. With each (site, text) pair counted once it is 1 against "
        "2. A link in a page template is repeated on every page of a site, but it is one person's opinion.",
        question="All these links lead to one page. What does this print?",
        topic="web-graph", level=3),
    out("""links = {"in": ["core1"], "core1": ["core2"],
         "core2": ["core1", "out"], "out": []}
def reach(start):
    seen, todo = {start}, [start]
    while todo:
        for page in links[todo.pop()]:
            if page not in seen:
                seen.add(page)
                todo.append(page)
    return len(seen)
print(reach("in"), reach("core1"), reach("out"))""",
        ["4 3 1", "3 2 0", "4 4 1", "1 3 4"], 0,
        "Follow the links forwards only, and count the start page too.",
        "From `in` everything can be reached; from `core1` everything except `in`; from `out` only itself. So the "
        "start pages decide what a crawler can ever see: pages like `in` are missed unless they are given to it.",
        diagram="""
 in --> core1 <--> core2 --> out
""",
        topic="web-graph", level=3),
    mcq("A job adds up the votes that each page receives. Links are grouped by target page and spread over 200 workers. After a minute 199 workers are done; one runs for an hour. What is the most likely cause?",
        ["A few pages have a huge number of in-links, and that worker got one of them",
         "A few pages have a huge number of out-links, and that worker got one of them",
         "The graph has a cycle, and that worker keeps following it round and round",
         "The links were not sorted, and that worker has to wait for all the others"], 0,
        "What decides how many links end up in the same group?",
        "Most pages have a handful of in-links and a few have many millions. Grouping by target sends all links "
        "of one page to one worker. Adding up partial sums where the links are stored, before sending them, "
        "removes most of the load. Summing does not follow links, so cycles do not matter.",
        topic="web-graph", level=4),
    # ------------------------------------------------------------------ pagerank
    mcq("PageRank gives each page an importance score that is based on links. What is its central idea?",
        ["A link counts for more when it comes from an important page",
         "A link counts for more when its words match the search query",
         "A page counts for more when it links out to important pages",
         "A page counts for more when its visitors stay a long time"], 0,
        "Whose recommendation would you trust more?",
        "The definition feeds on itself: a page is important if important pages link to it. That is why it is "
        "worked out in repeated rounds.",
        analogy="A reference from a respected senior engineer weighs more than ten from strangers.",
        topic="pagerank", level=1),
    fill("In PageRank a page shares its score equally among its out-links. A page with 60 points links to 3 pages. Leaving damping aside, each of the 3 pages receives ____ points from it (a whole number).",
         "20",
         "One score, three equal parts.",
         "60 / 3 = 20. With 30 links each would receive only 2 points: the more a page links out, the less each "
         "single link is worth.",
         topic="pagerank", level=1),
    tf("Plain PageRank has to be worked out again for every search, because it depends on the words of the query.", False,
       "Which information goes into the score: links, words or both?",
       "Plain PageRank uses only the link graph. It is computed ahead of time and each page has one score for all "
       "queries. How well a page matches the words is judged separately, and the two are then combined.",
       topic="pagerank", level=1),
    out("""links = {"A": ["B", "C"], "B": ["C"], "C": ["A"]}
rank = {"A": 30, "B": 30, "C": 30}
new = {"A": 0, "B": 0, "C": 0}
for page, outs in links.items():
    for target in outs:
        new[target] += rank[page] / len(outs)
print(new)""",
        ["{'A': 30.0, 'B': 15.0, 'C': 45.0}",
         "{'A': 30.0, 'B': 30.0, 'C': 60.0}",
         "{'A': 45.0, 'B': 30.0, 'C': 15.0}",
         "{'A': 30.0, 'B': 30.0, 'C': 30.0}"], 0,
        "A has two out-links, so it sends half of its points to each.",
        "A sends 15 to B and 15 to C, B sends 30 to C, C sends 30 to A. The total stays 90. Forgetting to split "
        "A's points would create 30 points from nothing.",
        question="In this round of PageRank without damping, a page's new points are the sum of the equal shares it receives. What does it print?",
        diagram="""
 A --15--> B
 A --15--> C <--30-- B
 C --30--> A
""",
        topic="pagerank", level=2),
    mcq("Ranks sum to 1, there is no damping, and each page's rank is the sum of the equal shares it receives. Which ranks stay the same from round to round for this web?",
        ["A 0.4, B 0.2, C 0.4",
         "A 0.2, B 0.4, C 0.4",
         "A 0.25, B 0.25, C 0.5",
         "A 0.5, B 0.25, C 0.25"], 0,
        "Write one equation per page: B receives half of A, and A receives all of C.",
        "B = A / 2, C = A / 2 + B = A, and A = C. So the ranks are in the ratio 2 : 1 : 2, which is 0.4, 0.2, "
        "0.4. The values 0.25, 0.25, 0.5 only count in-links and ignore how strong each link is.",
        code="""A -> B
A -> C
B -> C
C -> A""", lang="text",
        topic="pagerank", level=2),
    tf("In PageRank, a page that adds an out-link pays for it: the rank it passes on is taken off its own score.", False,
       "A page's score is the sum of what arrives. Do its own out-links appear in that sum?",
       "Out-links divide the vote a page casts; its own score comes from its in-links. A new out-link lowers what "
       "each older target receives, and it can change the page's own score only through links that lead back to "
       "it.",
       analogy="Recommending a restaurant does not make you poorer, but recommending fifty makes each tip count "
               "for less.",
       topic="pagerank", level=2),
    fill("Page P has PageRank 0.002 in a web of 1,000 pages, computed so that all ranks sum to 1. Another program scales the same ranks so that they sum to the number of pages. There, P has rank ____ (a whole number).",
         "2",
         "What is the average rank in each of the two scalings?",
         "Multiply by the number of pages: 0.002 x 1,000 = 2. In both scalings P has twice the average rank "
         "(0.001 in one, 1 in the other). Check the scaling before comparing numbers from two tools.",
         topic="pagerank", level=2),
    mcq("Page X has one in-link, from a page with rank 0.3 and 2 out-links. Page Y has ten in-links, each from a page with rank 0.02 and 4 out-links. Leaving damping aside, which page receives more rank?",
        ["X, with 0.15 against 0.05",
         "X, with 0.30 against 0.20",
         "Y, with 0.20 against 0.15",
         "Y, with 10 links against 1"], 0,
        "Work out what one link carries: rank divided by the number of out-links.",
        "X: 0.3 / 2 = 0.15. Y: 10 x 0.02 / 4 = 0.05. Leaving out the division for Y gives 0.20 and the wrong "
        "winner.",
        diagram="""
 one link to X:   0.3  / 2 = 0.15     x 1  = 0.15
 one link to Y:   0.02 / 4 = 0.005    x 10 = 0.05
""",
        topic="pagerank", level=2),
    out("""import numpy as np
# row i: the shares that page i sends to pages A, B, C
P = np.array([[0, 0.5, 0.5],
              [0, 0,   1.0],
              [1, 0,   0]])
r = np.array([0.4, 0.2, 0.4])
print(np.allclose(r @ P, r), np.allclose(P @ r, r))""",
        ["True False", "False True", "True True", "False False"], 0,
        "To get what page A receives, do you add up a row of P or a column?",
        "What a page receives is in its column, so one round is `r @ P` (or `P.T @ r`): 0.4, 0.2, 0.2 + 0.2 = 0.4, "
        "which is `r` again. `P @ r` gives 0.3, 0.4, 0.4: it averages the ranks of the pages that a page links "
        "to. Both run without an error, so the mistake is easy to miss.",
        question="Without damping, a page's new rank is the sum of the shares it receives. `r` holds the steady ranks of three pages, which sum to 1. What does this print?",
        topic="pagerank", level=3),
    out("""a, b = 1.0, 0.0        # A links only to B, B links only to A
for step in range(5):
    a, b = b, a        # each page passes on its whole rank
print(a, b)""",
        ["0.0 1.0", "1.0 0.0", "0.5 0.5", "0.0 0.0"], 0,
        "Follow the single point of rank for five steps.",
        "The rank jumps to and fro and never settles; after an odd number of rounds it is at B. Repeating the "
        "rounds is not certain to reach the steady state 0.5, 0.5 without damping. With random jumps the swings "
        "shrink every round.",
        question="Two pages link only to each other. The ranks sum to 1, there is no damping, and a page's new rank is what it receives. What does this print?",
        topic="pagerank", level=3),
    mcq("PageRank is computed with ranks that sum to 1 over a billion pages. You stop repeating the rounds once the ranks change by less than 0.001 in total. The order of the top pages is reliable, but that of the low-ranked pages is not. Why?",
        ["Most ranks are near a billionth, far below the change that is still allowed",
         "Low-ranked pages have no in-links, so their ranks are never updated at all",
         "Ranks no longer sum to 1 when a web has more than some millions of pages",
         "Later rounds update only the top pages, so that the others keep old values"], 0,
        "Compare the stopping limit with the average rank of a page.",
        "The average rank is 0.000000001. A remaining change of 0.001 in total could be spread over many of them "
        "and reorder them. If the order far down matters, use a stricter limit, or judge the change of each page "
        "relative to its own rank.",
        topic="pagerank", level=4),
    # ------------------------------------------------------------------ damping
    mcq("PageRank can be pictured as a surfer who moves from page to page for ever. With a damping factor of 0.85, what does the surfer do at each step?",
        ["Follows a link on the page 85% of the time, and otherwise jumps to a random page",
         "Jumps to a random page 85% of the time, and otherwise follows a link on the page",
         "Follows a link on the page 85% of the time, and otherwise stays where it is",
         "Reads the page 85% of the time, and otherwise goes back to the page before"], 0,
        "The rank should mainly reflect links. Which move does that suggest as the usual one?",
        "A page's rank is the share of time the surfer spends on it. The occasional jump (15% here) lets the "
        "surfer leave places that links alone would never lead out of.",
        diagram="""
            85%: one of the page's links
 page ---<
            15%: any page at all
""",
        topic="damping", level=1),
    tf("A page without any out-links is a problem for simple rank sharing, because rank that arrives there is not passed on to any page.", True,
       "The next round is built only from the shares that pages send.",
       "Such a page is a dead end. In every round the rank it holds disappears from the total, and in the end "
       "little may be left for anyone. Files without links and pages not yet crawled are common dead ends.",
       analogy="A leaking pipe: water flows in, but nothing comes back to the system.",
       topic="damping", level=1),
    fill("A small web has 10 pages and 100 points of rank in total. In each round 20% of all points are set aside and shared equally among all the pages, as random jumps. Each page gets ____ points this way (a whole number).",
         "2",
         "First find how many points are set aside.",
         "20% of 100 is 20 points, and 20 / 10 = 2 for each page. Even a page that nobody links to gets this "
         "minimum.",
         topic="damping", level=1),
    out("""links = {"A": ["B", "C"], "B": ["A"], "C": []}
rank = {"A": 40, "B": 40, "C": 20}
new = {"A": 0, "B": 0, "C": 0}
for page, outs in links.items():
    for target in outs:
        new[target] += rank[page] / len(outs)
print(sum(new.values()))""",
        ["80.0", "100.0", "60.0", "40.0"], 0,
        "Which page sends nothing?",
        "A sends 20 + 20 and B sends 40. C has no out-links, so its 20 points are gone: 80 are left. The next "
        "round loses the 20 points that C has now, and so on.",
        question="This is one round of PageRank without damping, starting from 100 points. What does it print?",
        topic="damping", level=2),
    mcq("Pages X and Y link only to each other. All other pages have links that lead to X, directly or through others. PageRank runs without damping. What happens over many rounds?",
        ["X and Y slowly collect all the rank, and the other pages end up with none",
         "X and Y slowly lose all their rank, and the other pages share it equally",
         "The rank of all pages slowly disappears, and the total comes close to zero",
         "The rank of all pages becomes equal, because X and Y pass everything on"], 0,
        "Rank can enter the pair. Can it leave?",
        "This is a spider trap: no link leads out, so what enters stays. The total does not shrink, because X and "
        "Y do pass rank on, but only to each other. Random jumps let part of it escape in every round.",
        diagram="""
 others ---> X <---> Y
             (no way out)
""",
        topic="damping", level=2),
    out("""d, N = 0.8, 4
incoming = [(0.25, 1), (0.25, 2)]   # (rank, its out-links)
shares = sum(rank / outs for rank, outs in incoming)
print(round((1 - d) / N + d * shares, 2))""",
        ["0.35", "0.5", "0.45", "0.3"], 0,
        "Work out the two parts: 0.2 / 4, and 0.8 times the shares.",
        "Shares: 0.25 + 0.125 = 0.375. Rank: 0.05 + 0.8 x 0.375 = 0.35. Forgetting to divide 0.2 by the 4 pages "
        "gives 0.5, forgetting the out-links gives 0.45, and leaving out the jumps gives 0.3.",
        question="Ranks sum to 1 over N pages and PR = (1 - d) / N + d x (sum of the shares received). What does this print?",
        topic="damping", level=2),
    mcq("Ranks sum to 1 over N pages: PR = (1 - d) / N + d x (sum of the shares received), and dead ends share their rank among all pages. You lower d from 0.85 to 0.5. What do you usually expect of the ranks and of the number of rounds until they settle?",
        ["Ranks move closer together, and fewer rounds are needed",
         "Ranks move closer together, and more rounds are needed",
         "Ranks move further apart, and fewer rounds are needed",
         "Ranks move further apart, and more rounds are needed"], 0,
        "Think of the extreme case d = 0, where the surfer only jumps.",
        "At d = 0 all ranks are equal after one round. A smaller d gives less weight to links, and the error left "
        "after a round is at most d times the error before it. A d close to 1 trusts the links most, but it settles "
        "slowly and is easier to distort.",
        topic="damping", level=3),
    tf("Deleting every page that has no out-links, once, always leaves a web graph without dead ends.", False,
       "Look at the page whose only link led to a deleted page.",
       "In A -> B -> C, deleting C turns B into a dead end. The deletion has to be repeated, and a web without "
       "cycles vanishes completely. Handing back the rank of dead ends to all pages avoids this.",
       diagram="""
 A --> B --> C     C is a dead end: delete it
 A --> B           now B is a dead end
""",
       topic="damping", level=3),
    out("""import numpy as np
P = np.array([[0,   1, 0],       # row i: shares sent by page i
              [0.5, 0, 0.5],
              [0,   0, 0]])
r, d = np.array([0.3, 0.3, 0.4]), 0.8
plain = (1 - d) / 3 + d * (r @ P)
fixed = plain + d * r[2] / 3
print(round(plain.sum(), 2), round(fixed.sum(), 2))""",
        ["0.68 1.0", "1.0 1.32", "0.6 1.0", "0.68 0.79"], 0,
        "Adding a number to an array adds it to each of the 3 pages.",
        "The jumps add 0.2 in total and the links pass on 0.8 x 0.6 = 0.48, so the total is 0.68: damping alone "
        "does not repair the dead end. The missing 0.8 x 0.4 = 0.32 is spread over the 3 pages, and the total is "
        "1 again. It is as if a dead end linked to every page.",
        question="Ranks sum to 1 over 3 pages and PR = (1 - d) / 3 + d x (sum of the shares received). Page 2 is a dead end; `fixed` also spreads its share. What does this print?",
        topic="damping", level=4),
    mcq("In a variant of PageRank the random jumps lead only to 200 hand-picked, trusted pages instead of to any page. A surfer at a dead end also jumps there. What is the main effect on the ranks?",
        ["Trusted pages and pages close behind them tend to gain; unreachable pages get zero",
         "Trusted pages and pages that link to them tend to gain; all the others get zero",
         "Trusted pages share all of the rank among themselves; all the others get zero",
         "Trusted pages gain a little; all the others keep their order and their distances"], 0,
        "Follow the surfer after a jump. Where can it be one or two clicks later?",
        "The trusted pages receive all the jumps, and rank flows outwards from them, along the direction of the links, and fades with distance. "
        "Linking to a trusted page gains nothing, since anyone can do that. The same trick with a user's own "
        "pages gives a personalised rank.",
        topic="damping", level=4),
    fill("Take the scaling PR = (1 - d) + d x (sum of the shares received), where the average rank is 1. A page's only in-link and only out-link is a link to itself. With d = 0.85 its rank settles at ____ (a whole number).",
         "1",
         "The page receives its own whole rank as a share. Call the rank x and write the equation.",
         "x = 0.15 + 0.85x, so 0.15x = 0.15 and x = 1. Without the link to itself the page would have only 0.15. "
         "A page that keeps its own rank gains, which is why links from a page to itself are usually dropped "
         "before the computation.",
         topic="damping", level=4),
    # ------------------------------------------------------------------ hits
    mcq("Link analysis can give a page two scores: as an authority (good pages point to it) and as a hub (it points to good pages). A page is a well-chosen list of 50 links to Hindi grammar sites, with hardly any text of its own. Which role fits it best?",
        ["Mostly a hub, because its value is in the pages it points to",
         "Mostly an authority, because it covers a large part of the topic",
         "Both equally, because every page gets the same value for both",
         "Neither, because a page without text of its own has no value"], 0,
        "Would a learner stay on this page or use it to go somewhere else?",
        "The page helps by sending people to good sources. The grammar sites are the authorities, and the more "
        "good lists point to them, the higher their authority scores.",
        analogy="A hub is a friend who knows all the good restaurants; an authority is a good restaurant.",
        topic="hits", level=1),
    tf("One page can have both a high hub score and a high authority score.", True,
       "One score looks at links going out, the other at links coming in.",
       "A respected overview article is cited by many good pages and itself links to the best sources. The two "
       "scores are computed from different links, so neither rules out the other.",
       topic="hits", level=1),
    fill("A page's authority score is the sum of the hub scores of the pages that link to it. Pages with hub scores 3, 1 and 5 link to page P, and P links to a page with hub score 4. Before any rescaling, the authority score of P is ____ (a whole number).",
         "9",
         "Which of these four links arrive at P?",
         "3 + 1 + 5 = 9. The page that P links to does not count here: out-links matter for P's hub score, and "
         "there the authority score of the target would be used.",
         topic="hits", level=1),
    out("""links = {"h1": ["a", "b"], "h2": ["b"], "h3": ["b", "c"]}
auth = {p: sum(p in outs for outs in links.values())
        for p in "abc"}
hub = {h: sum(auth[p] for p in outs)
       for h, outs in links.items()}
print(auth, hub)""",
        ["{'a': 1, 'b': 3, 'c': 1} {'h1': 4, 'h2': 3, 'h3': 4}",
         "{'a': 1, 'b': 3, 'c': 1} {'h1': 2, 'h2': 1, 'h3': 2}",
         "{'a': 2, 'b': 5, 'c': 2} {'h1': 7, 'h2': 5, 'h3': 7}",
         "{'a': 1, 'b': 1, 'c': 1} {'h1': 2, 'h2': 1, 'h3': 2}"], 0,
        "First count the lists that name each page. Then add those counts up for each list.",
        "b is on all three lists, so its authority is 3. h1 points to a and b: 1 + 3 = 4. h2 has a single link, "
        "but to the best page, so its 3 is close behind. Counting out-links alone would give 2, 1, 2.",
        question="All hub scores start at 1, so the first authority score of a page is the number of lists that link to it. What does this print?",
        diagram="""
 h1 --> a, b        a: 1
 h2 --> b           b: 3
 h3 --> b, c        c: 1
""",
        topic="hits", level=2),
    mcq("Classic HITS runs on a small set of pages gathered for one query, while plain PageRank runs once on the whole graph. What is the practical cost of the HITS way?",
        ["The scores have to be worked out while the searcher waits",
         "The scores have to be stored for all pages of the web",
         "The scores cannot take the topic of the query into account",
         "The scores cannot be repeated until they settle down"], 0,
        "At which moment is the set of pages known?",
        "The set depends on the query, so the work starts only when the query arrives. In return the scores fit "
        "the topic. PageRank does the heavy work in advance, but knows nothing about the query.",
        analogy="Computing a report on each request against building it every night.",
        topic="hits", level=2),
    out("""import numpy as np
A = np.array([[0, 1, 1],      # A[i, j] = 1: page i links to j
              [0, 0, 1],
              [0, 0, 0]])
hub = np.ones(3)
auth = A.T @ hub
hub = A @ auth
print(auth, hub)""",
        ["[0. 1. 2.] [3. 2. 0.]",
         "[2. 1. 0.] [0. 2. 3.]",
         "[0. 1. 2.] [2. 1. 0.]",
         "[0. 1. 2.] [0. 2. 3.]"], 0,
        "In-links of page j are in column j of A; out-links of page i are in row i.",
        "`A.T @ hub` adds over the columns: 0, 1, 2 in-links. `A @ auth` then adds the authority of each target: "
        "page 0 gets 1 + 2 = 3, page 1 gets 2, page 2 links nowhere. Exchanging A and A.T swaps the two roles.",
        topic="hits", level=3),
    tf("A page's owner can raise its hub score more easily than its authority score.", True,
       "Which of the two scores depends on links that the owner writes?",
       "The hub score comes from the page's own out-links, so copying a list of famous sites is enough to raise it. "
       "Authority needs links from others. Yet a false hub can then point to the owner's other pages, so both "
       "scores need protection.",
       topic="hits", level=3),
    mcq("For the query `python`, HITS starts from two groups with no link between them: 50 lists that each link to the same 20 programming pages, and 3 lists that each link to the same 4 snake pages. All hub scores start at 1. After many rounds with rescaling, the snake pages score almost zero. Why?",
        ["Scores in the denser group grow faster each round, and rescaling shrinks the rest",
         "Scores in the snake group leak out through dead ends, as they do in PageRank",
         "Scores flow from the snake pages to the programming pages along the links",
         "Scores of pages that match the query less well are reduced in every round"], 0,
        "Work out one round for each group before rescaling: what does a programming page get, and what does a snake page get?",
        "In a full round the authority scores grow 50 x 20 = 1,000 times in the first group and 3 x 4 = 12 times in "
        "the second. After rescaling, the slower group's part goes towards zero. So HITS reports one community and hides the other "
        "meaning. Handling each group separately avoids it.",
        analogy="Two savings accounts with different interest rates: as a share of the total, the slower one "
                "fades away.",
        topic="hits", level=4),
    # ------------------------------------------------------------------ spam
    mcq("While checking crawled pages you find one that repeats `cheap AC repair Pune` 80 times, in white letters on a white background. What is the best description?",
        ["Text meant to influence the ranking, which readers never see",
         "Text meant for blind readers, which screen readers need",
         "Text left over from a design error, which does no harm",
         "Text describing the pictures, which helps image search"], 0,
        "Who sees this text, and who does not?",
        "Hidden text and senseless repetition together are a classic sign of content spam. Text for screen readers "
        "describes what is on the page, once. A crawler can detect the case by comparing text and background "
        "colours.",
        topic="spam", level=1),
    mcq("In a link graph you notice 300 sites on unrelated topics that all link to each other. Hardly any other site links to them. What does this pattern suggest?",
        ["A link farm: the links exist to raise scores, not to recommend",
         "A web ring: the links show that the sites share a readership",
         "A crawler trap: the links make the crawler fetch pages for ever",
         "A strong hub: the links show that the sites are well connected"], 0,
        "Would a cricket site and a tax adviser naturally recommend each other, and 298 more?",
        "Honest links follow topics and are uneven. A dense group with unrelated topics and no support from "
        "outside looks planned. One sign alone is not proof, so systems combine it with others.",
        topic="spam", level=1),
    mcq("Users complain that a result promised a recipe but opens a betting page. The copy your crawler stored really is a recipe. How do you check whether the site shows crawlers something else?",
        ["Fetch it again as an ordinary browser would and compare the two versions",
         "Fetch it again with the same crawler and compare the two dates of change",
         "Read the site's robots.txt and look for a rule that covers this page",
         "Read the page's canonical link and look for the name of another site"], 0,
        "What is different about the two requests that got different answers?",
        "Showing crawlers another page than visitors is called cloaking. The server recognises the crawler, so a "
        "second fetch by the same crawler gets the recipe again. The comparison needs a request that looks like a "
        "visitor's.",
        topic="spam", level=2),
    out("""from collections import Counter
def top_share(text):
    words = text.split()
    return max(Counter(words).values()) / len(words)
print(top_share("loan loan loan apply loan"),
      top_share("compare five home loan offers"))""",
        ["0.8 0.2", "0.5 0.2", "0.8 1.0", "0.2 0.8"], 0,
        "How many times does the most frequent word occur, out of how many words?",
        "The first text has 'loan' 4 times in 5 words, the second repeats nothing: 1 in 5. A very high share is a "
        "cheap warning sign. On real pages, leave out words like 'the' and compare with normal pages of the same "
        "length.",
        topic="spam", level=2),
    mcq("A blog marks all links in its readers' comments as 'not endorsed by this site', and search engines can take this into account. Why is that sensible?",
        ["Strangers can add such links, so they are not the blog's own recommendations",
         "Such links open more slowly, so crawlers should follow them after the others",
         "Such links often lead to old pages, so they should not be fetched any more",
         "Readers seldom click on such links, so they would only take up index space"], 0,
        "Whose vote is a link in a comment?",
        "Link scores assume that the owner of a page chose its links. In open comment fields anyone can place "
        "them, and automated programs do. The mark removes the reward, though real discussion links lose some "
        "value too.",
        topic="spam", level=2),
    out("""links = {"uni": ["lab"], "lab": ["blog"], "blog": [],
         "farm1": ["farm2"], "farm2": ["farm1"]}
trust = {page: 0.0 for page in links}
trust["uni"] = 1.0           # checked by hand
for _ in range(3):
    for page, outs in links.items():
        for t in outs:
            trust[t] = max(trust[t], trust[page] / 2)
print(trust["blog"], trust["farm1"])""",
        ["0.25 0.0", "0.5 0.0", "0.25 0.25", "1.0 0.0"], 0,
        "Trust halves with every link, starting at `uni`. Does a path lead from there to the farm?",
        "The trust of blog is 1.0 halved twice, 0.25. The two farm pages only pass zeros to each other, however often they link. "
        "Starting from checked pages helps because spam pages rarely get links from good ones, while they can "
        "link among themselves at will.",
        diagram="""
 uni --> lab --> blog        farm1 <--> farm2
 1.0     0.5     0.25         0.0        0.0
""",
        topic="spam", level=3),
    mcq("A search team finds that people stay longer on good pages, so it rewards time on page. A year later many sites split articles into slow slide shows, and the signal no longer separates good pages from bad ones. What does this show?",
        ["A measure loses its meaning once people are rewarded for raising it",
         "A measure should be used only if site owners cannot find out about it",
         "A measure based on behaviour is always worse than one based on links",
         "A measure needs a larger weight when it starts to lose its accuracy"], 0,
        "What did long visits stand for before the change, and what after it?",
        "Long visits used to be a result of quality; now they are produced directly. This happens to link counts "
        "and reviews too. Combine signals, compare them with human judgements, and expect to retire some of "
        "them.",
        analogy="Rewarding developers per line of code gets you more lines, not better software.",
        topic="spam", level=3),
    tf("Keeping the ranking formula secret is enough to stop spam, since nobody can then find out what is rewarded.", False,
       "Can someone learn how a machine behaves without seeing inside it?",
       "People change a page, watch its position and learn from many trials. Secrecy slows them down but does not "
       "stop them. Signals that are costly to fake, and regular checks, do more.",
       topic="spam", level=3),
    mcq("Overnight a small honest shop receives 40,000 links from known link farms. One engineer wants to lower the shop's rank as a punishment; another wants to give those links a weight of zero. Why is the second plan safer?",
        ["Anyone can point bad links at a rival, so punishment would become a weapon",
         "Anyone can remove bad links in a day, so punishment would come far too late",
         "Bad links carry no rank in any case, so punishment would change nothing",
         "Bad links always come from the shop's owner, so ignoring them teaches a lesson"], 0,
        "Who controls the links that arrive at a page?",
        "In-links are made by others, so they do not prove what the owner did. Ignoring them takes away the reward "
        "without giving attackers a tool. The price: cheaters lose only the money they spent. So systems add "
        "stronger steps where there is proof of who acted.",
        topic="spam", level=4),
    # ------------------------------------------------------------------ query-intent
    mcq("Search queries are often sorted by purpose: navigational (reach a known site), informational (learn something) and transactional (do something, such as buy or download). Which query is most clearly informational?",
        ["why is the sky red at sunset",
         "state bank net banking login",
         "order a birthday cake online",
         "indian railways official site"], 0,
        "Which person would be happy with a good explanation?",
        "The question about the sky is answered by reading. The bank and railway queries aim at one known site, and "
        "the cake query aims at a purchase.",
        topic="query-intent", level=1),
    tf("Two people who type exactly the same query can want different things.", True,
       "Think of a fruit seller and a phone buyer.",
       "Short queries leave much unsaid. Place, language, the time of year and earlier queries can help to guess, "
       "but some doubt remains.",
       topic="query-intent", level=1),
    out("""clicks = {"sbi netbanking": [94, 3, 3],
          "home loan tips": [30, 25, 20, 15, 10]}
print([q for q, c in clicks.items() if max(c) / sum(c) > 0.8])""",
        ["['sbi netbanking']", "['home loan tips']",
         "['sbi netbanking', 'home loan tips']", "[]"], 0,
        "What share of the clicks goes to the most clicked result of each query?",
        "94% of the first query's clicks go to one site, against 30% for the second. Clicks that gather on one "
        "result are typical of navigational queries, so logs can sort queries without anyone reading them.",
        question="Each list has the clicks per result for one query. What does this print?",
        topic="query-intent", level=2),
    mcq("The query `mercury` may mean a planet, a metal or a singer. The log shows real demand for all three, and nothing is known about the searcher. What should the first page show?",
        ["Results for each of the meanings, with the most common one first",
         "Results for the most common meaning only, so that the page is consistent",
         "Results that mention all three meanings, so that every searcher is served",
         "Results for no meaning yet, but a request to type a longer query"], 0,
        "How many searchers leave with nothing under each plan?",
        "Covering several meanings makes it likely that most people find at least one useful result. Pages that "
        "mention all three are mostly word lists. A request for more words delays everyone.",
        topic="query-intent", level=2),
    tf("For the query `pharmacy open now`, one and the same results page would serve searchers in Mysuru and in Delhi equally well.", False,
       "Picture each searcher setting out for the first result.",
       "The words are the same, but the useful answers depend on the place and the hour. Much of what a query means "
       "is not in its words, so engines also use signals such as a rough location.",
       topic="query-intent", level=2),
    mcq("The log shows many people typing `python`, clicking on nothing, and typing `python snake food` 20 seconds later. What is the most reasonable conclusion about the first results page?",
        ["It missed the meaning these people had in mind",
         "It loaded too slowly for these people to wait",
         "It answered these people without any click",
         "It was shown to people who type by mistake"], 0,
        "What did they add in the second query?",
        "The added words name the meaning that was missing. Such rewrites are useful evidence: they show which "
        "meanings to add to the page. Slow loading would rather lead to the same query again, and a satisfied "
        "person would not search on.",
        topic="query-intent", level=3),
    mcq("Before sharing a query log, a team replaces each user name by a random number and keeps the same number for all queries of one person. Why can people still be identified?",
        ["One person's queries, read together, can reveal a name, a place or an illness",
         "A random number can be turned back into the user name with enough computing",
         "Queries of different people can be mixed up, so that wrong names are revealed",
         "The most common queries are typed by everyone, so they can be traced easily"], 0,
        "What do people type about themselves, their street and their health?",
        "The danger is in the queries, not in the label. People search for their own name, their village and "
        "their symptoms, and the shared number ties these together. Safer: publish only totals, or queries that "
        "many different people made.",
        topic="query-intent", level=3),
    out("""log = [("u1", "rain today"), ("u2", "rain today"),
       ("u3", "rain today")] + [("u4", "asha rao lake road")] * 5
users = {}
for user, query in log:
    users.setdefault(query, set()).add(user)
print([q for q in users if len(users[q]) >= 3])""",
        ["['rain today']", "['asha rao lake road']",
         "['rain today', 'asha rao lake road']", "[]"], 0,
        "Does the code count searches or people?",
        "The second query was made 5 times, but by one person, so it is held back. A limit on the number of "
        "searches would have published it. Counting different people is the point: what only one person asks is "
        "often private.",
        question="A team wants to publish only queries that enough people made. What does this print?",
        topic="query-intent", level=3),
    mcq("For an ambiguous query, 80% of people mean A and 20% mean B. Each page about A satisfies 30% of the people who mean A, independently of the other pages, and the same holds for B. People read all 10 results. Which plan satisfies the most people?",
        ["Give B three places: a tenth page for A adds little, a first page for B adds more",
         "Give B no places: each page for A is four times as likely to be the right one",
         "Give B five places: both meanings have to be treated alike to be fair to everyone",
         "Give B seven places: people who mean A are common and so are easy to satisfy"], 0,
        "Fill the list one page at a time. After how many pages for A does one more help fewer people than a first page for B?",
        "Pages for A add 24%, 16.8%, 11.8%, 8.2% and then 5.8% of all people, because most who mean A are already "
        "served. A first page for B adds 6%, so B enters after four pages for A. From there the two take turns, "
        "which gives 7 and 3. Judging each page alone, by its own chance of being right, misses this.",
        diagram="""
 plan         satisfied in total
 10 A, 0 B    78%
  7 A, 3 B    87%
  5 A, 5 B    83%
  3 A, 7 B    71%
""",
        topic="query-intent", level=4),
    # ------------------------------------------------------------------ serving
    mcq("A search engine keeps the finished results of recent queries in fast memory (a cache). Why does this save so much work?",
        ["A small number of queries is asked again and again by many people",
         "A small number of people asks nearly all the queries of the day",
         "Most queries of a day are new, so their results have to be kept",
         "Most queries of a day are long, so their results take up less room"], 0,
        "When is a stored result useful a second time?",
        "Queries are very uneven: a few are asked constantly, and a great many are asked once. The few common ones "
        "are answered from memory; the rare ones still need the index.",
        analogy="A tea stall keeps chai ready and makes the unusual orders fresh.",
        topic="serving", level=1),
    fill("A search service receives 1,000 queries a second. The results of 40% of them are already in the cache. The index servers have to answer the other ____ queries a second (a whole number).",
         "600",
         "How many queries does the cache take away?",
         "40% of 1,000 is 400, so 600 are left. Each query that the cache answers is one that no index server has "
         "to work on.",
         topic="serving", level=1),
    tf("A search index is split into 50 parts, and the engine waits for all of them. Its answer time is then close to the average time of the parts.", False,
       "When can the engine start to put the final list together?",
       "It must wait for the slowest part, so the maximum counts and not the average. With 50 parts, one of them "
       "is often slower than usual.",
       analogy="A parcel is sent when its last item is packed, not when the average item is.",
       topic="serving", level=1),
    out("""log = ["weather", "news", "weather", "rare 1",
       "weather", "news", "rare 2"]
cache, hits = set(), 0
for query in log:
    hits += query in cache
    cache.add(query)
print(hits, len(log) - hits)""",
        ["3 4", "4 3", "5 2", "2 5"], 0,
        "The first time a query appears, it cannot be in the cache yet.",
        "'weather' is found twice and 'news' once: 3 hits. The 4 different queries each miss once. A larger cache "
        "cannot help with first-time queries, so rare queries limit how much a cache can save.",
        diagram="""
 weather news weather rare1 weather news rare2
 miss    miss  hit     miss   hit    hit   miss
""",
        topic="serving", level=2),
    mcq("An index is divided into two tiers: a small one with the most useful pages and a large one with all the rest. How is this normally used to save work?",
        ["Search the small tier first, and the large one only if more is needed",
         "Search the large tier first, and the small one only if it is too slow",
         "Search both tiers for each query, and show the results of the faster one",
         "Search one tier picked at random, so that both have the same load"], 0,
        "What do most queries need: everything, or a few good pages?",
        "Most queries find enough good pages in the small tier. The risk is a rare page in the large tier that is "
        "never looked at, so the rule for 'not enough' has to be tested with rare queries.",
        diagram="""
 query --> tier 1 (small, best) -- enough? --> answer
                   |
                   no --> tier 2 (large) --> answer
""",
        topic="serving", level=2),
    fill("Searching the small index tier costs 1 unit of work, and searching the large tier costs 10 units more. Every query searches the small tier, and 10% of them go on to the large one. The average cost per query is ____ units (a whole number).",
         "2",
         "Think of 10 queries and add up all their work.",
         "10 queries cost 10 x 1 for the small tier and 1 x 10 for the large one: 20 units, or 2 each. Searching "
         "both tiers every time would cost 11.",
         topic="serving", level=2),
    out("""ms = [[12, 15, 11],      # one row per query,
      [14, 13, 90],      # one column per index part
      [10, 88, 12]]
slow_calls = sum(t > 50 for row in ms for t in row)
slow_queries = sum(max(row) > 50 for row in ms)
print(f"{slow_calls}/9 {slow_queries}/3")""",
        ["2/9 2/3", "2/9 1/3", "3/9 2/3", "2/9 3/3"], 0,
        "A query is slow as soon as one of its three parts is slow.",
        "Only 2 of the 9 calls are slow, but they hit different queries, so 2 of the 3 searchers wait. A slow call "
        "that is rare for one part becomes common for whole queries.",
        topic="serving", level=3),
    mcq("Cached results live for 24 hours. For most queries this is fine, but during an election count people see yesterday's numbers. What is the best change?",
        ["Give each entry a lifetime that fits how fast its results change",
         "Give all entries a lifetime of one minute, so that none can be old",
         "Give the cache more memory, so that newer results also fit into it",
         "Give up the cache, so that every query is answered from the index"], 0,
        "Is every query in the cache equally sensitive to time?",
        "Queries about events need minutes or less; a query like 'boiling point of water' can stay for days. One "
        "short lifetime for all throws away most of the saving, and extra memory does not make old results "
        "newer.",
        topic="serving", level=3),
    fill("A cache answers 80% of all queries, and the index servers answer the remaining 2,000 queries a second. The cache is emptied by a restart. At first the index servers then receive ____ queries a second (a whole number, without a comma).",
         "10000",
         "The 2,000 queries are which share of the total?",
         "2,000 is 20%, so the total is 2,000 / 0.2 = 10,000: five times the usual load, at once. So caches are "
         "restarted in parts, filled with common queries first, or backed by spare capacity.",
         topic="serving", level=3),
    mcq("At peak load some index parts miss the 200 ms deadline, and the engine answers with the results it has. An hour later the load is low, but for one popular query good pages are still missing. The index is complete. What is the likely cause?",
        ["The incomplete answer was put into the cache and is still being served",
         "The slow index parts lost their pages and have to be crawled once more",
         "The deadline is too long, so that the engine waits for the wrong parts",
         "The popular query is sent to fewer parts, because it is asked so often"], 0,
        "Which component remembers what happened an hour ago?",
        "Answering without the slow parts is a sound choice under load, but the answer must be marked as partial. "
        "Then it can be left out of the cache or kept for a few seconds only. Otherwise a short overload stays "
        "visible for the whole lifetime of the entry.",
        analogy="Caching an error page: the fault is over, but visitors keep seeing it.",
        topic="serving", level=4),
    mcq("A team adds a result cache with a 60% hit rate. Users get faster answers, but the average time of a query on the index servers rises, although those servers are less busy than before. Any single query, sent to them directly, takes as long as it always did. What explains the rise?",
        ["The common queries that were quick no longer reach them; the slower rare ones do",
         "The cache copies its entries from them, so each query is now worked on twice",
         "The cache holds the newest pages, so that they must search the older ones",
         "The queries now arrive at a lower rate, so that each one has to wait longer"], 0,
        "An average can move although no single value does. How?",
        "No query became slower, so the mix must have changed: the cache took away mostly quick ones. Rare queries "
        "often have more words, find less in the small tiers and need data that is not in memory. Compare the time users see, or the same kind of query "
        "before and after.",
        topic="serving", level=4),
]
