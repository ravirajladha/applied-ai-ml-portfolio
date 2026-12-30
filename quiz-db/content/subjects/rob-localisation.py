from helpers import mcq, tf, out, fill, lesson

SUBJECT = "rob-localisation"

TOPICS = [
    ("drift", "Dead reckoning and drift"),
    ("belief", "Belief: a probability for every place"),
    ("grid-filter", "Predict and update on a grid"),
    ("kalman", "The Kalman filter in one dimension"),
    ("particles", "Particle filters"),
    ("landmarks", "Landmarks and matching"),
    ("occupancy", "Occupancy grids"),
    ("slam", "Mapping while localising"),
    ("loop-closure", "Loop closure"),
    ("recovery", "Kidnapping, recovery and choosing a method"),
]

LESSONS = {
    "drift": lesson(
        "Close your eyes and walk across a hall, counting steps. You know roughly where you are, and less so with every "
        "step. A robot that only counts its wheel turns has the same problem.",
        ["Dead reckoning means adding up your own movements from a known start. It needs no map and no outside signal.",
         "Every small error stays in the sum. Nothing takes it out again, so the total error tends to grow with the "
         "distance. This growth is called drift.",
         "Heading is the direction the robot faces. If it is slightly wrong, the robot leaves its line further with every "
         "metre.",
         "For a small heading error, sideways error is about distance x angle, with the angle in radians (1 degree is about "
         "0.017 radians).",
         "Only something outside the robot, such as a landmark on a map, can remove drift that has already built up."],
        example="""
heading wrong by 0.01 radians (about half a degree)

after  10 m     10 x 0.01 = 0.1 m off the line
after 200 m    200 x 0.01 = 2.0 m off the line
""",
        lang="text",
        trap="Calling a tiny heading error harmless because the first metres look perfect. The same angle does more damage "
             "with every metre that follows."),
    "belief": lesson(
        "A robot is rarely certain where it is. In place of one answer it keeps a belief: a list that says how likely each "
        "place is.",
        ["A belief gives every place a probability from 0 to 1. The robot is in one place only, so they add up to 1.",
         "With no information, all places get the same share. That is a flat belief.",
         "A sharp belief puts nearly everything on one place. Sharp means sure, not right: a wrong model can be very sure.",
         "A belief can have two peaks, for example when two corridors look alike. The point halfway between them may be a "
         "bad guess.",
         "For safety, look at the unlikely places too. A small chance of being near a staircase can matter more than the "
         "best guess."],
        example="""
belief = {"kitchen": 0.7, "office": 0.2, "store": 0.1}
print(max(belief, key=belief.get))        # kitchen
print(round(1 - belief["kitchen"], 1))    # 0.3
# 0.3 is the chance that the best guess is wrong
""",
        trap="Reporting the average position of a two-peaked belief. The average can fall in a spot that the belief itself "
             "calls impossible."),
    "grid-filter": lesson(
        "Cut a corridor into cells and give each cell a probability. Two small steps, repeated for ever, then let a robot "
        "find itself.",
        ["Predict: when the robot moves, shift the belief along. Wheels slip, so leave a share behind. The belief spreads "
         "out.",
         "Update: when the robot senses, multiply each cell by the chance of that reading in that cell.",
         "After an update the products no longer add up to 1. Divide each by their total.",
         "One reading rarely settles the question when several cells look alike. A series of moves and readings can.",
         "Never call a reading impossible (probability 0) if the sensor can make mistakes: a cell at 0 cannot be raised by "
         "multiplying."],
        example="""
belief = [0.5, 0.3, 0.2]
fit    = [0.2, 0.2, 0.7]   # chance of this reading per cell
raw = [round(b * f, 2) for b, f in zip(belief, fit)]
print(raw)                               # [0.1, 0.06, 0.14]
print(round(sum(raw), 2))                # 0.3
print(round(raw[2] / sum(raw), 2))       # 0.47
""",
        trap="Forgetting to divide by the total. The products shrink with every reading and are no longer probabilities."),
    "kalman": lesson(
        "If the belief is a single bump, two numbers describe it: the estimate and its variance (how spread out it is). "
        "The Kalman filter updates those two numbers.",
        ["Predict: add the ordered move to the estimate, and add the motion variance Q to the variance P. Moving makes the "
         "robot less sure.",
         "Gain: K = P / (P + R), where R is the variance of the sensor. It lies between 0 and 1.",
         "Update: new estimate = prediction + K x (reading - prediction). New variance = (1 - K) x P.",
         "A small gain keeps close to the prediction: smooth but slow. A large gain follows the reading: quick but "
         "jittery.",
         "The gain compares two doubts. An unsure prediction raises it; a noisy sensor lowers it."],
        example="""
x, P = 50.0, 6.0          # estimate and its variance
z, R = 58.0, 2.0          # reading and its variance
K = P / (P + R)
print(K)                  # 0.75
print(x + K * (z - x))    # 56.0
print((1 - K) * P)        # 1.5
""",
        trap="Reading a large gain as trust in the prediction. It is the other way round: a large gain accepts most of what the "
             "sensor says."),
    "particles": lesson(
        "Suppose the robot could be in several places at once, for all it knows. A particle filter keeps a crowd of guesses "
        "and lets the readings pick the good ones.",
        ["A particle is one complete guess, such as x, y and heading. Many particles close together mean a high probability "
         "there.",
         "Move: every particle makes the robot's move, each with a little noise of its own.",
         "Weigh: a particle gets a large weight if the reading is likely from its place. Then divide by the total weight.",
         "Resample: draw a new crowd, with chances equal to the weights. Good guesses are copied, poor ones vanish.",
         "Resampling only copies. If no particle is near the true place, the filter cannot find it that way."],
        example="""
particles   A     B     C
weights     0.2   0.7   0.1      drawn 10 times

expected copies:  A 2,  B 7,  C 1
new weights: all equal, the copies now carry the message
""",
        lang="text",
        trap="Using a small crowd in a large building. If no guess starts near the truth, the best of the wrong guesses "
             "wins and looks convincing."),
    "landmarks": lesson(
        "Sailors used lighthouses. A robot uses signs, pillars or corners: things that stay put, can be recognised and are "
        "marked on its map.",
        ["A landmark is a fixed thing with a known place on the map. Measuring the distance or direction to it tells the "
         "robot about its own place.",
         "On a floor, one distance leaves a whole circle of possible places. Two distances usually leave two points. A "
         "third landmark, or common sense, picks one.",
         "Matching means deciding which landmark on the map you are looking at. A simple rule is to take the one closest to "
         "where you expected it.",
         "A wrong match pulls the estimate to a wrong place and makes the robot surer at the same time.",
         "The pattern of several landmarks, such as their spacing, is harder to confuse than a single one."],
        example="""
marks = {"sign": 20.0, "pillar": 26.0}   # places on the map
guess, ahead = 11.0, 8.0
seen_at = guess + ahead                  # 19.0
best = min(marks, key=lambda m: abs(marks[m] - seen_at))
print(best)                              # sign
print(marks[best] - ahead)               # 12.0
""",
        trap="Trusting the nearest match when several landmarks look alike and the robot is unsure by more than the gap "
             "between them. The nearest can easily be the neighbour."),
    "occupancy": lesson(
        "How do you store a map that a robot can drive by? Cut the floor into small squares and note for each how likely it "
        "is that something stands there.",
        ["An occupancy grid stores one probability per cell: near 0 is free, near 1 is occupied, around 0.5 is unknown.",
         "A laser beam that hits something is evidence for free in the cells it crossed and for occupied in the cell where "
         "it ended.",
         "A beam says nothing about the cells behind the thing it hit.",
         "Readings can be wrong, so a cell collects evidence over many beams. A common way is a score per cell: add for a "
         "hit, subtract for a pass.",
         "Smaller cells show finer detail but cost memory: halving the side gives four times as many cells."],
        example="""
robot in cell 0, beam to the right, ends in cell 3

cell      0      1      2      3        4        5
learned   robot  free   free   occupied nothing  nothing
""",
        lang="text",
        trap="Treating unknown as free. Nobody has looked there yet, so a planner that drives in at full speed is "
             "guessing."),
    "slam": lesson(
        "To draw a map you must know where you stand. To know where you stand you need a map. A robot in a new building has "
        "neither, and must work out both together.",
        ["SLAM stands for simultaneous localisation and mapping: building the map and finding your place in it at the same "
         "time.",
         "Everything the robot sees is drawn from where it believes it is. A wrong position puts a perfectly measured wall "
         "in the wrong place.",
         "Things seen from the same wrong position are shifted together. Distances between them can still be right.",
         "Without an outside reference, the map is relative to the start. It has the right shape but no address in the "
         "world.",
         "Seeing an old wall from a drifted position draws it a second time, next to the first."],
        example="""
believed, real = 30, 33       # metres along a hall
lamp_ahead = 6                # measured without error
print(believed + lamp_ahead)  # drawn at 36
print(real + lamp_ahead)      # stands at 39
""",
        trap="Judging the map by how well the robot agrees with it. Both were built from the same path, so they can agree "
             "and both be wrong."),
    "loop-closure": lesson(
        "You walk through an unknown town and suddenly see the fountain you started from. Now you know how far your mental "
        "map was off. Robots use the same trick.",
        ["A loop closure is the moment a robot recognises a place it has mapped before.",
         "The gap between where it thinks it is and where that place was drawn shows the drift that built up on the way.",
         "The error did not appear in the last metre. The correction is shared out along the whole loop, so earlier "
         "positions and walls move too.",
         "A false loop closure joins two different places that look alike. It bends the map and can ruin parts that were "
         "right.",
         "So check before you accept: do the shapes line up, and does the link agree with the rest of the path?"],
        example="""
positions along a loop, last one should be 0
estimate      0     7    14     6
correction    0    -2    -4    -6      grows along the way
corrected     0     5    10     0
""",
        lang="text",
        trap="Accepting a loop because two pictures look alike. Office corridors repeat, and one false link can do more harm "
             "than many missed ones."),
    "recovery": lesson(
        "Someone lifts a robot and puts it down in another room. It is now sure of a wrong place. Good systems notice, and "
        "the choice of method decides whether they can recover.",
        ["Tracking starts from a known place. Global localisation starts with no idea. The kidnapped robot is worse off: it "
         "is sure and wrong.",
         "The sign of being lost is a poor fit between readings and map that lasts, not one odd reading.",
         "To recover, some belief must lie elsewhere. Particle filters add a few random particles for this.",
         "A plain Kalman filter keeps one bump. It suits a known start and one likely place, and needs little computing.",
         "Particle filters and grids can hold several places at once, at a higher cost. If there is no map yet, the robot "
         "needs SLAM."],
        example="""
known start, one likely place, small chip   Kalman filter
map known, start unknown                    particle filter
small area, few cells                       grid
no map yet                                  SLAM
""",
        lang="text",
        trap="Choosing by average accuracy alone. A method that is precise on good days but sometimes gets lost for good can "
             "be the worse choice."),
}

QUESTIONS = [
    # ---------- drift ----------
    mcq("A robot without a map or GPS works out its position by adding up its own wheel movements from a known start. This is "
        "called dead reckoning. Why does its position error tend to grow with the distance driven?",
        ["Every small error stays in the sum, and nothing from outside takes it out",
         "The wheels turn faster and faster, so each new reading is worse than the last",
         "The start position is forgotten on the way, so the sum begins again at zero",
         "Long distances have too many digits, so the computer rounds them to metres"], 0,
        "Think of a running total in which each entry is slightly off.",
        "The estimate is a running sum. Each step adds its own small error, and without an outside check no error is ever "
        "removed. The total error therefore tends to grow.",
        analogy="Like keeping a bank balance by memory: every forgotten coffee stays in the difference until you look at a "
                "statement.",
        topic="drift", level=1),
    out("real = 100       # cm the robot really moves per step\n"
        "counted = 102    # cm the robot believes it moves\n"
        "for steps in (1, 10, 50):\n"
        "    print(steps, steps * (counted - real))",
        ["1 2\n10 20\n50 100", "1 2\n10 2\n50 2", "1 2\n10 12\n50 52", "1 102\n10 1020\n50 5100"], 0,
        "How many cm is the robot wrong after one step, and what happens to that error on the next step?",
        "Each step adds 2 cm of error and none is removed: 2, 20, 100 cm. An error of 2 cm that stayed at 2 cm would need "
        "something outside the robot to correct it.",
        topic="drift", level=1),
    tf("A robot faces 1 degree to the left of where it thinks it faces, and drives straight ahead. The further it drives, the "
       "further it is from its intended line.",
       True,
       "Picture two straight lines that leave the same point at a small angle.",
       "Two lines that start together at a small angle keep moving apart. The angle stays the same, but the sideways gap "
       "grows with every metre.",
       diagram="""
                              ___---  real path
                  ___---            |
      ___---                        |  gap
start ------------------------------  intended line
      the angle is fixed, the gap grows
""",
       topic="drift", level=1),
    fill("For a small heading error, the sideways error is about distance x angle, with the angle in radians. A cart's heading "
         "is wrong by 0.02 radians and it drives 150 m straight on. It ends about ____ m to the side of its line (a whole "
         "number).",
         "3",
         "One multiplication, and the units are already right.",
         "150 x 0.02 = 3 m. An error of 0.02 radians is only about 1.1 degrees, yet 3 m is more than the width of most "
         "corridors.",
         topic="drift", level=2),
    out("import math\n"
        "d = 100                                # metres driven\n"
        "along = d * 0.01                       # wheel size 1% wrong\n"
        "side = d * math.sin(math.radians(6))   # heading 6 degrees off\n"
        "print(round(along), round(side))",
        ["1 10", "1 6", "1 1", "1 0"], 0,
        "One degree is about 0.017 radians, and for small angles the sine is close to the angle in radians.",
        "6 degrees is about 0.105 radians, so the robot is about 100 x 0.105 = 10 m to the side, but only 1 m wrong along the "
        "way. Reading 6 degrees as 6% would give 6 m, which is too little.",
        topic="drift", level=2),
    mcq("A robot must drive to a goal 200 m away, almost in a straight line. It makes the same mistake, a turn that is 3 degrees "
        "too wide, either after the first metre or one metre before the end. It does not notice. In which case does it end further from its goal?",
        ["After the first metre, as nearly all of the way is then driven in a wrong direction",
         "Near the end, as there is then no distance left in which the error could average out",
         "Equally far in both cases, as the angle of the mistake is the same 3 degrees each time",
         "Neither, as a wrong turn changes only the heading and leaves the position untouched"], 0,
        "For how many metres does each mistake act?",
        "A heading error acts on every metre driven after it. 199 m at 3 degrees gives about 10 m of sideways error; 1 m gives "
        "about 5 cm.",
        topic="drift", level=2),
    out("heading = 0      # milliradians\n"
        "side = 0         # millimetres off the line\n"
        "for metre in range(1, 9):\n"
        "    heading += 1        # the heading error itself grows\n"
        "    side += heading     # 1 m at 1 milliradian = 1 mm\n"
        "    if metre in (4, 8):\n"
        "        print(metre, side)",
        ["4 10\n8 36", "4 10\n8 20", "4 4\n8 8", "4 6\n8 28"], 0,
        "Write down the heading after each metre, then add those headings up.",
        "After 4 m: 1 + 2 + 3 + 4 = 10. After 8 m: 1 + 2 + ... + 8 = 36. Twice the distance gives over three times the "
        "sideways error, because the heading error grows too. 6 and 28 come from adding the heading before it is raised.",
        topic="drift", level=3),
    mcq("A robot drives the same straight 100 m ten times, using only its wheel counts. It ends between 1.5 m left and 1.4 m "
        "right of the line, a different spot each time, and on average close to the line. Which remedy can keep it near the "
        "line on every drive?",
        ["Checking landmarks on the way, as each drive builds up an error of its own",
         "Subtracting the average end error, as this removes the drift from each drive",
         "Correcting the wheel sizes, as unequal wheels explain ends on both sides",
         "Averaging the counts of ten drives, as the errors of the drives cancel out"], 0,
        "Is there a fixed amount that you could take away from every drive?",
        "The average end error is near 0, so there is nothing fixed to subtract. Unequal wheels would pull to the same side each "
        "time. What remains is chance, different on each drive, and only a check from outside during the drive can catch it.",
        diagram="""
end points of ten drives, seen from above

left  1.5 m          line          right 1.4 m
  x    x   x    x      |  x   x    x   x     x
""",
        topic="drift", level=3),
    mcq("A robot counts its wheel turns. You add a compass that gives the heading with small random errors and no lasting bias. "
        "There is still no map. What happens to the drift in position?",
        ["It still grows, but more slowly, because heading errors no longer build up",
         "It stops, because the heading was the only source of a growing position error",
         "It stays the same, because a compass gives no information about the position",
         "It grows faster, because the errors of the compass are added to the wheel errors"], 0,
        "Which of the errors does the compass correct, and which sum is still never checked?",
        "The compass checks the heading, so the worst source of drift no longer accumulates. The distance is still a sum of "
        "wheel readings and small sideways errors that nothing checks, so the position keeps drifting, only more slowly.",
        topic="drift", level=4),
    # ---------- belief ----------
    mcq("A robot's belief is a list with one probability per place. For four rooms in a row it is now [0.1, 0.2, 0.6, 0.1]. How "
        "should you read it?",
        ["Room 3 is the best guess, with a 40% chance that the robot is in another room",
         "The robot is in room 3, because 0.6 is the largest number and more than half",
         "The robot has spent 60% of its time in room 3 and the rest in the other rooms",
         "The robot stands between rooms 2 and 3, somewhat closer to the third room"], 0,
        "What do the other three numbers add up to?",
        "The numbers say how sure the robot is, not where it has been. 0.6 on room 3 makes it the best guess, and the "
        "remaining 0.1 + 0.2 + 0.1 = 0.4 is the chance that this guess is wrong.",
        diagram="""
room 1  #            0.1
room 2  ##           0.2
room 3  ######       0.6
room 4  #            0.1
""",
        topic="belief", level=1),
    fill("A robot is switched on in a building with 20 rooms. It has no information at all, so its belief gives every room the "
         "same probability. That is ____ percent per room (a whole number).",
         "5",
         "The shares of all rooms together make 100 percent.",
         "100 / 20 = 5 percent. A flat belief like this is the honest start when nothing is known; readings will sharpen it.",
         topic="belief", level=1),
    out('belief = {"lift": 0.55, "stairs": 0.15, "lab": 0.30}\n'
        "best = max(belief, key=belief.get)\n"
        'stop = belief["stairs"] > 0.10    # falling is costly\n'
        "print(best, stop)",
        ["lift True", "lift False", "stairs True", "stairs False"], 0,
        "The two lines ask different questions: which place is most likely, and is one place likely enough to worry about?",
        "The most likely place is the lift. The chance of being at the stairs is 0.15, which is above the limit of 0.10, so the "
        "robot stops. A belief lets it act on a danger that is not its best guess.",
        topic="belief", level=1),
    out("belief = [0.5, 0.0, 0.0, 0.0, 0.5]    # cells 0 to 4\n"
        "mean = sum(cell * p for cell, p in enumerate(belief))\n"
        "print(mean, belief[int(mean)])",
        ["2.0 0.0", "2.0 0.5", "2.5 0.0", "0.0 0.5"], 0,
        "Work out the average cell first, then look up what the belief says about that cell.",
        "The average is 0 x 0.5 + 4 x 0.5 = 2.0, and cell 2 has probability 0. With two peaks, the average can be a place "
        "where the robot surely is not.",
        analogy="Half of your users live in Delhi and half in Chennai. The average location is a field somewhere in the middle "
                "of India.",
        topic="belief", level=2),
    tf("A robot's belief puts 0.99 on one cell. This proves that the robot is really in that cell.",
       False,
       "Where does the number 0.99 come from?",
       "The belief is computed from a model of the motion and the sensor. If the model is wrong, for example about how often "
       "the sensor fails, the belief can be very sharp and still be in the wrong place.",
       topic="belief", level=2),
    out('belief = {"east1": 0.4, "west1": 0.3, "west2": 0.3}\n'
        "room = max(belief, key=belief.get)\n"
        'west = belief["west1"] + belief["west2"]\n'
        "print(room, west > 0.5)",
        ["east1 True", "east1 False", "west1 True", "west2 False"], 0,
        "One line asks about a single room, the other about a whole wing.",
        "The most likely room is east1 with 0.4, yet the west wing holds 0.3 + 0.3 = 0.6. The best room and the best wing "
        "disagree, so first ask which question matters: 'which door?' or 'which wing?'",
        topic="belief", level=3),
    fill("A belief for a robot on a floor has one cell for every combination of x, y and heading. To be more precise, you cut "
         "each of the three steps in half. The number of cells grows by a factor of ____ (a whole number).",
         "8",
         "What happens to the count along each of the three axes?",
         "Twice as many steps along x, twice along y and twice along the heading: 2 x 2 x 2 = 8. This is why fine grids over "
         "large buildings become expensive.",
         topic="belief", level=3),
    mcq("In a test with a known true position, a robot gives its best cell a probability of 0.9 on average. It really is in that "
        "cell only 60% of the time. Which explanation fits?",
        ["Its models assume less noise in motion or sensing than there really is",
         "Its models assume more noise in motion or sensing than there really is",
         "Its belief is rescaled after each reading, which raises the best cell",
         "Its grid is too fine, so the probability is spread over too many cells"], 0,
        "Is the robot too sure or too unsure? Which wrong assumption leads there?",
        "It is overconfident. A model that trusts its wheels or readings too much sharpens the belief more than the evidence "
        "allows. Too much assumed noise, or a very fine grid, would lower the 0.9 and not raise it. Rescaling only makes the "
        "probabilities add up to 1.",
        analogy="A forecaster who says '90% sure' and is right 6 times in 10 trusts the sources too much.",
        topic="belief", level=4),
    # ---------- grid-filter ----------
    mcq("A robot knows this corridor but not where in it it stands: all six cells are equally likely. Its sensor, which is usually "
        "right, now reports 'door'. What happens to the belief?",
        ["Cells 1 and 4 go up by the same amount, and the rest go down",
         "Cell 1 goes up, as it is the first door, and the rest go down",
         "All six go up a little, as the robot now knows more than before",
         "Cells 1 and 4 share all the belief, and the rest drop to zero"], 0,
        "Which cells explain the reading well? And is the sensor always right?",
        "Both door cells explain the reading equally well, so both rise and share the lead. The probabilities must still add "
        "up to 1, so the others fall. They do not reach zero, because the sensor is only usually right.",
        code="cell      1      2      3      4      5      6\n"
             "          door   wall   wall   door   wall   wall",
        lang="text", topic="grid-filter", level=1),
    out("belief = [0.25, 0.25, 0.25, 0.25]\n"
        "fit = [0.8, 0.2, 0.2, 0.8]   # chance of this reading per cell\n"
        "raw = [b * f for b, f in zip(belief, fit)]\n"
        "total = sum(raw)\n"
        "print([round(r / total, 2) for r in raw])",
        ["[0.4, 0.1, 0.1, 0.4]", "[0.2, 0.05, 0.05, 0.2]", "[0.8, 0.2, 0.2, 0.8]", "[0.5, 0.0, 0.0, 0.5]"], 0,
        "Multiply cell by cell, add the results, then divide each by that total.",
        "The products are 0.2, 0.05, 0.05 and 0.2, with a total of 0.5. Divided by 0.5 they become 0.4, 0.1, 0.1 and 0.4, "
        "which add up to 1. The raw products alone are not probabilities yet.",
        topic="grid-filter", level=1),
    tf("A robot knows its cell exactly. It then drives ten cells with wheels that sometimes slip, and does not use its sensors. "
       "It is now less sure of its position than before.",
       True,
       "Does the robot know how often its wheels slipped?",
       "Each move may or may not have worked fully, so the belief spreads over several cells. Moving blurs a belief; only a "
       "reading can sharpen it again.",
       diagram="""
before       |          #
             |          #
             +------------------------------
after        |                    #
             |                  # # #
             +------------------------------
""",
       topic="grid-filter", level=1),
    fill("A robot surely stands in cell 1. It is told twice to move one cell to the right. Each order works with probability 0.8, "
         "whatever happened before; otherwise the robot stays where it is. The probability that it ends in cell 2 is ____ percent (a whole number).",
         "32",
         "In how many different orders can one success and one failure happen?",
         "Success then failure: 0.8 x 0.2 = 0.16. Failure then success: 0.2 x 0.8 = 0.16. Together 0.32, so 32 percent. "
         "Counting only one of the two orders gives 16.",
         diagram="""
cell 1   both fail       0.2 x 0.2        = 0.04
cell 2   one works       2 x 0.8 x 0.2    = 0.32
cell 3   both work       0.8 x 0.8        = 0.64
""",
         topic="grid-filter", level=2),
    out("belief = [0.5, 0.5, 0.0, 0.0]\n"
        "after = [0.0] * 4\n"
        "for cell in range(3):\n"
        "    after[cell] += 0.2 * belief[cell]       # wheels slip\n"
        "    after[cell + 1] += 0.8 * belief[cell]   # one cell on\n"
        "print([round(p, 2) for p in after])",
        ["[0.1, 0.5, 0.4, 0.0]", "[0.0, 0.5, 0.5, 0.0]", "[0.1, 0.4, 0.4, 0.0]", "[0.4, 0.5, 0.1, 0.0]"], 0,
        "Cell 1 receives something from two places. Which?",
        "Cell 0 keeps 0.2 x 0.5 = 0.1. Cell 1 gets 0.8 x 0.5 = 0.4 from cell 0 and keeps 0.1 of its own: 0.5. Cell 2 gets 0.4. "
        "A clean shift to [0, 0.5, 0.5, 0] would mean wheels that never slip.",
        topic="grid-filter", level=2),
    mcq("A grid filter repeats two steps: predict, when the robot moves, and update, when it reads a sensor. What does each step "
        "do to the belief?",
        ["Predict shifts and spreads it; update multiplies it by how well each cell fits",
         "Predict multiplies it by how well each cell fits; update shifts and spreads it",
         "Predict picks the most likely cell; update moves that cell to match the reading",
         "Predict sharpens it by using the map; update spreads it by the sensor's noise"], 0,
        "Which step uses the wheel orders, and which one the reading?",
        "Moving carries the probability to other cells and blurs it, since moves are not exact. Sensing reweights the cells and "
        "usually sharpens the belief. The filter never has to settle for one cell.",
        topic="grid-filter", level=2),
    out("door = [1, 0, 1, 1, 0, 0]     # 1 = this cell has a door\n"
        "seen = [1, 1, 0]   # it moves one cell right between looks\n"
        "for start in range(4):\n"
        "    if door[start:start + 3] == seen:\n"
        "        print(start, start + 2)",
        ["2 4", "0 2", "3 5", "2 2"], 0,
        "Find the place where the pattern door, door, no door occurs in the row.",
        "Only cells 2, 3, 4 read door, door, no door. So the robot started in cell 2 and is now in cell 4. One reading fitted "
        "three cells; three readings with known moves leave a single answer.",
        analogy="One word rarely identifies a song. Three words in a row usually do.",
        topic="grid-filter", level=2),
    out("belief = [0.8, 0.2]\n"
        "fit = [0.1, 0.4]      # chance of this reading per cell\n"
        "raw = [b * f for b, f in zip(belief, fit)]\n"
        "print([round(r / sum(raw), 2) for r in raw])",
        ["[0.5, 0.5]", "[0.2, 0.8]", "[0.8, 0.2]", "[0.08, 0.08]"], 0,
        "The belief favours one cell four to one. What does the reading say?",
        "The belief is 4 to 1 for cell 0; the reading is 4 to 1 for cell 1. The products are 0.08 and 0.08, so the result is a "
        "tie: 0.5 each. The reading alone would say [0.2, 0.8], the old belief alone [0.8, 0.2].",
        topic="grid-filter", level=3),
    mcq("After an update, the products of all cells are 0, and the program fails when it divides by their total. The map is "
        "correct and the belief added up to 1 before. What is the most likely cause?",
        ["The sensor model calls a reading impossible that a real sensor does give at times",
         "The belief was too flat, so that every product was too small for the computer to store",
         "The sensor chances did not add up to 1 over all cells, which cancelled the whole belief",
         "The reading was so common that it fitted every cell, so no cell was left as the winner"], 0,
        "Which factor makes a product exactly 0 when the belief was not?",
        "A chance of exactly 0 in the model removes a cell for good. If a false reading then rules out all cells that still had "
        "belief, nothing is left. Models therefore keep a small chance for odd readings in every cell. The chances of one reading "
        "need not add up to 1 over the cells: the rescaling takes care of that.",
        topic="grid-filter", level=3),
    mcq("A robot is parked and updates its belief with 50 laser scans per second. A person stands in front of it. After a few "
        "seconds the belief is very sharp and in a wrong place. Which change addresses the cause?",
        ["Update only after the robot has moved a little, so near-copies are not counted as fresh evidence",
         "Update more often while parked, so the errors of the single scans get the chance to average out",
         "Use smaller cells, so the belief has enough room to show the place where the robot is standing",
         "Run the predict step between two scans with the full motion noise, as if the robot were driving"], 0,
        "Do 50 scans of the same person say 50 different things?",
        "The filter multiplies the scans as if each were independent evidence. Scans of an unchanged scene share the same "
        "disturbance, so one wrong clue is counted hundreds of times. More scans make it worse, and false motion noise blurs "
        "the belief without a reason.",
        topic="grid-filter", level=4),
    out("fit = [0.9, 0.1, 0.9]      # chance of 'door' per cell\n"
        "def move(b):               # exactly one cell right\n"
        "    return [0.0] + b[:-1]\n"
        "def look(b):\n"
        "    raw = [p * f for p, f in zip(b, fit)]\n"
        "    return [round(r / sum(raw), 1) for r in raw]\n"
        "start = [0.5, 0.5, 0.0]    # it moves, then sees a door\n"
        "print(look(move(start)))\n"
        "print(move(look(start)))",
        ["[0.0, 0.1, 0.9]\n[0.0, 0.9, 0.1]", "[0.0, 0.1, 0.9]\n[0.0, 0.1, 0.9]",
         "[0.0, 0.9, 0.1]\n[0.0, 0.1, 0.9]", "[0.0, 0.5, 0.5]\n[0.0, 0.5, 0.5]"], 0,
        "In each case, to which cells is the reading applied: the ones before the move or after it?",
        "Right order: the move gives [0, 0.5, 0.5], and the door then favours cell 2. Wrong order: the door is applied to the "
        "old cells and favours cell 0, which then shifts to cell 1. A reading must be applied to the position at which it was "
        "taken; mixed-up timing gives a sure and wrong belief.",
        topic="grid-filter", level=4),
    # ---------- kalman ----------
    mcq("A Kalman filter corrects its predicted position with\n\nnew = prediction + K x (reading - prediction)\n\nK is called the "
        "gain and lies between 0 and 1. What does a gain close to 1 mean?",
        ["The filter goes almost all the way to the reading",
         "The filter keeps its prediction almost unchanged",
         "The filter meets the reading at the halfway point",
         "The filter has become almost sure of its position"], 0,
        "Put K = 1 into the formula and simplify.",
        "With K = 1 the formula gives new = reading. With K = 0 it gives new = prediction. The gain says how much of the "
        "difference to accept, not how sure the filter is overall.",
        diagram="""
prediction                         reading
    |------------------------------->|
   K=0            K=0.5             K=1
""",
        topic="kalman", level=1),
    out("prediction, reading = 20.0, 28.0\n"
        "for gain in (0.0, 0.25, 1.0):\n"
        "    print(prediction + gain * (reading - prediction))",
        ["20.0\n22.0\n28.0", "28.0\n26.0\n20.0", "20.0\n24.0\n28.0", "0.0\n2.0\n8.0"], 0,
        "How large is the difference, and how much of it does each gain accept?",
        "The difference is 8. A gain of 0 accepts none of it (20), 0.25 accepts a quarter (22) and 1 accepts all of it (28).",
        topic="kalman", level=1),
    fill("A filter predicts that a robot is at 10 m. Its sensor says 20 m. The filter corrects itself with new = prediction + "
         "K x (reading - prediction) and arrives at 16 m. Its gain K was ____ percent (a whole number).",
         "60",
         "How far apart are prediction and reading, and how much of that way did the filter go?",
         "The reading is 10 m away from the prediction and the filter moved 6 m of that: 6 / 10 = 60 percent. A gain above 50 "
         "percent means that the filter trusts the reading more than its prediction.",
         topic="kalman", level=1),
    fill("Variance says how spread out a belief is. A predicted position has variance P = 20, the sensor has variance R = 5. The "
         "gain is K = P / (P + R) and the variance after the update is (1 - K) x P. That is ____ (a whole number).",
         "4",
         "Work out the gain first; it is close to 1.",
         "K = 20 / 25 = 0.8, so the new variance is 0.2 x 20 = 4. This is below both 20 and 5: prediction and reading together "
         "are better than either alone.",
         topic="kalman", level=2),
    out("x, var = 10.0, 3.0\n"
        "x, var = x + 5.0, var + 1.0       # drives 5 m; adds variance 1\n"
        "gain = var / (var + 4.0)          # the sensor has variance 4\n"
        "x = x + gain * (17.0 - x)         # the sensor says 17\n"
        "var = (1 - gain) * var\n"
        "print(gain, x, var)",
        ["0.5 16.0 2.0", "0.5 13.5 2.0", "0.5 17.0 2.0", "0.5 16.0 4.0"], 0,
        "Follow the two numbers x and var through the move before you work out the gain.",
        "After the move x = 15 and var = 4. The gain is 4 / (4 + 4) = 0.5, so x = 15 + 0.5 x 2 = 16 and var = 0.5 x 4 = 2. "
        "Leaving out the move would give 13.5.",
        diagram="""
          x      variance
start     10     3
move      15     4      less sure
reading   16     2      surer again
""",
        topic="kalman", level=2),
    tf("In a Kalman filter the gain is P / (P + R), where P is the variance of the prediction and R that of the sensor. If you "
       "replace the sensor by a noisier one and tell the filter so, the gain falls.",
       True,
       "Which of the two letters changes, and where does it stand in the fraction?",
       "A noisier sensor has a larger R. R stands only in the bottom of the fraction, so the gain falls and the filter relies "
       "more on its prediction.",
       topic="kalman", level=2),
    mcq("A robot stands still, yet its Kalman estimate jumps about with every noisy reading. The gain is P / (P + R), with P the "
        "variance of the prediction and R the sensor variance you entered. Which change calms the estimate?",
        ["Enter a larger R, so that the gain becomes smaller",
         "Enter a smaller R, so that the gain becomes smaller",
         "Enter a larger R, so that the gain becomes larger",
         "Enter more motion noise, so that the gain becomes smaller"], 0,
        "Should each reading move the estimate more or less? Then see how R acts on the fraction.",
        "Jumping about means that each reading is accepted too much: the gain is too large. A larger R lowers it. More motion "
        "noise would raise P and with it the gain. The price of a small gain is a slower reaction to real moves.",
        topic="kalman", level=2),
    out("var, noise = 12.0, 12.0      # robot stands still\n"
        "for reading in range(3):\n"
        "    gain = var / (var + noise)\n"
        "    var = (1 - gain) * var\n"
        "    print(round(gain, 2), round(var, 1))",
        ["0.5 6.0\n0.33 4.0\n0.25 3.0", "0.5 6.0\n0.5 3.0\n0.5 1.5",
         "0.5 6.0\n0.25 3.0\n0.12 1.5", "0.5 6.0\n0.67 8.0\n0.75 9.0"], 0,
        "In the second round, the filter compares its new, smaller variance with the same sensor noise.",
        "Round 2: 6 / (6 + 12) = 1/3, variance 4. Round 3: 4 / (4 + 12) = 1/4, variance 3. The gains 1/2, 1/3, 1/4 are those of "
        "a running average: each new reading moves the estimate less, because more is already known.",
        topic="kalman", level=3),
    mcq("An engineer sets the motion variance Q of a Kalman filter to 0, because the wheels 'hardly ever slip'. Each move adds Q to "
        "the variance of the estimate. In the first minutes the robot tracks well. After an hour its estimate is far off, "
        "although the sensor is fine. Why?",
        ["Its variance shrank towards 0, so the gain did too, and the readings hardly count",
         "Its variance grew without limit, so the gain did too, and the noise took over",
         "Its gain stayed at the first value, so the filter could not react to new slips",
         "Its sensor variance fell with each reading, so the prediction was ignored"], 0,
        "What do the updates do to the variance if no move ever raises it again?",
        "Every update lowers the variance, and with Q = 0 nothing raises it. The gain P / (P + R) goes towards 0, so the filter "
        "follows its wheels and ignores a good sensor. A little motion noise keeps it listening.",
        analogy="A colleague who never admits doubt stops listening after a while, even to good evidence.",
        topic="kalman", level=3),
    tf("A standard one-dimensional Kalman filter with fixed noise settings gets a reading that is far from its prediction. Because "
       "of this surprise, the variance it reports after the update is larger than it would be after an expected reading.",
       False,
       "Does the reading itself appear in P / (P + R) or in (1 - K) x P?",
       "The variance is worked out from P and R alone, so the reported certainty is the same for any reading. The filter will not "
       "tell you that it is surprised: you must watch the differences between readings and predictions yourself.",
       topic="kalman", level=3),
    out("for var in (0.1, 100.0):              # two different starts\n"
        "    for _ in range(50):\n"
        "        var = var + 1.0               # move adds variance 1\n"
        "        gain = var / (var + 2.0)      # sensor variance 2\n"
        "        var = (1 - gain) * var\n"
        "    print(round(gain, 2))",
        ["0.5\n0.5", "0.0\n0.0", "0.35\n0.98", "0.0\n1.0"], 0,
        "Look for a variance that comes back to itself after one move and one update.",
        "If the variance before the update is 2, the gain is 2 / 4 = 0.5, the variance falls to 1, and the next move brings it "
        "back to 2. Both starts end in this balance. It depends on the two noise levels, not on the start. The gain does not go "
        "to 0, because every move adds new doubt.",
        topic="kalman", level=4),
    mcq("A robot drives steadily away from the zero point of a corridor. A Kalman filter predicts each step from the wheels and corrects it with a sensor "
        "that measures the position directly. Over thousands of steps, 'reading minus prediction' is not spread around 0: it "
        "averages +0.5 m. Which fault explains this?",
        ["The wheels count each step too short, so every new prediction falls behind once more",
         "The sensor sits 0.5 m too far forward, so every reading is too large by that amount",
         "The sensor variance is set too low, so every single reading is trusted far too much",
         "The start variance was set too high, so the filter has still not settled down by now"], 0,
        "After many corrections, where does the estimate settle under each fault, and what is then left of the difference?",
        "A fault in the motion model comes back with every step, so the readings always lie ahead. A fixed sensor offset does not "
        "show up here: the estimate follows the readings, ends 0.5 m wrong itself, and the difference goes back to 0. So watch "
        "this difference, but remember that a mean of 0 does not prove the position right.",
        diagram="""
steady state, true position = 0
                  prediction   reading   difference
wheels too short     behind       0       stays > 0
sensor offset        +0.5       +0.5          0
""",
        topic="kalman", level=4),
    # ---------- particles ----------
    mcq("A particle filter tracks a robot that drives on a floor. What is one particle?",
        ["One full guess of the robot's state: a position and a heading",
         "One point that the laser has measured on a wall of the room",
         "One cell of the map, together with the chance that it is free",
         "One wheel reading, together with the time at which it came in"], 0,
        "The filter answers 'where could I be?' with a crowd of ... what?",
        "Each particle says: perhaps the robot is here and faces that way. Hundreds of such guesses together describe the "
        "belief: where many of them gather, the robot is likely to be.",
        analogy="Like many friends each putting one pin on a city map to say where they think you are.",
        topic="particles", level=1),
    out('particles = ["hall", "lab", "hall", "hall", "lift"]   # equal weights\n'
        'in_hall = particles.count("hall")\n'
        "print(in_hall / len(particles))",
        ["0.6", "3.0", "0.33", "1.0"], 0,
        "What share of the guesses is in the hall?",
        "3 of 5 particles are in the hall: 0.6. With equal weights, the share of particles in a place is the filter's "
        "probability for that place. 0.33 would give each of the three places the same share.",
        topic="particles", level=1),
    out("cells = [4, 6, 10]          # position of each particle\n"
        "weights = [1, 2, 1]         # how well each fits the reading\n"
        "total = sum(c * w for c, w in zip(cells, weights))\n"
        "print(total / sum(weights))",
        ["6.5", "6.0", "6.67", "8.67"], 0,
        "The particle at 6 counts twice.",
        "(4 + 12 + 10) / 4 = 6.5. The plain average that ignores the weights would be 20 / 3 = 6.67, and dividing the weighted "
        "sum by the number of particles would give 8.67.",
        topic="particles", level=2),
    out('particles = list("ABCD")     # weights 0.1, 0.6, 0.1, 0.2\n'
        "ends = [0.1, 0.7, 0.8, 1.0]         # the weights added up\n"
        "draws = [0.05, 0.30, 0.55, 0.90]    # four fixed draws\n"
        "new = []\n"
        "for d in draws:\n"
        "    slot = [d <= end for end in ends].index(True)\n"
        "    new.append(particles[slot])\n"
        'print("".join(new))',
        ["ABBD", "ABCD", "BBBB", "ABBC"], 0,
        "Each particle owns a stretch between 0 and 1, as wide as its weight. In which stretch does each draw land?",
        "A owns 0 to 0.1, B 0.1 to 0.7, C 0.7 to 0.8, D 0.8 to 1. The draws land in A, B, B and D. The heavy B is copied and "
        "the light C dies out. A is light too but was lucky: resampling is a lottery, not a sort.",
        diagram="""
0   0.1                      0.7  0.8      1.0
| A |           B             | C |    D    |
  ^         ^         ^                ^
 0.05      0.30      0.55             0.90
""",
        topic="particles", level=2),
    fill("A particle filter has 500 particles. After a reading, one of them has a weight of 0.04 (all weights add up to 1). The "
         "filter now draws 500 new particles, with chances equal to the weights. On average, this particle is copied ____ times "
         "(a whole number).",
         "20",
         "Each of the draws picks this particle with the same chance.",
         "500 draws x 0.04 = 20 copies on average. An average particle has weight 1/500 = 0.002 and is copied about once.",
         topic="particles", level=2),
    mcq("A particle filter has just resampled: it drew new particles with chances equal to the old weights. What should the weights "
        "of the new particles be?",
        ["All equal, since the number of copies now shows how likely each place is",
         "The old weights, since otherwise the last reading would be forgotten",
         "The old weights squared, since each good guess has now been confirmed twice",
         "All zero, since the filter has to wait for the next reading to know more"], 0,
        "Where does the information sit before the draw, and where after it?",
        "A place with a weight of 0.3 now holds about 30% of the particles. Keeping the old weights as well would count the same "
        "reading twice, and the filter would become too sure.",
        topic="particles", level=2),
    mcq("After resampling, ten particles are exact copies of one good guess. In the next move, each particle gets a little random "
        "noise of its own. Why is this noise needed?",
        ["Without it the copies would stay identical, and the crowd would test one guess only",
         "Without it the copies would drift apart, and the good guess would be lost in the crowd",
         "Without it the weights would add up to more than 1, and the next draw would not work",
         "Without it the robot would need more readings, as each copy has to be weighed by itself"], 0,
        "Ten copies make the same move exactly. How many different places do you have?",
        "Identical copies that move identically remain one guess stored ten times. The noise stands for the slip of real wheels: "
        "it spreads the copies around, so that some are closer to the truth than the original was.",
        topic="particles", level=3),
    out("sets = [[0.25, 0.25, 0.25, 0.25],\n"
        "        [0.5, 0.5, 0.0, 0.0],\n"
        "        [1.0, 0.0, 0.0, 0.0]]\n"
        "for weights in sets:            # 1 / (sum of squared weights)\n"
        "    print(1 / sum(w * w for w in weights))",
        ["4.0\n2.0\n1.0", "1.0\n2.0\n4.0", "1.0\n1.0\n1.0", "4.0\n4.0\n4.0"], 0,
        "Square the weights first: they shrink, and small ones shrink the most.",
        "4 x 0.0625 = 0.25 gives 4; 0.25 + 0.25 = 0.5 gives 2; 1 gives 1. This 'effective number of particles' says how many "
        "guesses really carry weight. Many filters resample only when it becomes low, to avoid needless losses.",
        topic="particles", level=3),
    out('places = ["left", "left", "right", "right"]   # equally likely\n'
        "rounds = [[0, 1, 1, 2], [0, 1, 2, 2], [3, 1, 0, 2]]\n"
        "for picks in rounds:        # fixed draws, all weights equal\n"
        "    places = [places[i] for i in picks]\n"
        '    print(places.count("right"))',
        ["1\n0\n0", "2\n2\n2", "1\n0\n1", "1\n2\n2"], 0,
        "Rewrite the whole list after each round: the next picks refer to the new list.",
        "Round 1: left, left, left, right. Round 2 picks items 0, 1, 2, 2: four times left. From then on no pick can bring right "
        "back. Resampling without new information loses possibilities by chance, so do not resample on every tick while the "
        "robot is parked.",
        diagram="""
start     L  L  R  R
round 1   L  L  L  R     items 0 1 1 2
round 2   L  L  L  L     items 0 1 2 2
round 3   L  L  L  L     right is gone for good
""",
        analogy="Like a surname in a small village: when the last family that carries it has no children, it does not return.",
        topic="particles", level=4),
    mcq("You replace a sensor with an error of 20 cm by a laser with an error of 1 cm and enter 1 cm in the sensor model. The "
        "particles lie about 20 cm apart. Now the filter often jumps to a wrong place right after the start. The log shows "
        "that one particle gets nearly all the weight at the first reading, although it fits that reading badly too. What is the "
        "best explanation?",
        ["Hardly any particle is within 1 cm of the truth, so all fit badly and chance picks the winner",
         "A more precise sensor sends more points, so the filter no longer has the time to weigh them all",
         "A smaller sensor error makes all the weights equal, so resampling no longer prefers good particles",
         "A more precise sensor adds more noise to the moves, so the particles spread out over the whole map"], 0,
        "How close must a particle be to the truth to get a good score from the new sensor model?",
        "With a 1 cm model even the best particle, some 10 cm off, looks terrible, and a small accident decides which one gets "
        "all the weight. The others die out before later readings can speak for them. Use more particles, or enter a larger sensor error than the real one. Better sensors can make a "
        "simple particle filter worse.",
        topic="particles", level=4),
    # ---------- landmarks ----------
    mcq("A landmark is a thing that a robot recognises and compares with its map to find its own place. Which of these makes the "
        "best landmark in a hospital corridor?",
        ["A numbered sign that is fixed to the wall",
         "A trolley that is parked beside the lift",
         "A bright patch of sunlight on the floor",
         "A nurse who often stands near the desk"], 0,
        "Which of them will be in the same place tomorrow, and cannot be confused with another?",
        "A landmark should stay put, be easy to recognise and be different from others. A numbered sign is all three. Trolleys, "
        "people and sunlight move, so the map would soon be wrong about them.",
        topic="landmarks", level=1),
    fill("A corridor is measured in metres from its left end. A post stands at 12 m on the map. A robot faces the right end and "
         "measures that the post is 5 m ahead. The robot is at ____ m (a whole number).",
         "7",
         "Is the robot to the left or to the right of the post?",
         "The post is ahead, so the robot is on its left: 12 - 5 = 7. The map gives the place of the post, the sensor gives the "
         "distance, and together they give the place of the robot.",
         diagram="""
0 m            7 m        12 m
|---------------R>----------|post
                <--- 5 m --->
""",
         topic="landmarks", level=1),
    tf("On an open floor, a robot measures its exact distance to one post whose place is on the map. This single number is enough "
       "to know where the robot stands.",
       False,
       "Where could you stand if you must be exactly 5 m from a post?",
       "All points at that distance form a circle around the post, and the robot can be anywhere on it. In a narrow corridor one "
       "distance may do; on a floor you need more, such as a direction or other landmarks.",
       topic="landmarks", level=1),
    mcq("On an open floor, a robot measures its exact distance to two posts that are on its map. The robot is not on the straight "
        "line through the posts. How many positions fit both distances?",
        ["Two, which mirror each other across the line through the posts",
         "One, as each of the distances fixes one of the two coordinates",
         "A whole circle, as each distance leaves the direction unknown",
         "A whole line, which runs midway between the two posts"], 0,
        "Draw one circle around each post. Where do they meet?",
        "Each distance gives a circle around its post, and the two circles cross at two points. A third post that is not in line "
        "with them, or knowing roughly where the robot was, tells which one is right.",
        diagram="""
            x   <- possible
          /   \\
      post     post
          \\   /
            x   <- possible
""",
        topic="landmarks", level=2),
    out('posts = {"P": 4.0, "Q": 9.0, "R": 15.0}     # places on the map\n'
        "guess, ahead = 3.0, 5.5       # rough position, measured distance\n"
        "seen_at = guess + ahead\n"
        "name = min(posts, key=lambda p: abs(posts[p] - seen_at))\n"
        "print(name, posts[name] - ahead)",
        ["Q 3.5", "P -1.5", "Q 3.0", "R 9.5"], 0,
        "First, where on the map does the robot think the post it sees is?",
        "The post seems to be at 3.0 + 5.5 = 8.5, and Q at 9.0 is nearest. If it is Q, the robot stands at 9.0 - 5.5 = 3.5. "
        "Comparing the distance 5.5 itself with the map would wrongly choose P.",
        topic="landmarks", level=2),
    out("posts = [2, 5, 9, 12]      # places on the map, in metres\n"
        "gap = 3                    # the two posts in view: 3 m apart\n"
        "print([(a, b) for a in posts for b in posts if b - a == gap])",
        ["[(2, 5), (9, 12)]", "[(2, 5)]", "[(2, 5), (5, 9)]", "[(2, 5), (5, 9), (9, 12)]"], 0,
        "Check every pair on the map, not only the first one.",
        "Both 2 and 5, and 9 and 12, are 3 m apart, so two matches remain. The spacing has ruled out 5 and 9 (4 m), but a "
        "regular building can repeat its patterns: keep both options until more is seen.",
        topic="landmarks", level=2),
    out("seen, expected = 10.8, 10.0\n"
        "for spread in (0.2, 1.0):       # how unsure the robot is\n"
        "    accept = abs(seen - expected) / spread <= 3\n"
        "    print(accept)",
        ["False\nTrue", "True\nFalse", "True\nTrue", "False\nFalse"], 0,
        "The same 0.8 m is divided by two different numbers.",
        "0.8 / 0.2 = 4 is above 3: rejected. 0.8 / 1.0 = 0.8: accepted. The same difference is suspicious for a robot that is "
        "sure and normal for one that is not, so a gate should be measured in spreads and not in metres.",
        topic="landmarks", level=3),
    mcq("In a car park, identical pillars stand 2 m apart. After a long drive a robot is unsure of its position by about 3 m to "
        "either side. It sees one pillar. What is the safest way to use it?",
        ["Keep several matches open, and let further readings decide between them all",
         "Match it to the nearest pillar, as the nearest one is always most likely",
         "Match it to the pillar that was matched last, so that the track stays smooth",
         "Average the places of all the pillars in range, so that the errors cancel"], 0,
        "How many pillars could it be, given how unsure the robot is?",
        "Within 3 m to either side there are about three look-alikes, so any single choice is likely to be wrong. A wrong match "
        "would make the robot sure of a wrong place. Particles or several parallel estimates can carry the options until the "
        "entrance or a corner settles it.",
        topic="landmarks", level=3),
    mcq("A robot accepts a landmark match only if it lies within three spreads of what it expects. After one wrong match it "
        "rejects every correct match that follows. What happened?",
        ["The wrong match moved the estimate and shrank its spread, so the truth now lies outside the gate",
         "The wrong match made the spread very large, so that every landmark now looks equally far away",
         "The wrong match changed the map itself, so that the correct landmarks are no longer stored in it",
         "The wrong match made the sensor noisier, so its later readings fail the test more often than before"], 0,
        "What does any accepted match do to the estimate and to its spread?",
        "A filter treats an accepted match as good evidence: it moves and becomes surer. Around the wrong place with a small "
        "spread, true readings look like outliers. A long run of rejections is therefore a warning about the estimate, not about "
        "the sensor.",
        topic="landmarks", level=4),
    mcq("A robot measures its distance to two far posts, with an error of a few centimetres each. Seen from the robot, both posts "
        "lie in almost the same direction. In which direction is its position least certain?",
        ["Sideways, at a right angle to the direction of the posts",
         "Forwards, along the direction in which both posts stand",
         "Equally in all directions, as the errors are equally large",
         "In none, as two exact distances always fix a position well"], 0,
        "Move the robot a little sideways in your mind. How much do the two distances change?",
        "A small step sideways hardly changes either distance, so the readings cannot notice it. The two circles run almost "
        "parallel near the robot and cross at a very flat angle. Posts at about a right angle to each other fix the position "
        "far better.",
        diagram="""
R- - - - - - - - - - - - - - post 1
R- - - - - - - - - - - - - - - - - post 2
|
v a step this way changes both distances very little
""",
        topic="landmarks", level=4),
    # ---------- occupancy ----------
    mcq("An occupancy grid cuts the floor into small cells and stores for each the probability that something stands there. At the "
        "start, all cells are 0.5. After an hour one cell still has 0.5. What does this most likely mean?",
        ["The robot has learned nothing about this cell so far",
         "The robot has found that this cell is half filled",
         "The robot has seen that this cell is free to drive in",
         "The robot has seen a wall that runs through this cell"], 0,
        "Between 'surely free' at 0 and 'surely occupied' at 1, what does the middle say?",
        "0.5 means unknown: either value is equally likely. The number describes how sure the robot is, not how much of the cell "
        "is filled. Free cells move towards 0, occupied ones towards 1.",
        topic="occupancy", level=1),
    fill("A hall is 10 m long and 5 m wide. Its occupancy grid uses square cells with sides of 0.5 m. The grid has ____ cells (a "
         "whole number).",
         "200",
         "Count the cells along each side first.",
         "10 / 0.5 = 20 cells along, 5 / 0.5 = 10 cells across: 20 x 10 = 200. Dividing the area of 50 by 0.5 would give 100, "
         "but one cell covers 0.5 x 0.5 = 0.25 square metres.",
         topic="occupancy", level=1),
    tf("A laser beam hits a wall. The cells behind the wall, seen from the robot, should now be marked as free.",
       False,
       "Did the beam ever get there?",
       "The beam ended at the wall, so it says nothing about what is behind it. Those cells keep their old value, which is "
       "unknown if nobody has looked there yet.",
       topic="occupancy", level=1),
    out('row = ["?"] * 8              # nothing is known yet\n'
        "robot, hit = 1, 5            # the beam starts and ends here\n"
        "for cell in range(robot + 1, hit):\n"
        '    row[cell] = "."          # free\n'
        'row[hit] = "#"               # occupied\n'
        'print("".join(row))',
        ["??...#??", "??...#..", "??####??", ".....#??"], 0,
        "Which cells did the beam cross, where did it end, and what lies outside?",
        "Cells 2, 3 and 4 were crossed: free. Cell 5 stopped the beam: occupied. Cells 6 and 7 lie behind it and stay unknown, "
        "and so do cells 0 and 1, which this code does not touch.",
        topic="occupancy", level=2),
    out('beams = "MHMMH"      # H = ended in this cell, M = passed through\n'
        "score = 0            # above 0: rather occupied\n"
        "for b in beams:\n"
        '    score += 2 if b == "H" else -1\n'
        "print(score, score > 0)",
        ["1 True", "-1 False", "2 True", "-3 False"], 0,
        "A hit counts more than a pass here. Add up all five.",
        "Two hits give +4 and three passes give -3: the score is 1, so rather occupied, although most beams passed. Such scores "
        "(log odds) turn the multiplying of probabilities into adding. A hit may weigh more because a thin post is easily "
        "missed.",
        analogy="Like votes on an answer: each beam votes up or down, and one odd vote does not decide the matter.",
        topic="occupancy", level=2),
    mcq("A delivery robot has a map with free, occupied and unknown cells. The shortest way to its goal leads round a corner "
        "through unknown cells. Which rule suits a robot that must not hit anything?",
        ["Go near slowly, look into the unknown cells, and enter only once they are seen to be free",
         "Drive on at normal speed, because an obstacle there would already have been marked on the map",
         "Mark the unknown cells as occupied for ever, so that no later plan will lead through them",
         "Mark the unknown cells as free for now, and mark them as occupied after the first collision"], 0,
        "What does 'unknown' say about an obstacle, and how can the robot find out more?",
        "Unknown means that nobody has looked. Assuming free risks a collision, and assuming blocked for ever may close the only "
        "way. A look settles it at the price of a little time.",
        topic="occupancy", level=2),
    mcq("A doorway is 80 cm wide and the robot 40 cm. On an occupancy grid with cells of 70 cm the planner finds no way through, "
        "although the door is open and the map has no false readings. What is the most likely reason?",
        ["Cells that contain a bit of the door frame count as occupied and close the gap",
         "Cells of this size hold too many beams, so their scores cancel out to unknown",
         "The robot is narrower than one cell, so the planner cannot place it on the grid",
         "The doorway is wider than one cell, so the planner takes it for an open wall"], 0,
        "Lay a row of 70 cm cells over the 80 cm gap. How often is one of them completely clear of the frame?",
        "A 70 cm cell fits into the 80 cm gap only if it lines up by luck, to within 10 cm. Otherwise each cell there also "
        "touches the frame and is marked occupied as a whole. Cells of 10 cm would keep most of the gap open, at the cost of 49 times as many cells.",
        diagram="""
frame ####|<------ 80 cm ------>|#### frame
     |      70 cm     |      70 cm     |
      touches the left  touches the right
      side: occupied    side: occupied
""",
        topic="occupancy", level=3),
    out("for cap in (100, 5):       # the highest score a cell may reach\n"
        "    score = 0\n"
        "    for _ in range(20):    # a chair is seen 20 times\n"
        "        score = min(score + 2, cap)\n"
        "    for _ in range(10):    # chair gone: 10 beams pass\n"
        "        score = score - 1\n"
        '    print("occupied" if score > 0 else "free")',
        ["occupied\nfree", "occupied\noccupied", "free\noccupied", "free\nfree"], 0,
        "Work out the score at the moment when the chair is taken away, for each cap.",
        "With the high cap the score is 40, and ten passes leave 30: the chair is a ghost on the map. With a cap of 5, ten passes "
        "bring it to -5: free. A cap limits how sure a cell can become, so the map can follow changes.",
        topic="occupancy", level=3),
    tf("The standard occupancy grid updates each cell as if it had nothing to do with its neighbours, although real walls cover "
       "many cells in a row.",
       True,
       "Does a hit in one cell raise the score of the cell beside it?",
       "Treating the cells as independent keeps the update simple and fast: one score per cell. The price is that the map does not "
       "'know' that walls are continuous, so a gap in the data stays a gap even where a person would see a wall.",
       topic="occupancy", level=3),
    mcq("An office has a glass wall. The occupancy grid from the robot's laser shows free floor there, because most beams pass "
        "through the glass, and the robot bumps into it. Which measure addresses the cause?",
        ["Add a sensor that does notice glass, and do not let laser passes alone clear its cells",
         "Use much smaller cells, so that even a thin sheet of glass gets a cell of its own",
         "Drive past the wall more often, so that the few hits add up over the many passes",
         "Raise the cap on the scores, so that the grid can become surer about each of the cells"], 0,
        "Is the laser imprecise here, or does it miss the wall in the same way each time?",
        "The laser fails in the same way at every pass, so more data only makes the grid surer of a mistake. Ultrasound, which "
        "glass reflects, or a bumper brings in evidence of another kind, and it must not be outvoted by the laser.",
        topic="occupancy", level=4),
    # ---------- slam ----------
    mcq("What does a robot do when it runs SLAM (simultaneous localisation and mapping)?",
        ["It draws a map of an unknown place and tracks its own position in it",
         "It loads a finished map and finds the fastest route to a goal on it",
         "It follows a person through a building and stores the path it has taken",
         "It compares two finished maps and corrects the places where they differ"], 0,
        "Take the two nouns in the name one by one.",
        "Localisation: where am I? Mapping: what is around me? Simultaneous: neither is known in advance, so both are worked "
        "out together while the robot drives. Finding a route is a separate task that can use the result.",
        analogy="Like exploring a dark cellar with a torch and a sheet of paper: you draw the walls and mark yourself on the "
                "same drawing.",
        topic="slam", level=1),
    fill("A robot builds a map of a corridor. It believes it is at 10 m, but it is really at 12 m. Its laser correctly measures a "
         "wall 5 m ahead. The robot draws the wall at ____ m (a whole number).",
         "15",
         "From which place does the robot measure when it draws?",
         "It draws from where it believes it is: 10 + 5 = 15. The real wall is at 12 + 5 = 17. The laser made no mistake, yet the "
         "map is 2 m wrong, because the position was.",
         topic="slam", level=1),
    tf("A robot's laser is perfect and its position is exact, but it is wrong by 3 degrees about the way it faces. It draws a wall "
       "10 m away just as accurately as a wall 1 m away.",
       False,
       "Turn the whole picture a little around the robot. Which points move the most?",
       "The robot turns every laser distance by its own heading before it draws. An error of 3 degrees moves a point 1 m away by "
       "about 5 cm and a point 10 m away by about 52 cm. A perfect laser does not make up for a wrong pose.",
       topic="slam", level=1),
    out("real, believed = 20, 23            # the robot's position\n"
        'ahead = {"door": 4, "desk": 10}    # exact distances\n'
        "drawn = {name: believed + d for name, d in ahead.items()}\n"
        'gap = drawn["desk"] - drawn["door"]\n'
        'error = drawn["door"] - (real + ahead["door"])\n'
        "print(gap, error)",
        ["6 3", "4 3", "6 0", "9 3"], 0,
        "Which of the two numbers feels the wrong position of the robot?",
        "Door and desk are drawn at 27 and 33. Their gap of 6 is right, since both share the same error. The door is really at 24, "
        "so it is drawn 3 too far. What is seen from one spot has the right shape in the wrong place.",
        topic="slam", level=2),
    mcq("A robot runs SLAM in a new building, without GPS and without any known point. Its map turns out neat and accurate. What "
        "can the map not tell you?",
        ["Where on Earth the building stands",
         "How far two of its doors are apart",
         "How far the robot is from its start",
         "Whether two corridors meet or not"], 0,
        "Everything on the map was measured from the start of the drive. What was never measured?",
        "The map is relative to the place where the robot began. Distances and connections inside it are known, but the map as a "
        "whole could lie anywhere and face any way. One known point and one known direction would tie it to the world.",
        topic="slam", level=2),
    mcq("A robot maps a hall and comes through it a second time. Each pass alone draws every wall once. Together, every wall "
        "appears twice, and the second copy of the whole hall lies 30 cm to the right of the first. What is the most likely "
        "cause?",
        ["The position had drifted before the second pass, so the walls were drawn from a wrong place",
         "The laser had warmed up before the second pass, so all its distances came out 30 cm too long",
         "The cells of the map are too small, so that one wall no longer fits into a single row of cells",
         "The walls reflect the beam twice, so that the laser reports each of them at two distances"], 0,
        "Which of the possible errors shifts the left wall and the right wall in the same direction?",
        "Each copy is right in itself, but the two were drawn from positions that do not agree. Double walls are the typical sign of drift. "
        "A laser with too long distances would push opposite walls apart, not shift them the same way.",
        diagram="""
first pass    |            |
second pass     |            |
on the map    | |          | |
              shifted together: the position, not the laser
""",
        topic="slam", level=2),
    mcq("In SLAM, a robot maps door A, then doors B and C, and later sees door A again. Its estimate of B and C improves too, "
        "although it does not see them again. Why?",
        ["Their errors share the same drifted path, so correcting the path corrects them as well",
         "Their readings are taken again from memory, so the robot measures them a second time",
         "Their errors are independent of the robot, so they fade as soon as time has passed",
         "Their places are averaged with that of door A, so all of the doors move closer together"], 0,
        "From where were B and C drawn, and was that position exact?",
        "B and C were drawn from a position that had already drifted by a similar amount. The errors are linked, so news about "
        "one is news about the others. A method that stores each door on its own, without these links, throws this information "
        "away.",
        analogy="If you find that your watch is five minutes slow, you also correct all the times you wrote down today.",
        topic="slam", level=3),
    out("def table(landmarks):\n"
        "    n = 3 + 2 * landmarks     # x, y, heading; x, y per landmark\n"
        "    return n * n              # how every pair is linked\n"
        "print(table(50), round(table(200) / table(100)))",
        ["10609 4", "10609 2", "103 2", "103 4"], 0,
        "How does the square of a number change when the number roughly doubles?",
        "50 landmarks: n = 103 and 103 x 103 = 10609. Twice as many landmarks roughly double n (203 to 403), so the table "
        "becomes about four times as large: 3.94, rounded to 4. This is why SLAM methods for large maps avoid the full table and keep only the direct links.",
        topic="slam", level=3),
    tf("A robot with a laser drives along the middle of a long corridor with smooth, parallel walls and no doors. The laser can fix "
       "its distance to the walls well, but says little about how far along the corridor it is.",
       True,
       "Compare the scans from two places in the corridor that are 5 m apart.",
       "The scans look the same everywhere along the corridor, so they cannot show progress. In that direction the robot depends "
       "on its wheels and drifts. A corridor without features is a hard case for laser SLAM.",
       diagram="""
=====================================
      R - - - ->        R'
=====================================
same scan at R and at R': no sign of progress
""",
       topic="slam", level=3),
    mcq("Many SLAM systems store the whole path as a graph (past positions joined by measured moves) and re-solve it now and then, "
        "rather than keep only the latest position and the map. What is the main benefit?",
        ["Old positions can still be corrected, and a wrong link can be found and taken out later",
         "Old positions no longer need to be stored, so the memory stays the same on any drive",
         "Old positions are never changed, so the map cannot get any worse as the robot drives on",
         "Old positions are exact by definition, so only the newest one still carries an error"], 0,
        "What can you do with a decision that is still on record, but not with one already baked into a single number?",
        "A filter folds each reading into its current estimate and forgets it, mistakes included. A graph keeps the evidence, so "
        "later information can reshape the past. The price is that the graph grows and must be solved again.",
        analogy="Like a Git history against a single file: with the history, you can still revert one bad commit.",
        topic="slam", level=4),
    mcq("A robot drives down a new corridor and builds its map from its own wheel counts. A developer notes: 'The laser agrees "
        "with the map to within 2 cm, so the drift is gone.' What is wrong with this conclusion?",
        ["The map was drawn with the same drift, so agreeing with it says little about the true position",
         "The laser is less exact than the wheels, so it is not able to confirm a position on the map",
         "The agreement should be exactly 0 cm, so the 2 cm show that the drift is in fact still growing",
         "The map covers only one corridor, so an agreement there is no more than a lucky coincidence"], 0,
        "Where did the map come from? Could it disagree?",
        "Map and position come from the same path. If the wheels count 2% too much, both the walls and the robot are 2% too far, "
        "and they agree perfectly. Drift shows up only against something independent: a surveyed point, or a place reached "
        "by another way.",
        topic="slam", level=4),
    # ---------- loop-closure ----------
    mcq("While a robot maps a building, it makes a loop closure. What has happened?",
        ["It has recognised a place that it had already mapped earlier",
         "It has found that a corridor ends at a wall with no way on",
         "It has visited every room, so that its map is now complete",
         "It has driven in a circle by mistake, so the map is useless"], 0,
        "The closing gives the robot a comparison. Between which two things?",
        "Coming back to a known place gives a comparison that wheel counts alone cannot give: where the robot thinks it is, "
        "against where that place was drawn. The difference is the drift, and it can now be corrected. The rest of the building "
        "may still be unknown.",
        topic="loop-closure", level=1),
    fill("A robot starts at x = 0, y = 0 and drives a loop. It recognises that it is back at its start, but its own estimate says "
         "x = 3 m, y = 4 m. The straight-line distance between the estimate and the truth is ____ m (a whole number).",
         "5",
         "The two errors are at a right angle to each other.",
         "The square root of 3 x 3 + 4 x 4 = 25 is 5. This is the drift that built up over the loop, and the loop closure has just "
         "made it visible.",
         topic="loop-closure", level=1),
    out("path = [0, 10, 20, 12, 4]     # estimates; the last is really 0\n"
        "error = path[-1]\n"
        "legs = len(path) - 1\n"
        "print([x - error * i // legs for i, x in enumerate(path)])",
        ["[0, 9, 18, 9, 0]", "[0, 10, 20, 12, 0]", "[-4, 6, 16, 8, 0]", "[0, 6, 16, 8, 0]"], 0,
        "Position number i receives i quarters of the whole correction.",
        "The error of 4 is shared out along the path: the corrections are 0, 1, 2, 3 and 4. Repairing only the last position "
        "would leave a sudden jump of 12 where the robot counted 8, and shifting all positions by 4 would move the start.",
        diagram="""
estimate      0   10   20   12    4
correction    0   -1   -2   -3   -4
corrected     0    9   18    9    0
""",
        topic="loop-closure", level=2),
    tf("After a correct loop closure, a SLAM system usually corrects positions and walls from the middle of the loop too, not only "
       "the place where the robot stands now.",
       True,
       "When did the error arise: all at once at the end, or bit by bit?",
       "The drift built up along the whole way, so the correction is spread over the way as well. Walls that were drawn from "
       "those positions move with them.",
       topic="loop-closure", level=2),
    mcq("Floors 2 and 3 of an office look the same. A robot on floor 3 decides that it is back in a corridor it mapped on floor 2, "
        "and its software accepts this loop closure. What happens to the map?",
        ["It is bent so that two different corridors lie on top of each other",
         "It stays as it was, because a wrong link has no effect on old parts",
         "It becomes more exact, because each closed loop removes some drift",
         "It loses the third floor, because known places are not drawn twice"], 0,
        "The software now believes that two far-apart positions are one. What must it do with the path between them?",
        "A loop closure pulls its two ends together. If they are really different places, the path and all walls drawn from it are "
        "bent to make them meet, so parts that were right are damaged too.",
        topic="loop-closure", level=2),
    out("path = [0, 10, 20, 30, 40]   # correct, straight corridor\n"
        "a, b = 1, 4                  # false match: 'b is a again'\n"
        "error = path[b] - path[a]\n"
        "for i in range(a, b + 1):    # share it out along the loop\n"
        "    path[i] -= error * (i - a) // (b - a)\n"
        "print(path)",
        ["[0, 10, 10, 10, 10]", "[0, 10, 20, 30, 10]", "[0, 0, 0, 0, 0]", "[0, 10, 20, 30, 40]"], 0,
        "The supposed error is 30. Which positions lie on the supposed loop, and what does each of them lose?",
        "Positions 1 to 4 lose 0, 10, 20 and 30, so 30 m of real corridor collapse into one point. All estimates were right "
        "before. One false loop closure ruins everything between its two ends, not only the last position.",
        topic="loop-closure", level=3),
    mcq("A camera reports that the present view looks 90% like a place mapped an hour ago. In this building many corridors look "
        "alike. Which extra check protects the map best before the loop closure is accepted?",
        ["Line up the laser scans of both places, and test whether the implied jump fits the other links",
         "Compare the two pictures again with a higher resolution, and accept if they look 95% alike",
         "Accept it for now, and take it out again if the robot has not found its goal after an hour",
         "Accept it if the robot has driven a long way, as a loop is then more likely than a new place"], 0,
        "Which check brings in information that does not come from the looks of the place?",
        "Two look-alike corridors stay alike at any resolution. The exact geometry and the agreement with the other links are "
        "independent evidence: a jump far beyond the possible drift, or one that contradicts other loops, is suspicious.",
        topic="loop-closure", level=3),
    out("good = [0.1] * 50        # 50 true links, each 0.1 m off\n"
        "false = 10.0             # one false link, 10 m off\n"
        "plain = false / sum(good)\n"
        "squared = false ** 2 / sum(g * g for g in good)\n"
        "print(round(plain), round(squared))",
        ["2 200", "2 4", "100 10000", "200 2"], 0,
        "Sum the 50 errors once as they are and once squared, then compare each with the false link.",
        "Plain: 10 against 50 x 0.1 = 5, a factor of 2. Squared: 100 against 50 x 0.01 = 0.5, a factor of 200. A solver that "
        "minimises squared errors would rather bend 50 good links than leave one false link unsatisfied. Robust costs limit "
        "how much one link can count.",
        topic="loop-closure", level=4),
    mcq("A delivery robot stores each goal as a pair of map coordinates. It still runs SLAM. After a correct loop closure, "
        "some goals suddenly lie inside walls. Which design avoids this?",
        ["Store each goal relative to a nearby mapped position, so that it moves along with it",
         "Store each goal with more decimals, so that the correction no longer rounds it away",
         "Turn off loop closure once goals exist, so that the coordinates can never change again",
         "Move all goals by the correction at the robot's own position when the loop is closed"], 0,
        "The walls moved in the correction, each part by its own amount. What did the stored numbers do?",
        "A loop closure shifts each part of the map by a different amount, while fixed coordinates stay behind. A goal tied to its "
        "surroundings ('2 m left of position 57') follows them. One common shift is right for one place only, and without loop "
        "closures the drift stays.",
        analogy="Like a bookmark tied to a heading and not to a page number: it survives when pages are added in front.",
        topic="loop-closure", level=4),
    # ---------- recovery ----------
    mcq("A robot is tracking its position well. Someone lifts it up and puts it down in another room without telling it. Why is "
        "this 'kidnapped robot' problem harder than being switched on with no idea of the position?",
        ["Its belief is sure of a wrong place, and has to be given up first",
         "Its sensors measure less exactly once the robot has been lifted",
         "Its map belongs to the old room only, and has to be built again",
         "Its wheels have turned in the air, so the counts are now too high"], 0,
        "Compare the two beliefs just before the first new reading.",
        "With no idea, all places are still open. The kidnapped robot has nearly all its belief in the old room and almost none "
        "where it really is, so it must first notice that something is wrong. Map and sensors are as good as before.",
        diagram="""
switched on    # # # # # # # #     all rooms open
kidnapped      . . ######### .     sure, but wrong
                             ^
                           truth
""",
        topic="recovery", level=1),
    mcq("A cleaning robot is delivered with an exact and up-to-date map of the building. Which problem does it still have to solve "
        "to know where it is?",
        ["Localisation alone, because the map it needs is there already",
         "Mapping alone, because a map always contains the robot's position",
         "Mapping and localisation together, because neither is ever given",
         "Neither, because an exact map replaces the sensors of the robot"], 0,
        "Of the two things, map and position, which one is given?",
        "A map shows the building, not where the robot is in it. The robot must still match its readings to the map. SLAM would be "
        "extra work: it is for places without a map you can trust.",
        analogy="A printed city map does not carry a 'you are here' dot: you must find that from the street signs.",
        topic="recovery", level=1),
    out("fit = [0.9, 0.1, 0.9, 0.1, 0.1, 0.1]   # reading against map\n"
        "bad = 0\n"
        "for i, f in enumerate(fit):\n"
        "    bad = bad + 1 if f < 0.5 else 0\n"
        "    if bad == 3:\n"
        '        print("lost at", i)',
        ["lost at 5", "lost at 1", "lost at 3", "lost at 4"], 0,
        "What does a good reading do to the counter?",
        "The bad reading at 1 is followed by a good one, so the counter goes back to 0. Items 3, 4 and 5 are three bad ones in a "
        "row: the alarm comes at 5. Asking for a run avoids a false alarm from one person walking past, at the price of a "
        "slightly later alarm.",
        topic="recovery", level=2),
    mcq("After a kidnapping, all particles of a particle filter sit in the wrong room. Why does it help to replace a few of them by "
        "particles at random places on the map?",
        ["Resampling only copies guesses, so a guess near the truth has to be put in from outside",
         "Resampling needs many different weights, and random particles make sure that none are equal",
         "Random particles have larger weights at first, so the filter moves away from the old room",
         "Random particles slow the filter down, so that the sensor has time to take better readings"], 0,
        "Can copying the present guesses ever produce one in the right room?",
        "New guesses come only from old ones, by copying and small moves, so the crowd stays in the wrong room. A random particle "
        "that lands near the truth fits the readings much better, gets a large weight and is copied quickly.",
        topic="recovery", level=2),
    tf("A Kalman filter describes its belief by one estimate and one variance. In this form it can say 'I am either at lift A or "
       "at lift B, and surely not between them'.",
       False,
       "What shape does one centre with one spread describe?",
       "One estimate and one variance describe a single bump. To cover both lifts, the bump must be wide with its centre between "
       "them, where the robot surely is not. Particles, grids or several Kalman filters side by side can hold two places.",
       diagram="""
wanted       #               #
            ###             ###
          lift A          lift B

one bump         _____
             ___/     \\___
          lift A          lift B
""",
       topic="recovery", level=2),
    mcq("A cart in a warehouse always starts from its charging dock. Every few metres it sees a reflector with its own number, whose "
        "place is on the map. Its computer is small. Which method fits best?",
        ["A Kalman-type filter, as the start is known and no reflector looks like another one",
         "A particle filter with a huge crowd, as the start could be anywhere in the building",
         "Wheel counting alone, as the start is known and the cart therefore cannot get lost",
         "Full SLAM, as the places of the reflectors have to be worked out anew on each trip"], 0,
        "How many separate places could the cart be in at any time?",
        "Known start and unique landmarks mean one likely place at all times: a single bump is enough, and it costs very little to "
        "update. Wheel counting alone would drift, and the other two solve problems that this cart does not have.",
        topic="recovery", level=2),
    out("fit = [0.1, 0.1, 0.1, 0.9]     # really in cell 3\n"
        "for share in (0.0, 0.2):       # share spread over all cells\n"
        "    belief = [1.0, 0.0, 0.0, 0.0]\n"
        "    belief = [(1 - share) * b + share / 4 for b in belief]\n"
        "    for look in range(4):\n"
        "        raw = [b * f for b, f in zip(belief, fit)]\n"
        "        belief = [r / sum(raw) for r in raw]\n"
        "    print(belief[3] > 0.5)",
        ["False\nTrue", "True\nTrue", "False\nFalse", "True\nFalse"], 0,
        "What is belief[3] before the first look in each case, and what can multiplying do with that number?",
        "Without the share, cell 3 starts at 0 and stays there. With it, cell 3 starts at 0.05 against 0.85 for cell 0, and each "
        "look favours it 9 to 1: after four looks it leads by about 386 to 1. A small share spread everywhere is enough for a "
        "recovery.",
        topic="recovery", level=3),
    mcq("A hotel robot has a correct map. Guests may switch it on anywhere, and its laser sees many corridors that look alike. "
        "Which method fits best, and why?",
        ["A particle filter, as it can hold several possible corridors until one of them wins",
         "A Kalman filter with one bump, as the correct map already tells it where it was started",
         "Wheel counting from the point of start, as the look-alike corridors would only confuse it",
         "Full SLAM, as a robot that does not know its position needs to draw a new map of its own"], 0,
        "How many places fit the first few scans, and which methods can keep them all?",
        "The start is unknown and the first scans fit several corridors, so the belief has several peaks. A crowd of particles can "
        "cover them all and thin out as the robot drives. A map does not reveal the start, and wheel counts without a known start "
        "lead nowhere.",
        topic="recovery", level=3),
    mcq("A robot localises with a laser at knee height against a one-month-old map. In a hall where pallets are moved every day it "
        "often loses its position; in the corridors it does well. Which change addresses the cause?",
        ["Rely on things that stay, such as walls and pillars, and expect that other readings may not fit",
         "Rely on the map more strongly, by telling the filter that the laser makes hardly any errors at all",
         "Rely on the wheels alone in the hall, as they are not affected by the pallets that are moved there",
         "Rely on a finer map of the hall, made once more from last month's laser data with smaller cells"], 0,
        "In what way do map and hall disagree, and will a better sensor model or a finer grid change that?",
        "The map is out of date wherever pallets stood. Lasting features, possibly seen by a sensor mounted higher up, stay valid, "
        "and a sensor model that allows for unmapped objects keeps pallets from pulling the estimate away. Trusting the laser "
        "fully would make every moved pallet a strong wrong clue.",
        topic="recovery", level=4),
    mcq("A robot must stay within 30 cm of its line. Over 1,000 test drives, method A has an average error of 4 cm but gets lost "
        "for good in 30 drives. Method B averages 9 cm, never exceeded 20 cm and never got lost. A lost robot blocks the aisle until "
        "someone fetches it. Which method do you choose?",
        ["B: its errors fit within the margin, and getting lost is far more costly than 5 cm",
         "A: its average error is less than half as large, and that is what accuracy means",
         "A: it was right in 97% of the drives, and that is as good as any method can be",
         "B: its larger errors show that its belief is wider, and a wide belief is always safer"], 0,
        "What does the job demand, and which failure can the average hide?",
        "Both averages are well inside 30 cm, so the extra 5 cm buy nothing. Being lost in 3% of the drives means a "
        "stopped or straying robot about once in 33 drives. Report the worst errors and the rate of getting lost beside the average.",
        topic="recovery", level=4),
]
