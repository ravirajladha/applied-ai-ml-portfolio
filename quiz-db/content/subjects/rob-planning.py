from helpers import mcq, tf, out, fill, lesson

SUBJECT = "rob-planning"

TOPICS = [
    ("config-space", "Configuration space"),
    ("grid-search", "Grids, costs and Dijkstra"),
    ("heuristics", "A* and its heuristic"),
    ("sampling", "Sampling-based planning"),
    ("margins", "Smoothing, margins and replanning"),
    ("feedback", "Feedback and proportional control"),
    ("pid", "Integral and derivative terms"),
    ("stability", "Overshoot, oscillation and delay"),
    ("following", "Following a path and predictive control"),
    ("task-planning", "Task planning"),
]

LESSONS = {
    "config-space": lesson(
        "A robot has a body, and bodies bump into things. Configuration space turns the whole body into one point, so that "
        "planning becomes finding a way for a point.",
        ["A configuration is a set of numbers that fixes the place of every part of the robot: x and y for a round robot, one "
         "angle per joint for an arm.",
         "Configuration space is the space of all those numbers. It has one dimension per independent number.",
         "A round robot touches a wall when its centre is one radius away. So make each obstacle bigger by the radius, and "
         "move only the centre.",
         "A long or square robot fits through some gaps only when it faces the right way, so its heading becomes one more "
         "dimension.",
         "For an arm, every link must stay clear, not only the hand."],
        example="""
round robot, radius 25 cm, corridor 120 cm wide

each wall grows by 25 cm:   120 - 25 - 25 = 70
the centre may use a strip 70 cm wide
""",
        lang="text",
        trap="Growing obstacles by the diameter instead of the radius. The centre is only one radius away from the edge of "
             "the robot, so this closes gaps that are wide enough."),
    "grid-search": lesson(
        "Cut the floor into cells, give each cell a cost, and finding a way becomes a search you can do on paper.",
        ["Each cell is linked to its neighbours. The cost of a path is the sum of the costs of its moves.",
         "Dijkstra's algorithm keeps a queue of cells it has seen and always takes out the one with the lowest cost from the "
         "start.",
         "When a cell is taken out, its cost is final, provided that no cost is negative.",
         "If a cheaper way to a waiting cell turns up, the cheaper cost is the one that counts.",
         "Fewest cells and lowest cost are different questions. They agree when every move costs the same."],
        example="""
moves: S to A costs 4, S to B costs 1, B to A costs 2

take S (0):  A = 4, B = 1
take B (1):  A = 1 + 2 = 3, cheaper than 4
take A (3):  final cost of A is 3
""",
        lang="text",
        trap="Stopping when the goal is first seen. It is only a candidate then; a cheaper route can still be waiting. Stop "
             "when the goal is taken out of the queue."),
    "heuristics": lesson(
        "Dijkstra searches in all directions, even away from the goal. A* adds a guess of the way still to go and spends its "
        "effort where the goal is.",
        ["For each cell, g is the cost from the start and h, the heuristic, is an estimate of the cost still to go to the "
         "goal.",
         "A* always takes the waiting cell with the lowest g + h, the estimated cost of a whole path through it.",
         "If h never overestimates, A* returns a cheapest path. If h is too large somewhere, it may miss that path.",
         "With moves up, down, left and right that cost 1 each, a safe h is the Manhattan distance: rows apart plus columns "
         "apart.",
         "An h of zero is safe but gives no help. The closer h comes to the true cost from below, the fewer cells A* tends to "
         "look at."],
        example="""
cell   g   h   g + h
P      3   5     8
Q      6   1     7    <- taken next
R      2   7     9
""",
        lang="text",
        trap="Making the estimate larger to speed things up. The search may finish sooner, but once h exceeds the true cost "
             "the promise of a cheapest path is gone."),
    "sampling": lesson(
        "An arm with many joints has far too many positions to list. Sampling-based planners try random ones and connect those "
        "that work.",
        ["A grid multiplies: with 20 values for each of 5 joints there are 20 x 20 x 20 x 20 x 20 = 3,200,000 cells.",
         "A sampling-based planner draws random configurations, drops those in collision and joins near ones by short moves.",
         "A random tree grows from the start: draw a point, find the nearest node of the tree, take one short step towards the "
         "point.",
         "A move is safe only when points along it are tested too, not just its two ends.",
         "Narrow passages are hard, because random points rarely fall inside them. Finding no path in the time allowed does "
         "not prove that there is none."],
        example="""
tree nodes on a line: 0 and 5      step length: 1
random point: 9
nearest node: 5 (4 away; node 0 is 9 away)
new node: 5 + 1 = 6, kept if the move 5 -> 6 is clear
""",
        lang="text",
        trap="Testing a move at points that are too far apart. A thin obstacle can stand between two tested points, and the "
             "planner reports a clear way through it."),
    "margins": lesson(
        "A plan is drawn on a perfect map. The floor has errors, jagged paths and people who walk. This is how a plan "
        "survives that.",
        ["A safety margin is extra distance beyond the size of the robot. It covers errors in sensing and in motion.",
         "Smoothing replaces zigzags by shorter, straighter pieces. Each new piece must be checked for collisions again.",
         "A larger margin is safer but closes narrow openings, so it is a trade-off.",
         "With moving obstacles, time matters. Two paths may cross in one place without harm if the visits come at different "
         "moments.",
         "Replanning means making a new plan from the present position when the world has changed."],
        example="""
import math
corner = 6 + 8                 # along two sides
print(corner)                  # 14
print(math.hypot(6, 8))        # 10.0
# the shortcut saves 4 m, if nothing stands in it
""",
        trap="Smoothing the path as the last step and driving it unchecked. The planner kept clear of the corner on purpose; "
             "the shortcut may run straight through it."),
    "feedback": lesson(
        "Commands and results are never quite the same: wheels slip and loads pull. Feedback measures the result and "
        "corrects it.",
        ["Open loop means acting without looking at the result. Closed loop means measuring, comparing with the target and "
         "correcting, again and again.",
         "The error is target minus measurement.",
         "Proportional control sets the command to Kp x error. Kp is the gain: a far target gets a strong push, a near one a "
         "gentle push.",
         "As the error shrinks, so does the push. If holding the target needs a steady push, proportional control stops short "
         "of it.",
         "The sign matters: the correction must make the error smaller."],
        example="""
target, x, Kp = 100.0, 20.0, 0.25
for step in range(2):
    error = target - x
    x += Kp * error
    print(error, x)
# 80.0 40.0
# 60.0 55.0
""",
        trap="Expecting proportional control to hold a load exactly at the target. At zero error it gives zero push, and the "
             "load sinks until the error makes a push as large as the load."),
    "pid": lesson(
        "Proportional control looks only at the present error. Two more terms use its past and its trend, and together they "
        "make PID, a very widely used controller.",
        ["The integral term adds up error x time step. It keeps growing while an error remains, so a small lasting error is "
         "pushed out.",
         "The derivative term uses (new error - old error) / time step. It acts against fast change, like a brake.",
         "The command is the sum: Kp x error + Ki x integral + Kd x derivative.",
         "Wind-up: if the motor is blocked or at its limit, the integral keeps growing. When the motor is free again, the "
         "stored sum pushes too far. Limit the sum.",
         "The derivative magnifies measurement noise, because it divides small random jumps by a small time step."],
        example="""
time step 0.5 s, errors: 8, 6, 5

integral   = (8 + 6 + 5) x 0.5 = 9.5
derivative = (5 - 6) / 0.5     = -2
Kp = 1, Ki = 2, Kd = 3:  1x5 + 2x9.5 + 3x(-2) = 18
""",
        lang="text",
        trap="Leaving the time step out. The code works until someone changes the loop rate; then the integral and the "
             "derivative change strength although no gain was touched."),
    "stability": lesson(
        "A controller can be too eager. If it corrects too hard, or acts on old news, the robot swings around its target "
        "instead of stopping there.",
        ["Overshoot is how far the robot goes past the target. It is often given as a percentage of the whole move.",
         "A loop is stable if the swings die out. One overshoot that fades is not a failure.",
         "If each step corrects a share K of the error, the share 1 - K is left. K above 1 jumps past the target.",
         "With K above 2 the error left is larger than the one before, so the swings grow.",
         "Delay makes things worse: the controller still pushes towards the target after the robot has passed it. A lower gain "
         "helps."],
        example="""
target 100, start 0, each step corrects K x error

K = 0.8:   80,  96,  99.2     closes in from one side
K = 1.2:  120,  96, 100.8     passes it, then settles
""",
        lang="text",
        trap="Raising the gain to stop a swing. If the swing comes from high gain or from delay, a higher gain makes it "
             "larger."),
    "following": lesson(
        "A path is a line on a map; the robot must steer along it. Looking some way ahead is what a cyclist does, and it is "
        "what path followers and predictive controllers do.",
        ["A simple path follower steers towards a point on the path that is a fixed look-ahead distance in front of the robot.",
         "A short look-ahead follows the path closely but can weave from side to side. A long one is smooth but cuts corners.",
         "Predictive control uses a model of the robot to plan several steps ahead and to pick the best plan within the "
         "limits.",
         "It carries out only the first step, measures where the robot really is and plans again.",
         "The horizon is how far ahead it plans. It should reach at least as far as the robot needs to stop."],
        example="""
plan from 0:    2, 4, 6, 8     do one step
measured: 1.5   (the floor is slippery)
plan from 1.5:  3.5, 5.5, 7.5  do one step
measured: 3.2   and so on
""",
        lang="text",
        trap="Carrying out the whole predicted plan before measuring again. That is open loop, and every small error of the "
             "model adds up."),
    "task-planning": lesson(
        "Before a robot works out how to move, it must know what to do and in which order. That is task planning.",
        ["Task planning picks actions and their order: open the drawer, then take the spoon. Motion planning finds the "
         "movement for each action.",
         "A precondition is a fact that must hold before an action can start. An effect is what the action changes.",
         "Effects can also make facts false: after picking something up, the hand is no longer empty.",
         "A plan is valid if each action finds its preconditions true, given the effects of the actions before it.",
         "Actions can fail. Check the facts while the plan runs, and plan again if one is not as expected."],
        example="""
action        needs           makes true
switch on     plugged in      running
plug in       (nothing)       plugged in

valid:    plug in, switch on
invalid:  switch on, plug in
""",
        lang="text",
        trap="Mixing up needs and results. A closed drawer blocks 'take the spoon' because 'drawer open' is its precondition; "
             "it is the effect of another action, 'open the drawer'."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- config-space
    mcq("A round robot has a radius of 20 cm. A planner wants to treat it as a single point, its centre. What must be done to "
        "the obstacles on the map first?",
        ["Grow each one by 20 cm on every side", "Grow each one by 40 cm on every side",
         "Shrink each one by 20 cm on every side", "Move each one 20 cm away from the robot"], 0,
        "How close can the centre get to a wall before the edge touches it?",
        "The robot touches a wall when its centre is 20 cm away. Growing obstacles by that radius marks exactly the places "
        "the centre may not enter. Growing by the 40 cm diameter would close gaps that are wide enough.",
        topic="config-space", level=1,
        diagram="""
wall |<- 20 ->( robot )       wall |#######.
     |      centre               |#######.  centre as a
     |                           |#######.  point stays
                                 grown      right of #
"""),
    fill("A doorway is 90 cm wide and a round robot has a radius of 30 cm. After both door posts are grown by that radius, the "
         "gap left for the robot's centre is _____ cm wide (a whole number).",
         "30",
         "Both sides of the doorway move inwards.",
         "90 - 30 - 30 = 30. The robot is 60 cm wide, so it has 30 cm to spare, which is just how much its centre may move "
         "sideways.",
         topic="config-space", level=1),
    mcq("A configuration is a set of numbers that tells you where every part of a robot is. An arm is bolted to a table and has "
        "two hinges. Which numbers give its configuration?",
        ["The angles of its two hinges", "The position of its hand", "The position of its bolted base",
         "The lengths of its two links"], 0,
        "Which numbers change when the arm moves, and settle where the elbow is too?",
        "With both angles known, elbow and hand are fixed. The hand's position alone is often not enough, because the elbow can "
        "bend to either side. The base and the link lengths never change.",
        topic="config-space", level=1,
        diagram="""
       o elbow up
      / \\
base o   x hand       same hand, two configurations
      \\ /
       o elbow down
"""),
    fill("An arm with 6 joints stands on a cart. The cart moves on a flat floor (x and y) and can turn (heading). A planner that "
         "moves cart and arm together works in a space with _____ dimensions (a whole number).",
         "9",
         "Count every number that can change on its own.",
         "Three numbers place the cart (x, y, heading) and six give the joint angles: 3 + 6 = 9.",
         topic="config-space", level=2),
    out("""row = [0, 0, 1, 0, 0, 0, 0, 1, 0]      # 1 = obstacle
r = 1                                  # robot radius in cells
grown = [int(any(row[max(0, i - r): i + r + 1]))
         for i in range(len(row))]
print(grown.count(0))""",
        ["3", "7", "5", "4"], 0,
        "A cell is blocked if it or a neighbour on either side holds an obstacle.",
        "The obstacles at cells 2 and 7 grow to 1-3 and 6-8. Cells 0, 4 and 5 stay free. Seven cells were free before "
        "growing; growing to one side only would leave five.",
        topic="config-space", level=2,
        diagram="""
cell     0 1 2 3 4 5 6 7 8
before   . . # . . . . # .
after    . # # # . . # # #
"""),
    tf("For a long, narrow robot, the places where its centre may be can depend on the direction the robot faces.",
       True,
       "Think of carrying a ladder through a door.",
       "Facing along a corridor the robot may fit; turned sideways at the same place it hits the walls. So its heading must be "
       "part of the configuration. Only for a round robot does the heading not matter.",
       topic="config-space", level=2,
       analogy="A sofa passes through the door end first, not side first, although the door and the sofa are the same."),
    mcq("A delivery robot is 40 cm wide and 80 cm long. To keep planning simple, it is replaced by a circle that covers it "
        "whichever way it faces. What happens at a doorway 60 cm wide?",
        ["The planner rules the door out, though the robot fits", "The planner uses the door, and the robot gets stuck",
         "The planner uses the door, and the robot fits through", "The planner rules the door out, and it is right to"], 0,
        "The circle's diameter is at least the longest line across the robot.",
        "The circle must span the diagonal, about 89 cm, so the 60 cm door looks closed. The robot, 40 cm wide, could pass "
        "driving straight. A covering circle is safe but can lose real paths.",
        topic="config-space", level=2),
    out("""def hits(x, y, w, h):
    # obstacle: a 20 x 20 box centred at (100, 100)
    # robot: a w x h box centred at (x, y)
    wide = abs(x - 100) < (w + 20) / 2
    tall = abs(y - 100) < (h + 20) / 2
    return wide and tall
print(hits(135, 100, 40, 80), hits(135, 100, 80, 40))""",
        ["False True", "True False", "True True", "False False"], 0,
        "Compare 35 with half of the two widths added together.",
        "The centres are 35 apart. With width 40 a hit needs less than 30, so the robot is clear. Turned by 90 degrees its "
        "width is 80 and a hit needs less than 50: collision at the same position.",
        question="The same 40 x 80 robot is tested at the same place, first upright and then turned by 90 degrees. What does "
                 "this print?",
        topic="config-space", level=3),
    mcq("A round robot of radius 20 cm moves near a square pillar. A program grows the pillar by adding 20 cm to all four sides, "
        "which gives a larger square. Compared with the exact forbidden region for the centre, what is wrong?",
        ["Some free places near the corners count as blocked", "Some blocked places near the corners count as free",
         "Some free places along the flat sides count as blocked", "Some blocked places along the flat sides count as free"], 0,
        "How far is the corner of the larger square from the corner of the pillar?",
        "The corner of the larger square is about 28 cm from the pillar's corner, yet the robot touches only within 20 cm. The "
        "exact region has rounded corners. Along the flat sides the two agree. The error is on the safe side.",
        topic="config-space", level=3,
        diagram="""
+-----------+     larger square: sharp corner
|  .-----.  |     exact region: rounded corner
| | +---+ | |
| | |###| | |     ### = pillar
| | +---+ | |
|  '-----'  |     extra area only in the four corners
+-----------+
"""),
    mcq("An arm must move its gripper from one bin to another. A program checks that the straight line between the two gripper "
        "positions is free of obstacles, and the gripper does follow that line. In tests the arm still knocks over a lamp. What "
        "did the check leave out?",
        ["The links of the arm, at the joint angles along the line", "The gripper, at more points along the same straight line",
         "The lamp, grown by the radius of the arm's gripper", "The joint angles, at the first and last point of the line"], 0,
        "What else moves when the gripper moves?",
        "The elbow and the links sweep their own area. A move is clear only if the whole arm is clear at every configuration on "
        "the way. Growing the lamp for the gripper or testing the two ends says nothing about the elbow in between.",
        topic="config-space", level=4),
    # ---------------------------------------------------------------- grid-search
    fill("A robot moves up, down, left or right, one cell at a time. It may not enter #. The fewest moves from S to G on this "
         "map is _____ (a whole number).",
         "6",
         "There is only one side on which the wall is open.",
         "Two moves right, two down, two left: 6 moves. G is only two rows below S, but the wall forces the detour.",
         code="""
S . .
# # .
G . .
""", lang="text",
         topic="grid-search", level=1),
    mcq("Dijkstra's algorithm finds cheapest paths from a start cell. It keeps a list of cells it has seen but not yet handled. "
        "Which one does it handle next?",
        ["The one with the lowest total cost from the start", "The one that lies nearest to the goal in a straight line",
         "The one that was added to the list most recently", "The one that is cheapest to enter, whatever came before"], 0,
        "The algorithm knows nothing about where the goal lies.",
        "It always takes the lowest cost from the start, so costs become final in increasing order. Looking at the goal is what "
        "A* adds; the newest cell first is depth-first search.",
        topic="grid-search", level=1),
    out("""cost = {"floor": 1, "carpet": 3}
direct = ["floor", "carpet", "carpet", "floor"]
detour = ["floor"] * 6
print(sum(cost[c] for c in direct), sum(cost[c] for c in detour))""",
        ["8 6", "4 6", "6 8", "8 18"], 0,
        "Add up the cost of each cell on the way.",
        "Direct: 1 + 3 + 3 + 1 = 8. Detour: 6 x 1 = 6. The detour has more cells but costs less, because carpet slows the "
        "robot down.",
        question="Each entry is a cell the robot enters, with its cost per type. What does this print?",
        topic="grid-search", level=1,
        analogy="A ring road is longer than the road through the market, and still quicker at noon."),
    mcq("Each number is the cost of entering that cell; entering G costs 1. The robot moves up, down, left or right. What is the "
        "lowest total cost from S to G?",
        ["7", "9", "12", "6"], 0,
        "Compare the direct way with the way round the bottom.",
        "Round the bottom: 1 + 1 + 2 + 1 + 1 + 1 = 7. Straight across: 8 + 1 = 9. Through the middle: 1 + 9 + 1 + 1 = 12. "
        "Leaving out the cost of entering G gives 6.",
        code="""
S  8  G
1  9  1
1  2  1
""", lang="text",
        topic="grid-search", level=2),
    out("""import heapq
roads = {"S": [("A", 2), ("B", 5)], "A": [("B", 1), ("G", 7)],
         "B": [("G", 3)], "G": []}
heap, final = [(0, "S")], {}
while heap:
    d, node = heapq.heappop(heap)      # lowest cost first
    if node not in final:
        final[node] = d
        for other, w in roads[node]:
            heapq.heappush(heap, (d + w, other))
print(final["B"], final["G"])""",
        ["3 6", "5 8", "3 9", "5 6"], 0,
        "B can be reached directly or through A. Which is cheaper?",
        "A is final at 2, so B costs 2 + 1 = 3, less than the direct 5. Then G costs 3 + 3 = 6, less than 2 + 7 = 9 through A "
        "alone.",
        topic="grid-search", level=2,
        diagram="""
S --2-- A --7-- G
 \\      |      /
  5     1     3        take: S 0, A 2, B 3, G 6
   \\    |    /
    `---B---'
"""),
    tf("If every move on a grid costs the same, breadth-first search and Dijkstra's algorithm find paths of the same cost.",
       True,
       "What does 'lowest cost so far' mean when each step costs 1?",
       "With equal costs, the lowest cost so far is the fewest steps so far, which is the order of breadth-first search. The two "
       "may return different paths, but of equal cost. With unequal costs breadth-first search can be wrong.",
       topic="grid-search", level=2),
    out("""import heapq
roads = {"S": [("G", 10), ("A", 3)], "A": [("G", 4)], "G": []}
def search(stop_at_first_sight):
    heap = [(0, "S")]
    while heap:
        d, node = heapq.heappop(heap)
        if node == "G": return d
        for other, w in roads[node]:
            if stop_at_first_sight and other == "G":
                return d + w
            heapq.heappush(heap, (d + w, other))
print(search(True), search(False))""",
        ["10 7", "7 7", "7 10", "10 10"], 0,
        "When is G seen for the first time, and at what cost?",
        "G is seen from S at once, at cost 10. The other version waits until G is the cheapest entry in the queue; by then the "
        "route through A, 3 + 4 = 7, has been added. Seen is not final.",
        topic="grid-search", level=3),
    mcq("A planner on a grid also allows diagonal moves. Its paths sometimes slip between two blocked cells that touch only at a "
        "corner, and the robot scrapes both. Which rule repairs this?",
        ["Refuse a diagonal move if a cell beside it is blocked", "Give each diagonal move the same cost as a straight one",
         "Refuse a diagonal move if it leads away from the goal", "Give each diagonal move the cost 2 and not about 1.41"], 0,
        "Which cells does the body brush while it moves from corner to corner?",
        "A diagonal move from (0, 0) to (1, 1) passes the corner shared with (0, 1) and (1, 0). If either is blocked, the body "
        "has no room there. Costs make such moves more or less popular but never forbid them.",
        topic="grid-search", level=3,
        diagram="""
 S  #         the move S -> T passes the
 #  T         point where both # cells touch
"""),
    mcq("To attract a robot to charging pads, a developer gives pad cells the cost -2 and all other cells the cost 1. The "
        "planner uses Dijkstra's algorithm. What is the basic problem?",
        ["A cell can get cheaper after its cost was taken as final", "A cell with a negative cost can never leave the queue",
         "A path over a pad always looks costlier than it should", "A path over a pad is found, but only after all the others"], 0,
        "Why may the algorithm normally trust the lowest cost in the queue?",
        "Taking the lowest cost as final is right only if going further can never lower a cost. A pad breaks that. Here it is "
        "even worse: stepping on and off a pad lowers the total each time, so no cheapest path exists. Keep costs at zero or "
        "above and make the other cells dearer.",
        topic="grid-search", level=4),
    # ---------------------------------------------------------------- heuristics
    mcq("A* search ranks each waiting cell by g + h, where g is the cost from the start to that cell. What is h, the heuristic?",
        ["An estimate of the cost from that cell to the goal", "An exact count of the obstacles between cell and goal",
         "An estimate of the cost from the start to that cell", "An exact measure of how long the search will still run"], 0,
        "g looks back. Which part of the path is missing?",
        "g + h estimates the cost of a whole path through that cell: what has been spent plus what probably remains. That draws "
        "the search towards the goal.",
        topic="heuristics", level=1,
        analogy="On a trip you add the kilometres driven to the distance on the next road sign to guess the total."),
    fill("The Manhattan distance between two cells is the number of rows between them plus the number of columns between them. "
         "From the cell in row 1, column 2 to the goal in row 4, column 6 it is _____ (a whole number).",
         "7",
         "Take the two differences separately, then add.",
         "Rows: 4 - 1 = 3. Columns: 6 - 2 = 4. Together 7. On an empty grid with moves up, down, left and right this is the "
         "true number of moves.",
         topic="heuristics", level=1),
    out("""cells = {"A": (6, 1), "B": (2, 6), "C": (4, 2), "D": (1, 9)}
# each pair is (g, h): cost so far, estimated cost to go
print(min(cells, key=lambda c: sum(cells[c])))""",
        ["C", "A", "D", "B"], 0,
        "Add the two numbers for each cell.",
        "The sums are A 7, B 8, C 6 and D 10, so A* takes C. Looking only at h would pick A, and looking only at g, as Dijkstra "
        "does, would pick D.",
        question="A* handles the waiting cell with the lowest g + h. Which cell does this print?",
        topic="heuristics", level=1),
    tf("If the heuristic h is 0 for every cell, A* chooses cells by the same rule as Dijkstra's algorithm.",
       True,
       "What is left of g + h?",
       "g + 0 = g, the cost from the start, and that is Dijkstra's rule. The path is still a cheapest one; there is just no "
       "guidance towards the goal.",
       topic="heuristics", level=2),
    mcq("A* runs on this small network. A node is expanded when it is taken out as the one with the lowest g + h. In which order "
        "are the nodes expanded, up to and including G?",
        ["S, B, G (A is left out)", "S, A, G (B is left out)", "S, A, B, G (A before B)", "S, B, A, G (B before A)"], 0,
        "Work out g + h for A and for B after S is expanded.",
        "After S: A has 1 + 7 = 8 and B has 4 + 3 = 7, so B is next. It gives G the value 7 + 0 = 7, which is lower than A's 8. "
        "A is never expanded. Dijkstra, without h, would take A first because 1 is less than 4.",
        code="""
costs:  S to A  1       h(A) = 7
        S to B  4       h(B) = 3
        A to G  9       h(G) = 0
        B to G  3
""", lang="text",
        topic="heuristics", level=2),
    mcq("A robot may move to any of the 8 neighbouring cells, and each move costs 1. The floor is empty and the goal is 3 rows and "
        "4 columns away. Why is the Manhattan distance an unsafe heuristic here?",
        ["It says 7 but 4 moves are enough, so it overestimates", "It says 7 but 12 moves are needed, so it underestimates",
         "It says 5 but 7 moves are needed, so it underestimates", "It says 12 but 7 moves are enough, so it overestimates"], 0,
        "How much ground does one diagonal move cover?",
        "Three diagonal moves and one straight move reach the goal: 4 in all. Manhattan distance gives 3 + 4 = 7, more than the "
        "true cost, so A* may miss a cheapest path. The larger of the two differences, 4, is the safe choice here.",
        topic="heuristics", level=2,
        diagram="""
S . . . .
. \\ . . .
. . \\ . .        3 diagonal + 1 straight = 4 moves
. . . \\ G
"""),
    out("""import heapq
roads = {"S": [("A", 2), ("B", 3)], "A": [("G", 2)],
         "B": [("G", 3)], "G": []}
def astar(h):
    heap = [(h["S"], 0, "S")]
    while heap:
        f, g, node = heapq.heappop(heap)     # lowest g + h first
        if node == "G": return g
        for other, w in roads[node]:
            heapq.heappush(heap, (g + w + h[other], g + w, other))
print(astar({"S": 3, "A": 1, "B": 2, "G": 0}),
      astar({"S": 3, "A": 9, "B": 2, "G": 0}))""",
        ["4 6", "4 4", "6 4", "4 11"], 0,
        "In the second call, compare A's value with that of G reached through B.",
        "The best path is S, A, G with cost 4. In the second call h claims that A is 9 from the goal, though it is 2. A waits "
        "with 2 + 9 = 11 while G, reached through B, is taken at 6. An overestimate hid the better path.",
        topic="heuristics", level=3),
    tf("On a certain map no move costs less than its length, so the straight-line distance to the goal never overestimates the "
       "true cost. A planner speeds A* up by multiplying this estimate by 1.5. If the cheapest path costs 40, the planner may "
       "return a path that costs 70.",
       False,
       "By how much can the scaled estimate exceed the true cost?",
       "The scaled estimate is at most 1.5 times too large, and the path returned costs at most 1.5 times the best: 60 here. "
       "This is why scaling a safe heuristic is a popular trade: often much faster, with a known limit on the loss.",
       topic="heuristics", level=3),
    mcq("On a warehouse grid each cell costs 1, and A* uses the Manhattan distance. Then conveyor cells with cost 0.5 are added, "
        "and some paths are no longer the cheapest. Which change brings the guarantee back, wherever the conveyors stand?",
        ["Multiply the Manhattan distance by 0.5", "Multiply the Manhattan distance by 0.75",
         "Subtract 0.5 from the Manhattan distance", "Divide the Manhattan distance by 0.5"], 0,
        "What is the least that one more cell can cost now?",
        "The estimate must not exceed the true cost, even for a path that runs only over conveyors: 0.5 per cell. A factor "
        "of 0.75, the middle of the two costs, is too high for such a path. The price of the repair is a weaker estimate on "
        "normal floor, so more cells are searched.",
        topic="heuristics", level=4),
    mcq("A* with the Manhattan distance handles few cells in an empty hall. In another hall a long wall stands in front of the "
        "goal, and it handles almost as many cells as Dijkstra's algorithm. What explains this?",
        ["It must handle each cell whose g + h is below the final cost", "It must handle each cell from which the wall can be seen",
         "Its estimate is too high near the wall, so it starts again", "Its estimate becomes zero as soon as the direct way is shut"],
        0,
        "What does the Manhattan distance know about the wall?",
        "The detour raises the cost of the best path, but h knows nothing of the wall. So all the cells in front of it look "
        "promising, with g + h below the final cost, and each must be ruled out. A heuristic saves work only as far as it is "
        "close to the true cost.",
        topic="heuristics", level=4,
        diagram="""
o o o o o o #
o o o o o o #
S o o o o o #  G      o = looks good, leads nowhere
o o o o o o #
o o o o o o #
"""),
    # ---------------------------------------------------------------- sampling
    mcq("A sampling-based planner tries random positions of the robot, keeps those without a collision and joins near ones. "
        "Where does this pay off most, compared with a search over all cells of a grid?",
        ["For an arm with seven joints among shelves", "For a round robot on a small, open floor",
         "For a robot on rails that can go two ways", "For a lift that stops at each of ten floors"], 0,
        "In which case would the grid have far too many cells?",
        "Seven joints give a space of seven dimensions. Even ten values per joint make ten million cells. The other three have "
        "so few positions that all of them can be searched.",
        topic="sampling", level=1),
    fill("A robot arm has 3 joints. If each joint may take 10 different angles, a grid over all combinations has _____ cells (a "
         "whole number).",
         "1000",
         "Each angle of the first joint can go with each angle of the second, and so on.",
         "10 x 10 x 10 = 1000, not 10 + 10 + 10 = 30. With 6 joints it would already be a million.",
         topic="sampling", level=1,
         analogy="A number lock with three rings of ten digits has 1000 settings, not 30."),
    out("""def blocked(x):
    return 4.2 < x < 4.8            # a thin wall
def move_is_clear(step):            # move from 0 to 8
    points = [i * step for i in range(int(8 / step) + 1)]
    return not any(blocked(x) for x in points)
print(move_is_clear(2), move_is_clear(0.5))""",
        ["True False", "False True", "False False", "True True"], 0,
        "List the points that each call tests. Does one lie between 4.2 and 4.8?",
        "Step 2 tests 0, 2, 4, 6, 8 and jumps over the wall, so it says clear. Step 0.5 also tests 4.5 and finds the wall. The "
        "distance between tested points must be small compared with the thinnest obstacle.",
        topic="sampling", level=2,
        diagram="""
step 2     0 . . 2 . . 4 [] 6 . . 8     wall missed
step 0.5   ..............4.5......      wall found
"""),
    out("""import math
tree = [(0, 0), (4, 0), (4, 3)]      # nodes so far
target, step = (10, 3), 2            # random point, step length
near = min(tree, key=lambda p: math.dist(p, target))
d = math.dist(near, target)
new = tuple(a + step * (b - a) / d for a, b in zip(near, target))
print(near, new)""",
        ["(4, 3) (6.0, 3.0)", "(4, 3) (10.0, 3.0)", "(4, 0) (6.0, 0.0)", "(0, 0) (2.0, 0.0)"], 0,
        "Find the tree node nearest to the random point, then go only one step.",
        "(4, 3) is 6 away from the point, nearer than the other two. One step of length 2 towards it ends at (6, 3), not at the "
        "random point itself. The node is added if that short move is free of collisions.",
        question="A random tree grows by one node. What does this print?",
        topic="sampling", level=2,
        diagram="""
        (4,3) --> (6,3) . . . . x (10,3)
          |        new          random point
(0,0) - (4,0)
"""),
    mcq("Two large rooms are joined by one narrow door. A planner that draws positions evenly over the whole floor often fails to "
        "find the way through in time. Why?",
        ["Very few of the random positions fall inside the door", "The random positions in the two rooms lie too close together",
         "Each position in the door must be tested more than once", "The way through the door is longer than its time limit"], 0,
        "What share of the floor does the door take up?",
        "To connect the rooms, the planner needs suitable positions in or near the door. The door is a tiny part of the floor, "
        "so a random draw seldom lands there, however many land in the rooms. This is the narrow passage problem.",
        topic="sampling", level=2,
        analogy="Throw darts blindly at a map of India: most land on land, almost none on one given bridge."),
    tf("A sampling-based planner stops after 5 seconds without a path. This proves that no path exists.",
       False,
       "Would the answer always be the same with a longer time limit?",
       "It only means that no path was found with these samples. A path through a narrow gap may need many more. If a path with "
       "some room around it exists, the usual methods find it with a chance that tends to 1 as samples are added, but the time "
       "needed is unknown.",
       topic="sampling", level=2,
       analogy="Not finding your keys in five minutes does not prove that they are not in the house."),
    out("""p = 0.01     # chance that one random sample hits the gap
for n in (100, 300):
    print(round(1 - (1 - p) ** n, 2))""",
        ["0.63\n0.95", "1.0\n3.0", "1.0\n1.0", "0.01\n0.03"], 0,
        "One sample misses with chance 0.99. All of them miss with chance 0.99 multiplied by itself n times.",
        "0.99 to the power 100 is about 0.37, so a hit has a chance of about 0.63, not 1. With 300 samples the miss chance is "
        "0.37 cubed, about 0.05. Adding up 100 x 0.01 = 1 treats 'one hit on average' as certainty.",
        topic="sampling", level=3),
    mcq("An arm has to reach into a tight shelf. The planner draws arm positions evenly at random and finds a path within the time "
        "limit in only 3 of 10 runs. Which change goes to the cause without making the result less safe?",
        ["Draw more of the samples close to obstacles", "Draw more of the samples in the open space",
         "Test the joining moves at fewer points", "Leave the edges of the shelf off the map"], 0,
        "Where are the positions that the planner is missing?",
        "The missing positions are inside the shelf, close to its boards. Drawing more samples near obstacles raises the chance of "
        "hitting such places. Fewer test points or a map without edges makes paths appear that collide.",
        topic="sampling", level=3),
    mcq("A random tree has reached the goal by a long detour. New nodes are always joined to their nearest node, and existing "
        "links are never changed. The team lets the tree grow with ten times more samples. Why does the path to the goal stay as "
        "long as before?",
        ["The nodes on the path keep the parents they first got", "The new nodes can no longer be placed near the path",
         "The samples of a longer run are drawn further from the goal", "The tree is too large for its nearest nodes to be found"],
        0,
        "How is the path read off the tree, from the goal back to the start?",
        "The path follows parent links back from the goal, and no link is ever replaced, so better routes nearby go unused. "
        "Methods that re-link nodes when a cheaper parent appears do improve with more samples. Smoothing the path afterwards "
        "also helps.",
        topic="sampling", level=4),
    # ---------------------------------------------------------------- margins
    mcq("A planner has already grown all obstacles by the robot's radius. Why do engineers usually grow them a little more?",
        ["Because the real robot strays a little from the plan", "Because the planner finds its paths faster on a tight map",
         "Because the radius of a round robot changes as it turns", "Because the shortest path keeps well away from the walls"], 0,
        "Is the map perfect, and do the wheels do exactly what they are told?",
        "Sensors, maps and motors all have small errors, so the true position differs from the planned one. The extra distance, "
        "the safety margin, absorbs that. A shortest path does the opposite of keeping away: it tends to touch the corners.",
        topic="margins", level=1),
    fill("A round robot has a radius of 30 cm. Its position may be wrong by up to 5 cm, and it may drift up to 10 cm from its "
         "path. To be safe even in the worst case, obstacles should be grown by _____ cm (a whole number).",
         "45",
         "In the worst case both errors point towards the wall.",
         "30 + 5 + 10 = 45. The radius alone would be enough only for a robot without any error.",
         topic="margins", level=1),
    out("""import math
corner_way = 3 + 4             # 3 m east, then 4 m north
straight = math.hypot(3, 4)    # directly to the same point
print(corner_way, straight)""",
        ["7 5.0", "7 3.5", "5 7.0", "12 5.0"], 0,
        "`math.hypot` gives the longest side of a right-angled triangle.",
        "The way round the corner is 3 + 4 = 7 m. The direct way is the root of 9 + 16 = 25, so 5 m. Smoothing looks for such "
        "shortcuts, and uses one only if it is free of obstacles.",
        topic="margins", level=1,
        diagram="""
          G
        / |
     5 /  | 4
      /   |
     S----+
        3
"""),
    mcq("To make a zigzag path smoother, a program removes every second point and joins the rest by straight lines. The first path "
        "was free of collisions, yet the robot now scrapes corners. What is missing?",
        ["A collision check of each new straight line", "A collision check of each point that was removed",
         "A second round that removes even more points", "A search for the shortest path on the same map"], 0,
        "The remaining points are all safe. What about the parts between them?",
        "The points left are clear, but the lines between them are new and may cut through an obstacle. A shortcut is accepted "
        "only after the whole line has been checked. Removing more points makes the lines longer and the problem worse.",
        topic="margins", level=2,
        diagram="""
a . . . b              a
#######  .             #`-.###
#######  c             ####`-.c     b removed: line a-c
                                    cuts the obstacle
"""),
    out("""robot  = [(0, 0), (1, 0), (2, 0), (3, 0)]      # cell at t = 0, 1, 2, 3
person = [(2, 1), (2, 0), (2, -1), (2, -2)]
shared = set(robot) & set(person)
meet = [t for t in range(4) if robot[t] == person[t]]
print(len(shared), meet)""",
        ["1 []", "1 [2]", "0 []", "1 [1]"], 0,
        "Both use the cell (2, 0). At which time is each of them there?",
        "The paths share the cell (2, 0), but the person is there at t = 1 and the robot at t = 2. They cross without meeting. "
        "With moving obstacles, a plan is about places at times, not places alone.",
        topic="margins", level=2),
    tf("A larger safety margin can make a planner report that there is no path, although the robot would fit through.",
       True,
       "What happens to a narrow door when both its sides grow?",
       "Each centimetre of margin narrows a door by two. At some size the door closes on the map while it is still open in "
       "reality. The margin should follow from the actual errors, and not be as large as possible.",
       topic="margins", level=2),
    mcq("Two robots get plans as lists of cells, one cell per second. A check makes sure that they are never in the same cell at "
        "the same second. Still, two robots crash head-on in a corridor. Which case does the check miss?",
        ["They swap neighbouring cells within one second", "They enter the same cell at two different seconds",
         "They wait in neighbouring cells for a few seconds", "They follow each other through the same corridor"], 0,
        "What happens between two ticks of the clock?",
        "At second 4 they are in cells 7 and 8, at second 5 in cells 8 and 7. They are never listed in one cell, yet they pass "
        "through each other. The check must also forbid swaps.",
        topic="margins", level=3,
        analogy="Two people swapping seats on a crowded bench: the seat list never shows a clash, their shoulders do.",
        diagram="""
second 4:   [ A ][ B ]
               \\  /       through each other
second 5:   [ B ][ A ]
"""),
    mcq("A box stands in the middle of a corridor, with almost equal room on both sides. The robot replans ten times a second and "
        "always takes the shortest path. It twitches left and right and hardly gets on. Which change helps most?",
        ["Leave the current plan only for a clearly better one", "Replan twenty times a second to react to the box sooner",
         "Take the shortest path on a map with much finer cells", "Grow the box by the same extra margin on its two sides"], 0,
        "What small thing can turn 'left is shorter' into 'right is shorter'?",
        "With two nearly equal paths, tiny errors in the measured position flip the choice each time. Asking for a clear gain "
        "before switching makes the robot stay with one side. Faster replanning, finer cells or an equal margin leave the "
        "near-tie as it is.",
        topic="margins", level=3,
        analogy="Changing the queue at a railway counter each time the other one looks one person shorter."),
    out("""# name: (length in m, distance to the nearest wall in m)
paths = {"tight": (10, 0.1), "middle": (12, 0.5), "wide": (16, 1.0)}
def best(w):
    return min(paths, key=lambda p: paths[p][0] + w / paths[p][1])
print(best(0), best(1), best(10))""",
        ["tight middle wide", "tight tight middle", "wide middle tight", "tight wide wide"], 0,
        "For each w, work out the three totals: length + w / distance.",
        "w = 0: 10, 12, 16, so tight. w = 1: 20, 14, 17, so middle. w = 10: 110, 32, 26, so wide. The weight w says how many "
        "extra metres the robot accepts for more room.",
        topic="margins", level=3),
    mcq("Obstacles are grown by the robot's radius plus a 15 cm margin, and the planner refuses any path that touches the grown "
        "area. After a small position error the robot stands 10 cm inside the margin of a wall and reports 'no path'. Which "
        "design is best?",
        ["Forbid the radius zone, and make the margin costly to cross", "Forbid both zones, but restart the planner until it works",
         "Allow both zones, and trust the shortest path to stay clear", "Allow the margin and radius zones while the robot is slow"],
        0,
        "Which of the two zones means a real collision?",
        "Only the radius zone means contact. Treating the margin as expensive but allowed lets the robot drive out of it, and "
        "still keeps paths away from walls when there is room. Restarting changes nothing, and opening the radius zone allows a "
        "crash.",
        topic="margins", level=4),
    mcq("People in a hall of 40 x 40 m walk at up to 1.5 m/s. For each of them, a robot forbids every place the person could reach "
        "in the next 10 seconds. With twenty people about, it does not move at all. The robot needs 1 second to stop. Which change "
        "is the most sensible?",
        ["Look 2 seconds ahead, and plan anew ten times a second", "Look half a second ahead, and plan anew ten times a second",
         "Look 20 seconds ahead, so that the people have moved on", "Look 10 seconds ahead, but only at people who stand still"],
        0,
        "How large is the forbidden circle around one person, and what must the robot be able to do before it gets there?",
        "In 10 seconds a person can get 15 m away: a circle of about 700 square metres, and a few of them fill the hall of 1600. In "
        "2 seconds it is 3 m, about 28 square metres. That leaves room and still covers the 1 second needed to stop. Half a second "
        "does not cover it, and ignoring walkers is dangerous.",
        topic="margins", level=4),
    # ---------------------------------------------------------------- feedback
    mcq("In a closed loop, a machine measures the result of its action and uses that to decide what to do next. In an open loop it "
        "acts without looking. Which of these is a closed loop?",
        ["A heater that switches off when the room reaches 22 degrees", "A toaster that switches off when two minutes have passed",
         "A sprinkler that waters the garden at six every morning", "A washing machine that rinses for ten minutes in each wash"],
        0,
        "Which one would behave differently if the result were already good?",
        "The heater measures the temperature, the very thing it wants to change. The other three follow the clock: the toaster "
        "stops after two minutes even if the bread is black.",
        topic="feedback", level=1,
        diagram="""
target --> (compare) --> controller --> machine --> result
               ^                                      |
               +------------- measure ----------------+
"""),
    fill("A proportional controller sets its command to Kp x error, where error = target - measurement. With Kp = 0.5, a target of "
         "80 and a measurement of 60, the command is _____ (a whole number).",
         "10",
         "Find the error first.",
         "The error is 80 - 60 = 20, and 0.5 x 20 = 10. Closer to the target the command gets smaller by itself.",
         topic="feedback", level=1),
    tf("A robot is told to run its motors for 5 seconds at a fixed power and has no sensor. If its wheels slip, it will drive "
       "longer to make up for that.",
       False,
       "How would the robot find out about the slip?",
       "This is an open loop: without a measurement the robot cannot know that it fell short. It stops after 5 seconds, wherever "
       "it is.",
       topic="feedback", level=1,
       analogy="Walking ten steps with your eyes closed and trusting that you are at the door."),
    out("""x, target, Kp = 0.0, 8.0, 0.5
for step in range(3):
    x += Kp * (target - x)
print(x)""",
        ["7.0", "12.0", "8.0", "6.0"], 0,
        "Work out the error again in each round.",
        "x goes 0, 4, 6, 7: each step covers half of what is left. Using the first error of 8 three times would give 12. The "
        "steps shrink, so x comes close to 8 but does not reach it in 3 steps.",
        topic="feedback", level=2,
        diagram="""
8 |- - - - - - - - - -  target
7 |              *
6 |        *
4 |  *
0 *-----------------
  0  1     2     3  step
"""),
    mcq("An arm holds a load. Its motor command is 4 x error, with the error in degrees (target minus angle, so it is positive when "
        "the arm hangs too low). Holding the load still takes a command of 12. Where does the arm come to rest?",
        ["3 degrees below the target", "0 degrees from the target", "12 degrees below the target", "48 degrees below the target"],
        0,
        "At rest the command must be exactly what holds the load. Which error gives that?",
        "4 x error = 12 gives an error of 3 degrees. At the target the error would be 0, so the command would be 0 and the load "
        "would pull the arm down. Proportional control needs an error to produce a steady push.",
        topic="feedback", level=2),
    out("""target = 10.0
grip = 0.8                      # wheels deliver 80% of a command
open_loop = grip * target       # one command, never checked
x = 0.0
for _ in range(20):             # measure and correct 20 times
    x += grip * 0.5 * (target - x)
print(round(open_loop, 1), round(x, 1))""",
        ["8.0 10.0", "8.0 8.0", "10.0 10.0", "8.0 5.0"], 0,
        "What share of the error is left after each round of the loop?",
        "The open loop falls 20% short and never knows. In the closed loop each round removes 0.8 x 0.5 = 40% of the error, so "
        "after 20 rounds almost nothing is left. Weak wheels make it slower, not wrong.",
        topic="feedback", level=3),
    mcq("An arm always lifts the same tool, and engineers know that holding it takes a motor command of 12. With the command set to "
        "4 x error the arm sags a little. What is the best use of their knowledge?",
        ["Send 12 + 4 x error, so feedback handles only the rest", "Send 12 without feedback, since the load is well known",
         "Send 12 x error, so that the gain matches the load", "Send 4 x error, but only while the error is above 12"], 0,
        "Which part of the push is known in advance, and which part is not?",
        "The known 12 carries the tool, so the error can go to about zero, and feedback deals with what was not foreseen. This is "
        "called feedforward. A higher gain makes the sag smaller but does not remove it, and 12 alone cannot correct a push.",
        topic="feedback", level=3,
        analogy="You press the pedal harder as the hill begins, and then watch the speedometer for the fine correction."),
    fill("A cart settles at a speed equal to its motor command: a steady command of 5 gives a steady speed of 5. The command is 4 x "
         "(10 - speed), so the target speed is 10. The speed at which the cart settles is _____ (a whole number).",
         "8",
         "At rest in this loop, speed = 4 x (10 - speed). Solve for the speed.",
         "speed = 40 - 4 x speed, so 5 x speed = 40 and speed = 8. Check: the error is 2 and 4 x 2 = 8. Holding a speed needs a "
         "steady command, so proportional control alone stops short of 10.",
         topic="feedback", level=3),
    mcq("One proportional controller sets a wheel's speed command from the POSITION error, and on a flat floor the robot comes to rest "
        "at its target. Another sets the motor power from the SPEED error, against friction, and the speed stays below its target. Both "
        "work as designed. What explains the difference?",
        ["Holding a position needs no command, holding a speed needs one", "Position can be measured exactly, and speed can only be guessed",
         "A position loop always has a higher gain than a speed loop", "Speed changes too quickly for a proportional controller"],
        0,
        "What must the command be once the target is reached, in each case?",
        "At the target position the speed command should be 0, which is what zero error gives. At the target speed friction still "
        "needs a push, and zero error gives none, so an error must remain. An integral term or a known push can supply it.",
        topic="feedback", level=4),
    # ---------------------------------------------------------------- pid
    mcq("The integral term of a controller adds up the error over time and pushes in proportion to that sum. What is it mainly "
        "good for?",
        ["Removing a small error that would otherwise stay", "Slowing the robot down before it reaches the target",
         "Ignoring the random noise of a cheap sensor", "Making the first push larger when the error is big"], 0,
        "What happens to a sum when the same small amount is added again and again?",
        "A small lasting error makes the sum grow until the push is strong enough to remove it. Braking is the work of the "
        "derivative term, and the size of the first push comes from the proportional term.",
        topic="pid", level=1,
        analogy="A tap that drips slowly still fills the bucket."),
    fill("The derivative term looks at how fast the error changes: (new error - old error) / time. The error goes from 10 to 6 "
         "within 2 seconds. The rate of change is _____ per second (a whole number, with a minus sign if the error is falling).",
         "-2",
         "Take new minus old, then divide by the time.",
         "(6 - 10) / 2 = -4 / 2 = -2. The negative rate says that the error is shrinking, so this term pushes against the motion "
         "and works as a brake.",
         topic="pid", level=1),
    out("""Kp, Ki, Kd, dt = 2, 1, 4, 0.5
errors = [6, 4, 3]                          # newest last
P = Kp * errors[-1]
I = Ki * sum(errors) * dt
D = Kd * (errors[-1] - errors[-2]) / dt
print(P, I, D)""",
        ["6 6.5 -8.0", "6 6.5 8.0", "6 13.0 -8.0", "26 6.5 -2.0"], 0,
        "P uses the newest error, I uses all of them, D uses the last two.",
        "P = 2 x 3 = 6. I = 1 x (6 + 4 + 3) x 0.5 = 6.5. D = 4 x (3 - 4) / 0.5 = -8, negative because the error is falling.",
        topic="pid", level=2),
    fill("A PID controller computes Kp x error + Ki x integral + Kd x rate, with Kp = 3, Ki = 0.5 and Kd = 2. Now the error is 4, "
         "the integral (the stored sum) is 10 and the error changes at a rate of -3 per second. The command is _____ (a whole "
         "number).",
         "11",
         "Work out the three products, and mind the sign of the last one.",
         "3 x 4 = 12, 0.5 x 10 = 5 and 2 x (-3) = -6. Together 12 + 5 - 6 = 11.",
         topic="pid", level=2),
    tf("When the error of a PID loop is exactly zero, its integral term is zero as well.",
       False,
       "Does a sum forget its earlier parts?",
       "The integral holds the sum of past errors. At zero error it stops growing but keeps its value, and that is its use: it "
       "goes on giving the steady push that holds a load at the target.",
       topic="pid", level=2),
    mcq("A robot rushes towards its target. The error (target minus position) is still positive but shrinks quickly. The "
        "derivative term is Kd x rate of change of the error, with Kd above 0. What does this term do at that moment?",
        ["It is negative and slows the robot before the target", "It is positive and speeds the robot up to the target",
         "It is zero, because the target has not been reached", "It is negative and turns the robot around at the target"], 0,
        "What is the sign of the rate when a positive number gets smaller?",
        "A shrinking error has a negative rate, so the term works against the motion. This damping reduces overshoot. Once the "
        "robot slows down the rate goes to zero and the brake lets go, so the term does not turn it around.",
        topic="pid", level=2,
        diagram="""
error
 | \\
 |   \\          falling fast: rate is negative
 |     `-.      D term pushes back
 |        `---  flat: rate is 0, D term is 0
 +------------- time
"""),
    mcq("A robot with an integral term is held in place by a box for 30 seconds while its target lies ahead. Then the box is taken "
        "away. Nothing limits the stored sum. What is most likely to happen?",
        ["It drives well past the target before it comes back", "It drives to the target and stops there without a swing",
         "It stays in place until the stored sum has faded away", "It drives backwards first and then heads for the target"], 0,
        "What did the integral do during those 30 seconds?",
        "The error stayed large, so the sum grew and grew. This is wind-up. After the release the sum still pushes forward at the "
        "target, and only errors of the other sign, beyond the target, bring it down again.",
        topic="pid", level=2),
    out("""def stored_sum(limit):
    total = 0
    for error in [5] * 10 + [-1] * 4:
        total = total + error
        total = max(-limit, min(limit, total))
    return total
print(stored_sum(1000), stored_sum(8))""",
        ["46 4", "46 8", "50 8", "46 -4"], 0,
        "The limit is applied in every round, not once at the end.",
        "Without an effective limit: 10 x 5 - 4 = 46. With the limit 8 the sum stops at 8 during the long positive phase, and the "
        "four errors of -1 then bring it to 4. A limited sum recovers much sooner.",
        question="A motor is blocked for ten rounds (error 5) and then overshoots a little (error -1). What does this print?",
        topic="pid", level=3),
    mcq("A robot stands still, but its distance sensor jumps by up to 1 mm either way around the true value. A controller computes "
        "D = Kd x (new error - old error) / dt with Kd = 0.5 and dt = 0.01 s. How large can this term get from noise alone (error "
        "in mm)?",
        ["100", "50", "1", "0.01"], 0,
        "What is the largest difference between two readings in a row?",
        "Two readings can differ by 2 mm, from -1 to +1. Then 0.5 x 2 / 0.01 = 100, though nothing moved. Dividing by a small "
        "time step magnifies noise, which is why the derivative is usually smoothed. Using 1 mm gives 50; forgetting to divide by "
        "dt gives 1.",
        topic="pid", level=3),
    mcq("An arm moves smoothly, but each time an operator sets a new target the motor jerks for a single time step. The controller "
        "uses P, I and D terms of the error. The jerk gets worse when the time step is made shorter. What is the usual cure?",
        ["Take the derivative of the measurement, not of the error", "Take the integral of the measurement, not of the error",
         "Raise the derivative gain, so that the jerk is damped", "Raise the integral gain, so that the jerk is averaged"], 0,
        "Which of the three terms divides by the time step, and what does it see at that moment?",
        "The new target makes the error jump, and jump / dt is huge for one step. The arm itself cannot jump, so the derivative of "
        "the measurement (with a minus sign) stays small. While the target is constant, both forms give the same damping.",
        topic="pid", level=4,
        diagram="""
target     ____|~~~~~~      jumps
error      ____|`-.___      jumps, then falls
angle      _____.-~~~~      never jumps
"""),
    mcq("A loop runs 50 times a second. Its code does `total += error` and `change = error - last`, without any time step, and the "
        "gains were tuned like this. Now the loop runs 100 times a second with the same gains. What has changed?",
        ["The integral acts about twice as strongly, the derivative half", "The integral acts about half as strongly, the derivative twice",
         "The integral and the derivative both act about twice as strongly", "The integral and the derivative act just as they did before"],
        0,
        "In one second, how many errors are added up now? And how far does the error move between two rounds?",
        "Twice as many errors are added per second, so the sum grows twice as fast. Between two rounds the error changes only half "
        "as much, so `change` is halved. With `error * dt` and `(error - last) / dt` the gains keep their meaning at any rate.",
        topic="pid", level=4),
    # ---------------------------------------------------------------- stability
    fill("An arm turns from 0 to a target of 50 degrees. On the way it reaches 60 degrees before it comes back. The overshoot, as "
         "a percentage of the planned move, is _____ (a whole number, without the % sign).",
         "20",
         "How far past the target did it go, compared with the whole move?",
         "It went 10 degrees too far, and 10 / 50 = 20%.",
         topic="stability", level=1),
    mcq("A robot should move to position 10. Its logged positions are 0, 6, 14, 8, 11, 10, 10, 10. Which description fits?",
        ["It passes the target, swings and settles", "It nears the target without ever passing it",
         "It swings around the target without an end", "It settles, but at some way from the target"], 0,
        "Compare each number with 10, and then look at the end of the list.",
        "14 is past the target, 8 is short of it again, 11 is a little past it, and then it rests at 10. The swings get smaller, so "
        "the loop is stable.",
        topic="stability", level=1,
        diagram="""
14 |     *
11 |           *
10 |- - - - - - - * - * - *   target
 8 |        *
 6 |  *
 0 *
"""),
    tf("A controller that goes past its target once and then settles there is still stable.",
       True,
       "What would an unstable controller do after the first overshoot?",
       "Stable means that the swings die out. An unstable loop swings on or swings wider. Some overshoot is often accepted for the "
       "sake of speed, but not when the target is close to a wall.",
       topic="stability", level=1,
       analogy="A swing door passes its closed position a few times and still ends up closed."),
    out("""x, seen = 0.0, []
for _ in range(4):
    x += 1.5 * (8 - x)       # target 8, gain 1.5
    seen.append(x)
print(seen)""",
        ["[12.0, 6.0, 9.0, 7.5]", "[12.0, 8.0, 8.0, 8.0]", "[4.0, 6.0, 7.0, 7.5]", "[12.0, 0.0, 12.0, 0.0]"], 0,
        "Work out 8 - x anew in each round. It can be negative.",
        "The errors are 8, -4, 2, -1: each is half as large as the last and has the other sign. So x jumps past 8 each time, but by "
        "less and less. A gain of 0.5 would give 4, 6, 7, 7.5 without overshoot.",
        topic="stability", level=2),
    fill("In each step a robot moves by K x (target - position), exactly and without delay. The value of K that brings it to the "
         "target in a single step is _____ (a whole number).",
         "1",
         "How much of the error should one step remove?",
         "The error left after a step is (1 - K) x error, and that is zero for K = 1. A smaller K closes in step by step, a K "
         "between 1 and 2 overshoots and settles. Real robots with delay and inertia need more caution.",
         topic="stability", level=2),
    mcq("In each step a robot moves by K x (target - position), exactly and without delay. K is set to 2.5. The robot starts a "
        "little off the target. What does it do?",
        ["It swings around the target, wider with each step", "It swings around the target, less with each step",
         "It moves away on one side, faster with each step", "It closes in from one side, slower with each step"], 0,
        "By what number is the error multiplied in each step? Look at its sign and its size.",
        "The error becomes (1 - 2.5) x error = -1.5 x error. The minus sign puts the robot on the other side, and the 1.5 makes the "
        "distance grow. With K between 1 and 2 the swings would shrink; with K between 0 and 1 there would be none.",
        topic="stability", level=2,
        diagram="""
error:  2  ->  -3  ->  4.5  ->  -6.75     (x -1.5)
"""),
    out("""def highest(delay):
    x = [0.0] * (delay + 1)
    for _ in range(12):
        seen = x[-1 - delay]            # position `delay` steps ago
        x.append(x[-1] + 1.0 * (10 - seen))
    return max(x)
print(highest(0), highest(1))""",
        ["10.0 20.0", "10.0 10.0", "20.0 10.0", "10.0 15.0"], 0,
        "With a delay of 1, what error does the controller see just after it has reached 10?",
        "Without delay the first step lands on 10 and the error is 0. With one step of delay the controller still sees position 0 "
        "when the robot is at 10, and sends another 10: it reaches 20, then swings back. The same gain, only older data.",
        topic="stability", level=3,
        diagram="""
delay 0:   0 10 10 10 10 10 10
delay 1:   0  0 10 20 20 10  0  0 10 20 ...
"""),
    mcq("An arm is guided by a camera whose pictures arrive 0.3 seconds late, and it keeps swinging around its target. The camera "
        "cannot be replaced. Which change is most likely to calm it?",
        ["Lower the gain, so that each correction is smaller", "Raise the gain, so that the target is reached earlier",
         "Add an integral term, so that no error can remain", "Send commands more often, based on the same pictures"], 0,
        "How far should the arm move before it sees the result of its last command?",
        "With old data the arm should do less before the effect becomes visible, and a lower gain does that at the cost of speed. A "
        "higher gain or an integral term pushes more. Repeating a command from the same picture corrects one error several times. "
        "Predicting the present position from the commands sent is another good way.",
        topic="stability", level=3),
    tf("If a control loop is stable in a simulation without delay, the same gain is also stable on a robot whose sensor data "
       "arrives late.",
       False,
       "Does old data make a strong correction safer or riskier?",
       "Delay lowers the largest gain that still works. When each step corrects K x error, K = 1.5 settles without delay, but with "
       "data that is one step old the swings grow. Put the measured delay into the simulation before you tune.",
       topic="stability", level=3),
    mcq("A cart rolls without friction. Its motor gives a force of Kp x (target - position) and nothing else. It swings "
        "around the target. An engineer divides Kp by four. What happens?",
        ["It swings about half as fast, and still does not settle", "It swings as fast as before, but settles after some time",
         "It moves slowly to the target, and settles without a swing", "It swings about half as wide, and settles after some time"],
        0,
        "What does this force resemble: a spring or a brake?",
        "The force acts like a spring, and a mass on a spring swings on. A spring four times softer makes the swing two times "
        "slower, since the rate goes with the square root of Kp. Nothing takes energy out. That needs damping: a term that acts "
        "against the speed, like the derivative term.",
        topic="stability", level=4,
        analogy="A child on a swing keeps swinging until someone drags a foot on the ground."),
    # ---------------------------------------------------------------- following
    fill("A robot follows a straight line drawn along the x axis. It steers towards the point on the line that is 2 m ahead of it; "
         "this distance is called the look-ahead. The robot is on the line at x = 3 m and drives in the direction of growing x. "
         "It aims at the point x = _____ m (a whole number).",
         "5",
         "The aim moves along with the robot.",
         "3 + 2 = 5. When the robot reaches x = 4 it aims at 6, so it never arrives at its aim until the path ends.",
         topic="following", level=1,
         analogy="A cyclist looks at the road some metres ahead, not at the front wheel."),
    mcq("A predictive controller uses a model of the robot to plan its next 10 commands. How does it use this plan?",
        ["It sends the first command, measures and plans again", "It sends all ten commands, measures and plans again",
         "It sends the tenth command, as that one is at the goal", "It sends the average of the ten commands at each step"], 0,
        "The model is never perfect. When should the robot look again?",
        "Only the first command is carried out. Then the real position is measured and a new plan of 10 commands is made from "
        "there. Sending all ten would mean driving nine steps without looking.",
        topic="following", level=1,
        diagram="""
now     [1] 2  3  4  5  6  7  8  9 10
next       [1] 2  3  4  5  6  7  8  9 10
then          [1] 2  3  4  5  6  7  8  9 10
        [ ] = really sent
"""),
    mcq("A robot follows a line by steering towards a point on it, a fixed look-ahead distance in front. The distance is set very "
        "short, the robot drives fast, and its steering takes a moment to respond. What is the typical result?",
        ["It weaves from side to side across the line", "It cuts the inner side of each bend in the line",
         "It drives smoothly but far beside the line", "It turns too gently to come back to the line"], 0,
        "How sharply must it turn to hit a point just in front of it?",
        "A very near point demands sharp turns even for small errors. By the time the robot has turned it has crossed the line, and "
        "it must turn back. Cutting bends and gentle turns belong to a look-ahead that is too long.",
        topic="following", level=2),
    tf("With a very long look-ahead distance, a path-following robot tends to cut the corners of its path.",
       True,
       "Where is the aim point when the robot is still some way before the corner?",
       "The aim point is already around the corner, and the robot heads straight for it, across the inside. That is smooth but can "
       "bring it too close to a wall at the corner.",
       topic="following", level=2,
       diagram="""
            x  aim point
          / |
        /   |  path
      /     |
    R ------+        R heads for x, not for the corner
"""),
    out("""import math
path = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2)]
robot, look_ahead = (1, 0), 2.1
far = [p for p in path if math.dist(p, robot) >= look_ahead]
print(far[0])""",
        ["(3, 1)", "(3, 0)", "(3, 2)", "(2, 0)"], 0,
        "Measure straight distances from the robot. Which point is the first that is far enough?",
        "(3, 0) is 2 away, just too near. (3, 1) is the root of 4 + 1 = 5 away, about 2.24, so it is the first point beyond 2.1. The "
        "aim is already around the bend.",
        topic="following", level=2),
    out("""def turn(look_ahead, side=1.0):
    # how sharply to turn (1 / radius) so that the arc
    # meets a point that lies `side` metres off to the side
    return 2 * side / look_ahead ** 2
print(turn(2), turn(4))""",
        ["0.5 0.125", "0.5 0.25", "0.125 0.5", "1.0 0.5"], 0,
        "The look-ahead is squared before the division.",
        "2 / 4 = 0.5 and 2 / 16 = 0.125. A look-ahead twice as long makes the turn four times gentler for the same distance to the "
        "side. That is why a short one feels nervous and a long one lazy.",
        topic="following", level=3),
    mcq("A robot truck must stay below a top speed and a top steering angle, and must not enter a forbidden strip. A team changes "
        "from a PID controller to predictive control. What does it gain most directly?",
        ["Limits are part of the planning, so it can act in advance", "Limits are no longer needed, as the plan is always followed",
         "The commands need less computing time than those of a PID", "The commands stay right even if the model is far from true"],
        0,
        "Which of the two looks at future positions before it acts?",
        "It searches only among plans whose predicted speeds, angles and positions respect the limits, so it can slow down before a "
        "bend. A PID controller reacts to errors, and limits are added by cutting its output. The price is more computing and the "
        "need for a good enough model.",
        topic="following", level=3),
    out("""x, goal = 0.0, 10.0
for tick in range(3):
    plan = [(goal - x) / 5] * 5      # five equal steps to the goal
    x += 0.5 * plan[0]               # the floor is slippery
print(round(x, 2))""",
        ["2.71", "3.0", "6.0", "5.0"], 0,
        "In each round the plan starts from the new x, and only half of its first step is achieved.",
        "Round 1: the step is 2, half is 1, x = 1. Round 2: 9 / 5 = 1.8, half is 0.9, x = 1.9. Round 3: 8.1 / 5 = 1.62, half is "
        "0.81, x = 2.71. Without replanning x would be 3.0. Always spreading the rest over five new steps means slowing down near "
        "the goal.",
        topic="following", level=3),
    mcq("A path has the shape of an 8 and crosses itself in the middle. The follower looks for the point of the whole path that is "
        "nearest to the robot and aims a little further along from there. At the crossing the robot sometimes turns onto the "
        "wrong branch. Which repair fits best?",
        ["Search only a short stretch after the last matched point", "Search the whole path, but with many more points on it",
         "Search the whole path, but with a shorter look-ahead", "Search only the points that lie in front of the robot"], 0,
        "What does the program forget from one step to the next?",
        "At the crossing, points of both branches are equally near, and a small error picks the wrong one. Remembering the progress "
        "along the path removes the choice. More points or a shorter look-ahead leave the tie, and both branches continue in front "
        "of the robot.",
        topic="following", level=4),
    mcq("A cart drives at 10 m/s and can brake by at most 5 m/s in each second. Its predictive controller plans 1 second ahead and "
        "picks the fastest plan whose predicted positions all lie before the wall. The wall is 14 m away. What is the danger?",
        ["It sees the wall in its plan only when it is too late to stop", "It brakes at once and stops a long way before the wall",
         "It sees the wall at once, but its brakes cannot stop it within 14 m", "It plans anew so often that the braking never gets started"],
        0,
        "How long does the cart need to stop, and how far does it look?",
        "Stopping takes 10 / 5 = 2 seconds and 10 m. A plan of 1 second covers 10 m at full speed, so at 14 m all looks fine. The "
        "wall enters the plan only when 10 m are left, and even then a little braking keeps the next second clear, so full braking "
        "comes too late. The horizon must cover the time to stop, or each plan must end in a state from which the cart can stop.",
        topic="following", level=4),
    # ---------------------------------------------------------------- task-planning
    mcq("Task planning decides what a robot does and in which order. Motion planning decides how it moves to do it. Which of these "
        "is a decision of task planning?",
        ["Open the door first, then fetch the box", "Swing the elbow left to pass the lamp",
         "Take the wider way around the table", "Slow the gripper down near the shelf"], 0,
        "Which one is about the order of whole actions?",
        "Opening before fetching is about order: with a box in its hands the robot could not open the door. The other three describe "
        "how a single movement is carried out.",
        topic="task-planning", level=1),
    out("""state = {"door": "closed", "hand": "empty", "battery": "full"}
needs = {"door": "open", "hand": "empty"}      # for "fetch box"
print([k for k in needs if state[k] != needs[k]])""",
        ["['door']", "['hand']", "['door', 'hand']", "['battery']"], 0,
        "Compare the two dictionaries entry by entry.",
        "The hand is empty as needed, but the door is closed. A condition that must hold before an action is a precondition. The "
        "battery is not listed in `needs`, so it is not checked.",
        topic="task-planning", level=1),
    tf("The precondition of an action is what the action changes in the world.",
       False,
       "'Pre' means before.",
       "A precondition must already be true before the action may start. What the action changes is its effect. For 'pour water', a "
       "full jug is a precondition and a full glass is an effect.",
       topic="task-planning", level=1,
       analogy="A function has requirements on its arguments and a result. Mixing them up breaks the call."),
    mcq("A robot stands outside a locked room with an empty hand. A box lies outside too and should end up inside. Which order "
        "works?",
        ["Unlock, open, pick up box, carry in", "Pick up box, unlock, open, carry in",
         "Open, unlock, pick up box, carry in", "Unlock, pick up box, open, carry in"], 0,
        "Check for each action whether all its needs are met at that moment.",
        "Unlocking and opening need an empty hand, so both come before the box is picked up. A locked door cannot be opened, so "
        "unlocking comes first. Every other order breaks one of these needs.",
        code="""
action        needs
unlock        hand empty
open          hand empty, door unlocked
pick up box   hand empty
carry in      box in hand, door open
""", lang="text",
        topic="task-planning", level=2),
    out("""needs = {"grab": set(), "fill": {"cup"}, "serve": {"cup", "full"}}
adds = {"grab": {"cup"}, "fill": {"full"}, "serve": {"served"}}
facts = set()
for action in ["grab", "serve", "fill"]:
    if not needs[action] <= facts:       # are all needs met?
        print("stopped at", action)
        break
    facts |= adds[action]""",
        ["stopped at serve", "stopped at grab", "stopped at fill", "stopped at cup"], 0,
        "Follow which facts are true after each action.",
        "'grab' needs nothing and makes 'cup' true. 'serve' also needs 'full', which only 'fill' would provide, so the plan stops "
        "there. The right order is grab, fill, serve.",
        topic="task-planning", level=2),
    fill("A robot has three actions to do, each once: wash, dry and paint. Washing must come before drying; painting may come at any "
         "time. The number of orders that respect this rule is _____ (a whole number).",
         "3",
         "Write 'wash, dry' and look for the places where 'paint' can go.",
         "Paint can come first, in between or last: 3 orders. Without the rule there would be 3 x 2 x 1 = 6, and the rule keeps the "
         "half in which wash comes before dry.",
         topic="task-planning", level=2),
    out("""from collections import deque
doors = {"hall": ["store", "vault"], "store": ["hall"], "vault": []}
queue, seen = deque([("hall", False, 0)]), set()
while queue:
    room, key, steps = queue.popleft()       # first in, first out
    if room == "vault": break
    if (room, key) in seen: continue
    seen.add((room, key))
    for nxt in doors[room]:
        if nxt != "vault" or key:            # the vault needs the key
            queue.append((nxt, key or nxt == "store", steps + 1))
print(steps, key)""",
        ["3 True", "1 False", "2 True", "4 True"], 0,
        "The key lies in the store. Where must the robot go before the vault opens?",
        "Hall to store (now it has the key), back to the hall, then to the vault: 3 steps. The hall is visited twice, but as two "
        "different states: without and with the key. Remembering only rooms would have blocked the way back.",
        question="A robot in the hall wants to enter the vault. It gets the key by entering the store. What does this print?",
        topic="task-planning", level=3,
        diagram="""
(hall, no key) -> (store, key)
                       |
                       v
                  (hall, key) -> (vault, key)
"""),
    mcq("A task planner says 'pick up the cup'. The motion planner finds no way for the hand, because a jug stands in front of the "
        "cup. What should a well-built system do next?",
        ["Tell the task planner the jug is in the way, and replan the tasks", "Tell the motion planner to leave the jug out, and try once more",
         "Repeat the same request until the motion planner finds a way", "Drop the goal, as a plan with a failed action is impossible"],
        0,
        "Which of the two planners can come up with 'move the jug first'?",
        "Only the task planner can add an action such as 'put the jug aside', and for that it must learn why the movement failed. "
        "Leaving the jug out of the map leads to a crash, and asking the same question again gives no new facts. The two planners "
        "need to talk to each other.",
        topic="task-planning", level=3),
    mcq("A robot carries out the plan: pick up cup, go to table, put cup down. On the way the cup slips out of the gripper. The "
        "robot goes on and 'puts down' nothing. Which design prevents this kind of fault in general?",
        ["Check the needs of each action by sensors before it starts", "Check once before the start that all actions are in order",
         "Assume the effects of each action as soon as it has ended", "Add a second 'pick up cup' to the plan, just before the table"],
        0,
        "'Cup in hand' was true in the plan. Where should the robot have looked?",
        "'Put cup down' needs a cup in the hand. A look at the gripper sensor before that action shows that the need is not met, and "
        "the robot can plan again. The plan itself was in order, and an extra pick-up helps only against this one mishap.",
        topic="task-planning", level=3,
        analogy="Good code checks the response of each call and does not assume that every request succeeded."),
    mcq("A robot moves one block at a time, and only a block with nothing on top. The goal is A on B and B on C. A simple planner "
        "completes one half of the goal in the shortest way, then the other half, and never mixes the two. What goes wrong?",
        ["Whichever half it completes first must be undone for the other", "Whichever half it completes first makes the other impossible",
         "Only 'A on B first' works, and the planner may pick the other", "Only 'B on C first' works, and the planner may pick the other"],
        0,
        "Try both orders: which block has to be free, and what is standing on it?",
        "A on B first: C goes to the table, A onto B. Now B must move onto C, but A stands on it. B on C first: B goes onto C, which "
        "stands on A, and now A is buried. The best plan mixes the goals: C to the table, B onto C, A onto B.",
        code="""
start:   C
         A   B
        ---------  table
""", lang="text",
        topic="task-planning", level=4),
    mcq("To guide a search for the shortest plan, a planner estimates the remaining steps by solving an easier problem: actions "
        "still add facts, but never make a fact false. All needs and goals are facts that must be true. Why does the shortest "
        "solution of the easier problem never overestimate?",
        ["Every real plan also works in the easier problem", "Every plan of the easier problem works in reality",
         "The easier problem has fewer actions to choose from", "The easier problem always needs just one step less"], 0,
        "Take the shortest real plan and run it in the easier problem. Can it fail?",
        "If facts never disappear, each action of a real plan still finds its needs met. So the best real plan is one of the "
        "solutions of the easier problem, whose shortest solution can only be equal or shorter. The reverse is false: a plan of "
        "the easier problem may use a fact that reality has already removed.",
        topic="task-planning", level=4),
]
