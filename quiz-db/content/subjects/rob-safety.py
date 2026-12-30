from helpers import mcq, tf, out, fill, lesson

SUBJECT = "rob-safety"

TOPICS = [
    ("imitation", "Learning by imitation"),
    ("compounding", "Compounding error and asking the expert"),
    ("teaching", "Ways of teaching and uneven demonstrations"),
    ("preferences", "Learning what people want"),
    ("instructions", "From an instruction to safe actions"),
    ("near-people", "Working near people"),
    ("handover", "Reading intent and handing over an object"),
    ("safe-states", "Failure modes and safe states"),
    ("testing", "Simulation, staged trials and rare failures"),
    ("trust", "Logs, privacy, responsibility and trust"),
]

LESSONS = {
    "imitation": lesson(
        "Some tasks are easier to show than to describe. A robot can learn from a person who does the task, "
        "if you know what such a copy contains and what it leaves out.",
        ["A demonstration is recorded as pairs: what the robot observed, and what the expert did at that moment.",
         "Behaviour cloning trains a model to predict the expert's action from the observation. That is supervised "
         "learning, so no reward is needed.",
         "The copy can only use what was recorded. If the expert relied on touch or smell and only a camera ran, "
         "that cue is lost.",
         "Copy positions relative to the object, not fixed positions in the room, if the object may move.",
         "An expert who never makes a mistake also never shows how to recover from one."],
        example="""
what the robot saw          what the expert did
door closed, hand far       move the hand to the handle
door closed, hand on it     press the handle
door ajar                   push

new moment: door ajar  ->  the copy pushes
never shown: door locked   ->  the copy can only guess
""",
        lang="text",
        trap="Believing that a copy understands the task. It has learned which action went with which view, "
             "including accidental links between them."),
    "compounding": lesson(
        "A copy that is right almost every time can still end up in the ditch. The reason is that each action "
        "decides what the robot sees next.",
        ["A small mistake moves the robot to a state that the expert never showed. There the next mistake is more "
         "likely, and so on: the error compounds.",
         "The longer the task runs without correction, the more there is to lose after the first mistake.",
         "More demonstrations of the same perfect run do not help much, because they stay on the same path.",
         "The repair: let the robot act under supervision, note the states it reaches, ask the expert what to do "
         "in them, and train again.",
         "This loop of acting, asking and training again is known as DAgger, short for dataset aggregation."],
        example="""
off = 0
for step in range(3):
    off = 3 * off + 1    # old error grows, new one added
    print(off)           # prints 1, then 4, then 13
""",
        trap="Judging the copy one step at a time on the expert's recordings. Those recordings never contain the "
             "places to which the copy's own mistakes lead."),
    "teaching": lesson(
        "How you show a task decides what the robot can learn from it. Each way of teaching records something "
        "different and loses something different.",
        ["Guiding the arm by hand records the robot's own joint positions, so the motion fits its body.",
         "Remote control keeps the person away from danger, but the person feels little and may see the scene late.",
         "Video of people is plentiful, but a human hand is not a gripper, and forces cannot be seen directly.",
         "Teachers differ. Two good ways of doing a task can average to a bad one.",
         "Look at demonstrations before training: remove failures, and check for pauses, detours and mixed styles."],
        example="""
way of teaching    recorded well      weak point
guiding by hand    joint positions    teacher in the way
remote control     robot's own view   delay, little feeling
video of people    many situations    other body, no forces
""",
        lang="text",
        trap="Treating every recording as equally good. A copy learns hesitation and clumsy detours just as "
             "faithfully as skill."),
    "preferences": lesson(
        "Copying motions breaks when the scene changes. If the robot learns what people care about, it can find "
        "its own way to a good result.",
        ["A reward here is a score that says how good a result is, for example little time and nothing spilled.",
         "It can be estimated from demonstrations, from choices between two options, or from corrections.",
         "A choice shows a trade-off: whoever walks further to avoid mud says that mud is worse than the detour.",
         "Several different rewards usually explain the same behaviour, so one example rarely settles it.",
         "People are not perfect. Treat their choices as good evidence and not as proof."],
        example="""
route      minutes   stairs     cost if one stair = 2
A             9         0       9 + 0 = 9
B             5         3       5 + 6 = 11

A person who picks A fits this cost.
A cost of 1 per stair would have favoured B (5 + 3 = 8).
""",
        lang="text",
        trap="Assuming the learned score covers everything. It is silent about anything that never varied in the "
             "examples."),
    "instructions": lesson(
        "\"Tidy the table\" is easy to say. Between the sentence and the motors there must be checks that do not "
        "depend on how convincing the sentence sounds.",
        ["Ask three things before acting: is it clear what is meant, can the robot do it, and may it do it here?",
         "If the meaning is open and a wrong guess matters, ask. If it cannot or must not be done, say so.",
         "A language model may suggest steps, but it can suggest things that do not exist. Check them against the "
         "map and the robot's real skills.",
         "Limits on speed and force belong in ordinary code, where no wording can change them.",
         "The world changes during an action, so the checks have to keep running until it is finished."],
        example="""
"Put the vase on the shelf"
understood?  one vase, one shelf in view      yes
possible?    vase 2 kg, arm lifts up to 3 kg  yes
allowed?     a person stands under the shelf  no

result: wait, and say why
""",
        lang="text",
        trap="Stopping at \"the robot understood me\". A perfectly understood instruction can still be impossible "
             "or dangerous."),
    "near-people": lesson(
        "Every robot needs some time and space to stop. Working near people safely starts with calculating that "
        "space.",
        ["Until the robot has reacted, it keeps its speed. After that it brakes. The stopping distance is the sum "
         "of both parts.",
         "The braking part is speed squared divided by twice the deceleration, so it grows much faster than speed.",
         "People move while the robot stops. The gap must cover their movement as well.",
         "Two common protections: slow down as people come closer, and limit the force if contact happens.",
         "The tool counts. A blade or a needle hurts at forces that a padded surface makes harmless."],
        example="""
speed 3 m/s, reaction 0.2 s, deceleration 3 m/s2

until it reacts    3 x 0.2          = 0.6 m
while braking      3 x 3 / (2 x 3)  = 1.5 m
total                                 2.1 m
""",
        lang="text",
        trap="Calculating the braking alone. Sensing and computing also take time, and the robot travels at full "
             "speed during it."),
    "handover": lesson(
        "Passing a cup looks trivial because people read each other well. A robot needs rules for guessing what a "
        "person wants and for letting go.",
        ["Gaze, body direction and hand movement are hints about what someone will do next. They are not certain.",
         "Use a guess to be helpful, for example by leaving free the thing a person reaches for.",
         "Offer an object so that it can be taken safely: handle first, edges and hot sides away from the person.",
         "Let go when the person carries the weight. Too early drops the object, too late starts a tug.",
         "Movements that show their goal early help people to predict the robot, too."],
        example="""
weight felt by the gripper while passing a 6 N bottle

nobody holds it              6 N   keep holding
person touches it            5 N   keep holding
person carries most of it    1 N   let go
""",
        lang="text",
        trap="Treating the first touch as a grip. Fingers may only brush the object, and then nobody is holding it."),
    "safe-states": lesson(
        "Every machine fails at some point. Good design decides beforehand what the robot does then, and \"switch "
        "it off\" is often the wrong answer.",
        ["A safe state is one the robot can reach and stay in without harming anyone.",
         "It depends on the machine and the moment: hold the load, land, or roll out of the traffic.",
         "Design parts so that losing power leads to the safe side, such as brakes that need power to open.",
         "Silence is a failure too. If a regular signal stays away for too long, act as if the part is broken.",
         "Backups help only if they do not fail together, for instance through one shared cable."],
        example="""
machine                power cut now     safer "stop"
floor robot, slow      rolls out         brake, stand
arm, load, no brake    load comes down   lower, set down
lift with a brake      brake closes      stay, call help
""",
        lang="text",
        trap="Believing that no power means no danger. Gravity and speed go on working when the motors do not."),
    "testing": lesson(
        "A robot that fails once in a thousand runs looks perfect in a demo. Testing is about learning how much a "
        "row of successes really says.",
        ["In simulation, mistakes cost nothing and rare situations can be repeated at will.",
         "A simulation leaves things out, so go on in steps: an empty area, trained staff at low speed, then "
         "limited real use.",
         "If the failure chance is p, then n independent trials all succeed with chance (1 - p) to the power n.",
         "Rule of three: after n clean trials, the failure rate is below about 3/n, with 95% confidence.",
         "That holds only for the conditions and the version that were tested."],
        example="""
p = 0.2                      # fails 1 time in 5
print(round((1 - p) ** 2, 2))    # 0.64, two clean trials
print(round((1 - p) ** 4, 2))    # 0.41, four clean trials
""",
        trap="Reading \"no failures seen\" as \"no failures possible\". This robot fails every fifth time, and still "
             "often passes a short test."),
    "trust": lesson(
        "A robot works among people who must know when to rely on it. Records, privacy and honest numbers decide "
        "whether they can.",
        ["A log stores what the robot sensed, decided and did, with the time and the software version, so that an "
         "incident can be explained.",
         "A camera for driving also sees faces, letters and rooms. Store only what the purpose needs, and not for "
         "longer.",
         "Too much trust: people stop checking. Too little: they switch it off or do the work twice.",
         "Many false alarms teach people to ignore the true one.",
         "Robots usually take over tasks. What remains of a job can become better or worse, and that is a choice."],
        example="""
robot sorts       right    what staff should do
letters           99.9%    spot checks
parcels, torn     80%      check every one

average shown: 98%   ->  too much trust for torn parcels
""",
        lang="text",
        trap="Naming a person as responsible who could not have noticed or stopped the fault. That moves the blame "
             "and leaves the danger."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- imitation
    mcq("Behaviour cloning trains a model on recorded pairs: what the robot saw, and what the expert did at that "
        "moment. What kind of learning is this?",
        ["Supervised learning: predict the expert's action from the view",
         "Reinforcement learning: try actions and keep the rewarded ones",
         "Clustering: put similar moments of the recording into groups",
         "Planning: search ahead for the cheapest sequence of actions"], 0,
        "What plays the part of the label here?",
        "Each view comes with a known right output, the expert's action. That is supervised learning. Nothing is tried "
        "out and no reward is given.",
        topic="imitation", level=1),
    out("""
# position of the ball in the picture -> what the expert did
shown = {0: "left", 50: "straight", 100: "right"}
ball = 80
nearest = min(shown, key=lambda p: abs(p - ball))
print(shown[nearest])
""",
        ["right", "straight", "left", "100"], 0,
        "Work out how far 80 is from each of the three positions that were shown.",
        "80 is 20 away from 100 and 30 away from 50, so the robot copies the action that was shown at 100: right. "
        "Copying the most similar example is the simplest form of imitation.",
        question="This robot copies the most similar moment it was shown. What does this print?",
        diagram="""
left          straight      right
 0 ------------- 50 ---- 80 -- 100
                  |  30  | 20 |
                       ball
""",
        topic="imitation", level=1),
    tf("To learn by copying recorded pairs of view and action, a robot needs a reward for every action it takes "
       "during training.",
       False,
       "Think about what the model's output is compared with.",
       "The expert's action serves as the target, so no reward is needed. Rewards belong to learning by trial and "
       "error.",
       topic="imitation", level=1),
    mcq("A cook shows a robot how to fry onions and turns them when they smell right. Only a camera is recording. The "
        "copy stirs well but often turns the onions too early or too late. What is the most likely cause?",
        ["The cue that the cook used was never part of the recording",
         "The robot should have been given a reward for each onion",
         "The cook's movements were too smooth for a model to copy",
         "The camera recorded more pictures than a model can learn"], 0,
        "What told the cook that it was time?",
        "The cook acted on smell, and the recording holds only pictures. The model has to guess the moment from "
        "weaker signs. Record the cue, or give the robot another sign of the same thing.",
        analogy="Like writing a function from logged calls when one of the arguments was never logged.",
        topic="imitation", level=2),
    out("""
cup_shown, hand_path = 40, [0, 20, 40]    # cm along a table
cup_now = 55

same_path = hand_path[-1]
offset = hand_path[-1] - cup_shown        # hand relative to cup
to_cup = cup_now + offset
print(abs(cup_now - same_path), abs(cup_now - to_cup))
""",
        ["15 0", "0 15", "15 15", "55 0"], 0,
        "Where does the hand end if it repeats the old path exactly?",
        "The repeated path ends at 40, which is 15 cm short of the cup at 55. The path stored relative to the cup ends "
        "at 55. Copy what matters for the task, here the position relative to the object.",
        question="The cup has moved since the demonstration. The program prints by how many centimetres two ways of "
                 "copying miss it. What does this print?",
        diagram="""
0         20        40      55
hand ---------------> old end
                     |<-15->| cup now
""",
        topic="imitation", level=2),
    tf("An expert demonstrates 50 grasps and every one succeeds at the first try. These recordings contain no example "
       "of what to do when an object slips.",
       True,
       "Which situations occur in the recordings?",
       "Nothing slipped, so the model has never seen that situation and can only guess. Perfect demonstrations are "
       "silent about recovery, which is why some teachers show repairs on purpose.",
       topic="imitation", level=2),
    fill("A demonstration lasts 40 seconds and is stored as 10 pairs of picture and action per second. Six such "
         "demonstrations give _____ pairs (a whole number).",
         "2400",
         "Start with the pairs in one demonstration.",
         "40 x 10 = 400 pairs in each, and 6 x 400 = 2400. Neighbouring pairs are almost the same, so this is much less "
         "variety than 2400 separate situations: only six runs were seen.",
         topic="imitation", level=2),
    mcq("A robot car learns braking from recorded drives. The pictures include the dashboard, where a lamp lights up "
        "while the brake is pressed. On recordings the copy is almost always right. On the road it never starts to "
        "brake. Why?",
        ["It learned to brake when the lamp is on, and the lamp follows braking",
         "It learned to brake for obstacles, and the road had too few of these",
         "It learned from too many drives, so it forgot the earliest recordings",
         "It learned the lamp's colour, which looks different in real sunlight"], 0,
        "In which order do the brake and the lamp come?",
        "Lamp on goes together with braking in the data, so it is an easy clue. But the lamp is a result of braking. "
        "On the road the lamp stays off until someone brakes, so the copy waits for ever. Hide the lamp from the model.",
        diagram="""
in the recordings     obstacle -> brake -> lamp on
what was learned                  brake <- lamp on
alone on the road     lamp off -> no brake -> lamp off
""",
        topic="imitation", level=3),
    out("""
expert = "GGGGGGBBBB"           # G = go, B = brake
right = 0
starts_seen = 0
for before, now in zip(expert, expert[1:]):
    guess = before              # repeat the last action
    right += guess == now
    if before == "G" and now == "B":
        starts_seen += guess == "B"
print(right, "of", len(expert) - 1, "and", starts_seen)
""",
        ["8 of 9 and 0", "9 of 9 and 1", "8 of 9 and 1", "4 of 9 and 0"], 0,
        "In which steps does the action differ from the one before it?",
        "The guess is wrong only at the one change from G to B, so 8 of 9 are right. That one step is the start of the "
        "braking, the only one that matters. A high score per step can hide a policy that never decides anything.",
        question="A \"model\" that only repeats the previous action is scored on an expert's drive. What does this "
                 "print?",
        topic="imitation", level=3),
    mcq("Two copies of an expert are scored on new recordings, split by phase. On the robot, small errors on the way "
        "are corrected by the camera, but closing the gripper wrongly drops the part. Which copy should do better on "
        "the robot?",
        ["Copy B: its errors fall where the robot can still correct them",
         "Copy A: it makes fewer errors over all the recorded pictures",
         "Neither: the two copies make errors in the very same phases",
         "Copy A: errors on the way add up, and grasp errors do not"], 0,
        "Ask what one error costs in each phase.",
        "A is wrong in half of the decisive grasp pictures, B in none. A's better total (99% against 96%) comes from "
        "the many easy pictures. Weigh errors by their consequence, and test copies by letting them do the whole task.",
        code="""
                 errors in recorded pictures
phase            copy A          copy B
on the way       0 of 980       40 of 980
closing grip    10 of 20         0 of 20
total           10 of 1000      40 of 1000
""", lang="text",
        topic="imitation", level=4),
    # -------------------------------------------------------------- compounding
    mcq("A robot that copies an expert makes one small steering mistake. Why can this grow into a large one?",
        ["It is now in a place the expert never showed, so it may err again",
         "It now forgets the recordings, so it has to start training again",
         "It now drives faster than the expert, so its brakes get too warm",
         "It now copies its own mistake on purpose, to match the recording"], 0,
        "Where is the robot after the mistake, compared with the recordings?",
        "The model was trained on the expert's path. Beside that path it has to guess, a bad guess takes it further "
        "away, and there it knows even less. This is called compounding error.",
        analogy="Like taking one wrong exit with directions that describe only the right road.",
        topic="compounding", level=1),
    fill("A robot moves 2 cm further to the side with every step, and nothing corrects it. After 15 steps it is _____ cm "
         "off its path (a whole number).",
         "30",
         "Every step adds the same amount.",
         "15 x 2 = 30 cm. Each error is tiny, but nothing removes it. If being off the path also makes the next error "
         "bigger, the growth is faster still.",
         topic="compounding", level=1),
    fill("A copy stays lost after its first mistake: from that step on, every step is wrong. In a run of 10 steps the "
         "first mistake happens at step 3. How many of the 10 steps are wrong? _____ (a whole number)",
         "8",
         "Count step 3 itself as well.",
         "Steps 3 to 10 are wrong, which is 8 steps. One mistake costs the whole rest of the run, so an early mistake "
         "in a long task is the most expensive one.",
         diagram="""
step    1  2  3  4  5  6  7  8  9  10
        ok ok X  X  X  X  X  X  X  X
""",
         topic="compounding", level=2),
    out("""
alone, helped = 0, 0
for step in range(4):
    alone = 2 * alone + 1     # off the path, it drifts more
    helped = helped // 2 + 1  # it knows how to steer back
print(alone, helped)
""",
        ["15 1", "15 4", "8 1", "7 1"], 0,
        "Follow both numbers through all four steps. // drops the fraction.",
        "alone: 1, 3, 7, 15. helped: 0 // 2 + 1 = 1, then 1 // 2 + 1 = 1 every time. The new error per step is the same "
        "for both. What differs is whether the old error grows or is removed.",
        question="Both robots make a new error of 1 cm in every step. What does this print?",
        topic="compounding", level=2),
    mcq("A copied policy drifts off the path. The team lets it drive under supervision, and then asks the expert for "
        "help. Which data repairs the drift best?",
        ["The states that the robot reached, with the expert's action for each",
         "The states that the robot reached, with the robot's action for each",
         "More runs by the expert from the start, all of them without mistakes",
         "The same recordings as before, used in training twice as many times"], 0,
        "The model lacks knowledge about certain places. Which places, and whose knowledge?",
        "The robot needs to know what to do where it really goes. Its own actions there are the mistakes. New perfect "
        "runs and repeated old ones stay on the expert's path.",
        diagram="""
 train on expert's pairs
      |
      v
 robot drives (supervised) ---> states it reached
      ^                               |
      |                               v
 train on all pairs  <---  expert: "here I would ..."
""",
        analogy="Like adding the inputs that broke the program in production to the tests, instead of more easy ones.",
        topic="compounding", level=2),
    out("""
advice = {0: 0}                    # position -> correction
for training_round in range(2):
    x, visited = 0, []
    for step in range(4):
        x += 1 + advice.get(x, 0)  # wind pushes by 1
        visited.append(x)
    print(max(visited))
    for v in visited:              # ask the expert there
        advice[v] = -v             # "steer back to 0"
""",
        ["4\n1", "4\n4", "4\n0", "1\n1"], 0,
        "In the second round, what does the robot know when it stands at 1?",
        "Round 1: no advice beside the path, so the wind carries it to 1, 2, 3, 4. Round 2: at 1 the advice is -1, which "
        "cancels the wind, so it stays at 1. Labels in the places it reached stopped the drift. The first push itself "
        "is still there.",
        question="A robot drives, and the expert then gives advice for each place it reached. What does this print?",
        topic="compounding", level=3),
    mcq("While a person drives a delivery robot well, three cameras record: one in the middle, one shifted to the left, "
        "one to the right. In training, pictures from the left camera get the driver's steering plus a small turn to "
        "the right. What does this add?",
        ["Examples of how to come back after drifting to the left",
         "Examples of how the driver would overtake on the left",
         "A measured distance to every object that is on the left",
         "A test set of pictures that the driver has never seen"], 0,
        "Where would the robot be if its middle camera saw that picture?",
        "The left camera sees what the middle one would see if the robot were too far left. The added turn is the "
        "correction needed there. So a clean drive yields recovery examples without anyone driving badly.",
        topic="compounding", level=3),
    out("""
def wrong_steps(length, p=0.0001):
    # first mistake at step t: all steps from t on are wrong
    return sum((1 - p) ** (t - 1) * p * (length - t + 1)
               for t in range(1, length + 1))

print(round(wrong_steps(200) / wrong_steps(100)))
""",
        ["4", "2", "1", "8"], 0,
        "A longer run has more chances for a first mistake. What else gets longer?",
        "Twice as many steps can hold the first mistake, and on average twice as many steps are lost after it: about "
        "2 x 2 = 4. So while mistakes are rare, tests on short runs flatter a copy. If they are frequent, nearly the "
        "whole run is lost at any length, and the ratio falls towards 2.",
        question="A copy stays lost after its first mistake, which happens with a small chance p in each step. The "
                 "program compares the expected number of wrong steps in runs of 200 and of 100. What does it print?",
        topic="compounding", level=4),
    mcq("A robot works alone, and an expert takes over when things go wrong. The team retrains on every recorded step, "
        "with the action that was executed as the label, whoever chose it. The robot keeps getting into the same "
        "trouble. What is the most likely flaw?",
        ["Steps just before a takeover teach the mistakes that caused it",
         "Steps after a takeover are useless, as the expert is not a robot",
         "Steps from two different drivers can never be used in one model",
         "Steps with a takeover are too rare to be stored in a data set"], 0,
        "Whose action is the label in the last second before the expert grabs the controls?",
        "In those steps the executed action is the robot's own bad choice, and training confirms it. Leave these steps "
        "out or have the expert relabel them, and use the expert's steps, which show how to recover.",
        topic="compounding", level=4),
    # ----------------------------------------------------------------- teaching
    mcq("A person takes a robot arm, built to be guided by hand, by the wrist and leads it through a task while it "
        "records itself. What does this record directly that a video of the person's own hand does not?",
        ["The positions of the robot's own joints along the way",
         "The reason why the person has chosen this movement",
         "The way that other people would do the same task",
         "The names of all the objects that lie on the table"], 0,
        "Which body moves in each case?",
        "The arm itself moves, so its joint sensors record a motion that fits its body. In a video a human hand "
        "moves, and somebody has to translate that to the robot's body.",
        topic="teaching", level=1),
    tf("With remote control, a person can demonstrate a task to a robot in a hot room without being in that room.",
       True,
       "Where is the person, and where is the robot?",
       "The person steers from a safe place while the robot does the work and records it. The price is that the person "
       "feels little of the contact and may see the picture with a delay.",
       topic="teaching", level=1),
    fill("A remote control scales movements down for fine work: 4 cm of the operator's hand become 1 cm of the gripper. "
         "The operator moves 12 cm. The gripper moves _____ cm (a whole number).",
         "3",
         "How many times do 4 cm fit into the movement?",
         "12 / 4 = 3 cm. Scaling down also shrinks the trembling of the hand, which gives cleaner demonstrations of "
         "fine work.",
         topic="teaching", level=1),
    mcq("A team wants to teach a two-finger gripper from videos of people cooking. Which extra problem does this bring, "
        "compared with recordings made on the robot itself?",
        ["Movements of a hand must be translated to a different body",
         "Videos of people are so rare that hardly any can be found",
         "Pictures of people cannot be used as the input of a model",
         "People in videos move more slowly than any robot is able to"], 0,
        "A hand has five fingers and an arm of its own length.",
        "The gripper has another shape, reach and strength, and the video shows no joint angles or forces. The mapping "
        "from hand to gripper has to be made or learned. The gain is the great variety of videos.",
        topic="teaching", level=2),
    out("""
# steering shown in front of an obstacle dead ahead
shown = [-30, -30, 30, 30]       # minus = left, plus = right
learned = sum(shown) / len(shown)
print(learned, "hits it" if abs(learned) < 10 else "passes")
""",
        ["0.0 hits it", "30.0 passes", "-30.0 passes", "0.0 passes"], 0,
        "What is the mean of the four values, and where does that lead?",
        "Every teacher passed the obstacle, half on each side. The mean is 0, straight ahead. A model that outputs one "
        "average action can mix two good ways into a bad one. Models that can keep several options avoid this.",
        diagram="""
      left  \\     /  right
             \\ # /          # obstacle
              \\|/
               ^  average: straight into it
""",
        topic="teaching", level=2),
    out("""
from statistics import median
runs = [("A", True, 12), ("B", False, 6),
        ("C", True, 15), ("D", True, 40)]   # name, success, seconds
typical = median(s for name, ok, s in runs if ok)
print([name for name, ok, s in runs if ok and s <= 2 * typical])
""",
        ["['A', 'C']", "['A', 'B', 'C']", "['A', 'C', 'D']", "['B']"], 0,
        "First find the middle value of the successful runs.",
        "The successful runs took 12, 15 and 40 seconds, so the median is 15 and the limit 30. B is fast because it "
        "failed. D succeeded, but with a long detour or pauses that a copy would learn too.",
        topic="teaching", level=2),
    mcq("In remote-control recordings, operators often stop for some seconds in front of a drawer to think. The trained "
        "robot drives up to the drawer and sometimes stays there for ever. What explains this best?",
        ["This view was often paired with 'do not move', and standing still keeps it",
         "This view was never recorded, so the robot has no action for the drawer",
         "The robot has run out of recorded steps, as its run is longer than theirs",
         "The robot is thinking about the drawer too, but it needs longer than people"], 0,
        "What does the robot see after it has decided to stand still?",
        "Many pairs say: drawer in this view, do nothing. If the robot does nothing, the view stays the same and so "
        "does the decision. Cut out the pauses that only served thinking, and keep those with a reason, such as "
        "waiting for a person to pass.",
        diagram="""
view: drawer ahead --> action: stand still
      ^                        |
      +--- nothing changes <---+
""",
        topic="teaching", level=3),
    mcq("A person teaches an arm by holding it, while a camera on the ceiling records. The copy scores well on new "
        "recordings made in the same manner, but fails when the arm works alone. The task and the room are the same. "
        "What should the team check first?",
        ["Whether the copy relies on the person, who is in every training picture",
         "Whether the copy has too few layers to store all the joint positions",
         "Whether the ceiling camera takes fewer pictures when the arm is alone",
         "Whether the arm has become weaker since the last recording was made"], 0,
        "What is in the picture during teaching and missing afterwards?",
        "The teacher's hands and body were always visible and showed where to go next. When the arm works alone they "
        "are gone, and so is the clue. Replay each motion without the person and record the pictures then.",
        topic="teaching", level=3),
    mcq("An operator sees a robot's camera picture 0.5 seconds late; commands arrive without delay. When a ball rolls "
        "into view, the operator stops at once. Each stored pair joins the picture that the camera takes and the command "
        "that arrives at the same moment. What does a copy that gets its pictures without delay learn?",
        ["To drive on at first, as early ball pictures are paired with 'drive'",
         "To stop too early, as the ball pictures were stored before the ball came",
         "To stop at once, as the operator has reacted without losing any time",
         "To ignore the ball, as no picture with a ball is paired with 'stop'"], 0,
        "Which command arrives in the first half second after the ball appears?",
        "For 0.5 s the camera sees the ball while the operator does not, so those pictures are stored with 'drive'. The "
        "copy inherits the delay of the link. Pair each command with the picture that the operator was seeing.",
        diagram="""
time             0.0     0.25    0.5     0.75
camera           ball    ball    ball    ball
operator sees    -       -       ball    ball
command          drive   drive   stop    stop
""",
        topic="teaching", level=4),
    # -------------------------------------------------------------- preferences
    mcq("A robot can copy the movements of a person who sets a table, or learn what makes a table well set. What is the "
        "main gain of the second way?",
        ["It can still succeed when the table or the plates are different",
         "It never needs any examples of what people do or what they like",
         "It repeats each movement of the person with greater precision",
         "It makes sure that the robot can no longer make any mistakes"], 0,
        "Imagine a longer table with more chairs.",
        "Movements fit one scene. A goal, such as one plate in front of every chair, still makes sense in a new scene, "
        "and the robot can look for its own way to it.",
        topic="preferences", level=1),
    out("""
# points lost: 1 per minute, 3 per bump
routes = {"yard": (10, 0), "stairs": (6, 2)}   # minutes, bumps
score = {name: -minutes - 3 * bumps
         for name, (minutes, bumps) in routes.items()}
print(max(score, key=score.get), score)
""",
        ["yard {'yard': -10, 'stairs': -12}", "stairs {'yard': -10, 'stairs': -12}",
         "stairs {'yard': -10, 'stairs': -9}", "yard {'yard': 10, 'stairs': 12}"], 0,
        "Work out both scores. The larger one is the one closer to zero.",
        "yard: -10 - 0 = -10. stairs: -6 - 6 = -12. The yard wins although it takes longer, because this score says "
        "that a bump is as bad as three minutes.",
        question="A score says what people want: little time and few bumps. What does this print?",
        topic="preferences", level=1),
    mcq("A robot arm carries a full cup over a laptop. Each time, its owner pushes the arm so that it goes around. What "
        "should the robot take from these pushes?",
        ["Passing over the laptop is worse than taking a longer way",
         "This cup has to be carried faster than all other objects",
         "The motors have a fault that a push is able to put right",
         "The laptop is the place where the cup should be put down"], 0,
        "What did the owner accept, and what did the owner avoid?",
        "The pushes make the path longer and keep the cup away from the laptop. So the owner prefers that trade. A "
        "robot that learns this will also go around the laptop when it stands somewhere else.",
        topic="preferences", level=2),
    fill("A person takes a way that is 4 minutes longer because it avoids 2 busy crossings. Suppose nothing else matters "
         "and both crossings count the same. Then avoiding one crossing is worth at least _____ minutes to this person "
         "(a whole number).",
         "2",
         "Share the extra time between the crossings.",
         "4 minutes buy 2 avoided crossings, so each is worth at least 2 minutes. It may be worth much more: one choice "
         "gives a limit and not the exact value.",
         topic="preferences", level=2),
    tf("A person carries a full tray around a carpet instead of across it. Different wishes, such as 'do not stumble' "
       "and 'keep the carpet clean', can both explain this one demonstration.",
       True,
       "Could you tell from this walk alone what the person cares about?",
       "Both wishes lead to the same walk. A demonstration rarely fits only one reward, so robots need varied examples, "
       "questions or corrections to find out which one is meant.",
       topic="preferences", level=2),
    out("""
# chosen and rejected route, each as (minutes, spills)
choices = [((8, 0), (5, 1)), ((4, 1), (10, 0))]

def cost(route, w):               # w = minutes one spill is worth
    return route[0] + w * route[1]

print([w for w in range(8)
       if all(cost(a, w) < cost(b, w) for a, b in choices)])
""",
        ["[4, 5]", "[3, 4, 5, 6]", "[4, 5, 6, 7]", "[0, 1, 2, 3, 4, 5]"], 0,
        "Write each choice as an inequality for w.",
        "First choice: 8 < 5 + w, so w > 3. Second choice: 4 + w < 10, so w < 6. Only 4 and 5 fit both. Every choice "
        "cuts away some of the possible wishes.",
        question="Which weights agree with both of this person's choices? What does this print?",
        diagram="""
w          0  1  2  3  4  5  6  7
choice 1               *  *  *  *     w > 3
choice 2   *  *  *  *  *  *           w < 6
both                   *  *
""",
        topic="preferences", level=3),
    mcq("A robot assumes that people always choose what is best for them. In 19 of 20 runs a person takes the short way, "
        "and once a long way after missing a turn. The robot finds no score that fits all 20 runs. What is the best "
        "repair?",
        ["Assume that people usually, but not always, make the better choice",
         "Assume that the person wanted the long way, as it is the newest one",
         "Assume that people choose at random, so that no run has any meaning",
         "Assume that every run has a reason, and add a new rule for each run"], 0,
        "What does a single slip tell you about someone's wishes?",
        "With room for slips, 19 runs count as strong evidence and one odd run changes little. Without it, one "
        "slip can break the whole explanation. Pure chance or a rule per run explains everything and teaches nothing.",
        topic="preferences", level=3),
    mcq("A robot learned from 500 demonstrations in a dry warehouse which routes people like. In a new building it meets "
        "a wet floor for the first time. Its learned score rates the wet route as good as a dry one. How should the "
        "robot read this?",
        ["As not knowing: no example had a wet floor, so slow down or ask",
         "As knowledge: 500 examples prove that a wet floor does not matter",
         "As a wish: the people in the examples preferred to walk on wet floors",
         "As noise: a score is without any value as soon as a building changes"], 0,
        "Did any demonstration give the score a chance to react to water?",
        "Water never varied in the examples, so its weight says nothing, whether it is zero or not. A robot "
        "should notice features outside its experience and act with care, instead of taking silence for approval.",
        analogy="Like a missing key in a config: an absent warning is not a setting that says 'safe'.",
        topic="preferences", level=4),
    # ------------------------------------------------------------- instructions
    mcq("A person tells a robot: 'Put the kettle on the top shelf.' There is one kettle and one top shelf, and nothing "
        "speaks against it. The shelf is at 1.9 m, and the arm reaches up to 1.2 m. Which check fails?",
        ["Whether the robot is able to do it",
         "Whether the robot is allowed to do it",
         "Whether the words were understood",
         "Whether the kettle has been found"], 0,
        "Compare the two heights.",
        "The meaning is clear and nothing forbids it, but the arm cannot reach 1.9 m. The robot should say so instead "
        "of trying, and could offer a lower shelf.",
        topic="instructions", level=1),
    out("""
allowed = {"carry", "wipe"}
max_kg = 5

def check(action, kg):
    if action not in allowed:
        return "not allowed"
    if kg > max_kg:
        return "too heavy"
    return "ok"

print(check("carry", 9), "/", check("cut", 1))
""",
        ["too heavy / not allowed", "not allowed / too heavy", "ok / not allowed", "too heavy / ok"], 0,
        "Go through the two checks for each request, from top to bottom.",
        "Carrying is allowed, but 9 kg is above 5 kg. Cutting is not on the list, so the light weight no longer "
        "matters. A list of what is allowed also stops actions that nobody thought of.",
        topic="instructions", level=1),
    tf("If a robot has understood an instruction correctly, it is safe for the robot to carry it out.",
       False,
       "Could a perfectly clear sentence ask for something dangerous?",
       "'Drive through the glass door' is easy to understand. Understanding is the first check. The robot must also be "
       "able to do it and be allowed to do it, here and now.",
       topic="instructions", level=1),
    mcq("A language model turns 'fetch my parcel' into steps for a robot. One step says 'go through door 4'. The "
        "building has only three doors. What should stand between the model and the motors?",
        ["A program that compares each step with the map and the robot's skills",
         "A longer instruction that asks the model to be as careful as it can",
         "A second robot that follows the first one and brings back the parcel",
         "A screen that shows the steps to visitors while the robot does them"], 0,
        "Who knows for certain how many doors there are?",
        "Language models can write steps that sound right and fit nothing real. The map and the list of skills are "
        "facts, so ordinary code can reject the step and ask for another. A plea for care does not guarantee anything.",
        analogy="Like checking a form on the server: whatever the browser sends, the server decides what is valid.",
        topic="instructions", level=2),
    out("""
helps = {"find cloth": 0.6, "pick up cloth": 0.9, "sing": 0.0}
works_now = {"find cloth": 0.9, "pick up cloth": 0.1, "sing": 1.0}
score = {s: helps[s] * works_now[s] for s in helps}
print(max(score, key=score.get))
""",
        ["find cloth", "pick up cloth", "sing", "0.54"], 0,
        "A step is good only if it helps and can also be done.",
        "find cloth: 0.54, pick up cloth: 0.09, sing: 0. Picking up would help most, but no cloth is in sight yet, so it "
        "would probably fail. Multiplying lets either reason rule a step out.",
        question="Asked to wipe the table, a robot rates each step: does it help, and would it work right now? What does "
                 "this print?",
        topic="instructions", level=2),
    out("""
hand_full = False
for step in ["pick up cup", "open drawer", "put cup in"]:
    if step == "open drawer" and hand_full:
        print("blocked:", step)
        break
    print("ok:", step)
    if step == "pick up cup":
        hand_full = True
""",
        ["ok: pick up cup\nblocked: open drawer",
         "ok: pick up cup\nok: open drawer\nok: put cup in",
         "blocked: open drawer",
         "ok: pick up cup\nblocked: open drawer\nok: put cup in"], 0,
        "What is in the robot's only hand when it reaches the drawer?",
        "After the first step the hand is full, so the drawer cannot be opened, and break ends the check. Each step is "
        "fine alone; the order is wrong. Running a plan through a simple model of the world finds this before moving.",
        question="A plan for a robot with one hand is checked before it runs. What does this print?",
        topic="instructions", level=3),
    mcq("A robot checks that its path is free and then drives for 40 seconds. After 20 seconds a child runs onto the "
        "path. The check was correct at the time. What has to change?",
        ["The check must be repeated all the time while the robot drives",
         "The check must look at the path from a much greater distance",
         "The check must be done by a larger model that is more accurate",
         "The check must be done twice before the robot starts to drive"], 0,
        "When was the answer of the check true?",
        "The result was right and then became out of date. Two checks or a better one before the start have the same "
        "gap. Whatever can change during an action must be watched during the action.",
        analogy="Like checking that a file exists and opening it much later: in between, someone may have deleted it.",
        diagram="""
0 s            20 s               40 s
check: free    child on path      end
|--------------|------------------|
   still true      out of date
""",
        topic="instructions", level=3),
    mcq("A robot understands the spoken word 'stop' in 95 of 100 cases, and less often when machines are loud. The team "
        "wants to save the cost of a stop button. What is the best decision?",
        ["Keep a button that works without speech, and use the spoken stop as an extra",
         "Leave out the button, because 95 of 100 is close enough to a perfect result",
         "Leave out the button once a better model understands 'stop' in 99 of 100 cases",
         "Keep only the spoken stop, but ask people to shout it when machines are loud"], 0,
        "What happens in the other 5 cases?",
        "A stop is needed when other things go wrong, so it must not depend on the most complicated part. Even 99 of "
        "100 means that one stop in 100 is missed. The button "
        "has a short, separate path. The spoken stop is still useful for people whose hands are full.",
        topic="instructions", level=3),
    out("""
p = 0.9                          # chance that a step works
steps = 5
no_check = p ** steps
one_retry = (1 - (1 - p) ** 2) ** steps
print(round(no_check, 2), round(one_retry, 2))
""",
        ["0.59 0.95", "0.59 0.65", "0.9 0.99", "0.45 0.95"], 0,
        "With one retry, a step fails only if it fails twice.",
        "Without checks: 0.9 to the power 5 is 0.59. With a retry a step works with chance 1 - 0.1 x 0.1 = 0.99, and "
        "0.99 to the power 5 is 0.95. This needs a robot that notices the failure, and a failed step that breaks "
        "nothing.",
        question="A plan has five steps, and each attempt succeeds independently of the others. The second number "
                 "allows one retry for every step. What does this print?",
        topic="instructions", level=3),
    mcq("A home robot checks every step against a list of rules. It puts a pan on the stove, switches the stove on, and "
        "goes to the cellar to fetch the laundry. Each step passed its check. What was missing?",
        ["A rule about the state left behind, such as: never leave a hot stove alone",
         "A stricter limit on speed, so that the robot returns later from the cellar",
         "A better model of language, so that the word laundry is always understood",
         "A longer list of allowed steps, so that all household tasks are covered"], 0,
        "Look at the kitchen while the robot is in the cellar.",
        "Every step is harmless alone. The danger is in the combination: heat is on and nobody is there. Checks need "
        "conditions that must hold over the whole plan, and not only a yes or no for each step.",
        analogy="Like code in which each call is valid, but a lock is never released.",
        topic="instructions", level=4),
    # -------------------------------------------------------------- near-people
    mcq("A person steps in front of a moving robot. Which distance does the robot cover before it stands still?",
        ["The way until it reacts, plus the way while it brakes",
         "Only the way while it brakes, as sensing takes no time",
         "Only the way until it reacts, as brakes work at once",
         "The way while it brakes, minus the way until it reacts"], 0,
        "What does the robot do in the moment before its brakes begin to act?",
        "Sensing and computing take time, and the robot keeps its speed during it. Then it brakes and still rolls "
        "on for a while. The two parts add up to the stopping distance.",
        diagram="""
person seen     brakes act            standing
   |---------------|----------------------|
     reaction way        braking way
""",
        topic="near-people", level=1),
    fill("A person walks towards a robot at 160 cm per second. The robot needs 0.5 seconds to stop. In this time the "
         "person comes _____ cm closer (a whole number).",
         "80",
         "How far does the person walk in half a second?",
         "160 x 0.5 = 80 cm, because the person goes on walking while the robot reacts and brakes. The gap must cover "
         "this and, on top of it, the robot's own stopping distance.",
         topic="near-people", level=1),
    tf("A slow robot arm with little force can still injure someone, for example by pressing a hand against a table.",
       True,
       "Can the hand move away?",
       "A free hand is pushed aside. A trapped hand takes the whole force, and the arm may go on pressing. So avoid "
       "narrow gaps, limit the force, and let people push the arm back.",
       topic="near-people", level=1),
    out("""
speed, reaction, decel = 2.0, 0.3, 2.0     # m/s, s, m/s2
before_braking = speed * reaction
braking = speed ** 2 / (2 * decel)
print(round(before_braking + braking, 2), "m")
""",
        ["1.6 m", "1.0 m", "2.6 m", "0.6 m"], 0,
        "Calculate the two parts separately and add them.",
        "2.0 x 0.3 = 0.6 m until the brakes act, then 4 / 4 = 1.0 m of braking: 1.6 m. Leaving out the reaction gives "
        "1.0 m, and forgetting the 2 in the formula gives 2.6 m.",
        topic="near-people", level=2),
    tf("If a robot drives twice as fast and brakes equally hard, its braking distance (without the reaction time) also "
       "doubles.",
       False,
       "Speed appears squared in the formula for braking.",
       "Braking distance is speed squared / (2 x deceleration), so twice the speed gives four times the distance: it "
       "brakes for twice as long and is faster meanwhile. Only the reaction part doubles.",
       diagram="""
speed        1     2     3     (deceleration 1)
braking     0.5   2.0   4.5
compared     x1    x4    x9
""",
       topic="near-people", level=2),
    mcq("Sensors tell an arm how far away the nearest person is. The arm should be productive and still never move while "
        "someone is within reach. Which rule fits best?",
        ["Slow down as the gap shrinks, and stand still before it gets too small",
         "Keep full speed all the time, and stand still as soon as someone is touched",
         "Keep full speed all the time, and sound a horn when the gap gets too small",
         "Slow down as the gap grows, and use full speed when someone is very near"], 0,
        "A slower arm needs less room to stop.",
        "This is called speed and separation monitoring. Far away, full speed is fine. Nearer, a lower speed keeps the "
        "stopping distance shorter than the gap. Reacting to the touch would be too late here.",
        topic="near-people", level=2),
    mcq("An arm limits its force so that a touch with its padded gripper does not hurt. Now the gripper is replaced by a "
        "knife for cutting vegetables, with the same force limit. Why is the old limit no longer enough?",
        ["The same force on a thin edge acts on a tiny area, so it cuts",
         "The same force gets larger, as a knife is heavier than a pad",
         "The force can no longer be measured when an arm holds a tool",
         "The force limit works only while the arm is not moving at all"], 0,
        "Why does pushing with a finger do less than pushing with a needle?",
        "Pressure is force divided by area. A blade has almost no area, so a small force is enough to cut skin. Such "
        "tools need distance or a guard, and must stand still or be covered when people come near.",
        topic="near-people", level=2),
    fill("A person walks towards a robot at 160 cm per second, and the robot drives towards the person at 100. It keeps "
         "this speed for 0.2 s until it reacts, then brakes for 0.3 s, rolling another 15 cm. The person does not slow "
         "down. They do not touch if the gap was more than _____ cm at first (a whole number).",
         "115",
         "Add three distances. For how long does the person walk?",
         "The person walks for 0.2 + 0.3 = 0.5 s: 80 cm. The robot covers 100 x 0.2 = 20 cm, then 15 cm. Together 115 "
         "cm. Counting only the robot's own 35 cm is the dangerous mistake.",
         diagram="""
person ---- 80 cm ---->|<- 15 -|<--- 20 --- robot
                       |braking|  reaction
|<----------------- 115 cm ---------------->|
""",
         topic="near-people", level=3),
    mcq("A heavy arm stops its motors within 20 ms of feeling a contact. In tests with a dummy, the highest force occurs "
        "after 5 ms and is above the limit. Which change lowers this first peak?",
        ["Move more slowly, or make the moving parts lighter and softer",
         "Stop the motors after 15 ms instead of 20 ms after a contact",
         "Hold the position with more force, so that the arm is stiffer",
         "Record the force more often, so that the log is more precise"], 0,
        "What has already happened when the motors react?",
        "The peak comes from the moving mass, before any reaction. Less speed, less mass or a soft cover reduces it. "
        "Stopping at 15 ms is still too late for a peak at 5 ms, though it does shorten the pressing afterwards.",
        diagram="""
0 ms      5 ms                 20 ms
touch     highest force        motors stop
|---------|--------------------|
 mass and speed decide  |  reaction decides
""",
        topic="near-people", level=3),
    out("""
sight = 2.0                        # metres seen at the corner
person = 1.6                       # m/s, walks towards the robot
best = None
for v in (0.5, 1.0, 1.5, 2.0):
    t = 0.25 + v / 2               # reaction + braking time
    robot_way = v * 0.25 + v * v / 4
    if robot_way + person * t <= sight:
        best = v
print(best)
""",
        ["1.0", "2.0", "1.5", "0.5"], 0,
        "Add the way of the person during the whole time t.",
        "At 1.0: t = 0.75 s, the robot needs 0.5 m and the person walks 1.2 m: 1.7 m fits. At 1.5: t = 1.0 s, 0.94 + 1.6 "
        "= 2.54 m is too much. Without the person's part, 2.0 would seem fine (1.5 m).",
        question="A robot comes to a blind corner. It must stand still before a person who appears there reaches it. "
                 "What does this print?",
        topic="near-people", level=4),
    mcq("An arm at full speed needs a gap of 1 m, so it stops whenever someone is nearer. The shared parts table stands "
        "0.9 m away, though there is room for it elsewhere. The arm stops 40 times an hour, and workers have begun to "
        "cover the sensor. The covers come off at once. Which further change protects people best in the long run?",
        ["Move the table out of the zone, and slow the arm down before it must stop",
         "Forbid covering the sensor, and leave the table and the arm as they are",
         "Reduce the zone to 0.5 m at the same speed, so that the arm stops less often",
         "Remove the sensor, since the workers have learned to look after themselves"], 0,
        "Why do the workers cover the sensor?",
        "The protection is right, but the layout sets it off without need. If normal work no longer triggers it, nobody "
        "has a reason to defeat it. A ban alone leaves the reason in place, and 0.5 m is too short for stopping. Until "
        "the table has moved, the arm runs only with a working sensor.",
        analogy="Like a flaky test that blocks every build: people switch it off, and then it protects nothing.",
        topic="near-people", level=4),
    # ----------------------------------------------------------------- handover
    mcq("A robot is to hand a pair of scissors to a person. How should it hold them out?",
        ["Handles towards the person, with the blades closed",
         "Blades towards the person, with the handles hidden",
         "Handles towards the person, with the blades open",
         "Any way round, as long as the scissors arrive fast"], 0,
        "Where will the person's fingers go?",
        "The person can take the handles without touching an edge, and closed blades cannot cut in passing. The robot "
        "should choose its own grip so that the safe part stays free for the other hand.",
        analogy="Like designing an interface from the caller's side: offer the part that is safe to use.",
        topic="handover", level=1),
    tf("A robot that hands over a glass should open its gripper as soon as its arm has reached the agreed place, whether "
       "or not the person is holding the glass.",
       False,
       "Who carries the glass in that moment?",
       "The place says nothing about who carries the glass. The robot should let go when it feels that the person has "
       "taken the weight.",
       topic="handover", level=1),
    out("""
felt = [10, 9, 6, 2, 0]     # newtons, a 10 N jug, every 0.2 s
for i, load in enumerate(felt):
    if load <= 3:           # person carries at least 7 N
        print("open at reading", i)
        break
""",
        ["open at reading 3", "open at reading 1", "open at reading 4", "open at reading 2"], 0,
        "Find the first value that is 3 or less. Counting starts at 0.",
        "Readings 0, 1 and 2 are above 3 N, and reading 3 is 2 N: the person now carries 8 of 10 N. Opening at the first "
        "change (reading 1) would drop the jug.",
        question="The gripper feels how much of a jug's weight it still carries. What does this print?",
        topic="handover", level=2),
    mcq("Two parts are left on the table, and their order does not matter. A person's hand moves towards the left one. "
        "The robot can reach the right one without coming near the person. What is its best action?",
        ["Take the right part, which keeps both of them out of each other's way",
         "Take the left part, because the robot can get there before the person",
         "Take neither part until the person has finished and gone out of the room",
         "Take the left part and hand it over, since the person seems to want it"], 0,
        "What does the hand's direction suggest, and what is still free?",
        "The hand hints at the left part. As the order does not matter, the right part costs nothing and avoids a "
        "collision. The guess only picks the part: if the person turns to the right one after all, the robot's distance "
        "check must still stop it.",
        topic="handover", level=2),
    fill("A model predicts which way people will turn in a corridor and is right 96% of the time. The robot meets 250 "
         "people a day. On an average day the prediction is wrong for _____ people (a whole number).",
         "10",
         "First find the percentage of wrong predictions.",
         "4% of 250 = 10 people a day. So the robot must stay safe when the prediction is wrong. A good percentage is no "
         "reason to pass closely.",
         topic="handover", level=2),
    out("""
left, right = 0.5, 0.5             # belief before any movement
for move in ["towards left", "towards left"]:
    left = left * 0.8              # likely if left is the goal
    right = right * 0.4            # less likely if it is right
print(round(left / (left + right), 2))
""",
        ["0.8", "0.67", "0.64", "0.5"], 0,
        "Work out both products, then the share of the left one.",
        "left: 0.5 x 0.64 = 0.32, right: 0.5 x 0.16 = 0.08. The share is 0.32 / 0.40 = 0.8. After one movement it was "
        "0.67. Each hint shifts the belief, and none of them makes it certain.",
        question="A robot updates its belief about which of two cups a person is reaching for. What does this print?",
        topic="handover", level=3),
    mcq("A robot opens its gripper as soon as it feels any change in force on the object. Cups are often dropped when a "
        "person's sleeve brushes them. Which rule is the best replacement?",
        ["Open when the person has carried most of the weight for a short time",
         "Open when the robot has been holding the cup for longer than a second",
         "Open when the camera has seen a person standing next to the robot arm",
         "Open when the force on the cup has changed twice instead of only once"], 0,
        "What differs between a sleeve and a hand that holds the cup?",
        "A sleeve causes a short change and carries nothing. A hand takes over the weight and keeps it. Asking for both, "
        "most of the weight and some duration, separates the two. Two brushes would still fool the last rule.",
        topic="handover", level=3),
    mcq("Two cups stand close together. A robot takes the shortest path, and people cannot tell until the last moment "
        "which cup it wants, so they keep reaching for the same one. Which change helps most?",
        ["Bend the path early towards its cup, even if it gets a little longer",
         "Move along the same path faster, so that the robot gets there first",
         "Wait in front of both cups until all the people have left the table",
         "Choose one of the cups by chance, so that no person can get used to it"], 0,
        "What do people need to see, and when?",
        "The shortest path to one cup looks like the path to the other. A path that shows its goal early lets people "
        "adapt. Such motion is called legible. It costs a few centimetres and saves conflicts.",
        diagram="""
 cup A    cup B            cup A    cup B
     \\    /                  |        |
      \\  /                   |        |
       ||   clear late        \\      /   clear early
       ||                      \\    /
     robot                      robot
""",
        analogy="Like using the indicator before turning: the others know early what you are going to do.",
        topic="handover", level=3),
    mcq("A hospital robot predicts how people walk, and the model was trained on healthy adults. In the ward there are "
        "children, crutches and beds on wheels. Its predictions sound certain but are often wrong there. How should the "
        "robot use them?",
        ["To choose smooth paths, while its stopping gap allows for any movement",
         "To set the stopping gap, as a certain prediction makes a large gap useless",
         "To decide who has to step aside, as children move faster than adults do",
         "To set nothing at all, as only a perfect prediction can be used in a robot"], 0,
        "Which of the robot's decisions may depend on a guess that can be wrong?",
        "A wrong guess about comfort costs a detour, and a wrong guess about distance costs an injury. So the gap must "
        "hold whatever the person does within human limits. The prediction may improve everything beyond that.",
        topic="handover", level=4),
    # -------------------------------------------------------------- safe-states
    mcq("What is meant by a 'safe state' of a robot?",
        ["A condition it can reach and stay in without harming anyone",
         "A condition in which it works fastest and makes no mistakes",
         "A condition in which its software has no known errors at all",
         "A condition in which it is always switched off and unplugged"], 0,
        "Think of what a robot should do after something has broken.",
        "When something fails, the robot needs a place to go to: stand still, set the load down, land. Being switched "
        "off can be such a state, but not for every machine.",
        topic="safe-states", level=1),
    mcq("A small drone with four rotors loses contact with its operator at a height of 30 m. Its battery and motors are "
        "fine. Someone proposes to switch its motors off in this case. What is wrong with this kind of 'stop'?",
        ["The drone falls, because only its running motors keep it up",
         "The drone glides down gently, as its rotors act like wings",
         "The drone hovers on the spot, and nobody can reach it there",
         "The drone flies home, although nobody has given an order"], 0,
        "What carries the weight of a drone?",
        "Such a drone has no wings to glide on: without thrust it falls on whatever is below. For a "
        "drone that still works, a safer reaction is to fly back or "
        "to land slowly at a clear spot. What 'stop' means depends on the machine.",
        topic="safe-states", level=1),
    tf("An arm without brakes holds a 10 kg box above a table where people work. Cutting the power to its motors is the "
       "safest way to stop it.",
       False,
       "What was holding the box up?",
       "The motors were holding the box. Without power and brakes, arm and box can come down. Hold the position or set "
       "the box down in a controlled way, clear of people, and use an arm whose brakes close by themselves.",
       topic="safe-states", level=1),
    mcq("The brakes of many robot arms are closed by springs and held open by electric power. Why are they built this way "
        "round?",
        ["A power failure then closes them, and the arm holds its position",
         "A power failure then opens them, and the arm can be moved freely",
         "Electric power is too weak to close a brake as firmly as a spring",
         "A power failure then lights a warning, and somebody closes the brakes"], 0,
        "What happens to such a brake when the cable is cut?",
        "The safe side needs no power: if the electricity fails, the springs press and the arm stays where it is. A brake "
        "that needed power to close would fail together with the motors.",
        analogy="Like an access check that denies by default when the permission service cannot be reached.",
        topic="safe-states", level=2),
    out("""
signals = [0, 1, 2, 5, 6]       # seconds at which a sign of life came
limit = 2                       # stop if silent for longer than this
for last, following in zip(signals, signals[1:]):
    if following - last > limit:
        print("stop at", last + limit)
""",
        ["stop at 4", "stop at 5", "stop at 2", "stop at 7"], 0,
        "Find the gap that is too long. When does the robot run out of patience?",
        "The gap from 2 to 5 is 3 seconds. The robot does not wait for the signal at 5: at 2 + 2 = 4 the limit is "
        "reached, and it stops. A missing message is treated as a failure.",
        question="A robot stops if its control computer is silent for too long. What does this print?",
        diagram="""
0   1   2   3   4   5   6
*   *   *       |   *   *
        |<- 2 ->|
              stop here
""",
        topic="safe-states", level=2),
    tf("After an emergency stop, a robot should wait until a person has looked at the place and starts it on purpose, "
       "instead of moving on by itself when the stop button is released.",
       True,
       "Why was the button pressed, and is that reason gone?",
       "Someone may still be trapped or standing inside. Releasing the button shows only that nobody is pressing it. "
       "A separate, deliberate start lets a person check first.",
       topic="safe-states", level=2),
    fill("A drone starts with a battery at 100%. Flying uses 4% per minute, on the way out and on the way back, over the "
         "same distance. It must land with 20% left. It has to turn round after _____ minutes at the latest (a whole "
         "number).",
         "10",
         "Every minute out must be paid for twice.",
         "80% may be used, and each minute out costs 4% + 4% = 8%. 80 / 8 = 10 minutes. Turning at 20 minutes, when the "
         "battery shows 20%, would leave nothing for the way home. The way to a safe state needs energy too.",
         diagram="""
100% --- 10 min out, 40% ---> 60%
 20% <-- 10 min back, 40% --- 60%
""",
         topic="safe-states", level=3),
    mcq("A robot car drives at 90 km/h in dense traffic when its front camera fails. Its other sensors can guide it "
        "safely for about 20 seconds more. A free hard shoulder begins 200 m ahead, right beside its lane. What is the "
        "best reaction?",
        ["Slow down gently and pull onto the shoulder with the remaining sensors",
         "Brake as hard as possible and stand still in the lane where it is now",
         "Drive on at 90 km/h until the camera works again, and then slow down",
         "Switch everything off at once, so that no wrong command can be given"], 0,
        "90 km/h is 25 m per second. What is behind the car?",
        "Slowing gently from 25 to 15 m/s, it reaches the shoulder in 200 / 20 = 10 s and can stop there within the 20 s. "
        "Standing in a lane invites a rear crash, and driving on uses up the time in which it can still steer. With no "
        "free shoulder in reach, the answer could be another one.",
        topic="safe-states", level=3),
    out("""
camera_fails = 0.01             # each camera, per day
supply_fails = 0.002            # one power supply feeds both

on_paper = camera_fails ** 2    # both cameras, if independent
really = supply_fails + (1 - supply_fails) * on_paper
print(round(really / on_paper))
""",
        ["21", "1", "2", "200"], 0,
        "0.01 squared is 0.0001. Compare that with 0.002.",
        "On paper: 0.0001. Really: 0.002 + about 0.0001 = 0.0021, which is 21 times as much. The shared supply decides "
        "almost alone. Before multiplying failure chances, look for what the parts have in common.",
        question="A robot goes blind only if both of its cameras fail. How many times more likely is this than the simple "
                 "calculation says? What does this print?",
        diagram="""
        supply  0.002      <- one fault, both dark
        /    \\
  camera 1  camera 2       <- 0.01 x 0.01 = 0.0001
""",
        topic="safe-states", level=4),
    mcq("A gripper picks up glass plates at a table, where it could trap a finger, and carries them through a hall. The "
        "power may fail at any moment. Which design covers both dangers best?",
        ["A spring keeps it closed, and a lever opens it by hand without power",
         "A spring opens it at once, so that no finger can ever stay trapped in it",
         "A battery keeps it closed, and it can be opened only from the software",
         "A magnet keeps it closed, and it lets go as soon as the power is gone"], 0,
        "Check each option against both cases: a plate in the air, and a trapped finger.",
        "The spring holds the plate when the power fails, and the lever frees a finger without electricity. Opening by "
        "itself drops the glass. Opening only by software fails exactly when the system is down. Even the best gripper is "
        "no reason to carry glass above people.",
        topic="safe-states", level=4),
    # ------------------------------------------------------------------ testing
    mcq("A team wants to bring a new delivery robot into a busy hospital. In which order should it test?",
        ["Simulation, empty hall, a few trained staff at low speed, one ward",
         "One ward, a few trained staff at low speed, empty hall, simulation",
         "Empty hall, one ward, simulation, a few trained staff at low speed",
         "Simulation, one ward, a few trained staff at low speed, empty hall"], 0,
        "How much harm can a mistake do in each place?",
        "Each stage is more real than the one before and also riskier, so the robot must earn it. Faults that show up in "
        "a simulation or an empty hall hurt nobody. Patients and visitors come last.",
        diagram="""
simulation -> empty hall -> trained staff -> one ward
little harm  ------------------------------->  more harm
""",
        analogy="Like releasing software: your own machine, a staging system, a few colleagues, then some customers.",
        topic="testing", level=1),
    tf("A robot has passed every test in a simulation. This shows that it will also work in the real building.",
       False,
       "Is everything in the building also in the simulation?",
       "A simulation leaves things out: dust on the lens, a loose carpet, people who behave oddly. Passing is a reason to "
       "go on to careful real tests, and not to skip them.",
       topic="testing", level=1),
    out("""
p_fail = 0.1                  # fails in 1 of 10 trials
chance = 1.0
for trial in range(3):
    chance *= 1 - p_fail      # this trial goes well too
print(round(chance, 2))
""",
        ["0.73", "0.9", "0.7", "0.0"], 0,
        "Multiply 0.9 by itself.",
        "0.9 x 0.9 x 0.9 = 0.729. So a robot that fails every tenth time passes a test of three trials in 73% of cases. "
        "Three successes say very little.",
        question="How likely is it that three independent trials all go well? What does this print?",
        topic="testing", level=2),
    fill("Rule of three: after n independent trials without a failure, one can say with 95% confidence that the failure "
         "rate is below about 3/n. A robot has made 600 such trials without a failure. The rule gives a rate below about "
         "1 in _____ (a whole number).",
         "200",
         "Shorten the fraction 3/600.",
         "3/600 = 1/200, or 0.5%. Zero failures do not mean a rate of zero. With 1,000 runs a day, a rate just below this "
         "limit could still mean almost 5 failures a day.",
         diagram="""
clean trials     rate is below (95% confidence)
     30          1 in 10
    300          1 in 100
    600          1 in 200
""",
         topic="testing", level=2),
    mcq("In 400 hours of trials a robot has not touched anyone. The team wants to know which of two versions keeps people "
        "safer, long before there is an accident. What should it count?",
        ["Close calls, such as passing a person at less than the planned gap",
         "Collisions only, since nothing else says anything about safety",
         "Hours of driving, since more hours always mean a safer version",
         "Deliveries per hour, since a faster robot spends less time near people"], 0,
        "Which events point in the same direction as accidents but occur more often?",
        "Both versions have zero collisions, so that number cannot separate them. Close calls are frequent enough to "
        "compare. They are only a stand-in, so check that they really are linked to the harm you fear.",
        topic="testing", level=2),
    mcq("A robot completes 20 independent trials without a failure. A manager says: 'So it fails in fewer than 1 of 100 "
        "runs.' The chance that a robot failing in exactly 1 of 100 runs passes 20 trials is 0.99 to the power 20, about "
        "0.82. What follows?",
        ["The trials hardly test the claim, as a robot that breaks it passes too",
         "The claim is 82% certain, as this is the chance of passing the trials",
         "The claim is proved, as a robot at the limit would have failed by then",
         "The claim is wrong, as a robot without failures has never been built"], 0,
        "Would a robot that is too bad for the claim have been noticed?",
        "A robot right at the limit passes 82 times out of 100, and one that fails 3 in 100 still passes 54 times out of "
        "100. So the result does not separate good from bad. The 0.82 is the chance of passing, not of the claim.",
        topic="testing", level=3),
    out("""
import math
# trials so that a robot failing 1 in 1000
# passes them all with a chance of only 5%
n = math.log(0.05) / math.log(1 - 1 / 1000)
print(round(n, -3))             # to the nearest thousand
""",
        ["3000.0", "1000.0", "20000.0", "2000.0"], 0,
        "The rule 'below 3/n' (95% confidence, no failures seen) gives the same size.",
        "0.999 to the power n is 0.05 at about n = 2994. The quick way: 3/n = 1/1000 gives n = 3000. One thousand clean "
        "trials are not enough: a robot that fails 1 in 1000 passes those in about 37% of cases.",
        question="How many independent trials without a failure are needed? What does this print?",
        topic="testing", level=3),
    mcq("A gripper lifted the same box from the same spot 3,000 times under the same lamp, without one failure. The team "
        "claims a failure rate below 1 in 1000 for the whole warehouse. What is the main weakness?",
        ["The trials say little about other boxes, places and light",
         "The trials are too few, as 3/3000 is larger than 1 in 1000",
         "The trials are not valid, as a gripper wears out over time",
         "The trials should have included at least one planned failure"], 0,
        "How many different situations were tested?",
        "The number is large enough for this one situation. The warehouse has others, and the rule holds only if the "
        "trials are drawn from the real mix. Vary what varies in use: boxes, places, light, people.",
        topic="testing", level=3),
    out("""
p, n = 0.01, 400                # a robot that fails 1 in 100
none = (1 - p) ** n
one = n * p * (1 - p) ** (n - 1)
# is so good a result unlikely (below 5%) for this robot?
print(none < 0.05, none + one < 0.05)
""",
        ["True False", "True True", "False False", "False True"], 0,
        "0.99 to the power 100 is about 0.37. Use its fourth power, and compare 'one' with 'none'.",
        "none is about 0.018. one is about 4 times as large, 0.073, together 0.09. So 400 clean trials speak against a "
        "rate of 1 in 100, but with a single failure they no longer do. One failure means many more trials.",
        question="Let 'none' be the chance of no failure in 400 independent trials, and 'one' the chance of exactly "
                 "one. What does this print?",
        topic="testing", level=4),
    mcq("A robot had 2,000 clean trials. Then its grasping software was replaced, and 50 clean trials followed. The "
        "report says: '2,050 trials without a failure in grasping.' What is the sound judgement?",
        ["Only the 50 count for grasping, as the others tested another program",
         "All 2,050 count for grasping, as the robot and its gripper are the same",
         "None of them count, as every trial loses its value after some weeks",
         "Only the 2,000 count, as 50 trials are too few to be put in a report"], 0,
        "Which program was running in each trial?",
        "For the new grasping software there are 50 trials, which still allow a failure rate of up to about 6% (3/50). "
        "The old ones may still count for parts that the change cannot affect. Repeating old cases, partly in simulation, wins back "
        "evidence faster.",
        analogy="Like quoting the green tests of last month's commit for today's code.",
        topic="testing", level=4),
    fill("In a staged test, a person steps out in front of a robot 1,000 times, and the robot stops too late in 20 of "
         "them. In real use this situation occurs once every 5,000 km. If the test is realistic, the robot stops too "
         "late about once every _____ km (digits only, without a comma).",
         "250000",
         "How many of these situations does it take for one late stop?",
         "20 of 1,000 is 1 in 50. 50 situations need 50 x 5,000 = 250,000 km. Staging the rare case gives an answer in "
         "days instead of years, but both numbers must be right: how often it occurs and how real the staging is.",
         topic="testing", level=4),
    # -------------------------------------------------------------------- trust
    mcq("Why should a robot that works among people keep a log of what it sensed, decided and did?",
        ["So that people can find out later why it acted as it did",
         "So that it can no longer make the same mistake by itself",
         "So that it needs fewer sensors for driving around safely",
         "So that people no longer have to watch it while it works"], 0,
        "Imagine that something went wrong yesterday and nobody saw it.",
        "After an incident, the log shows whether a sensor, a decision or a motor was at fault. It repairs nothing by "
        "itself. Somebody has to read it and act on it.",
        analogy="Like the logs of a server: you want them before the outage, not after it.",
        topic="trust", level=1),
    tf("A cleaning robot uses its camera only to find its way. The pictures can still contain private things, such as "
       "faces, letters or the inside of a bedroom.",
       True,
       "Does a camera know what it is meant for?",
       "The purpose does not change what is in the picture. So it matters whether pictures are stored, where they go, who "
       "can see them and when they are deleted.",
       topic="trust", level=1),
    mcq("A robot brings medicine to the wards. Which behaviour shows too much trust in it?",
        ["A nurse stops reading the labels, since the robot was right for weeks",
         "A nurse reads each label, as the rules of the ward demand for medicine",
         "A nurse carries all the medicine herself, since robots make mistakes",
         "A nurse reports a wrong label, so that the cause of it can be found"], 0,
        "Who would notice the first wrong delivery?",
        "Weeks without a mistake make mistakes look impossible, and the check disappears just when it would be needed. "
        "Carrying everything herself is the opposite: too little trust wastes a useful helper.",
        topic="trust", level=1),
    out("""
from collections import deque
log = deque(maxlen=3)           # keeps only the newest three
for second in range(6):
    log.append(second)
    if second == 4:             # something bumped the robot
        print(list(log))
""",
        ["[2, 3, 4]", "[0, 1, 2]", "[3, 4, 5]", "[0, 1, 2, 3, 4]"], 0,
        "Which three entries are the newest ones at second 4?",
        "Older entries drop out as new ones arrive, so at second 4 the log holds 2, 3 and 4. The moments before an "
        "incident can be saved, while everyday recordings vanish by themselves. That is good for privacy.",
        topic="trust", level=2),
    mcq("A home robot needs only the outline of the rooms to plan its way. Today it sends every camera picture to a "
        "server, which works out the outline and keeps the pictures. The robot's own computer could do this work as well. "
        "Which design respects privacy best?",
        ["Work out the outline on the robot, and drop the pictures at once",
         "Send the pictures as before, but promise to look at them rarely",
         "Send the pictures as before, but store them under a random number",
         "Work out the outline on the robot, and keep the pictures for later"], 0,
        "What cannot leak?",
        "Pictures that were never stored cannot leak or be used for something else. A random number does not help, because "
        "the rooms and faces are still in the picture. The robot needs the outline, so keep only that.",
        topic="trust", level=2),
    fill("A robot raised 200 alarms last month, and 190 of them were false. When the alarm sounds, there is a real danger "
         "in _____ percent of cases (a whole number).",
         "5",
         "How many alarms were real?",
         "10 of 200 are real, which is 5%. People who hear 19 false alarms for each real one tend to stop reacting. "
         "Fewer false alarms can therefore be a gain in safety, provided the real ones are still found.",
         topic="trust", level=2),
    tf("A robot that takes over some of the tasks of a job can change that job a lot without removing it.",
       True,
       "Is a job one task or many?",
       "Most jobs are bundles of tasks. If a robot carries the boxes, people may spend more time on checking, repairs and "
       "customers. Whether there are fewer jobs in the end depends on demand and on choices, not only on the machine.",
       topic="trust", level=2),
    out("""
# (source, what happened, seconds on its own clock)
events = [("robot", "robot brakes", 105),
          ("door", "door opens", 101)]
ahead = {"robot": 5, "door": 0}   # how far each clock is ahead
true_time = {what: t - ahead[src] for src, what, t in events}
print(sorted(true_time, key=true_time.get))
""",
        ["['robot brakes', 'door opens']", "['door opens', 'robot brakes']",
         "['robot brakes']", "[100, 101]"], 0,
        "Correct both times first, then sort.",
        "The robot's 105 is really 100, so it braked before the door opened at 101. The raw times suggest the opposite: "
        "that it braked because of the door. Clocks must be compared before anyone argues about causes.",
        question="After an incident, two logs are put in order. What does this print?",
        diagram="""
own clocks    door 101  ->  robot 105
true time     robot 100 ->  door 101
""",
        topic="trust", level=3),
    mcq("One person watches 30 delivery robots on a screen. If a robot makes a mistake, there are 2 seconds to step in. "
        "The company's plan names this person as responsible for every accident. What is the main flaw?",
        ["The person gets the blame without a real chance to prevent the harm",
         "The person has too little to do with only 30 robots to look after",
         "The robots should share the blame, since they made the decisions",
         "The plan should name two persons, since they can share the 30 robots"], 0,
        "Could anyone do what the plan expects?",
        "Nobody can follow 30 robots, or even 15, and react within 2 seconds. Responsibility needs the means "
        "to act. The robots must handle such moments themselves, and those who design and run the system should answer for that.",
        topic="trust", level=3),
    mcq("A sorting robot is right on 99% of boxes and on 70% of soft bags. The screen shows only: '95% right.' Workers "
        "trust it on everything, and wrong bags get through. Which change helps most?",
        ["Show the figure for each kind of item, and have people check bags",
         "Show no figure at all, and trust the workers to find out themselves",
         "Show the figure for boxes only, as most of the items are boxes",
         "Show the same figure in larger letters, and add a warning sign"], 0,
        "When should a worker look twice?",
        "The average hides where the robot is weak. Trust should follow the reliability for the item at hand: high for "
        "boxes, low for bags. Then the checking goes where it finds something.",
        analogy="Like an average response time that looks fine while one page is always slow.",
        topic="trust", level=3),
    mcq("Robots now bring the shelves, so warehouse staff no longer walk far. The target for items per hour was doubled, "
        "and complaints about sore wrists have risen since. What is the most reasonable reading?",
        ["The walking has gone, but the rest became faster and more uniform",
         "The robots hurt the staff, as they often run into people's wrists",
         "The staff walk too little, and walking is what protects the wrists",
         "The complaints are chance, as robots make every kind of work easier"], 0,
        "Which movements does a person now make more often?",
        "The robot took over the walking, and a doubled target fills the time with more reaching and gripping. That fits "
        "the complaints but does not prove the cause: ask the staff, and see whether a lower target or a change of "
        "tasks helps. Those are choices of the company.",
        topic="trust", level=3),
    mcq("A robot handles all easy cases for months. Operators step in only in rare and hard cases, and they do so ever "
        "more slowly and clumsily. The robot itself has not changed. Which measure goes to the root of this?",
        ["Let operators practise regularly, and warn them early with the full picture",
         "Let operators watch more screens, so that they do not get bored in between",
         "Let the robot hide its doubts, so that the operators do not become nervous",
         "Let the robot call them later, so that they are disturbed as rarely as possible"], 0,
        "What do people lose when they never do the easy cases?",
        "Skill and overview come from doing. The better the automation, the less practice people get, and the harder the "
        "cases that remain for them. Practice, for example in a simulator, and early context work against that.",
        analogy="Like a failover that nobody has rehearsed: it is needed on the worst day and nobody knows the steps.",
        topic="trust", level=4),
    mcq("A robot works in a care home. To explain incidents, the team needs its distances and commands, and pictures only "
        "for the moments around an incident. Residents do not want to be filmed all day. Which plan serves both best?",
        ["Log distances and commands always, and save pictures only around incidents",
         "Log everything always, and tell the residents that this is for their safety",
         "Log nothing at all, and ask the staff after an incident what they remember",
         "Log pictures always, and leave out the distances, as pictures show them too"], 0,
        "Which data are needed when, and which ones reveal people?",
        "Numbers reveal far less than pictures and explain most of what the robot did. A short window of pictures covers "
        "the rest. Agree the plan with the residents, and limit who may look and for how long it is kept.",
        topic="trust", level=4),
]
