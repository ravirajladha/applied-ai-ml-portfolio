# Planning & Control: coverage spec

**Ladder:** Specialist Topics › AI for Robotics   ·   **Prerequisites:** Python basics (lists, dicts, loops), coordinates on a plane, simple algebra
**Why it matters for AI/ML:** A robot that sees well still has to decide where to go and then make its motors do it. Planning finds a safe way; control corrects the errors on the way. The same ideas (search with an estimate, feedback, planning a few steps and starting again) return in reinforcement learning, in agents and in any system that acts.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `config-space` | Configuration space | growing obstacles by the radius; the gap left in a doorway; joint angles describe an arm | counting dimensions; growing a grid row; heading matters unless the robot is round; a covering circle can close a door | a box-shaped robot turned by 90 degrees; corners of a grown square | a clear path of the hand does not clear the elbow |
| 2 | `grid-search` | Grids, costs and Dijkstra | fewest moves on a small grid; which cell comes next; adding up cell costs | cheapest is not shortest; Dijkstra in code; equal costs and breadth-first search | stopping too early; cutting corners on diagonals | negative costs |
| 3 | `heuristics` | A* and its heuristic | what the heuristic estimates; Manhattan distance; lowest g + h | h = 0; an order of expansion by hand; Manhattan with diagonal moves | an over-large estimate gives a worse path; bounded loss with a scaled estimate | cheap cells break an old heuristic; why a wall defeats a good estimate |
| 4 | `sampling` | Sampling-based planning | when a grid is too big; counting cells per joint | growing a tree by one step; checking a move at points; narrow passages; no path found is no proof | the chance of hitting a gap; samples near obstacles | why a plain random tree keeps its detours |
| 5 | `margins` | Smoothing, margins and replanning | why a margin; adding up worst cases; a shortcut across a corner | checking shortcuts; crossing paths at different times; a margin can close the way | trading length for clearance; swapping cells; switching back and forth | a start inside the margin; a crowd that freezes the robot |
| 6 | `feedback` | Feedback and proportional control | open or closed loop; one proportional command; slip in open loop | three steps by hand; the resting error under a load | weak wheels in open and closed loop; feedback with a known load; where a speed loop settles | why a position loop has no resting error and a speed loop has |
| 7 | `pid` | Integral and derivative terms | what the integral is for; the rate of change of an error | the three terms by hand; the full sum; a stored integral at zero error; braking; wind-up | limiting the stored sum; noise in the derivative | a jump of the target; changing the loop rate |
| 8 | `stability` | Overshoot, oscillation and delay | percentage overshoot; reading a log; overshoot is not instability | gain above 1 in steps; the gain that lands in one step; growing swings | one step of delay; calming a delayed loop; stable without delay is no promise | a cart without friction |
| 9 | `following` | Following a path and predictive control | the look-ahead point; plan many steps, do one | too short and too long a look-ahead; picking the point in code | look-ahead and the turn; limits inside the plan; replanning with lost motion | the nearest point on a crossing path; a horizon shorter than the stopping time |
| 10 | `task-planning` | Task planning | what before how; a missing precondition; precondition against effect | a valid order of actions; running a plan; counting orders | searching over states; when the motion planner says no; checking before each action | goals that undo each other; an optimistic estimate from a simpler problem |

## Must-know facts
- A configuration is a set of numbers that fixes the place of every part of the robot. Its space has one dimension per independent number.
- For a round robot, growing every obstacle by the robot's radius lets the planner treat the robot as a point.
- For a robot that is not round, free positions of its centre depend on its heading.
- Dijkstra's algorithm always takes the open cell with the lowest cost so far. A cell is final when it is taken out of the queue, not when it is first seen. Costs must not be negative.
- A* orders cells by g + h: cost so far plus an estimate of the cost to go. If h never overestimates, the path is a cheapest one. With h = 0 it is Dijkstra.
- A larger h that is still optimistic tends to save work; an h that overestimates can return a worse path.
- The number of grid cells grows as (cells per axis) to the power of the dimensions, so grids fail for arms with many joints.
- Sampling planners draw configurations at random and join near ones. If a path with some room around it exists, the chance of finding it tends to 1 with more samples; failing within a time limit proves nothing.
- A move is safe only if it is checked between its ends, finely enough.
- A shorter, smoother path must be checked for collisions again. Margins cover errors of sensing and motion; too large a margin closes real openings.
- Moving obstacles add time: two paths may cross safely, or collide by swapping places.
- Open loop: act without measuring the result. Closed loop: measure, compare, correct.
- Proportional: Kp x error. Integral: Ki x sum of (error x dt). Derivative: Kd x (change of error) / dt.
- Proportional control alone leaves a resting error whenever a non-zero command is needed to hold the target.
- The integral removes the resting error but winds up while the actuator cannot act; limit it.
- The derivative damps, and it amplifies measurement noise.
- High gain and delay both cause overshoot and swings. Delay lowers the largest gain that is still stable.
- A short look-ahead follows closely but may weave; a long one is smooth but cuts corners.
- Predictive control plans several steps with a model and limits, does the first, measures, and plans again.
- Task planning decides what to do and in which order. A precondition must hold before an action; an effect holds after it.

## Common traps (each one must have at least one question)
- Growing obstacles by the diameter -> open doors look closed.
- Checking only the hand of an arm -> the elbow hits something.
- Fewest cells taken for cheapest path.
- Stopping when the goal is first seen -> a cheaper route is missed.
- Manhattan distance with diagonal moves -> an overestimate.
- "A bigger heuristic is always better" -> only while it stays optimistic.
- "No path found" read as "no path exists".
- Testing a move only at a few points -> a thin obstacle is jumped over.
- Smoothing without a new collision check.
- Comparing paths by cells and not by cells at a time.
- Checking the same cell at the same time only -> robots that swap places crash.
- Expecting proportional control to hold a load at the target.
- "Zero error means a zero integral."
- Wind-up while the robot is blocked.
- Leaving dt out of the integral and derivative -> a new loop rate changes the tuning.
- Raising the gain to cure swings that come from delay.
- Taking any overshoot for instability.
- A look-ahead that is too short or too long.
- Carrying out the whole predicted plan without measuring again.
- A horizon shorter than the time needed to stop.
- Mixing up preconditions and effects.
- Carrying on with a plan after an action failed.

## Interview angle
- **"Dijkstra or A*?"** The same search; A* adds an estimate of the cost to go. With an estimate that never overestimates it returns a cheapest path and usually looks at fewer cells. Without a useful estimate, or for costs to every cell, use Dijkstra.
- **"Why not plan for a six-joint arm on a grid?"** Cells multiply with each joint. Sampling looks at only as many configurations as it needs, but struggles with narrow passages and cannot prove that no path exists.
- **"Explain PID to a colleague."** Proportional reacts to the present error, integral to the error that stays, derivative to how fast it changes. Name the price of each: resting error or swings, wind-up, noise.
- **"The robot swings around its target. What do you check?"** Delay in sensing and commands, gain, missing damping, a saturated motor with an integral, the loop rate used in the code.
- **"What does predictive control add?"** It plans with a model and with limits such as top speed, and starts again at each step from the measured state. The price is computing time and the need for a model.

## Source material
To be added.
