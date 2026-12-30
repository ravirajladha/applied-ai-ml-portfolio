from helpers import mcq, tf, out, fill, lesson

SUBJECT = "rob-perception"

TOPICS = [
    ("measuring", "What sensors measure: range, resolution and rate"),
    ("noise", "Noise, bias and drift"),
    ("calibration", "Calibration"),
    ("odometry", "Wheel odometry and slip"),
    ("ranging", "Lidar and ultrasound"),
    ("cameras", "Cameras, projection and stereo depth"),
    ("filtering", "Averages, medians and low-pass filters"),
    ("fusion", "Fusing two sensors"),
    ("timing", "Time stamps and late readings"),
    ("failures", "Perception that fails, and noticing it"),
]

LESSONS = {
    "measuring": lesson(
        "A robot knows the world only through its sensors. Before you trust a number, know what was measured, how "
        "finely and how often.",
        ["An encoder measures the angle of a joint or wheel. A gyroscope measures turning rate, in degrees per second.",
         "A contact switch says only whether something touches. A force sensor says how hard.",
         "Range is the span a sensor can report. A reading at the far end often means 'nothing seen up to here'.",
         "Resolution is the smallest step in the reading; rate is the number of readings per second. A moving robot "
         "travels between readings.",
         "An accelerometer feels what pushes it, not how fast it moves. Standing still it does not read zero, because the "
         "floor pushes it up."],
        example="""
turning rate 15 degrees per second, held for 4 seconds
angle turned = 15 x 4 = 60 degrees

speed 3 m/s, 30 readings per second
travel between two readings = 3 / 30 = 0.1 m
""",
        lang="text",
        trap="Taking many decimals for accuracy. A sensor can report in tiny steps and still be wrong by a hundred of "
             "them."),
    "noise": lesson(
        "No sensor returns the exact truth. The three usual errors look different and need different cures, so learn to "
        "tell them apart.",
        ["Noise makes readings scatter around a value, differently each time.",
         "Bias is a constant offset: every reading is wrong by the same amount in the same direction.",
         "Drift is an offset that changes slowly, for example while a sensor warms up.",
         "Averaging n independent readings divides the noise by the square root of n. It leaves a bias untouched.",
         "When you add up readings over time, a bias adds up too. A tiny error in turning rate becomes a large error in "
         "angle."],
        example="""
from statistics import mean
true_value = 70
readings = [72, 74, 73, 73]
print(mean(readings))                 # 73
print(mean(readings) - true_value)    # 3
""",
        trap="Averaging longer to get rid of a bias. The result becomes steadier around the wrong value."),
    "calibration": lesson(
        "A constant error is the good kind: once you know it, you can subtract it. Calibration is how you get to know "
        "it.",
        ["To calibrate is to compare a sensor with known values and work out a correction.",
         "An offset error is the same everywhere. A scale error grows with the value measured.",
         "One known value can fix an offset. You need at least two to find offset and scale.",
         "With several known values, fit a line through them, so that noise in one matters less.",
         "Calibration holds for the range and conditions you tested. It does not remove noise."],
        example="""
# raw 20 at 0 kg, raw 80 at 3 kg
per_kg = (80 - 20) / 3
print(per_kg)                 # 20.0
print((60 - 20) / per_kg)     # 2.0
""",
        trap="Checking a sensor at one distance and calling it calibrated. It can be perfect there and wrong everywhere "
             "else."),
    "odometry": lesson(
        "Count how far the wheels have turned and you can estimate how far the robot has gone. It is cheap, fast and "
        "slowly goes wrong.",
        ["A wheel encoder gives a fixed number of ticks per turn. Ticks divided by ticks per turn gives turns.",
         "One turn moves the robot by the wheel's circumference, 2 x pi x radius, if the wheel rolls without slipping.",
         "Encoders often give a running count. Subtract the old count from the new one to get the movement.",
         "Odometry measures wheel turns, not movement. When a wheel slips, the ticks look normal and the distance is "
         "wrong.",
         "Errors add up with distance, so a robot needs another sensor to correct them from time to time."],
        example="""
ticks_per_turn = 50
cm_per_turn = 30
before, now = 400, 600
turns = (now - before) / ticks_per_turn
print(turns)                  # 4.0
print(turns * cm_per_turn)    # 120.0
""",
        trap="Using the diameter where the formula wants the radius. The robot then believes it has gone twice as far."),
    "ranging": lesson(
        "Send out a pulse, wait for it to come back, and the waiting time tells you the distance. Lidar does it with "
        "light, ultrasound with sound.",
        ["The pulse goes to the object and back, so distance = speed x time / 2.",
         "Sound travels about 340 m in a second; light about 0.3 m in a billionth of a second. Lidar needs a far better "
         "clock.",
         "Light can go through clean glass, and a very dark surface can send too little back.",
         "Soft cloth absorbs sound, and a slanted smooth surface sends the echo away from the sensor.",
         "A flat scan sees one height only. Things above, below or between two beams are missed."],
        example="""
ultrasound: 340 m/s, echo after 0.05 s
there and back: 340 x 0.05 = 17 m
distance:       17 / 2 = 8.5 m
""",
        lang="text",
        trap="Forgetting to halve. Every object then seems twice as far away as it is, which is the dangerous direction."),
    "cameras": lesson(
        "A camera gives a robot rich detail, but it flattens the world. A little geometry tells you what was lost and "
        "how to win it back.",
        ["Pinhole model: size in pixels = f x real size / distance, where f is the focal length in pixels.",
         "A point to the side lands at centre + f x sideways distance / forward distance.",
         "One image gives the direction of a point, not its distance: small and near looks like large and far.",
         "Two cameras side by side see a point at different columns. That shift is the disparity: depth = f x baseline / "
         "disparity.",
         "In little light the shutter stays open longer, and anything that moves is smeared."],
        example="""
f = 800          # pixels
print(f * 1.5 / 6)      # 200.0   (1.5 m tall, 6 m away)

baseline = 0.2   # metres between the two cameras
print(f * baseline / 40)    # 4.0   (disparity 40 px)
""",
        trap="Reading a large disparity as far away. Near things shift a lot between the two images; far things hardly "
             "move."),
    "filtering": lesson(
        "Raw readings jump about. A filter calms them, and it always asks a price: the answer comes a little later.",
        ["A moving average is the mean of the last few readings. It is good against ordinary noise.",
         "The median is the middle value after sorting. One wild reading cannot pull it far.",
         "A low-pass filter moves part of the way to each new reading: y = y + a x (x - y), with a between 0 and 1.",
         "A longer window or a smaller a is smoother and slower to react.",
         "During a steady change, an average of n readings lags by (n - 1) / 2 readings."],
        example="""
y = 0.0
for x in [100, 100, 100]:
    y = y + 0.2 * (x - y)
    print(round(y, 1))
# 20.0
# 36.0
# 48.8
""",
        trap="Smoothing until the plot looks nice. A robot acts on the present, and a heavily smoothed signal shows the "
             "past."),
    "fusion": lesson(
        "Two imperfect sensors can beat the better one of them. The trick is to give each the say it deserves.",
        ["Variance is the standard deviation squared. A steady sensor has a small variance.",
         "If the errors are independent and have no bias, give each reading a weight of 1 / variance and take the "
         "weighted mean.",
         "The fused variance is 1 / (1/v1 + 1/v2). It is smaller than either variance.",
         "Good partners fail differently: a gyroscope is smooth but drifts; an accelerometer shows tilt without drift, but "
         "is noisy.",
         "Weights cannot repair a bias. Calibrate first."],
        example="""
r1, v1 = 40, 2       # reading, variance
r2, v2 = 46, 4
w1, w2 = 1 / v1, 1 / v2
print(w1, w2)        # 0.5 0.25
print((w1 * r1 + w2 * r2) / (w1 + w2))    # 42.0
""",
        trap="Weighting by 1 / standard deviation. It gives the noisier sensor more say than it should have."),
    "timing": lesson(
        "A reading describes the moment it was taken. If the robot has moved since, a perfect reading is already "
        "wrong.",
        ["A time stamp should say when the reading was taken, not when it reached the program.",
         "Error from age = speed x delay. It vanishes when nothing moves.",
         "To compare two sensors, use readings of the same moment: the nearest stamps, or a value worked out between two "
         "stamps.",
         "If two sensors agree at rest and disagree while turning, suspect their times before their calibration.",
         "A scan takes time too. Its first and last points can belong to different robot positions."],
        example="""
position 4.0 m at 200 ms, 5.0 m at 300 ms
where was the robot at 250 ms?

share of the way: (250 - 200) / (300 - 200) = 0.5
position: 4.0 + 0.5 x (5.0 - 4.0) = 4.5 m
""",
        lang="text",
        trap="Stamping a reading when it arrives. The time spent on exposure, transfer and processing is then hidden, and "
             "the robot trusts old news."),
    "failures": lesson(
        "Sensors break, freeze, go blind and get fooled, often without an error message. A good robot checks its own "
        "eyes.",
        ["No reading is not the same as nothing there. Treat 'unknown' as a value of its own.",
         "Cheap checks: is the reading recent, does it change at all, is the jump physically possible?",
         "Two sensors can show that something is wrong. Three can usually show which one.",
         "Copies of one sensor fail together: one cloud of dust blocks both lidars. Different kinds of sensor protect better.",
         "A model's confidence can be high on input unlike anything it has learned from."],
        example="""
limit = 0.5              # seconds
ages = {"left": 0.1, "right": 2.4}
for name, age in ages.items():
    print(name, "ok" if age <= limit else "too old")
# left ok
# right too old
""",
        trap="Keeping the last good value when a sensor goes silent. The program runs on happily with a picture of the "
             "world that no longer exists."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- measuring
    mcq("A robot arm has an encoder on its elbow joint. What does an encoder report?",
        ["The angle the joint has turned to", "The force the joint presses with", "The distance to the nearest wall",
         "The temperature inside the joint"], 0,
        "Think of the number you would need to draw the arm's pose on paper.",
        "An encoder turns rotation into counts, so it gives a joint or wheel angle. Force and distance need other "
        "sensors.",
        topic="measuring", level=1,
        analogy="Like the markings on a volume knob: they tell you how far it is turned, not how loud the room is."),
    fill("A gyroscope measures turning rate: how many degrees a robot turns in one second. It reads a steady 20 degrees "
         "per second for 3 seconds. The robot has turned _____ degrees (a whole number).",
         "60",
         "It turns the same amount in each of the seconds.",
         "20 degrees in each of 3 seconds is 20 × 3 = 60 degrees. A gyroscope gives a rate; the angle comes from adding "
         "it up over time.",
         topic="measuring", level=1),
    mcq("A gripper must hold a tomato firmly enough to lift it but not crush it. Which sensor tells it how hard it is "
        "squeezing?",
        ["A force sensor in the fingertips", "A contact switch in the fingertips", "An encoder on the finger joint",
         "A gyroscope on the robot's wrist"], 0,
        "You need a sensor that answers 'how much', not 'yes or no'.",
        "A force sensor gives an amount. A contact switch only says that something touches, an encoder says where the "
        "finger is, and a gyroscope measures turning.",
        topic="measuring", level=1),
    tf("A bumper switch closes when the robot touches something. It can report the touch, but it cannot say how far "
       "away the next obstacle is.",
       True,
       "Which part of the world changes the state of a switch?",
       "A switch has two states and changes only on contact. Distance ahead needs a sensor such as lidar, ultrasound or a "
       "camera pair.",
       topic="measuring", level=1),
    out("""step = 5      # the sensor reports multiples of 5 mm
true_mm = [12, 13, 17, 18]
print([step * round(t / step) for t in true_mm])""",
        ["[10, 15, 15, 20]", "[10, 10, 15, 15]", "[15, 15, 20, 20]", "[12, 13, 17, 18]"], 0,
        "Each value goes to the closest multiple of 5.",
        "12 is nearest to 10, 13 and 17 are both nearest to 15, and 18 is nearest to 20. The resolution is 5 mm, so 13 mm "
        "and 17 mm cannot be told apart.",
        topic="measuring", level=2,
        diagram="""
true      12 13          17 18
           |   \\        /    |
reported  10     15  15     20
"""),
    fill("A robot drives at 2 metres per second. Its distance sensor gives 10 readings per second. Between two readings the "
         "robot moves _____ cm (a whole number).",
         "20",
         "First find how long it waits for the next reading.",
         "Ten readings per second means one every 0.1 s. In that time the robot moves 2 × 0.1 = 0.2 m = 20 cm without "
         "any new information.",
         topic="measuring", level=2),
    mcq("A distance sensor can report 0.2 m to 8 m. When nothing is close enough, it returns 8.0. How should the program "
        "read a value of 8.0?",
        ["Nothing was detected within 8 m", "An object stands at exactly 8 m", "The sensor has stopped working",
         "The path is clear beyond 8 m too"], 0,
        "Imagine a wall at 12 m and ask what the sensor would return.",
        "A value at the end of the range is a limit, not a measurement. A wall at 12 m gives 8.0 as well, so the program may "
        "not draw a wall at 8 m, nor assume that the space beyond is free.",
        topic="measuring", level=2),
    tf("A sensor that reports distance in steps of 0.01 mm must be correct to about 0.01 mm.",
       False,
       "Think of a wristwatch that shows seconds but was set wrongly.",
       "The step size is the resolution. The error can be far larger: a sensor with an offset of 2 mm still reports in "
       "neat steps of 0.01 mm.",
       topic="measuring", level=2),
    out("""turns_per_s = 9        # the wheel really turns forwards
photos_per_s = 10
step = 360 * turns_per_s / photos_per_s
seen = (step + 180) % 360 - 180
print(step, seen)""",
        ["324.0 -36.0", "324.0 36.0", "324.0 324.0", "36.0 -36.0"], 0,
        "From one photo to the next the wheel stops just short of a full turn.",
        "The mark moves 324 degrees between photos. That looks the same as 36 degrees backwards, the smaller move, so the "
        "wheel seems to turn slowly in reverse. More photos per second would show the real direction.",
        question="A camera watches a mark on a wheel. `seen` is the smallest turn, from -180 to 180 degrees, that would "
                 "explain two photos in a row. What does this print?",
        topic="measuring", level=3,
        analogy="Film of a car wheel that seems to roll backwards."),
    mcq("Far from any planet, an accelerometer's reading points the way the sensor is being accelerated. The same sensor now "
        "lies still on a level table on Earth. Apart from small errors, what does it read?",
        ["About 9.8 m/s² pointing upwards", "Zero, because its speed is constant",
         "About 9.8 m/s² pointing downwards", "A value that grows as time passes"], 0,
        "A test weight on a spring inside the sensor: what keeps it from falling?",
        "The sensor feels the push of the table, which is upwards and balances gravity, just as if it were accelerated "
        "upwards in empty space. In free fall it would read zero. This is why a robot can find 'up' from it when standing still, and must subtract gravity before it computes "
        "motion.",
        topic="measuring", level=3),
    mcq("An arm estimates contact force from its motor current, since more torque needs more current. With a direct drive it "
        "feels light touches. With a 100:1 gearbox it misses them. What is the best explanation?",
        ["Gearbox friction changes the current by more than a light touch does",
         "Gearbox ratios multiply a light touch until the current is saturated",
         "Gearbox turns delay a light touch until after the contact has ended",
         "Gearbox joints turn slowly, and current depends only on joint speed"], 0,
        "What else inside the joint does the motor have to work against?",
        "Seen from the motor, the outside torque is divided by the ratio, while friction in the gears takes a varying amount "
        "of current. The small signal drowns. A torque sensor after the gearbox avoids this.",
        topic="measuring", level=4),
    mcq("An encoder sits on the motor, before a gearbox with 1 degree of play. The arm is 1 m long. The encoder reports the "
        "target angle exactly, yet the arm's tip is up to 17 mm off. Which change lets the robot see the error?",
        ["Add an encoder on the joint, after the gearbox", "Add an encoder with more ticks, on the motor",
         "Average more encoder readings at the target", "Read the motor encoder at a much higher rate"], 0,
        "Where does the motor's angle stop being the arm's angle?",
        "1 degree is about 0.0175 rad, so 1 m × 0.0175 is about 17 mm at the tip. The play lies between motor and joint, "
        "and nothing measured at the motor contains it. Finer, faster or averaged motor readings describe the wrong place.",
        topic="measuring", level=4),
    # ---------------------------------------------------------------- noise
    mcq("The true distance to a wall is 50.0 cm. Within one second a sensor returns 52.1, 51.9, 52.0 "
        "and 52.0 cm. What is its main error?",
        ["A bias of about 2 cm", "Noise of about 2 cm", "A drift of about 2 cm", "A resolution of 2 cm"], 0,
        "Compare how far the readings are from each other with how far they are from the truth.",
        "The readings agree with each other to 0.1 cm, so there is little noise. They all sit 2 cm too high: a constant "
        "offset, called bias. Drift would show as a slow change.",
        topic="noise", level=1,
        diagram="""
truth                    readings
 50.0        51.0        52.0
  |                      .:.
  |<------- bias ------->|
""",
        analogy="Darts that land close together, but always to the right of the target."),
    tf("A sensor always reads 5 cm too far. Averaging 1,000 of its readings makes this 5 cm error disappear.",
       False,
       "What is the average of many numbers that are all too large?",
       "Averaging cancels errors that go both ways. A constant error goes one way in each reading, so it is still there in "
       "the average.",
       topic="noise", level=1),
    out("""rate_error = 0.5     # degrees per second
angle = 0.0
for second in range(60):
    angle += rate_error
print(angle)""",
        ["30.0", "0.5", "60.0", "120.0"], 0,
        "The same small amount is added once for every pass of the loop.",
        "60 × 0.5 = 30 degrees after one minute, although the robot never moved. Adding up a rate also adds up its "
        "bias.",
        question="A robot stands still, but its gyroscope reports 0.5 degrees per second. The program adds up the turning. What "
                 "does this print?",
        topic="noise", level=2),
    fill("Averaging n independent readings divides their noise by the square root of n. One reading has a noise of 8 mm "
         "(standard deviation). The average of 16 independent readings has a noise of _____ mm (a whole number).",
         "2",
         "Take the root before you divide.",
         "The square root of 16 is 4, and 8 / 4 = 2 mm. Dividing by 16 would promise far too much.",
         topic="noise", level=2),
    mcq("A force sensor is set to zero when the robot is switched on. An hour later, with nothing touching it, it reads 4 N, "
        "and the value creeps up as the motors warm. What helps most?",
        ["Setting it to zero again whenever nothing touches it", "Averaging each value over a longer stretch of readings",
         "Reading it at a much higher rate during the first hour", "Subtracting 4 N from each reading from the start"], 0,
        "The error is not the same now as it was an hour ago.",
        "This is drift: an offset that changes slowly. Averaging keeps it and a fixed correction is right at one moment only. "
        "Renewing the zero while the true force is known to be zero follows it.",
        topic="noise", level=2),
    out("""from math import sqrt
bias, noise = 3, 8      # mm, one reading
for n in (1, 4, 64):
    left = noise / sqrt(n)
    print(round(sqrt(bias**2 + left**2), 1))""",
        ["8.5\n5.0\n3.2", "8.5\n3.6\n3.0", "11.0\n7.0\n4.0", "8.0\n4.0\n1.0"], 0,
        "Only one of the two parts gets smaller as n grows.",
        "The noise falls to 8, 4 and 1 mm; the bias stays 3 mm. The roots of 73, 25 and 10 are 8.5, 5.0 and 3.2. However many "
        "readings you average, the total never goes below 3 mm.",
        question="The typical total error of an average is the square root of (bias² + remaining noise²). What does this "
                 "print?",
        topic="noise", level=3,
        diagram="""
error (mm)
 8.5 *
 5.0    *
 3.2          *
 3.0 - - - - - - - - - -  the bias: a floor
     1  4     64   readings averaged
"""),
    fill("A robot adds up its gyroscope to get an angle. After t seconds a bias has caused an error of 0.01 × t degrees, and "
         "noise a typical error of 0.3 × sqrt(t) degrees. The two errors are equally large at t = _____ seconds (a whole "
         "number above 0).",
         "900",
         "Set the two expressions equal and divide both sides by sqrt(t).",
         "0.01 × t = 0.3 × sqrt(t) gives sqrt(t) = 30, so t = 900 s. Before that noise matters more; after it bias does, because "
         "it grows with t and not with the root of t.",
         topic="noise", level=4),
    mcq("A program reads a sensor 1,000 times in one second and averages. The sensor itself takes a new measurement only 10 "
        "times per second and repeats it in between. By what factor does the average reduce the noise?",
        ["Roughly 3", "Roughly 10", "Roughly 32", "Roughly 100"], 0,
        "How many different measurements are in the pile?",
        "Only 10 of the readings are new, and the square root of 10 is about 3.2. Copies carry the same error, so they cannot "
        "cancel it. The root of 1,000, about 32, would need 1,000 independent readings.",
        topic="noise", level=4,
        analogy="Asking the same witness a hundred times does not give you a hundred witnesses."),
    # ---------------------------------------------------------------- calibration
    mcq("What does it mean to calibrate a sensor?",
        ["Compare it with known values and work out a correction", "Average its readings until they stop changing much",
         "Raise its rate until no movement can be missed", "Clean its surface and restart it before every single use"], 0,
        "How could you find out whether a kitchen scale tells the truth?",
        "Calibration needs a reference: a known weight, a measured distance, a level surface. The difference between reading "
        "and reference gives the correction. Averaging alone never shows what the truth is.",
        topic="calibration", level=1),
    fill("With nothing touching it, a force sensor reads 3 N (newtons). It should read 0, and this offset is the same at every "
         "force. While the robot pushes a door it reads 18 N. The corrected force is _____ N (a whole number).",
         "15",
         "Every reading contains the same extra amount.",
         "18 - 3 = 15 N. Reading the sensor with no load tells you the offset, and you take it off every later reading.",
         topic="calibration", level=1,
         analogy="Pressing the zero button on a kitchen scale with the empty bowl on it."),
    out("""raw_near, raw_far = 100, 500    # raw values
cm_near, cm_far = 0, 80         # true distances
raw = 350
share = (raw - raw_near) / (raw_far - raw_near)
print(cm_near + share * (cm_far - cm_near))""",
        ["50.0", "56.0", "70.0", "28.0"], 0,
        "How far along the way from 100 to 500 is 350?",
        "350 is 250 of the 400 raw steps, a share of 0.625, and 0.625 × 80 = 50 cm. Computing 350 / 500 × 80 = 56 forgets "
        "that zero distance gives a raw value of 100.",
        question="A sensor whose raw value grows evenly with distance was checked at two known distances. What does this "
                 "print?",
        topic="calibration", level=2),
    mcq("A distance sensor read 53 cm at a true 50 cm, so the program now subtracts 3 cm. At a true 50 cm it is right, but at "
        "a true 200 cm it reads 209 cm after the correction. What is the likely cause?",
        ["A scale error that one test distance cannot reveal", "A noise level that needs a longer average to vanish",
         "A drift that began right after the first correction", "A resolution that is too coarse to show whole cm"], 0,
        "Compare the raw errors at the two distances.",
        "The raw errors are 3 cm at 50 cm and 12 cm at 200 cm: 6% both times. That is a scale error, not an offset. With one "
        "test point the two look the same; a second distance separates them.",
        topic="calibration", level=2,
        diagram="""
true       50 cm    200 cm
raw        53       212
raw error   3        12      6% both times: scale
if offset   3         3
"""),
    tf("Calibration can remove a constant offset, but not the random scatter from one reading to the next.",
       True,
       "A correction must be known before the reading arrives.",
       "A fixed formula can undo an error that repeats. Noise is different each time, so no fixed formula fits it; "
       "averaging or fusing reduces it instead.",
       topic="calibration", level=2),
    out("""import numpy as np
true_cm = [0, 10, 20, 30]
raw = [2, 13, 24, 35]
slope, offset = np.polyfit(true_cm, raw, 1)
print(round((46 - offset) / slope, 1))""",
        ["40.0", "41.8", "44.0", "43.6"], 0,
        "Find by how much raw grows for every 10 cm, then go one step further.",
        "Raw grows by 11 for every 10 cm, so raw = 1.1 × true + 2. Solving 46 = 1.1 × true + 2 gives 40 cm. Leaving out the offset "
        "gives 41.8, leaving out the slope gives 44.",
        question="The line raw = slope × true + offset is fitted to four known distances. Which true distance belongs to a raw "
                 "value of 46?",
        topic="calibration", level=3),
    out("""facing_up = 9900        # mm/s2, bias included
turned_over = -9700     # same axis, same bias
print((facing_up + turned_over) / 2,
      (facing_up - turned_over) / 2)""",
        ["100.0 9800.0", "9800.0 100.0", "200.0 19600.0", "0.0 9800.0"], 0,
        "Write the readings as bias + g and bias - g. What cancels in the sum?",
        "The sum is 2 × bias = 200, so the bias is 100. The difference is 2 × g = 19,600, so g is 9,800. No exact reference was "
        "needed, only turning the sensor over.",
        question="An accelerometer axis is read pointing up and then pointing down. What does this print?",
        topic="calibration", level=3),
    mcq("A robot draws lidar points on its camera image to check how the two are mounted. The points miss an object by 4 cm "
        "at 2 m, 8 cm at 4 m and 20 cm at 10 m. Which error in the assumed mounting fits best?",
        ["The angle between the sensors is wrong by about 1 degree",
         "The spacing between the sensors is wrong by about 4 cm",
         "The camera sits about 4 cm further forward than assumed",
         "The lidar adds about 4 cm to every distance it reports"], 0,
        "Divide each miss by its distance.",
        "The miss is 2% of the distance each time, and 0.02 rad is about 1.1 degrees. A wrong angle opens like a fan. A "
        "wrong spacing would give the same miss in cm at every distance.",
        topic="calibration", level=3,
        diagram="""
distance    2 m    4 m    10 m
miss        4 cm   8 cm   20 cm     wrong angle (seen here)
miss        4 cm   4 cm    4 cm     wrong spacing
"""),
    mcq("A sensor's curve was measured at 6 distances from 20 to 60 cm, and three correction curves were fitted (table). The "
        "sensor's noise is about 0.3 cm. The robot will use the sensor from 20 to 90 cm. Which correction should it use?",
        ["The parabola, once it has also been tested at up to 90 cm",
         "The parabola, since its miss of 0.2 cm holds up to 90 cm too",
         "The degree 5 curve, since it follows the sensor with no miss",
         "The straight line, since it cannot bend away beyond 60 cm"], 0,
        "How many unknowns does each curve have, and how small a miss does the noise allow?",
        "The line misses by 10 times the noise, so the true curve is bent. A curve of degree 5 has 6 coefficients and passes "
        "through any 6 points, noise included, so its zero miss proves nothing. The parabola misses by about the noise, as a good "
        "fit should, but no point says what happens beyond 60 cm.",
        code="""
fitted curve      typical miss at the 6 points
straight line     3.0 cm
parabola          0.2 cm
degree 5          0.0 cm
""", lang="text",
        topic="calibration", level=4),
    # ---------------------------------------------------------------- odometry
    mcq("What is wheel odometry?",
        ["Estimating movement by adding up how far the wheels turn", "Measuring the distance to a wall by timing a pulse",
         "Finding a position by recognising landmarks on a map", "Choosing how fast each of the wheels should turn next"], 0,
        "The word is related to the odometer, the kilometre counter in a car.",
        "Encoders count wheel turns and the wheel size turns them into distance. It needs nothing outside the robot, which "
        "is its strength and its weakness: nothing outside corrects it.",
        topic="odometry", level=1,
        analogy="Walking with your eyes closed and counting steps to know where you are."),
    out("""ticks = 250
ticks_per_turn = 100
cm_per_turn = 40
turns = ticks / ticks_per_turn
print(turns * cm_per_turn)""",
        ["100.0", "80.0", "120.0", "625.0"], 0,
        "First turn the ticks into turns. They need not be a whole number.",
        "250 / 100 = 2.5 turns, and 2.5 × 40 = 100 cm. Rounding the turns to 2 or 3 would lose or invent 20 cm.",
        question="An encoder counts ticks as a wheel rolls without slipping. What does this print (distance in cm)?",
        topic="odometry", level=1),
    tf("A drive wheel spins on loose sand while the robot stays where it is. The wheel's encoder still counts ticks as if "
       "the robot were moving.",
       True,
       "To which part is the encoder attached?",
       "The encoder measures the wheel's rotation, not the robot's movement. During slip the two are different, and the "
       "tick count alone does not show it.",
       topic="odometry", level=1),
    out("""import math
radius = 0.1            # metres
ticks_per_turn = 360
ticks = 1800
turns = ticks / ticks_per_turn
print(round(turns * 2 * math.pi * radius, 2))""",
        ["3.14", "1.57", "6.28", "0.63"], 0,
        "Work out the turns, then the length of one turn.",
        "1800 / 360 = 5 turns. One turn is 2 × pi × 0.1 = 0.628 m, so 5 turns are 3.14 m. Leaving out the 2 gives 1.57; "
        "using the diameter as the radius gives 6.28.",
        topic="odometry", level=2,
        diagram="""
one turn of the wheel, rolled out on the floor

  (o) ------------------------> (o)
      2 x pi x radius = 0.628 m
"""),
    out("""count = [500, 620, 750, 750]   # running tick count
mm_per_tick = 2
print((count[-1] - count[0]) * mm_per_tick)""",
        ["500", "1500", "5240", "250"], 0,
        "The counter did not start at zero.",
        "The count went from 500 to 750: 250 ticks of 2 mm are 500 mm. Using the last count alone gives 1500, and adding up "
        "all counts gives 5240; both treat a running count as movement.",
        question="The encoder's count was read four times during a drive. What does this print (mm)?",
        topic="odometry", level=2),
    mcq("A robot's tyres have worn down, so one turn covers 2% less ground than the program assumes. The odometry says "
        "50 m. How far did the robot really go?",
        ["About 49 m", "About 51 m", "About 48 m", "Exactly 50 m"], 0,
        "The number of turns is right. What is wrong is the length of each.",
        "Each turn covers 98% of what is assumed, so 0.98 × 50 = 49 m. The error is a share of the distance: it is 1 m here "
        "and would be 10 m after 500 m.",
        topic="odometry", level=2),
    out("""before = 65_500
now = 100
size = 65_536           # the counter runs 0..65535
print((now - before) % size)""",
        ["136", "-65400", "65400", "100"], 0,
        "How many ticks to the end of the counter, and how many after it?",
        "From 65,500 it is 36 ticks to the wrap at 65,536, then 100 more: 136. The plain difference, -65,400, would make the "
        "robot jump far backwards. For a wheel that only turns forwards, the modulo is right as long as the counter "
        "goes less than once round between two readings.",
        question="A wheel turns slowly forwards. Its tick counter starts again at 0 after 65,535. What does this print?",
        topic="odometry", level=3,
        analogy="A clock: from 11 to 2 is 3 hours, not minus 9."),
    fill("A program computes speed by counting ticks every 20 ms. Each tick is 1 mm of travel. The smallest speed above zero "
         "that a single 20 ms count can show is _____ mm per second (a whole number).",
         "50",
         "How many 20 ms periods fit in one second?",
         "One tick in 0.02 s is 1 / 0.02 = 50 mm/s. A robot creeping at 10 mm/s shows 0 most of the time and 50 now and then. A "
         "longer period, or timing the gap between ticks, gives finer steps.",
         topic="odometry", level=3),
    mcq("The program assumes a wheel 1% larger than it is. The robot drives forward until its odometry says 10 m, then backward "
        "until it says 0. It ends where it began. What does this test show?",
        ["Little, because the error going out is undone coming back", "The wheel size is right, because the odometry ended at 0",
         "The error is random, because it averaged out over 20 m", "The wheels slipped, because a 1% error has to be visible"], 0,
        "How far from the start was the robot at the turning point?",
        "It went only about 9.9 m out and 9.9 m back, so the scale error cancels. Checking a scale needs an outside "
        "measurement, such as a tape along a straight run in one direction.",
        topic="odometry", level=3,
        diagram="""
odometry   0 --------------------> 10.0 m
real       0 -------------------> 9.9 m
back       both return to 0: the error is hidden
"""),
    mcq("A two-wheeled robot has slightly unequal wheels, and its assumed wheel spacing is slightly wrong. Steered by its own "
        "odometry, it drives a square clockwise and ends almost exactly at the start. What should be tried before trusting the odometry?",
        ["The same square, driven counter-clockwise instead", "The same clockwise square, driven much slower",
         "The same clockwise square, averaged over ten runs", "The same clockwise square, with more ticks per turn"], 0,
        "One of the two errors changes its effect when all corners turn the other way.",
        "Unequal wheels bend the straight parts one way whatever the direction of the square; a wrong spacing makes each "
        "corner too large or too small. In one direction they can cancel, in the other they add up. Repeating the same "
        "square repeats the cancelling.",
        topic="odometry", level=4),
    # ---------------------------------------------------------------- ranging
    mcq("An ultrasonic sensor sends a click and times how long the echo takes. Why does the program halve speed × time to get "
        "the distance to the object?",
        ["The sound travels to the object and back again", "The sound loses half its speed when it is reflected",
         "The sensor sends two clicks and times both of them", "The echo is only half as loud as the original click"], 0,
        "Trace the path of the click with your finger.",
        "The time covers the way there and the way back, so speed × time is twice the distance. Loudness changes, but the "
        "speed of sound does not change at the reflection.",
        topic="ranging", level=1,
        diagram="""
sensor  )))  ----- there ----->  |
             <---- back -------  | object
""",
        analogy="Shouting towards a cliff: the echo you hear has crossed the valley twice."),
    fill("Sound travels 34 cm per millisecond. An ultrasonic sensor hears its echo 10 milliseconds after the click. The object "
         "is _____ cm away (a whole number). Use distance = speed × time / 2.",
         "170",
         "The formula already takes care of the way back.",
         "34 × 10 = 340 cm there and back, and half of it is 170 cm.",
         topic="ranging", level=1),
    mcq("A robot uses only an ultrasonic sensor, which listens for the echo of a sound. Straight ahead, at the same distance, "
        "which of these is it most likely to miss?",
        ["A thick wool curtain", "A flat wooden door", "A painted brick wall", "A large metal cabinet"], 0,
        "In which room would a clap sound dull?",
        "Soft, thick material absorbs much of the sound, so little comes back. Hard flat surfaces that face the sensor give a "
        "strong echo.",
        topic="ranging", level=1),
    out("""speed = 0.3        # metres per nanosecond
echo_ns = 40       # time until the pulse returns
print(speed * echo_ns / 2)""",
        ["6.0", "12.0", "24.0", "3.0"], 0,
        "It is the same formula as for sound, with another speed.",
        "0.3 × 40 = 12 m there and back, so the object is 6 m away. The whole trip took 40 billionths of a second, which is why "
        "lidar needs a very fast clock.",
        question="A lidar sends a pulse of light. What does this print (metres)?",
        topic="ranging", level=2),
    mcq("A delivery robot with lidar approaches a clean glass door at an angle. A wall stands 3 m behind the "
        "door. What will its lidar often report?",
        ["The wall behind, as if there were no door", "The door, more precisely than a wooden one",
         "The door, but at half of its true distance", "A point midway between the door and the wall"], 0,
        "What do you see when you look at a clean window?",
        "Most of the light passes through clean glass and returns from the wall. The space then looks free. An ultrasonic "
        "sensor that faces the glass usually does notice it, because sound bounces off.",
        topic="ranging", level=2),
    tf("If a person can clearly see an object in a lit room, a lidar will get enough light back from it to measure its "
       "distance.",
       False,
       "The lidar must live on the small part of its own light that comes back.",
       "A matt black object stands out to the eye against a light wall, yet it can absorb so much of the pulse that nothing "
       "usable returns, above all far away. Mirrors and glass are other exceptions.",
       topic="ranging", level=2),
    tf("A lidar that scans in one level plane, 20 cm above the floor, can see a table's legs and miss the table top at 75 cm.",
       True,
       "Imagine a sheet of paper held level at that height.",
       "The scan contains only what crosses its plane. A tall robot could drive its upper part into the table top, although "
       "the scan shows free space between the legs.",
       topic="ranging", level=2,
       diagram="""
75 cm  =====================   table top: not seen
          |             |
          |             |
20 cm  - -x- - - - - - -x- -   scan: two legs
          |             |
"""),
    out("""import math
step = math.radians(0.5)      # angle between two beams
leg = 0.04                    # a chair leg, metres wide
for distance in (1, 4, 8):
    gap = distance * step
    print(distance, gap < leg)""",
        ["1 True\n4 True\n8 False", "1 True\n4 False\n8 False", "1 True\n4 True\n8 True", "1 False\n4 False\n8 True"], 0,
        "Half a degree is about 0.0087 radians.",
        "The gaps are about 0.9, 3.5 and 7.0 cm. At 8 m the 4 cm leg fits between two beams and can be missed. The gap between "
        "beams grows in step with the distance.",
        question="A gap smaller than the leg means that at least one beam hits it. What does this print?",
        topic="ranging", level=3,
        diagram="""
        . '   .      gap at 8 m: 7.0 cm
lidar o  - - - - -  leg 4 cm fits between
        ' .   '      gap at 1 m: 0.9 cm
"""),
    mcq("An ultrasonic sensor computes distance with the speed of sound at 20 °C, 343 m/s. It now works in a cold store at 0 °C, "
        "where sound travels at 331 m/s. How are its distances wrong?",
        ["Too long, by about 3.6% at any distance", "Too short, by about 3.6% at any distance",
         "Too long, by about 12 cm at any distance", "Too short, by about 12 cm at any distance"], 0,
        "Does a slower echo arrive earlier or later than expected?",
        "Slower sound returns later, and the program reads a later echo as a longer way. The factor is 343 / 331 = 1.036, so "
        "it is a scale error: 3.6 cm at 1 m, 18 cm at 5 m.",
        topic="ranging", level=3),
    mcq("An ultrasonic sensor clicks every 10 ms and measures from the latest click to the next echo. Sound travels 340 m/s. "
        "The only object is a wall 2.55 m away. What distance does it report?",
        ["0.85 m", "2.55 m", "1.70 m", "4.25 m"], 0,
        "How long does the echo really take, and what has happened in the meantime?",
        "The echo needs 2 × 2.55 / 340 = 15 ms. By then a new click went out at 10 ms, so the sensor measures 5 ms and "
        "reports 340 × 0.005 / 2 = 0.85 m: a ghost obstacle. The clicks must be further apart than the longest echo.",
        topic="ranging", level=4,
        diagram="""
ms      0         10        20
click   |          |         |
echo                    ^ 15 ms, from the FIRST click
                   |<-->| 5 ms: what the sensor measures
"""),
    mcq("A thin upright board stands 2 m from a lidar, in front of a wall at 4 m. Along the board's edges, and only there, the "
        "scan shows points in empty space, at distances between 2 and 4 m. What is the most likely cause?",
        ["One beam spot hits both board and wall, and the echoes are mixed",
         "One beam is reflected from board to wall and needs twice as long",
         "One beam bends around the board's edge and takes a longer path",
         "One beam meets dust in the air, which gathers along board edges"], 0,
        "A laser spot is small, but it is not a point.",
        "When part of the spot lands on the board and part on the wall, two echoes overlap and some lidars return a value in "
        "between. A detour over the wall would give 4 m or more. Such points hang in the air at edges. Filters remove points that have no close neighbours along the "
        "surface.",
        topic="ranging", level=4),
    # ---------------------------------------------------------------- cameras
    mcq("A robot has one camera and takes one photo. It knows nothing about the size of the things it sees. What can it work out "
        "for a single point of the photo?",
        ["The direction to the point, not its distance", "The distance to the point, not its direction",
         "Both the direction and the distance of the point", "Only the speed at which the point is moving"], 0,
        "Why can a thumb hide the moon?",
        "Every point along one line of sight lands on the same pixel. The pixel gives the line, and nothing in one photo "
        "says how far along the line the point is.",
        topic="cameras", level=1,
        diagram="""
camera  o-----x------------x-----------x---->
              all three land on the same pixel
"""),
    fill("In a simple camera, height in pixels = f × real height / distance, where f is the focal length in pixels. With "
         "f = 500, a door 2 m tall at a distance of 10 m is _____ pixels tall (a whole number).",
         "100",
         "Put the three numbers into the formula.",
         "500 × 2 / 10 = 100 pixels. The metres cancel, so pixels remain.",
         topic="cameras", level=1),
    tf("A person stands facing a camera and then moves back to twice the distance. In the picture they are now a quarter as "
       "tall as before.",
       False,
       "Height in pixels is f × real height / distance.",
       "Doubling the distance halves the height. The width halves too, so it is the area in the picture that falls to a "
       "quarter.",
       topic="cameras", level=1),
    out("""f = 400          # focal length in pixels
centre = 320     # middle column of the image
x, z = 0.5, 2.0  # metres to the right, metres ahead
print(centre + f * x / z)""",
        ["420.0", "100.0", "220.0", "1920.0"], 0,
        "Work out the shift from the middle first.",
        "The shift is 400 × 0.5 / 2 = 100 pixels to the right of column 320, so 420. Dividing x by z is what makes far things "
        "crowd towards the middle.",
        question="In which image column does the point appear?",
        topic="cameras", level=2,
        diagram="""
column  0        320  420      640
        |---------|----*--------|
                  |<-->|
                   100 px
"""),
    fill("Two cameras sit side by side, 0.1 m apart (the baseline). A point appears 20 pixels further left in the right image than "
         "in the left one (the disparity). Depth = f × baseline / disparity, with f = 600 pixels. The depth is _____ m "
         "(a whole number).",
         "3",
         "Multiply the first two before dividing.",
         "600 × 0.1 / 20 = 60 / 20 = 3 m. A nearer point would shift more between the two images.",
         topic="cameras", level=2,
         analogy="Hold up a finger and blink one eye, then the other: the finger jumps, the far wall hardly moves."),
    mcq("A robot drives through a dim warehouse, and its camera images are smeared sideways whenever it turns. What reduces the "
        "smear without slowing the robot?",
        ["More light, so that the shutter can open for a shorter time", "A longer exposure, so that each image collects more light",
         "More pixels, so that the smear is drawn in finer steps", "More images per second, each with the same exposure"], 0,
        "How far does the scene move while one image is being taken?",
        "Smear in pixels is the image's motion times the exposure time. Only a shorter exposure shrinks it, and in the dark "
        "that needs added light (or a noisier image). A higher image rate does not shorten the exposure by itself.",
        topic="cameras", level=2),
    out("""f_times_b = 60       # focal length x baseline
for d in (40, 10):   # disparity in pixels
    right = f_times_b / d
    off_by_one = f_times_b / (d - 1)
    print(right, round(off_by_one - right, 2))""",
        ["1.5 0.04\n6.0 0.67", "1.5 0.04\n6.0 0.15", "1.5 0.67\n6.0 0.04", "1.5 1.54\n6.0 6.67"], 0,
        "Losing one pixel out of 10 is worse than losing one out of 40.",
        "60 / 39 is 1.54, only 0.04 m too far. 60 / 9 is 6.67, already 0.67 m too far. At 4 times the depth the error is about "
        "16 times as large: it grows with the square of the depth.",
        question="Stereo depth is f × baseline / disparity. What does this print: the depth, and the error if the disparity is "
                 "measured one pixel too small?",
        topic="cameras", level=3),
    mcq("A stereo camera measures furniture well, but gives no useful depth in the middle of a plain white wall. Why?",
        ["No patch of wall can be matched with one certain patch in the other image",
         "White paint reflects too much light for the two cameras to focus on it",
         "A wall is flat, and the depth of flat things needs a third camera",
         "The disparity of a wall is zero, so the formula divides by zero"], 0,
        "What has to be found in both images before a shift can be measured?",
        "Stereo needs the same detail in both images. On a blank wall all patches look alike, so any shift fits. Some depth "
        "cameras project a pattern of dots to add the missing detail.",
        topic="cameras", level=3),
    mcq("A team doubles the distance between its two stereo cameras and keeps everything else. What do they gain, and what do they "
        "lose?",
        ["Better depth far away, but a larger blind zone close to the cameras",
         "Better depth close up, but a larger depth error for far-away objects",
         "Better depth everywhere, but only half as many pixels in each image",
         "Better depth in dim light, but more motion blur when the robot turns"], 0,
        "Think of the disparity of a far point, then of what both cameras can see at arm's length.",
        "Depth = f × baseline / disparity, so a wider baseline doubles every disparity and one pixel of error costs less. "
        "Close objects shift so far that they leave one image or cannot be matched.",
        topic="cameras", level=3),
    mcq("While a robot spins quickly on the spot, vertical poles look slanted in its camera images. The images are sharp, and the "
        "poles look straight when the robot stands still. What is the likely cause?",
        ["The image rows are read one after another, not all at once",
         "The exposure is too long, so each row shows several moments",
         "The lens bends straight lines, more strongly near the edges",
         "The camera is mounted at an angle, tilted towards one side"], 0,
        "Which explanations would also slant the poles at rest, or blur them?",
        "With a rolling shutter each row is taken a little later than its neighbour, and by then the pole has moved sideways in "
        "the image. "
        "Long exposure would blur; lens and mounting errors would stay at rest. A global shutter takes all rows together.",
        topic="cameras", level=4,
        diagram="""
row 1  |          here the top row is read first
row 2   |
row 3    |        the pole has moved on
row 4     |       bottom row read last
"""),
    mcq("A level camera 1 m above a flat floor finds distance from where an object meets the floor: distance = f × height / rows "
        "below the horizon, f = 500. The detector gives 50 rows for the bottom edge of a box, but the box stands on a 0.5 m table. "
        "What is reported, and what is true?",
        ["10 m reported, 5 m true", "10 m reported, 20 m true", "5 m reported, 10 m true", "10 m reported, 10 m true"], 0,
        "How far below the camera is the bottom of the box really?",
        "The method assumes the full 1 m: 500 × 1 / 50 = 10 m. The edge is only 0.5 m below the camera, so the true distance is "
        "500 × 0.5 / 50 = 5 m. A distance from one image is as good as the assumption behind it, and here the robot thinks it has "
        "twice the space.",
        topic="cameras", level=4),
    # ---------------------------------------------------------------- filtering
    out("""from statistics import mean, median
cm = [10, 10, 90, 10, 30]
print(mean(cm), median(cm))""",
        ["30 10", "10 30", "30 90", "10 10"], 0,
        "One of the two only looks at the middle after sorting.",
        "The mean is 150 / 5 = 30: the wild 90 pulls it up. Sorted, the values are 10, 10, 10, 30, 90, and the middle one is "
        "10. One wild reading cannot move the median far.",
        question="Five distance readings of the same object, one of them wild. What does this print?",
        topic="filtering", level=1,
        analogy="One billionaire walks into a tea stall: the average wealth explodes, the middle person's does not."),
    tf("Averaging over more past readings makes a signal smoother and has no other effect on how the robot sees changes.",
       False,
       "What does the average contain just after something has changed?",
       "The old readings are still in the window, so the average needs time to follow. Smoother also means later.",
       topic="filtering", level=1),
    out("""x = [0, 0, 0, 9, 9, 9, 9]
n = 3
print([sum(x[i - n + 1:i + 1]) // n for i in range(n - 1, len(x))])""",
        ["[0, 3, 6, 9, 9]", "[0, 0, 9, 9, 9]", "[0, 9, 9, 9, 9]", "[3, 6, 9, 9, 9]"], 0,
        "Slide a window of three values along the list, starting with the first three.",
        "The windows sum to 0, 9, 18, 27 and 27. The input jumps at once; the average climbs over three readings. That is the "
        "price of smoothing.",
        question="A moving average of three readings runs over a sudden change. What does this print?",
        topic="filtering", level=2,
        diagram="""
input     0   9   9   9
average   0   3   6   9
              ^   ^
              still on the way
"""),
    out("""y = 0.0
history = []
for x in [8, 8, 8]:
    y = y + 0.5 * (x - y)
    history.append(y)
print(history)""",
        ["[4.0, 6.0, 7.0]", "[4.0, 8.0, 12.0]", "[4.0, 4.0, 4.0]", "[8.0, 8.0, 8.0]"], 0,
        "Each step covers half of the way that is left.",
        "0 to 4, 4 to 6, 6 to 7: the gap to 8 is halved each time. This low-pass filter needs to remember only one number, the "
        "last output.",
        topic="filtering", level=2),
    out("""from statistics import median
x = [5, 5, 50, 5, 5, 9, 9, 9]
print([median(x[i:i + 3]) for i in range(len(x) - 2)])""",
        ["[5, 5, 5, 5, 9, 9]", "[20, 20, 20, 6, 7, 9]", "[5, 50, 5, 5, 9, 9]", "[5, 5, 5, 5, 7, 9]"], 0,
        "Sort each group of three and take the one in the middle.",
        "The single 50 is never in the middle of its group, so it vanishes. The lasting change from 5 to 9 stays a clean "
        "step. An average would smear both.",
        question="A median of three readings slides over the signal. What does this print?",
        topic="filtering", level=2),
    tf("In the filter y = y + a × (x - y), setting a = 1 makes the output equal to the newest reading x, with no smoothing.",
       True,
       "Put a = 1 into the formula and simplify.",
       "y + 1 × (x - y) = x. With a near 0 the output hardly moves; values in between trade smoothness against speed.",
       topic="filtering", level=2),
    fill("While a value changes steadily, an average of the last n readings lags by (n - 1) / 2 readings. A robot averages its last "
         "21 distance readings, taken 100 times per second, and drives at 2 m/s towards a wall. The averaged distance is _____ cm "
         "behind the true one (a whole number).",
         "20",
         "Readings, then seconds, then centimetres.",
         "The lag is 10 readings = 0.1 s, and 2 m/s × 0.1 s = 0.2 m = 20 cm. The robot is 20 cm closer to the wall than it "
         "thinks.",
         topic="filtering", level=3),
    fill("A distance signal is constant except for glitches that last two readings in a row, with long quiet stretches in between. "
         "A sliding median over 3 readings lets them through. The smallest odd window that removes them has _____ readings "
         "(a whole number).",
         "5",
         "The glitch must never fill more than half of the window.",
         "In a window of 3, two bad readings are the majority and reach the middle. In a window of 5 the three good ones hold the "
         "middle.",
         topic="filtering", level=3),
    mcq("A robot follows a wall at a fixed distance and steers by its latest distance reading. Someone averages over a much longer "
        "window to get a calmer signal. Now the robot swings from side to side. Why?",
        ["It corrects for where it was, and so keeps steering too long",
         "It gets fewer readings per second, and so steers less often",
         "It has lost the average distance, and so aims at another line",
         "It sees noise that the shorter window had been hiding from it"], 0,
        "What does the averaged distance still say just after the robot has reached the line?",
        "The delay means the robot is told to turn after it has already arrived, overshoots, and then does the same on the other "
        "side. A smoother signal can make a control loop worse. Use a shorter window or steer more gently.",
        topic="filtering", level=3,
        analogy="A shower whose hot tap answers late: you turn too far, then too far back."),
    mcq("A signal has ordinary jitter and now and then a single wild reading. A team uses a low-pass filter and a sliding median. "
        "Which order is better, and why?",
        ["Median first, or the low-pass spreads each wild value over many readings",
         "Median last, or the jitter would hide the wild values from the median",
         "Either one, because applying two filters gives the same result in any order",
         "Median last, because its delay counts only when it is the first of the two"], 0,
        "Follow one wild value of 1,000 through a low-pass filter.",
        "After a low-pass the spike becomes a long tail of raised values, which no short median can remove. A median takes it out "
        "whole while it is still one reading. The order matters because a median is not a linear operation.",
        topic="filtering", level=4),
    out("""import math
deg = [350, 10, 30]
rad = [math.radians(d) for d in deg]
s = sum(math.sin(r) for r in rad)
c = sum(math.cos(r) for r in rad)
print(sum(deg) / 3, round(math.degrees(math.atan2(s, c))))""",
        ["130.0 10", "10.0 10", "130.0 130", "130.0 190"], 0,
        "Draw the three directions on a compass and ask for the middle one.",
        "350 degrees is the same direction as -10, so the three point to -10, 10 and 30: the middle is 10. The plain average, 130, "
        "points away from all of them. Adding up arrows (sines and cosines) avoids the jump at 360.",
        question="Three compass readings are averaged in two ways. What does this print?",
        topic="filtering", level=4),
    # ---------------------------------------------------------------- fusion
    mcq("Two sensors measure the same distance. Both are right on average and their errors are independent, but A scatters much "
        "less than B. How should a robot combine them?",
        ["Use both, and give A the larger weight", "Use both, and give B the larger weight",
         "Use both, always with equal weights", "Use only A, since B can add nothing"], 0,
        "If one friend is usually closer to the truth than another, what do you do with the two guesses?",
        "The steadier sensor deserves more say, but B still carries information: a well-weighted mix scatters less than A "
        "alone. Equal weights let B's scatter in too strongly.",
        topic="fusion", level=1),
    fill("A laser says 100 cm and an ultrasonic sensor says 104 cm. The robot trusts the laser more: it uses a weight of 0.75 for "
         "the laser and 0.25 for the other. The fused distance is _____ cm (a whole number).",
         "101",
         "Multiply each reading by its weight, then add.",
         "0.75 × 100 + 0.25 × 104 = 75 + 26 = 101 cm. The result lies between the two and closer to the trusted one.",
         topic="fusion", level=1),
    out("""a, var_a = 10.0, 1.0
b, var_b = 15.0, 4.0
w_a, w_b = 1 / var_a, 1 / var_b
print((w_a * a + w_b * b) / (w_a + w_b))""",
        ["11.0", "12.5", "14.0", "11.7"], 0,
        "The weights are 1 and 0.25. How much of the total belongs to each?",
        "(1 × 10 + 0.25 × 15) / 1.25 = 13.75 / 1.25 = 11. Swapping the weights gives 14, equal weights give 12.5, and weighting by "
        "1 / standard deviation gives 11.7.",
        question="Variance is the standard deviation squared: small means steady. What does this print?",
        topic="fusion", level=2,
        diagram="""
A 10 ----*------------------- 15 B
         11
 weight 0.8           weight 0.2
"""),
    out("""v1, v2 = 6, 3           # variances of the two sensors
fused = 1 / (1 / v1 + 1 / v2)
print(round(fused, 1), fused < min(v1, v2))""",
        ["2.0 True", "4.5 False", "9.0 False", "0.5 True"], 0,
        "Add the two fractions first, then turn the result over.",
        "1/6 + 1/3 = 1/2, and its inverse is 2. That is smaller than 3, the better of the two: with the right weights the fused value "
        "is steadier than either sensor.",
        question="Two independent sensors without bias are fused with the best weights. What does this print?",
        topic="fusion", level=2),
    mcq("A gyroscope gives a smooth angle that slowly drifts away. An accelerometer gives a tilt that does not drift but is noisy, "
        "above all when the robot shakes. Why do they make a good pair?",
        ["Each is good on the time scale where the other is weak", "Each measures the same thing with the same kind of error",
         "Each removes the other's noise as soon as they are added", "Each needs no calibration as long as the other one runs"], 0,
        "Ask which one you would trust over one second, and which over one hour.",
        "Over a second the gyroscope is better; over an hour only the accelerometer still knows where down is. A fusion filter takes "
        "the quick changes from one and the slow level from the other.",
        topic="fusion", level=2),
    out("""sd_a, sd_b = 1.0, 3.0      # standard deviations
def weight_of_a(power):
    wa, wb = 1 / sd_a**power, 1 / sd_b**power
    return round(wa / (wa + wb), 2)
print(weight_of_a(2), weight_of_a(1))""",
        ["0.9 0.75", "0.75 0.9", "0.9 0.33", "0.1 0.25"], 0,
        "With power 2 the weights are 1 and 1/9.",
        "1 / (1 + 1/9) = 0.9 and 1 / (1 + 1/3) = 0.75. The best weights use the variance, power 2. With standard deviations the "
        "noisy sensor gets a quarter of the say instead of a tenth.",
        topic="fusion", level=3),
    mcq("Sensor A scatters by 3 cm around the truth. Sensor B scatters by only 0.5 cm, but around a value 6 cm too long. The robot "
        "fuses them with weights of 1 / variance. What happens?",
        ["The result is steady and close to 6 cm too long", "The result is steady and close to the true value",
         "The result scatters more than A does on its own", "The result lies halfway, about 3 cm too long"], 0,
        "What does the variance of B say about its offset?",
        "B's weight is 36 times A's, so the result sits near B's wrong value and looks convincing because it hardly moves. Variance "
        "describes scatter, not bias: remove the bias first.",
        topic="fusion", level=3,
        diagram="""
      truth                 6 cm too long
A  . . .|. . .
B       |                    .:|:.
fused   |                   .:|:.   steady, wrong
"""),
    fill("Two sensors each have an error variance of 4. Of this, 3 comes from a cause they share, which hits both in the same way, "
         "and 1 is their own, independent part. The variance of their plain average is _____ (one decimal).",
         "3.5",
         "Averaging halves the variance of only one of the two parts.",
         "The shared part stays at 3, and the independent part falls from 1 to 0.5: 3.5 in total. A formula that assumes independence "
         "would promise 2 and make the robot far too sure of itself.",
         topic="fusion", level=4),
    out("""angle = 0.0            # the robot stands level
gyro = 1.0             # degrees/s: pure bias
tilt = 0.0             # accelerometer, correct
dt = 0.1
for _ in range(1000):
    angle = 0.9 * (angle + gyro * dt) + 0.1 * tilt
print(round(angle, 1))""",
        ["0.9", "0.0", "100.0", "0.1"], 0,
        "After a long time the angle no longer changes: write down what that means for one pass.",
        "At rest angle = 0.9 × (angle + 0.1), so 0.1 × angle = 0.09 and angle = 0.9. The accelerometer stops the growth to 100 "
        "degrees, but a bias in the gyroscope leaves a constant error. More weight on the tilt would shrink it and let in more "
        "noise.",
        question="A complementary filter mixes a gyroscope with a tilt reading. What does this print?",
        topic="fusion", level=4),
    # ---------------------------------------------------------------- timing
    mcq("Each camera image carries a time stamp. For combining it with other sensors, which moment should the stamp give?",
        ["When the image was taken", "When the image was processed", "When the image was displayed",
         "When the image was saved"], 0,
        "The picture shows the world at one moment. Which one?",
        "The image describes the scene at the moment of capture. Processing and saving come later, and the difference is exactly "
        "what other sensors need to know about.",
        topic="timing", level=1,
        analogy="A letter's date tells you when it was written; the postman's visit tells you only when it came."),
    tf("Two healthy, well-calibrated sensors can disagree about where a moving ball is, only because one reading is older than "
       "the other.",
       True,
       "Where was the ball when each reading was taken?",
       "Each is right about its own moment. The ball has moved in between, so the positions differ without any fault in either "
       "sensor.",
       topic="timing", level=1),
    out("""lidar_ms = [0, 100, 200]
camera_ms = [30, 170, 240]
print([min(lidar_ms, key=lambda t: abs(t - c))
       for c in camera_ms])""",
        ["[0, 200, 200]", "[0, 100, 200]", "[100, 200, 200]", "[30, 30, 40]"], 0,
        "For each image, ask which scan is closest in time, before or after.",
        "30 is closest to 0, 170 to 200 and 240 to 200. Pairing by position in the list would match the image at 170 with the scan at "
        "100, which is 70 ms away.",
        question="Each image is paired with the scan nearest in time. What does this print?",
        topic="timing", level=2),
    out("""t0, x0 = 0, 10.0        # ms, position in m
t1, x1 = 1000, 20.0
t = 300                 # when the image was taken
share = (t - t0) / (t1 - t0)
print(x0 + share * (x1 - x0))""",
        ["13.0", "10.0", "15.0", "17.0"], 0,
        "What part of the time between the two stamps has passed?",
        "300 of 1000 ms have passed, so the position is 30% of the way from 10 to 20: 13 m. Taking the nearest stamp would give 10, "
        "which is 3 m off at this speed.",
        question="A vehicle's position is known at two times. What does this print?",
        topic="timing", level=2,
        diagram="""
ms    0         300                     1000
      |---------|------------------------|
m    10         13                       20
"""),
    mcq("A camera and a lidar on one robot agree on where a pole is while the robot stands still or drives straight at it. While the "
        "robot turns, they disagree, and more so the faster it turns. What should be checked first?",
        ["Whether their time stamps are offset", "Whether their mounting angle is wrong",
         "Whether their ranges are different", "Whether their noise levels are equal"], 0,
        "Which faults would still be there when the robot stands still?",
        "A wrong mounting angle shows at rest too. An error that grows with the turning rate is rate × delay: the two are looking at "
        "different moments.",
        topic="timing", level=3),
    fill("A robot turns at 60 degrees per second. Its camera places a pole 6 degrees away from where the lidar places it; at rest the "
         "two agree. If a delay in one of them explains this, the delay is _____ ms (a whole number).",
         "100",
         "How long does the robot need to turn by the angle they differ?",
         "6 / 60 = 0.1 s = 100 ms. At 30 degrees per second the same delay would show as 3 degrees, which is a good way to test the "
         "idea.",
         topic="timing", level=3),
    mcq("A lidar needs 0.1 s for one full turn, and all its points are saved with one time stamp. The robot drives straight at 2 m/s. "
        "What happens to the scan?",
        ["Points are shifted by up to 20 cm, depending on when they were taken",
         "Points are shifted by 20 cm each, so that the shape is still correct",
         "Points are scattered at random, by about 20 cm in any direction",
         "Points stay correct, as one turn is a single measurement of the room"], 0,
        "Where is the robot at the first point, and where at the last?",
        "The robot moves 0.2 m during the turn, so early and late points are measured from different places and the room looks "
        "distorted. With a time for each point and the robot's motion, every point can be moved to one common moment.",
        topic="timing", level=3,
        analogy="A panorama taken while you walk: the two ends do not fit together."),
    mcq("A robot updates its position 100 times per second. A camera gives an accurate position, but it arrives 200 ms after the image "
        "was taken. The robot is driving. How should the camera position be used?",
        ["Compare it with the stored estimate for the image's time, and carry the correction forward",
         "Replace the current estimate with it at once, since it is the more accurate of the two",
         "Average it with the current estimate, so that the delay and the drift cancel each other",
         "Discard it whenever it is late, because old readings hold no information about the present"], 0,
        "The camera is right about something. About which moment?",
        "The late reading says how wrong the robot was 200 ms ago, and that error is mostly still there now. Overwriting would throw "
        "the robot back by 200 ms of driving. So robots keep a short history of their estimates.",
        topic="timing", level=4,
        diagram="""
time      -200 ms ............ now
estimate     A  -> -> -> -> ->  B
camera       C  (arrives now)
use:      B + (C - A)      not:  B = C
"""),
    out("""a = [0, 1, 4, 9, 4, 1, 0, 0, 0]
b = [0, 0, 0, 1, 4, 9, 4, 1, 0]
def mismatch(shift):
    pairs = zip(a[:len(a) - shift], b[shift:])
    return sum((p - q) ** 2 for p, q in pairs)
print(min(range(5), key=mismatch))""",
        ["2", "0", "3", "4"], 0,
        "Where is the peak in each list?",
        "The peak 9 is at index 3 in `a` and at index 5 in `b`. Moving `b` back by 2 makes the lists equal, with a mismatch of 0. The same "
        "idea measures the delay between two real sensors: shake the robot and slide one signal along the other.",
        question="`b` shows the same movement as `a`, but late. What does this print?",
        topic="timing", level=3),
    # ---------------------------------------------------------------- failures
    mcq("A robot is driving through a corridor. For the last 10 seconds its distance sensor has returned exactly 1.237 m every time. "
        "What is the most likely explanation?",
        ["The sensor or its data link is stuck on an old value", "The sensor has become free of noise after warming up",
         "The corridor's walls are all exactly equally far away", "The sensor's average is now as good as it can become"], 0,
        "What do real readings look like, even of a wall that does not move?",
        "Real readings jitter, and the robot is moving as well. A value that never changes in the last digit suggests a frozen "
        "driver or a repeated message, so 'has it changed at all?' is a cheap and useful check.",
        topic="failures", level=1,
        analogy="A clock that shows the same time all afternoon is not a very steady clock."),
    tf("If a distance sensor returns no reading, the robot can safely conclude that the way ahead is clear.",
       False,
       "List the reasons why an echo might not come back.",
       "A dark or slanted surface, dirt on the sensor or a loose cable also give no reading. 'Nothing measured' means 'unknown', and "
       "that calls for caution.",
       topic="failures", level=1),
    out("""cm = [300, 290, 282, 90, 275, 268]
limit = 15      # largest believable change per step
last, odd = cm[0], []
for r in cm[1:]:
    if abs(r - last) > limit:
        odd.append(r)
    else:
        last = r
print(odd)""",
        ["[90]", "[90, 275]", "[90, 275, 268]", "[]"], 0,
        "Watch what `last` holds after the strange reading.",
        "90 is 192 away from 282, more than the robot can move, so it is set aside and `last` stays 282. 275 is then only 7 away "
        "and accepted. Comparing with the previous reading instead would have flagged 275 too.",
        topic="failures", level=2),
    out("""now = 10.0
last_seen = {"lidar": 9.95, "camera": 9.2, "bumper": 9.99}
print([name for name, t in last_seen.items() if now - t > 0.3])""",
        ["['camera']", "['lidar', 'bumper']", "['lidar', 'camera', 'bumper']", "[]"], 0,
        "Work out the age of each entry.",
        "The ages are 0.05, 0.8 and 0.01 s. Only the camera's data is older than 0.3 s. The value itself may look fine; its age "
        "tells you not to rely on it.",
        question="The times are in seconds. What does this print?",
        topic="failures", level=2),
    mcq("A robot measures one distance with three independent sensors: 2.02, 2.05 and 0.30 m. What can it do with three that it "
        "could not do with two?",
        ["Tell which reading is probably wrong", "Notice that the readings do not agree",
         "Prove that no sensor has any bias", "Measure objects that are further away"], 0,
        "Cover up the first reading. What do you still know?",
        "With 2.05 and 0.30 you see a conflict but not the culprit. A third opinion lets the majority decide. It is 'probably', because "
        "two sensors can be fooled by the same thing.",
        topic="failures", level=2,
        analogy="A person with one watch knows the time; with two, he is not sure; with three, he can outvote the broken one."),
    out("""gap = [1, 2, 1, 2, 1, 2]     # wheels minus camera, cm
total, alarm = 0, None
for i, g in enumerate(gap):
    total += g
    if total > 6 and alarm is None:
        alarm = i
print(max(gap) > 5, alarm)""",
        ["False 4", "False None", "False 3", "True 4"], 0,
        "Write down the running total and look for the first value above 6.",
        "The totals are 1, 3, 4, 6, 7: the first above 6 is at index 4. No single gap is large enough for the limit of 5, but gaps that all "
        "go the same way add up. That is how a small lasting fault, such as slow slip, can be found.",
        question="Wheel odometry is compared with camera motion at every step. What does this print?",
        topic="failures", level=3,
        diagram="""
step    0  1  2  3  4  5
gap     1  2  1  2  1  2
total   1  3  4  6  7  9
                    ^ first above 6
"""),
    mcq("A person detector was trained on daytime pictures. In a dark yard it answers 'no person' with a confidence of 0.97, although "
        "someone is there. Which check would best have warned the robot?",
        ["A test of whether the image resembles the training pictures",
         "A higher limit, such as 0.99, for accepting the detector's answer",
         "A second run of the same detector on the same dark image",
         "A longer average of the detector's confidence over many images"], 0,
        "Whom should you ask, if not the model itself?",
        "Confidence describes the choice between the known answers, not whether the input makes sense. A separate check, even just "
        "brightness and contrast, can say 'this is outside what the model knows'. Asking the same model again repeats the error.",
        topic="failures", level=3),
    mcq("For safety, a robot gets a second camera of the same type beside the first. At sunset both miss the same obstacle ahead. Which "
        "change protects better against this kind of failure?",
        ["Replace one camera by a sensor of another kind, such as radar", "Add a third camera of the same type for a majority vote",
         "Give the two cameras separate cables and separate computers", "Run both of the cameras at twice as many images per second"], 0,
        "What did the two failures have in common?",
        "The low sun blinds every camera that looks that way, so copies fail together and would even win a vote. Radar has weak "
        "points too, but they show in other conditions, and that is what protects. Separate cables help against electrical faults, not against glare.",
        topic="failures", level=3),
    mcq("A plausibility check raises a false alarm on 0.3% of the readings, independently each time. There are 100 readings per second. "
        "How many false alarms per hour are there, and how many if two alarms in a row are needed?",
        ["About 1,080, and then about 3", "About 1,080, and then about 540", "About 18, and then about 9",
         "About 108, and then about 3"], 0,
        "First count the readings in an hour. For two in a row, multiply the chances.",
        "360,000 readings × 0.003 = 1,080. Two in a row have a chance of 0.003² = 0.000009, so about 3 per hour. The price is one "
        "reading more delay, and it works only if false alarms really are independent.",
        topic="failures", level=4),
    mcq("A robot fuses GPS, wheels and lidar, and drops any reading that disagrees strongly with the fused estimate. Its position has "
        "looked fine for weeks. Then one tunnel without GPS leaves it lost: the lidar had failed long before. What was missing?",
        ["A record of how often each sensor's readings are being dropped",
         "A stricter limit, so that more of the bad readings are dropped",
         "A smoother fused estimate, so that a tunnel changes it less",
         "A larger weight for GPS, the sensor that had never been dropped"], 0,
        "The robot did notice something about the lidar, every single time.",
        "Good fusion hides the loss of one source, so the output stays fine while the reserve is gone. The share of dropped readings per "
        "sensor shows it at once and should raise an alarm of its own.",
        topic="failures", level=4),
]
