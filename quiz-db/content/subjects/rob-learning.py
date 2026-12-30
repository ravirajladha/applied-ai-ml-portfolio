from helpers import mcq, tf, out, fill, lesson

SUBJECT = "rob-learning"

TOPICS = [
    ("episodes", "States, actions, rewards and episodes"),
    ("returns", "Returns and discounting"),
    ("values", "The value of a state and of a policy"),
    ("exploring", "Exploring against exploiting"),
    ("q-learning", "Q-learning updates by hand"),
    ("policy-gradients", "Policy gradients in outline"),
    ("rewards", "Designing rewards, and their loopholes"),
    ("samples", "Sample cost and simulation"),
    ("reality-gap", "The gap to reality"),
    ("safe-or-not", "Exploring safely, and when not to learn"),
]

LESSONS = {
    "episodes": lesson(
        "Nobody can write down every muscle movement of a walk. A robot can still learn it by trying, if you describe "
        "the task in four words: state, action, reward, episode.",
        ["The state is what the robot knows about its situation. The action is what it chooses. The reward is a number "
         "that follows.",
         "An episode is one run of the task: it starts, goes step by step, and ends in success, failure or at a time "
         "limit.",
         "Each step leaves one piece of experience: state, action, reward, next state. Learning is done on these pieces.",
         "The world may be uncertain. The same action in the same state can lead to different next states.",
         "A good state holds all that matters for what comes next. For anything that moves, that usually includes how fast "
         "it moves."],
        example="""
world = {("shelf", "go"): ("aisle", -1),
         ("aisle", "go"): ("belt", 7)}
state = "shelf"
while state != "belt":          # the belt ends the episode
    state, reward = world[(state, "go")]
    print(state, reward)
# aisle -1
# belt 7
""",
        trap="Giving the robot too little to see. If two situations look the same in the state but need different actions, "
             "no amount of training can tell them apart."),
    "returns": lesson(
        "A robot should not grab the first small reward it sees. The return adds up what follows, and the discount says "
        "how patient to be.",
        ["The return is the sum of the rewards from now on.",
         "With a discount factor between 0 and 1, a reward is multiplied by the factor once for each step of waiting.",
         "A factor near 0 makes the robot short-sighted. A factor near 1 makes it patient.",
         "Work backwards: return now = reward now + factor x return from the next step.",
         "The same reward r at every step for ever is worth r / (1 - factor)."],
        example="""
rewards 3, 0, 10        factor 0.9

from the last step:     10
one step earlier:       0 + 0.9 x 10 = 9
from the first step:    3 + 0.9 x 9  = 11.1
""",
        lang="text",
        trap="Discounting the first reward as well. It arrives now, without waiting, so it is multiplied by nothing."),
    "values": lesson(
        "A chess player says 'this position is good' long before the game ends. The value of a state is that judgement as "
        "a number.",
        ["The value of a state is the return the robot can expect from there, on average, if it follows its policy.",
         "A policy is a rule that says what to do in each state. Another policy gives the same state another value.",
         "A state that ends the episode has value 0: nothing follows.",
         "Work back from the end: value = reward for the next step + discount x value of the state it leads to.",
         "If chance decides, take the average: multiply each outcome by its probability and add up."],
        example="""
# a throw: 60% lands in the bin (+5), 40% misses (-5)
throw = 0.6 * 5 + 0.4 * (-5)
walk = -2 + 5        # two costly steps, then a sure +5
print(throw)         # 1.0
print(walk)          # 3
""",
        trap="Judging a state by its next reward alone. A step that costs something can lead to the best place in the "
             "world."),
    "exploring": lesson(
        "If you always order the dish you know, you never find a better one. If you always try something new, you eat "
        "badly. A learning robot has the same problem.",
        ["Exploiting means choosing the action that looks best so far. Exploring means trying another one to learn about "
         "it.",
         "A simple rule: with a small probability, the exploration rate, pick a random action; otherwise pick the best "
         "known.",
         "Results vary, so one try says little. An action needs several tries before its average can be trusted.",
         "A common plan explores a lot at first, when little is known, and less later.",
         "Hopeful starting values also cause exploring: every untried action looks good until it has disappointed."],
        example="""
draws = [0.31, 0.08, 0.77]   # fixed "random" numbers
rate = 0.2
for d in draws:
    print("explore" if d < rate else "exploit")
# exploit
# explore
# exploit
""",
        trap="Stopping after the first good result. The first action that works need not be the best one, and the robot will "
             "never find out."),
    "q-learning": lesson(
        "Q-learning fills a table with one number per state and action, and corrects it a little after every step. You "
        "can do each correction on paper.",
        ["The entry Q(state, action) estimates the return after taking that action there and choosing the best known "
         "actions afterwards.",
         "Target = reward + discount x best entry of the next state. After the last step of an episode there is no next "
         "state, so target = reward.",
         "New entry = old entry + learning rate x (target - old entry).",
         "A learning rate of 0.1 moves a tenth of the way to the target. With a rate of 1 the old entry is thrown away.",
         "To act, look at the row of the current state and take the action with the largest entry."],
        example="""
old, reward, best_next = 5.0, 2.0, 20.0
rate, discount = 0.1, 0.9
target = reward + discount * best_next
print(target)            # 20.0
new = old + rate * (target - old)
print(new)               # 6.5
""",
        trap="Adding rate x target to the old entry without subtracting the old entry first. With positive rewards the "
             "table can then grow without end."),
    "policy-gradients": lesson(
        "A table needs a row for every state. Another way is to adjust the policy itself: do more of what worked and less "
        "of what did not.",
        ["The policy gives each action a probability. The probabilities in one state add up to 1.",
         "Run some episodes. Actions followed by a high return become a little more likely; others become less likely.",
         "'High' means higher than usual. Many methods subtract an average return first, so that a below-average episode pushes its "
         "actions down.",
         "The estimates are noisy: each episode is one sample of luck and of many choices mixed together.",
         "For motors, the policy can give the centre and the width of a bell curve, and the command is drawn from it."],
        example="""
returns of three episodes: 30, 45, 60      average 45

episode 1:  30 - 45 = -15    its actions: less likely
episode 2:  45 - 45 =   0    its actions: no change
episode 3:  60 - 45 = +15    its actions: more likely
""",
        lang="text",
        trap="Trusting a single episode. A bad action can sit inside a lucky run, so the push for one action is only right "
             "on average."),
    "rewards": lesson(
        "The reward is the only description of the task that the robot gets. It will do what you pay for, even if that is "
        "not what you meant.",
        ["Pay for the result you want, not for an activity that usually goes with it.",
         "A loophole is a way to collect the reward without doing the task. The learning program is working correctly "
         "when it finds one.",
         "A reward given only at the goal is honest but may never be found. Small rewards on the way help, if they cannot "
         "be collected in a loop.",
         "Several aims in one number, such as speed and safety, need weights. The weights decide which mistakes are worth "
         "making.",
         "Watch what the robot does. A rising reward shows only that the reward is rising."],
        example="""
wanted:   boxes stacked on the shelf
paid:     +1 for every box lifted off the ground

learned:  lift a box, put it down, lift it again ...
better:   +1 for every box on the shelf at the end
""",
        lang="text",
        trap="Making a penalty huge 'to be safe'. If any movement risks it, the best policy may be not to move at all."),
    "samples": lesson(
        "Learning by trial needs trials, often a great many. On a real robot each one takes time, wears parts and may "
        "break something.",
        ["The sample cost of a method is the number of steps or episodes it needs before it does the task well.",
         "Work out the time first: number of tries x seconds per try. Large numbers of tries soon mean weeks.",
         "A simulator is a program that imitates the robot and its world. It can run faster than real time, and many copies "
         "can run at once.",
         "In a simulator a fall costs nothing, and the next try starts at once from any state you like.",
         "Stored steps can be used for learning more than once. That saves real steps, which are the expensive ones."],
        example="""
tries = 50_000
seconds_per_try = 6
real_hours = tries * seconds_per_try / 3600
print(round(real_hours))             # 83
print(round(real_hours / 50, 1))     # 1.7
# second line: 50 simulated robots side by side
""",
        trap="Counting only the learning time. On a real robot, putting everything back for the next try can take longer "
             "than the try."),
    "reality-gap": lesson(
        "A simulator is a sketch of the world. A policy that is perfect in the sketch can stumble at the first real "
        "door sill.",
        ["The reality gap is the loss in performance when a policy moves from the simulator to the real robot.",
         "Usual causes: wrong friction or mass, motors that react late, sensors with more noise, light and surfaces that "
         "look different.",
         "Domain randomisation changes such properties at random between simulated episodes, so the policy cannot rely on "
         "one exact set.",
         "The range should contain the real value. A far wider range makes the task needlessly hard.",
         "Measure the real robot and correct the simulator where you can. Then test on the real robot: only that shows the "
         "gap."],
        example="""
episode   floor friction   load      motor delay
   1           0.7         1.2 kg       10 ms
   2           0.5         0.8 kg       25 ms
   3           0.8         1.0 kg       15 ms
""",
        lang="text",
        trap="Training longer in the same simulator to repair a poor result on the robot. The policy mostly gets better at "
             "the simulator, mistakes included."),
    "safe-or-not": lesson(
        "Exploring means doing things whose result is not known. Near walls, people and expensive arms that needs fences, "
        "and sometimes it is not needed at all.",
        ["A hard limit sits between the policy and the motors. It cuts any command that is too large, whatever the policy "
         "wants.",
         "A fallback is a simple, tested controller that takes over when the robot comes close to danger.",
         "A penalty in the reward teaches only after the bad event. It guides learning but does not protect the robot.",
         "First ask whether learning is needed. If a simple controller already does the job well enough, use it.",
         "Learning earns its cost where the world is hard to describe: contact, loose ground, unknown objects, camera "
         "images."],
        example="""
wall_near = [False, False, True]
wanted = [0.4, 1.8, 0.6]         # m/s, from the policy
for near, speed in zip(wall_near, wanted):
    speed = min(speed, 1.0)      # hard limit
    if near:
        speed = 0.0              # fallback: stop
    print(speed)
# 0.4
# 1.0
# 0.0
""",
        trap="Building the limits into the learned policy. What was learned can be wrong in a new situation, and that is "
             "exactly when the limit is needed."),
}

QUESTIONS = [
    # ---- episodes ----
    mcq("A delivery robot drives along a corridor. At every moment it knows its position and its battery charge, picks a "
        "speed, and gets points for progress. Which of these is its action?",
        ["The speed that it picks", "Its place in the corridor", "The points for progress", "The charge of its battery"], 0,
        "One of the four is decided by the robot itself.",
        "The action is what the robot chooses: the speed. Position and charge describe the situation, so they are the "
        "state. The points are the reward.",
        topic="episodes", level=1,
        diagram="""
state (position, charge)
        |
        v
     robot --- action (speed) ---> world
        ^                            |
        +---- reward, next state ----+
"""),
    tf("An episode is one complete run of a task: it begins in a starting state and ends in success, in failure or at a "
       "time limit.", True,
       "Think of one round of a game.",
       "Learning by trial is organised in such runs. After one ends, the robot goes back to a starting state and a new one "
       "begins.",
       topic="episodes", level=1,
       analogy="Like one level attempt in a video game: you win, you lose or the clock runs out, and then you start again."),
    fill("A gripper practises picking up a box. An episode ends when the box is lifted, or after 10 steps. Five episodes "
         "take 3, 10, 7, 10 and 4 steps. Each step is stored as one piece of experience, so the robot now has ____ pieces "
         "(a whole number).", "34",
         "Episodes that end without success also leave experience behind.",
         "3 + 10 + 7 + 10 + 4 = 34. The two runs that hit the limit count too: failed steps are data like any others.",
         topic="episodes", level=1),
    out("""
world = {("hall", "left"): ("kitchen", 0),
         ("hall", "right"): ("dock", 5),
         ("kitchen", "right"): ("hall", -1)}
state, total = "hall", 0
for action in ["left", "right", "right"]:
    state, reward = world[(state, action)]
    total += reward
print(state, total)
""",
        ["dock 4", "dock 5", "hall -1", "kitchen 4"], 0,
        "Follow the state first, then add up the numbers you met on the way.",
        "hall -> kitchen (0) -> hall (-1) -> dock (5). The robot ends at the dock with 0 - 1 + 5 = 4. The answer 5 "
        "forgets the step that cost a point.",
        topic="episodes", level=2,
        diagram="""
         left, 0
 hall ------------> kitchen
  | ^                  |
  | +------------------+
  |      right, -1
  +--> dock    right, +5
"""),
    mcq("A robot on two wheels must stay upright. Its state holds only its tilt angle. At a tilt of 2 degrees, pushing "
        "forward sometimes saves it and sometimes throws it over. What does the state lack most?",
        ["How fast the tilt is changing", "The tilt angle in other units", "How many episodes it has had",
         "How much reward it has earned"], 0,
        "Two moments with the same angle can be about to go very differently.",
        "At 2 degrees and rising quickly, it needs a strong push; at 2 degrees and already swinging back, the same push is "
        "too much. The angle alone cannot tell the two apart, so the speed of the tilt belongs in the state.",
        topic="episodes", level=2,
        analogy="A photo of a ball in the air does not tell you whether it is going up or coming down."),
    tf("If a robot takes the same action in the same state twice, it must end up in the same next state both times.", False,
       "Think of a wheel on a wet floor.",
       "Real floors slip, objects roll and people walk by. Learning methods allow for this: an action leads to each next "
       "state with some probability, and values are averages over them.",
       topic="episodes", level=2),
    mcq("A robot earns +1 for every second it keeps walking. Training cuts each episode after 200 steps, even if it walks "
        "well. The program treats that cut like a fall: nothing more can be earned. What is the effect on the estimated values?",
        ["States met near the cut look worse than they are", "States met near the cut look better than they are",
         "Only states met at the start get a wrong value", "All states keep the value they would have had"], 0,
        "Would the robot really have earned nothing after the cut?",
        "Without the cut, the robot would have gone on earning. Writing 0 for the future makes a healthy walk look like the "
        "moment of a crash. A time limit that is not part of the task should still count the value of the next state.",
        topic="episodes", level=3,
        diagram="""
fall at step 200:  ... +1 +1 +1 | 0 0 0 0     true end
cut  at step 200:  ... +1 +1 +1 | (+1 +1 +1 not seen)
"""),
    out("""
places, speeds = 10, 10       # values kept per joint
for joints in (1, 2, 3):
    print((places * speeds) ** joints)
""",
        ["100\n10000\n1000000", "100\n200\n300", "20\n400\n8000", "100\n1000\n10000"], 0,
        "Each joint has a place and a speed, and every combination needs its own row.",
        "One joint has 10 x 10 = 100 states. Every further joint multiplies the number by 100. This is why a table with a "
        "row per state is hopeless for a real arm, and a function such as a neural network is fitted in its place.",
        question="Each joint's place and speed are rounded to 10 values each. A table gets one row for every combination. "
                 "What does this print?",
        topic="episodes", level=3),
    mcq("A robot sees the same grey door at two places. At the first it should turn left, at the second right. Its policy "
        "always gives the same action for the same image, and the image is all it gets. How well can it do at best?",
        ["It can be right at one of the two doors", "It can be right at both after more training",
         "It can be right at both if the net is large", "It can be right at neither of the two doors"], 0,
        "What does the policy output at the second door, given its output at the first?",
        "Equal input gives equal output, so it turns the same way at both. Neither training nor size helps, because the "
        "missing fact is not in the input. It needs memory or its position.",
        topic="episodes", level=3),
    mcq("A command sent to a flying robot at step t starts to act at step t + 2. The state holds the present position and "
        "velocity only, and learning is unstable. What must be added so that the state again holds what decides the next steps?",
        ["The last two commands that it has sent", "The last two positions that it has passed",
         "The very last command that it has sent", "The last two rewards that it has received"], 0,
        "Count the decisions that can still change the motion.",
        "Two commands are always on their way, and both will change the motion, so one is not enough. Old positions show only "
        "commands that have already acted. Without the two commands, the same state leads to different results for no visible "
        "reason.",
        topic="episodes", level=4,
        diagram="""
step        t-2    t-1     t      t+1
sent         A      B      ?
acts        ...    ...     A       B
at step t, A and B still have to act: both belong in the state
"""),
    # ---- returns ----
    fill("The return is the sum of the rewards from now until the episode ends. A robot's last three steps bring the rewards "
         "2, 0 and 5, with no discounting. The return at the start of these three steps is ____ (a whole number).", "7",
         "Nothing is multiplied here.",
         "2 + 0 + 5 = 7. A step with reward 0 adds nothing, but it may still be needed to reach the 5.",
         topic="returns", level=1),
    mcq("A discount factor makes later rewards count less: a reward is multiplied by the factor once for every step of "
        "waiting. The factor is 0.5, and a reward of 8 comes after 2 steps of waiting. What is it worth now?",
        ["2", "4", "1", "7"], 0,
        "Apply the factor as many times as there are steps of waiting.",
        "8 x 0.5 x 0.5 = 2. One multiplication gives 4 and three give 1. Subtracting 0.5 per step, which gives 7, is not "
        "how discounting works.",
        topic="returns", level=1,
        analogy="Like money promised for later: 100 rupees next year are worth a little less to you than 100 rupees today."),
    out("""
G = 0
for r in reversed([1, 0, 4]):
    G = r + 0.5 * G
print(G)
""",
        ["2.0", "5.0", "4.25", "1.0"], 0,
        "The loop begins with the last reward.",
        "Backwards: 4, then 0 + 0.5 x 4 = 2, then 1 + 0.5 x 2 = 2.0. The same as 1 + 0 + 0.25 x 4. Reading the list forwards "
        "gives 4.25, and discounting the first reward too gives 1.0.",
        topic="returns", level=2,
        diagram="""
rewards     1       0       4
            |       |       |
return     2.0 <-- 2.0 <-- 4.0
           1+.5*2  0+.5*4
"""),
    out("""
def worth(reward, wait, factor):
    return reward * factor ** wait

for factor in (0.5, 0.9):
    near = worth(4, 1, factor)
    far = worth(10, 3, factor)
    print(factor, "near" if near > far else "far")
""",
        ["0.5 near\n0.9 far", "0.5 far\n0.9 near", "0.5 far\n0.9 far", "0.5 near\n0.9 near"], 0,
        "Work out both prizes for the first factor, then for the second.",
        "Factor 0.5: 4 x 0.5 = 2 against 10 x 0.125 = 1.25, so near wins. Factor 0.9: 3.6 against 10 x 0.729 = 7.29, so far "
        "wins. The discount alone changes what the robot goes for.",
        topic="returns", level=2),
    fill("A robot earns a reward of 3 at every step for ever. With a discount factor g between 0 and 1, the endless sum "
         "1 + g + g^2 + ... equals 1 / (1 - g). For g = 0.8 the return is ____ (a whole number).", "15",
         "First find the sum for a reward of 1.",
         "1 / (1 - 0.8) = 5, and 3 x 5 = 15. The discount keeps an endless task finite, so that two endless policies can be "
         "compared.",
         topic="returns", level=2),
    mcq("A robot's controller chose 10 actions per second with a discount of 0.99 per step. The team moves to 100 actions "
        "per second and keeps 0.99. What happens to its planning?",
        ["It looks ahead over a shorter stretch of time", "It looks ahead over a longer stretch of time",
         "It looks equally far ahead, as 0.99 is the same", "It looks no further ahead than a single action"], 0,
        "How many steps are now in one second?",
        "The discount works per step. After one second a reward used to be multiplied by 0.99 ten times (about 0.90), and now "
        "a hundred times (about 0.37). To keep the same horizon in seconds, the factor must move closer to 1.",
        topic="returns", level=3,
        diagram="""
weight of a reward one second away
 10 steps/s:  0.99^10   = 0.90   #########
100 steps/s:  0.99^100  = 0.37   ####
"""),
    tf("In a task where the robot's actions decide how long an episode lasts, adding the same constant to every reward can "
       "change which policy is best.", True,
       "Compare a short and a long episode after adding a large number per step.",
       "The constant is paid once per step, so long episodes get more of it. Add a large bonus and the robot stays away from "
       "the goal; subtract a lot and it hurries to any end, even a bad one. If all episodes are equally long, or the task is "
       "discounted and never ends, every policy gets the same extra and the order stays.",
       topic="returns", level=3),
    out("""
true_return = 2.0            # 1 + 0.5 + 0.25 + ... for ever
kept = sum(0.5 ** t for t in range(3))
for rest in (0, 3.0):        # 3.0: a poor guess of what follows
    print(kept + 0.5 ** 3 * rest - true_return)
""",
        ["-0.25\n0.125", "-0.25\n1.0", "-0.25\n2.75", "-0.25\n0.5"], 0,
        "By how much is the guess wrong, and how far away is the state that it describes?",
        "Kept: 1 + 0.5 + 0.25 = 1.75, so writing 0 for the rest loses 0.25. The state after three steps is worth 2 as well, so "
        "the guess is too high by 1, but three discounts shrink that error to 0.125. Even a poor estimate of what follows can "
        "beat pretending that nothing follows.",
        question="A reward of 1 comes at every step for ever, with a discount of 0.5. Only three rewards are added up, and the "
                 "rest is replaced by 0 or by a guess. The program prints the error of each. What does it print?",
        topic="returns", level=4),
    mcq("A delivery pays 1 and takes 60 steps. Each step costs 0.01 for energy. The robot is trained with a discount of 0.9 "
        "per step and learns to stay at the dock, where nothing is paid or charged. Why?",
        ["The delivery is so far off that it hardly counts", "The energy used on a trip adds up to more than 1",
         "The discount makes each step cost more than the last", "The learning rate has faded to zero after sixty steps"], 0,
        "Compare what a trip pays with what it costs, first without and then with the discount.",
        "Without a discount a trip is worth 1 - 0.6 = 0.4, so it pays. But 0.9^60 is about 0.002, while the discounted costs "
        "add up to about 0.1. Seen from the dock, the trip is a loss. A discount nearer to 1 mends this.",
        topic="returns", level=4),
    # ---- values ----
    mcq("A robot follows a fixed policy, a rule that says what to do in each state. What does the value of a state tell you?",
        ["The return to expect from that state onwards", "The reward for the action that led to that state",
         "The number of visits to that state up to now", "The number of actions possible in that state"], 0,
        "It is about what is still to come.",
        "The value adds up the rewards that follow, on average, when the robot goes on with its policy. The reward that "
        "brought it there lies in the past and no longer counts.",
        topic="values", level=1,
        analogy="A half-played cricket match has a 'win chance' before it is over. It judges the position, not the last ball."),
    out("""
# every move gives -1; the dock ends the episode
value = {"dock": 0}
value["room 2"] = -1 + value["dock"]
value["room 1"] = -1 + value["room 2"]
print(value["room 1"])
""",
        ["-2", "-1", "0", "2"], 0,
        "Start at the dock and go back one room at a time.",
        "Room 2 is one move from the dock: -1 + 0 = -1. Room 1 is one move before that: -1 + (-1) = -2. With -1 per move, a "
        "higher value means a shorter way.",
        topic="values", level=1,
        diagram="""
room 1 ----> room 2 ----> dock
  -2           -1           0
"""),
    tf("The same state can have a high value under one policy and a low value under another.", True,
       "The value counts what happens afterwards.",
       "Next to the charger, a policy that plugs in earns a lot and one that drives off with an empty battery earns nothing. "
       "A value always belongs to a state and a policy together.",
       topic="values", level=1),
    fill("From state S the policy drives over a ramp. With probability 0.7 it reaches the shelf (+10, end), and with "
         "probability 0.3 it slips (-20, end). The value of S under this policy is ____ (a whole number).", "1",
         "Weigh each result by how often it happens.",
         "0.7 x 10 + 0.3 x (-20) = 7 - 6 = 1. No single run earns 1: the value is the average over many runs.",
         topic="values", level=2,
         diagram="""
        0.7    shelf  +10
  S ---<
        0.3    slip   -20
"""),
    out("""
value = {"ramp": 6, "stairs": 10, "lift": 8}     # of the next state
reward = {"ramp": 3, "stairs": -5, "lift": 0}    # for going there
best = max(value, key=lambda way: reward[way] + value[way])
print(best, reward[best] + value[best])
""",
        ["ramp 9", "stairs 10", "lift 8", "stairs 5"], 0,
        "Neither column decides alone.",
        "ramp 3 + 6 = 9, stairs -5 + 10 = 5, lift 0 + 8 = 8. The stairs lead to the best state, but getting there costs too "
        "much. A choice needs the reward now plus the value of where you land.",
        question="A robot chooses between three ways, without discounting. What does this print?",
        topic="values", level=2),
    fill("Each push at a jammed door costs 1 (a reward of -1) and opens it with probability 1/4. If it stays shut, the robot "
         "is in the same state again and pushes again. An open door ends the episode. There is no discounting. The value before the first push is minus "
         "____ (a whole number).", "4",
         "Let the value be V and write V using V itself.",
         "V = -1 + 3/4 x V, because after a failed push the robot is where it was. So V/4 = -1 and V = -4: on average four "
         "pushes are needed.",
         topic="values", level=3,
         diagram="""
     3/4 (still shut)
     +------+
     v      |
   [ door ]-+--- 1/4 ---> open, end
     push: -1
"""),
    out("""
v = [0, 0, 0, 0]          # state 3 is the goal; each move costs 1
for sweep in range(2):
    v = [-1 + v[s + 1] for s in range(3)] + [0]
print(v)
""",
        ["[-2, -2, -1, 0]", "[-3, -2, -1, 0]", "[-1, -1, -1, 0]", "[-2, -1, -1, 0]"], 0,
        "The right-hand side uses only the values of the sweep before.",
        "After sweep 1: [-1, -1, -1, 0]. After sweep 2: [-2, -2, -1, 0]. State 0 is three moves from the goal, and news "
        "travels one state per sweep, so it needs a third sweep to reach its true value of -3.",
        topic="values", level=3,
        diagram="""
state      0    1    2   goal
start      0    0    0    0
sweep 1   -1   -1   -1    0
sweep 2   -2   -2   -1    0
sweep 3   -3   -2   -1    0   (true values)
"""),
    mcq("A robot has a good estimate of the value of every state, but no model of what its actions do. Why is that not enough "
        "to choose an action?",
        ["It does not know which state each action leads to", "It does not know the rewards beyond the very next state",
         "State values hold only if nothing happens by chance", "State values hold only once all exploring has stopped"], 0,
        "Choosing the best neighbour state is one thing. Getting there is another.",
        "Knowing that the kitchen is a good place does not say which motor command takes you there. Values of state and "
        "action together, Q(s, a), avoid this: compare the entries of the present state and take the largest.",
        topic="values", level=3),
    mcq("The exact values of the policy 'always go left' are known. By these values, going right once in state S and then "
        "always left returns 7 on average, against 5 for left at once. What follows for a policy that goes right in S every time "
        "and left elsewhere?",
        ["It is at least as good from every state", "It is better in S, but worse in some others",
         "It is better only the first time it is in S", "Nothing, as its own values are not known"], 0,
        "What happens if the robot passes through S a second time, or comes to S from another state?",
        "If one swap helps once, it helps at every visit to S, and states that never reach S keep their value. This is the "
        "policy improvement step: evaluate a policy, switch to better actions, and repeat until nothing changes. With values "
        "that are only estimated, the promise does not hold.",
        topic="values", level=4),
    out("""
a = b = 0.0
for _ in range(100):          # repeat until the values settle
    a = 3 + 0.5 * b           # from A the robot goes to B, reward 3
    b = 0 + 0.5 * a           # from B it goes back to A, reward 0
print(round(a, 3), round(b, 3))
""",
        ["4.0 2.0", "3.0 1.5", "6.0 3.0", "3.0 0.0"], 0,
        "Once settled, both lines hold at the same time. Put the second into the first.",
        "Settled: a = 3 + 0.5 x (0.5 x a), so 0.75 x a = 3, a = 4 and b = 2. One pass gives 3 and 1.5, which leaves out all "
        "later rounds. B pays nothing itself, yet has value because it leads to A.",
        question="Two states lead to each other for ever, with a discount of 0.5. What does this print?",
        topic="values", level=3,
        diagram="""
        +3
   A ------> B
   ^         |
   +---------+
        0
"""),
    # ---- exploring ----
    mcq("A hospital robot knows that corridor A takes 10 minutes. It has never used corridor B. Which choice is exploring?",
        ["Taking corridor B once to see how long it takes", "Taking corridor A again, since it is known to work",
         "Waiting until corridor A is free, then taking it", "Taking no corridor until a person names the best"], 0,
        "Which choice brings knowledge that the robot does not have?",
        "Exploring gives up a sure result to learn something new. Corridor B may be slower today, but only a try can show "
        "whether it is better on all the days to come.",
        topic="exploring", level=1,
        analogy="Trying a new restaurant: dinner may be worse tonight, but you may find a better place for years."),
    tf("A robot has tried each of its three grips once, on a task where results vary from try to try. It can now safely use "
       "only the grip that did best.", False,
       "How sure can you be after flipping a coin once?",
       "One try mixes the quality of the grip with luck. A good grip may have failed once by chance and would never be tried "
       "again. Several tries of each are needed before the averages mean much.",
       topic="exploring", level=1),
    out("""
draws = [0.9, 0.05, 0.4, 0.02, 0.7]    # fixed "random" numbers
exploring = [d < 0.1 for d in draws]
print(exploring.count(True))
""",
        ["2", "3", "1", "5"], 0,
        "Compare each number with the exploration rate.",
        "The robot explores when the draw is below 0.1: that is 0.05 and 0.02. At the other three steps it takes the action it "
        "believes to be best.",
        question="At each step a robot explores with probability 0.1. What does this print?",
        topic="exploring", level=1),
    out("""
q = {"push": 10, "pull": 9}       # hopeful starting guesses
pays = {"push": 2, "pull": 5}     # what each really pays
picks = []
for _ in range(4):
    a = max(q, key=q.get)         # always the best guess
    picks.append(a)
    q[a] = pays[a]
print(picks.count("pull"))
""",
        ["3", "0", "4", "2"], 0,
        "Write down both guesses after each try.",
        "push looks best (10), but pays 2. Then pull looks best (9) and pays 5. From then on 5 beats 2, so pull is chosen again "
        "and again: 3 times. Hopeful guesses make even a greedy robot try everything, as each action must first disappoint.",
        topic="exploring", level=2,
        diagram="""
try   guess push   guess pull   pick
 1        10           9        push
 2         2           9        pull
 3         2           5        pull
 4         2           5        pull
"""),
    mcq("Many robots explore a lot at the start of training and only a little later on. What is the reason?",
        ["Early estimates are poor, and later they can be used", "Early rewards are larger, and later they fade away",
         "Early episodes are longer, and later they are cut short", "Early actions are safer, and later they do more harm"], 0,
        "What does the robot know on the first day, and what after a month?",
        "At the start there is little knowledge to exploit, so trying things costs little and teaches much. Later a random "
        "action mostly replaces a good one. If the world can change, some exploring should stay.",
        topic="exploring", level=2,
        diagram="""
exploration rate
1.0 |*
    |  *
    |     *
    |         *  *
    |                 *  *  *  *
0.0 +----------------------------> training
"""),
    mcq("An arm gets a command 100 times per second. To explore, a small random push is added each time. Each push is drawn "
        "afresh, whatever the last one was, and the pushes average zero. The arm only trembles around its usual path. Why?",
        ["The pushes mostly cancel before they move the arm far", "The pushes add up until the arm hits its hard limits",
         "The pushes are learned, so the arm corrects for them", "The pushes come too seldom to have an effect on the arm"], 0,
        "What is the sum of many small pushes to both sides?",
        "A hundred independent pushes of equal size leave a surplus of only about 8 to one side, on average. Keeping one random "
        "push for a while, or changing it smoothly, carries the arm to new places.",
        topic="exploring", level=3),
    out("""
from math import sqrt
mean = {"grip A": 5.0, "grip B": 4.0}
tries = {"grip A": 100, "grip B": 4}
score = {g: mean[g] + 4 / sqrt(tries[g]) for g in mean}
best = max(score, key=score.get)
print(best, round(score[best], 1))
""",
        ["grip B 6.0", "grip A 5.4", "grip A 5.0", "grip B 5.0"], 0,
        "The second part of the score is large when a grip has seldom been tried.",
        "Grip A: 5 + 4/10 = 5.4. Grip B: 4 + 4/2 = 6.0. B looks worse on average, but after 4 tries that average is uncertain. "
        "Such a bonus sends exploration where little is known, and it shrinks as tries add up.",
        topic="exploring", level=3),
    fill("The best of three actions pays 10, the other two pay 4 each. A robot that knows this still picks one of the three at "
         "random on 30% of its steps, each equally likely, and the best one otherwise. Over 1,000 steps this costs it ____ "
         "points on average, compared with always taking the best (a whole number).", "1200",
         "Some random picks land on the best action by chance.",
         "300 random steps, of which two thirds, 200, hit a worse action. Each loses 6 points: 200 x 6 = 1200. With a fixed "
         "exploration rate the loss goes on for ever, however good the knowledge.",
         topic="exploring", level=3),
    mcq("A robot is paid only after 20 right choices in a row, each between two options. A wrong choice ends the episode. It "
        "practises in a simulator, explores at random and has never been paid. What helps most?",
        ["Start episodes near the goal, then further back", "Raise the learning rate, so it learns more per try",
         "Make the final reward larger, so it stands out", "Raise the discount, so the goal counts earlier on"], 0,
        "How often does random choice reach the reward at all?",
        "By chance the goal is reached once in 2^20, about a million episodes. A larger reward, rate or discount changes "
        "nothing as long as the reward is never seen. Starting one step from the goal, then two, makes it easy to find.",
        topic="exploring", level=4,
        diagram="""
start --o--o--o-- ... --o--o--o--> +1
  chance from here: 1 in 1,048,576
                        chance from here: 1 in 8
"""),
    # ---- q-learning ----
    mcq("Q-learning keeps a table with one number for each pair of a state and an action. What does the number for 'at the "
        "door, push' estimate?",
        ["The return after pushing at the door", "The chance that the robot pushes there",
         "The reward of the last push at the door", "The number of pushes made at the door"], 0,
        "The robot will compare these numbers to decide what to do.",
        "The entry stands for the reward of the push plus all that follows, discounted, when the best known actions are taken "
        "afterwards. That is why the action with the largest entry is the one to take.",
        topic="q-learning", level=1),
    out("""
q = {"hall": {"left": 1, "right": 6},
     "ramp": {"left": 7, "right": 2}}
for state in ("hall", "ramp"):
    print(max(q[state], key=q[state].get))
""",
        ["right\nleft", "left\nright", "left\nleft", "right\nright"], 0,
        "Look at one row at a time.",
        "In the hall 6 beats 1, so right. On the ramp 7 beats 2, so left. The best action belongs to a state; there is no "
        "action that is best everywhere.",
        question="A robot takes the action with the largest entry of its state. What does this print?",
        topic="q-learning", level=1,
        diagram="""
         left   right
hall      1      [6]
ramp     [7]      2
"""),
    fill("A table entry is 4. The action ends the episode with a reward of 10, so the target is simply 10. The rule is: new = "
         "old + learning rate x (target - old). With a learning rate of 0.5 the new entry is ____ (a whole number).", "7",
         "First find how far the old entry is from the target.",
         "The gap is 10 - 4 = 6. Half of it is 3, and 4 + 3 = 7. The entry moves halfway to the target, so one lucky episode "
         "cannot overturn everything.",
         topic="q-learning", level=1,
         analogy="Like a running rating of a driver: one new trip shifts the score, but does not replace it."),
    out("""
q = {"hall": {"go": 2.0},
     "door": {"push": 10.0, "wait": 4.0}}
reward, rate, discount = -1, 0.25, 0.9
# in the hall the robot took "go" and came to the door
target = reward + discount * max(q["door"].values())
q["hall"]["go"] += rate * (target - q["hall"]["go"])
print(q["hall"]["go"])
""",
        ["3.5", "8.0", "4.0", "2.15"], 0,
        "Find the target first. Which entry of the door counts?",
        "Target = -1 + 0.9 x 10 = 8. New = 2 + 0.25 x (8 - 2) = 3.5. The number 8.0 is the target itself, 4.0 forgets to "
        "subtract the old entry, and 2.15 uses 'wait' in place of the best action.",
        topic="q-learning", level=2,
        diagram="""
old 2.0 ----- 3.5 ----------------- 8.0 target
        25% of the way
"""),
    tf("With a learning rate of 1, a Q-learning update replaces the old entry by the target, with no "
       "averaging of the two.", True,
       "Put 1 into: new = old + rate x (target - old).",
       "old + 1 x (target - old) = target. In a world with luck the entry then jumps with every new result. A smaller rate "
       "averages over many results.",
       topic="q-learning", level=2),
    fill("Rule: new = old + rate x (reward + discount x best next - old). Here old = 10, reward = 0, best next = 10, "
         "discount = 0.8 and rate = 0.5. The new entry is ____ (a whole number).", "9",
         "The target may lie below the old entry.",
         "Target = 0 + 0.8 x 10 = 8. New = 10 + 0.5 x (8 - 10) = 9. The entry falls although nothing bad happened: with "
         "discounting, being one step before a 10 is worth only 8.",
         topic="q-learning", level=2),
    out("""
q = [0.0, 0.0, 0.0]            # three states in a row, one action each
for episode in range(2):
    for s in range(3):
        reward = 8 if s == 2 else 0       # paid at the last step
        nxt = q[s + 1] if s < 2 else 0
        q[s] = reward + 0.5 * nxt         # learning rate 1
print(q)
""",
        ["[0.0, 4.0, 8.0]", "[2.0, 4.0, 8.0]", "[0.0, 0.0, 8.0]", "[0.0, 4.0, 12.0]"], 0,
        "At each step, was the next entry already changed or not?",
        "Episode 1 changes only the last entry, since the others look at zeros: [0, 0, 8]. In episode 2 the first state still "
        "sees 0, then the second sees 8 and becomes 4. The reward moves back one state per episode; the first gets its 2.0 in "
        "episode 3.",
        topic="q-learning", level=3,
        diagram="""
             q[0]  q[1]  q[2]
episode 1     0     0     8
episode 2     0     4     8
episode 3     2     4     8
"""),
    mcq("While it learns, a robot takes a random action on 1 step in 5. Q-learning still uses the best next entry in its "
        "target, not the entry of the action taken next. What do the entries then estimate?",
        ["Returns of a robot that always takes its best action", "Returns of a robot that goes on taking random actions",
         "Returns averaged over all actions with equal weight", "Returns of the first action alone, without what follows"], 0,
        "The target describes the behaviour that is being judged.",
        "The robot behaves in one way and learns about another: it explores, but its table describes the greedy policy. That is "
        "called off-policy learning. Beside a cliff the table can therefore favour the short path along the edge, although a robot that "
        "still takes random steps often falls there.",
        topic="q-learning", level=3),
    out("""
rewards = [2] * 6 + [10] * 2       # the floor was changed after 6 tries
q = 2.0
for r in rewards:
    q += 0.5 * (r - q)             # fixed learning rate
print(q, sum(rewards) / len(rewards))
""",
        ["8.0 4.0", "4.0 8.0", "10.0 4.0", "6.0 4.0"], 0,
        "For six tries nothing changes. Then follow q twice.",
        "q stays at 2, then goes to 6 and to 8. The plain average is (12 + 20) / 8 = 4. A fixed rate gives recent results more "
        "weight, so it follows a changed world; the average gives the oldest result as much say as the newest.",
        topic="q-learning", level=3),
    mcq("From the start, a robot goes to the door (reward 0), and from the door to the goal (reward 18), which ends the episode. "
        "The next episode begins at the start. The discount is 0.5. After long training the best entries have settled at 12 for "
        "the start and 24 for the door. What is wrong?",
        ["The door's update adds the discounted entry of the start", "The learning rate is so high that the entries overshoot",
         "The robot explores too little to find the true returns", "The reward for the goal is added again in every episode"], 0,
        "What should the door be worth if nothing can be earned after the goal?",
        "The entries should be 18 for the door and 9 for the start. But 18 + 0.5 x 12 = 24 and 0.5 x 24 = 12: the code treats the "
        "next start as if the last action had led there. At a true end the target is the reward alone, so programs store a "
        "flag that says whether the episode is over.",
        topic="q-learning", level=4,
        diagram="""
right:  start 9 ---> door 18 ---> goal, end
wrong:  start 12 --> door 24 ---> goal
          ^                         |
          +---- "next state" -------+
"""),
    out("""
# two noisy estimates in each of four states; the true value is always 0
noisy = [[1, -1], [-2, 2], [3, -3], [-1, 1]]
average_entry = sum(a + b for a, b in noisy) / 8
average_best = sum(max(row) for row in noisy) / 4
print(average_entry, average_best)
""",
        ["0.0 1.75", "0.0 0.0", "1.75 1.75", "0.0 3.0"], 0,
        "First all eight numbers, then the larger one of each pair.",
        "The errors cancel: the average is 0. But the larger numbers are 1, 2, 3 and 1, with an average of 1.75. Taking the "
        "maximum picks out lucky errors, so targets built on it tend to be too high. A common cure uses two estimates: one "
        "chooses the action, the other gives its value.",
        topic="q-learning", level=4,
        analogy="Buy from the lowest of ten bidders and you often get the one who made a mistake in the sum."),
    # ---- policy-gradients ----
    mcq("A policy gives every action a probability. A policy gradient method runs an episode that goes better than usual. "
        "What does it change?",
        ["The actions taken in it become a little more likely", "The rewards given in it are made a little larger",
         "The actions left out of it become more likely", "The states met in it are removed from training"], 0,
        "It adjusts the thing that chooses.",
        "The method turns the policy directly: more of what came before a good return, less of what came before a poor one. "
        "The changes are small, because one good episode may have been luck.",
        topic="policy-gradients", level=1,
        analogy="A cook who gets praise for a dish serves it a bit more often, without knowing which spice did it."),
    out("""
weight = {"left": 7, "right": 3}
weight["left"] += 10                  # left worked well
total = sum(weight.values())
print(weight["right"] / total)
""",
        ["0.15", "0.3", "0.85", "0.65"], 0,
        "Add up both weights after the change.",
        "3 / (17 + 3) = 0.15, down from 3 / 10 = 0.3. Nobody touched 'right', but probabilities add up to 1, so making one "
        "action more likely makes the others less likely.",
        question="A policy picks each action with probability weight / total. What does this print?",
        topic="policy-gradients", level=1),
    out("""
returns = [8, 2, 5]                  # three episodes
usual = sum(returns) / 3
print([g - usual for g in returns])
""",
        ["[3.0, -3.0, 0.0]", "[8.0, 2.0, 5.0]", "[-3.0, 3.0, 0.0]", "[6.0, 0.0, 3.0]"], 0,
        "What is an average episode worth here?",
        "The average is 5. The first episode was 3 better, so its actions are made more likely; the second was 3 worse, so its "
        "actions are made less likely; the third was as expected and changes nothing.",
        topic="policy-gradients", level=2),
    mcq("Every episode of a task returns between 90 and 110. Each action is pushed up in proportion to its episode's return. "
        "Why does it help to subtract the average return, about 100, first?",
        ["Otherwise poor episodes push up their own actions as well", "Otherwise the pushes point the wrong way on average",
         "Otherwise the best episode is counted more than one time", "Otherwise the policy can no longer draw a rare action"], 0,
        "What push does an episode with a return of 90 give?",
        "A push of 90 for a poor episode and 110 for a good one differ by little, so the useful signal drowns. After the "
        "subtraction they are -10 and +10. Subtracting a number that does not depend on the sampled actions leaves the average "
        "push as it was. An average over the same few episodes only makes it slightly smaller, a small price for less noise.",
        topic="policy-gradients", level=2,
        diagram="""
return            90      100      110
push, raw        +90     +100     +110
push, minus 100  -10        0      +10
"""),
    tf("A policy gradient method can control a motor whose command may be any number in a range: the policy gives the centre "
       "and the width of a bell curve, and the command is drawn from it.", True,
       "Does the method need a list of all actions?",
       "Learning moves the centre towards commands that worked well. A table with one column per action cannot do this unless "
       "the range is first cut into steps.",
       topic="policy-gradients", level=2),
    mcq("The same policy is used for two batches of 10 episodes. The two policy gradient estimates point in quite different "
        "directions. What is the most likely reason?",
        ["Few episodes, and each return mixes many chance events", "Few actions, and each of them always gets the same reward",
         "The policy forgot the first batch when the second began", "The learning rate differed between those two batches"], 0,
        "Nothing about the policy changed. What did?",
        "An estimate is an average over sampled episodes. Which actions were drawn, how the floor behaved and who walked by "
        "all enter the return, and ten episodes do not average that out. Larger batches give steadier directions.",
        topic="policy-gradients", level=3),
    out("""
from math import exp
def p_left(s):
    return 1 / (1 + exp(-s))        # 0.5 when s is 0
s = 0.0
for action, better_by in [("left", -2), ("right", 3)]:
    p = p_left(s)
    s += better_by * ((1 - p) if action == "left" else -p)
    print(p_left(s) < 0.5)
""",
        ["True\nTrue", "False\nTrue", "True\nFalse", "False\nFalse"], 0,
        "Follow only the sign of the change in s.",
        "First, left did worse than usual: -2 x 0.5 = -1, so s falls and left becomes less likely. Then right did better than "
        "usual: s changes by 3 x (-p), falls again, and left becomes less likely still. Both results speak against left.",
        question="A policy with two actions is updated twice. The score s sets the probability of left. What does this print?",
        topic="policy-gradients", level=3),
    fill("The typical error of an average falls with the square root of the number of episodes. A gradient estimated from 25 "
         "episodes has a typical error of 0.4. For an error of 0.1 you need about ____ episodes (a whole number).", "400",
         "By what factor must the error shrink? Square it.",
         "The error must fall to a quarter, so 4 x 4 = 16 times as many episodes: 16 x 25 = 400. This is why these methods "
         "need so much data, and why any trick that lowers the noise is worth a lot.",
         topic="policy-gradients", level=3),
    mcq("A robot walks fairly well. One very large update breaks its policy: it now falls at once. Training goes on, but the "
        "walk does not come back. Why does learning from a fixed, labelled data set suffer less from a bad step?",
        ["Fixed data stays good, while a broken policy gathers bad data", "Fixed data has no noise, so no update on it can be too large",
         "Labelled data needs no learning rate, so all steps are small", "Labelled data grows with training, so errors are averaged out"], 0,
        "Where does the next batch come from in each case?",
        "A classifier sees the same good examples after a bad step and can recover. This robot only sees what its present "
        "policy does: falls, with nothing better to imitate. Hence many methods limit how far one update may move the policy.",
        topic="policy-gradients", level=4,
        diagram="""
labelled data:  data ----> model        (data unaffected)

this robot:     policy ---> episodes
                  ^            |
                  +-- update --+        (bad in, bad out)
"""),
    mcq("Each action is weighted by the return of its whole episode, including rewards that came before the action. What "
        "happens if you count only the rewards that came after it?",
        ["The noise usually falls, and the average push stays right", "The noise usually falls, but the average push is now wrong",
         "The noise usually rises, but the average push is now right", "The noise stays the same, as earlier rewards cancel exactly"], 0,
        "Can an action change a reward that has already been paid?",
        "Earlier rewards do not depend on the action, so on average they add nothing to its push. What they usually "
        "add is scatter. In a single episode they do not cancel, only on average over many.",
        topic="policy-gradients", level=4),
    # ---- rewards ----
    mcq("A robot vacuum is paid +1 each time it sucks up some dirt. Which behaviour would earn it the most without giving "
        "the owner a cleaner floor?",
        ["Tipping out its dirt and sucking it up again", "Cleaning the dirtiest of all the rooms first",
         "Going back to its dock as soon as it is full", "Going twice over each spot that is very dirty"], 0,
        "Look for a way to be paid for the same dirt more than once.",
        "The payment is for the act of sucking up, not for a clean floor. Dropping and collecting the same dirt pays for ever. "
        "Paying for how clean the floor is at the end closes this loophole.",
        topic="rewards", level=1,
        analogy="Pay programmers per bug fixed, and some will find it worth their while to write bugs."),
    tf("If a robot collects a high reward by a trick that its designers did not want, there must be an error in the learning "
       "program.", False,
       "What was the program told to do?",
       "The program did its job: it found a way to a high reward. The fault lies in the reward, which paid for something other "
       "than the real aim. The repair is to change the reward or the rules of the task.",
       topic="rewards", level=1),
    out("""
places = [0, 1, 2, 1, 2, 1, 2]     # the goal is at 5
paid = 0
for before, after in zip(places, places[1:]):
    paid += max(0, after - before)
print(paid, places[-1])
""",
        ["4 2", "2 2", "6 2", "4 5"], 0,
        "What does a step backwards cost?",
        "The forward steps are 0-1, 1-2, 1-2 and 1-2, so 4 points, though the robot is only at place 2. Stepping back is free, so "
        "swaying to and fro pays without end. Charging for each step back would leave exactly 2.",
        question="A robot is paid for every step towards the goal. What does this print?",
        topic="rewards", level=2,
        diagram="""
place  0 -> 1 -> 2 -> 1 -> 2 -> 1 -> 2        goal 5
paid     +1   +1    0   +1    0   +1   = 4
"""),
    fill("Reward: +100 for a delivery, -1 per second, -50 for a collision, after which the robot simply drives on. The fast "
         "way takes 20 seconds and has a 40% chance of one collision. The slow way takes 30 seconds without any. On average "
         "the slow way earns ____ points more (a whole number).", "10",
         "Work out the average reward of each way.",
         "Fast: 100 - 20 - 0.4 x 50 = 60. Slow: 100 - 30 = 70. With a penalty of only 20 the fast way would win, 72 to 70: the "
         "weights decide how much risk the robot accepts.",
         topic="rewards", level=2),
    mcq("An arm is rewarded only when it lifts a cup. It moves at random at first, and in a week it has not lifted one. "
        "Which change is most likely to get learning started?",
        ["Also pay a little when the gripper gets closer to the cup", "Also pay a little for every movement, wherever it leads",
         "Also charge a little whenever the arm fails to lift a cup", "Pay ten times as much for lifting, and nothing else"], 0,
        "The arm needs a signal that differs between its random movements.",
        "Coming closer happens often even at random, so there is something to learn from. Equal pay or an equal charge for "
        "everything says nothing about direction, and a bigger prize that is never won teaches nothing. Check afterwards that "
        "the arm does not just hover near the cup.",
        topic="rewards", level=2,
        analogy="The children's game of 'warmer, colder' against being told only at the end whether you found it."),
    mcq("A robot gets +10 per delivery and nothing for time. The team changes the collision penalty from -20 to -1,000. The "
        "robot now stands in a doorway all day. What is the best explanation?",
        ["Any trip risks the penalty, and standing still earns 0", "A large penalty makes the robot forget where the goal is",
         "The penalty is also charged while the robot is waiting", "Collisions became more likely once they cost much more"], 0,
        "Work out the average reward of a trip with, say, a 2% risk.",
        "With a 2% risk a trip is worth about 10 - 20 = -10, less than 0 for doing nothing. The robot is right, given this "
        "reward. Lower the risk by a slower speed or a limit on commands, or charge for waiting, and choose the weights so "
        "that a careful trip pays.",
        topic="rewards", level=3),
    out("""
near = {"far": 0, "middle": 3, "close": 7}     # a score per place

def bonus(path):
    return sum(near[b] - near[a] for a, b in zip(path, path[1:]))

print(bonus(["far", "middle", "close"]))
print(bonus(["far", "middle", "far", "middle", "close"]))
""",
        ["7\n7", "7\n10", "7\n13", "10\n20"], 0,
        "What does going back from the middle to far do to the sum?",
        "Direct: 3 + 4 = 7. With the detour: 3 - 3 + 3 + 4 = 7. Because going back takes away what going forward gave, only the "
        "start and the end matter, and walking in circles earns nothing. A bonus of this form helps without opening a loop.",
        question="A robot is paid a bonus for each move, with no discounting. What does this print?",
        topic="rewards", level=3,
        diagram="""
far --+3--> middle --+4--> close        3 + 4         = 7
far --+3--> middle --(-3)--> far
    --+3--> middle --+4--> close        3 - 3 + 3 + 4 = 7
"""),
    mcq("A grasp counts as a success as soon as a camera above sees the gripper covering the object. The success rate climbs to "
        "96%, but few objects are lifted: the gripper just hovers between camera and object. Which repair is hardest to fool?",
        ["Also check that the arm carries the object's weight", "Also charge the arm for every second that it hovers",
         "Let people judge success from the same camera images", "Train a network to spot true grasps on these images"], 0,
        "Which check depends on something that hovering cannot produce?",
        "People and networks that look from the same place are blocked by the same gripper. Charging for hovering blocks one form "
        "of the trick: a short stop over the object still counts. Weight on the arm is a second, independent sign that comes "
        "with a real lift.",
        topic="rewards", level=4),
    # ---- samples ----
    mcq("Learning by trial can take a million tries. Why do teams often do most of these tries in a simulator, a program that "
        "imitates the robot and its surroundings?",
        ["Tries there run faster than real time and break nothing", "Tries there show exactly what the real robot would do",
         "Tries there need no reward, as the program knows the best", "Tries there always teach more than the same tries for real"], 0,
        "Think of the time a real arm needs, and of its gears.",
        "A program can run many tries per second, on many computers, and a crash costs nothing. It is not an exact copy of the "
        "world, so a real try carries information that a simulated one may lack.",
        topic="samples", level=1),
    fill("A real arm needs 36,000 tries to learn a grasp, and one try takes 10 seconds. If it works without a break, this "
         "takes ____ hours (a whole number).", "100",
         "First the seconds, then 3,600 seconds per hour.",
         "36,000 x 10 = 360,000 seconds, and 360,000 / 3,600 = 100 hours. That is more than four days and nights, without "
         "counting resets, repairs or a change of plan that starts it all again.",
         topic="samples", level=1),
    tf("In a simulator, somebody has to put the robot back in its starting place by hand before each new try.",
       False,
       "What is a robot's position inside a program?",
       "In a program the position is a few numbers, so a reset is instant, and it can start from any state you like, even in "
       "mid-fall. On a real robot, resets are often a large part of the work.",
       topic="samples", level=1),
    out("""
tries = 900_000
seconds_per_try = 4        # on the real robot
copies = 100               # simulated robots side by side
faster = 10                # each runs 10 times real time
seconds = tries * seconds_per_try / (copies * faster)
print(seconds / 3600)
""",
        ["1.0", "10.0", "100.0", "0.1"], 0,
        "How many seconds of practice are done in one second?",
        "3,600,000 seconds of practice, done 100 x 10 = 1,000 times as fast, take 3,600 seconds, or 1.0 hour. Leaving out the "
        "speed gives 10, leaving out the copies gives 100. On one real robot it would be 1,000 hours.",
        topic="samples", level=2),
    mcq("A robot stores every step it makes: state, action, reward and next state. During training it draws old steps from "
        "this store many times over. What is the main gain?",
        ["Each costly real step can teach more than once", "Each stored step gets a larger reward every time",
         "The robot no longer needs to explore the world", "The robot can forget the steps that went badly"], 0,
        "Which is dearer here: moving the robot or computing?",
        "An update changes an entry only part of the way, and the values it builds on improve later, so an old step can teach "
        "something new. Drawing steps at random also mixes different situations. It does not replace exploring: what was never "
        "tried is not in the store.",
        topic="samples", level=2,
        analogy="Watching the recording of one match several times, and noticing something new each time."),
    mcq("From one hour of driving, a robot learns a model that predicts its next state. It then practises inside this model "
        "for long imagined drives. The policy is brilliant there and poor on the road. What is the most likely cause?",
        ["Small model errors add up, and the policy exploits them", "Imagined drives are too short to find any good policy",
         "The model is too exact, so the policy learns no variety", "A learned model cannot say anything about a next state"], 0,
        "Each imagined step starts from the last imagined step.",
        "After many steps the imagined place is far from where the robot would really be, and a policy that searches for reward "
        "finds the spots where the model is wrong in its favour. Short imagined runs that start from real states limit both.",
        topic="samples", level=3),
    out("""
speed_error = place_error = 0
errors = []
for step in range(4):
    speed_error += 1            # the model adds 1 too much speed
    place_error += speed_error  # and the wrong speed moves it
    errors.append(place_error)
print(errors)
""",
        ["[1, 3, 6, 10]", "[1, 2, 3, 4]", "[1, 1, 1, 1]", "[0, 1, 3, 6]"], 0,
        "The error in speed grows as well.",
        "The speed is wrong by 1, 2, 3, 4, and the place collects these: 1, 3, 6, 10. The same small mistake at every step does "
        "not stay small. This is why long predictions with a learned model drift away.",
        question="A model of a robot is wrong by a little at each step. What does this print?",
        topic="samples", level=3,
        diagram="""
error in place
10 |            *
 6 |         *
 3 |      *
 1 |   *
   +---1--2--3--4--> step
"""),
    fill("Method A learns a task in 1,000,000 steps and needs almost no computing. Method B needs only 10,000 steps, but the robot "
         "waits 0.99 seconds after each one while B computes. Both take the same total time if moving one step takes ____ "
         "milliseconds (a whole number).", "10",
         "Call the time of one step t and write down both totals.",
         "1,000,000 x t = 10,000 x (t + 0.99), so 100 x t = t + 0.99 and t = 0.01 seconds, or 10 ms. In a simulator with faster steps "
         "A finishes first; on a real robot with slower steps B does. The best method depends on the price of a step.",
         topic="samples", level=4,
         diagram="""
time per step     A              B
    1 ms       1,000 s         9,910 s     A first
   10 ms      10,000 s        10,000 s     equal
  100 ms     100,000 s        10,900 s     B first
"""),
    # ---- reality-gap ----
    mcq("A four-legged robot trots without a fault in the simulator. With the same policy it stumbles on a real carpet. What "
        "should you suspect first?",
        ["The real ground and motors differ from the simulated ones", "The policy loses its training when moved to a new machine",
         "The simulator ran faster, so the policy had no time to learn", "The real robot has no reward, so it has no reason to walk"], 0,
        "The policy is the same. What is not?",
        "The policy fits the friction, springiness and reaction times it met in training. A carpet gives way and motors lag, so "
        "the same commands lead to other motions. This loss is called the reality gap. A trained policy needs no reward to run.",
        topic="reality-gap", level=1,
        analogy="Code that passes on your laptop and fails in production, where the network is slow and the data is messy."),
    tf("Domain randomisation means that things such as friction, mass and lighting are changed at random between the episodes "
       "in a simulator.", True,
       "What would stop a policy from relying on one exact floor?",
       "The policy meets many slightly different worlds and has to find a behaviour that works in all of them. The real world "
       "is then, one hopes, just one more variation.",
       topic="reality-gap", level=1),
    mcq("Policy A is trained with a floor friction of exactly 0.6. Policy B is trained with values from 0.4 to 0.9. The real "
        "friction is unknown, but surely between 0.45 and 0.85. Why is B the safer choice?",
        ["B had to work on the whole range that the real floor may have", "B has learned the real friction, as it saw the right value once",
         "B scores higher than A in a simulator with a friction of 0.6", "B needs fewer training episodes, since it sees more floors"], 0,
        "For which floors was each policy ever tested?",
        "A may depend on 0.6 and slip at 0.5. B is often a little worse than A at exactly 0.6, and it usually needs more "
        "training. That is the price for a behaviour that does not depend on one number nobody knows.",
        topic="reality-gap", level=2),
    out("""
works = {"fixed": (0.58, 0.62), "varied": (0.40, 0.90)}
real_floors = [0.45, 0.60, 0.70, 0.95]      # friction
for name, (low, high) in works.items():
    print(name, sum(low <= f <= high for f in real_floors))
""",
        ["fixed 1\nvaried 3", "fixed 1\nvaried 4", "fixed 0\nvaried 3", "fixed 3\nvaried 1"], 0,
        "Check each floor against both ranges.",
        "The fixed policy handles only 0.60. The varied one handles 0.45, 0.60 and 0.70, but not 0.95, which lies outside its "
        "range. Randomising helps with worlds like those it covers and promises nothing beyond them.",
        question="Two policies work in the given range of friction. What does this print?",
        topic="reality-gap", level=2,
        diagram="""
friction  0.4   0.5   0.6   0.7   0.8   0.9   1.0
fixed                 [=]
varied    [=============================]
floors       *         *     *                *
"""),
    fill("In the simulator a policy succeeds in 96 of 100 tries. On the real robot it succeeds in 36 of 50. The success rate "
         "drops by ____ percentage points (a whole number).", "24",
         "Turn both results into percentages first.",
         "96% against 36/50 = 72%, a drop of 24 points. Only the test on the robot could show it. With 50 tries the 72% is "
         "itself uncertain by several points, so do not read too much into small differences.",
         topic="reality-gap", level=2),
    mcq("A team widens the range of the robot's simulated weight from plus or minus 20% to anything between a tenth and ten "
        "times the true weight. The new policy moves slowly and timidly at every weight. What is the "
        "most likely reason?",
        ["One policy must suit all these robots, so it plays safe", "The heavy robots use up the training time of the light ones",
         "Random values add noise to the reward, which hides the goal", "A wide range makes the simulator run slower than real time"], 0,
        "What would you do if you had to lift a box that weighs either 1 kg or 100 kg?",
        "A quick move that suits a light robot fails with a heavy one, and the policy cannot see which it is. So it tends to "
        "choose what does tolerably well with all of them. Keep the range near what is plausible, or give the policy a way to find out.",
        topic="reality-gap", level=3),
    tf("Making the simulated camera images look like photographs also removes errors that come from simulated motors reacting "
       "faster than the real ones.", False,
       "Which part of the simulator does each problem belong to?",
       "Looks and motion are separate parts of the gap. A picture may be perfect while the arm still arrives late. Find out "
       "which part is wrong before you spend effort on it.",
       topic="reality-gap", level=3),
    out("""
real = [4, 6, 8]                  # speed after 1, 2, 3 s
simulated = {0.2: [5, 9, 12],     # friction: speeds
             0.5: [4, 7, 9],
             0.8: [3, 5, 6]}
def miss(friction):
    return sum(abs(r - s) for r, s in zip(real, simulated[friction]))
best = min(simulated, key=miss)
print(best, miss(best))
""",
        ["0.5 2", "0.2 8", "0.8 4", "0.5 0"], 0,
        "Add up the differences for each friction.",
        "0.2 misses by 1 + 3 + 4 = 8, 0.5 by 0 + 1 + 1 = 2, and 0.8 by 1 + 1 + 2 = 4. Friction 0.5 imitates the robot best. "
        "Fitting the simulator to measurements comes first; randomising around the fitted value covers what is still uncertain.",
        question="A simulator is run with three values of friction and compared with the real robot. What does this print?",
        topic="reality-gap", level=3),
    mcq("You replay the motor commands logged on a real arm in the simulator. At slow and at fast speeds, the simulated arm "
        "makes each move about 0.2 seconds earlier than the real one, and is otherwise the same. What do you change first?",
        ["Add the missing delay to the simulated motors", "Raise the mass of the simulated arm by a fifth",
         "Raise the friction in the simulated joints", "Lower the top force of the simulated motors"], 0,
        "What would each change do to the shape of a slow move and of a fast one?",
        "The real motion has the same shape, only later, whatever the speed: a pure delay. More mass, more friction or less force "
        "would change the shape, and by different amounts for slow and fast moves. Replaying commands separates errors in the "
        "simulator from errors in the policy.",
        topic="reality-gap", level=4,
        diagram="""
position
 |        ____ simulated
 |      /   ____ real
 |     /   /
 |    /   /
 |___/___/
 +------------> time
     |<->| 0.2 s at every speed
"""),
    mcq("An arm is trained with a payload of random weight. The weight is not measured. A policy that sees the last ten "
        "commands and movements beats one that sees only the present state. What does the history give it?",
        ["Signs of the weight, from how the arm answered commands", "More random data, so that the weights are averaged out",
         "A longer episode, so that more rewards can be collected", "A copy of the reward, so that it can correct its action"], 0,
        "What do you notice when you lift a closed box?",
        "The same command moves a light load more than a heavy one. From recent commands and their effects the policy can work "
        "out what it holds and adapt within moments. Such a policy need not play safe for all weights at once.",
        topic="reality-gap", level=4,
        analogy="You learn how heavy a suitcase is in the first moment of lifting it, and adjust your pull."),
    # ---- safe-or-not ----
    out("""
limit = 0.5                        # m/s
for wanted in [0.3, 2.0, -0.9]:    # from the policy
    print(max(-limit, min(limit, wanted)))
""",
        ["0.3\n0.5\n-0.5", "0.3\n2.0\n-0.9", "0.5\n0.5\n-0.5", "0.3\n0.5\n0.5"], 0,
        "Go through the numbers one by one, and mind the sign.",
        "0.3 is within the limit and passes. 2.0 is cut to 0.5 and -0.9 to -0.5. The policy may ask for anything while it "
        "explores; the motors never get more than the limit.",
        question="Every command of a learning robot passes a speed limit. What does this print?",
        topic="safe-or-not", level=1),
    mcq("A drone learns to fly indoors by trying things out. Which of these is a safe fallback?",
        ["A tested hover controller that takes over near a wall", "A larger reward for every flight that ends without a hit",
         "A second learner that copies what the first one is doing", "A longer training run with more random moves near walls"], 0,
        "A fallback acts at the moment of danger and does not depend on what was learned.",
        "The hover controller is simple and tested, and it steps in while the danger can still be avoided. A reward changes "
        "later behaviour, not this flight. Another learner can be wrong in the same way.",
        topic="safe-or-not", level=1,
        analogy="A driving teacher with a second brake pedal: the learner drives, until it matters.",
        diagram="""
            far from the wall:  learner ----+
sensors --> check                           +--> motors
            near the wall:  hover control --+
"""),
    tf("A simple controller that takes an hour to tune already does a task well enough. A learned policy should still replace "
       "it, since learning from data always gives a better result.", False,
       "What would be gained, and what would it cost?",
       "Learning can come out worse, and it needs tries, a reward, a simulator and tests. If the need is met by something "
       "simple that people understand, the extra effort and risk buy nothing.",
       topic="safe-or-not", level=1),
    mcq("A crash gives a reward of -100. A teammate says this protects the robot while it learns. What is wrong with that?",
        ["It has to crash before the penalty can teach it anything", "It ignores penalties, since only rewards above zero count",
         "It will crash more often, since a penalty invites exploring", "It learns from the penalty only if the crash is on purpose"], 0,
        "When does the robot first find out about the -100?",
        "A penalty is information that comes after the damage, and usually it takes several crashes before the values change "
        "enough. Limits, fallbacks and practice in a simulator prevent the crash itself.",
        topic="safe-or-not", level=2),
    mcq("Which of these jobs is the best candidate for a classic controller, with no learning at all?",
        ["Holding a motor at a set speed under a known, steady load", "Folding a heap of mixed clothes seen through one camera",
         "Walking over loose rubble that shifts under every footstep", "Picking objects never seen before out of an untidy bin"], 0,
        "Where can you write down in a few lines how the thing behaves?",
        "A motor with a known load follows a simple law, so a feedback controller does the job, and its behaviour can be "
        "checked. Cloth, rubble and unknown objects are hard to describe by formulas, and there learning may earn its cost.",
        topic="safe-or-not", level=2),
    tf("The speed and force limits of a learning robot are best enforced by a separate part that comes after the learned "
       "policy, so that they hold whatever the policy asks for.", True,
       "What if the policy meets a situation it has never seen?",
       "A learned policy can give odd commands in new situations, just when a limit is needed. A small separate check does not "
       "change with training, and it can be tested by itself.",
       topic="safe-or-not", level=2),
    out("""
distance = [3.0, 1.2, 0.8, 0.4, 0.9, 1.5]    # to the wall, in m
in_charge, log = "learner", []
for d in distance:
    if d < 0.5:
        in_charge = "fallback"
    elif d > 1.0:
        in_charge = "learner"
    log.append(in_charge)
print(log.count("fallback"))
""",
        ["2", "1", "3", "4"], 0,
        "What happens at a distance between the two thresholds?",
        "The fallback takes over at 0.4. At 0.9 neither condition holds, so it stays in charge; the learner gets control back at "
        "1.5. That makes 2 steps. Two thresholds stop control from switching to and fro when the robot is right at the edge.",
        topic="safe-or-not", level=3,
        diagram="""
distance   3.0  1.2  0.8  0.4  0.9  1.5
in charge   L    L    L    F    F    L
"""),
    mcq("A tuned controller moves an arm fairly well. A learned policy is allowed to add a correction of at most 10% to each "
        "command. What is the main advantage over learning the whole motion from nothing?",
        ["Early mistakes stay small, as the controller does the main work", "The learned part needs no reward, as the controller supplies one",
         "The arm can now learn motions that are quite unlike the old one", "The learned part needs no limits, as it is always right by design"], 0,
        "What does the arm do on day one, when the learned part knows nothing?",
        "The arm works from the start, and the learner explores in a narrow band around a sensible motion. The price is that it "
        "cannot leave this band: if the controller's basic idea is wrong, 10% will not mend it.",
        topic="safe-or-not", level=3),
    fill("A learned grasp would save 2 seconds per part over the present controller. The line makes 900 parts a day. Training "
         "and testing would block the line for 100 hours in all. The saved time makes up for the blocked time after ____ days "
         "(a whole number).", "200",
         "Turn the 100 hours into seconds.",
         "100 x 3,600 = 360,000 seconds are lost, and 900 x 2 = 1,800 seconds are saved per day: 360,000 / 1,800 = 200 days. If "
         "the product changes every few months, learning does not pay here.",
         topic="safe-or-not", level=3),
    mcq("A limiter cuts every speed command to 0.5 m/s. The learner asks for 2.0, the robot drives at 0.5, and the log stores "
        "the action as 2.0. What does the learner come to believe?",
        ["That asking for 2.0 has the effect that 0.5 really has", "That asking for 2.0 is forbidden and has to be avoided",
         "That asking for 0.5 has the effect that 2.0 really has", "That the limiter acts, and that 2.0 is dangerous to use"], 0,
        "Which action and which result stand side by side in the log?",
        "The log pairs '2.0' with the gentle motion of 0.5, so 2.0 looks harmless. If the limit is raised later, the robot is in "
        "for a surprise. Store the command that was carried out, and also note that the limiter stepped in.",
        topic="safe-or-not", level=4,
        diagram="""
policy --2.0--> limiter --0.5--> motors --> gentle motion
   |                                             |
   +------ log: action 2.0, result: gentle <-----+
"""),
    mcq("A fallback that stops a robot was tested from slow driving and never failed. During learning it takes over at full "
        "speed, 30 cm from a wall, and the robot still crashes. What was the flaw in the design?",
        ["It takes over in states from which it can no longer stop in time", "It should have been learned as well, so that it knew the wall",
         "It takes over too early, so that the learner has no time to react", "It should have had a larger penalty, so that it would brake harder"], 0,
        "What must be true of the state at the moment of the takeover?",
        "A fallback protects only where it still has room to work. The trigger must depend on speed as well as distance: hand "
        "over while the fallback can surely recover, and test it from the worst states in which it may be called.",
        topic="safe-or-not", level=4),
]
