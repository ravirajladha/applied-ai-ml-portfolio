from helpers import mcq, tf, out, fill, lesson

SUBJECT = "rob-kinematics"

TOPICS = [
    ("frames", "Coordinate frames"),
    ("rotation", "Rotation in the plane"),
    ("transforms", "Rotation with translation, and undoing it"),
    ("order", "Why the order matters"),
    ("homogeneous", "Homogeneous matrices"),
    ("angles", "Angles, wrap-around and gimbal lock"),
    ("forward", "Degrees of freedom and forward kinematics"),
    ("inverse", "Inverse kinematics"),
    ("jacobian", "The Jacobian and singular poses"),
    ("wheels", "Wheeled robots: differential drive"),
]

LESSONS = {
    "frames": lesson(
        "A camera, a robot and a room each measure from their own corner. Before you can use any position, you must know "
        "who measured it and how to translate it.",
        ["A coordinate frame is an origin (the zero point) and axes (the directions to measure along).",
         "The same point has different numbers in different frames. The point itself does not move.",
         "For a robot on a floor, a common choice is: x points forward and y points to its left. An object on the right then "
         "has a negative y.",
         "If two frames have parallel axes, you change frame by adding or subtracting the position of the origin. If one is "
         "turned, you must also rotate.",
         "Shifting or turning a frame never changes the distance between two points."],
        example="""
robot stands at (1, 1) in the room and faces up the page
its x axis (forward) is the room's y axis

       lamp (1, 6)     5 m ahead        robot frame (5, 0)
         |
       robot (1, 1) - bench (3, 1)      2 m to its right:
                                        robot frame (0, -2)
""",
        lang="text",
        trap="Adding a robot reading straight to the robot's room position. That works only while the robot's axes are "
             "parallel to the room's; after a turn the point lands in the wrong place."),
    "rotation": lesson(
        "Turning a point about the origin is the basic step in every robot program. A quarter turn needs no calculator, and "
        "any other angle needs one small matrix.",
        ["Angles are counted counter-clockwise from the x axis: +90 degrees is a quarter turn to the left.",
         "A quarter turn counter-clockwise sends (x, y) to (-y, x). A half turn sends it to (-x, -y).",
         "For any angle a, multiply the column (x, y) by `[[cos a, -sin a], [sin a, cos a]]`: new x = x cos a - y sin a, new "
         "y = x sin a + y cos a.",
         "The first column of that matrix is where the arrow (1, 0) lands; the second is where (0, 1) lands.",
         "A rotation keeps all lengths, and turning back by the same angle is the transpose: rows and columns swapped."],
        example="""
import math
a = math.radians(60)
x, y = 10, 0
print(round(x * math.cos(a) - y * math.sin(a), 2))   # 5.0
print(round(x * math.sin(a) + y * math.cos(a), 2))   # 8.66
""",
        trap="Putting the minus sign on the other sine. The matrix is still a rotation, so nothing looks broken, but it turns "
             "clockwise."),
    "transforms": lesson(
        "A robot has a position and a heading. With both you can move any point between the robot's view and the map of the "
        "room, and back again.",
        ["Robot to room: rotate the point by the robot's heading, then add the robot's position.",
         "Room to robot is the reverse, in reverse order: subtract the position first, then rotate back by the heading.",
         "In symbols: `p_room = R p_robot + t`, and `p_robot = R^T (p_room - t)`, where R^T is the transpose of R.",
         "A sensor bolted on the robot adds one more step of the same kind: sensor to robot, then robot to room.",
         "Test with a point you can check by eye, such as one metre straight ahead."],
        example="""
robot at (5, 5) in the room, heading 90 degrees
it sees a ball at (2, 1): 2 ahead, 1 to the left

rotate by 90:   (2, 1)  -> (-1, 2)
add position:   (-1, 2) + (5, 5) = (4, 7)   room

back: (4, 7) - (5, 5) = (-1, 2), turn by -90 -> (2, 1)
""",
        lang="text",
        trap="Undoing the steps in the same order as they were done. You put on socks and then shoes, so the shoes come off "
             "first: here the shift must go before the turn is undone."),
    "order": lesson(
        "'Turn, then drive' and 'drive, then turn' end in different places. Matrices behave in the same way, and swapping two "
        "of them is a common robot bug.",
        ["A shift and a rotation give different results in different orders, except in special cases such as a zero turn.",
         "With column vectors, the matrix next to the point acts first: in `A @ B @ p`, B works on p and then A works on the "
         "result.",
         "Two shifts can be swapped. In the plane, two turns about the same point can be swapped too: the angles just add.",
         "In three dimensions, turns about different axes can usually not be swapped.",
         "To undo a chain, undo the last step first: the inverse of `A @ B` is the inverse of B times the inverse of A, "
         "written `B_inv @ A_inv`."],
        example="""
quarter = lambda p: (-p[1], p[0])      # 90 degrees left
lift = lambda p: (p[0], p[1] + 5)      # 5 up
print(quarter(lift((1, 1))))           # (-6, 1)
print(lift(quarter((1, 1))))           # (-1, 6)
""",
        trap="Reading a matrix product from left to right as a list of steps. For column vectors, the steps run from right to "
             "left."),
    "homogeneous": lesson(
        "Rotating is a multiplication and shifting is an addition. One extra row turns both into a single multiplication, so a "
        "long chain of frames becomes one matrix.",
        ["Write the point (x, y) as the column (x, y, 1). The plane then needs 3 x 3 matrices, and space needs 4 x 4.",
         "The matrix holds the rotation at the top left, the translation at the top of the last column, and the last row "
         "(0, 0, 1).",
         "The 1 under the point picks up the translation column. A direction gets 0 there, so it is turned but not shifted.",
         "Multiplying such matrices joins the steps: room-from-robot times robot-from-camera gives room-from-camera.",
         "The inverse is not the transpose, because the translation is in there too. Use the formula or a general inverse."],
        example="""
import numpy as np
T = np.array([[0, -1, 5],     # quarter turn, then
              [1,  0, 1],     # shift by (5, 1)
              [0,  0, 1]])
print((T @ [2, 0, 1]).tolist())    # [5, 3, 1]
print((T @ [0, 0, 1]).tolist())    # [5, 1, 1]
""",
        trap="Forgetting the 1 under a point and writing 0. No error appears; the point is rotated and the shift is silently "
             "lost."),
    "angles": lesson(
        "Angles look like ordinary numbers but they go round in a circle and come in two units. Both facts cause bugs that "
        "show up only in some directions.",
        ["A full circle is 360 degrees or 2 pi radians, so 180 degrees = pi, about 3.14 radians.",
         "`math.sin`, `math.cos` and NumPy expect radians. Convert with `math.radians` first.",
         "Angles that differ by 360 degrees are the same direction. Bring a difference of two headings into the range -180 to "
         "180 before you use it.",
         "`math.atan2(y, x)` gives the direction of a point in all four quarters of the plane.",
         "Three angles (yaw, pitch, roll) describe a turn in space. In some poses two of the axes line up and one way of "
         "turning is lost: gimbal lock."],
        example="""
import math
print(round(math.radians(45), 2))      # 0.79
target, heading = 5, 300
raw = target - heading
print(raw)                             # -295
print((raw + 180) % 360 - 180)         # 65
""",
        trap="Subtracting two headings and using the raw result. Near the point where the numbers jump, a small correction "
             "turns into almost a full circle."),
    "forward": lesson(
        "How far does the hand of a robot arm reach when you set its joints? Forward kinematics answers that by walking along "
        "the links one by one.",
        ["A degree of freedom is one independent number needed to say how something is placed. A thing on a rail has one.",
         "A rigid body that lies flat has three: two for position, one for heading. In space it has six: three and three.",
         "Forward kinematics goes from joint angles to the position of the tip. For a chain of links it has exactly one answer.",
         "If each joint is measured from the link before it, the direction of a link is the sum of all joint angles up to it.",
         "For links a and b: x = a cos q1 + b cos(q1 + q2), and y = a sin q1 + b sin(q1 + q2)."],
        example="""
links 4 and 2, joints q1 = 180 and q2 = 90 degrees

link 1 points at 180:            (-4, 0)  the elbow
link 2 points at 180 + 90 = 270: (0, -2)  from the elbow
tip = (-4, 0) + (0, -2) = (-4, -2)
""",
        lang="text",
        trap="Using q2 alone as the direction of the second link. The second motor sits on the first link, so the whole second "
             "link turns when the first joint turns."),
    "inverse": lesson(
        "You know where the hand should go, and the motors want angles. Inverse kinematics finds them, if they exist, and "
        "often it finds more than one set.",
        ["Inverse kinematics goes from a wanted tip position to the joint angles.",
         "Two links a and b reach every distance from |a - b| to a + b from the base, if the joints can turn freely.",
         "Strictly between those limits there are two answers, mirror images with the elbow on either side of the line from "
         "base to target.",
         "For links of different lengths, there is one answer exactly on a limit: the arm is straight or folded "
         "back. Outside there is none.",
         "The distance d fixes the elbow angle: cos q2 = (d^2 - a^2 - b^2) / (2 a b). Joint limits can rule an answer out."],
        example="""
links 6 and 4: reach from 6 - 4 = 2 to 6 + 4 = 10

distance  1    none    inside the hole near the base
distance  2    one     folded back
distance  7    two     elbow on one side or the other
distance 10    one     straight
distance 11    none    too far
""",
        lang="text",
        trap="Taking the first answer the formula gives. It may break a joint limit, hit the table, or lie far from where the "
             "arm is now."),
    "jacobian": lesson(
        "To move a hand along a line you must know how the joints' speeds turn into the hand's speed. The Jacobian is that "
        "table, and it also shows which poses to avoid.",
        ["The Jacobian is a matrix with one column per joint. A column is the velocity of the tip when only that joint turns "
         "at speed 1.",
         "Tip velocity = Jacobian times joint speeds. A joint moves the tip at (speed in radians per second) x (distance from "
         "joint to tip), square to the line between them.",
         "The Jacobian depends on the pose, so it must be computed again as the arm moves.",
         "In a singular pose the tip cannot move in some direction, whatever the joints do. A straight two-link arm cannot "
         "move its tip outwards.",
         "Close to such a pose, motion in the lost direction is possible but needs very high joint speeds."],
        example="""
arm stretched along x, links 3 and 2, tip at (5, 0)

joint 1 alone at 1 rad/s: tip moves (0, 5)
joint 2 alone at 1 rad/s: tip moves (0, 2)

both columns point along y: no mix of them moves along x
""",
        lang="text",
        trap="Checking only whether a target is within reach. A path can stay within reach and still pass so near a singular "
             "pose that the motors cannot keep up."),
    "wheels": lesson(
        "Many robots have two driven wheels side by side. The difference between their speeds steers the robot, and three "
        "short formulas describe all of its motion.",
        ["The speed of the centre is the average of the two wheel speeds: v = (right + left) / 2.",
         "The turning rate is w = (right - left) / width, in radians per second, where width is the distance between the "
         "wheels. Positive means to the left.",
         "Equal speeds: straight. Equal and opposite speeds: a spin on the spot. Anything else: an arc of radius v / w.",
         "The robot curves towards its slower wheel.",
         "It cannot slide sideways. To end up beside its present place, it must turn and drive."],
        example="""
left, right, width = 2, 6, 0.5
v = (right + left) / 2
w = (right - left) / width
print(v, w)          # 4.0 8.0
print(v / w)         # 0.5
""",
        trap="Mixing up the two formulas. The sum of the wheel speeds moves the robot, and the difference turns it. Only the "
             "difference is divided by the distance between the wheels."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- frames
    mcq("A coordinate frame is an origin and a set of axes from which positions are measured. A cup stands still on a table "
        "in a room. A robot drives towards it. What changes?",
        ["The cup's coordinates in the robot frame only", "The cup's coordinates in the room frame only",
         "The cup's coordinates in both of the frames", "The cup's coordinates in neither of the frames"], 0,
        "Which of the two origins is moving?",
        "The room's origin and the cup both stand still, so those numbers stay. The robot carries its own origin along, so the "
        "distance ahead shrinks while it approaches.",
        topic="frames", level=1,
        analogy="Your home address stays the same while the taxi app's 'distance to you' keeps changing."),
    fill("A robot stands at (3, 2) in the room. Its axes are parallel to the room's axes and point the same way. A cup is at "
         "(7, 5) in the room. In the robot's own frame, the x coordinate of the cup is _____ (a whole number).",
         "4",
         "How far is it along x from the robot to the cup?",
         "With parallel axes you subtract the robot's position: (7 - 3, 5 - 2) = (4, 3). Adding would answer the opposite "
         "question, from robot numbers to room numbers.",
         topic="frames", level=1,
         diagram="""
room y
5 |            cup (7, 5)
  |             |  3
2 |   robot ----+
  |   (3, 2)  4
  +------------------ room x
"""),
    tf("The message 'obstacle at (2.0, 0.5) metres' is enough for a second robot to avoid that obstacle.",
       False,
       "Two metres from what, and along which direction?",
       "Without the frame the numbers have no meaning. The sender may have measured from itself, from its camera or from a "
       "corner of the room. Name the frame in every message.",
       topic="frames", level=1),
    mcq("A robot's own x axis points forward and its y axis points to its left. It stands at (2, 3) in the room and faces along "
        "the room's positive y axis. A box is at (2, 7) in the room. Where is the box in the robot frame?",
        ["(4, 0)", "(0, 4)", "(0, -4)", "(-4, 0)"], 0,
        "Stand where the robot stands. Is the box ahead, behind or to a side?",
        "The box is 4 m further along the room's y axis, which is exactly where the robot looks. So it is 4 ahead and 0 to the "
        "side. (0, 4) is only the difference in room numbers: it forgets that the robot has turned.",
        topic="frames", level=2),
    mcq("The robot's own x axis points forward and its y axis points to its left. The drawing is a view from above. Where is the "
        "door in the robot frame?",
        ["(0, -3)", "(0, 3)", "(3, 0)", "(-3, 0)"], 0,
        "Turn yourself until you face the way of the arrow.",
        "Facing up the page, the door is on the right-hand side. Left is positive y, so right is negative: (0, -3). (3, 0) "
        "would be a door 3 m straight ahead.",
        code="""
        ^
        |  the robot faces this way
     [ROBOT] - - - 3 m - - - [DOOR]
""", lang="text",
        topic="frames", level=2),
    tf("Frame B is frame A after a shift and a rotation. The distance between two lamps is the same whether it is computed from "
       "their coordinates in A or in B.",
       True,
       "Does a ruler between the lamps care where you stand?",
       "Shifting and turning the axes changes the coordinates of each lamp but not the gap between them. That makes distances a "
       "good test: if they differ, the transform is wrong.",
       topic="frames", level=2),
    mcq("A camera is bolted to a robot that drives around. A detection must go from the camera frame to the robot's base frame "
        "and then to the room frame. Which of the two transforms can be measured once and stored?",
        ["Camera to base, since the camera is fixed to the robot", "Base to room, since the room itself never moves",
         "Both of them, since all three frames are rigid", "Neither one, since the detections keep changing"], 0,
        "For each pair of frames ask: does one move relative to the other?",
        "The camera moves together with the base, so their relation is constant until somebody bumps the mount. The base moves "
        "in the room, so that transform needs the robot's current pose for every image.",
        topic="frames", level=3,
        diagram="""
camera  ---- fixed ---->  base  ---- changes ---->  room
        (calibration)           (pose at that time)
"""),
    out("""def quarter(x, y): return -y, x       # turn by 90
def half(x, y): return -x, -y         # turn by 180

ax, ay = quarter(2, 1)
ball_a = (0 + ax, 0 + ay)     # robot A at (0, 0), heading 90
bx, by = half(2, 0)
ball_b = (1 + bx, 2 + by)     # robot B at (1, 2), heading 180
print(ball_a, ball_b, ball_a == ball_b)""",
        ["(-1, 2) (-1, 2) True", "(2, 1) (3, 2) False", "(-1, 2) (3, 2) False", "(1, -2) (-1, 2) False"], 0,
        "Work out each pair on its own: turn first, then add the position.",
        "Robot A: (2, 1) turns into (-1, 2), plus (0, 0). Robot B: (2, 0) turns into (-2, 0), plus (1, 2) gives (-1, 2). In the "
        "room frame both speak of the same ball, although one reported (2, 1) and the other (2, 0).",
        question="Robot A sees a ball at (2, 1) in its own frame, robot B sees one at (2, 0) in its own. Headings are "
                 "counter-clockwise from the room's x axis. What does this print (both balls in the room frame)?",
        topic="frames", level=3),
    mcq("A robot starts at heading 0 and maps a wall with a scanner that measures distances all round it. While it drives "
        "straight ahead the wall is drawn correctly. When it turns on the spot to the left, the drawn wall swings round to the "
        "right, and it is correct again once the robot is back at heading 0. Which bug fits?",
        ["The readings are not rotated by the heading", "The readings are not shifted by the position",
         "The readings are too long by a fixed factor", "The heading estimate drifts a little with time"], 0,
        "Use the two moments at which the map is right.",
        "Seen from a robot that turns left, the wall moves to the right. Without the rotation by the heading, that apparent "
        "motion is drawn into the map: right at heading 0, wrong at every other heading. A missing shift would already "
        "spoil the straight drive, a wrong scale would show at heading 0, and drift would not vanish on return.",
        topic="frames", level=4),
    # ---------------------------------------------------------------- rotation
    mcq("Angles are counted counter-clockwise from the x axis. The point (1, 0) is rotated by 90 degrees about the origin. Where "
        "does it land?",
        ["(0, 1)", "(0, -1)", "(-1, 0)", "(1, 1)"], 0,
        "The hands of a clock go the other way.",
        "A quarter turn counter-clockwise takes the x direction to the y direction: (0, 1). The point (0, -1) is the clockwise "
        "result, and (-1, 0) needs a half turn.",
        topic="rotation", level=1,
        diagram="""
        y
        |  (0, 1)   after the turn
        |
        +------ (1, 0)   before
                   x
"""),
    fill("A quarter turn counter-clockwise about the origin sends every point (x, y) to (-y, x). The point (4, 3) is sent to a "
         "point whose x coordinate is _____ (a whole number, with a minus sign if needed).",
         "-3",
         "Put 4 and 3 into the rule, one at a time.",
         "Here x = 4 and y = 3, so (-y, x) = (-3, 4). The point was right of the y axis and is now left of it, and its distance "
         "from the origin is still 5.",
         topic="rotation", level=1),
    tf("Rotating a point about the origin changes its distance from the origin.",
       False,
       "Think of the tip of a clock hand.",
       "A rotation moves the point along a circle around the origin, so its distance, the radius, stays the same. Only the "
       "direction changes.",
       topic="rotation", level=1,
       analogy="A child on a merry-go-round goes round and round but stays equally far from the pole."),
    out("""import numpy as np
R = np.array([[0, -1],
              [1,  0]])
p = np.array([2, 5])
print((R @ p).tolist())""",
        ["[-5, 2]", "[5, -2]", "[-2, -5]", "[2, 5]"], 0,
        "Row times column: what does the first row pick out of (2, 5)?",
        "First row: 0 x 2 - 1 x 5 = -5. Second row: 1 x 2 + 0 x 5 = 2. This is the matrix of a quarter turn counter-clockwise. "
        "[5, -2] is the clockwise turn.",
        topic="rotation", level=2),
    mcq("Points are column vectors and angles are counter-clockwise. With c = cos(a) and s = sin(a), which matrix rotates a point "
        "by the angle a about the origin? (Rows are written one after the other.)",
        ["[[c, -s], [s, c]]", "[[c, s], [-s, c]]", "[[c, s], [s, -c]]", "[[s, -c], [c, s]]"], 0,
        "Test with a small turn of the point (1, 0): should its y become positive or negative?",
        "The first column must be where (1, 0) goes, which is (c, s). The second must be where (0, 1) goes, which is (-s, c). "
        "[[c, s], [-s, c]] turns clockwise, [[c, s], [s, -c]] is a mirror, and [[s, -c], [c, s]] turns by a different angle.",
        topic="rotation", level=2),
    out("""import math
a = math.radians(30)
x = 2 * math.cos(a)
y = 2 * math.sin(a)
print(round(x, 2), round(y, 2))""",
        ["1.73 1.0", "1.0 1.73", "1.41 1.41", "0.87 0.5"], 0,
        "cos 30 is about 0.87 and sin 30 is 0.5.",
        "x = 2 x 0.866 = 1.73 and y = 2 x 0.5 = 1.0. At 30 degrees the arrow is still closer to the x axis, so x is the larger "
        "one. 1.0 1.73 belongs to 60 degrees, and 0.87 0.5 forgets the length 2.",
        question="The point (2, 0) is rotated by 30 degrees counter-clockwise about the origin. What does this print?",
        topic="rotation", level=2),
    tf("For every rotation matrix, swapping its rows and columns gives the matrix that turns by the same angle in the opposite "
       "direction.",
       True,
       "Write the matrix for the angle -a. Which entries change?",
       "cos(-a) = cos(a) and sin(-a) = -sin(a), so only the two sine entries change sign, which is the same as transposing. No "
       "general matrix inverse is needed to undo a rotation.",
       topic="rotation", level=3),
    mcq("The columns of M = [[0, 1], [1, 0]] are perpendicular and have length 1. Is M a rotation?",
        ["No, its determinant is -1, so it is a mirror", "No, its determinant is 0, so it flattens the plane",
         "Yes, it turns by 90 degrees to the left", "Yes, it turns by 90 degrees to the right"], 0,
        "Where do (1, 0) and (0, 1) go? Try to do the same with a sheet of paper without lifting it.",
        "M swaps x and y: a reflection in the diagonal line y = x. Its determinant is 0 x 0 - 1 x 1 = -1. A rotation needs "
        "perpendicular columns of length 1 and determinant +1.",
        topic="rotation", level=3,
        analogy="No amount of turning makes a left glove fit the right hand; that takes a mirror."),
    out("""import numpy as np
R = np.array([[0, -1],
              [1,  0]])
points = np.array([[1, 0],
                   [0, 2]])        # one point per row
print((points @ R).tolist())
print((points @ R.T).tolist())""",
        ["[[0, -1], [2, 0]]\n[[0, 1], [-2, 0]]", "[[0, 1], [-2, 0]]\n[[0, -1], [2, 0]]",
         "[[0, -1], [2, 0]]\n[[0, -1], [2, 0]]", "[[0, 1], [-2, 0]]\n[[0, 1], [-2, 0]]"], 0,
        "For a point written as a row, `p @ R` is the same as `R.T @ p` for a column.",
        "R is the quarter turn counter-clockwise for columns. With points as rows, `points @ R` applies the transpose and turns "
        "clockwise: (1, 0) goes to (0, -1). `points @ R.T` gives the wanted (0, 1) and (-2, 0).",
        question="`R` turns a column vector by 90 degrees counter-clockwise, but the points are stored one per row. What does "
                 "this print?",
        topic="rotation", level=3),
    out("""import numpy as np
def rot(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), -np.sin(a)],
                     [np.sin(a),  np.cos(a)]])
M = (rot(0) + rot(120)) / 2
x, y = M @ [10, 0]
print(round(np.hypot(x, y)), round(np.degrees(np.arctan2(y, x))))""",
        ["5 60", "10 60", "5 120", "10 120"], 0,
        "Draw the arrow (10, 0) turned by 0 and by 120 degrees. Where is the point half-way between the two tips?",
        "The two arrows have length 10 and stand 120 degrees apart. The middle of their tips lies in the direction 60 degrees, but "
        "only 5 from the origin. The direction is right, yet M shrinks everything: the average of two different rotation matrices "
        "is not a rotation. Average the angle instead, taking care with the wrap.",
        question="Someone averages two rotation matrices to get the turn half-way between them. Angles are counter-clockwise. What "
                 "does this print (length and direction in degrees of the turned arrow)?",
        topic="rotation", level=4),
    mcq("A program updates a robot's orientation matrix by multiplying in a tiny rotation thousands of times per second, in 32-bit "
        "numbers. After hours, the columns are no longer exactly perpendicular or of length 1. What is the usual remedy?",
        ["Now and then replace it by the nearest true rotation", "Now and then round its entries to a few decimals",
         "Now and then divide its entries by the determinant", "Now and then scale each of its columns back to length 1"], 0,
        "What property has been lost, and which step restores exactly that?",
        "Rounding errors pile up until the matrix also stretches and skews. The nearest rotation has perpendicular columns of "
        "length 1 again. Scaling the columns, or dividing by the determinant, leaves them skewed, and rounding adds error. "
        "(Scaling a quaternion back to length 1 is the same idea.)",
        topic="rotation", level=4),
    # ---------------------------------------------------------------- transforms
    mcq("A robot knows its position in the room and its heading, the angle between the room's x axis and the way it faces. It "
        "sees a chair and has the chair's coordinates in its own frame. How does it get the chair's room coordinates?",
        ["Rotate them by the heading, then add its position", "Add its position to them, then rotate by the heading",
         "Subtract its position, then rotate by the heading", "Add its position to them and leave the heading out"], 0,
        "Imagine the robot at the room's origin first, but already facing the right way.",
        "The rotation lines the robot's axes up with the room's; after that the two sets of numbers can be added. If you add "
        "first, the robot's own position gets rotated as well.",
        topic="transforms", level=1,
        diagram="""
(ahead, left)  --rotate-->  (along x, along y)  --add-->  room
 robot axes                  room axes, from the robot
"""),
    out("""ahead, left = 3, 0           # robot frame
dx, dy = -left, ahead        # turned by 90 degrees
robot_x, robot_y = 1, 1      # room frame
print(robot_x + dx, robot_y + dy)""",
        ["1 4", "4 1", "1 -2", "4 4"], 0,
        "Which way is 'ahead' for this robot, in room terms?",
        "Heading 90 means the robot faces along the room's y axis. Three metres ahead is therefore three more in y: (1, 4). The "
        "answer 4 1 would be right for a robot with heading 0.",
        question="A robot at (1, 1) in the room has heading 90 degrees, counter-clockwise from the room's x axis. It sees an "
                 "object 3 m straight ahead. What does this print (the object in the room frame)?",
        topic="transforms", level=1),
    fill("A robot stands at (2, 1) in the room and faces the opposite way to the room's x axis (heading 180 degrees). A half turn "
         "sends (x, y) to (-x, -y). An object is at (5, 0) in the robot frame, 5 m straight ahead. Its x coordinate in the room is "
         "_____ (a whole number, with a minus sign if needed).",
         "-3",
         "Turn (5, 0) by a half turn first; then add the robot's position.",
         "(5, 0) becomes (-5, 0), and adding (2, 1) gives (-3, 1). Without the turn you would get 7, on the wrong side of the "
         "robot.",
         topic="transforms", level=1),
    mcq("A point goes from the robot frame to the room frame by p_room = R p_robot + t. R is a rotation, R^T its transpose, and t "
        "the robot's position in the room. Which formula goes back?",
        ["p_robot = R^T (p_room - t)", "p_robot = R^T p_room - t", "p_robot = R (p_room - t)", "p_robot = R^T (p_room + t)"], 0,
        "Solve the equation for p_robot, one step at a time.",
        "Subtract t on both sides, then multiply by R^T, which undoes R. In R^T p_room - t the shift is removed after the "
        "rotation, so it is subtracted along the wrong axes.",
        topic="transforms", level=2,
        analogy="Like a stack in a program: what was pushed last is popped first."),
    out("""import numpy as np
R = np.array([[0, -1],
              [1,  0]])          # heading 90 degrees
t = np.array([2, 1])            # robot position
p_room = np.array([0, 5])
print((R.T @ (p_room - t)).tolist())""",
        ["[4, 2]", "[-4, -2]", "[3, -1]", "[-2, 4]"], 0,
        "First the difference, then the quarter turn back: (x, y) goes to (y, -x).",
        "p_room - t = (-2, 4). Turning back by 90 degrees gives (4, 2): 4 ahead and 2 to the left. [-2, 4] forgets the rotation, "
        "[-4, -2] rotates the wrong way, and [3, -1] rotates before it subtracts.",
        question="A robot's x axis points forward and its y axis to its left. Its heading is counter-clockwise from the room's x "
                 "axis. What does this print (the point in the robot frame)?",
        topic="transforms", level=2,
        diagram="""
          ^ heading
 point    |            from the robot:
 (0, 5) . | 4 ahead    4 ahead, 2 to the left
   2 left |
        robot (2, 1)
"""),
    mcq("A distance sensor sits 0.5 m in front of a robot's centre and looks straight ahead. The centre is at (2, 2) in the room "
        "and the heading is 90 degrees, counter-clockwise from the room's x axis. The sensor reads 3 m. Where is the obstacle in "
        "the room?",
        ["(2, 5.5)", "(5.5, 2)", "(2.5, 5)", "(2, 4.5)"], 0,
        "Express everything in the robot frame first, then change to the room.",
        "In the robot frame the obstacle is at (0.5 + 3, 0) = (3.5, 0). Turned by 90 degrees that is (0, 3.5), and adding (2, 2) "
        "gives (2, 5.5). (2.5, 5) adds the mounting offset without turning it.",
        topic="transforms", level=2),
    mcq("A robot is at (3, 0) in the room with heading 90 degrees, counter-clockwise from the room's x axis. Its own x axis points "
        "forward and its y axis to its left. Where is the room's origin in the robot frame?",
        ["(0, 3)", "(-3, 0)", "(0, -3)", "(3, 0)"], 0,
        "Stand at the robot's place, face along the room's y axis, and point at the origin.",
        "The difference is (0, 0) - (3, 0) = (-3, 0) in room axes; turned back by 90 degrees it is (0, 3): 3 m to the left. The "
        "inverse shift is therefore -R^T t and not simply -t, which would give (-3, 0).",
        topic="transforms", level=3),
    mcq("A program turns camera points into the robot's base frame. Test markers come out in wrong places. Yet the distance from "
        "the camera's true position to each computed marker is exactly right. Which mistake fits?",
        ["The rotation is applied in the wrong direction", "The translation is added with the wrong sign",
         "The translation is given in the wrong unit", "The translation is left out of the formula"], 0,
        "Which part of `R p + t` can be wrong without changing the length of what is added to t?",
        "In R p + t the vector from the camera to the marker is R p. A wrong rotation changes its direction and keeps its "
        "length. Any error in t moves the computed markers away as a block, so their distances from the true camera position no "
        "longer fit.",
        topic="transforms", level=4),
    mcq("A robot spins at 30 degrees per second while its scanner sees a wall point 5 m away. The program converts the reading "
        "with a pose that is 0.2 s too old. By roughly how much is the point misplaced in the room?",
        ["About 0.5 m", "About 0.1 m", "About 2.6 m", "About 6.0 m"], 0,
        "How far has the robot turned in that time, and how long is the arc at 5 m?",
        "In 0.2 s it turns 6 degrees, about 0.105 radians. At 5 m that is an arc of 5 x 0.105 = 0.52 m. 2.6 m would be the "
        "arc of a whole second. The error grows with "
        "turning speed and distance, so poses and readings need time stamps, and you use the pose of the moment of measurement.",
        topic="transforms", level=4,
        analogy="Like joining two log files with clocks that disagree: each entry is fine, but the pairs are wrong."),
    # ---------------------------------------------------------------- order
    mcq("Two robots start at the origin facing along the x axis. Robot A drives 2 m forward and then turns 90 degrees to the left. "
        "Robot B turns 90 degrees to the left and then drives 2 m forward. Where do they stop?",
        ["A at (2, 0), B at (0, 2)", "A at (0, 2), B at (2, 0)", "A at (2, 0), B at (2, 0)", "A at (0, 2), B at (0, 2)"], 0,
        "Which way does each one face while it drives?",
        "A drives while it still faces along x, so it stops at (2, 0); the turn does not move it. B faces along y when it drives, "
        "so it stops at (0, 2). Same two steps, different order, different place.",
        topic="order", level=1),
    tf("A point is moved by (3, 0) and then by (0, 5). Doing the two moves in the other order brings it to the same place.",
       True,
       "Three blocks east and five north, or five north and three east?",
       "Shifts are additions, and additions can be swapped: both ways give (x + 3, y + 5). The order starts to matter when a "
       "rotation is in the chain.",
       topic="order", level=1),
    out("""def turn(p):            # 90 degrees about the origin
    return (-p[1], p[0])

def shift(p):           # 3 along x
    return (p[0] + 3, p[1])

print(turn(shift((1, 0))), shift(turn((1, 0))))""",
        ["(0, 4) (3, 1)", "(3, 1) (0, 4)", "(0, 4) (0, 4)", "(4, 0) (0, 1)"], 0,
        "The inner function runs first.",
        "First shift, then turn: (1, 0) -> (4, 0) -> (0, 4). First turn, then shift: (1, 0) -> (0, 1) -> (3, 1). When the shift "
        "comes first, the turn carries it round as well.",
        topic="order", level=1,
        diagram="""
shift, then turn:  (1, 0) -> (4, 0) -> (0, 4)
turn, then shift:  (1, 0) -> (0, 1) -> (3, 1)
"""),
    mcq("`A` and `B` are transformation matrices and `p` is a column vector. In what order do the two transformations act on the "
        "point in `A @ B @ p`?",
        ["B first, then A", "A first, then B", "Both at once", "Smaller one first"], 0,
        "Put the brackets around the part that contains p.",
        "A @ (B @ p): B works on p, and A works on the result. NumPy may multiply A and B together first, but the product still "
        "means 'B, then A'.",
        topic="order", level=2,
        analogy="Like nested function calls: in f(g(x)), g runs first although f is written first."),
    tf("In the plane, a turn by 30 degrees followed by one by 50 degrees about the same point gives the same result as the 50 "
       "degree turn followed by the 30 degree one.",
       True,
       "What is the total turn in each case?",
       "Both are one turn by 80 degrees. Turns in the plane about one fixed point just add their angles. With a shift in "
       "between, or with different axes in space, this no longer holds in general.",
       topic="order", level=2),
    mcq("The point (3, 2) is turned by 90 degrees counter-clockwise about the point (1, 2), not about the origin. Where does it "
        "land?",
        ["(1, 4)", "(-2, 3)", "(3, 4)", "(1, 0)"], 0,
        "Look at the point from (1, 2): in which direction is it, and how far away?",
        "Subtract the centre: (2, 0). Turn: (0, 2). Add the centre back: (1, 4). (-2, 3) is the turn about the origin, and (1, 0) "
        "is the clockwise turn.",
        topic="order", level=3,
        diagram="""
(3, 2) --subtract (1, 2)--> (2, 0)
(2, 0) --turn by 90-------> (0, 2)
(0, 2) --add (1, 2)-------> (1, 4)
"""),
    out("""def about_x(p):         # quarter turn about the x axis
    x, y, z = p
    return (x, -z, y)

def about_z(p):         # quarter turn about the z axis
    x, y, z = p
    return (-y, x, z)

up = (0, 0, 1)
print(about_z(about_x(up)), about_x(about_z(up)))""",
        ["(1, 0, 0) (0, -1, 0)", "(0, -1, 0) (1, 0, 0)", "(1, 0, 0) (1, 0, 0)", "(0, -1, 0) (0, -1, 0)"], 0,
        "A turn about the z axis leaves an arrow along z alone.",
        "First about x: (0, 0, 1) -> (0, -1, 0), then about z -> (1, 0, 0). In the other order the turn about z does nothing to "
        "the arrow, and the turn about x gives (0, -1, 0). In space, turns about different axes cannot be swapped in general.",
        topic="order", level=3),
    mcq("A point is moved by `q = A @ B @ p`, with `p` a column vector. `A_inv` and `B_inv` undo A and B. Which line gets `p` back "
        "from `q`?",
        ["p = B_inv @ A_inv @ q", "p = A_inv @ B_inv @ q", "p = q @ B_inv @ A_inv", "p = B_inv @ q @ A_inv"], 0,
        "Which of A and B did the point meet last?",
        "A acted last, so it must be undone first, and the first to act is the one next to q: B_inv @ A_inv @ q. A_inv @ B_inv "
        "undoes the steps in the wrong order and is right only in special cases.",
        topic="order", level=3,
        diagram="""
p --B--> . --A--> q
p <--B_inv-- . <--A_inv-- q
"""),
    mcq("Two programs read the same three angles (roll, pitch, yaw) for a drone. When only one of the angles is not zero, they "
        "agree on the orientation. When all three are not zero, they disagree. What is the most likely reason?",
        ["They multiply the three rotations in different orders", "They count the positive direction of turns differently",
         "They read the three angles in different angle units", "They swap the roles of the roll and the yaw angle"], 0,
        "Which of these mistakes would already show up with a single angle?",
        "With one angle the other two matrices are the identity, so the order cannot matter. Units, signs and swapped roles would "
        "already show there. Three angles are meaningless without their axis order, so state it with the data.",
        topic="order", level=4),
    out("""import numpy as np
def rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def gap(a):
    return np.abs(rx(a) @ rz(a) - rz(a) @ rx(a)).max()
print(round(gap(0.02) / gap(0.01)))""",
        ["4", "2", "1", "8"], 0,
        "For small a, sin(a) is about a and cos(a) about 1. Which products of small numbers differ between the two orders?",
        "The two products differ in terms such as sin(a) x sin(a), about a squared. Double the angle and the gap grows by four. "
        "So for very small turns the order hardly matters, which is why tiny rotations from a gyroscope can be added up over "
        "one short time step.",
        question="`rx` and `rz` are rotation matrices about the x and z axes, with the angle in radians. `gap` measures how much "
                 "the two orders differ. What does this print?",
        topic="order", level=4),
    # ---------------------------------------------------------------- homogeneous
    mcq("In homogeneous coordinates the point (x, y) is written as the column (x, y, 1). Why is the extra 1 added?",
        ["So that one matrix product can rotate and also shift", "So that the matrix product takes less time to compute",
         "So that a flat point is given a height above the floor", "So that the rotation keeps the length of the vector"], 0,
        "What can a 2 x 2 matrix never do to the point (0, 0)?",
        "A 2 x 2 matrix always leaves the origin where it is, so it cannot shift. The 1 multiplies the last column of the 3 x 3 "
        "matrix, and that adds the translation. It is not a height.",
        topic="homogeneous", level=1),
    out("""import numpy as np
T = np.array([[1, 0,  4],
              [0, 1, -2],
              [0, 0,  1]])
p = np.array([3, 5, 1])
print((T @ p).tolist())""",
        ["[7, 3, 1]", "[3, 5, 1]", "[12, -10, 1]", "[7, 3, 3]"], 0,
        "First row times column: 1 x 3 + 0 x 5 + 4 x 1.",
        "The first row gives 3 + 4 = 7, the second 5 - 2 = 3, the last 1. The top left block is the identity, so nothing is "
        "turned: this matrix is a pure shift by (4, -2).",
        topic="homogeneous", level=1),
    mcq("This matrix turns robot coordinates (x, y, 1), as a column, into room coordinates. Headings are counter-clockwise from the "
        "room's x axis. Where is the robot, and what is its heading?",
        ["At (6, 2), heading 90 degrees", "At (6, 2), heading -90 degrees", "At (2, 6), heading 90 degrees",
         "At (-6, -2), heading 90 degrees"], 0,
        "Send the robot's own origin (0, 0, 1) through the matrix, then its forward arrow.",
        "The last column is the robot's origin in the room: (6, 2). The first column is its forward arrow: (0, 1), along the "
        "room's y axis, so 90 degrees.",
        code="""
[ 0  -1   6 ]
[ 1   0   2 ]
[ 0   0   1 ]
""", lang="text",
        topic="homogeneous", level=2,
        diagram="""
 forward   left    position
[   0      -1    |    6   ]
[   1       0    |    2   ]
[   0       0    |    1   ]
"""),
    out("""import numpy as np
T = np.array([[0, -1, 8],
              [1,  0, 3],
              [0,  0, 1]])
print((T @ [1, 0, 1]).tolist(), (T @ [1, 0, 0]).tolist())""",
        ["[8, 4, 1] [0, 1, 0]", "[8, 4, 1] [8, 4, 0]", "[9, 3, 1] [1, 0, 0]", "[0, 1, 1] [0, 1, 0]"], 0,
        "What does the last entry of the vector do to the last column of T?",
        "With a 1 the last column is added: (0, 1) + (8, 3) = (8, 4). With a 0 it drops out, and only the quarter turn is left: "
        "(0, 1). Points get a 1; directions, which have no place, get a 0.",
        topic="homogeneous", level=2),
    out("""import numpy as np
room_from_robot = np.array([[0, -1, 1],
                            [1,  0, 2],
                            [0,  0, 1]])
robot_from_cam = np.array([[1, 0, 3],
                           [0, 1, 0],
                           [0, 0, 1]])
T = room_from_robot @ robot_from_cam
print(T[:2, 2].tolist())""",
        ["[1, 5]", "[4, 2]", "[-2, 4]", "[3, 0]"], 0,
        "The robot has a heading of 90 degrees. In which room direction is the camera mounted?",
        "The camera is 3 ahead of the robot's origin, and ahead is the room's y direction: (1, 2) + (0, 3) = (1, 5). [4, 2] adds "
        "the two offsets without turning the second, and also comes out when the matrices are swapped.",
        question="Each matrix turns column coordinates of the second-named frame into the first-named one. What does this print "
                 "(the camera's position in the room)?",
        topic="homogeneous", level=3,
        diagram="""
room y
5 |  camera (1, 5)
  |    |
  |    | 3 ahead of the robot
2 |  robot (1, 2), heading 90
"""),
    mcq("`A_from_B` is a matrix that turns coordinates in frame B into coordinates in frame A (column vectors). You have "
        "`room_from_base`, `base_from_arm` and `arm_from_cam`, and a point `p_cam` in the camera frame. Which product gives the "
        "point in the room?",
        ["room_from_base @ base_from_arm @ arm_from_cam @ p_cam", "arm_from_cam @ base_from_arm @ room_from_base @ p_cam",
         "base_from_arm @ room_from_base @ arm_from_cam @ p_cam", "room_from_base @ arm_from_cam @ base_from_arm @ p_cam"], 0,
        "Neighbouring names should fit together like dominoes.",
        "Read from the right: cam to arm, arm to base, base to room. In the right product each inner pair of names matches: "
        "base-base, arm-arm, cam-cam. With names like these, a wrong order is visible in the code.",
        topic="homogeneous", level=3,
        analogy="Like converting rupees to dollars to euros: the unit you leave with must be the one the next step expects."),
    mcq("`T` is a robot's pose as a homogeneous matrix: it turns robot coordinates into room coordinates (column vectors). `M` is "
        "the matrix for '1 m along x'. The robot now drives 1 m along its own forward axis, which is its x axis. What is the new "
        "pose?",
        ["T @ M", "M @ T", "T + M", "T * M"], 0,
        "In which of the two frames is '1 m forward' described?",
        "A point in the new robot frame first goes through M into the old robot frame, then through T into the room: T @ M. The "
        "product M @ T would shift the robot along the room's x axis, whatever its heading.",
        topic="homogeneous", level=3),
    tf("`T` is a homogeneous matrix that rotates and also shifts by a non-zero amount. Its transpose `T.T` undoes it.",
       False,
       "Where does the translation column go when you transpose?",
       "Transposing works for the rotation block alone. In T.T the translation lands in the last row, which is then no longer "
       "(0, 0, 1). The inverse has the block R^T and the translation -R^T t.",
       topic="homogeneous", level=3),
    out("""import numpy as np
room_from_a = np.array([[-1, 0, 2], [0, -1, 0], [0, 0, 1]])
room_from_b = np.array([[0, -1, 0], [1, 0, 3], [0, 0, 1]])
a_from_b = np.linalg.inv(room_from_a) @ room_from_b
print(a_from_b.round().astype(int)[:2].tolist())""",
        ["[[0, 1, 2], [-1, 0, -3]]", "[[0, 1, -2], [-1, 0, 3]]", "[[0, -1, -2], [1, 0, 3]]", "[[0, 1, 2], [-1, 0, 3]]"], 0,
        "A stands at (2, 0) with heading 180, B at (0, 3) with heading 90. Look at B from A.",
        "In room axes B is (-2, 3) away from A. A is turned by 180 degrees, so for A this is (2, -3): 2 ahead and 3 to the right. "
        "B's heading as seen from A is 90 - 180 = -90 degrees, whose block is [[0, 1], [-1, 0]].",
        question="The matrices hold the poses of robots A and B in the room; angles are counter-clockwise. What does this print "
                 "(the top two rows of B's pose as seen from A)?",
        topic="homogeneous", level=4),
    # ---------------------------------------------------------------- angles
    fill("A half circle is 180 degrees or pi radians. An angle of pi / 2 radians is _____ degrees (a whole number).",
         "90",
         "Half of pi goes with half of what?",
         "pi radians = 180 degrees, so pi / 2 radians = 90 degrees, a quarter turn. To convert, multiply radians by 180 / pi.",
         topic="angles", level=1),
    tf("A robot with heading 350 degrees faces the same way as a robot with heading -10 degrees.",
       True,
       "How far apart are the two numbers?",
       "They differ by 360 degrees, one full turn, so they are the same direction. A program that compares headings with == "
       "would call them different, so bring both into one range first.",
       topic="angles", level=1),
    out("""import math
print(math.isclose(math.sin(90), 1))
print(math.isclose(math.sin(math.radians(90)), 1))""",
        ["False\nTrue", "True\nFalse", "True\nTrue", "False\nFalse"], 0,
        "Which unit does `math.sin` expect?",
        "`math.sin(90)` takes 90 as radians, more than 14 full turns, and gives about 0.89. After the conversion the angle is "
        "a quarter turn, whose sine is 1. No error warns you: the wrong unit just gives a wrong number.",
        topic="angles", level=2),
    mcq("Headings are counter-clockwise from the x axis. A robot has heading 350 degrees and should get heading 10 degrees. Which "
        "turn is the shortest?",
        ["20 degrees to the left", "20 degrees to the right", "340 degrees to the left", "340 degrees to the right"], 0,
        "Walk from 350 upwards. What comes after 359?",
        "From 350 it is 10 degrees to 360, which is 0, and 10 more to 10: together 20 counter-clockwise, to the left. The plain difference "
        "10 - 350 = -340 would send the robot nearly all the way round: a common cause of a robot that suddenly spins.",
        topic="angles", level=2,
        analogy="From 23:50 to 00:10 is twenty minutes, not 23 hours and 40 minutes back."),
    out("""def wrap(a):
    return (a + 180) % 360 - 180

print(wrap(190), wrap(-200), wrap(45))""",
        ["-170 160 45", "10 -20 45", "170 -160 45", "190 -200 45"], 0,
        "In Python, `%` with a positive right side never gives a negative result.",
        "190 + 180 = 370, 370 % 360 = 10, 10 - 180 = -170. For -200: -20 % 360 = 340, and 340 - 180 = 160. An angle that is "
        "already in the range, like 45, stays as it is.",
        topic="angles", level=2),
    out("""import math
a, b = 350, 10                 # two headings, in degrees
plain = (a + b) / 2
s = math.sin(math.radians(a)) + math.sin(math.radians(b))
c = math.cos(math.radians(a)) + math.cos(math.radians(b))
print(round(plain), round(math.degrees(math.atan2(s, c))))""",
        ["180 0", "0 180", "180 180", "0 0"], 0,
        "Draw the two headings as arrows. Where does the sum of the arrows point?",
        "Both headings are within 10 degrees of the x axis, so a sensible average is 0. The plain mean, 180, points the opposite "
        "way. Adding the arrows (cosines and sines) and taking the direction of the sum handles the wrap.",
        topic="angles", level=3,
        diagram="""
            10     (cos, sin) = ( 0.98,  0.17)
 180 <--- o ---> 0
           350     (cos, sin) = ( 0.98, -0.17)
sum of arrows = (1.97, 0)  ->  direction 0
"""),
    out("""import math
x, y = -1, -1                  # target seen from the robot
print(round(math.degrees(math.atan(y / x))),
      round(math.degrees(math.atan2(y, x))))""",
        ["45 -135", "45 45", "-135 45", "-45 135"], 0,
        "What is y / x here, and what information has been lost in it?",
        "y / x = 1, the same as for the point (1, 1), so `atan` answers 45. `atan2` sees both signs and knows that the target is "
        "behind and to the right: -135. It also copes with x = 0.",
        question="A robot's x axis points forward and its y axis to its left. The code looks for the direction of a target, "
                 "counter-clockwise from straight ahead. What does it print?",
        topic="angles", level=3),
    mcq("A drone's orientation is stored as three turns: yaw about the vertical axis, then pitch (nose up or down), then roll about "
        "its own long axis. The nose now points straight up, pitch 90 degrees. This is called gimbal lock. What is the problem?",
        ["Yaw and roll now turn it about the same line", "Pitch and roll now turn it about the same line",
         "The drone has lost one of its ways of turning", "The three angles no longer give any orientation"], 0,
        "In which direction does the long axis point now?",
        "The long axis is vertical, so rolling is the same motion as yawing. Only two independent turns are left among three "
        "angles, and many yaw and roll pairs name one orientation. The drone itself can still turn freely; it is the "
        "description that fails.",
        topic="angles", level=3),
    fill("A joint of an arm can turn from -170 to 170 degrees; a hard stop blocks the way through 180. The joint is at 150 degrees and "
         "must go to -150 degrees. It has to turn by _____ degrees (a whole number, without a sign).",
         "300",
         "List some angles that the joint passes on its way. Is each of them allowed?",
         "The wrapped difference is only 60 degrees, but that way leads through 180, where the stop is. The joint must go back "
         "through 0: 150 + 150 = 300. Wrapping is right for the heading of a robot that turns freely, and wrong for a joint with "
         "a stop: there the plain difference -150 - 150 = -300 is the true motion.",
         topic="angles", level=4,
         diagram="""
-170   -150          0          150   170
 |------o------------+-----------o-----|
stop    goal  <---- 300 ----   start  stop
"""),
    tf("An orientation in space is described by three angles that turn about three axes in a fixed order. Choosing a different "
       "order removes gimbal lock altogether.",
       False,
       "What happens to the first and the third axis while the middle angle runs through its range?",
       "Each such order has poses in which its first and third axes line up; another order only moves them to other poses. That "
       "is useful if those poses never occur. Quaternions and rotation matrices describe every orientation without this "
       "problem.",
       topic="angles", level=4),
    # ---------------------------------------------------------------- forward
    fill("A degree of freedom is one independent number that you need to say how a thing is placed. A drawer has one: how far it is "
         "open. A book that lies flat on a table can be pushed anywhere and turned, but not lifted. It has _____ degrees of "
         "freedom (a whole number).",
         "3",
         "What would you have to tell a friend so that they can put it down in exactly the same way?",
         "Two numbers for its position, x and y, and one for its heading. The same holds for a robot that drives on a flat floor.",
         topic="forward", level=1),
    mcq("A drone in the air can be at any position and in any orientation. How many independent numbers describe its pose?",
        ["6: three for position, three for orientation", "4: three for position, one for orientation",
         "5: three for position, two for orientation", "3: three for position, none for orientation"], 0,
        "It can tip forwards, tip sideways and turn on the spot.",
        "x, y and z give the position; turning about three independent axes gives the orientation. For the same reason a robot "
        "arm needs at least six joints if its hand is to take any position in its reach with any orientation.",
        topic="forward", level=1),
    out("""import math
a, b = 2, 1                               # link lengths
q1, q2 = math.radians(0), math.radians(90)
x = a * math.cos(q1) + b * math.cos(q1 + q2)
y = a * math.sin(q1) + b * math.sin(q1 + q2)
print(round(x), round(y))""",
        ["2 1", "1 2", "3 0", "2 -1"], 0,
        "The first link lies along the x axis. How does the second one stand on its end?",
        "The first link ends at (2, 0). The second is turned 90 degrees counter-clockwise from it and points straight up, adding "
        "(0, 1). The tip is at (2, 1). A fully straight arm would give 3 0.",
        question="A flat arm has its base at the origin. q1 is the angle of link 1 from the x axis, q2 the angle of link 2 from "
                 "link 1, both counter-clockwise. What does this print (the tip)?",
        topic="forward", level=1,
        diagram="""
y
1 |          o tip (2, 1)
  |          |  link 2
0 o----------+
 base  link 1  elbow (2, 0)
"""),
    fill("A flat arm has two links. Joint 1 is at 30 degrees from the x axis. Joint 2 is at 60 degrees, measured from link 1. Both "
         "angles are counter-clockwise. Link 2 makes an angle of _____ degrees with the x axis (a whole number).",
         "90",
         "Which way would link 2 point if joint 2 were at 0?",
         "With joint 2 at 0, link 2 would continue link 1 at 30 degrees. It is turned 60 further, so 30 + 60 = 90: it points "
         "straight up.",
         topic="forward", level=2,
         analogy="Your lower arm swings along when you lift your shoulder, even if you keep the elbow still."),
    out("""import math
a, b = 2, 1
q1, q2 = math.radians(90), math.radians(90)
ex, ey = a * math.cos(q1), a * math.sin(q1)
tx = ex + b * math.cos(q1 + q2)
ty = ey + b * math.sin(q1 + q2)
print(round(ex), round(ey), round(tx), round(ty))""",
        ["0 2 -1 2", "0 2 0 3", "0 2 1 2", "2 0 2 1"], 0,
        "Find the direction of each link as seen from the x axis.",
        "Link 1 points at 90 degrees, so the elbow is at (0, 2). Link 2 points at 90 + 90 = 180 degrees, to the left: the tip is "
        "at (-1, 2). 0 2 0 3 treats q2 as if it were measured from the x axis.",
        question="A flat arm has its base at the origin. q1 is the angle of link 1 from the x axis, q2 the angle of link 2 from "
                 "link 1, both counter-clockwise. What does this print (elbow, then tip)?",
        topic="forward", level=2),
    tf("A flat arm has two turning joints and two links of different lengths. It can bring its tip to any point in reach and, at "
       "the same time, make the last link point in any direction you choose.",
       False,
       "Count what you demand and what you can set.",
       "A position and a direction in the plane are three demands, but the arm has only two joint angles. Once the position is "
       "chosen, at most two directions of the last link are left. A third joint supplies the missing freedom.",
       topic="forward", level=2),
    mcq("For a flat arm, q1 is the angle of link 1 from the x axis and q2 the angle of link 2 from link 1. A programmer writes "
        "`x = a*cos(q1) + b*cos(q2)` and `y = a*sin(q1) + b*sin(q2)`. In which test pose does this bug stay hidden?",
        ["q1 = 0, q2 = 90 degrees", "q1 = 90, q2 = 0 degrees", "q1 = 90, q2 = 90 degrees", "q1 = 45, q2 = 45 degrees"], 0,
        "When are the direction q2 and the direction q1 + q2 the same?",
        "The second terms should use q1 + q2. That equals q2 only if q1 is 0 (or a full turn). So a test with the first joint at "
        "zero proves little: move every joint away from zero when you test a formula.",
        topic="forward", level=3),
    out("""import math
lengths = [1, 2, 1]
joints = [90, -90, -90]        # degrees, each from the link before
x = y = direction = 0
for length, q in zip(lengths, joints):
    direction += q
    x += length * math.cos(math.radians(direction))
    y += length * math.sin(math.radians(direction))
print(round(x), round(y))""",
        ["2 0", "0 -2", "2 2", "4 0"], 0,
        "Write down `direction` after each pass of the loop.",
        "The directions are 90, 0 and -90: one up, two to the right, one down. The tip is at (2, 0), back on the x axis. 0 -2 "
        "comes from using each joint angle alone.",
        question="A flat arm has three links, with its base at the origin. Positive angles are counter-clockwise. What does this "
                 "print (the tip)?",
        topic="forward", level=3,
        diagram="""
   +---------+
   |  link 2 |
   | 1       | 3
 base        tip (2, 0)
"""),
    fill("A flat body that is free to move has 3 degrees of freedom. A hinge that joins two bodies takes away 2. Four stiff bars are "
         "joined end to end by four hinges into a closed loop with four sides, and one bar is screwed to the table. By this "
         "count the mechanism has _____ degree(s) of freedom (a whole number).",
         "1",
         "How many bars can move, and what do all the hinges take away together?",
         "Three moving bars bring 3 x 3 = 9 and four hinges take away 4 x 2 = 8, so 1 is left. One motor drives the whole loop. "
         "Counting joints alone would say 4, which is wrong for closed loops.",
         topic="forward", level=3,
         analogy="Like the arm of a desk lamp built from parallel bars: push one bar and all the others must follow."),
    fill("A flat arm has four links of 1 m each and is stretched out straight. Each of its four joints may be off by up to 0.01 "
         "radians, to either side. In the worst case the tip is about _____ cm away from where it should be (a whole number).",
         "10",
         "How far is the tip from each of the joints, and when do the errors help one another?",
         "A small turn moves the tip by angle x distance from that joint. The distances are 4, 3, 2 and 1 m, so errors to the same "
         "side add up to 0.01 x 10 m = 10 cm. Counting 1 m for each joint gives 4, but everything after a joint turns with it. "
         "That is why the joints near the base deserve the best sensors.",
         topic="forward", level=4),
    # ---------------------------------------------------------------- inverse
    mcq("A robot arm must put its tip on a screw at a known position. Which question does inverse kinematics answer?",
        ["Which joint angles bring the tip to that position?", "Which position does the tip have at these joint angles?",
         "Which motor torques hold the arm still at that point?", "Which path takes the tip there in the shortest time?"], 0,
        "What is known here, and what do the motors need to be told?",
        "Known: the place. Wanted: the joint angles. The other way round, from joint angles to a place, is forward kinematics. "
        "Torques and paths are later steps.",
        topic="inverse", level=1,
        diagram="""
joint angles  ---- forward ---->  tip position
joint angles  <--- inverse -----  tip position
"""),
    fill("A flat arm has a first link of 4 dm and a second link of 3 dm. Its joints can turn freely. The farthest point its tip can "
         "reach is _____ dm from the base (a whole number).",
         "7",
         "What shape does the arm have when it reaches as far as it can?",
         "Stretched out straight, the links add up: 4 + 3 = 7. Every bend in the elbow brings the tip closer to the base.",
         topic="inverse", level=1),
    out("""def answers(d, a=5, b=2):
    if d > a + b or d < a - b:
        return 0
    if d == a + b or d == a - b:
        return 1
    return 2

print([answers(d) for d in (1, 3, 5, 7, 8)])""",
        ["[0, 1, 2, 1, 0]", "[2, 2, 2, 1, 0]", "[0, 2, 2, 2, 0]", "[2, 1, 2, 1, 0]"], 0,
        "Work out a + b and a - b first.",
        "The limits are 7 and 3. Distance 1 is too close, 3 and 7 lie on the limits, 5 is between them, 8 is too far. The arm "
        "cannot reach the disc near its base, because the short link cannot fold back far enough.",
        question="`answers` counts the joint solutions of a flat two-link arm with links 5 and 2 for a target at distance d from "
                 "the base. What does this print?",
        topic="inverse", level=2,
        diagram="""
base                3           5           7       8
 o------ none ------|--- two answers -------|-- none -->
                   one                     one
"""),
    mcq("A flat arm has two links of length 1 and its base at the origin. q1 is the angle of link 1 from the x axis, q2 the angle "
        "of link 2 from link 1, both counter-clockwise. The pose q1 = 0, q2 = 90 degrees puts the tip at (1, 1). Which other pose "
        "does so too?",
        ["q1 = 90, q2 = -90 degrees", "q1 = 90, q2 = 90 degrees", "q1 = 0, q2 = -90 degrees", "q1 = 45, q2 = 0 degrees"], 0,
        "The first pose goes right, then up. What other way around the square is there?",
        "Up first, then right: link 1 at 90 degrees, link 2 at 90 - 90 = 0 degrees, so the tip is at (0, 1) + (1, 0). The two "
        "poses mirror each other across the line from the base to the tip. q1 = 45, q2 = 0 points the right way but reaches out "
        "to distance 2.",
        topic="inverse", level=2,
        diagram="""
(0, 1) +------ o tip (1, 1)
       |       |
       |       |     two ways round
  base o-------+
            (1, 0)
"""),
    tf("If a target lies strictly inside the area a flat two-link arm can reach, and the joints turn freely, exactly one pair of "
       "joint angles puts the tip there.",
       False,
       "Put your fingertip on a table and see whether your elbow still has a choice.",
       "There are usually two pairs, with the elbow on one side or the other of the line from base to target. A program has to "
       "choose, for example by joint limits, obstacles or the smallest move from the present pose.",
       topic="inverse", level=2),
    out("""import math
a = b = 2                    # link lengths
d = 2                        # distance from base to target
c = (d**2 - a**2 - b**2) / (2 * a * b)
print(round(math.degrees(math.acos(c))))""",
        ["120", "60", "90", "30"], 0,
        "cos 60 degrees is 0.5. What angle has the cosine -0.5?",
        "c = (4 - 4 - 4) / 8 = -0.5, so q2 = 120 degrees (or -120 for the other elbow side). The links and the line to the target "
        "form a triangle with three equal sides; its inner angle is 60, but q2 counts from the straight-on direction: 180 - 60.",
        question="The code finds the elbow angle q2 of a two-link arm, measured from the straight-on direction of link 1. What "
                 "does it print?",
        topic="inverse", level=3),
    mcq("An inverse kinematics function calls `math.acos(c)`. For a target exactly at full stretch it sometimes stops with "
        "ValueError, because rounding made c equal to 1.0000000000000002. What is the best repair?",
        ["Clip c to the range -1 to 1 if it is outside by a hair, else report 'out of reach'",
         "Clip c to the range -1 to 1 for all targets, and use whichever angle comes out",
         "Catch the ValueError each time it occurs and set the elbow angle to 90 degrees",
         "Make the two link lengths a little longer in the program than in the real arm"], 0,
        "Two very different targets give c > 1. Which ones?",
        "A tiny excess is rounding and means 'straight arm'. A large one means that the target is out of reach, and clipping it "
        "silently would send the arm to a wrong place. Changed link lengths make every other pose wrong.",
        topic="inverse", level=3),
    mcq("A flat arm has two links of equal length, and its joints turn freely without hitting anything. The target is exactly at the "
        "base. How many joint solutions are there?",
        ["Infinitely many", "No solution at all", "Exactly one pose", "Exactly two poses"], 0,
        "Fold the arm back on itself. What can the first joint still do?",
        "With the elbow at 180 degrees the second link lies on the first, and the tip is on the base whatever the first joint "
        "does. So the usual 'none, one or two' has an exception here, and a formula that computes q1 from the target's direction "
        "breaks down.",
        topic="inverse", level=3),
    mcq("An arm draws a straight line. For each point of the line the program solves the inverse kinematics on its own and takes "
        "the first of the two answers. Half-way, the arm suddenly swings its elbow to the other side. Which repair fits best?",
        ["Take the answer closest to the current joint angles", "Take the mean of the two answers at each of the points",
         "Take the answer whose first joint angle is smaller", "Take points that lie closer together along the line"], 0,
        "Both answers are correct for the tip. What should the choice depend on?",
        "The order of the two answers can switch between neighbouring points. Choosing the one nearest to the present pose keeps "
        "the elbow on one side. The mean of two valid answers is in general not valid, and closer points still allow the jump.",
        topic="inverse", level=4,
        diagram="""
point      1     2     3     4
answer 1   up    up    down  down   <- order switches
answer 2   down  down  up    up
nearest    up    up    up    up
"""),
    out("""import math
a, b, hand = 2, 1, 1                 # link lengths
tx, ty = 2, 2                        # wanted hand tip
result = []
for hx, hy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
    wx, wy = tx - hand * hx, ty - hand * hy   # wrist
    d = math.hypot(wx, wy)
    result.append(a - b <= d <= a + b)
print(result)""",
        ["[True, True, False, False]", "[False, False, True, True]", "[True, True, True, True]", "[True, False, True, False]"], 0,
        "Where must the wrist be for each hand direction, and how far is that from the base?",
        "The wrist must be at (1, 2), (2, 1), (3, 2) and (2, 3): distances 2.24, 2.24, 3.61 and 3.61. The first two links reach "
        "distances from 1 to 3. So the same tip position is possible with some hand directions and impossible with others.",
        question="A flat three-link arm has its base at the origin. The loop tries four directions in which the last link, the hand, "
                 "could point. What does it print?",
        topic="inverse", level=4),
    # ---------------------------------------------------------------- jacobian
    mcq("The Jacobian of a robot arm is a matrix that depends on the arm's present pose. What does it turn into what?",
        ["Joint speeds into the speed of the tip", "Joint angles into the position of the tip",
         "Motor currents into the speeds of the joints", "Tip positions into the angles of the joints"], 0,
        "It is about motion at one moment, not about places.",
        "Tip velocity = Jacobian x joint speeds. From joint angles to the tip's position is forward kinematics, and from the "
        "position back to the angles is inverse kinematics.",
        topic="jacobian", level=1,
        analogy="A gearbox table for one gear: it says how fast the wheel turns for a given engine speed."),
    fill("A single link of 2 m turns about its base at 3 radians per second. The speed of a point on a turning link is the turning "
         "rate times its distance from the joint. The tip moves at _____ m/s (a whole number).",
         "6",
         "How far is the tip from the joint?",
         "3 x 2 = 6 m/s, at a right angle to the link. The middle of the link moves at only 3 m/s. The rule needs radians per "
         "second, not degrees.",
         topic="jacobian", level=1),
    mcq("In a singular pose there is a direction in which an arm's tip cannot move at that moment, however the joints turn. A flat "
        "arm has two links of different lengths. In which of these poses is it singular?",
        ["When the two links form one straight line", "When the two links meet at a right angle",
         "When the first link points straight upwards", "When the second link lies along the x axis"], 0,
        "Stretch your arm out fully. In which direction can your hand not go any further?",
        "Stretched out, both joints can move the tip only sideways, and none can move it further out. What counts is the angle "
        "between the links, not how the arm lies in the room.",
        topic="jacobian", level=1),
    out("""import numpy as np
J = np.array([[-1, -1],
              [ 1,  0]])
joint_speeds = np.array([2, 1])       # radians per second
print((J @ joint_speeds).tolist())""",
        ["[-3, 2]", "[-1, 2]", "[-2, 2]", "[3, 2]"], 0,
        "Each row makes one component of the tip's velocity.",
        "x: -1 x 2 - 1 x 1 = -3 m/s. y: 1 x 2 + 0 x 1 = 2 m/s. The two joints' effects simply add up; the columns of J say what "
        "each joint does on its own.",
        question="`J` is the Jacobian of a flat arm in its present pose, in metres per radian. What does this print (the tip's "
                 "velocity in x and y, in m/s)?",
        topic="jacobian", level=2),
    tf("Only the base joint of an arm turns, at a constant rate, while the other joints are held still. The tip then moves faster "
       "with the arm stretched out than with the arm folded.",
       True,
       "What does the tip's speed depend on besides the turning rate?",
       "Tip speed = turning rate x distance from the base joint to the tip. Stretched out, that distance is largest. The same "
       "motor command is therefore more dangerous with a long reach.",
       topic="jacobian", level=2,
       analogy="On a playground roundabout, the outer rim moves much faster than a seat near the centre."),
    out("""import numpy as np
J = np.array([[0, 0],
              [2, 1]])       # arm stretched out along x
print((J @ [1, 1]).tolist(), (J @ [5, -3]).tolist())""",
        ["[0, 3] [0, 7]", "[3, 0] [7, 0]", "[0, 3] [0, 13]", "[1, 1] [5, -3]"], 0,
        "Look at the first row of J before you compute anything.",
        "The first row is all zeros, so the x velocity is 0 for any joint speeds. The second row gives 2 + 1 = 3 and 10 - 3 = 7. "
        "This arm can move its tip only along y: it is in a singular pose.",
        question="`J` turns two joint speeds into the tip velocity (x, y). The arm lies straight along the x axis. What does this "
                 "print for two different joint commands?",
        topic="jacobian", level=2),
    out("""import math
a, b = 2, 1              # link lengths
print([round(a * b * math.sin(math.radians(q2)))
       for q2 in (0, 90, 180)])""",
        ["[0, 2, 0]", "[2, 0, 2]", "[2, 0, -2]", "[0, 2, 2]"], 0,
        "At which elbow angles is the sine zero, and how does the arm look there?",
        "The determinant is 0 with the arm straight (0) and folded back (180): singular poses. It is largest at a right angle. "
        "The first joint's angle does not appear in it, because turning the whole arm changes nothing about its shape.",
        question="The determinant of the Jacobian of a flat two-link arm is a x b x sin(q2), where q2 is the elbow angle measured "
                 "from the straight-on direction. What does this print?",
        topic="jacobian", level=3),
    mcq("A flat two-link arm is almost, but not quite, stretched out. A controller asks for a steady tip speed straight outwards. "
        "What happens to the joint speeds needed as the arm gets straighter?",
        ["They grow without limit", "They shrink towards zero", "They stay about the same", "They switch their direction"], 0,
        "How much does the reach change when a nearly straight elbow bends by one degree?",
        "Near full stretch, bending the elbow hardly changes the reach, so a given outward speed needs ever faster joints. Real "
        "motors hit their limits and the tip leaves its path. Plan paths away from such poses, or slow down.",
        topic="jacobian", level=3,
        diagram="""
two links of 1 m: reach = 2 cos(q2 / 2)

elbow q2    reach     change of reach per degree
90 deg      1.41 m    1.2 cm
10 deg      1.99 m    0.15 cm
 1 deg      2.00 m    0.015 cm
"""),
    mcq("Near singular poses, a controller that inverts the Jacobian commands wild joint speeds. A common remedy is damping: it "
        "minimises the tip error plus a small penalty on the joint speeds. What is the price?",
        ["The tip follows its path less exactly near such poses", "The arm can no longer enter such poses in any situation",
         "The joints move faster than before, but more smoothly", "The Jacobian has to be measured on the real arm instead"], 0,
        "If two wishes share one budget, what happens to the first?",
        "The penalty trades accuracy for bounded joint speeds: in the lost direction the tip lags behind. A large damping factor "
        "is safe but sloppy, a small one exact but wild, so it is often raised only near singular poses.",
        topic="jacobian", level=4),
    out("""import numpy as np
J = np.array([[0, 0],
              [2, 1]])          # arm stretched out along x
limit = np.array([50, 20])      # motors: base, elbow
for force in ([0, 24], [500, 0]):
    print((np.abs(J.T @ force) <= limit).tolist())""",
        ["[True, False]\n[True, True]", "[False, True]\n[True, True]", "[True, False]\n[False, False]",
         "[True, True]\n[False, False]"], 0,
        "Turn the rows of J into columns. Then ask what each motor has to do for a push along the arm.",
        "J.T = [[0, 2], [0, 1]]. 24 N sideways needs 24 x 2 = 48 at the base, which is allowed, and 24 x 1 = 24 at the elbow, which "
        "is too much. 500 N along the arm needs no motor torque at all: the links carry it. In a singular pose the tip cannot move "
        "in one direction, but it is very strong in it.",
        question="`J` is an arm's Jacobian, in metres per radian. Without friction and weight, the joint torques that hold a force "
                 "(x, y) at the tip have the sizes `abs(J.T @ force)`, in newton metres. Can each motor hold 24 N along y, and then "
                 "500 N along x? What does this print?",
        topic="jacobian", level=4,
        analogy="You can carry a heavy bag with a straight, hanging arm far longer than with a bent elbow."),
    # ---------------------------------------------------------------- wheels
    mcq("A robot has two driven wheels side by side, one left and one right, each with its own motor. The right wheel rolls forward "
        "and the left wheel rolls backward at the same speed. What does the robot do?",
        ["It spins to the left on the spot", "It spins to the right on the spot", "It curves forward to the left",
         "It drives straight, but slowly"], 0,
        "The right side goes forward and the left side goes back. Try it with your shoulders.",
        "The two speeds cancel in the average, so the centre stays where it is. The right side moves ahead, which turns the robot "
        "to the left (counter-clockwise from above).",
        topic="wheels", level=1,
        diagram="""
        front
   |             ^
   | L    o    R |      seen from above:
   v             |      turns counter-clockwise
"""),
    fill("A robot has two driven wheels side by side. The left wheel rolls forward at 2 m/s and the right one at 4 m/s. The point "
         "half-way between the wheels moves forward at _____ m/s (a whole number).",
         "3",
         "The middle point feels both wheels equally.",
         "The centre moves at the average of the wheel speeds: (2 + 4) / 2 = 3. The difference between the wheels does not speed "
         "it up; it turns the robot.",
         topic="wheels", level=1),
    tf("A robot has two driven wheels side by side. Both roll forward, the right one faster than the left one. The robot curves to "
       "the left.",
       True,
       "Which wheel covers the longer distance, and is that the inside or the outside of the bend?",
       "The faster wheel covers the longer, outer arc. If the right wheel is on the outside, the bend goes to the left: the robot "
       "turns towards its slower wheel.",
       topic="wheels", level=1,
       analogy="Two people walk side by side round a corner: the outer one has to walk faster."),
    out("""left, right = 1.0, 2.0       # wheel speeds, m/s
width = 0.5                  # distance between the wheels, m
v = (right + left) / 2
w = (right - left) / width
print(v, w)""",
        ["1.5 2.0", "1.5 0.5", "3.0 2.0", "1.5 -2.0"], 0,
        "One line averages, the other divides a difference by 0.5.",
        "v = 3.0 / 2 = 1.5 m/s forward. w = 1.0 / 0.5 = 2.0 radians per second to the left. 1.5 0.5 multiplies by the width "
        "instead of dividing. The closer the wheels, the faster the same difference turns the robot.",
        question="`v` is the forward speed of a two-wheeled robot and `w` its turning rate in radians per second, positive to the "
                 "left. What does this print?",
        topic="wheels", level=2),
    mcq("A robot spins on the spot. Its left wheel rolls at -0.5 m/s and its right wheel at +0.5 m/s, and the wheels are 0.5 m "
        "apart. The turning rate in radians per second is (right - left) / distance between the wheels. How long does one full "
        "turn take?",
        ["About 3.1 s", "About 6.3 s", "About 1.6 s", "About 12.6 s"], 0,
        "A full turn is 2 pi, about 6.28 radians.",
        "(0.5 - (-0.5)) / 0.5 = 2 radians per second, and 6.28 / 2 = 3.14 s. Check: each wheel runs round a circle of 0.5 m "
        "diameter, 1.57 m long, at 0.5 m/s: again 3.14 s. 6.3 s comes from using only one wheel's speed.",
        topic="wheels", level=2),
    tf("A robot with two driven wheels side by side, one left and one right, can slide straight to its left without turning first.",
       False,
       "In which directions can an ordinary wheel roll?",
       "The wheels roll forward and backward and grip sideways. To get to a place on its left, the robot must turn, drive and "
       "turn back. Special wheels with small rollers on the rim make sideways motion possible.",
       topic="wheels", level=2,
       analogy="A car next to a free parking space cannot simply slip sideways into it."),
    mcq("A robot has two driven wheels side by side, 0.4 m apart. The left wheel is locked and stays on one spot, while the right "
        "wheel rolls forward. On which path does the point half-way between the wheels move?",
        ["A circle of radius 0.2 m around the left wheel", "A circle of radius 0.4 m around the left wheel",
         "A circle of radius 0.2 m around the right wheel", "A straight line ahead at half of the right wheel's speed"], 0,
        "Which point of the robot does not move at all?",
        "The locked wheel is the centre of the turn. The right wheel runs on a circle of radius 0.4 m around it, and the middle "
        "point on one of 0.2 m. At this moment the middle moves at half the right wheel's speed, but along an arc.",
        topic="wheels", level=2),
    out("""left, right, width = 1, 3, 1
v = (right + left) / 2
w = (right - left) / width
radius = v / w
print(radius, radius - width / 2, radius + width / 2)""",
        ["1.0 0.5 1.5", "2.0 1.5 2.5", "1.0 0.0 2.0", "0.5 0.0 1.0"], 0,
        "Find v and w first; they are both whole numbers.",
        "v = 2 and w = 2, so the centre runs on a circle of radius 1.0. The left wheel is half a width closer to the middle of "
        "the turn, the right one half a width further out. Their radii, 0.5 and 1.5, have the ratio 1 : 3, just like the wheel "
        "speeds.",
        question="A two-wheeled robot curves to the left; speeds are in m/s, lengths in m. What does this print (radius of the "
                 "path of the centre, of the left wheel and of the right wheel)?",
        topic="wheels", level=3),
    mcq("A robot starts at (0, 0) facing along the x axis. It drives a left-hand arc of radius 2 m until it has turned by 90 "
        "degrees counter-clockwise. Where is it now?",
        ["(2, 2)", "(0, 2)", "(2, 0)", "(0, 4)"], 0,
        "Where is the middle of the circle it drives on?",
        "The middle is 2 m to its left, at (0, 2). After a quarter of the circle the robot is 2 m to the right of that point: "
        "(2, 2), facing along y. (0, 4) is reached after a half circle.",
        topic="wheels", level=3,
        diagram="""
4 |
  |
2 o middle . . . (2, 2) ^
  |             .
0 (0, 0) > .  '
"""),
    mcq("A robot with two driven wheels has only two motors, but its pose on the floor has three numbers: x, y and heading. Which "
        "statement about an open, empty floor is true?",
        ["It can reach every pose by turning and driving in sequence", "It can reach every position, but not with every heading",
         "It can reach only the poses that lie straight ahead of it", "It can change all three of the numbers independently at once"], 0,
        "Think of a plan with three simple parts.",
        "Turn towards the target, drive there, turn to the wanted heading: every pose is reachable. What is missing is freedom at "
        "each single moment: it cannot slide sideways. So the route matters, and a planner must respect it.",
        topic="wheels", level=3,
        analogy="A car cannot roll sideways either, yet with a few moves it gets into a parking space."),
    out("""import math
arc, turn = math.pi / 2, math.pi / 2   # 1.57 m, 90 degrees
for heading in (0, turn / 2):
    x = arc * math.cos(heading)
    y = arc * math.sin(heading)
    print(round(x, 2), round(y, 2))""",
        ["1.57 0.0\n1.11 1.11", "1.57 0.0\n1.0 1.0", "0.0 1.57\n1.11 1.11", "1.57 0.0\n1.57 1.57"], 0,
        "Each line walks the full 1.57 m in one straight step. In which direction? (cos 45 degrees is about 0.71.)",
        "The start heading gives (1.57, 0). The middle heading of 45 degrees gives 1.57 x 0.71 = 1.11 in both directions. The true "
        "end of the arc is (1, 1), so the middle heading is far closer. Smaller time steps shrink both errors.",
        question="A robot starts at (0, 0) with heading 0 and drives a left arc of radius 1 m through 90 degrees. The code replaces "
                 "the arc by one straight step, first in the start heading, then in the middle heading. What does it print?",
        topic="wheels", level=4),
    fill("Both motors of a two-wheeled robot turn at exactly the same rate, but one wheel is worn and slightly smaller. While the left "
         "wheel rolls 1.01 m, the right wheel rolls 0.99 m. The wheels are 0.4 m apart. The point half-way between them moves on a "
         "circle of radius _____ m (a whole number).",
         "20",
         "Find the distance the middle point covers and the angle the robot turns by in that time.",
         "The middle covers (1.01 + 0.99) / 2 = 1 m, while the robot turns by (1.01 - 0.99) / 0.4 = 0.05 radians to the right. The "
         "radius is 1 / 0.05 = 20 m. A difference of 2% is hard to see on the wheel, yet the robot cannot drive straight: equal "
         "motor speeds mean equal wheel speeds only if the wheels are equal.",
         topic="wheels", level=4,
         diagram="""
per turn of the motors, seen from above:
left   (large)   ------------>
right  (small)   ---------->      curves to the right
"""),
]
