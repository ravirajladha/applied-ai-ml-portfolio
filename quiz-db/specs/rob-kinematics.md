# Frames & Kinematics: coverage spec

**Ladder:** Specialist Topics › AI for Robotics   ·   **Prerequisites:** Python basics, sine and cosine, the matrix product
**Why it matters for AI/ML:** A model that finds a cup in a camera image is useful to a robot only when the cup's position is turned into the robot's own numbers and then into joint angles or wheel speeds. Most early robot bugs are here: a wrong frame, a wrong order, degrees taken for radians. All of it can be checked on paper.

**Conventions used in every question:** angles are counter-clockwise from the x axis; points are column vectors, so in `A @ B @ p` the matrix B acts first; a robot's own x axis points forward and its y axis to its left; a pose is position and heading in the room frame; the angle of a later arm joint is measured from the link before it.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `frames` | Coordinate frames | what changes when the robot moves; shifting between parallel frames; a point needs a named frame | reading a point in a turned frame; distances are the same in every frame | which transforms stay constant; two robots that see one ball | finding the missing rotation from the shape of a smeared map |
| 2 | `rotation` | Rotation in the plane | a quarter turn by hand; length is kept | the rotation matrix; 30 degrees with cosine and sine | the transpose undoes it; mirror against rotation; points stored as rows | averaging two rotations; repairing a matrix that has drifted |
| 3 | `transforms` | Rotation with translation, and undoing it | rotate, then add the position; quarter and half turns | the inverse step by step; a sensor mounted off centre | where the room origin lies for the robot | a rotation used the wrong way round; a pose that is 0.2 s old |
| 4 | `order` | Why the order matters | drive then turn against turn then drive; two shifts can be swapped | which matrix acts first; flat turns about one point can be swapped | turning about a chosen point; 3D turns in two orders; undoing a product | same three angles, two orientations; small turns nearly commute |
| 5 | `homogeneous` | Homogeneous matrices | why a 1 is added; applying one | reading a pose from the matrix; points against directions | chaining frames; motion in the robot's own frame; the transpose is not the inverse | one pose relative to another |
| 6 | `angles` | Angles, wrap-around and gimbal lock | degrees and radians; one direction with two names | degrees passed to sine; the shortest turn; wrapping into one range | averaging headings; the four-quadrant arctangent; what is lost in gimbal lock | a joint with a stop, where the shortest turn is not allowed; other angle orders do not remove the lock |
| 7 | `forward` | Degrees of freedom and forward kinematics | counting freedoms on a floor and in space; a right-angled arm | adding joint angles; elbow and tip; two joints cannot also choose the direction | a bug one test pose hides; three links; a closed loop of bars | how small errors of all joints add up at the tip |
| 8 | `inverse` | Inverse kinematics | what is asked; the largest reach | none, one or two answers; a target too far away; the mirrored elbow; the hole near the base | the elbow angle from three lengths; rounding at full reach; the target at the base | keeping one elbow side along a path; the hand's direction decides reach |
| 9 | `jacobian` | The Jacobian and singular poses | joint speeds to tip speed; one turning link; the stretched-out arm | applying it; tip speed grows with distance; the direction lost when stretched | the determinant; joint speeds near a singular pose | damping as a trade; which motor gives in first under a force at the tip |
| 10 | `wheels` | Wheeled robots: differential drive | straight, spin, curve; speed of the centre | turning rate; time for a full spin; one wheel stopped; no sideways motion | radius of the curve; a quarter circle; reaching any pose with two motors | start heading against middle heading; the curve that unequal wheels cause |

## Must-know facts
- A frame is an origin and axes. Coordinates have meaning only together with their frame.
- Changing the frame changes the numbers, not the world: distances between points stay the same.
- A quarter turn counter-clockwise sends (x, y) to (-y, x); a half turn sends it to (-x, -y).
- R = [[cos, -sin], [sin, cos]] turns column vectors counter-clockwise. Its columns are where the unit x and y arrows land.
- A rotation matrix has perpendicular columns of length 1 and determinant +1. Its inverse is its transpose.
- Robot frame to room frame: p_room = R p_robot + t. Back: p_robot = R^T (p_room - t).
- The inverse transform has rotation R^T and translation -R^T t, not -t.
- Rotation and translation do not commute, nor do 3D rotations about different axes. Turns in the plane about one point do.
- (A B)^-1 = B^-1 A^-1: undo the last step first.
- A homogeneous matrix [[R, t], [0, 1]] does rotation and translation in one product. Points carry a last entry 1, directions 0.
- 180 degrees = pi radians. Python and NumPy trigonometry takes radians.
- Headings 360 degrees apart are the same. Wrap a difference of headings into -180 to 180. A joint with a stop is the exception: there the plain difference counts.
- Any three-angle description of 3D orientation has poses in which two of its axes line up (gimbal lock).
- A rigid body has 3 degrees of freedom in the plane and 6 in space.
- Two-link arm: x = a cos q1 + b cos(q1 + q2), y = a sin q1 + b sin(q1 + q2).
- It reaches distances from |a - b| to a + b: two answers inside, one on the border, none beyond.
- The Jacobian maps joint speeds to tip velocity and depends on the pose. For the two-link arm its determinant is a b sin q2, zero when the arm is straight or folded.
- Differential drive: v = (vr + vl) / 2, turning rate w = (vr - vl) / width, radius v / w.

## Common traps (each one must have at least one question)
- Adding a robot-frame reading to a room position without rotating it -> right at heading 0, wrong elsewhere.
- Using the transpose of R by accident -> a turn the other way.
- Storing points as rows and still multiplying `P @ R` -> a turn the other way.
- Undoing "rotate, then shift" with "rotate back, then shift back" -> wrong point.
- Reading `A @ B @ p` from left to right.
- Adding the offsets of chained frames without turning them.
- Transposing a homogeneous matrix to invert it.
- Passing degrees to `math.sin`.
- Subtracting headings across the wrap -> a nearly full turn.
- Averaging 350 and 10 degrees to 180.
- `atan(y / x)` loses the quadrant.
- Using q2 alone as the direction of the second link.
- Taking the wrapped difference for a joint that has a stop -> the short way runs into the stop.
- Expecting exactly one answer from inverse kinematics.
- `acos` of a number just above 1.
- Asking for outward speed near full stretch -> very large joint speeds.
- Expecting a differential drive to slide sideways.

## Interview angle
- **"A detection is in the camera frame. How do you get it into the room frame?"** Chain the transforms, camera to base (fixed, from calibration) and base to room (from the pose at the time of the image), and check that neighbouring frame names match.
- **"Invert a rigid transform without a general inverse."** Transpose the rotation; the new translation is minus the transposed rotation times the old one.
- **"How many joint solutions does a two-link arm have for a target?"** None, one or two, depending on the distance. Then choose by joint limits, obstacles and closeness to the present pose.
- **"What is a singularity and why care?"** The Jacobian loses rank: some tip direction is unavailable, and nearby the joint speeds explode. Plan around it, slow down or damp.
- **"Your robot sometimes spins a full circle to correct a tiny error. Why?"** The heading error is not wrapped.

## Source material
To be added.
