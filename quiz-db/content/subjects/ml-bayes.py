from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-bayes"

TOPICS = [
    ("prob-rules", "Probability rules and conditional probability"),
    ("bayes-rule", "Bayes' rule and base rates"),
    ("expectation", "Expectation and variance of simple distributions"),
    ("mle", "Likelihood and maximum likelihood"),
    ("map-priors", "MAP estimates and priors as regularisation"),
    ("nb-assumption", "Naive Bayes and its independence assumption"),
    ("nb-variants", "Gaussian, multinomial and Bernoulli Naive Bayes"),
    ("smoothing-logs", "Laplace smoothing and log-probabilities"),
    ("gen-vs-disc", "Generative vs discriminative, with numbers"),
    ("bayesian-uncertainty", "Bayesian thinking about uncertainty"),
]

LESSONS = {
    "prob-rules": lesson(
        "Every model that outputs a probability rests on three small rules. With them you can read a table "
        "of counts and answer 'how likely is A, given that B happened?'.",
        ["A probability is a share between 0 and 1. P(A | B), read 'A given B', is the share of A counted "
         "only among the cases where B happened.",
         "Sum rule: P(A or B) = P(A) + P(B) - P(A and B). The overlap is subtracted so that it is not "
         "counted twice.",
         "Product rule: P(A and B) = P(A) x P(B | A). The second factor is conditional because A may change "
         "the chance of B.",
         "A and B are independent when P(B | A) = P(B): knowing A tells you nothing about B. Only then is "
         "P(A and B) = P(A) x P(B).",
         "'At least one' is easiest through its opposite: 1 - P(none)."],
        example="""
from fractions import Fraction as F
# 200 trains: 50 ran in fog, and 40 of those were late
# of the 150 without fog, 30 were late
p_late = F(40 + 30, 200)
p_late_given_fog = F(40, 50)
print(p_late)                          # 7/20
print(p_late_given_fog)                # 4/5
print(F(50, 200) * p_late_given_fog)   # 1/5  fog and late
""",
        trap="Multiplying P(A) x P(B) without checking independence. Fog and lateness are linked: P(fog and "
             "late) is 1/5, while P(fog) x P(late) = 1/4 x 7/20 = 7/80, less than half of the true value."),
    "bayes-rule": lesson(
        "Bayes' rule turns 'how often does this evidence show up when the thing is true?' into the question "
        "you actually care about: 'how likely is the thing, now that I have seen the evidence?'.",
        ["The prior is how likely the hypothesis was before the evidence, also called the base rate. The "
         "likelihood is how probable the evidence is if the hypothesis is true.",
         "Posterior = prior x likelihood / evidence. The evidence is the total probability of seeing this "
         "result, from true cases and false alarms together.",
         "P(A | B) and P(B | A) are different numbers. Turning one into the other always needs the base rate.",
         "When the condition is rare, false alarms from the huge unaffected group can outnumber the true "
         "cases, so a positive result is weaker than the test's accuracy suggests.",
         "Updating can be repeated: today's posterior is tomorrow's prior, as long as the new evidence is "
         "independent of the old."],
        example="""
2000 emails
  100 phishing  -> the filter flags 80
 1900 genuine   -> the filter flags 95 (5% false alarms)

flagged in total   = 80 + 95 = 175
P(phishing | flag) = 80 / 175 = 0.46

prior 0.05  ->  posterior 0.46 after one flag
""",
        lang="text",
        trap="Reading the hit rate as the answer. 'The filter catches 80% of phishing' does not mean a flagged "
             "email is 80% likely to be phishing. Here it is 46%, because genuine email is 19 times as common."),
    "expectation": lesson(
        "A distribution is usually summarised by two numbers: its mean (where it is centred) and its variance (how "
        "much it spreads). Three small distributions cover most of what machine learning needs.",
        ["The expected value (mean) is the long-run average: each value times its probability, added up. It "
         "need not be a value that can actually occur.",
         "Variance is the average squared distance from the mean. The standard deviation is its square root, "
         "in the data's own units.",
         "Bernoulli(p) is one yes/no trial: mean p, variance p x (1 - p). Binomial(n, p) counts the yeses in "
         "n trials: mean n x p, variance n x p x (1 - p).",
         "A Gaussian (bell curve) is set by a mean and a standard deviation. About 68% of values lie within "
         "1 standard deviation of the mean and about 95% within 2.",
         "The average of n independent values has standard deviation sd / sqrt(n), so four times the data "
         "halves the uncertainty."],
        example="""
values = [0, 50, 200]          # cashback in rupees
probs = [0.7, 0.2, 0.1]
mean = sum(v * p for v, p in zip(values, probs))
var = sum(p * (v - mean) ** 2
          for v, p in zip(values, probs))
print(round(mean, 1))                      # 30.0
print(round(var), round(var ** 0.5, 1))    # 3600 60.0
""",
        trap="Taking the mean for the typical result. The average cashback is Rs 30, yet 70% of customers get "
             "Rs 0 and nobody gets Rs 30. Look at the spread as well as the mean."),
    "mle": lesson(
        "Training a model mostly means: choose the parameters that make the observed data most probable. "
        "That idea is maximum likelihood, and both log loss and squared error come from it.",
        ["The likelihood of a parameter value is the probability of the observed data if that value were "
         "true. The data stays fixed; the parameter is what you vary.",
         "The maximum likelihood estimate (MLE) is the value with the highest likelihood. For a coin it is "
         "the observed fraction of heads; for a Gaussian's mean it is the sample average.",
         "For independent data the likelihood is a product with one factor per data point. Taking the log "
         "turns it into a sum, which is easier to optimise and does not underflow.",
         "log is an increasing function, so the parameter that maximises the log-likelihood also maximises "
         "the likelihood.",
         "MLE trusts the sample completely. On a small sample it can give extreme answers, such as "
         "probability 0 for anything not yet seen."],
        example="""
import math
heads, tails = 6, 2            # 8 tosses of one coin
for p in (0.5, 0.75, 0.9):
    ll = heads * math.log(p) + tails * math.log(1 - p)
    print(p, round(ll, 2))
# 0.5 -5.55
# 0.75 -4.5
# 0.9 -5.24
# highest at 0.75 = 6/8, the observed fraction
""",
        trap="Reading the likelihood as 'the probability that p is 0.75'. It is the probability of the data "
             "given p. A probability for p itself needs a prior, which is the Bayesian step."),
    "map-priors": lesson(
        "With little data the raw fraction can be badly off. A prior adds what you believed beforehand, and "
        "the MAP estimate blends the two. Regularisation is the same idea under another name.",
        ["A prior is a belief about a parameter before seeing the data. MAP (maximum a posteriori) picks the "
         "value that is most probable after prior and data are combined.",
         "For a yes/no rate, a prior can be written as pseudo-counts: imagined successes and failures that "
         "are added to the real counts before taking the fraction.",
         "The prior matters most when data is scarce. As real data grows, the pseudo-counts stay fixed and "
         "their influence fades.",
         "A Gaussian prior centred on zero for a model's weights gives an L2 penalty (ridge, weight decay). "
         "A narrower prior means a stronger penalty.",
         "With a flat prior, MAP and maximum likelihood give the same answer."],
        example="""
ok, orders = 3, 3            # new seller: 3 of 3 on time
print(ok / orders)           # 1.0
# prior: as if 6 on-time and 4 late orders were seen
print(round((ok + 6) / (orders + 10), 3))    # 0.692
ok, orders = 150, 200        # the same seller, months later
print(ok / orders)           # 0.75
print(round((ok + 6) / (orders + 10), 3))    # 0.743
""",
        trap="A strong prior that is wrong. Pseudo-counts worth 1,000 observations overrule 50 real ones, in "
             "the same way that too much regularisation makes a model underfit."),
    "nb-assumption": lesson(
        "Naive Bayes classifies with Bayes' rule plus one bold shortcut: inside a class, every feature is "
        "treated as independent of the others. The shortcut makes it fast and small, and it explains both "
        "what the model is good at and where it fails.",
        ["Score of a class = P(class) x P(feature 1 | class) x P(feature 2 | class) x ... The prediction is "
         "the class with the highest score.",
         "Dividing each score by the total of all the scores turns them into posterior probabilities that "
         "add up to 1.",
         "Independence lets each feature be counted on its own per class, so the model needs few numbers "
         "and little data.",
         "Real features are often related. Related features repeat the same evidence, which pushes the "
         "probabilities towards 0 or 1.",
         "The top class is often still right, so accuracy can be good while the probabilities are "
         "overconfident. A pattern that exists only in a combination of features is invisible to it."],
        example="""
review: "great fun"
            prior   great    fun     score
 positive    0.5  x  0.4  x  0.2  =  0.040
 negative    0.5  x  0.1  x  0.1  =  0.005

 predict: positive
 P(positive | review) = 0.040 / 0.045 = 0.89
""",
        lang="text",
        trap="Trusting its probabilities. A Naive Bayes output of 0.99 often means 'probably', not '99 times "
             "in 100'. Use the ranking, or calibrate the scores on held-out data."),
    "nb-variants": lesson(
        "Naive Bayes needs a formula for P(feature | class), and the right formula depends on the kind of "
        "data. Choosing the variant is choosing that formula.",
        ["Gaussian NB is for continuous numbers. It fits a bell curve (a mean and a variance) to each "
         "feature within each class.",
         "Multinomial NB is for counts, such as how many times each word occurs. P(word | class) is that "
         "word's share of all the words of that class.",
         "Bernoulli NB is for yes/no features, such as whether a word occurs at all. An absent word is "
         "evidence too, through 1 - P(word | class).",
         "Gaussian NB works with densities, the heights of a curve, which can be above 1. Only the "
         "comparison between classes matters.",
         "If a continuous feature is far from bell-shaped within a class, for example with a long tail, "
         "transform it first, for instance with a log."],
        example="""
import numpy as np
from sklearn.naive_bayes import GaussianNB
# daily maximum temperature in two cities
X = np.array([[18.], [20.], [22.], [33.], [35.]])
y = ["Shimla", "Shimla", "Shimla", "Chennai", "Chennai"]
nb = GaussianNB().fit(X, y)
print(nb.classes_.tolist())   # ['Chennai', 'Shimla']
print(nb.theta_.ravel().tolist())     # [34.0, 20.0]
print(nb.predict([[31.]]).tolist())   # ['Chennai']
""",
        trap="Giving a variant the wrong kind of data. Multinomial NB raises an error on standardised "
             "features because they go negative, and Gaussian NB on raw word counts fits a bell curve to a "
             "column that is mostly zeros."),
    "smoothing-logs": lesson(
        "Two practical problems break a Naive Bayes built straight from counts: a word never seen in a "
        "class gets probability 0, and a long product of small numbers underflows. Smoothing fixes the "
        "first and logs fix the second.",
        ["Without smoothing, a count of 0 gives P(word | class) = 0, and one zero factor wipes out the whole "
         "score of that class.",
         "Laplace (add-alpha) smoothing: P(word | class) = (count + alpha) / (total + alpha x vocabulary "
         "size). With alpha = 1 it is called add-one.",
         "Smoothing takes a little probability from the words that were seen and gives it to the unseen "
         "ones. The probabilities still add up to 1.",
         "A product of many probabilities becomes too small for a float and turns into 0.0. Adding "
         "log-probabilities gives the same ranking without that problem.",
         "Log-probabilities are negative or zero. The class with the largest (least negative) total wins."],
        example="""
import math
count, total, vocab = 0, 20, 5   # word never seen in ham
print(count / total)                        # 0.0
print((count + 1) / (total + 1 * vocab))    # 0.04
probs = [0.04, 0.5, 0.2]
logs = sum(math.log(p) for p in probs)
print(round(logs, 2))                       # -5.52
print(round(math.log(0.04 * 0.5 * 0.2), 2)) # -5.52
""",
        trap="Choosing the class whose log score has the biggest size. -12.4 is larger than -15.1, so the "
             "class with -12.4 wins. Compare the numbers with their signs."),
    "gen-vs-disc": lesson(
        "There are two routes to P(class | features). A generative model describes each class and then "
        "applies Bayes' rule; a discriminative model learns the answer directly. The route decides what the "
        "model can and cannot do.",
        ["A generative classifier learns P(class), how common each class is, and P(features | class), what "
         "each class looks like. Naive Bayes is one.",
         "A discriminative classifier learns P(class | features) directly and never describes the features "
         "themselves. Logistic regression is one.",
         "From the generative pieces, Bayes' rule gives P(class | features) = P(class) x P(features | class) "
         "/ P(features).",
         "A generative model can skip a missing feature, adapt to a new class mix by changing only the "
         "prior, and tell when an input looks unlike every class.",
         "A discriminative model makes fewer assumptions, so with plenty of data it is usually the more "
         "accurate classifier."],
        example="""
200 loans           repaid   defaulted
 salaried             120        10
 self-employed         40        30

generative stores:
  P(defaulted) = 40/200 = 0.20
  P(self-employed | defaulted) = 30/40 = 0.75
discriminative aims straight at:
  P(defaulted | self-employed) = 30/70 = 0.43
""",
        lang="text",
        trap="Mixing up the two conditionals. P(self-employed | defaulted) = 0.75 describes defaulters. "
             "P(defaulted | self-employed) = 0.43 is the prediction. Same table, different question."),
    "bayesian-uncertainty": lesson(
        "A Bayesian answer is a distribution over the possible values, not one number: it says what you "
        "believe and how sure you are. That matters most when data is scarce.",
        ["The posterior is a distribution over the unknown quantity. Its centre is the best guess and its "
         "width is the uncertainty that remains.",
         "For a coin the posterior is a Beta(a, b) curve over the values 0 to 1, and it is tracked by "
         "counting: start flat at Beta(1, 1), then add 1 to a per head and 1 to b per tail.",
         "More data makes the posterior narrower. Its width shrinks roughly with the square root of the "
         "amount of data.",
         "A 95% credible interval is a range that holds 95% of the posterior, so it is a direct statement "
         "of belief about the unknown quantity itself.",
         "A 95% confidence interval describes the method instead: if the sampling were repeated many "
         "times, about 95% of the intervals it produces would contain the true value."],
        example="""
def beta_mean(a, b):
    return round(a / (a + b), 3)

a, b = 1, 1                  # flat prior
print(beta_mean(a, b))       # 0.5
a, b = a + 4, b + 0          # 4 heads, no tails
print(beta_mean(a, b))       # 0.833
a, b = a + 26, b + 10        # 26 more heads, 10 tails
print(beta_mean(a, b))       # 0.738
""",
        trap="Saying 'there is a 95% chance that the true value is in this confidence interval'. That sentence "
             "describes a Bayesian credible interval. A confidence interval's 95% belongs to the procedure, "
             "not to one interval."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ prob-rules
    mcq("A weather log of 100 June days in Mumbai is shown below. A conditional probability P(rain | cloudy) "
        "means: looking ONLY at the cloudy mornings, what share had rain? What is it here?",
        ["30 / 50 = 0.60", "30 / 100 = 0.30", "30 / 35 = 0.86", "35 / 100 = 0.35"], 0,
        "\"Given cloudy\" tells you which row to stay inside.",
        "Stay in the cloudy row: 30 rainy days out of 50 cloudy ones = 0.60. 30/100 is P(rain AND cloudy), "
        "30/35 is P(cloudy | rain), and 35/100 is plain P(rain).",
        analogy="Conditioning is a filter: like WHERE morning = 'cloudy' in SQL, and then counting the rainy "
                "rows among those that are left.",
        lang="text", code="""
                 rain   no rain   total
 cloudy morning   30       20       50
 clear morning     5       45       50
 total            35       65      100
""",
        topic="prob-rules", level=1),
    out("from fractions import Fraction\n"
        "die = [1, 2, 3, 4, 5, 6]\n"
        "even = {d for d in die if d % 2 == 0}\n"
        "big = {d for d in die if d > 4}\n"
        "print(Fraction(len(even | big), len(die)))",
        ["2/3", "5/6", "1/6", "1/2"], 0,
        "One face is both even and bigger than 4. Count it once.",
        "Even or bigger than 4 covers the faces 2, 4, 5, 6: four of six = 2/3. Adding 3/6 + 2/6 = 5/6 counts "
        "the face 6 twice. The sum rule is P(A or B) = P(A) + P(B) - P(A and B).",
        question="One roll of a fair die: the chance of 'even OR bigger than 4'. What does this print?",
        topic="prob-rules", level=1),
    fill("Two tosses of a fair coin are independent: the first result tells you nothing about the second. "
         "So P(heads, then heads) = 1/2 x 1/2 = ____ (write a fraction).", "1/4",
         "For independent events, 'and' means multiply.",
         "Independent events multiply: 1/2 x 1/2 = 1/4. You can check by listing the four equally likely "
         "results HH, HT, TH, TT: one of the four is HH.",
         topic="prob-rules", level=1),
    tf("30% of the SMS on a phone are spam. Whatever the messages say, the share of SMS that are spam AND "
       "contain the word 'prize' cannot be more than 30%.", True,
       "Every SMS that is spam and has 'prize' is also, first of all, spam.",
       "P(A and B) can be at most P(A): the messages that satisfy both conditions are a part of the spam "
       "messages, so their share is at most 30%. Adding a condition can only keep or shrink a group.",
       topic="prob-rules", level=1),
    out("from fractions import Fraction\n"
        "ripe, total = 3, 5            # a box of 5 mangoes, 3 are ripe\n"
        "first = Fraction(ripe, total)\n"
        "second = Fraction(ripe - 1, total - 1)   # one ripe mango is gone\n"
        "print(first * second)",
        ["3/10", "9/25", "3/5", "1/2"], 0,
        "After the first ripe mango is taken out, the box has changed.",
        "Product rule: P(A and B) = P(A) x P(B | A) = 3/5 x 2/4 = 3/10. 9/25 treats the two picks as "
        "independent (3/5 x 3/5), which is only right if the first mango is put back.",
        question="You take two mangoes without putting any back. The chance both are ripe: what does this print?",
        topic="prob-rules", level=2),
    mcq("100 UPI payments are split by time of day and by whether the bank flagged them. Are 'night' and "
        "'flagged' independent in this table?",
        ["Yes: P(flagged | night) = 0.30 = P(flagged)",
         "No: day has more flagged payments, 18 vs 12",
         "No: P(night and flagged) = 0.12, not 0.30",
         "Yes: the rows and the columns both total 100"], 0,
        "Compare the flag rate inside the night row with the flag rate overall.",
        "Independent means conditioning changes nothing: 12/40 = 0.30 at night, 18/60 = 0.30 by day, 30/100 "
        "= 0.30 overall. Raw counts differ only because there are more day payments. Equivalent check: "
        "P(night and flagged) = 0.12 = 0.40 x 0.30.",
        lang="text", code="""
          flagged   not flagged   total
 night       12          28         40
 day         18          42         60
 total       30          70        100
""",
        topic="prob-rules", level=2),
    fill("Two fair dice are rolled. Each die misses a six with probability 5/6. Going through the "
         "opposite event, 'no six at all', P(at least one six) = ____ (write a fraction).", "11/36",
         "Work out the chance of no six on either die first.",
         "P(no six) = 5/6 x 5/6 = 25/36, so P(at least one six) = 1 - 25/36 = 11/36. Adding 1/6 + 1/6 = 12/36 is "
         "slightly too big because it counts the double six twice.",
         topic="prob-rules", level=2),
    mcq("Events A and B each have probability 0.3 and can never happen together (they are mutually "
        "exclusive). Are A and B independent?",
        ["No: once A happens, P(B) drops from 0.3 to 0",
         "Yes: events that never overlap cannot affect each other",
         "Yes: P(A and B) = 0.3 x 0.3 = 0.09 as required",
         "It depends on how many trials have been observed"], 0,
        "Ask what learning 'A happened' does to your belief about B.",
        "Independence needs P(B | A) = P(B). Here P(B | A) = 0, not 0.3, so knowing A tells you a lot about B. "
        "Mutually exclusive events (with non-zero probability) are as dependent as events can be: "
        "P(A and B) is 0, not 0.09.",
        analogy="A coin cannot land heads and tails on one toss. Hearing 'it was heads' tells you everything "
                "about tails.",
        topic="prob-rules", level=3),
    out("from fractions import Fraction as F\n"
        "p_class = {'spam': F(1, 2), 'ham': F(1, 2)}\n"
        "p_free = {'spam': F(4, 5), 'ham': F(1, 5)}   # P('free' | class)\n"
        "p_win = {'spam': F(4, 5), 'ham': F(1, 5)}    # P('win' | class)\n"
        "free = sum(p_class[c] * p_free[c] for c in p_class)\n"
        "win = sum(p_class[c] * p_win[c] for c in p_class)\n"
        "both = sum(p_class[c] * p_free[c] * p_win[c] for c in p_class)\n"
        "print(free * win, both)",
        ["1/4 17/50", "1/4 1/4", "17/50 17/50", "1/4 16/25"], 0,
        "If the two words were independent overall, the two printed numbers would be equal.",
        "Inside each class the words are independent (the code multiplies them). Overall, P(free) x P(win) = "
        "1/4 but P(free and win) = 1/2 x 16/25 + 1/2 x 1/25 = 17/50. Seeing 'free' hints at spam, which makes "
        "'win' more likely: independent given the class is not the same as independent.",
        question="Two words are independent GIVEN the class. Are they independent overall? What does this print?",
        topic="prob-rules", level=3),
    mcq("Across all payments, 'high amount' and 'new device' are independent. A fraud team studies only the "
        "payments its rule flagged, and the rule flags a payment when either is true. Inside that flagged set "
        "the two features are clearly negatively related. Why?",
        ["Selecting on a result of both features links them",
         "The features were never independent in the first place",
         "A flagged set is too small to measure any relation",
         "Independence only holds for mutually exclusive events"], 0,
        "Inside the flagged set, if a payment is NOT high amount, what must be true of its device?",
        "Among flagged payments, a low amount means the device must be new, or it would not have been flagged. "
        "Conditioning on a common effect (here, the flag) creates a dependence that does not exist in the full "
        "data. Studying only filtered rows is how many false 'findings' are made.",
        diagram="""
 high amount ----\\
                  >--> flagged   (you only look here)
 new device  ----/
 inside 'flagged': not high amount  =>  must be new device
""",
        topic="prob-rules", level=4),
    # ------------------------------------------------------------------ bayes-rule
    mcq("1,000 people take a screening test. 10 of them have the disease, and the test is positive for 9 of "
        "those 10. Of the 990 healthy people, 99 also test positive by mistake. Someone tests positive. How "
        "likely is it that they have the disease?",
        ["9 out of 108, or about 8%", "9 out of 10, which is 90%", "99 out of 108, about 92%",
         "10 out of 1,000, which is 1%"], 0,
        "Count everyone who tested positive, sick or not. That is the group this person belongs to.",
        "108 people test positive (9 sick + 99 healthy) and only 9 of them are sick: about 8%. The 90% is "
        "P(positive | sick), a different question. The healthy group is so large that even a small error rate "
        "produces more false alarms than there are sick people.",
        analogy="A smoke alarm that almost never misses a fire still rings mostly for burnt toast, because "
                "burnt toast is far more common than fires.",
        diagram="""
 1000 people
   |-- 10 sick ------ 9 test positive
   |-- 990 healthy -- 99 test positive
 positive in total: 9 + 99 = 108
""",
        topic="bayes-rule", level=1),
    fill("Out of 100 SMS, 20 are spam. The word 'lottery' appears in 8 of the spam SMS and in 2 of the other "
         "80. Among SMS that contain 'lottery', the share that is spam is 8 / ____.", "10",
         "How many SMS contain the word at all?",
         "'lottery' appears in 8 + 2 = 10 messages and 8 of them are spam, so P(spam | 'lottery') = 8/10. "
         "Bayes' rule is this same counting: the group you divide by is everyone who shows the evidence.",
         topic="bayes-rule", level=1),
    tf("If 90% of fraudulent UPI payments happen at night, then 90% of night payments are fraudulent.", False,
       "The two sentences divide by different groups.",
       "P(night | fraud) = 0.9 says nothing on its own about P(fraud | night). Fraud is rare, so the night "
       "payments are still almost all genuine. To turn one into the other you need the base rate of fraud.",
       analogy="Almost every player in the Indian cricket team is an Indian citizen. Almost no Indian citizen "
               "is in the team.",
       topic="bayes-rule", level=1),
    out("prior = 0.02             # 2% of payments are fraud\n"
        "p_flag_fraud = 0.9       # the rule flags 90% of frauds\n"
        "p_flag_ok = 0.05         # ...and 5% of genuine payments\n"
        "evidence = prior * p_flag_fraud + (1 - prior) * p_flag_ok\n"
        "print(round(prior * p_flag_fraud / evidence, 3))",
        ["0.269", "0.9", "0.018", "0.947"], 0,
        "The bottom line adds two kinds of flagged payment: real frauds and false alarms.",
        "Posterior = prior x likelihood / evidence = 0.018 / (0.018 + 0.049) = 0.269. 0.9 is the likelihood "
        "P(flag | fraud); 0.018 forgets to divide by the evidence; 0.947 = 0.9 / (0.9 + 0.05) ignores that "
        "fraud is only 2% of payments.",
        question="A flagged payment: how likely is it to be fraud? What does this print?",
        diagram="""
 per 1000 payments
   |-- 20 fraud ------ 18 flagged
   |-- 980 genuine --- 49 flagged
 a flagged payment is one of 18 + 49
""",
        topic="bayes-rule", level=2),
    mcq("In P(spam | word) = P(word | spam) x P(spam) / P(word), what job does the bottom term P(word), "
        "the evidence, do?",
        ["It rescales the scores so the posteriors add up to 1",
         "It says how common spam was before anyone read the SMS",
         "It says how often this word turns up in spam SMS",
         "It gives rare words more say than common words"], 0,
        "The same bottom term appears in P(ham | word) too.",
        "The numerators for spam and for ham are 'prior x likelihood' and do not add up to 1. Dividing both by "
        "their total, P(word), turns them into probabilities. Because it is the same for every class, it never "
        "changes which class wins.",
        topic="bayes-rule", level=2),
    out("def posterior(prior, hit=0.9, false_alarm=0.1):\n"
        "    top = prior * hit\n"
        "    return top / (top + (1 - prior) * false_alarm)\n"
        "\n"
        "print([round(posterior(p), 3) for p in (0.01, 0.1, 0.5)])",
        ["[0.083, 0.5, 0.9]", "[0.9, 0.9, 0.9]", "[0.009, 0.09, 0.45]", "[0.01, 0.1, 0.5]"], 0,
        "Only the base rate changes between the three calls.",
        "The same test (90% hit rate, 10% false alarms) means very different things: 8% when the condition "
        "is rare (1 in 100), 50% at 1 in 10, 90% at 1 in 2. A positive result is only as convincing as the "
        "base rate allows.",
        question="One test, used on three groups with different base rates. What does this print?",
        topic="bayes-rule", level=2),
    out("def update(prior, hit=0.9, false_alarm=0.1):\n"
        "    top = prior * hit\n"
        "    return top / (top + (1 - prior) * false_alarm)\n"
        "\n"
        "first = update(0.01)        # one positive test\n"
        "second = update(first)      # a second, independent positive test\n"
        "print(round(first, 3), round(second, 3))",
        ["0.083 0.45", "0.083 0.083", "0.083 0.167", "0.9 0.99"], 0,
        "After the first test, the patient is no longer a '1 in 100' case.",
        "Yesterday's posterior is today's prior. One positive lifts 1% to 8.3%; a second positive starts from "
        "8.3% and reaches 45%. This is why a positive screening result is followed by a second test, and it "
        "only works if the two tests make their mistakes independently.",
        question="Two positive tests in a row. What does this print?",
        diagram="""
 prior
   |  test 1 positive
 posterior  = the prior for test 2
   |  test 2 positive
 posterior
""",
        analogy="Like a cricket review: the third umpire starts from the on-field call and moves away from "
                "it only as far as the replay justifies.",
        topic="bayes-rule", level=3),
    tf("A blood sample tests positive. The lab runs the SAME test again on the SAME sample and it is "
       "positive again. This is as strong as two positives from two independent tests.", False,
       "If the first positive was a false alarm, what probably caused it?",
       "Multiplying in a second likelihood is only right if the two results are independent given the "
       "patient's true state. A false alarm caused by something in that sample (a cross-reacting substance, "
       "say) will usually repeat, so the second result adds little. Treating repeated evidence as fresh "
       "evidence is the mistake that makes Naive Bayes overconfident.",
       topic="bayes-rule", level=3),
    mcq("Bayes' rule in odds form: posterior odds = prior odds x likelihood ratio. Fraud has prior odds of "
        "1 to 99. A flag is 18 times as likely on a fraud as on a genuine payment. What are the odds of "
        "fraud after a flag?",
        ["18 to 99, about 15%", "18 to 1, about 95%", "1 to 99, about 1%", "19 to 99, about 16%"], 0,
        "The formula in the question says how the prior odds and the ratio combine.",
        "1:99 times 18 gives 18:99, a probability of 18/117 = 15%. 18 to 1 uses the evidence and forgets the "
        "prior; 1 to 99 uses the prior and forgets the evidence; 19 to 99 adds where it should multiply.",
        topic="bayes-rule", level=3),
    out("p_model = 0.8                       # score from a model trained on 50% fraud\n"
        "train_prior, real_prior = 0.5, 0.01\n"
        "odds = p_model / (1 - p_model)\n"
        "odds *= (real_prior / (1 - real_prior)) / (train_prior / (1 - train_prior))\n"
        "print(round(odds / (1 + odds), 3))",
        ["0.039", "0.8", "0.008", "0.016"], 0,
        "The model's 4-to-1 odds were learned in a world where fraud and genuine were equally common.",
        "The training set was rebalanced to 50% fraud, so the model's prior odds are 1:1 while the real ones "
        "are 1:99. Swap the prior: 4 x (1/99) = 4:99, a probability of 4/103 = 0.039. Multiplying the "
        "probability by 0.01 (0.008) or by 0.01/0.5 (0.016) corrects probabilities instead of odds and is wrong. "
        "The correction assumes fraud itself looks the same in both settings; only its share differs.",
        question="A fraud model was trained on a 50/50 rebalanced sample but real fraud is 1%. "
                 "What does this print?",
        topic="bayes-rule", level=4),
    # ------------------------------------------------------------------ expectation
    mcq("A scratch card pays Rs 100 with probability 0.1 and Rs 0 otherwise. The expected value is the "
        "average payout per card if you bought a very large number of cards. What is it?",
        ["Rs 10", "Rs 100", "Rs 50", "Rs 0"], 0,
        "Weight each payout by how often it happens, then add.",
        "Expected value = sum of (value x probability) = 100 x 0.1 + 0 x 0.9 = Rs 10. Rs 50 averages the two "
        "payouts as if they were equally likely; Rs 0 is the most likely single result, which is a different "
        "thing from the average.",
        topic="expectation", level=1),
    out("clicks = [1, 0, 0, 1, 0, 0, 0, 1, 0, 0]   # 1 = the user clicked\n"
        "print(sum(clicks) / len(clicks))",
        ["0.3", "3", "0.7", "0.5"], 0,
        "The mean of a column of 0s and 1s has a simple meaning.",
        "Three 1s in ten values: the mean is 0.3. For a yes/no (Bernoulli) variable the mean is the share of "
        "1s, which is also the natural estimate of the probability p of a 1.",
        topic="expectation", level=1),
    fill("A coin lands heads with probability p = 0.5. In n = 20 tosses, the expected number of heads is "
         "n x p = ____.", "10",
         "On average, what share of the tosses lands heads?",
         "The number of successes in n independent yes/no trials follows a binomial distribution, and its "
         "mean is n x p = 20 x 0.5 = 10. Any single run of 20 tosses can of course give 8 or 13.",
         topic="expectation", level=1),
    out("for p in (0.1, 0.5, 0.9):\n"
        "    print(p, round(p * (1 - p), 2))",
        ["0.1 0.09\n0.5 0.25\n0.9 0.09", "0.1 0.1\n0.5 0.5\n0.9 0.9", "0.1 0.01\n0.5 0.25\n0.9 0.81",
         "0.1 0.3\n0.5 0.5\n0.9 0.3"], 0,
        "A yes/no variable is most unpredictable when yes and no are equally likely.",
        "The variance of a Bernoulli variable is p x (1 - p): 0.09, 0.25, 0.09. It peaks at p = 0.5 and falls "
        "to 0 as p goes to 0 or 1, where the result is almost certain. The option with 0.3, 0.5, 0.3 lists "
        "standard deviations (square roots).",
        question="The variance of a yes/no variable for three values of p. What does this print?",
        topic="expectation", level=2),
    out("import math\n"
        "n, p = 100, 0.2          # 100 payments, each fraud with probability 0.2\n"
        "mean = n * p\n"
        "var = n * p * (1 - p)\n"
        "print(mean, var, math.sqrt(var))",
        ["20.0 16.0 4.0", "20.0 80.0 8.94427190999916", "20.0 20.0 4.47213595499958", "20.0 0.16 0.4"], 0,
        "Binomial: mean n x p, variance n x p x (1 - p).",
        "Mean 100 x 0.2 = 20, variance 100 x 0.2 x 0.8 = 16, standard deviation 4. So counts between about "
        "12 and 28 (two standard deviations either side) are ordinary. 80 uses n x (1 - p); 20 sets the "
        "variance equal to the mean; 0.16 forgets the n.",
        topic="expectation", level=2),
    mcq("Adult heights in a town follow a bell curve (Gaussian) with mean 165 cm and standard deviation "
        "5 cm. About what share of adults are between 160 cm and 170 cm?",
        ["About 68%", "About 95%", "About 50%", "About 99.7%"], 0,
        "160 and 170 are each one standard deviation from the mean.",
        "For any Gaussian, about 68% of values lie within 1 standard deviation of the mean, about 95% within "
        "2 (here 155 to 175) and about 99.7% within 3. A Gaussian is fully described by just those two "
        "numbers, mean and standard deviation.",
        diagram="""
              _____
            /   |   \\
          /     |     \\
     ___/   68% inside  \\___
       155  160 165 170  175
            <-- 1 sd -->
""",
        topic="expectation", level=2),
    tf("The expected value of one roll of a fair die is 3.5, so 3.5 is the most likely result of a roll.",
       False,
       "Can a die show 3.5?",
       "The expected value is the long-run average, (1 + 2 + 3 + 4 + 5 + 6) / 6 = 3.5. It need not be a "
       "likely value, or even a possible one. 'Most likely value' is the mode, a different summary.",
       topic="expectation", level=2),
    out("import math\n"
        "sd = 10.0                       # spread of one measurement\n"
        "print([sd / math.sqrt(n) for n in (25, 100, 400)])",
        ["[2.0, 1.0, 0.5]", "[0.4, 0.1, 0.025]", "[10.0, 10.0, 10.0]", "[4.0, 1.0, 0.25]"], 0,
        "The spread of an average shrinks with the square root of the sample size.",
        "The standard error of a mean of n independent values is sd / sqrt(n): 2.0, 1.0, 0.5. Four times the "
        "data halves the error. Dividing by n (0.4, 0.1, 0.025) is too optimistic; [4.0, 1.0, 0.25] are the "
        "variances of the mean, not the standard errors.",
        question="How uncertain is an average of n measurements? What does this print?",
        analogy="Asking more people for directions helps, but with shrinking returns: to halve your doubt "
                "you must ask four times as many people.",
        topic="expectation", level=3),
    fill("A feature X has variance 4. If every value is multiplied by 3, the variance of 3X is ____.", "36",
         "Variance is measured in squared units.",
         "Var(aX) = a^2 x Var(X) = 9 x 4 = 36. The standard deviation scales by 3 (from 2 to 6), the variance "
         "by 3 squared. This is why changing a feature from rupees to paise multiplies its variance by 10,000.",
         topic="expectation", level=3),
    out("import math\n"
        "p_true_class = [0.9, 0.1]        # the model's probability for the right answer\n"
        "mean_of_logs = sum(math.log(p) for p in p_true_class) / 2\n"
        "log_of_mean = math.log(sum(p_true_class) / 2)\n"
        "print(round(mean_of_logs, 3), round(log_of_mean, 3))",
        ["-1.204 -0.693", "-0.693 -0.693", "-0.693 -1.204", "-2.408 -0.693"], 0,
        "log bends downward, and it punishes the 0.1 much more than it rewards the 0.9.",
        "The average of the logs is -1.204, the log of the average is -0.693. For a curved function, "
        "E[f(X)] is not f(E[X]). So you cannot get the average log-likelihood (or log loss) of a model from "
        "its average predicted probability: one confident mistake costs more than the average shows.",
        question="Is the average of the logs the same as the log of the average? What does this print?",
        topic="expectation", level=4),
    # ------------------------------------------------------------------ mle
    mcq("A coin of unknown bias gives 7 heads in 10 tosses. The maximum likelihood estimate (MLE) of "
        "P(heads) is the value that makes this result most probable. What is it?",
        ["0.7", "0.5", "0.3", "7"], 0,
        "Which value of P(heads) would make '7 out of 10' the least surprising?",
        "For a coin, the MLE is simply the observed fraction: 7/10 = 0.7. 0.5 is a belief about coins, not "
        "something this data says; 0.3 is the fraction of tails; 7 is a count, not a probability.",
        topic="mle", level=1),
    mcq("A coin shows heads, heads, tails. What does 'the likelihood of p = 0.6' mean for this data?",
        ["How probable this data is if P(heads) were 0.6",
         "How probable it is that P(heads) is 0.6, given the data",
         "The share of heads that this data contains",
         "The chance that the next toss will be heads"], 0,
        "Likelihood keeps the data fixed and tries out a value of p.",
        "Likelihood answers 'if p were 0.6, how probable is exactly what I saw?': 0.6 x 0.6 x 0.4 = 0.144. "
        "It is P(data | p). The probability of p itself, given the data, is a posterior and needs a prior.",
        topic="mle", level=1),
    fill("Tosses are independent, so the likelihood of a sequence is one factor per toss, multiplied. For "
         "a fair coin (p = 0.5), the likelihood of 'heads, heads, tails' is 0.5 x 0.5 x 0.5 = ____.", "0.125",
         "Three tosses, three factors.",
         "0.5 x 0.5 x 0.5 = 0.125, one chance in eight. Every extra toss multiplies in another factor below "
         "1, so the likelihood of a long sequence is always a very small number. What matters is how it "
         "compares between different values of p.",
         topic="mle", level=1),
    tf("On the same dataset, model A has a log-likelihood of -120 and model B has -150. Model A is the one "
       "that explains the data better.", True,
       "Which of -120 and -150 is the larger number?",
       "Log-likelihoods of probabilities are negative, and closer to zero is better: -120 means the data "
       "is more probable under A than under B. The comparison is only fair on the same data, because every "
       "extra row adds another negative term.",
       topic="mle", level=2),
    out("heads, tails = 3, 1\n"
        "grid = [0.25, 0.5, 0.75]            # candidate values of P(heads)\n"
        "lik = [p**heads * (1 - p)**tails for p in grid]\n"
        "best = lik.index(max(lik))\n"
        "print(grid[best], round(lik[best], 4))",
        ["0.75 0.1055", "0.5 0.0625", "0.75 0.75", "0.75 0.3164"], 0,
        "Maximum likelihood picks the candidate under which the data is most probable.",
        "Likelihoods: 0.25 -> 0.0117, 0.5 -> 0.0625, 0.75 -> 0.1055. The largest is at 0.75, which is also "
        "the fraction of heads, 3/4. The likelihood itself (0.1055) is small and is not the estimate; "
        "0.3164 is 0.75 to the power 4, which forgets that one toss was a tail.",
        question="Trying three candidate values for a coin that gave 3 heads and 1 tail. What does this print?",
        topic="mle", level=2),
    mcq("Why does maximising the log-likelihood give the same estimate as maximising the likelihood?",
        ["log is an increasing function, so the peak stays put",
         "log turns every likelihood value into a positive one",
         "log removes the effect of how many data points exist",
         "log turns the likelihood into a proper probability"], 0,
        "If a > b > 0, how do log(a) and log(b) compare?",
        "log never reverses an order: a bigger likelihood always has a bigger log. So the value of p at the "
        "top of the curve is the same. The log is used because it turns a long product into a sum, which is "
        "easier to differentiate and does not underflow. Logs of likelihoods below 1 are negative.",
        topic="mle", level=2),
    out("data = [2.0, 4.0, 9.0]\n"
        "def sse(mu):                     # sum of squared errors around mu\n"
        "    return sum((x - mu) ** 2 for x in data)\n"
        "mean = sum(data) / len(data)\n"
        "print(mean, sse(mean), sse(4.0))",
        ["5.0 26.0 29.0", "4.0 29.0 29.0", "5.0 29.0 26.0", "5.0 0.0 29.0"], 0,
        "For a Gaussian, the most likely centre is the one with the smallest total squared distance.",
        "The Gaussian log-likelihood is a constant minus the sum of squared errors (divided by twice the "
        "variance), so maximising it means minimising squared error. The sample mean, 5.0, does that: 26 "
        "against 29 for the median 4.0. The MLE of a Gaussian's mean is the sample mean.",
        question="Which centre fits these three numbers best under a Gaussian? What does this print?",
        topic="mle", level=2),
    fill("Because log(a x b) = log(a) + log(b), the log-likelihood of independent data points is the ____ "
         "of the log-probabilities of the individual points.", "sum",
         "A product of probabilities becomes something simpler after taking logs.",
         "Likelihood = p1 x p2 x ... x pn, so log-likelihood = log p1 + log p2 + ... + log pn. A sum is "
         "what makes the 'average loss per row' used in training possible: each row adds its own term.",
         topic="mle", level=2),
    out("import numpy as np\n"
        "x = np.array([2.0, 4.0, 6.0])\n"
        "print(round(float(np.var(x)), 3), float(np.var(x, ddof=1)))",
        ["2.667 4.0", "4.0 2.667", "2.667 2.667", "4.0 4.0"], 0,
        "The squared distances from the mean add up to 8. One version divides by n, the other by n - 1.",
        "np.var divides by n by default: 8/3 = 2.667. That is the maximum likelihood estimate of a Gaussian's "
        "variance, and it is a little too small on average because the mean was fitted to the same data. "
        "ddof=1 divides by n - 1 (8/2 = 4.0), the unbiased version. pandas .var() uses n - 1 by default.",
        topic="mle", level=3),
    mcq("A new coin is tossed 3 times and lands heads every time, so the maximum likelihood estimate is "
        "P(heads) = 1.0. What is the practical problem with using this estimate?",
        ["It rules tails out, so one tail makes the data impossible",
         "It cannot be computed at all from fewer than 30 coin tosses",
         "It is pulled towards 0.5, away from what was observed",
         "It is undefined, as the likelihood has no peak at 1.0"], 0,
        "What probability does this estimate give to a tail on toss 4?",
        "MLE trusts the sample completely. With little data it happily assigns probability 0 to anything not "
        "yet seen, and a single tail then has likelihood 0 (log-likelihood minus infinity). This is "
        "overfitting in its simplest form, and it is what priors and smoothing repair.",
        analogy="Someone who has only ever seen three white swans and concludes that a black swan is "
                "impossible.",
        topic="mle", level=3),
    tf("For 'heads, heads, tails', the likelihood L(p) = p x p x (1 - p) is a probability distribution over "
       "p: its area between p = 0 and p = 1 is 1.", False,
       "The likelihood adds up to 1 over possible DATA for a fixed p, not over p.",
       "The area under p^2 (1 - p) from 0 to 1 is 1/3 - 1/4 = 1/12, not 1. A likelihood is a function of p "
       "but not a distribution over p. To get a distribution over p you multiply by a prior and rescale, "
       "which gives the posterior.",
       topic="mle", level=3),
    out("n = 200                          # payments checked, 0 frauds found\n"
        "mle = 0 / n\n"
        "upper = 1 - 0.05 ** (1 / n)      # rate at which '0 in n' has a 5% chance\n"
        "print(mle, round(upper, 4), round(3 / n, 4))",
        ["0.0 0.0149 0.015", "0.0 0.0 0.0", "0.0 0.05 0.015", "0.005 0.0149 0.015"], 0,
        "Seeing no frauds in 200 does not prove that the fraud rate is zero.",
        "The MLE is 0, but a true rate as high as about 1.5% would still give 'no frauds in 200' one time in "
        "twenty: (1 - 0.0149)^200 = 0.05. The shortcut 3/n ('rule of three') gives nearly the same bound. A "
        "point estimate from a small sample hides how much room is left.",
        question="No frauds were seen in 200 payments. What does the maximum likelihood estimate hide? "
                 "What does this print?",
        topic="mle", level=4),
    # ------------------------------------------------------------------ map-priors
    mcq("A new dosa stall has a 5.0 rating from 1 review. An older one has 4.6 from 2,000 reviews. Why is it "
        "sensible NOT to rank the new stall as the better one yet?",
        ["One review is too little evidence to overturn a typical rating",
         "A rating of exactly 5.0 is not possible for any real food stall",
         "A rating only counts once a stall has passed 1,000 reviews",
         "The newer of two stalls is the worse one more often than not"], 0,
        "What did you believe about an unknown stall before reading any review?",
        "Before any review you would guess a typical rating, say around 4. That starting belief is a prior. "
        "One review should move it only a little; 2,000 reviews overrule it. A sensible estimate blends the "
        "prior with the data, and the data's weight grows with its amount.",
        analogy="A batsman who scores 100 on debut is not yet rated above one who averages 50 over 200 innings.",
        topic="map-priors", level=1),
    out("heads, tosses = 3, 3            # a new coin: 3 heads in 3 tosses\n"
        "print(heads / tosses)\n"
        "print((heads + 1) / (tosses + 2))   # add 1 imagined head, 1 imagined tail",
        ["1.0\n0.8", "1.0\n1.0", "1.0\n0.5", "1.0\n0.75"], 0,
        "The second line pretends you had already seen one head and one tail before the real tosses.",
        "The plain fraction says heads is certain (1.0). With one imagined head and one imagined tail "
        "(pseudo-counts) the estimate is 4/5 = 0.8: still mostly heads, but tails stays possible. "
        "Pseudo-counts are the simplest way to put a prior belief into an estimate.",
        topic="map-priors", level=1),
    fill("A prior adds 1 imagined head and 1 imagined tail to the real tosses before the fraction is "
         "taken. A coin that shows 0 heads in 5 real tosses then gets the estimate P(heads) = 1 / ____.", "7",
         "Add the imagined tosses to the real ones.",
         "(0 + 1) heads out of 5 real tosses plus 2 imagined ones: 1/7 (about 0.14) instead of 0. The "
         "prior keeps the estimate away from the extreme values 0 and 1 while data is scarce.",
         topic="map-priors", level=1),
    out("heads, n = 7, 10\n"
        "a, b = 2, 2                     # Beta(2, 2) prior: mild belief in a fair coin\n"
        "mle = heads / n\n"
        "map_ = (heads + a - 1) / (n + a + b - 2)\n"
        "print(mle, round(map_, 3))",
        ["0.7 0.667", "0.7 0.7", "0.7 0.643", "0.7 0.5"], 0,
        "With a = b = 2 the MAP formula adds one head to the top and two tosses to the bottom.",
        "MAP (maximum a posteriori) is the most probable value of p once prior and data are combined: "
        "(7 + 1) / (10 + 2) = 0.667. It sits between the data's 0.7 and the prior's 0.5, closer to the data "
        "because there are 10 real tosses against 2 imagined ones. 0.643 is the posterior mean, 9/14.",
        topic="map-priors", level=2),
    out("prior_heads, prior_tails = 5, 5        # a fairly firm belief in a fair coin\n"
        "est = []\n"
        "for n in (10, 100, 1000):              # the coin really gives 70% heads\n"
        "    heads = 0.7 * n\n"
        "    est.append(round((heads + prior_heads) / (n + prior_heads + prior_tails), 3))\n"
        "print(est)",
        ["[0.6, 0.682, 0.698]", "[0.7, 0.7, 0.7]", "[0.6, 0.518, 0.502]", "[0.698, 0.682, 0.6]"], 0,
        "The 10 imagined tosses stay 10 while the real tosses grow.",
        "With 10 real tosses the prior has equal weight and the estimate is halfway (0.6). With 1,000 real "
        "tosses the 10 imagined ones barely matter (0.698). The estimate moves towards the data's 0.7, not "
        "towards the prior's 0.5: a prior matters most when data is scarce and is washed out as data grows.",
        question="The same prior, with more and more data. What does this print?",
        diagram="""
 n = 10    [prior: 10][data: 10]
 n = 100   [prior: 10][data: 100 ...........]
 n = 1000  [prior: 10][data: 1000 .....................]
""",
        analogy="A first impression counts for a lot on day one and for very little after years of working "
                "with someone.",
        topic="map-priors", level=2),
    mcq("Before seeing data you assume each weight of a linear model is probably close to zero (a Gaussian "
        "prior centred on 0). Taking the MAP estimate is then the same as adding which term to the "
        "training loss?",
        ["An L2 penalty, the sum of squared weights",
         "An L1 penalty, the sum of absolute weights",
         "A penalty on the count of non-zero weights",
         "A penalty on the size of the training set"], 0,
        "The log of a Gaussian bell curve is a parabola.",
        "The log of a Gaussian prior is minus (weight squared) times a constant, so maximising "
        "log-likelihood + log-prior is minimising loss + lambda x sum of squared weights: ridge, or weight "
        "decay. An L1 penalty comes from a different prior, the pointed Laplace distribution.",
        topic="map-priors", level=2),
    mcq("Linear regression with Gaussian noise is fitted by MAP with a Gaussian prior on the weights. You "
        "make the prior narrower (a smaller prior variance). What does that correspond to in regularisation "
        "terms?",
        ["A larger L2 strength: weights are pulled harder to 0",
         "A smaller L2 strength: the data gets more of the say",
         "No change: the variance only rescales the total loss",
         "A switch from an L2 penalty to an L1 penalty instead"], 0,
        "A narrow prior says 'I am quite sure the weights are near zero'.",
        "In this linear-Gaussian case the L2 strength lambda is noise variance / prior variance (up to a "
        "constant that depends on how the loss is written), so a "
        "smaller prior variance means a larger lambda. A narrow prior is a "
        "confident belief in small weights, so it takes more data to move them: stronger regularisation. A "
        "very wide prior is almost flat and gives back plain maximum likelihood.",
        diagram="""
 narrow prior          wide prior
      |                 ___________
     /|\\              /           \\
 ___/ | \\___      ___/      |      \\___
      0                     0
 strong pull to 0     weak pull to 0
""",
        topic="map-priors", level=3),
    tf("With a flat prior (every value of p from 0 to 1 equally believable beforehand), the MAP estimate of "
       "a coin's P(heads) is the same as the maximum likelihood estimate.", True,
       "What does multiplying a curve by a constant do to the position of its peak?",
       "Posterior is proportional to likelihood x prior. If the prior is constant, the posterior has its "
       "peak exactly where the likelihood has its peak. MLE is the special case of MAP with a flat prior "
       "(for that way of writing the parameter).",
       topic="map-priors", level=3),
    out("heads, n = 18, 20                    # the coin really favours heads\n"
        "strong = (heads + 50) / (n + 100)    # prior worth 100 tosses at 50% heads\n"
        "weak = (heads + 1) / (n + 2)         # prior worth 2 tosses\n"
        "print(round(strong, 3), round(weak, 3))",
        ["0.567 0.864", "0.864 0.567", "0.9 0.9", "0.5 0.9"], 0,
        "Compare the number of imagined tosses with the 20 real ones.",
        "A prior worth 100 tosses outvotes 20 real ones and drags the estimate to 0.567, far below the "
        "observed 0.9. The weak prior gives 0.864. A strong prior protects against noise when it is roughly "
        "right and causes underfitting when it is wrong, exactly like too much regularisation.",
        question="A strong prior that happens to be wrong. What does this print?",
        topic="map-priors", level=3),
    mcq("A ridge model minimises (sum of squared errors over all rows) + lambda x (sum of squared weights). "
        "Lambda stays fixed while the training set grows from 1,000 to 100,000 rows. Seen as a prior, what "
        "happens to the regularisation?",
        ["Its pull weakens: the data term grows with n, the penalty does not",
         "Its pull strengthens: every added row brings in more penalty terms",
         "Nothing changes: the penalty is set per weight and not per row",
         "The model starts to overfit: a fixed lambda cannot handle more rows"], 0,
        "One term is a sum over rows. The other is a sum over weights.",
        "The penalty is the log-prior and is counted once; the error term is the log-likelihood and gets one "
        "piece per row. With 100 times the rows the data outvotes the same prior 100 times more, just as "
        "pseudo-counts are washed out. If the loss is written as a MEAN over rows, the same lambda acts "
        "differently, which is why a tuned lambda does not carry over between dataset sizes or libraries.",
        topic="map-priors", level=4),
    # ------------------------------------------------------------------ nb-assumption
    out("p_spam = 0.4                 # 40% of SMS are spam\n"
        "p_free = 0.5                 # P('free' | spam)\n"
        "p_win = 0.4                  # P('win' | spam)\n"
        "print(round(p_spam * p_free * p_win, 3))",
        ["0.08", "1.3", "0.2", "0.4"], 0,
        "Naive Bayes multiplies the class's share by one factor per word.",
        "Score for spam = P(spam) x P('free' | spam) x P('win' | spam) = 0.4 x 0.5 x 0.4 = 0.08. Adding the "
        "three numbers gives 1.3, which cannot be a probability; 0.2 leaves out the prior P(spam).",
        question="The Naive Bayes score of the class 'spam' for the SMS 'free win'. What does this print?",
        topic="nb-assumption", level=1),
    mcq("For the SMS 'free win', Naive Bayes works out the two scores below. Which class does it predict?",
        ["Spam: its score, 0.08, is the larger of the two",
         "Ham: its prior, 0.6, is the larger of the two",
         "Neither: the two scores do not add up to 1",
         "Ham: its score, 0.003, is the one closer to zero"], 0,
        "Naive Bayes compares the finished products, not their first factors.",
        "Naive Bayes predicts the class with the larger score: spam, 0.08 against 0.003. Ham starts ahead on "
        "the prior, but both words are rare in ham, and the evidence outweighs the head start. The scores do "
        "not need to add up to 1 to be compared.",
        lang="text", code="""
         prior   'free'   'win'    score
 spam     0.4  x  0.5  x  0.4   =  0.08
 ham      0.6  x  0.1  x  0.05  =  0.003
""",
        topic="nb-assumption", level=1),
    tf("To train Naive Bayes on SMS, you must count how often every PAIR of words appears together within "
       "each class.", False,
       "Think about what 'independent given the class' lets you skip.",
       "Because it treats words as independent within a class, Naive Bayes only counts each word on its own "
       "per class. That is why it trains in one pass over the data, needs few examples and stays small. "
       "The price is that it cannot see that 'credit' and 'card' travel together.",
       topic="nb-assumption", level=1),
    out("spam_score = 0.08       # prior x likelihoods for spam\n"
        "ham_score = 0.003       # prior x likelihoods for ham\n"
        "print(round(spam_score / (spam_score + ham_score), 3))",
        ["0.964", "0.08", "0.077", "0.036"], 0,
        "Divide by the total of the scores of all classes.",
        "The scores are 'prior x likelihood' and do not add up to 1. Dividing by their total, 0.083, gives "
        "P(spam | SMS) = 0.964. The raw 0.08 is not a probability of spam, and 0.036 is the share left for "
        "ham.",
        question="Turning two Naive Bayes scores into a probability of spam. What does this print?",
        topic="nb-assumption", level=2),
    mcq("A dataset has 20 yes/no features. A model with no independence assumption would need one "
        "probability for every combination of the 20 answers. How many probabilities does Naive Bayes need "
        "per class, apart from the prior?",
        ["20, one P(yes) for each single feature",
         "400, one per ordered pair of features",
         "About a million, one per combination",
         "190, one per distinct pair of features"], 0,
        "Each feature is handled on its own.",
        "With independence given the class, P(all 20 answers | class) is a product of 20 separate terms, so "
        "20 numbers per class are enough. The full table has 2^20, about a million, combinations per class, "
        "and most would never appear in the training data at all. The naive assumption trades accuracy of "
        "the model for estimates you can actually learn.",
        topic="nb-assumption", level=2),
    fill("An SMS contains only words that are exactly as common in spam as in ham. If P(spam) = 0.4 "
         "beforehand, Naive Bayes outputs P(spam | SMS) = ____.", "0.4",
         "Evidence that fits both classes equally well cannot move the belief.",
         "Each word multiplies the spam score and the ham score by the same factor, so their ratio stays "
         "at the prior's 0.4 to 0.6. When the evidence does not separate the classes, the posterior equals "
         "the prior.",
         topic="nb-assumption", level=2),
    out("prior_odds = 1.0            # spam : ham = 1 : 1\n"
        "ratio = 3.0                 # 'free' is 3 times as likely in spam\n"
        "for copies in (1, 2, 4):    # the same clue, counted again and again\n"
        "    odds = prior_odds * ratio ** copies\n"
        "    print(copies, odds > 1, round(odds / (1 + odds), 3))",
        ["1 True 0.75\n2 True 0.9\n4 True 0.988", "1 True 0.75\n2 True 0.75\n4 True 0.75",
         "1 True 0.75\n2 False 0.9\n4 False 0.988", "1 True 0.75\n2 True 0.857\n4 True 0.923"], 0,
        "Watch two things separately: which side of 1 the odds are on, and how extreme the probability gets.",
        "Counting one clue several times (as happens with 'free', 'FREE' and 'free!!' or with overlapping "
        "features) multiplies the odds again each time: 0.75, 0.9, 0.988. The predicted label never changes "
        "(odds stay above 1), but the probability becomes far too sure of itself. That is Naive Bayes in "
        "one picture: good decisions, overconfident numbers.",
        question="One clue counted as if it were several independent clues. What does this print?",
        analogy="Four newspapers that reprint one news-agency report are not four separate confirmations "
                "of the story.",
        topic="nb-assumption", level=3),
    mcq("Words in real text are clearly not independent, yet Naive Bayes often classifies text well. "
        "What is the main reason?",
        ["Only the top-scoring class matters, and it often survives the error",
         "Real words turn out to be close to independent once you count them",
         "Smoothing removes the dependence between words before the product",
         "The errors in the scores of the classes cancel each other exactly"], 0,
        "A classifier is judged on the label it picks, not on the size of its scores.",
        "Dependence distorts every class's score, usually pushing the winner's score even higher. As long as "
        "the right class still comes out on top, the label is correct. The probabilities are what suffer, so "
        "accuracy can be good while the stated confidence is not to be trusted.",
        analogy="A friend who exaggerates everything still points you to the better of two restaurants; just "
                "do not believe the 'best in India'.",
        topic="nb-assumption", level=3),
    mcq("Two on/off flags are each on for half of the payments, independently of each other. A payment is "
        "fraud exactly when ONE of the "
        "two flags is on, not both and not neither. Naive Bayes does no better than guessing here. Why?",
        ["Each flag on its own is equally common in fraud and in genuine",
         "The two flags are so correlated that they get counted twice",
         "Two features are too few for the product of likelihoods to work",
         "The classes are evenly balanced, so the prior carries no signal"], 0,
        "Work out P(flag 1 is on | fraud) and P(flag 1 is on | genuine).",
        "Fraud rows are (on, off) and (off, on); genuine rows are (on, on) and (off, off). So each flag is on "
        "in half of the fraud rows and half of the genuine rows: every per-feature likelihood is equal across "
        "classes. All the signal is in the combination, which Naive Bayes never looks at. A tree or an added "
        "interaction feature solves it.",
        diagram="""
 flag1  flag2   class
  on     off    fraud
  off    on     fraud
  on     on     genuine
  off    off    genuine
 P(flag1 on | fraud) = P(flag1 on | genuine) = 1/2
""",
        topic="nb-assumption", level=4),
    mcq("A Naive Bayes fraud model ranks payments well (ROC AUC 0.93), but of the payments it scores at "
        "0.99 only about 70% are really fraud. The business blocks cards automatically above 0.95. What is "
        "the most sensible fix?",
        ["Keep the model and fit a calibration map on held-out data",
         "Raise the smoothing alpha until far fewer scores pass 0.95",
         "Drop the class prior so that the scores are less extreme",
         "Retrain on balanced classes so that the scores soften"], 0,
        "The ranking is fine. Only the meaning of the numbers is off.",
        "The order of the scores is good, so keep it and learn a mapping from score to observed fraud rate on "
        "data the model has not seen (sigmoid or isotonic calibration), or set the cut-off from the measured "
        "precision instead of the raw score. Alpha, the prior and class balance shift scores in ways that do "
        "not remove the double counting that causes the overconfidence.",
        topic="nb-assumption", level=4),
    # ------------------------------------------------------------------ nb-variants
    mcq("Gaussian Naive Bayes is used on a continuous feature such as the payment amount. What does it "
        "learn about that feature for each class?",
        ["Its mean and its variance within that class",
         "A count of each distinct value in that class",
         "One weight that is shared by all the classes",
         "Its smallest and largest value in that class"], 0,
        "A bell curve is pinned down by two numbers.",
        "Gaussian NB assumes the feature follows a bell curve inside each class, so it stores a mean and a "
        "variance per feature per class. P(amount | class) is then read off that curve. Counting distinct "
        "values fails for continuous data because almost every value is seen only once.",
        topic="nb-variants", level=1),
    fill("Bernoulli Naive Bayes only records whether a word is present (1) or absent (0). It turns the "
         "word counts [3, 0, 1] into [1, 0, ____].", "1",
         "Is the third word present in the message?",
         "Any count above zero becomes 1: [3, 0, 1] -> [1, 0, 1]. Bernoulli NB throws away how often a word "
         "occurs and keeps only whether it occurs. Multinomial NB keeps the counts.",
         topic="nb-variants", level=1),
    mcq("The SMS 'win win win cash' is turned into features over the vocabulary (win, cash, hello). "
        "Which statement about the two text variants of Naive Bayes is right?",
        ["Multinomial uses the count 3 for 'win'; Bernoulli sees only 'present'",
         "Bernoulli uses the count 3 for 'win'; multinomial sees only 'present'",
         "Both variants multiply in the factor for 'win' three separate times",
         "Both variants see 'win' as present and ignore how often it occurs"], 0,
        "Bernoulli is the name for a yes/no variable.",
        "Multinomial NB models how many times each word occurs, so 'win' contributes its factor three times. "
        "Bernoulli NB models presence or absence, so 'win win win' and 'win' look the same to it.",
        analogy="Bernoulli is an attendance register (present or absent). Multinomial is a scorebook (how "
                "many runs).",
        diagram="""
 vocabulary      win  cash  hello
 multinomial  [   3     1     0  ]   counts
 Bernoulli    [   1     1     0  ]   present / absent
""",
        topic="nb-variants", level=2),
    tf("In Bernoulli Naive Bayes, a vocabulary word that is ABSENT from a message still changes the score: "
       "it multiplies in 1 - P(word | class).", True,
       "A yes/no model has a probability for 'no' as well.",
       "Bernoulli NB models every vocabulary word as a yes/no event, so absence is evidence too: if 90% of "
       "spam contains 'win', a message without 'win' is less likely to be spam. Multinomial NB only "
       "multiplies in the words that occur.",
       topic="nb-variants", level=2),
    fill("Bernoulli Naive Bayes, vocabulary (win, hello): P('win' present | spam) = 0.8 and P('hello' "
         "present | spam) = 0.1. An SMS contains 'win' and does not contain 'hello'. Its likelihood under "
         "spam is ____ (write a decimal).", "0.72",
         "One factor for the word that is there, one for the word that is not.",
         "P(win present) x P(hello absent) = 0.8 x 0.9 = 0.72. Stopping at 0.8 ignores the absent word, as "
         "a multinomial model would; using 0.8 x 0.1 = 0.08 multiplies in 'hello present' although 'hello' "
         "is missing from the SMS.",
         topic="nb-variants", level=2),
    mcq("The 40 spam SMS in a training set contain 200 words in total. The word 'prize' occurs 10 times, "
        "spread over 8 of the 40 SMS. With no smoothing, what does multinomial Naive Bayes use for "
        "P('prize' | spam)?",
        ["10 / 200 = 0.05", "8 / 40 = 0.20", "10 / 40 = 0.25", "8 / 200 = 0.04"], 0,
        "The multinomial model draws one word at a time from the class's bag of words.",
        "Multinomial NB asks 'what share of all the words in spam is this word?': 10 of 200 = 0.05. "
        "8/40 is the share of spam SMS that contain the word, which is what Bernoulli NB estimates. The two "
        "variants count different things from the same data.",
        topic="nb-variants", level=2),
    out("import math\n"
        "def pdf(x, mu, sd):              # height of a Gaussian bell curve at x\n"
        "    return math.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))\n"
        "a = pdf(170, 160, 10)            # class A: mean 160, sd 10\n"
        "b = pdf(170, 180, 5)             # class B: mean 180, sd 5\n"
        "print(round(a, 4), round(b, 4), 'A' if a > b else 'B')",
        ["0.0242 0.0108 A", "0.0242 0.0242 B", "0.0242 0.0484 B", "0.0108 0.0242 B"], 0,
        "170 is 10 away from both means. Measure that distance in each class's own standard deviations.",
        "170 is 1 standard deviation from class A's mean but 2 from class B's, because B is the narrower "
        "class. So the point is more plausible under A (0.0242 against 0.0108), even though it is equally far "
        "from both means in centimetres. Gaussian NB compares distances in units of each class's spread.",
        question="Gaussian Naive Bayes, one feature, equal priors: which class does x = 170 fit better? "
                 "What does this print?",
        diagram="""
      class A: wide             class B: narrow
        .--'''--.                     /\\
     .-'         '-.                 /  \\
 ---+------+--------+---------------+----+---
   150    160      170             180
                    ^ x
""",
        topic="nb-variants", level=3),
    mcq("Gaussian Naive Bayes does badly on a 'payment amount' feature: most amounts are a few hundred "
        "rupees, a few are several lakh. Which change addresses the cause?",
        ["Take the log of the amount, so it is closer to a bell curve",
         "Standardise the amount, so that it has mean 0 and variance 1",
         "Switch to multinomial Naive Bayes on the raw rupee amounts",
         "Add Laplace smoothing with alpha = 1 to the amount feature"], 0,
        "Which assumption of Gaussian NB does a long right tail break?",
        "Gaussian NB assumes a symmetric bell curve per class. A long right tail inflates the fitted mean and "
        "variance, so the curve describes neither the bulk nor the tail. A log transform makes such amounts "
        "far more symmetric. Standardising only shifts and rescales; the shape stays just as skewed.",
        topic="nb-variants", level=3),
    out("import math\n"
        "def pdf(x, mu, sd):\n"
        "    return math.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))\n"
        "print(round(pdf(0.0, 0.0, 0.1), 3))",
        ["3.989", "0.399", "1.0", "0.04"], 0,
        "For a continuous feature the curve's AREA is 1. Its height is not limited to 1.",
        "A narrow bell curve (sd 0.1) must be tall to keep its area at 1: its peak is 3.989. A density is "
        "not a probability, so Gaussian NB's 'likelihoods' can exceed 1 and its log-likelihoods can be "
        "positive. That is fine: only the comparison between classes matters. 0.399 is the peak for sd 1.",
        question="The height of a narrow Gaussian at its centre. What does this print?",
        topic="nb-variants", level=3),
    out("import numpy as np\n"
        "from sklearn.naive_bayes import GaussianNB\n"
        "rng = np.random.default_rng(0)\n"
        "y = np.repeat([0, 1], 50)\n"
        "signal = y + rng.normal(0, 0.1, 100)       # separates the classes cleanly\n"
        "noise = rng.normal(0, 1e6, 100)            # useless, on a huge scale\n"
        "X = np.c_[signal, noise]\n"
        "for vs in (1e-9, 0.0):                     # 1e-9 is the default\n"
        "    print(vs, GaussianNB(var_smoothing=vs).fit(X, y).score(X, y))",
        ["1e-09 0.58\n0.0 1.0", "1e-09 1.0\n0.0 1.0", "1e-09 1.0\n0.0 0.58", "1e-09 0.58\n0.0 0.58"], 0,
        "The amount of smoothing is set by ONE feature and then added to all of them. Which one sets it here?",
        "GaussianNB adds var_smoothing x (largest feature variance) to all variances for numerical safety. "
        "Here that is about 1e-9 x 1e12 = 1000, added to a feature whose variance inside a class is about "
        "0.01. The useful feature's two bell curves become so wide that they are almost the same, and "
        "accuracy falls from 1.0 to 0.58, close to guessing. With features on wildly different scales, "
        "rescale them first.",
        question="A clean feature next to a useless one with a huge scale. What does this print?",
        topic="nb-variants", level=4),
    mcq("A fraud dataset has continuous columns (amount), on/off flags and word counts from the payment "
        "note. How can Naive Bayes use all three kinds of feature correctly?",
        ["Fit one variant per feature kind; add their log-likelihoods and one log-prior",
         "Fit one variant per feature kind; multiply the three posterior probabilities",
         "Scale every column to the range 0 to 1 and fit one Gaussian Naive Bayes",
         "Round every column to whole numbers and fit one multinomial Naive Bayes"], 0,
        "Each posterior already contains the class prior once.",
        "Naive Bayes is prior x a product of per-feature likelihoods, and each feature may use its own "
        "distribution: Gaussian, Bernoulli, multinomial. So add the three log-likelihoods and add the "
        "log-prior once. Multiplying three posteriors counts the prior three times, which over-favours the "
        "common class.",
        topic="nb-variants", level=4),
    # ------------------------------------------------------------------ smoothing-logs
    mcq("Add-one (Laplace) smoothing is used when estimating P(word | class) from word counts. In plain "
        "words, what does it pretend?",
        ["That every word was seen one extra time in every class",
         "That every unseen word is deleted from the new message",
         "That every unseen word has a probability of exactly 1",
         "That every rare word is merged into one shared word"], 0,
        "It changes the counts before they are turned into probabilities.",
        "Add-one smoothing adds 1 to every word's count in every class, as if each word had been seen once "
        "more. A word with a real count of 0 then gets a small probability instead of 0, so a single new "
        "word can no longer veto a class.",
        analogy="A new restaurant on a food app starts with a couple of average ratings already filled in, "
                "so one bad review does not drop it to zero stars.",
        topic="smoothing-logs", level=1),
    out("import math\n"
        "a, b = 0.5, 0.25\n"
        "print(round(math.log(a * b), 3) == round(math.log(a) + math.log(b), 3))\n"
        "print(round(math.log(a * b), 3))",
        ["True\n-2.079", "False\n-2.079", "True\n0.125", "True\n2.079"], 0,
        "The log of a product is the sum of the logs. And what is the sign of the log of a number below 1?",
        "log(0.5 x 0.25) = log(0.5) + log(0.25) = -2.079. Multiplying probabilities and adding their logs "
        "carry the same information. Because probabilities are at most 1, their logs are zero or negative.",
        topic="smoothing-logs", level=1),
    tf("A classifier reports a log-probability score of -3.2 for a class. A negative value is what you "
       "should expect here, because the log of a probability is never above 0.", True,
       "What is log(1)? And the log of anything smaller than 1?",
       "The log of a probability is 0 for a certain event and negative for everything else, so log scores "
       "are normally negative. The class with the LEAST negative score (closest to 0) is the most probable.",
       topic="smoothing-logs", level=1),
    out("from fractions import Fraction as F\n"
        "counts = {'free': 3, 'win': 1, 'hello': 0}     # words seen in spam\n"
        "total, vocab = sum(counts.values()), len(counts)\n"
        "smoothed = [F(c + 1, total + vocab) for c in counts.values()]\n"
        "print(smoothed[2], sum(smoothed))",
        ["1/7 1", "1/5 7/5", "0 1", "1/3 1"], 0,
        "One extra count per word means the total grows by the number of different words.",
        "Each of the 3 words gets +1, so the total grows from 4 to 7: 4/7, 2/7, 1/7, which still add up to 1. "
        "Adding 1 to the total instead of the vocabulary size gives 4/5, 2/5, 1/5, which add up to 7/5 and "
        "are no longer probabilities.",
        question="Add-one smoothing for a 3-word vocabulary: the probability of the unseen word and the "
                 "total. What does this print?",
        topic="smoothing-logs", level=2),
    out("import math\n"
        "p = 1e-5                 # a typical per-word probability\n"
        "print(p ** 70, 70 * math.log10(p))",
        ["0.0 -350.0", "1e-350 -350.0", "0.0 0.0", "0.0 -inf"], 0,
        "Can a 64-bit float hold a number with 350 zeros after the decimal point?",
        "A 70-word message already gives a product of 1e-350, too small for a 64-bit float, so it becomes "
        "exactly 0.0 and every class would tie at zero. The sum of logs, -350.0, is an ordinary number. "
        "This is why classifiers add log-probabilities instead of multiplying probabilities.",
        question="A product of 70 small probabilities, and the same thing in logs. What does this print?",
        topic="smoothing-logs", level=2),
    out("import math\n"
        "spam = math.log(0.5) + math.log(0.2) + math.log(0.1)\n"
        "ham = math.log(0.5) + math.log(0.3) + math.log(0.4)\n"
        "print(round(spam, 2), round(ham, 2), 'spam' if spam > ham else 'ham')",
        ["-4.61 -2.81 ham", "-4.61 -2.81 spam", "0.01 0.06 ham", "4.61 2.81 spam"], 0,
        "Both scores are negative. Which one is the larger number?",
        "In probabilities: spam 0.5 x 0.2 x 0.1 = 0.01, ham 0.5 x 0.3 x 0.4 = 0.06. In logs: -4.61 and "
        "-2.81. The larger (less negative) log score wins, so ham, the same winner as before. Picking the "
        "score with the bigger size, -4.61, picks the LESS likely class.",
        question="Comparing two classes by their log scores. What does this print?",
        topic="smoothing-logs", level=2),
    tf("Add-one smoothing only changes the probability of words with a count of zero; words that were "
       "seen keep the same estimate as before.", False,
       "The probabilities of all words in a class still have to add up to 1.",
       "Giving unseen words some probability has to take it from somewhere. With counts 3, 1, 0 the "
       "estimates go from 3/4, 1/4, 0 to 4/7, 2/7, 1/7: the common word drops and the rare ones rise. "
       "Smoothing flattens the whole distribution a little.",
       topic="smoothing-logs", level=2),
    out("import math\n"
        "logs = [-1000.0, -1001.0]            # log scores of two classes\n"
        "top = max(logs)\n"
        "w = [math.exp(v - top) for v in logs]\n"
        "print(math.exp(logs[0]), round(w[0] / sum(w), 3))",
        ["0.0 0.731", "0.0 0.5", "0.0 0.0", "0.5 0.731"], 0,
        "Subtracting the same number from every log score does not change the ratio between classes.",
        "exp(-1000) underflows to 0.0, so converting each score back directly would give 0/0. Subtract the "
        "largest score first: the scores become 0 and -1, exp gives 1 and 0.368, and class 0 gets "
        "1 / 1.368 = 0.731. This 'subtract the max, then exponentiate' step is the log-sum-exp trick.",
        question="Turning two very negative log scores back into a probability. What does this print?",
        topic="smoothing-logs", level=3),
    out("seen, unseen = 8, 0                  # counts of two words in one class\n"
        "for alpha in (0.01, 1, 100):         # smoothing strength\n"
        "    print(alpha, round((seen + alpha) / (unseen + alpha), 2))",
        ["0.01 801.0\n1 9.0\n100 1.08", "0.01 1.08\n1 9.0\n100 801.0", "0.01 8.0\n1 8.0\n100 8.0",
         "0.01 800.0\n1 8.0\n100 0.08"], 0,
        "A large alpha drowns out the real counts.",
        "The ratio between the seen and the unseen word is 801 at alpha 0.01, 9 at alpha 1 and 1.08 at "
        "alpha 100. A tiny alpha trusts the counts almost fully, so one unseen word is close to a veto. A "
        "huge alpha makes all words look alike, so the model falls back on the class prior. Alpha is a "
        "hyperparameter to tune on validation data.",
        question="How much more probable is a word seen 8 times than a word never seen, for three "
                 "smoothing strengths? What does this print?",
        topic="smoothing-logs", level=3),
    out("vocab = 1000                           # different words known to the model\n"
        "spam_words, ham_words = 100, 10_000    # training words per class\n"
        "p_spam = (0 + 1) / (spam_words + vocab)   # a word never seen in spam\n"
        "p_ham = (0 + 1) / (ham_words + vocab)     # ...and never seen in ham\n"
        "print(round(p_spam / p_ham, 1))",
        ["10.0", "1.0", "100.0", "0.1"], 0,
        "The +1 is the same for both classes. The bottom of the fraction is not.",
        "A word that appears in NEITHER class should say nothing, yet add-one smoothing makes it 10 times "
        "as likely under spam, only because spam has far less training text (1/1100 against 1/11000). "
        "Several such words can push a message into the small class. Fixes: a smaller alpha, more data for "
        "the small class, or dropping words that are too rare to trust.",
        question="A word that was never seen in either class, with very unequal amounts of training text. "
                 "What does this print?",
        diagram="""
         training words    P(unseen word | class)
 spam          100         (0 + 1) / (100 + 1000)
 ham        10,000         (0 + 1) / (10000 + 1000)
""",
        topic="smoothing-logs", level=4),
    # ------------------------------------------------------------------ gen-vs-disc
    out("p_spam = 0.4                 # how common the class is\n"
        "p_free_given_spam = 0.6      # what the class looks like\n"
        "print(round(p_spam * p_free_given_spam, 2))",
        ["0.24", "1.0", "0.6", "0.67"], 0,
        "'Spam AND contains free' = share of spam x share of spam that contains the word.",
        "A generative classifier stores P(class) and P(features | class). Multiplying them gives the joint "
        "probability P(spam and 'free') = 0.4 x 0.6 = 0.24: how often such a message turns up at all. "
        "1.0 adds the two numbers and 0.67 divides them.",
        question="From the two things a generative classifier stores to P(spam AND 'free'). "
                 "What does this print?",
        topic="gen-vs-disc", level=1),
    fill("Of 100 SMS, 40 are spam, and 24 of those spam SMS contain 'free'. A generative classifier "
         "describes what spam looks like, so it stores P('free' | spam) = 24 / ____.", "40",
         "'Given spam' means: look only at the spam messages.",
         "P('free' | spam) = 24/40 = 0.6: the share of spam that contains the word. A generative model "
         "learns one such description per class, plus how common each class is.",
         topic="gen-vs-disc", level=1),
    mcq("100 SMS are counted in the table below. A generative classifier such as Naive Bayes learns how "
        "common each class is and what each class looks like. Which numbers does it store?",
        ["P(spam) = 0.40 and P('free' | spam) = 0.60",
         "P(spam) = 0.40 and P(spam | 'free') = 0.80",
         "P('free') = 0.30 and P(spam | 'free') = 0.80",
         "P(spam and 'free') = 0.24 and nothing else"], 0,
        "'What a class looks like' is a probability of features GIVEN the class.",
        "Generative: P(class) = 40/100 and P('free' | spam) = 24/40 = 0.60 (and 6/60 = 0.10 for ham). "
        "P(spam | 'free') = 24/30 = 0.80 is what a discriminative model such as logistic regression aims "
        "at directly. The generative model reaches it through Bayes' rule.",
        analogy="To tell Hindi from Tamil, one learner studies both languages (generative); another only "
                "learns the tell-tale differences between them (discriminative).",
        lang="text", code="""
               spam   ham   total
 has 'free'     24      6     30
 no 'free'      16     54     70
 total          40     60    100
""",
        topic="gen-vs-disc", level=2),
    out("spam_free, spam_no, ham_free, ham_no = 24, 16, 6, 54    # 100 SMS\n"
        "direct = spam_free / (spam_free + ham_free)\n"
        "p_spam = (spam_free + spam_no) / 100\n"
        "p_free_spam = spam_free / (spam_free + spam_no)\n"
        "p_free_ham = ham_free / (ham_free + ham_no)\n"
        "top = p_spam * p_free_spam\n"
        "bayes = top / (top + (1 - p_spam) * p_free_ham)\n"
        "print(round(direct, 3), round(bayes, 3))",
        ["0.8 0.8", "0.8 0.6", "0.8 0.857", "0.6 0.8"], 0,
        "Both routes answer the same question: of the messages with 'free', what share is spam?",
        "The direct (discriminative) route counts spam among messages with 'free': 24/30 = 0.8. The "
        "generative route goes through P(spam) = 0.4, P(free | spam) = 0.6, P(free | ham) = 0.1 and Bayes' "
        "rule: 0.24 / (0.24 + 0.06) = 0.8. With one feature the two agree exactly; they differ once a "
        "generative model has to assume how several features combine.",
        question="P(spam | 'free') by two routes: counting it directly, and through Bayes' rule. "
                 "What does this print?",
        diagram="""
 discriminative:  x -------------------------> P(y | x)
 generative:      P(y), P(x | y) --Bayes' rule--> P(y | x)
""",
        topic="gen-vs-disc", level=2),
    tf("To output P(spam | words), logistic regression first has to estimate how often each word occurs "
       "in spam, P(word | spam).", False,
       "Which of the two kinds of model describes what each class looks like?",
       "Logistic regression is discriminative: it fits weights that map the words straight to P(spam | "
       "words) and never models how words are distributed inside a class. Estimating P(word | spam) and "
       "P(spam) and then applying Bayes' rule is the generative route.",
       topic="gen-vs-disc", level=2),
    out("p_free_spam, p_free_ham = 0.6, 0.1     # what each class looks like\n"
        "for p_spam in (0.4, 0.1):               # spam share: last year, today\n"
        "    top = p_spam * p_free_spam\n"
        "    print(p_spam, round(top / (top + (1 - p_spam) * p_free_ham), 3))",
        ["0.4 0.8\n0.1 0.4", "0.4 0.8\n0.1 0.8", "0.4 0.8\n0.1 0.2", "0.4 0.6\n0.1 0.6"], 0,
        "Only one stored number changes. Push it through Bayes' rule again.",
        "When spam falls from 40% to 10% of traffic but spam itself looks the same, a generative model "
        "needs one edit: the prior. P(spam | 'free') drops from 0.8 to 0.4. A discriminative model has the "
        "old class mix baked into its weights and needs a correction or retraining. 0.2 scales the old "
        "answer by 0.1/0.4, which is not how Bayes' rule works.",
        question="The share of spam changes but spam itself does not. What does this print?",
        topic="gen-vs-disc", level=3),
    mcq("At prediction time one feature is missing for a customer (the value is unknown, not zero). Which "
        "model copes most naturally, and how?",
        ["Naive Bayes: it leaves that feature's factor out of the product",
         "Logistic regression: a missing input simply contributes a zero value",
         "Both alike: any model reads an unknown value as a zero input",
         "Neither one: both must be retrained without that one feature"], 0,
        "One of the two models is built from a separate piece per feature.",
        "Naive Bayes is prior x one likelihood per feature. Dropping a factor is exactly what the maths "
        "says to do when a feature is unknown, and the rest still works. Logistic regression needs a value "
        "for every input; putting in 0 is a claim that the value IS zero, which is different from unknown, "
        "so you must impute.",
        topic="gen-vs-disc", level=3),
    tf("If a generative classifier's assumption about what each class looks like is wrong, collecting "
       "much more training data will remove the errors that the wrong assumption causes.", False,
       "More data sharpens the estimates of the model you chose. Does it change the model?",
       "More data makes the fitted parameters more exact, but the model is still the wrong shape, so its "
       "error levels off at whatever that shape allows, which can be well above the best achievable. A "
       "discriminative model makes fewer assumptions and usually ends at least as low with plenty of data, "
       "while the generative one tends to reach its own (often worse) limit with less data.",
       topic="gen-vs-disc", level=3),
    mcq("A feature column is duplicated by accident in a training table. Naive Bayes's probabilities "
        "become more extreme, while a logistic regression's predictions barely move. What does logistic "
        "regression do differently?",
        ["It fits all weights together, so the two copies share one column's credit",
         "It standardises its inputs, so the second copy of the column cancels out",
         "It works in log-probabilities, which stop evidence being counted twice",
         "It drops any column that repeats another one before the fit even starts"], 0,
        "What happens to the best weight for a column once an identical column is there to share the work?",
        "Logistic regression picks weights that jointly fit P(y | x): two identical columns end up with "
        "weights that add up to about what one column had. With no penalty the predictions are exactly the "
        "same; with the usual L2 penalty they shift slightly, because a split weight is penalised less. "
        "Naive Bayes estimates each column separately and multiplies both in, counting the same evidence "
        "twice.",
        topic="gen-vs-disc", level=4),
    mcq("A payment arrives that looks nothing like any row in the training data. Of Gaussian Naive Bayes "
        "(generative) and logistic regression (discriminative), which has a way to notice that, and how?",
        ["Naive Bayes: P(x | class) comes out tiny for every class",
         "Logistic regression: P(y | x) falls back to 0.5 far from the data",
         "Both: their class probabilities stop adding up to 1",
         "Neither: each of them can output only a class label"], 0,
        "One kind of model knows what inputs normally look like.",
        "A generative model has P(x | class) for each class, so it can report that this input is improbable "
        "under all of them. Logistic regression only knows which side of its boundary a point is on, and "
        "its score keeps growing with distance from the boundary, so far from the data it is usually MORE "
        "confident, not less. Monitoring P(x) is one practical use of generative models.",
        diagram="""
   class A        class B              new point
   o o o          x x x                    *
   o o o    |     x x x
        boundary
 discriminative: '* is far on the B side' -> very sure
 generative:     '* is unlike A and unlike B' -> flag it
""",
        topic="gen-vs-disc", level=4),
    # ------------------------------------------------------------------ bayesian-uncertainty
    mcq("Two batsmen both average 50 runs. One has played 2 innings, the other 200. What does Bayesian "
        "thinking say about their true ability?",
        ["Far less is known about the first, despite the equal averages",
         "Equally well known, because the two averages are the same",
         "The first is better: the same average from fewer innings",
         "Nothing at all can be said until both have played 200 innings"], 0,
        "An estimate has two parts: where it is centred and how wide the doubt around it is.",
        "A Bayesian keeps a whole range of plausible abilities for each player. After 2 innings that range "
        "is very wide (he could be a 20 or an 80 player); after 200 it is narrow. The same average can come "
        "with very different amounts of certainty, and decisions should use both.",
        analogy="A 4.8 rating from 5 reviews and a 4.8 from 5,000 reviews are the same number with very "
                "different weight behind it.",
        topic="bayesian-uncertainty", level=1),
    mcq("A coin gives 7 heads in 10 tosses. You ask a Bayesian 'what is this coin's P(heads)?'. What kind "
        "of answer do you get?",
        ["A spread of plausible values, with most weight near 0.7",
         "Exactly 0.7, the fraction of heads that was observed",
         "Exactly 0.5, because a coin is fair until proven biased",
         "No answer at all until many more tosses have been made"], 0,
        "After only 10 tosses, could the true value be 0.6? Or 0.8?",
        "The Bayesian answer is a posterior: a distribution that says how believable each value of p is after "
        "the data. Here it is centred near 0.7 but still wide; values from about 0.4 to 0.9 remain "
        "plausible. A single number such as 0.7 is only a summary of it.",
        diagram="""
 belief
   |                  __
   |                /    \\
   |             /         \\
   |________ /               \\_
   0    0.25    0.5    0.75    1    P(heads)
""",
        topic="bayesian-uncertainty", level=1),
    tf("As more tosses of the same coin are observed, the Bayesian posterior for its P(heads) usually "
       "becomes narrower.", True,
       "Does more evidence leave more or fewer values of p believable?",
       "Each toss rules out a little more. With 10 tosses many values of p fit the data; with 1,000 tosses "
       "only a thin band does. The width of the posterior is the Bayesian measure of how much is still "
       "unknown.",
       topic="bayesian-uncertainty", level=1),
    out("prior = {'fair': 0.5, 'biased': 0.5}       # biased coin: P(heads) = 0.8\n"
        "lik = {'fair': 0.5, 'biased': 0.8}         # P(heads | hypothesis)\n"
        "top = {h: prior[h] * lik[h] for h in prior}     # one head is seen\n"
        "post = {h: round(top[h] / sum(top.values()), 3) for h in top}\n"
        "print(post)",
        ["{'fair': 0.385, 'biased': 0.615}", "{'fair': 0.5, 'biased': 0.8}",
         "{'fair': 0.25, 'biased': 0.4}", "{'fair': 0.0, 'biased': 1.0}"], 0,
        "One head is more expected from the biased coin, but a fair coin shows heads half the time too.",
        "Prior x likelihood gives 0.25 and 0.40; dividing by their total 0.65 gives 0.385 and 0.615. The "
        "result is a distribution over both hypotheses: belief has shifted towards 'biased' without ruling "
        "'fair' out. Jumping to 'biased, for sure' throws that remaining doubt away.",
        question="Two hypotheses about a coin, and one head is seen. What does this print?",
        topic="bayesian-uncertainty", level=2),
    mcq("A Bayesian analysis of a coin gives a 95% credible interval of 0.55 to 0.85 for P(heads). What "
        "does that statement mean?",
        ["Given the data and the prior, p is in this range with probability 95%",
         "In the long run, 95% of the tosses of this coin will come up as heads",
         "Of all repeated experiments, 95% would report this very same interval",
         "The estimate in the middle of the range, 0.7, is 95% accurate"], 0,
        "A credible interval is read straight off the posterior distribution.",
        "A credible interval is a range that holds 95% of the posterior belief about p. It is a direct "
        "statement about the unknown quantity, made possible by having a prior, and it depends on that "
        "prior. It says nothing about 95% of tosses or of repeated experiments.",
        diagram="""
 belief
   |            ______
   |          /|      |\\
   |        /  |  95% |  \\
   |_____ /____|______|____\\__
              0.55   0.85      P(heads)
""",
        topic="bayesian-uncertainty", level=2),
    fill("Start with the flat prior Beta(1, 1) for a coin's P(heads). Each head adds 1 to the first "
         "number and each tail adds 1 to the second. After 7 heads and 3 tails the posterior is "
         "Beta(8, ____).", "4",
         "Add the tails to the prior's second number.",
         "Beta(1 + 7, 1 + 3) = Beta(8, 4). Updating a Beta prior with coin tosses is only counting: the "
         "two numbers are 'heads seen so far' and 'tails seen so far', including the prior's imagined ones.",
         topic="bayesian-uncertainty", level=2),
    out("def update(prior, lik_a, lik_b):        # belief in hypothesis A after one toss\n"
        "    return prior * lik_a / (prior * lik_a + (1 - prior) * lik_b)\n"
        "p = 0.5                    # A: P(heads) = 0.8    B: P(heads) = 0.5\n"
        "for toss in 'HTH':\n"
        "    p = update(p, 0.8, 0.5) if toss == 'H' else update(p, 0.2, 0.5)\n"
        "lik_a, lik_b = 0.8 * 0.2 * 0.8, 0.5 ** 3\n"
        "batch = 0.5 * lik_a / (0.5 * lik_a + 0.5 * lik_b)\n"
        "print(round(p, 3), round(batch, 3))",
        ["0.506 0.506", "0.719 0.506", "0.506 0.719", "0.615 0.506"], 0,
        "Each toss multiplies the belief by a factor. Does the result of a multiplication depend on its order?",
        "Updating toss by toss (the posterior after each toss becomes the prior for the next) ends at 0.506. "
        "Using all three tosses in one step also gives 0.506. For independent data, the order and the batch "
        "size do not matter. The single tail nearly cancels the two heads: 0.719 is what two heads alone "
        "would give.",
        question="Updating a belief one toss at a time, or with all the tosses at once. What does this print?",
        topic="bayesian-uncertainty", level=3),
    out("import math\n"
        "def summary(a, b):               # mean and sd of a Beta(a, b) posterior\n"
        "    mean = a / (a + b)\n"
        "    sd = math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))\n"
        "    return round(mean, 3), round(sd, 3)\n"
        "print(summary(1 + 7, 1 + 3))     # 7 heads, 3 tails\n"
        "print(summary(1 + 70, 1 + 30))   # 70 heads, 30 tails",
        ["(0.667, 0.131)\n(0.696, 0.045)", "(0.667, 0.131)\n(0.696, 0.131)",
         "(0.7, 0.131)\n(0.7, 0.045)", "(0.667, 0.131)\n(0.696, 0.013)"], 0,
        "Look at the centre and at the width separately. Which of the two should change with more data?",
        "Both posteriors are centred near 0.7, but the standard deviation falls from 0.131 to 0.045, roughly "
        "a factor of 3 (the square root of 10), not 10. The means, 0.667 and 0.696, are not exactly 0.7 "
        "because the flat prior still adds one imagined head and one imagined tail.",
        question="The posterior for a coin after 10 tosses and after 100 tosses with the same share of "
                 "heads. What does this print?",
        topic="bayesian-uncertainty", level=3),
    mcq("A classical (frequentist) 95% confidence interval for an app's click rate is 4.1% to 5.3%. "
        "Strictly speaking, what does the 95% describe?",
        ["The method: about 95% of intervals built this way cover the true rate",
         "This interval: the true rate lies inside it with a probability of 95%",
         "The users: about 95% of them have a click rate inside this interval",
         "The future: 95% of new samples will give a rate inside this interval"], 0,
        "In the classical view the true rate is a fixed number, and the interval is the thing that varies.",
        "The 95% is a property of the procedure over many repeated samples: 95 in 100 such intervals would "
        "contain the true rate. For this one interval the truth is either inside or not. 'The rate is in "
        "here with probability 95%' is what a Bayesian credible interval says, and it needs a prior. The "
        "two often give similar numbers, but they answer different questions.",
        diagram="""
 true rate            |
 sample 1        [----|--]
 sample 2           [-|-----]
 sample 3    [---]    |           <- this one misses
 sample 4         [---|---]
 the line is fixed; the intervals move with each sample
""",
        topic="bayesian-uncertainty", level=3),
    tf("If a prior gives a hypothesis a probability of exactly 0, its posterior stays at 0 however "
       "strongly the evidence points to it.", True,
       "Look at how the prior enters Bayes' rule: is it added or multiplied?",
       "Zero times any likelihood is zero, so no amount of data can revive a hypothesis the prior ruled "
       "out. That is why sensible priors avoid exact 0 and 1 for anything that could conceivably be true. "
       "Add-one smoothing is the same idea applied to word counts.",
       analogy="A selector who has decided that a player will never be picked does not change his mind "
               "however many centuries the player scores.",
       topic="bayesian-uncertainty", level=3),
    mcq("A new coin gives 3 heads in 3 tosses. With a flat prior, the most probable single value of "
        "P(heads) is 1.0, yet the Bayesian probability that the NEXT toss is heads is 4/5 = 0.8. Where "
        "does the 0.8 come from?",
        ["It averages P(heads) over every plausible p, weighted by the posterior",
         "It is the most probable value of p under the posterior, the MAP value",
         "It averages the observed rate of 1.0 with the fair-coin value of 0.5",
         "It takes a fixed safety margin of 0.2 away from the observed rate"], 0,
        "After 3 heads, p = 0.7 is less believable than p = 0.95, but it is not ruled out.",
        "A full Bayesian prediction does not plug in one best p. It averages the prediction over the whole "
        "posterior, here Beta(4, 1), whose mean is 4/5. Values such as 0.7 and 0.9 are still plausible and "
        "pull the answer below 1.0. Plugging in a point estimate ignores that leftover uncertainty and is "
        "overconfident on small data.",
        topic="bayesian-uncertainty", level=4),
    out("import numpy as np\n"
        "p = np.linspace(0.0005, 0.9995, 1000)      # grid of possible catch rates\n"
        "post_a = p**9 * (1 - p)**1                 # rule A caught 9 of 10 frauds\n"
        "post_b = p**80 * (1 - p)**20               # rule B caught 80 of 100 frauds\n"
        "post_a /= post_a.sum()\n"
        "post_b /= post_b.sum()\n"
        "a_better = (post_a * np.cumsum(post_b)).sum()   # P(rate A > rate B)\n"
        "print(round(float(a_better), 2))",
        ["0.68", "1.0", "0.9", "0.32"], 0,
        "Rule A has the better observed rate, but it rests on only 10 cases.",
        "Each rule's catch rate gets a posterior (flat prior). A's is centred higher but is wide; B's is "
        "narrow around 0.8. The chance that A's true rate really is higher is only about 0.68. '90% beats "
        "80%' sounds decisive, but with 10 cases there is roughly a 1 in 3 chance that B is the better rule. "
        "Collect more cases for A before switching.",
        question="Rule A caught 9 of 10 frauds, rule B caught 80 of 100. How sure can you be that A is the "
                 "better rule? What does this print?",
        topic="bayesian-uncertainty", level=4),
]
